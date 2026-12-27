#!/usr/bin/env bash
# Run all GUT tests headless. Usage: ./run_tests.sh [extra gut args, e.g. -gselect=test_sanity]
set -euo pipefail
cd "$(dirname "$0")"
GODOT="${GODOT:-godot}"
"$GODOT" --headless --import >/dev/null 2>&1 || true
exec "$GODOT" --headless -s res://addons/gut/gut_cmdln.gd -gconfig=res://.gutconfig.json "$@"
