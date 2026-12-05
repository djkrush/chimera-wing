"""The boss on each bought hull, for the approval page: every Retro Diffusion take of the hull, taken to the
game's rules, with the Blender guns and bridge on it, arriving, holding and coming apart.

  python tools/art/boss_takes.py [--out <folder>]

Reads the bought pictures in tools/art/bought/boss_hull/ (paid for once on 2026-12-04; never bought again) and
the parts tools/art/blender_enemies.py made in tools/out/art/enemies/. Writes, in tools/out/art/boss/ unless
told: hull_<take>.png (the hull by the rules) and boss_<take>.gif for every take in TAKES. Nothing is installed.
"""
import argparse
import math
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import snes_convert

ROOT = Path(__file__).resolve().parents[2]
BOUGHT = ROOT / "tools/art/bought/boss_hull"
RAMPS = 5
BACK = (16, 16, 40, 255)
# take -> where its two painted gun mounts are in the picture: (x of the left, x of the right, y). Read off each
# picture by eye. The guns go on the mounts; the bridge goes BRIDGE_UP pixels up the hull from them, on the
# centre line. Where the fight's parts go on the chosen hull is set when the owner has picked one.
TAKES = {"a_0": (40, 55, 232), "a_1": (40, 56, 217), "a_2": (41, 56, 207), "a_3": (39, 55, 26),
         "b_0": (58, 97, 382), "b_1": (61, 100, 384), "b_2": (59, 98, 377), "b_3": (57, 100, 381)}
BRIDGE_UP = 46
# How far down the screen the guns sit once the boss has arrived.
HOLD_Y = 56


def frames_of(take: str, hull_picture: Image.Image, parts: dict[str, Image.Image]) -> tuple[list[Image.Image], list[int]]:
    left, right, mount_y = TAKES[take]
    middle = (left + right) / 2.0
    shown, times = [], []
    for step in range(46):
        back = Image.new("RGBA", (256, 224), BACK)
        drop = max(0, 30 - step) * 7                         # arriving: three seconds down the screen
        sway = 0 if step < 30 else round(44 * math.sin((step - 30) * 0.4))
        x0, y0 = round(128 + sway - middle), HOLD_Y - drop - mount_y
        back.alpha_composite(hull_picture, (x0, y0)) if y0 > -hull_picture.height else None

        def put(name: str, x: float, y: float) -> None:
            picture = parts[name]
            at = (round(x0 + x - picture.width / 2), round(y0 + y - picture.height / 2))
            if -picture.width < at[0] < 256 and -picture.height < at[1] < 224:
                back.alpha_composite(picture, at)
        put("boss_bridge_wreck" if step >= 44 else "boss_bridge", middle, mount_y - BRIDGE_UP)
        put("boss_gun_wreck" if step >= 37 else "boss_gun", left, mount_y)
        put("boss_gun_wreck" if step >= 41 else "boss_gun", right, mount_y)
        shown.append(back.convert("RGB"))
        times.append(100 if step < 30 else 400 if step < 44 else 1500)
    return shown, times


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="The boss on each bought hull, moving, for the approval page.")
    ap.add_argument("--out", type=Path, default=ROOT / "tools/out/art/boss")
    ap.add_argument("--parts", type=Path, default=ROOT / "tools/out/art/enemies")
    a = ap.parse_args(argv)
    a.out.mkdir(parents=True, exist_ok=True)
    names = ("boss_gun", "boss_gun_wreck", "boss_bridge", "boss_bridge_wreck")
    missing = [n for n in names if not (a.parts / f"{n}.png").is_file()] + [t for t in TAKES if not (BOUGHT / f"boss_hull_{t}.png").is_file()]
    if missing:
        print("Missing: " + ", ".join(missing) + " (run tools/art/blender_enemies.py; the bought hulls are in tools/art/bought/)")
        return 1
    parts = {n: Image.open(a.parts / f"{n}.png").convert("RGBA") for n in names}
    for take in TAKES:
        raw = snes_convert.load(BOUGHT / f"boss_hull_{take}.png")
        with Image.open(BOUGHT / f"boss_hull_{take}.png") as source:
            size = source.size
        snes_convert.save(snes_convert.convert(raw, size, RAMPS, outlined=False), a.out / f"hull_{take}.png")
        shown, times = frames_of(take, Image.open(a.out / f"hull_{take}.png").convert("RGBA"), parts)
        shown[0].save(a.out / f"boss_{take}.gif", save_all=True, append_images=shown[1:], duration=times, loop=0, disposal=1)
    print(f"{len(TAKES)} hulls and {len(TAKES)} moving pictures in {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
