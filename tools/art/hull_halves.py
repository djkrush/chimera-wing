"""A boss hull in two halves and back. Retro Diffusion's RD Pro draws at most 256 pixels a side, and a hull is 480
long, so a hull goes to it as a bow half and a stern half that share a band of rows, and comes back joined.

  python tools/art/hull_halves.py split <hull.png> <folder> <name>     writes <name>_stern.png and <name>_bow.png
  python tools/art/hull_halves.py join <stern.png> <bow.png> <out.png> [--length 480] [--clean] [--taper] [--clear L,T,R,B ...]

The bow points down the picture, so the stern half is the top HALF rows and the bow half the bottom HALF rows.
Joining cuts each half in the middle of the band they share; no pixel is mixed, so no new colors appear.
Nothing is drawn over the join: the owner tried a band of plating there and took it off again (2026-12-05).
--clean removes specks that are not joined to the hull. --clear empties a box of the picture (a painted engine
wake that the picture's edge cuts off).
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


def cleared(hull: Image.Image, boxes: list[tuple[int, int, int, int]]) -> Image.Image:
    """The hull with every pixel in each box (left, top, right, bottom; all inside) made clear: for a painted engine
    wake the picture's edge cuts off, which a flame drawn by the game replaces."""
    out = hull.convert("RGBA").copy()
    for left, top, right, bottom in boxes:
        for y in range(max(0, top), min(out.height - 1, bottom) + 1):
            for x in range(max(0, left), min(out.width - 1, right) + 1):
                out.putpixel((x, y), (0, 0, 0, 0))
    return out


def tapered(hull: Image.Image, join: int, first: int = 100) -> Image.Image:
    """The hull with everything below row `join` cut back to the two straight lines its sides follow from row
    `first` to the join, carried on until they meet (the owner, 2026-12-05: "Cut the bottom part to where it
    completes the angle of the top half"). The cut edge is given the hull's darkest color as its outline."""
    out = hull.convert("RGBA").copy()
    alpha = out.getchannel("A")

    def side(row: int) -> tuple[int, int]:
        solid = [x for x in range(out.width) if alpha.getpixel((x, row)) > 0]
        if not solid:
            raise ValueError(f"no hull on row {row}")
        return solid[0], solid[-1]
    (left0, right0), (left1, right1) = side(first), side(join - 1)
    rows = float(join - 1 - first)
    lean_left, lean_right = (left1 - left0) / rows, (right1 - right0) / rows
    dark = min((p for p in out.get_flattened_data() if p[3] == 255), key=lambda c: 3 * c[0] + 6 * c[1] + c[2])
    for y in range(join, out.height):
        left = round(left1 + lean_left * (y - join + 1))
        right = round(right1 + lean_right * (y - join + 1))
        for x in range(out.width):
            if x < left or x > right or left > right:
                out.putpixel((x, y), (0, 0, 0, 0))
            elif x in (left, right) and out.getpixel((x, y))[3] > 0:
                out.putpixel((x, y), dark)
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
    j.add_argument("--taper", action="store_true", help="cut the bow half back to the lines the stern half's sides follow")
    j.add_argument("--clear", action="append", default=[], help="a box to empty: left,top,right,bottom")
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
            if a.taper:
                whole = tapered(whole, (stern.height + a.length - bow.height) // 2)
            whole = cleared(whole, [tuple(int(v) for v in box.split(",")) for box in a.clear])
            if a.clean:
                whole = clean(whole)
            whole.save(a.out)
            print(a.out)
    except (OSError, ValueError) as e:
        print(f"Cannot: {e}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
