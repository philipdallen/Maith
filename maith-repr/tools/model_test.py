#!/usr/bin/env python3
"""Run the Maith Lean-layer model test on the 20-lemma bench.

For each lemma and each of three conditions (A, B, C) this script opens a fresh
chat-completion conversation with the fixed OpenHands free model, takes one
proof attempt, compiles it in a copy of the bench file with `lake build`, and
(if it failed) sends the compiler error back for one repair attempt.

All prompts, lemma statements, token caps, and condition rules live in
tools/model_test_prompts.json. Raw replies, token usage, compiler output, and a
summary table are written under runs/model-test/.

Usage:
    python3 tools/model_test.py
    python3 tools/model_test.py --resume
    python3 tools/model_test.py --only a01 --conditions A C
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import statistics
import subprocess
import sys
import textwrap
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from measure import measure

ROOT = Path(__file__).resolve().parent.parent
SPEC_PATH = ROOT / "tools" / "model_test_prompts.json"
OUT_DIR = ROOT / "runs" / "model-test"
ITEMS_DIR = OUT_DIR / "items"
TMP_MODULE = ROOT / "MaithRepr" / "ModelTestCheck.lean"
TMP_MODULE_NAME = "MaithRepr.ModelTestCheck"
DECL_RE = re.compile(
    r"^\s*(theorem|lemma|def|end|section|variable|namespace|open|/--|#|@\[)"
)
LAYER_RE = re.compile(r"(?<![\w.])(steps|calc_block|close_from|unfold_norm|finish)(?![\w.])")
SHORTCUT_RE = re.compile(r"(?<!\w)(exact\?|aesop\??)(?!\w)")
FORBIDDEN_RE = re.compile(r"(?<!\w)(sorry|admit)(?!\w)|^\s*axiom\b", re.M)

COND_ORDER = ["A", "B", "C"]


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def load_spec() -> dict:
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    assert len(spec["lemmas"]) == 20, "model test needs exactly 20 lemmas"
    assert set(spec["conditions"]) == set(COND_ORDER), "conditions must be A, B, C"
    ids = [x["id"] for x in spec["lemmas"]]
    assert len(set(ids)) == 20, "duplicate lemma id"
    return spec


def render_initial_prompt(lemma: dict, condition: str, spec: dict) -> str:
    c = spec["conditions"][condition]
    parts = [
        spec["common_rules"],
        "",
        "Lean context:",
        "```lean",
        lemma["context"],
        "```",
        "",
        "Theorem statement:",
        "```lean",
        lemma["statement"],
        "  <your proof body goes here>",
        "```",
        "",
        c["rules"],
    ]
    if c.get("include_plain_style"):
        parts += ["", spec["plain_style_reference"]]
    if c.get("include_layer_reference"):
        parts += ["", spec["layer_reference"]]
    parts += [
        "",
        "Return only one fenced `lean` code block containing the proof body (the lines after `:= by`).",
    ]
    return "\n".join(parts)


def render_repair_prompt(error_text: str, spec: dict) -> str:
    return spec["repair_template"].format(error=clip_error(error_text))


def clip_error(text: str, limit: int = 4000) -> str:
    text = text.strip()
    if len(text) <= limit:
        return text
    head = text[: limit - 1200]
    tail = text[-1000:]
    return head + "\n... [truncated] ...\n" + tail


def clean_compiler_error(output: str) -> str:
    """Keep Lean error blocks and drop build trace/info noise for the repair prompt."""
    if not output or not output.strip():
        return "The proof did not compile (no compiler output)."
    lines = output.splitlines()
    blocks: list[str] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("error:") and "Lean exited" not in line and "build failed" not in line:
            block = [line]
            i += 1
            while i < len(lines):
                nxt = lines[i]
                if nxt.startswith(("error:", "info:", "warning:", "✖", "Build", "Some required", "- Maith")):
                    break
                if not nxt.startswith("trace:"):
                    block.append(nxt)
                i += 1
            blocks.append("\n".join(block).rstrip())
            continue
        i += 1
    if blocks:
        return "\n\n".join(blocks) + "\n\nerror: build failed"
    # Fallback: drop trace lines and return the rest.
    cleaned = [ln for ln in lines if not ln.startswith("trace:")]
    text = "\n".join(cleaned).strip()
    return text[:4000] if text else "The proof did not compile (no compiler output)."


def strip_comments(code: str) -> str:
    code = re.sub(r"/-.*?-/", "", code, flags=re.S)
    code = re.sub(r"--[^\n]*", "", code)
    return code


def extract_proof(reply: str) -> str | None:
    """Pull a proof body from a fenced block, or from the reply itself."""
    if not reply or not reply.strip():
        return None
    text = reply.strip()
    blocks = re.findall(r"```(?:lean)?[ \t]*\r?\n(.*?)```", text, flags=re.S | re.I)
    body = ""
    if blocks:
        for b in reversed(blocks):
            if b.strip():
                body = b.strip("\n")
                break
    else:
        body = text
    if not body.strip():
        return None
    if ":= by" in body:
        body = body.rsplit(":= by", 1)[1]
    # Drop a leading `by` if the model repeated it.
    lines = body.splitlines()
    while lines and not lines[0].strip():
        lines.pop(0)
    if lines and lines[0].strip() == "by":
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    if not lines:
        return None
    body = textwrap.dedent("\n".join(lines)).strip()
    return body or None


def inspect_proof(proof: str) -> dict:
    stripped = [line.strip() for line in proof.splitlines()]
    m = measure(stripped)
    code = strip_comments(proof)
    return {
        "chars": m["chars"],
        "lines": m["lines"],
        "names": m["names"],
        "used_layer": sorted(set(LAYER_RE.findall(code))),
        "used_shortcuts": sorted(set(SHORTCUT_RE.findall(code))),
    }


def validate_proof(proof: str | None, condition: str, spec: dict) -> list[str]:
    errors: list[str] = []
    if proof is None or not proof.strip():
        return ["No proof body was found in the reply."]
    c = spec["conditions"][condition]
    code = strip_comments(proof)
    if FORBIDDEN_RE.search(code):
        errors.append("Banned token in proof: do not use `sorry`, `admit`, or `axiom`.")
    if c.get("ban_shortcuts"):
        hits = sorted(set(SHORTCUT_RE.findall(code)))
        if hits:
            errors.append(
                "Banned shortcut in this condition: " + ", ".join(hits) + ". Do not use `exact?` or `aesop`."
            )
    if c.get("ban_layer_constructs"):
        hits = sorted(set(LAYER_RE.findall(code)))
        if hits:
            errors.append(
                "MaithRepr layer constructs are not allowed in a plain condition: " + ", ".join(hits)
            )
    if c.get("require_layer_constructs"):
        hits = sorted(set(LAYER_RE.findall(code)))
        if not hits:
            errors.append(
                "This condition requires at least one MaithRepr layer construct: "
                "`steps`, `calc_block`, `close_from`, `unfold_norm`, or `finish`."
            )
    return errors


def make_check_file(lemma: dict, proof: str, include_layer: bool = False) -> str:
    """Copy the bench file and replace the target `_plain` proof body.

    When ``include_layer`` is true (conditions C, C2, and D), ensure the layer is
    imported and opened in the generated check file even if the bench file does
    not already do so.
    """
    src_path = ROOT / lemma["file"]
    lines = src_path.read_text(encoding="utf-8").splitlines()
    target = lemma["id"] + "_plain"
    start = None
    for i, line in enumerate(lines):
        if re.match(rf"^\s*theorem\s+{re.escape(target)}\b", line):
            start = i
            break
    if start is None:
        raise RuntimeError(f"theorem {target} not found in {src_path}")
    j = start
    while j < len(lines) and ":= by" not in lines[j]:
        if DECL_RE.match(lines[j]) and j != start:
            raise RuntimeError(f"could not find `:= by` for {target}")
        j += 1
    if j >= len(lines):
        raise RuntimeError(f"could not find `:= by` for {target}")
    before, after = lines[j].split(":= by", 1)
    # Replace from the end of the `:= by` line's remainder through the proof body.
    body = []
    if after.strip():
        body.append(after.strip())
    k = j + 1
    while k < len(lines) and lines[k].strip() and not DECL_RE.match(lines[k]):
        body.append(lines[k].strip())
        k += 1
    proof_lines = ["  " + ln if ln.strip() else "" for ln in proof.splitlines()]
    new_lines = lines[:j]
    new_lines.append(before + ":= by")
    new_lines.extend(proof_lines)
    new_lines.extend(lines[k:])
    check_text = "\n".join(new_lines) + "\n"
    if include_layer:
        clines = check_text.splitlines()
        if not any(ln.strip() == "import MaithRepr.Basic" for ln in clines):
            clines.insert(0, "import MaithRepr.Basic")
        if not any(ln.strip() == "open MaithRepr.R" for ln in clines):
            last_import = 0
            for idx, ln in enumerate(clines):
                if ln.strip().startswith("import "):
                    last_import = idx
                elif ln.strip() and last_import:
                    break
            if last_import == 0:
                clines.insert(0, "open MaithRepr.R")
            else:
                clines.insert(last_import + 1, "")
                clines.insert(last_import + 2, "open MaithRepr.R")
        # The layer's tactic imports load three original Mathlib modules whose
        # target theorems are hidden in the shadow bench copies.  Block those
        # original names in the check environment so the target cannot be used.
        leaked = {
            "m07": ["exists_mem_map", "Option.exists_mem_map"],
            "m08": ["odd_neg_one"],
            "m18": ["one_min"],
        }.get(lemma.get("id"), [])
        if leaked:
            target = lemma["id"] + "_plain"
            ins = next((i for i, ln in enumerate(clines)
                        if re.match(rf"^\s*theorem\s+{re.escape(target)}\b", ln)), None)
            if ins is not None:
                macros = []
                for name in leaked:
                    for variant in (name, "_root_." + name):
                        macros.append(f'local macro "{variant}" : term => `(by exfalso; omega)')
                clines[ins:ins] = macros
        check_text = "\n".join(clines) + "\n"
    return check_text


def compile_proof(lemma: dict, proof: str, timeout: int = 180) -> dict:
    t0 = time.time()
    try:
        check_text = make_check_file(lemma, proof)
        TMP_MODULE.write_text(check_text, encoding="utf-8")
        env = os.environ.copy()
        env["PATH"] = str(Path.home() / ".elan" / "bin") + ":" + env.get("PATH", "")
        proc = subprocess.run(
            ["lake", "env", "lean", str(TMP_MODULE)],
            cwd=ROOT,
            env=env,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        out = (proc.stdout or "") + (proc.stderr or "")
        return {
            "compile_attempted": True,
            "compile_success": proc.returncode == 0,
            "compiler_returncode": proc.returncode,
            "compiler_output": out,
            "build_ms": int((time.time() - t0) * 1000),
            "check_file": check_text,
        }
    except subprocess.TimeoutExpired as exc:
        return {
            "compile_attempted": True,
            "compile_success": False,
            "compiler_returncode": None,
            "compiler_output": f"lake build timed out after {timeout}s",
            "build_ms": int((time.time() - t0) * 1000),
            "check_file": None,
        }
    except Exception as exc:
        return {
            "compile_attempted": True,
            "compile_success": False,
            "compiler_returncode": None,
            "compiler_output": f"harness error: {type(exc).__name__}: {exc}",
            "build_ms": int((time.time() - t0) * 1000),
            "check_file": None,
        }
    finally:
        try:
            TMP_MODULE.unlink()
        except FileNotFoundError:
            pass


def read_pid1_env() -> dict[str, str]:
    raw = Path("/proc/1/environ").read_bytes().split(b"\0")
    env: dict[str, str] = {}
    for item in raw:
        if b"=" in item:
            k, v = item.split(b"=", 1)
            env[k.decode()] = v.decode()
    return env


class ModelClient:
    def __init__(self, spec: dict):
        self.spec = spec
        self.base_url = spec["endpoint"]
        self.api_key: str | None = None
        self.refresh_key()

    def refresh_key(self) -> None:
        env = read_pid1_env()
        session_key = env["SESSION_API_KEY"]
        url = env["OH_LLM_API_KEY_REFRESH_URL"]
        headers_raw = env.get("OH_LLM_API_KEY_REFRESH_HEADERS", "{}")
        headers = json.loads(headers_raw)
        headers = {k: str(v).replace("${SESSION_API_KEY}", session_key) for k, v in headers.items()}
        req = urllib.request.Request(url, headers=headers, method="GET")
        with urllib.request.urlopen(req, timeout=60) as r:
            self.api_key = r.read().decode().strip()
        if not self.api_key:
            raise RuntimeError("managed LLM key refresh returned an empty key")

    def complete(self, messages: list[dict], meta: dict) -> dict:
        body = {
            "model": self.spec["model"],
            "messages": messages,
            "max_tokens": self.spec["max_tokens_per_call"],
            "temperature": self.spec["temperature"],
            "reasoning_effort": self.spec["reasoning_effort"],
        }
        payload = json.dumps(body, ensure_ascii=False).encode("utf-8")
        last_error = None
        refreshed = False
        started = time.time()
        for attempt in range(4):
            if not self.api_key:
                self.refresh_key()
            req = urllib.request.Request(
                self.base_url,
                data=payload,
                method="POST",
                headers={
                    "Authorization": "Bearer " + self.api_key,
                    "Content-Type": "application/json",
                },
            )
            try:
                with urllib.request.urlopen(req, timeout=self.spec["request_timeout_seconds"]) as r:
                    resp = json.loads(r.read().decode("utf-8"))
                choice = resp["choices"][0]
                content = choice["message"].get("content") or ""
                return {
                    "ok": True,
                    "content": content,
                    "finish_reason": choice.get("finish_reason"),
                    "usage": resp.get("usage") or {},
                    "model": resp.get("model"),
                    "provider": resp.get("provider"),
                    "api_error": None,
                    "elapsed_ms": int((time.time() - started) * 1000),
                    "http_attempts": attempt + 1,
                }
            except urllib.error.HTTPError as exc:
                err_body = exc.read().decode("utf-8", errors="replace")[:1200]
                last_error = f"HTTP {exc.code}: {err_body}"
                if exc.code == 401 and not refreshed:
                    refreshed = True
                    try:
                        self.refresh_key()
                        continue
                    except Exception as rexc:
                        last_error += f"; refresh failed: {rexc}"
                        break
                if exc.code in (429, 500, 502, 503, 504):
                    time.sleep(2 * (attempt + 1))
                    continue
                break
            except Exception as exc:
                last_error = f"{type(exc).__name__}: {exc}"
                time.sleep(2 * (attempt + 1))
                continue
        return {
            "ok": False,
            "content": "",
            "finish_reason": None,
            "usage": {},
            "model": None,
            "provider": None,
            "api_error": last_error or "unknown model error",
            "elapsed_ms": int((time.time() - started) * 1000),
            "http_attempts": 4,
        }


def run_attempt(
    client: ModelClient,
    spec: dict,
    lemma: dict,
    condition: str,
    messages: list[dict],
    phase: str,
    call_counter: list[int],
) -> tuple[dict, dict, list[dict]]:
    call_counter[0] += 1
    reply = client.complete(messages, {"lemma": lemma["id"], "condition": condition, "phase": phase})
    call_record = {
        "call_index": call_counter[0],
        "lemma": lemma["id"],
        "condition": condition,
        "phase": phase,
        "started_at": now_iso(),
        "request": {
            "model": spec["model"],
            "max_tokens": spec["max_tokens_per_call"],
            "temperature": spec["temperature"],
            "reasoning_effort": spec["reasoning_effort"],
        },
        "messages": messages,
        **reply,
        "cap_hit": reply.get("finish_reason") == "length",
        "charged_cost_usd": 0.0,
    }
    proof = extract_proof(reply["content"])
    validation_errors = validate_proof(proof, condition, spec)
    proof_info = inspect_proof(proof) if proof else {"chars": 0, "lines": 0, "names": 0, "used_layer": [], "used_shortcuts": []}
    compile_result = {"compile_attempted": False, "compile_success": False, "compiler_returncode": None, "compiler_output": "", "build_ms": 0, "check_file": None}
    if not validation_errors and proof is not None:
        compile_result = compile_proof(lemma, proof)
    success = bool(
        reply.get("ok")
        and proof is not None
        and not validation_errors
        and compile_result.get("compile_success")
    )
    error_text = (
        "\n".join(validation_errors)
        if validation_errors
        else clean_compiler_error(compile_result.get("compiler_output", ""))
    )
    attempt_record = {
        "phase": phase,
        "call_index": call_counter[0],
        "reply": reply["content"],
        "api_error": reply.get("api_error"),
        "finish_reason": reply.get("finish_reason"),
        "cap_hit": reply.get("finish_reason") == "length",
        "proof": proof,
        "proof_info": proof_info,
        "validation_errors": validation_errors,
        "compile": compile_result,
        "success": success,
        "checker_error": error_text,
    }
    return attempt_record, call_record, messages + [{"role": "assistant", "content": reply["content"]}]


def run_item(client: ModelClient, spec: dict, lemma: dict, condition: str, call_counter: list[int]) -> dict:
    user_prompt = render_initial_prompt(lemma, condition, spec)
    system_prompt = spec["system_prompt"]
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]
    calls: list[dict] = []
    attempts: list[dict] = []
    initial, call, messages = run_attempt(client, spec, lemma, condition, messages, "initial", call_counter)
    calls.append(call)
    attempts.append(initial)
    repair = None
    if not initial["success"] and not initial.get("api_error") and spec["max_repair_rounds"] > 0:
        repair_prompt = render_repair_prompt(initial["checker_error"] or initial["api_error"] or "unknown checker error", spec)
        messages.append({"role": "user", "content": repair_prompt})
        repair, call2, messages = run_attempt(client, spec, lemma, condition, messages, "repair", call_counter)
        calls.append(call2)
        attempts.append(repair)
    one_shot = initial["success"]
    repair_attempted = repair is not None
    repair_fixed = bool(repair_attempted and repair["success"] and not one_shot)
    final_success = bool(one_shot or repair_fixed)
    accepted = initial if one_shot else (repair if repair_fixed else None)
    final_attempt = repair if repair_attempted else initial
    accepted_chars = accepted["proof_info"]["chars"] if accepted else None
    final_chars = final_attempt["proof_info"]["chars"] if final_attempt.get("proof") else None
    used_layer = sorted(set(initial["proof_info"]["used_layer"] + (repair["proof_info"]["used_layer"] if repair else [])))
    cap_hit = any(a["cap_hit"] for a in attempts)
    return {
        "lemma": lemma["id"],
        "group": lemma["group"],
        "file": lemma["file"],
        "statement": lemma["statement"],
        "condition": condition,
        "condition_name": spec["conditions"][condition]["name"],
        "initial_prompt": user_prompt,
        "initial_prompt_sha256": sha256_text(system_prompt + "\n---\n" + user_prompt),
        "one_shot_success": one_shot,
        "repair_attempted": repair_attempted,
        "repair_fixed": repair_fixed,
        "final_success": final_success,
        "edit_count": 1 if repair_attempted else 0,
        "accepted_phase": "initial" if one_shot else ("repair" if repair_fixed else None),
        "accepted_proof": accepted["proof"] if accepted else None,
        "accepted_proof_chars": accepted_chars,
        "final_proof": final_attempt.get("proof"),
        "final_proof_chars": final_chars,
        "used_layer": used_layer,
        "cap_hit": cap_hit,
        "attempts": attempts,
        "calls": calls,
        "finished_at": now_iso(),
    }


def median_or_none(values: list) -> float | int | None:
    vals = [v for v in values if v is not None]
    if not vals:
        return None
    m = statistics.median(vals)
    return int(m) if float(m).is_integer() else m


def build_summary(items: list[dict], spec: dict) -> dict:
    per_condition = {}
    for cond in COND_ORDER:
        rows = [x for x in items if x["condition"] == cond]
        accepted = [x["accepted_proof_chars"] for x in rows if x["final_success"]]
        final_chars = [x["final_proof_chars"] for x in rows if x["final_proof_chars"] is not None]
        per_condition[cond] = {
            "n": len(rows),
            "one_shot_success": sum(1 for x in rows if x["one_shot_success"]),
            "repair_attempted": sum(1 for x in rows if x["repair_attempted"]),
            "repair_fixed": sum(1 for x in rows if x["repair_fixed"]),
            "final_success": sum(1 for x in rows if x["final_success"]),
            "failed_lemmas": [x["lemma"] for x in rows if not x["final_success"]],
            "cap_hits": [x["lemma"] for x in rows if x["cap_hit"]],
            "median_edits": median_or_none([x["edit_count"] for x in rows]),
            "total_edits": sum(x["edit_count"] for x in rows),
            "median_accepted_chars": median_or_none(accepted),
            "median_final_chars": median_or_none(final_chars),
            "accepted_chars_n": len(accepted),
            "accepted_chars": {x["lemma"]: x["accepted_proof_chars"] for x in rows},
        }
    total_calls = sum(len(x["calls"]) for x in items)
    total_prompt = sum((c.get("usage") or {}).get("prompt_tokens", 0) for x in items for c in x["calls"])
    total_completion = sum((c.get("usage") or {}).get("completion_tokens", 0) for x in items for c in x["calls"])
    total_tokens = sum((c.get("usage") or {}).get("total_tokens", 0) for x in items for c in x["calls"])
    cap_hits = [
        {"lemma": x["lemma"], "condition": x["condition"], "phase": a["phase"]}
        for x in items
        for a in x["attempts"]
        if a["cap_hit"]
    ]
    api_errors = [
        {"lemma": x["lemma"], "condition": x["condition"], "phase": a["phase"], "error": a["api_error"]}
        for x in items
        for a in x["attempts"]
        if a.get("api_error")
    ]
    return {
        "n_items": len(items),
        "total_calls": total_calls,
        "total_prompt_tokens": total_prompt,
        "total_completion_tokens": total_completion,
        "total_tokens": total_tokens,
        "charged_cost_usd": 0.0,
        "per_condition": per_condition,
        "cap_hits": cap_hits,
        "api_errors": api_errors,
    }


def render_summary_md(items: list[dict], summary: dict, spec: dict) -> str:
    lines = []
    lines.append("# Maith Lean-layer model test — summary")
    lines.append("")
    lines.append(f"Date: {spec['date']}. Model: `{spec['profile_model']}` (free managed profile).")
    lines.append(f"Settings: temperature={spec['temperature']}, reasoning_effort=`{spec['reasoning_effort']}`, max_tokens={spec['max_tokens_per_call']}, max repair rounds={spec['max_repair_rounds']}.")
    lines.append("")
    lines.append("## Per condition")
    lines.append("")
    lines.append("| condition | n | one-shot success | fixed by repair | final success | median edits | total edits | median accepted chars | cap hits |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for cond in COND_ORDER:
        s = summary["per_condition"][cond]
        lines.append(
            f"| {cond} ({s['n']}) | {s['n']} | {s['one_shot_success']}/{s['n']} | {s['repair_fixed']}/{s['n']} | "
            f"{s['final_success']}/{s['n']} | {s['median_edits']} | {s['total_edits']} | "
            f"{s['median_accepted_chars']} | {len(s['cap_hits'])} |"
        )
    lines.append("")
    lines.append(f"Total calls: {summary['total_calls']}. Tokens: input {summary['total_prompt_tokens']}, output {summary['total_completion_tokens']}, total {summary['total_tokens']}. Charged cost: USD {summary['charged_cost_usd']:.2f}.")
    if summary["cap_hits"]:
        lines.append("")
        lines.append("Cap hits: " + ", ".join(f"{h['lemma']}-{h['condition']}-{h['phase']}" for h in summary["cap_hits"]))
    if summary["api_errors"]:
        lines.append("")
        lines.append("API errors: " + "; ".join(f"{h['lemma']}-{h['condition']}-{h['phase']}: {h['error']}" for h in summary["api_errors"]))
    lines.append("")
    lines.append("## Per lemma")
    lines.append("")
    lines.append("| lemma | condition | one-shot | fixed by repair | final | edits | accepted chars | cap hit | layer constructs |")
    lines.append("|---|---|---|---|---|---:|---:|---|---|")
    for lemma in spec["lemmas"]:
        lid = lemma["id"]
        for cond in COND_ORDER:
            item = next((x for x in items if x["lemma"] == lid and x["condition"] == cond), None)
            if item is None:
                continue
            layer = ", ".join(item["used_layer"]) if item["used_layer"] else "—"
            chars = item["accepted_proof_chars"] if item["accepted_proof_chars"] is not None else "—"
            yes = lambda v: "yes" if v else "no"
            lines.append(
                f"| {lid} | {cond} | {yes(item['one_shot_success'])} | {yes(item['repair_fixed'])} | "
                f"{yes(item['final_success'])} | {item['edit_count']} | {chars} | {yes(item['cap_hit'])} | {layer} |"
            )
    lines.append("")
    lines.append("`accepted chars` is the character count of the proof body that compiled (after the first attempt or the repair). A dash means no proof compiled. Character counts follow `tools/measure.py`: leading whitespace is stripped from each line, then lines are joined with newlines.")
    lines.append("")
    return "\n".join(lines)


def write_progress_outputs(items: list[dict], spec: dict):
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ITEMS_DIR.mkdir(parents=True, exist_ok=True)
    for item in items:
        (ITEMS_DIR / f"{item['lemma']}-{item['condition']}.json").write_text(
            json.dumps(item, indent=2, ensure_ascii=False), encoding="utf-8"
        )
    summary = build_summary(items, spec)
    raw = {
        "generated_at": now_iso(),
        "spec": spec,
        "summary": summary,
        "items": items,
    }
    (OUT_DIR / "raw-results.json").write_text(
        json.dumps(raw, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    (OUT_DIR / "summary.md").write_text(
        render_summary_md(items, summary, spec), encoding="utf-8"
    )
    # Prompts are also written as a separate frozen record.
    prompts = []
    for item in items:
        prompts.append(
            {
                "lemma": item["lemma"],
                "condition": item["condition"],
                "initial_prompt": item["initial_prompt"],
                "initial_prompt_sha256": item["initial_prompt_sha256"],
            }
        )
    (OUT_DIR / "prompts.json").write_text(
        json.dumps(prompts, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    # JSONL logs for quick inspection.
    with (OUT_DIR / "calls.jsonl").open("w", encoding="utf-8") as f:
        for item in items:
            for call in item["calls"]:
                f.write(json.dumps(call, ensure_ascii=False) + "\n")
    with (OUT_DIR / "replies.jsonl").open("w", encoding="utf-8") as f:
        for item in items:
            for attempt in item["attempts"]:
                f.write(
                    json.dumps(
                        {
                            "lemma": item["lemma"],
                            "condition": item["condition"],
                            "phase": attempt["phase"],
                            "reply": attempt["reply"],
                            "proof": attempt["proof"],
                            "success": attempt["success"],
                            "finish_reason": attempt["finish_reason"],
                        },
                        ensure_ascii=False,
                    )
                    + "\n"
                )
    return summary


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--resume", action="store_true", help="skip items with an existing item JSON")
    ap.add_argument("--only", nargs="*", default=None, help="run only these lemma ids")
    ap.add_argument("--conditions", nargs="*", default=None, help="run only these conditions")
    args = ap.parse_args()

    spec = load_spec()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ITEMS_DIR.mkdir(parents=True, exist_ok=True)
    conditions = COND_ORDER if not args.conditions else [c for c in COND_ORDER if c in args.conditions]
    lemmas = spec["lemmas"]
    if args.only:
        lemmas = [x for x in lemmas if x["id"] in set(args.only)]

    items: list[dict] = []
    # Keep prior items for resume or partial runs.
    prior = {}
    if args.resume and ITEMS_DIR.exists():
        for p in sorted(ITEMS_DIR.glob("*.json")):
            try:
                it = json.loads(p.read_text(encoding="utf-8"))
                prior[(it["lemma"], it["condition"])] = it
            except Exception:
                pass
    for lemma in spec["lemmas"]:
        for cond in COND_ORDER:
            key = (lemma["id"], cond)
            if key in prior:
                items.append(prior[key])

    client = None
    call_counter = [0]
    todo = [(lemma, cond) for lemma in lemmas for cond in conditions if (lemma["id"], cond) not in prior]
    print(f"model-test: {len(todo)} conversations to run ({len(items)} already present)", flush=True)
    if todo:
        client = ModelClient(spec)
    for idx, (lemma, cond) in enumerate(todo, 1):
        t0 = time.time()
        print(f"[{idx}/{len(todo)}] {lemma['id']} condition {cond} ...", end=" ", flush=True)
        item = run_item(client, spec, lemma, cond, call_counter)
        items.append(item)
        # sort items in canonical lemma/condition order
        order = {(l["id"], c): i for i, (l, c) in enumerate((l, c) for l in spec["lemmas"] for c in COND_ORDER)}
        items.sort(key=lambda x: order[(x["lemma"], x["condition"])])
        write_progress_outputs(items, spec)
        print(
            f"one-shot={'OK' if item['one_shot_success'] else 'FAIL'} "
            f"repair={'fixed' if item['repair_fixed'] else ('tried' if item['repair_attempted'] else 'none')} "
            f"chars={item['accepted_proof_chars']} cap={item['cap_hit']} ({time.time()-t0:.1f}s)",
            flush=True,
        )
    # Final write over all items, including resumed ones.
    write_progress_outputs(items, spec)
    summary = build_summary(items, spec)
    print("done:", json.dumps(summary["per_condition"], ensure_ascii=False), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
