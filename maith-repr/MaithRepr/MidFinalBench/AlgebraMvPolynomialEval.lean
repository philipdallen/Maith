import MaithRepr.MidFinalSrc.AlgebraMvPolynomialEval

universe u v w x

namespace MvPolynomial
section
open Set Function Finsupp AddMonoidAlgebra
open scoped Pointwise
variable {R : Type u} {S₁ : Type v} {S₂ : Type w} {S₃ : Type x}
variable {σ : Type*} {a a' a₁ a₂ : R} {e : ℕ} {n m : σ} {s : σ →₀ ℕ}
variable [CommSemiring R] [CommSemiring S₁] {p q : MvPolynomial σ R}
variable (f : R →+* S₁) (g : σ → S₁)
theorem m04_plain :
    ∀ {s a}, (p * monomial s a).eval₂ f g = p.eval₂ f g * f a * s.prod fun n e => g n ^ e := by
  sorry

end
end MvPolynomial

