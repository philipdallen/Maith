import MaithRepr.Basic

/-!
Bench group A — basic algebra.

Every lemma appears twice: `aNN_plain` is written in plain Lean, `aNN_layer` is
written through the representation layer. The statements are identical, so the
two proofs are directly comparable.
-/

open MaithRepr.R

namespace Bench.Algebra

section Group
variable {G : Type*} [Group G] (a b c : G)

/-- A01 — inverse of a product. -/
theorem a01_plain : (a * b)⁻¹ = b⁻¹ * a⁻¹ := by
  rw [mul_inv_rev]

theorem a01_layer : (a * b)⁻¹ = b⁻¹ * a⁻¹ := by
  steps [mul_inv_rev]

end Group

section CommGroup
variable {G : Type*} [CommGroup G] (a b c : G)

/-- A03 — division is multiplication by the product. -/
theorem a03_plain : a / b / c = a / (b * c) := by
  exact div_div a b c

theorem a03_layer : a / b / c = a / (b * c) := by
  steps [div_div]

/-- A05 — cancel a right factor. -/
theorem a05_plain : a * b / b = a := by
  exact mul_div_cancel_right a b

theorem a05_layer : a * b / b = a := by
  finish

end CommGroup

section CommMonoid
variable {M : Type*} [CommMonoid M] (x y z : M)

/-- A02 — power of a product. -/
theorem a02_plain : (x * y) ^ 3 = x ^ 3 * y ^ 3 := by
  exact mul_pow x y 3

theorem a02_layer : (x * y) ^ 3 = x ^ 3 * y ^ 3 := by
  steps [mul_pow]

/-- A04 — reorder a product, two rewrites. -/
theorem a04_plain : x * y * z = z * (y * x) := by
  calc x * y * z = z * (x * y) := by rw [mul_comm (x * y) z]
    _ = z * (y * x) := by rw [mul_comm x y]

theorem a04_layer : x * y * z = z * (y * x) := by
  calc_block
    | mul_comm (x * y) z
    | mul_comm x y

/-- A06 — commutativity. -/
theorem a06_plain : x * y = y * x := by
  exact mul_comm x y

theorem a06_layer : x * y = y * x := by
  steps [mul_comm]

/-- A07 — add the exponents. -/
theorem a07_plain {m n : Nat} : x ^ (m + n) = x ^ m * x ^ n := by
  exact pow_add x m n

theorem a07_layer {m n : Nat} : x ^ (m + n) = x ^ m * x ^ n := by
  steps [pow_add]

end CommMonoid

end Bench.Algebra
