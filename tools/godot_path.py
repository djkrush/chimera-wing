"""Where the Godot 4.7 console program is, for the Python tools: $GODOT, then godot_console or godot on PATH,
then the winget install folder (the same order as tools/godot.sh)."""
import glob
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def find() -> str:
    if os.environ.get("GODOT"):
        return os.environ["GODOT"]
    for name in ("godot_console", "godot"):
        if shutil.which(name):
            return shutil.which(name)
    local = os.environ.get("LOCALAPPDATA", str(Path.home() / "AppData/Local"))
    found = sorted(glob.glob(f"{local}/Microsoft/WinGet/Packages/GodotEngine.GodotEngine_*/Godot_v4.7*_console.exe"))
    if not found:
        sys.exit("Godot 4.7 not found. Install it (winget install GodotEngine.GodotEngine) or set GODOT=/path/to/godot.")
    return found[-1]


def version() -> str:
    """Godot's version as its export-template folder is named: '4.7.2.stable'."""
    out = subprocess.run([find(), "--version"], capture_output=True, text=True).stdout.strip()
    return ".".join(out.split(".")[:4]) if out.count(".") >= 3 else out


if __name__ == "__main__":
    print(find())
    print(version())
