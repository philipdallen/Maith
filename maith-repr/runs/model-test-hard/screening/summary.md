# Maith Lean-layer model test — summary

Date: 2026-12-21. Model: `openhands/deepseek-v4.1-flash` (free managed profile).
Settings: temperature=0, reasoning_effort=`none`, max_tokens=1024, max repair rounds=1.

## Per condition

| condition | n | one-shot success | fixed by repair | final success | median edits | total edits | median accepted chars | cap hits |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A (32) | 32 | 4/32 | 0/32 | 4/32 | 1 | 28 | 73.5 | 0 |
| B (0) | 0 | 0/0 | 0/0 | 0/0 | None | 0 | None | 0 |
| C (0) | 0 | 0/0 | 0/0 | 0/0 | None | 0 | None | 0 |

Total calls: 60. Tokens: input 38116, output 9368, total 47484. Charged cost: USD 0.00.

## Per lemma

| lemma | condition | one-shot | fixed by repair | final | edits | accepted chars | cap hit | layer constructs |
|---|---|---|---|---|---:|---:|---|---|
| h01 | A | no | no | no | 1 | — | no | — |
| h02 | A | no | no | no | 1 | — | no | — |
| h03 | A | no | no | no | 1 | — | no | — |
| h04 | A | no | no | no | 1 | — | no | — |
| h05 | A | no | no | no | 1 | — | no | — |
| h06 | A | no | no | no | 1 | — | no | — |
| h07 | A | no | no | no | 1 | — | no | — |
| h08 | A | no | no | no | 1 | — | no | — |
| h09 | A | no | no | no | 1 | — | no | — |
| h10 | A | no | no | no | 1 | — | no | — |
| h11 | A | no | no | no | 1 | — | no | — |
| h12 | A | no | no | no | 1 | — | no | — |
| h13 | A | no | no | no | 1 | — | no | — |
| h14 | A | no | no | no | 1 | — | no | — |
| h15 | A | no | no | no | 1 | — | no | — |
| h16 | A | no | no | no | 1 | — | no | — |
| h17 | A | yes | no | yes | 0 | 40 | no | — |
| h18 | A | yes | no | yes | 0 | 40 | no | — |
| h19 | A | no | no | no | 1 | — | no | — |
| h20 | A | no | no | no | 1 | — | no | — |
| h21 | A | no | no | no | 1 | — | no | — |
| h22 | A | no | no | no | 1 | — | no | — |
| h23 | A | no | no | no | 1 | — | no | — |
| h24 | A | no | no | no | 1 | — | no | — |
| h25 | A | no | no | no | 1 | — | no | — |
| h26 | A | no | no | no | 1 | — | no | — |
| h27 | A | no | no | no | 1 | — | no | — |
| h28 | A | no | no | no | 1 | — | no | — |
| h29 | A | yes | no | yes | 0 | 107 | no | — |
| h30 | A | yes | no | yes | 0 | 142 | no | — |
| h31 | A | no | no | no | 1 | — | no | — |
| h32 | A | no | no | no | 1 | — | no | — |

`accepted chars` is the character count of the proof body that compiled (after the first attempt or the repair). A dash means no proof compiled. Character counts follow `tools/measure.py`: leading whitespace is stripped from each line, then lines are joined with newlines.
