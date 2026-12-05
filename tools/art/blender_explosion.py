"""Explosion animations by the Blender route (effects are made in Blender: docs/rules.md). Each take is a short run
of frames: glowing lumps thrown out from a point, swelling, cooling from white through yellow and orange to dark
red, and shrinking away; a take may add a ring that opens. Rendered large from above and taken to the game's
rules by the converter (hard pixels, the fire ramp).

  python tools/art/blender_explosion.py [--out <folder>] [--install]

Output, in tools/out/art/explosion/ unless told: explosion_<take>_<size>_<nn>.png for every take in TAKES and
size in SIZES, and explosion_<take>_<size>.gif, the frames at the game's speed on the dark of space. Nothing here
is installed: the takes go to the owner on an approval page first.
"""
import math
import sys
from pathlib import Path

FRAMES = 10
TICKS_A_FRAME = 3
OVERSIZE = 8
RAMPS = 5
SIZES = {"small": 24, "large": 48}
# A take: how many lumps, how far they are thrown (as a share of the picture's half), whether a ring opens.
TAKES = {"a": {"lumps": 9, "throw": 0.55, "ring": False, "seed": 3},
         "b": {"lumps": 6, "throw": 0.4, "ring": True, "seed": 7},
         "c": {"lumps": 14, "throw": 0.8, "ring": False, "seed": 11}}
# The owner's pick (2026-12-04): take A for small things, take C for large. `--install` copies those frames into
# assets/effects/ as explosion_<size>_<nn>.png.
CHOSEN = {"small": "a", "large": "c"}
# The color of a lump by its age, 0 to 1.
HEAT = [(0.0, "#f8f8f8"), (0.2, "#f8e060"), (0.45, "#f89020"), (0.7, "#c03810"), (1.0, "#501810")]

try:
    import bpy
except ImportError:
    bpy = None


def rng(seed: int):
    """xorshift32, so a take is the same every run."""
    state = seed
    while True:
        state ^= (state << 13) & 0xFFFFFFFF
        state ^= state >> 17
        state ^= (state << 5) & 0xFFFFFFFF
        yield state / 4294967296.0


def heat(age: float) -> tuple[float, float, float]:
    """The color at an age, as 0 to 1 sRGB, mixed between the steps of HEAT."""
    for (a0, c0), (a1, c1) in zip(HEAT, HEAT[1:]):
        if age <= a1:
            share = (age - a0) / (a1 - a0)
            return tuple((int(c0[i:i + 2], 16) * (1 - share) + int(c1[i:i + 2], 16) * share) / 255.0 for i in (1, 3, 5))
    return tuple(int(HEAT[-1][1][i:i + 2], 16) / 255.0 for i in (1, 3, 5))


def lumps(take: dict, frame: int) -> list[tuple[float, float, float, float]]:
    """The lumps showing on a frame: (x, y, radius, age), in shares of the picture's half size."""
    draw = rng(take["seed"])
    out = []
    for i in range(take["lumps"]):
        angle, reach, start, size = next(draw) * math.tau, 0.25 + 0.75 * next(draw), int(next(draw) * 3), 0.6 + 0.4 * next(draw)
        if i == 0:
            reach, start, size = 0.0, 0, 1.3          # the heart of it
        age = (frame - start) / (FRAMES - 1 - start)
        if age < 0.0 or age > 1.0:
            continue
        far = take["throw"] * reach * (1.0 - (1.0 - age) ** 2)
        radius = 0.34 * size * math.sin(math.pi * min(1.0, age * 0.9 + 0.12)) ** 0.7
        if radius > 0.02:
            out.append((math.cos(angle) * far, math.sin(angle) * far, radius, age))
    return out


def names(take: str, size: str) -> list[str]:
    return [f"explosion_{take}_{size}_{frame:02d}" for frame in range(FRAMES)]


def installed(size: str) -> list[str]:
    """Where a size's chosen frames live in the game, from the repository root. The last frame is empty (the
    explosion has gone), so it is not installed."""
    return [f"assets/effects/explosion_{size}_{frame:02d}.png" for frame in range(FRAMES - 1)]


# ---- inside Blender ------------------------------------------------------------------------------------------------
def linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def glow(color: tuple[float, float, float]):
    mat = bpy.data.materials.new("glow")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    nodes.clear()
    emit = nodes.new("ShaderNodeEmission")
    emit.inputs["Color"].default_value = (*(linear(c) for c in color), 1.0)
    out = nodes.new("ShaderNodeOutputMaterial")
    mat.node_tree.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    return mat


