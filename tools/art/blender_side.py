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
PLANES = {enemy: size + 2 for enemy, (_kind, _scheme, size) in blender_enemies.ENEMIES.items()}
# The new things: name -> (width, height) before the outline.
GROUND = {"tank": (21, 13), "flak": (17, 15), "missile_site": (21, 13), "missile": (11, 5)}
# The flak gun's shell: an enemy shot, not an enemy. It flies point up.
SHOTS = {"flak_shot": (3, 7)}
BUNKER = {"tower": (29, 29), "battery": (25, 19), "lift": (29, 17), "mast": (13, 21), "core": (29, 29)}
COLORS = dict(blender_enemies.COLORS, track="#181c28", sand="#8c7c58", sand_light="#b8a880", sand_dark="#5c5038",
              stone="#687060", stone_light="#98a088", stone_dark="#40483c", warn="#f8b800", missile="#b048f0",
              spool="#f0c8f8", strand="#40e6bd")

try:
    import bpy
except ImportError:
    bpy = None


def side_pose(form: str) -> dict:
    return dict(blender_ship.POSES[form], **SIDE[form])


def mix(a: dict, b: dict, share: float) -> dict:
    return {key: a[key] + (b[key] - a[key]) * share for key in a}


def ship_frames() -> list[tuple[str, dict, float, float]]:
    """(name, pose, turn in the picture's plane in degrees (nose up is positive), roll about its own length)."""
    out = []
    for form in FORMS:
        pose = side_pose(form)
        out += [(f"chimera_{form}_side", pose, 0.0, 0.0), (f"chimera_{form}_side_up", pose, PITCH, 0.0), (f"chimera_{form}_side_down", pose, -PITCH, 0.0)]
    for i, form in enumerate(FORMS):
        after = FORMS[(i + 1) % len(FORMS)]
        for step in range(1, MORPH_STEPS + 1):
            out.append((f"chimera_side_morph_{form}_{after}_{step}", mix(side_pose(form), side_pose(after), step / (MORPH_STEPS + 1.0)), 0.0, 0.0))
    for form in FORMS:
        for step in range(1, FLIP_STEPS + 1):
            share = step / (FLIP_STEPS + 1.0)
            out.append((f"chimera_{form}_side_flip_{step}", side_pose(form), 180.0 * share, 180.0 * share))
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


