"""The clean instruments and the clean output chain (tools/audio/hifi.py; engine.chain_clean, reverb, ducking).
The recordings of the approved instruments are in the repository (tools/audio/samples/), so those tests always
run. Only the audition page, which also plays the instruments he turned down, needs the download cache
(python tools/audio/hifi.py --fetch) and is skipped without it."""
import math
import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/audio"))
import engine
import hifi
import instruments
import render

SYNTH = ("kick_synth", "sub_pure", "sub_round", "bass_pluck", "bass_fm", "bass_square", "lead_saw", "lead_soft", "pad_saw",
         "pad_warm", "stab_major", "stab_minor", "hh_edm", "hh_edm_open", "sweep_soft", "hat_metal", "snare_snip", "snare_click")
HAVE_REJECTED = (hifi.CACHE / hifi.DRUMS / "Snare Drum, Modern 3/Snare4_rimshot_v2_rr1_Mid.wav").is_file()


def song(tracks: list[dict], loop: bool = False) -> dict:
    return {"version": 1, "id": "x", "bpm": 120, "loop": loop, "chain": "clean",
            "echo": {"delay": 0.125, "fb": 0.3, "mix": 0.25, "tone": 4000}, "tracks": tracks}


class Instruments(unittest.TestCase):
    def test_no_name_is_shared_with_the_first_bank(self) -> None:
        self.assertEqual(set(hifi.NAMES) & set(instruments.NAMES), set())
        self.assertEqual(len(hifi.NAMES), len(set(hifi.NAMES)))

    def test_every_kit_letter_names_an_instrument(self) -> None:
        self.assertEqual(len(hifi.KITS), 28)
        for kit, letters in hifi.KITS.items():
            for letter, (name, vol, rate, pan) in letters.items():
                self.assertIn(name, hifi.NAMES, f"{kit} {letter}")
                self.assertTrue(0 < vol <= 1 and 0.5 <= rate <= 2 and -1 <= pan <= 1)
            self.assertEqual(render.KITS[kit], letters)

    def test_every_role_lists_known_instruments(self) -> None:
        for role, names in hifi.ROLES.items():
            self.assertTrue(set(names) <= set(hifi.NAMES), role)

    def test_the_synthesized_ones_are_clean(self) -> None:
        for name in SYNTH:
            z = hifi.get(name)
            self.assertTrue(z.about)
            for inst in z.zones:
                self.assertEqual(inst.sr, 48000, name)
                peak = float(np.abs(inst.data).max())
                self.assertAlmostEqual(peak, 0.9, places=6, msg=name)
                at_peak = int((np.abs(inst.data) > peak - 1e-9).sum())
                self.assertLessEqual(at_peak, 2, f"{name}: {at_peak} samples sit exactly at the peak, a clipped wave")

    def test_a_looped_ones_end_leads_into_its_start(self) -> None:
        for name in ("sub_pure", "sub_round", "lead_saw", "lead_soft", "pad_saw", "pad_warm"):
            for inst in hifi.get(name).zones:
                self.assertTrue(inst.loop, name)
                step = float(np.abs(np.diff(inst.data)).max())
                self.assertLessEqual(abs(float(inst.data[0] - inst.data[-1])), step * 1.5, name)

    def test_a_sub_is_almost_only_its_fundamental(self) -> None:
        d = hifi.get("sub_pure").zones[0].data
        spec = np.abs(np.fft.rfft(d))
        self.assertEqual(int(np.argmax(spec)), 11)                     # 55 Hz in a fifth of a second
        self.assertLess(float(np.delete(spec, 11).max()), spec[11] * 0.08)

    def test_a_note_picks_the_nearest_zone(self) -> None:
        z = hifi.get("bass_pluck")
        self.assertEqual([z.pick(hz).f0 for hz in (41.0, 70.0, 82.0, 200.0)], [55.0, 55.0, 110.0, 110.0])
        self.assertEqual(render.resolve("bass_pluck", 200.0).f0, 110.0)
        self.assertEqual(render.resolve("sub", 200.0).f0, 110)        # the first bank has one sample an instrument

    def test_building_twice_gives_the_same_samples(self) -> None:
        for name in ("kick_synth", "bass_fm", "pad_saw"):
            self.assertTrue(np.array_equal(hifi.build(name).zones[0].data, hifi.build(name).zones[0].data), name)

    def test_the_approved_list_is_the_owners_picks(self) -> None:
        self.assertEqual(hifi.APPROVED["Kick drum"], ["kick_real", "kick_deep", "kick_dnb"])
        self.assertEqual(hifi.APPROVED["Snare drum"], ["snare_crisp", "snare_fat", "snare_clap", "snare_dnb", "snare_snip", "snare_click"])
        self.assertEqual(hifi.APPROVED["Deep sub bass"], ["sub_round"])
        self.assertEqual(hifi.APPROVED["Moving bass"], ["bass_pluck", "bass_fm", "bass_square"])
        self.assertEqual(hifi.APPROVED["Melody"], ["grand", "vibes", "glock", "lead_saw", "lead_soft"])
        self.assertEqual(hifi.APPROVED["Chords"], ["grand", "pad_saw", "pad_warm", "sweep_soft"])
        for role, names in hifi.APPROVED.items():
            self.assertTrue(set(names) <= set(hifi.ROLES.get(role, [])) | set(hifi.EXTRAS), role)
        self.assertEqual(set(hifi.WAITING) & hifi.OK, set())
        self.assertTrue(set(hifi.WAITING) <= set(hifi.EXTRAS))
        self.assertEqual(hifi.kit_name("kick_deep", "snare_clap"), "kit_deep_clap")
        text = (ROOT / "docs/decisions.md").read_text(encoding="utf-8")
        listed = text[text.index("**Approved instruments"):]
        for name in sorted(hifi.OK):
            self.assertIn(f"`{name}`", listed, "docs/decisions.md, Approved instruments")

    def test_every_approved_recording_is_in_the_repository(self) -> None:
        for name in sorted(hifi.OK | set(hifi.WAITING)):
            hifi.get(name)
            for path in hifi.USES.get(name, ()):
                self.assertTrue(hifi.kept(path).is_file(), f"{name}: {path} (python tools/audio/hifi.py --keep)")
        files = sorted(hifi.KEPT.rglob("*.flac"))
        used = {hifi.kept(p) for name in hifi.OK | set(hifi.WAITING) for p in hifi.USES.get(name, ())}
        self.assertEqual(set(files), used, "a kept recording no approved instrument uses")
        self.assertLess(sum(f.stat().st_size for f in files), 6e6)

    def test_a_recording_starts_at_its_sound_and_ends_faded(self) -> None:
        for name in ("kick_real", "kick_deep", "snare_fat", "hh", "grand", "vibes", "glock"):
            for inst in hifi.get(name).zones:
                self.assertFalse(inst.loop)
                self.assertGreater(float(np.abs(inst.data[:480]).max()), 0.02, name)
                self.assertEqual(float(inst.data[-1]), 0.0, name)
                self.assertLessEqual(float(np.abs(inst.data).max()), 0.9001, name)

    @unittest.skipUnless(HAVE_REJECTED, "the turned-down candidates are not downloaded")
    def test_the_audition_page_is_sound(self) -> None:
        page = hifi.audition()
        self.assertEqual([c["id"] for c in page["cards"]], ["KICK", "SNARE", "SUB", "MOVING", "MELODY", "CHORDS", "ALL"])
        for card in page["cards"]:
            for take in card["takes"]:
                self.assertEqual(render.song_problems(take["song_data"]), [], take["song_data"]["id"])
                self.assertTrue(take["caption"])


