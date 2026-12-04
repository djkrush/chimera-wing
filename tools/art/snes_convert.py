"""The converter: takes any picture to the game's rules, and checks that a picture keeps them.

  python tools/art/snes_convert.py <in.png> <out.png> [--to WxH] [--ramps N] [--outline]
  python tools/art/snes_convert.py --check <png> [<png> ...]      exit 1 if any picture breaks a rule

The rules (CLAUDE.md "Hard numbers"): colors are 15-bit, shading is in 5-step ramps, and a pixel is solid or
absent. The steps, in order (docs/designs/phase-c.md section 3):
  1. --to WxH   reduce by averaging whole blocks of pixels; the source must be a whole multiple of the target
  2. alpha      under 128 is removed, the rest is made solid
  3. 15-bit     each channel rounded to 32 levels, the browser game's own rounding
  4. ramps      the picture's main colors are found (at most N, 4 unless given), a 5-step ramp is built for
                each from its own pixels, and every pixel takes the nearest step of its own ramp; skipped when
                the picture already has no more than 5 x N colors
  5. --outline  a one-pixel dark outline, tinted by the ramp beside it (the picture grows by 2 each way)
The same picture always gives the same result.
"""
import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image

STEPS = 5
DEFAULT_RAMPS = 4
MAX_RAMPS = 6
ALPHA_CUT = 128
FAMILY_GAP = 40.0        # a new main color must be at least this far, in tint, from the ones found
ROUNDS = 10
SURE_LEVEL = 48          # a pixel can found a main color if its strongest channel is at least this


class ConvertError(ValueError):
    """A picture or a request the converter cannot work with; the message says what to fix."""


def load(path: Path) -> np.ndarray:
    """A picture as height x width x 4 whole numbers (red, green, blue, alpha)."""
    with Image.open(path) as im:
        return np.array(im.convert("RGBA"), dtype=np.uint8)


