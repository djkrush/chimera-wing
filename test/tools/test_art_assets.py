"""Every picture the game can load keeps the rules (15-bit, solid or absent), is in the art registry, and the
font sheet is what its layout says."""
import json
import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/art"))
import snes_convert

PICTURES = sorted(p.relative_to(ROOT).as_posix() for p in (ROOT / "assets").rglob("*.png"))


class ArtAssets(unittest.TestCase):
    def setUp(self) -> None:
        self.registry = json.loads((ROOT / "data/art/registry.json").read_text(encoding="utf-8"))["assets"]

    def test_there_are_pictures(self) -> None:
        self.assertGreaterEqual(len(PICTURES), 47)

    def test_the_font_is_approved(self) -> None:
        self.assertEqual(self.registry["assets/font/font.png"]["status"], "approved")

    def test_every_picture_keeps_the_rules(self) -> None:
        for path in PICTURES:
            self.assertEqual(snes_convert.check(snes_convert.load(ROOT / path)), [], path)

    def test_every_picture_is_registered_and_every_registered_file_exists(self) -> None:
        self.assertEqual([p for p in PICTURES if p not in self.registry], [], "pictures not in the registry")
        self.assertEqual([p for p in self.registry if not (ROOT / p).is_file()], [], "registered files that do not exist")

    def test_placeholders_live_under_placeholder_and_nothing_there_is_approved(self) -> None:
        for path, entry in self.registry.items():
            if path.endswith(".png"):
                self.assertEqual(path.startswith("assets/placeholder/"), entry["status"] == "placeholder", path)

    def test_no_picture_is_empty(self) -> None:
        for path in PICTURES:
            self.assertTrue(snes_convert.load(ROOT / path)[..., 3].any(), path)

    def test_the_font_sheet_is_what_its_layout_says(self) -> None:
        layout = json.loads((ROOT / "data/art/font.json").read_text(encoding="utf-8"))
        sheet = snes_convert.load(ROOT / layout["image"])
        (cw, ch), cols, chars = layout["cell"], layout["columns"], layout["chars"]
        rows = -(-len(chars) // cols)
        self.assertEqual(sheet.shape[:2], (rows * ch, cols * cw))
        for i in range(rows * cols):
            cell = sheet[(i // cols) * ch:(i // cols + 1) * ch, (i % cols) * cw:(i % cols + 1) * cw, 3]
            self.assertEqual(bool(np.any(cell)), i < len(chars), f"cell {i}")
            if i < len(chars):
                self.assertFalse(np.any(cell[:, 7]) or np.any(cell[9]), f"{chars[i]}: a glyph is 7 x 9 in its cell")


if __name__ == "__main__":
    unittest.main()
