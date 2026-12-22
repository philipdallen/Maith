#!/usr/bin/env python3
"""Large-pool middle-band screening and final A/B/C/C2 model test."""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import os
import re
import statistics
import subprocess
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import model_test as mt  # noqa: E402

BASE_SPEC = ROOT / 'tools' / 'model_test_hard_prompts.json'
CANDIDATES = ROOT / 'tools' / 'model_test_mid2_candidates.json'
FINAL_SPEC = ROOT / 'tools' / 'model_test_mid2_prompts.json'
OUT_ROOT = ROOT / 'runs' / 'model-test-mid2'
COND_ORDER = ['A', 'B', 'C', 'C2', 'D']
CHEAT_SHEET = ("One-line cheat sheet (five MaithRepr constructs): "
               "`steps [h1, ← h2, h3]` (rewrite chain), "
               "`calc_block | h1 | h2` (vertical rewrite chain), "
               "`close_from [h1, h2, lemma]` (close from named facts), "
               "`unfold_norm [d1, d2]` (unfold and simplify), "
               "`finish [h1, h2]` (try a fixed battery of closers).")


def render_initial_prompt(lemma: dict, condition: str, spec: dict) -> str:
    c = spec['conditions'][condition]
    parts = [
        spec['common_rules'], '', 'Lean context:', '```lean', lemma['context'], '```', '',
        'Theorem statement:', '```lean', lemma['statement'], '  <your proof body goes here>', '```', '',
        c['rules'],
    ]
    if c.get('include_cheat_sheet'):
        parts += ['', spec['cheat_sheet']]
    if c.get('include_plain_style'):
        parts += ['', spec['plain_style_reference']]
    if c.get('include_layer_reference'):
        parts += ['', spec['layer_reference']]
    parts += ['', 'Return only one fenced `lean` code block containing the proof body (the lines after `:= by`).']
    return '\n'.join(parts)


def make_spec(phase: str, candidates_path: Path | None = None):
    base = json.loads(BASE_SPEC.read_text(encoding='utf-8'))
    spec = dict(base)
    spec['date'] = '2026-12-22'
    spec['phase'] = phase
    spec['cheat_sheet'] = CHEAT_SHEET
    conds = dict(base['conditions'])
    c2 = dict(conds['C'])
    c2['name'] = 'representation layer + one-line cheat sheet'
    c2['include_cheat_sheet'] = True
    conds['C2'] = c2
    spec['conditions'] = conds
    if phase == 'screen':
        spec['lemmas'] = json.loads(Path(candidates_path or CANDIDATES).read_text(encoding='utf-8'))
    else:
        spec['lemmas'] = json.loads(FINAL_SPEC.read_text(encoding='utf-8'))['lemmas']
    return spec


def run_lean_file(tmp_path: Path, timeout: int = 180):
    env = os.environ.copy()
    env['PATH'] = str(Path.home() / '.elan' / 'bin') + ':' + env.get('PATH', '')
    t0 = time.time()
    try:
        p = subprocess.run(['lake', 'env', 'lean', str(tmp_path)], cwd=ROOT, env=env,
                           capture_output=True, text=True, timeout=timeout)
        return p.returncode, (p.stdout or '') + (p.stderr or ''), int((time.time() - t0) * 1000)
    except subprocess.TimeoutExpired:
        return None, f'lake env lean timed out after {timeout}s', int((time.time() - t0) * 1000)


_tmp_counter = 0
_tmp_lock = threading.Lock()


def compile_proof(lemma: dict, proof: str, timeout: int = 180, condition: str | None = None) -> dict:
    global _tmp_counter
    try:
        check_text = mt.make_check_file(lemma, proof, include_layer=condition in ('C', 'C2', 'D'))
        tmp_dir = ROOT / 'MaithRepr' / 'Mid2Tmp'
        tmp_dir.mkdir(parents=True, exist_ok=True)
        with _tmp_lock:
            _tmp_counter += 1
            n = _tmp_counter
        tmp = tmp_dir / f'chk_{os.getpid()}_{n}.lean'
        tmp.write_text(check_text, encoding='utf-8')
        try:
            rc, out, ms = run_lean_file(tmp, timeout)
        finally:
            try:
                tmp.unlink()
            except FileNotFoundError:
                pass
        return {
            'compile_attempted': True,
            'compile_success': rc == 0,
            'compiler_returncode': rc,
            'compiler_output': out,
            'build_ms': ms,
            'check_file': check_text,
        }
    except Exception as exc:
        return {
            'compile_attempted': True,
            'compile_success': False,
            'compiler_returncode': None,
            'compiler_output': f'harness error: {type(exc).__name__}: {exc}',
            'build_ms': 0,
            'check_file': None,
        }


