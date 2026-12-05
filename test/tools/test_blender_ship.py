"""The CHIMERA's frames by the Blender route: which frames are made, and that a form is a pose of shared parts.
Blender itself is not run here."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/art"))
import blender_ship


class BlenderShip(unittest.TestCase):
    def test_every_form_has_a_level_frame_and_four_banking_frames(self) -> None:
        names = [name for name, _pose, _bank in blender_ship.frames()]
        for form in ("fighter", "guardian", "battloid"):
            self.assertIn(f"chimera_{form}_top", names)
            for bank in ("bank_l1", "bank_l2", "bank_r1", "bank_r2"):
                self.assertIn(f"chimera_{form}_top_{bank}", names)
        self.assertEqual(len(names), len(set(names)))

    def test_the_names_are_the_placeholders_names_so_an_approved_frame_drops_in(self) -> None:
        names = {name for name, _pose, _bank in blender_ship.frames() if "morph" not in name}
        placeholders = {p.stem for p in (ROOT / "assets/placeholder/ships").glob("chimera_*_top*.png")}
        if placeholders:      # they move out as they are approved
            self.assertTrue(placeholders <= names, sorted(placeholders - names))

    def test_each_change_of_form_has_its_in_between_frames_in_changing_order(self) -> None:
        names = [name for name, _pose, _bank in blender_ship.frames()]
        for a, b in (("fighter", "guardian"), ("guardian", "battloid"), ("battloid", "fighter")):
            for step in range(1, blender_ship.MORPH_STEPS + 1):
                self.assertIn(f"chimera_morph_{a}_{b}_{step}", names)

    def test_the_forms_are_poses_of_the_same_parts_and_a_mix_lies_between(self) -> None:
        keys = set(blender_ship.POSES["fighter"])
        for pose in blender_ship.POSES.values():
            self.assertEqual(set(pose), keys)
        half = blender_ship.mix(blender_ship.POSES["fighter"], blender_ship.POSES["battloid"], 0.5)
        self.assertEqual(half["sweep"], blender_ship.POSES["battloid"]["sweep"] / 2.0)
        self.assertEqual(blender_ship.mix(blender_ship.POSES["fighter"], blender_ship.POSES["guardian"], 0.0), blender_ship.POSES["fighter"])

    def test_no_part_grows_from_nothing_the_wings_only_turn(self) -> None:
        for pose in blender_ship.POSES.values():
            self.assertNotIn("wing", pose)
            self.assertNotIn("head", pose)
        self.assertLess(blender_ship.POSES["guardian"]["sweep"], blender_ship.POSES["fighter"]["sweep"])
        self.assertGreater(blender_ship.POSES["battloid"]["sweep"], blender_ship.POSES["fighter"]["sweep"])

    def test_the_moving_change_goes_round_all_three_forms(self) -> None:
        import ship_anim
        order = ship_anim.change_order()
        self.assertEqual([n for n, rest in order if rest], [f"chimera_{f}_top" for f in blender_ship.FORMS])
        self.assertEqual(len(order), 3 * (1 + blender_ship.MORPH_STEPS))
        names = {name for name, _pose, _bank in blender_ship.frames()}
        self.assertTrue({n for n, _rest in order} <= names)
        self.assertTrue({f"chimera_{f}_top{end}" for f in blender_ship.FORMS for end, _ms in ship_anim.BANKING} <= names)

    def test_each_form_comes_about_its_own_way_and_ends_facing_the_other_way(self) -> None:
        names = [name for name, _pose, _spin in blender_ship.flips()]
        self.assertEqual(len(names), 3 * blender_ship.FLIP_STEPS)
        self.assertIn("chimera_guardian_flip_3", names)
        spins = {form: blender_ship.flip_spin(form, 0.5) for form in blender_ship.FORMS}
        self.assertEqual(len(set(spins.values())), 3, "three different turns")
        nose = [(0.0, 10.0, 0.0), (3.0, 0.0, 1.0)]
        for form in blender_ship.FORMS:
            self.assertEqual(blender_ship.turned(nose, blender_ship.flip_spin(form, 0.0)), nose)
            done = blender_ship.turned(nose, blender_ship.flip_spin(form, 1.0))
            for (x, y, z), (ex, ey, ez) in zip(done, [(0.0, -10.0, 0.0), (-3.0, 0.0, 1.0)]):
                self.assertAlmostEqual(x, ex), self.assertAlmostEqual(y, ey), self.assertAlmostEqual(z, ez)

    def test_the_moving_flip_goes_round_and_back(self) -> None:
        import ship_anim
        order = ship_anim.flip_order()
        self.assertEqual([(n, up) for n, up, rest in order if rest], [("top", False), ("top", True)])
        self.assertEqual(len(order), 2 + 2 * blender_ship.FLIP_STEPS)

    def test_banking_left_is_the_mirror_of_banking_right(self) -> None:
        self.assertEqual(blender_ship.BANKS["bank_l1"], -blender_ship.BANKS["bank_r1"])
        self.assertEqual(blender_ship.BANKS["bank_l2"], -blender_ship.BANKS["bank_r2"])

    def test_the_command_runs_blender_with_no_window_on_this_file(self) -> None:
        cmd = blender_ship.command("blender", Path("out"), 264)
        self.assertEqual(cmd[:4], ["blender", "--background", "--factory-startup", "--python"])
        self.assertTrue(cmd[4].endswith("blender_ship.py"))
        self.assertEqual(cmd[-2:], ["out", "264"])


if __name__ == "__main__":
    unittest.main()
