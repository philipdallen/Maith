import MaithRepr.Basic
import MaithRepr.Mid2FinalSrc.DataMultisetBasic

open MaithRepr.R

universe v
open List Subtype Nat Function
variable {α : Type*} {β : Type v} {γ : Type*}
namespace Multiset

theorem m13_plain {s : Multiset α} : s.toList.isEmpty ↔ s = 0 := by
  sorry
end Multiset
