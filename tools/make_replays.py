"""Re-makes the recordings the tests use, with one command.

  python tools/make_replays.py            every stored recording: the policy bot on each stage, seed and guns in REPLAYS
  python tools/make_replays.py --check    exit 1 if a fresh run differs from what is stored (nothing is written)

Each recording is test/replays/<stage>_seed<n>.rec (with _<gun>_<gun>_<gun> after it when the guns are not each
form's first) and its expected event list, .events, beside it. The policy
bot flies with the seed as both the play random source's and its own. After a deliberate rule change, run this
and read the diff of the .events files before committing it. A Godot upgrade is a commit of its own that holds
only re-made recordings.
"""
import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import godot_path

# (stage, seed, guns): guns is "" for each form's first gun, or "<fighter's>,<guardian's>,<battloid's>"; with
# NO_BOSS as a last word ("noboss" alone, or after the guns and a comma) a stage with a boss is flown without it.
SECOND_GUNS = "vulcan,helix,shotgun"
NO_BOSS = "noboss"
REPLAYS: tuple[tuple[str, int, str], ...] = (tuple((stage, seed, "") for stage in ("fixture_min", "fixture_ship", "fixture_boss") for seed in (1, 2, 3))
                                             + tuple(("fixture_ship", seed, SECOND_GUNS) for seed in (1, 2, 3))
                                             + (("fixture_boss", 1, SECOND_GUNS), ("fixture_boss", 1, NO_BOSS))
                                             + tuple(("orbit_patrol", seed, "") for seed in (1, 4, 5))  # the bot beats the boss on 4 and 5, not on 2 or 3
                                             + (("orbit_patrol", 1, SECOND_GUNS), ("orbit_patrol", 1, NO_BOSS))
                                             + tuple(("fixture_side", seed, "") for seed in (1, 2, 3)) + (("fixture_side", 1, SECOND_GUNS),)
                                             + tuple(("boss_histone_bunker", seed, "") for seed in (1, 2))
                                             + tuple(("surface_strike", seed, "") for seed in (9, 15))  # two of the seeds the bot clears it on; on 15 it also takes a pickup
                                             + (("surface_strike", 1, SECOND_GUNS), ("surface_strike", 9, NO_BOSS))
                                             + tuple(("boss_methyl_picket", seed, "") for seed in (1, 2)))
STORE = ROOT / "test/replays"


def name(stage: str, seed: int, guns: str = "") -> str:
    return f"{stage}_seed{seed}" + ("_" + guns.replace(",", "_") if guns else "")


def command(godot: str, stage: str, seed: int, out: Path, guns: str = "") -> list[str]:
    words = [w for w in guns.split(",") if w]
    picked = ",".join(w for w in words if w != NO_BOSS)
    return ([godot, "--headless", "--path", str(ROOT), "-s", "tools/bot_run.gd", "--", "--stage", stage, "--seed", str(seed),
             "--out", str(out), "--name", name(stage, seed, guns)] + (["--guns", picked] if picked else [])
            + (["--boss", "off"] if NO_BOSS in words else []))


def fly(stage: str, seed: int, out: Path, guns: str = "") -> str:
    """Runs the bot; returns its result line, or raises with Godot's output."""
    done = subprocess.run(command(godot_path.find(), stage, seed, out, guns), capture_output=True, text=True, encoding="utf-8", errors="replace")
    lines = [line for line in done.stdout.splitlines() if line.startswith("BOT ")]
    if done.returncode != 0 or not lines or not (out / (name(stage, seed, guns) + ".events")).is_file():
        raise RuntimeError(f"the bot run for {stage} seed {seed} {guns} failed:\n{(done.stdout + done.stderr)[-2000:]}")
    return lines[-1]


def differing(fresh: Path, stored: Path = STORE) -> list[str]:
    """The file names that differ between a fresh run's folder and the stored recordings."""
    out = []
    for stage, seed, guns in REPLAYS:
        for ext in (".rec", ".events"):
            file = name(stage, seed, guns) + ext
            if not (stored / file).is_file() or (stored / file).read_bytes() != (fresh / file).read_bytes():
                out.append(file)
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Re-make the stored recordings.")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    with tempfile.TemporaryDirectory() as tmp:
        fresh = Path(tmp)
        for stage, seed, guns in REPLAYS:
            print(fly(stage, seed, fresh, guns), flush=True)
        changed = differing(fresh)
        if a.check:
            print("stored recordings match" if not changed else "differ: " + ", ".join(changed))
            return 1 if changed else 0
        STORE.mkdir(parents=True, exist_ok=True)
        for file in changed:
            (STORE / file).write_bytes((fresh / file).read_bytes())
    print(f"{len(changed)} files written to test/replays/" if changed else "nothing changed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
