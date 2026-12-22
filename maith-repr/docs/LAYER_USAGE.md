# Layer usage diagnostic: saved `model-test-mid2` runs

## Scope

This is a read-only diagnostic of the attempts saved in `runs/model-test-mid2/`.
It covers conditions C and C2, the two conditions that offered the MaithRepr layer.
A and B did not offer the layer, so they are outside the per-attempt classification.

No new model calls were made and no money was spent.
The bench, the layer, and the preregistration were not changed.

## Main finding

The layer as built is not blocked by the goal shapes in this bench.
Every one of the 20 reference proofs is a `simp` proof.
The layer's `finish` construct tries `simp` and `simp_all` (and optional facts), so `finish` is a plausible fit for all 20 goals.
Several goals also fit `steps`, `unfold_norm`, or `close_from`.
No lemma got a "cannot express" result in the static goal-shape check.

The hard block is in the test setup: **the layer is not available in the checker**.
All 20 Mid2 bench files import only their shadow source module.
None imports `MaithRepr.Basic`, and none opens `MaithRepr.R`.
The shadow source modules do not import or open the layer either.
All 64 generated check files for C and C2 have no `import MaithRepr.Basic` and no `open MaithRepr.R`.
Yet all 40 C and C2 prompts say: "The checker runs `open MaithRepr.R`."

The only layer attempt in all 64 attempts was `m15` in C2 repair: `unfold_norm [List.rdrop]`.
The checker reported:

```text
error: unknown tactic
error: unsolved goals
α : Type u_1
l : List α
⊢ l.rdrop 0 = l
```

The generated check file starts with `import MaithRepr.Mid2FinalSrc.DataListDropRight` and inserts the proof after `:= by`.
It has no import of the layer, so `unfold_norm` is an unknown tactic.

The prompt did give usable syntax and examples, not only general terms.
All 20 C prompts and all 20 C2 prompts include the full five-construct reference and one example per construct.
All 20 C2 prompts also include the one-line cheat sheet.
But the layer was optional: the rule says "You may use plain Lean tactics and the five MaithRepr constructs".
It did not ask the model to try the layer first.
Plain `simp` and `rw` proofs were accepted and solved most goals.
The C2 cheat sheet increased layer attempts from 0 in C to 1 in C2, and that one attempt hit the missing import.
So the plain finding is: **the checker did not load the layer; the prompt was specific but optional and gave no reason to prefer the layer**.
It is not a finding that the layer cannot express these goals.

A second wiring mismatch is that some plain tactics are unavailable too.
The shadow source modules import only their Mathlib source imports, not `Mathlib` tactics such as `ring` or `norm_num`.
`m08` C2 and `m16` C2 failed with `error: unknown tactic` on `ring` or `norm_num`.
`MaithRepr.Basic` imports `Mathlib`, so a layer import would also bring those tactics.

## Raw counts

### Attempts and layer use

| condition | attempts | accepted | failed | items with a layer construct | attempts with a layer construct | assistant calls with a layer word | accepted layer proofs |
|---|---:|---:|---:|---:|---:|---:|---:|
| C | 32 | 11 | 21 | 0/20 | 0 | 0 | 0 |
| C2 | 32 | 9 | 23 | 1/20 | 1 | 1 | 0 |
| C + C2 | 64 | 20 | 44 | 1/40 | 1 | 1 | 0 |

The single layer call is `m15` C2 repair, with `unfold_norm [List.rdrop]`.

### Prompt and checker wiring

| check | C | C2 | total |
|---|---:|---:|---:|
| prompts with full construct reference | 20/20 | 20/20 | 40/40 |
| prompts with one-line cheat sheet | 0/20 | 20/20 | 20/40 |
| prompts that say `The checker runs open MaithRepr.R` | 20/20 | 20/20 | 40/40 |
| generated check files with `import MaithRepr.Basic` | 0/32 | 0/32 | 0/64 |
| generated check files with `open MaithRepr.R` | 0/32 | 0/32 | 0/64 |
| bench files with layer import or open | 0/20 | 0/20 | 0/20 |
| shadow source files with layer import or open | 0/20 | 0/20 | 0/20 |

