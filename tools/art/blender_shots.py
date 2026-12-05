"""The shots of the six guns, the two kinds of enemy shot and the bomb, by the Blender route (effects are made in
Blender: docs/rules.md). Each is a few frames of glowing shapes, one inside another, so a shot has a hot core, a
body in its form's color and a darker edge, and each gun's shot has its own shape and width. Rendered large from
above and taken to the game's rules by the converter.

  python tools/art/blender_shots.py [--out <folder>]

Output, in tools/out/art/shots/ unless told: shot_<name>_<n>.png for every shot in SHOTS, and for the approval
page <gun>.gif (the ship firing that gun as the game does, from data/ship/guns.json), enemy_shots.gif and
bomb.gif. Nothing here is installed: the owner sees them first.

A shape is (kind, x, y, half width, half height, color): "ball" is a glowing lump, "ring" a hoop whose half
height is its thickness. Units are pixels from the middle; +y is the way the shot flies. Later shapes lie on top.
"""
import math
import sys
from pathlib import Path

OVERSIZE = 8
RAMPS = 5
BACK = (16, 16, 40, 255)
# name -> (width, height, frames, ticks a frame is held)
SHOTS = {"twin": (5, 13, 2, 2), "vulcan": (4, 4, 2, 2), "spread": (7, 9, 2, 3), "helix": (9, 9, 4, 3), "laser": (11, 83, 2, 2),
         "shotgun": (9, 9, 2, 3), "enemy_aim": (7, 7, 2, 4), "enemy_straight": (5, 9, 2, 4), "bomb": (224, 224, 8, 2)}
# Shots changed since the owner last approved them, which install among the placeholders until he does. (The laser's
# long charged beam was here; he approved it 2026-12-05.)
PENDING = ()
GUNS = ("twin", "vulcan", "spread", "helix", "laser", "shotgun")
# A capital ship's engines (the owner, 2026-12-05: "Add blender effects to the intake and exhaust / engines"): a
# flame that flickers at a nozzle and a glow that breathes in an intake. Same table as SHOTS; made here, shown on a
# hull in engines_<hull>.gif. He approved them 2026-12-05; `--install` copies them to assets/effects/engine_*.
ENGINES = {"exhaust": (9, 19, 4, 3), "intake": (9, 9, 4, 6), "exhaust_mid": (12, 27, 4, 3), "exhaust_big": (21, 45, 4, 3)}
# The larger flames are the first one grown by this much, to fill a wide nozzle (the owner, 2026-12-05: the slab's
# flames "don't even cover the entire output area").
ENGINES_PENDING = ()
# The flames that are as wide as their nozzle where they leave it (approved 2026-12-05 for the slab).
WIDE_FLAMES = ("exhaust_mid", "exhaust_big")
FLAME_SCALE = {"exhaust": 1.0, "exhaust_mid": 12.0 / 9.0, "exhaust_big": 21.0 / 9.0}
EVERYTHING = {**SHOTS, **ENGINES}
# Where a bought hull's engines are, in its picture's pixels: the mouth of each nozzle (the flame stands on it,
# pointing up the picture, astern) and the middle of each intake.
ENGINE_AT = {
    "pro_wedge2": {"exhaust": [(38, 34), (50, 32), (63, 26), (97, 26), (109, 32), (121, 34)], "intake": [(37, 99), (122, 99)]},
    # The slab's flames are exactly as wide as the top row of each nozzle (12 and 21 pixels) and stand on the row above it.
    "pro_slab3": {"exhaust_mid": [(39, 27), (121, 27)], "exhaust_big": [(60, 9), (99, 9)]},
}

try:
    import bpy
except ImportError:
    bpy = None


