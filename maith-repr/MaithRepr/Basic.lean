/-
  MaithRepr — a representation layer for Lean 4 proofs.

  Every construct here is a named macro or elaborator that expands to ordinary
  Lean terms and tactics, so the kernel checks the result exactly as it would
  check a hand-written proof. Nothing here adds axioms, `sorry`s, or a trusted
  oracle; the layer is syntax plus a little metaprogramming for plumbing.

  The five constructs:

  * `steps [r₁, ← r₂, r₃]`      — rewrite chain, one named rule per step.
  * `calc_block`                 — vertical step block; the layer computes the
                                   intermediate terms and builds the chain.
  * `close_from [h₁, h₂, lem]`   — close the goal from named facts by a bounded
                                   backward search.
  * `unfold_norm [d₁, d₂]`       — unfold definitions, simplify, then finish.
  * `finish`                     — try a fixed battery of closers and report
                                   which one worked.
-/
import Mathlib.Tactic.Common
import Mathlib.Tactic.DepRewrite
import Mathlib.Tactic.NormNum.Basic
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring.RingNF
import Mathlib.Tactic.Ring.Basic
import Mathlib.Tactic.Linarith.Frontend
import Mathlib.Tactic.Positivity.Core

namespace MaithRepr
namespace R

open Lean Elab Tactic Meta Parser.Tactic

/-! ## A rewrite-rule argument: a term, optionally reversed -/

declare_syntax_cat ppRule
syntax (name := ppRuleRev) "← " term : ppRule
syntax (name := ppRuleFwd) term : ppRule

/-- Collect the identifiers of a syntax tree in source order. -/
private partial def collectIdents (s : Syntax) : Array (TSyntax `ident) :=
  let here := if s.getKind == `ident then #[⟨s⟩] else #[]
  s.getArgs.foldl (init := here) fun acc c => acc ++ collectIdents c

/-- True if a location node contains `at *`. -/
private partial def hasWildcard (s : Syntax) : Bool :=
  s.getKind == ``Lean.Parser.Tactic.locationWildcard || s.getArgs.any hasWildcard

private def isRuleKind (k : Name) : Bool :=
  k == ``ppRuleRev || k == ``ppRuleFwd

/-- `← h` is ambiguous with the monadic `←`, so the parser keeps a `choice` node.
Pick the rule alternative. -/
private def unwrapRule (s : Syntax) : Syntax :=
  if s.getKind == `choice then
    -- prefer the reversed reading: `← h` is a rule, not the monadic bind
    let rev? := s.getArgs.find? (fun a => a.getKind == ``ppRuleRev)
    let any? := s.getArgs.find? (fun a => isRuleKind a.getKind)
    (rev? <|> any?).getD s
  else s

/-- Split a rule into (reversed?, term). -/
private def ppRuleParts (r : TSyntax `ppRule) : Bool × Term :=
  let raw := unwrapRule r.raw
  match raw.getArgs with
  | #[_, t] => (true, ⟨t⟩)
  | #[t] => (false, ⟨t⟩)
  | _ => (false, ⟨raw⟩)

