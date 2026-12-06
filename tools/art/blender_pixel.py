"""Side view's sprites by the Blender route, each built from the picture the owner picked (2026-12-05: "Use the
current selections and make them in blender with the same detail"). A model is the picked picture itself made
solid: every pixel is a small block of its own color, thicker toward the middle of the shape so the model has a
body when it turns. Seen level from the side, a model is its picture, pixel for pixel. Parts can be cut out by
the boxes in THINGS and hinged at their pivots, so Blender poses and turns them for the frames a picture alone
cannot give. The CHIMERA is one model of shared parts with its own tool, tools/art/blender_rig.py, which uses
this file's blocks, scene and color rule.

  python tools/art/blender_pixel.py [--out <folder>] [--only <thing>]

Output, in tools/out/art/pixel/ unless told: <frame>.png for every frame in frames(), and for the approval page
drone.gif. Nothing is installed.

Nothing is drawn on a bought picture: the vault's file is read, never written. A frame is rendered four times
too large and each pixel takes the color most of its samples show, so no new colors are made.
"""
import json
import math
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VAULT = "tools/art/bought/side/"
OVERSIZE = 4
ALPHA_CUT = 128
# How thick a model is at its middle, in pixels each side of the picture's plane.
DEPTH = 3.0
# The narrowest a rolling model is drawn, as a share of its width.
ROLL_THIN = 0.7
# name -> the picked picture, the frame's size, and its parts. A part: "boxes" [x0, y0, x1, y1] (the picture's
# pixels, both ends counted) that are cut out of the body, "pivot" [x, y] where it hinges, "layer" (above 0 is on
# the near side of the body, below 0 the far side). Pixels in no box are the part "body".
THINGS = {
    "drone": {"file": VAULT + "side_enemy_fighter_lite_2.png", "size": [56, 56], "parts": {}},
    "tank": {"file": VAULT + "side_tank_lite_2.png", "size": [72, 40], "parts": {}},
    "tower": {"file": VAULT + "side_tower_lite_2.png", "size": [56, 56], "parts": {}},
}
PITCH = {"drone": 14.0}
BACK = (164, 210, 238, 255)

try:
    import bpy
except ImportError:
    bpy = None


def pose(turn: float = 0.0, roll: float = 0.0, parts: dict | None = None, shift: tuple[float, float] = (0.0, 0.0)) -> dict:
    """A pose: the whole model's turn in the picture's plane (degrees, nose up is positive for a thing that faces
    right), its roll about its own length, each part's swing about its pivot, and a shift of the whole in pixels."""
    return {"turn": turn, "roll": roll, "parts": parts or {}, "shift": list(shift)}


def frames(only: str = "") -> list[tuple[str, str, dict]]:
    """Every frame as (file name, thing, pose)."""
    out: list[tuple[str, str, dict]] = []
    out += [("drone_side", "drone", pose()), ("drone_side_up", "drone", pose(-PITCH["drone"])), ("drone_side_down", "drone", pose(PITCH["drone"]))]
    out += [("tank_side", "tank", pose()), ("tower_side", "tower", pose())]
    return [f for f in out if only in ("", f[1])]


def part_of(thing: dict, x: int, y: int) -> str:
    for name, part in thing["parts"].items():
        for x0, y0, x1, y1 in part["boxes"]:
            if x0 <= x <= x1 and y0 <= y <= y1:
                return name
    return "body"


def parts_of(thing: dict, solid: list[tuple[int, int]]) -> dict[tuple[int, int], str]:
    """Which part each solid pixel belongs to. A part is one piece: of the pixels its boxes catch, only the largest
    joined group is the part, and the scraps (a corner of the body a box happened to cover) stay with the body."""
    out = {at: part_of(thing, *at) for at in solid}
    for name in thing["parts"]:
        left = {at for at, part in out.items() if part == name}
        groups: list[set] = []
        while left:
            group, edge = set(), [left.pop()]
            while edge:
                x, y = edge.pop()
                group.add((x, y))
                for near in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if near in left:
                        left.remove(near)
                        edge.append(near)
            groups.append(group)
        for group in sorted(groups, key=len)[:-1]:
            for at in group:
                out[at] = "body"
    return out