_tls = threading.local()


def get_client(spec: dict):
    if not hasattr(_tls, 'client'):
        _tls.client = mt.ModelClient(spec)
    return _tls.client


def run_attempt(client, spec, lemma, condition, messages, phase, call_counter):
    call_counter[0] += 1
    reply = client.complete(messages, {'lemma': lemma['id'], 'condition': condition, 'phase': phase})
    call_record = {
        'call_index': call_counter[0],
        'lemma': lemma['id'],
        'condition': condition,
        'phase': phase,
        'started_at': mt.now_iso(),
        'request': {
            'model': spec['model'],
            'max_tokens': spec['max_tokens_per_call'],
            'temperature': spec['temperature'],
            'reasoning_effort': spec['reasoning_effort'],
        },
        'messages': messages,
        **reply,
        'cap_hit': reply.get('finish_reason') == 'length',
        'charged_cost_usd': 0.0,
    }
    proof = mt.extract_proof(reply['content'])
    validation_errors = mt.validate_proof(proof, condition, spec)
    proof_info = mt.inspect_proof(proof) if proof else {'chars': 0, 'lines': 0, 'names': 0, 'used_layer': [], 'used_shortcuts': []}
    compile_result = {'compile_attempted': False, 'compile_success': False, 'compiler_returncode': None,
                      'compiler_output': '', 'build_ms': 0, 'check_file': None}
    if not validation_errors and proof is not None:
        compile_result = compile_proof(lemma, proof, condition=condition)
    success = bool(reply.get('ok') and proof is not None and not validation_errors and compile_result.get('compile_success'))
    error_text = ('\n'.join(validation_errors) if validation_errors
                  else mt.clean_compiler_error(compile_result.get('compiler_output', '')))
    attempt_record = {
        'phase': phase,
        'call_index': call_counter[0],
        'reply': reply['content'],
        'api_error': reply.get('api_error'),
        'finish_reason': reply.get('finish_reason'),
        'cap_hit': reply.get('finish_reason') == 'length',
        'proof': proof,
        'proof_info': proof_info,
        'validation_errors': validation_errors,
        'compile': compile_result,
        'success': success,
        'checker_error': error_text,
    }
    return attempt_record, call_record, messages + [{'role': 'assistant', 'content': reply['content']}]


def run_item(spec, lemma, condition):
    client = get_client(spec)
    call_counter = [0]
    user_prompt = render_initial_prompt(lemma, condition, spec)
    system_prompt = spec['system_prompt']
    messages = [{'role': 'system', 'content': system_prompt}, {'role': 'user', 'content': user_prompt}]
    calls, attempts = [], []
    initial, call, messages = run_attempt(client, spec, lemma, condition, messages, 'initial', call_counter)
    calls.append(call)
    attempts.append(initial)
    repair = None
    if not initial['success'] and not initial.get('api_error') and spec['max_repair_rounds'] > 0:
        repair_prompt = mt.render_repair_prompt(initial['checker_error'] or initial['api_error'] or 'unknown checker error', spec)
        messages.append({'role': 'user', 'content': repair_prompt})
        repair, call2, messages = run_attempt(client, spec, lemma, condition, messages, 'repair', call_counter)
        calls.append(call2)
        attempts.append(repair)
    one_shot = initial['success']
    repair_attempted = repair is not None
    repair_fixed = bool(repair_attempted and repair['success'] and not one_shot)
    final_success = bool(one_shot or repair_fixed)
    accepted = initial if one_shot else (repair if repair_fixed else None)
    final_attempt = repair if repair_attempted else initial
    accepted_chars = accepted['proof_info']['chars'] if accepted else None
    final_chars = final_attempt['proof_info']['chars'] if final_attempt.get('proof') else None
    used_layer = sorted(set(initial['proof_info']['used_layer'] + (repair['proof_info']['used_layer'] if repair else [])))
    cap_hit = any(a['cap_hit'] for a in attempts)
    return {
        'lemma': lemma['id'],
        'group': lemma.get('group'),
        'file': lemma['file'],
        'statement': lemma['statement'],
        'condition': condition,
        'condition_name': spec['conditions'][condition]['name'],
        'initial_prompt': user_prompt,
        'initial_prompt_sha256': mt.sha256_text(system_prompt + '\n---\n' + user_prompt),
        'one_shot_success': one_shot,
        'repair_attempted': repair_attempted,
        'repair_fixed': repair_fixed,
        'final_success': final_success,
        'edit_count': 1 if repair_attempted else 0,
        'accepted_phase': 'initial' if one_shot else ('repair' if repair_fixed else None),
        'accepted_proof': accepted['proof'] if accepted else None,
        'accepted_proof_chars': accepted_chars,
        'final_proof': final_attempt.get('proof'),
        'final_proof_chars': final_chars,
        'used_layer': used_layer,
        'cap_hit': cap_hit,
        'attempts': attempts,
        'calls': calls,
        'finished_at': mt.now_iso(),
    }