/-- Collect the rule nodes of a syntax tree in source order. -/
private partial def collectRules (s : Syntax) : Array (TSyntax `ppRule) :=
  let s := unwrapRule s
  let here := if isRuleKind s.getKind then #[⟨s⟩] else #[]
  s.getArgs.foldl (init := here) fun acc c => acc ++ collectRules c

/-! ## R1 — `steps`: a named rewrite chain

`steps [h₁, ← h₂, h₃]` rewrites the goal with each named rule in turn, and
`steps [h₁, h₂] at h` rewrites the hypothesis `h`. It differs from
`rw [h₁, ← h₂, h₃]` in one way that matters to a learner: when a step fails, the
error names the step index and the rule, and shows the goal as it stood *at that
step*, rather than reporting the first pattern that did not match. The rewriting
is the same `elabRewrite`/`replaceTargetEq` machinery `rw` uses, so the proof
term is the ordinary one. -/

syntax (name := stepsTac) "steps " "[" ppRule,* "]" (location)? : tactic

@[tactic stepsTac] def evalSteps : Tactic := fun stx => do
  let `(tactic| steps [$rules,*] $[$loc]?) := stx | throwUnsupportedSyntax
  withMainContext do
  let rules := rules.getElems
  let n := rules.size
  let ids ← match loc with
    | some l =>
      if hasWildcard l then
        throwError "steps: `at *` is not supported; name the hypotheses instead"
      pure (collectIdents l)
    | none => pure #[]
  let mut i : Nat := 0
  for r in rules do
    i := i + 1
    let parts := ppRuleParts r
    let symm := parts.1
    let t := parts.2
    let before? ← try some <$> (← getMainGoal).getType catch _ => pure none
    try
      if ids.isEmpty then
        rewriteTarget t.raw symm
      else
        -- resolve each name fresh: rewriting one hypothesis can rebuild the context
        for id in ids do
          rewriteLocalDecl t.raw symm (← getFVarId id.raw)
    catch e =>
      let goalMsg ← match before? with
        | some g => withMainContext do pure m!"\n  goal at that step:{indentExpr g}"
        | none => pure m!""
      throwError "steps: step {i} of {n} failed (rule `{t}`).{goalMsg}\n  detail: {e.toMessageData}"
  -- `rw` closes the goal with `rfl` when the last step makes both sides equal.
  if ids.isEmpty then
    let s ← saveState
    let ok ← try
      evalTactic (← `(tactic| rfl))
      pure true
    catch _ => pure false
    unless ok do restoreState s

/-! ## R2 — `calc_block`: a vertical step block with computed intermediates

The learner writes only the rules, one per line:

```
calc_block
  | Nat.add_zero
  | Nat.add_zero
```

The layer computes the intermediate terms, builds the `Eq.trans` chain, closes the
last link with `rfl`/`assumption` when it can, and reports the chain it found.
The result is a proof term, not a script: nothing is left to trust. -/

syntax (name := calcBlock) "calc_block" ppLine (colGe ("| " ppRule) ppLine)+ : tactic

@[tactic calcBlock] def evalCalcBlock : Tactic := fun stx => do
  withMainContext do
  let mainGoal ← getMainGoal
  let target ← instantiateMVars (← mainGoal.getType)
  let some (α, lhs₀, rhs) := target.eq? | throwError
    "calc_block: the goal is not an equality, so there is nothing to chain.\n  goal:{indentExpr target}"
  let u ← getLevel α
  let rules := collectRules stx
  if rules.isEmpty then throwError "calc_block: no steps given"
  -- Walk the chain. `cur` is the goal `lhs_i = rhs`; each step rewrites `lhs_i`
  -- and closes `cur` with `Eq.trans stepProof <next goal>`.
  let mut cur := mainGoal
  let mut curLhs := lhs₀
  let mut extra : Array MVarId := #[]
  let mut trail : Array (MessageData × Expr) := #[]
  let mut i : Nat := 0
  for r in rules do
    i := i + 1
    let parts := ppRuleParts r
    let symm := parts.1
    let t := parts.2
    -- elaboration and rewrite share one `withSynthesize` block, so instance
    -- arguments that only become known during the rewrite are still deferred
    let res ← try
      cur.withContext do
        Term.withSynthesize do
          let heq ← withRef t do elabTerm t.raw none true
          cur.rewrite curLhs heq symm
    catch e =>
      throwError "calc_block: step {i} (`{t}`) did not apply to\n  {curLhs}\n  {e.toMessageData}"
    let next ← withRef t do cur.withContext do
      let ty := mkAppN (mkConst ``Eq [u]) #[α, res.eNew, rhs]
      mkFreshExprMVar (some ty) (userName := `calc_step)
    cur.assign (mkAppN (mkConst ``Eq.trans [u])
      #[α, curLhs, res.eNew, rhs, res.eqProof, next])
    extra := extra ++ res.mvarIds.toArray
    trail := trail.push (m!"{t}", res.eNew)
    curLhs := res.eNew
    cur := next.mvarId!
  -- Close the last link if it is reflexive or a hypothesis; otherwise leave it.
  let closed ← cur.withContext do
    let s ← saveState
    let ok ← try
      cur.refl
      pure true
    catch _ => pure false
    if ok then pure true
    else
      restoreState s
      let s ← saveState
      if ← cur.assumptionCore then pure true
      else
        restoreState s
        pure false
  let mut msg := m!"calc_block: {rules.size} step(s), starting at {lhs₀}"
  for p in trail do
    msg := msg ++ m!"\n  → {p.2}   ({p.1})"
  if closed then msg := msg ++ m!"\n  last link closed by rfl/assumption"
  logInfo msg
  let remaining := (if closed then #[] else #[cur]) ++ extra
  replaceMainGoal remaining.toList

/-! ## R3 — `close_from`: close the goal from named facts

`close_from [h₁, h₂, le_trans]` runs a small backward search: `rfl`, `assumption`,
then `apply` one of the named facts, recursing on the subgoals with a depth bound.
The learner names the facts and the lemma; the layer works out the argument order
and the implicit arguments. -/

syntax (name := closeFrom) "close_from " "[" term,* "]" : tactic

/-- Try one tactic on the current goal, restoring the state if it fails. -/
private def attempt (tac : TSyntax `tactic) : TacticM Bool := do
  let s ← saveState
  let ok ← try
    evalTactic tac
    pure true
  catch _ => pure false
  unless ok do restoreState s
  return ok

/-- Close the current goal from `facts`: leaves first, then `apply` a fact and
recurse on the subgoals. -/
private partial def closeGoal (facts : Array Term) (depth : Nat) : TacticM Bool := do
  let gs ← (← getGoals).filterM fun g => not <$> g.isAssigned
  setGoals gs
  if gs.isEmpty then return true
  if gs.length > 1 then
    for g in gs do
      setGoals [g]
      unless ← closeGoal facts depth do return false
    return true
  for f in facts do
    if ← attempt (← `(tactic| exact $f)) then return true
  if ← attempt (← `(tactic| assumption)) then return true
  if ← attempt (← `(tactic| rfl)) then return true
  if depth == 0 then return false
  for f in facts do
    let s ← saveState
    if ← attempt (← `(tactic| apply $f)) then
      let goals ← (← getGoals).filterM fun g => not <$> g.isAssigned
      let mut ok := true
      for g in goals do
        setGoals [g]
        unless ← closeGoal facts (depth - 1) do
          ok := false
          break
      if ok then return true
    restoreState s
  return false

@[tactic closeFrom] def evalCloseFrom : Tactic := fun stx => do
  let `(tactic| close_from [$facts,*]) := stx | throwUnsupportedSyntax
  withMainContext do
  let target ← instantiateMVars (← (← getMainGoal).getType)
  let fs := facts.getElems
  if ← closeGoal fs 2 then
    setGoals []
  else
    let names := fs.map (fun t => toString t)
    throwError "close_from: could not close the goal from {names}.\n  goal:{indentExpr target}\n  tried: each fact as `exact`, `assumption`, `rfl`, and each fact as `apply` with the subgoals closed the same way (depth 2)"

/-! ## R4 — `unfold_norm`: unfold, simplify, finish

`simp only [d₁, d₂]` unfolds the named definitions and simplifies, then a fixed
finishing battery is tried. It is a macro, so the expansion is visible with
`set_option pp.all true` or by asking Lean for the elaborated term. -/

syntax (name := unfoldNorm) "unfold_norm " "[" Lean.Parser.Tactic.simpLemma,* "]" : tactic

macro_rules
  | `(tactic| unfold_norm [$ds,*]) =>
    `(tactic| (simp only [$ds,*]
               try ring_nf
               try omega
               try norm_num
               try assumption
               try rfl))

/-! ## R5 — `finish`: try a battery of closers, report the winner

The learner does not have to know which tactic family applies. The layer tries
them in a fixed order and logs the one that closed the goal. Every candidate is a
real tactic, so whatever closes the goal is kernel-checked. -/

syntax (name := finishTac) "finish" (" [" Lean.Parser.Tactic.simpLemma,* "]")? : tactic

@[tactic finishTac] def evalFinish : Tactic := fun stx => do
  let `(tactic| finish $[[$fs,*]]?) := stx | throwUnsupportedSyntax
  withMainContext do
  let _ ← getMainGoal
  let mut cands : List (TSyntax `tactic) := []
  match fs with
  | some fs =>
    cands := [← `(tactic| simp_all only [$fs,*]), ← `(tactic| simp [$fs,*])]
  | none => pure ()
  cands := cands ++ [← `(tactic| rfl), ← `(tactic| assumption),
    ← `(tactic| contradiction), ← `(tactic| omega), ← `(tactic| norm_num),
    ← `(tactic| ring), ← `(tactic| linarith), ← `(tactic| positivity),
    ← `(tactic| simp_all), ← `(tactic| simp), ← `(tactic| decide)]
  for c in cands do
    let s ← saveState
    let ok ← try
      evalTactic c
      pure true
    catch _ => pure false
    if ok then
      if (← getGoals).isEmpty then
        logInfo m!"finish: closed by `{c}`"
        return
      else
        restoreState s
    else
      restoreState s
  let target ← (← getMainGoal).getType
  throwError "finish: no closer in the battery worked on this goal.\n  goal:{indentExpr target}"

end R
end MaithRepr
