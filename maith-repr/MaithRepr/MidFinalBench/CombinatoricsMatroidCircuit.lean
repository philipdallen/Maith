import MaithRepr.MidFinalSrc.CombinatoricsMatroidCircuit


namespace Matroid
section
open Set
variable {α : Type*} {M : Matroid α} {C C' I X Y R : Set α} {e f x y : α}
theorem m10_plain {R : Set α} (hIR : I ⊆ R) (heR : e ∈ R) (hR : R ⊆ M.E) :
    (M ↾ R).fundCircuit e I = M.fundCircuit e I := by
  sorry

end
end Matroid

