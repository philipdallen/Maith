#!/usr/bin/env python3
"""Measure proof length, plain Lean vs the representation layer.

Each bench lemma is written as

    theorem NAME ... := by
      <proof lines>

    (blank line separates it from the next declaration)

The proof body is the text after `:= by` plus the indented lines that follow,
up to the next blank line or declaration. Leading whitespace is stripped from
every line, so indentation does not inflate the count. Characters are Unicode
code points, not bytes.

Three columns are reported per lemma:

  plain        the proof written in the bench, in ordinary Lean
  best plain   the shortest one-liner found by tools/probe.py (fair baseline)
  layer        the proof written through the layer

Two secondary columns:

  guesses      how many earlier one-liners the author would have tried and
               seen fail before the working one, in the probe's try-order
  names        identifier tokens the author had to supply that look like lemma
               names (contain `.` or `_`, excluding tactic names) -- a rough
               measure of how much of the library the author must recall

Usage:
    python3 tools/measure.py            # table
    python3 tools/measure.py --json     # machine-readable
    python3 tools/measure.py --markdown # table in markdown
"""

import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
BENCH_FILES = [
    ROOT / "MaithRepr" / "Bench" / "Algebra.lean",
    ROOT / "MaithRepr" / "Bench" / "NatInt.lean",
    ROOT / "MaithRepr" / "Bench" / "SetFun.lean",
]
BASELINE = ROOT / "tools" / "baseline.json"

DECL = re.compile(r"^\s*(theorem|lemma|def|end|section|variable|namespace|open|/--)")

TACTIC_NAMES = {
    "ac_rfl", "simp_all", "ring_nf", "norm_num", "calc_block", "close_from",
    "unfold_norm", "all_goals", "set_option", "split_ifs", "push_neg",
}


def parse_proofs(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    proofs = {}
    i = 0
    while i < len(lines):
        m = re.match(r"\s*theorem\s+(\w+)", lines[i])
        if not m:
            i += 1
            continue
        name = m.group(1)
        head = lines[i]
        while ":= by" not in head and i + 1 < len(lines):
            i += 1
            head = lines[i]
        if ":= by" not in head:
            i += 1
            continue
        body = []
        rest = head.split(":= by", 1)[1].strip()
        if rest:
            body.append(rest)
        i += 1
        while i < len(lines) and lines[i].strip() and not DECL.match(lines[i]):
            body.append(lines[i].strip())
            i += 1
        proofs[name] = body
    return proofs


def measure(proof):
    text = "\n".join(proof)
    tokens = re.findall(r"[A-Za-z_][A-Za-z0-9_'.]*", text)
    names = [
        t for t in tokens
        if ("." in t or "_" in t) and t not in TACTIC_NAMES
    ]
    return {"chars": len(text), "lines": len(proof), "names": len(names)}


def main():
    baseline = json.loads(BASELINE.read_text(encoding="utf-8")) if BASELINE.exists() else {}
    rows = {}
    for path in BENCH_FILES:
        for name, proof in parse_proofs(path).items():
            rows[name] = measure(proof)

    pairs = []
    for name in sorted(rows):
        if not name.endswith("_plain"):
            continue
        base = name[: -len("_plain")]
        layer_name = base + "_layer"
        if layer_name not in rows:
            continue
        plain = rows[name]
        layer = rows[layer_name]
        b = baseline.get(base, {})
        best = b.get("best") or {}
        pairs.append(
            {
                "id": base,
                "plain_chars": plain["chars"],
                "plain_lines": plain["lines"],
                "plain_names": plain["names"],
                "best_chars": best.get("chars"),
                "best_proof": best.get("proof"),
                "guesses": b.get("guesses"),
                "layer_chars": layer["chars"],
                "layer_lines": layer["lines"],
                "layer_names": layer["names"],
                "delta_natural": layer["chars"] - plain["chars"],
                "delta_best": (layer["chars"] - best["chars"]) if best else None,
            }
        )

    if "--json" in sys.argv:
        print(json.dumps(pairs, indent=2))
        return

    md = "--markdown" in sys.argv
    if md:
        print("| lemma | plain ch | plain ln | best plain | best one-liner | layer ch | layer ln | vs natural | vs best | plain names | layer names |")
        print("|---|---|---|---|---|---|---|---|---|---|---|")
        for p in pairs:
            print(
                f"| {p['id']} | {p['plain_chars']} | {p['plain_lines']} | {p['best_chars']} | `{p['best_proof']}` | "
                f"{p['layer_chars']} | {p['layer_lines']} | {p['delta_natural']:+d} | {p['delta_best']:+d} | "
                f"{p['plain_names']} | {p['layer_names']} |"
            )
    else:
        hdr = f"{'lemma':6} {'plain':>6} {'best':>6} {'layer':>6} {'vs nat':>7} {'vs best':>8} {'gues':>5} {'n-pl':>5} {'n-ly':>5}"
        print(hdr)
        for p in pairs:
            print(
                f"{p['id']:6} {p['plain_chars']:>6} {p['best_chars']:>6} {p['layer_chars']:>6} "
                f"{p['delta_natural']:>+7} {p['delta_best']:>+8} {p['guesses']:>5} "
                f"{p['plain_names']:>5} {p['layer_names']:>5}"
            )

    tp = sum(p["plain_chars"] for p in pairs)
    tb = sum(p["best_chars"] for p in pairs)
    tl = sum(p["layer_chars"] for p in pairs)
    tn_p = sum(p["plain_names"] for p in pairs)
    tn_l = sum(p["layer_names"] for p in pairs)
    guesses = sum(p["guesses"] for p in pairs)
    shorter_nat = sum(1 for p in pairs if p["delta_natural"] < 0)
    shorter_best = sum(1 for p in pairs if p["delta_best"] < 0)
    print()
    print(f"lemmas: {len(pairs)}")
    print(f"characters   natural plain {tp}   best plain {tb}   layer {tl}")
    print(f"  layer vs natural: {tl - tp:+d} ({(tl - tp) / tp * 100:+.1f}%)   "
          f"shorter on {shorter_nat}/{len(pairs)}")
    print(f"  layer vs best:    {tl - tb:+d} ({(tl - tb) / tb * 100:+.1f}%)   "
          f"shorter on {shorter_best}/{len(pairs)}")
    print(f"lemma names recalled   natural plain {tn_p}   layer {tn_l}")
    print(f"one-liner guesses for the natural plain baseline: {guesses} across {len(pairs)} lemmas")


if __name__ == "__main__":
    main()
