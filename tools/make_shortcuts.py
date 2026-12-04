"""The stage shortcuts: for every stage whose data has a `shortcut` name, writes `<shortcut>.cmd` at the root of
the repository. Double-clicking one starts the last build's stage list on that stage.

  python tools/make_shortcuts.py            write them (and remove one whose stage no longer names it)
  python tools/make_shortcuts.py --check    exit 1 if a shortcut is missing, stale or left over (a test runs this)

A shortcut is a file this tool wrote: its second line is `rem stage shortcut`. Give the owner its full path.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MARK = "rem stage shortcut"


def wanted(root: Path = ROOT) -> dict[str, str]:
    """File name -> file text, for every stage that names a shortcut."""
    out = {}
    for path in sorted((root / "data/stages").glob("*.json")):
        name = json.loads(path.read_text(encoding="utf-8")).get("shortcut", "")
        if name:
            out[f"{name}.cmd"] = text(path.stem)
    return out


def text(stage: str) -> str:
    lines = ["@echo off", MARK + ": starts the last build on the stage " + stage + " (made by tools\\make_shortcuts.py).",
             "setlocal", 'cd /d "%~dp0"', 'if not exist "play\\build\\ChimeraWing.exe" (',
             "  echo No build yet. Make one with: python tools\\export_build.py", "  pause", "  exit /b 1", ")",
             f'start "" "play\\build\\ChimeraWing.exe" -- --stage {stage}', ""]
    return "\r\n".join(lines)


def existing(root: Path = ROOT) -> dict[str, str]:
    """The shortcuts at the root now: file name -> text."""
    out = {}
    for path in root.glob("*.cmd"):
        body = path.read_bytes().decode("utf-8", errors="replace")
        if MARK in body.split("\r\n")[1:2] or any(line.startswith(MARK) for line in body.splitlines()[1:2]):
            out[path.name] = body
    return out


def differences(root: Path = ROOT) -> list[str]:
    want, have = wanted(root), existing(root)
    return ([f"missing: {n}" for n in want if n not in have] + [f"stale: {n}" for n in want if n in have and have[n] != want[n]]
            + [f"left over: {n}" for n in have if n not in want])


def main(argv: list[str] | None = None, root: Path = ROOT) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if "--check" in argv:
        found = differences(root)
        print("\n".join(found) if found else "the stage shortcuts match the stages")
        return 1 if found else 0
    want = wanted(root)
    for name in existing(root):
        if name not in want:
            (root / name).unlink()
            print(f"removed {name}")
    for name, body in want.items():
        (root / name).write_bytes(body.encode("utf-8"))
        print(root / name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
