import MaithRepr.MidFinalSrc.AlgebraModuleLocalizedModuleBasic

universe u v

namespace LocalizedModule
section
open Module
variable {R : Type u} [CommSemiring R] (S : Submonoid R)
variable (M : Type v) [AddCommMonoid M] [Module R M]
variable (T : Type*) [CommSemiring T] [Algebra R T] [IsLocalization S T]
variable (T' : Type*) [CommSemiring T'] [Algebra R T'] [IsLocalization S T']
theorem m02_plain : (OreLocalization.oreEqv S M).r = r S M := by
  sorry

end
end LocalizedModule

