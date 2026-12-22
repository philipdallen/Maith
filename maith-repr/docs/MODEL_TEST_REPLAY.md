# Replay of old failed layer attempts with the fixed checker

## Status: post-hoc audit replay

This is a **post-hoc audit replay** of saved model attempts. It makes **no model calls** and spends no money. It is a read-only replay of old run files: **no old run file was changed**. It does **not change the MID2, MID3, or MID4 scores**. In particular, the replay counts below do not replace the MID2 scores or the fresh MID3 rerun scores (`docs/MODEL_TEST_MID3.md`).

The replay checks one narrow question: if an old failed attempt from a layer condition is compiled again with `MaithRepr.Basic` and `open MaithRepr.R` really in scope, does it compile, and if not, is the failure a real model error or a checker or gate defect?

## Runs replayed

| run | conditions | failed attempts replayed | why included |
|---|---|---:|---|
| `runs/model-test-mid2` | C, C2 | 44 | Layer offered in prompt, but saved check files had no layer import or open. |
| `runs/model-test-mid` | C, C2 | 80 | Earlier mid-band layer conditions; saved check files had no layer import or open. |
| `runs/model-test-hard` | C | 40 | Earlier layer condition; saved check files had no layer import or open. |
| **total** |  | **164** |  |

All 164 replayed failed attempts had saved proof text, so no run had a raw-output gap. Four attempts in `model-test-mid` (two in C, two in C2) were rejected by the original rule for a banned `sorry` token; they were re-validated under the same rule and were not compiled. The other 160 attempts were compiled.

Excluded: `runs/model-test` condition C already had `import MaithRepr.Basic` and `open MaithRepr.R` in its saved check files, so it was not layer-disabled. A and B conditions did not offer the layer. MID3 and MID4 already used the fixed wiring.

## Method

- Read each failed attempt from the saved `raw-results.json` without editing it.
- Re-applied the original condition rule from the saved `spec` (the rule the attempt was scored under).
- Recompiled the saved proof with the fixed checker (`tools/model_test.py::make_check_file(..., include_layer=True)`), which puts `import MaithRepr.Basic` and `open MaithRepr.R` in the generated check file. Temporary check files were written under `/tmp` and deleted. The script is `tools/replay_layer_scope.py`; raw results are in `runs/model-test-replay/raw-replay.json`.

## Counts before and after

### Items

| run | condition | items | passed items before | items passed after replay | items that flip |
|---|---|---:|---:|---:|---|
| `model-test-mid2` | C | 20 | 11 | 11 | 0 |
| `model-test-mid2` | C2 | 20 | 9 | 11 | 2 (m08, m15) |
| `model-test-mid` | C | 20 | 0 | 0 | 0 |
| `model-test-mid` | C2 | 20 | 0 | 0 | 0 |
| `model-test-hard` | C | 20 | 0 | 0 | 0 |
| **total** |  | **100** | **20** | **22** | **+2** |

### Attempts and verdicts under the fixed checker

| run | condition | failed attempts replayed | compile now | still fail | real model error | rule violation (banned token) | checker or gate defect (compiles now) | checker or gate defect (import conflict) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `model-test-mid2` | C | 21 | 0 | 21 | 21 | 0 | 0 | 0 |
| `model-test-mid2` | C2 | 23 | 2 | 21 | 21 | 0 | 2 | 0 |
| `model-test-mid` | C | 40 | 0 | 40 | 38 | 2 | 0 | 0 |
| `model-test-mid` | C2 | 40 | 0 | 40 | 38 | 2 | 0 | 0 |
| `model-test-hard` | C | 40 | 0 | 40 | 34 | 0 | 0 | 6 |
| **total** |  | **164** | **2** | **162** | **152** | **4** | **2** | **6** |

Overall: **2 of 164** old failed attempts compile now. **162** still fail: **156** are real model errors (152 compile errors plus 4 banned-token rule violations), and **6** are a checker or gate defect caused by an import conflict. The 2 attempts that now compile were also checker or gate defects: they failed before because the layer and some Mathlib tactics were not in scope.

### Error categories under the fixed checker

