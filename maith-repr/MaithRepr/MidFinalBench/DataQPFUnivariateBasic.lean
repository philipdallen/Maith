import MaithRepr.MidFinalSrc.DataQPFUnivariateBasic

universe u u' v

namespace QPF
section
open Functor (Liftp Liftr)
open Functor
variable {F : Type u → Type v} [q : QPF F]
variable {F : Type u → Type u} [q : QPF F]
theorem m18_plain {α : Type _} (g : F α → α) (x : F (Fix F)) :
    Fix.rec g (Fix.mk x) = g (Fix.rec g <$> x) := by
  sorry

end
end QPF

