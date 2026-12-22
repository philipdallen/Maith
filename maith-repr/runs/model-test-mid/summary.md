# Maith Lean-layer model test — summary

Date: 2026-12-22. Model: `openhands/deepseek-v4.1-flash` (free managed profile).
Settings: temperature=0, reasoning_effort=`none`, max_tokens=1024, max repair rounds=1.

## Per condition

| condition | n | one-shot success | fixed by repair | final success | median edits | total edits | median accepted chars | cap hits |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A (20) | 20 | 0/20 | 2/20 | 2/20 | 1 | 20 | 69.5 | 0 |
| B (20) | 20 | 0/20 | 1/20 | 1/20 | 1 | 20 | 6 | 0 |
| C (20) | 20 | 0/20 | 0/20 | 0/20 | 1 | 20 | None | 2 |
| C2 (20) | 20 | 0/20 | 0/20 | 0/20 | 1 | 20 | None | 1 |

Total calls: 160. Tokens: input 131044, output 23421, total 154465. Charged cost: USD 0.00.

Cap hits: m12-C-initial, m12-C-repair, m12-C2-initial, m12-C2-repair, m13-C-initial, m13-C-repair

## Per lemma

| lemma | condition | one-shot | fixed by repair | final | edits | accepted chars | cap hit | layer constructs |
|---|---|---|---|---|---:|---:|---|---|
| m04 | A | no | yes | yes | 1 | 72 | no | — |
| m04 | B | no | no | no | 1 | — | no | — |
| m04 | C | no | no | no | 1 | — | no | — |
| m04 | C2 | no | no | no | 1 | — | no | — |
| m01 | A | no | no | no | 1 | — | no | — |
| m01 | B | no | no | no | 1 | — | no | — |
| m01 | C | no | no | no | 1 | — | no | — |
| m01 | C2 | no | no | no | 1 | — | no | — |
| m02 | A | no | no | no | 1 | — | no | — |
| m02 | B | no | no | no | 1 | — | no | — |
| m02 | C | no | no | no | 1 | — | no | — |
| m02 | C2 | no | no | no | 1 | — | no | — |
| m03 | A | no | no | no | 1 | — | no | — |
| m03 | B | no | no | no | 1 | — | no | — |
| m03 | C | no | no | no | 1 | — | no | — |
| m03 | C2 | no | no | no | 1 | — | no | — |
| m05 | A | no | no | no | 1 | — | no | — |
| m05 | B | no | no | no | 1 | — | no | — |
| m05 | C | no | no | no | 1 | — | no | — |
| m05 | C2 | no | no | no | 1 | — | no | — |
| m06 | A | no | no | no | 1 | — | no | — |
| m06 | B | no | no | no | 1 | — | no | — |
| m06 | C | no | no | no | 1 | — | no | — |
| m06 | C2 | no | no | no | 1 | — | no | — |
| m07 | A | no | yes | yes | 1 | 67 | no | — |
| m07 | B | no | no | no | 1 | — | no | — |
| m07 | C | no | no | no | 1 | — | no | — |
| m07 | C2 | no | no | no | 1 | — | no | — |
| m08 | A | no | no | no | 1 | — | no | — |
| m08 | B | no | no | no | 1 | — | no | — |
| m08 | C | no | no | no | 1 | — | no | — |
| m08 | C2 | no | no | no | 1 | — | no | — |
| m09 | A | no | no | no | 1 | — | no | — |
| m09 | B | no | no | no | 1 | — | no | — |
| m09 | C | no | no | no | 1 | — | no | — |
| m09 | C2 | no | no | no | 1 | — | no | — |
| m10 | A | no | no | no | 1 | — | no | — |
| m10 | B | no | no | no | 1 | — | no | — |
| m10 | C | no | no | no | 1 | — | no | — |
| m10 | C2 | no | no | no | 1 | — | no | — |
| m11 | A | no | no | no | 1 | — | no | — |
| m11 | B | no | no | no | 1 | — | no | — |
| m11 | C | no | no | no | 1 | — | no | — |
| m11 | C2 | no | no | no | 1 | — | no | — |
| m12 | A | no | no | no | 1 | — | no | — |
| m12 | B | no | no | no | 1 | — | no | — |
| m12 | C | no | no | no | 1 | — | yes | — |
| m12 | C2 | no | no | no | 1 | — | yes | — |
| m13 | A | no | no | no | 1 | — | no | — |
| m13 | B | no | yes | yes | 1 | 6 | no | — |
| m13 | C | no | no | no | 1 | — | yes | — |
| m13 | C2 | no | no | no | 1 | — | no | — |
| m14 | A | no | no | no | 1 | — | no | — |
| m14 | B | no | no | no | 1 | — | no | — |
| m14 | C | no | no | no | 1 | — | no | — |
| m14 | C2 | no | no | no | 1 | — | no | — |
| m15 | A | no | no | no | 1 | — | no | — |
| m15 | B | no | no | no | 1 | — | no | — |
| m15 | C | no | no | no | 1 | — | no | — |
| m15 | C2 | no | no | no | 1 | — | no | — |
| m16 | A | no | no | no | 1 | — | no | — |
| m16 | B | no | no | no | 1 | — | no | — |
| m16 | C | no | no | no | 1 | — | no | — |
| m16 | C2 | no | no | no | 1 | — | no | — |
| m17 | A | no | no | no | 1 | — | no | — |
| m17 | B | no | no | no | 1 | — | no | — |
| m17 | C | no | no | no | 1 | — | no | finish, unfold_norm |
| m17 | C2 | no | no | no | 1 | — | no | — |
| m18 | A | no | no | no | 1 | — | no | — |
| m18 | B | no | no | no | 1 | — | no | — |
| m18 | C | no | no | no | 1 | — | no | — |
| m18 | C2 | no | no | no | 1 | — | no | — |
| m19 | A | no | no | no | 1 | — | no | — |
| m19 | B | no | no | no | 1 | — | no | — |
| m19 | C | no | no | no | 1 | — | no | — |
| m19 | C2 | no | no | no | 1 | — | no | — |
| m20 | A | no | no | no | 1 | — | no | — |
| m20 | B | no | no | no | 1 | — | no | — |
| m20 | C | no | no | no | 1 | — | no | — |
| m20 | C2 | no | no | no | 1 | — | no | — |

`accepted chars` is the character count of the proof body that compiled (after the first attempt or the repair). A dash means no proof compiled. Character counts follow `tools/measure.py`: leading whitespace is stripped from each line, then lines are joined with newlines.
