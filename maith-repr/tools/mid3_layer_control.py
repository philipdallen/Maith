#!/usr/bin/env python3
"""Positive control for the fixed Mid2/Mid3 layer checker wiring."""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTROL = ROOT / "tests" / "LayerUsageControl.lean"


def run_lean(path: Path, timeout: int = 180):
    env = os.environ.copy()
    env["PATH"] = str(Path.home() / ".elan" / "bin") + ":" + env.get("PATH", "")
    p = subprocess.run(
        ["lake", "env", "lean", str(path)],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def main() -> int:
    text = CONTROL.read_text(encoding="utf-8")
    if "import MaithRepr.Basic" not in text or "open MaithRepr.R" not in text:
        print("CONTROL FILE MISSING LAYER IMPORT OR OPEN")
        return 1
    rc_ok, out_ok = run_lean(CONTROL)
    print("== positive control (with import) ==")
    print("returncode:", rc_ok)
    print(out_ok.strip()[-2000:])
    tmp_dir = ROOT / "MaithRepr" / "Mid3Tmp"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    no_import = tmp_dir / "LayerUsageControlNoImport.lean"
    no_import_text = text.replace("import MaithRepr.Basic\n", "", 1)
    no_import.write_text(no_import_text, encoding="utf-8")
    try:
        rc_bad, out_bad = run_lean(no_import)
    finally:
        try:
            no_import.unlink()
        except FileNotFoundError:
            pass
        try:
            tmp_dir.rmdir()
        except OSError:
            pass
    print("== negative control (import removed) ==")
    print("returncode:", rc_bad)
    print(out_bad.strip()[-1200:])
    ok = rc_ok == 0 and rc_bad != 0
    print("CONTROL RESULT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
