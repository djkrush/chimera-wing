"""A moving picture of a stretch of a flight, for an approval page: the game itself, captured.

  python tools/review/flight_gif.py <stage id> --from 9000 --to 10300 --step 8 --name boss_fight [--replay <file.rec>]

Flies the stage with tools/capture.py (the policy bot, or a stored recording), keeps a frame every `step` ticks
and joins them into tools/out/shots/<name>.gif at the game's speed. Never a picture of the owner's desktop.
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import capture

SHOTS = ROOT / "tools/out/shots"


def ticks_between(first: int, last: int, step: int) -> list[int]:
    if step < 1 or last < first or first < 0:
        raise ValueError("needs a first tick of 0 or more, a last tick not before it and a step of 1 or more")
    return list(range(first, last + 1, step))


def frame_time(step: int) -> int:
    """How long each frame shows, in milliseconds, so the picture runs at the game's 60 ticks a second (a GIF
    counts in hundredths of a second, so the time is a whole number of those, at least 2)."""
    return max(20, round(step * 100 / 60) * 10)


def join(frames: list[Path], step: int, out: Path) -> None:
    from PIL import Image
    shown = [Image.open(f).convert("RGB") for f in frames]
    shown[0].save(out, save_all=True, append_images=shown[1:], duration=frame_time(step), loop=0, disposal=1)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="A moving picture of a stretch of a flight.")
    ap.add_argument("stage")
    ap.add_argument("--from", dest="first", type=int, required=True)
    ap.add_argument("--to", dest="last", type=int, required=True)
    ap.add_argument("--step", type=int, default=6)
    ap.add_argument("--name", required=True)
    ap.add_argument("--replay", type=Path)
    ap.add_argument("--backdrop", default="")
    a = ap.parse_args(argv)
    try:
        ticks = ticks_between(a.first, a.last, a.step)
    except ValueError as e:
        print(e)
        return 1
    code = capture.main([a.stage, "--ticks", ",".join(str(t) for t in ticks)] + (["--replay", str(a.replay)] if a.replay else []) + (["--backdrop", a.backdrop] if a.backdrop else []))
    if code != 0:
        return code
    frames = [SHOTS / f"{a.stage}_tick{t}.png" for t in ticks]
    missing = [f.name for f in frames if not f.is_file()]
    if missing:
        print("Missing frames: " + ", ".join(missing[:5]))
        return 1
    join(frames, a.step, SHOTS / f"{a.name}.gif")
    print(f"{len(frames)} frames in {SHOTS / (a.name + '.gif')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
