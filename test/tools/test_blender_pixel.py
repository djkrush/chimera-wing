"""Side view's sprites built in Blender from the owner's picked pictures: what is made and how a picture is cut
into parts. Blender itself is not run here."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/art"))
import blender_pixel
import blender_rig


class Pixel(unittest.TestCase):
    def test_every_thing_is_a_picture_in_the_vault(self) -> None:
        for name, thing in blender_pixel.THINGS.items():
            self.assertTrue((ROOT / thing["file"]).is_file(), name)
            self.assertTrue(thing["file"].startswith("tools/art/bought/"), name)

    def test_the_ship_has_every_frame_the_game_draws_from_the_side(self) -> None:
        table = json.loads((ROOT / "data/art/asset_map.json").read_text(encoding="utf-8"))
        drawn = {Path(p).stem for p in json.dumps(table).replace('"', " ").split() if "/ships/chimera_" in p and "_side" in p}
        made = {frame[0] for frame in blender_rig.frames()}
        self.assertEqual(made, drawn)

    def test_a_part_is_one_piece_and_scraps_stay_with_the_body(self) -> None:
        thing = {"parts": {"leg": {"boxes": [[0, 0, 9, 1]], "pivot": [0, 0], "layer": 1}}}
        solid = [(0, 0), (1, 0), (2, 0), (7, 1), (5, 5)]
        which = blender_pixel.parts_of(thing, solid)
        self.assertEqual([which[at] for at in solid], ["leg", "leg", "leg", "body", "body"])

    def test_a_model_is_thicker_toward_its_middle(self) -> None:
        solid = [[True] * 7 for _ in range(7)]
        deep = blender_pixel.depths(solid)
        self.assertEqual(deep[0][3], 1.0)
        self.assertEqual(deep[3][3], blender_pixel.DEPTH)

    def test_a_roll_narrows_the_picture_and_then_shows_its_other_side(self) -> None:
        self.assertEqual(blender_pixel.rolled(0.0, False), (1.0, 1.0, 1.0))
        self.assertEqual(blender_pixel.rolled(90.0, False)[1], blender_pixel.ROLL_THIN)
        self.assertAlmostEqual(blender_pixel.rolled(180.0, False)[1], -1.0)
        self.assertAlmostEqual(blender_pixel.rolled(180.0, True)[0], -1.0)


class Rig(unittest.TestCase):
    def test_every_part_has_shapes_a_place_in_every_pose_and_hangs_from_a_part_that_exists(self) -> None:
        made = blender_rig.shapes()
        self.assertEqual(set(made), set(blender_rig.PARENT))
        for name, above in blender_rig.PARENT.items():
            self.assertTrue(made[name], name)
            self.assertIn(above or name, blender_rig.PARENT)
            for (verts, faces), color in made[name]:
                self.assertIn(color, blender_rig.COLORS)
                self.assertTrue(all(0 <= i < len(verts) for face in faces for i in face), name)
        for form in blender_rig.FORMS:
            self.assertEqual(set(blender_rig.placing(blender_rig.POSES[form])), set(blender_rig.PARENT), form)

    def test_a_frame_between_two_forms_is_part_of_the_way_for_every_number(self) -> None:
        a, b = blender_rig.POSES["fighter"], blender_rig.POSES["battloid"]
        half = blender_rig.mix(a, b, 0.5)
        self.assertEqual(half["nose"], (a["nose"] + b["nose"]) / 2.0)
        self.assertEqual(half["thigh"][1], (a["thigh"][1] + b["thigh"][1]) / 2.0)
        whole = blender_rig.mix(a, b, 1.0)
        self.assertAlmostEqual(whole["shoulder"][1], b["shoulder"][1])
        self.assertEqual(whole["chest"], b["chest"])

    def test_the_fighter_keeps_its_legs_straight_back_and_the_battloid_stands_upright(self) -> None:
        self.assertEqual(blender_rig.POSES["fighter"]["thigh"], [0.0, 0.0])
        self.assertEqual(blender_rig.POSES["battloid"]["chest"][2], 90.0)

    def test_every_color_a_frame_may_hold_is_known(self) -> None:
        self.assertEqual(len(blender_rig.palette()), 3 * len(blender_rig.COLORS) + 1)


if __name__ == "__main__":
    unittest.main()
