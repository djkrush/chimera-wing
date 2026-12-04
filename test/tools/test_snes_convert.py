"""The converter takes a picture to the game's rules (15-bit, 5-step ramps, solid or absent) and its check
names what breaks them. The rule is docs/designs/phase-c.md section 3."""
import contextlib
import io
import re
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/art"))
import snes_convert as sc


def picture(h: int, w: int, rgba: tuple[int, int, int, int] = (0, 0, 0, 0)) -> np.ndarray:
    out = np.zeros((h, w, 4), dtype=np.uint8)
    out[:, :] = rgba
    return out


def two_gradients(seed: int = 7) -> np.ndarray:
    """A red half and a blue half, each a smooth gradient with a little noise: far more than ten colors."""
    rng = np.random.default_rng(seed)
    out = picture(32, 32, (0, 0, 0, 255))
    shade = np.linspace(40, 250, 32)[None, :].repeat(16, axis=0) + rng.integers(-6, 7, (16, 32))
    shade = np.clip(shade, 0, 255)
    out[:16, :, 0], out[:16, :, 1], out[:16, :, 2] = shade, shade * 0.2, shade * 0.15
    out[16:, :, 0], out[16:, :, 1], out[16:, :, 2] = shade * 0.15, shade * 0.3, shade
    return out


class Harden(unittest.TestCase):
    def test_alpha_is_cut_at_half(self) -> None:
        p = picture(1, 4, (200, 100, 50, 0))
        p[0, :, 3] = (0, 127, 128, 255)
        out = sc.harden(p)
        self.assertEqual(out[0, :, 3].tolist(), [0, 0, 255, 255])
        self.assertEqual(out[0, 1].tolist(), [0, 0, 0, 0], "a removed pixel holds no color")

    def test_channels_are_rounded_to_32_levels(self) -> None:
        self.assertEqual(sc.to15(np.array([0, 4, 5, 127, 128, 251, 255])).tolist(), [0, 0, 8, 123, 132, 255, 255])
        self.assertEqual(len(np.unique(sc.to15(np.arange(256)))), 32)

    def test_the_browser_games_colors_pass_unchanged(self) -> None:
        """SNES.rgb in legacy/js/snes.js writes each channel as round(round(v / 255 * 31) * 255 / 31)."""
        made = np.array([round(n * 255 / 31 + 1e-9) for n in range(32)])
        self.assertEqual(sc.to15(made).tolist(), made.tolist())
        source = (ROOT / "legacy/js/snes.js").read_text(encoding="utf-8")
        self.assertIn("Math.round(Math.max(0, Math.min(255, v)) / 255 * 31) * 255 / 31", source)


class Reduce(unittest.TestCase):
    def test_blocks_are_averaged_by_alpha(self) -> None:
        p = picture(2, 4)
        p[:, :2] = (100, 0, 0, 255)
        p[0, 2] = (0, 200, 0, 255)                  # one solid pixel of four: its color, a quarter of the alpha
        out = sc.reduce(p, 2, 1)
        self.assertEqual(out[0, 0].tolist(), [100, 0, 0, 255])
        self.assertEqual(out[0, 1].tolist(), [0, 200, 0, 64])

    def test_only_whole_multiples(self) -> None:
        with self.assertRaises(sc.ConvertError):
            sc.reduce(picture(10, 10), 3, 3)
        with self.assertRaises(sc.ConvertError):
            sc.reduce(picture(8, 16), 4, 4)


