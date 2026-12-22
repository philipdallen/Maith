import MaithRepr.HardSrc.SubgroupBasic

namespace HardBench.GroupBench

open Subgroup
open Group
open Function
open MonoidHom

-- Statements only. Proof bodies are replaced by the checker during runs.

variable {G : Type*} [Group G]
theorem h01_plain (s : Set G) : normalizer s ≤ normalizer (closure s) := by
  sorry

variable {G : Type*} [Group G] {H : Subgroup G} {s : Set G}
theorem h02_plain {s : Set G} :
    H ≤ normalizer s ↔ ∀ h ∈ H, ∀ g ∈ s, h * g * h⁻¹ ∈ s := by
  sorry

variable {G : Type*} [Group G] {H K : Subgroup G}
theorem h03_plain : H ≤ normalizer K ↔ ∀ h ∈ H, ∀ k ∈ K, h * k * h⁻¹ ∈ K := by
  sorry

variable {G : Type*} [Group G] {H : Subgroup G}
theorem h04_plain {s : Set G} :
    H ≤ normalizer (closure s) ↔ ∀ h ∈ H, ∀ g ∈ s, h * g * h⁻¹ ∈ closure s := by
  sorry

variable {G N : Type*} [Group G] [Group N] {H : Subgroup G}
theorem h05_plain (f : G →* N) : (normalizer H).map f ≤ normalizer (H.map f) := by
  sorry

variable {G N : Type*} [Group G] [Group N] {H : Subgroup G}
theorem h06_plain {f : N →* G} (h : H ≤ f.range) :
    (normalizer H).comap f = normalizer (H.comap f) := by
  sorry

variable {G : Type*} [Group G] {s : Set G}
theorem h07_plain {x : G} : x ∈ conjugatesOfSet s ↔ ∃ a ∈ s, IsConj a x := by
  sorry

variable {G : Type*} [Group G]
theorem h08_plain {N : Subgroup G} [tn : N.Normal] {a : G} (h : a ∈ N) :
    conjugatesOf a ⊆ N := by
  sorry

variable {G : Type*} [Group G] {s : Set G}
theorem h09_plain {N : Subgroup G} [N.Normal] (h : s ⊆ N) : normalClosure s ≤ N := by
  sorry

variable {G N : Type*} [Group G] [Group N]
theorem h10_plain (H : Subgroup G) (f : G ≃* N) :
    (normalizer H).map f.toMonoidHom = normalizer (H.map f.toMonoidHom) := by
  sorry

variable {G₁ G₂ G₃ : Type*} [Group G₁] [Group G₂] [Group G₃]
variable (f : G₁ →* G₂) (f_inv : G₂ → G₁)
theorem h11_plain (hf : Function.RightInverse f_inv f) (g : G₁ →* G₃)
    (hg : f.ker ≤ g.ker) (x : G₁) : (f.liftOfRightInverseAux f_inv hf g hg) (f x) = g x := by
  sorry

variable {G N : Type*} [Group G] [Group N]
theorem h12_plain (s : Set G) (f : G →* N) (hf : Surjective f) :
    (normalClosure s).map f = normalClosure (f '' s) := by
  sorry

variable {G : Type*} [Group G]
theorem h13_plain (A B' B : Subgroup G)
    [hN : (B'.subgroupOf B).Normal] : ((A ⊓ B').subgroupOf (A ⊓ B)).Normal := by
  sorry

variable {G : Type*} [Group G]
theorem h14_plain {A' A : Subgroup G} (B : Subgroup G)
    [hN : (A'.subgroupOf A).Normal] : ((A' ⊓ B).subgroupOf (A ⊓ B)).Normal := by
  sorry

variable {G : Type*} [Group G]
theorem h15_plain {ι : Sort*} {a : ι → Subgroup G}
    (norm : ∀ i : ι, (a i).Normal) : (iInf a).Normal := by
  sorry

variable {G : Type*} [Group G]
theorem h16_plain (H₁ H₂ : Subgroup G) (hH₁ : H₁.Normal) (hH₂ : H₂.Normal)
    (hdis : Disjoint H₁ H₂) (x y : G) (hx : x ∈ H₁) (hy : y ∈ H₂) : Commute x y := by
  sorry

end HardBench.GroupBench
