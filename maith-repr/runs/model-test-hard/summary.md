# Maith Lean-layer model test — summary

Date: 2026-12-21. Model: `openhands/deepseek-v4.1-flash` (free managed profile).
Settings: temperature=0, reasoning_effort=`none`, max_tokens=1024, max repair rounds=1.

## Per condition

| condition | n | one-shot success | fixed by repair | final success | median edits | total edits | median accepted chars | cap hits |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A (20) | 20 | 0/20 | 0/20 | 0/20 | 1 | 20 | None | 0 |
| B (20) | 20 | 0/20 | 0/20 | 0/20 | 1 | 20 | None | 0 |
| C (20) | 20 | 0/20 | 0/20 | 0/20 | 1 | 20 | None | 1 |

Total calls: 120. Tokens: input 91132, output 20276, total 111408. Charged cost: USD 0.00.

Cap hits: h05-C-initial

## Per lemma

| lemma | condition | one-shot | fixed by repair | final | edits | accepted chars | cap hit | layer constructs |
|---|---|---|---|---|---:|---:|---|---|
| h01 | A | no | no | no | 1 | — | no | — |
| h01 | B | no | no | no | 1 | — | no | — |
| h01 | C | no | no | no | 1 | — | no | — |
| h02 | A | no | no | no | 1 | — | no | — |
| h02 | B | no | no | no | 1 | — | no | — |
| h02 | C | no | no | no | 1 | — | no | — |
| h03 | A | no | no | no | 1 | — | no | — |
| h03 | B | no | no | no | 1 | — | no | — |
| h03 | C | no | no | no | 1 | — | no | — |
| h04 | A | no | no | no | 1 | — | no | — |
| h04 | B | no | no | no | 1 | — | no | — |
| h04 | C | no | no | no | 1 | — | no | — |
| h05 | A | no | no | no | 1 | — | no | — |
| h05 | B | no | no | no | 1 | — | no | — |
| h05 | C | no | no | no | 1 | — | yes | — |
| h06 | A | no | no | no | 1 | — | no | — |
| h06 | B | no | no | no | 1 | — | no | — |
| h06 | C | no | no | no | 1 | — | no | — |
| h07 | A | no | no | no | 1 | — | no | — |
| h07 | B | no | no | no | 1 | — | no | — |
| h07 | C | no | no | no | 1 | — | no | — |
| h08 | A | no | no | no | 1 | — | no | — |
| h08 | B | no | no | no | 1 | — | no | — |
| h08 | C | no | no | no | 1 | — | no | — |
| h09 | A | no | no | no | 1 | — | no | — |
| h09 | B | no | no | no | 1 | — | no | — |
| h09 | C | no | no | no | 1 | — | no | — |
| h10 | A | no | no | no | 1 | — | no | — |
| h10 | B | no | no | no | 1 | — | no | — |
| h10 | C | no | no | no | 1 | — | no | — |
| h11 | A | no | no | no | 1 | — | no | — |
| h11 | B | no | no | no | 1 | — | no | — |
| h11 | C | no | no | no | 1 | — | no | — |
| h12 | A | no | no | no | 1 | — | no | — |
| h12 | B | no | no | no | 1 | — | no | — |
| h12 | C | no | no | no | 1 | — | no | — |
| h13 | A | no | no | no | 1 | — | no | — |
| h13 | B | no | no | no | 1 | — | no | — |
| h13 | C | no | no | no | 1 | — | no | — |
| h14 | A | no | no | no | 1 | — | no | — |
| h14 | B | no | no | no | 1 | — | no | — |
| h14 | C | no | no | no | 1 | — | no | — |
| h15 | A | no | no | no | 1 | — | no | — |
| h15 | B | no | no | no | 1 | — | no | — |
| h15 | C | no | no | no | 1 | — | no | — |
| h16 | A | no | no | no | 1 | — | no | — |
| h16 | B | no | no | no | 1 | — | no | — |
| h16 | C | no | no | no | 1 | — | no | — |
| h19 | A | no | no | no | 1 | — | no | — |
| h19 | B | no | no | no | 1 | — | no | — |
| h19 | C | no | no | no | 1 | — | no | — |
| h20 | A | no | no | no | 1 | — | no | — |
| h20 | B | no | no | no | 1 | — | no | — |
| h20 | C | no | no | no | 1 | — | no | — |
| h21 | A | no | no | no | 1 | — | no | — |
| h21 | B | no | no | no | 1 | — | no | — |
| h21 | C | no | no | no | 1 | — | no | — |
| h22 | A | no | no | no | 1 | — | no | — |
| h22 | B | no | no | no | 1 | — | no | — |
| h22 | C | no | no | no | 1 | — | no | — |

`accepted chars` is the character count of the proof body that compiled (after the first attempt or the repair). A dash means no proof compiled. Character counts follow `tools/measure.py`: leading whitespace is stripped from each line, then lines are joined with newlines.
