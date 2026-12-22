#!/usr/bin/env python3
"""Run the middle-band bench model test or its screening phase.

Phases:
  screen  run condition A on all candidates in tools/model_test_mid_candidates.json
  final   run A/B/C/C2 on the selected bench in tools/model_test_mid_prompts.json

Uses the same model client, validator, repair loop, and Lean checker as
tools/model_test.py. C2 is condition C with a one-line cheat sheet of the five
MaithRepr construct names and shapes in the prompt.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import model_test as mt  # noqa: E402

BASE_SPEC = ROOT / 'tools' / 'model_test_hard_prompts.json'
CANDIDATES = ROOT / 'tools' / 'model_test_mid_candidates.json'
FINAL_SPEC = ROOT / 'tools' / 'model_test_mid_prompts.json'
COND_ORDER = ['A', 'B', 'C', 'C2']

CHEAT_SHEET = ("One-line cheat sheet (five MaithRepr constructs): "
               "`steps [h1, ← h2, h3]` (rewrite chain), "
               "`calc_block | h1 | h2` (vertical rewrite chain), "
               "`close_from [h1, h2, lemma]` (close from named facts), "
               "`unfold_norm [d1, d2]` (unfold and simplify), "
               "`finish [h1, h2]` (try a fixed battery of closers).")


def render_initial_prompt(lemma: dict, condition: str, spec: dict) -> str:
    c = spec['conditions'][condition]
    parts = [
        spec['common_rules'],
        '',
        'Lean context:',
        '```lean',
        lemma['context'],
        '```',
        '',
        'Theorem statement:',
        '```lean',
        lemma['statement'],
        '  <your proof body goes here>',
        '```',
        '',
        c['rules'],
    ]
    if c.get('include_cheat_sheet'):
        parts += ['', spec['cheat_sheet']]
    if c.get('include_plain_style'):
        parts += ['', spec['plain_style_reference']]
    if c.get('include_layer_reference'):
        parts += ['', spec['layer_reference']]
    parts += [
        '',
        'Return only one fenced `lean` code block containing the proof body (the lines after `:= by`).',
    ]
    return '\n'.join(parts)


def make_spec(phase: str) -> dict:
    base = json.loads(BASE_SPEC.read_text(encoding='utf-8'))
    spec = dict(base)
    spec['date'] = '2026-12-22'
    spec['phase'] = phase
    spec['cheat_sheet'] = CHEAT_SHEET
    conds = dict(base['conditions'])
    c2 = dict(conds['C'])
    c2['name'] = 'representation layer + one-line cheat sheet'
    c2['include_cheat_sheet'] = True
    # keep full layer reference as well; C2 adds the one-line cheat sheet
    conds['C2'] = c2
    spec['conditions'] = conds
    if phase == 'screen':
        spec['lemmas'] = json.loads(CANDIDATES.read_text(encoding='utf-8'))
    else:
        spec['lemmas'] = json.loads(FINAL_SPEC.read_text(encoding='utf-8'))['lemmas']
    return spec


def run_phase(phase: str, resume: bool, only: list[str] | None, conditions: list[str] | None, shard_index: int = 0, shard_count: int = 1) -> int:
    spec = make_spec(phase)
    if phase == 'screen':
        out_dir = ROOT / 'runs' / 'model-test-mid' / 'screening'
        conds = ['A']
    else:
        out_dir = ROOT / 'runs' / 'model-test-mid'
        conds = COND_ORDER
    if conditions:
        conds = [c for c in conds if c in set(conditions)]
    lemmas = spec['lemmas']
    if only:
        lemmas = [x for x in lemmas if x['id'] in set(only)]

    mt.COND_ORDER = COND_ORDER
    mt.render_initial_prompt = render_initial_prompt
    mt.OUT_DIR = out_dir
    mt.ITEMS_DIR = out_dir / 'items'
    unique = '' if shard_count == 1 else f'_{os.getpid()}'
    mt.TMP_MODULE = ROOT / 'MaithRepr' / f'ModelTestCheck{unique}.lean'
    mt.TMP_MODULE_NAME = f'MaithRepr.ModelTestCheck{unique}'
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
    order_conds = COND_ORDER if phase == 'final' else ['A']
    for lemma in spec['lemmas']:
        for cond in order_conds:
            key = (lemma['id'], cond)
            if key in prior:
                items.append(prior[key])

    todo = [(lemma, cond) for lemma in lemmas for cond in conds
            if (lemma['id'], cond) not in prior]
    if shard_count > 1:
        todo = [x for i, x in enumerate(todo) if i % shard_count == shard_index]
    print(f'{phase}: {len(todo)} conversations to run ({len(items)} already present)', flush=True)
    client = mt.ModelClient(spec) if todo else None
    call_counter = [0]
    for idx, (lemma, cond) in enumerate(todo, 1):
        t0 = time.time()
        print(f'[{idx}/{len(todo)}] {lemma["id"]} {cond} ...', end=' ', flush=True)
        item = mt.run_item(client, spec, lemma, cond, call_counter)
        items.append(item)
        order = {(l['id'], c): i for i, (l, c) in enumerate(
            (l, c) for l in spec['lemmas'] for c in order_conds)}
        items.sort(key=lambda x: order.get((x['lemma'], x['condition']), 999999))
        mt.write_progress_outputs(items, spec)
        print(
            f"one-shot={'OK' if item['one_shot_success'] else 'FAIL'} "
            f"repair={'fixed' if item['repair_fixed'] else ('tried' if item['repair_attempted'] else 'none')} "
            f"chars={item['accepted_proof_chars']} cap={item['cap_hit']} ({time.time()-t0:.1f}s)",
            flush=True,
        )
    mt.write_progress_outputs(items, spec)
    summary = mt.build_summary(items, spec)

    if phase == 'screen':
        a_items = [x for x in items if x['condition'] == 'A']
        failures = [x for x in a_items if not x['final_success']]
        successes = [x for x in a_items if x['final_success']]
        screen = {
            'n_candidates': len(spec['lemmas']),
            'n_successes': len(successes),
            'n_failures': len(failures),
            'successes': [x['lemma'] for x in successes],
            'failures': [x['lemma'] for x in failures],
            'one_shot': sum(1 for x in a_items if x['one_shot_success']),
            'fixed_by_repair': sum(1 for x in a_items if x['repair_fixed']),
        }
        (out_dir / 'screen-summary.json').write_text(json.dumps(screen, indent=2), encoding='utf-8')
        lines = [
            '# Middle-band screening summary (condition A)',
            '',
            f"Candidates: {screen['n_candidates']}. One-shot: {screen['one_shot']}. "
            f"Fixed by repair: {screen['fixed_by_repair']}. Final passes: {screen['n_successes']}.",
            '',
            '| id | source theorem | one-shot | fixed by repair | final | edits | accepted chars |',
            '|---|---|---|---|---|---:|---:|',
        ]
        by_id = {l['id']: l for l in spec['lemmas']}
        for x in a_items:
            yes = lambda v: 'yes' if v else 'no'
            chars = x['accepted_proof_chars'] if x['accepted_proof_chars'] is not None else '—'
            lines.append(
                f"| {x['lemma']} | {by_id[x['lemma']]['origin_name']} | {yes(x['one_shot_success'])} | "
                f"{yes(x['repair_fixed'])} | {yes(x['final_success'])} | {x['edit_count']} | {chars} |"
            )
        (out_dir / 'screening-summary.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
        print('screen summary:', json.dumps(screen), flush=True)
    print('done:', json.dumps(summary['per_condition'], ensure_ascii=False), flush=True)
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--phase', choices=['screen', 'final'], required=True)
    ap.add_argument('--resume', action='store_true')
    ap.add_argument('--only', nargs='*', default=None)
    ap.add_argument('--conditions', nargs='*', default=None)
    ap.add_argument('--shard-index', type=int, default=0)
    ap.add_argument('--shard-count', type=int, default=1)
    args = ap.parse_args()
    return run_phase(args.phase, args.resume, args.only, args.conditions, args.shard_index, args.shard_count)


if __name__ == '__main__':
    raise SystemExit(main())
