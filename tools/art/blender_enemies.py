"""The top-down stage's enemies, its boss and the shield item by the Blender route. Every plane is a model built
by this script from the shapes of blender_ship.py, rendered from above level and rolled left and right, so it
banks when it turns (the owner's note on build 1139CA9). All are machines.

  python tools/art/blender_enemies.py [--out <folder>]

Output, in tools/out/art/enemies/ unless told:
  <enemy>_top.png, <enemy>_top_bank_l.png, <enemy>_top_bank_r.png   for every enemy in ENEMIES
  boss_gun.png, boss_gun_wreck.png, boss_bridge.png, boss_bridge_wreck.png   the boss's parts, whole and wrecked
  item_shield_0.png, item_shield_1.png
and for the approval page <enemy>.gif (banking) and item_shield.gif. The boss's hull is not made here: it is a
bought picture, and tools/art/boss_install.py puts it and these parts where the game loads them.
Nothing here is installed: the owner sees them first.

A plane's nose points up the picture (+Y); the game turns it to face down the screen. The boss is drawn as it
flies, guns down the picture. One unit is one pixel; the light comes from the top left.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import blender_ship
from blender_ship import Model

OVERSIZE = 8
RAMPS = 5
BANK = 28.0
BACK = (16, 16, 40, 255)
# How a boss's part is seen (see `leaned`): how far a point's height moves it up the picture, and its shadow.
LEAN = 0.6
SHADOW = 0.35
# The machines' colors: a hull in three tones, a glow, dark metal. A variant swaps the hull's tones.
COLORS = {"hull": "#586078", "hull_light": "#98a0b8", "hull_dark": "#30384c", "glow": "#d048f0", "metal": "#202838",
          "red": "#c82818", "red_light": "#f86848", "red_dark": "#781810",
          "gold": "#c89010", "gold_light": "#f8d848", "gold_dark": "#805808",
          "burnt": "#2c2428", "burnt_light": "#483c40", "ember": "#f87800",
          "shadow": "#0c0c1c", "shield": "#40e6bd", "shield_dark": "#108878", "white": "#f8f8f8"}
# enemy -> (the model it is, its hull's tones, the picture's size before its outline)
ENEMIES = {"fighter": ("fighter", "hull", 17), "fighter_red": ("fighter", "red", 17), "fighter_gold": ("fighter", "gold", 17),
           "bomber": ("bomber", "hull", 27), "sniper": ("sniper", "hull", 21), "gunship": ("gunship", "hull", 27),
           "heavy": ("heavy", "hull", 45)}
# The boss's parts and the item: name -> (width, height). The boss's hull is a bought picture (tools/art/boss_install.py).
PIECES = {"boss_gun": (29, 37), "boss_gun_wreck": (29, 37), "boss_bridge": (39, 49), "boss_bridge_wreck": (39, 49),
          "item_shield_0": (11, 11), "item_shield_1": (11, 11)}

try:
    import bpy
except ImportError:
    bpy = None


def tones(scheme: str) -> tuple[str, str, str]:
    return (scheme, scheme + "_light", scheme + "_dark")


def disc(radius: float, sides: int) -> list[tuple[float, float]]:
    """A round outline, clockwise seen from above."""
    return [(math.sin(math.tau * i / sides) * radius, math.cos(math.tau * i / sides) * radius) for i in range(sides)]


def leaned(name: str, shapes: list) -> list:
    """A boss's part as the game shows it: seen from a little toward the bow, so a wall facing the player shows
    and a tall thing looks tall (each point moves LEAN of its height up the picture), with its shadow on the
    deck to the lower right, a solid dark shape (no partly clear pixels). Other pictures are returned as they are."""
    if not name.startswith("boss_"):
        return shapes
    shadow = [([(x + SHADOW * z, y - SHADOW * z, -0.1 - 0.001 * i) for x, y, z in verts], faces, "shadow")
              for i, (verts, faces, _color) in enumerate(shapes)]
    return shadow + [([(x, y + LEAN * z, z) for x, y, z in verts], faces, color) for verts, faces, color in shapes]


def both(m: Model, shape) -> None:
    """Adds a shape on the right and its mirror on the left."""
    for sign in (1, -1):
        m.sign = sign
        shape()
    m.sign = 1


def plane(kind: str, scheme: str) -> Model:
    m = Model()
    mid, light, dark = tones(scheme)
    if kind == "fighter":
        m.loft([(8.0, 0.3, 0.3, 1.0), (4.0, 1.3, 1.0, 1.0), (-2.0, 1.8, 1.2, 1.0), (-7.0, 1.2, 0.9, 1.0)], light)
        m.loft([(4.6, 0.3, 0.3, 1.8), (3.2, 0.8, 0.7, 1.9), (1.4, 0.4, 0.4, 1.8)], "glow")
        both(m, lambda: m.slab([(1.4, 1.0), (7.6, -4.4), (7.6, -6.6), (1.4, -4.2)], 0.0, 0.6, mid,
                               ridge=[(1.4, 1.0, 0.9), (7.6, -5.0, 0.5), (7.6, -6.6, 0.2), (1.4, -4.2, 0.6)]))
        both(m, lambda: m.slab([(0.8, -5.0), (3.4, -7.6), (3.4, -8.4), (0.8, -7.6)], 0.2, 0.7, dark))
        m.box(0.0, -7.4, 0.9, 0.9, 0.6, 0.7, "metal")
    elif kind == "bomber":
        m.loft([(12.0, 0.8, 0.6, 1.2), (8.0, 2.4, 1.6, 1.2), (-6.0, 2.8, 1.8, 1.2), (-12.0, 1.4, 1.0, 1.2)], light)
        m.loft([(9.6, 0.6, 0.5, 2.3), (7.6, 1.5, 1.0, 2.5), (5.4, 0.8, 0.6, 2.3)], "glow")
        both(m, lambda: m.slab([(2.4, 3.0), (13.0, 0.6), (13.0, -2.6), (2.4, -3.4)], 0.0, 0.9, mid,
                               ridge=[(2.4, 3.0, 1.4), (13.0, -0.4, 0.6), (13.0, -2.6, 0.3), (2.4, -3.4, 0.9)]))
        both(m, lambda: (m.__setattr__("move", (7.0, 0.0, 0.0)), m.loft([(4.4, 0.9, 0.8, 0.6), (2.6, 1.5, 1.3, 0.6), (-4.6, 1.4, 1.2, 0.6)], dark),
                         m.loft([(-4.6, 1.1, 1.0, 0.6), (-5.8, 0.8, 0.7, 0.6)], "metal"), m.__setattr__("move", (0.0, 0.0, 0.0))))
        both(m, lambda: m.slab([(1.2, -8.0), (5.8, -9.6), (5.8, -11.4), (1.2, -11.0)], 0.4, 1.0, mid))
        m.slab([(-0.7, 4.0), (0.7, 4.0), (0.7, -9.0), (-0.7, -9.0)], 2.9, 3.2, dark)
    elif kind == "sniper":
        m.box(0.0, 6.8, 1.0, 0.6, 3.4, 0.5, "metal")
        m.loft([(4.0, 0.9, 0.8, 1.0), (1.0, 1.7, 1.3, 1.0), (-6.0, 1.7, 1.2, 1.0), (-9.4, 0.9, 0.7, 1.0)], light)
        m.box(0.0, 1.4, 2.2, 0.8, 0.8, 0.4, "glow")
        both(m, lambda: m.slab([(1.4, -0.6), (7.4, 2.6), (8.6, 2.0), (2.6, -5.0), (1.4, -5.0)], 0.0, 0.6, mid,
                               ridge=[(1.4, -0.6, 1.0), (7.4, 2.6, 0.5), (8.6, 2.0, 0.3), (2.6, -5.0, 0.4), (1.4, -5.0, 0.7)]))
        both(m, lambda: m.box(8.0, 2.6, 0.5, 0.5, 1.6, 0.4, dark))
        both(m, lambda: m.slab([(0.9, -6.6), (3.6, -8.8), (3.6, -9.8), (0.9, -9.2)], 0.2, 0.7, dark))
    elif kind == "gunship":
        m.box(0.0, -0.5, 1.1, 3.2, 8.0, 1.2, light, bevel=0.9)
        m.slab([(-1.6, 6.4), (1.6, 6.4), (1.6, 3.6), (-1.6, 3.6)], 2.3, 2.6, "glow")
        m.slab([(-1.2, 1.0), (1.2, 1.0), (1.2, -6.0), (-1.2, -6.0)], 2.3, 2.6, dark)
        both(m, lambda: m.slab([(2.6, 3.0), (7.0, 2.0), (7.0, -3.0), (2.6, -4.0)], 0.2, 0.9, mid))
        both(m, lambda: m.box(9.0, 0.0, 0.9, 2.4, 5.4, 1.0, mid, bevel=0.7))
        both(m, lambda: m.box(9.0, 7.4, 0.9, 0.6, 2.4, 0.5, "metal"))
        both(m, lambda: m.box(9.0, -5.8, 0.8, 1.6, 0.7, 0.8, "metal"))
        both(m, lambda: m.box(9.0, 1.0, 2.0, 0.9, 0.9, 0.3, "glow"))
    elif kind == "heavy":
        both(m, lambda: m.slab([(0.0, 13.0), (6.0, 9.0), (21.6, -3.0), (21.6, -8.0), (8.0, -6.4), (0.0, -10.0)], 0.0, 1.2, mid,
                               ridge=[(0.0, 13.0, 2.6), (6.0, 6.0, 2.2), (21.6, -4.4, 0.8), (21.6, -8.0, 0.4), (8.0, -6.4, 1.0), (0.0, -10.0, 1.8)]))
        m.loft([(15.0, 0.8, 0.6, 1.8), (10.0, 2.6, 1.8, 1.8), (-6.0, 3.0, 2.0, 1.8), (-12.0, 1.6, 1.2, 1.8)], light)
        m.loft([(12.0, 0.8, 0.6, 3.2), (9.4, 1.8, 1.2, 3.5), (6.6, 1.0, 0.8, 3.2)], "glow")
        for at in (6.5, 13.5):
            both(m, lambda at=at: (m.__setattr__("move", (at, 4.5 - at * 0.62, 0.0)), m.loft([(3.0, 1.0, 0.9, 1.6), (1.0, 1.6, 1.3, 1.6), (-7.0, 1.5, 1.2, 1.6)], dark),
                                   m.loft([(-7.0, 1.2, 1.0, 1.6), (-8.4, 0.9, 0.7, 1.6)], "metal"), m.__setattr__("move", (0.0, 0.0, 0.0))))
        both(m, lambda: m.box(10.0, -1.5, 2.2, 1.2, 1.2, 0.5, "glow"))
        both(m, lambda: m.box(17.5, -5.0, 1.2, 1.0, 1.0, 0.4, "glow"))
        m.slab([(-0.8, 5.0), (0.8, 5.0), (0.8, -9.0), (-0.8, -9.0)], 3.7, 4.0, dark)
        both(m, lambda: m.slab([(1.4, -8.6), (6.6, -11.0), (6.6, -12.6), (1.4, -12.0)], 0.6, 1.2, mid))
    else:
        raise KeyError(kind)
    return m


def piece(name: str) -> Model:
    m = Model()
    if name in ("boss_gun", "boss_gun_wreck"):
        # a twin turret, barrels down the picture (toward the player): a ring on the deck, a tall housing with a
        # roof plate, a mantlet, two round barrels standing clear of the deck with muzzle brakes, a range-finder
        # ear each side, a sensor. The barrels are round bodies in the hull's mid tone, so their shading shows.
        wreck = name.endswith("wreck")
        ring, body, top, barrel, lamp = ("burnt", "burnt", "burnt_light", "burnt_light", "ember") if wreck else ("metal", "hull", "hull_light", "hull", "glow")
        m.slab(disc(10.0, 12), 0.0, 1.2, ring, ridge=[(x * 0.92, y * 0.92, 1.2) for x, y in disc(10.0, 12)])
        roof = 3.4 if wreck else 6.0
        m.slab([(-6.0, 7.0), (6.0, 7.0), (7.4, 2.0), (5.4, -4.0), (-5.4, -4.0), (-7.4, 2.0)], 1.2, roof, body,
               ridge=[(-4.6, 5.8, roof), (4.6, 5.8, roof), (5.8, 1.8, roof), (4.2, -3.0, roof), (-4.2, -3.0, roof), (-5.8, 1.8, roof)])
        both(m, lambda: m.box(7.6, 2.6, 2.6, 1.0, 1.8, 1.4, top, bevel=0.3))
        if wreck:
            m.loft([(-3.0, 1.2, 1.2, 2.4), (-7.0, 1.2, 1.0, 1.6)], barrel)
            m.move = (4.6, -6.0, 0.0)
            m.turn = 38.0
            m.loft([(2.0, 1.2, 1.2, 1.4), (-3.0, 1.2, 1.2, 1.2)], barrel)
            m.move, m.turn = (0.0, 0.0, 0.0), 0.0
            m.box(1.4, 1.6, roof + 0.2, 2.4, 1.8, 0.2, lamp)
            m.box(-3.2, -1.4, roof + 0.2, 1.0, 0.8, 0.2, lamp)
            m.box(3.6, 4.6, roof + 0.2, 0.8, 0.8, 0.2, lamp)
        else:
            m.box(0.0, 2.0, roof + 0.5, 3.4, 2.8, 0.5, top, bevel=0.8)
            m.box(0.0, 2.2, roof + 1.2, 1.2, 1.2, 0.2, lamp)
            both(m, lambda: m.box(3.6, 5.0, roof + 0.2, 0.9, 0.5, 0.2, "metal"))
            m.box(0.0, -4.4, 3.4, 5.2, 0.8, 2.2, "metal")
            for side in (-2.6, 2.6):
                m.move = (side, 0.0, 0.0)
                m.loft([(-4.0, 1.6, 1.6, 4.0), (-6.0, 1.4, 1.4, 4.0), (-13.0, 1.3, 1.3, 4.0)], "hull_light")
                m.loft([(-12.6, 1.9, 1.9, 4.0), (-14.6, 1.9, 1.9, 4.0)], "white")
                m.loft([(-14.6, 1.0, 1.0, 4.0), (-14.7, 1.0, 1.0, 4.0)], "metal")
                m.move = (0.0, 0.0, 0.0)
    elif name in ("boss_bridge", "boss_bridge_wreck"):
        # a tower in three tiers, each smaller and higher: an armored base with sponsons, a deckhouse, the bridge
        # with its lit window strip on the wall toward the bow, then a mast with a dish and antennae. The lean of
        # the view shows each tier's front wall, and its shadow falls on the deck.
        wreck = name.endswith("wreck")
        base, body, top, glass, steel = ("burnt", "burnt", "burnt_light", "ember", "burnt") if wreck else ("hull_dark", "hull", "hull_light", "glow", "metal")
        m.move = (0.0, -6.0, 0.0)
        m.slab([(-11.0, 12.0), (11.0, 12.0), (14.0, 6.0), (14.0, -8.0), (9.0, -13.0), (-9.0, -13.0), (-14.0, -8.0), (-14.0, 6.0)], 0.0, 2.4, base,
               ridge=[(-10.0, 11.0, 2.4), (10.0, 11.0, 2.4), (13.0, 5.6, 2.4), (13.0, -7.6, 2.4), (8.4, -12.0, 2.4), (-8.4, -12.0, 2.4), (-13.0, -7.6, 2.4), (-13.0, 5.6, 2.4)])
        both(m, lambda: m.box(11.4, 0.0, 3.6, 1.6, 4.0, 1.2, body, bevel=0.5))
        both(m, lambda: m.box(11.4, -4.2, 3.4, 1.0, 0.2, 0.6, glass))
        deck = 5.0 if wreck else 8.0
        m.box(0.0, 1.0, (2.4 + deck) / 2.0, 8.4, 9.0, (deck - 2.4) / 2.0, body, bevel=1.2)
        if wreck:
            m.slab([(-5.0, 2.0), (4.0, 4.0), (6.0, -3.0), (1.0, -7.0), (-5.6, -4.0)], deck, deck + 1.6, top)
            m.box(-1.6, -1.4, deck + 1.8, 2.8, 2.0, 0.2, glass)
            m.box(3.4, 6.0, deck + 0.2, 1.2, 1.2, 0.2, glass)
            m.box(-6.0, 6.4, deck + 0.2, 1.4, 1.0, 0.2, glass)
            m.box(-9.0, -9.0, 2.8, 2.0, 0.5, 0.4, steel)
        else:
            both(m, lambda: m.box(5.4, 7.6, deck + 0.4, 1.4, 1.0, 0.4, steel))
            m.slab([(-5.6, 4.0), (5.6, 4.0), (6.4, -3.0), (4.4, -7.4), (-4.4, -7.4), (-6.4, -3.0)], deck, 15.0, top,
                   ridge=[(-4.6, 3.2, 15.0), (4.6, 3.2, 15.0), (5.4, -2.8, 15.0), (3.6, -6.6, 15.0), (-3.6, -6.6, 15.0), (-5.4, -2.8, 15.0)])
            m.box(0.0, -7.5, 11.0, 4.6, 0.2, 3.6, "metal")
            m.box(0.0, -7.8, 12.4, 4.2, 0.2, 1.7, glass)
            m.box(0.0, -8.1, 5.2, 8.6, 0.2, 2.6, "metal")
            both(m, lambda: m.box(3.0, -8.4, 5.6, 1.6, 0.2, 1.0, glass))
            m.box(0.0, -8.4, 5.6, 0.8, 0.2, 1.0, glass)
            m.box(0.0, -1.0, 15.3, 2.0, 1.6, 0.3, "hull")
            m.box(0.0, 3.0, 17.0, 0.6, 0.6, 2.0, steel)
            m.box(0.0, 3.0, 19.2, 1.8, 1.8, 0.3, top, bevel=0.6)
            m.box(0.0, 3.0, 19.7, 0.5, 0.5, 0.2, glass)
            both(m, lambda: m.box(3.6, 1.0, 15.9, 0.3, 0.3, 0.9, steel))
        m.move = (0.0, 0.0, 0.0)
    elif name.startswith("item_shield"):
        bright = name.endswith("1")
        m.slab([(0.0, 5.0), (4.4, 2.5), (4.4, -2.5), (0.0, -5.0), (-4.4, -2.5), (-4.4, 2.5)], 0.0, 1.0, "shield_dark")
        m.slab([(0.0, 3.8), (3.3, 1.9), (3.3, -1.9), (0.0, -3.8), (-3.3, -1.9), (-3.3, 1.9)], 1.0, 1.6, "white" if bright else "shield")
        m.slab([(0.0, 2.0), (1.8, 0.4), (1.8, -1.0), (0.0, -2.2), (-1.8, -1.0), (-1.8, 0.4)], 1.6, 2.0, "shield" if bright else "white")
    else:
        raise KeyError(name)
    return m


def blender_ship_rng(seed: int):
    """xorshift32 draws from 0 to 1, so the hull's plates are the same every run."""
    state = seed
    while True:
        state ^= (state << 13) & 0xFFFFFFFF
        state ^= state >> 17
        state ^= (state << 5) & 0xFFFFFFFF
        yield state / 4294967296.0


