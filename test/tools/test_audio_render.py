"""The song and sound-effect formats, and rendering them (docs/designs/phase-b.md sections 2.7, 4.1 to 4.3).
The exit check of Phase B is here: a fixed short song renders to the same samples twice."""
import copy
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/audio"))
import engine
import instruments
import render

FIXED = ROOT / "test/tools/fixtures/audio/fixed_short.json"
ECHO = {"delay": 0.144, "fb": 0.35, "mix": 0.3, "tone": 3000}
HASH_CODE = ("import sys, hashlib; sys.path.insert(0, sys.argv[1]); import render; "
             "x = render.render_song(render.load_song(sys.argv[2])); "
             "print(x.shape[1], hashlib.sha256(render.pcm16(x).tobytes()).hexdigest())")


def fixed() -> dict:
    return json.loads(FIXED.read_text(encoding="utf-8"))


def sfx_doc(**effects: dict) -> dict:
    return {"version": 1, "echo": dict(ECHO), "sfx": effects or {"pip": {"voices": [{"inst": "sq12", "hz": 660, "dur": 0.05}]}}}


class Tokens(unittest.TestCase):
    def test_notes_rests_chords_and_borrowed_instruments(self) -> None:
        self.assertEqual(render.parse_token("A4:2", False), (None, ["A4"], 2, 1.0))
        self.assertEqual(render.parse_token("R:16", False), (None, [], 16, 1.0))
        self.assertEqual(render.parse_token("A4+C#5+E5:4", False), (None, ["A4", "C#5", "E5"], 4, 1.0))
        self.assertEqual(render.parse_token("orch@F#3:4", False), ("orch", ["F#3"], 4, 1.0))
        self.assertEqual(render.parse_token("K+H:1", True), (None, ["K", "H"], 1, 1.0))
        self.assertEqual(render.parse_token("Z:12", True), (None, ["Z"], 12, 1.0))
        self.assertEqual(render.parse_token("reese@D2:2", True), ("reese", ["D2"], 2, 1.0))

    def test_a_third_field_is_loudness_in_percent(self) -> None:
        self.assertEqual(render.parse_token("H:1:55", True), (None, ["H"], 1, 0.55))
        self.assertEqual(render.parse_token("A4+C5:2:130", False), (None, ["A4", "C5"], 2, 1.3))
        for tok in ("A4:1:0", "A4:1:201", "A4:1:loud", "A4:1:50:2"):
            self.assertIsInstance(render.parse_token(tok, False), str, tok)

    def test_the_break_kit_has_its_own_letters(self) -> None:
        self.assertEqual(render.parse_token("T+L:1", render.KIT2), (None, ["T", "L"], 1, 1.0))
        self.assertIsInstance(render.parse_token("T:1", render.KIT), str)

    def test_bad_tokens_are_reported_as_sentences(self) -> None:
        for tok, kit in (("A4", False), ("A4:0", False), ("A4:x", False), ("H4:1", False), ("Bb3:1", False), ("A9:1", False),
                         ("K:1", False), ("X:1", True), ("A4:1", True), ("nothing@A4:1", False)):
            self.assertIsInstance(render.parse_token(tok, kit), str, tok)

    def test_pitch(self) -> None:
        self.assertAlmostEqual(render.freq_of("A4"), 440.0)
        self.assertAlmostEqual(render.freq_of("C4"), 261.6256, places=3)
        self.assertAlmostEqual(render.freq_of("F#2"), 92.4986, places=3)