def save(pixels: np.ndarray, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(pixels, "RGBA").save(path, optimize=False)


def to15(values: np.ndarray) -> np.ndarray:
    """Color channels rounded to 15-bit, shown as 0 to 255 (half rounds up, as JavaScript's Math.round does)."""
    v = np.asarray(values, dtype=np.float64)
    return np.floor(np.floor(v * 31.0 / 255.0 + 0.5) * 255.0 / 31.0 + 0.5).astype(np.uint8)


def reduce(pixels: np.ndarray, width: int, height: int) -> np.ndarray:
    """Step 1: every block of pixels becomes one, its color the alpha-weighted mean, its alpha the mean."""
    h, w = pixels.shape[:2]
    if width <= 0 or height <= 0 or w % width or h % height or w // width != h // height:
        raise ConvertError(f"a {w} x {h} picture cannot be reduced to {width} x {height}: use a whole multiple")
    k = w // width
    blocks = pixels.astype(np.float64).reshape(height, k, width, k, 4).transpose(0, 2, 1, 3, 4).reshape(height, width, k * k, 4)
    alpha = blocks[..., 3]
    weight = alpha.sum(axis=2)
    color = (blocks[..., :3] * alpha[..., None]).sum(axis=2) / np.maximum(weight, 1.0)[..., None]
    out = np.zeros((height, width, 4), dtype=np.uint8)
    out[..., :3] = np.floor(color + 0.5)
    out[..., 3] = np.floor(alpha.mean(axis=2) + 0.5)
    return out


def harden(pixels: np.ndarray) -> np.ndarray:
    """Steps 2 and 3: solid or absent, and 15-bit."""
    out = np.zeros_like(pixels)
    solid = pixels[..., 3] >= ALPHA_CUT
    out[solid, :3] = to15(pixels[solid, :3])
    out[solid, 3] = 255
    return out


def colors_of(pixels: np.ndarray) -> np.ndarray:
    """The different colors of the solid pixels, sorted."""
    return np.unique(pixels[pixels[..., 3] == 255][:, :3], axis=0)


def _tint(rgb: np.ndarray) -> np.ndarray:
    """Color with the strength divided out: (Cb, Cr) as they would be with the strongest channel at 255."""
    r, g, b = rgb[:, 0].astype(np.float64), rgb[:, 1].astype(np.float64), rgb[:, 2].astype(np.float64)
    scale = 255.0 / np.maximum(rgb.max(axis=1).astype(np.float64), 16.0)
    return np.stack([(-0.168736 * r - 0.331264 * g + 0.5 * b) * scale, (0.5 * r - 0.418688 * g - 0.081312 * b) * scale], axis=1)


def _bright(rgb: np.ndarray) -> np.ndarray:
    return rgb[:, 0] * 0.299 + rgb[:, 1] * 0.587 + rgb[:, 2] * 0.114


def _nearest(points: np.ndarray, centers: np.ndarray) -> np.ndarray:
    """For each point the index of its nearest center; a tie goes to the first."""
    d = ((points[:, None, :] - centers[None, :, :]) ** 2).sum(axis=2)
    return np.argmin(np.round(d, 6), axis=1)


def families(rgb: np.ndarray, ramps: int) -> np.ndarray:
    """The family (main color) of each solid pixel, as an index. `rgb` is n x 3. The main colors are found
    among the pixels with a sure tint, those whose strongest channel is at least SURE_LEVEL (all of them
    when none is); the rest then join."""
    tint = _tint(rgb)
    sure = rgb.max(axis=1) >= SURE_LEVEL
    known = tint[sure] if np.any(sure) else tint
    kinds, counts = np.unique(np.round(known, 3), axis=0, return_counts=True)
    centers = [kinds[int(np.argmax(counts))]]             # ties: the first in sorted order
    while len(centers) < ramps:
        d = np.min(((kinds[:, None, :] - np.array(centers)[None, :, :]) ** 2).sum(axis=2), axis=1)
        far = int(np.argmax(np.round(d, 6)))
        if d[far] < FAMILY_GAP ** 2:
            break
        centers.append(kinds[far])
    c = np.array(centers)
    for _ in range(ROUNDS):
        own = _nearest(known, c)
        c = np.array([known[own == i].mean(axis=0) if np.any(own == i) else c[i] for i in range(len(c))])
    return _nearest(tint, c)


def ramp_of(rgb: np.ndarray) -> np.ndarray:
    """A ramp of at most five 15-bit steps, dark to light, built from one family's pixels (n x 3)."""
    bright = _bright(rgb.astype(np.float64))
    if len(np.unique(rgb, axis=0)) <= STEPS:
        steps = np.unique(rgb, axis=0)
    else:
        centers = np.percentile(bright, [10, 30, 50, 70, 90])
        own = np.zeros(len(bright), dtype=np.int64)
        for _ in range(ROUNDS):
            own = np.argmin(np.round(np.abs(bright[:, None] - centers[None, :]), 6), axis=1)
            centers = np.array([bright[own == i].mean() if np.any(own == i) else centers[i] for i in range(STEPS)])
        steps = np.unique(np.array([to15(rgb[own == i].mean(axis=0)) for i in range(STEPS) if np.any(own == i)]), axis=0)
    return steps[np.argsort(_bright(steps.astype(np.float64)), kind="stable")]


def ramp_map(pixels: np.ndarray, ramps: int = DEFAULT_RAMPS) -> tuple[np.ndarray, list[np.ndarray]]:
    """Step 4. Returns the picture, and its ramps (each dark to light). A hardened picture is expected."""
    if not 1 <= ramps <= MAX_RAMPS:
        raise ConvertError(f"a picture may have 1 to {MAX_RAMPS} ramps, not {ramps}")
    solid = pixels[..., 3] == 255
    rgb = pixels[solid][:, :3]
    if len(rgb) == 0:
        return pixels.copy(), []
    own = families(rgb, ramps)
    built = [ramp_of(rgb[own == i]) for i in range(int(own.max()) + 1)]
    if len(colors_of(pixels)) <= STEPS * ramps:
        return pixels.copy(), built                       # already ramped: leave every pixel as it is
    snapped = rgb.copy()
    for i, steps in enumerate(built):
        mine = own == i
        snapped[mine] = steps[_nearest(rgb[mine].astype(np.float64), steps.astype(np.float64))]
    out = pixels.copy()
    out[solid, :3] = snapped
    return out, built


def outline(pixels: np.ndarray, ramps: list[np.ndarray]) -> np.ndarray:
    """Step 5: grow by one pixel each way and outline, tinted by the darkest step of the neighbor's ramp."""
    h, w = pixels.shape[:2]
    out = np.zeros((h + 2, w + 2, 4), dtype=np.uint8)
    out[1:-1, 1:-1] = pixels
    darkest = {tuple(int(v) for v in step): ramp[0] for ramp in ramps for step in ramp}
    src = out.copy()
    for y in range(h + 2):
        for x in range(w + 2):
            if src[y, x, 3]:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):      # the browser game's order
                nx, ny = x + dx, y + dy
                if 0 <= nx < w + 2 and 0 <= ny < h + 2 and src[ny, nx, 3]:
                    base = np.asarray(darkest.get(tuple(int(v) for v in src[ny, nx, :3]), src[ny, nx, :3]), dtype=np.float64)
                    out[y, x, :3] = to15(np.minimum(255.0, base * (0.22, 0.20, 0.30) + (0.0, 0.0, 12.0)))
                    out[y, x, 3] = 255
                    break
    return out