### Prompt text the model actually received

Condition C rule, verbatim from an item:

> You may use plain Lean tactics and the five MaithRepr constructs in the reference below. The checker runs `open MaithRepr.R`.

Condition C2 adds this line before the full reference:

> One-line cheat sheet (five MaithRepr constructs): `steps [h1, ← h2, h3]` (rewrite chain), `calc_block | h1 | h2` (vertical rewrite chain), `close_from [h1, h2, lemma]` (close from named facts), `unfold_norm [d1, d2]` (unfold and simplify), `finish [h1, h2]` (try a fixed battery of closers).

The `unfold_norm` example in the full reference, which the model received in C and C2:

```lean
def double (n : Nat) : Nat := 2 * n

example (n : Nat) : double n = n + n := by
  unfold_norm [double]
```

The prompt is specific: it names all five constructs, gives exact syntax, examples, and the `close_from` limits.
It does not require layer use or ask the model to report when the layer does not fit.
The checker statement is also wrong for these files: the checker does not run `open MaithRepr.R`.

## Goal shapes for all 20 lemmas

The table below is a static assessment from the saved statement and reference proof.
"Plausible" means the goal shape could fit the construct if the layer were loaded.
It is not a new compile test.

| id | goal shape | plausible construct(s) | why / limit |
|---|---|---|---|
| m01 | `l.take i ++ [l[i]] = l.take (i + 1)` | `finish` | Equality; reference proof is `simp`. `finish` tries `simp`. Plain induction is not a named rewrite chain. |
| m02 | `l.toFinsupp.support ⊆ Finset.range l.length` | `finish [List.toFinsupp_support]` | Subset goal; reference is `simp [List.toFinsupp_support]`. Not an equality, so `calc_block` cannot apply. |
| m03 | `((-n : ℤ) : R) = -n` | `steps [Int.cast_neg, Int.cast_natCast]`; `finish` | Direct cast equality; plain `rw` proof is a two-rule chain. |
| m04 | `finAddFlip (Fin.natAdd m k) = Fin.castAdd m k` | `finish [finAddFlip]` | Equality of Fin values; reference is `simp [finAddFlip]`. Needs `simp`, not only a rule list. |
| m05 | `G.deleteEdges ∅ = G` | `finish [deleteEdges]` | Graph equality; reference is `simp [deleteEdges]`. `rfl` does not unfold the definition. |
| m06 | `(single i j c * M) a b = 0` | `finish [Matrix.mul_apply, h]`; `steps [single, Matrix.mul_apply]` | Matrix entry equality; reference is `simp [mul_apply, h.symm]`. |
| m07 | `(∃ y ∈ o.map f, p y) ↔ ∃ x ∈ o, p (f x)` | `finish` | Iff between existential statements; reference is `simp`. Not an equality for `calc_block`. |
| m08 | `Odd (-1 : α)` | `close_from [odd_neg_one]`; `finish` | Direct fact; saved C proof is `simpa using odd_neg_one`. |
| m09 | `card (s.sigma t) = sum (map (fun a => card (t a)) s)` | `finish [Multiset.sigma]` | Multiset cardinality equality; reference is `simp [Multiset.sigma, (· ∘ ·)]`. The composition fact is also needed (not tested). |
| m10 | `n ≤ 1 ↔ n = 1` (PNat) | `finish` | PNat order iff equality; reference is `simp`. Not an equality goal. |
| m11 | `(G.replaceVertex s t).Adj t w ↔ G.Adj s w` | `finish [SimpleGraph.replaceVertex, hw]` | Adjacency iff; reference is `simp [replaceVertex, hw]`. Needs `simp`, not a short rule list. |
| m12 | `M.IsRkFinite {e}` | `finish` | Rank-finiteness proposition; reference is `simp`. Needs the library fact, not a direct named hypothesis. |
| m13 | `s.toList.isEmpty ↔ s = 0` | `finish` | List-empty iff zero; reference is `simp`. Needs the right library lemma or field. |
| m14 | `Monotone f ↔ ∀ s ⦃a⦄, a ∉ s → f s ≤ f (insert a s)` | `finish [monotone_iff_forall_le_cons]` | Monotone iff forall; reference is `simp [monotone_iff_forall_le_cons]`. Plain `intro` starts on the wrong shape. |
| m15 | `rdrop l 0 = l` | `unfold_norm [List.rdrop]`; `finish [List.rdrop]` | Local definition; reference is `simp [rdrop]`. C2 repair tried `unfold_norm [List.rdrop]`. |
| m16 | `SemiconjBy (m * a) (n * x) (n * y)` | `unfold_norm [SemiconjBy]`; `finish [h]` | `SemiconjBy` must unfold to an equality; reference is `simp [h]`. Not an equality before unfolding. |
| m17 | `box (n + 1) 0 = ∅` | `unfold_norm [box]`; `finish [box]` | Local definition; reference is `simp [box]`. Saved C proof is `unfold box; simp`. |
| m18 | `min 1 a = 1` | `finish` | Min equality; reference is `simp`. Needs order and bot lemmas, not a direct rule chain. |
| m19 | `IsVertexCover G .univ` | `finish [IsVertexCover]` | Vertex-cover proposition; reference is `simp [IsVertexCover]`. Needs unfolding plus membership simplification. |
| m20 | `(2 : ℕ).log2 = 1` | `finish [log2_def]`; `unfold_norm [log2_def]` | Logarithm value; reference is `simp [log2_def]`. Saved plain proof is `decide` or `rfl`. |

