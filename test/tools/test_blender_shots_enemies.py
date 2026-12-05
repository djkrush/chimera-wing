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
import blender_side


class Shots(unittest.TestCase):
    def test_every_gun_the_game_has_and_both_enemy_shots_and_the_bomb_have_a_shot(self) -> None:
        guns = json.loads((ROOT / "data/ship/guns.json").read_text(encoding="utf-8"))
        kinds = json.loads((ROOT / "data/enemies/patterns.json").read_text(encoding="utf-8"))["kinds"]
        self.assertEqual(set(blender_shots.GUNS), set(guns))
        side = {name[:-5] for name in blender_side.SHOTS}     # side view's own enemy shots are made by blender_side.py
        self.assertEqual(set(blender_shots.SHOTS) | {"enemy_" + k for k in side}, set(guns) | {"enemy_" + k for k in kinds} | {"bomb"})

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

    def test_the_engines_flicker_and_are_placed_on_hulls_that_were_bought(self) -> None:
        import boss_install
        self.assertEqual(set(blender_shots.ENGINES) & set(blender_shots.SHOTS), set())
        for name, (_w, _h, frames, _ticks) in blender_shots.ENGINES.items():
            self.assertGreaterEqual(len({str(blender_shots.shapes(name, f)) for f in range(frames)}), 3, name + ": it moves")
            self.assertEqual(len(blender_shots.names(name)), frames)
        for hull, places in blender_shots.ENGINE_AT.items():
            self.assertIn(hull, boss_install.JOINED)
            self.assertTrue(set(places) <= set(blender_shots.ENGINES))
        self.assertEqual(blender_shots.engine_files("intake")[0], "assets/effects/engine_intake_0.png")
        table = json.loads((ROOT / "data/art/asset_map.json").read_text(encoding="utf-8"))["boss"]["methyl_picket"]["engines"]
        self.assertEqual([g["frames"] for g in table], [blender_shots.engine_files(k) for k in blender_shots.ENGINE_AT["pro_slab3"]])
        self.assertEqual([[tuple(at) for at in g["at"]] for g in table], list(blender_shots.ENGINE_AT["pro_slab3"].values()), "the slab's nozzles")
        self.assertEqual({g["ticks"] for g in table}, {3})
        self.assertEqual([blender_shots.ENGINES["exhaust_mid"][0], blender_shots.ENGINES["exhaust_big"][0]], [12, 21],
                         "exactly as wide as the top row of the slab's nozzles")
        flame = blender_shots.shapes("exhaust", 0)[0]
        self.assertGreaterEqual(flame[2] - flame[4], -9.5, "the flame stands on the foot of its picture")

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
        self.assertEqual(set(blender_enemies.ENEMIES) | set(blender_side.GROUND), set(enemies), "a plane, or a side-view machine")
        names = [n for n, _w, _h, _r in blender_enemies.frames()]
        for enemy in blender_enemies.ENEMIES:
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
        self.assertEqual(blender_enemies.installed()["boss_gun"], "assets/boss/boss_gun.png", "approved 2026-12-04")

    def test_a_wreck_is_the_same_part_burnt(self) -> None:
        whole = {color for _v, _f, color in blender_enemies.piece("boss_gun").shapes}
        wreck = {color for _v, _f, color in blender_enemies.piece("boss_gun_wreck").shapes}
        self.assertIn("glow", whole)
        self.assertTrue({"burnt", "ember"} <= wreck and "glow" not in wreck)

    def test_its_random_draws_are_the_same_every_run(self) -> None:
        a, b = blender_enemies.blender_ship_rng(5), blender_enemies.blender_ship_rng(5)
        self.assertEqual([next(a) for _ in range(5)], [next(b) for _ in range(5)])


class BossInstall(unittest.TestCase):
    def test_every_bought_hull_is_kept_with_its_record(self) -> None:
        import boss_install
        records = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(boss_install.BOUGHT.glob("*.json"))]
        files = [f for r in records for f in r["files"]]
        self.assertEqual(sorted(files), sorted(f"boss_hull_{t}.png" for t in boss_install.TAKES + boss_install.HALVES))
        for take in boss_install.JOINED:
            self.assertTrue((boss_install.BOUGHT / f"boss_hull_{take}.png").is_file(), "the joined halves: " + take)
        for name in files:
            self.assertTrue((boss_install.BOUGHT / name).is_file(), name)
        self.assertEqual(round(sum(r["cost"] for r in records), 2), 2.68, "what the owner agreed to: $0.40 twice on 2026-12-04 and twice on 2026-12-05, and $0.72 and $0.36 for RD Pro")
        for record in records:
            self.assertNotIn("rdpk", json.dumps(record), "no key in a record")

    def test_it_writes_the_hull_by_the_rules(self) -> None:
        import tempfile
        import boss_install
        from PIL import Image
        with tempfile.TemporaryDirectory() as folder:
            made = boss_install.install("b_1", Path(folder) / "to")
            with Image.open(made) as hull:
                self.assertEqual(hull.size, (160, 480))
                self.assertEqual({a for _r, _g, _b, a in hull.convert("RGBA").getdata()}, {0, 255}, "no partly clear pixels")
            with self.assertRaises(FileNotFoundError):
                boss_install.install("z_9", Path(folder) / "to")
        self.assertEqual(boss_install.main(["--take", "b_1", "--to", str(Path(folder) / "again")]), 0)

    def test_the_hull_in_the_game_is_the_slab_the_owner_chose(self) -> None:
        import tempfile
        import boss_install
        with tempfile.TemporaryDirectory() as folder:
            made = boss_install.install("pro_slab3", Path(folder))
            self.assertEqual(made.read_bytes(), (ROOT / "assets/boss/hull.png").read_bytes(),
                             "his Slab 3 (space_slab_2) by RD Pro, joined and banded: chosen 2026-12-05")


