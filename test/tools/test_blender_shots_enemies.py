"""The shots and the enemies by the Blender route: which pictures are made and what they are made of. Blender
itself is not run here."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/art"))
import blender_enemies
import blender_shots


class Shots(unittest.TestCase):
    def test_every_gun_the_game_has_and_both_enemy_shots_and_the_bomb_have_a_shot(self) -> None:
        guns = json.loads((ROOT / "data/ship/guns.json").read_text(encoding="utf-8"))
        kinds = json.loads((ROOT / "data/enemies/patterns.json").read_text(encoding="utf-8"))["kinds"]
        self.assertEqual(set(blender_shots.GUNS), set(guns))
        self.assertEqual(set(blender_shots.SHOTS), set(guns) | {"enemy_" + ("aim" if k == "aim" else k) for k in kinds} | {"bomb"})

    def test_every_frame_has_shapes_that_fit_its_picture(self) -> None:
        for name, (width, height, frames, ticks) in blender_shots.SHOTS.items():
            self.assertEqual(len(blender_shots.names(name)), frames)
            self.assertGreaterEqual(ticks, 1)
            for frame in range(frames):
                shapes = blender_shots.shapes(name, frame)
                self.assertTrue(shapes, name)
                for kind, x, y, hw, hh, color in shapes:
                    self.assertIn(kind, ("ball", "ring"))
                    reach = hw + (hh if kind == "ring" else 0)
                    self.assertLessEqual(abs(x) + reach, width / 2 + 1.0, f"{name} frame {frame}")
                    self.assertRegex(color, r"^#[0-9a-f]{6}$")

    def test_the_laser_is_much_wider_than_the_twin_cannon(self) -> None:
        self.assertGreaterEqual(blender_shots.SHOTS["laser"][0], blender_shots.SHOTS["twin"][0] + 4)

    def test_a_bullet_on_the_page_flies_by_the_games_rule(self) -> None:
        self.assertEqual(blender_shots.flight({"from": [3, 6], "velocity": [0, 6]}, 2), (3, 18))
        x, y = blender_shots.flight({"from": [0, 0], "velocity": [0, 4], "sway": [6, 20, 0.25]}, 0)
        self.assertAlmostEqual(x, 6.0)
        self.assertAlmostEqual(y, 0.0)


class Enemies(unittest.TestCase):
    def test_every_enemy_in_the_game_has_a_level_picture_and_one_banked_each_way(self) -> None:
        enemies = json.loads((ROOT / "data/enemies/enemies.json").read_text(encoding="utf-8"))
        self.assertEqual(set(blender_enemies.ENEMIES), set(enemies))
        names = [n for n, _w, _h, _r in blender_enemies.frames()]
        for enemy in enemies:
            for end in ("", "_bank_l", "_bank_r"):
                self.assertIn(f"{enemy}_top{end}", names)
        self.assertEqual(len(names), len(set(names)))

    def test_banking_left_is_the_mirror_of_banking_right(self) -> None:
        rolls = {n: r for n, _w, _h, r in blender_enemies.frames()}
        self.assertEqual(rolls["heavy_top_bank_l"], -rolls["heavy_top_bank_r"])
        self.assertEqual(rolls["heavy_top"], 0.0)

    def test_a_picture_is_large_enough_for_its_hit_box(self) -> None:
        enemies = json.loads((ROOT / "data/enemies/enemies.json").read_text(encoding="utf-8"))
        for enemy, (_kind, _scheme, size) in blender_enemies.ENEMIES.items():
            self.assertGreaterEqual(size, 2 * max(enemies[enemy]["hit"]), enemy)

    def test_the_variants_are_the_same_machine_in_other_tones(self) -> None:
        self.assertEqual({blender_enemies.ENEMIES[e][0] for e in ("fighter", "fighter_red", "fighter_gold")}, {"fighter"})
        for scheme in ("hull", "red", "gold"):
            for tone in blender_enemies.tones(scheme):
                self.assertIn(tone, blender_enemies.COLORS)

    def test_the_boss_has_each_part_whole_and_wrecked_and_no_hull_of_its_own(self) -> None:
        for name in ("boss_gun", "boss_gun_wreck", "boss_bridge", "boss_bridge_wreck", "item_shield_0", "item_shield_1"):
            self.assertIn(name, blender_enemies.PIECES)
            self.assertTrue(blender_enemies.piece(name).shapes, name)
        self.assertNotIn("boss_hull", blender_enemies.PIECES, "the hull is a bought picture")
        self.assertNotIn("boss_gun", blender_enemies.installed(), "the boss is not approved yet")

    def test_a_wreck_is_the_same_part_burnt(self) -> None:
        whole = {color for _v, _f, color in blender_enemies.piece("boss_gun").shapes}
        wreck = {color for _v, _f, color in blender_enemies.piece("boss_gun_wreck").shapes}
        self.assertIn("glow", whole)
        self.assertTrue({"burnt", "ember"} <= wreck and "glow" not in wreck)

    def test_its_random_draws_are_the_same_every_run(self) -> None:
        a, b = blender_enemies.blender_ship_rng(5), blender_enemies.blender_ship_rng(5)
        self.assertEqual([next(a) for _ in range(5)], [next(b) for _ in range(5)])


class BossTakes(unittest.TestCase):
    def test_every_bought_hull_is_kept_with_its_record_and_has_its_mounts_marked(self) -> None:
        import boss_takes
        records = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(boss_takes.BOUGHT.glob("*.json"))]
        files = [f for r in records for f in r["files"]]
        self.assertEqual(sorted(files), sorted(f"boss_hull_{t}.png" for t in boss_takes.TAKES))
        for name in files:
            self.assertTrue((boss_takes.BOUGHT / name).is_file(), name)
        self.assertEqual(round(sum(r["cost"] for r in records), 2), 0.4, "what the owner agreed to on 2026-12-04")
        for record in records:
            self.assertNotIn("rdpk", json.dumps(record), "no key in a record")

    def test_the_guns_sit_on_the_mounts_inside_the_picture(self) -> None:
        import boss_takes
        from PIL import Image
        for take, (left, right, y) in boss_takes.TAKES.items():
            with Image.open(boss_takes.BOUGHT / f"boss_hull_{take}.png") as picture:
                self.assertTrue(0 < left < right < picture.width and 0 < y < picture.height, take)

    def test_the_moving_picture_arrives_holds_and_comes_apart(self) -> None:
        import boss_takes
        from PIL import Image
        blank = Image.new("RGBA", (9, 9), (200, 0, 0, 255))
        shown, times = boss_takes.frames_of("b_1", Image.new("RGBA", (160, 480), (90, 90, 90, 255)), {n: blank for n in ("boss_gun", "boss_gun_wreck", "boss_bridge", "boss_bridge_wreck")})
        self.assertEqual(len(shown), len(times))
        self.assertEqual(shown[0].size, (256, 224))
        self.assertGreater(times[-1], times[0], "the last frame is held")


if __name__ == "__main__":
    unittest.main()