class CleanChain(unittest.TestCase):
    def test_rules_for_the_new_fields(self) -> None:
        good = song([{"inst": "sub_pure", "duck": 0.5, "verb": 0.3, "notes": ["A1:16"]}])
        self.assertEqual(render.song_problems(good), [])
        for change, want in (({"chain": "loud"}, "chain must be"),):
            self.assertTrue(any(want in p for p in render.song_problems({**good, **change})))
        for key in ("duck", "verb"):
            bad = song([{"inst": "sub_pure", key: 2, "notes": ["A1:16"]}])
            self.assertTrue(any(f"{key} must be" in p for p in render.song_problems(bad)), key)

    def test_the_hall_is_quiet_then_rings_and_is_the_same_each_time(self) -> None:
        h = engine.hall()
        self.assertEqual(h.shape, (2, int(engine.HALL_SECONDS * engine.SR)))
        self.assertLess(float(np.abs(h[:, :500]).max()), float(np.abs(h).max()) * 0.05)   # a gap before the first reflection
        self.assertGreater(float((h[0, :24000] ** 2).sum()), float((h[0, 24000:] ** 2).sum()) * 5)
        self.assertFalse(np.array_equal(h[0], h[1]))
        x = np.zeros((2, 96000))
        x[:, 0] = 1.0
        wet = engine.reverb(x)
        self.assertTrue(np.allclose(wet[:, :h.shape[1]], h, atol=1e-9))
        self.assertEqual(float(np.abs(engine.reverb(np.zeros((2, 100)))).max()), 0.0)

    def test_a_looped_hall_wraps_its_tail_into_the_start(self) -> None:
        n = 24000                                                       # half a second: shorter than the hall
        x = np.zeros((2, n))
        x[:, n - 100] = 1.0
        wet = engine.reverb(x, loop=True)
        self.assertEqual(wet.shape, (2, n))
        self.assertGreater(float(np.abs(wet[:, :2000]).max()), 0.001)

    def test_the_duck_curve_drops_at_a_kick_and_recovers(self) -> None:
        c = engine.duck_curve(48000, [0.5])
        self.assertEqual(float(c[23000]), 0.0)
        self.assertAlmostEqual(float(c[24000 + 288]), 1.0, places=2)
        self.assertAlmostEqual(float(c[24000 + 288 + int(0.12 * 48000)]), math.exp(-1), places=2)
        self.assertLess(float(c[47000]), 0.03)

    def test_a_clean_song_is_never_clipped_and_needs_no_compressor(self) -> None:
        loud = song([{"inst": "sub_pure", "vol": 3.0, "notes": ["A1+A2+E2:16"]}, {"inst": "lead_saw", "vol": 3.0, "notes": ["A4+C5+E5:16"]}])
        x = render.render_song(loud, keep_tail=True)
        self.assertAlmostEqual(float(np.abs(x).max()), 0.95, places=6)
        quiet = song([{"inst": "sub_pure", "vol": 0.2, "notes": ["A1:16"]}])
        y = render.render_song(quiet, keep_tail=True)
        self.assertAlmostEqual(float(np.abs(y).max()), 0.2 * 0.9 * engine.SONG_BUS * engine.CLEAN_MASTER, places=2)

    def test_reverb_adds_a_tail_and_only_when_asked(self) -> None:
        dry = render.render_song(song([{"inst": "bass_pluck", "notes": ["A2:2 R:14"]}]), keep_tail=True)
        wet = render.render_song(song([{"inst": "bass_pluck", "verb": 0.5, "notes": ["A2:2 R:14"]}]), keep_tail=True)
        late = slice(int(1.2 * 48000), int(1.8 * 48000))
        self.assertGreater(float(np.abs(wet[:, late]).max()), float(np.abs(dry[:, late]).max()) * 5 + 1e-6)

    def test_the_bass_ducks_under_the_kick(self) -> None:
        def bass_alone(duck: float) -> np.ndarray:
            with_kick = render.render_song(song([{"inst": "sub_round", "duck": duck, "vol": 0.6, "notes": ["A1:16"]},
                                                 {"inst": "kit_deep_crisp", "vol": 0.8, "notes": ["R:8 K:1 R:7"]}]), keep_tail=True)
            kick_only = render.render_song(song([{"inst": "sub_round", "vol": 0.6, "notes": ["R:16"]},
                                                 {"inst": "kit_deep_crisp", "vol": 0.8, "notes": ["R:8 K:1 R:7"]}]), keep_tail=True)
            n = min(with_kick.shape[1], kick_only.shape[1])
            return with_kick[:, :n] - kick_only[:, :n]
        at_kick = slice(int(1.0 * 48000) + 480, int(1.0 * 48000) + 1920)
        before = slice(int(0.5 * 48000), int(0.5 * 48000) + 4800)
        ducked, plain = bass_alone(0.8), bass_alone(0.0)
        self.assertLess(float(np.abs(ducked[:, at_kick]).max()), float(np.abs(plain[:, at_kick]).max()) * 0.45)
        self.assertAlmostEqual(float(np.abs(ducked[:, before]).max()), float(np.abs(plain[:, before]).max()), places=6)

    def test_a_kit_track_can_be_played_lower_and_slower(self) -> None:
        def kick(pitch: float) -> np.ndarray:
            track = {"inst": "kit_deep_crisp", "vol": 0.8, "notes": ["K:16"], **({"pitch": pitch} if pitch else {})}
            return render.render_song(song([track]), keep_tail=True)[0]
        plain, low = kick(0), kick(-12)
        def centre(x: np.ndarray) -> float:
            spec = np.abs(np.fft.rfft(x[:48000], 48000))[20:400]
            return float((spec * np.arange(20, 400)).sum() / spec.sum())
        self.assertLess(centre(low), centre(plain) * 0.75)
        loud = lambda x: int(np.nonzero(np.abs(x) > 0.01)[0][-1])
        self.assertGreater(loud(low), loud(plain) * 1.4)
        bad = song([{"inst": "sub_round", "pitch": -5, "notes": ["A1:16"]}])
        self.assertTrue(any("pitch" in p for p in render.song_problems(bad)))
        self.assertTrue(any("pitch" in p for p in render.song_problems(song([{"inst": "kit_deep_crisp", "pitch": 20, "notes": ["K:16"]}]))))

    def test_a_clean_loop_is_seamless(self) -> None:
        x = render.render_song(song([{"inst": "pad_saw", "verb": 0.5, "echo": 0.3, "gate": 1, "notes": ["A3+C4+E4:16", "F3+A3+C4:16"]}], loop=True))
        self.assertEqual(x.shape[1], round(32 * 0.125 * 48000))
        step = float(np.abs(np.diff(x[0])).max())
        self.assertLess(abs(float(x[0, 0] - x[0, -1])), step)
        self.assertGreater(float(np.abs(x[:, :480]).max()), 0.001)     # the end is still sounding at the start

    def test_the_first_chain_is_untouched_by_all_this(self) -> None:
        old = {"version": 1, "id": "x", "bpm": 120, "loop": False, "tracks": [{"inst": "sub", "notes": ["A1:16"]}]}
        self.assertTrue(np.array_equal(render.render_song(old), render.render_song({**old, "chain": "legacy"})))


if __name__ == "__main__":
    unittest.main()
