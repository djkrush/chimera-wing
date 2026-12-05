"""Puts the boss's pictures where the game loads them: the bought hull the owner picked, taken to the game's rules,
and the Blender guns and bridge, whole and wrecked.

  python tools/art/boss_install.py [--take b_2] [--to assets/placeholder/boss]

Reads the bought pictures in tools/art/bought/boss_hull/ (paid for on 2026-12-04; never bought again) and the
parts tools/art/blender_enemies.py made in tools/out/art/enemies/. Writes hull.png and the four part pictures.
The folder is a placeholder's until the owner approves the boss on a page; then it is installed to assets/boss/.
"""
import argparse
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import snes_convert

ROOT = Path(__file__).resolve().parents[2]
BOUGHT = ROOT / "tools/art/bought/boss_hull"
RAMPS = 5
# Every bought take of the hull, by the name the owner saw on the page (A1 to A4, B1 to B4 are a_0 to b_3).
TAKES = ("a_0", "a_1", "a_2", "a_3", "b_0", "b_1", "b_2", "b_3")
PARTS = ("boss_gun", "boss_gun_wreck", "boss_bridge", "boss_bridge_wreck")


def install(take: str, parts: Path, to: Path) -> list[str]:
    """Writes the pictures and returns their names. Raises FileNotFoundError naming what is missing."""
    source = BOUGHT / f"boss_hull_{take}.png"
    missing = [str(p) for p in [source] + [parts / f"{n}.png" for n in PARTS] if not p.is_file()]
    if missing:
        raise FileNotFoundError(", ".join(missing))
    to.mkdir(parents=True, exist_ok=True)
    from PIL import Image
    with Image.open(source) as picture:
        size = picture.size
    snes_convert.save(snes_convert.convert(snes_convert.load(source), size, RAMPS, outlined=False), to / "hull.png")
    for name in PARTS:
        shutil.copyfile(parts / f"{name}.png", to / f"{name}.png")
    return ["hull.png"] + [f"{n}.png" for n in PARTS]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Install the boss's hull and parts.")
    ap.add_argument("--take", choices=TAKES, default="b_2")
    ap.add_argument("--parts", type=Path, default=ROOT / "tools/out/art/enemies")
    ap.add_argument("--to", type=Path, default=ROOT / "assets/placeholder/boss")
    a = ap.parse_args(argv)
    try:
        made = install(a.take, a.parts.resolve(), a.to.resolve())
    except FileNotFoundError as e:
        print(f"Missing: {e} (run tools/art/blender_enemies.py; the bought hulls are in tools/art/bought/)")
        return 1
    print(f"{len(made)} pictures in {a.to}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
