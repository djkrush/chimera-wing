"""A hull split in two halves joins back to itself (tools/art/hull_halves.py)."""
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/art"))
import hull_halves


def _hull() -> Image.Image:
    hull = Image.new("RGBA", (16, 480), (0, 0, 0, 0))
    for y in range(480):
        hull.putpixel((y % 16, y), (y % 256, y // 2, 7, 255))
    return hull


class Halves(unittest.TestCase):
    def test_split_then_join_gives_the_hull_back(self) -> None:
        hull = _hull()
        stern, bow = hull_halves.split(hull)
        self.assertEqual([stern.size, bow.size], [(16, 256), (16, 256)])
        self.assertEqual(stern.getpixel((0, 0)), hull.getpixel((0, 0)))
        self.assertEqual(bow.getpixel((15, 255)), hull.getpixel((15, 479)))
        self.assertEqual(list(hull_halves.join(stern, bow).getdata()), list(hull.getdata()))

    def test_the_join_is_a_clean_cut_in_the_middle_of_the_shared_rows(self) -> None:
        stern = Image.new("RGBA", (4, 256), (255, 0, 0, 255))
        bow = Image.new("RGBA", (4, 256), (0, 0, 255, 255))
        whole = hull_halves.join(stern, bow)
        self.assertEqual(whole.size, (4, 480))
        self.assertEqual([whole.getpixel((0, 239)), whole.getpixel((0, 240))], [(255, 0, 0, 255), (0, 0, 255, 255)])
        self.assertEqual(len(set(whole.getdata())), 2, "no mixed colors")

    def test_a_box_is_emptied_and_nothing_else(self) -> None:
        hull = Image.new("RGBA", (10, 10), (5, 5, 5, 255))
        out = hull_halves.cleared(hull, [(2, 0, 4, 3)])
        self.assertEqual([out.getpixel((2, 0))[3], out.getpixel((4, 3))[3], out.getpixel((5, 3))[3], out.getpixel((2, 4))[3]], [0, 0, 255, 255])

    def test_a_taper_carries_the_stern_halfs_sides_on_to_a_point(self) -> None:
        hull = Image.new("RGBA", (60, 80), (0, 0, 0, 0))
        for y in range(80):
            inset = y // 2 if y < 40 else 5          # the stern half narrows one pixel every two rows; the bow half is wide
            for x in range(inset, 60 - inset):
                hull.putpixel((x, y), (80, 90, 100, 255) if (x + y) % 5 else (10, 10, 20, 255))
        out = hull_halves.tapered(hull, 40, first=10)
        self.assertEqual(list(out.crop((0, 0, 60, 40)).getdata()), list(hull.crop((0, 0, 60, 40)).getdata()), "the stern half is untouched")
        row = [x for x in range(60) if out.getpixel((x, 50))[3] > 0]
        self.assertEqual([row[0], row[-1]], [24, 35], "eleven rows on at the stern half's lean: five more in from each side")
        self.assertEqual(out.getpixel((24, 50)), (10, 10, 20, 255), "the cut edge is outlined in the hull's darkest")
        self.assertEqual(max(a for _r, _g, _b, a in out.crop((0, 62, 60, 80)).getdata()), 0, "past the point there is nothing")

    def test_clean_removes_specks_and_keeps_the_hull(self) -> None:
        hull = Image.new("RGBA", (30, 30), (0, 0, 0, 0))
        for y in range(5, 25):
            for x in range(5, 20):
                hull.putpixel((x, y), (9, 9, 9, 255))
        hull.putpixel((27, 3), (9, 9, 9, 255))
        cleaned = hull_halves.clean(hull)
        self.assertEqual([cleaned.getpixel((27, 3))[3], cleaned.getpixel((10, 10))[3]], [0, 255])

    def test_what_cannot_be_done_is_said(self) -> None:
        with self.assertRaises(ValueError):
            hull_halves.split(Image.new("RGBA", (4, 600)))
        with self.assertRaises(ValueError):
            hull_halves.join(Image.new("RGBA", (4, 100)), Image.new("RGBA", (4, 100)))
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(hull_halves.main(["split", str(Path(tmp) / "none.png"), tmp, "x"]), 1)
            _hull().save(Path(tmp) / "h.png")
            self.assertEqual(hull_halves.main(["split", str(Path(tmp) / "h.png"), tmp, "x"]), 0)
            self.assertEqual(hull_halves.main(["join", str(Path(tmp) / "x_stern.png"), str(Path(tmp) / "x_bow.png"), str(Path(tmp) / "o.png")]), 0)


if __name__ == "__main__":
    unittest.main()
