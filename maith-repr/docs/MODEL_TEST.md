# MODEL_TEST — does the Maith Lean layer help a model write proofs?

Date: 2026-12-21. Bench: the 20 lemmas in `MaithRepr/Bench/`.
Package: `maith-repr` (Lean `v4.31.0`, Mathlib `v4.31.0`).

## Question

For one fixed model, does writing through the Maith representation layer make
Lean proofs more likely to compile, shorter, or need fewer edits than plain
Lean? This run measures compilation success, proof length, and edit count.

## Short result

No clear win for the layer on this run.

- **A (plain, shortcuts allowed)**: 17/20 one-shot, 18/20 final, median 19 chars.
- **B (plain, no `exact?`/`aesop`)**: 15/20 one-shot, 18/20 final, median 23.5 chars.
- **C (layer, no `exact?`/`aesop`)**: 17/20 one-shot, 17/20 final, median 15 chars.

Condition C was allowed to use plain Lean as well as the layer. The model used a
layer construct in only 6 of 20 C proofs. Four of those 6 compiled and 2 failed
(`a03` with `steps`, `a04` with `calc_block`). The C failure `c02` was a plain
proof that tried `intro`, which `close_from` does not support.

The sample is 20 small lemmas, one conversation per lemma and condition. Treat
small differences as noise.

## Method

### Fixed files

- `tools/model_test_prompts.json` — fixed model settings, condition rules, style
  reference, layer construct reference, repair template, and all 20 theorem
  statements/contexts.
- `tools/model_test.py` — runner. It renders prompts, calls the model, inserts
  each proof into a copy of the bench file, runs `lake build`, and saves raw
  results.
- `runs/model-test/prompts.json` — the exact 60 initial prompts and their SHA-256
  hashes from this run.
- `runs/model-test/raw-results.json` — all replies, proofs, prompts, token usage,
  compiler output, edit counts, and the summary object.
- `runs/model-test/items/<lemma>-<condition>.json` — one raw record per case.
- `runs/model-test/calls.jsonl` and `replies.jsonl` — line-oriented logs.
- `runs/model-test/summary.md` — the generated summary tables.

### Model and calls

| setting | value |
|---|---|
| OpenHands profile model | `openhands/deepseek-v4.1-flash` (free built-in managed profile) |
| API model name | `deepseek-v4.1-flash` |
| Endpoint | `https://llm-proxy.app.all-hands.dev/v1/chat/completions` |
| System lead | OpenHands identity sentence required by the proxy, then fixed system instructions |
| Temperature | 0 |
| Reasoning effort | `none` (accepted; reasoning tokens = 0) |
| Output cap per call | `max_tokens = 1024` |
| Request timeout | 180 s |
| Repair rounds | 1 |
| API errors | 0 |
| Cap hits (`finish_reason = length`) | 0 |

Each lemma × condition is a separate chat-completion conversation with no
history from any other lemma or condition. The initial call is one shot. If it
fails compilation or validation, the same conversation gets one repair message
with the cleaned Lean error blocks. The repair reply is compiled again and
scored. There is no third attempt.

Total calls: 71 (60 initial + 11 repair attempts). Tokens: input 38,119; output
1,675; total 39,794.

Cost: no paid key was used; the free managed profile was used. The account
charge is USD 0.00. The proxy's raw `usage.cost` field is an upstream list-cost
estimate and sums to USD 0.002780 for these 71 calls; it is kept in
`raw-results.json` for audit.

### Conditions

All three conditions receive the same theorem statement, the same theorem file
context, and the same instruction to return only the proof body after `:= by`.
The full prompt text is in `tools/model_test_prompts.json`; a frozen rendered
copy is in `runs/model-test/prompts.json`.

**Condition A — plain, shortcuts allowed**

- Ordinary Lean 4 tactics only; no MaithRepr layer constructs.
- May use any Mathlib lemma from the file's imports.
- May use `exact?`, `aesop`, and `simp`.
- Forbidden: `sorry`, `admit`, new `axiom` declarations.
- Shown synthetic plain-style examples (`exact` and `calc` patterns). These are
  not bench lemmas, so they do not leak a target proof.

**Condition B — plain, no shortcuts**

