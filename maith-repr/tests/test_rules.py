#!/usr/bin/env python3
"""Fast offline tests for the MaithRepr rule fixtures."""
from __future__ import annotations

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEAN_PATH = str(Path.home() / ".elan" / "bin") + ":" + os.environ.get("PATH", "")


def run_lean_text(text: str) -> tuple[int, str]:
    with tempfile.TemporaryDirectory(prefix="maith_rules_") as tmp:
        path = Path(tmp) / "Check.lean"
        path.write_text(text, encoding="utf-8")
        env = os.environ.copy()
        env["PATH"] = LEAN_PATH
        proc = subprocess.run(
            ["lake", "env", "lean", str(path)],
            cwd=ROOT,
            env=env,
            capture_output=True,
            text=True,
            timeout=60,
        )
        return proc.returncode, (proc.stdout or "") + (proc.stderr or "")


class RuleFixturesTest(unittest.TestCase):
    def test_axiom_audit_catches_sorry(self):
        code = (
            "import MaithRepr\n\n"
            "theorem audit_sorry_probe : True := by\n"
            "  sorry\n\n"
            "#print axioms audit_sorry_probe\n"
        )
        rc, out = run_lean_text(code)
        self.assertIn("sorryAx", out, msg=f"axiom audit did not report sorryAx (rc={rc}):\n{out}")

    def test_positive_control_fails_without_import(self):
        src = (ROOT / "tests" / "LayerUsageControl.lean").read_text(encoding="utf-8")
        self.assertIn("import MaithRepr.Basic", src)
        self.assertIn("open MaithRepr.R", src)
        rc_ok, out_ok = run_lean_text(src)
        self.assertEqual(rc_ok, 0, msg=f"positive control did not compile:\n{out_ok}")
        no_import = src.replace("import MaithRepr.Basic\n", "", 1)
        self.assertNotEqual(no_import, src)
        rc_bad, out_bad = run_lean_text(no_import)
        self.assertNotEqual(rc_bad, 0, msg=f"no-import control compiled unexpectedly:\n{out_bad}")


if __name__ == "__main__":
    unittest.main()