def shapes(name: str, frame: int) -> list[tuple]:
    f = frame % 2
    if name == "twin":
        return [("ball", 0, -2.2 - f, 1.7, 4.0, "#f87800"), ("ball", 0, 0.6, 1.5, 4.8, "#f8d038"), ("ball", 0, 1.6, 0.7, 3.6, "#ffffff"),
                ("ball", 0, 5.0, 0.9 + 0.3 * f, 0.9 + 0.3 * f, "#f8f0a0")]
    if name == "vulcan":
        # a tiny round shot (the owner, 2026-12-05: the long one read as crosses; "tiny circles that slightly wave")
        return [("ball", 0, 0, 2.0, 2.0, "#f8a000"), ("ball", 0, 0, 1.0 - 0.3 * f, 1.0 - 0.3 * f, "#ffffff")]
    if name == "spread":
        return [("ball", 0, -2.2, 1.2 + 0.3 * f, 2.0, "#108878"), ("ball", 0, 0.8, 3.0 - 0.3 * f, 3.0 - 0.3 * f, "#108878"),
                ("ball", 0, 0.8, 2.2, 2.2, "#40e6bd"), ("ball", 0, 1.1, 1.1, 1.1, "#ffffff")]
    if name == "helix":
        turn = math.tau * frame / 4.0
        return [("ring", 0, 0, 3.1, 0.9, "#2078c0"), ("ring", 0, 0, 2.6, 0.6, "#3cbcfc"), ("ball", 0, 0, 1.3, 1.3, "#ffffff"),
                ("ball", math.cos(turn) * 3.0, math.sin(turn) * 3.0, 1.1, 1.1, "#c0f0ff"),
                ("ball", -math.cos(turn) * 3.0, -math.sin(turn) * 3.0, 0.8, 0.8, "#3cbcfc")]
    if name == "laser":
        # the charged beam: a long lance, hot at the head, with knots of light running along it
        side = 3.6 if f == 0 else -3.6
        return [("ball", 0, 0, 4.6, 40.5, "#a02808"), ("ball", 0, 0, 3.4, 39.5, "#ff8431"), ("ball", 0, 1.0, 2.2, 38.0, "#f8e060"),
                ("ball", 0, 2.0, 1.0, 36.0, "#ffffff"), ("ball", 0, 34.0, 4.4, 5.0, "#f8e060"), ("ball", 0, 35.0, 2.6, 3.4, "#ffffff"),
                ("ball", side, 18.0 - 8.0 * f, 1.0, 2.4, "#f8e060"), ("ball", -side, -4.0 - 8.0 * f, 1.0, 2.4, "#f8e060"),
                ("ball", side, -24.0 - 6.0 * f, 0.9, 2.0, "#ff8431")]
    if name == "shotgun":
        # a heavy ball, a little larger than an enemy's shot (the owner, 2026-12-05)
        return [("ball", 0, 0, 4.4, 4.4, "#c03810"), ("ball", 0, 0, 3.3 - 0.3 * f, 3.3 - 0.3 * f, "#f89020"),
                ("ball", 0, 0, 1.7 + 0.3 * f, 1.7 + 0.3 * f, "#f8f8f8")]
    if name == "enemy_aim":
        return [("ball", 0, 0, 3.3, 3.3, "#a01030"), ("ball", 0, 0, 2.4 + 0.3 * f, 2.4 + 0.3 * f, "#f73a52"), ("ball", 0, 0, 1.2, 1.2, "#ffefef")]
    if name == "enemy_straight":
        return [("ball", 0, 0, 2.3, 4.3, "#1040a0"), ("ball", 0, 0, 1.6 + 0.2 * f, 3.4, "#4294ff"), ("ball", 0, 0.8, 0.8, 2.0, "#ffffff")]
    if name in WIDE_FLAMES:
        # a flame as wide as its nozzle where it leaves it, narrowing astern: each layer is the upper half of a
        # ball whose middle is on the foot of the picture (the owner, 2026-12-05: "too narrow when they start")
        k = FLAME_SCALE[name]
        reach = [17.5, 15.5, 18.5, 14.5][frame % 4]
        return [("ball", 0, k * -9.5, k * 4.5, k * reach, "#7038c8"), ("ball", 0, k * -9.5, k * 3.2, k * reach * 0.72, "#c090f8"),
                ("ball", 0, k * -9.5, k * 1.9, k * reach * 0.42, "#fff0c0")]
    if name in FLAME_SCALE:
        # a flame standing on the foot of its picture, flickering in length
        k = FLAME_SCALE[name]
        reach = [8.5, 7.5, 9.0, 7.0][frame % 4]
        return [("ball", 0, k * (-9.0 + reach), k * 3.6, k * reach, "#7038c8"),
                ("ball", 0, k * (-9.0 + reach * 0.7), k * 2.4, k * reach * 0.7, "#c090f8"),
                ("ball", 0, k * (-8.5 + reach * 0.4), k * 1.2, k * reach * 0.4, "#fff0c0")]
    if name == "intake":
        size = [0.0, 0.6, 1.0, 0.6][frame % 4]
        return [("ball", 0, 0, 3.8, 3.8, "#c04010"), ("ball", 0, 0, 2.2 + size, 2.2 + size, "#f89020"),
                ("ball", 0, 0, 1.0 + 0.8 * size, 1.0 + 0.8 * size, "#f8e8a0")]
    if name == "bomb":
        heat = ["#ffffff", "#ffffff", "#f8f0a0", "#f8d038", "#f8a000", "#f87800", "#c03810", "#802010"][frame]
        reach = 13.0 * (frame + 1)
        out = [("ring", 0, 0, reach, 5.0 - 0.5 * frame, heat)]
        if frame >= 1:
            out.append(("ring", 0, 0, reach * 0.72, max(0.8, 2.4 - 0.3 * frame), "#f87800" if frame < 5 else "#802010"))
        if frame < 3:
            out.append(("ball", 0, 0, 34.0 - 10.0 * frame, 34.0 - 10.0 * frame, "#ffffff"))
        return out
    raise KeyError(name)


