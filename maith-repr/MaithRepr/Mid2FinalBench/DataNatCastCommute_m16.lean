import MaithRepr.Basic
import MaithRepr.Mid2FinalSrc.DataNatCastCommute

open MaithRepr.R

variable {α : Type*}
namespace SemiconjBy
variable [Semiring α] {a x y : α}

theorem m16_plain (h : SemiconjBy a x y) (m n : ℕ) :
    SemiconjBy (m * a) (n * x) (n * y) := by
  sorry
end SemiconjBy
