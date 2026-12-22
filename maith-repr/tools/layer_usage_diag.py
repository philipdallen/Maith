#!/usr/bin/env python3
"""Read saved model-test-mid2 records and diagnose layer use. No model calls."""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ITEMS = os.path.join(ROOT, "runs", "model-test-mid2", "items")
CONDS = ("C", "C2")
CATS = [
    "missing or renamed lemma",
    "unavailable tactic",
    "goal-shape error",
    "shape the layer would have helped with",
]

# One primary cause per failed C/C2 attempt. Key: (condition, lemma, phase).
CLASSIFICATION = {
    ("C", "m01", "initial"): "goal-shape error",
    ("C", "m01", "repair"): "goal-shape error",
    ("C", "m02", "initial"): "goal-shape error",
    ("C", "m02", "repair"): "missing or renamed lemma",
    ("C", "m04", "initial"): "goal-shape error",
    ("C", "m04", "repair"): "goal-shape error",
    ("C", "m06", "initial"): "goal-shape error",
    ("C", "m06", "repair"): "goal-shape error",
    ("C", "m11", "initial"): "missing or renamed lemma",
    ("C", "m11", "repair"): "goal-shape error",
    ("C", "m12", "initial"): "missing or renamed lemma",
    ("C", "m12", "repair"): "missing or renamed lemma",
    ("C", "m13", "initial"): "missing or renamed lemma",
    ("C", "m14", "initial"): "goal-shape error",
    ("C", "m14", "repair"): "goal-shape error",
    ("C", "m15", "initial"): "shape the layer would have helped with",
    ("C", "m16", "initial"): "goal-shape error",
    ("C", "m16", "repair"): "goal-shape error",
    ("C", "m18", "initial"): "missing or renamed lemma",
    ("C", "m18", "repair"): "goal-shape error",
    ("C", "m19", "initial"): "goal-shape error",
    ("C2", "m01", "initial"): "goal-shape error",
    ("C2", "m01", "repair"): "goal-shape error",
    ("C2", "m02", "initial"): "goal-shape error",
    ("C2", "m02", "repair"): "goal-shape error",
    ("C2", "m04", "initial"): "goal-shape error",
    ("C2", "m04", "repair"): "goal-shape error",
    ("C2", "m05", "initial"): "shape the layer would have helped with",
    ("C2", "m06", "initial"): "goal-shape error",
    ("C2", "m06", "repair"): "goal-shape error",
    ("C2", "m08", "initial"): "unavailable tactic",
    ("C2", "m08", "repair"): "unavailable tactic",
    ("C2", "m11", "initial"): "missing or renamed lemma",
    ("C2", "m11", "repair"): "missing or renamed lemma",
    ("C2", "m12", "initial"): "missing or renamed lemma",
    ("C2", "m12", "repair"): "missing or renamed lemma",
    ("C2", "m14", "initial"): "goal-shape error",
    ("C2", "m14", "repair"): "goal-shape error",
    ("C2", "m15", "initial"): "shape the layer would have helped with",
    ("C2", "m15", "repair"): "unavailable tactic",
    ("C2", "m16", "initial"): "unavailable tactic",
    ("C2", "m16", "repair"): "unavailable tactic",
    ("C2", "m18", "initial"): "missing or renamed lemma",
    ("C2", "m18", "repair"): "goal-shape error",
}

