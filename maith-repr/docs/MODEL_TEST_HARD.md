# Maith hard-bench model test — 2026-12-21

## Goal and setup

This is the second model test. The first 20-lemma bench was too easy: the model wrote short plain proofs and ignored the layer. This test builds a harder bench from real Maith-source theorems, screens it with condition A, then compares A, B, and C on the failures.

Setup is the same as the first test: reused OpenHands thread `fcc07fe51acd475b99e3993250e77971`; free built-in model `openhands/deepseek-v4.1-flash` (`deepseek-v4.1-flash` on the proxy); `temperature: 0`; `reasoning_effort: "none"`; `max_tokens: 1024` per call; one repair round; charged cost USD 0.00. No push; `Maith-ref` was not modified.

The MaithRepr layer is unchanged: `close_from` still does not search the library and does not do `intro`. The character metric is unchanged (`tools/measure.py`: strip leading whitespace per line, join with newlines). Identifier-length caveat: this is a raw character count, not a token count, and it is not length-normalised for identifier names.

## Candidate construction and screening method

`Maith-ref` stores its corpus as manifests, not as a large theorem file. I took declarations listed in `Maith-ref/datasets/train_manifest.json` and `eval_manifest.json`, read their real Mathlib source, and found 42 theorem/lemma candidates with proofs of 3 or more lines. I selected 32: all 28 with 4 or more proof lines plus four 3-line candidates. They come from eight Mathlib source modules:

- `Mathlib.Algebra.Group.Subgroup.Basic`
- `Mathlib.Algebra.Module.Basic`
- `Mathlib.Algebra.Ring.GeomSum`
- `Mathlib.Data.Int.Basic`
- `Mathlib.Data.Nat.Basic`
- `Mathlib.Order.Basic`
- `Mathlib.Order.Lattice`
- `Mathlib.Order.LatticeIntervals`

For each candidate I captured the statement, its variables/opens, and its source module imports. The original proof is kept apart in `runs/model-test-hard/reference-proofs.json`; the bench files contain only theorem statements with `sorry` placeholders that the checker replaces during a run.

To stop a model from calling the original Mathlib theorem by name, I copied the eight source modules to `MaithRepr/HardSrc/` and marked all 32 candidate declarations `private`. The private declarations keep their original proofs so the shadow modules stay sound and the rest of each module still builds; the bench and model prompt never show those proofs. The import edges between the eight shadow modules are redirected to the local copies. The shadow modules build successfully. One test-side side effect: later proofs in a shadow module can still use earlier private declarations, but a copied reference proof for h06, h12, and h27 cannot call the now-private h05, h09, and h26 outside that module. All 32 original source blocks compile in the shadow modules.

Screening used condition A exactly as before (plain Lean, `exact?`/`aesop` allowed, no layer constructs, no `sorry`/`admit`/`axiom`) with one initial attempt and one repair. I screened all 32 candidates. `28` failed; the hard bench keeps the first 20 failures in fixed candidate-id order: `h01, h02, h03, h04, h05, h06, h07, h08, h09, h10, h11, h12, h13, h14, h15, h16, h19, h20, h21, h22`. Extra failures after the first 20 are `h23, h24, h25, h26, h27, h28, h31, h32`; the 4 screening passes are `h17, h18, h29, h30`. Full screening data are in `runs/model-test-hard/screening/`.

Screening condition-A totals: 4/32 one-shot, 0 repaired, 4/32 final; 60 calls; 47,484 tokens; 0 cap hits; USD 0.00 charged.

## Hard-bench results

The hard bench is the 20 selected failures, tested with A (plain, shortcuts allowed), B (plain, no `exact?`/`aesop`), and C (MaithRepr layer offered). Each condition got 20 initial attempts plus 20 repair attempts.

| condition | n | one-shot | after repair | final | median edits | total edits | median accepted chars | median final chars | accepted layer used | cap hits |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 20 | 0/20 | 0/20 | 0/20 | 1 | 20 | — | 133.5 | 0/20 | 0 |
| B | 20 | 0/20 | 0/20 | 0/20 | 1 | 20 | — | 138 | 0/20 | 0 |
| C | 20 | 0/20 | 0/20 | 0/20 | 1 | 20 | — | 124 | 0/20 | 1 |

Total final-run usage: 120 calls; input tokens 91,132; output tokens 20,276; total tokens 111,408; charged cost USD 0.00; no API errors. One cap hit: h05 in condition C (`finish_reason = length`).

### Condition C: layer used vs plain Lean

- Accepted C proofs: 0/20 used a layer construct; 0/20 accepted plain Lean proofs (no C proof compiled at all).
- C first attempts: 0/20 used any layer construct; 20/20 wrote plain Lean.
- All C attempts (initial + repair): 0/40 used any layer construct; 40/40 wrote plain Lean.
- Per-theorem C layer use: 0/20 items used a layer construct in at least one attempt; 20/20 never used one.

So the C split on the hard bench is: **used layer 0, wrote plain Lean 20/20** (by item, and 40/40 by attempt). Even with the layer reference in the prompt, the model never emitted `steps`, `calc_block`, `close_from`, `unfold_norm`, or `finish`.

### Per-theorem table

