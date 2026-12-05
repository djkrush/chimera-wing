"""Side view's weather by the Blender route (effects are made in Blender: docs/rules.md): clouds that drift between
the far backdrop and the ground, the dust a tank throws up behind it, and the smoke over a wreck. Each is lit lumps,
a shaded one under a light one, rendered large and taken to the game's rules by the converter.

  python tools/art/blender_weather.py [--out <folder>] [--install]

Output, in tools/out/art/weather/ unless told: weather_<name>_<n>.png for every thing in WEATHER, and for the
approval page clouds.png, dust.gif and smoke.gif. `--install` copies the frames to where FILES says.

A shape is (x, y, half width, half height, color), in pixels from the picture's middle, +y up; later ones on top.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import blender_shots                                                                         # noqa: E402

OVERSIZE = 8
RAMPS = 5
SKY = (164, 210, 238, 255)
# name -> (width, height, frames, ticks a frame is held)
WEATHER = {"cloud_a": (72, 30, 1, 1), "cloud_b": (48, 22, 1, 1), "cloud_c": (30, 10, 1, 1), "dust": (26, 16, 4, 5), "smoke": (14, 28, 4, 7)}
# The owner failed all of these on 2026-12-05 ("All failed ... we will revisit blender effects"): none is in the
# game. Kept as the starting point for that revisit; `--install` would put them among the placeholders.
PENDING = ("cloud_a", "cloud_b", "cloud_c", "dust", "smoke")
CLOUD = ("#f8f8f8", "#c8d8e8", "#98b0c8")
DUST = ("#f0dcb0", "#d0b080", "#a08050")
SMOKE = ("#787880", "#505058", "#303038")

try:
    import bpy
except ImportError:
    bpy = None


def _lumps(places: list[tuple[float, float, float]], colors: tuple[str, str, str], squash: float = 0.72) -> list[tuple]:
    """Lumps as three coats: the dark underside, the body a little up and in, the light on top up and left."""
    out: list[tuple] = []
    for x, y, r in places:
        out.append((x, y, r, r * squash, colors[2]))
    for x, y, r in places:
        out.append((x - 0.3, y + r * 0.16, r * 0.92, r * squash * 0.88, colors[1]))
    for x, y, r in places:
        out.append((x - r * 0.12, y + r * 0.34, r * 0.74, r * squash * 0.62, colors[0]))
    return out


def shapes(name: str, frame: int) -> list[tuple]:
    if name == "cloud_a":
        return _lumps([(-24, -2, 9), (-12, 1, 12), (2, 2, 13), (16, 0, 11), (27, -3, 7), (-2, -4, 14), (10, -4, 12)], CLOUD)
    if name == "cloud_b":
        return _lumps([(-14, -1.5, 7), (-4, 1.5, 9), (8, 0.5, 8), (17, -2.5, 5), (2, -2.5, 10)], CLOUD)
    if name == "cloud_c":
        return _lumps([(-8, -2, 4.5), (0, 0, 5.5), (8, -2, 4)], CLOUD)
    if name == "dust":
        # a puff that leaves the tracks low and small and rises, spreads and thins behind the tank
        grow = [0.55, 0.8, 1.0, 0.8][frame]
        places = [(-7 + 1.3 * frame, -3.6, 4.6 * grow), (-1 + 1.5 * frame, -2.2 + 0.7 * frame, 6.0 * grow), (5.5, -0.8 + 0.9 * frame, 5.0 * grow)]
        return _lumps(places[: 3 if frame < 3 else 2], DUST, 0.8)
    if name == "smoke":
        # a column that leans down the wind as it climbs: each frame its lumps a step higher
        places = []
        for i in range(5):
            up = (i + frame / 4.0) / 5.0
            places.append((-2.5 + 4.5 * up + math.sin((i + frame) * 1.9) * 0.7, -10.5 + 19.0 * up, 2.8 + 4.6 * up * (1.0 - 0.35 * up)))
        return _lumps(places, SMOKE, 0.9)
    raise KeyError(name)


def names(name: str) -> list[str]:
    return [f"weather_{name}_{frame}" for frame in range(WEATHER[name][2])]


def installed(name: str) -> list[str]:
    """Where a thing's frames live in the game, from the repository root."""
    folder = "assets/placeholder/effects" if name in PENDING else "assets/effects"
    return [f"{folder}/{n}.png" for n in names(name)]