def median_or_none(vals):
    vals = [v for v in vals if v is not None]
    if not vals:
        return None
    m = statistics.median(vals)
    return int(m) if float(m).is_integer() else m


def build_summary(items, spec, cond_order):
    per_condition = {}
    for cond in cond_order:
        rows = [x for x in items if x['condition'] == cond]
        accepted = [x['accepted_proof_chars'] for x in rows if x['final_success']]
        per_condition[cond] = {
            'n': len(rows),
            'one_shot_success': sum(1 for x in rows if x['one_shot_success']),
            'repair_attempted': sum(1 for x in rows if x['repair_attempted']),
            'repair_fixed': sum(1 for x in rows if x['repair_fixed']),
            'final_success': sum(1 for x in rows if x['final_success']),
            'failed_lemmas': [x['lemma'] for x in rows if not x['final_success']],
            'cap_hits': [x['lemma'] for x in rows if x['cap_hit']],
            'median_edits': median_or_none([x['edit_count'] for x in rows]),
            'total_edits': sum(x['edit_count'] for x in rows),
            'median_accepted_chars': median_or_none(accepted),
            'accepted_chars_n': len(accepted),
            'accepted_chars': {x['lemma']: x['accepted_proof_chars'] for x in rows},
        }
    total_calls = sum(len(x['calls']) for x in items)
    total_prompt = sum((c.get('usage') or {}).get('prompt_tokens', 0) for x in items for c in x['calls'])
    total_completion = sum((c.get('usage') or {}).get('completion_tokens', 0) for x in items for c in x['calls'])
    total_tokens = sum((c.get('usage') or {}).get('total_tokens', 0) for x in items for c in x['calls'])
    cap_hits = [{'lemma': x['lemma'], 'condition': x['condition'], 'phase': a['phase']}
                for x in items for a in x['attempts'] if a['cap_hit']]
    api_errors = [{'lemma': x['lemma'], 'condition': x['condition'], 'phase': a['phase'], 'error': a['api_error']}
                  for x in items for a in x['attempts'] if a.get('api_error')]
    return {
        'n_items': len(items), 'total_calls': total_calls,
        'total_prompt_tokens': total_prompt, 'total_completion_tokens': total_completion,
        'total_tokens': total_tokens, 'charged_cost_usd': 0.0,
        'per_condition': per_condition, 'cap_hits': cap_hits, 'api_errors': api_errors,
    }


