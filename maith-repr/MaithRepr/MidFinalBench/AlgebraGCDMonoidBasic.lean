import MaithRepr.MidFinalSrc.AlgebraGCDMonoidBasic


section
variable {α : Type*}
variable [CommMonoidWithZero α]
theorem m01_plain [GCDMonoid α] (a b c : α) :
    Associated (gcd (a * b) (a * c)) (a * gcd b c) := by
  sorry

end

