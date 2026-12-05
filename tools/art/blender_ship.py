"""The CHIMERA by the Blender route: its three forms from above, each with its banking frames, and the in-between
frames of every change of form. One model built from shared parts by this script; a form is a pose of those
parts, so an in-between frame is a pose part of the way from one form to the next.

  python tools/art/blender_ship.py [--out <folder>] [--keep-renders]

Outside Blender this file finds Blender (tools/art/blender_find.py), runs it once with no window on this same
file to render every frame large, and takes each to the game's rules with the converter (reduced by whole
blocks, ramps, outline). Inside Blender it builds and renders. Output, in tools/out/art/ship/ unless told:
  chimera_<form>_top.png                        level flight
  chimera_<form>_top_bank_l1, _l2, _r1, _r2     banking left and right, two steps
  chimera_morph_<from>_<to>_1 .. _4             the frames between two forms, in changing order
Nothing here is installed: the frames go to the owner on an approval page first (docs/designs/phase-f.md
section 9).

The model is in sprite pixels: one unit is one pixel, the nose points up the picture (+Y), the light comes from
the top left. The shapes follow the owner's references (docs/decisions.md, 2026-12-04): swing wings swept back in
the Fighter and swung forward in the Guardian, legs that are the engine nacelles, arms and head tucked under the
body. The Battloid is seen as the others are, from above and behind: head up the picture, the back plate now its
backpack with the wings folded on it, the same legs trailing.
"""
import math
import sys
from pathlib import Path

SPRITE = 33          # the picture before its outline
OVERSIZE = 8
RAMPS = 5
FORMS = ("fighter", "guardian", "battloid")
BANKS = {"bank_l1": -20.0, "bank_l2": -40.0, "bank_r1": 20.0, "bank_r2": 40.0}
MORPH_STEPS = 4
FLIP_STEPS = 6
# The share of the Guardian's backflip that is over before its twist starts.
TWIST_FROM = 0.4
COLORS = {"white": "#d8e0f0", "lgray": "#a0a8b8", "gray": "#687080", "sky": "#3cbcfc", "red": "#f83800", "dark": "#303848", "yellow": "#f8b800"}

# A pose: where the shared parts are. Every value is a number, so two poses can be mixed, and no part grows from
# nothing: a part a form does not show is tucked under another (the arms and the head under the body in the
# Fighter, the nose under the chest in the Battloid).
#   nose        how far the nose reaches forward of the chest (it folds down under the Battloid's chest)
#   chest       the chest plate's half width; chest_y its place along the body
#   pack_y      where the back plate (the Battloid's backpack) starts; fin how far the tail fins stand up
#   sweep       the swing wings' turn about their pivots in degrees: 0 swept back, below 0 swung forward, above 0
#               folded back; wing_x, wing_y where the pivot is
#   leg_x, leg_y, leg_turn, leg_len   the two engine nacelles, which are the legs: where the hip is, how far they
#               splay outward (degrees), how long they look from above; foot how far the nozzles open into feet
#   arm_x, arm_y, arm_turn   the arms: where the shoulder is, and their swing (0 points forward, 180 back)
#   gun         how far the gun pod is out of its place under the body: only the Battloid holds it (the owner,
#               2026-12-05: "remove the gun from the guardian form. Keep the gun only for battleoid")
#   head_y      where the head is (under the chest until the Battloid raises it)
POSES = {
    "fighter": {"nose": 11.0, "chest": 4.3, "chest_y": 0.0, "pack_y": -0.5, "fin": 1.0, "sweep": 0.0, "wing_x": 4.2, "wing_y": -1.0,
                "leg_x": 3.7, "leg_y": 2.5, "leg_turn": 0.0, "leg_len": 17.5, "foot": 0.0, "arm_x": 1.5, "arm_y": 3.5, "arm_turn": 180.0,
                "gun": 0.0, "head_y": 2.6},
    "guardian": {"nose": 11.0, "chest": 4.3, "chest_y": 0.0, "pack_y": -0.5, "fin": 1.0, "sweep": -28.0, "wing_x": 4.2, "wing_y": -1.0,
                 "leg_x": 4.6, "leg_y": 1.5, "leg_turn": 24.0, "leg_len": 11.5, "foot": 1.0, "arm_x": 6.0, "arm_y": 2.0, "arm_turn": 10.0,
                 "gun": 0.0, "head_y": 2.6},
    "battloid": {"nose": 0.0, "chest": 5.4, "chest_y": 3.0, "pack_y": 6.0, "fin": 0.7, "sweep": 24.0, "wing_x": 3.6, "wing_y": 3.5,
                 "leg_x": 2.9, "leg_y": -1.5, "leg_turn": 5.0, "leg_len": 15.0, "foot": 0.35, "arm_x": 6.9, "arm_y": 6.2, "arm_turn": 163.0,
                 "gun": 1.0, "head_y": 10.4},
}