| run | condition | compiles now | goal-shape error | missing/renamed lemma | syntax/parse error | unavailable tactic | rule rejection (banned token) | import conflict |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `model-test-mid2` | C | 0 | 11 | 8 | 2 | 0 | 0 | 0 |
| `model-test-mid2` | C2 | 2 | 10 | 6 | 5 | 0 | 0 | 0 |
| `model-test-mid` | C | 0 | 21 | 11 | 6 | 0 | 2 | 0 |
| `model-test-mid` | C2 | 0 | 21 | 10 | 7 | 0 | 2 | 0 |
| `model-test-hard` | C | 0 | 10 | 20 | 2 | 2 | 0 | 6 |
| **total** |  | **2** | **73** | **55** | **22** | **2** | **4** | **6** |

## Items that flip to compile

Both flips are in `runs/model-test-mid2` condition C2. Condition C has no flips (11/20 before and after). Condition C2 goes from 9/20 to 11/20 by replaying the saved attempts only.

| run | item | condition | phase | saved proof | old error | construct that carries it | result |
|---|---|---|---|---|---|---|---|
| `model-test-mid2` | m08 | C2 | initial | `rw [Odd]` / `use -1` / `norm_num` | `unknown tactic` (`norm_num` missing) | none: plain Lean, no layer construct; `norm_num` closed it after the Basic Mathlib tactic import | compiles now; item fails → passes |
| `model-test-mid2` | m15 | C2 | repair | `unfold_norm [List.rdrop]` | `unknown tactic` (`unfold_norm` missing) | `unfold_norm` | compiles now; item fails → passes |

Construct ledger for flips: `unfold_norm` 1 item (m15); plain Lean with no layer construct 1 item (m08, closed by `norm_num`); `steps`, `calc_block`, `close_from`, `finish` 0 flips.

## Failed attempts that tried the layer

Three saved failed attempts are flagged with a layer construct in `used_layer`:

| run | item | condition | phase | saved proof | compiles now | error category under fixed checker | verdict |
|---|---|---|---|---|---|---|---|
| `model-test-mid2` | m15 | C2 | repair | `unfold_norm [List.rdrop]` | yes | compiles | checker or gate defect (old missing layer scope) |
| `model-test-mid` | m17 | C | initial | `unfold_norm [finish]` | no | goal-shape error | real model error |
| `model-test-mid` | m17 | C | repair | `simp [finish, hr]` | no | goal-shape error | real model error |

The m17 repair proof uses `finish` as a simp lemma name, not as the layer tactic; the old regex flagged it. Under the fixed checker it still fails with unsolved goals, so the result is a real model error either way.

## Checker or gate defects found

1. **Missing layer and Mathlib tactic scope (fixed, 2 flips).** `m08` C2 initial (`norm_num`) and `m15` C2 repair (`unfold_norm`) failed before with `unknown tactic`. With `import MaithRepr.Basic` and `open MaithRepr.R` in scope, both compile.
2. **Import conflict on the old hard bench (6 attempts, not tested).** For `h20`, `h21`, and `h22` in `model-test-hard` C (initial and repair each, 6 attempts), adding `import MaithRepr.Basic` makes the old shadow import fail before any proof is checked: `error: import MaithRepr.HardSrc.NatBasic failed, environment already contains 'Nat.instLinearOrder' from Mathlib.Data.Nat.Basic`. These 6 attempts are counted as a checker or gate defect under the fixed checker, not as model errors. Their proofs could not be tested until the old hard shadow conflict is handled the same way as the MID2 conflict shadow modules.
3. No harness errors, timeouts, or other import conflicts occurred. The 2 `unavailable tactic` failures under the fixed checker (both `h04` C, proof uses `group`) are model-side tactic choices that the current `MaithRepr.Basic` tactic imports do not provide; they are counted as real model errors.

## Per-attempt replay table

All 164 replayed failed attempts. Full proof text and compiler output are in `runs/model-test-replay/raw-replay.json`.

