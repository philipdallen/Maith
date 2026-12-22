# NEXT — how to test a model on this bench, and how to capture traces

This file is a plan. No model was called for the work in `RESULTS.md`; that run
measures text only. What follows is how to measure difficulty, and how to turn
proof attempts into candidate rules.

## 1. The question, stated so it can fail

For a fixed model and a fixed budget:

> Does writing through the layer make a model's Lean proofs more likely to
> compile, and shorter, than writing plain Lean?

Two outcomes would make the answer "no": the layer arm compiles no more often,
or it compiles more often only because the layer's surface form hands the model
the lemma name.

## 2. Bench format

Add one machine-readable manifest, `bench/manifest.json`, with one entry per
lemma:

```json
{
  "id": "a04",
  "statement": "theorem a04 {M : Type*} [CommMonoid M] (x y z : M) : x * y * z = z * (y * x)",
  "imports": ["Mathlib"],
  "plain_reference": "Bench.Algebra.a04_plain",
  "layer_reference": "Bench.Algebra.a04_layer",
  "forms": ["plain", "layer"]
}
```

The statement is the same string in both arms. Only the instructions and the
available vocabulary differ.

## 3. Arms

Run all arms on the same 20 lemmas, in shuffled order, with the same sample
count and the same compile budget (say 5 repair rounds per sample).

| arm | instruction | available |
|---|---|---|
| P | "Prove this in Lean 4 with Mathlib." | plain Lean |
| L | "Prove this in Lean 4 with Mathlib, using the layer's constructs." | layer + plain Lean |
| L− | "Prove this with the layer, but you may not use `finish`." | layer minus the battery |
| C | "Prove this in Lean 4 with Mathlib. You may use `exact?`, `apply?`, `simp?`, `omega`, `aesop`." | plain Lean + search tactics |
| C+ | arm C, plus the layer's documentation, but the layer itself is removed | plain Lean + search + the same words |

Arm **C** is the important control. The layer's surface form is itself a hint:
`steps [mul_inv_rev]` names the lemma that the plain arm has to find. Comparing P
against L measures "hint plus mechanism". Comparing C against L measures
"mechanism, given the same hints". If L only beats P and not C, the win is the
vocabulary, not the layer.

Arm **C+** separates two more things: whether the model benefits from the *words*
(the codebook) or from the *mechanism* (the elaborator doing the rewriting).

## 4. Metrics

Per sample, per lemma:

- `compiled` — the proof builds with no `sorry` and no new axiom
  (`#print axioms` must stay inside `propext`, `Classical.choice`, `Quot.sound`);
- `repair_rounds` — compile-fix cycles used;
- `chars`, `lines` — of the accepted proof;
- `names` — identifier tokens containing `.` or `_`, as in `tools/measure.py`;
- `used_layer` — whether any layer construct appears;
- `wall_ms`, `tokens_in`, `tokens_out`.

Report `pass@1`, `pass@k`, median repair rounds, and median characters, with
bootstrap intervals over lemmas. Twenty lemmas is small; treat differences under
about 15 % as noise.

## 5. The codebook problem

Phil's point: each representation is a new way to ask, so a model may already
know the lemma when it sees the layer's form. Three consequences for the design.

1. **Do not treat a layer win as a capability win.** The layer narrows the
   search space. That may be the whole benefit, and it is worth knowing, but it
   is a different claim from "the layer proves things Lean cannot".
2. **Give the plain arm the same information in a different shape.** Arm C and
   arm C+ exist for this. If the model does better with `steps [mul_inv_rev]`
   than with "you may use `exact?`", the representation is doing work. If it
   does equally well once it is told to use `exact?`, the layer is a shortcut
   for a search the model can already run.
3. **Test the form without the mechanism.** A third arm can present the layer's
   *syntax* as a comment: "the intended proof is `steps [mul_inv_rev]`", with the
   layer unavailable. If the model then writes plain `rw [mul_inv_rev]`, the
   form alone was the hint. If it cannot, the mechanism is carrying the work.

## 6. Capturing traces