try:
    import bpy
except ImportError:
    bpy = None


def mix(a: dict, b: dict, share: float) -> dict:
    """The pose `share` of the way from a to b."""
    return {key: a[key] + (b[key] - a[key]) * share for key in a}


def frames() -> list[tuple[str, dict, float]]:
    """Every frame to make: (name, pose, bank in degrees)."""
    out = []
    for form in FORMS:
        out.append((f"chimera_{form}_top", POSES[form], 0.0))
        for bank, degrees in BANKS.items():
            out.append((f"chimera_{form}_top_{bank}", POSES[form], degrees * (0.5 if form == "battloid" else 1.0)))
    for i, form in enumerate(FORMS):
        after = FORMS[(i + 1) % len(FORMS)]
        for step in range(1, MORPH_STEPS + 1):
            out.append((f"chimera_morph_{form}_{after}_{step}", mix(POSES[form], POSES[after], step / (MORPH_STEPS + 1.0)), 0.0))
    return out


def flip_spin(form: str, share: float) -> tuple[float, float, float]:
    """How the ship is turned `share` of the way through coming about, as (roll, pitch, yaw) in degrees. Every form
    goes over backward and twists upright (the owner, 2026-12-05: "a backflip with a half twist"). The Fighter
    rolls evenly through its half loop (approved); the Guardian is over the top before it twists; the Battloid
    twists the other way, evenly."""
    if form == "fighter":
        return (180.0 * share, 180.0 * share, 0.0)
    if form == "guardian":
        late = min(1.0, max(0.0, (share - TWIST_FROM) / (1.0 - TWIST_FROM)))
        return (180.0 * late * late * (3.0 - 2.0 * late), 180.0 * share, 0.0)
    return (-180.0 * share, 180.0 * share, 0.0)


def flips() -> list[tuple[str, dict, tuple[float, float, float]]]:
    """The in-between frames of coming about: (name, pose, (roll, pitch, yaw))."""
    return [(f"chimera_{form}_flip_{step}", POSES[form], flip_spin(form, step / (FLIP_STEPS + 1.0)))
            for form in FORMS for step in range(1, FLIP_STEPS + 1)]


def turned(verts: list, spin: tuple[float, float, float]) -> list:
    """Points rolled about the ship's long axis, then pitched nose up toward the eye, then turned flat."""
    roll, pitch, yaw = (math.radians(v) for v in spin)
    out = []
    for x, y, z in verts:
        x, z = x * math.cos(roll) + z * math.sin(roll), -x * math.sin(roll) + z * math.cos(roll)
        y, z = y * math.cos(pitch) - z * math.sin(pitch), y * math.sin(pitch) + z * math.cos(pitch)
        x, y = x * math.cos(yaw) - y * math.sin(yaw), x * math.sin(yaw) + y * math.cos(yaw)
        out.append((x, y, z))
    return out


# ---- inside Blender ------------------------------------------------------------------------------------------------
def linear(hex_color: str) -> tuple[float, float, float, float]:
    def one(v: int) -> float:
        c = v / 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (*(one(int(hex_color[i:i + 2], 16)) for i in (1, 3, 5)), 1.0)


def material(name: str):
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    shader = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    shader.inputs["Base Color"].default_value = linear(COLORS[name])
    shader.inputs["Roughness"].default_value = 0.85
    return mat


