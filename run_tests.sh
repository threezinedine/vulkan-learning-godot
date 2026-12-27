#!/usr/bin/env bash
# Runs the GUT test suite headless. Fails if any test fails OR if any script
# fails to load (GUT on its own skips broken scripts and still reports success).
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
rm -f "$log"
exit "$status"
