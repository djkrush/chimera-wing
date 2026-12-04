"""The Blender take of the art test: the CHIMERA Fighter from above, built from simple shapes by this script,
rendered straight down and taken to the game's rules by the converter.

  python tools/art/blender_chimera_test.py [--out <png>] [--keep-render]

Outside Blender this file finds Blender (tools/art/blender_find.py), runs it with no window on this same file,
and converts what it renders: reduced to 31 x 31, four ramps, outlined (33 x 33, the browser sprite's size).
Inside Blender it builds the model and renders it at eight times sprite size with a transparent background.
Output: tools/out/art/takes/blender.png. The plan is docs/designs/phase-c.md (section 4).

The model is in pixels: one unit is one sprite pixel, the nose points up the picture (+Y), and the light comes
from the top left, as in the browser game's sprites.
"""
import sys
from pathlib import Path

SPRITE = 31          # the sprite before its outline
OVERSIZE = 8
RAMPS = 4
# The browser sprite's five colors (legacy/js/sprites.js HULL_ART[0]; white is ramped from a cool gray there).
COLORS = {"white": "#d8e0f0", "lgray": "#a0a8b8", "gray": "#687080", "sky": "#3cbcfc", "red": "#f83800", "dark": "#303848"}

try:
    import bpy
except ImportError:
    bpy = None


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


def mesh(name: str, verts: list, faces: list, color: str, mirror: bool = False):
    """One object from points and faces; with `mirror`, a second one reflected left to right."""
    for sign in ((1, -1) if mirror else (1,)):
        data = bpy.data.meshes.new(name)
        data.from_pydata([(x * sign, y, z) for x, y, z in verts], [], [f if sign == 1 else f[::-1] for f in faces])
        data.materials.append(material(color))
        bpy.context.scene.collection.objects.link(bpy.data.objects.new(name, data))


def slab(name: str, outline: list, z0: float, z1: float, color: str, mirror: bool = False, ridge: list | None = None) -> None:
    """A flat shape (points clockwise seen from above) with thickness. With `ridge`, a point (x, y, z) per outline
    point: the top is those points instead, so it can slope and catch the light."""
    n = len(outline)
    top = ridge or [(x, y, z1) for x, y in outline]
    verts = [(x, y, z0) for x, y in outline] + list(top)
    faces = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]
    faces += [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]
    mesh(name, verts, faces, color, mirror)


def loft(name: str, stations: list, color: str, sides: int = 8) -> None:
    """A body along Y through cross-sections (y, half width, half height, z of the center)."""
    import math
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
    mesh(name, verts, faces, color)


