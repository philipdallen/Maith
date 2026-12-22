import MaithRepr.MidFinalSrc.DataFinBasic


namespace Fin
section
open Fin Nat Function
open Int
open Fin.NatCast
variable {n m : ℕ}
theorem m14_plain (i : Fin (m * n)) : i.rev.modNat = i.modNat.rev := by
  sorry

end
end Fin

