# RESULTS — a representation layer for small Lean proofs

Date: 2026-12-21. Toolchain: `leanprover/lean4:v4.31.0`, Mathlib `v4.31.0`.

## What was built

A Lake package `maith-repr` with five constructs. Each one is a Lean macro or
elaborator that expands to ordinary terms and tactics, so the kernel still
checks every proof. Nothing is axiomatised, nothing is `sorry`.

| construct | what it does |
|---|---|
| `steps [r₁, r₂, …]` (optionally `at h₁ h₂`) | applies a list of named rewrite rules in order; `← r` rewrites backwards; closes the goal with `rfl` if the chain lands there |
| `calc_block` / `\| rule` … | vertical chain like `calc`, but the intermediate terms are computed by rewriting, so the author never types them |
| `close_from [f₁, …]` | closes the goal from named facts: each as `exact`, then `assumption`, `rfl`, then each fact as `apply` with the subgoals closed the same way (depth 2) |
| `unfold_norm [d₁, …]` | `simp only` with the named definitions, then `ring_nf` / `omega` / `norm_num` / `assumption` / `rfl` |
| `finish [f₁, …]` | tries a fixed battery: `simp_all only [facts]`, `rfl`, `assumption`, `contradiction`, `omega`, `ring`, `norm_num`, `decide`, `positivity`, `simp_all`, `simp` |

## What compiled

All 20 lemmas compiled twice, plain and through the layer: 40 theorems, no
errors. `lake build` finishes in about 20 s on a warm Mathlib cache.

Kernel audit (`tests/Audit.lean`, `#print axioms` on all 40):

- no `sorryAx`;
- the only axioms used are `propext`, `Classical.choice`, `Quot.sound`, the
  standard Mathlib axioms. No new axioms were introduced by the layer.

The four constructs also fail loudly when they should. `tests/Diagnostics.lean`
holds four deliberately wrong proofs; each produces a message that names the
failing step:

