import MaithRepr.Basic
import MaithRepr.Mid2FinalSrc.LogicEquivFinBasic

open MaithRepr.R

universe u
variable {m n : ℕ}

theorem m04_plain (k : Fin n) (m : ℕ) :
    finAddFlip (Fin.natAdd m k) = Fin.castAdd m k := by
  sorry
