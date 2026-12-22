#!/usr/bin/env bash
# Check the whole package: build, kernel audit, bench size, diagnostics.
# Usage: tests/check.sh   (exit code 0 means everything passed)

set -u
cd "$(dirname "$0")/.." || exit 1
export PATH="$HOME/.elan/bin:$PATH"

fail=0
step() { printf '\n== %s ==\n' "$1"; }
ok()   { printf 'PASS  %s\n' "$1"; }
bad()  { printf 'FAIL  %s\n' "$1"; fail=1; }

step "lake build"
if lake build >/tmp/maith_build.log 2>&1; then
  tail -1 /tmp/maith_build.log
  ok "build"
else
  tail -30 /tmp/maith_build.log
  bad "build"
fi

step "kernel audit (tests/Audit.lean)"
if lake env lean tests/Audit.lean >/tmp/maith_audit.log 2>&1; then
  n=$(grep -c "depends on axioms\|does not depend" /tmp/maith_audit.log)
  if [ "$n" -eq 40 ]; then ok "40 theorems audited"; else bad "audited $n theorems, expected 40"; fi
  if grep -q "sorryAx" /tmp/maith_audit.log; then
    bad "sorryAx found in the audit"
    grep "sorryAx" /tmp/maith_audit.log | head -5
  else
    ok "no sorryAx"
  fi
  grep -o "\[[^]]*\]" /tmp/maith_audit.log | tr -d '[]' | tr ',' '\n' \
    | sed 's/^ *//' | sort -u | grep -v '^$' | sed 's/^/      axiom: /'
else
  tail -20 /tmp/maith_audit.log
  bad "audit did not compile"
fi

step "bench size (tools/measure.py)"
if python3 tools/measure.py >/tmp/maith_measure.log 2>&1; then
  pairs=$(grep -c '^[abc][0-9][0-9] ' /tmp/maith_measure.log)
  if [ "$pairs" -eq 20 ]; then ok "20 plain/layer pairs"; else bad "$pairs pairs, expected 20"; fi
  tail -5 /tmp/maith_measure.log
else
  bad "measure.py failed"
fi

step "construct checks (tests/Constructs.lean)"
if lake env lean tests/Constructs.lean >/tmp/maith_constructs.log 2>&1; then
  ok "every construct example closed"
else
  tail -20 /tmp/maith_constructs.log
  bad "construct checks did not compile"
fi

step "layer usage control (tests/LayerUsageControl.lean)"
if python3 tools/mid3_layer_control.py >/tmp/maith_layer_control.log 2>&1; then
  ok "all five constructs compile with import; no-import copy fails"
else
  tail -30 /tmp/maith_layer_control.log
  bad "layer usage control failed"
fi

step "rule fixtures (tests/test_rules.py)"
if python3 tests/test_rules.py -v >/tmp/maith_rules_tests.log 2>&1; then
  if grep -q "Ran 2 tests" /tmp/maith_rules_tests.log && grep -q "^OK$" /tmp/maith_rules_tests.log; then
    ok "2 rule tests passed (sorry audit caught; no-import control failed)"
  else
    tail -30 /tmp/maith_rules_tests.log
    bad "expected 2 rule tests to pass"
  fi
else
  tail -40 /tmp/maith_rules_tests.log
  bad "rule fixtures tests failed"
fi

step "diagnostics (tests/Diagnostics.lean must fail with four messages)"
if lake env lean tests/Diagnostics.lean >/tmp/maith_diag.log 2>&1; then
  bad "Diagnostics.lean compiled; it should fail"
else
  for msg in "steps: step 2 of 2 failed" "calc_block: step 2" "close_from: could not close" "finish: no closer"; do
    if grep -qF "$msg" /tmp/maith_diag.log; then ok "message: $msg"; else bad "missing message: $msg"; fi
  done
fi

printf '\n'
if [ "$fail" -eq 0 ]; then echo "ALL CHECKS PASSED"; else echo "SOME CHECKS FAILED"; fi
exit "$fail"
