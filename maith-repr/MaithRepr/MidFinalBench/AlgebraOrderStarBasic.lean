import MaithRepr.MidFinalSrc.AlgebraOrderStarBasic


section
open Set
open scoped NNRat
variable {R A : Type*}
variable [NonUnitalSemiring R] [PartialOrder R] [StarRing R] [StarOrderedRing R]
theorem m05_plain {a : R} (ha : 0 ≤ a) (c : R) : 0 ≤ star c * a * c := by
  sorry

end

