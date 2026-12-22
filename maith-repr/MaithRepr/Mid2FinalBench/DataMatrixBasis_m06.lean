import MaithRepr.Basic
import MaithRepr.Mid2FinalSrc.DataMatrixBasis

open MaithRepr.R

variable {l m n o : Type*}
variable {R S α β γ : Type*}
namespace Matrix
variable [DecidableEq l] [DecidableEq m] [DecidableEq n] [DecidableEq o]
variable (R)
variable [Fintype m] [NonUnitalNonAssocSemiring α] (c : α)

theorem m06_plain (i : l) (j : m) (a : l) (b : n) (h : a ≠ i) (M : Matrix m n α) :
    (single i j c * M) a b = 0 := by
  sorry
end Matrix
