import MaithRepr.Basic

open MaithRepr.R

example {G : Type*} [Group G] (a : G) : a * 1 = a := by
  steps [mul_one]

example (n m : Nat) : (n * 1) + m = m + n := by
  calc_block
    | Nat.mul_one
    | Nat.add_comm

example (a b c : Nat) (h1 : a ≤ b) (h2 : b ≤ c) : a ≤ c := by
  close_from [le_trans, h1, h2]

def double (n : Nat) : Nat := 2 * n

example (n : Nat) : double n = n + n := by
  unfold_norm [double]

example (a b : Nat) (h : a = b) : b = a := by
  finish [h]
