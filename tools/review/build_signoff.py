"""The sign-off page of a mode's stage: the seven items of the design's section 12, each with its evidence, then
the owner's outcome (approved, revise or left out).

  python tools/review/build_signoff.py <stage id> [--suite "RESULT: PASS in ..."] [--frames a.png,b.png]
      [--no-bots] [--name signoff-<stage>]

It gathers, and invents nothing:
  1  the forms flown and the gun behind each kill, from the stage's stored recordings (test/replays/)
  2  every enemy bullet kind the stage's data uses and who fires it
  3  the stored recordings flown with the boss and without, with how each ended
  4  the frames given with --frames (make them with tools/capture.py), and the tests that walk the panels
  5  every play event name in the stage's stored event lists, against the names the game knows
  6  the full suite's result line as given with --suite; the policy bot on seeds 1 to 20 (flown now, unless
     --no-bots); the budget test's result from the exported build (play/build/budget/budget.json)
  7  `python tools/art/registry.py --stage <id> --approved-only`, as it prints
An item the evidence does not bear out is marked NOT MET; the page never says "met" on trust.
Output: tools/out/pages/<name>/index.html; the session publishes it and records his outcome in docs/decisions.md.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "tools"))
import build_page
import godot_path

REPLAYS = ROOT / "test/replays"
BUDGET = ROOT / "play/build/budget/budget.json"
FORMS = ("fighter", "guardian", "battloid")
EVENT_NAMES = re.compile(r'^\t"(\w+)": \[', re.M)
ITEMS = ("All three forms fly and fire in it, with both guns of each form selectable from the stage list",
         "It has an enemy for each enemy-bullet kind it uses",
         "It can be started with its simple boss and without",
         "The HUD, pause, defeat and clear all work",
         "Every play event the stage can cause is written",
         "The replay, bot and budget tests pass",
         "Everything it loads is approved in the registry, including the font, one song and its sound effects")


def load(path: str) -> dict:
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def recordings(stage: str, folder: Path = REPLAYS) -> dict[str, list[str]]:
    """The stage's stored event lists: recording name -> its lines."""
    out = {}
    for path in sorted(folder.glob("*.events")):
        lines = path.read_text(encoding="utf-8").splitlines()
        if lines and lines[0].split()[2:3] == [stage]:
            out[path.stem] = lines
    return out


def flown(lists: dict[str, list[str]]) -> dict:
    """What the recordings hold: forms flown, the gun behind each kill or boss part, event names, and each
    recording's boss and end."""
    forms, guns, names, ends = {"fighter"} if lists else set(), set(), set(), []
    for name, lines in lists.items():
        boss, end = "-", "no stage_end"
        for line in lines:
            parts = line.split()
            names.add(parts[1])
            if parts[1] == "stage_start":
                boss = parts[-1]
            elif parts[1] == "form":
                forms.add(parts[2])
            elif parts[1] == "kill":
                guns.add(parts[3])
            elif parts[1] == "boss_part":
                guns.add(parts[4])
            elif parts[1] == "stage_end":
                end = f"{parts[2]} at tick {parts[3]}"
        ends.append({"name": name, "boss": boss, "end": end})
    return {"forms": forms, "guns": guns, "names": names, "ends": ends}


def bullet_kinds(stage: dict, patterns: dict, bosses: dict) -> dict[str, list[str]]:
    """Every enemy bullet kind the stage's data uses -> who fires it (enemy types and boss parts)."""
    out: dict[str, list[str]] = {}
    for entry in stage.get("timeline", []):
        for bullet in patterns.get("patterns", {}).get(entry.get("pattern", ""), {}).get("bullets", []):
            who = out.setdefault(bullet["kind"], [])
            if entry["spawn"] not in who:
                who.append(entry["spawn"])
    boss = bosses.get("bosses", {}).get(stage.get("boss", ""), {})
    for part_id, part in boss.get("parts", {}).items():
        for step in bosses.get("programs", {}).get(part.get("program", ""), {}).get("steps", []):
            who = out.setdefault(step["kind"], [])
            label = f"{stage['boss']}'s {part_id}"
            if label not in who:
                who.append(label)
    return out


def boss_of(stage: dict) -> dict:
    """The stage's boss as data; empty for a stage with none."""
    bosses = json.loads((ROOT / "data/bosses/bosses.json").read_text(encoding="utf-8"))["bosses"]
    return bosses.get(stage.get("boss", ""), {})


