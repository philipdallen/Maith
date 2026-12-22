import MaithRepr.Basic

/-!
Bench group B — `Nat` and `Int` facts.
-/

open MaithRepr.R

namespace Bench.NatInt

/-- B01 — add zero. -/
theorem b01_plain (n : Nat) : n + 0 = n := by
  exact Nat.add_zero n

theorem b01_layer (n : Nat) : n + 0 = n := by
  finish

/-- B02 — multiply by one. -/
theorem b02_plain (n : Nat) : n * 1 = n := by
  exact Nat.mul_one n

theorem b02_layer (n : Nat) : n * 1 = n := by
  finish

/-- B03 — commutativity of addition. -/
theorem b03_plain (n m : Nat) : n + m = m + n := by
  exact Nat.add_comm n m

theorem b03_layer (n m : Nat) : n + m = m + n := by
  finish

/-- B04 — two is one plus one. -/
theorem b04_plain (n : Nat) : 2 * n = n + n := by
  exact two_mul n

theorem b04_layer (n : Nat) : 2 * n = n + n := by
  finish

/-- B05 — two rewrites: drop the zero, then commute. -/
theorem b05_plain (n m : Nat) : n + m + 0 = m + n := by
  calc n + m + 0 = n + m := by rw [Nat.add_zero]
    _ = m + n := by rw [Nat.add_comm]

theorem b05_layer (n m : Nat) : n + m + 0 = m + n := by
  calc_block
    | Nat.add_zero
    | Nat.add_comm

/-- B06 — cancel a right summand. -/
theorem b06_plain (n m : Nat) : n + m - m = n := by
  exact Nat.add_sub_cancel n m

theorem b06_layer (n m : Nat) : n + m - m = n := by
  finish

/-- B07 — double negation on `Int`. -/
theorem b07_plain (k : Int) : -(-k) = k := by
  exact Int.neg_neg k

theorem b07_layer (k : Int) : -(-k) = k := by
  finish

end Bench.NatInt
