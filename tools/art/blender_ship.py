"""The CHIMERA by the Blender route: its three forms from above, each with its banking frames, and the in-between
frames of every change of form. One model built from shared parts by this script; a form is a pose of those
parts, so an in-between frame is a pose part of the way from one form to the next.

  python tools/art/blender_ship.py [--out <folder>] [--keep-renders]

Outside Blender this file finds Blender (tools/art/blender_find.py), runs it once with no window on this same
file to render every frame large, and takes each to the game's rules with the converter (reduced by whole
blocks, ramps, outline). Inside Blender it builds and renders. Output, in tools/out/art/ship/ unless told:
  chimera_<form>_top.png                        level flight
  chimera_<form>_top_bank_l1, _l2, _r1, _r2     banking left and right, two steps
  chimera_morph_<from>_<to>_1, _2               two frames between two forms, in changing order
Nothing here is installed: the frames go to the owner on an approval page first (docs/designs/phase-f.md
section 9).

The model is in sprite pixels: one unit is one pixel, the nose points up the picture (+Y), the light comes from
the top left. The Battloid is drawn as the browser game drew it: standing, seen from the front, head up the
picture.
"""
import math
import sys
from pathlib import Path

SPRITE = 33          # the picture before its outline
OVERSIZE = 8
RAMPS = 5
FORMS = ("fighter", "guardian", "battloid")
BANKS = {"bank_l1": -20.0, "bank_l2": -40.0, "bank_r1": 20.0, "bank_r2": 40.0}
MORPH_STEPS = 2
COLORS = {"white": "#d8e0f0", "lgray": "#a0a8b8", "gray": "#687080", "sky": "#3cbcfc", "red": "#f83800", "dark": "#303848"}

