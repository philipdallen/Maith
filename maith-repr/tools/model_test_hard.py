#!/usr/bin/env python3
"""Run the hard-bench model test or its screening phase.

Phases:
  screen  run condition A on all candidates, select the first 20 failures
  final   run A/B/C on the selected hard bench from tools/model_test_hard_prompts.json

Uses the same prompts, model client, validator, repair loop, and Lean checker
as tools/model_test.py.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import model_test as mt  # noqa: E402

BASE_SPEC = ROOT / 'tools' / 'model_test_prompts.json'
CANDIDATES = ROOT / 'tools' / 'model_test_hard_candidates.json'
FINAL_SPEC = ROOT / 'tools' / 'model_test_hard_prompts.json'


def make_screening_spec() -> dict:
    base = json.loads(BASE_SPEC.read_text(encoding='utf-8'))
    candidates = json.loads(CANDIDATES.read_text(encoding='utf-8'))
    spec = dict(base)
    spec['lemmas'] = candidates
    spec['phase'] = 'screen'
    return spec


def run_phase(phase: str, resume: bool, only: list[str] | None, conditions: list[str] | None) -> int:
    if phase == 'screen':
        spec = make_screening_spec()
        out_dir = ROOT / 'runs' / 'model-test-hard' / 'screening'
        conds = ['A']
        lemmas = spec['lemmas']
    else:
        spec = json.loads(FINAL_SPEC.read_text(encoding='utf-8'))
        out_dir = ROOT / 'runs' / 'model-test-hard'
        conds = ['A', 'B', 'C']
        lemmas = spec['lemmas']
    if conditions:
        conds = [c for c in conds if c in set(conditions)]
    if only:
        lemmas = [x for x in lemmas if x['id'] in set(only)]

    mt.OUT_DIR = out_dir
    mt.ITEMS_DIR = out_dir / 'items'
    mt.TMP_MODULE = ROOT / 'MaithRepr' / 'ModelTestCheck.lean'
    out_dir.mkdir(parents=True, exist_ok=True)
    mt.ITEMS_DIR.mkdir(parents=True, exist_ok=True)

    prior = {}
    if resume and mt.ITEMS_DIR.exists():
        for p in sorted(mt.ITEMS_DIR.glob('*.json')):
            try:
                it = json.loads(p.read_text(encoding='utf-8'))
                prior[(it['lemma'], it['condition'])] = it
            except Exception:
                pass
    items: list[dict] = []
    for lemma in spec['lemmas']:
        for cond in ['A', 'B', 'C']:
            key = (lemma['id'], cond)
            if key in prior:
                items.append(prior[key])

    todo = [(lemma, cond) for lemma in lemmas for cond in conds
            if (lemma['id'], cond) not in prior]
    print(f'{phase}: {len(todo)} conversations to run ({len(items)} already present)', flush=True)
    client = mt.ModelClient(spec) if todo else None
    call_counter = [0]
    for idx, (lemma, cond) in enumerate(todo, 1):
        t0 = time.time()
        print(f'[{idx}/{len(todo)}] {lemma["id"]} {cond} ...', end=' ', flush=True)
        item = mt.run_item(client, spec, lemma, cond, call_counter)
        items.append(item)
        order = {(l['id'], c): i for i, (l, c) in enumerate(
            (l, c) for l in spec['lemmas'] for c in ['A', 'B', 'C'])}
        items.sort(key=lambda x: order[(x['lemma'], x['condition'])])
        mt.write_progress_outputs(items, spec)
        print(
            f"one-shot={'OK' if item['one_shot_success'] else 'FAIL'} "
            f"repair={'fixed' if item['repair_fixed'] else ('tried' if item['repair_attempted'] else 'none')} "
            f"chars={item['accepted_proof_chars']} cap={item['cap_hit']} ({time.time()-t0:.1f}s)",
            flush=True,
        )
    # Final write over all items, including resumed ones. For screening, include
    # only condition-A items in the per-condition table; keep raw all conditions present.
    mt.write_progress_outputs(items, spec)
    summary = mt.build_summary(items, spec)

    if phase == 'screen':
        a_items = [x for x in items if x['condition'] == 'A']
        failures = [x for x in a_items if not x['final_success']]
        successes = [x for x in a_items if x['final_success']]
        selected = [x['lemma'] for x in failures[:20]]
        rest = [x['lemma'] for x in failures[20:]]
        selection = {
            'n_candidates': len(spec['lemmas']),
            'n_failures': len(failures),
            'n_selected': len(selected),
            'selected': selected,
            'extra_failures_after_first_20': rest,
            'screen_successes': [x['lemma'] for x in successes],
            'failure_order_fixed_by_candidate_id': True,
        }
        (out_dir / 'selection.json').write_text(json.dumps(selection, indent=2), encoding='utf-8')
        lines = [
            '# Hard-bench screening summary (condition A)',
            '',
            f"Candidates: {selection['n_candidates']}. Failed screening: {selection['n_failures']}. "
            f"Selected first 20 failures: {selection['n_selected']}.",
            '',
            '| id | source theorem | one-shot | fixed by repair | final | edits | accepted chars | cap hit |',
            '|---|---|---|---|---|---:|---:|---|',
        ]
        for lemma in spec['lemmas']:
            it = next((x for x in a_items if x['lemma'] == lemma['id']), None)
            if not it:
                continue
            yes = lambda v: 'yes' if v else 'no'
            chars = it['accepted_proof_chars'] if it['accepted_proof_chars'] is not None else '—'
            lines.append(
                f"| {lemma['id']} | {lemma['origin_name']} | {yes(it['one_shot_success'])} | "
                f"{yes(it['repair_fixed'])} | {yes(it['final_success'])} | {it['edit_count']} | "
                f"{chars} | {yes(it['cap_hit'])} |"
            )
        lines += ['', 'Selected for hard bench (first 20 failures in fixed id order): ' + ', '.join(selected)]
        if rest:
            lines += ['', 'Extra failures after the first 20: ' + ', '.join(rest)]
        lines.append('')
        (out_dir / 'screening-summary.md').write_text('\n'.join(lines), encoding='utf-8')
        print('screen selection:', json.dumps(selection, ensure_ascii=False), flush=True)
    print('done:', json.dumps(summary['per_condition'], ensure_ascii=False), flush=True)
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--phase', choices=['screen', 'final'], required=True)
    ap.add_argument('--resume', action='store_true')
    ap.add_argument('--only', nargs='*', default=None)
    ap.add_argument('--conditions', nargs='*', default=None)
    args = ap.parse_args()
    return run_phase(args.phase, args.resume, args.only, args.conditions)


if __name__ == '__main__':
    raise SystemExit(main())
