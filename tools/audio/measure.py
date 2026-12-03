"""Measures a song by numbers, since the one who writes it cannot hear it.

  python tools/audio/measure.py data/audio/songs/<id>.json [...]      a table every 8 bars, then PROBLEM lines
  python tools/audio/measure.py --all

For every 8 bars (16 in a song faster than 150 BPM): the level (RMS, dB) of five bands (sub 30-80 Hz, bass 80-250, low-mid 250-1000, mid 1000-4000,
high above 4000) and the peak. Then what is wrong, if anything: a song that had to be turned down to keep from
clipping, a peak that is too low, a loop whose end does not meet its start, a full section whose low end is
weaker than its middle, or 8 bars that sound the same as the 8 before. Exit 1 if any song has a problem.
"""
import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import engine
import render

BANDS = {"sub": (30, 80), "bass": (80, 250), "lowmid": (250, 1000), "mid": (1000, 4000), "high": (4000, 20000)}
BLOCK_BARS = 8
PEAK_LOW, PEAK_HIGH = 0.5, 0.95
SAME_DB = 0.5          # two blocks whose every band is within this are "the same"


def db(x: float) -> float:
    return 20 * np.log10(max(x, 1e-9))


def band_levels(x: np.ndarray) -> dict[str, float]:
    """RMS in dB of each band of a stereo stretch."""
    mono = x.mean(axis=0)
    spectrum = np.abs(np.fft.rfft(mono)) ** 2
    freqs = np.fft.rfftfreq(len(mono), 1 / engine.SR)
    return {name: db(np.sqrt(2 * spectrum[(freqs >= lo) & (freqs < hi)].sum()) / len(mono)) for name, (lo, hi) in BANDS.items()}


def measure(song: dict) -> tuple[list[dict], list[str]]:
    """(a row per 8 bars, the problems)."""
    x = render.render_song(song)
    bars = BLOCK_BARS * (2 if 15 / render.step_of(song) > 150 else 1)
    block = int(round(bars * 16 * render.step_of(song) * engine.SR))
    rows = []
    for start in range(0, x.shape[1] - block // 2, block):
        part = x[:, start:start + block]
        rows.append({"bar": start // block * bars + 1, "bars": bars, "peak": float(np.abs(part).max()), **band_levels(part)})
    bad = []
    peak = float(np.abs(x).max())
    if peak >= PEAK_HIGH - 1e-6:
        bad.append(f"peak {peak:.2f}: the song was turned down to keep from clipping; lower its level")
    elif peak < PEAK_LOW:
        bad.append(f"peak {peak:.2f} is low; raise its level (aim for 0.6 to 0.9)")
    if song["loop"]:
        seam = float(np.abs(x[:, 0] - x[:, -1]).max())
        usual = float(np.abs(np.diff(x, axis=1)).max())
        if seam > 1.5 * usual + 1e-4:
            bad.append(f"the loop's end does not meet its start (a jump of {seam:.3f})")
    loudest = max(r["sub"] for r in rows)
    for r in rows:
        if r["sub"] > loudest - 6 and max(r["sub"], r["bass"]) < r["lowmid"]:
            bad.append(f"bars {r['bar']} to {r['bar'] + r['bars'] - 1}: the low end ({max(r['sub'], r['bass']):.0f} dB) is under the low-mid ({r['lowmid']:.0f} dB)")
    for before, r in zip(rows, rows[1:]):
        if all(abs(r[k] - before[k]) < SAME_DB for k in BANDS):
            bad.append(f"bars {r['bar']} to {r['bar'] + r['bars'] - 1} measure the same as the bars before: something should arrive or leave")
    return rows, bad


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Measure a song.")
    ap.add_argument("songs", nargs="*", type=Path)
    ap.add_argument("--all", action="store_true")
    a = ap.parse_args(argv)
    paths = sorted(render.SONG_DIR.glob("*.json")) if a.all else a.songs
    if not paths:
        ap.error("give song files or --all")
    failed = 0
    for path in paths:
        try:
            song = render.load_song(path)
        except (ValueError, OSError) as e:
            print(f"Cannot measure the song: {e}")
            return 1
        rows, bad = measure(song)
        print(f"{song['id']}  ({song.get('bpm', '?')} BPM, {sum(r['bars'] for r in rows)} bars)")
        print("  bars     " + "".join(f"{k:>8}" for k in BANDS) + "    peak")
        for r in rows:
            print(f"  {r['bar']:>3}-{r['bar'] + r['bars'] - 1:<4} " + "".join(f"{r[k]:>8.1f}" for k in BANDS) + f"    {r['peak']:.2f}")
        for line in bad:
            print(f"  PROBLEM: {line}")
        failed += bool(bad)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