def machine(name: str) -> Model:
    """A machine on the ground or a part of the bunker, built in the picture's own plane: X to the right, Y up,
    Z toward the eye. Theirs face left. Its foot is at the bottom of the picture."""
    m = Model()
    wreck = name.endswith("_wreck")
    base = name[:-6] if wreck else name
    body, light, dark, lamp, steel = ("burnt", "burnt_light", "burnt", "ember", "burnt") if wreck else ("hull", "hull_light", "hull_dark", "glow", "metal")

    def barrel(x: float, y: float, length: float, angle: float, thick: float = 0.9, color: str = "hull_light") -> None:
        m.move, m.turn = (x, y, 2.0), angle
        m.loft([(0.0, thick, thick, 0.0), (length, thick * 0.85, thick * 0.85, 0.0)], color)
        m.loft([(length - 1.2, thick * 1.3, thick * 1.3, 0.0), (length, thick * 1.3, thick * 1.3, 0.0)], "white" if not wreck else "burnt_light")
        m.move, m.turn = (0.0, 0.0, 0.0), 0.0

    if base == "tank":
        m.slab([(-10.0, -6.5), (-10.0, -3.5), (-8.0, -2.0), (8.0, -2.0), (10.0, -3.5), (10.0, -6.5)], 0.0, 3.0, "track")
        for x in (-7.0, -3.5, 0.0, 3.5, 7.0):
            m.slab(blender_enemies.disc(1.4, 8), 3.0, 3.4, "metal")
            m.shapes[-1] = ([(vx + x, vy - 4.6, vz) for vx, vy, vz in m.shapes[-1][0]], m.shapes[-1][1], m.shapes[-1][2])
        m.slab([(-9.0, -2.0), (-7.0, 1.0), (7.5, 1.0), (9.5, -2.0)], 0.5, 3.6, "hull")
        m.slab([(-3.0, 1.0), (-2.0, 4.6), (4.0, 4.6), (5.0, 1.0)], 0.8, 3.9, "hull_light")
        m.box(1.0, 3.0, 4.0, 0.9, 0.7, 0.2, "glow")
        barrel(-2.5, 3.0, 8.0, 68.0)
    elif base == "flak":
        m.slab([(-8.0, -7.5), (-8.0, -4.5), (8.0, -4.5), (8.0, -7.5)], 0.0, 3.0, "hull_dark")
        m.slab([(-6.0, -4.5), (-4.5, -0.5), (4.5, -0.5), (6.0, -4.5)], 0.4, 3.4, "hull")
        m.slab(blender_enemies.disc(3.2, 10), 0.8, 3.8, "hull_light")
        m.box(0.0, 0.0, 4.0, 0.9, 0.9, 0.2, "glow")
        for x in (-1.6, 1.6):
            barrel(x, 1.0, 6.5, 0.0, 0.7)
    elif base == "missile_site":
        m.slab([(-10.0, -6.5), (-10.0, -4.0), (10.0, -4.0), (10.0, -6.5)], 0.0, 3.0, "hull_dark")
        m.slab([(-8.0, -4.0), (-8.0, -1.5), (4.0, -1.5), (6.0, -4.0)], 0.4, 3.4, "hull")
        m.box(6.5, -2.0, 2.0, 1.6, 2.0, 1.4, "hull_light", bevel=0.3)
        m.box(6.5, -1.4, 3.5, 0.8, 0.6, 0.2, "glow")
        # the rail, tilted up toward the left, with one missile on it
        m.move, m.turn = (2.0, -1.0, 2.0), 62.0
        m.box(0.0, 4.0, 0.0, 0.7, 5.5, 0.6, "metal")
        m.loft([(1.0, 1.3, 1.3, 1.4), (7.0, 1.3, 1.3, 1.4), (9.6, 0.2, 0.2, 1.4)], "white")
        m.loft([(1.0, 1.5, 1.5, 1.4), (2.2, 1.4, 1.4, 1.4)], "missile")
        m.move, m.turn = (0.0, 0.0, 0.0), 0.0
    elif base == "missile":
        # it points left; the game turns it to its flight
        m.turn = 90.0
        m.loft([(-5.0, 1.2, 1.2, 0.0), (2.0, 1.6, 1.6, 0.0), (5.4, 0.2, 0.2, 0.0)], "white")
        m.loft([(-5.4, 1.9, 1.9, 0.0), (-3.6, 1.5, 1.5, 0.0)], "missile")
        m.loft([(1.2, 1.7, 1.7, 0.0), (2.2, 1.7, 1.7, 0.0)], "missile")
        m.turn = 0.0
    elif base == "flak_shot":
        m.loft([(-3.4, 1.4, 1.4, 0.0), (1.0, 1.4, 1.4, 0.0), (3.4, 0.3, 0.3, 0.0)], "warn")
        m.loft([(-3.5, 1.0, 1.0, 0.6), (-1.5, 1.0, 1.0, 0.6)], "white")
    elif base == "bunker_tower":
        # the head of a gun tower: a plinth, an armored house, a twin gun toward the left and upward
        m.slab([(-13.0, -14.5), (-13.0, -10.5), (13.0, -10.5), (13.0, -14.5)], 0.0, 4.0, "stone_dark" if not wreck else "burnt")
        m.slab([(-11.0, -10.5), (-11.0, -8.5), (11.0, -8.5), (11.0, -10.5)], 0.3, 4.4, "stone_light" if not wreck else "burnt_light")
        if wreck:
            m.slab([(-9.0, -8.5), (-7.0, -3.0), (-1.0, -5.0), (3.0, -1.5), (8.0, -6.0), (9.0, -8.5)], 0.5, 4.0, body)
            m.box(-2.0, -6.0, 4.2, 1.6, 1.0, 0.2, lamp)
            m.box(4.5, -5.0, 4.2, 1.0, 0.8, 0.2, lamp)
            barrel(-6.0, -6.0, 7.0, 118.0, 1.0, "burnt_light")
        else:
            m.slab([(-9.0, -8.5), (-10.0, 0.0), (-6.0, 6.0), (6.0, 6.0), (10.0, 1.0), (9.0, -8.5)], 0.5, 4.6, body,
                   ridge=[(-8.0, -8.0, 4.6), (-8.8, 0.0, 4.6), (-5.4, 5.0, 4.6), (5.4, 5.0, 4.6), (8.8, 1.0, 4.6), (8.0, -8.0, 4.6)])
            m.slab([(-5.0, 6.0), (-3.0, 9.0), (4.0, 9.0), (6.0, 6.0)], 0.9, 4.2, light)
            m.box(1.0, 7.4, 4.4, 2.0, 0.6, 0.2, lamp)
            m.box(0.0, -3.0, 4.8, 7.0, 0.5, 0.2, "red")
            m.box(-6.5, 1.5, 5.0, 2.2, 2.6, 0.5, steel)
            for dy in (-1.2, 1.6):
                barrel(-7.0, 1.2 + dy, 9.0, 72.0, 0.9)
    elif base == "bunker_battery":
        m.slab([(-12.0, -9.5), (-12.0, -5.0), (12.0, -5.0), (12.0, -9.5)], 0.0, 4.0, "stone_dark" if not wreck else "burnt")
        if wreck:
            m.slab([(-10.0, -5.0), (-8.0, -1.0), (-2.0, -3.0), (5.0, 0.0), (10.0, -5.0)], 0.5, 4.0, body)
            m.box(0.0, -3.0, 4.2, 2.0, 0.8, 0.2, lamp)
        else:
            m.slab([(-10.0, -5.0), (-10.0, 6.0), (-6.0, 9.0), (8.0, 9.0), (10.0, 6.0), (10.0, -5.0)], 0.5, 4.4, body,
                   ridge=[(-9.0, -4.5, 4.4), (-9.0, 5.6, 4.4), (-5.6, 8.0, 4.4), (7.4, 8.0, 4.4), (9.0, 5.6, 4.4), (9.0, -4.5, 4.4)])
            for row, y in enumerate((5.0, 1.0, -3.0)):
                for x in (-6.0, -1.0, 4.0):
                    m.box(x, y, 4.6, 1.7, 1.4, 0.2, "metal")
                    m.box(x - 0.6, y, 4.9, 0.7, 0.8, 0.2, "missile" if (row + int(x)) % 2 == 0 else "white")
            m.box(8.0, 7.0, 4.6, 1.0, 0.6, 0.2, lamp)
    elif base == "bunker_lift":
        m.slab([(-14.0, -8.5), (-14.0, -5.5), (14.0, -5.5), (14.0, -8.5)], 0.0, 4.0, "stone_dark" if not wreck else "burnt")
        if wreck:
            m.slab([(-12.0, -5.5), (-9.0, -2.0), (0.0, -4.0), (8.0, -1.0), (12.0, -5.5)], 0.5, 4.0, body)
            m.box(-3.0, -4.0, 4.2, 2.0, 0.6, 0.2, lamp)
        else:
            for x in (-12.5, 12.5):
                m.box(x, 0.0, 2.2, 1.3, 5.5, 2.0, body, bevel=0.3)
                m.box(x, 6.2, 4.4, 0.7, 0.7, 0.2, "warn")
            m.box(0.0, -4.0, 2.0, 11.0, 1.2, 2.0, light)
            for x in (-8.0, -4.0, 0.0, 4.0, 8.0):
                m.box(x, -4.0, 4.2, 1.0, 0.9, 0.2, "warn" if int(x) % 8 == 0 else "metal")
            m.box(0.0, 6.5, 2.2, 13.8, 0.8, 1.8, steel)
    elif base == "bunker_mast":
        m.slab([(-5.0, -10.5), (-5.0, -7.5), (5.0, -7.5), (5.0, -10.5)], 0.0, 3.0, "stone_dark" if not wreck else "burnt")
        if wreck:
            m.box(0.0, -5.0, 2.0, 1.0, 2.5, 0.8, body)
            m.box(2.5, -6.5, 2.6, 2.0, 0.6, 0.2, lamp)
        else:
            m.box(0.0, -1.0, 2.0, 0.9, 6.5, 0.8, steel)
            for y in (-5.0, -1.0, 3.0):
                m.box(0.0, y, 2.9, 2.6, 0.4, 0.3, light)
            m.slab([(-5.5, 5.5), (-3.0, 9.5), (4.0, 8.0), (2.0, 4.5)], 1.6, 3.0, light)
            m.box(-0.5, 7.2, 3.2, 0.8, 0.8, 0.2, lamp)
            m.box(0.0, 10.0, 2.0, 0.4, 0.6, 0.4, "red")
    elif base == "bunker_core":
        # the keep's window: a frame of stone and steel, and behind the glass one spool with its strand wound round
        # it (a nucleosome: DNA wound about a spool of eight histone proteins)
        m.slab([(-14.0, -14.5), (-14.0, 14.5), (14.0, 14.5), (14.0, -14.5)], 0.0, 2.0, "stone_dark" if not wreck else "burnt")
        m.slab([(-12.0, -12.5), (-12.0, 12.5), (12.0, 12.5), (12.0, -12.5)], 2.0, 3.0, steel)
        m.slab(blender_enemies.disc(10.5, 16), 3.0, 3.4, "shadow")
        if wreck:
            m.slab([(-8.0, -9.0), (-5.0, -2.0), (1.0, -5.0), (6.0, 1.0), (9.0, -9.0)], 3.4, 4.6, body)
            m.box(-1.0, -6.0, 4.8, 2.4, 1.0, 0.2, lamp)
            m.box(4.0, -3.0, 4.8, 1.0, 1.0, 0.2, lamp)
        else:
            for i in range(8):
                a = math.tau * i / 8.0
                m.slab(blender_enemies.disc(2.6, 8), 3.4, 5.4, "spool")
                m.shapes[-1] = ([(vx + math.sin(a) * 4.6, vy + math.cos(a) * 4.6, vz) for vx, vy, vz in m.shapes[-1][0]], m.shapes[-1][1], m.shapes[-1][2])
            for turn_at, y in ((0, 5.5), (1, 1.8), (2, -1.8), (3, -5.5)):
                m.slab([(-9.6, y + 1.6), (9.6, y - 0.4), (9.6, y - 1.6), (-9.6, y + 0.4)], 5.4, 6.0, "strand")
            m.box(0.0, 0.0, 6.2, 1.4, 1.4, 0.2, "white")
        for x in (-12.9, 12.9):
            for y in (-10.0, 0.0, 10.0):
                m.box(x, y, 3.2, 0.6, 1.4, 0.2, "warn" if not wreck else "burnt_light")
    else:
        raise KeyError(name)
    return m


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
