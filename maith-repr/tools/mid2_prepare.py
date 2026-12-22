#!/usr/bin/env python3
"""Prepare a large middle-band candidate pool from real Mathlib modules.

Commands:
  scan    scan Mathlib for theorem/lemma declarations with tactic proofs in a line band
  build   make shadow modules and bench files for a selected candidate set
  compile compile shadow modules and check each bench file with `sorry`
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import hashlib
import json
import os
import random
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MATHLIB = ROOT / '.lake' / 'packages' / 'mathlib'
SHADOW_DIR = ROOT / 'MaithRepr' / 'Mid2Shadow'
BENCH_DIR = ROOT / 'MaithRepr' / 'Mid2Bench'
OUT_CANDIDATES = ROOT / 'tools' / 'model_test_mid2_candidates.json'
STATE = ROOT / 'runs' / 'model-test-mid2' / 'prepare-state.json'

DECL_START = re.compile(r'^(theorem|lemma)\s+([^\s:({\[]+)')
WORD_RE = re.compile(r'[A-Za-z_][A-Za-z0-9_\'.]*')
TACTIC_HINTS = re.compile(
    r'\b(rw|simp|simpa|exact|apply|refine|calc|induction|cases|obtain|have|use|constructor|ext|omega|linarith|ring|ring_nf|norm_num|field_simp|positivity|gcongr|convert|specialize|subst|funext|aesop|grind|decide|tauto|contradiction|left|right)\b'
)
NAMED_HINT = re.compile(r'\b(rw|simp|simpa|exact|apply|refine|calc|convert|gcongr)\b')
BAD_PROOF = re.compile(r'\b(sorry|admit|axiom)\b')
SIMPLE_PROOF = re.compile(r"^(?:(?:classical|simp_all)\s*;?\s*)?(?:simp(?:_all)?(?:\s*\[[^\]]*\])?|rfl|omega|decide|norm_num|ring(?:_nf)?|linarith|trivial|tauto|contradiction|exact\s+rfl)\s*$" )
TOP = re.compile(r'^(namespace|end|section|open|universe|variable|noncomputable|mutual|deriving|attribute|set_option|scoped|local|private|protected|theorem|lemma|def|abbrev|instance|class|structure|inductive|example|notation|infix|prefix|postfix|macro|syntax|elab|initialize|export|#|@\[)')


def strip_comments_count(lines: list[str]) -> int:
    n = 0
    in_block = False
    for ln in lines:
        s = ln.strip()
        if not s:
            continue
        if in_block:
            if '-/' in s:
                in_block = False
            continue
        if s.startswith('/-'):
            if '-/' not in s:
                in_block = True
            continue
        if s.startswith('--'):
            continue
        # remove trailing line comment
        s = re.sub(r'--.*$', '', s).strip()
        if s:
            n += 1
    return n


def classify_line(line: str):
    s = line.strip()
    if not s or s.startswith('--'):
        return None
    if s.startswith('namespace '):
        return ('namespace', s[len('namespace '):].strip())
    if s.startswith('section'):
        return ('section', None)
    if s.startswith('noncomputable section'):
        return ('section', None)
    if s.startswith('end'):
        return ('end', None)
    if s.startswith('open ') and not s.endswith(' in'):
        return ('open', line)
    if s.startswith('universe '):
        return ('universe', line)
    if s.startswith('variable '):
        return ('variable', line)
    return None


def extract_context(lines: list[str], target_idx: int) -> tuple[str, list[str]]:
    """Return context lines active at target_idx and namespace names to close."""
    frames: list[dict] = [{'lines': [], 'kind': 'root', 'name': None}]
    i = 0
    while i < target_idx:
        line = lines[i]
        kind = classify_line(line)
        if kind:
            k, val = kind
            if k == 'namespace':
                frames.append({'lines': [line.rstrip()], 'kind': 'namespace', 'name': val})
            elif k == 'section':
                frames.append({'lines': [], 'kind': 'section', 'name': None})
            elif k == 'end':
                if len(frames) > 1:
                    frames.pop()
            elif k in ('open', 'universe', 'variable'):
                # gather simple indented continuation lines for variable/open/universe
                block = [line.rstrip()]
                j = i + 1
                if k == 'variable':
                    while j < target_idx and lines[j].strip() and lines[j][0].isspace():
                        if lines[j].lstrip().startswith('--'):
                            break
                        block.append(lines[j].rstrip())
                        j += 1
                frames[-1]['lines'].extend(block)
                i = j
                continue
        i += 1
    ns_lines = []
    context_lines = []
    for fr in frames:
        if fr['kind'] == 'namespace':
            ns_lines.append(fr['name'])
        context_lines.extend(fr['lines'])
    return '\n'.join(context_lines), ns_lines


def scan_file(path: Path, min_lines: int, max_lines: int):
    try:
        lines = path.read_text(encoding='utf-8').splitlines()
    except Exception:
        return []
    out = []
    n = len(lines)
    i = 0
    while i < n:
        m = DECL_START.match(lines[i])
        if not m:
            i += 1
            continue
        kw, name = m.group(1), m.group(2)
        start = i
        # find := by, stop if a new top-level decl appears before it
        j = i
        by_idx = None
        by_tail = ''
        while j < n:
            pos = lines[j].find(':= by')
            if pos >= 0:
                by_idx = j
                by_tail = lines[j][pos + len(':= by'):]
                break
            if j > start and lines[j].strip() and not lines[j][0].isspace():
                break
            j += 1
        if by_idx is None:
            i += 1
            continue
        # collect proof body lines until a non-indented nonblank line
        body = []
        if by_tail.strip():
            body.append(by_tail)
        k = by_idx + 1
        while k < n:
            ln = lines[k]
            if ln.strip() and not ln[0].isspace():
                break
            body.append(ln)
            k += 1
        proof_text = '\n'.join(body)
        # skip declarations with where/termination clauses or forbidden tokens
        sig_text = '\n'.join(lines[start:by_idx + 1])
        if re.search(r'\b(where|termination_by|decreasing_by)\b', sig_text):
            i = k
            continue
        if BAD_PROOF.search(proof_text):
            i = k
            continue
        if not TACTIC_HINTS.search(proof_text) or not NAMED_HINT.search(proof_text):
            i = k
            continue
        plines = strip_comments_count(body)
        if not (min_lines <= plines <= max_lines):
            i = k
            continue
        # statement from start through before := by
        sig_lines = lines[start:by_idx + 1]
        # remove everything starting at final := by in the full joined signature
        sig_joined = '\n'.join(sig_lines)
        cut = sig_joined.rfind(':= by')
        stmt = sig_joined[:cut].rstrip()
        # replace theorem/lemma name
        stmt = re.sub(r'^(theorem|lemma)\s+' + re.escape(name), 'theorem __ID___plain', stmt, count=1)
        context, nss = extract_context(lines, start)
        out.append({
            'source_file': str(path.relative_to(MATHLIB)),
            'source_line': start + 1,
            'origin_name': name,
            'module': str(path.relative_to(MATHLIB)).replace('/', '.')[:-5],
            'context_body': context,
            'namespaces': nss,
            'statement_template': stmt,
            'proof_lines': plines,
            'proof_has_named': bool(NAMED_HINT.search(proof_text)),
            'proof_text': proof_text,
        })
        i = k
    return out


def scan(args):
    files = sorted(MATHLIB.glob('Mathlib/**/*.lean'))
    candidates = []
    t0 = time.time()
    for idx, f in enumerate(files, 1):
        try:
            size = sum(1 for _ in f.open('rb'))
        except Exception:
            continue
        if args.max_source_lines and size > args.max_source_lines:
            continue
        cands = scan_file(f, args.min_lines, args.max_lines)
        for c in cands:
            c['source_lines'] = size
            if args.simple_tactics:
                pt = re.sub(r'\s+', ' ', c['proof_text']).strip()
                if not SIMPLE_PROOF.match(pt):
                    continue
            if args.source_prefix:
                if not c['source_file'].startswith(tuple(args.source_prefix)):
                    continue
            candidates.append(c)
    print(f'scanned {len(files)} files, {len(candidates)} candidate declarations in {time.time()-t0:.1f}s')
    # one candidate per source file, prefer one whose proof uses named lemmas (all do)
    by_file = {}
    for c in candidates:
        by_file.setdefault(c['source_file'], []).append(c)
    rng = random.Random(args.seed)
    files_sorted = sorted(by_file)
    rng.shuffle(files_sorted)
    selected = []
    for f in files_sorted:
        if args.max_candidates and len(selected) >= args.max_candidates:
            break
        group = by_file[f]
        if args.per_file > 0:
            rng.shuffle(group)
            selected.extend(group[:args.per_file])
        else:
            selected.append(rng.choice(group))
    selected = selected[:args.max_candidates] if args.max_candidates else selected
    # finalize ids and paths
    collisions = {}
    final = []
    for n, c in enumerate(selected, 1):
        cid = f'p{n:04d}'
        base = c['source_file'][:-5].replace('/', '')
        base = base.replace('Mathlib', '', 1) if base.startswith('Mathlib') else base
        if not base:
            base = hashlib.sha1(c['source_file'].encode()).hexdigest()[:8]
        if base in collisions and collisions[base] != c['source_file']:
            base = base + '_' + hashlib.sha1(c['source_file'].encode()).hexdigest()[:6]
        collisions[base] = c['source_file']
        context = '-- Source: ' + c['source_file'] + '\n' + c['context_body']
        statement = c['statement_template'].replace('__ID__', cid)
        final.append({
            'id': cid,
            'candidate_number': n,
            'module': c['module'],
            'source_file': c['source_file'],
            'source_line': c['source_line'],
            'origin_name': c['origin_name'],
            'group': Path(c['source_file']).parent.name,
            'shadow_module': f'MaithRepr.Mid2Shadow.{base}',
            'shadow_file': f'MaithRepr/Mid2Shadow/{base}.lean',
            'bench_file': f'MaithRepr/Mid2Bench/{base}_{cid}.lean',
            'file': f'MaithRepr/Mid2Bench/{base}_{cid}.lean',
            'context': context,
            'namespaces': c['namespaces'],
            'statement': statement,
            'proof_lines': c['proof_lines'],
            'source_lines': c['source_lines'],
        })
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(final, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print(f'selected {len(final)} candidates from {len(by_file)} files -> {args.out}')


def build(args):
    cands = json.loads(Path(args.candidates).read_text(encoding='utf-8'))
    SHADOW_DIR.mkdir(parents=True, exist_ok=True)
    BENCH_DIR.mkdir(parents=True, exist_ok=True)
    by_file = {}
    for c in cands:
        by_file.setdefault(c['source_file'], []).append(c)
    built = 0
    for src_rel, group in by_file.items():
        src = MATHLIB / src_rel
        lines = src.read_text(encoding='utf-8').splitlines(keepends=True)
        # map line numbers for targets; insert private before theorem keyword
        for c in group:
            idx = c['source_line'] - 1
            line = lines[idx]
            m = re.match(r'^(\s*)(theorem|lemma)(\s+)', line)
            if not m:
                raise RuntimeError(f'cannot mark private for {src_rel}:{c["source_line"]}: {line!r}')
            lines[idx] = m.group(1) + 'private ' + m.group(2) + m.group(3) + line[m.end():]
            # write bench file
            bench_lines = ['import MaithRepr.Basic', f"import {c['shadow_module']}", '', 'open MaithRepr.R', '']
            ctx = c['context'].split('\n')[1:]  # drop source comment
            bench_lines.extend(l for l in ctx if l.strip())
            bench_lines.append('')
            bench_lines.append(c['statement'] + ' := by')
            bench_lines.append('  sorry')
            for ns in reversed(c['namespaces']):
                bench_lines.append(f'end {ns}')
            bench_lines.append('')
            bpath = ROOT / c['bench_file']
            bpath.write_text('\n'.join(bench_lines), encoding='utf-8')
        # Re-export every source import publicly so the bench module sees the same
        # imported environment as the source module. The target theorem stays private.
        content = ''.join(lines)
        content = re.sub(r'^(?:private\s+|public\s+)?import\s+', 'public import ', content, flags=re.M)
        spath = ROOT / group[0]['shadow_file']
        spath.write_text(content, encoding='utf-8')
        built += 1
    print(f'wrote {built} shadow modules and {len(cands)} bench files')


def run_lean(args: list[str], timeout: int = 300):
    env = os.environ.copy()
    env['PATH'] = str(Path.home() / '.elan' / 'bin') + ':' + env.get('PATH', '')
    t0 = time.time()
    try:
        p = subprocess.run(['lake', 'env', 'lean'] + args, cwd=ROOT, env=env,
                           capture_output=True, text=True, timeout=timeout)
        return p.returncode, (p.stdout or '') + (p.stderr or ''), time.time() - t0
    except subprocess.TimeoutExpired:
        return None, f'timeout after {timeout}s', time.time() - t0


def compile_shadows(args):
    data = json.loads(Path(args.candidates).read_text(encoding='utf-8'))
    cands = data['lemmas'] if isinstance(data, dict) else data
    uniq = {}
    for c in cands:
        uniq[c['shadow_file']] = c['shadow_module']
    build_dir = ROOT / '.lake' / 'build' / 'lib' / 'lean'
    todo = list(uniq)
    if args.only:
        only = set(args.only)
        todo = [p for p in todo if any(c['id'] in only for c in cands if c['shadow_file'] == p)]
    results = {}

    def work(shadow_file):
        mod = uniq[shadow_file]
        out_dir = build_dir / Path(shadow_file).parent
        out_dir.mkdir(parents=True, exist_ok=True)
        olean = build_dir / Path(shadow_file).with_suffix('.olean')
        rc, out, dt = run_lean(['-o', str(olean), shadow_file], timeout=args.timeout)
        return shadow_file, rc, out, dt

    t0 = time.time()
    with cf.ThreadPoolExecutor(max_workers=args.jobs) as ex:
        futs = {ex.submit(work, sf): sf for sf in todo}
        ok = 0
        for i, fut in enumerate(cf.as_completed(futs), 1):
            sf, rc, out, dt = fut.result()
            results[sf] = {'ok': rc == 0, 'returncode': rc, 'output': out[-3000:], 'seconds': round(dt, 2)}
            if rc == 0:
                ok += 1
            else:
                print(f'FAIL shadow {sf} rc={rc}\n{out[-800:]}', flush=True)
            if i % 25 == 0 or i == len(todo):
                print(f'shadows {i}/{len(todo)} ok={ok} elapsed={time.time()-t0:.1f}s', flush=True)
    STATE.parent.mkdir(parents=True, exist_ok=True)
    prior = json.loads(STATE.read_text(encoding='utf-8')) if STATE.exists() else {}
    prior.setdefault('shadow_compile', {}).update(results)
    STATE.write_text(json.dumps(prior, indent=2), encoding='utf-8')
    print(f'shadow compile done: {sum(1 for v in results.values() if v["ok"])}/{len(results)} ok in {time.time()-t0:.1f}s')
    return 0 if all(v['ok'] for v in results.values()) else 1


def compile_benches(args):
    """Compile each bench file with `sorry` as-is; also catch broken statements/contexts."""
    data = json.loads(Path(args.candidates).read_text(encoding='utf-8'))
    cands = data['lemmas'] if isinstance(data, dict) else data
    if args.only:
        only = set(args.only)
        cands = [c for c in cands if c['id'] in only]
    state = json.loads(STATE.read_text(encoding='utf-8')) if STATE.exists() else {}
    shadow_state = state.get('shadow_compile', {})

    def work(c):
        if not shadow_state.get(c['shadow_file'], {}).get('ok'):
            return c['id'], False, 'shadow not compiled'
        # compile a temporary copy with proof check? bench with sorry is enough for statement context
        tmp = ROOT / 'MaithRepr' / f'Mid2BenchTmp_{c["id"]}_{os.getpid()}.lean'
        text = (ROOT / c['bench_file']).read_text(encoding='utf-8')
        tmp.write_text(text, encoding='utf-8')
        try:
            rc, out, dt = run_lean([str(tmp)], timeout=args.timeout)
        finally:
            try:
                tmp.unlink()
            except FileNotFoundError:
                pass
        return c['id'], rc == 0, out[-2000:]

    t0 = time.time()
    ok = 0
    res = {}
    with cf.ThreadPoolExecutor(max_workers=args.jobs) as ex:
        futs = [ex.submit(work, c) for c in cands]
        for i, fut in enumerate(cf.as_completed(futs), 1):
            cid, good, out = fut.result()
            res[cid] = {'ok': good, 'output': out if not good else ''}
            if good:
                ok += 1
            if i % 25 == 0 or i == len(cands):
                print(f'benches {i}/{len(cands)} ok={ok} elapsed={time.time()-t0:.1f}s', flush=True)
    state.setdefault('bench_compile', {}).update(res)
    STATE.write_text(json.dumps(state, indent=2), encoding='utf-8')
    print(f'bench compile done: {ok}/{len(cands)} ok')
    return 0


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('scan')
    s.add_argument('--min-lines', type=int, default=5)
    s.add_argument('--max-lines', type=int, default=9)
    s.add_argument('--max-source-lines', type=int, default=500)
    s.add_argument('--max-candidates', type=int, default=2000)
    s.add_argument('--per-file', type=int, default=0)
    s.add_argument('--seed', type=int, default=20261222)
    s.add_argument('--out', type=Path, default=OUT_CANDIDATES)
    s.add_argument('--simple-tactics', action='store_true')
    s.add_argument('--source-prefix', nargs='*', default=None)
    s.set_defaults(func=scan)
    b = sub.add_parser('build')
    b.add_argument('--candidates', type=Path, default=OUT_CANDIDATES)
    b.set_defaults(func=build)
    c = sub.add_parser('compile-shadows')
    c.add_argument('--candidates', type=Path, default=OUT_CANDIDATES)
    c.add_argument('--jobs', type=int, default=4)
    c.add_argument('--timeout', type=int, default=300)
    c.add_argument('--only', nargs='*', default=None)
    c.set_defaults(func=compile_shadows)
    bc = sub.add_parser('compile-benches')
    bc.add_argument('--candidates', type=Path, default=OUT_CANDIDATES)
    bc.add_argument('--jobs', type=int, default=4)
    bc.add_argument('--timeout', type=int, default=300)
    bc.add_argument('--only', nargs='*', default=None)
    bc.set_defaults(func=compile_benches)
    args = ap.parse_args()
    raise SystemExit(args.func(args))


if __name__ == '__main__':
    sys.exit(main())
