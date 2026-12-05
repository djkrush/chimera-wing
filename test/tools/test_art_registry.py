"""The art registry tool lists assets and reports their status, and the registry in git is sound."""
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/art"))
import registry

SAMPLE = {"version": 1, "assets": {
    "assets/ship/chimera_fighter.png": {"status": "approved"},
    "assets/audio/shot.ogg": {"status": "placeholder", "note": "stand-in"},
    "assets/enemies/fighter.png": {"status": "placeholder"}}}


class Registry(unittest.TestCase):
    def test_listing_is_in_path_order_and_filters(self) -> None:
        self.assertEqual([p for p, _ in registry.listing(SAMPLE)],
                         ["assets/audio/shot.ogg", "assets/enemies/fighter.png", "assets/ship/chimera_fighter.png"])
        self.assertEqual(registry.listing(SAMPLE, "approved"), [("assets/ship/chimera_fighter.png", "approved")])

    def test_counts(self) -> None:
        self.assertEqual(registry.counts(SAMPLE), {"placeholder": 2, "approved": 1})

    def test_problems_are_named(self) -> None:
        self.assertEqual(registry.problems(SAMPLE), [])
        bad = {"version": 2, "assets": {"a\\b.png": {"status": "done"}}}
        self.assertEqual(len(registry.problems(bad)), 3)

    def test_the_command_prints_the_list(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / "registry.json"
            f.write_text(json.dumps(SAMPLE), encoding="utf-8")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = registry.main(["--file", str(f)])
            self.assertEqual(code, 0)
            self.assertIn("3 assets: 1 approved, 2 placeholder", out.getvalue())

    def test_the_real_registry_is_sound(self) -> None:
        self.assertEqual(registry.problems(registry.load()), [])



FIXTURE_ASSETS = [
    "assets/audio/sfx/armor.wav",
    "assets/audio/sfx/bomb.wav",
    "assets/audio/sfx/boom.wav",
    "assets/audio/sfx/bossEnd.wav",
    "assets/audio/sfx/denied.wav",
    "assets/audio/sfx/die.wav",
    "assets/audio/sfx/explode.wav",
    "assets/audio/sfx/helix.wav",
    "assets/audio/sfx/hit.wav",
    "assets/audio/sfx/item.wav",
    "assets/audio/sfx/laser.wav",
    "assets/audio/sfx/plate.wav",
    "assets/audio/sfx/shoot.wav",
    "assets/audio/sfx/shotgun.wav",
    "assets/audio/sfx/spread.wav",
    "assets/audio/sfx/transform.wav",
    "assets/audio/sfx/vulcan.wav",
    "assets/effects/explosion_large_00.png",
    "assets/effects/explosion_large_01.png",
    "assets/effects/explosion_large_02.png",
    "assets/effects/explosion_large_03.png",
    "assets/effects/explosion_large_04.png",
    "assets/effects/explosion_large_05.png",
    "assets/effects/explosion_large_06.png",
    "assets/effects/explosion_large_07.png",
    "assets/effects/explosion_large_08.png",
    "assets/effects/explosion_small_00.png",
    "assets/effects/explosion_small_01.png",
    "assets/effects/explosion_small_02.png",
    "assets/effects/explosion_small_03.png",
    "assets/effects/explosion_small_04.png",
    "assets/effects/explosion_small_05.png",
    "assets/effects/explosion_small_06.png",
    "assets/effects/explosion_small_07.png",
    "assets/effects/explosion_small_08.png",
    "assets/effects/item_shield_0.png",
    "assets/effects/item_shield_1.png",
    "assets/effects/shot_bomb_0.png",
    "assets/effects/shot_bomb_1.png",
    "assets/effects/shot_bomb_2.png",
    "assets/effects/shot_bomb_3.png",
    "assets/effects/shot_bomb_4.png",
    "assets/effects/shot_bomb_5.png",
    "assets/effects/shot_bomb_6.png",
    "assets/effects/shot_bomb_7.png",
    "assets/effects/shot_enemy_aim_0.png",
    "assets/effects/shot_enemy_aim_1.png",
    "assets/effects/shot_enemy_straight_0.png",
    "assets/effects/shot_enemy_straight_1.png",
    "assets/effects/shot_helix_0.png",
    "assets/effects/shot_helix_1.png",
    "assets/effects/shot_helix_2.png",
    "assets/effects/shot_helix_3.png",
    "assets/effects/shot_shotgun_0.png",
    "assets/effects/shot_shotgun_1.png",
    "assets/effects/shot_spread_0.png",
    "assets/effects/shot_spread_1.png",
    "assets/effects/shot_twin_0.png",
    "assets/effects/shot_twin_1.png",
    "assets/effects/shot_vulcan_0.png",
    "assets/effects/shot_vulcan_1.png",
    "assets/enemies/fighter_top.png",
    "assets/enemies/fighter_top_bank_l.png",
    "assets/enemies/fighter_top_bank_r.png",
    "assets/font/font.png",
    "assets/placeholder/chimera_flip/chimera_battloid_flip_1.png",
    "assets/placeholder/chimera_flip/chimera_battloid_flip_2.png",
    "assets/placeholder/chimera_flip/chimera_battloid_flip_3.png",
    "assets/placeholder/chimera_flip/chimera_battloid_flip_4.png",
    "assets/placeholder/chimera_flip/chimera_battloid_flip_5.png",
    "assets/placeholder/chimera_flip/chimera_battloid_flip_6.png",
    "assets/placeholder/chimera_flip/chimera_fighter_flip_1.png",
    "assets/placeholder/chimera_flip/chimera_fighter_flip_2.png",
    "assets/placeholder/chimera_flip/chimera_fighter_flip_3.png",
    "assets/placeholder/chimera_flip/chimera_fighter_flip_4.png",
    "assets/placeholder/chimera_flip/chimera_fighter_flip_5.png",
    "assets/placeholder/chimera_flip/chimera_fighter_flip_6.png",
    "assets/placeholder/chimera_flip/chimera_guardian_flip_1.png",
    "assets/placeholder/chimera_flip/chimera_guardian_flip_2.png",
    "assets/placeholder/chimera_flip/chimera_guardian_flip_3.png",
    "assets/placeholder/chimera_flip/chimera_guardian_flip_4.png",
    "assets/placeholder/chimera_flip/chimera_guardian_flip_5.png",
    "assets/placeholder/chimera_flip/chimera_guardian_flip_6.png",
    "assets/placeholder/effects/shot_laser_0.png",
    "assets/placeholder/effects/shot_laser_1.png",
    "assets/ships/chimera_battloid_top.png",
    "assets/ships/chimera_battloid_top_bank_l1.png",
    "assets/ships/chimera_battloid_top_bank_l2.png",
    "assets/ships/chimera_battloid_top_bank_r1.png",
    "assets/ships/chimera_battloid_top_bank_r2.png",
    "assets/ships/chimera_fighter_top.png",
    "assets/ships/chimera_fighter_top_bank_l1.png",
    "assets/ships/chimera_fighter_top_bank_l2.png",
    "assets/ships/chimera_fighter_top_bank_r1.png",
    "assets/ships/chimera_fighter_top_bank_r2.png",
    "assets/ships/chimera_guardian_top.png",
    "assets/ships/chimera_guardian_top_bank_l1.png",
    "assets/ships/chimera_guardian_top_bank_l2.png",
    "assets/ships/chimera_guardian_top_bank_r1.png",
    "assets/ships/chimera_guardian_top_bank_r2.png",
    "assets/ships/chimera_morph_battloid_fighter_1.png",
    "assets/ships/chimera_morph_battloid_fighter_2.png",
    "assets/ships/chimera_morph_battloid_fighter_3.png",
    "assets/ships/chimera_morph_battloid_fighter_4.png",
    "assets/ships/chimera_morph_fighter_guardian_1.png",
    "assets/ships/chimera_morph_fighter_guardian_2.png",
    "assets/ships/chimera_morph_fighter_guardian_3.png",
    "assets/ships/chimera_morph_fighter_guardian_4.png",
    "assets/ships/chimera_morph_guardian_battloid_1.png",
    "assets/ships/chimera_morph_guardian_battloid_2.png",
    "assets/ships/chimera_morph_guardian_battloid_3.png",
    "assets/ships/chimera_morph_guardian_battloid_4.png",
]


class Stage(unittest.TestCase):
    """What a stage loads. test/unit/test_asset_map.gd holds the game to the same list."""

    def test_the_fixture_stage_loads_exactly_these(self) -> None:
        self.assertEqual(registry.stage_assets("fixture_min"), FIXTURE_ASSETS)

    def test_the_report_passes_with_placeholders_and_a_sign_off_does_not(self) -> None:
        reg = registry.load()
        lines, wrong = registry.stage_report("fixture_min", reg)
        self.assertEqual((len(lines), wrong), (len(FIXTURE_ASSETS), []))
        lines, wrong = registry.stage_report("fixture_min", reg, approved_only=True)
        self.assertEqual(len(wrong), sum(reg["assets"][p]["status"] != "approved" for p in FIXTURE_ASSETS),
                         "a sign-off names every stand-in that still waits on the owner, and nothing else")
        waiting = len(wrong)
        reg["assets"]["assets/enemies/fighter_top.png"]["status"] = "placeholder"
        self.assertEqual(registry.stage_report("fixture_min", reg)[1], [], "a report passes with a placeholder")
        lines, wrong = registry.stage_report("fixture_min", reg, approved_only=True)
        self.assertEqual(len(wrong), waiting + 1)
        self.assertIn("assets/enemies/fighter_top.png: a placeholder", wrong)

    def test_a_file_missing_from_the_registry_or_from_disk_is_a_problem(self) -> None:
        reg = {"version": 1, "assets": {p: {"status": "approved"} for p in FIXTURE_ASSETS[1:]}}
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for rel in ("data/art/asset_map.json", "data/art/font.json", "data/stages/fixture_min.json", "data/ship/hulls.json"):
                (root / rel).parent.mkdir(parents=True, exist_ok=True)
                (root / rel).write_bytes((ROOT / rel).read_bytes())
            lines, wrong = registry.stage_report("fixture_min", reg, root=root)
        self.assertIn("UNREGISTERED", lines[0])
        self.assertIn("assets/audio/sfx/armor.wav: not in the registry", wrong)
        self.assertEqual(sum(1 for w in wrong if w.endswith("no such file")), len(FIXTURE_ASSETS))

    def test_the_command(self) -> None:
        out = io.StringIO()
        waiting = [p for p in FIXTURE_ASSETS if registry.load()["assets"][p]["status"] != "approved"]
        with contextlib.redirect_stdout(out):
            self.assertEqual(registry.main(["--stage", "fixture_min"]), 0)
            # A sign-off passes exactly when nothing the stage loads is still a stand-in waiting on the owner.
            self.assertEqual(registry.main(["--stage", "fixture_min", "--approved-only"]), 1 if waiting else 0)
        self.assertEqual(out.getvalue().count(f"stage fixture_min: {len(FIXTURE_ASSETS)} assets, 0 problems"), 1 if waiting else 2)
        self.assertEqual(out.getvalue().count(": a placeholder"), len(waiting))


if __name__ == "__main__":
    unittest.main()
