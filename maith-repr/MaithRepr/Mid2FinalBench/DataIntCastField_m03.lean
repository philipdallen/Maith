import MaithRepr.Basic
import MaithRepr.Mid2FinalSrc.DataIntCastField

open MaithRepr.R

namespace Int
open Nat
variable {α : Type*}

theorem m03_plain {R} [DivisionRing R] (n : ℕ) : ((-n : ℤ) : R) = -n := by
  sorry
end Int
