import MaithRepr.MidFinalSrc.DataFinTupleBasic

universe u v

namespace Fin
section
open Function
variable {m n : ℕ}
variable {α : Fin (n + 1) → Sort*} {β : Sort*}
set_option backward.isDefEq.respectTransparency false in
theorem m15_plain (i : Fin (n + 1)) (x : α i) (p : ∀ j, α (i.succAbove j))
    (j : Fin n) : insertNth i x p (i.succAbove j) = p j := by
  sorry

end
end Fin