| run | lemma | condition | phase | compiles now | error category under fixed checker | verdict | construct(s) in proof |
|---|---|---|---|---|---|---|---|
| `model-test-mid2` | m01 | C | initial | no | goal-shape error | real model error | — |
| `model-test-mid2` | m01 | C | repair | no | goal-shape error | real model error | — |
| `model-test-mid2` | m02 | C | initial | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-mid2` | m02 | C | repair | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-mid2` | m04 | C | initial | no | goal-shape error | real model error | — |
| `model-test-mid2` | m04 | C | repair | no | goal-shape error | real model error | — |
| `model-test-mid2` | m06 | C | initial | no | goal-shape error | real model error | — |
| `model-test-mid2` | m06 | C | repair | no | goal-shape error | real model error | — |
| `model-test-mid2` | m11 | C | initial | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-mid2` | m11 | C | repair | no | goal-shape error | real model error | — |
| `model-test-mid2` | m12 | C | initial | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-mid2` | m12 | C | repair | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-mid2` | m13 | C | initial | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-mid2` | m14 | C | initial | no | syntax or parse error | real model error | — |
| `model-test-mid2` | m14 | C | repair | no | syntax or parse error | real model error | — |
| `model-test-mid2` | m15 | C | initial | no | goal-shape error | real model error | — |
| `model-test-mid2` | m16 | C | initial | no | goal-shape error | real model error | — |
| `model-test-mid2` | m16 | C | repair | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-mid2` | m18 | C | initial | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-mid2` | m18 | C | repair | no | goal-shape error | real model error | — |
| `model-test-mid2` | m19 | C | initial | no | goal-shape error | real model error | — |
| `model-test-mid2` | m01 | C2 | initial | no | syntax or parse error | real model error | — |
| `model-test-mid2` | m01 | C2 | repair | no | syntax or parse error | real model error | — |
| `model-test-mid2` | m02 | C2 | initial | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-mid2` | m02 | C2 | repair | no | syntax or parse error | real model error | — |
| `model-test-mid2` | m04 | C2 | initial | no | goal-shape error | real model error | — |
| `model-test-mid2` | m04 | C2 | repair | no | goal-shape error | real model error | — |
| `model-test-mid2` | m05 | C2 | initial | no | goal-shape error | real model error | — |
| `model-test-mid2` | m06 | C2 | initial | no | goal-shape error | real model error | — |
| `model-test-mid2` | m06 | C2 | repair | no | goal-shape error | real model error | — |
| `model-test-mid2` | m08 | C2 | initial | yes | compiles | checker/gate defect (compiles now) | — |
| `model-test-mid2` | m08 | C2 | repair | no | goal-shape error | real model error | — |
| `model-test-mid2` | m11 | C2 | initial | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-mid2` | m11 | C2 | repair | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-mid2` | m12 | C2 | initial | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-mid2` | m12 | C2 | repair | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-mid2` | m14 | C2 | initial | no | syntax or parse error | real model error | — |
| `model-test-mid2` | m14 | C2 | repair | no | syntax or parse error | real model error | — |
| `model-test-mid2` | m15 | C2 | initial | no | goal-shape error | real model error | — |
| `model-test-mid2` | m15 | C2 | repair | yes | compiles | checker/gate defect (compiles now) | unfold_norm |
| `model-test-mid2` | m16 | C2 | initial | no | goal-shape error | real model error | — |
| `model-test-mid2` | m16 | C2 | repair | no | goal-shape error | real model error | — |
| `model-test-mid2` | m18 | C2 | initial | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-mid2` | m18 | C2 | repair | no | goal-shape error | real model error | — |
| `model-test-mid` | m01 | C | initial | no | goal-shape error | real model error | — |
| `model-test-mid` | m01 | C | repair | no | goal-shape error | real model error | — |
| `model-test-mid` | m02 | C | initial | no | goal-shape error | real model error | — |
| `model-test-mid` | m02 | C | repair | no | goal-shape error | real model error | — |
| `model-test-mid` | m03 | C | initial | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-mid` | m03 | C | repair | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-mid` | m04 | C | initial | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-mid` | m04 | C | repair | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-mid` | m05 | C | initial | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-mid` | m05 | C | repair | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-mid` | m06 | C | initial | no | goal-shape error | real model error | — |
| `model-test-mid` | m06 | C | repair | no | goal-shape error | real model error | — |
| `model-test-mid` | m07 | C | initial | no | rule rejection (banned token) | real model error (rule violation) | — |
| `model-test-mid` | m07 | C | repair | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-mid` | m08 | C | initial | no | rule rejection (banned token) | real model error (rule violation) | — |
| `model-test-mid` | m08 | C | repair | no | goal-shape error | real model error | — |
| `model-test-mid` | m09 | C | initial | no | goal-shape error | real model error | — |
| `model-test-mid` | m09 | C | repair | no | goal-shape error | real model error | — |
| `model-test-mid` | m10 | C | initial | no | goal-shape error | real model error | — |
| `model-test-mid` | m10 | C | repair | no | goal-shape error | real model error | — |
| `model-test-mid` | m11 | C | initial | no | syntax or parse error | real model error | — |
| `model-test-mid` | m11 | C | repair | no | syntax or parse error | real model error | — |
| `model-test-mid` | m12 | C | initial | no | syntax or parse error | real model error | — |
| `model-test-mid` | m12 | C | repair | no | syntax or parse error | real model error | — |
| `model-test-mid` | m13 | C | initial | no | syntax or parse error | real model error | — |
| `model-test-mid` | m13 | C | repair | no | syntax or parse error | real model error | — |
| `model-test-mid` | m14 | C | initial | no | goal-shape error | real model error | — |
| `model-test-mid` | m14 | C | repair | no | goal-shape error | real model error | — |
| `model-test-mid` | m15 | C | initial | no | goal-shape error | real model error | — |
| `model-test-mid` | m15 | C | repair | no | goal-shape error | real model error | — |
| `model-test-mid` | m16 | C | initial | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-mid` | m16 | C | repair | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-mid` | m17 | C | initial | no | goal-shape error | real model error | finish, unfold_norm |
| `model-test-mid` | m17 | C | repair | no | goal-shape error | real model error | finish |
| `model-test-mid` | m18 | C | initial | no | goal-shape error | real model error | — |
| `model-test-mid` | m18 | C | repair | no | goal-shape error | real model error | — |
| `model-test-mid` | m19 | C | initial | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-mid` | m19 | C | repair | no | goal-shape error | real model error | — |
| `model-test-mid` | m20 | C | initial | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-mid` | m20 | C | repair | no | goal-shape error | real model error | — |
| `model-test-mid` | m01 | C2 | initial | no | goal-shape error | real model error | — |
| `model-test-mid` | m01 | C2 | repair | no | goal-shape error | real model error | — |
| `model-test-mid` | m02 | C2 | initial | no | goal-shape error | real model error | — |
| `model-test-mid` | m02 | C2 | repair | no | goal-shape error | real model error | — |
| `model-test-mid` | m03 | C2 | initial | no | goal-shape error | real model error | — |
| `model-test-mid` | m03 | C2 | repair | no | goal-shape error | real model error | — |
| `model-test-mid` | m04 | C2 | initial | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-mid` | m04 | C2 | repair | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-mid` | m05 | C2 | initial | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-mid` | m05 | C2 | repair | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-mid` | m06 | C2 | initial | no | goal-shape error | real model error | — |
| `model-test-mid` | m06 | C2 | repair | no | goal-shape error | real model error | — |
| `model-test-mid` | m07 | C2 | initial | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-mid` | m07 | C2 | repair | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-mid` | m08 | C2 | initial | no | rule rejection (banned token) | real model error (rule violation) | — |
| `model-test-mid` | m08 | C2 | repair | no | rule rejection (banned token) | real model error (rule violation) | — |
| `model-test-mid` | m09 | C2 | initial | no | goal-shape error | real model error | — |
| `model-test-mid` | m09 | C2 | repair | no | goal-shape error | real model error | — |
| `model-test-mid` | m10 | C2 | initial | no | goal-shape error | real model error | — |
| `model-test-mid` | m10 | C2 | repair | no | goal-shape error | real model error | — |
| `model-test-mid` | m11 | C2 | initial | no | syntax or parse error | real model error | — |
| `model-test-mid` | m11 | C2 | repair | no | syntax or parse error | real model error | — |
| `model-test-mid` | m12 | C2 | initial | no | syntax or parse error | real model error | — |
| `model-test-mid` | m12 | C2 | repair | no | syntax or parse error | real model error | — |
| `model-test-mid` | m13 | C2 | initial | no | syntax or parse error | real model error | — |
| `model-test-mid` | m13 | C2 | repair | no | syntax or parse error | real model error | — |
| `model-test-mid` | m14 | C2 | initial | no | syntax or parse error | real model error | — |
| `model-test-mid` | m14 | C2 | repair | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-mid` | m15 | C2 | initial | no | goal-shape error | real model error | — |
| `model-test-mid` | m15 | C2 | repair | no | goal-shape error | real model error | — |
| `model-test-mid` | m16 | C2 | initial | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-mid` | m16 | C2 | repair | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-mid` | m17 | C2 | initial | no | goal-shape error | real model error | — |
| `model-test-mid` | m17 | C2 | repair | no | goal-shape error | real model error | — |
| `model-test-mid` | m18 | C2 | initial | no | goal-shape error | real model error | — |
| `model-test-mid` | m18 | C2 | repair | no | goal-shape error | real model error | — |
| `model-test-mid` | m19 | C2 | initial | no | goal-shape error | real model error | — |
| `model-test-mid` | m19 | C2 | repair | no | goal-shape error | real model error | — |
| `model-test-mid` | m20 | C2 | initial | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-mid` | m20 | C2 | repair | no | goal-shape error | real model error | — |
| `model-test-hard` | h01 | C | initial | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-hard` | h01 | C | repair | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-hard` | h02 | C | initial | no | goal-shape error | real model error | — |
| `model-test-hard` | h02 | C | repair | no | goal-shape error | real model error | — |
| `model-test-hard` | h03 | C | initial | no | goal-shape error | real model error | — |
| `model-test-hard` | h03 | C | repair | no | goal-shape error | real model error | — |
| `model-test-hard` | h04 | C | initial | no | unavailable tactic | real model error | — |
| `model-test-hard` | h04 | C | repair | no | unavailable tactic | real model error | — |
| `model-test-hard` | h05 | C | initial | no | syntax or parse error | real model error | — |
| `model-test-hard` | h05 | C | repair | no | syntax or parse error | real model error | — |
| `model-test-hard` | h06 | C | initial | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-hard` | h06 | C | repair | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-hard` | h07 | C | initial | no | goal-shape error | real model error | — |
| `model-test-hard` | h07 | C | repair | no | goal-shape error | real model error | — |
| `model-test-hard` | h08 | C | initial | no | goal-shape error | real model error | — |
| `model-test-hard` | h08 | C | repair | no | goal-shape error | real model error | — |
| `model-test-hard` | h09 | C | initial | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-hard` | h09 | C | repair | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-hard` | h10 | C | initial | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-hard` | h10 | C | repair | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-hard` | h11 | C | initial | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-hard` | h11 | C | repair | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-hard` | h12 | C | initial | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-hard` | h12 | C | repair | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-hard` | h13 | C | initial | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-hard` | h13 | C | repair | no | goal-shape error | real model error | — |
| `model-test-hard` | h14 | C | initial | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-hard` | h14 | C | repair | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-hard` | h15 | C | initial | no | goal-shape error | real model error | — |
| `model-test-hard` | h15 | C | repair | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-hard` | h16 | C | initial | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-hard` | h16 | C | repair | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-hard` | h19 | C | initial | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-hard` | h19 | C | repair | no | missing or renamed lemma/identifier | real model error | — |
| `model-test-hard` | h20 | C | initial | no | import or declaration conflict | checker/gate defect (import conflict) | — |
| `model-test-hard` | h20 | C | repair | no | import or declaration conflict | checker/gate defect (import conflict) | — |
| `model-test-hard` | h21 | C | initial | no | import or declaration conflict | checker/gate defect (import conflict) | — |
| `model-test-hard` | h21 | C | repair | no | import or declaration conflict | checker/gate defect (import conflict) | — |
| `model-test-hard` | h22 | C | initial | no | import or declaration conflict | checker/gate defect (import conflict) | — |
| `model-test-hard` | h22 | C | repair | no | import or declaration conflict | checker/gate defect (import conflict) | — |

## Files

- Replay tool: `tools/replay_layer_scope.py`
- Raw replay record: `runs/model-test-replay/raw-replay.json`
- Summary: `runs/model-test-replay/summary.md`
- Old runs read (not changed): `runs/model-test-mid2/`, `runs/model-test-mid/`, `runs/model-test-hard/`
