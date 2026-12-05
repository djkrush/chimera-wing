"""A boss hull in two halves and back. Retro Diffusion's RD Pro draws at most 256 pixels a side, and a hull is 480
long, so a hull goes to it as a bow half and a stern half that share a band of rows, and comes back joined.

  python tools/art/hull_halves.py split <hull.png> <folder> <name>     writes <name>_stern.png and <name>_bow.png
  python tools/art/hull_halves.py join <stern.png> <bow.png> <out.png> [--length 480] [--band] [--clean]

The bow points down the picture, so the stern half is the top HALF rows and the bow half the bottom HALF rows.
Joining cuts each half in the middle of the band they share; no pixel is mixed, so no new colors appear.
--band draws a collar of armour plating over the join, in the hull's own colors and a little wider than the hull
there, so a step between two halves that do not quite match reads as a built ring (the owner, 2026-12-05).
--clean removes specks that are not joined to the hull.
"""
import argparse
import sys
from pathlib import Path

from PIL import Image

HALF = 256
LENGTH = 480


def split(hull: Image.Image, half: int = HALF) -> tuple[Image.Image, Image.Image]:
    """(stern half, bow half): the top and the bottom `half` rows."""
    if hull.height < half or hull.height > 2 * half:
        raise ValueError(f"a hull {hull.height} long cannot be two halves of {half}")
    return hull.crop((0, 0, hull.width, half)), hull.crop((0, hull.height - half, hull.width, hull.height))


def join(stern: Image.Image, bow: Image.Image, length: int = LENGTH) -> Image.Image:
    """The two halves as one hull `length` long, cut in the middle of the rows they share."""
    if stern.width != bow.width:
        raise ValueError("the halves are not the same width")
    if stern.height + bow.height < length or stern.height > length or bow.height > length:
        raise ValueError(f"halves {stern.height} and {bow.height} long cannot make a hull of {length}")
    cut = (stern.height + length - bow.height) // 2      # the middle of the shared band, in the hull's rows
    out = Image.new("RGBA", (stern.width, length), (0, 0, 0, 0))
    out.paste(stern.convert("RGBA").crop((0, 0, stern.width, cut)), (0, 0))
    from_row = cut - (length - bow.height)
    out.paste(bow.convert("RGBA").crop((0, from_row, bow.width, bow.height)), (0, cut))
    return out


def shades(hull: Image.Image) -> list[tuple[int, int, int, int]]:
    """Four of the hull's own colors, darkest to lightest: the darkest it has, then three by how often they come."""
    counts: dict[tuple[int, int, int, int], int] = {}
    for pixel in hull.get_flattened_data():
        if pixel[3] == 255:
            counts[pixel] = counts.get(pixel, 0) + 1
    if not counts:
        raise ValueError("the hull has no solid pixel")

    def light(c: tuple[int, int, int, int]) -> int:
        return 3 * c[0] + 6 * c[1] + c[2]
    by_light = sorted(counts, key=light)
    common = sorted(sorted(counts, key=lambda c: -counts[c])[:8], key=light)
    return [by_light[0], common[len(common) // 4], common[len(common) // 2], common[-1]]


def band(hull: Image.Image, row: int, tall: int = 14, margin: int = 3, panel: int = 12) -> Image.Image:
    """The hull with a collar of plating `tall` rows high centred on `row`, `margin` wider than the hull each side."""
    out = hull.convert("RGBA").copy()
    top = row - tall // 2
    alpha = out.getchannel("A")
    solid = [x for y in range(top, top + tall) for x in range(out.width) if alpha.getpixel((x, y)) > 0]
    if not solid:
        raise ValueError("no hull at the join")
    left, right = max(0, min(solid) - margin), min(out.width - 1, max(solid) + margin)
    dark, shade, mid, lit = shades(out)
    for y in range(top, top + tall):
        for x in range(left, right + 1):
            at = y - top
            edge = x in (left, right) or at in (0, tall - 1)
            seam = (x - left) % panel == 0
            bolt = at in (3, tall - 4) and (x - left) % panel in (2, panel - 2)
            color = dark if edge or seam else lit if at == 1 else shade if at >= tall - 3 or bolt else mid
            out.putpixel((x, y), color)
    return out


def clean(hull: Image.Image, least: int = 60) -> Image.Image:
    """The hull without specks: any group of touching solid pixels smaller than `least` is cleared."""
    out = hull.convert("RGBA").copy()
    alpha = out.getchannel("A")
    seen: set[tuple[int, int]] = set()
    for y0 in range(out.height):
        for x0 in range(out.width):
            if (x0, y0) in seen or alpha.getpixel((x0, y0)) == 0:
                continue
            group, todo = [], [(x0, y0)]
            seen.add((x0, y0))
            while todo:
                x, y = todo.pop()
                group.append((x, y))
                for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if 0 <= nx < out.width and 0 <= ny < out.height and (nx, ny) not in seen and alpha.getpixel((nx, ny)) > 0:
                        seen.add((nx, ny))
                        todo.append((nx, ny))
            if len(group) < least:
                for at in group:
                    out.putpixel(at, (0, 0, 0, 0))
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="A boss hull in two halves and back.")
    sub = ap.add_subparsers(dest="what", required=True)
    s = sub.add_parser("split")
    s.add_argument("hull", type=Path), s.add_argument("folder", type=Path), s.add_argument("name")
    j = sub.add_parser("join")
    j.add_argument("stern", type=Path), j.add_argument("bow", type=Path), j.add_argument("out", type=Path)
    j.add_argument("--length", type=int, default=LENGTH)
    j.add_argument("--band", action="store_true", help="a collar of plating over the join")
    j.add_argument("--clean", action="store_true", help="remove specks not joined to the hull")
    a = ap.parse_args(argv)
    try:
        if a.what == "split":
            stern, bow = split(Image.open(a.hull).convert("RGBA"))
            a.folder.mkdir(parents=True, exist_ok=True)
            stern.save(a.folder / f"{a.name}_stern.png")
            bow.save(a.folder / f"{a.name}_bow.png")
            print(a.folder / f"{a.name}_stern.png", a.folder / f"{a.name}_bow.png")
        else:
            a.out.parent.mkdir(parents=True, exist_ok=True)
            stern, bow = Image.open(a.stern), Image.open(a.bow)
            whole = join(stern, bow, a.length)
            if a.clean:
                whole = clean(whole)
            if a.band:
                whole = band(whole, (stern.height + a.length - bow.height) // 2)
            whole.save(a.out)
            print(a.out)
    except (OSError, ValueError) as e:
        print(f"Cannot: {e}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
