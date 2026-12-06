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
    def test_every_form_poses_every_part_and_a_part_hangs_from_a_part_that_exists(self) -> None:
        for form in blender_rig.FORMS:
            self.assertEqual(set(blender_rig.POSES[form]), set(blender_rig.PARTS), form)
        for name, part in blender_rig.PARTS.items():
            self.assertTrue((ROOT / part["file"]).is_file(), name)
            self.assertIn(part.get("parent", name), blender_rig.PARTS)

    def test_a_frame_between_two_forms_is_part_of_the_way_for_every_part(self) -> None:
        half = blender_rig.mix(blender_rig.POSES["fighter"], blender_rig.POSES["guardian"], 0.5)
        self.assertEqual(half["thigh_near"][2], (-90 + 40) / 2.0)
        self.assertEqual(blender_rig.mix(blender_rig.POSES["fighter"], blender_rig.POSES["guardian"], 1.0)["arm"], [50, 41, 0, 2, 1])

    def test_a_part_is_the_largest_joined_group_its_boxes_catch_and_takes_no_pixel_twice(self) -> None:
        solid = {(0, 0), (1, 0), (2, 0), (7, 0)}
        first = blender_rig.cut(solid, set(), [[0, 0, 9, 0]])
        self.assertEqual(first, {(0, 0), (1, 0), (2, 0)})
        self.assertEqual(blender_rig.cut(solid, first, [[0, 0, 9, 0]]), {(7, 0)})


if __name__ == "__main__":
    unittest.main()
