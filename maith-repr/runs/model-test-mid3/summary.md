# Maith Lean-layer model test (mid-band v2) — summary

Date: 2026-12-22. Model: `openhands/deepseek-v4.1-flash` (free managed profile).
Settings: temperature=0, reasoning_effort=`none`, max_tokens=1024, max repair rounds=1.

## Per condition

| condition | n | one-shot success | fixed by repair | final success | median edits | total edits | median accepted chars | cap hits |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| C (20) | 20 | 7/20 | 3/20 | 10/20 | 1 | 13 | 38 | 0 |
| C2 (20) | 20 | 8/20 | 2/20 | 10/20 | 1 | 12 | 36.5 | 0 |

Total calls: 65. Tokens: input 60291, output 4425, total 64716. Charged cost: USD 0.00.

## Per lemma

| lemma | condition | one-shot | fixed by repair | final | edits | accepted chars | cap hit | layer constructs |
|---|---|---|---|---|---:|---:|---|---|
| m01 | C | no | no | no | 1 | — | no | — |
| m01 | C2 | no | no | no | 1 | — | no | — |
| m02 | C | no | no | no | 1 | — | no | — |
| m02 | C2 | no | no | no | 1 | — | no | — |
| m03 | C | yes | no | yes | 0 | 35 | no | — |
| m03 | C2 | yes | no | yes | 0 | 35 | no | — |
| m04 | C | no | no | no | 1 | — | no | — |
| m04 | C2 | no | no | no | 1 | — | no | — |
| m05 | C | yes | no | yes | 0 | 26 | no | — |
| m05 | C2 | yes | no | yes | 0 | 38 | no | — |
| m06 | C | no | no | no | 1 | — | no | — |
| m06 | C2 | no | no | no | 1 | — | no | — |
| m07 | C | yes | no | yes | 0 | 158 | no | — |
| m07 | C2 | yes | no | yes | 0 | 158 | no | — |
| m08 | C | no | no | no | 1 | — | no | — |
| m08 | C2 | no | no | no | 1 | — | no | — |
| m09 | C | yes | no | yes | 0 | 117 | no | — |
| m09 | C2 | yes | no | yes | 0 | 117 | no | — |
| m10 | C | yes | no | yes | 0 | 67 | no | — |
| m10 | C2 | yes | no | yes | 0 | 68 | no | — |
| m11 | C | no | no | no | 1 | — | no | — |
| m11 | C2 | no | no | no | 1 | — | no | — |
| m12 | C | no | no | no | 1 | — | no | — |
| m12 | C2 | no | no | no | 1 | — | no | — |
| m13 | C | no | yes | yes | 1 | 101 | no | — |
| m13 | C2 | no | yes | yes | 1 | 101 | no | — |
| m14 | C | no | no | no | 1 | — | no | — |
| m14 | C2 | no | no | no | 1 | — | no | — |
| m15 | C | no | yes | yes | 1 | 17 | no | — |
| m15 | C2 | no | yes | yes | 1 | 12 | no | — |
| m16 | C | no | no | no | 1 | — | no | — |
| m16 | C2 | no | no | no | 1 | — | no | — |
| m17 | C | yes | no | yes | 0 | 15 | no | — |
| m17 | C2 | yes | no | yes | 0 | 15 | no | — |
| m18 | C | no | no | no | 1 | — | no | — |
| m18 | C2 | no | no | no | 1 | — | no | — |
| m19 | C | no | yes | yes | 1 | 41 | no | — |
| m19 | C2 | yes | no | yes | 0 | 25 | no | — |
| m20 | C | yes | no | yes | 0 | 6 | no | — |
| m20 | C2 | yes | no | yes | 0 | 22 | no | unfold_norm |

`accepted chars` is the character count of the compiled proof body. A dash means no proof compiled.