class Ramps(unittest.TestCase):
    def test_two_main_colors_get_two_ramps_of_five(self) -> None:
        out, ramps = sc.ramp_map(sc.harden(two_gradients()), ramps=4)
        self.assertEqual(len(ramps), 2)
        self.assertEqual([len(r) for r in ramps], [5, 5])
        self.assertEqual(len(sc.colors_of(out)), 10)
        for ramp in ramps:
            bright = (ramp * (0.299, 0.587, 0.114)).sum(axis=1)
            self.assertTrue(np.all(np.diff(bright) > 0), "a ramp runs dark to light")
        self.assertTrue(np.all(out[:16, :, 0] > out[:16, :, 2]), "the red half stays red")
        self.assertTrue(np.all(out[16:, :, 2] > out[16:, :, 0]), "the blue half stays blue")

    def test_a_dark_strong_color_keeps_its_own_ramp(self) -> None:
        """A navy patch on a gray picture (brightness under 48) is a main color of its own, not a dark gray."""
        rng = np.random.default_rng(5)
        p = picture(24, 24, (0, 0, 0, 255))
        gray = rng.integers(60, 250, (24, 24))
        p[..., 0], p[..., 1], p[..., 2] = gray, gray, gray
        p[8:16, 8:16, 0] = rng.integers(8, 24, (8, 8))
        p[8:16, 8:16, 1] = rng.integers(24, 40, (8, 8))
        p[8:16, 8:16, 2] = rng.integers(90, 120, (8, 8))
        out, ramps = sc.ramp_map(sc.harden(p), ramps=4)
        self.assertEqual(len(ramps), 2)
        patch = out[8:16, 8:16].astype(int)
        self.assertTrue(np.all(patch[..., 2] - patch[..., 0] > 48), "the patch is still blue")

    def test_never_more_than_five_colors_a_ramp(self) -> None:
        rng = np.random.default_rng(3)
        noise = rng.integers(0, 256, (24, 24, 4)).astype(np.uint8)
        for n in (1, 2, 4, 6):
            out = sc.convert(noise, ramps=n)
            self.assertLessEqual(len(sc.colors_of(out)), 5 * n, n)
            self.assertEqual(sc.check(out), [])

    def test_a_picture_already_within_the_rules_is_left_alone(self) -> None:
        p = picture(4, 4, (255, 255, 255, 255))
        p[0, 0], p[1, 1], p[2, 2] = (8, 16, 247, 255), (132, 0, 0, 255), (0, 0, 0, 0)
        self.assertTrue(np.array_equal(sc.convert(p), p))

    def test_converting_twice_changes_nothing(self) -> None:
        once = sc.convert(two_gradients(), ramps=3)
        self.assertTrue(np.array_equal(sc.convert(once, ramps=3), once))

    def test_the_same_picture_gives_the_same_result(self) -> None:
        self.assertTrue(np.array_equal(sc.convert(two_gradients(), ramps=2), sc.convert(two_gradients(), ramps=2)))

    def test_ramp_count_limits(self) -> None:
        for n in (0, 7):
            with self.assertRaises(sc.ConvertError):
                sc.ramp_map(picture(2, 2, (8, 8, 8, 255)), ramps=n)

    def test_an_empty_picture_stays_empty(self) -> None:
        out, ramps = sc.ramp_map(picture(3, 3))
        self.assertEqual(ramps, [])
        self.assertEqual(int(out.sum()), 0)


class Outline(unittest.TestCase):
    def test_the_outline_rule(self) -> None:
        p = picture(1, 1, (255, 255, 255, 255))
        out = sc.convert(p, outlined=True)
        self.assertEqual(out.shape, (3, 3, 4))
        edge = sc.to15(np.array([255 * 0.22, 255 * 0.20, min(255.0, 255 * 0.30 + 12)])).tolist() + [255]
        for y, x in ((0, 1), (1, 0), (1, 2), (2, 1)):
            self.assertEqual(out[y, x].tolist(), edge)
        for y, x in ((0, 0), (0, 2), (2, 0), (2, 2)):
            self.assertEqual(out[y, x].tolist(), [0, 0, 0, 0], "corners are not outlined")
        self.assertEqual(sc.check(out), [])

    def test_one_outline_color_a_ramp(self) -> None:
        plain, ramps = sc.ramp_map(sc.harden(two_gradients()))
        lined = sc.outline(plain, ramps)
        self.assertEqual(len(sc.colors_of(lined)) - len(sc.colors_of(plain)), len(ramps))


class Check(unittest.TestCase):
    def test_the_three_faults_are_named(self) -> None:
        p = picture(1, 3, (8, 8, 8, 255))
        self.assertEqual(sc.check(p), [])
        p[0, 0, 3] = 100
        p[0, 1, 0] = 9
        p[0, 2] = (8, 0, 0, 0)
        faults = sc.check(p)
        self.assertEqual(len(faults), 3)
        self.assertIn("partly transparent", faults[0])
        self.assertIn("not 15-bit", faults[1])
        self.assertIn("removed pixels", faults[2])


class CommandLine(unittest.TestCase):
    def run_tool(self, *args: str) -> tuple[int, str]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = sc.main(list(args))
        return code, out.getvalue()

    def test_convert_then_check(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            src, dst = Path(tmp) / "in.png", Path(tmp) / "out.png"
            sc.save(np.kron(two_gradients(), np.ones((2, 2, 1), dtype=np.uint8)), src)
            self.assertEqual(self.run_tool(str(src), "--check")[0], 1)
            code, text = self.run_tool(str(src), str(dst), "--to", "32x32", "--ramps", "2", "--outline")
            self.assertEqual(code, 0, text)
            self.assertTrue(re.search(r"34 x 34, 12 colors", text), text)
            self.assertEqual(self.run_tool(str(dst), "--check"), (0, f"{dst}: OK\n"))

    def test_a_bad_request_is_explained(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "in.png"
            sc.save(picture(10, 10, (8, 8, 8, 255)), src)
            code, text = self.run_tool(str(src), str(Path(tmp) / "out.png"), "--to", "3x3")
            self.assertEqual(code, 1)
            self.assertIn("Cannot convert", text)
            self.assertEqual(self.run_tool(str(src))[0], 1)


if __name__ == "__main__":
    unittest.main()