class Model:
    """Collects shapes; `at` moves, turns (about the up axis, degrees) and mirrors what is added inside it."""

    def __init__(self) -> None:
        self.shapes: list[tuple[list, list, str]] = []
        self.move = (0.0, 0.0, 0.0)
        self.turn = 0.0
        self.sign = 1
        # Which of the shapes are the legs (their places in `shapes`), for a view that hangs them down (blender_side.py).
        self.legs: set[int] = set()
        self.gun: set[int] = set()

    def place(self, p: tuple) -> tuple:
        c, s = math.cos(math.radians(self.turn)), math.sin(math.radians(self.turn))
        x, y = p[0] * c - p[1] * s, p[0] * s + p[1] * c
        return ((x + self.move[0]) * self.sign, y + self.move[1], p[2] + self.move[2])

    def add(self, verts: list, faces: list, color: str) -> None:
        self.shapes.append(([self.place(v) for v in verts], [f if self.sign == 1 else f[::-1] for f in faces], color))

    def slab(self, outline: list, z0: float, z1: float, color: str, ridge: list | None = None) -> None:
        """A flat shape (points clockwise seen from above) with thickness; `ridge` gives the top its own heights."""
        n = len(outline)
        top = ridge or [(x, y, z1) for x, y in outline]
        verts = [(x, y, z0) for x, y in outline] + list(top)
        faces = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]
        self.add(verts, faces, color)

    def box(self, x: float, y: float, z: float, hx: float, hy: float, hz: float, color: str, bevel: float = 0.0) -> None:
        """A block by its center and half sizes; with `bevel`, its top is narrower by that much all round."""
        b = bevel
        self.slab([(x - hx, y + hy), (x + hx, y + hy), (x + hx, y - hy), (x - hx, y - hy)], z - hz, z + hz, color,
                  ridge=[(x - hx + b, y + hy - b, z + hz), (x + hx - b, y + hy - b, z + hz), (x + hx - b, y - hy + b, z + hz),
                         (x - hx + b, y - hy + b, z + hz)])

    def loft(self, stations: list, color: str, sides: int = 8) -> None:
        """A body along Y through cross-sections (y, half width, half height, z of the center)."""
        verts, faces = [], []
        for y, w, h, z in stations:
            for i in range(sides):
                a = math.tau * (i + 0.5) / sides
                verts.append((math.cos(a) * w, y, z + math.sin(a) * h))
        for s in range(len(stations) - 1):
            for i in range(sides):
                a, b = s * sides + i, s * sides + (i + 1) % sides
                faces.append((a, b, b + sides, a + sides))
        faces.append(tuple(range(sides)))
        faces.append(tuple(range(len(verts) - 1, len(verts) - sides - 1, -1)))
        self.add(verts, faces, color)


