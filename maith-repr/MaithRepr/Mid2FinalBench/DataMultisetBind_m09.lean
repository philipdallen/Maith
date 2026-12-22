import MaithRepr.Basic
import MaithRepr.Mid2FinalSrc.DataMultisetBind

open MaithRepr.R

universe v
variable {α : Type*} {β : Type v} {γ δ : Type*}
namespace Multiset
variable {σ : α → Type*} (a : α) (s : Multiset α) (t : ∀ a, Multiset (σ a))

theorem m09_plain : card (s.sigma t) = sum (map (fun a => card (t a)) s) := by
  sorry
end Multiset