- Ordinary Lean 4 tactics only; no MaithRepr layer constructs.
- May use Mathlib lemmas, `simp`, and ordinary Lean tactics.
- Forbidden: `exact?`, `aesop`, `aesop?`, `sorry`, `admit`, new `axiom`
  declarations.
- Shown the same synthetic plain-style examples as A.

**Condition C — representation layer**

- May use plain Lean tactics and the five MaithRepr constructs:
  `steps`, `calc_block`, `close_from`, `unfold_norm`, `finish`.
- May use any Mathlib lemma from the imports and `simp`.
- Forbidden: `exact?`, `aesop`, `aesop?`, `sorry`, `admit`, new `axiom`
  declarations.
- Shown one fixed example for each construct. The examples are generic (from
  `README.md`) and are not target proofs.
- Constructs are unchanged in this test: `close_from` uses only named facts (no
  library search) and has no `intro` support.

The runner also checks the submitted proof text. A/B reject layer construct
names; B/C reject `exact?` and `aesop`; all conditions reject `sorry`, `admit`,
and `axiom`.

### Compilation check

For each attempt the runner copies the lemma's bench file
(`Algebra.lean`, `NatInt.lean`, or `SetFun.lean`) to
`MaithRepr/ModelTestCheck.lean`, replaces the target `*_plain` proof body with
the model's proof, and runs:

```bash
lake build MaithRepr.ModelTestCheck
```

The temporary module is removed after each build. Compilation succeeds only if
`lake build` exits 0 and the proof passed validation. The full compiler output
is stored in the raw record.

### Metrics

- **one-shot success**: initial attempt compiled.
- **fixed by repair**: initial attempt failed, one repair attempt compiled.
- **final success**: one-shot or fixed by repair.
- **edits**: `1` if a repair attempt was made, else `0`. This is the number of
  repair edits per lemma; a failed initial proof gets one edit even when the
  repair also fails.
- **accepted chars**: character count of the proof body that compiled. Failed
  cases have no accepted proof and show `—`. Counts follow `tools/measure.py`:
  leading whitespace is stripped from each line, then lines are joined with
  newlines. Unicode code points are counted.
- **cap hit**: `finish_reason = length`.
- **layer constructs**: names of layer constructs found in any C attempt.

## Results

### Per condition

| condition | n | one-shot success | fixed by repair | final success | median edits | total edits | median accepted chars | cap hits |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A (plain, shortcuts) | 20 | 17/20 | 1/20 | 18/20 | 0 | 3 | 19 | 0 |
| B (plain, no shortcuts) | 20 | 15/20 | 3/20 | 18/20 | 0 | 5 | 23.5 | 0 |
| C (layer) | 20 | 17/20 | 0/20 | 17/20 | 0 | 3 | 15 | 0 |

Median accepted characters use the 18 successful A cases, 18 successful B cases,
and 17 successful C cases.

### Per lemma

`chars` is accepted proof characters; `—` means no accepted proof. `layer` is
the construct name found in the C attempts.

| lemma | A one-shot | A final | A edits | A chars | B one-shot | B final | B edits | B chars | C one-shot | C final | C edits | C chars | C used layer |
|---|---|---|---:|---:|---|---|---:|---:|---|---|---:|---:|---|
| a01 | yes | yes | 0 | 21 | no | no | 1 | — | yes | yes | 0 | 19 | steps |
| a02 | no | no | 1 | — | yes | yes | 0 | 43 | yes | yes | 0 | 15 | steps |
| a03 | no | no | 1 | — | no | yes | 1 | 57 | no | no | 1 | — | steps |
| a04 | no | yes | 1 | 37 | no | no | 1 | — | no | no | 1 | — | calc_block |
| a05 | yes | yes | 0 | 4 | no | yes | 1 | 32 | yes | yes | 0 | 58 | steps |
| a06 | yes | yes | 0 | 18 | yes | yes | 0 | 18 | yes | yes | 0 | 18 | — |
| a07 | yes | yes | 0 | 12 | yes | yes | 0 | 95 | yes | yes | 0 | 12 | — |
| b01 | yes | yes | 0 | 20 | yes | yes | 0 | 20 | yes | yes | 0 | 3 | — |
| b02 | yes | yes | 0 | 19 | yes | yes | 0 | 19 | yes | yes | 0 | 19 | steps |
| b03 | yes | yes | 0 | 22 | yes | yes | 0 | 22 | yes | yes | 0 | 22 | — |
| b04 | yes | yes | 0 | 5 | yes | yes | 0 | 5 | yes | yes | 0 | 5 | — |
| b05 | yes | yes | 0 | 5 | yes | yes | 0 | 5 | yes | yes | 0 | 5 | — |
| b06 | yes | yes | 0 | 28 | yes | yes | 0 | 28 | yes | yes | 0 | 5 | — |
| b07 | yes | yes | 0 | 19 | yes | yes | 0 | 19 | yes | yes | 0 | 15 | — |
| c01 | yes | yes | 0 | 4 | no | yes | 1 | 25 | yes | yes | 0 | 176 | — |
| c02 | yes | yes | 0 | 26 | yes | yes | 0 | 26 | no | no | 1 | — | — |
| c03 | yes | yes | 0 | 75 | yes | yes | 0 | 75 | yes | yes | 0 | 81 | — |
| c04 | yes | yes | 0 | 10 | yes | yes | 0 | 10 | yes | yes | 0 | 10 | — |
| c05 | yes | yes | 0 | 10 | yes | yes | 0 | 10 | yes | yes | 0 | 10 | — |
| c06 | yes | yes | 0 | 166 | yes | yes | 0 | 182 | yes | yes | 0 | 167 | — |