def build(pose: dict) -> Model:
    m = Model()
    nose, cy, s = pose["nose"], pose["chest_y"], pose["chest"]
    # the spine everything hangs from, and the hips between the legs
    m.loft([(cy + 5.0, 2.0, 1.2, 0.2), (pose["leg_y"] - 3.0, 1.9, 1.1, 0.0)], "gray")
    m.box(0.0, pose["leg_y"] - 1.0, -0.8, pose["leg_x"], 1.3, 1.0, "gray", bevel=0.3)
    # the nose and its canopy; it shortens as it folds down under the chest
    if nose > 1.0:
        m.move = (0.0, cy + 5.0, 0.0)
        m.loft([(nose + 0.2, 0.2, 0.2, 0.9), (nose * 0.78, 0.8, 0.65, 0.9), (nose * 0.5, 1.5, 1.2, 1.0), (nose * 0.2, 2.0, 1.5, 1.0),
                (-0.5, 2.2, 1.5, 1.0)], "white")
        m.loft([(nose * 0.66, 0.3, 0.3, 1.8), (nose * 0.54, 0.95, 0.8, 1.95), (nose * 0.36, 1.1, 0.9, 2.0), (nose * 0.2, 0.5, 0.4, 1.9)], "sky")
        m.loft([(nose * 0.9, 0.5, 0.35, 1.25), (nose * 0.8, 0.75, 0.5, 1.3)], "dark", sides=6)
    # the head: under the chest until the Battloid raises it; a wedge with a visor and one antenna
    m.move = (0.0, pose["head_y"], 0.0)
    m.slab([(-1.3, -1.4), (-1.3, 0.6), (0.0, 2.4), (1.3, 0.6), (1.3, -1.4)], -0.7, 1.5, "white",
           ridge=[(-0.8, -1.0, 1.5), (-0.8, 0.4, 1.5), (0.0, 1.6, 1.3), (0.8, 0.4, 1.5), (0.8, -1.0, 1.5)])
    m.slab([(-0.9, 0.2), (0.0, 1.5), (0.9, 0.2), (0.0, 0.5)], 1.5, 1.75, "sky")
    m.box(-1.0, 2.4, 0.2, 0.2, 1.9, 0.2, "lgray")
    # the chest plate: the Fighter's shoulders, the Battloid's wide chest
    m.move = (0.0, cy, 0.0)
    outline = [(-2.3, 5.6), (2.3, 5.6), (s, 3.4), (s, -0.6), (-s, -0.6), (-s, 3.4)]
    m.slab(outline, 0.0, 2.2, "white", ridge=[(-1.8, 5.2, 2.2), (1.8, 5.2, 2.2), (s - 0.6, 3.2, 2.2), (s - 0.6, -0.2, 2.2),
                                              (-s + 0.6, -0.2, 2.2), (-s + 0.6, 3.2, 2.2)])
    m.slab([(-s + 0.9, 2.6), (s - 0.9, 2.6), (s - 0.9, 1.7), (-s + 0.9, 1.7)], 2.2, 2.45, "dark")
    m.slab([(-0.7, 1.7), (0.7, 1.7), (0.7, 0.9), (-0.7, 0.9)], 2.2, 2.5, "yellow")
    # the back plate, which is the Battloid's backpack, with its red stripe
    py = pose["pack_y"]
    m.move = (0.0, py, 0.0)
    m.box(0.0, -4.5, 1.7, 3.0, 4.5, 1.0, "lgray", bevel=0.6)
    m.slab([(-0.6, -0.8), (0.6, -0.8), (0.6, -8.0), (-0.6, -8.0)], 2.7, 2.95, "red")
    m.box(0.0, -8.4, 2.0, 2.0, 0.5, 0.9, "gray")
    for sign in (1, -1):
        m.sign = sign
        # a tail fin, canted outward; it folds flat onto the backpack
        f = pose["fin"]
        m.move = (0.0, py, 0.0)
        top = 2.7 + 3.6 * f
        out = 2.4 * f
        fin = [(2.2, -4.6, 2.7), (2.8, -4.6, 2.7), (3.0, -9.6, 2.7), (2.4, -9.6, 2.7),
               (2.4 + out, -7.4, top), (2.8 + out, -7.4, top), (3.0 + out, -10.4, top), (2.6 + out, -10.4, top)]
        m.add(fin, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], "white")
        m.add([(x, y, z + 0.05) for x, y, z in fin[4:]], [(0, 1, 2, 3)], "dark")
        # a swing wing: one stiff shape turned about its pivot
        m.move = (pose["wing_x"], pose["wing_y"], 0.0)
        m.turn = -pose["sweep"]
        m.slab([(-0.8, 2.6), (1.6, 1.6), (8.8, -6.6), (8.8, -9.2), (-0.8, -3.4)], 0.3, 0.9, "white",
               ridge=[(-0.8, 2.6, 0.9), (1.6, -0.6, 1.5), (8.8, -7.6, 0.8), (8.8, -9.2, 0.5), (-0.8, -3.4, 0.9)])
        m.slab([(6.6, -4.6), (8.9, -6.7), (8.9, -9.3), (6.6, -7.3)], 0.35, 1.25, "red")
        m.slab([(3.4, -1.2), (4.4, -2.2), (4.4, -5.3), (3.4, -4.6)], 0.35, 1.5, "dark")
        m.turn = 0.0
        # a leg: the engine nacelle, intake at the hip, nozzle at the end, which opens into the foot
        m.move = (pose["leg_x"], pose["leg_y"], 0.0)
        m.turn = pose["leg_turn"]
        first_leg_shape = len(m.shapes)
        length, foot = pose["leg_len"], pose["foot"]
        knee = -length * 0.5
        m.loft([(0.9, 1.2, 0.9, -1.0), (0.0, 1.5, 1.2, -1.0)], "dark")
        m.loft([(0.0, 1.5, 1.2, -1.0), (knee, 1.75, 1.35, -1.0), (-length + 2.6, 1.55, 1.2, -1.0)], "white")
        m.box(0.0, knee - 0.4, 0.2, 1.3, 0.7, 0.35, "lgray")
        m.box(0.0, -length + 3.6, 0.1, 1.1, 0.5, 0.3, "yellow")
        m.loft([(-length + 2.6, 1.3 + 0.7 * foot, 1.0 + 0.3 * foot, -1.0), (-length, 1.0 + 1.5 * foot, 0.8 + 0.5 * foot, -1.0)], "dark")
        m.legs.update(range(first_leg_shape, len(m.shapes)))
        m.turn = 0.0
        # an arm: shoulder, forearm, fist, swung from the shoulder; tucked under the body in the Fighter
        m.move = (pose["arm_x"], pose["arm_y"], 0.0)
        m.turn = -pose["arm_turn"]
        m.box(0.0, 0.0, -0.6, 1.5, 1.6, 0.9, "white", bevel=0.4)
        m.box(0.0, 3.2, -0.8, 1.0, 2.0, 0.8, "lgray", bevel=0.3)
        m.box(0.0, 6.3, -0.8, 1.2, 1.4, 0.85, "white", bevel=0.3)
        m.box(0.0, 8.2, -0.9, 0.8, 0.7, 0.7, "gray")
        m.turn = 0.0
        if sign == 1:
            # the gun pod: under the body's middle in the Fighter and the Guardian, in the Battloid's right hand, always pointing forward
            g = pose["gun"]
            turn = math.radians(-pose["arm_turn"])
            hand = (pose["arm_x"] - math.sin(turn) * 8.2 + 1.3, pose["arm_y"] + math.cos(turn) * 8.2 - 4.2)
            rest = (0.0, pose["chest_y"] - 5.0)
            m.move = (rest[0] + (hand[0] - rest[0]) * g, rest[1] + (hand[1] - rest[1]) * g, 0.0)
            first_gun_shape = len(m.shapes)
            m.box(0.0, 3.0, -0.9 + 0.9 * g, 0.7, 5.0, 0.65, "dark", bevel=0.15)
            m.box(0.0, 8.6, -0.9 + 0.9 * g, 0.4, 0.9, 0.4, "gray")
            m.gun.update(range(first_gun_shape, len(m.shapes)))
    m.sign = 1
    m.move = (0.0, 0.0, 0.0)
    return m


