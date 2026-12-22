# Middle-band model test, second attempt (mid2)

Date: 2026-12-22. Model: built-in free `deepseek-v4.1-flash` (`openhands/deepseek-v4.1-flash`,
wire name `deepseek-v4.1-flash`), `max_tokens` 1024, `reasoning_effort: none`, charged cost USD 0.00.
Each item gets one initial attempt and at most one repair round. The MaithRepr layer (`close_from`,
`steps`, `calc_block`, `unfold_norm`, `finish`) is unchanged; `close_from` has no library search inside it
and no `intro`.

## Pool construction and size

The earlier 10 to 14 line pool of 492 candidates had 2 shadow-verified plain successes (0.4%), far below
the target band. This round widened the screening pool heavily and changed the candidate class to short
real Mathlib lemmas so the pool can actually reach the target band.

- Mathlib version: `v4.31.0`.
- Scan: all 8169 Mathlib `.lean` files; selected 1089 real `theorem`/`lemma` declarations from 392 source
  files (source files at most 500 lines; properties in `Data`, `Order`, `Logic`, `Algebra/Order`,
  `Algebra/Group`, `Algebra/Ring`, `Combinatorics`).
- Candidate filter: tactic proof with 1 to 2 non-comment proof lines, closing with a standard tactic
  (`simp`, `simpa`, `rfl`, `omega`, `decide`, `norm_num`, `ring`, `linarith`, `trivial`, `tauto`,
  `contradiction`), and a proof that uses named lemmas or a named rewrite/simp set.
- Shadow validation: each source module was copied to `MaithRepr/Mid2Shadow`, the target declaration was
  made private, and all source imports were re-exported publicly. A candidate was kept only when its
  shadow module and its `sorry` bench file both compiled. This left **887 valid candidates** in the
  screening pool.
- Screening run: condition A (plain, shortcuts allowed) with one repair round on all 887 candidates.
  One-shot successes: 218. Fixed by repair: 109. Final plain successes: **327/887 = 36.9%**, inside the
  target band of one third to two thirds (33.3% to 66.7%).
- The pool therefore had to be 1089 selected Mathlib declarations across 392 source files, with 887
  shadow-verified candidates actually screened. Kept and dropped candidates: `runs/model-test-mid2/selection.json`.
  Screen raw data: `runs/model-test-mid2/screening/`.

## Final bench

20 lemmas (`m01` to `m20`) were selected from the screened pool from different source files: 10 with a
screening plain success and 10 with a screening plain failure, interleaved deterministically. Final bench
modules: `MaithRepr/Mid2FinalSrc/` (shadow sources) and `MaithRepr/Mid2FinalBench/` (20 target statements
`m01_plain` to `m20_plain`). Prompts: `tools/model_test_mid2_prompts.json`. Reference proofs are kept
apart in `runs/model-test-mid2/reference-proofs.json`.

| id | original theorem | source file | screened A |
|---|---|---|---|
| m01 | `take_concat_get'` | `Mathlib/Data/List/TakeDrop.lean` | pass |
| m02 | `toFinsupp_support_subset` | `Mathlib/Data/List/ToFinsupp.lean` | fail |
| m03 | `cast_neg_natCast` | `Mathlib/Data/Int/Cast/Field.lean` | pass |
| m04 | `finAddFlip_apply_natAdd` | `Mathlib/Logic/Equiv/Fin/Basic.lean` | fail |
| m05 | `deleteEdges_empty` | `Mathlib/Combinatorics/SimpleGraph/DeleteEdges.lean` | pass |
| m06 | `single_mul_apply_of_ne` | `Mathlib/Data/Matrix/Basis.lean` | fail |
| m07 | `exists_mem_map` | `Mathlib/Data/Option/Basic.lean` | pass |
| m08 | `odd_neg_one` | `Mathlib/Algebra/Ring/Parity.lean` | fail |
| m09 | `card_sigma` | `Mathlib/Data/Multiset/Bind.lean` | pass |
| m10 | `le_one_iff` | `Mathlib/Data/PNat/Basic.lean` | fail |
| m11 | `adj_replaceVertex_iff_of_ne_right` | `Mathlib/Combinatorics/SimpleGraph/Operations.lean` | pass |
| m12 | `isRkFinite_singleton` | `Mathlib/Combinatorics/Matroid/Rank/Finite.lean` | fail |
| m13 | `empty_toList` | `Mathlib/Data/Multiset/Basic.lean` | pass |
| m14 | `monotone_iff_forall_le_insert` | `Mathlib/Data/Finset/Interval.lean` | fail |
| m15 | `rdrop_zero` | `Mathlib/Data/List/DropRight.lean` | pass |
| m16 | `natCast_mul_natCast_mul` | `Mathlib/Data/Nat/Cast/Commute.lean` | fail |
| m17 | `box_zero` | `Mathlib/Combinatorics/Additive/AP/Three/Behrend.lean` | pass |
| m18 | `one_min` | `Mathlib/Algebra/Order/IsBotOne.lean` | fail |
| m19 | `isVertexCover_univ` | `Mathlib/Combinatorics/SimpleGraph/VertexCover.lean` | pass |
| m20 | `log2_two` | `Mathlib/Data/Nat/Sqrt.lean` | fail |