# Static goal-shape assessment from the target statement and saved reference proof.
LEMMA_PLAN = {
    "m01": ("finish", "Equality goal; reference proof is `simp`. `finish` tries `simp`. A plain induction is not a named rewrite chain."),
    "m02": ("finish [List.toFinsupp_support]", "Subset goal; reference proof is `simp [List.toFinsupp_support]`. Not an equality, so `calc_block` cannot apply."),
    "m03": ("steps [Int.cast_neg, Int.cast_natCast]; finish", "Direct cast equality; plain `rw` proof is a two-rule chain."),
    "m04": ("finish [finAddFlip]", "Equality of Fin values; reference proof is `simp [finAddFlip]`. Needs `simp`, not just a rule list."),
    "m05": ("finish [deleteEdges]", "Graph equality; reference proof is `simp [deleteEdges]`. `rfl` does not unfold the definition."),
    "m06": ("finish [Matrix.mul_apply, h]; steps [single, Matrix.mul_apply]", "Matrix entry equality; reference proof is `simp [mul_apply, h.symm]`."),
    "m07": ("finish", "Iff between two existential statements; reference proof is `simp`. Not an equality for `calc_block`."),
    "m08": ("close_from [odd_neg_one]; finish", "Direct fact `Odd (-1)`; saved C proof is `simpa using odd_neg_one`."),
    "m09": ("finish [Multiset.sigma]", "Multiset cardinality equality; reference proof is `simp [Multiset.sigma, (· ∘ ·)]` (composition fact also needed; not tested)."),
    "m10": ("finish", "PNat `≤` iff equality; reference proof is `simp`. Not an equality goal."),
    "m11": ("finish [SimpleGraph.replaceVertex, hw]", "Adjacency iff; reference proof is `simp [replaceVertex, hw]`. Needs `simp`, not a short rule list."),
    "m12": ("finish", "Rank-finiteness proposition; reference proof is `simp`. Needs the library fact, not a direct named hypothesis."),
    "m13": ("finish", "List-empty iff zero; reference proof is `simp`. Needs the right library lemma/field."),
    "m14": ("finish [monotone_iff_forall_le_cons]", "Monotone iff forall; reference proof is `simp [monotone_iff_forall_le_cons]`. Plain `intro` starts on the wrong shape."),
    "m15": ("unfold_norm [List.rdrop]; finish [List.rdrop]", "Local definition `rdrop`; reference proof is `simp [rdrop]`. C2 repair tried `unfold_norm [List.rdrop]`."),
    "m16": ("unfold_norm [SemiconjBy]; finish [h]", "`SemiconjBy` must unfold to an equality; reference proof is `simp [h]`. Not an equality before unfolding."),
    "m17": ("unfold_norm [box]; finish [box]", "Local definition `box`; reference proof is `simp [box]`. Saved C proof is `unfold box; simp`."),
    "m18": ("finish", "Min equality; reference proof is `simp`. Needs order/bot lemmas, not a direct rule chain."),
    "m19": ("finish [IsVertexCover]", "Vertex-cover proposition; reference proof is `simp [IsVertexCover]`. Needs unfolding plus membership simplification."),
    "m20": ("finish [log2_def]; unfold_norm [log2_def]", "Logarithm computation; reference proof is `simp [log2_def]`. Saved plain proof is `decide` / `rfl`."),
}

LAYER_RE = re.compile(r"\b(steps|calc_block|close_from|unfold_norm|finish)\b")


def load_items(cond):
    out = {}
    for i in range(1, 21):
        path = os.path.join(ITEMS, f"m{i:02d}-{cond}.json")
        with open(path) as f:
            out[f"m{i:02d}"] = json.load(f)
    return out


