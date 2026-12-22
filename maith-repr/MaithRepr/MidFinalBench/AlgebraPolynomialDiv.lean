import MaithRepr.MidFinalSrc.AlgebraPolynomialDiv

universe u v w z

namespace Polynomial
section
open Polynomial
open Finset
variable {R : Type u} {S : Type v} {T : Type w} {A : Type z} {a b : R} {n : ℕ}
variable [Ring R] {p q : R[X]}
theorem m07_plain [Ring S] (f : R →+* S) (hq : Monic q) :
    (p /ₘ q).map f = p.map f /ₘ q.map f ∧ (p %ₘ q).map f = p.map f %ₘ q.map f := by
  sorry

end
end Polynomial