## Final results

| condition | n | one-shot | fixed by repair | final | median edits | total edits | accepted chars | median accepted chars |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| A: plain, shortcuts allowed | 20 | 7/20 | 2/20 | 9/20 | 1 | 13 | m03=35, m05=12, m07=162, m09=113, m10=67, m13=34, m15=17, m17=16, m19=41 | 35 |
| B: plain, no shortcuts (`exact?`, `aesop` banned) | 20 | 6/20 | 1/20 | 7/20 | 1 | 14 | m03=35, m05=26, m07=158, m09=117, m13=92, m17=16, m19=41 | 41 |
| C: MaithRepr layer | 20 | 8/20 | 3/20 | 11/20 | 1 | 12 | m03=35, m05=38, m07=158, m08=23, m09=151, m10=68, m13=101, m15=17, m17=15, m19=41, m20=3 | 38 |
| C2: layer + one-line cheat sheet | 20 | 8/20 | 1/20 | 9/20 | 1 | 12 | m03=35, m05=38, m07=158, m09=151, m10=74, m13=101, m17=15, m19=25, m20=6 | 38 |

Cap hits: none in A, B, C, or C2. All conditions had 12 to 14 repair attempts. Per-item records:
`runs/model-test-mid2/items/`.

A is 9/20 (45%), inside the target band one third to two thirds. B is 7/20 (35%), C is 11/20 (55%), and
C2 is 9/20 (45%). Compared with the earlier middle-band bench (A 2/20), the bench is now in the target
difficulty band. The final A result differs from the screening result on this 20-item sample by one
item in each direction (m01 screened pass / final fail; m10 screened fail / final pass), so the final A
count is 9/20 rather than the screened 10/20.

## Layer-used split (C and C2)

| condition | items that used a layer construct | items that wrote plain only | items with no proof body | attempts with layer construct | attempts plain | accepted layer proofs |
|---|---:|---:|---:|---:|---:|---:|
| C | 0/20 | 20/20 | 0/20 | 0/32 | 32/32 | 0 |
| C2 | 1/20 | 19/20 | 0/20 | 1/32 | 31/32 | 0 |

In C2, `m15` used `unfold_norm [List.rdrop]` in its repair attempt; that proof did not compile. No
accepted proof used a layer construct in C or C2. C and C2 did not improve on plain A by layer use; C
reached 11/20 with plain proofs. The one-line cheat sheet produced one layer attempt on one repair.

## Model behavior

With short lemmas the model succeeds on common list, multiset, finset, arithmetic, and graph facts when
the proof is a direct `simp`/`rw`/`norm_num` step. It still fails on local definitions, uncommon lemma
names, and goals that need a custom induction or case split. Repair fixes some small goal-shape and
rewrite errors but rarely fixes a missing structural step.

## Files

- `runs/model-test-mid2/raw-results.json`, `summary.md`, `prompts.json`, `calls.jsonl`, `replies.jsonl`
- `runs/model-test-mid2/items/` (80 final item records)
- `runs/model-test-mid2/screening/` (887 screening records and summaries)
- `runs/model-test-mid2/selection.json` (kept 20, dropped 1069, pool counts)
- `runs/model-test-mid2/reference-proofs.json` (reference proofs, separate from prompts)
- `tools/mid2_prepare.py`, `tools/mid2_finalize.py`, `tools/model_test_mid2.py`
- `tools/model_test_mid2_candidates.json`, `tools/model_test_mid2_ready.json`, `tools/model_test_mid2_prompts.json`
- `MaithRepr/Mid2FinalSrc/`, `MaithRepr/Mid2FinalBench/`