# ---- inside Blender ------------------------------------------------------------------------------------------------
def render_all(folder: str) -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    cam = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    cam.data.type = "ORTHO"
    cam.location = (0.0, 0.0, 200.0)
    cam.data.clip_end = 500.0
    scene.collection.objects.link(cam)
    scene.camera = cam
    engines = [e.identifier for e in type(scene.render).bl_rna.properties["engine"].enum_items]
    scene.render.engine = next(e for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT", "BLENDER_WORKBENCH") if e in engines)
    scene.render.film_transparent = True
    scene.render.filter_size = 0.01
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "Standard"
    for name, (width, height, frames, _ticks) in WEATHER.items():
        scene.render.resolution_x, scene.render.resolution_y = width * OVERSIZE, height * OVERSIZE
        scene.render.resolution_percentage = 100
        cam.data.ortho_scale = max(width, height)
        for frame in range(frames):
            made = []
            for i, (x, y, hw, hh, color) in enumerate(shapes(name, frame)):
                bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=1.0, location=(x, y, i * 0.5))
                obj = bpy.context.active_object
                obj.scale = (hw, hh, 0.2)
                obj.data.materials.append(blender_shots.glow(color))
                made.append(obj)
            scene.render.filepath = str(Path(folder) / f"weather_{name}_{frame}.png")
            bpy.ops.render.render(write_still=True)
            for obj in made:
                data = obj.data
                bpy.data.objects.remove(obj)
                bpy.data.meshes.remove(data)
            print(f"RENDERED weather_{name}_{frame}")


# ---- outside Blender -----------------------------------------------------------------------------------------------
def command(blender: str, folder: Path) -> list[str]:
    return [blender, "--background", "--factory-startup", "--python", str(Path(__file__).resolve()), "--", str(folder)]


def main(argv: list[str] | None = None) -> int:
    import argparse
    import shutil
    import subprocess
    from PIL import Image
    import blender_find
    import snes_convert
    root = Path(__file__).resolve().parents[2]
    ap = argparse.ArgumentParser(description="Make side view's clouds, dust and smoke by the Blender route.")
    ap.add_argument("--out", type=Path, default=root / "tools/out/art/weather")
    ap.add_argument("--install", action="store_true", help="also copy the frames into assets/ (FILES says where)")
    a = ap.parse_args(argv)
    a.out = a.out.resolve()
    try:
        blender = blender_find.find()
    except blender_find.BlenderNotFound as e:
        print(e)
        return 1
    big = a.out / "renders"
    big.mkdir(parents=True, exist_ok=True)
    done = subprocess.run(command(blender, big), capture_output=True, text=True, encoding="utf-8", errors="replace")
    every = [n for name in WEATHER for n in names(name)]
    missing = [n for n in every if not (big / f"{n}.png").is_file()]
    if done.returncode != 0 or missing:
        print(f"Blender did not render {', '.join(missing[:5]) or 'cleanly'}:\n" + (done.stdout + done.stderr)[-3000:])
        return 1
    pictures: dict[str, list[Image.Image]] = {}
    for name, (width, height, _frames, _ticks) in WEATHER.items():
        pictures[name] = []
        for n in names(name):
            snes_convert.save(snes_convert.convert(snes_convert.load(big / f"{n}.png"), (width, height), RAMPS, outlined=False), a.out / f"{n}.png")
            pictures[name].append(Image.open(a.out / f"{n}.png").convert("RGBA"))
    shutil.rmtree(big)
    sheet = Image.new("RGBA", (176, 38), SKY)
    x = 6
    for name in ("cloud_a", "cloud_b", "cloud_c"):
        sheet.alpha_composite(pictures[name][0], (x, (38 - WEATHER[name][1]) // 2))
        x += WEATHER[name][0] + 8
    sheet.convert("RGB").save(a.out / "clouds.png")
    for name in ("dust", "smoke"):
        width, height, _frames, ticks = WEATHER[name]
        frames = []
        for picture in pictures[name]:
            back = Image.new("RGBA", (width + 8, height + 8), SKY)
            back.alpha_composite(picture, (4, 4))
            frames.append(back.convert("RGB"))
        frames[0].save(a.out / f"{name}.gif", save_all=True, append_images=frames[1:], duration=ticks * 1000 // 60, loop=0, disposal=1)
    if a.install:
        for name in WEATHER:
            for n, to in zip(names(name), installed(name)):
                (root / to).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(a.out / f"{n}.png", root / to)
    print(f"{len(every)} frames, clouds.png, dust.gif and smoke.gif in {a.out}")
    return 0


if __name__ == "__main__":
    if bpy is not None:
        render_all(sys.argv[sys.argv.index("--") + 1])
    else:
        sys.exit(main())
