# maith-repr — a small representation layer for Lean 4

Five macros/elaborators that expand to ordinary Lean terms and tactics, plus a
20-lemma bench with a plain proof and a layer proof for every lemma.

The kernel checks everything. There are no new axioms and no `sorry`.

- `RESULTS.md` — what compiled, length tables, where the layer helped and where
  it did not.
- `docs/NEXT.md` — how to test a model on this bench with and without the layer,
  and how to capture traces to mine new rules.

## Requirements

- [elan](https://github.com/leanprover/elan) (the Lean version manager)
- about 8 GB free disk for the Mathlib cache
- Python 3 for the measurement scripts

## Setup

```bash
# 1. Lean toolchain, pinned by lean-toolchain
curl -sSfL https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh | sh -s -- -y
export PATH="$HOME/.elan/bin:$PATH"

# 2. Mathlib, pinned by lakefile.lean / lake-manifest.json
lake update

# 3. Prebuilt Mathlib oleans (7-8 GB, a few minutes)
lake exe cache get
```

`lean-toolchain` pins `leanprover/lean4:v4.31.0`; `lakefile.lean` requires
Mathlib `v4.31.0`. `lake-manifest.json` is committed, so `lake update` is only
needed if you change the pins.

## Check everything

```bash
tests/check.sh
```

It runs four checks and prints `ALL CHECKS PASSED` at the end:

1. `lake build` succeeds (library + bench, about 20 s on a warm cache);
2. `tests/Audit.lean` prints the axioms of all 40 theorems, finds no `sorryAx`,
   and lists only `propext`, `Classical.choice`, `Quot.sound`;
3. `tests/Constructs.lean` closes one positive example per construct,
   including `steps [← h]` and `steps [h] at h₁ h₂`;
4. `tools/measure.py` finds 20 plain/layer pairs;
5. `tests/Diagnostics.lean` fails with the four expected error messages.

## Model test

See `docs/MODEL_TEST.md` for the 20-lemma, three-condition model test and its
results. The fixed prompts and conditions are in `tools/model_test_prompts.json`;
raw results are in `runs/model-test/`.

```bash
cd /workspace/project/maith-repr
export PATH="$HOME/.elan/bin:$PATH"
python3 tools/model_test.py
```

This uses the OpenHands managed free profile in the sandbox. It calls the model,
compiles each proof in a copy of the bench file with `lake build`, allows one
repair round, and writes `runs/model-test/raw-results.json` plus
`runs/model-test/summary.md`.

## Commands, one at a time

```bash
export PATH="$HOME/.elan/bin:$PATH"

lake build                                   # build library and bench
lake env lean tests/Audit.lean               # kernel audit, 40 theorems
lake env lean tests/Constructs.lean          # one positive example per construct
lake env lean tests/Diagnostics.lean         # must fail, with four messages
python3 tools/measure.py                     # length table
python3 tools/measure.py --markdown          # same table in markdown
python3 tools/measure.py --json              # machine-readable
python3 tools/probe.py                       # rebuild the best-plain baseline
python3 tools/probe.py && python3 tools/measure.py   # after editing the bench
```

`tools/probe.py` compiles 96 one-liner candidates against the bench goals and
records the shortest that works for each lemma. It writes
`tools/baseline_probe.lean` and `tools/baseline.json`. Run it after changing a
lemma, so the "best plain" column stays honest.

## The constructs

All of them live in `MaithRepr/Basic.lean`, namespace `MaithRepr.R`.

```lean
import MaithRepr.Basic
open MaithRepr.R

-- R1: a chain of named rewrites, optionally at a hypothesis
example {G : Type*} [Group G] (a b : G) : (a * b)⁻¹ = b⁻¹ * a⁻¹ := by
  steps [mul_inv_rev]

example (a b : Nat) (h : a = b) (k : a * a = a) : b * b = b := by
  steps [h] at k
  exact k

example (h : a = b) : b = a := by
  steps [← h]

-- R2: a calc-like block where the intermediate terms are computed
example (a b : Nat) : (a + b) + 0 = b + a := by
  calc_block
    | Nat.add_zero
    | Nat.add_comm

-- R3: close from named facts
example (a b c : Nat) (h1 : a ≤ b) (h2 : b ≤ c) : a ≤ c := by
  close_from [le_trans, h1, h2]

-- R4: unfold named definitions, then normalise
def double (n : Nat) : Nat := 2 * n

example (n : Nat) : double n = n + n := by
  unfold_norm [double]

-- R5: try a fixed battery of closers
example (a b : Nat) (h : a = b) : b = a := by
  finish [h]
```

Each one reports what it did when it succeeds (`calc_block` prints the chain,
`finish` prints which closer won), and names the failing step when it fails:

```
steps: step 2 of 2 failed (rule `Nat.add_zero`).
  goal at that step:
  n = n
calc_block: step 2 (`Nat.add_zero`) did not apply to n
close_from: could not close the goal from [`h].
finish: no closer in the battery worked on this goal.
```

## Layout

```
lean-toolchain              leanprover/lean4:v4.31.0
lakefile.lean               package + Mathlib v4.31.0
lake-manifest.json          pinned revisions
MaithRepr.lean              root module
MaithRepr/Basic.lean        the five constructs
MaithRepr/Bench/Algebra.lean    7 lemmas, plain + layer
MaithRepr/Bench/NatInt.lean     7 lemmas, plain + layer
MaithRepr/Bench/SetFun.lean     6 lemmas, plain + layer
MaithRepr/Bench.lean        bench root
tests/check.sh              all four checks
tests/Audit.lean            #print axioms for all 40 theorems
tests/Constructs.lean       one positive example per construct
tests/Diagnostics.lean      four deliberate failures
tools/measure.py            length table, natural vs best plain vs layer
tools/probe.py              best-plain baseline search
tools/baseline_spec.json    the candidate one-liners
tools/baseline.json         probe results (generated)
tools/model_test.py         model test runner (60 cases, one repair round)
tools/model_test_prompts.json  fixed prompts, conditions, lemma statements
runs/model-test/            model test raw results and summary
RESULTS.md                  findings
docs/NEXT.md                model test and trace plan
docs/MODEL_TEST.md          model test method, results, caveats
```

## Conventions used by the measurement tools

- A proof body starts after `:= by` and ends at the next blank line or
  declaration.
- Leading whitespace is stripped per line, so indentation does not count.
- Characters are Unicode code points.
- `names` counts identifier tokens that contain `.` or `_`, minus tactic names.
  It is a rough proxy for "how much of the library the author must recall".