```
steps: step 2 of 2 failed (rule `Nat.add_zero`).
calc_block: step 2 (`Nat.add_zero`) did not apply to n
close_from: could not close the goal from [`h].
finish: no closer in the battery worked on this goal.
```

## Length

Two plain baselines are reported, because the honest answer depends on which
one you mean.

- **plain** — the proof written in the bench, as a learner at Phil's level would
  write it: name the lemma, give its arguments.
- **best plain** — the shortest of a fixed set of standard one-liners
  (`rfl`, `simp`, `omega`, `ring`, `ac_rfl`, `aesop`, `group`, `rw [lemma]`,
  `exact lemma args`), found by compiling all of them (`tools/probe.py`). This is
  the fair "what an expert would type" baseline.

| lemma | plain ch | plain ln | best plain | best one-liner | layer ch | layer ln | vs natural | vs best | plain names | layer names |
|---|---|---|---|---|---|---|---|---|---|---|
| a01 | 16 | 1 | 4 | `simp` | 19 | 1 | +3 | +15 | 1 | 1 |
| a02 | 19 | 1 | 12 | `rw [mul_pow]` | 15 | 1 | -4 | +3 | 1 | 1 |
| a03 | 19 | 1 | 12 | `rw [div_div]` | 15 | 1 | -4 | +3 | 1 | 1 |
| a04 | 98 | 2 | 6 | `ac_rfl` | 46 | 3 | -52 | +40 | 3 | 2 |
| a05 | 30 | 1 | 4 | `simp` | 6 | 1 | -24 | +2 | 1 | 0 |
| a06 | 18 | 1 | 6 | `ac_rfl` | 16 | 1 | -2 | +10 | 1 | 1 |
| a07 | 19 | 1 | 12 | `rw [pow_add]` | 15 | 1 | -4 | +3 | 1 | 1 |
| b01 | 20 | 1 | 3 | `rfl` | 6 | 1 | -14 | +3 | 1 | 0 |
| b02 | 19 | 1 | 4 | `simp` | 6 | 1 | -13 | +2 | 1 | 0 |
| b03 | 22 | 1 | 5 | `omega` | 6 | 1 | -16 | +1 | 1 | 0 |
| b04 | 15 | 1 | 4 | `ring` | 6 | 1 | -9 | +2 | 1 | 0 |
| b05 | 80 | 2 | 5 | `omega` | 40 | 3 | -40 | +35 | 3 | 2 |
| b06 | 28 | 1 | 4 | `simp` | 6 | 1 | -22 | +2 | 1 | 0 |
| b07 | 19 | 1 | 4 | `simp` | 6 | 1 | -13 | +2 | 1 | 0 |
| c01 | 25 | 1 | 3 | `rfl` | 21 | 1 | -4 | +18 | 1 | 1 |
| c02 | 27 | 1 | 4 | `simp` | 6 | 1 | -21 | +2 | 1 | 0 |
| c03 | 25 | 1 | 25 | `exact Set.compl_inter A B` | 23 | 1 | -2 | -2 | 1 | 1 |
| c04 | 20 | 1 | 4 | `simp` | 6 | 1 | -14 | +2 | 1 | 0 |
| c05 | 10 | 1 | 5 | `aesop` | 18 | 1 | +8 | +13 | 0 | 0 |
| c06 | 56 | 3 | 5 | `aesop` | 58 | 3 | +2 | +53 | 2 | 2 |

Totals over 20 lemmas:

| measure | natural plain | best plain | layer |
|---|---|---|---|
| characters | 585 | 131 | 340 |
| lines | 24 | 20 | 26 |
| lemma names recalled | 24 | — | 13 |

- Layer vs natural plain: **−245 characters (−41.9 %)**, shorter on 17 of 20.
- Layer vs best plain: **+209 characters (+159 %)**, shorter on 1 of 20
  (c03, by two characters, because `steps [Set.compl_inter]` does not need the
  explicit arguments `A B` that `exact` does).
- The natural baseline needed **35 failed one-liner attempts** across the 20
  lemmas before the working one appeared, in the order `rfl`, `simp`, `omega`,
  `ring`, `ac_rfl`, `group`, `aesop`, `rw [lemma]`, `exact lemma args`.

Lines are nearly identical: 24 plain, 20 best plain, 26 layer. The two extra
layer lines are the vertical blocks in a04 and b05, which buy the shorter
character counts.

## Where the layer helped

**Against what a learner writes.** On this bench the layer cut the text by 42 %
and the number of library names the author must supply from 24 to 13. Most of
that comes from `finish`: seven lemmas (`b01`, `b02`, `b03`, `b04`, `b06`,
`b07`, `c02`, `c04`) collapse to one word, where the natural proof had to name
`Nat.add_zero`, `Nat.mul_one`, `Nat.add_comm`, `two_mul`, `Nat.add_sub_cancel`,
`Int.neg_neg`, `Set.subset_union_left`, `Set.sdiff_self`.

**Intermediate terms.** `calc_block` removed the longest single cost: typing the
intermediate expressions of a `calc` chain. a04 goes from 98 to 46 characters
and b05 from 80 to 40, because the layer computes `z * (x * y)` and `n + m`
instead of asking the author to write them.

**Argument order.** `steps [Set.compl_inter]` beat `exact Set.compl_inter A B`.
The layer reads the arguments off the goal, so the author does not have to know
that the sets come first.

**Errors.** This is the clearest gain and it is not visible in the character
count. Plain Lean says `rewrite failed: did not find an occurrence of the
pattern`. The layer says which step of how many failed, what the goal was at
that step, and which rule was being applied. For a learner debugging a chain,
that is the difference between a hint and a wall.

## Where it did not help

**Against the best one-liner it loses almost everywhere.** Lean's batteries are
short and strong. `simp`, `rfl`, `omega`, `ring`, `ac_rfl`, `aesop` are three to
six characters and they closed 19 of the 20 goals. A layer call cannot beat a
four-character tactic, and here it usually did not: only c03 came out shorter.

**`finish` is not new capability.** It is a dispatcher over tactics that already
exist. It saves the author from *choosing* (`simp`? `omega`? `ring`?), which is
real for a beginner, but it adds no proving power. When no battery applies it
fails, exactly as the plain tactics would.

**`close_from` is longer than the term it replaces.** c05: plain `hf h` is 10
characters; `close_from [hf, h]` is 18. The layer buys legibility (it says "use
these two facts") and pays in length. It also only handles goals that are
already in final form: it does not `intro`, so it cannot start a subset or
function goal.

**`unfold_norm` was a tie.** c06 is 58 vs 56: `unfold_norm [Set.mem_inter_iff,
Set.mem_union]` is two characters longer than `simp only [...]` and does the
same work. Its value would appear only when the plain version needs several
tactics in sequence, and this bench has no such case.

**Two lemmas got worse**: c05 (+8) and c06 (+2). Both are cases where plain Lean
already had a short, exact answer.

## Caveats

1. **Character counts are a blunt instrument.** `simp` (4) against `finish` (6)
   is a two-character difference that carries no information. Renaming `finish`
   to `fin` would flip several rows. The decision-count column (names recalled)
   is the more meaningful one, and it too is approximate: it counts identifier
   tokens containing `.` or `_`.
2. **The natural baseline is a judgement.** I wrote the plain proofs as a
   learner would, naming lemmas and their arguments. Someone could fairly say
   the learner should have been told to try `simp` first. That is why the best
   plain column exists: it removes the judgement and shows the ceiling.
3. **20 lemmas is small, and they are small lemmas.** Everything here is one or
   two steps from a Mathlib fact. On longer goals the balance could change,
   because `calc_block` saves more when the intermediate terms are big.
4. **No model was run.** This measures text, not difficulty. Whether the layer
   makes proofs *easier to produce* for a person or a model is the next
   experiment, and `docs/NEXT.md` describes it.

## Answer to the question

Writing through this layer does not make small Lean proofs shorter than the best
plain Lean. It makes them shorter than what a learner writes without help, and
it changes what the author has to know: fewer lemma names, no argument order, no
choice of battery, and a step-indexed error when a chain breaks. The measurable
win is on intermediate terms (`calc_block`, −40 % on the two chain lemmas) and
on recall (24 → 13 names). The measurable loss is against `simp`/`omega`/
`ac_rfl`, which stay shorter than any layer call.
