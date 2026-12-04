"""Song ideas and the styles that play them (tools/audio/styles.py), the repository's own ideas, and the
measuring tool (tools/audio/measure.py)."""
import dataclasses
import importlib.util
import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/audio"))
import compose
import hifi
import measure
import render
import styles
from styles import Idea

IDEA = Idea(
    id="probe", title="Probe", home="E", minor=True, bpm=110,
    chords=("Em", "C", "D", "Bm"), turn=("G", "D", "A", "B"),
    motif=("E5:4 G5:4 B5:4 A5:4", "E5:4 G5:4 C6:8", "D5:4 F#5:4 A5:4 G5:4", "F#5:8 D5:4 B4:4"),
    answer=("B5:4 A5:4 G5:4 E5:4", "C6:8 G5:4 E5:4", "A5:4 F#5:4 D5:4 F#5:4", "B4:16"),
    bass=("LLHLL.HLLHLL.HLH", "L.HLLFHLLHLLSHLH"), riff="..x..x....x..x..",
    beat=(dict(K="x.....x...x.....", S="....x.......x..."), dict(K="x..x......x.....", S="....x.......x...")))
BASSES = set(hifi.APPROVED["Deep sub bass"] + hifi.APPROVED["Moving bass"])
DRUM_STYLES = ("breakbeat", "downtempo", "progressive", "trance", "techno", "dnb")