class Lean(unittest.TestCase):
    def test_a_boss_part_leans_and_casts_a_shadow_and_a_plane_does_not(self) -> None:
        shapes = [([(0.0, 0.0, 0.0), (0.0, 0.0, 10.0)], [], "hull")]
        self.assertEqual(blender_enemies.leaned("fighter_top", shapes), shapes)
        out = blender_enemies.leaned("boss_gun", shapes)
        self.assertEqual([color for _v, _f, color in out], ["shadow", "hull"])
        self.assertEqual(out[1][0][1], (0.0, 10.0 * blender_enemies.LEAN, 10.0), "height moves a point up the picture")
        self.assertEqual(out[0][0][1][:2], (10.0 * blender_enemies.SHADOW, -10.0 * blender_enemies.SHADOW), "the shadow falls to the lower right")
        self.assertLess(out[0][0][1][2], 0.0, "and lies on the deck, under everything")

class Weather(unittest.TestCase):
    def test_every_frame_has_lumps_that_fit_its_picture(self) -> None:
        import blender_weather
        for name, (width, height, frames, ticks) in blender_weather.WEATHER.items():
            self.assertEqual(len(blender_weather.names(name)), frames)
            self.assertGreaterEqual(ticks, 1)
            for frame in range(frames):
                shapes = blender_weather.shapes(name, frame)
                self.assertTrue(shapes, name)
                for x, y, hw, hh, _color in shapes:
                    self.assertLessEqual(abs(x) + hw, width / 2 + 1, f"{name} frame {frame}")
                    self.assertLessEqual(abs(y) + hh, height / 2 + 1, f"{name} frame {frame}")

    def test_what_the_game_draws_is_what_the_tool_makes(self) -> None:
        import blender_weather
        made = {path for name in blender_weather.WEATHER for path in blender_weather.installed(name)}
        table = json.loads((ROOT / "data/art/asset_map.json").read_text(encoding="utf-8"))
        backdrop = json.loads((ROOT / "data/art/backdrops/earth_mountains.json").read_text(encoding="utf-8"))
        drawn = set(table["effect_side_view"]["dust"]) | set(table["effect_side_view"]["smoke"])
        for layer in backdrop["layers"]:
            drawn |= set(layer.get("files", []))
        self.assertEqual(drawn, made)


class Side(unittest.TestCase):
    def test_every_plane_and_every_form_has_its_side_pictures(self) -> None:
        names = {name for name, _w, _h in blender_side.jobs()}
        for enemy in blender_enemies.ENEMIES:
            self.assertIn(f"{enemy}_side", names)
        for form in blender_side.FORMS:
            for end in ("", "_up", "_down", "_flip_1", f"_flip_{blender_side.FLIP_STEPS}"):
                self.assertIn(f"chimera_{form}_side{end}", names)
        self.assertEqual(len([n for n in names if "_morph_" in n]), 3 * blender_side.MORPH_STEPS)

    def test_every_part_of_the_bunker_has_a_whole_and_a_wrecked_picture_that_fits(self) -> None:
        bosses = json.loads((ROOT / "data/bosses/bosses.json").read_text(encoding="utf-8"))["bosses"]
        looks = {part.split("_")[0] for part in bosses["histone_bunker"]["parts"]}
        self.assertEqual(looks, set(blender_side.BUNKER))
        for name, (width, height) in blender_side.machine_names().items():
            xs = [x for verts, _faces, _color in blender_side.machine(name).shapes for x, _y, _z in verts]
            ys = [y for verts, _faces, _color in blender_side.machine(name).shapes for _x, y, _z in verts]
            self.assertLessEqual(max(xs) - min(xs), width + 1.0, name)
            self.assertLessEqual(max(ys) - min(ys), height + 1.0, name)

    def test_a_level_form_is_the_top_down_model_untouched_and_the_side_view_only_turns_it(self) -> None:
        pose = blender_side.side_pose("fighter")
        model = blender_side.blender_ship.build(pose)
        self.assertEqual(blender_side.dipped(model, pose), model.shapes, "no dip and no stand: nothing moves")
        seen = blender_side.seen_from_the_side([(0.0, 10.0, 0.0), (0.0, -10.0, 0.0)], True)
        self.assertGreater(seen[0][0], seen[1][0], "ours: the nose is to the right")
        theirs = blender_side.seen_from_the_side([(0.0, 10.0, 0.0), (0.0, -10.0, 0.0)], False)
        self.assertLess(theirs[0][0], theirs[1][0], "theirs: the nose is to the left")
        hung = blender_side.swung([(0.0, -10.0, 0.0)], 0.0, 0.0, 60.0)
        self.assertLess(hung[0][2], 0.0, "a leg that trails behind hangs down")


if __name__ == "__main__":
    unittest.main()