def render_summary_md(items, summary, spec, cond_order):
    lines = ['# Maith Lean-layer model test (mid-band v2) — summary', '']
    lines.append(f"Date: {spec['date']}. Model: `{spec['profile_model']}` (free managed profile).")
    lines.append(f"Settings: temperature={spec['temperature']}, reasoning_effort=`{spec['reasoning_effort']}`, max_tokens={spec['max_tokens_per_call']}, max repair rounds={spec['max_repair_rounds']}.")
    lines += ['', '## Per condition', '', '| condition | n | one-shot success | fixed by repair | final success | median edits | total edits | median accepted chars | cap hits |', '|---|---:|---:|---:|---:|---:|---:|---:|---:|']
    for cond in cond_order:
        s = summary['per_condition'][cond]
        lines.append(f"| {cond} ({s['n']}) | {s['n']} | {s['one_shot_success']}/{s['n']} | {s['repair_fixed']}/{s['n']} | {s['final_success']}/{s['n']} | {s['median_edits']} | {s['total_edits']} | {s['median_accepted_chars']} | {len(s['cap_hits'])} |")
    lines.append('')
    lines.append(f"Total calls: {summary['total_calls']}. Tokens: input {summary['total_prompt_tokens']}, output {summary['total_completion_tokens']}, total {summary['total_tokens']}. Charged cost: USD {summary['charged_cost_usd']:.2f}.")
    if summary['cap_hits']:
        lines += ['', 'Cap hits: ' + ', '.join(f"{h['lemma']}-{h['condition']}-{h['phase']}" for h in summary['cap_hits'])]
    if summary['api_errors']:
        lines += ['', 'API errors: ' + '; '.join(f"{h['lemma']}-{h['condition']}-{h['phase']}: {h['error']}" for h in summary['api_errors'])]
    lines += ['', '## Per lemma', '', '| lemma | condition | one-shot | fixed by repair | final | edits | accepted chars | cap hit | layer constructs |', '|---|---|---|---|---|---:|---:|---|---|']
    for lemma in spec['lemmas']:
        lid = lemma['id']
        for cond in cond_order:
            item = next((x for x in items if x['lemma'] == lid and x['condition'] == cond), None)
            if item is None:
                continue
            layer = ', '.join(item['used_layer']) if item['used_layer'] else '—'
            chars = item['accepted_proof_chars'] if item['accepted_proof_chars'] is not None else '—'
            yes = lambda v: 'yes' if v else 'no'
            lines.append(f"| {lid} | {cond} | {yes(item['one_shot_success'])} | {yes(item['repair_fixed'])} | {yes(item['final_success'])} | {item['edit_count']} | {chars} | {yes(item['cap_hit'])} | {layer} |")
    lines.append('')
    lines.append('`accepted chars` is the character count of the compiled proof body. A dash means no proof compiled.')
    lines.append('')
    return '\n'.join(lines)


