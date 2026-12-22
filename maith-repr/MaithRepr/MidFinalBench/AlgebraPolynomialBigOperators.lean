import MaithRepr.MidFinalSrc.AlgebraPolynomialBigOperators

universe u w

namespace Polynomial
section
open Finset
open Multiset
open Polynomial
variable {R : Type u} {ι : Type w}
variable (s : Finset ι)
variable [CommSemiring R] (f : ι → R[X]) (t : Multiset R[X])
theorem m06_plain (h : (t.map leadingCoeff).prod ≠ 0) :
    t.prod.leadingCoeff = (t.map leadingCoeff).prod := by
  sorry

end
end Polynomial

