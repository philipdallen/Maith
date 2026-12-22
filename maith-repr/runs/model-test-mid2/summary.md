# Maith Lean-layer model test (mid-band v2) — summary

Date: 2026-12-22. Model: `openhands/deepseek-v4.1-flash` (free managed profile).
Settings: temperature=0, reasoning_effort=`none`, max_tokens=1024, max repair rounds=1.

## Per condition

| condition | n | one-shot success | fixed by repair | final success | median edits | total edits | median accepted chars | cap hits |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A (20) | 20 | 7/20 | 2/20 | 9/20 | 1 | 13 | 35 | 0 |
| B (20) | 20 | 6/20 | 1/20 | 7/20 | 1 | 14 | 41 | 0 |
| C (20) | 20 | 8/20 | 3/20 | 11/20 | 1 | 12 | 38 | 0 |
| C2 (20) | 20 | 8/20 | 1/20 | 9/20 | 1 | 12 | 38 | 0 |

Total calls: 131. Tokens: input 95636, output 8941, total 104577. Charged cost: USD 0.00.

## Per lemma

| lemma | condition | one-shot | fixed by repair | final | edits | accepted chars | cap hit | layer constructs |
|---|---|---|---|---|---:|---:|---|---|
| m01 | A | no | no | no | 1 | — | no | — |
| m01 | B | no | no | no | 1 | — | no | — |
| m01 | C | no | no | no | 1 | — | no | — |
| m01 | C2 | no | no | no | 1 | — | no | — |
| m02 | A | no | no | no | 1 | — | no | — |
| m02 | B | no | no | no | 1 | — | no | — |
| m02 | C | no | no | no | 1 | — | no | — |
| m02 | C2 | no | no | no | 1 | — | no | — |
| m03 | A | yes | no | yes | 0 | 35 | no | — |
| m03 | B | yes | no | yes | 0 | 35 | no | — |
| m03 | C | yes | no | yes | 0 | 35 | no | — |
| m03 | C2 | yes | no | yes | 0 | 35 | no | — |
| m04 | A | no | no | no | 1 | — | no | — |
| m04 | B | no | no | no | 1 | — | no | — |
| m04 | C | no | no | no | 1 | — | no | — |
| m04 | C2 | no | no | no | 1 | — | no | — |
| m05 | A | yes | no | yes | 0 | 12 | no | — |
| m05 | B | yes | no | yes | 0 | 26 | no | — |
| m05 | C | yes | no | yes | 0 | 38 | no | — |
| m05 | C2 | no | yes | yes | 1 | 38 | no | — |
| m06 | A | no | no | no | 1 | — | no | — |
| m06 | B | no | no | no | 1 | — | no | — |
| m06 | C | no | no | no | 1 | — | no | — |
| m06 | C2 | no | no | no | 1 | — | no | — |
| m07 | A | yes | no | yes | 0 | 162 | no | — |
| m07 | B | yes | no | yes | 0 | 158 | no | — |
| m07 | C | yes | no | yes | 0 | 158 | no | — |
| m07 | C2 | yes | no | yes | 0 | 158 | no | — |
| m08 | A | no | no | no | 1 | — | no | — |
| m08 | B | no | no | no | 1 | — | no | — |
| m08 | C | yes | no | yes | 0 | 23 | no | — |
| m08 | C2 | no | no | no | 1 | — | no | — |
| m09 | A | yes | no | yes | 0 | 113 | no | — |
| m09 | B | yes | no | yes | 0 | 117 | no | — |
| m09 | C | yes | no | yes | 0 | 151 | no | — |
| m09 | C2 | yes | no | yes | 0 | 151 | no | — |
| m10 | A | yes | no | yes | 0 | 67 | no | — |
| m10 | B | no | no | no | 1 | — | no | — |
| m10 | C | yes | no | yes | 0 | 68 | no | — |
| m10 | C2 | yes | no | yes | 0 | 74 | no | — |
| m11 | A | no | no | no | 1 | — | no | — |
| m11 | B | no | no | no | 1 | — | no | — |
| m11 | C | no | no | no | 1 | — | no | — |
| m11 | C2 | no | no | no | 1 | — | no | — |
| m12 | A | no | no | no | 1 | — | no | — |
| m12 | B | no | no | no | 1 | — | no | — |
| m12 | C | no | no | no | 1 | — | no | — |
| m12 | C2 | no | no | no | 1 | — | no | — |
| m13 | A | yes | no | yes | 0 | 34 | no | — |
| m13 | B | yes | no | yes | 0 | 92 | no | — |
| m13 | C | no | yes | yes | 1 | 101 | no | — |
| m13 | C2 | yes | no | yes | 0 | 101 | no | — |
| m14 | A | no | no | no | 1 | — | no | — |
| m14 | B | no | no | no | 1 | — | no | — |
| m14 | C | no | no | no | 1 | — | no | — |
| m14 | C2 | no | no | no | 1 | — | no | — |
| m15 | A | no | yes | yes | 1 | 17 | no | — |
| m15 | B | no | no | no | 1 | — | no | — |
| m15 | C | no | yes | yes | 1 | 17 | no | — |
| m15 | C2 | no | no | no | 1 | — | no | unfold_norm |
| m16 | A | no | no | no | 1 | — | no | — |
| m16 | B | no | no | no | 1 | — | no | — |
| m16 | C | no | no | no | 1 | — | no | — |
| m16 | C2 | no | no | no | 1 | — | no | — |
| m17 | A | yes | no | yes | 0 | 16 | no | — |
| m17 | B | yes | no | yes | 0 | 16 | no | — |
| m17 | C | yes | no | yes | 0 | 15 | no | — |
| m17 | C2 | yes | no | yes | 0 | 15 | no | — |
| m18 | A | no | no | no | 1 | — | no | — |
| m18 | B | no | no | no | 1 | — | no | — |
| m18 | C | no | no | no | 1 | — | no | — |
| m18 | C2 | no | no | no | 1 | — | no | — |
| m19 | A | no | yes | yes | 1 | 41 | no | — |
| m19 | B | no | yes | yes | 1 | 41 | no | — |
| m19 | C | no | yes | yes | 1 | 41 | no | — |
| m19 | C2 | yes | no | yes | 0 | 25 | no | — |
| m20 | A | no | no | no | 1 | — | no | — |
| m20 | B | no | no | no | 1 | — | no | — |
| m20 | C | yes | no | yes | 0 | 3 | no | — |
| m20 | C2 | yes | no | yes | 0 | 6 | no | — |

`accepted chars` is the character count of the compiled proof body. A dash means no proof compiled.