class SongRules(unittest.TestCase):
    def test_the_fixed_song_is_sound(self) -> None:
        self.assertEqual(render.song_problems(fixed(), "fixed_short"), [])

    def test_each_rule_rejects_a_bad_song(self) -> None:
        def broken(change) -> list[str]:
            song = fixed()
            change(song)
            return render.song_problems(song, "fixed_short")

        cases = {
            "version": lambda s: s.update(version=2),
            "id": lambda s: s.update(id="other"),
            "exactly one of bpm and step": lambda s: s.update(step=0.1),
            "bpm must be": lambda s: s.update(bpm=0),
            "loop must be": lambda s: s.pop("loop"),
            "echo delay": lambda s: s["echo"].update(delay=0.5),
            "echo has no 'tone'": lambda s: s["echo"].pop("tone"),
            "no tracks": lambda s: s.update(tracks=[]),
            "no such instrument": lambda s: s["tracks"][1].update(inst="tuba"),
            "unknown field": lambda s: s["tracks"][1].update(volume=1),
            "list of strings": lambda s: s["tracks"][1].update(notes="D2:16 D2:16"),
            "not a note": lambda s: s["tracks"][1].update(notes=["Q2:16", "D2:16"]),
            "not a kit letter": lambda s: s["tracks"][0]["notes"].__setitem__(0, "W:16"),
            "same length": lambda s: s["tracks"][1].update(notes=["D2:16"]),
            "swing must be": lambda s: s.update(swing=0.8),
            "drive must be": lambda s: s["tracks"][0].update(drive=0),
        }
        for want, change in cases.items():
            got = broken(change)
            self.assertTrue(any(want in line for line in got), f"{want}: {got}")

    def test_a_one_shot_songs_tracks_may_differ_in_length(self) -> None:
        song = fixed()
        song["loop"] = False
        song["tracks"][1]["notes"] = ["D2:16"]
        self.assertEqual(render.song_problems(song), [])

    def test_loading_a_bad_file_says_what_is_wrong(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.json"
            path.write_text(json.dumps({**fixed(), "id": "bad", "bpm": -1}), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "bad.json: bpm must be"):
                render.load_song(path)


class SongVoices(unittest.TestCase):
    def setUp(self) -> None:
        self.song = fixed()
        self.voices = render.song_voices(self.song)
        self.step = 15 / 104

    def test_tempo_and_length(self) -> None:
        self.assertAlmostEqual(render.step_of(self.song), self.step)
        self.assertEqual(render.step_of({"step": 0.11}), 0.11)
        self.assertEqual(render.song_steps(self.song), 32)

    def test_a_chord_is_not_louder_per_note(self) -> None:
        chord = [v for v in self.voices if v["inst"] == "piano" and abs(v["t"] - 8 * self.step) < 1e-9]
        self.assertEqual(len(chord), 3)
        self.assertAlmostEqual(chord[0]["vol"], 1 / 3 ** 0.5)
        self.assertAlmostEqual(chord[0]["dur"], 4 * self.step * 0.92)

    def test_a_borrowed_instrument_keeps_the_tracks_bend(self) -> None:
        orch = [v for v in self.voices if v["inst"] == "orch"]
        self.assertEqual(len(orch), 1)
        self.assertEqual((orch[0]["bend"], orch[0]["bend_t"], orch[0]["track_echo"]), (-12, 0.12, 0.2))
        self.assertEqual(len([v for v in self.voices if v["inst"] == "epiano"]), 2)

    def test_kit_letters(self) -> None:
        ghost = [v for v in self.voices if v["inst"] == "snare" and v["vol"] == 0.28]
        self.assertEqual(len(ghost), 1)
        self.assertAlmostEqual(ghost[0]["hz"], 440 * 1.06)
        self.assertAlmostEqual(ghost[0]["dur"], instruments.bank()["snare"].dur)
        crash = [v for v in self.voices if v["inst"] == "crash"][0]
        self.assertEqual((crash["vol"], crash["pan"], crash["track_vol"]), (0.5, -0.35, 0.9))
        riser = [v for v in self.voices if v["inst"] == "noise"][0]
        self.assertEqual((riser["hz"], riser["slide"], riser["swell"], riser["vol"]), (300.0, 3000.0, True, 0.35))
        self.assertAlmostEqual(riser["dur"], 4 * self.step)

    def test_gate_and_defaults(self) -> None:
        strings = [v for v in self.voices if v["inst"] == "strings"][0]
        self.assertAlmostEqual(strings["dur"], 16 * self.step)
        self.assertEqual((strings["track_pan"], strings["track_vol"]), (-0.3, 0.15))
        sub = [v for v in self.voices if v["inst"] == "sub"][0]
        self.assertEqual((sub["track_pan"], sub["track_echo"], sub["vib"]), (0.0, 0.0, 0.0))

    def test_loudness_scales_a_note_and_a_kit_hit(self) -> None:
        song = {"version": 1, "id": "x", "bpm": 120, "loop": False, "tracks": [
            {"inst": "kit2", "notes": ["K:1 H:1:50 T:1 L:1"]}, {"inst": "sub", "notes": ["D2:2:50 D2+A2:2:200"]}]}
        self.assertEqual(render.song_problems(song), [])
        v = render.song_voices(song)
        self.assertEqual([(x["inst"], x["vol"]) for x in v[:2]], [("bkick", 1.0), ("bhat", 0.15)])
        self.assertEqual([round(x["hz"], 1) for x in v[2:4]], [110.0, 82.5])
        self.assertAlmostEqual(v[4]["vol"], 0.5)
        self.assertAlmostEqual(v[5]["vol"], 2 / 2 ** 0.5)

    def test_swing_delays_every_second_step(self) -> None:
        song = {"version": 1, "id": "x", "step": 0.1, "loop": False, "swing": 0.25,
                "tracks": [{"inst": "sub", "notes": ["D2:1 D2:1 D2:2 R:1 D2:1"]}]}
        self.assertTrue(all(abs(a - b) < 1e-9 for a, b in zip([v["t"] for v in render.song_voices(song)], [0.0, 0.125, 0.2, 0.525])))

    def test_drive_saturates_a_tracks_own_bus(self) -> None:
        song = {"version": 1, "id": "x", "bpm": 120, "loop": False,
                "tracks": [{"inst": "sub", "vol": 0.5, "pan": 0.4, "notes": ["D2:2:20 R:2 D2+A2+D3:4:150"]}]}
        clean = render.render_song(song, keep_tail=True)
        song["tracks"][0]["drive"] = 3.0
        driven = render.render_song(song, keep_tail=True)
        self.assertEqual(clean.shape, driven.shape)
        quiet, loud = slice(2400, 9600), slice(30000, 40000)
        self.assertGreater(float(np.abs(driven[:, quiet]).max()), float(np.abs(clean[:, quiet]).max()) * 2)   # detail comes up
        self.assertLess(float(np.abs(driven[:, loud]).max()), float(np.abs(clean[:, loud]).max()) * 1.6)     # peaks round off
        self.assertGreater(float(np.abs(driven[1]).max()), float(np.abs(driven[0]).max()))                   # still panned right

    def test_an_offset_moves_every_note(self) -> None:
        late = render.song_voices(self.song, 0.05)
        self.assertEqual(len(late), len(self.voices))
        self.assertAlmostEqual(min(v["t"] for v in late), 0.05)


class SongRender(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.loop = render.render_song(fixed())

    def test_the_fixed_short_song_renders_to_the_same_samples_twice(self) -> None:
        """Phase B's exit check: two separate processes, each building the bank afresh."""
        env = {**os.environ, "CHIMERA_AUDIO_NOCACHE": "1", "PYTHONHASHSEED": "random"}
        runs = [subprocess.Popen([sys.executable, "-c", HASH_CODE, str(ROOT / "tools/audio"), str(FIXED)], env=env,
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) for _ in range(2)]
        outs = [r.communicate(timeout=300) for r in runs]
        for run, (out, err) in zip(runs, outs):
            self.assertEqual(run.returncode, 0, err)
        self.assertEqual(outs[0][0], outs[1][0])
        frames, digest = outs[0][0].split()
        self.assertEqual(int(frames), self.loop.shape[1])
        self.assertEqual(digest, hashlib.sha256(render.pcm16(self.loop).tobytes()).hexdigest(), "the cached bank gives other samples")

    def test_a_loop_is_exactly_the_songs_length(self) -> None:
        self.assertEqual(self.loop.shape, (2, round(32 * 15 / 104 * engine.SR)))

    def test_a_loops_last_sample_leads_into_its_first(self) -> None:
        for c in (0, 1):
            step = float(np.abs(np.diff(self.loop[c])).max())
            self.assertLess(abs(float(self.loop[c, 0] - self.loop[c, -1])), step * 0.5)

    def test_a_loop_starts_with_the_end_still_sounding(self) -> None:
        once = render.render_song(fixed(), once=True, keep_tail=True)
        n = self.loop.shape[1]
        self.assertGreater(once.shape[1], n)
        tail = float(np.abs(once[:, n:n + 4800]).max())
        self.assertGreater(tail, 0.01)
        differs = float(np.abs(self.loop[:, :4800] - once[:, :4800]).max())
        self.assertGreater(differs, tail * 0.5)

    def test_it_is_stereo_and_not_clipped(self) -> None:
        self.assertGreater(float(np.abs(self.loop[0] - self.loop[1]).max()), 0.01)
        self.assertTrue(0.1 < float(np.abs(self.loop).max()) < 1.0)

    def test_a_single_pass_ends_in_silence(self) -> None:
        song = fixed()
        song["loop"] = False
        x = render.render_song(song)
        self.assertGreater(x.shape[1], self.loop.shape[1])
        self.assertLess(float(np.abs(x[:, -1]).max()), 1e-4)
        self.assertLess(x.shape[1] / engine.SR, 32 * 15 / 104 + 4)


class SfxRules(unittest.TestCase):
    def test_a_small_file_is_sound(self) -> None:
        self.assertEqual(render.sfx_problems(sfx_doc()), [])

    def test_each_rule_rejects_a_bad_file(self) -> None:
        voice = {"inst": "sq12", "hz": 660, "dur": 0.05}
        cases = {
            "version": {**sfx_doc(), "version": 3},
            "echo": {**sfx_doc(), "echo": None},
            "sfx must be": {**sfx_doc(), "sfx": {}},
            "a name is": sfx_doc(**{"Bad-name": {"voices": [voice]}}),
            "no voices": sfx_doc(pip={"voices": []}),
            "no such instrument": sfx_doc(pip={"voices": [{**voice, "inst": "tuba"}]}),
            "unknown field": sfx_doc(pip={"voices": [{**voice, "volume": 1}]}),
            "hz must be": sfx_doc(pip={"voices": [{**voice, "hz": 0}]}),
            "pitch range": sfx_doc(pip={"voices": [{**voice, "hz": [600, 500]}]}),
            "dur must be": sfx_doc(pip={"voices": [{**voice, "dur": 0}]}),
            "env has no": sfx_doc(pip={"voices": [{**voice, "env": {"attack": 1}}]}),
            "variants must be": sfx_doc(pip={"variants": 0, "voices": [voice]}),
            "would all be the same": sfx_doc(pip={"variants": 3, "voices": [voice]}),
        }
        for want, doc in cases.items():
            got = render.sfx_problems(doc)
            self.assertTrue(any(want in line for line in got), f"{want}: {got}")


class SfxRender(unittest.TestCase):
    def test_an_effect_starts_on_its_first_sample_and_ends_in_silence(self) -> None:
        x = render.render_sfx(sfx_doc(), "pip")
        self.assertGreater(float(np.abs(x[:, :24]).max()), 0.0)
        self.assertGreater(float(np.abs(x[:, :480]).max()), 0.05)
        self.assertLess(float(np.abs(x[:, -1]).max()), 1e-6)
        self.assertLess(x.shape[1] / engine.SR, 0.2)

    def test_an_effect_without_echo_has_no_tail_and_one_with_it_does(self) -> None:
        dry = sfx_doc(pip={"voices": [{"inst": "bell", "hz": 880, "dur": 0.1}]})
        wet = sfx_doc(pip={"voices": [{"inst": "bell", "hz": 880, "dur": 0.1, "echo": 0.5}]})
        a, b = render.render_sfx(dry, "pip"), render.render_sfx(wet, "pip")
        self.assertGreater(b.shape[1], a.shape[1] + int(0.144 * engine.SR))

    def test_a_delayed_voice_starts_late(self) -> None:
        doc = sfx_doc(pip={"voices": [{"inst": "sq12", "hz": 660, "dur": 0.05, "delay": 0.1}]})
        x = render.render_sfx(doc, "pip")
        self.assertEqual(float(np.abs(x[:, :4800]).max()), 0.0)
        self.assertGreater(float(np.abs(x[:, 4800:4900]).max()), 0.0)

    def test_variants_of_a_random_pitch_differ_and_repeat(self) -> None:
        doc = sfx_doc(zap={"variants": 3, "voices": [{"inst": "saw", "hz": [420, 620], "dur": 0.1}]})
        self.assertEqual(render.sfx_files(doc, "zap"), [("zap_1", 0), ("zap_2", 1), ("zap_3", 2)])
        self.assertEqual(render.sfx_files(sfx_doc(), "pip"), [("pip", 0)])
        pitches = [render.sfx_voices(doc, "zap", i)[0]["hz"] for i in range(3)]
        self.assertEqual(len(set(pitches)), 3)
        self.assertTrue(all(420 <= p < 620 for p in pitches))
        self.assertEqual(pitches, [render.sfx_voices(doc, "zap", i)[0]["hz"] for i in range(3)])
        self.assertTrue(np.array_equal(render.render_sfx(doc, "zap", 1), render.render_sfx(doc, "zap", 1)))

    def test_trim_keeps_20_ms_after_the_last_sound(self) -> None:
        x = np.zeros((2, 48000))
        x[:, :1000] = 0.5
        self.assertEqual(render.trim(x).shape[1], 1000 + 959)
        self.assertEqual(render.trim(np.zeros((2, 48000))).shape[1], engine.QUANTUM)


class Files(unittest.TestCase):
    def test_wav_round_trips_and_is_mono_when_both_sides_match(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            x = np.stack([np.linspace(-0.5, 0.5, 100), np.linspace(0.5, -0.5, 100)])
            render.write_wav(x, Path(tmp) / "st.wav")
            back, rate = render.read_wav(Path(tmp) / "st.wav")
            self.assertEqual((back.shape, rate), ((2, 100), engine.SR))
            self.assertLess(float(np.abs(back - x).max()), 1 / 32000)
            render.write_wav(np.stack([x[0], x[0]]), Path(tmp) / "mono.wav")
            self.assertEqual(render.read_wav(Path(tmp) / "mono.wav")[0].shape, (1, 100))

    def test_samples_are_clipped_not_wrapped(self) -> None:
        pcm = render.pcm16(np.array([[2.0, -2.0], [0.0, 1.0]]))
        self.assertEqual(pcm.tolist(), [[32767, 0], [-32767, 32767]])

    def test_ogg_is_written_the_same_twice(self) -> None:
        x = render.render_sfx(sfx_doc(), "pip")
        with tempfile.TemporaryDirectory() as tmp:
            render.write_ogg(x, Path(tmp) / "a.ogg")
            render.write_ogg(x, Path(tmp) / "b.ogg")
            a = (Path(tmp) / "a.ogg").read_bytes()
            self.assertEqual(a[:4], b"OggS")
            self.assertEqual(a, (Path(tmp) / "b.ogg").read_bytes())

    def test_the_command_checks_and_renders(self) -> None:
        self.assertEqual(render.main(["check"]), 0)
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(render.main(["song", str(FIXED), "-o", str(Path(tmp) / "f.wav")]), 0)
            self.assertEqual(render.read_wav(Path(tmp) / "f.wav")[0].shape[0], 2)
            self.assertEqual(render.main(["sfx", "shoot", "-o", tmp]), 0)
            self.assertTrue((Path(tmp) / "shoot.wav").is_file())
            self.assertEqual(render.main(["sfx", "no_such_effect", "-o", tmp]), 1)
            self.assertEqual(render.main(["song", str(Path(tmp) / "missing.json")]), 1)


if __name__ == "__main__":
    unittest.main()
