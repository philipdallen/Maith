import MaithRepr.Basic
import MaithRepr.Mid2FinalSrc.DataListTakeDrop

open MaithRepr.R

open Function
open Nat hiding one_pos
namespace List
universe u v w
variable {ι : Type*} {α : Type u} {β : Type v} {γ : Type w} {l₁ l₂ : List α}

theorem m01_plain (l : List α) (i : ℕ) (h : i < l.length) :
    l.take i ++ [l[i]] = l.take (i + 1) := by
  sorry
end List
