import MaithRepr.Basic
import MaithRepr.Mid2FinalSrc.DataOptionBasic

open MaithRepr.R

universe u
namespace Option
variable {α β γ δ : Type*}

theorem m07_plain {f : α → β} {o : Option α} {p : β → Prop} :
    (∃ y ∈ o.map f, p y) ↔ ∃ x ∈ o, p (f x) := by
  sorry
end Option