def frames() -> list[tuple[str, int, int, float]]:
    """Every picture to make: (name, width, height, roll in degrees)."""
    out = []
    for enemy, (_kind, _scheme, size) in ENEMIES.items():
        out += [(f"{enemy}_top", size, size, 0.0), (f"{enemy}_top_bank_l", size, size, -BANK), (f"{enemy}_top_bank_r", size, size, BANK)]
    return out + [(name, w, h, 0.0) for name, (w, h) in PIECES.items()]


def installed() -> dict[str, str]:
    """What the owner approved (2026-12-04) and where it lives in the game: the seven enemies, the shield item, and
    the boss's guns and bridge (their third take)."""
    out = {n: f"assets/enemies/{n}.png" for n, _w, _h, _r in frames() if "_top" in n}
    out.update({n: f"assets/effects/{n}.png" for n in PIECES if n.startswith("item_")})
    out.update({n: f"assets/boss/{n}.png" for n in PIECES if n.startswith("boss_")})
    return out


def model_of(name: str) -> Model:
    for enemy, (kind, scheme, _size) in ENEMIES.items():
        if name.startswith(enemy + "_top"):
            return plane(kind, scheme)
    return piece(name)


# ---- inside Blender ------------------------------------------------------------------------------------------------
def render_all(folder: str) -> None:
    blender_ship.COLORS.update(COLORS)
    blender_ship.setup(64)
    scene = bpy.context.scene
    for name, width, height, roll in frames():
        over = OVERSIZE if height < 100 else 4
        scene.render.resolution_x, scene.render.resolution_y = width * over, height * over
        scene.camera.data.ortho_scale = max(width, height)
        c, s = math.cos(math.radians(roll)), math.sin(math.radians(roll))
        made = []
        for i, (verts, faces, color) in enumerate(leaned(name, model_of(name).shapes)):
            data = bpy.data.meshes.new(f"part{i}")
            data.from_pydata([(x * c + z * s, y, -x * s + z * c) for x, y, z in verts], [], faces)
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
def command(blender: str, folder: Path) -> list[str]:
    return [blender, "--background", "--factory-startup", "--python", str(Path(__file__).resolve()), "--", str(folder)]


