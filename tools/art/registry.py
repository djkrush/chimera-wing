"""The art registry: data/art/registry.json lists every picture and sound the game loads with its status,
`placeholder` or `approved`. A sign-off build fails its check if a stage loads a placeholder.

  python tools/art/registry.py                       list every asset with its status, then the counts
  python tools/art/registry.py --status placeholder  only those
  python tools/art/registry.py --check               exit 1 if the file is malformed

  python tools/art/registry.py --stage fixture_min   what that stage loads, each with its status; exit 1 if a
                                                     file is missing from the registry or from disk
  python tools/art/registry.py --stage fixture_min --approved-only   a sign-off: also exit 1 on any placeholder

What a stage loads is decided by one table, data/art/asset_map.json, which the game reads too
(scripts/logic/asset_map.gd, the same rule): the hull's pictures in every form it has a gun for, in the stage's
mode; every enemy in its timeline; the font sheet; the hull's gun sounds; every event sound; its song and
backdrop if it names them.

File shape: { "version": 1, "assets": { "<path from the repository root>": { "status": "...", "note": "..." } } }
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REGISTRY = ROOT / "data/art/registry.json"
STATUSES = ("placeholder", "approved")


def load(path: Path = REGISTRY) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def problems(reg: dict) -> list[str]:
    """What is wrong with a registry, as sentences; [] when it is sound."""
    out = []
    if reg.get("version") != 1:
        out.append("version must be 1")
    assets = reg.get("assets")
    if not isinstance(assets, dict):
        return out + ["assets must be an object of path: entry"]
    for path, entry in assets.items():
        if "\\" in path or path.startswith("/"):
            out.append(f"{path}: paths are from the repository root, with forward slashes")
        if not isinstance(entry, dict) or entry.get("status") not in STATUSES:
            out.append(f"{path}: status must be one of {', '.join(STATUSES)}")
    return out


def listing(reg: dict, status: str | None = None) -> list[tuple[str, str]]:
    """(path, status) in path order, all or only one status."""
    return [(p, e["status"]) for p, e in sorted(reg["assets"].items()) if status in (None, e["status"])]


def counts(reg: dict) -> dict[str, int]:
    return {s: sum(1 for e in reg["assets"].values() if e["status"] == s) for s in STATUSES}


def _add(found: set, value) -> None:
    if isinstance(value, str) and value:
        found.add(value)
    elif isinstance(value, list):
        for item in value:
            _add(found, item)
    elif isinstance(value, dict):
        for item in value.values():
            _add(found, item)


def stage_assets(stage_id: str, hull: str = "chimera", root: Path = ROOT) -> list[str]:
    """Every file a stage loads with this hull, from the repository root, sorted. The rule of
    scripts/logic/asset_map.gd, from the same table."""
    def read(rel: str) -> dict:
        return json.loads((root / rel).read_text(encoding="utf-8"))
    table, stage, guns = read("data/art/asset_map.json"), read(f"data/stages/{stage_id}.json"), read("data/ship/hulls.json")[hull]["guns"]
    mode, found = stage["mode"], set()
    for form in ("fighter", "guardian", "battloid"):
        if guns.get(form):
            _add(found, table.get("ship", {}).get(hull, {}).get(form, {}).get(mode, {}))
            for gun in guns[form]:
                _add(found, table.get("gun_sound", {}).get(gun, ""))
    for entry in stage.get("timeline", []):
        for kind in (entry.get("spawn", ""), entry.get("launch", {}).get("spawn", "")):
            _add(found, table.get("enemy", {}).get(kind, {}).get(mode, []))
            _add(found, table.get("enemy_bank", {}).get(kind, {}).get(mode, {}))
    _add(found, table.get("boss", {}).get(stage.get("boss", ""), {}))
    _add(found, table.get("effect", {}))
    _add(found, table.get("effect_" + mode, {}))     # effects only this mode's stages draw (side view's flak shell)
    bosses = json.loads((ROOT / "data/bosses/bosses.json").read_text(encoding="utf-8")).get("bosses", {})
    for part in bosses.get(stage.get("boss", ""), {}).get("parts", {}).values():     # the planes a boss's lift sends
        _add(found, table.get("enemy", {}).get(part.get("launch", {}).get("spawn", ""), {}).get(mode, []))
        _add(found, table.get("enemy_bank", {}).get(part.get("launch", {}).get("spawn", ""), {}).get(mode, {}))
    if table.get("font"):
        _add(found, read(table["font"]).get("image", ""))
    _add(found, table.get("event_sound", {}))
    for kind in ("song", "backdrop"):
        if kind in stage:
            _add(found, table.get(kind, {}).get(stage[kind], ""))
    backdrop_file = table.get("backdrop", {}).get(stage.get("backdrop", ""), "")
    if backdrop_file:      # a backdrop's own pictures: each picture layer's file and the ground's
        backdrop = read(backdrop_file)
        for layer in backdrop.get("layers", []):
            _add(found, layer.get("file", ""))
            _add(found, layer.get("files", []))
        _add(found, backdrop.get("ground", {}).get("file", ""))
    return sorted(found)


def stage_report(stage_id: str, reg: dict, approved_only: bool = False, root: Path = ROOT) -> tuple[list[str], list[str]]:
    """(lines to print, problems) for a stage's assets."""
    lines, bad = [], []
    for path in stage_assets(stage_id, root=root):
        status = reg["assets"].get(path, {}).get("status")
        lines.append(f"{status or 'UNREGISTERED':<12}{path}")
        if status is None:
            bad.append(f"{path}: not in the registry")
        elif approved_only and status != "approved":
            bad.append(f"{path}: a placeholder")
        if not (root / path).is_file():
            bad.append(f"{path}: no such file")
    return lines, bad


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="List the art registry.")
    ap.add_argument("--status", choices=STATUSES)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--file", type=Path, default=REGISTRY)
    ap.add_argument("--stage", help="list what this stage loads")
    ap.add_argument("--approved-only", action="store_true", help="with --stage: fail on any placeholder (a sign-off)")
    a = ap.parse_args(argv)
    reg = load(a.file)
    bad = problems(reg)
    for line in bad:
        print("PROBLEM: " + line)
    if bad:
        return 1
    if a.stage:
        lines, wrong = stage_report(a.stage, reg, a.approved_only)
        print("\n".join(lines))
        for line in wrong:
            print("PROBLEM: " + line)
        print(f"stage {a.stage}: {len(lines)} assets, {len(wrong)} problems")
        return 1 if wrong else 0
    if a.check:
        print("registry OK")
        return 0
    for path, status in listing(reg, a.status):
        print(f"{status:<12}{path}")
    c = counts(reg)
    print(f"{sum(c.values())} assets: {c['approved']} approved, {c['placeholder']} placeholder")
    return 0


if __name__ == "__main__":
    sys.exit(main())
