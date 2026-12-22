import MaithRepr.MidFinalSrc.GroupTheoryFreeGroupCyclicallyReduced

universe u

namespace FreeGroup
namespace IsCyclicallyReduced
section
open List
variable {α : Type u}
variable {L L₁ L₂ L₃ : List (α × Bool)}
theorem m20_plain (h : IsCyclicallyReduced L) (n : ℕ) :
    IsCyclicallyReduced (List.replicate n L).flatten := by
  sorry

end
end IsCyclicallyReduced
end FreeGroup

