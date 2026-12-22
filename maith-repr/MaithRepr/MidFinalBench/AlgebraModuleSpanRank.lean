import MaithRepr.MidFinalSrc.AlgebraModuleSpanRank

universe u v

namespace Submodule
section
open Cardinal
variable {R : Type*} {M : Type u} [Semiring R] [AddCommMonoid M] [Module R M]
theorem m03_plain (p : Submodule R M) : p.spanRank.toENat =
    (⨅ (s : Set M) (_ : span R s = p), s.encard) := by
  sorry

end
end Submodule

