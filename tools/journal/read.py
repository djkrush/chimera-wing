"""The journal reader: a playtest's journal files as numbers, for the playtest report and for answering
"what happened at the F near the second boss".

  python tools/journal/read.py                    the newest journal file in play/build/journal/
  python tools/journal/read.py --all              every journal file there, together
  python tools/journal/read.py --build 40c13cd    every file written by that build
  python tools/journal/read.py <file> [<file>]    the named files
      [--json]                                    the numbers as JSON instead of text

A journal is one JSON object a line: clock time, tick, the event's name (`ev`) and its fields. Every number here
is counted from those lines; nothing is estimated. A flight is the lines from a `stage_start` to the next
`stage_end` (or to where the file stops: the game was closed in flight).
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FOLDER = ROOT / "play/build/journal"
FORMS = ("fighter", "guardian", "battloid")


def lines_of(path: Path) -> list[dict]:
    out = []
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            entry = json.loads(raw)
        except json.JSONDecodeError:
            continue     # a line cut short when the game was closed
        if isinstance(entry, dict) and "ev" in entry:
            out.append(entry)
    return out


def flights(entries: list[dict], source: str = "") -> list[dict]:
    """Each flight in a file's lines, with what happened in it."""
    out, cur, build = [], None, {}
    for e in entries:
        ev = e["ev"]
        if ev == "start":
            build = e.get("build", {}) or {}
        elif ev == "stage_start":
            cur = {"file": source, "build": build.get("commit", ""), "started": e.get("time", ""), "stage": e.get("stage", ""),
                   "guns": [e.get("gun_fighter", "-"), e.get("gun_guardian", "-"), e.get("gun_battloid", "-")],
                   "boss": e.get("boss", "-"), "result": "unfinished", "ticks": 0, "hits": [], "armor": [], "kills": {},
                   "forms": [], "form_ticks": dict.fromkeys(FORMS, 0), "specials": [], "flags": [], "boss_parts": [],
                   "boss_ticks": None, "boss_passes": 0, "spawned": 0, "killed": 0, "score": None, "_form": "fighter", "_at": 0}
            out.append(cur)
        elif cur is None:
            continue
        else:
            tick = int(e.get("tick", 0))
            cur["ticks"] = max(cur["ticks"], tick)
            if ev == "form":
                cur["form_ticks"][cur["_form"]] = cur["form_ticks"].get(cur["_form"], 0) + tick - cur["_at"]
                cur["_form"], cur["_at"] = e.get("form", ""), tick
                cur["forms"].append({"tick": tick, "form": e.get("form", "")})
            elif ev == "hit":
                cur["hits"].append({"tick": tick, "by": e.get("by", ""), "form": e.get("form", ""), "shields": e.get("shields")})
            elif ev == "armor":
                cur["armor"].append({"tick": tick, "by": e.get("by", "")})
            elif ev == "kill":
                by = e.get("by", "")
                cur["kills"][by] = cur["kills"].get(by, 0) + 1
            elif ev == "special":
                cur["specials"].append(tick)
            elif ev == "flag":
                cur["flags"].append({"tick": tick, "time": e.get("time", "")})
            elif ev == "boss_part":
                cur["boss_parts"].append({"tick": tick, "part": e.get("part", ""), "by": e.get("by", "")})
            elif ev == "boss_start":
                cur["boss_passes"] = 1
            elif ev == "boss_pass":
                cur["boss_passes"] = int(e.get("pass", 1))
            elif ev == "boss_end":
                cur["boss_ticks"] = int(e.get("ticks", 0))
            elif ev == "stage_end":
                cur["result"] = e.get("result", "")
                cur["ticks"] = int(e.get("ticks", tick))
                cur["spawned"], cur["killed"], cur["score"] = int(e.get("spawned", 0)), int(e.get("kills", 0)), e.get("score")
                _close(cur)
                cur = None
    for flight in out:
        if "_form" in flight:
            _close(flight)
    return out


def _close(flight: dict) -> None:
    flight["form_ticks"][flight["_form"]] = flight["form_ticks"].get(flight["_form"], 0) + flight["ticks"] - flight["_at"]
    del flight["_form"], flight["_at"]