| id | source theorem | A 1-shot | A final | A edits | A chars | A layer | B 1-shot | B final | B edits | B chars | B layer | C 1-shot | C final | C edits | C chars | C layer |
|---|---|---|---|---:|---:|---:|---|---|---:|---:|---:|---|---|---:|---:|---:|
| h01 | Subgroup.normalizer_le_normalizer_closure | no | no | 1 | — | 0 | no | no | 1 | — | 0 | no | no | 1 | — | 0 |
| h02 | Subgroup.le_set_normalizer_iff | no | no | 1 | — | 0 | no | no | 1 | — | 0 | no | no | 1 | — | 0 |
| h03 | Subgroup.le_normalizer_iff | no | no | 1 | — | 0 | no | no | 1 | — | 0 | no | no | 1 | — | 0 |
| h04 | Subgroup.le_normalizer_closure_iff | no | no | 1 | — | 0 | no | no | 1 | — | 0 | no | no | 1 | — | 0 |
| h05 | Subgroup.le_normalizer_map | no | no | 1 | — | 0 | no | no | 1 | — | 0 | no | no | 1 | — | 0 |
| h06 | Subgroup.comap_normalizer_eq_of_le_range | no | no | 1 | — | 0 | no | no | 1 | — | 0 | no | no | 1 | — | 0 |
| h07 | Group.mem_conjugatesOfSet_iff | no | no | 1 | — | 0 | no | no | 1 | — | 0 | no | no | 1 | — | 0 |
| h08 | Group.conjugates_subset_normal | no | no | 1 | — | 0 | no | no | 1 | — | 0 | no | no | 1 | — | 0 |
| h09 | Subgroup.normalClosure_le_normal | no | no | 1 | — | 0 | no | no | 1 | — | 0 | no | no | 1 | — | 0 |
| h10 | Subgroup.map_equiv_normalizer_eq | no | no | 1 | — | 0 | no | no | 1 | — | 0 | no | no | 1 | — | 0 |
| h11 | MonoidHom.liftOfRightInverseAux_comp_apply | no | no | 1 | — | 0 | no | no | 1 | — | 0 | no | no | 1 | — | 0 |
| h12 | Subgroup.map_normalClosure | no | no | 1 | — | 0 | no | no | 1 | — | 0 | no | no | 1 | — | 0 |
| h13 | Subgroup.inf_subgroupOf_inf_normal_of_right | no | no | 1 | — | 0 | no | no | 1 | — | 0 | no | no | 1 | — | 0 |
| h14 | Subgroup.inf_subgroupOf_inf_normal_of_left | no | no | 1 | — | 0 | no | no | 1 | — | 0 | no | no | 1 | — | 0 |
| h15 | Subgroup.normal_iInf_normal | no | no | 1 | — | 0 | no | no | 1 | — | 0 | no | no | 1 | — | 0 |
| h16 | Subgroup.commute_of_normal_of_disjoint | no | no | 1 | — | 0 | no | no | 1 | — | 0 | no | no | 1 | — | 0 |
| h19 | Nat.sub_dvd_pow_sub_pow | no | no | 1 | — | 0 | no | no | 1 | — | 0 | no | no | 1 | — | 0 |
| h20 | Int.strongRec_of_ge | no | no | 1 | — | 0 | no | no | 1 | — | 0 | no | no | 1 | — | 0 |
| h21 | Int.pow_right_injective | no | no | 1 | — | 0 | no | no | 1 | — | 0 | no | no | 1 | — | 0 |
| h22 | Nat.leRecOn_injective | no | no | 1 | — | 0 | no | no | 1 | — | 0 | no | no | 1 | — | 0 |

`chars` is the accepted proof character count; `—` means no proof was accepted. `layer` is the number of distinct MaithRepr layer constructs seen in the item’s attempts (0 for every item and condition here). All A/B/C accepted-character cells are empty because no proof compiled. Every item got one repair attempt under every condition, so edits are 1 per item and 20 per condition.

### What the model did
- On the hard bench the model’s proofs were mostly plausible partial tactic scripts, but they did not close the goals. Common failures were failed rewrites, wrong or missing lemma names, missing `intro` binders, and unfinished induction/calc steps.
- The repair round never fixed a proof: 0/28 screening repairs and 0/20 repairs per final condition. Some repairs repeated the initial proof or only changed a small part of a still-failing script.
- In condition A, three attempts were rejected by the checker for using `sorry` (h10 initial + repair, h16 initial), before compiling.
- In condition C the model wrote plain Lean in every attempt and never called a layer construct. It did use ordinary `rw`, `intro`, `induction`, `simp`, and occasional local `have` steps. The layer did not change the outcome on this bench because the model did not try it.
- The original proofs for the selected hard bench are 3–12 lines each (h02, h03, and h07 have 3; h20 has 11; h16 has 12) and use Mathlib facts that the free model did not reconstruct reliably without library search.

## What is needed from Phil
The layer has not yet been given a fair hard-bench test because condition C never used it. To test the layer itself on this bench, I need either (a) a stronger/free model that will actually follow the layer instruction, or (b) a follow-up run that requires at least one layer construct in C, or a small demonstration that the layer helps on a proof where the model already has the right facts. I do not need more tokens or a paid key for the current model; I mainly need a decision on whether to force layer use or try a different model.

## Files
- `MaithRepr/HardBench/` — 20 selected theorem statements, with checker placeholders
- `MaithRepr/HardSrc/` — local shadow copies of the eight Mathlib modules, candidate declarations private
- `runs/model-test-hard/reference-proofs.json` — original proofs kept apart from the bench
- `runs/model-test-hard/screening/` — screening raw results, summary, selection
- `runs/model-test-hard/` — final A/B/C raw results and summary
- `tools/model_test_hard.py`, `tools/model_test_hard_candidates.json`, `tools/model_test_hard_prompts.json` — runner and frozen specs
