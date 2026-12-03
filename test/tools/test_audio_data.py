"""The sound data in the repository passes the loader's rules, and the song format holds everything the browser
game's songs use (docs/designs/phase-b.md sections 4 and 6)."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/audio"))
import compose
import render

LEGACY_SFX = ("shoot", "spread", "missile", "hit", "tink", "explode", "boom", "die", "transform", "denied", "armor", "beam",
              "charge", "silence", "restore", "oneup", "dive", "whoosh", "select", "move", "blip", "bossHit", "takeoff",
              "land", "cash", "levelup")
LEGACY_SONGS = {"title": 256, "stage": 32, "boss": 256, "mission": 512, "base": 256, "gameover": 64, "victory": 48}
FIXTURE = ROOT / "test/tools/fixtures/audio/legacy_songs.json"


class Data(unittest.TestCase):
    def test_every_data_file_passes_the_rules(self) -> None:
        self.assertEqual(render.data_problems(), [])

    def test_the_browser_games_26_effects_are_all_there(self) -> None:
        doc = render.load_sfx()
        self.assertEqual(len(LEGACY_SFX), 26)
        self.assertEqual([n for n in LEGACY_SFX if n not in doc["sfx"]], [])

    def test_every_effect_renders(self) -> None:
        doc = render.load_sfx()
        for name in doc["sfx"]:
            for _, variant in render.sfx_files(doc, name):
                x = render.render_sfx(doc, name, variant)
                self.assertTrue(0.01 < abs(x).max() < 1.0, name)
                self.assertLess(x.shape[1] / 48000, 4.0, name)

    def test_the_song_format_holds_the_browser_games_seven_songs(self) -> None:
        songs = json.loads(FIXTURE.read_text(encoding="utf-8"))["songs"]
        self.assertEqual({name: render.song_steps(song) for name, song in songs.items()}, LEGACY_SONGS)
        for name, song in songs.items():
            self.assertEqual(render.song_problems(song, name), [], name)
            self.assertEqual(song["loop"], name in ("title", "boss", "mission", "base"), name)
            self.assertGreater(len(render.song_voices(song)), 20, name)

    def test_every_song_file_is_what_its_arrangement_gives(self) -> None:
        self.assertEqual(compose.stale(), [], "run python tools/audio/compose.py --all")

    def test_every_song_file_has_an_arrangement(self) -> None:
        songs = {p.stem for p in render.SONG_DIR.glob("*.json")} if render.SONG_DIR.is_dir() else set()
        self.assertEqual(songs - {p.stem for p in compose.ARRANGEMENTS.glob("*.py")}, set())

    def test_stage_songs_are_loud_enough_and_not_clipped(self) -> None:
        for path in sorted(render.SONG_DIR.glob("*.json")) if render.SONG_DIR.is_dir() else []:
            x = render.render_song(render.load_song(path))
            self.assertTrue(0.4 < abs(x).max() < 0.8, f"{path.stem}: peak {abs(x).max():.2f}")

    def test_song_ids_are_their_file_names(self) -> None:
        for path in sorted(render.SONG_DIR.glob("*.json")) if render.SONG_DIR.is_dir() else []:
            self.assertEqual(render.load_song(path)["id"], path.stem)


if __name__ == "__main__":
    unittest.main()
