# Middle-band model test, fourth attempt (mid4): condition D, layer required

Date: 2026-12-22. Model: built-in free `deepseek-v4.1-flash` (`openhands/deepseek-v4.1-flash`,
wire name `deepseek-v4.1-flash`), `max_tokens` 1024, `reasoning_effort: none`, charged cost USD 0.00.
Each item gets one initial attempt and at most one repair round. The layer constructs and the 20
lemmas are unchanged. The work is on branch `maith-mid4-condition-d`, created from
`maith-wiring-mid3`; PR #132 stays a draft and was not changed or merged.

## Condition D rule and checker

Condition D uses the fixed layer wiring (`import MaithRepr.Basic`, `open MaithRepr.R`) and adds one
requirement:

- The proof must use at least one MaithRepr construct: `steps`, `calc_block`, `close_from`,
  `unfold_norm`, or `finish`. A plain `simp`, `omega`, `decide`, or other proof with no layer
  construct is rejected.
- Plain tactics may be mixed with a layer construct. All other C rules still apply (no `exact?` or
  `aesop`, no `sorry`/`admit`/`axiom`, and `close_from` keeps its bounded behavior).

The checker enforces this in `validate_proof` via `require_layer_constructs` for condition D. A proof
with no layer construct gets a validation error before compilation, so it cannot be accepted. The
checker already records `used_layer` for every attempt and accepted proof. No scoring rule was changed:
an item succeeds only when the proof passes validation and compiles.

## Results

| condition | n | one-shot | fixed by repair | final compiled | median edits | total edits | median accepted chars | cap hits |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| D: layer required | 20 | 4/20 | 2/20 | **6/20** | 1 | 16 | 25.5 | 0 |

Total calls: 36 (20 initial + 16 repair). Tokens: input 32,748, output 2,427, total 35,175.
Charged cost: USD 0.00. Per-item records: `runs/model-test-mid4/items/`.

## Per-item results

`attempts` shows each attempt's phase and the layer construct(s) found in its proof, or `plain`.
`accepted construct` is the construct actually in the compiled proof. `accepted chars` is the proof
body length in characters. `edits` is 1 when a repair round ran, 0 when one-shot success.

| id | compiled | attempts (layer constructs or plain) | accepted construct | accepted chars | accepted lines | edits | layer attempts failed to compile |
|---|---|---|---|---:|---:|---:|---:|
| m01 | no | initial:plain; repair:finish | — | — | — | 1 | 1 |
| m02 | no | initial:plain; repair:finish | — | — | — | 1 | 1 |
| m03 | yes | initial:steps | steps | 38 | 1 | 0 | 0 |
| m04 | no | initial:plain; repair:unfold_norm | — | — | — | 1 | 1 |
| m05 | yes | initial:unfold_norm | unfold_norm | 37 | 1 | 0 | 0 |
| m06 | no | initial:steps; repair:plain | — | — | — | 1 | 1 |
| m07 | no | initial:plain; repair:finish | — | — | — | 1 | 1 |
| m08 | no | initial:steps; repair:unfold_norm | — | — | — | 1 | 2 |
| m09 | no | initial:plain; repair:steps | — | — | — | 1 | 1 |
| m10 | no | initial:plain; repair:close_from | — | — | — | 1 | 1 |
| m11 | no | initial:steps; repair:unfold_norm | — | — | — | 1 | 2 |
| m12 | no | initial:unfold_norm; repair:unfold_norm | — | — | — | 1 | 2 |
| m13 | no | initial:steps; repair:steps | — | — | — | 1 | 2 |
| m14 | no | initial:plain; repair:close_from | — | — | — | 1 | 1 |
| m15 | yes | initial:steps; repair:unfold_norm | unfold_norm | 24 | 1 | 1 | 1 |
| m16 | no | initial:steps; repair:steps | — | — | — | 1 | 2 |
| m17 | yes | initial:unfold_norm | unfold_norm | 17 | 1 | 0 | 0 |
| m18 | no | initial:steps; repair:steps | — | — | — | 1 | 2 |
| m19 | yes | initial:unfold_norm | unfold_norm | 27 | 1 | 0 | 0 |
| m20 | yes | initial:unfold_norm; repair:unfold_norm | unfold_norm | 22 | 1 | 1 | 1 |

## Attempts that tried the layer

- Total attempts: **36**.
- Attempts with at least one layer construct: **28**. Of these, **6 compiled and were accepted**, and
  **22 tried the layer and failed to compile**.
- Attempts with no layer construct: **8**. All 8 were rejected by the condition D validation rule
  before compilation (the model wrote plain Lean first).

Construct counts across attempts and accepted proofs:

| construct | attempts containing it | attempts that compiled | accepted proofs carried by it |
|---|---:|---:|---:|
| `steps` | 12 | 1 | 1 |
| `calc_block` | 0 | 0 | 0 |
| `close_from` | 2 | 0 | 0 |
| `unfold_norm` | 11 | 5 | 5 |
| `finish` | 3 | 0 | 0 |

The six accepted proofs are:

- `m03`: `steps [Int.cast_neg, Int.cast_natCast]` (38 chars).
- `m05`: `unfold_norm [SimpleGraph.deleteEdges]` (37 chars).
- `m15`: `unfold_norm [List.rdrop]` (24 chars; repair fixed an initial `steps` attempt).
- `m17`: `unfold_norm [box]` (17 chars).
- `m19`: `unfold_norm [IsVertexCover]` (27 chars).
- `m20`: `unfold_norm [Nat.log2]` (22 chars; repair removed an extra `decide` after `unfold_norm`
  had already closed the goal).

## Does the layer express these goals, and does it cost more lines?

The layer can express **6 of 20** goals under the required-layer rule. Where it succeeds, one
construct carries the proof in one line: `steps` on the direct cast rewrite (`m03`), and `unfold_norm`
on goals solved by unfolding a definition or predicate and simplifying (`m05`, `m15`, `m17`, `m19`,
`m20`). `close_from` and `finish` appeared in attempts but carried none of the accepted proofs, and
`calc_block` did not appear in any attempt. `finish` and `close_from` attempts often failed because
the goal needed a named hypothesis, an induction, or a rewrite path the construct did not search for.

Line cost: every accepted D proof is **1 line**. On the same items where plain A also had an accepted
proof in MID2, plain A used 1 line (`m03`, `m15`) or 2 lines (`m05`, `m17`, `m19`); all reference
proofs in `runs/model-test-mid2/reference-proofs.json` are 1 line. So the layer did not cost more
lines in these accepted proofs. It did cost more characters on some items (for example `m05` is 37
chars with `unfold_norm` versus 12 chars for the plain A proof; `m03` is 38 versus 35; `m15` is 24
versus 17), while `m19` is shorter (27 versus 41). Plain A failed `m20`; D succeeded there with one
`unfold_norm` line.

Comparison with the earlier runs: forcing the layer lowered success from C 10/20 and C2 10/20 (MID3)
and plain A 9/20 (MID2) to D **6/20**. The model often wrote a plain proof first (8 attempts were
rejected by the condition D rule), and after repair it often failed while trying to force a layer
construct into a goal that the construct could not close.

## Files

- Condition and checker: `tools/model_test_hard_prompts.json`, `tools/model_test.py`,
  `tools/model_test_mid2.py`
- Results: `runs/model-test-mid4/` (`summary.md`, `raw-results.json`, `prompts.json`, `items/`)
