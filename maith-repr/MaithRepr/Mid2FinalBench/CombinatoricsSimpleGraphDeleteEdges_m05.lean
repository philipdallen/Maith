import MaithRepr.Basic
import MaithRepr.Mid2FinalSrc.CombinatoricsSimpleGraphDeleteEdges

open MaithRepr.R

open Finset Fintype
namespace SimpleGraph
variable {V : Type*} {v w : V} (G : SimpleGraph V)
variable {G} {H : SimpleGraph V} {s s₁ s₂ : Set (Sym2 V)}

theorem m05_plain : G.deleteEdges ∅ = G := by
  sorry
end SimpleGraph
