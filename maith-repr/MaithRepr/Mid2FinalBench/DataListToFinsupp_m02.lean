import MaithRepr.Basic
import MaithRepr.Mid2FinalSrc.DataListToFinsupp

open MaithRepr.R

namespace List
variable {M : Type*} [Zero M] (l : List M) [DecidablePred (getD l · 0 ≠ 0)] (n : ℕ)

theorem m02_plain :
    l.toFinsupp.support ⊆ Finset.range l.length := by
  sorry
end List
