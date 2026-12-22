#!/usr/bin/env python3
"""Choose 20 middle-band items from the screened pool and write final modules."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import mid2_prepare as prep  # noqa: E402

MATHLIB = prep.MATHLIB
CAND = ROOT / 'tools' / 'model_test_mid2_candidates.json'
READY = ROOT / 'tools' / 'model_test_mid2_ready.json'
SCREEN_ITEMS = ROOT / 'runs' / 'model-test-mid2' / 'screening' / 'items'
FINAL_SRC = ROOT / 'MaithRepr' / 'Mid2FinalSrc'
FINAL_BENCH = ROOT / 'MaithRepr' / 'Mid2FinalBench'
PROMPTS = ROOT / 'tools' / 'model_test_mid2_prompts.json'
SELECTION = ROOT / 'runs' / 'model-test-mid2' / 'selection.json'
REFS = ROOT / 'runs' / 'model-test-mid2' / 'reference-proofs.json'


def extract_reference_proof(c: dict) -> str:
    lines = (MATHLIB / c['source_file']).read_text(encoding='utf-8').splitlines()
    i = c['source_line'] - 1
    j = i
    while j < len(lines) and ':= by' not in lines[j]:
        j += 1
    pos = lines[j].find(':= by')
    body = []
    tail = lines[j][pos + 5:].strip()
    if tail:
        body.append(tail)
    k = j + 1
    while k < len(lines):
        ln = lines[k]
        if ln.strip() and not ln[0].isspace():
            break
        body.append(ln.rstrip())
        k += 1
    return '\n'.join(body).strip('\n')


def spread_indices(n: int, k: int):
    if n <= k:
        return list(range(n))
    return sorted(set(round(i * (n - 1) / (k - 1)) for i in range(k)))


def main():
    cands = json.loads(CAND.read_text(encoding='utf-8'))
    ready_ids = {c['id'] for c in json.loads(READY.read_text(encoding='utf-8'))}
    cand_by_id = {c['id']: c for c in cands}
    items = {}
    for p in SCREEN_ITEMS.glob('*-A.json'):
        it = json.loads(p.read_text(encoding='utf-8'))
        items[it['lemma']] = it
    successes = sorted([cid for cid in items if items[cid]['final_success']])
    failures = sorted([cid for cid in items if not items[cid]['final_success']])
    # choose 10 successes and 10 failures, all from different source files
    def pick(pool, k, used):
        chosen = []
        avail = [cid for cid in pool if cand_by_id[cid]['source_file'] not in used]
        idxs = spread_indices(len(avail), k)
        for idx in idxs:
            cid = avail[idx]
            if cid not in chosen:
                chosen.append(cid)
                used.add(cand_by_id[cid]['source_file'])
        return chosen
    used_files = set()
    s_pick = pick(successes, 10, used_files)
    f_pick = pick(failures, 10, used_files)
    if len(s_pick) < 10 or len(f_pick) < 10:
        raise SystemExit(f'not enough candidates: success picks {len(s_pick)}, fail picks {len(f_pick)}')
    # interleave deterministic: success, failure, ...
    selected_ids = []
    for i in range(10):
        selected_ids.append(s_pick[i])
        selected_ids.append(f_pick[i])
    selected = [cand_by_id[cid] for cid in selected_ids]
    FINAL_SRC.mkdir(parents=True, exist_ok=True)
    FINAL_BENCH.mkdir(parents=True, exist_ok=True)
    # clear old final dirs (only files we own)
    for d in (FINAL_SRC, FINAL_BENCH):
        for p in d.glob('*.lean'):
            p.unlink()
    # base names unique by source file
    used_base = {}
    for c in selected:
        base = c['source_file'][:-5].replace('/', '')
        base = base.replace('Mathlib', '', 1) if base.startswith('Mathlib') else base
        if base in used_base and used_base[base] != c['source_file']:
            base += '_' + c['id']
        used_base[base] = c['source_file']
        c['_base'] = base
    # write final shadow module per source file (one target per file chosen)
    for c in selected:
        src_lines = (MATHLIB / c['source_file']).read_text(encoding='utf-8').splitlines(keepends=True)
        idx = c['source_line'] - 1
        m = re.match(r'^(\s*)(theorem|lemma)(\s+)', src_lines[idx])
        if not m:
            raise RuntimeError(f'bad target line for {c["id"]}: {src_lines[idx]!r}')
        src_lines[idx] = m.group(1) + 'private ' + m.group(2) + m.group(3) + src_lines[idx][m.end():]
        content = ''.join(src_lines)
        content = re.sub(r'^(?:private\s+|public\s+)?import\s+', 'public import ', content, flags=re.M)
        shadow_rel = f'MaithRepr/Mid2FinalSrc/{c["_base"]}.lean'
        # These three source modules are also imported by the layer tactic imports.
        # Keep their shadow files empty so imports do not collide; their original
        # target names are blocked in generated check files instead.
        conflict_sources = {
            'Mathlib/Data/Option/Basic.lean',
            'Mathlib/Algebra/Ring/Parity.lean',
            'Mathlib/Algebra/Order/IsBotOne.lean',
        }
        if c['source_file'] in conflict_sources:
            content = '/- declarations are provided by the layer import; target name is blocked in check files -/\n'
        (ROOT / shadow_rel).write_text(content, encoding='utf-8')
        c['shadow_file'] = shadow_rel
        c['shadow_module'] = f'MaithRepr.Mid2FinalSrc.{c["_base"]}'
        c['oracle_reference_available'] = True
    # write final bench files and prompts
    lemmas = []
    refs = []
    for n, c in enumerate(selected, 1):
        mid = f'm{n:02d}'
        old_id = c['id']
        stmt = c['statement'].replace(f'theorem {old_id}_plain', f'theorem {mid}_plain')
        bench_rel = f'MaithRepr/Mid2FinalBench/{c["_base"]}_{mid}.lean'
        bench_lines = ['import MaithRepr.Basic', f"import {c['shadow_module']}", '', 'open MaithRepr.R', '']
        ctx = c['context'].split('\n')[1:]
        bench_lines.extend(l for l in ctx if l.strip())
        bench_lines.append('')
        bench_lines.append(stmt + ' := by')
        bench_lines.append('  sorry')
        for ns in reversed(c['namespaces']):
            bench_lines.append(f'end {ns}')
        bench_lines.append('')
        (ROOT / bench_rel).write_text('\n'.join(bench_lines), encoding='utf-8')
        lemma = {
            'id': mid,
            'original_candidate_id': old_id,
            'candidate_number': n,
            'origin_name': c['origin_name'],
            'group': c['group'],
            'module': c['module'],
            'source_file': c['source_file'],
            'source_line': c['source_line'],
            'proof_lines': c['proof_lines'],
            'context': c['context'],
            'statement': stmt,
            'file': bench_rel,
            'bench_file': bench_rel,
            'shadow_file': c['shadow_file'],
            'shadow_module': c['shadow_module'],
            'screened_plain_success': items[old_id]['final_success'],
        }
        lemmas.append(lemma)
        refs.append({
            'id': mid,
            'original_candidate_id': old_id,
            'origin_name': c['origin_name'],
            'source_file': c['source_file'],
            'source_line': c['source_line'],
            'reference_proof': extract_reference_proof(c),
        })
    PROMPTS.write_text(json.dumps({'date': '2026-12-22', 'phase': 'final', 'lemmas': lemmas}, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    REFS.write_text(json.dumps(refs, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    # selection record
    kept_ids = set(selected_ids)
    screened = len(items)
    passed = sum(1 for it in items.values() if it['final_success'])
    kept_records = []
    for lemma in lemmas:
        c = cand_by_id[lemma['original_candidate_id']]
        kept_records.append({
            'id': lemma['id'],
            'candidate_id': c['id'],
            'origin_name': c['origin_name'],
            'source_file': c['source_file'],
            'source_line': c['source_line'],
            'proof_lines': c['proof_lines'],
            'screened_plain_success': lemma['screened_plain_success'],
        })
    dropped = []
    for c in cands:
        status = 'kept' if c['id'] in kept_ids else 'dropped'
        rec = {
            'id': c['id'],
            'status': status,
            'origin_name': c['origin_name'],
            'source_file': c['source_file'],
            'source_line': c['source_line'],
            'proof_lines': c['proof_lines'],
            'prepared': c['id'] in ready_ids,
        }
        if c['id'] in items:
            rec['screened_plain_success'] = bool(items[c['id']]['final_success'])
            rec['one_shot_success'] = bool(items[c['id']]['one_shot_success'])
            rec['repair_fixed'] = bool(items[c['id']]['repair_fixed'])
        dropped.append(rec)
    selection = {
        'date': '2026-12-22',
        'pool': {
            'declarations_selected_from_mathlib_scan': len(cands),
            'source_files': len({c['source_file'] for c in cands}),
            'prepared_shadow_and_bench': len(ready_ids),
            'screened': screened,
            'screening_successes': passed,
            'screening_failures': screened - passed,
            'screening_success_rate': round(passed / screened, 4) if screened else None,
            'target_band': [1/3, 2/3],
            'in_target_band': bool(screened and (1/3 <= passed / screened <= 2/3)),
        },
        'kept': kept_records,
        'dropped': dropped,
    }
    SELECTION.write_text(json.dumps(selection, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print('kept', len(lemmas), 'screening success', passed, '/', screened, f'({passed/screened:.1%})' if screened else '')
    for l in lemmas:
        print(l['id'], l['original_candidate_id'], l['screened_plain_success'], l['origin_name'], l['source_file'])


if __name__ == '__main__':
    main()
