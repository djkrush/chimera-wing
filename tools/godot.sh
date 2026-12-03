#!/usr/bin/env bash
# Runs the Godot 4.7 console program with any arguments, from the project root.
# Finds it via $GODOT, then godot_console or godot on PATH, then the winget install folder.
set -euo pipefail
cd "$(dirname "$0")/.."

if [[ -n "${GODOT:-}" ]]; then
  bin="$GODOT"
elif command -v godot_console >/dev/null 2>&1; then
  bin="godot_console"
elif command -v godot >/dev/null 2>&1; then
  bin="godot"
else
  bin=$(ls "${LOCALAPPDATA:-$HOME/AppData/Local}"/Microsoft/WinGet/Packages/GodotEngine.GodotEngine_*/Godot_v4.7*_console.exe 2>/dev/null | sort | tail -n 1 || true)
fi
if [[ -z "$bin" ]]; then
  echo "Godot 4.7 not found. Install it (winget install GodotEngine.GodotEngine) or set GODOT=/path/to/godot." >&2
  exit 1
fi
exec "$bin" "$@"