def depths(solid: list[list[bool]]) -> list[list[float]]:
    """How thick the model is at each solid pixel: 1 at the picture's edge, a step more each pixel inward, to DEPTH."""
    h, w = len(solid), len(solid[0])
    out = [[0.0] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if not solid[y][x]:
                continue
            reach = 1
            while reach < DEPTH and all(0 <= y + dy < h and 0 <= x + dx < w and solid[y + dy][x + dx]
                                        for dx, dy in ((reach, 0), (-reach, 0), (0, reach), (0, -reach))):
                reach += 1
            out[y][x] = float(reach)
    return out


def rolled(roll: float, stands: bool) -> tuple[float, float, float]:
    """A roll about the model's own length (its height, for one that stands) as the old sprite trick: the picture
    narrows across that length, never thinner than ROLL_THIN, and past a quarter turn shows its other side."""
    across = math.cos(math.radians(roll))
    across = math.copysign(max(abs(across), ROLL_THIN), across if across != 0.0 else 1.0)
    return (across, 1.0, 1.0) if stands else (1.0, across, 1.0)


# ---- inside Blender ------------------------------------------------------------------------------------------------
def _linear(c: int) -> float:
    v = c / 255.0
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def _material(color: tuple[int, int, int], made: dict):
    if color in made:
        return made[color]
    mat = bpy.data.materials.new("c%02x%02x%02x" % color)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    nodes.clear()
    emit = nodes.new("ShaderNodeEmission")
    emit.inputs["Color"].default_value = (_linear(color[0]), _linear(color[1]), _linear(color[2]), 1.0)
    out = nodes.new("ShaderNodeOutputMaterial")
    mat.node_tree.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    made[color] = mat
    return mat


def mesh_of(name: str, cells: list, px: float, py: float, materials: dict):
    """Cells ([x, y, red, green, blue, depth]) as one mesh of blocks, its origin at the picture's point (px, py)."""
    verts, faces, slots, colors = [], [], [], []
    for x, y, r, g, b, deep in cells:
        color = (r, g, b)
        x0, y0 = x - px, py - y - 1.0
        base = len(verts)
        verts += [(x0, y0, -deep), (x0 + 1, y0, -deep), (x0 + 1, y0 + 1, -deep), (x0, y0 + 1, -deep),
                  (x0, y0, deep), (x0 + 1, y0, deep), (x0 + 1, y0 + 1, deep), (x0, y0 + 1, deep)]
        for face in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            faces.append(tuple(base + i for i in face))
            if color not in colors:
                colors.append(color)
            slots.append(colors.index(color))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    for color in colors:
        mesh.materials.append(_material(color, materials))
    for polygon, slot in zip(mesh.polygons, slots):
        polygon.material_index = slot
    return mesh


def scene_for_pixels():
    """An empty scene that renders blocks as their own flat colors, one sample a pixel: (scene, camera)."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    cam = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    cam.data.type = "ORTHO"
    cam.location = (0.0, 0.0, 300.0)
    cam.data.clip_end = 800.0
    scene.collection.objects.link(cam)
    scene.camera = cam
    engines = [e.identifier for e in type(scene.render).bl_rna.properties["engine"].enum_items]
    scene.render.engine = next(e for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT", "BLENDER_WORKBENCH") if e in engines)
    scene.eevee.taa_render_samples = 1
    scene.render.film_transparent = True
    scene.render.filter_size = 0.01
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "Standard"
    return scene, cam


def _build(name: str, thing: dict, pixels: dict, materials: dict) -> dict:
    """The thing's parts as objects hinged at their pivots under one root at the picture's middle."""
    w, h = pixels["size"]
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    cells: dict[str, list] = {}
    which = parts_of(thing, [(c[0], c[1]) for c in pixels["cells"]])
    for x, y, r, g, b, deep in pixels["cells"]:
        cells.setdefault(which[(x, y)], []).append((x, y, (r, g, b), deep))
    objects = {"root": root}
    for part, listed in cells.items():
        spec = thing["parts"].get(part, {"pivot": [w / 2.0, h / 2.0], "layer": 0})
        px, py = spec["pivot"]
        mesh = mesh_of(f"{name}_{part}", [[x, y, *color, deep] for x, y, color, deep in listed], px, py, materials)
        obj = bpy.data.objects.new(f"{name}_{part}", mesh)
        obj.parent = root
        # the part's own layer lifts it clear of the body it lies on, toward the camera or away
        obj.location = (px - w / 2.0, h / 2.0 - py, spec["layer"] * (2.0 * DEPTH + 0.5))
        bpy.context.scene.collection.objects.link(obj)
        objects[part] = obj
    return objects


def render_all(folder: str, job_file: str) -> None:
    job = json.loads(Path(job_file).read_text(encoding="utf-8"))
    scene, cam = scene_for_pixels()
    materials: dict = {}
    built: dict[str, dict] = {}
    for name, thing in THINGS.items():
        if name in job["pixels"]:
            built[name] = _build(name, thing, job["pixels"][name], materials)
            built[name]["root"].location = (0.0, 5000.0, 0.0)
    for file_name, name, how in job["frames"]:
        objects, (width, height) = built[name], THINGS[name]["size"]
        scene.render.resolution_x, scene.render.resolution_y = width * OVERSIZE, height * OVERSIZE
        scene.render.resolution_percentage = 100
        cam.data.ortho_scale = max(width, height)
        root = objects["root"]
        root.location = (how["shift"][0], how["shift"][1], 0.0)
        root.rotation_euler = (0.0, 0.0, math.radians(how["turn"]))
        root.scale = rolled(how["roll"], THINGS[name].get("stands", False))
        for part, obj in objects.items():
            if part != "root":
                obj.rotation_euler = (0.0, 0.0, math.radians(how["parts"].get(part, 0.0)))
        scene.render.filepath = str(Path(folder) / f"{file_name}.png")
        bpy.ops.render.render(write_still=True)
        root.location = (0.0, 5000.0, 0.0)
        print(f"RENDERED {file_name}")


# ---- outside Blender -----------------------------------------------------------------------------------------------
def read_pixels(name: str) -> dict:
    """A thing's picked picture as the cells Blender builds."""
    return read_pixels_of(ROOT / THINGS[name]["file"])


def read_pixels_of(path: Path) -> dict:
    """A picture as the cells Blender builds: [x, y, red, green, blue, depth] for each solid pixel."""
    from PIL import Image
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import snes_convert
    picture = Image.open(path).convert("RGBA")
    w, h = picture.size
    data = picture.load()
    solid = [[data[x, y][3] >= ALPHA_CUT for x in range(w)] for y in range(h)]
    deep = depths(solid)
    # the game's colors are 15-bit: the blocks are given the rounded color, as the picture is when it is installed
    cells = [[x, y, *(int(v) for v in snes_convert.to15(data[x, y][:3])), deep[y][x]] for y in range(h) for x in range(w) if solid[y][x]]
    return {"size": [w, h], "cells": cells}


def settle(big, width: int, height: int, palette: list[tuple[int, int, int]]):
    """A frame rendered OVERSIZE times too large, taken to its size: each pixel is solid if half its samples are,
    and takes the color most of them show, moved to the nearest color of the picked picture."""
    from PIL import Image
    src = big.convert("RGBA").load()
    out = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    put = out.load()
    near: dict = {}
    for y in range(height):
        for x in range(width):
            seen = [src[x * OVERSIZE + i, y * OVERSIZE + j] for j in range(OVERSIZE) for i in range(OVERSIZE)]
            hard = [s[:3] for s in seen if s[3] >= ALPHA_CUT]
            if len(hard) * 2 < len(seen):
                continue
            color = Counter(hard).most_common(1)[0][0]
            if color not in near:
                near[color] = min(palette, key=lambda p: (p[0] - color[0]) ** 2 + (p[1] - color[1]) ** 2 + (p[2] - color[2]) ** 2)
            put[x, y] = (*near[color], 255)
    return out


def command(blender: str, folder: Path, job: Path) -> list[str]:
    return [blender, "--background", "--factory-startup", "--python", str(Path(__file__).resolve()), "--", str(folder), str(job)]


def main(argv: list[str] | None = None) -> int:
    import argparse
    import shutil
    import subprocess
    from PIL import Image
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import blender_find
    import snes_convert
    ap = argparse.ArgumentParser(description="Make side view's sprites in Blender from the pictures the owner picked.")
    ap.add_argument("--out", type=Path, default=ROOT / "tools/out/art/pixel")
    ap.add_argument("--only", default="", choices=("",) + tuple(THINGS))
    a = ap.parse_args(argv)
    a.out = a.out.resolve()
    try:
        blender = blender_find.find()
    except blender_find.BlenderNotFound as e:
        print(e)
        return 1
    wanted = frames(a.only)
    used = sorted({thing for _f, thing, _p in wanted})
    pixels = {name: read_pixels(name) for name in used}
    big = a.out / "renders"
    big.mkdir(parents=True, exist_ok=True)
    job = big / "job.json"
    job.write_text(json.dumps({"pixels": pixels, "frames": wanted}), encoding="utf-8")
    done = subprocess.run(command(blender, big, job), capture_output=True, text=True, encoding="utf-8", errors="replace")
    missing = [f for f, _t, _p in wanted if not (big / f"{f}.png").is_file()]
    if done.returncode != 0 or missing:
        print(f"Blender did not render {', '.join(missing[:5]) or 'cleanly'}:\n" + (done.stdout + done.stderr)[-3000:])
        return 1
    made: dict[str, Image.Image] = {}
    for file_name, thing, _pose in wanted:
        palette = sorted({tuple(cell[2:5]) for cell in pixels[thing]["cells"]})
        width, height = THINGS[thing]["size"]
        picture = settle(Image.open(big / f"{file_name}.png"), width, height, palette)
        picture.save(a.out / f"{file_name}.png")
        made[file_name] = picture
    shutil.rmtree(big)

    def moving(path: Path, names: list[str], ms: int, size: tuple[int, int]) -> None:
        shown = []
        for n in names:
            back = Image.new("RGBA", size, BACK)
            back.alpha_composite(made[n], ((size[0] - made[n].width) // 2, (size[1] - made[n].height) // 2))
            shown.append(back.convert("RGB"))
        shown[0].save(path, save_all=True, append_images=shown[1:], duration=ms, loop=0, disposal=1)

    if "drone" in used:
        moving(a.out / "drone.gif", ["drone_side"] * 3 + ["drone_side_up"] * 3 + ["drone_side"] * 3 + ["drone_side_down"] * 3, 130, (56, 56))
    print(f"{len(wanted)} frames in {a.out}")
    return 0


if __name__ == "__main__":
    if bpy is not None:
        render_all(sys.argv[sys.argv.index("--") + 1], sys.argv[sys.argv.index("--") + 2])
    else:
        sys.exit(main())