Counts:

- 20/20 goals are plausible with `finish` (from the saved reference proofs, not a new test).
- 10/20 goals are syntactic equalities and so could be considered for `calc_block`: m01, m03, m04, m05, m06, m09, m15, m17, m18, m20.
- `calc_block` is still a weak fit for most equalities because it needs named rewrite rules, not `ext`, induction, order computation, or definition unfolding.
- 10/20 goals are not syntactic equalities: m02, m07, m08, m10, m11, m12, m13, m14, m16, m19. `calc_block` cannot apply to them.
- `steps` has a clear fit for m03 and m06; `unfold_norm` for m15, m16, m17, and m20; `close_from` for m08.

No lemma is recorded as "cannot express".
The failed attempts below show that the model did not get a chance to test this, because the checker did not load the layer.

## Failed attempts in C and C2

I assign one primary cause to each failed attempt.
If a failure has several errors, the first reported error sets the primary cause.

- **missing or renamed lemma**: an unknown identifier, constant, or field used as a library lemma or projection.
- **unavailable tactic**: Lean reports `unknown tactic`.
- **goal-shape error**: wrong `intro` or `rcases`, type mismatch, unsolved goals, rewrite pattern not found, or a proof that starts on the wrong subgoal.
- **shape the layer would have helped with**: `rfl` fails on a definition that `unfold_norm` or `finish` is designed to unfold.

### Counts by primary cause

| condition | missing or renamed lemma | unavailable tactic | goal-shape error | shape the layer would have helped with | total failed |
|---|---:|---:|---:|---:|---:|
| C | 6 | 0 | 14 | 1 | 21 |
| C2 | 5 | 5 | 11 | 2 | 23 |
| C + C2 | 11 | 5 | 25 | 3 | 44 |

The 3 "layer would have helped" entries are `m15` C initial, `m05` C2 initial, and `m15` C2 initial: each used `rfl` on a definition that does not reduce by `rfl`.
The 25 goal-shape errors are also mostly on goals that `finish` could address if it were loaded.
The small "layer would have helped" count does not mean the layer fits only 3 goals; it only marks failed attempts whose first error is a failed definitional `rfl`.

### Short quotes

Missing or renamed lemma:

> `m02` C repair: `rw [mem_support] at hx` -> `Unknown identifier 'mem_support'`

> `m12` C2 repair: `exact M.finite_singleton e` -> `Invalid field 'finite_singleton'`

> `m18` C initial: `exact min_eq_left (IsBotOneClass.bot_le a)` -> `Unknown constant 'IsBotOneClass.bot_le'`

