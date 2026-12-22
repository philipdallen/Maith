import MaithRepr.Basic

/-!
Diagnostics test — four deliberately wrong proofs.

Each `example` must fail, and each failure must name what went wrong: the step
index and rule for `steps` and `calc_block`, the facts tried for `close_from`,
and the battery for `finish`. `tests/check.sh` compiles this file, expects it to
fail, and greps for the four messages.
-/

open MaithRepr.R

-- step 2 does not apply: the goal is already `n` after step 1
example (n : Nat) : n + 0 + 0 = n := by
  steps [Nat.add_zero, Nat.add_zero]

-- the same failure through the vertical block
example (n : Nat) : n + 0 + 0 = n := by
  calc_block
    | Nat.add_zero
    | Nat.add_zero

-- `h` says nothing about this goal
example (a b : Nat) (h : a = b) : a + 1 = b := by
  close_from [h]

-- no closer in the battery can prove an arbitrary proposition
example (P : Prop) : P := by
  finish
