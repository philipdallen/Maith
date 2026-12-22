import MaithRepr.Basic
import MaithRepr.Mid2FinalSrc.AlgebraOrderIsBotOne

open MaithRepr.R

variable {α : Type*} {a b : α}
variable [LinearOrder α] [One α] [IsBotOneClass α]

theorem m18_plain (a : α) : min 1 a = 1 := by
  sorry
