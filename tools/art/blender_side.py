"""Side view by the Blender route: the CHIMERA and the planes seen from the side, and what is new on the ground.
The ship and the planes are the same models the top-down pictures are made from (blender_ship.py,
blender_enemies.py), turned so the eye is beside them and a little above; nothing is redrawn. The machines on the
ground and the HISTONE BUNKER's parts are new models, built here straight in the picture's own plane.

  python tools/art/blender_side.py [--out <folder>] [--only ship|planes|ground|bunker]

Output, in tools/out/art/side/ unless told:
  chimera_<form>_side.png, _side_up.png, _side_down.png   level, nose up, nose down (ours points right)
  chimera_side_morph_<from>_<to>_1 .. _4                  the frames between two forms
  chimera_<form>_side_flip_1 .. _6                        coming about: half a loop with half a roll
  <plane>_side.png                                        the seven planes (theirs point left)
  tank.png, flak.png, missile_site.png, missile.png       the machines on the ground and the missile
  bunker_<part>.png, bunker_<part>_wreck.png              tower, battery, lift, mast, core
and for the approval page a moving picture of each thing that moves (.gif).
Nothing here is installed: the owner sees it first (docs/designs/phase-g.md section 6).

One unit is one pixel; the light comes from the top left.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import blender_enemies
import blender_ship
import side_models
from blender_ship import Model

OVERSIZE = 8
RAMPS = 5
BACK = (33, 58, 132, 255)
# How far the eye is above the wings' plane, in degrees: 0 would show a wing as a line.
ABOVE = 22.0
PITCH = 14.0
MORPH_STEPS = blender_ship.MORPH_STEPS
FLIP_STEPS = blender_ship.FLIP_STEPS
SHIP = 35            # the ship's picture before its outline: square, so a flip fits
FORMS = blender_ship.FORMS
# From the side a form is the top-down pose with two things more: how far the legs hang down from the hips
# (degrees), and how far the whole machine stands up from level flight (the Battloid flies leaning forward).
SIDE = {"fighter": {"leg_dip": 0.0, "stand": 0.0}, "guardian": {"leg_dip": 58.0, "stand": 0.0}, "battloid": {"leg_dip": -8.0, "stand": 74.0}}
# The Battloid from the side is its own model, standing (side_models.battloid): a frame's pose is then
# {"rig": how far it is crouched, 0 standing to 1 folded}. The frames between it and the other two forms start on
# the flying model rising (or end on it lying down) and pass to the standing one crouched: (model, how far).
RISE = {"leg_dip": 30.0, "stand": 62.0}
INTO_BATTLOID = [("fly", 0.35), ("fly", 0.75), ("rig", 0.8), ("rig", 0.4)]
OUT_OF_BATTLOID = [("rig", 0.4), ("rig", 0.8), ("fly", 0.7), ("fly", 0.3)]
PLANES = {enemy: size + 2 for enemy, (_kind, _scheme, size) in blender_enemies.ENEMIES.items()}
# The new things: name -> (width, height) before the outline.
GROUND, SHOTS, BUNKER, machine = side_models.GROUND, side_models.SHOTS, side_models.BUNKER, side_models.machine
COLORS = dict(blender_enemies.COLORS, track="#181c28", sand="#8c7c58", sand_light="#b8a880", sand_dark="#5c5038",
              stone="#687060", stone_light="#98a088", stone_dark="#40483c", warn="#f8b800", missile="#b048f0",
              spool="#f0c8f8", strand="#40e6bd", strand_dark="#103c48")

try:
    import bpy
except ImportError:
    bpy = None


def side_pose(form: str) -> dict:
    return dict(blender_ship.POSES[form], **SIDE[form])


def mix(a: dict, b: dict, share: float) -> dict:
    return {key: a[key] + (b[key] - a[key]) * share for key in a}


def ship_frames() -> list[tuple[str, dict, float, float]]:
    """(name, pose, turn in the picture's plane in degrees (nose up is positive), spin about its own long axis)."""
    out = []
    stand = {"rig": 0.0}
    for form in FORMS:
        pose = stand if form == "battloid" else side_pose(form)
        pitch = PITCH * (0.5 if form == "battloid" else 1.0)
        out += [(f"chimera_{form}_side", pose, 0.0, 0.0), (f"chimera_{form}_side_up", pose, pitch, 0.0), (f"chimera_{form}_side_down", pose, -pitch, 0.0)]
    risen = dict(blender_ship.POSES["battloid"], **RISE)
    for step in range(1, MORPH_STEPS + 1):
        out.append((f"chimera_side_morph_fighter_guardian_{step}", mix(side_pose("fighter"), side_pose("guardian"), step / (MORPH_STEPS + 1.0)), 0.0, 0.0))
    for step, (model, share) in enumerate(INTO_BATTLOID, 1):
        out.append((f"chimera_side_morph_guardian_battloid_{step}", mix(side_pose("guardian"), risen, share) if model == "fly" else {"rig": share}, 0.0, 0.0))
    for step, (model, share) in enumerate(OUT_OF_BATTLOID, 1):
        out.append((f"chimera_side_morph_battloid_fighter_{step}", mix(side_pose("fighter"), risen, share) if model == "fly" else {"rig": share}, 0.0, 0.0))
    for form in FORMS:
        for step in range(1, FLIP_STEPS + 1):
            share = step / (FLIP_STEPS + 1.0)
            if form == "battloid":
                # standing, a backflip is a whole turn head over heels, with half a twist about its own height
                out.append((f"chimera_{form}_side_flip_{step}", stand, 360.0 * share, 180.0 * share))
            else:
                out.append((f"chimera_{form}_side_flip_{step}", side_pose(form), 180.0 * share, 180.0 * share))
    return out


def rig_shapes(crouch: float, turn: float, spin: float) -> list:
    """The standing Battloid's shapes, spun about its own height and turned in the picture's plane."""
    t, s = math.radians(turn), math.radians(spin)
    out = []
    for verts, faces, color in side_models.battloid(crouch).shapes:
        moved = []
        for x, y, z in verts:
            x, z = x * math.cos(s) + z * math.sin(s), -x * math.sin(s) + z * math.cos(s)
            moved.append((x * math.cos(t) - (y - 1.0) * math.sin(t), 1.0 + x * math.sin(t) + (y - 1.0) * math.cos(t) - 1.2, z))
        out.append((moved, faces, color))
    return out


def swung(verts: list, pivot_y: float, pivot_z: float, degrees: float) -> list:
    """Points turned about a line across the ship (its X axis) through a pivot: above 0, what points forward rises
    and what trails behind hangs down."""
    a = math.radians(degrees)
    return [(x, pivot_y + (y - pivot_y) * math.cos(a) - (z - pivot_z) * math.sin(a), pivot_z + (y - pivot_y) * math.sin(a) + (z - pivot_z) * math.cos(a))
            for x, y, z in verts]


def dipped(model: Model, pose: dict) -> list:
    """The ship's shapes as the side view poses them: its legs hung down from the hips by the pose's leg_dip, and
    its gun pod kept level while the machine stands up (it always points forward). The legs and the gun are the
    shapes blender_ship.build marks. A dip and a stand of 0 change nothing."""
    dip, stand = pose.get("leg_dip", 0.0), pose.get("stand", 0.0)
    gun_points = [v for i in model.gun for v in model.shapes[i][0]]
    gun_y = sum(v[1] for v in gun_points) / max(1, len(gun_points))
    gun_z = sum(v[2] for v in gun_points) / max(1, len(gun_points))
    out = []
    for i, (verts, faces, color) in enumerate(model.shapes):
        if i in model.legs and dip != 0.0:
            verts = swung(verts, pose["leg_y"], -1.0, dip)
        elif i in model.gun and stand != 0.0:
            verts = swung(verts, gun_y, gun_z, -stand)
        out.append((verts, faces, color))
    return out


def seen_from_the_side(verts: list, faces_right: bool, turn: float = 0.0, roll: float = 0.0) -> list:
    """Points of a model whose nose is along +Y and whose top is +Z, as the side camera sees them: forward across
    the picture (to the right for ours, to the left for theirs), up the picture, the eye a little above."""
    spin = math.radians((90.0 - ABOVE) * (-1.0 if faces_right else 1.0) + roll)
    c, s = math.cos(spin), math.sin(spin)
    t = math.radians(turn)
    out = []
    for x, y, z in verts:
        x1, z1 = x * c + z * s, -x * s + z * c
        px, py = (y, -x1) if faces_right else (-y, x1)
        out.append((px * math.cos(t) - py * math.sin(t), px * math.sin(t) + py * math.cos(t), z1))
    return out


def machine_names() -> dict[str, tuple[int, int]]:
    out = dict(GROUND)
    for part, size in BUNKER.items():
        out[f"bunker_{part}"] = size
        out[f"bunker_{part}_wreck"] = size
    return out


def jobs(only: str = "") -> list[tuple[str, int, int]]:
    """Every picture to make: (name, width, height)."""
    out = []
    if only in ("", "ship"):
        out += [(name, SHIP, SHIP) for name, _pose, _turn, _roll in ship_frames()]
    if only in ("", "planes"):
        out += [(f"{enemy}_side", size, size) for enemy, size in PLANES.items()]
    if only in ("", "ground"):
        out += [(name, w, h) for name, (w, h) in list(GROUND.items()) + list(SHOTS.items())]
    if only in ("", "bunker"):
        out += [(name, w, h) for name, (w, h) in machine_names().items() if name.startswith("bunker_")]
    return out


def shapes_of(name: str) -> list:
    for frame, pose, turn, roll in ship_frames():
        if frame == name and "rig" in pose:
            return rig_shapes(pose["rig"], turn, roll)
        if frame == name:
            stand = pose.get("stand", 0.0)
            model = blender_ship.build(pose)
            return [(seen_from_the_side(verts, True, turn + stand, roll), faces, color) for verts, faces, color in dipped(model, pose)]
    if name.endswith("_side") and name[:-5] in blender_enemies.ENEMIES:
        kind, scheme, _size = blender_enemies.ENEMIES[name[:-5]]
        return [(seen_from_the_side(verts, False), faces, color) for verts, faces, color in blender_enemies.plane(kind, scheme).shapes]
    return machine(name).shapes


# ---- inside Blender ------------------------------------------------------------------------------------------------
def render_all(folder: str, only: str) -> None:
    blender_ship.COLORS.update(COLORS)
    blender_ship.setup(64)
    scene = bpy.context.scene
    for name, width, height in jobs(only):
        scene.render.resolution_x, scene.render.resolution_y = width * OVERSIZE, height * OVERSIZE
        scene.camera.data.ortho_scale = max(width, height)
        made = []
        for i, (verts, faces, color) in enumerate(shapes_of(name)):
            data = bpy.data.meshes.new(f"part{i}")
            data.from_pydata(verts, [], faces)
            data.materials.append(blender_ship.material(color))
            for poly in data.polygons:
                poly.use_smooth = False
            obj = bpy.data.objects.new(f"part{i}", data)
            scene.collection.objects.link(obj)
            made.append(obj)
        scene.render.filepath = str(Path(folder) / f"{name}.png")
        bpy.ops.render.render(write_still=True)
        for obj in made:
            data = obj.data
            bpy.data.objects.remove(obj)
            bpy.data.meshes.remove(data)
        print("RENDERED " + name)


# ---- outside Blender -----------------------------------------------------------------------------------------------
def command(blender: str, folder: Path, only: str) -> list[str]:
    return [blender, "--background", "--factory-startup", "--python", str(Path(__file__).resolve()), "--", str(folder), only or "all"]


def main(argv: list[str] | None = None) -> int:
    import argparse
    import shutil
    import subprocess
    from PIL import Image
    import blender_find
    import snes_convert
    root = Path(__file__).resolve().parents[2]
    ap = argparse.ArgumentParser(description="Make the side-view pictures by the Blender route.")
    ap.add_argument("--out", type=Path, default=root / "tools/out/art/side")
    ap.add_argument("--only", default="", choices=("", "ship", "planes", "ground", "bunker"))
    a = ap.parse_args(argv)
    a.out = a.out.resolve()
    try:
        blender = blender_find.find()
    except blender_find.BlenderNotFound as e:
        print(e)
        return 1
    big = a.out / "renders"
    big.mkdir(parents=True, exist_ok=True)
    done = subprocess.run(command(blender, big, a.only), capture_output=True, text=True, encoding="utf-8", errors="replace")
    wanted = jobs(a.only)
    missing = [n for n, _w, _h in wanted if not (big / f"{n}.png").is_file()]
    if done.returncode != 0 or missing:
        print(f"Blender did not render {', '.join(missing[:5]) or 'cleanly'}:\n" + (done.stdout + done.stderr)[-3000:])
        return 1
    got: dict[str, Image.Image] = {}
    for name, width, height in wanted:
        snes_convert.save(snes_convert.convert(snes_convert.load(big / f"{name}.png"), (width, height), RAMPS, outlined=True), a.out / f"{name}.png")
        got[name] = Image.open(a.out / f"{name}.png").convert("RGBA")
    shutil.rmtree(big)

    def moving(name: str, pictures: list[str], ms: int | list[int]) -> None:
        shown = []
        for picture in pictures:
            back = Image.new("RGBA", got[picture].size, BACK)
            back.alpha_composite(got[picture])
            shown.append(back.convert("RGB"))
        shown[0].save(a.out / f"{name}.gif", save_all=True, append_images=shown[1:], duration=ms, loop=0, disposal=1)

    made = 0
    if a.only in ("", "ship"):
        for form in FORMS:
            base = f"chimera_{form}_side"
            moving(f"{base}_pitch", [base, base + "_up", base, base + "_down"], [500, 400, 300, 400])
            moving(f"{base}_flip", [base] + [f"{base}_flip_{i}" for i in range(1, FLIP_STEPS + 1)], [500] + [200] * FLIP_STEPS)
        cycle, times = [], []
        for i, form in enumerate(FORMS):
            after = FORMS[(i + 1) % len(FORMS)]
            cycle += [f"chimera_{form}_side"] + [f"chimera_side_morph_{form}_{after}_{s}" for s in range(1, MORPH_STEPS + 1)]
            times += [700] + [50] * MORPH_STEPS
        moving("chimera_side_morph", cycle, times)
        moving("chimera_side_morph_slow", cycle, [900 if t > 100 else 260 for t in times])
        made += 8
    # One still sheet of each group that does not move, on the sky's color, for the page.
    sheets = {"ship": ("chimera_side_forms", [f"chimera_{form}_side" for form in FORMS]), "planes": ("planes_side", [f"{enemy}_side" for enemy in PLANES]),
              "ground": ("ground_machines", list(GROUND) + list(SHOTS)),
              "bunker": ("bunker_parts", [name for name in machine_names() if name.startswith("bunker_")])}
    for group, (sheet, names) in sheets.items():
        if a.only in ("", group):
            gap = 4
            width = sum(got[n].width for n in names) + gap * (len(names) + 1)
            height = max(got[n].height for n in names) + gap * 2
            page = Image.new("RGBA", (width, height), BACK)
            x = gap
            for n in names:
                page.alpha_composite(got[n], (x, height - gap - got[n].height))
                x += got[n].width + gap
            page.convert("RGB").save(a.out / f"{sheet}.png")
    print(f"{len(wanted)} pictures and {made} moving pictures in {a.out}")
    return 0


if __name__ == "__main__":
    if bpy is not None:
        args = sys.argv[sys.argv.index("--") + 1:]
        render_all(args[0], "" if args[1] == "all" else args[1])
    else:
        sys.exit(main())
