# Prior work note: auditing AI-assisted formalization with Lean 4

This note records prior work, not Maith results. References: arXiv:2612.27579, "Auditing AI-Assisted Mathematical Formalization with Lean 4".

## What the paper reports

- A single 25-item case study.
- In one autonomous run, 3 of 25 items were accepted; one repair-exhausted theorem left 21 dependency-blocked items untried.
- One item failed because of an audit defect, not because of the model.
- The axiom audit was restricted to `Classical.choice`, `Quot.sound`, and `propext`.
- In a 47-pair reviewer test, Gemini scored 47 of 47 and Grok 46 of 47, with all 32 semantic-change pairs caught.

## Limits

- One case, with one trajectory per stage.
- Reviewer model versions were not recorded.
- The pair set was built by the authors.
- The reconstruction reader was not independent.

These are prior work, not baseline facts for Maith. Maith's own MID2, MID3, MID4, and replay numbers carry the evidence for Maith.