def possible_events(stage: dict, known: list[str]) -> list[str]:
    """The event names this stage can cause: all the game knows, less the boss's for a stage with none, a new
    pass's for a boss that is not flown over, `warn` for a stage that warns of nothing, and a bonus's for a stage
    whose groups pay none."""
    out = []
    for name in known:
        if name.startswith("boss_") and not stage.get("boss"):
            continue
        if name == "boss_pass" and "pass" not in boss_of(stage):
            continue
        if name == "warn" and not any("warn" in e for e in stage.get("timeline", [])):
            continue
        bonuses = [e["bonus"] for e in stage.get("timeline", []) if "bonus" in e]
        if name == "bonus" and not bonuses:
            continue
        if name in ("drop", "pickup") and not any("drop" in b for b in bonuses):
            continue
        out.append(name)
    return out


def bot_table(stage: str, seeds: int = 20) -> list[list[str]]:
    """The policy bot on seeds 1 to N, flown now: [seed, result, time, hits, shot down]."""
    rows, out_dir = [], ROOT / "tools/out/signoff_bot"
    for seed in range(1, seeds + 1):
        done = subprocess.run([godot_path.find(), "--headless", "--path", str(ROOT), "-s", "tools/bot_run.gd", "--", "--stage", stage,
                               "--seed", str(seed), "--out", str(out_dir)], capture_output=True, text=True, encoding="utf-8", errors="replace")
        rows.append(bot_row(next((l for l in done.stdout.splitlines() if l.startswith("BOT ")), ""), seed))
    return rows


def bot_row(line: str, seed: int) -> list[str]:
    m = re.match(r"BOT \S+ seed \d+: (\w+) in (\d+) ticks, (\d+) hits, (\d+) of (\d+)", line)
    if not m:
        return [str(seed), "the run failed", "-", "-", "-"]
    ticks = int(m.group(2))
    return [str(seed), m.group(1), f"{ticks // 3600}:{ticks // 60 % 60:02d}", m.group(3), f"{m.group(4)} of {m.group(5)}"]


def registry_check(stage: str) -> tuple[bool, str]:
    done = subprocess.run([sys.executable, str(ROOT / "tools/art/registry.py"), "--stage", stage, "--approved-only"],
                          capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=ROOT)
    return done.returncode == 0, (done.stdout + done.stderr).strip()


def mark(ok: bool) -> str:
    return "MET" if ok else "NOT MET"


