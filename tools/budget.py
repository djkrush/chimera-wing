"""The budget test, run for a sign-off: in the exported game, with 100 player bullets, 200 enemy bullets and 40
targets live, the simulation's tick must take under 2 milliseconds (the median over five runs of 600 ticks).

  python tools/budget.py            runs play/build/ChimeraWing.exe --headless -- --budget and reports
  python tools/budget.py --source   the same from source (a debug run: slower; for trying the tool, never a pass)

The game writes play/build/budget/budget.json; this prints one line, `BUDGET: PASS|FAIL ...`, and exits 0 only
on a pass from the exported build. A run that was skipped is not a pass. If it fails, the design's answer is a
first-pass sort by position in the collision code, and not before.
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import godot_path

EXE = ROOT / "play/build/ChimeraWing.exe"
RESULT = {"build": ROOT / "play/build/budget/budget.json", "source": ROOT / "tools/out/budget/budget.json"}


def line(result: dict, exported: bool) -> str:
    """The one line a sign-off quotes."""
    ok = bool(result.get("pass")) and exported
    build = (result.get("build") or {}).get("commit", "?")
    where = f"build {build}" if exported else "from source: not a pass"
    full = "" if result.get("full") else "; THE POOLS WERE NOT FULL"
    return (f"BUDGET: {'PASS' if ok else 'FAIL'} median {result.get('median_ms', 0):.3f} ms of {result.get('limit_ms', 2.0):.1f} "
            f"(runs {', '.join(f'{m:.3f}' for m in result.get('medians_ms', []))}; worst tick {result.get('worst_ms', 0):.3f} ms; {where}{full})")


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    source = "--source" in argv
    if not source and not EXE.is_file():
        print(f"BUDGET: FAIL no build at {EXE}. Make one with: python tools/export_build.py")
        return 1
    target = RESULT["source" if source else "build"]
    target.unlink(missing_ok=True)
    command = ([godot_path.find(), "--headless", "--path", str(ROOT), "--", "--budget"] if source
               else [str(EXE), "--headless", "--", "--budget"])
    done = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
    if not target.is_file():
        print("BUDGET: FAIL the game wrote no result. It said:\n" + (done.stdout + done.stderr)[-2000:])
        return 1
    result = json.loads(target.read_text(encoding="utf-8"))
    print(line(result, not source))
    return 0 if result.get("pass") and not source else 1


if __name__ == "__main__":
    sys.exit(main())