def setup(size: int) -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    cam = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = SPRITE
    cam.location = (0.0, 0.0, 50.0)
    scene.collection.objects.link(cam)
    scene.camera = cam
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy = 3.6
    sun.rotation_euler = (math.radians(56.0), 0.0, math.radians(-125.0))     # from the top left of the picture
    scene.collection.objects.link(sun)
    world = bpy.data.worlds.new("world")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.32, 0.36, 0.5, 1.0)   # cool fill: blue shadows
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.35
    scene.world = world
    engines = [e.identifier for e in type(scene.render).bl_rna.properties["engine"].enum_items]
    scene.render.engine = next(e for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT", "BLENDER_WORKBENCH") if e in engines)
    scene.render.resolution_x = scene.render.resolution_y = size
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = True
    scene.render.filter_size = 0.01
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "Standard"


def render_all(folder: str, size: int) -> None:
    setup(size)
    scene = bpy.context.scene
    for name, pose, spin in [(n, p, (b, 0.0, 0.0)) for n, p, b in frames()] + flips():
        made = []
        for i, (verts, faces, color) in enumerate(build(pose).shapes):
            # banking is a roll about the long axis; coming about turns the whole ship
            rolled = turned(verts, spin)
            data = bpy.data.meshes.new(f"part{i}")
            data.from_pydata(rolled, [], faces)
            data.materials.append(material(color))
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
def command(blender: str, folder: Path, size: int) -> list[str]:
    return [blender, "--background", "--factory-startup", "--python", str(Path(__file__).resolve()), "--", str(folder), str(size)]


def main(argv: list[str] | None = None) -> int:
    import argparse
    import shutil
    import subprocess
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import blender_find
    import snes_convert
    root = Path(__file__).resolve().parents[2]
    ap = argparse.ArgumentParser(description="Make the CHIMERA's frames by the Blender route.")
    ap.add_argument("--out", type=Path, default=root / "tools/out/art/ship")
    ap.add_argument("--keep-renders", action="store_true", help="keep the large renders in <out>/renders/")
    a = ap.parse_args(argv)
    a.out = a.out.resolve()        # Blender reads a relative path from its own folder
    try:
        blender = blender_find.find()
    except blender_find.BlenderNotFound as e:
        print(e)
        return 1
    big = a.out / "renders"
    big.mkdir(parents=True, exist_ok=True)
    done = subprocess.run(command(blender, big, SPRITE * OVERSIZE), capture_output=True, text=True, encoding="utf-8", errors="replace")
    names = [name for name, _pose, _spin in frames() + flips()]
    missing = [n for n in names if not (big / f"{n}.png").is_file()]
    if done.returncode != 0 or missing:
        print(f"Blender did not render {', '.join(missing) or 'cleanly'}:\n" + (done.stdout + done.stderr)[-3000:])
        return 1
    for name in names:
        take = snes_convert.convert(snes_convert.load(big / f"{name}.png"), (SPRITE, SPRITE), RAMPS, outlined=True)
        snes_convert.save(take, a.out / f"{name}.png")
    if not a.keep_renders:
        shutil.rmtree(big)
    print(f"{len(names)} frames in {a.out}")
    return 0


if __name__ == "__main__":
    if bpy is not None:
        args = sys.argv[sys.argv.index("--") + 1:]
        render_all(args[0], int(args[1]))
    else:
        sys.exit(main())
