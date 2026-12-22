#!/usr/bin/env python3
"""Replay failed attempts from older layer runs under the fixed layer wiring.

No model calls. Reads saved attempts from runs/model-test-mid2, runs/model-test-mid,
and runs/model-test-hard (layer conditions only), re-validates each failed attempt
with the rule it was originally scored under, and compiles it again with
`import MaithRepr.Basic` and `open MaithRepr.R` in scope.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import model_test as mt  # noqa: E402

RUN_SCOPE = [
    ('model-test-mid2', ('C', 'C2')),
    ('model-test-mid', ('C', 'C2')),
    ('model-test-hard', ('C',)),
]
OUT_DIR = ROOT / 'runs' / 'model-test-replay'
LAKE_LEAN = str(Path.home() / '.elan' / 'bin') + ':/usr/local/bin:/usr/bin:/bin'

_tmp_lock = threading.Lock()
_tmp_n = 0


def classify_output(output: str | None, returncode: int | None = None,
                   timed_out: bool = False) -> str:
    text = output or ''
    low = text.lower()
    if timed_out or 'timed out' in low:
        return 'timeout'
    if text.startswith('harness error:') or 'harness error:' in low:
        return 'harness error'
    if ('environment already contains' in low or 'already declared' in low or
            'duplicate declaration' in low or 'unknown module' in low or
            re.search(r'error: import .* failed', low)):
        return 'import or declaration conflict'
    if 'unknown tactic' in low:
        return 'unavailable tactic'
    if 'unknown identifier' in low or 'unknown constant' in low or 'unknown namespace' in low:
        return 'missing or renamed lemma/identifier'
    if 'invalidfield' in low or 'environment does not contain' in low:
        return 'missing or renamed lemma/identifier'
    if re.search(r'unexpected identifier|unexpected token|syntax error|error: expected command|'
                 r'error: expected term', low):
        return 'syntax or parse error'
    if 'unsolved goals' in low or 'made no progress' in low or 'could not prove the goal' in low:
        return 'goal-shape error'
    if re.search(r"error: tactic .* failed|error: type mismatch|error: application type mismatch|"
                 r"error: invalid 'rw'|error: rw failed|error: simp failed|"
                 r'error: equation compiler failed|function expected at|'
                 r'invalid [^\n]*notation', low):
        return 'goal-shape error'
    if 'error' in low:
        return 'other compile error'
    if returncode == 0:
        return 'compiles'
    return 'other compile error'


def old_attempt_category(att: dict) -> str:
    if att.get('validation_errors'):
        return 'rule rejection: ' + att['validation_errors'][0]
    comp = att.get('compile') or {}
    if comp.get('compile_attempted'):
        return classify_output(att.get('checker_error') or comp.get('compiler_output'),
                               comp.get('compiler_returncode'))
    return 'not compiled'


def compile_one(lemma: dict, proof: str, timeout: int = 180) -> dict:
    global _tmp_n
    try:
        check_text = mt.make_check_file(lemma, proof, include_layer=True)
    except Exception as exc:
        return {
            'compile_attempted': False,
            'compile_success': False,
            'compiler_returncode': None,
            'compiler_output': f'harness error: {type(exc).__name__}: {exc}',
            'timed_out': False,
            'check_file': None,
        }
    with _tmp_lock:
        _tmp_n += 1
        n = _tmp_n
    fd, path = tempfile.mkstemp(prefix=f'replay_{os.getpid()}_{n}_', suffix='.lean', dir='/tmp')
    os.close(fd)
    Path(path).write_text(check_text, encoding='utf-8')
    env = os.environ.copy()
    env['PATH'] = LAKE_LEAN + ':' + env.get('PATH', '')
    t0 = time.time()
    timed_out = False
    try:
        proc = subprocess.run(['lake', 'env', 'lean', path], cwd=ROOT, env=env,
                              capture_output=True, text=True, timeout=timeout)
        out = (proc.stdout or '') + (proc.stderr or '')
        rc = proc.returncode
    except subprocess.TimeoutExpired:
        out = f'lake env lean timed out after {timeout}s'
        rc = None
        timed_out = True
    except Exception as exc:
        out = f'harness error: {type(exc).__name__}: {exc}'
        rc = None
    finally:
        try:
            os.unlink(path)
        except FileNotFoundError:
            pass
    return {
        'compile_attempted': True,
        'compile_success': rc == 0 and not timed_out,
        'compiler_returncode': rc,
        'compiler_output': out,
        'timed_out': timed_out,
        'build_ms': int((time.time() - t0) * 1000),
        'check_file': check_text,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--jobs', type=int, default=4)
    ap.add_argument('--timeout', type=int, default=180)
    args = ap.parse_args()
    records = []
    before = {}
    t0 = time.time()
    for run, conds in RUN_SCOPE:
        raw = json.loads((ROOT / 'runs' / run / 'raw-results.json').read_text(encoding='utf-8'))
        spec = raw['spec']
        lemmas = {l['id']: l for l in spec['lemmas']}
        for cond in conds:
            items = [x for x in raw['items'] if x['condition'] == cond]
            before[(run, cond)] = {
                'items': len(items),
                'items_success': sum(1 for x in items if x['final_success']),
                'attempts': sum(len(x['attempts']) for x in items),
                'failed_attempts': sum(1 for x in items for a in x['attempts'] if not a['success']),
                'failed_layer_attempts': sum(
                    1 for x in items for a in x['attempts']
                    if not a['success'] and a.get('proof_info', {}).get('used_layer')
                ),
            }
            for item in items:
                lemma = lemmas[item['lemma']]
                for att in item['attempts']:
                    if att.get('success'):
                        continue
                    records.append({
                        'run': run,
                        'condition': cond,
                        'lemma': item['lemma'],
                        'phase': att['phase'],
                        'proof': att.get('proof'),
                        'old_validation_errors': att.get('validation_errors', []),
                        'old_category': old_attempt_category(att),
                        'old_error': att.get('checker_error') or (att.get('compile') or {}).get('compiler_output') or
                                     '; '.join(att.get('validation_errors', [])),
                        'old_used_layer': att.get('proof_info', {}).get('used_layer', []),
                        '_lemma': lemma,
                        '_spec': spec,
                        '_item_final_success_before': item['final_success'],
                    })
    print(f'replaying {len(records)} failed attempts, jobs={args.jobs}', flush=True)

    def work(rec):
        proof = rec['proof']
        spec = rec.pop('_spec')
        lemma = rec.pop('_lemma')
        validation_errors = mt.validate_proof(proof, rec['condition'], spec) if proof is not None else ['No proof body was found in the reply.']
        rec['new_validation_errors'] = validation_errors
        if validation_errors:
            rec.update({
                'compile_attempted': False,
                'compiles_now': False,
                'new_category': 'rule rejection: ' + validation_errors[0],
                'new_error': validation_errors[0],
                'check_file': None,
                'constructs_in_proof': sorted(set(mt.LAYER_RE.findall(mt.strip_comments(proof)))) if proof else [],
                'verdict': 'real model error (rule violation)',
            })
            return rec
        comp = compile_one(lemma, proof, timeout=args.timeout)
        rec.update({
            'compile_attempted': comp['compile_attempted'],
            'compiles_now': comp['compile_success'],
            'new_category': classify_output(comp['compiler_output'], comp['compiler_returncode'],
                                            comp.get('timed_out', False)),
            'new_error': comp['compiler_output'],
            'compiler_returncode': comp['compiler_returncode'],
            'build_ms': comp.get('build_ms', 0),
            'check_file': comp.get('check_file'),
        })
        constructs = sorted(set(mt.LAYER_RE.findall(mt.strip_comments(proof))))
        rec['constructs_in_proof'] = constructs
        if comp['compile_success']:
            rec['verdict'] = 'checker or gate defect (compiles now)'
        elif rec['new_category'] in ('harness error', 'timeout', 'import or declaration conflict'):
            rec['verdict'] = 'checker or gate defect (import conflict)'
        else:
            rec['verdict'] = 'real model error'
        return rec

    done = []
    with cf.ThreadPoolExecutor(max_workers=args.jobs) as ex:
        futs = {ex.submit(work, rec): rec for rec in records}
        for i, fut in enumerate(cf.as_completed(futs), 1):
            rec = fut.result()
            done.append(rec)
            print(f"[{i}/{len(records)}] {rec['run']} {rec['lemma']}-{rec['condition']} {rec['phase']}: "
                  f"now={'OK' if rec['compiles_now'] else rec['new_category']} "
                  f"({rec.get('build_ms', 0)}ms, {time.time()-t0:.0f}s)", flush=True)

    order = {(run, cond): i for i, (run, cond) in enumerate(before)}
    phase_order = {'initial': 0, 'repair': 1}
    done.sort(key=lambda r: (order[(r['run'], r['condition'])], r['lemma'], phase_order.get(r['phase'], 9)))
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    payload = {
        'generated_at': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
        'note': 'Post-hoc replay of saved failed attempts. No model calls. Does not change MID2/MID3/MID4 scores.',
        'runs': [r for r, _ in RUN_SCOPE],
        'before': {f'{run}:{cond}': v for (run, cond), v in before.items()},
        'attempts': done,
    }
    (OUT_DIR / 'raw-replay.json').write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding='utf-8')
    print('wrote', OUT_DIR / 'raw-replay.json', flush=True)


if __name__ == '__main__':
    raise SystemExit(main())
