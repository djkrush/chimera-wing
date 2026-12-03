"""The art registry: data/art/registry.json lists every picture and sound the game loads with its status,
`placeholder` or `approved`. A sign-off build fails its check if a stage loads a placeholder.

  python tools/art/registry.py                       list every asset with its status, then the counts
  python tools/art/registry.py --status placeholder  only those
  python tools/art/registry.py --check               exit 1 if the file is malformed

The --stage check (does this stage load only approved assets?) is added in Phase D, with the rule that maps
an id in a data file to a file.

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


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="List the art registry.")
    ap.add_argument("--status", choices=STATUSES)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--file", type=Path, default=REGISTRY)
    a = ap.parse_args(argv)
    reg = load(a.file)
    bad = problems(reg)
    for line in bad:
        print("PROBLEM: " + line)
    if bad:
        return 1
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
