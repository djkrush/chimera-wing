"""The CHIMERA from the side: one Blender model that transforms (the owner, 2026-12-05: "Work on changing the
blender model to work in side-view and still transform ... The RD approved images are just a guide not a rule").
It is a real model, not a picture: a chest, a nose with its canopy, a head, a backpack with wings and tail fins,
two legs (thigh, shin, foot) that are the engine nacelles, two arms, and the gun pod. A form is a pose of those
parts, and a frame between two forms is a pose part of the way from one to the other, so every part can be
followed through a change. The owner's picked Retro Diffusion pictures guide its size, colors and trim only.

  python tools/art/blender_rig.py [--out <folder>]

How it folds, seen from the side with the nose to the right:
  Fighter    the legs lie straight back under the fuselage as the engines, the arms between them, the head inside
             the chest, the gun pod under the belly.
  Guardian   the same jet with the legs swung down and forward, bent back at the knee, and the arms out.
  Battloid   the chest stands upright; the nose folds down the front of it (the canopy faces forward), the head
             rises out of where the nose was, the backpack folds up behind the shoulders, the legs hang down and
             the near hand holds the gun pod level.

The look: each color is three flat tones (lit, base, shade) picked by the light, so the shading has hard edges as
drawn sprites do; every shape carries a dark shell that shows as its outline. A frame is rendered four times too
large and each pixel takes the color most of its samples show.

Output, in tools/out/art/rig/ unless told: the file names the game draws (chimera_<form>_side, _up, _down,
_flip_1..6, chimera_side_morph_<from>_<to>_1..N), and for the approval page forms.gif, forms_slow.gif and a
moving picture of each form (nose up and down, coming about). Nothing is installed.

Units are sprite pixels. In a part's own space x runs along the part and y across it; z is toward the viewer.
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import blender_pixel                                                                         # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
SIZE = 88
OVERSIZE = 4
FORMS = ("fighter", "guardian", "battloid")
MORPH_STEPS = 8
FLIP_STEPS = 6
PITCH = {"fighter": 14.0, "guardian": 12.0, "battloid": 8.0}
STANDS = ("battloid",)
OUTLINE = "#181828"
SHELL = 1.0
# The way the light travels: to the right, down, and away from the viewer.
LIGHT = (0.25, -0.72, -0.64)
# color -> (lit, base, shade)
COLORS = {
    "white": ("#f8f8f8", "#d0d4e0", "#8890b0"),
    "light": ("#d8dce8", "#a8b0c8", "#687090"),
    "gray": ("#a0a4b0", "#70748a", "#484c60"),
    "dark": ("#606478", "#404458", "#282838"),
    "blue": ("#5878e0", "#3050b8", "#203080"),
    "red": ("#e85050", "#b02838", "#701828"),
    "glass": ("#a8e0f8", "#3868a8", "#203060"),
    "yellow": ("#f8d860", "#d8a020", "#906010"),
}
# part -> the part it hangs from
PARENT = {"chest": None, "nose": "chest", "head": "chest", "pack": "chest", "wing_near": "pack", "wing_far": "pack",
          "thigh_near": "chest", "shin_near": "thigh_near", "foot_near": "shin_near",
          "thigh_far": "chest", "shin_far": "thigh_far", "foot_far": "shin_far",
          "arm_near": "chest", "fore_near": "arm_near", "arm_far": "chest", "fore_far": "arm_far", "gun": "chest"}
# Where a part that never slides is hinged, in the space of the part it hangs from.
HINGE = {"nose": (8.0, -3.4), "pack": (-6.0, 3.2), "wing_near": (-7.0, 0.6), "wing_far": (-7.0, 0.6),
         "thigh_near": (-5.0, -4.4), "thigh_far": (-5.0, -4.4), "shin_near": (-11.5, 0.0), "shin_far": (-11.5, 0.0),
         "foot_near": (-14.5, 0.0), "foot_far": (-14.5, 0.0), "fore_near": (-6.5, 0.0), "fore_far": (-6.5, 0.0)}
# How far toward the viewer a part sits (the far ones away): a leg is outside the body, a wing outside a leg.
DEPTH = {"thigh_near": 3.4, "thigh_far": -3.4, "wing_near": 5.2, "wing_far": -5.2}
# A pose. chest: where it is in the frame and its turn (degrees, counter-clockwise; 90 stands it upright).
# nose, pack, wing: their turn at the hinge. head: how far along the chest it is (inside it until it rises).
# thigh, shin, foot, arm, fore: [near, far] turns, each from the line of the part it hangs from; 0 lies a leg
# straight back along the body. shoulder: [x, y, depth] of the shoulders on the chest. gun: [x, y, turn, depth].
POSES = {
    "fighter": {"chest": [47.0, 40.0, 0.0], "nose": 0.0, "head": 3.0, "pack": 0.0, "wing": 0.0,
                "thigh": [0.0, 0.0], "shin": [0.0, 0.0], "foot": [0.0, 0.0],
                "shoulder": [3.0, -4.0, 1.2], "arm": [0.0, 0.0], "fore": [0.0, 0.0], "gun": [-3.0, -7.6, 0.0, 0.0]},
    "guardian": {"chest": [47.0, 32.0, 0.0], "nose": 0.0, "head": 3.0, "pack": 0.0, "wing": 14.0,
                 "thigh": [112.0, 96.0], "shin": [-58.0, -50.0], "foot": [38.0, 34.0],
                 "shoulder": [4.5, -2.6, 5.4], "arm": [118.0, 104.0], "fore": [28.0, 24.0], "gun": [-3.0, -7.6, 0.0, 0.0]},
    "battloid": {"chest": [42.0, 30.0, 90.0], "nose": -162.0, "head": 13.0, "pack": -128.0, "wing": -38.0,
                 "thigh": [26.0, -18.0], "shin": [-16.0, 6.0], "foot": [50.0, 66.0],
                 "shoulder": [5.0, -0.8, 5.6], "arm": [10.0, -14.0], "fore": [78.0, 24.0], "gun": [-1.2, -9.6, -90.0, 7.4]},
}
BACK = (164, 210, 238, 255)

try:
    import bpy
except ImportError:
    bpy = None


# ---- the model -----------------------------------------------------------------------------------------------------
def loft(stations: list, sides: int = 12) -> tuple[list, list]:
    """A rounded body along x through cross-sections (x, y of the center, half height, half depth)."""
    verts, faces = [], []
    for x, cy, hh, hd in stations:
        for i in range(sides):
            a = math.tau * (i + 0.5) / sides
            verts.append((x, cy + math.sin(a) * hh, math.cos(a) * hd))
    for s in range(len(stations) - 1):
        for i in range(sides):
            a, b = s * sides + i, s * sides + (i + 1) % sides
            faces.append((a, a + sides, b + sides, b))
    faces.append(tuple(range(sides - 1, -1, -1)))
    faces.append(tuple(range(len(verts) - sides, len(verts))))
    return verts, faces


def slab(outline: list, z0: float, z1: float) -> tuple[list, list]:
    """A flat shape in the picture's plane (points counter-clockwise) with thickness from z0 to z1."""
    n = len(outline)
    verts = [(x, y, z0) for x, y in outline] + [(x, y, z1) for x, y in outline]
    faces = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return verts, faces