def main(argv: list[str] | None = None) -> int:
    import argparse
    import shutil
    import subprocess
    from PIL import Image
    import blender_find
    import snes_convert
    root = Path(__file__).resolve().parents[2]
    ap = argparse.ArgumentParser(description="Make the enemies, the boss and the shield item by the Blender route.")
    ap.add_argument("--out", type=Path, default=root / "tools/out/art/enemies")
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
    missing = [n for n, _w, _h, _r in frames() if not (big / f"{n}.png").is_file()]
    if done.returncode != 0 or missing:
        print(f"Blender did not render {', '.join(missing[:5]) or 'cleanly'}:\n" + (done.stdout + done.stderr)[-3000:])
        return 1
    got: dict[str, Image.Image] = {}
    for name, width, height, _roll in frames():
        snes_convert.save(snes_convert.convert(snes_convert.load(big / f"{name}.png"), (width, height), RAMPS, outlined=True), a.out / f"{name}.png")
        got[name] = Image.open(a.out / f"{name}.png").convert("RGBA")
    shutil.rmtree(big)

    def paste(back: Image.Image, picture: Image.Image, x: float, y: float) -> None:
        back.alpha_composite(picture, (round(x - picture.width / 2), round(y - picture.height / 2)))

    for enemy in ENEMIES:
        # as the game shows it: nose down the screen
        level, left, right = (got[f"{enemy}_top{end}"].transpose(Image.FLIP_TOP_BOTTOM) for end in ("", "_bank_l", "_bank_r"))
        shown = []
        for picture in (level, right, level, left):
            back = Image.new("RGBA", level.size, BACK)
            back.alpha_composite(picture)
            shown.append(back.convert("RGB"))
        shown[0].save(a.out / f"{enemy}.gif", save_all=True, append_images=shown[1:], duration=[500, 450, 300, 450], loop=0, disposal=1)
    shown = []
    for name in ("item_shield_0", "item_shield_1"):
        back = Image.new("RGBA", got[name].size, BACK)
        back.alpha_composite(got[name])
        shown.append(back.convert("RGB"))
    shown[0].save(a.out / "item_shield.gif", save_all=True, append_images=shown[1:], duration=200, loop=0, disposal=1)
    if a.install:
        for name in installed():
            target = root / installed()[name]
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(a.out / f"{name}.png", target)
    print(f"{len(frames())} pictures and {len(ENEMIES) + 1} moving pictures in {a.out}")
    return 0


if __name__ == "__main__":
    if bpy is not None:
        render_all(sys.argv[sys.argv.index("--") + 1])
    else:
        sys.exit(main())
