import MaithRepr.Basic
import MaithRepr.Mid2FinalSrc.DataFinsetInterval

open MaithRepr.R

variable {α β : Type*}
namespace Finset
variable [Preorder β] {s t : Finset α} {f : Finset α → β}
variable [DecidableEq α]

theorem m14_plain : Monotone f ↔ ∀ s ⦃a⦄, a ∉ s → f s ≤ f (insert a s) := by
  sorry
end Finset
