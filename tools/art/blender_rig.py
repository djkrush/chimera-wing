"""The CHIMERA from the side as one Blender model that transforms (the owner, 2026-12-05: "the fighter, guardian,
and battleoid need to be rendered in blender so it can transform smoothly"). One set of parts serves all three
forms: the jet's nose and its rear (wings, tail, engines), the torso with the head, the arm with the gun pod, and
two legs with a knee each. A form is a pose of those parts, and a frame between two forms is a pose part of the way
from one to the other, so every part can be followed through a change.

  python tools/art/blender_rig.py [--out <folder>]

The parts are cut from the pictures the owner picked (the Fighter for the jet, the Battloid for the torso, arm
and legs) and made solid as tools/art/blender_pixel.py does: a block for every pixel in its color. Nothing is
drawn on a bought picture. The Fighter, level, is its picked picture exactly. The Guardian and the Battloid are
poses of this model, not their picked pictures.

A part that a form does not show is folded small behind the body (the torso, arm and legs behind the fuselage in
the Fighter; the nose behind the torso in the Battloid) and grows to its size as it swings out.

Output, in tools/out/art/rig/ unless told: the same file names the game draws (chimera_<form>_side, _up, _down,
_flip_1..6, chimera_side_morph_<from>_<to>_1..N), and for the approval page forms.gif, forms_slow.gif and a
moving picture of each form (nose up and down, coming about). Nothing is installed.
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import blender_pixel                                                                         # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
FIGHTER = blender_pixel.VAULT + "side_ship_fighter_lite_3.png"
BATTLOID = blender_pixel.VAULT + "side_ship_battloid_lite_0.png"
SIZE = 88
FORMS = ("fighter", "guardian", "battloid")
MORPH_STEPS = 8
FLIP_STEPS = 6
PITCH = {"fighter": 14.0, "guardian": 12.0, "battloid": 8.0}
STANDS = ("battloid",)
# name -> the picture it is cut from, the boxes [x0, y0, x1, y1] that are it (the picture's pixels, both ends
# counted; of what they catch, the largest joined group), where it hinges, and the part it hangs from. In a
# picture, an earlier part takes a pixel before a later one.
PARTS = {
    "rear": {"file": FIGHTER, "boxes": [[0, 0, 35, 31]], "pivot": [36, 17]},
    "front": {"file": FIGHTER, "boxes": [[36, 0, 63, 31]], "pivot": [36, 17]},
    "arm": {"file": BATTLOID, "boxes": [[28, 15, 47, 24]], "pivot": [29, 20]},
    "thigh_far": {"file": BATTLOID, "boxes": [[14, 28, 25, 41]], "pivot": [21, 30]},
    "shin_far": {"file": BATTLOID, "boxes": [[4, 42, 24, 63]], "pivot": [18, 42], "parent": "thigh_far"},
    "thigh_near": {"file": BATTLOID, "boxes": [[26, 28, 38, 41]], "pivot": [30, 30]},
    "shin_near": {"file": BATTLOID, "boxes": [[25, 42, 47, 63]], "pivot": [33, 42], "parent": "thigh_near"},
    "torso": {"file": BATTLOID, "boxes": [[17, 0, 40, 29], [13, 15, 16, 26]], "pivot": [24, 22]},
}
# A pose: part -> [x, y, turn, layer, size]. x, y: where the part's hinge is in the frame (a part that hangs from
# another ignores them); turn in degrees, counter-clockwise; layer: above 0 is nearer than the jet, below 0
# farther; size: 1 is the part's own size.
POSES = {
    "fighter": {"rear": [48, 45, 0, 0, 1], "front": [48, 45, 0, 0, 1], "torso": [38, 45, -90, -3, 0.55], "arm": [40, 46, 0, -3, 0.55],
                "thigh_far": [44, 47, -90, -3, 0.55], "shin_far": [0, 0, 0, -3, 1], "thigh_near": [46, 45, -90, -3, 0.55], "shin_near": [0, 0, 0, -3, 1]},
    "guardian": {"rear": [48, 36, 0, 0, 1], "front": [48, 36, 0, 0, 1], "torso": [38, 36, -90, -3, 0.55], "arm": [50, 41, 0, 2, 1],
                 "thigh_far": [34, 40, 40, -1, 1], "shin_far": [0, 0, -62, -1, 1], "thigh_near": [40, 41, 40, 1, 1], "shin_near": [0, 0, -62, 1, 1]},
    "battloid": {"rear": [31, 25, 60, -2, 0.8], "front": [44, 30, -90, -3, 0.6], "torso": [44, 36, 0, 0, 1], "arm": [49, 34, 0, 2, 1],
                 "thigh_far": [41, 44, 0, -1, 1], "shin_far": [0, 0, 0, -1, 1], "thigh_near": [50, 44, 0, 1, 1], "shin_near": [0, 0, 0, 1, 1]},
}
BACK = (164, 210, 238, 255)

try:
    import bpy
except ImportError:
    bpy = None


def mix(a: dict, b: dict, share: float) -> dict:
    """The pose `share` of the way from one pose to another: every number of every part moves evenly."""
    return {part: [a[part][i] + (b[part][i] - a[part][i]) * share for i in range(5)] for part in a}


def frames() -> list[tuple[str, dict, float, float, bool]]:
    """Every frame as (file name, pose, the whole model's turn in the picture's plane, its roll, whether it stands)."""
    out = []
    for form in FORMS:
        stands = form in STANDS
        out += [(f"chimera_{form}_side", POSES[form], 0.0, 0.0, stands), (f"chimera_{form}_side_up", POSES[form], PITCH[form], 0.0, stands),
                (f"chimera_{form}_side_down", POSES[form], -PITCH[form], 0.0, stands)]
        for step in range(1, FLIP_STEPS + 1):
            share = step / (FLIP_STEPS + 1.0)
            out.append((f"chimera_{form}_side_flip_{step}", POSES[form], (360.0 if stands else 180.0) * share, 180.0 * share, stands))
    for a, b in (("fighter", "guardian"), ("guardian", "battloid"), ("battloid", "fighter")):
        for step in range(1, MORPH_STEPS + 1):
            out.append((f"chimera_side_morph_{a}_{b}_{step}", mix(POSES[a], POSES[b], step / (MORPH_STEPS + 1.0)), 0.0, 0.0, False))
    return out


def cut(solid: set, taken: set, boxes: list) -> set:
    """The pixels of one part: of the free solid pixels its boxes catch, the largest joined group."""
    left = {(x, y) for x, y in solid - taken if any(x0 <= x <= x1 and y0 <= y <= y1 for x0, y0, x1, y1 in boxes)}
    best: set = set()
    while left:
        group, edge = set(), [left.pop()]
        while edge:
            x, y = edge.pop()
            group.add((x, y))
            for near in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if near in left:
                    left.remove(near)
                    edge.append(near)
        if len(group) > len(best):
            best = group
    return best


def read_parts() -> dict:
    """Every part as the cells Blender builds: [x, y, red, green, blue, depth] for each of its pixels."""
    out: dict = {}
    taken: dict[str, set] = {}
    pictures: dict[str, dict] = {}
    for name, part in PARTS.items():
        if part["file"] not in pictures:
            whole = blender_pixel.read_pixels_of(ROOT / part["file"])
            pictures[part["file"]] = {(c[0], c[1]): c for c in whole["cells"]}
            taken[part["file"]] = set()
        cells = pictures[part["file"]]
        mine = cut(set(cells), taken[part["file"]], part["boxes"])
        taken[part["file"]] |= mine
        # a part is thick by its own shape, not by the picture it was cut from
        w = max(x for x, _y in cells) + 1
        h = max(y for _x, y in cells) + 1
        deep = blender_pixel.depths([[(x, y) in mine for x in range(w)] for y in range(h)])
        out[name] = [[x, y, *cells[(x, y)][2:5], deep[y][x]] for x, y in sorted(mine)]
    return out


# ---- inside Blender ------------------------------------------------------------------------------------------------
def render_all(folder: str, job_file: str) -> None:
    job = json.loads(Path(job_file).read_text(encoding="utf-8"))
    scene, cam = blender_pixel.scene_for_pixels()
    materials: dict = {}
    root = bpy.data.objects.new("root", None)
    scene.collection.objects.link(root)
    objects: dict = {}
    for name, part in PARTS.items():
        px, py = part["pivot"]
        obj = bpy.data.objects.new(name, blender_pixel.mesh_of(name, job["parts"][name], px, py, materials))
        scene.collection.objects.link(obj)
        objects[name] = obj
    for name, part in PARTS.items():
        above = part.get("parent")
        objects[name].parent = objects[above] if above else root
        if above:
            objects[name].location = (part["pivot"][0] - PARTS[above]["pivot"][0], PARTS[above]["pivot"][1] - part["pivot"][1], 0.0)
    scene.render.resolution_x = scene.render.resolution_y = SIZE * blender_pixel.OVERSIZE
    scene.render.resolution_percentage = 100
    cam.data.ortho_scale = SIZE
    for file_name, how, turn, roll, stands in job["frames"]:
        root.rotation_euler = (0.0, 0.0, math.radians(turn))
        root.scale = blender_pixel.rolled(roll, stands)
        for name, (x, y, swing, layer, size) in how.items():
            obj = objects[name]
            height = layer * (2.0 * blender_pixel.DEPTH + 0.5)
            if PARTS[name].get("parent"):
                # it stays on its hinge; only its own layer is set, against the part it hangs from
                obj.location.z = height - how[PARTS[name]["parent"]][3] * (2.0 * blender_pixel.DEPTH + 0.5)
            else:
                obj.location = (x - SIZE / 2.0, SIZE / 2.0 - y, height)
            obj.rotation_euler = (0.0, 0.0, math.radians(swing))
            obj.scale = (size, size, 1.0)
        scene.render.filepath = str(Path(folder) / f"{file_name}.png")
        bpy.ops.render.render(write_still=True)
        print(f"RENDERED {file_name}")


# ---- outside Blender -----------------------------------------------------------------------------------------------
def main(argv: list[str] | None = None) -> int:
    import argparse
    import shutil
    import subprocess
    from PIL import Image
    import blender_find
    ap = argparse.ArgumentParser(description="Make the CHIMERA from the side as one Blender model that transforms.")
    ap.add_argument("--out", type=Path, default=ROOT / "tools/out/art/rig")
    a = ap.parse_args(argv)
    a.out = a.out.resolve()
    try:
        blender = blender_find.find()
    except blender_find.BlenderNotFound as e:
        print(e)
        return 1
    wanted = frames()
    parts = read_parts()
    big = a.out / "renders"
    big.mkdir(parents=True, exist_ok=True)
    job = big / "job.json"
    job.write_text(json.dumps({"parts": parts, "frames": wanted}), encoding="utf-8")
    run = [blender, "--background", "--factory-startup", "--python", str(Path(__file__).resolve()), "--", str(big), str(job)]
    done = subprocess.run(run, capture_output=True, text=True, encoding="utf-8", errors="replace")
    missing = [f[0] for f in wanted if not (big / f"{f[0]}.png").is_file()]
    if done.returncode != 0 or missing:
        print(f"Blender did not render {', '.join(missing[:5]) or 'cleanly'}:\n" + (done.stdout + done.stderr)[-3000:])
        return 1
    palette = sorted({tuple(cell[2:5]) for cells in parts.values() for cell in cells})
    made: dict[str, Image.Image] = {}
    for frame in wanted:
        made[frame[0]] = blender_pixel.settle(Image.open(big / f"{frame[0]}.png"), SIZE, SIZE, palette)
        made[frame[0]].save(a.out / f"{frame[0]}.png")
    shutil.rmtree(big)

    def moving(path: Path, names: list[str], ms: int) -> None:
        shown = []
        for n in names:
            back = Image.new("RGBA", (SIZE, SIZE), BACK)
            back.alpha_composite(made[n])
            shown.append(back.convert("RGB"))
        shown[0].save(path, save_all=True, append_images=shown[1:], duration=ms, loop=0, disposal=1)

    order = []
    for x, y in (("fighter", "guardian"), ("guardian", "battloid"), ("battloid", "fighter")):
        order += [f"chimera_{x}_side"] * 10 + [f"chimera_side_morph_{x}_{y}_{s}" for s in range(1, MORPH_STEPS + 1)]
    moving(a.out / "forms.gif", order, 33)
    moving(a.out / "forms_slow.gif", order, 200)
    for form in FORMS:
        level, up, down = f"chimera_{form}_side", f"chimera_{form}_side_up", f"chimera_{form}_side_down"
        moving(a.out / f"{form}.gif", [level] * 3 + [up] * 3 + [level] * 3 + [down] * 3, 130)
        moving(a.out / f"{form}_about.gif", [level] * 4 + [f"chimera_{form}_side_flip_{s}" for s in range(1, FLIP_STEPS + 1)] + [level] * 4, 70)
    print(f"{len(wanted)} frames in {a.out}")
    return 0


if __name__ == "__main__":
    if bpy is not None:
        render_all(sys.argv[sys.argv.index("--") + 1], sys.argv[sys.argv.index("--") + 2])
    else:
        sys.exit(main())