def main():
    data = {c: load_items(c) for c in CONDS}
    failed_keys = set()
    counts = {c: {cat: 0 for cat in CATS} for c in CONDS}
    attempts = {c: 0 for c in CONDS}
    successes = {c: 0 for c in CONDS}
    layer_items = {c: 0 for c in CONDS}
    layer_attempts = {c: 0 for c in CONDS}
    layer_word_calls = {c: 0 for c in CONDS}
    check_total = check_with_layer = 0
    check_with_open = 0
    prompt_ref = {c: 0 for c in CONDS}
    prompt_cheat = {c: 0 for c in CONDS}
    prompt_claim_open = {c: 0 for c in CONDS}
    accepted_layer = 0

    for c in CONDS:
        for lid, it in data[c].items():
            if it.get("used_layer"):
                layer_items[c] += 1
            if it.get("final_success") and it.get("used_layer"):
                accepted_layer += 1
            p = it.get("initial_prompt", "")
            if "MaithRepr construct reference" in p:
                prompt_ref[c] += 1
            if "One-line cheat sheet" in p:
                prompt_cheat[c] += 1
            if "The checker runs `open MaithRepr.R`" in p:
                prompt_claim_open[c] += 1
            for a in it["attempts"]:
                attempts[c] += 1
                if a.get("success"):
                    successes[c] += 1
                else:
                    failed_keys.add((c, lid, a["phase"]))
                    counts[c][CLASSIFICATION[(c, lid, a["phase"])]] += 1
                if LAYER_RE.search(a.get("proof") or ""):
                    layer_attempts[c] += 1
                cf = a.get("compile", {}).get("check_file") or ""
                check_total += 1
                if "MaithRepr.Basic" in cf:
                    check_with_layer += 1
                if "open MaithRepr.R" in cf:
                    check_with_open += 1
            for call in it.get("calls", []):
                content = call.get("content") or ""
                if LAYER_RE.search(content):
                    layer_word_calls[c] += 1

    assert failed_keys == set(CLASSIFICATION), (
        sorted(failed_keys - set(CLASSIFICATION)),
        sorted(set(CLASSIFICATION) - failed_keys),
    )

    bench_files = sorted(f for f in os.listdir(os.path.join(ROOT, "MaithRepr", "Mid2FinalBench")) if f.endswith(".lean"))
    shadow_files = sorted(f for f in os.listdir(os.path.join(ROOT, "MaithRepr", "Mid2FinalSrc")) if f.endswith(".lean"))
    bench_with_layer = sum(
        ("MaithRepr.Basic" in open(os.path.join(ROOT, "MaithRepr", "Mid2FinalBench", f)).read())
        or ("open MaithRepr.R" in open(os.path.join(ROOT, "MaithRepr", "Mid2FinalBench", f)).read())
        for f in bench_files
    )
    shadow_with_layer = sum(
        ("import MaithRepr" in open(os.path.join(ROOT, "MaithRepr", "Mid2FinalSrc", f)).read())
        or ("open MaithRepr.R" in open(os.path.join(ROOT, "MaithRepr", "Mid2FinalSrc", f)).read())
        for f in shadow_files
    )

    print("== raw counts ==")
    for c in CONDS:
        print(f"{c}: attempts {attempts[c]}, accepted {successes[c]}, failed {attempts[c] - successes[c]}")
        print(f"  items with used_layer {layer_items[c]}/20, attempts with layer text {layer_attempts[c]}, calls with layer word {layer_word_calls[c]}")
        print(f"  prompt: reference {prompt_ref[c]}/20, cheat sheet {prompt_cheat[c]}/20, claims checker opens layer {prompt_claim_open[c]}/20")
    print(f"accepted proofs using layer: {accepted_layer}/40")
    print(f"check files with import MaithRepr.Basic: {check_with_layer}/{check_total}; with open MaithRepr.R: {check_with_open}/{check_total}")
    print(f"bench files with layer import/open: {bench_with_layer}/{len(bench_files)}; shadow files: {shadow_with_layer}/{len(shadow_files)}")

    print("\n== failed attempt primary causes ==")
    print("| condition | missing or renamed lemma | unavailable tactic | goal-shape error | shape the layer would have helped with | total |")
    print("|---|---:|---:|---:|---:|---:|")
    for c in CONDS:
        row = [counts[c][cat] for cat in CATS]
        print(f"| {c} | " + " | ".join(str(x) for x in row) + f" | {sum(row)} |")
    row = [sum(counts[c][cat] for c in CONDS) for cat in CATS]
    print("| C + C2 | " + " | ".join(str(x) for x in row) + f" | {sum(row)} |")

    print("\n== per-lemma goal-shape assessment ==")
    print("| id | plausible layer construct(s) | reason |")
    print("|---|---|---|")
    for lid in sorted(LEMMA_PLAN):
        con, why = LEMMA_PLAN[lid]
        print(f"| {lid} | {con} | {why} |")


if __name__ == "__main__":
    main()