def box(x0: float, y0: float, x1: float, y1: float, z0: float, z1: float) -> tuple[list, list]:
    return slab([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1)


def _leg(side: float) -> dict:
    """A leg's three parts; `side` is 1 for the near one. Each runs back along -x from its hinge."""
    trim = (0.0, 3.0) if side > 0 else (-3.0, 0.0)
    white = "white" if side > 0 else "light"      # the far leg is a tone darker, so the two can be told apart
    return {
        "thigh": [(loft([(1.4, 0.0, 2.3, 2.2), (0.6, 0.0, 2.9, 2.6)]), "dark"),
                  (loft([(0.6, 0.0, 2.9, 2.6), (-5.0, 0.0, 3.3, 2.8), (-11.0, 0.0, 2.9, 2.6)]), white),
                  (box(-4.4, -3.4, -3.2, 3.4, *trim), "blue"),
                  (loft([(-10.2, 0.0, 2.3, 2.9), (-12.6, 0.0, 2.3, 2.9)]), "gray")],
        "shin": [(loft([(0.4, 0.0, 2.7, 2.5), (-5.0, 0.0, 3.5, 2.9), (-11.0, 0.0, 3.4, 2.8), (-14.2, 0.0, 2.9, 2.6)]), white),
                 (box(-4.6, -3.7, -3.4, 3.7, *trim), "red"),
                 (box(-12.2, 0.6, -7.0, 1.6, *trim), "blue"),
                 (loft([(-13.6, 0.0, 2.5, 2.9), (-15.2, 0.0, 2.5, 2.9)]), "gray")],
        "foot": [(loft([(0.6, 0.0, 2.6, 2.4), (-3.4, 0.0, 3.6, 2.9), (-6.4, 0.0, 3.2, 2.7)]), "red"),
                 (loft([(-6.2, 0.0, 2.5, 2.2), (-7.4, 0.0, 2.1, 1.9)]), "dark")],
    }


def _arm(side: float) -> dict:
    white = "white" if side > 0 else "light"
    return {
        "arm": [(loft([(2.2, 0.0, 2.6, 2.3), (-1.6, 0.0, 3.0, 2.5)]), white),
                (box(-0.4, -3.1, 0.6, 3.1, *((0.0, 2.7) if side > 0 else (-2.7, 0.0))), "red"),
                (loft([(-1.4, 0.0, 2.0, 1.9), (-6.2, 0.0, 1.9, 1.8)]), white)],
        "fore": [(loft([(0.8, 0.0, 1.7, 1.9), (-0.6, 0.0, 1.7, 1.9)]), "gray"),
                 (loft([(-0.4, 0.0, 1.9, 1.8), (-5.6, 0.0, 2.3, 2.0)]), white),
                 (box(-4.4, -2.5, -3.4, 2.5, 0.0, 2.2), "blue"),
                 (loft([(-5.6, 0.0, 1.5, 1.5), (-8.0, 0.0, 1.7, 1.6)]), "gray")],
    }


def shapes() -> dict[str, list]:
    """Every part as its shapes: ((points, faces), color), in the part's own space, hinge at the origin."""
    out: dict[str, list] = {}
    out["chest"] = [
        (loft([(-8.5, 0.0, 3.4, 3.9), (-3.0, 0.4, 4.4, 4.4), (4.0, 0.6, 4.6, 4.5), (8.0, 0.3, 3.7, 4.0)]), "white"),
        (box(-7.0, -0.2, 8.0, 0.9, 0.0, 4.5), "blue"),
        (box(0.5, -3.4, 5.5, -1.2, 0.0, 4.4), "dark"),
        (box(-6.5, 1.6, -1.0, 2.4, 0.0, 4.3), "red"),
    ]
    # the nose, hinged at the chest's front lower corner: its middle line is 3.6 above the hinge
    out["nose"] = [
        (loft([(0.0, 3.6, 3.5, 3.9), (7.0, 3.5, 3.1, 3.3), (15.0, 2.9, 1.9, 2.0), (21.0, 2.4, 0.9, 0.9)]), "white"),
        (loft([(20.6, 2.4, 1.0, 1.0), (24.6, 2.1, 0.25, 0.25)]), "dark"),
        (loft([(2.6, 6.2, 0.9, 1.4), (6.0, 6.9, 1.9, 1.9), (10.5, 6.2, 1.7, 1.7), (14.6, 4.7, 0.5, 0.8)]), "glass"),
        (box(0.0, 3.0, 17.0, 3.9, 0.0, 4.0), "red"),
        (box(0.0, 1.9, 13.0, 2.6, 0.0, 4.0), "blue"),
        (box(1.5, 0.3, 6.5, 1.3, 0.0, 3.9), "gray"),
    ]
    # the head: a helmet with a visor on the side that faces forward once the chest stands up, and a laser on top
    out["head"] = [
        (loft([(-3.2, 0.0, 2.6, 2.6), (0.6, -0.2, 3.3, 3.0), (3.6, 0.2, 2.4, 2.3)]), "white"),
        (box(-0.8, -4.0, 2.2, -1.0, -3.3, 3.3), "glass"),
        (box(2.4, -1.4, 3.6, 2.0, -3.2, 3.2), "blue"),
        (box(-2.6, -2.6, -1.4, 2.4, -3.2, 3.2), "red"),
        (loft([(3.2, 1.2, 0.5, 0.5), (8.6, 2.4, 0.3, 0.3)], 6), "gray"),
        (box(-4.2, -1.8, -3.0, 1.8, -1.8, 1.8), "gray"),
    ]
    # the backpack: the jet's rear deck with the engines' housing, and the two tail fins
    fin = [(-22.0, 1.6), (-11.0, 1.6), (-20.5, 13.6), (-27.0, 13.6)]
    tip = [(-25.4, 10.8), (-18.3, 10.8), (-20.5, 13.6), (-27.0, 13.6)]
    band = [(-23.6, 7.4), (-15.6, 7.4), (-16.7, 8.8), (-24.3, 8.8)]
    out["pack"] = [
        (loft([(0.8, 0.2, 1.9, 3.6), (-8.0, 0.4, 2.3, 3.9), (-20.0, 0.2, 2.2, 3.7), (-25.0, 0.0, 1.7, 3.2)]), "white"),
        (box(-23.0, 0.9, -2.0, 1.7, 0.0, 4.1), "blue"),
        (loft([(-24.6, -0.2, 1.7, 3.0), (-27.4, -0.2, 1.3, 2.4)]), "dark"),
        (slab(fin, -3.6, -2.9), "light"),
        (slab(fin, 2.9, 3.6), "white"),
        (slab(band, 2.9, 3.75), "red"),
        (slab(tip, 2.9, 3.75), "blue"),
    ]
    # a swing wing, drawn as it is seen from a little above: swept down and back from its pivot
    wing = [(-9.0, 0.6), (-25.0, -12.4), (-20.0, -12.4), (4.5, 0.6)]
    wing_tip = [(-21.3, -9.4), (-25.0, -12.4), (-20.0, -12.4), (-14.4, -9.4)]
    wing_band = [(-17.6, -6.4), (-19.5, -7.9), (-11.5, -7.9), (-8.7, -6.4)]
    out["wing_near"] = [(slab(wing, -0.35, 0.35), "white"), (slab(wing_tip, -0.35, 0.5), "blue"), (slab(wing_band, -0.35, 0.5), "red")]
    out["wing_far"] = [(slab([(x, -y * 0.55 + 1.0) for x, y in reversed(wing)], -0.35, 0.35), "light")]
    for side, name in ((1.0, "near"), (-1.0, "far")):
        leg = _leg(side)
        out[f"thigh_{name}"], out[f"shin_{name}"], out[f"foot_{name}"] = leg["thigh"], leg["shin"], leg["foot"]
        arm = _arm(side)
        out[f"arm_{name}"], out[f"fore_{name}"] = arm["arm"], arm["fore"]
    out["gun"] = [
        (loft([(-7.0, 0.0, 1.5, 1.5), (-5.0, 0.0, 2.0, 1.9), (6.0, 0.0, 2.0, 1.9), (8.0, 0.0, 1.5, 1.5)]), "dark"),
        (box(-3.0, -0.4, 5.0, 0.5, 0.0, 2.1), "gray"),
        (loft([(8.0, 0.2, 0.9, 0.9), (13.5, 0.2, 0.8, 0.8)], 8), "gray"),
        (box(-1.5, -3.2, 0.5, -1.6, -0.9, 0.9), "dark"),
    ]
    return out


def mix(a: dict, b: dict, share: float) -> dict:
    """The pose `share` of the way from one pose to another: every number moves evenly."""
    def between(x, y):
        return [between(i, j) for i, j in zip(x, y)] if isinstance(x, list) else x + (y - x) * share
    return {key: between(a[key], b[key]) for key in a}


def placing(pose: dict) -> dict[str, tuple[float, float, float, float]]:
    """Where a pose puts every part, in the space of the part it hangs from: (x, y, depth, turn). The chest is
    placed in the frame, x from the left and y from the top."""
    out = {"chest": (pose["chest"][0], pose["chest"][1], 0.0, pose["chest"][2]),
           "nose": (*HINGE["nose"], 0.0, pose["nose"]), "head": (pose["head"], 0.2, 0.0, 0.0),
           "pack": (*HINGE["pack"], 0.0, pose["pack"]),
           "wing_near": (*HINGE["wing_near"], DEPTH["wing_near"], pose["wing"]),
           "wing_far": (*HINGE["wing_far"], DEPTH["wing_far"], pose["wing"]),
           "gun": (pose["gun"][0], pose["gun"][1], pose["gun"][3], pose["gun"][2])}
    for i, name in enumerate(("near", "far")):
        side = 1.0 if i == 0 else -1.0
        out[f"thigh_{name}"] = (*HINGE[f"thigh_{name}"], DEPTH[f"thigh_{name}"], pose["thigh"][i])
        out[f"shin_{name}"] = (*HINGE[f"shin_{name}"], 0.0, pose["shin"][i])
        out[f"foot_{name}"] = (*HINGE[f"foot_{name}"], 0.0, pose["foot"][i])
        out[f"arm_{name}"] = (pose["shoulder"][0], pose["shoulder"][1], side * pose["shoulder"][2], pose["arm"][i])
        out[f"fore_{name}"] = (*HINGE[f"fore_{name}"], 0.0, pose["fore"][i])
    return out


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


def palette() -> list[tuple[int, int, int]]:
    """Every color a frame may hold: the three tones of each color and the outline."""
    def rgb(text: str) -> tuple[int, int, int]:
        return (int(text[1:3], 16), int(text[3:5], 16), int(text[5:7], 16))
    return sorted({rgb(tone) for tones in COLORS.values() for tone in tones} | {rgb(OUTLINE)})


# ---- inside Blender ------------------------------------------------------------------------------------------------
def _rgba(text: str) -> tuple[float, float, float, float]:
    return (*(blender_pixel._linear(int(text[i:i + 2], 16)) for i in (1, 3, 5)), 1.0)


def _toon(name: str, tones: tuple[str, str, str]):
    """A material that shows one of three flat tones by how the light falls on it."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.clear()
    lit = nodes.new("ShaderNodeBsdfDiffuse")
    lit.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    seen = nodes.new("ShaderNodeShaderToRGB")
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    stops = ramp.color_ramp.elements
    stops[0].position, stops[0].color = 0.0, _rgba(tones[2])
    stops[1].position, stops[1].color = 0.3, _rgba(tones[1])
    top = stops.new(0.74)
    top.color = _rgba(tones[0])
    emit = nodes.new("ShaderNodeEmission")
    out = nodes.new("ShaderNodeOutputMaterial")
    links.new(lit.outputs["BSDF"], seen.inputs["Shader"])
    links.new(seen.outputs["Color"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], emit.inputs["Color"])
    links.new(emit.outputs["Emission"], out.inputs["Surface"])
    return mat


def _shell():
    """The outline's material: a flat dark color seen only from inside, so a shape's grown shell shows as its edge."""
    mat = bpy.data.materials.new("outline")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    nodes.clear()
    emit = nodes.new("ShaderNodeEmission")
    emit.inputs["Color"].default_value = _rgba(OUTLINE)
    out = nodes.new("ShaderNodeOutputMaterial")
    mat.node_tree.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    mat.use_backface_culling = True
    return mat


def render_all(folder: str, job_file: str) -> None:
    job = json.loads(Path(job_file).read_text(encoding="utf-8"))
    scene, cam = blender_pixel.scene_for_pixels()
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy = 3.2
    sun.data.use_shadow = False       # a shape's own outline shell would shade it
    # the light falls from above, a little from behind the model's tail, and from the viewer's side
    import mathutils
    sun.rotation_euler = mathutils.Vector(LIGHT).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(sun)
    scene.world = bpy.data.worlds.new("world")
    scene.world.use_nodes = True
    scene.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.0, 0.0, 0.0, 1.0)
    toons = {name: _toon(name, tones) for name, tones in COLORS.items()}
    shell = _shell()
    root = bpy.data.objects.new("root", None)
    scene.collection.objects.link(root)
    parts: dict = {}
    for name in PARENT:
        parts[name] = bpy.data.objects.new(name, None)
        scene.collection.objects.link(parts[name])
    for name, above in PARENT.items():
        parts[name].parent = parts[above] if above else root
    for name, listed in shapes().items():
        for i, ((verts, faces), color) in enumerate(listed):
            mesh = bpy.data.meshes.new(f"{name}_{i}")
            mesh.from_pydata(verts, [], faces)
            mesh.materials.append(toons[color])
            mesh.materials.append(shell)
            obj = bpy.data.objects.new(f"{name}_{i}", mesh)
            obj.parent = parts[name]
            scene.collection.objects.link(obj)
            hull = obj.modifiers.new("outline", "SOLIDIFY")
            hull.thickness = SHELL
            hull.offset = 1.0
            hull.use_flip_normals = True
            hull.use_rim = False
            hull.material_offset = 1
    scene.render.resolution_x = scene.render.resolution_y = SIZE * OVERSIZE
    scene.render.resolution_percentage = 100
    cam.data.ortho_scale = SIZE
    for file_name, how, turn, roll, stands in job["frames"]:
        root.rotation_euler = (0.0, 0.0, math.radians(turn))
        root.scale = blender_pixel.rolled(roll, stands)
        for name, (x, y, depth, swing) in placing(how).items():
            if name == "chest":
                parts[name].location = (x - SIZE / 2.0, SIZE / 2.0 - y, depth)
            else:
                parts[name].location = (x, y, depth)
            parts[name].rotation_euler = (0.0, 0.0, math.radians(swing))
        scene.render.filepath = str(Path(folder) / f"{file_name}.png")
        bpy.ops.render.render(write_still=True)
        print(f"RENDERED {file_name}")


def edged(picture):
    """The picture with a dark line one pixel wide all round it, as a drawn sprite has: every clear pixel that
    touches a solid one by a side becomes the outline's color."""
    import snes_convert
    line = (*(int(v) for v in snes_convert.to15([int(OUTLINE[i:i + 2], 16) for i in (1, 3, 5)])), 255)
    out = picture.copy()
    src, put = picture.load(), out.load()
    w, h = picture.size
    for y in range(h):
        for x in range(w):
            if src[x, y][3] == 0 and any(0 <= x + dx < w and 0 <= y + dy < h and src[x + dx, y + dy][3] != 0
                                         for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                put[x, y] = line
    return out


# ---- outside Blender -----------------------------------------------------------------------------------------------
def main(argv: list[str] | None = None) -> int:
    import argparse
    import shutil
    import subprocess
    from PIL import Image
    import blender_find
    import snes_convert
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
    big = a.out / "renders"
    big.mkdir(parents=True, exist_ok=True)
    job = big / "job.json"
    job.write_text(json.dumps({"frames": wanted}), encoding="utf-8")
    run = [blender, "--background", "--factory-startup", "--python", str(Path(__file__).resolve()), "--", str(big), str(job)]
    done = subprocess.run(run, capture_output=True, text=True, encoding="utf-8", errors="replace")
    missing = [f[0] for f in wanted if not (big / f"{f[0]}.png").is_file()]
    if done.returncode != 0 or missing:
        print(f"Blender did not render {', '.join(missing[:5]) or 'cleanly'}:\n" + (done.stdout + done.stderr)[-3000:])
        return 1
    colors = sorted({tuple(int(v) for v in snes_convert.to15(c)) for c in palette()})
    made: dict[str, Image.Image] = {}
    for frame in wanted:
        made[frame[0]] = edged(blender_pixel.settle(Image.open(big / f"{frame[0]}.png"), SIZE, SIZE, colors))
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
