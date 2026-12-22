import MaithRepr.HardSrc.IntBasic

namespace HardBench.NatInt

open Function
open Nat
open Int

-- Statements only. Proof bodies are replaced by the checker during runs.

variable {P : ℤ → Sort*} {m n : ℤ}
variable {lt : ∀ n < m, P n} {ge : ∀ n ≥ m, (∀ k < n, P k) → P n}
theorem h20_plain :
    ∀ hn : m ≤ n, m.strongRec lt ge n = ge n hn fun k _ ↦ m.strongRec lt ge k := by
  sorry

variable {a : ℤ}
theorem h21_plain (h : 1 < a.natAbs) : ((a ^ ·) : ℕ → ℤ).Injective := by
  sorry

theorem h22_plain {C : ℕ → Sort*} {n m} (hnm : n ≤ m) (next : ∀ {k}, C k → C (k + 1))
    (Hnext : ∀ n, Injective (@next n)) : Injective (@leRecOn C n m hnm next) := by
  sorry

end HardBench.NatInt