def description(stage_id: str, stage: dict, facts: dict) -> dict:
    """The page as a description for build_page. `facts`: flown, hull_guns, kinds, known_events, suite, bots,
    budget, registry (ok, text), frames."""
    f = facts["flown"]
    all_guns = [g for form in FORMS for g in facts["hull_guns"].get(form, [])]
    one = set(FORMS) <= f["forms"] and set(all_guns) <= f["guns"]
    kinds = facts["kinds"]
    with_boss = [e for e in f["ends"] if e["boss"] != "-" and e["end"].startswith("cleared")]
    without = [e for e in f["ends"] if e["boss"] == "-" and e["end"].startswith("cleared")]
    three = bool(stage.get("boss")) and bool(with_boss) and bool(without)
    possible = possible_events(stage, facts["known_events"])
    unseen = [n for n in possible if n not in f["names"]]
    suite_ok = facts["suite"].startswith("RESULT: PASS")
    bots = facts["bots"]
    cleared = sum(r[1] == "cleared" for r in bots)
    budget = facts["budget"]
    budget_ok = bool(budget.get("pass"))
    six = suite_ok and budget_ok and 0 < cleared
    reg_ok, reg_text = facts["registry"]
    met = [one, bool(kinds) and all(kinds.values()), three, None, not unseen, six, reg_ok]
    cards = [
        {"id": "0", "heading": f"The sign-off list for {stage.get('name', stage_id)}",
         "text": "Each item of the design's section 12, with what the evidence below shows. Item 4 is yours to judge by playing; "
                 "its tests and frames are under it.",
         "table": {"columns": ["#", "Item", "Evidence says"],
                   "rows": [[str(i + 1), ITEMS[i], "FOR YOUR PLAY (tests pass: see 4)" if met[i] is None else mark(met[i])] for i in range(7)]}},
        {"id": "1", "heading": "1. The forms and the guns",
         "text": "From the stage's stored recordings (the policy bot's flights, replayed by the tests). Both guns of each form are "
                 "chosen on the stage list: see the frames.",
         "table": {"columns": ["What", "In a stored recording"],
                   "rows": [[f"Flown as {form.capitalize()}", "yes" if form in f["forms"] else "NO"] for form in FORMS]
                   + [[f"A kill or a boss part by the {g}", "yes" if g in f["guns"] else "NO"] for g in all_guns]}},
        {"id": "2", "heading": "2. An enemy for each enemy-bullet kind",
         "table": {"columns": ["Bullet kind", "Fired by"], "rows": [[k, ", ".join(v) or "NOBODY"] for k, v in sorted(kinds.items())]}},
        {"id": "3", "heading": "3. With its boss and without",
         "text": "" if stage.get("boss") else "This stage names no boss, so this item cannot be met on it. A boss kept on a stage of "
                                                     "its own is flown from that stage's shortcut.",
         "table": {"columns": ["Stored recording", "Boss", "How it ended"], "rows": [[e["name"], e["boss"], e["end"]] for e in f["ends"]]}},
        {"id": "4", "heading": "4. The HUD, pause, defeat and clear",
         "text": "Tests: test/integration/test_stage_with_drawing.gd walks pause and resume, defeat to the FAILED panel and its "
                 "choices, clear to the CLEAR panel, and the boss's bar and name; test/unit/test_hud.gd holds the layout and every "
                 "line; test/unit/test_stage_list.gd the list. They are part of the suite in item 6. How it reads in play is yours."},
        {"id": "5", "heading": "5. Every play event the stage can cause is written",
         "text": ("Every one appears in a stored event list." if not unseen else "NOT in any stored event list: " + ", ".join(unseen) + ".")
                 + " The journal writes each event with its named fields (test/unit/test_play_journal.gd).",
         "table": {"columns": ["Event", "In a stored event list"], "rows": [[n, "yes" if n in f["names"] else "NO"] for n in possible]}},
        {"id": "6", "heading": "6. The replay, bot and budget tests",
         "text": f"The full suite: {facts['suite'] or 'not run for this page'}\n\n"
                 f"The budget test, in the exported game: {budget.get('line', 'not run: no result file from the build')}\n\n"
                 f"The policy bot on seeds 1 to {len(bots)}: cleared {cleared}. These numbers describe the bot as much as the stage; "
                 "the test fails only if it clears none, or clears all with no shields.",
         "table": {"columns": ["Seed", "Result", "Time", "Hits", "Shot down"], "rows": bots}},
        {"id": "7", "heading": "7. Everything it loads is approved",
         "text": mark(reg_ok) + ". What the registry check printed:\n\n" + "\n\n".join(reg_text.splitlines()[-40:])},
    ]
    if facts["frames"]:
        cards.insert(1, {"id": "F", "heading": "Frames from the stage", "images": facts["frames"]})
    cards.append({"id": "OUTCOME", "heading": "Your outcome",
                  "text": "Approved, revise (with your notes) or left out. An approval is provisional until the mode has been played "
                          "inside a real Earth mission.",
                  "choices": ["Approved", "Revise", "Left out"]})
    return {"title": f"Chimera Wing: sign-off of {stage.get('name', stage_id)}",
            "intro": "The stage is ready for your sign-off when all seven items are met. Play the build first; this page is the "
                     "evidence, gathered by tools/review/build_signoff.py from the recordings, the data and the tests.",
            "cards": cards}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Build a stage's sign-off page.")
    ap.add_argument("stage")
    ap.add_argument("--suite", default="")
    ap.add_argument("--frames", default="")
    ap.add_argument("--no-bots", action="store_true")
    ap.add_argument("--name")
    ap.add_argument("--out", type=Path, default=build_page.PAGES)
    a = ap.parse_args(argv)
    stage_file = ROOT / "data/stages" / f"{a.stage}.json"
    if not stage_file.is_file():
        print(f"No stage {a.stage}")
        return 1
    stage = json.loads(stage_file.read_text(encoding="utf-8"))
    budget = json.loads(BUDGET.read_text(encoding="utf-8")) if BUDGET.is_file() else {}
    if budget:
        budget["line"] = (f"{'PASS' if budget.get('pass') else 'FAIL'}: median {budget.get('median_ms', 0):.3f} ms of "
                          f"{budget.get('limit_ms', 2.0):.1f}, build {(budget.get('build') or {}).get('commit', '?')}")
    frames = [{"path": str(Path(p).resolve()), "caption": Path(p).stem} for p in a.frames.split(",") if p]
    facts = {"flown": flown(recordings(a.stage)), "hull_guns": load("data/ship/hulls.json")["chimera"]["guns"],
             "kinds": bullet_kinds(stage, load("data/enemies/patterns.json"), load("data/bosses/bosses.json")),
             "known_events": EVENT_NAMES.findall((ROOT / "scripts/sim/sim_events.gd").read_text(encoding="utf-8")),
             "suite": a.suite, "bots": [] if a.no_bots else bot_table(a.stage), "budget": budget,
             "registry": registry_check(a.stage), "frames": frames}
    try:
        page = build_page.build(description(a.stage, stage, facts), ROOT)
    except build_page.PageError as e:
        print(f"Cannot build the page: {e}")
        return 1
    target = a.out / (a.name or f"signoff-{a.stage}") / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(page.encode("utf-8"))
    print(f"{target} ({len(page) // 1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
