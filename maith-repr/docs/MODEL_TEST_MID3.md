# Middle-band model test, third attempt (mid3)

Date: 2026-12-22. Model: built-in free `deepseek-v4.1-flash` (`openhands/deepseek-v4.1-flash`,
wire name `deepseek-v4.1-flash`), `max_tokens` 1024, `reasoning_effort: none`, charged cost USD 0.00.
Each item gets one initial attempt and at most one repair round. The MaithRepr layer constructs
(`close_from`, `steps`, `calc_block`, `unfold_norm`, `finish`) are unchanged; `close_from` has no
library search inside it and no `intro`.

This run fixes the layer-wiring defect found by `docs/LAYER_USAGE.md`. Conditions A and B were not
rerun and remain exactly as reported in `docs/MODEL_TEST_MID2.md` (A 9/20, B 7/20). Only C and C2 were
rerun on the same 20 lemmas with the same cap, model, settings, and one repair round.

## Layer wiring fix

- Bench files `MaithRepr/Mid2FinalBench/*.lean` now contain `import MaithRepr.Basic` and
  `open MaithRepr.R`. `tools/mid2_prepare.py` and `tools/mid2_finalize.py` generate the same header.
- The checker `tools/model_test.py` (`make_check_file`, `include_layer=True`) ensures generated check
  files for conditions C and C2 contain `import MaithRepr.Basic` and `open MaithRepr.R`.
  `tools/model_test_mid2.py` passes the condition through to `compile_proof`.
- Prompt text (`tools/model_test_hard_prompts.json`, inherited by mid2/mid3) now states:
  "The checker imports `MaithRepr.Basic` and runs `open MaithRepr.R`."
- The construct definitions in `MaithRepr/Basic.lean` were not changed. Only its import line was
  narrowed from `import Mathlib` to the tactic modules the constructs need
  (`Mathlib.Tactic.Common`, `DepRewrite`, `NormNum`, `Ring`, `Linarith`, `Positivity`), because full
  Mathlib plus the shadow copies caused duplicate-declaration import conflicts.
- Three shadow modules (`DataOptionBasic`, `AlgebraRingParity`, `AlgebraOrderIsBotOne`) were reduced to
  empty modules because the layer imports their original Mathlib modules. Their original target names
  (`Option.exists_mem_map`, `odd_neg_one`, `one_min`) are blocked by local macros in generated check
  files, so the hidden targets cannot be used as proofs. The other 17 shadows still hide their target
  theorems as before.
- All 20 reference proofs compile through the fixed C checker; a generated check file for every C/C2
  attempt contains both the layer import and `open MaithRepr.R`.

## Positive control

`tests/LayerUsageControl.lean` is a tiny Lean file with one example each for `steps`, `calc_block`,
`close_from`, `unfold_norm`, and `finish`; it imports `MaithRepr.Basic` and runs `open MaithRepr.R`.

- Positive control (with import): `lake env lean tests/LayerUsageControl.lean` returned **0** (compiled).
- Negative control (same file with `import MaithRepr.Basic` removed): returned **1** (failed with
  unknown tactic / unsolved goals for the layer constructs).
- `python3 tools/mid3_layer_control.py` reports **CONTROL RESULT: PASS**.

## Final results

| condition | n | one-shot | fixed by repair | final | median edits | total edits | accepted chars | median accepted chars |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| A: plain, shortcuts allowed (unchanged from MID2) | 20 | 7/20 | 2/20 | 9/20 | 1 | 13 | m03=35, m05=12, m07=162, m09=113, m10=67, m13=34, m15=17, m17=16, m19=41 | 35 |
| B: plain, no shortcuts (unchanged from MID2) | 20 | 6/20 | 1/20 | 7/20 | 1 | 14 | m03=35, m05=26, m07=158, m09=117, m13=92, m17=16, m19=41 | 41 |
| C: MaithRepr layer (MID3) | 20 | 7/20 | 3/20 | **10/20** | 1 | 13 | m03=35, m05=26, m07=158, m09=117, m10=67, m13=101, m15=17, m17=15, m19=41, m20=6 | 38 |
| C2: layer + one-line cheat sheet (MID3) | 20 | 8/20 | 2/20 | **10/20** | 1 | 12 | m03=35, m05=38, m07=158, m09=117, m10=68, m13=101, m15=12, m17=15, m19=25, m20=22 | 36.5 |

