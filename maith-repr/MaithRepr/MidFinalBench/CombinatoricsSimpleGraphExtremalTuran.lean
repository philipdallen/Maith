import MaithRepr.MidFinalSrc.CombinatoricsSimpleGraphExtremalTuran


namespace SimpleGraph
namespace IsTuranMaximal
section
open Finset Fintype
variable {V : Type*} [Fintype V] {G : SimpleGraph V} [DecidableRel G.Adj] {n r : ℕ}
variable {s t u : V}
variable (h : G.IsTuranMaximal r)
theorem m12_plain :
    Nonempty (G ≃g turanGraph (card V) r) := by
  sorry

end
end IsTuranMaximal
end SimpleGraph

