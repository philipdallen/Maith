import MaithRepr.MidFinalSrc.CombinatoricsMatroidLoop


namespace Matroid
section
open Set
variable {α β : Type*} {M N : Matroid α} {e f : α} {F X C I : Set α}
theorem m11_plain (M : Matroid α) (e : α) : List.TFAE [
    M.IsLoop e,
    e ∈ M.closure ∅,
    M.IsCircuit {e},
    M.Dep {e},
    ∀ ⦃B⦄, M.IsBase B → e ∈ M.E \ B] := by
  sorry

end
end Matroid

