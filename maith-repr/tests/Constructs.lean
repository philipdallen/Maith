import MaithRepr.Basic

/-!
Construct checks — one positive example per construct, plus the corner cases the
bench does not cover. `tests/check.sh` compiles this file; every `example` must
close.
-/

open MaithRepr.R

section
variable {G : Type*} [Group G] (a b : G)

-- R1: a chain that needs the final `rfl`
example : (a * b)⁻¹ = b⁻¹ * a⁻¹ := by
  steps [mul_inv_rev]

-- R1: backwards rewriting
example (h : a = b) : b = a := by
  steps [← h]

-- R1: rewrite several hypotheses in one call
example (h : a = b) (k1 : a * a = a) (k2 : a * a * a = a) : b * b = b ∧ b * b * b = b := by
  steps [h] at k1 k2
  exact ⟨k1, k2⟩

end

section
variable {M : Type*} [CommMonoid M] (x y : M) (m n : Nat)

-- R2: two steps, the last link closed by rfl
example : x * y * 1 = y * x := by
  calc_block
    | mul_one
    | mul_comm

-- R2: the final step is a hypothesis, closed by assumption
example (h : x * y = y) : x * y * 1 = y := by
  calc_block
    | mul_one
    | h

-- R3: two facts, one lemma
example (h1 : m ≤ n) (h2 : n ≤ m + 1) : m ≤ m + 1 := by
  close_from [le_trans, h1, h2]

-- R4: unfold a definition and let the normaliser finish
example : x ^ (m + n) = x ^ m * x ^ n := by
  unfold_norm [pow_add]

-- R5: a fact from context
example (h : x = y) : y = x := by
  finish [h]

end

-- R5: no facts, arithmetic goal
example (n : Nat) : n + 0 = n := by
  finish

-- R5: set goal
example {α : Type*} (A B : Set α) : A ⊆ A ∪ B := by
  finish
