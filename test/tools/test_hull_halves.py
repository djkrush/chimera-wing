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
