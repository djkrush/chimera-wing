"""The CHIMERA's frames as moving pictures for the approval page: the three forms banking, and the change of form
round all three, at the game's speed and slowed. Reads the frames tools/art/blender_ship.py made.

  python tools/art/ship_anim.py [--frames <folder>]

Writes into the same folder: chimera_forms.png (the three forms, level), chimera_flying.gif, chimera_change.gif,
chimera_change_slow.gif. Each is at the game's size, on the dark of space, because a GIF cannot hold the frames'
clear pixels cleanly.
"""
import argparse
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import blender_ship

BACK = (16, 16, 40, 255)
TICK_MS = 1000.0 / 60.0
# Ticks a frame of the change is held in the game (docs/designs/phase-f.md section 9).
CHANGE_TICKS = 3
# The game comes about in 72 ticks over six frames.
FLIP_TICKS = 12
# One sweep of the stick: (frame's ending, milliseconds).
BANKING = [("", 500), ("_bank_r1", 80), ("_bank_r2", 450), ("_bank_r1", 80), ("", 250), ("_bank_l1", 80), ("_bank_l2", 450),
           ("_bank_l1", 80)]


def change_order() -> list[tuple[str, bool]]:
    """The frames of a change round all three forms: (name, True when it is a form at rest)."""
    out = []
    forms = blender_ship.FORMS
    for i, form in enumerate(forms):
        out.append((f"chimera_{form}_top", True))
        after = forms[(i + 1) % len(forms)]
        out += [(f"chimera_morph_{form}_{after}_{step}", False) for step in range(1, blender_ship.MORPH_STEPS + 1)]
    return out


def flip_order() -> list[tuple[str, bool, bool]]:
    """The frames of coming about and back, for one form: (frame name after the form, drawn the other way up, a rest)."""
    steps = [f"flip_{k}" for k in range(1, blender_ship.FLIP_STEPS + 1)]
    return ([("top", False, True)] + [(n, False, False) for n in steps] + [("top", True, True)]
            + [(n, False, False) for n in reversed(steps)])


def on_back(pictures: list[Image.Image]) -> Image.Image:
    """Pictures side by side on the dark of space."""
    out = Image.new("RGBA", (sum(p.width for p in pictures), max(p.height for p in pictures)), BACK)
    x = 0
    for p in pictures:
        out.alpha_composite(p, (x, 0))
        x += p.width
    return out.convert("RGB")


def save_gif(path: Path, frames: list[Image.Image], times: list[int]) -> None:
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=times, loop=0, disposal=1, optimize=False)


def main(argv: list[str] | None = None) -> int:
    root = Path(__file__).resolve().parents[2]
    ap = argparse.ArgumentParser(description="Moving pictures of the CHIMERA's frames for the approval page.")
    ap.add_argument("--frames", type=Path, default=root / "tools/out/art/ship")
    a = ap.parse_args(argv)

    def frame(name: str) -> Image.Image:
        return Image.open(a.frames / f"{name}.png").convert("RGBA")

    on_back([frame(f"chimera_{form}_top") for form in blender_ship.FORMS]).save(a.frames / "chimera_forms.png")
    save_gif(a.frames / "chimera_flying.gif",
             [on_back([frame(f"chimera_{form}_top{end}") for form in blender_ship.FORMS]) for end, _ms in BANKING],
             [ms for _end, ms in BANKING])
    order = change_order()
    pictures = [on_back([frame(name)]) for name, _rest in order]
    save_gif(a.frames / "chimera_change.gif", pictures, [900 if rest else round(CHANGE_TICKS * TICK_MS) for _n, rest in order])
    save_gif(a.frames / "chimera_change_slow.gif", pictures, [900 if rest else 260 for _n, rest in order])
    # Coming about: the three forms side by side, up the screen, round, down the screen, and round again.
    order = flip_order()
    rows = [on_back([frame(f"chimera_{form}_{name}").transpose(Image.FLIP_TOP_BOTTOM) if upside else frame(f"chimera_{form}_{name}")
                     for form in blender_ship.FORMS]) for name, upside, _rest in order]
    save_gif(a.frames / "chimera_flip.gif", rows, [800 if rest else round(FLIP_TICKS * TICK_MS) for _n, _u, rest in order])
    save_gif(a.frames / "chimera_flip_slow.gif", rows, [800 if rest else 300 for _n, _u, rest in order])
    print(f"6 pictures in {a.frames}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