def installed(name: str) -> list[str]:
    """Where a shot's frames live in the game, from the repository root: approved ones in assets/effects/, one the
    owner has not yet approved (PENDING) among the placeholders."""
    folder = "assets/placeholder/effects" if name in PENDING else "assets/effects"
    return [f"{folder}/{n}.png" for n in names(name)]


def engine_files(name: str) -> list[str]:
    """Where an engine effect's frames live in the game, from the repository root: approved ones in assets/effects/,
    one the owner has not yet approved (ENGINES_PENDING) among the placeholders."""
    folder = "assets/placeholder/effects" if name in ENGINES_PENDING else "assets/effects"
    return [f"{folder}/engine_{name}_{frame}.png" for frame in range(ENGINES[name][2])]


def names(name: str) -> list[str]:
    return [f"shot_{name}_{frame}" for frame in range(EVERYTHING[name][2])]


# ---- inside Blender ------------------------------------------------------------------------------------------------
def linear(hex_color: str) -> tuple[float, float, float, float]:
    def one(v: int) -> float:
        c = v / 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (*(one(int(hex_color[i:i + 2], 16)) for i in (1, 3, 5)), 1.0)


def glow(hex_color: str):
    mat = bpy.data.materials.get(hex_color)
    if mat:
        return mat
    mat = bpy.data.materials.new(hex_color)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    nodes.clear()
    emit = nodes.new("ShaderNodeEmission")
    emit.inputs["Color"].default_value = linear(hex_color)
    out = nodes.new("ShaderNodeOutputMaterial")
    mat.node_tree.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    return mat


