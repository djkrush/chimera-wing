"""Explosion animations by the Blender route: which frames are made, and that a take is the same every run.
Blender itself is not run here."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/art"))
import blender_explosion as be


class BlenderExplosion(unittest.TestCase):
    def test_every_take_has_its_frames_at_both_sizes(self) -> None:
        for take in be.TAKES:
            for size in be.SIZES:
                names = be.names(take, size)
                self.assertEqual(len(names), be.FRAMES)
                self.assertEqual(names[0], f"explosion_{take}_{size}_00")

    def test_a_take_is_the_same_every_run_and_takes_differ(self) -> None:
        self.assertEqual(be.lumps(be.TAKES["a"], 4), be.lumps(be.TAKES["a"], 4))
        self.assertNotEqual(be.lumps(be.TAKES["a"], 4), be.lumps(be.TAKES["c"], 4))

    def test_it_starts_as_one_small_lump_and_ends_almost_gone(self) -> None:
        for take in be.TAKES.values():
            first, last = be.lumps(take, 0), be.lumps(take, be.FRAMES - 1)
            self.assertTrue(all(abs(x) + abs(y) == 0.0 for x, y, _r, _a in first), "everything starts at the middle")
            self.assertTrue(all(radius < 0.15 for _x, _y, radius, _a in last), last)

    def test_every_lump_stays_inside_the_picture(self) -> None:
        for take in be.TAKES.values():
            for frame in range(be.FRAMES):
                for x, y, radius, _age in be.lumps(take, frame):
                    self.assertLess(max(abs(x), abs(y)) + radius, 1.0)

    def test_heat_cools_from_white_to_dark_red(self) -> None:
        self.assertEqual(be.heat(0.0), (248 / 255, 248 / 255, 248 / 255))
        hot, cold = be.heat(0.3), be.heat(1.0)
        self.assertGreater(hot[1], cold[1])
        self.assertGreater(cold[0], cold[2])

    def test_the_command_runs_blender_with_no_window_on_this_file(self) -> None:
        cmd = be.command("blender", Path("out"))
        self.assertEqual(cmd[:4], ["blender", "--background", "--factory-startup", "--python"])
        self.assertTrue(cmd[4].endswith("blender_explosion.py"))


if __name__ == "__main__":
    unittest.main()