Cap hits: none in C or C2. C had 13 repair attempts (3 fixed); C2 had 12 repair attempts (2 fixed).
Total calls: 65. Charged cost: USD 0.00. Per-item records: `runs/model-test-mid3/items/`.

## Layer-used split (C and C2)

| condition | items that used a layer construct | items that wrote plain only | items with no proof body | attempts with layer construct | attempts plain | accepted layer proofs |
|---|---:|---:|---:|---:|---:|---:|
| C | 0/20 | 20/20 | 0/20 | 0/33 | 33/33 | 0 |
| C2 | 1/20 | 19/20 | 0/20 | 1/32 | 31/32 | 1 |

In C, no attempt used a layer construct. In C2, `m20` used `unfold_norm` in its initial attempt and
that proof compiled (accepted); every other attempt was plain. The one accepted layer proof is in C2
(`m20`).

## Layer use per item and per attempt

`N` means plain proof text with no layer construct; `Y(...)` names the layer construct(s) detected in
that attempt. An arrow separates initial attempt from repair attempt.

| id | C final | C attempts | C layer attempts | C initial → repair | C2 final | C2 attempts | C2 layer attempts | C2 initial → repair |
|---|---|---:|---:|---|---|---:|---:|---|
| m01 | no | 2 | 0 | N → N | no | 2 | 0 | N → N |
| m02 | no | 2 | 0 | N → N | no | 2 | 0 | N → N |
| m03 | yes | 1 | 0 | N | yes | 1 | 0 | N |
| m04 | no | 2 | 0 | N → N | no | 2 | 0 | N → N |
| m05 | yes | 1 | 0 | N | yes | 1 | 0 | N |
| m06 | no | 2 | 0 | N → N | no | 2 | 0 | N → N |
| m07 | yes | 1 | 0 | N | yes | 1 | 0 | N |
| m08 | no | 2 | 0 | N → N | no | 2 | 0 | N → N |
| m09 | yes | 1 | 0 | N | yes | 1 | 0 | N |
| m10 | yes | 1 | 0 | N | yes | 1 | 0 | N |
| m11 | no | 2 | 0 | N → N | no | 2 | 0 | N → N |
| m12 | no | 2 | 0 | N → N | no | 2 | 0 | N → N |
| m13 | yes | 2 | 0 | N → N | yes | 2 | 0 | N → N |
| m14 | no | 2 | 0 | N → N | no | 2 | 0 | N → N |
| m15 | yes | 2 | 0 | N → N | yes | 2 | 0 | N → N |
| m16 | no | 2 | 0 | N → N | no | 2 | 0 | N → N |
| m17 | yes | 1 | 0 | N | yes | 1 | 0 | N |
| m18 | no | 2 | 0 | N → N | no | 2 | 0 | N → N |
| m19 | yes | 2 | 0 | N → N | yes | 1 | 0 | N |
| m20 | yes | 1 | 0 | N | yes | 1 | 1 | Y(unfold_norm) |

## Supersession

**This MID3 run supersedes the C and C2 numbers in `docs/MODEL_TEST_MID2.md`.** Use MID3 C = **10/20**
and C2 = **10/20** (the MID2 numbers were C 11/20 and C2 9/20 under the old checker that did not wire
the layer in). A = 9/20 and B = 7/20 were not rerun and remain unchanged from MID2.

## Files

- Fixed checker and harness: `tools/model_test.py`, `tools/model_test_mid2.py`, `tools/model_test_hard_prompts.json`
- Bench generation: `tools/mid2_prepare.py`, `tools/mid2_finalize.py`, `MaithRepr/Mid2FinalBench/`, `MaithRepr/Mid2FinalSrc/`
- Control: `tests/LayerUsageControl.lean`, `tools/mid3_layer_control.py`, `tests/check.sh`
- MID3 results: `runs/model-test-mid3/` (`summary.md`, `raw-results.json`, `prompts.json`, `items/`)