def render_all(folder: str) -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    cam = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    cam.data.type = "ORTHO"
    cam.location = (0.0, 0.0, 50.0)
    scene.collection.objects.link(cam)
    scene.camera = cam
    engines = [e.identifier for e in type(scene.render).bl_rna.properties["engine"].enum_items]
    scene.render.engine = next(e for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT", "BLENDER_WORKBENCH") if e in engines)
    scene.render.film_transparent = True
    scene.render.filter_size = 0.01
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "Standard"
    for name, (width, height, frames, _ticks) in EVERYTHING.items():
        over = OVERSIZE if width < 100 else 2
        scene.render.resolution_x, scene.render.resolution_y = width * over, height * over
        scene.render.resolution_percentage = 100
        cam.data.ortho_scale = max(width, height)
        for frame in range(frames):
            made = []
            for i, (kind, x, y, hw, hh, color) in enumerate(shapes(name, frame)):
                if kind == "ring":
                    bpy.ops.mesh.primitive_torus_add(major_radius=hw, minor_radius=hh, major_segments=64, location=(x, y, i * 0.5))
                else:
                    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=1.0, location=(x, y, i * 0.5))
                    bpy.context.active_object.scale = (hw, hh, 0.2)
                obj = bpy.context.active_object
                obj.data.materials.append(glow(color))
                made.append(obj)
            scene.render.filepath = str(Path(folder) / f"shot_{name}_{frame}.png")
            bpy.ops.render.render(write_still=True)
            for obj in made:
                data = obj.data
                bpy.data.objects.remove(obj)
                bpy.data.meshes.remove(data)
            print(f"RENDERED shot_{name}_{frame}")


# ---- outside Blender -----------------------------------------------------------------------------------------------
def command(blender: str, folder: Path) -> list[str]:
    return [blender, "--background", "--factory-startup", "--python", str(Path(__file__).resolve()), "--", str(folder)]


def flight(bullet: dict, age: int) -> tuple[float, float]:
    """Where a gun's bullet is `age` ticks after it was fired, from the ship's middle (the game's own rule)."""
    x, y = bullet["from"][0] + bullet["velocity"][0] * age, bullet["from"][1] + bullet["velocity"][1] * age
    sway = bullet.get("sway")
    if sway:
        speed = math.hypot(*bullet["velocity"])
        off = sway[0] * math.sin(math.tau * (age / sway[1] + sway[2]))
        x, y = x + bullet["velocity"][1] / speed * off, y - bullet["velocity"][0] / speed * off
    return x, y