> `m11` C2 repair: `simp only [ite_adj] at h` -> `Unknown identifier 'ite_adj'`

Unavailable tactic:

> `m15` C2 repair: `unfold_norm [List.rdrop]` -> `error: unknown tactic`

> `m08` C2 repair: `rw [Odd]`, `use -1`, `ring` -> `error: unknown tactic`

> `m16` C2 repair: `simp only [SemiconjBy] at h ⊢`, `rw [h.eq]`, `ring` -> `error: unknown tactic`

Goal-shape error:

> `m14` C repair: `intro x hx` -> `Tactic 'introN' failed: There are no additional binders or 'let' bindings in the goal to introduce`

> `m16` C initial: `intro c` -> `Tactic 'introN' failed: There are no additional binders or 'let' bindings in the goal to introduce`

> `m01` C initial: induction proof -> `unsolved goals` with `⊢ [l[0]] = take 1 l`

> `m18` C repair: `exact min_eq_left (bot_le : (1 : α) ≤ a)` -> `Type mismatch ... bot_le has type ⊥ ≤ ?m.22 but is expected to have type 1 ≤ a`

Shape the layer would have helped with:

> `m15` C initial: `rfl` -> `The left-hand side l.rdrop 0 is not definitionally equal to the right-hand side l`

> `m05` C2 initial: `rfl` -> `The left-hand side G.deleteEdges ∅ is not definitionally equal to the right-hand side G`

> `m15` C2 initial: `rfl` -> `The left-hand side l.rdrop 0 is not definitionally equal to the right-hand side l`

### Per-attempt classification

