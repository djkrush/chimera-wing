"""The tools Phase F added: frame capture, the stage shortcuts, the journal reader, the playtest report page, the
budget tool and the sign-off page builder (docs/designs/phase-f.md section 8)."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for folder in ("tools", "tools/journal", "tools/review"):
    sys.path.insert(0, str(ROOT / folder))
import budget
import build_report
import build_signoff
import capture
import make_shortcuts
import read as journal


class Capture(unittest.TestCase):
    def test_ticks_are_a_sorted_list_without_repeats(self) -> None:
        self.assertEqual(capture.ticks_of("900,300,300"), [300, 900])
        for bad in ("", "x", "-5"):
            with self.assertRaises(ValueError):
                capture.ticks_of(bad)

    def test_the_bot_flies_unless_a_recording_is_given(self) -> None:
        cmd = capture.command("godot", "fixture_boss", [60, 500], guns="vulcan,helix,shotgun", boss="off")
        self.assertEqual(cmd[3:], ["--", "--capture", "60,500", "--stage", "fixture_boss", "--bot", "--guns", "vulcan,helix,shotgun",
                                   "--boss", "off"])
        rec = ROOT / "test/replays/fixture_boss_seed1.rec"
        cmd = capture.command("godot", "fixture_boss", [60], replay=rec)
        self.assertEqual(cmd[3:], ["--", "--capture", "60", "--replay", str(rec.resolve())])
        self.assertNotIn("--headless", cmd, "a frame needs a window to be drawn in")

    def test_a_recordings_stage_is_read_from_its_header(self) -> None:
        self.assertEqual(capture.stage_of(ROOT / "test/replays/fixture_boss_seed1.rec"), "fixture_boss")

    def test_an_unknown_stage_is_refused_before_godot_starts(self) -> None:
        self.assertEqual(capture.main(["no_such_stage", "--ticks", "10"]), 1)


class Shortcuts(unittest.TestCase):
    def _root(self, tmp: str, stages: dict) -> Path:
        root = Path(tmp)
        (root / "data/stages").mkdir(parents=True)
        for stage, data in stages.items():
            (root / "data/stages" / f"{stage}.json").write_text(json.dumps(data), encoding="utf-8")
        return root

    def test_a_stage_that_names_a_shortcut_gets_one_and_the_rest_do_not(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = self._root(tmp, {"orbit": {"shortcut": "Play Top-Down Stage"}, "fixture_min": {}})
            self.assertEqual(make_shortcuts.differences(root), ["missing: Play Top-Down Stage.cmd"])
            self.assertEqual(make_shortcuts.main([], root), 0)
            body = (root / "Play Top-Down Stage.cmd").read_bytes().decode("utf-8")
            self.assertIn('start "" "play\\build\\ChimeraWing.exe" -- --stage orbit', body)
            self.assertIn("\r\n", body, ".cmd files are CRLF")
            self.assertNotIn("\n", body.replace("\r\n", ""))
            self.assertEqual(make_shortcuts.main(["--check"], root), 0)

    def test_a_stale_or_left_over_shortcut_is_found_and_a_left_over_one_removed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = self._root(tmp, {"orbit": {"shortcut": "Play A"}})
            make_shortcuts.main([], root)
            (root / "play.cmd").write_bytes(b"@echo off\r\nrem not a shortcut\r\n")
            (root / "data/stages/orbit.json").write_text(json.dumps({"shortcut": "Play B"}), encoding="utf-8")
            self.assertEqual(sorted(make_shortcuts.differences(root)), ["left over: Play A.cmd", "missing: Play B.cmd"])
            make_shortcuts.main([], root)
            self.assertFalse((root / "Play A.cmd").exists())
            self.assertTrue((root / "play.cmd").exists(), "a .cmd it did not write is never touched")
            self.assertEqual(make_shortcuts.differences(root), [])

    def test_the_repositorys_shortcuts_match_its_stages(self) -> None:
        self.assertEqual(make_shortcuts.differences(), [])


def _line(ev: str, tick: int, **fields) -> dict:
    return {"ev": ev, "tick": tick, "time": f"2026-12-04 10:00:{tick % 60:02d}.000", **fields}


JOURNAL = [
    _line("start", 0, build={"commit": "abc1234"}, journal=3),
    _line("stage_start", 0, stage="orbit", gun_fighter="twin", gun_guardian="spread", gun_battloid="laser", boss="picket"),
    _line("kill", 100, type="fighter", by="twin"),
    _line("form", 200, form="guardian"),
    _line("hit", 300, by="aim", form="guardian", shields=2),
    _line("flag", 310),
    _line("form", 500, form="battloid"),
    _line("armor", 520, by="straight", form="battloid", plates=0),
    _line("special", 600, left=1, bullets_cleared=4, targets_hurt=2),
    _line("boss_start", 400, boss="picket"),
    _line("boss_pass", 600, boss="picket", **{"pass": 2}),
    _line("boss_part", 700, boss="picket", part="core", by="laser"),
    _line("boss_end", 700, boss="picket", ticks=400),
    _line("stage_end", 820, result="cleared", ticks=820, hits=1, kills=1, spawned=2, score=3100),
    _line("stage_start", 0, stage="orbit", gun_fighter="vulcan", gun_guardian="helix", gun_battloid="shotgun", boss="-"),
    _line("hit", 50, by="fighter", form="fighter", shields=0),
    _line("hit", 90, by="aim", form="fighter", shields=0),
    _line("stage_end", 90, result="failed", ticks=90, hits=2, kills=0, spawned=1, score=0),
    _line("stage_start", 0, stage="fixture_min", gun_fighter="twin", gun_guardian="-", gun_battloid="-"),
    _line("state", 60),
]


class JournalReader(unittest.TestCase):
    def setUp(self) -> None:
        self.flights = journal.flights(JOURNAL, "j.jsonl")
        self.sum = journal.summary(self.flights)

    def test_a_flight_runs_from_a_stage_start_to_its_stage_end(self) -> None:
        self.assertEqual([f["result"] for f in self.flights], ["cleared", "failed", "unfinished"])
        first = self.flights[0]
        self.assertEqual([first["stage"], first["guns"], first["boss"], first["build"], first["score"]],
                         ["orbit", ["twin", "spread", "laser"], "picket", "abc1234", 3100])
        self.assertEqual(first["form_ticks"], {"fighter": 200, "guardian": 300, "battloid": 320})
        self.assertEqual([first["flags"][0]["tick"], first["boss_ticks"], first["kills"]], [310, 400, {"twin": 1}])
        self.assertEqual([f["boss_passes"] for f in self.flights], [2, 0, 0], "the passes a boss was flown over in; none without a boss")
        self.assertEqual(self.flights[2]["ticks"], 60, "a flight the game was closed in ends at its last line")
        self.assertEqual(self.flights[2]["boss"], "-", "a journal from before the boss field")

    def test_the_summary_counts_and_never_estimates(self) -> None:
        s = self.sum
        self.assertEqual([s["flights"], s["cleared"], s["failed"], s["unfinished"]], [3, 1, 1, 1])
        self.assertEqual([s["ticks"], s["hits"], s["armor_hits"], s["form_changes"], s["specials"], s["flags"]], [970, 3, 1, 2, 1, 1])
        self.assertEqual(s["hit_causes"], {"aim": 2, "fighter": 1})
        self.assertEqual(s["form_ticks"], {"fighter": 350, "guardian": 300, "battloid": 320})
        self.assertEqual(s["failures"], [{"stage": "orbit", "tick": 90, "by": "aim", "form": "fighter"}])
        self.assertEqual(s["builds"], ["abc1234"])

    def test_files_are_picked_newest_all_or_by_build_and_a_cut_line_is_skipped(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "journal_1.jsonl").write_text(json.dumps(_line("start", 0, build={"commit": "old0000"})) + "\n", encoding="utf-8")
            (folder / "journal_2.jsonl").write_text("\n".join(json.dumps(e) for e in JOURNAL) + '\n{"ev": "kil', encoding="utf-8")
            self.assertEqual([p.name for p in journal.pick(folder, [], False, "")], ["journal_2.jsonl"])
            self.assertEqual(len(journal.pick(folder, [], True, "")), 2)
            self.assertEqual([p.name for p in journal.pick(folder, [], False, "OLD0000")], ["journal_1.jsonl"])
            flights, s = journal.read(journal.pick(folder, [], False, ""))
            self.assertEqual(s["flights"], 3)
            self.assertIn("3 flights, 0:16 played: 1 cleared, 1 failed, 1 unfinished", journal.as_text(flights, s))
            self.assertEqual(journal.main(["--folder", str(folder / "none")]), 1)

    def test_the_report_page_holds_the_readers_numbers(self) -> None:
        desc = build_report.description(self.flights, self.sum, ["j.jsonl"])
        cards = {c["id"]: c for c in desc["cards"]}
        self.assertIn(["Hits taken (a shield lost)", "3"], cards["R1"]["table"]["rows"])
        self.assertEqual(cards["R2"]["table"]["rows"][0], ["Fighter", "0:05", "36%"])
        self.assertEqual(cards["R4"]["table"]["rows"], [["orbit", "0:01", "aim", "fighter"]])
        self.assertEqual(len(cards["R6"]["table"]["rows"]), 3)
        self.assertFalse(any("choices" in c for c in desc["cards"]), "a report asks for no choice")
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "journal_1.jsonl").write_text("\n".join(json.dumps(e) for e in JOURNAL), encoding="utf-8")
            self.assertEqual(build_report.main(["--folder", str(folder), "--out", str(folder / "pages")]), 0)
            self.assertIn("playtest report", (folder / "pages/playtest-report/index.html").read_text(encoding="utf-8"))


class Budget(unittest.TestCase):
    RESULT = {"pass": True, "full": True, "median_ms": 0.91, "limit_ms": 2.0, "medians_ms": [0.9, 0.91, 0.93], "worst_ms": 1.9,
              "build": {"commit": "abc1234"}}

    def test_only_a_run_of_the_exported_build_can_pass(self) -> None:
        self.assertTrue(budget.line(self.RESULT, True).startswith("BUDGET: PASS median 0.910 ms of 2.0"))
        self.assertIn("build abc1234", budget.line(self.RESULT, True))
        self.assertTrue(budget.line(self.RESULT, False).startswith("BUDGET: FAIL"))
        self.assertIn("from source: not a pass", budget.line(self.RESULT, False))

    def test_a_slow_tick_or_pools_that_were_not_full_fail(self) -> None:
        self.assertTrue(budget.line({**self.RESULT, "pass": False, "median_ms": 2.4}, True).startswith("BUDGET: FAIL median 2.400"))
        self.assertIn("THE POOLS WERE NOT FULL", budget.line({**self.RESULT, "pass": False, "full": False}, True))


class Signoff(unittest.TestCase):
    def _facts(self, **changes) -> dict:
        stage = json.loads((ROOT / "data/stages/fixture_boss.json").read_text(encoding="utf-8"))
        facts = {"flown": build_signoff.flown(build_signoff.recordings("fixture_boss")),
                 "hull_guns": build_signoff.load("data/ship/hulls.json")["chimera"]["guns"],
                 "kinds": build_signoff.bullet_kinds(stage, build_signoff.load("data/enemies/patterns.json"),
                                                     build_signoff.load("data/bosses/bosses.json")),
                 "known_events": build_signoff.EVENT_NAMES.findall((ROOT / "scripts/sim/sim_events.gd").read_text(encoding="utf-8")),
                 "suite": "RESULT: PASS in 200 s", "bots": [["1", "cleared", "0:23", "2", "7 of 8"]],
                 "budget": {"pass": True, "line": "PASS: median 0.9 ms"}, "registry": (True, "stage fixture_boss: 28 assets, 0 problems"),
                 "frames": []}
        facts.update(changes)
        return facts

    def _marks(self, facts: dict) -> list[str]:
        stage = json.loads((ROOT / "data/stages/fixture_boss.json").read_text(encoding="utf-8"))
        return [row[2] for row in build_signoff.description("fixture_boss", stage, facts)["cards"][0]["table"]["rows"]]

    def test_the_recordings_of_the_boss_stage_bear_out_the_items_they_can(self) -> None:
        flown = build_signoff.flown(build_signoff.recordings("fixture_boss"))
        self.assertEqual(flown["forms"], {"fighter", "guardian", "battloid"})
        self.assertTrue({"boss_start", "boss_part", "boss_end", "stage_end"} <= flown["names"])
        self.assertTrue(any(e["boss"] == "-" for e in flown["ends"]) and any(e["boss"] == "test_boss" for e in flown["ends"]))
        marks = self._marks(self._facts())
        self.assertEqual(marks[3], "FOR YOUR PLAY (tests pass: see 4)")
        self.assertEqual([m for i, m in enumerate(marks) if i != 3], ["MET"] * 6)

    def test_an_item_is_not_met_unless_its_evidence_is_there(self) -> None:
        self.assertEqual(self._marks(self._facts(suite=""))[5], "NOT MET", "a suite that was not run is not a pass")
        self.assertEqual(self._marks(self._facts(budget={}))[5], "NOT MET", "a budget run that was skipped is not a pass")
        self.assertEqual(self._marks(self._facts(bots=[["1", "failed", "0:10", "4", "0 of 8"]]))[5], "NOT MET")
        self.assertEqual(self._marks(self._facts(registry=(False, "PROBLEM: x.png: a placeholder")))[6], "NOT MET")
        empty = build_signoff.flown({})
        marks = self._marks(self._facts(flown=empty))
        self.assertEqual([marks[0], marks[2], marks[4]], ["NOT MET"] * 3)

    def test_bullet_kinds_name_who_fires_each(self) -> None:
        kinds = self._facts()["kinds"]
        self.assertEqual(kinds["aim"][0], "fighter")
        self.assertIn("test_boss's core", kinds["straight"])

    def test_a_stage_without_a_boss_cannot_cause_boss_events(self) -> None:
        known = ["stage_start", "kill", "boss_start", "boss_end", "warn"]
        self.assertEqual(build_signoff.possible_events({"timeline": [{}]}, known), ["stage_start", "kill"])
        self.assertEqual(build_signoff.possible_events({"boss": "b", "timeline": [{"warn": 50}]}, known), known)
        passes = known + ["boss_pass"]
        self.assertEqual(build_signoff.possible_events({"boss": "test_boss", "timeline": [{"warn": 50}]}, passes), known, "a boss that holds makes no passes")
        self.assertEqual(build_signoff.possible_events({"boss": "methyl_picket", "timeline": [{"warn": 50}]}, passes), passes)

    def test_a_bot_line_becomes_a_row_and_a_failed_run_says_so(self) -> None:
        self.assertEqual(build_signoff.bot_row("BOT fixture_boss seed 3: cleared in 1314 ticks, 2 hits, 6 of 8", 3),
                         ["3", "cleared", "0:21", "2", "6 of 8"])
        self.assertEqual(build_signoff.bot_row("", 4)[1], "the run failed")

    def test_the_page_builds_and_ends_with_the_three_outcomes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(build_signoff.main(["fixture_boss", "--no-bots", "--out", tmp]), 0)
            page = (Path(tmp) / "signoff-fixture_boss/index.html").read_text(encoding="utf-8")
            for word in ("Approved", "Revise", "Left out", "NOT MET"):
                self.assertIn(word, page)
            self.assertEqual(build_signoff.main(["no_such_stage", "--no-bots", "--out", tmp]), 1)


if __name__ == "__main__":
    unittest.main()
