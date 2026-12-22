import MaithRepr.MidFinalSrc.CombinatoricsAdditivePluenneckeRuzsa


namespace Finset
section
open MulOpposite Nat
open scoped Pointwise
variable {G : Type*} [DecidableEq G]
variable [CommGroup G] {A B C : Finset G}
theorem m09_plain (hAB : ∀ A' ⊆ A, #(A * B) * #A' ≤ #(A' * B) * #A) (n : ℕ) :
    #(A * B ^ n) ≤ (#(A * B) / #A : ℚ≥0) ^ n * #A := by
  sorry

end
end Finset

