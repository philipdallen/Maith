import MaithRepr.Basic

/-!
Bench group C — simple set and function facts.
-/

open MaithRepr.R

namespace Bench.SetFun

variable {α β : Type*}
variable (A B C : Set α)
variable (x : α)

/-- C01 — membership in a union. -/
theorem c01_plain : x ∈ A ∪ B ↔ x ∈ A ∨ x ∈ B := by
  exact Set.mem_union x A B

theorem c01_layer : x ∈ A ∪ B ↔ x ∈ A ∨ x ∈ B := by
  steps [Set.mem_union]

/-- C02 — a set is a subset of its union. -/
theorem c02_plain : A ⊆ A ∪ B := by
  exact Set.subset_union_left

theorem c02_layer : A ⊆ A ∪ B := by
  finish

/-- C03 — De Morgan for complement and intersection. -/
theorem c03_plain : (A ∩ B)ᶜ = Aᶜ ∪ Bᶜ := by
  exact Set.compl_inter A B

theorem c03_layer : (A ∩ B)ᶜ = Aᶜ ∪ Bᶜ := by
  steps [Set.compl_inter]

/-- C04 — a set minus itself is empty. -/
theorem c04_plain : A \ A = ∅ := by
  exact Set.sdiff_self

theorem c04_layer : A \ A = ∅ := by
  finish

/-- C05 — an injective function is cancellative on arguments. -/
theorem c05_plain (f : α → β) (a b : α) (hf : Function.Injective f) (h : f a = f b) :
    a = b := by
  exact hf h

theorem c05_layer (f : α → β) (a b : α) (hf : Function.Injective f) (h : f a = f b) :
    a = b := by
  close_from [hf, h]

/-- C06 — distribute intersection over union, pointwise. -/
theorem c06_plain : A ∩ (B ∪ C) = (A ∩ B) ∪ (A ∩ C) := by
  ext x
  simp only [Set.mem_inter_iff, Set.mem_union]
  tauto

theorem c06_layer : A ∩ (B ∪ C) = (A ∩ B) ∪ (A ∩ C) := by
  ext x
  unfold_norm [Set.mem_inter_iff, Set.mem_union]
  tauto

end Bench.SetFun