def repository_ideas() -> list[Idea]:
    out = []
    for path in sorted(compose.ARRANGEMENTS.glob("*.py")):
        spec = importlib.util.spec_from_file_location(f"idea_{path.stem}", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        out.append(module.IDEA)
    return out


class Ideas(unittest.TestCase):
    def test_a_sound_idea_has_no_problems(self) -> None:
        self.assertEqual(IDEA.problems(), [])

    def test_each_rule_is_checked(self) -> None:
        for change, want in (
                (dict(id="Bad Id"), "the id is"), (dict(home="F#"), "training tracks"), (dict(home="H"), "note name"),
                (dict(bpm=140), "bpm must be"), (dict(chords=("Em", "C", "D")), "chords must be four"),
                (dict(turn=("Em", "C", "D", "X9")), "turn must be four"), (dict(motif=IDEA.motif[:3]), "motif must be four bars"),
                (dict(motif=("E5:4",) + IDEA.motif[1:]), "motif bar 1 is 4 steps"), (dict(answer=("E7:16",) + IDEA.answer[1:]), "answer bar 1 leaves"),
                (dict(answer=IDEA.motif), "must differ"), (dict(bass=("LLHL", "LLHL")), "bass must be"),
                (dict(bass=(".LHLLLHLLHLLLHLH", "LLHLLLHLLHLLLHLH")), "bass must be"), (dict(riff="x..............."), "riff must be"),
                (dict(beat=(IDEA.beat[0],)), "beat must be two bars"),
                (dict(beat=(dict(K="x...............", S="..x.........x..."), IDEA.beat[1])), "snare on steps 5 and 13"),
                (dict(beat=(dict(K="x.x.x.x.x.......", S="....x.......x..."), IDEA.beat[1])), "minimal"),
                (dict(beat=(dict(K="x...............", S="....x.......x...", G="..x............."), IDEA.beat[1])), "beat must be two bars"),
                (dict(sounds={"melody": "piano_fm"}), "sounds['melody']"),
                (dict(sounds={"kick": "kick_synth"}), "sounds['kick']"), (dict(sounds={"melody": "pad_saw"}), "sounds['melody']"),
                (dict(sounds={"tuba": "grand"}), "sounds['tuba']"), (dict(mix={"polka": {}}), "mix['polka']"),
                (dict(sounds={"polka/answer": "grand"}), "sounds['polka/answer']"), (dict(sounds={"dnb/answer": "pad_warm"}), "sounds['dnb/answer']"),
                (dict(mix={"techno": {"kick": 9}}), "mix['techno']")):
            bad = dataclasses.replace(IDEA, **change).problems()
            self.assertTrue(any(want in p for p in bad), f"{change}: {bad}")

    def test_a_bad_idea_is_refused_by_every_style(self) -> None:
        for style in styles.STYLES.values():
            with self.assertRaisesRegex(ValueError, "the idea 'probe'.*bpm"):
                style(dataclasses.replace(IDEA, bpm=90))

    def test_the_bass_note_sits_where_a_sub_is_felt(self) -> None:
        self.assertEqual([styles.low(c) for c in ("E", "Am", "D#", "D", "C7", "G")], ["E1", "A1", "D#2", "D2", "C2", "G1"])
        self.assertEqual(styles.voicing("Am", 1), "C4+E4+A4")

    def test_helpers(self) -> None:
        self.assertEqual(styles.halve("LLHLL.HLLHLL.HLH"), "L-H-L-H-L-L-..L-")
        self.assertEqual(styles.shaped("E1", "L-H-..l-"), "E1:2 E2:2 R:1 R:1 E1:2:55")
        self.assertEqual(styles.without("LLHL", (0, 2)), ".L.L")
        self.assertEqual(styles.pick(IDEA, "x", [1, 2, 3]), styles.pick(IDEA, "x", [1, 2, 3]))
        self.assertEqual(styles.held(("A", "B"), 2), ["A", "A", "B", "B"])


class Styles(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.songs = {name: fn(IDEA) for name, fn in styles.STYLES.items()}

    def test_every_style_gives_a_sound_looping_song_of_approved_instruments(self) -> None:
        for name, song in self.songs.items():
            self.assertEqual(song["id"], "probe" if name == "breakbeat" else f"probe_{name}")
            self.assertEqual(render.song_problems(song), [], name)
            self.assertEqual(compose.unapproved(song), [], name)
            self.assertEqual((song["loop"], song["chain"]), (True, "clean"), name)
            self.assertEqual(render.song_steps(song) % (16 * 8), 0, name)
            seconds = render.song_steps(song) * render.step_of(song)
            self.assertTrue(100 < seconds < 170, f"{name}: {seconds:.0f} s")

    def test_the_tempos_are_the_styles(self) -> None:
        bpm = {name: song["bpm"] for name, song in self.songs.items()}
        self.assertEqual((bpm["breakbeat"], bpm["downtempo"], bpm["ambient"], bpm["trance"], bpm["techno"], bpm["dnb"]), (110, 88, 73, 128, 130, 160))
        self.assertTrue(122 <= bpm["progressive"] <= 126)

    def test_nothing_is_driven_and_every_bass_ducks_under_the_kick(self) -> None:
        for name, song in self.songs.items():
            for tr in song["tracks"]:
                self.assertNotIn("drive", tr, name)
                if tr["inst"] in BASSES and name in DRUM_STYLES:
                    self.assertTrue(0.5 <= tr.get("duck", 0) <= 0.7, f"{name} {tr['inst']}")
                    self.assertNotIn("echo", tr, name)

    def test_each_drum_track_is_minimal_and_together_they_are_the_beat(self) -> None:
        for name in DRUM_STYLES:
            drum_tracks = [tr for tr in self.songs[name]["tracks"] if tr["inst"] in render.KITS]
            self.assertGreaterEqual(len(drum_tracks), 4, name)
            for tr in drum_tracks:
                letters = {n for tok in render.tokens(tr) for n in tok.split(":")[0].split("+")} - {"R"}
                self.assertLessEqual(len(letters), 2, f"{name}: one track plays {sorted(letters)}")
        self.assertFalse(any(tok.startswith(("K", "S")) for tr in self.songs["ambient"]["tracks"] if tr["inst"] in render.KITS
                             for tok in render.tokens(tr)), "ambient has no kick or snare")

    def test_a_song_opens_and_ends_on_kick_and_bass_alone_and_its_bridge_has_no_drums(self) -> None:
        for name in DRUM_STYLES:
            song = self.songs[name]
            for bar in (0, 1, 2, 3, -1):
                playing = {tr["name"] for tr in song["tracks"] if tr["notes"][bar] != "R:16"}
                self.assertIn("kick", playing, f"{name} bar {bar}")
                self.assertTrue(playing <= {"kick", "sub", "bass"}, f"{name} bar {bar}: {sorted(playing)}")
                self.assertTrue(playing & {"sub", "bass"}, f"{name} bar {bar}: no bass")
            self.assertTrue(next(tr for tr in song["tracks"] if tr["name"] == "kick")["notes"][0].startswith("K:1"), name)
            quiet = [i for i in range(len(song["tracks"][0]["notes"]))
                     if all(tr["notes"][i] == "R:16" for tr in song["tracks"] if tr["inst"] in render.KITS)]
            self.assertGreaterEqual(len(quiet), 6, f"{name}: a bridge without drums")
            self.assertGreater(min(quiet), 15, name)

    def test_the_two_rhythm_songs_start_with_the_bass_in_full_swing_and_end_on_the_same_four_bars(self) -> None:
        for name in ("breakbeat", "dnb"):
            song = self.songs[name]
            for tr in song["tracks"]:
                self.assertEqual(tr["notes"][-4:], tr["notes"][:4], f"{name} {tr['name']}: the loop's end is its start")
            playing = {tr["name"] for tr in song["tracks"] if tr["notes"][0] != "R:16"}
            self.assertEqual(playing, {"kick", "sub", "bass"}, name)
            sub = next(tr for tr in song["tracks"] if tr["name"] == "sub")
            self.assertGreaterEqual(len(sub["notes"][0].split()), 6, f"{name}: the sub moves from the first bar")
            first_snare = next(i for i, bar in enumerate(next(tr for tr in song["tracks"] if tr["name"] == "snare")["notes"]) if bar != "R:16")
            self.assertEqual(first_snare, 4, f"{name}: the beat is whole by the fifth bar")

    def test_the_second_rhythm_is_another_rhythm_as_loud_and_lines_up(self) -> None:
        self.assertEqual(styles.flams((dict(K="x......x........", S="....x.......x..."),), ("x.....x.........", "........x.......")), 1)     # kicks on 7 and 8
        self.assertEqual(styles.flams((dict(K="x.....x.........", S="....x.......x..."),), ("x.....x.........", "........x.......")), 0)
        self.assertEqual(styles.flams((dict(K="x...............", S="....x.......x..x"),), ("x...............", "x...............")), 1)     # a snare on 16 and one on 1
        for kicks, snares in styles.RHYTHM_TWO:
            self.assertFalse({4, 12} & {i for i, ch in enumerate(snares) if ch != "."}, "the first rhythm has the backbeat; the second must not")
            self.assertFalse([i for i, ch in enumerate(kicks + snares) if ch != "." and i % 2], "every hit on an eighth note")
        for name in ("breakbeat", "dnb"):
            tracks = {tr["name"]: tr for tr in self.songs[name]["tracks"]}
            both = next(i for i, bar in enumerate(tracks["snare2"]["notes"]) if bar != "R:16" and tracks["snare"]["notes"][i] != "R:16")
            self.assertNotEqual(tracks["snare"]["notes"][both], tracks["snare2"]["notes"][both], name)
            self.assertNotEqual(tracks["hats"]["notes"][both].replace("D", "H"), tracks["hats2"]["notes"][both], name)
            for part in ("kick", "snare"):
                self.assertGreaterEqual(tracks[part + "2"]["vol"], 0.85 * tracks[part]["vol"], f"{name}: {part}2 is as loud")
        for idea in repository_ideas():
            self.assertEqual(styles.flams(idea.beat, styles.second_rhythm(idea, idea.beat)), 0, idea.id)

    def test_an_idea_names_its_instruments_for_every_style_or_for_one(self) -> None:
        idea = dataclasses.replace(IDEA, sounds={"answer": "grand", "dnb/answer": "vibes", "figure": "grand", "downtempo/melody": "grand"})
        for name, fn in styles.STYLES.items():
            tracks = {tr["name"]: tr["inst"] for tr in fn(idea)["tracks"]}
            self.assertNotIn("bells", tracks, name)
            self.assertEqual(tracks.get("answer_vibes" if name == "dnb" else "answer_piano"), "vibes" if name == "dnb" else "grand", name)
            if name not in ("downtempo", "ambient"):
                self.assertEqual(tracks["figure_piano"], "grand", name)
        self.assertEqual({tr["name"]: tr["inst"] for tr in styles.downtempo(idea)["tracks"]}["tune"], "grand")
        self.assertEqual({tr["name"]: tr["inst"] for tr in self.songs["downtempo"]["tracks"]}["tune"], "vibes")
        self.assertEqual({tr["name"]: tr["inst"] for tr in self.songs["trance"]["tracks"]}["bells"], "glock")

    def test_a_new_song_starts_where_the_owners_mixes_usually_end(self) -> None:
        def vols(song: dict) -> dict:
            return {tr["name"]: tr["vol"] for tr in song["tracks"]}
        told = vols(styles.techno(dataclasses.replace(IDEA, mix={"techno": {"air": 1.0, "tune": 1.0, "hats": 1.0}})))
        usual = vols(self.songs["techno"])
        self.assertAlmostEqual(usual["air"], told["air"] * styles.USUAL["air"], places=3)
        self.assertAlmostEqual(usual["tune"], told["tune"] * styles.USUAL_TUNE, places=3)
        self.assertAlmostEqual(usual["hats"], told["hats"] * 1.4, places=3)
        self.assertEqual(usual["kick"], told["kick"])
        piano = vols(styles.techno(dataclasses.replace(IDEA, sounds={"melody": "grand"})))
        self.assertAlmostEqual(piano["tune"], told["tune"], places=3)          # he leaves a piano tune where it is

    def test_two_rhythms_only_where_the_kick_is_not_on_every_beat(self) -> None:
        for name in DRUM_STYLES:
            names = {tr["name"] for tr in self.songs[name]["tracks"]}
            self.assertEqual("kick2" in names, name in ("breakbeat", "dnb"), name)
        for name in ("breakbeat", "dnb"):
            tracks = {tr["name"]: tr for tr in self.songs[name]["tracks"]}
            self.assertNotEqual(tracks["kick"]["inst"], tracks["kick2"]["inst"], f"{name}: two kits")
            first = [i for i, bar in enumerate(tracks["kick"]["notes"]) if bar != "R:16"]
            second = [i for i, bar in enumerate(tracks["kick2"]["notes"]) if bar != "R:16"]
            self.assertLess(first[0], second[0], f"{name}: the first rhythm starts")
            self.assertTrue(set(second) - set(first), f"{name}: the second comes back alone")
            self.assertEqual(first[-1], len(tracks["kick"]["notes"]) - 1, f"{name}: the loop ends on the first")
        self.assertNotIn("snare", {tr["name"] for tr in self.songs["techno"]["tracks"]}, "techno has no snare")

    def test_the_piano_trick_is_only_for_an_idea_that_asks(self) -> None:
        self.assertEqual(styles.harmonised("E5:4 R:4 A5:8", "Am"), "A4+C5+E5:4 R:4 C5+E5+A5:8")
        self.assertEqual([styles.moved(c, 2) for c in ("Am", "F", "A#7")], ["Bm", "G", "C7"])
        for name, fn in styles.STYLES.items():
            if name == "ambient":
                continue
            plain = {tr["name"]: tr for tr in fn(IDEA)["tracks"]}
            trick = {tr["name"]: tr for tr in fn(dataclasses.replace(IDEA, trick=True))["tracks"]}
            walked = [bar for bar in trick["piano"]["notes"] if bar != "R:16" and "+" not in bar]
            chorded = [bar for bar in trick["piano"]["notes"] if "+" in bar]
            self.assertTrue(walked and chorded, f"{name}: the piano walks the tune, then plays it in chords")
            self.assertFalse(any("+" in bar for bar in plain.get("piano", {"notes": []})["notes"]), name)
        lifted = styles.breakbeat(dataclasses.replace(IDEA, trick=True))
        self.assertIn("F#1", " ".join(next(tr for tr in lifted["tracks"] if tr["name"] == "sub")["notes"][-8:]))     # E minor lifts to F sharp

    def test_an_ideas_mix_reaches_its_song(self) -> None:
        song = styles.techno(dataclasses.replace(IDEA, mix={"techno": {"ticks": 0, "sub": 0.5}}))
        plain = {tr["name"]: tr["vol"] for tr in self.songs["techno"]["tracks"]}
        mixed = {tr["name"]: tr["vol"] for tr in song["tracks"]}
        self.assertNotIn("ticks", mixed)
        self.assertAlmostEqual(mixed["sub"], plain["sub"] / 2, places=3)

    def test_the_breaks_drums_are_played_low_and_nothing_is_a_fill(self) -> None:
        for tr in self.songs["breakbeat"]["tracks"]:
            if tr["inst"] in render.KITS:
                self.assertEqual(tr["pitch"], styles.BREAK_PITCH)
        for name in DRUM_STYLES:
            for tr in self.songs[name]["tracks"]:
                if tr["inst"] in render.KITS:
                    for bar in tr["notes"]:
                        self.assertNotRegex(bar, r"S:1(:\d+)? S:1", f"{name}: a snare roll")

    def test_the_idea_is_in_every_version(self) -> None:
        for name, song in self.songs.items():
            text = " ".join(" ".join(tr["notes"]) for tr in song["tracks"])
            hold = 2 if name in ("ambient", "dnb") else 1
            first = IDEA.motif[0] if hold == 1 else compose.stretch(IDEA.motif[0])[0]
            self.assertIn(first, text, f"{name}: the tune")
            self.assertIn("E1:", text, f"{name}: the bass on the home note")

    def test_the_sounds_an_idea_names_are_used_by_its_breakbeat_song(self) -> None:
        song = styles.breakbeat(dataclasses.replace(IDEA, sounds={"kick": "kick_real", "snare": "snare_fat", "bass": "bass_fm", "melody": "vibes"}))
        insts = {tr["inst"] for tr in song["tracks"]}
        self.assertTrue({"kit_real_fat", "bass_fm", "vibes", "sub_round"} <= insts)
        self.assertEqual(song["tracks"][0]["inst"], "kit_dnb_dnb")          # the first rhythm is always the break kit

    def test_two_ideas_in_one_style_differ_and_one_idea_is_the_same_twice(self) -> None:
        other = dataclasses.replace(IDEA, id="probe_two", motif=IDEA.answer, answer=IDEA.motif)
        self.assertNotEqual(styles.breakbeat(IDEA)["tracks"], styles.breakbeat(other)["tracks"])
        self.assertEqual(compose.text_of(styles.dnb(IDEA)), compose.text_of(styles.dnb(IDEA)))

    def test_jingles_are_three_one_shots_in_the_ideas_key(self) -> None:
        start, clear, fail = styles.jingles(IDEA)
        self.assertEqual([s["id"] for s in (start, clear, fail)], ["probe_start", "probe_clear", "probe_fail"])
        for song in (start, clear, fail):
            self.assertEqual((song["loop"], song["chain"]), (False, "clean"))
            self.assertEqual(render.song_problems(song), [])
            self.assertEqual(compose.unapproved(song), [])
            self.assertLess(render.song_steps(song) * render.step_of(song), 9)
            self.assertIn("E1:16", next(tr for tr in song["tracks"] if tr["name"] == "sub")["notes"][-1])       # it ends on the home note
        piano = {s["id"]: next(tr for tr in s["tracks"] if tr["name"] == "piano")["notes"] for s in (start, clear, fail)}
        self.assertEqual(piano["probe_start"][0], IDEA.motif[0])
        self.assertEqual(piano["probe_clear"][:2], list(IDEA.answer[:2]))
        self.assertEqual(piano["probe_clear"][-1], "B4+E5+G#5:16")                 # E minor's song clears in E major
        self.assertEqual(piano["probe_fail"], ["B4:4 A4:4 G4:4 F#4:4", "E4:16"])

    def test_versions_are_the_styles_asked_for(self) -> None:
        self.assertEqual([s["id"] for s in styles.versions(IDEA, ["ambient", "breakbeat"])], ["probe", "probe_ambient"])
        self.assertEqual([s["id"] for s in styles.versions(IDEA, ["techno"])], ["probe_techno"])          # the rest scrapped
        self.assertEqual([s["id"] for s in styles.versions(IDEA)], ["probe_ambient", "probe_progressive", "probe_trance", "probe_techno"])          # the retired styles only by name
        with self.assertRaisesRegex(ValueError, "no such style"):
            styles.versions(IDEA, ["polka"])


class Repository(unittest.TestCase):
    def test_every_arrangement_is_an_idea_without_problems(self) -> None:
        for idea in repository_ideas():
            self.assertEqual(idea.problems(), [], idea.id)

    def test_no_two_ideas_are_alike(self) -> None:
        ideas = repository_ideas()
        for i, a in enumerate(ideas):
            for b in ideas[i + 1:]:
                differ = sum([a.home != b.home, a.minor != b.minor, abs(a.bpm - b.bpm) >= 4, a.bass != b.bass, a.riff != b.riff,
                              a.chords != b.chords])
                self.assertGreaterEqual(differ, 3, f"{a.id} and {b.id}")
                self.assertEqual(set(a.motif) & set(b.motif), set(), f"{a.id} and {b.id} share a bar of tune")
                self.assertNotEqual(a.beat, b.beat, f"{a.id} and {b.id} share a break")


class Measuring(unittest.TestCase):
    def song(self, vol: float, bars: int = 16) -> dict:
        return {"version": 1, "id": "x", "bpm": 120, "loop": True, "chain": "clean", "echo": compose.echo_at(120),
                "tracks": [{"inst": "sub_round", "vol": vol, "notes": ["A1:16"] * bars},
                           {"inst": "grand", "vol": vol / 3, "notes": ["R:16"] * 8 + ["A3+C4+E4:8 R:8"] * (bars - 8)}]}

    def test_levels_by_band(self) -> None:
        t = np.arange(48000) / 48000
        levels = measure.band_levels(np.tile(0.5 * np.sin(2 * np.pi * 55 * t), (2, 1)))
        self.assertAlmostEqual(levels["sub"], 20 * np.log10(0.5 / np.sqrt(2)), places=1)
        self.assertLess(levels["mid"], -100)

    def test_a_song_is_measured_every_eight_bars(self) -> None:
        rows, bad = measure.measure(self.song(1.4))
        self.assertEqual([r["bar"] for r in rows], [1, 9])
        self.assertGreater(rows[1]["lowmid"], rows[0]["lowmid"] + 10)
        self.assertEqual(bad, [])

    def test_what_is_wrong_is_said(self) -> None:
        self.assertTrue(any("is low" in p for p in measure.measure(self.song(0.1))[1]))
        self.assertTrue(any("turned down" in p for p in measure.measure(self.song(6.0))[1]))
        same = self.song(1.4, 24)
        same["tracks"][1]["notes"] = ["R:16"] * 24
        self.assertTrue(any("the same as the bars before" in p for p in measure.measure(same)[1]))

    def test_the_repositorys_songs_have_no_problems(self) -> None:
        for path in sorted(render.SONG_DIR.glob("*.json")):
            if path.stem not in ("take_b_techno", "take_g_downtempo"):           # two are measured on every run; all of them for a page
                continue
            self.assertEqual(measure.measure(render.load_song(path))[1], [], path.stem)


if __name__ == "__main__":
    unittest.main()