def convert(pixels: np.ndarray, to: tuple[int, int] | None = None, ramps: int = DEFAULT_RAMPS,
            outlined: bool = False) -> np.ndarray:
    """The whole conversion."""
    if to:
        pixels = reduce(pixels, to[0], to[1])
    mapped, built = ramp_map(harden(pixels), ramps)
    return outline(mapped, built) if outlined else mapped


def check(pixels: np.ndarray) -> list[str]:
    """What breaks the rules in a picture, as sentences; [] when it keeps them."""
    out = []
    alpha = pixels[..., 3]
    partly = int(np.count_nonzero((alpha != 0) & (alpha != 255)))
    if partly:
        out.append(f"{partly} partly transparent pixels")
    solid = pixels[alpha == 255][:, :3]
    off = int(np.count_nonzero(np.any(to15(solid) != solid, axis=1))) if len(solid) else 0
    if off:
        out.append(f"{off} pixels whose color is not 15-bit")
    ghost = int(np.count_nonzero(np.any(pixels[alpha == 0][:, :3] != 0, axis=1)))
    if ghost:
        out.append(f"{ghost} removed pixels that still hold a color")
    return out


def parse_size(text: str) -> tuple[int, int]:
    try:
        w, h = text.lower().split("x")
        return int(w), int(h)
    except ValueError:
        raise ConvertError(f"a size is WxH, for example 32x32, not {text}") from None


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Convert a picture to the game's rules, or check one.")
    ap.add_argument("files", nargs="+", type=Path)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--to")
    ap.add_argument("--ramps", type=int, default=DEFAULT_RAMPS)
    ap.add_argument("--outline", action="store_true")
    a = ap.parse_args(argv)
    try:
        if a.check:
            bad = 0
            for path in a.files:
                faults = check(load(path))
                bad += bool(faults)
                print(f"{path}: {'; '.join(faults) if faults else 'OK'}")
            return 1 if bad else 0
        if len(a.files) != 2:
            raise ConvertError("give the picture to convert and where to write it")
        result = convert(load(a.files[0]), parse_size(a.to) if a.to else None, a.ramps, a.outline)
        save(result, a.files[1])
        print(f"{a.files[1]}: {result.shape[1]} x {result.shape[0]}, {len(colors_of(result))} colors")
        return 0
    except ConvertError as e:
        print(f"Cannot convert: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
