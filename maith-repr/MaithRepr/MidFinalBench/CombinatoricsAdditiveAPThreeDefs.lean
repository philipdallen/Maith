import MaithRepr.MidFinalSrc.CombinatoricsAdditiveAPThreeDefs


section
open Finset Function
open scoped Pointwise
open Set
open Finset
variable {F α β : Type*}
variable [DecidableEq α]
variable [CommMonoid α] [CommMonoid β] [DecidableEq β] {A : Finset α} {B : Finset β} {f : α → β}
theorem m08_plain (hf : IsMulFreimanIso 2 A B f) :
    mulRothNumber A = mulRothNumber B := by
  sorry

end

