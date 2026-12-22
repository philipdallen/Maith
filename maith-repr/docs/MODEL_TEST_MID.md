# Middle-band model test

Date: 2026-12-22. Model: built-in free `deepseek-v4.1-flash` (`openhands/deepseek-v4.1-flash`,
wire name `deepseek-v4.1-flash`), `max_tokens` 1024, `reasoning_effort: none`, charged cost $0.00.
Each item gets one initial attempt and at most one repair round. The MaithRepr layer (`close_from`,
`steps`, `calc_block`, `unfold_norm`, `finish`) is used unchanged and has no library search inside it.

## Bench construction and screening

Candidate pool: real Mathlib theorem/lemma declarations with tactic proofs of 10 to 14
non-comment proof lines that use named lemmas. Original shadow modules copy the source module and
make the target declaration private, so the original theorem name cannot be called from the bench.
Shadow validation was the acceptance check; an early fast batch check that imported all of Mathlib
gave many false positives and was discarded.

- Candidates screened: 492 (c/e/g/f batches). Detail: `runs/model-test-mid/screening/`.
- Shadow-verified plain-Lean screening successes: 2 (`c48` = `List.find?_eq_head?_dropWhile_not`,
  `f097` = `MvPolynomial.eval₂_mul_monomial`).
- Kept: 20 lemmas (`m01` to `m20`); dropped: 472. Full candidate kept/dropped record:
  `runs/model-test-mid/selection.json`. Reference proofs are kept apart in
  `runs/model-test-mid/reference-proofs.json`.
- The screening target (plain success about one third to two thirds) was not reached. The free model
  solves only a small fraction of genuine shadowed 10 to 14 line Mathlib proofs. The selected 20 keep
  `m04` (`f097`), the one shadow-verified screening pass that stayed in the bench, plus 19 other
  screened real lemmas of the same length band.

Final bench modules: `MaithRepr/MidFinalSrc/` (shadow sources) and `MaithRepr/MidFinalBench/`
(20 target statements `m01_plain` to `m20_plain`). Prompt spec:
`tools/model_test_mid_prompts.json`; runner: `tools/model_test_mid.py`.

## Final results

| condition | n | one-shot | fixed by repair | final | median edits | total edits | accepted chars | median accepted chars |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| A: plain, shortcuts allowed | 20 | 0/20 | 2/20 | 2/20 | 1 | 20 | m04=72, m07=67 | 69.5 |
| B: plain, no shortcuts (`exact?`, `aesop` banned) | 20 | 0/20 | 1/20 | 1/20 | 1 | 20 | m13=6 | 6 |
| C: MaithRepr layer | 20 | 0/20 | 0/20 | 0/20 | 1 | 20 | none | — |
| C2: layer + one-line cheat sheet of five construct names/shapes | 20 | 0/20 | 0/20 | 0/20 | 1 | 20 | none | — |

A passes: `m04` (`eval₂_mul_monomial`, repaired, 72 chars) and `m07` (`map_mod_divByMonic`, repaired,
67 chars). B pass: `m13` (`zpow_le_of_le`, repaired, 6 chars). Cap hits: C `m12`, `m13`; C2 `m12`.
All conditions had 20 repair attempts (one per item). Per-item records:
`runs/model-test-mid/items/`.

## Layer-used split (C and C2)

| condition | items that used a layer construct | items that wrote plain only | items with no proof body | attempts with layer construct | attempts plain |
|---|---:|---:|---:|---:|---:|
| C | 1/20 | 19/20 | 0/20 | 2/40 | 38/40 |
| C2 | 0/20 | 20/20 | 0/20 | 0/40 | 40/40 |

In C, only `m17` (`finish_v`) used layer constructs: initial attempt used `finish` and `unfold_norm`,
repair attempt used `finish`; neither compiled. No accepted proof used a layer construct in C or C2.
In C2, the one-line cheat sheet did not make the model emit any of the five constructs in this band.

## Model behavior

The model usually fails on missing or renamed lemmas, unavailable tactics (for example `omega`,
`linarith`, `ring` when the shadow module does not import that tactic), and small goal-shape errors.
Repair fixes a few short definitional or rewrite steps (A: 2, B: 1) but not longer induction proofs.
The 20-lemma bench is still below the intended middle band on this free model: A one-shot 0/20,
after repair 2/20 (10%), B 1/20, C/C2 0/20.

## Files

- `runs/model-test-mid/raw-results.json`, `summary.md`, `prompts.json`, `calls.jsonl`, `replies.jsonl`
- `runs/model-test-mid/items/` (80 final item records)
- `runs/model-test-mid/screening/` (492 screening items and summaries)
- `runs/model-test-mid/selection.json` (kept/dropped candidates)
- `runs/model-test-mid/reference-proofs.json` (reference proofs, separate from prompts)
- `tools/model_test_mid.py`, `tools/model_test_mid_candidates.json`, `tools/model_test_mid_prompts.json`
- `MaithRepr/MidFinalSrc/`, `MaithRepr/MidFinalBench/`
