# Maith Lean-layer model test — summary

Date: 2026-12-21. Model: `openhands/deepseek-v4.1-flash` (free managed profile).
Settings: temperature=0, reasoning_effort=`none`, max_tokens=1024, max repair rounds=1.

## Per condition

| condition | n | one-shot success | fixed by repair | final success | median edits | total edits | median accepted chars | cap hits |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A (20) | 20 | 17/20 | 1/20 | 18/20 | 0 | 3 | 19 | 0 |
| B (20) | 20 | 15/20 | 3/20 | 18/20 | 0 | 5 | 23.5 | 0 |
| C (20) | 20 | 17/20 | 0/20 | 17/20 | 0 | 3 | 15 | 0 |

Total calls: 71. Tokens: input 38119, output 1675, total 39794. Charged cost: USD 0.00.

## Per lemma

| lemma | condition | one-shot | fixed by repair | final | edits | accepted chars | cap hit | layer constructs |
|---|---|---|---|---|---:|---:|---|---|
| a01 | A | yes | no | yes | 0 | 21 | no | — |
| a01 | B | no | no | no | 1 | — | no | — |
| a01 | C | yes | no | yes | 0 | 19 | no | steps |
| a02 | A | no | no | no | 1 | — | no | — |
| a02 | B | yes | no | yes | 0 | 43 | no | — |
| a02 | C | yes | no | yes | 0 | 15 | no | steps |
| a03 | A | no | no | no | 1 | — | no | — |
| a03 | B | no | yes | yes | 1 | 57 | no | — |
| a03 | C | no | no | no | 1 | — | no | steps |
| a04 | A | no | yes | yes | 1 | 37 | no | — |
| a04 | B | no | no | no | 1 | — | no | — |
| a04 | C | no | no | no | 1 | — | no | calc_block |
| a05 | A | yes | no | yes | 0 | 4 | no | — |
| a05 | B | no | yes | yes | 1 | 32 | no | — |
| a05 | C | yes | no | yes | 0 | 58 | no | steps |
| a06 | A | yes | no | yes | 0 | 18 | no | — |
| a06 | B | yes | no | yes | 0 | 18 | no | — |
| a06 | C | yes | no | yes | 0 | 18 | no | — |
| a07 | A | yes | no | yes | 0 | 12 | no | — |
| a07 | B | yes | no | yes | 0 | 95 | no | — |
| a07 | C | yes | no | yes | 0 | 12 | no | — |
| b01 | A | yes | no | yes | 0 | 20 | no | — |
| b01 | B | yes | no | yes | 0 | 20 | no | — |
| b01 | C | yes | no | yes | 0 | 3 | no | — |
| b02 | A | yes | no | yes | 0 | 19 | no | — |
| b02 | B | yes | no | yes | 0 | 19 | no | — |
| b02 | C | yes | no | yes | 0 | 19 | no | steps |
| b03 | A | yes | no | yes | 0 | 22 | no | — |
| b03 | B | yes | no | yes | 0 | 22 | no | — |
| b03 | C | yes | no | yes | 0 | 22 | no | — |
| b04 | A | yes | no | yes | 0 | 5 | no | — |
| b04 | B | yes | no | yes | 0 | 5 | no | — |
| b04 | C | yes | no | yes | 0 | 5 | no | — |
| b05 | A | yes | no | yes | 0 | 5 | no | — |
| b05 | B | yes | no | yes | 0 | 5 | no | — |
| b05 | C | yes | no | yes | 0 | 5 | no | — |
| b06 | A | yes | no | yes | 0 | 28 | no | — |
| b06 | B | yes | no | yes | 0 | 28 | no | — |
| b06 | C | yes | no | yes | 0 | 5 | no | — |
| b07 | A | yes | no | yes | 0 | 19 | no | — |
| b07 | B | yes | no | yes | 0 | 19 | no | — |
| b07 | C | yes | no | yes | 0 | 15 | no | — |
| c01 | A | yes | no | yes | 0 | 4 | no | — |
| c01 | B | no | yes | yes | 1 | 25 | no | — |
| c01 | C | yes | no | yes | 0 | 176 | no | — |
| c02 | A | yes | no | yes | 0 | 26 | no | — |
| c02 | B | yes | no | yes | 0 | 26 | no | — |
| c02 | C | no | no | no | 1 | — | no | — |
| c03 | A | yes | no | yes | 0 | 75 | no | — |
| c03 | B | yes | no | yes | 0 | 75 | no | — |
| c03 | C | yes | no | yes | 0 | 81 | no | — |
| c04 | A | yes | no | yes | 0 | 10 | no | — |
| c04 | B | yes | no | yes | 0 | 10 | no | — |
| c04 | C | yes | no | yes | 0 | 10 | no | — |
| c05 | A | yes | no | yes | 0 | 10 | no | — |
| c05 | B | yes | no | yes | 0 | 10 | no | — |
| c05 | C | yes | no | yes | 0 | 10 | no | — |
| c06 | A | yes | no | yes | 0 | 166 | no | — |
| c06 | B | yes | no | yes | 0 | 182 | no | — |
| c06 | C | yes | no | yes | 0 | 167 | no | — |

`accepted chars` is the character count of the proof body that compiled (after the first attempt or the repair). A dash means no proof compiled. Character counts follow `tools/measure.py`: leading whitespace is stripped from each line, then lines are joined with newlines.