# A pose: where the shared parts are. Every value is a number, so two poses can be mixed.
#   nose        how far the nose reaches forward of the shoulders (the Battloid folds it down onto its chest)
#   body_y      where the shoulders are, up the picture
#   wing        the wings' span as a share of the Fighter's; wing_y their place along the body
#   fin         the tail fins and tailplanes, as a share
#   leg_x, leg_y, leg_turn, leg_len   the two nacelles, which are the legs: how far apart, where they start,
#               how far they splay outward (degrees), how long
#   foot        the feet, as a share
#   arm         the arms, as a share; arm_x, arm_y where the shoulder is; arm_turn their swing (0 points forward,
#               180 hangs down); gun the gun pod in the right hand, as a share
#   head        the head, as a share; chest the wide shoulder block, as a share
POSES = {
    "fighter": {"nose": 15.0, "body_y": 0.0, "wing": 1.0, "wing_y": 0.0, "fin": 1.0, "leg_x": 4.2, "leg_y": 0.5, "leg_turn": 0.0,
                "leg_len": 15.0, "foot": 0.0, "arm": 0.0, "arm_x": 3.0, "arm_y": 0.0, "arm_turn": 0.0, "gun": 0.0, "head": 0.0,
                "chest": 0.0},
    "guardian": {"nose": 15.0, "body_y": 1.0, "wing": 1.0, "wing_y": 1.0, "fin": 1.0, "leg_x": 6.2, "leg_y": -3.0, "leg_turn": 24.0,
                 "leg_len": 13.5, "foot": 1.0, "arm": 1.0, "arm_x": 5.6, "arm_y": 0.5, "arm_turn": 8.0, "gun": 1.0, "head": 0.0,
                 "chest": 0.0},
    "battloid": {"nose": 4.5, "body_y": 4.0, "wing": 0.3, "wing_y": 4.5, "fin": 0.0, "leg_x": 3.4, "leg_y": -1.0, "leg_turn": 4.0,
                 "leg_len": 13.0, "foot": 1.0, "arm": 1.0, "arm_x": 8.2, "arm_y": 6.0, "arm_turn": 172.0, "gun": 1.0, "head": 1.0,
                 "chest": 1.0},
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
    by, nose = pose["body_y"], pose["nose"]
    # the body: nose at the top of the picture, widening to the shoulders; the canopy rides the nose
    m.move = (0.0, by, 0.0)
    m.loft([(nose + 0.2, 0.25, 0.2, 1.0), (nose * 0.8, 0.9, 0.7, 1.0), (nose * 0.53, 1.6, 1.3, 1.0), (nose * 0.2, 2.3, 1.6, 1.0),
            (-4.0, 2.6, 1.6, 1.0), (-8.0 + 4.0 * pose["chest"], 2.2, 1.3, 1.0)], "white")
    m.loft([(nose * 0.7, 0.3, 0.3, 1.9), (nose * 0.6, 1.0, 0.8, 2.0), (nose * 0.43, 1.15, 0.95, 2.1), (nose * 0.3, 0.5, 0.4, 2.0)], "sky")
    if pose["chest"] < 0.5:
        m.loft([(3.5, 0.9, 0.7, 2.0), (-8.0, 0.7, 0.5, 1.9)], "lgray", sides=6)
        m.slab([(-0.5, -1.0), (0.5, -1.0), (0.5, -5.0), (-0.5, -5.0)], 2.3, 2.75, "red")
    # the Battloid's chest: a wide shoulder block with the intakes as its collar, and the hips under it
    c = pose["chest"]
    if c > 0.05:
        m.box(0.0, 2.2, 0.6, 2.6 + 4.6 * c, 1.9, 1.5, "white", bevel=0.6)
        m.box(0.0, -1.2, 0.5, 2.2 + 2.0 * c, 1.6, 1.3, "lgray", bevel=0.5)
        m.box(0.0, -3.6, 0.4, 1.6 + 1.6 * c, 1.0, 1.1, "gray", bevel=0.3)
        m.slab([(-0.6, 0.6), (0.6, 0.6), (0.6, -2.4), (-0.6, -2.4)], 1.9, 2.2, "red")
    # the head: a block with a visor and one antenna
    h = pose["head"]
    if h > 0.05:
        m.box(0.0, 6.2 * h + 1.5, 1.4, 1.7 * h, 1.7 * h, 1.3, "white", bevel=0.5)
        m.box(0.0, 5.8 * h + 1.5, 2.3, 1.1 * h, 0.45, 0.5, "sky")
        m.box(0.0, 8.6 * h + 1.5, 1.2, 0.3, 1.2 * h, 0.4, "lgray")
    # the wings: swept, with a ridge along the chord so the front and back faces shade apart; they fold to stubs
    w = pose["wing"]
    for sign in (1, -1):
        m.sign = sign
        m.move = (0.0, by + pose["wing_y"] - 1.0, -0.4 * (1.0 - w))
        tip = 2.2 + 13.0 * w
        m.slab([(2.2, 2.5), (2.2 + 2.8 * w, 1.2), (tip, -7.0 * w - 1.4 * (1 - w)), (tip, -8.6 * w - 2.6 * (1 - w)), (2.2, -8.6 * w - 2.6 * (1 - w))],
               -0.3, 0.5, "white", ridge=[(2.2, 2.5, 0.5), (2.2 + 2.8 * w, 1.2 - 4.0 * w, 1.3), (tip, -7.8 * w - 1.8 * (1 - w), 0.4),
                                          (tip, -8.6 * w - 2.6 * (1 - w), 0.1), (2.2, -8.6 * w - 2.6 * (1 - w), 0.5)])
        m.slab([(tip - 2.2 * w - 0.6, -5.4 * w - 1.0 * (1 - w)), (tip + 0.2, -7.2 * w - 1.5 * (1 - w)), (tip + 0.2, -8.7 * w - 2.7 * (1 - w)),
                (tip - 2.2 * w - 0.6, -8.7 * w - 2.7 * (1 - w))], -0.2, 0.9, "red")
        if w > 0.95:
            m.slab([(5.2, -8.0), (12.6, -8.0), (12.6, -8.9), (5.2, -8.9)], -0.2, 0.75, "gray")
            m.slab([(2.0, 4.6), (3.9, 3.4), (3.9, 0.4), (2.0, 0.4)], -0.6, 1.5, "dark")
        # the tailplanes and the canted fins, which fold away
        f = pose["fin"]
        if f > 0.05:
            m.move = (0.0, by, 0.0)
            m.slab([(5.6, -10.5), (5.6 + 4.8 * f, -13.6), (5.6 + 4.8 * f, -15.0), (5.6, -15.0)], 0.0, 0.5, "white",
                   ridge=[(5.6, -10.5, 0.4), (5.6 + 4.8 * f, -13.6, 0.2), (5.6 + 4.8 * f, -15.0, 0.1), (5.6, -15.0, 1.0)])
            top = 1.4 + 3.8 * f
            fin = [(4.0, -7.5, 1.4), (4.6, -7.5, 1.4), (4.9, -14.6, 1.4), (4.3, -14.6, 1.4),
                   (4.0 + 2.6 * f, -11.0, top), (4.4 + 2.6 * f, -11.0, top), (4.6 + 2.6 * f, -14.4, top), (4.2 + 2.6 * f, -14.4, top)]
            m.add(fin, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], "white")
        # a leg: the engine nacelle, with its nozzle, which is the foot
        m.move = (pose["leg_x"], by + pose["leg_y"], 0.0)
        m.turn = -pose["leg_turn"]
        length, foot = pose["leg_len"], pose["foot"]
        knee = -length * 0.45
        m.loft([(0.0, 1.5, 1.2, 0.4), (knee, 1.9 + 0.3 * foot, 1.5, 0.5), (-length + 2.2, 1.8, 1.4, 0.4)], "lgray")
        m.box(0.0, knee, 1.6, 1.0, 0.8, 0.5, "white", bevel=0.2)
        m.loft([(-length + 2.2, 1.4 + 1.0 * foot, 1.1 + 0.4 * foot, 0.4), (-length, 1.1 + 1.7 * foot, 0.9 + 0.5 * foot, 0.4)], "dark")
        m.turn = 0.0
        # an arm: upper arm, forearm and fist, swung from the shoulder; the right hand holds the gun pod
        a = pose["arm"]
        if a > 0.05:
            m.move = (pose["arm_x"], by + pose["arm_y"], -0.2)
            m.turn = -pose["arm_turn"]
            m.box(0.0, 0.0, 0.9, 1.6 * a, 1.6 * a, 1.2, "white", bevel=0.5)
            m.box(0.0, 3.4 * a, 0.5, 1.1 * a, 2.2 * a, 1.0, "lgray", bevel=0.3)
            m.box(0.0, 6.8 * a, 0.5, 1.3 * a, 1.5 * a, 1.1, "white", bevel=0.3)
            m.box(0.0, 8.9 * a, 0.4, 0.9 * a, 0.8 * a, 0.8, "gray")
            g = pose["gun"]
            if sign == 1 and g > 0.05:
                # the pod lies along the forearm and points up the picture whichever way the arm hangs
                m.box(1.4, 8.6 * a, 1.4, 0.75, 1.2, 0.7, "dark")
                m.turn = 0.0
                hand = (-math.sin(math.radians(-pose["arm_turn"])) * 8.6 * a, math.cos(math.radians(-pose["arm_turn"])) * 8.6 * a)
                m.move = (pose["arm_x"] + hand[0] + 1.5, by + pose["arm_y"] + hand[1], 0.6)
                m.box(0.0, 3.0 * g, 0.9, 0.7, 5.0 * g, 0.7, "dark", bevel=0.15)
                m.box(0.0, 8.6 * g, 0.9, 0.4, 0.9 * g, 0.4, "gray")
            m.turn = 0.0
    m.sign = 1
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
    for name, pose, bank in frames():
        made = []
        c, s = math.cos(math.radians(bank)), math.sin(math.radians(bank))
        for i, (verts, faces, color) in enumerate(build(pose).shapes):
            # banking: the whole ship rolls about its long axis
            rolled = [(x * c + z * s, y, -x * s + z * c) for x, y, z in verts]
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
    try:
        blender = blender_find.find()
    except blender_find.BlenderNotFound as e:
        print(e)
        return 1
    big = a.out / "renders"
    big.mkdir(parents=True, exist_ok=True)
    done = subprocess.run(command(blender, big, SPRITE * OVERSIZE), capture_output=True, text=True, encoding="utf-8", errors="replace")
    names = [name for name, _pose, _bank in frames()]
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