def summary(all_flights: list[dict]) -> dict:
    """The report's numbers over a set of flights."""
    ticks = sum(f["ticks"] for f in all_flights)
    causes: dict[str, int] = {}
    for f in all_flights:
        for hit in f["hits"]:
            causes[hit["by"]] = causes.get(hit["by"], 0) + 1
    failures = [{"stage": f["stage"], "tick": f["ticks"], "by": f["hits"][-1]["by"] if f["hits"] else "?",
                 "form": f["hits"][-1]["form"] if f["hits"] else "?"} for f in all_flights if f["result"] == "failed"]
    kills: dict[str, int] = {}
    for f in all_flights:
        for by, n in f["kills"].items():
            kills[by] = kills.get(by, 0) + n
    return {"flights": len(all_flights), "ticks": ticks, "seconds": round(ticks / 60),
            "cleared": sum(f["result"] == "cleared" for f in all_flights), "failed": len(failures),
            "unfinished": sum(f["result"] == "unfinished" for f in all_flights),
            "hits": sum(len(f["hits"]) for f in all_flights), "hit_causes": causes,
            "armor_hits": sum(len(f["armor"]) for f in all_flights),
            "form_ticks": {form: sum(f["form_ticks"].get(form, 0) for f in all_flights) for form in FORMS},
            "form_changes": sum(len(f["forms"]) for f in all_flights),
            "specials": sum(len(f["specials"]) for f in all_flights), "kills_by": kills,
            "flags": sum(len(f["flags"]) for f in all_flights), "failures": failures,
            "builds": sorted({f["build"] for f in all_flights if f["build"]})}


def clock(ticks: int) -> str:
    return f"{ticks // 3600}:{ticks // 60 % 60:02d}"


def pick(folder: Path, files: list[Path], everything: bool, build: str) -> list[Path]:
    if files:
        return files
    found = sorted(folder.glob("*.jsonl"))
    if build:
        return [p for p in found if any(e["ev"] == "start" and str((e.get("build") or {}).get("commit", "")).lower() == build.lower()
                                        for e in lines_of(p)[:1])]
    return found if everything else found[-1:]


def read(paths: list[Path]) -> tuple[list[dict], dict]:
    all_flights = [f for p in paths for f in flights(lines_of(p), p.name)]
    return all_flights, summary(all_flights)


def as_text(all_flights: list[dict], s: dict) -> str:
    out = [f"{s['flights']} flights, {clock(s['ticks'])} played: {s['cleared']} cleared, {s['failed']} failed, {s['unfinished']} unfinished"
           + (f"; build {', '.join(s['builds'])}" if s["builds"] else ""),
           f"hits taken {s['hits']} ({', '.join(f'{k} {v}' for k, v in sorted(s['hit_causes'].items())) or 'none'}); plate hits {s['armor_hits']}",
           "time in each form: " + ", ".join(f"{form} {clock(t)}" for form, t in s["form_ticks"].items())
           + f"; {s['form_changes']} changes; special used {s['specials']} times; {s['flags']} flags"]
    for i, f in enumerate(all_flights, 1):
        out.append(f"  {i}. {f['started']} {f['stage']} [{' '.join(f['guns'])}] boss {f['boss']}: {f['result']} at {clock(f['ticks'])}, "
                   f"{len(f['hits'])} hits, {f['killed']} of {f['spawned']}"
                   + "".join(f"; F at {clock(g['tick'])} (tick {g['tick']})" for g in f["flags"]))
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Read play journals.")
    ap.add_argument("files", nargs="*", type=Path)
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--build", default="")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--folder", type=Path, default=FOLDER)
    a = ap.parse_args(argv)
    paths = pick(a.folder, a.files, a.all, a.build)
    if not paths:
        print(f"No journal files in {a.folder}")
        return 1
    all_flights, s = read(paths)
    print(json.dumps({"summary": s, "flights": all_flights}, indent=1) if a.json else as_text(all_flights, s))
    return 0


if __name__ == "__main__":
    sys.exit(main())