| condition | lemma | phase | primary cause | observed error excerpt |
|---|---|---|---|---|
| C | m01 | initial | goal-shape error | error: unsolved goals / case zero |
| C | m01 | repair | goal-shape error | error: unsolved goals / case succ.cons.zero |
| C | m02 | initial | goal-shape error | error(lean.unknownIdentifier): Unknown identifier `hlen` / error: `simp` made no progress |
| C | m02 | repair | missing or renamed lemma | error(lean.unknownIdentifier): Unknown identifier `mem_support` / error: unsolved goals |
| C | m04 | initial | goal-shape error | error: unsolved goals / n : ℕ |
| C | m04 | repair | goal-shape error | error: unsolved goals / n : ℕ |
| C | m06 | initial | goal-shape error | error: unsolved goals / l : Type u_1 |
| C | m06 | repair | goal-shape error | error: unsolved goals / l : Type u_1 |
| C | m11 | initial | missing or renamed lemma | error(lean.unknownIdentifier): Unknown identifier `replaceVertex_adj` / error(lean.unknownIdentifier): Unknown identifier `replaceVertex_adj` |
| C | m11 | repair | goal-shape error | error: Tactic `rcases` failed: `h : Decidable.rec (fun h => (fun x => G.Adj s w) h) (fun h => (fun x => False) h) / (inst✝ w t)` is not an inductive d |
| C | m12 | initial | missing or renamed lemma | error(lean.unknownIdentifier): Unknown identifier `isRkFinite_singleton` / error: unsolved goals |
| C | m12 | repair | missing or renamed lemma | error(lean.invalidField): Invalid field `finite_singleton`: The environment does not contain `Matroid.finite_singleton`, so it is not possible to proj |
| C | m13 | initial | missing or renamed lemma | error(lean.invalidField): Invalid field `toList_eq_nil_iff`: The environment does not contain `Quot.toList_eq_nil_iff`, so it is not possible to proje |
| C | m14 | initial | goal-shape error | error: Tactic `introN` failed: There are no additional binders or `let` bindings in the goal to introduce / α : Type u_1 |
| C | m14 | repair | goal-shape error | error: Tactic `introN` failed: There are no additional binders or `let` bindings in the goal to introduce / α : Type u_1 |
| C | m15 | initial | shape the layer would have helped with | error: Tactic `rfl` failed: The left-hand side / l.rdrop 0 |
| C | m16 | initial | goal-shape error | error: Tactic `introN` failed: There are no additional binders or `let` bindings in the goal to introduce / α : Type u_1 |
| C | m16 | repair | goal-shape error | error(lean.invalidField): Invalid field `eq`: The environment does not contain `Eq.eq`, so it is not possible to project the field `eq` from an expres |
| C | m18 | initial | missing or renamed lemma | error(lean.unknownIdentifier): Unknown constant `IsBotOneClass.bot_le` |
| C | m18 | repair | goal-shape error | error: Type mismatch / bot_le |
| C | m19 | initial | goal-shape error | error: Type mismatch / Set.mem_univ v |
| C2 | m01 | initial | goal-shape error | error: omega could not prove the goal: / a possible counterexample may satisfy the constraints |
| C2 | m01 | repair | goal-shape error | error: omega could not prove the goal: / a possible counterexample may satisfy the constraints |
| C2 | m02 | initial | goal-shape error | error(lean.unknownIdentifier): Unknown identifier `h` / error(lean.unknownIdentifier): Unknown identifier `hx''` |
| C2 | m02 | repair | goal-shape error | error: `simp` made no progress / error: unexpected identifier; expected command |
| C2 | m04 | initial | goal-shape error | error: unsolved goals / n : ℕ |
| C2 | m04 | repair | goal-shape error | error: Tactic `rewrite` failed: Did not find an occurrence of the pattern / (Equiv.swap ?a ?b) ?x |
| C2 | m05 | initial | shape the layer would have helped with | error: Tactic `rfl` failed: The left-hand side / G.deleteEdges ∅ |
| C2 | m06 | initial | goal-shape error | error: unsolved goals / l : Type u_1 |
| C2 | m06 | repair | goal-shape error | error: unsolved goals / l : Type u_1 |
| C2 | m08 | initial | unavailable tactic | error: unknown tactic / error: unsolved goals |
| C2 | m08 | repair | unavailable tactic | error: unknown tactic / error: unsolved goals |
| C2 | m11 | initial | missing or renamed lemma | error(lean.unknownIdentifier): Unknown identifier `replaceVertex_adj` / error(lean.unknownIdentifier): Unknown identifier `replaceVertex_adj` |
| C2 | m11 | repair | missing or renamed lemma | error(lean.unknownIdentifier): Unknown identifier `ite_adj` / error: Type mismatch |
| C2 | m12 | initial | missing or renamed lemma | error(lean.unknownIdentifier): Unknown identifier `isRkFinite_singleton` / error: unsolved goals |
| C2 | m12 | repair | missing or renamed lemma | error(lean.invalidField): Invalid field `isRkFinite_singleton`: The environment does not contain `Matroid.isRkFinite_singleton`, so it is not possible |
| C2 | m14 | initial | goal-shape error | error: Tactic `introN` failed: There are no additional binders or `let` bindings in the goal to introduce / α : Type u_1 |
| C2 | m14 | repair | goal-shape error | error: Tactic `introN` failed: There are no additional binders or `let` bindings in the goal to introduce / α : Type u_1 |
| C2 | m15 | initial | shape the layer would have helped with | error: Tactic `rfl` failed: The left-hand side / l.rdrop 0 |
| C2 | m15 | repair | unavailable tactic | error: unknown tactic / error: unsolved goals |
| C2 | m16 | initial | unavailable tactic | error: unknown tactic |
| C2 | m16 | repair | unavailable tactic | error: unknown tactic |
| C2 | m18 | initial | missing or renamed lemma | error(lean.unknownIdentifier): Unknown constant `IsBotOneClass.bot_le` |
| C2 | m18 | repair | goal-shape error | error: Type mismatch / bot_le |

## Limits

This diagnostic used only the saved records in `runs/model-test-mid2/`.
It did not run the layer, the checker, or any model call.
The goal-shape plausibility column is a static judgement from each statement and saved reference proof.
It shows that goal shape is not the reason the layer was unused.
The direct evidence for the cause is the missing layer import in every bench and check file, and the `unknown tactic` error on the one layer attempt.