def render_all(folder: str) -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    cam = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 2.0
    cam.location = (0.0, 0.0, 10.0)
    scene.collection.objects.link(cam)
    scene.camera = cam
    engines = [e.identifier for e in type(scene.render).bl_rna.properties["engine"].enum_items]
    scene.render.engine = next(e for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT", "BLENDER_WORKBENCH") if e in engines)
    scene.render.film_transparent = True
    scene.render.filter_size = 0.01
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "Standard"
    for take_id, take in TAKES.items():
        for size_id, size in SIZES.items():
            scene.render.resolution_x = scene.render.resolution_y = size * OVERSIZE
            scene.render.resolution_percentage = 100
            for frame, name in enumerate(names(take_id, size_id)):
                made = []
                for i, (x, y, radius, age) in enumerate(lumps(take, frame)):
                    # a hot middle over a cooler shell, so a lump has a core
                    for scale, older, lift in ((1.0, 0.25, 0.0), (0.6, 0.0, 0.5)):
                        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=radius * scale, location=(x, y, lift + i * 0.01))
                        obj = bpy.context.active_object
                        obj.data.materials.append(glow(heat(min(1.0, age + older))))
                        made.append(obj)
                if take["ring"] and 1 <= frame <= 6:
                    bpy.ops.mesh.primitive_torus_add(major_radius=0.14 * frame + 0.1, minor_radius=max(0.012, 0.05 - 0.006 * frame), location=(0, 0, -0.5))
                    obj = bpy.context.active_object
                    obj.data.materials.append(glow(heat(0.1 + frame * 0.1)))
                    made.append(obj)
                scene.render.filepath = str(Path(folder) / f"{name}.png")
                bpy.ops.render.render(write_still=True)
                for obj in made:
                    data = obj.data
                    bpy.data.objects.remove(obj)
                    bpy.data.meshes.remove(data)
                print("RENDERED " + name)


# ---- outside Blender -----------------------------------------------------------------------------------------------
def command(blender: str, folder: Path) -> list[str]:
    return [blender, "--background", "--factory-startup", "--python", str(Path(__file__).resolve()), "--", str(folder)]


def main(argv: list[str] | None = None) -> int:
    import argparse
    import shutil
    import subprocess
    from PIL import Image
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import blender_find
    import snes_convert
    root = Path(__file__).resolve().parents[2]
    ap = argparse.ArgumentParser(description="Make explosion animations by the Blender route.")
    ap.add_argument("--out", type=Path, default=root / "tools/out/art/explosion")
    ap.add_argument("--install", action="store_true", help="also copy the owner's chosen takes into assets/effects/")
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
    every = [(t, s, n) for t in TAKES for s in SIZES for n in names(t, s)]
    missing = [n for _t, _s, n in every if not (big / f"{n}.png").is_file()]
    if done.returncode != 0 or missing:
        print(f"Blender did not render {', '.join(missing[:5]) or 'cleanly'}:\n" + (done.stdout + done.stderr)[-3000:])
        return 1
    for take in TAKES:
        for size_id, size in SIZES.items():
            frames = []
            for name in names(take, size_id):
                picture = snes_convert.convert(snes_convert.load(big / f"{name}.png"), (size, size), RAMPS, outlined=False)
                snes_convert.save(picture, a.out / f"{name}.png")
                back = Image.new("RGBA", (size, size), (16, 16, 40, 255))
                back.alpha_composite(Image.open(a.out / f"{name}.png").convert("RGBA"))
                frames.append(back.convert("RGB"))
            times = [round(TICKS_A_FRAME * 1000 / 60)] * (len(frames) - 1) + [600]
            frames[0].save(a.out / f"explosion_{take}_{size_id}.gif", save_all=True, append_images=frames[1:], duration=times, loop=0, disposal=1)
    shutil.rmtree(big)
    if a.install:
        for size_id, take in CHOSEN.items():
            (root / "assets/effects").mkdir(parents=True, exist_ok=True)
            for name, path in zip(names(take, size_id), installed(size_id)):
                shutil.copyfile(a.out / f"{name}.png", root / path)
    print(f"{len(every)} frames and {len(TAKES) * len(SIZES)} moving pictures in {a.out}")
    return 0


if __name__ == "__main__":
    if bpy is not None:
        render_all(sys.argv[sys.argv.index("--") + 1])
    else:
        sys.exit(main())
