"""Builds an approval page of art takes: each take alone and pasted into a screenshot, and a font card.

  python tools/review/build_art_takes.py <description.json> [--name <name>]

The description (paths are from the repository root):
  { "title": "...", "intro": "...",
    "screenshot": "tools/out/art/legacy/screenshot.png",      its .json beside it gives the ship's position
    "takes": [ { "id": "T1", "heading": "...", "text": "...", "image": "path.png", "choices": [...] },
               { "id": "T3", "heading": "...", "text": "...", "image": null, "choices": [...] } ],
    "font":  { "id": "F", "heading": "...", "text": "...", "layout": "data/art/font.json",
               "sample": ["LINE ONE", "LINE TWO"], "choices": [...] },
    "cards": [ ...cards for build_page.py, placed after the takes and before the font... ] }

A take with an image is shown alone and inside the screenshot, cut to the new game's 256 x 224 around the
place where the ship was. A take whose image is null, or not made yet, is a card of text and choices: the way
a paid take is offered before the owner agrees to its cost. The pictures and the description handed to
build_page.py are written beside the page, tools/out/pages/<name>/. The session then publishes index.html as a
private artifact (docs/process.md "Approval pages"). The plan is docs/designs/phase-c.md (section 5).
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_page

SCREEN = (256, 224)
SHIP_FROM_TOP = 168          # where the ship sits in the cut, three quarters of the way down
PANEL = (8, 25, 74, 255)     # the browser game's window blue, 15-bit


class TakesError(ValueError):
    """A description the builder cannot turn into a page; the message says what to fix."""


def load(path: Path) -> np.ndarray:
    if not path.is_file():
        raise TakesError(f"{path}: no such file")
    with Image.open(path) as im:
        return np.array(im.convert("RGBA"), dtype=np.uint8)


def save(pixels: np.ndarray, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(pixels, "RGBA").save(path)


def window(ship: tuple[int, int], size: tuple[int, int]) -> tuple[int, int]:
    """The top left corner of the 256 x 224 cut of a screenshot of `size` that holds the ship."""
    if size[0] < SCREEN[0] or size[1] < SCREEN[1]:
        raise TakesError(f"the screenshot is {size[0]} x {size[1]}, smaller than {SCREEN[0]} x {SCREEN[1]}")
    left = min(max(ship[0] - SCREEN[0] // 2, 0), size[0] - SCREEN[0])
    top = min(max(ship[1] - SHIP_FROM_TOP, 0), size[1] - SCREEN[1])
    return left, top


def paste(target: np.ndarray, sprite: np.ndarray, x: int, y: int) -> None:
    """Draws the solid pixels of `sprite` onto `target` with its top left corner at x, y; what falls outside is cut."""
    h, w = sprite.shape[:2]
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, target.shape[1]), min(y + h, target.shape[0])
    if x0 >= x1 or y0 >= y1:
        return
    part = sprite[y0 - y:y1 - y, x0 - x:x1 - x]
    solid = part[..., 3] >= 128
    target[y0:y1, x0:x1][solid] = part[solid]


def in_game(shot: np.ndarray, sprite: np.ndarray, ship: tuple[int, int]) -> np.ndarray:
    """The screenshot cut to the game's screen with the sprite centered where the ship was (the browser
    game's own rule: the corner is the position less half the size, halves rounded down)."""
    left, top = window(ship, (shot.shape[1], shot.shape[0]))
    out = shot[top:top + SCREEN[1], left:left + SCREEN[0]].copy()
    paste(out, sprite, ship[0] - left - sprite.shape[1] // 2, ship[1] - top - sprite.shape[0] // 2)
    out[..., 3] = 255
    return out


def set_text(lines: list[str], sheet: np.ndarray, layout: dict, margin: int = 4) -> np.ndarray:
    """Lines of text set from a font sheet onto the panel color. A character the font lacks is an error."""
    (cw, ch), cols, advance, chars = layout["cell"], layout["columns"], layout["advance"], layout["chars"]
    width = max((len(line) for line in lines), default=0) * advance + margin * 2
    out = np.zeros((len(lines) * (ch + 2) + margin * 2, width, 4), dtype=np.uint8)
    out[:, :] = PANEL
    for row, line in enumerate(lines):
        for col, char in enumerate(line):
            if char == " ":
                continue
            if char not in chars:
                raise TakesError(f"the font has no character {char!r} (it has {chars})")
            i = chars.index(char)
            glyph = sheet[(i // cols) * ch:(i // cols + 1) * ch, (i % cols) * cw:(i % cols + 1) * cw]
            paste(out, glyph, margin + col * advance, margin + row * (ch + 2))
    return out


def on_panel(sheet: np.ndarray, margin: int = 4) -> np.ndarray:
    out = np.zeros((sheet.shape[0] + margin * 2, sheet.shape[1] + margin * 2, 4), dtype=np.uint8)
    out[:, :] = PANEL
    paste(out, sheet, margin, margin)
    return out


def description(desc: dict, out: Path, root: Path = ROOT) -> dict:
    """Writes the page's pictures under `out` and returns the description for build_page.py (paths from `out`)."""
    cards = []
    takes = desc.get("takes", [])
    shot = ship = None
    if any(t.get("image") for t in takes):
        shot_path = root / desc["screenshot"]
        shot = load(shot_path)
        ship = tuple(json.loads(shot_path.with_suffix(".json").read_text(encoding="utf-8"))["ship"])
    for take in takes:
        card = {k: take[k] for k in ("id", "heading", "text", "choices") if k in take}
        if take.get("image") and (root / take["image"]).is_file():
            sprite = load(root / take["image"])
            save(sprite, out / f"img/{take['id']}_sprite.png")
            save(in_game(shot, sprite, ship), out / f"img/{take['id']}_in_game.png")
            card["images"] = [{"path": f"img/{take['id']}_sprite.png", "caption": f"The sprite, {sprite.shape[1]} x {sprite.shape[0]}"},
                              {"path": f"img/{take['id']}_in_game.png", "caption": "In a browser-game screenshot cut to 256 x 224"}]
        cards.append(card)
    cards += desc.get("cards", [])
    font = desc.get("font")
    if font:
        layout = json.loads((root / font["layout"]).read_text(encoding="utf-8"))
        sheet = load(root / layout["image"])
        save(on_panel(sheet), out / "img/font_sheet.png")
        save(set_text(font.get("sample", []), sheet, layout), out / "img/font_sample.png")
        card = {k: font[k] for k in ("id", "heading", "text", "choices") if k in font}
        card["images"] = [{"path": "img/font_sheet.png", "caption": f"Every character: {len(layout['chars'])}"},
                          {"path": "img/font_sample.png", "caption": "Sample lines"}]
        cards.append(card)
    return {"title": desc.get("title", ""), "intro": desc.get("intro", ""), "cards": cards}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Build an approval page of art takes.")
    ap.add_argument("description", type=Path)
    ap.add_argument("--name")
    ap.add_argument("--out", type=Path, default=build_page.PAGES)
    a = ap.parse_args(argv)
    out = a.out / (a.name or a.description.stem)
    try:
        page_desc = description(json.loads(a.description.read_text(encoding="utf-8")), out)
        page = build_page.build(page_desc, out)
    except (TakesError, build_page.PageError) as e:
        print(f"Cannot build the page: {e}")
        return 1
    out.mkdir(parents=True, exist_ok=True)
    (out / "description.json").write_bytes((json.dumps(page_desc, indent=1) + "\n").encode("utf-8"))
    (out / "index.html").write_bytes(page.encode("utf-8"))
    print(f"{out / 'index.html'} ({len(page) // 1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
