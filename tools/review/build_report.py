"""The playtest report page: what a playtest's journal says, as a page for the owner.

  python tools/review/build_report.py                  the newest journal file
  python tools/review/build_report.py --all            every journal file in play/build/journal/
  python tools/review/build_report.py --build 40c13cd  every file written by that build
  python tools/review/build_report.py <file> [...]     the named files
      [--name playtest-report]

Every number is read from the journal by tools/journal/read.py; none is estimated. Writes
tools/out/pages/<name>/index.html through the approval-page builder (the page has no choices: it is a report).
The session publishes it as a private artifact and gives the owner the link (skill `playtest-report`).
"""
import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "tools/journal"))
import build_page
import read as journal


def percent(part: int, whole: int) -> str:
    return f"{round(part * 100 / whole)}%" if whole else "-"


def description(flights: list[dict], s: dict, files: list[str]) -> dict:
    """The page as a description for build_page."""
    c = journal.clock
    total_form = sum(s["form_ticks"].values())
    cards = [
        {"id": "R1", "heading": "The playtest in numbers",
         "table": {"columns": ["What", "Number"], "rows": [
             ["Time played (in flight; pauses and menus are not counted)", c(s["ticks"])],
             ["Flights", f"{s['flights']}: {s['cleared']} cleared, {s['failed']} failed, {s['unfinished']} left unfinished"],
             ["Hits taken (a shield lost)", str(s["hits"])],
             ["Hits the Battloid's plate took", str(s["armor_hits"])],
             ["Changes of form", str(s["form_changes"])],
             ["Special used", f"{s['specials']} times"],
             ["Moments flagged with F", str(s["flags"])],
             ["Builds", ", ".join(s["builds"]) or "-"]]}},
        {"id": "R2", "heading": "Time in each form",
         "table": {"columns": ["Form", "Time", "Share"], "rows": [
             [form.capitalize(), c(t), percent(t, total_form)] for form, t in s["form_ticks"].items()]}},
        {"id": "R3", "heading": "What hit the ship",
         "text": "" if s["hit_causes"] else "Nothing hit the ship.",
         "table": {"columns": ["Cause (a bullet kind or an enemy that rammed)", "Hits"],
                   "rows": [[k, str(v)] for k, v in sorted(s["hit_causes"].items(), key=lambda kv: -kv[1])]}},
        {"id": "R4", "heading": "Failures and their causes",
         "text": "" if s["failures"] else "No flight failed.",
         "table": {"columns": ["Stage", "When", "Last hit by", "In form"],
                   "rows": [[f["stage"], c(f["tick"]), f["by"], f["form"]] for f in s["failures"]]}},
        {"id": "R5", "heading": "Kills by gun",
         "table": {"columns": ["Gun (ram: the ship's own body; special: the bomb)", "Kills"],
                   "rows": [[k, str(v)] for k, v in sorted(s["kills_by"].items(), key=lambda kv: -kv[1])]}},
        {"id": "R6", "heading": "Every flight",
         "table": {"columns": ["#", "Started", "Stage", "Guns", "Boss", "Passes", "Result", "Time", "Hits", "Shot down", "Flags (F)"],
                   "rows": [[str(i), f["started"][:19], f["stage"], " ".join(f["guns"]), f["boss"], str(f["boss_passes"]) if f["boss_passes"] else "-", f["result"], c(f["ticks"]),
                             str(len(f["hits"])), f"{f['killed']} of {f['spawned']}" if f["result"] != "unfinished" else "-",
                             ", ".join(c(g["tick"]) for g in f["flags"]) or "-"] for i, f in enumerate(flights, 1)]}},
    ]
    return {"title": "Chimera Wing: playtest report",
            "intro": f"Read from {len(files)} journal file(s): {', '.join(files)}.\n\nEvery number is counted from the play journal the "
                     "build wrote; nothing is estimated. Times are flight time at 60 ticks a second.",
            "cards": cards}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Build the playtest report page.")
    ap.add_argument("files", nargs="*", type=Path)
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--build", default="")
    ap.add_argument("--name", default="playtest-report")
    ap.add_argument("--folder", type=Path, default=journal.FOLDER)
    ap.add_argument("--out", type=Path, default=build_page.PAGES)
    a = ap.parse_args(argv)
    paths = journal.pick(a.folder, a.files, a.all, a.build)
    if not paths:
        print(f"No journal files in {a.folder}")
        return 1
    flights, s = journal.read(paths)
    page = build_page.build(description(flights, s, [p.name for p in paths]), ROOT)
    target = a.out / a.name / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(page.encode("utf-8"))
    print(f"{target} ({len(page) // 1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
