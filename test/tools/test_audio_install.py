"""Installing the chosen sounds (tools/audio/install.py)."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/audio"))
import compose
import install
import render

SONG = {"version": 1, "id": "tiny", "title": "Tiny", "bpm": 120, "loop": True, "chain": "clean", "echo": compose.echo_at(120),
        "tracks": [{"inst": "sub_round", "name": "sub", "vol": 0.6, "notes": ["A1:16"]}]}
SFX = {"version": 1, "echo": render.load_sfx()["echo"], "sfx": {k: render.load_sfx()["sfx"][k] for k in ("shoot", "move")}}


class Install(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        t = Path(self.tmp.name)
        self.songs, self.assets, self.registry, self.chosen = t / "songs", t / "assets/audio", t / "registry.json", t / "chosen.json"
        self.songs.mkdir()
        (self.songs / "tiny.json").write_text(json.dumps(SONG), encoding="utf-8")
        (self.songs / "jingle.json").write_text(json.dumps(dict(SONG, id="jingle", loop=False)), encoding="utf-8")
        self.registry.write_text(json.dumps({"version": 1, "assets": {"assets/art/ship.png": {"status": "placeholder"},
                                                                       "assets/audio/sfx/old.wav": {"status": "approved"}}}), encoding="utf-8")

    def doc(self, music: list, sfx: list) -> dict:
        self.chosen.write_text(json.dumps({"version": 1, "music": [{"song": s, "use": "a stage"} for s in music],
                                           "sfx": [{"sfx": s, "use": "a sound"} for s in sfx]}), encoding="utf-8")
        return install.load_chosen(self.chosen, self.songs, SFX)

    def test_only_what_is_chosen_is_installed_and_marked_approved(self) -> None:
        (self.assets / "sfx").mkdir(parents=True)
        (self.assets / "sfx/old.wav").write_bytes(b"x")
        (self.assets / "sfx/old.wav.import").write_bytes(b"x")
        doc = self.doc(["tiny", "jingle"], ["shoot"])
        log = install.install(doc, SFX, self.assets, self.registry, self.songs, godot=False)
        self.assertIn("removed assets/audio/sfx/old.wav", log)
        self.assertEqual(install.present(self.assets), {"music/tiny.ogg", "music/jingle.ogg", "sfx/shoot.wav"})
        self.assertFalse((self.assets / "sfx/old.wav.import").exists())
        reg = json.loads(self.registry.read_text(encoding="utf-8"))["assets"]
        self.assertEqual(reg["assets/art/ship.png"], {"status": "placeholder"})                 # other entries are untouched
        self.assertEqual(reg["assets/audio/music/tiny.ogg"], {"status": "approved", "note": "a stage"})
        self.assertNotIn("assets/audio/sfx/old.wav", reg)
        x, rate = render.read_wav(self.assets / "sfx/shoot.wav")
        self.assertEqual(rate, 48000)
        self.assertGreater(x.shape[1], 1000)

    def test_the_check_says_what_differs_and_a_looping_song_needs_its_flag(self) -> None:
        doc = self.doc(["tiny", "jingle"], ["shoot"])
        self.assertTrue(any("tiny.ogg is chosen but not installed" in p for p in install.problems(doc, SFX, self.assets, self.registry, self.songs)))
        install.install(doc, SFX, self.assets, self.registry, self.songs, godot=False)
        bad = install.problems(doc, SFX, self.assets, self.registry, self.songs)
        self.assertEqual(len(bad), 1, bad)
        self.assertIn("tiny.ogg is a looping song", bad[0])                                     # the one-shot needs no flag
        (self.assets / "music/tiny.ogg.import").write_text("[params]\n\nloop=false\nloop_offset=0\n", encoding="utf-8")
        self.assertEqual(install.set_loops(doc, self.assets, self.songs), [self.assets / "music/tiny.ogg.import"])
        self.assertEqual(install.problems(doc, SFX, self.assets, self.registry, self.songs), [])
        self.assertEqual(install.set_loops(doc, self.assets, self.songs), [])
        fewer = self.doc(["tiny"], [])
        bad = install.problems(fewer, SFX, self.assets, self.registry, self.songs)
        self.assertTrue(any("shoot.wav is installed but not chosen" in p for p in bad) and any("registry" in p for p in bad), bad)

    def test_a_bad_manifest_is_refused_with_the_reason(self) -> None:
        for music, sfx, want in ((["missing"], [], "no song 'missing'"), ([], ["zap"], "no effect 'zap'"), (["tiny", "tiny"], [], "listed twice")):
            with self.assertRaisesRegex(install.InstallError, want):
                self.doc(music, sfx)
        (self.songs / "odd.json").write_text(json.dumps(dict(SONG, id="odd", tracks=[dict(SONG["tracks"][0], inst="sub_pure")])), encoding="utf-8")
        with self.assertRaisesRegex(install.InstallError, "not approved"):
            self.doc(["odd"], [])

    def test_the_repository_is_installed_as_chosen(self) -> None:
        sfx = render.load_sfx()
        self.assertEqual(install.problems(install.load_chosen(sfx=sfx), sfx), [])


if __name__ == "__main__":
    unittest.main()
