import MaithRepr.Basic
import MaithRepr.Mid2FinalSrc.CombinatoricsSimpleGraphOperations

open MaithRepr.R

open Finset
namespace SimpleGraph
variable {V : Type*} (G : SimpleGraph V) (s t : V)
variable [DecidableEq V]
variable {t}

theorem m11_plain {w : V} (hw : w ≠ t) :
    (G.replaceVertex s t).Adj t w ↔ G.Adj s w := by
  sorry
end SimpleGraph