def main(argv: list[str] | None = None) -> int:
    import argparse
    import json
    import shutil
    import subprocess
    from PIL import Image
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import blender_find
    import snes_convert
    root = Path(__file__).resolve().parents[2]
    ap = argparse.ArgumentParser(description="Make the shots, the enemy shots and the bomb by the Blender route.")
    ap.add_argument("--out", type=Path, default=root / "tools/out/art/shots")
    ap.add_argument("--install", action="store_true", help="also copy what the owner approved into assets/")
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
    every = [n for name in EVERYTHING for n in names(name)]
    missing = [n for n in every if not (big / f"{n}.png").is_file()]
    if done.returncode != 0 or missing:
        print(f"Blender did not render {', '.join(missing[:5]) or 'cleanly'}:\n" + (done.stdout + done.stderr)[-3000:])
        return 1
    pictures: dict[str, list[Image.Image]] = {}
    for name, (width, height, _frames, _ticks) in EVERYTHING.items():
        pictures[name] = []
        for n in names(name):
            snes_convert.save(snes_convert.convert(snes_convert.load(big / f"{n}.png"), (width, height), RAMPS, outlined=False), a.out / f"{n}.png")
            pictures[name].append(Image.open(a.out / f"{n}.png").convert("RGBA"))
    shutil.rmtree(big)

    def paste(back: Image.Image, picture: Image.Image, x: float, y: float) -> None:
        back.alpha_composite(picture, (round(x - picture.width / 2), round(y - picture.height / 2)))

    def save(path: Path, frames: list[Image.Image], ms: int) -> None:
        frames = [f.convert("RGB") for f in frames]
        frames[0].save(path, save_all=True, append_images=frames[1:], duration=ms, loop=0, disposal=1)

    guns = json.loads((root / "data/ship/guns.json").read_text(encoding="utf-8"))
    ships = {form: Image.open(root / f"assets/ships/chimera_{form}_top.png").convert("RGBA") for form in ("fighter", "guardian", "battloid")}
    step = 2                                       # ticks a frame of the moving picture: 30 a second
    for gun in GUNS:
        block, held = dict(guns[gun]["top_down"]), SHOTS[gun][3]
        block["every"] += block.get("charge", 0)      # a charged gun fires once a charge and a wait
        frames = []
        for tick in range(0, block["every"] * 6, step):
            back = Image.new("RGBA", (96, 150), BACK)
            for fired in range(-block["every"] * 12, tick + 1, block["every"]):      # the gun fires on every multiple of its wait
                age = tick - fired
                if age < 0 or (block["bullets"][0].get("life") and age > block["bullets"][0]["life"]):
                    continue
                for bullet in block["bullets"]:
                    x, y = flight(bullet, age)
                    paste(back, pictures[gun][(age // held) % len(pictures[gun])], 48 + x, 128 - y)
            paste(back, ships[guns[gun]["form"]], 48, 128)
            frames.append(back)
        save(a.out / f"{gun}.gif", frames, step * 1000 // 60)
    frames = []
    for tick in range(0, 96, step):
        back = Image.new("RGBA", (96, 96), BACK)
        for i, name in enumerate(("enemy_aim", "enemy_straight")):
            for k in range(3):
                paste(back, pictures[name][(tick // SHOTS[name][3]) % 2], 28 + i * 40, (tick * 1.5 + k * 40) % 120 - 12)
        frames.append(back)
    save(a.out / "enemy_shots.gif", frames, step * 1000 // 60)
    frames = []
    for frame in range(SHOTS["bomb"][2]):
        back = Image.new("RGBA", (256, 224), BACK)
        paste(back, pictures["bomb"][frame], 128, 150)
        paste(back, ships["fighter"], 128, 150)
        frames.append(back)
    still = Image.new("RGBA", (256, 224), BACK)
    paste(still, ships["fighter"], 128, 150)
    frames = [f.convert("RGB") for f in frames + [still]]
    frames[0].save(a.out / "bomb.gif", save_all=True, append_images=frames[1:], duration=[SHOTS["bomb"][3] * 1000 // 60] * (len(frames) - 1) + [900], loop=0, disposal=1)
    sheet = Image.new("RGBA", (sum(SHOTS[n][0] + 6 for n in SHOTS if n != "bomb") + 6, 30), BACK)
    x = 6
    for name in SHOTS:
        if name != "bomb":
            sheet.alpha_composite(pictures[name][0], (x, (30 - SHOTS[name][1]) // 2))
            x += SHOTS[name][0] + 6
    sheet.convert("RGB").save(a.out / "shots_side_by_side.png")
    # The engines on each hull that has them, moving: the hull with room astern for its flames.
    for hull, places in ENGINE_AT.items():
        source = root / f"tools/art/bought/boss_hull/boss_hull_{hull}.png"
        if not source.is_file():
            continue
        picture = Image.open(source).convert("RGBA")
        frames = []
        for tick in range(0, 24, step):
            back = Image.new("RGBA", (picture.width + 16, 176), BACK)
            back.alpha_composite(picture.crop((0, 0, picture.width, 134)), (8, 42))
            for kind, spots in places.items():
                frame = pictures[kind][(tick // ENGINES[kind][3]) % ENGINES[kind][2]]
                for x, y in spots:
                    if kind in FLAME_SCALE:       # the game's own rule (StageView.engine_corner): the foot row on the mouth
                        back.alpha_composite(frame, (8 + x - frame.width // 2, 42 + y - frame.height + 1))
                    else:
                        paste(back, frame, 8 + x + 0.5, 42 + y + 0.5)
            frames.append(back)
        save(a.out / f"engines_{hull}.gif", frames, step * 1000 // 60)
    if a.install:
        for name in SHOTS:
            for n, to in zip(names(name), installed(name)):
                (root / to).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(a.out / f"{n}.png", root / to)
        for name in ENGINES:
            for n, to in zip(names(name), engine_files(name)):
                (root / to).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(a.out / f"{n}.png", root / to)
    print(f"{len(every)} frames and {len(GUNS) + 2} moving pictures in {a.out}")
    return 0


if __name__ == "__main__":
    if bpy is not None:
        render_all(sys.argv[sys.argv.index("--") + 1])
    else:
        sys.exit(main())
