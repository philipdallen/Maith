# Maith Lean-layer model test (mid-band v2) — summary

Date: 2026-12-22. Model: `openhands/deepseek-v4.1-flash` (free managed profile).
Settings: temperature=0, reasoning_effort=`none`, max_tokens=1024, max repair rounds=1.

## Per condition

| condition | n | one-shot success | fixed by repair | final success | median edits | total edits | median accepted chars | cap hits |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| D (20) | 20 | 4/20 | 2/20 | 6/20 | 1 | 16 | 25.5 | 0 |

Total calls: 36. Tokens: input 32748, output 2427, total 35175. Charged cost: USD 0.00.

## Per lemma

| lemma | condition | one-shot | fixed by repair | final | edits | accepted chars | cap hit | layer constructs |
|---|---|---|---|---|---:|---:|---|---|
| m01 | D | no | no | no | 1 | — | no | finish |
| m02 | D | no | no | no | 1 | — | no | finish |
| m03 | D | yes | no | yes | 0 | 38 | no | steps |
| m04 | D | no | no | no | 1 | — | no | unfold_norm |
| m05 | D | yes | no | yes | 0 | 37 | no | unfold_norm |
| m06 | D | no | no | no | 1 | — | no | steps |
| m07 | D | no | no | no | 1 | — | no | finish |
| m08 | D | no | no | no | 1 | — | no | steps, unfold_norm |
| m09 | D | no | no | no | 1 | — | no | steps |
| m10 | D | no | no | no | 1 | — | no | close_from |
| m11 | D | no | no | no | 1 | — | no | steps, unfold_norm |
| m12 | D | no | no | no | 1 | — | no | unfold_norm |
| m13 | D | no | no | no | 1 | — | no | steps |
| m14 | D | no | no | no | 1 | — | no | close_from |
| m15 | D | no | yes | yes | 1 | 24 | no | steps, unfold_norm |
| m16 | D | no | no | no | 1 | — | no | steps |
| m17 | D | yes | no | yes | 0 | 17 | no | unfold_norm |
| m18 | D | no | no | no | 1 | — | no | steps |
| m19 | D | yes | no | yes | 0 | 27 | no | unfold_norm |
| m20 | D | no | yes | yes | 1 | 22 | no | unfold_norm |

`accepted chars` is the character count of the compiled proof body. A dash means no proof compiled.
