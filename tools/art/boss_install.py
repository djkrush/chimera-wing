"""Puts the boss's hull where the game loads it: a bought picture, taken to the game's rules.

  python tools/art/boss_install.py [--take pro_slab3] [--to assets/boss]

Reads the bought pictures in tools/art/bought/boss_hull/ (paid for on 2026-12-04; never bought again) and writes
hull.png. The owner approved the slab (pro_slab3) as METHYL PICKET's hull on 2026-12-05, so it installs to assets/boss/.
The guns and bridge are installed by tools/art/blender_enemies.py --install.

The takes' names: the page of 2026-12-04 showed a_0 to a_3 as A1 to A4 and b_0 to b_3 as B1 to B4, so the
owner's "B2" is b_1. core_0 to core_3 are the RD Core takes (drawn with b_2 as their reference, by mistake for
b_1: docs/decisions.md); core_b2_0 to core_b2_3 are the RD Core takes drawn from the real B2 (2026-12-05).
The slab's own picture is made by: hull_halves.py join <stern> <bow> boss_hull_pro_slab3.png --clean --clear 31,0,45,27
--clear 50,0,70,9 --clear 89,0,110,9 --clear 114,0,128,27 --clear 18,333,33,346 --clear 127,333,142,346 (the cut-off
painted wake, and the painted barrels of the two side guns: both at the owner's word).
All of those read as water battleships to the owner and are kept for one. space_wedge_* and space_slab_* are the
RD Lite space-hull prototypes of 2026-12-05.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import snes_convert

ROOT = Path(__file__).resolve().parents[2]
BOUGHT = ROOT / "tools/art/bought/boss_hull"
RAMPS = 5
# Every bought take of the hull.
TAKES = ("a_0", "a_1", "a_2", "a_3", "b_0", "b_1", "b_2", "b_3", "core_0", "core_1", "core_2", "core_3",
         "core_b2_0", "core_b2_1", "core_b2_2", "core_b2_3",
         "space_wedge_0", "space_wedge_1", "space_wedge_2", "space_wedge_3",
         "space_slab_0", "space_slab_1", "space_slab_2", "space_slab_3")
# RD Pro draws at most 256 pixels a side, so its hulls were bought as halves and joined by tools/art/hull_halves.py:
# pro_wedge2 is the owner's Wedge 2 (space_wedge_1) redrawn, pro_slab3 his Slab 3 (space_slab_2).
# pro_block is the RD Pro wedge's blocky stern with a bow bought to match it, pro_dagger the RD Pro wedge's bow
# with a stern bought to match it (the owner, 2026-12-05: "another front for the back and another back for the
# front"); pro_wedge2 is the first pair as they came.
JOINED = ("pro_wedge2", "pro_slab3", "pro_block", "pro_dagger")
HALVES = ("pro_wedge2_bow_0", "pro_wedge2_stern_0", "pro_slab3_bow_0", "pro_slab3_stern_0", "pro_block_bow_0", "pro_dagger_stern_0")


def install(take: str, to: Path) -> Path:
    """Writes hull.png and returns its path. Raises FileNotFoundError naming a missing take."""
    source = BOUGHT / f"boss_hull_{take}.png"
    if not source.is_file():
        raise FileNotFoundError(str(source))
    to.mkdir(parents=True, exist_ok=True)
    from PIL import Image
    with Image.open(source) as picture:
        size = picture.size
    snes_convert.save(snes_convert.convert(snes_convert.load(source), size, RAMPS, outlined=False), to / "hull.png")
    return to / "hull.png"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Install the boss's hull.")
    ap.add_argument("--take", choices=TAKES + JOINED, default="pro_slab3")
    ap.add_argument("--to", type=Path, default=ROOT / "assets/boss")
    a = ap.parse_args(argv)
    try:
        print(install(a.take, a.to.resolve()))
    except FileNotFoundError as e:
        print(f"Missing: {e}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