def build() -> None:
    # fuselage: nose at the top of the picture, widening to the shoulders
    loft("fuselage", [(15.2, 0.25, 0.2, 1.0), (12.0, 0.9, 0.7, 1.0), (8.0, 1.6, 1.3, 1.0), (3.0, 2.3, 1.6, 1.0),
                      (-4.0, 2.6, 1.6, 1.0), (-9.0, 2.2, 1.3, 1.0)], "white")
    loft("canopy", [(10.6, 0.3, 0.3, 1.9), (9.0, 1.0, 0.8, 2.0), (6.5, 1.15, 0.95, 2.1), (4.6, 0.5, 0.4, 2.0)], "sky")
    loft("spine", [(3.5, 0.9, 0.7, 2.0), (-8.0, 0.7, 0.5, 1.9)], "lgray", sides=6)
    # swept wings with a ridge along the middle of the chord, so the front and back faces shade apart
    wing = [(2.2, 2.5), (5.0, 1.2), (15.2, -7.0), (15.2, -8.6), (5.0, -8.6), (2.2, -8.6)]
    wing_top = [(2.2, 2.5, 0.5), (5.0, -3.0, 1.3), (15.2, -7.8, 0.4), (15.2, -8.6, 0.1), (5.0, -8.6, 0.2), (2.2, -8.6, 0.5)]
    slab("wing", wing, -0.3, 0.5, "white", mirror=True, ridge=wing_top)
    slab("wingtip", [(13.0, -5.4), (15.4, -7.2), (15.4, -8.7), (13.0, -8.7)], -0.2, 0.9, "red", mirror=True)
    slab("flap", [(5.2, -8.0), (12.6, -8.0), (12.6, -8.9), (5.2, -8.9)], -0.2, 0.75, "gray", mirror=True)
    slab("intake", [(2.0, 4.6), (3.9, 3.4), (3.9, 0.4), (2.0, 0.4)], -0.6, 1.5, "dark", mirror=True)
    # the two engine nacelles (the legs of the other forms), with nozzles
    for sign in (1, -1):
        loft("nacelle", [(0.0, 1.5, 1.2, 0.4), (-6.0, 1.9, 1.5, 0.4), (-13.0, 1.8, 1.4, 0.4)], "lgray")
        bpy.context.scene.collection.objects[-1].location.x = 4.2 * sign
        loft("nozzle", [(-13.0, 1.4, 1.1, 0.4), (-15.2, 1.1, 0.9, 0.4)], "dark")
        bpy.context.scene.collection.objects[-1].location.x = 4.2 * sign
    # tailplanes and the twin canted tails
    slab("tailplane", [(5.6, -10.5), (10.4, -13.6), (10.4, -15.0), (5.6, -15.0)], 0.0, 0.5, "white", mirror=True,
         ridge=[(5.6, -10.5, 0.4), (10.4, -13.6, 0.2), (10.4, -15.0, 0.1), (5.6, -15.0, 1.0)])
    fin = [(4.0, -7.5, 1.4), (4.6, -7.5, 1.4), (4.9, -14.6, 1.4), (4.3, -14.6, 1.4),
           (6.6, -11.0, 5.2), (7.0, -11.0, 5.2), (7.2, -14.4, 5.2), (6.8, -14.4, 5.2)]
    mesh("fin", fin, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], "white", mirror=True)
    slab("fin_stripe", [(6.4, -11.2), (7.3, -11.2), (7.4, -12.6), (6.5, -12.6)], 5.0, 5.4, "red", mirror=True)
    # markings: the red stripe down the back, as on the browser sprite
    slab("stripe", [(-0.5, -1.0), (0.5, -1.0), (0.5, -5.0), (-0.5, -5.0)], 2.3, 2.75, "red")


def render(out: str, size: int) -> None:
    import math
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    build()
    for obj in scene.collection.objects:
        for poly in obj.data.polygons:
            poly.use_smooth = False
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
    scene.render.filepath = out
    bpy.ops.render.render(write_still=True)
    print("RENDERED " + out + " with " + scene.render.engine)


# ---- outside Blender -----------------------------------------------------------------------------------------------
def command(blender: str, out: Path, size: int) -> list[str]:
    return [blender, "--background", "--factory-startup", "--python", str(Path(__file__).resolve()), "--", str(out), str(size)]


def main(argv: list[str] | None = None) -> int:
    import argparse
    import subprocess
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import blender_find
    import snes_convert
    root = Path(__file__).resolve().parents[2]
    ap = argparse.ArgumentParser(description="Make the Blender take of the CHIMERA Fighter.")
    ap.add_argument("--out", type=Path, default=root / "tools/out/art/takes/blender.png")
    ap.add_argument("--keep-render", action="store_true", help="keep the large render beside the take")
    a = ap.parse_args(argv)
    try:
        blender = blender_find.find()
    except blender_find.BlenderNotFound as e:
        print(e)
        return 1
    big = a.out.with_name(a.out.stem + "_render.png")
    big.parent.mkdir(parents=True, exist_ok=True)
    done = subprocess.run(command(blender, big, SPRITE * OVERSIZE), capture_output=True, text=True, encoding="utf-8", errors="replace")
    if done.returncode != 0 or not big.is_file() or "RENDERED" not in done.stdout:
        print("Blender did not render:\n" + (done.stdout + done.stderr)[-3000:])
        return 1
    take = snes_convert.convert(snes_convert.load(big), (SPRITE, SPRITE), RAMPS, outlined=True)
    snes_convert.save(take, a.out)
    if not a.keep_render:
        big.unlink()
    print(f"{a.out}: {take.shape[1]} x {take.shape[0]}, {len(snes_convert.colors_of(take))} colors")
    return 0


if __name__ == "__main__":
    if bpy is not None:
        args = sys.argv[sys.argv.index("--") + 1:]
        render(args[0], int(args[1]))
    else:
        sys.exit(main())
