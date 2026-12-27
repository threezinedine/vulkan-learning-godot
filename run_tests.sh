#!/usr/bin/env bash
# Runs the GUT test suite headless. Fails if any test fails, if any script
# fails to load (GUT on its own skips broken scripts and still reports success),
# or if GUT never got to run the tests at all (e.g. its fonts are missing).
set -uo pipefail
cd "$(dirname "$0")"
GODOT="${GODOT:-godot}"
"$GODOT" --headless --import >/dev/null 2>&1 || true
log="$(mktemp)"
"$GODOT" --headless -s res://addons/gut/gut_cmdln.gd -gconfig=res://.gutconfig.json "$@" 2>&1 | tee "$log"
status=${PIPESTATUS[0]}
if grep -qE "SCRIPT ERROR|Failed to load script" "$log"; then
  echo "run_tests.sh: some scripts failed to load (see SCRIPT ERROR above)" >&2
  status=1
fi
if ! grep -qE "^Passing Tests" <(sed 's/\x1b\[[0-9;]*m//g' "$log"); then
  echo "run_tests.sh: no test summary from GUT, so the tests did not run" >&2
  status=1
fi
rm -f "$log"
exit "$status"