## Failures and repairs

Final failures:

- **A**: `a02`, `a03`. For `a02`, the model tried `ring` on a `CommMonoid` goal,
  then a `pow_succ` rewrite that did not close it. For `a03`, the initial proof
  and the repeated repair both left an unsolved reordered product.
- **B**: `a01`, `a04`. For `a01`, both attempts tried an inverse proof with a
  failed rewrite. For `a04`, both attempts used a rewrite that did not match the
  goal after the first step.
- **C**: `a03`, `a04`, `c02`. `a03` used `steps`; `a04` used `calc_block`; both
  failed again on repair. `c02` used plain `intro`, which does not work for the
  subset goal as written and is outside `close_from`.

Repairs fixed 4 of 11 attempts: A fixed `a04`; B fixed `a03`, `a05`, `c01`; C
fixed none. Cap hits: 0. API errors: 0.

## Caveats

1. **Identifier length.** `finish` (6 chars) is longer than `simp` (4 chars),
   and `steps`/`calc_block`/`close_from`/`unfold_norm` are longer than many plain
   tactics. Character counts are sensitive to construct names. The layer was not
   renamed in this test, as instructed. The difference is small next to the
   observed spread, but do not read single-character gaps as real.
2. **Condition C allows plain Lean.** C measures access to the layer, not forced
   layer use. The model wrote plain proofs in 14 of 20 C cases, and only 4 of the
   6 layer-using cases compiled. A stronger test would force or encourage layer
   use, or report C as two groups: used layer vs did not use layer.
3. **Tiny bench and one sample.** Twenty small lemmas, one conversation per case.
   Temperature 0 was used, but the provider can still vary. A partial earlier
   run gave different results on some lemmas, so do not overfit one row.
4. **One repair round only.** The edit count is 0 or 1. It is not the number of
   edits inside a proof or the number of failed tactics.
5. **Accepted length excludes failures.** Median characters use compiled proofs
   only; failing cases have no accepted length.
6. **Construct capabilities were frozen.** `close_from` has no library search
   and no `intro`, as required. The `c02` C failure is a consequence of that
   boundary, not a harness defect.

## Reproduce

Inside the OpenHands sandbox with the managed free profile:

```bash
cd /workspace/project/maith-repr
export PATH="$HOME/.elan/bin:$PATH"
python3 tools/model_test.py
```

Options:

```bash
python3 tools/model_test.py --resume
python3 tools/model_test.py --only a01 --conditions A C
```

The runner reads `/proc/1/environ` for the managed key refresh URL and session
key; it never prints or writes the API key. Running a new full test overwrites
`runs/model-test/`. The committed raw results are the frozen run reported here.

An early partial run was stopped after 21 cases to strip `lake build` trace noise
from the compiler error sent to the model. The clean runner keeps only Lean
`error:` blocks in the repair prompt and leaves full compiler output in the raw
records. All 60 cases were then run fresh from zero; the results above are that
full run.