`docs/decisions/LOG.md` DEC-029 records that proof-term and trace extraction is
missing. The layer is the easiest place to add it, because every construct
already walks the goal state step by step.

For each attempt, emit one JSON line per step:

```json
{"lemma": "a04", "arm": "L", "sample": 2, "step": 1,
 "goal_before": "x * y * z = z * (y * x)",
 "construct": "calc_block", "rule": "mul_comm (x * y) z",
 "goal_after": "z * (x * y) = z * (y * x)",
 "closed": false, "elapsed_us": 410}
```

Two ways to get this, in order of preference:

1. **Instrument the layer.** Add a `set_option maith.trace true` branch in
   `evalSteps`, `evalCalcBlock`, `evalCloseFrom`, `evalUnfoldNorm`, `evalFinish`
   that logs `(goal before, rule, goal after)` after each iteration. The data is
   already computed there: `steps` has `cur` and `res.eNew`, `calc_block` has
   `curLhs` and the rewritten left-hand side, `close_from` has the goal and the
   fact that closed it.
2. **Read Lean's info trees.** `set_option trace.Elab.step true` and an
   `InfoTree` walk over the command's syntax give tactic states without touching
   the layer, at the cost of much noisier records.

For the plain arm, capture the same fields from `InfoTree` nodes, or run the
plain proof through `simp?` / `rw?` traces. If plain traces are too noisy, run
the trace experiment only on arm L and treat it as a source of candidate rules,
not as a controlled comparison.

Store traces as `traces/<date>/<arm>/<lemma>-<sample>.jsonl`. They are large;
keep them out of git.

## 7. Turning traces into rules

A rule is a candidate macro or lemma bundle. Look for:

- **repeated tails** — the same (goal shape, rule) pair closing many goals, for
  example "chain ends in `rfl`" or "`apply le_trans` then `assumption` twice";
- **repeated heads** — the same first move on a goal family, for example
  "`ext x` then `simp only [Set.mem_inter_iff]`";
- **near misses** — chains that fail on the last step with one goal left, which
  suggest a missing closer in `finish`;
- **battery gaps** — goals where `finish` failed but a plain tactic worked,
  which suggest a tactic to add to the battery.

Each candidate then goes through a small gate, in the spirit of the old
axiom-rewrite pipeline but with kernel-checked outcomes instead of axioms:

1. **Compiles** — the new rule closes at least the goals it was mined from.
2. **Does not weaken** — `#print axioms` on every affected theorem stays inside
   the standard three axioms.
3. **Shortens or fixes** — re-run `tools/measure.py` and the bench; the rule
   must reduce characters or turn a failure into a success, on at least two
   lemmas, and must not lengthen any.
4. **Is not a relabelled tactic** — if the rule is exactly an existing tactic,
   delete it and document the tactic instead.

## 8. Order of work

1. Instrument the layer (item 6.1) and confirm the trace on the 20 existing
   layer proofs. This is cheap and does not need a model.
2. Build `bench/manifest.json` and the runner, and dry-run it with the reference
   proofs substituted for model output, to check the harness scores 20/20.
3. Run arms P and L on one small model. Only then add arms C and C+.
4. Mine traces from step 3, propose rules, and gate them as in item 7.

## 9. What would count as a positive result

- L compiles more often than P at equal budget, and
- L stays ahead of C, so the gain is not just "use `exact?`", and
- the traces yield at least one rule that passes the gate and shortens the bench.

Anything less is a null result. Given `RESULTS.md`, the prior should be that
lengths will not improve against the best one-liner, and that any gain will show
up as fewer failed attempts rather than shorter text.

## 10. Notes from the hard-bench run

1. Condition C never used a layer construct in 40 attempts, so that run did
   not cleanly test the layer. The next run should give the model a one-line
   cheat sheet of the five construct names and shapes in the C prompt, and keep
   a no-cheat-sheet arm for comparison.
2. The hard bench now gives 0/20 in every condition. The next bench needs a
   middle band, about 10 to 14 line proofs built from named lemmas, so the model
   sometimes succeeds.
