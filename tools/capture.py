"""Frame capture: saves frames of a stage with nobody at the controls, so a session can look at a stage and a
sign-off page can show it, without the owner's hands or his screen.

  python tools/capture.py <stage id> --ticks 300,900            the policy bot flies; a frame after each tick
  python tools/capture.py --replay test/replays/x.rec --ticks 500   a stored recording is flown: the same frames every run
      [--guns <fighter's>,<guardian's>,<battloid's>] [--boss off]   (with the bot)

The game runs from source in its own small window, saves tools/out/shots/<stage>_tick<n>.png for each tick and
quits after the last. A stage that ends sooner gives its last frame. Prints each file written.
"""
import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import godot_path

SHOTS = ROOT / "tools/out/shots"


def ticks_of(text: str) -> list[int]:
    """'900,300' as [300, 900]; raises on anything that is not a whole number of 0 or more."""
    out = sorted({int(part) for part in text.split(",") if part.strip()})
    if not out or out[0] < 0:
        raise ValueError("ticks are whole numbers of 0 or more, separated by commas")
    return out


def stage_of(replay: Path) -> str:
    """The stage a recording was flown on, from its header."""
    for line in replay.read_text(encoding="utf-8").splitlines()[:6]:
        if line.startswith("stage "):
            return line.split()[1]
    raise ValueError(f"{replay}: not a recording (no stage line)")


def command(godot: str, stage: str, ticks: list[int], replay: Path | None = None, guns: str = "", boss: str = "on", backdrop: str = "") -> list[str]:
    out = [godot, "--path", str(ROOT), "--", "--capture", ",".join(str(t) for t in ticks)]
    if backdrop:
        out += ["--backdrop", backdrop]
    if replay is not None:
        return out + ["--replay", str(replay.resolve())]
    out += ["--stage", stage, "--bot"]
    if guns:
        out += ["--guns", guns]
    if boss == "off":
        out += ["--boss", "off"]
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Save frames of a stage.")
    ap.add_argument("stage", nargs="?", default="")
    ap.add_argument("--ticks", required=True)
    ap.add_argument("--replay", type=Path)
    ap.add_argument("--guns", default="")
    ap.add_argument("--boss", default="on", choices=("on", "off"))
    ap.add_argument("--backdrop", default="", help="a side-view backdrop to draw in place of the stage's (data/art/backdrops/<id>.json)")
    a = ap.parse_args(argv)
    try:
        ticks = ticks_of(a.ticks)
        stage = stage_of(a.replay) if a.replay else a.stage
    except (ValueError, OSError) as e:
        print(f"Cannot capture: {e}")
        return 1
    if not stage or not (ROOT / "data/stages" / f"{stage}.json").is_file():
        print(f"Cannot capture: no stage {stage or '(none named)'}")
        return 1
    before = {p: p.stat().st_mtime_ns for p in SHOTS.glob(f"{stage}_tick*.png")} if SHOTS.is_dir() else {}
    done = subprocess.run(command(godot_path.find(), stage, ticks, a.replay, a.guns, a.boss, a.backdrop), capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=600)
    made = sorted(p for p in SHOTS.glob(f"{stage}_tick*.png") if before.get(p) != p.stat().st_mtime_ns)
    for p in made:
        print(p)
    if not made:
        print("No frame was saved. Godot said:\n" + (done.stdout + done.stderr)[-2000:])
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