def write_outputs(out_dir: Path, items, spec, cond_order, phase):
    items_dir = out_dir / 'items'
    items_dir.mkdir(parents=True, exist_ok=True)
    for item in items:
        (items_dir / f"{item['lemma']}-{item['condition']}.json").write_text(json.dumps(item, indent=2, ensure_ascii=False), encoding='utf-8')
    summary = build_summary(items, spec, cond_order)
    raw = {'generated_at': mt.now_iso(), 'spec': spec, 'summary': summary, 'items': items}
    (out_dir / 'raw-results.json').write_text(json.dumps(raw, indent=2, ensure_ascii=False), encoding='utf-8')
    (out_dir / 'summary.md').write_text(render_summary_md(items, summary, spec, cond_order), encoding='utf-8')
    prompts = [{'lemma': it['lemma'], 'condition': it['condition'], 'initial_prompt': it['initial_prompt'], 'initial_prompt_sha256': it['initial_prompt_sha256']} for it in items]
    (out_dir / 'prompts.json').write_text(json.dumps(prompts, indent=2, ensure_ascii=False), encoding='utf-8')
    with (out_dir / 'calls.jsonl').open('w', encoding='utf-8') as f:
        for item in items:
            for call in item['calls']:
                f.write(json.dumps(call, ensure_ascii=False) + '\n')
    with (out_dir / 'replies.jsonl').open('w', encoding='utf-8') as f:
        for item in items:
            for attempt in item['attempts']:
                f.write(json.dumps({'lemma': item['lemma'], 'condition': item['condition'], 'phase': attempt['phase'], 'reply': attempt['reply'], 'proof': attempt['proof'], 'success': attempt['success'], 'finish_reason': attempt['finish_reason']}, ensure_ascii=False) + '\n')
    if phase == 'screen':
        rows = [x for x in items if x['condition'] == 'A']
        succ = [x for x in rows if x['final_success']]
        screen = {
            'n_candidates': len(spec['lemmas']), 'n_screened': len(rows), 'n_successes': len(succ),
            'n_failures': len(rows) - len(succ), 'successes': [x['lemma'] for x in succ],
            'failures': [x['lemma'] for x in rows if not x['final_success']],
            'one_shot': sum(1 for x in rows if x['one_shot_success']),
            'fixed_by_repair': sum(1 for x in rows if x['repair_fixed']),
        }
        (out_dir / 'screen-summary.json').write_text(json.dumps(screen, indent=2), encoding='utf-8')
        by_id = {l['id']: l for l in spec['lemmas']}
        lines = ['# Mid-band v2 screening summary (condition A)', '',
                 f"Candidates: {screen['n_candidates']}. Screened: {screen['n_screened']}. One-shot: {screen['one_shot']}. Fixed by repair: {screen['fixed_by_repair']}. Final passes: {screen['n_successes']}.",
                 '', '| id | source theorem | one-shot | fixed by repair | final | edits | accepted chars |', '|---|---|---|---|---|---:|---:|']
        yes = lambda v: 'yes' if v else 'no'
        for x in rows:
            chars = x['accepted_proof_chars'] if x['accepted_proof_chars'] is not None else '—'
            lines.append(f"| {x['lemma']} | {by_id[x['lemma']]['origin_name']} | {yes(x['one_shot_success'])} | {yes(x['repair_fixed'])} | {yes(x['final_success'])} | {x['edit_count']} | {chars} |")
        (out_dir / 'screening-summary.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    return summary


def run_phase(phase, candidates_path, resume, only, conditions, jobs, limit, out_root=None):
    spec = make_spec(phase, candidates_path)
    global OUT_ROOT
    if out_root:
        OUT_ROOT = Path(out_root)
    out_dir = OUT_ROOT / 'screening' if phase == 'screen' else OUT_ROOT
    conds = ['A'] if phase == 'screen' else COND_ORDER
    if conditions:
        conds = [c for c in conds if c in set(conditions)]
    lemmas = spec['lemmas']
    if only:
        lemmas = [l for l in lemmas if l['id'] in set(only)]
    prior = {}
    items_dir = out_dir / 'items'
    if resume and items_dir.exists():
        for p in sorted(items_dir.glob('*.json')):
            try:
                it = json.loads(p.read_text(encoding='utf-8'))
                prior[(it['lemma'], it['condition'])] = it
            except Exception:
                pass
    todo = [(l, c) for l in lemmas for c in conds if (l['id'], c) not in prior]
    if limit:
        todo = todo[:limit]
    print(f'{phase}: {len(todo)} conversations to run ({len(prior)} already present), jobs={jobs}', flush=True)
    done_items = []
    t0 = time.time()

    def work(pair):
        lemma, cond = pair
        it = run_item(spec, lemma, cond)
        (out_dir / 'items').mkdir(parents=True, exist_ok=True)
        (out_dir / 'items' / f"{lemma['id']}-{cond}.json").write_text(json.dumps(it, indent=2, ensure_ascii=False), encoding='utf-8')
        return it

    with cf.ThreadPoolExecutor(max_workers=jobs) as ex:
        futs = {ex.submit(work, pair): pair for pair in todo}
        for i, fut in enumerate(cf.as_completed(futs), 1):
            pair = futs[fut]
            try:
                it = fut.result()
                done_items.append(it)
                print(f"[{i}/{len(todo)}] {it['lemma']} {it['condition']} one={'OK' if it['one_shot_success'] else 'FAIL'} repair={'fixed' if it['repair_fixed'] else ('tried' if it['repair_attempted'] else 'none')} chars={it['accepted_proof_chars']} cap={it['cap_hit']} ({time.time()-t0:.1f}s)", flush=True)
            except Exception as exc:
                print(f'ERROR {pair}: {type(exc).__name__}: {exc}', flush=True)
    # load all items from disk (including prior) in canonical order
    all_items = []
    for l in spec['lemmas']:
        for c in conds:
            p = out_dir / 'items' / f"{l['id']}-{c}.json"
            if p.exists():
                all_items.append(json.loads(p.read_text(encoding='utf-8')))
    # renumber calls/attempts sequentially
    n = 0
    for it in all_items:
        for call, att in zip(it['calls'], it['attempts']):
            n += 1
            call['call_index'] = n
            att['call_index'] = n
    summary = write_outputs(out_dir, all_items, spec, conds, phase)
    print('done:', json.dumps(summary['per_condition'], ensure_ascii=False), flush=True)
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--phase', choices=['screen', 'final'], required=True)
    ap.add_argument('--candidates', type=Path, default=CANDIDATES)
    ap.add_argument('--resume', action='store_true')
    ap.add_argument('--only', nargs='*', default=None)
    ap.add_argument('--conditions', nargs='*', default=None)
    ap.add_argument('--jobs', type=int, default=4)
    ap.add_argument('--limit', type=int, default=0)
    ap.add_argument('--out-root', type=Path, default=None)
    args = ap.parse_args()
    return run_phase(args.phase, args.candidates, args.resume, args.only, args.conditions, args.jobs, args.limit, args.out_root)


if __name__ == '__main__':
    raise SystemExit(main())
