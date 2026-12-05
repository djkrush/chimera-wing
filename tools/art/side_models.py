"""The models that exist only for side view, built straight in the picture's own plane (X to the right, Y up, Z
toward the eye; one unit is one pixel): the Battloid standing, the machines on the ground, and the HISTONE
BUNKER's parts. tools/art/blender_side.py renders them; this file only builds shapes and needs no Blender.

The Battloid here is the CHIMERA's parts stood up as a walking machine (the owner, 2026-12-05: from the side "you
should be able to see his head, arms, legs, and gun"): the nose folded down as its chest with the canopy on it,
the back plate and folded swing wings as its backpack, the engine nacelles as its legs with the nozzles as feet,
the head raised, the gun pod in its right hand. It faces right. Enemy machines face left.

Second take (2026-12-05) after his words on the first: "way more detail like a 16-bit shooter has on all enemies.
They can be bigger". Every machine is larger and built from many small plates, wheels, hatches, lamps and rivets.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from blender_ship import Model

# name -> (width, height) of the picture before its outline
GROUND = {"tank": (39, 21), "flak": (27, 27), "missile_site": (37, 23), "missile": (13, 5)}
SHOTS = {"flak_shot": (3, 7)}
BUNKER = {"tower": (43, 27), "battery": (31, 23), "lift": (35, 15), "mast": (17, 29), "core": (33, 33)}


def disc(radius: float, sides: int) -> list[tuple[float, float]]:
    return [(math.sin(math.tau * i / sides) * radius, math.cos(math.tau * i / sides) * radius) for i in range(sides)]


def wheel(m: Model, x: float, y: float, radius: float, z0: float, z1: float, color: str, sides: int = 10) -> None:
    m.slab([(px + x, py + y) for px, py in disc(radius, sides)], z0, z1, color)


def plate(m: Model, x0: float, y0: float, x1: float, y1: float, z0: float, z1: float, color: str) -> None:
    """A flat rectangle by two corners."""
    m.slab([(x0, y1), (x1, y1), (x1, y0), (x0, y0)], z0, z1, color)


def limb(m: Model, x: float, y: float, z: float, angle: float, stations: list, color: str, sides: int = 8) -> tuple[float, float]:
    """A round limb hanging from (x, y): its stations run down its own length (0 at the joint, below 0 along it),
    swung `angle` degrees forward. Returns where a point `reach` along it is, for the next joint: the last
    station's place."""
    m.move, m.turn = (x, y, z), angle
    m.loft([(s[0], s[1], s[1], 0.0) for s in stations], color, sides)
    m.move, m.turn = (0.0, 0.0, 0.0), 0.0
    reach = -stations[-1][0]
    return (x + math.sin(math.radians(angle)) * reach, y - math.cos(math.radians(angle)) * reach)


def turned_about(shapes: list, first: int, degrees: float, pivot: tuple[float, float]) -> None:
    """Turns every shape from `first` on about a point of the picture, in the picture's plane."""
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    for i in range(first, len(shapes)):
        verts, faces, color = shapes[i]
        shapes[i] = ([(pivot[0] + (x - pivot[0]) * c - (y - pivot[1]) * s, pivot[1] + (x - pivot[0]) * s + (y - pivot[1]) * c, z) for x, y, z in verts], faces, color)


def battloid(crouch: float = 0.0) -> Model:
    """The Battloid standing, facing right. `crouch` from 0 (standing) to 1 folds it toward the shape it changes
    through: knees bent, body leaning forward, arms drawn in."""
    m = Model()
    c = max(0.0, min(1.0, crouch))
    hip = (-0.5, -1.2 - 3.0 * c)
    # the legs, far one first: thigh, then the engine nacelle as the shin, then the nozzle opened into a foot
    for z, thigh, shin in ((-3.3, -16.0 + 62.0 * c, -24.0 - 30.0 * c), (3.3, 14.0 + 58.0 * c, -4.0 - 42.0 * c)):
        knee = limb(m, hip[0], hip[1], z, thigh, [(0.0, 1.9), (-5.6, 1.6)], "gray")
        limb(m, knee[0], knee[1], z, shin, [(0.9, 1.7), (-0.6, 2.2)], "dark")
        limb(m, knee[0], knee[1], z, shin, [(-0.6, 2.2), (-4.4, 2.4), (-7.6, 2.0)], "white")
        limb(m, knee[0], knee[1], z, shin, [(-3.0, 2.55), (-3.9, 2.55)], "yellow")
        ankle = limb(m, knee[0], knee[1], z, shin, [(-7.6, 2.1), (-9.6, 3.0)], "dark")
        m.move = (ankle[0], ankle[1], z)
        plate(m, -1.6, -0.9, 3.6, 0.5, -1.9, 1.9, "gray")
        m.move = (0.0, 0.0, 0.0)
    plate(m, hip[0] - 2.4, hip[1] - 1.4, hip[0] + 2.6, hip[1] + 1.8, -3.6, 3.6, "gray")
    plate(m, hip[0] + 0.6, hip[1] - 2.6, hip[0] + 2.2, hip[1] - 1.0, -1.2, 1.2, "red")
    body = len(m.shapes)
    hx, hy = hip
    # the waist, and the chest that is the folded nose: white, its canopy down the front slope
    plate(m, hx - 2.0, hy + 1.8, hx + 2.4, hy + 4.6, -2.8, 2.8, "lgray")
    m.slab([(hx - 3.4, hy + 4.4), (hx - 3.4, hy + 11.6), (hx + 1.4, hy + 12.2), (hx + 5.0, hy + 9.6), (hx + 5.4, hy + 6.6), (hx + 2.8, hy + 4.4)], -4.2, 4.2, "white")
    m.slab([(hx + 1.2, hy + 12.3), (hx + 5.0, hy + 9.8), (hx + 5.5, hy + 7.4), (hx + 4.4, hy + 7.4), (hx + 4.0, hy + 9.2), (hx + 1.2, hy + 11.2)], -2.2, 4.5, "sky")
    plate(m, hx - 2.6, hy + 9.6, hx + 1.6, hy + 10.3, 4.2, 4.5, "red")
    plate(m, hx - 0.6, hy + 7.2, hx + 2.0, hy + 8.4, 4.2, 4.5, "yellow")
    plate(m, hx - 2.8, hy + 5.4, hx + 0.4, hy + 6.2, 4.2, 4.5, "dark")
    # the backpack with its thruster, the swing wings folded down along it, the two fins
    m.box(hx - 5.4, hy + 8.2, 0.0, 2.1, 3.7, 3.4, "lgray", bevel=0.5)
    plate(m, hx - 7.2, hy + 3.6, hx - 4.6, hy + 5.4, -2.2, 2.2, "dark")
    for z0, lift in ((-4.3, 0.9), (3.6, 0.0)):
        m.slab([(hx - 4.4, hy + 10.8 + lift), (hx - 6.2, hy + 11.4 + lift), (hx - 12.6, hy + 3.4 + lift), (hx - 12.0, hy + 1.8 + lift), (hx - 5.4, hy + 6.0 + lift)], z0, z0 + 0.7, "white")
        m.slab([(hx - 10.8, hy + 5.2 + lift), (hx - 12.6, hy + 3.4 + lift), (hx - 12.0, hy + 1.8 + lift), (hx - 10.0, hy + 3.0 + lift)], z0 + 0.05, z0 + 0.8, "red")
        m.slab([(hx - 7.2, hy + 8.6 + lift), (hx - 8.2, hy + 7.4 + lift), (hx - 6.6, hy + 6.4 + lift), (hx - 5.8, hy + 7.4 + lift)], z0 + 0.05, z0 + 0.8, "dark")
    for z0 in (-2.4, 1.6):
        m.slab([(hx - 5.2, hy + 11.8), (hx - 4.0, hy + 11.8), (hx - 6.4, hy + 15.6), (hx - 7.6, hy + 15.6)], z0, z0 + 0.7, "white")
        m.slab([(hx - 6.0, hy + 14.6), (hx - 5.4, hy + 14.6), (hx - 6.4, hy + 15.7), (hx - 7.6, hy + 15.7)], z0 - 0.05, z0 + 0.8, "dark")
    # the head: a wedge with its visor to the front and one antenna
    m.slab([(hx - 0.4, hy + 12.0), (hx - 0.4, hy + 14.8), (hx + 1.2, hy + 15.8), (hx + 3.4, hy + 14.6), (hx + 3.6, hy + 12.8), (hx + 2.2, hy + 12.0)], -1.7, 1.7, "white")
    m.slab([(hx + 2.0, hy + 14.6), (hx + 3.5, hy + 14.3), (hx + 3.7, hy + 13.2), (hx + 2.2, hy + 13.4)], -1.9, 1.9, "sky")
    m.slab([(hx - 0.2, hy + 15.0), (hx + 0.5, hy + 15.3), (hx - 2.4, hy + 18.6), (hx - 2.9, hy + 18.2)], 0.8, 1.3, "lgray")
    plate(m, hx - 0.4, hy + 12.0, hx + 0.6, hy + 12.8, -1.9, 1.9, "gray")
    # the far arm, hanging a little back
    elbow = limb(m, hx + 0.6, hy + 9.6, -5.6, -14.0 + 30.0 * c, [(0.0, 1.3), (-4.4, 1.2)], "lgray")
    hand = limb(m, elbow[0], elbow[1], -5.6, 22.0 + 60.0 * c, [(0.0, 1.4), (-4.6, 1.3)], "white")
    plate(m, hand[0] - 0.9, hand[1] - 1.0, hand[0] + 0.9, hand[1] + 0.8, -6.4, -4.8, "gray")
    m.box(hx + 0.6, hy + 10.2, -5.4, 1.9, 1.8, 1.4, "white", bevel=0.4)
    # the near arm with the gun pod in its hand, level, pointing forward
    m.box(hx + 0.6, hy + 10.2, 5.4, 2.1, 1.9, 1.5, "white", bevel=0.4)
    plate(m, hx - 0.6, hy + 10.6, hx + 1.8, hy + 11.2, 6.9, 7.1, "red")
    elbow = limb(m, hx + 0.6, hy + 9.4, 5.6, 18.0 + 30.0 * c, [(0.0, 1.4), (-4.4, 1.3)], "lgray")
    hand = limb(m, elbow[0], elbow[1], 5.6, 78.0 + 20.0 * c, [(0.0, 1.5), (-4.4, 1.4)], "white")
    plate(m, hand[0] - 1.0, hand[1] - 1.1, hand[0] + 1.0, hand[1] + 1.1, 4.7, 6.6, "gray")
    turned_about(m.shapes, body, -34.0 * c, hip)
    # the gun pod: laid in after the body leans, so it stays level whatever the lean
    grip = m.shapes[-1][0]
    gx = sum(v[0] for v in grip) / len(grip)
    gy = sum(v[1] for v in grip) / len(grip)
    plate(m, gx - 4.2, gy - 0.4, gx + 7.6, gy + 1.8, 4.9, 6.9, "dark")
    plate(m, gx - 3.4, gy + 1.8, gx + 3.0, gy + 2.5, 5.3, 6.5, "gray")
    plate(m, gx + 7.6, gy + 0.2, gx + 9.8, gy + 1.2, 5.4, 6.4, "gray")
    plate(m, gx - 1.0, gy + 0.4, gx + 4.0, gy + 0.9, 6.9, 7.1, "lgray")
    return m


def rivets(m: Model, points: list, z: float, color: str = "hull_light") -> None:
    for x, y in points:
        plate(m, x - 0.45, y - 0.45, x + 0.45, y + 0.45, z, z + 0.25, color)


def barrel(m: Model, x: float, y: float, z: float, length: float, angle: float, thick: float, tube: str, tip: str, sleeve: float = 0.0) -> None:
    """A gun barrel from (x, y), `angle` degrees round from straight up toward the left, with a muzzle brake and,
    with `sleeve`, a thicker jacket over its first part."""
    m.move, m.turn = (x, y, z), angle
    m.loft([(0.0, thick, thick, 0.0), (length, thick * 0.9, thick * 0.9, 0.0)], tube)
    if sleeve > 0.0:
        m.loft([(0.0, thick * 1.45, thick * 1.45, 0.0), (sleeve, thick * 1.45, thick * 1.45, 0.0)], "hull_dark")
        m.loft([(sleeve, thick * 1.6, thick * 1.6, 0.0), (sleeve + 0.9, thick * 1.6, thick * 1.6, 0.0)], "hull_light")
    m.loft([(length - 2.2, thick * 1.5, thick * 1.5, 0.0), (length - 0.6, thick * 1.5, thick * 1.5, 0.0)], tip)
    m.loft([(length - 0.6, thick * 0.9, thick * 0.9, 0.0), (length, thick * 0.9, thick * 0.9, 0.0)], "metal")
    m.move, m.turn = (0.0, 0.0, 0.0), 0.0


def tracks(m: Model, x0: float, x1: float, y0: float, y1: float, wheels: int) -> None:
    """A run of track: the belt, its links, the road wheels with lit hubs, a sprocket at each end."""
    m.slab([(x0 + 2.0, y1), (x1 - 2.0, y1), (x1, y1 - 2.0), (x1, y0 + 1.6), (x1 - 1.6, y0), (x0 + 1.6, y0), (x0, y0 + 1.6), (x0, y1 - 2.0)], 0.0, 3.0, "track")
    x = x0 + 1.4
    while x < x1 - 1.0:
        plate(m, x, y0 - 0.1, x + 0.9, y0 + 0.7, 2.6, 3.3, "hull_dark")
        plate(m, x, y1 - 0.7, x + 0.9, y1 + 0.1, 2.6, 3.3, "hull_dark")
        x += 2.0
    middle = (y0 + y1) / 2.0 - 0.3
    span = (x1 - x0 - 8.0) / (wheels - 1)
    for i in range(wheels):
        wx = x0 + 4.0 + span * i
        wheel(m, wx, middle, 2.0, 3.0, 3.5, "hull_dark")
        wheel(m, wx, middle, 1.2, 3.5, 3.8, "hull")
        plate(m, wx - 0.4, middle - 0.4, wx + 0.4, middle + 0.4, 3.8, 4.0, "hull_light")
    for wx in (x0 + 1.9, x1 - 1.9):
        wheel(m, wx, y1 - 2.2, 1.5, 3.0, 3.6, "metal", 8)
        plate(m, wx - 0.4, y1 - 2.6, wx + 0.4, y1 - 1.8, 3.6, 3.9, "glow")


def machine(name: str) -> Model:
    """A machine on the ground or a part of the bunker. Its foot is at the bottom of its picture. A wreck is the
    same thing burnt and broken, on the same foot."""
    m = Model()
    wreck = name.endswith("_wreck")
    base = name[:-6] if wreck else name
    body, light, dark, lamp, steel = ("burnt", "burnt_light", "burnt", "ember", "burnt") if wreck else ("hull", "hull_light", "hull_dark", "glow", "metal")
    stone, stone_l, stone_d = ("burnt", "burnt_light", "burnt") if wreck else ("stone", "stone_light", "stone_dark")

    if base == "tank":
        # faces left: glacis to the left, engine deck and exhausts to the right, the turret a little forward
        tracks(m, -17.0, 17.0, -9.5, -3.5, 6)
        m.slab([(-16.5, -3.6), (-13.0, 0.4), (13.5, 0.4), (16.5, -1.6), (16.5, -3.6)], 0.6, 4.2, "hull")
        m.slab([(-16.5, -3.6), (-13.0, 0.4), (-11.0, 0.4), (-14.5, -3.6)], 0.7, 4.4, "hull_light")
        for x in (-10.0, -4.5, 1.0, 6.5):
            plate(m, x, -5.2, x + 4.9, -2.6, 4.2, 4.7, "hull_light" if int(x) % 2 == 0 else "hull")
            rivets(m, [(x + 0.8, -3.2), (x + 4.1, -3.2)], 4.7, "white")
            plate(m, x, -5.3, x + 4.9, -5.0, 4.7, 4.9, "hull_dark")
        plate(m, 9.0, 0.4, 15.5, 1.6, 0.8, 4.0, "hull_dark")
        for x in (9.8, 11.4, 13.0, 14.6):
            plate(m, x, 0.6, x + 0.7, 1.4, 4.0, 4.3, "metal")
        plate(m, 15.2, -1.0, 17.4, 0.0, 1.0, 2.2, "metal")
        plate(m, 15.2, -2.4, 17.4, -1.6, 2.4, 3.6, "metal")
        plate(m, -12.4, -1.0, -10.6, -0.2, 4.4, 4.7, "white")
        plate(m, -9.0, -1.4, -5.0, -0.8, 4.4, 4.7, "red")
        m.slab([(-8.5, 0.4), (-9.5, 3.0), (-6.5, 6.0), (4.5, 6.0), (7.5, 3.4), (7.0, 0.4)], 1.0, 4.6, "hull",
               ridge=[(-7.6, 0.8, 4.6), (-8.4, 3.0, 4.6), (-6.0, 5.2, 4.6), (4.0, 5.2, 4.6), (6.6, 3.2, 4.6), (6.2, 0.8, 4.6)])
        m.slab([(-9.5, 3.0), (-6.5, 6.0), (-4.5, 6.0), (-7.5, 3.0)], 1.1, 4.8, "hull_light")
        plate(m, 4.5, 1.2, 9.0, 4.8, 1.2, 4.2, "hull_dark")
        rivets(m, [(5.4, 4.0), (8.0, 4.0), (5.4, 2.0), (8.0, 2.0)], 4.2, "hull_light")
        plate(m, -3.0, 6.0, 1.5, 7.6, 1.6, 4.2, "hull_light")
        plate(m, -2.2, 6.6, -0.6, 7.2, 4.2, 4.5, "glow")
        plate(m, 0.2, 7.6, 0.8, 8.4, 2.6, 3.2, "metal")
        plate(m, -5.0, 2.4, 2.0, 2.9, 4.6, 4.8, "hull_dark")
        plate(m, 2.8, 6.0, 3.3, 9.4, 2.4, 2.9, "metal")
        plate(m, -11.0, 2.2, -8.0, 4.6, 2.0, 5.0, "metal")
        barrel(m, -9.0, 3.4, 3.4, 10.5, 78.0, 1.05, "hull_light", "white", sleeve=3.2)
    elif base == "flak":
        # a twin gun on a turntable in an armored pit: sandbag-thick walls, ammunition drums, two long barrels up
        m.slab([(-13.0, -12.5), (-13.0, -8.5), (-11.0, -6.5), (11.0, -6.5), (13.0, -8.5), (13.0, -12.5)], 0.0, 4.0, "hull_dark")
        x = -12.0
        i = 0
        while x < 11.5:
            plate(m, x, -12.4, x + 2.0, -11.0, 4.0, 4.4, "warn" if i % 2 == 0 else "track")
            x += 2.0
            i += 1
        plate(m, -11.0, -10.6, 11.0, -7.2, 4.0, 4.5, "hull")
        rivets(m, [(-9.5, -8.9), (-5.5, -8.9), (-1.5, -8.9), (2.5, -8.9), (6.5, -8.9), (9.5, -8.9)], 4.5, "white")
        plate(m, -11.0, -7.3, 11.0, -6.9, 4.5, 4.8, "hull_light")
        wheel(m, 0.0, -5.6, 6.2, 0.6, 4.2, "metal", 14)
        m.slab([(-6.0, -6.0), (-7.0, 0.0), (-4.0, 4.0), (4.5, 4.0), (7.0, 0.5), (6.0, -6.0)], 1.0, 4.9, "hull",
               ridge=[(-5.2, -5.6, 4.9), (-6.0, 0.0, 4.9), (-3.6, 3.2, 4.9), (4.0, 3.2, 4.9), (6.0, 0.4, 4.9), (5.2, -5.6, 4.9)])
        m.slab([(-7.0, 0.0), (-4.0, 4.0), (-2.4, 4.0), (-5.4, 0.0)], 1.1, 5.1, "hull_light")
        for x in (-9.6, 7.2):
            wheel(m, x + 1.2, -2.6, 2.6, 1.6, 4.6, "hull_dark", 10)
            wheel(m, x + 1.2, -2.6, 1.5, 4.6, 5.0, "hull")
            plate(m, x + 0.8, -3.0, x + 1.6, -2.2, 5.0, 5.2, "warn")
        plate(m, 1.0, 0.6, 4.4, 2.6, 4.9, 5.2, "hull_dark")
        plate(m, 1.6, 1.0, 3.8, 2.2, 5.2, 5.4, "glow")
        plate(m, -4.4, -3.6, 4.4, -3.0, 4.9, 5.1, "red")
        rivets(m, [(-4.2, -1.4), (4.6, -1.4), (-4.8, -5.0), (4.8, -5.0)], 4.9, "white")
        plate(m, -3.4, 3.4, 0.6, 5.6, 2.0, 4.6, "metal")
        for dx in (-2.6, -0.2):
            barrel(m, dx, 4.6, 3.4 + (0.6 if dx > -1 else 0.0), 8.6, 14.0, 0.85, "hull_light", "white", sleeve=2.6)
    elif base == "missile_site":
        # a launcher on outriggers: a generator hut with louvres, a control cab with a lit window, a small dish, and
        # a rail raised to the left with two missiles on it and its ram under it
        m.slab([(-18.0, -11.5), (-18.0, -8.5), (18.0, -8.5), (18.0, -11.5)], 0.0, 3.6, "hull_dark")
        x = -17.0
        i = 0
        while x < 16.5:
            plate(m, x, -11.4, x + 2.2, -10.2, 3.6, 4.0, "warn" if i % 2 == 0 else "track")
            x += 2.2
            i += 1
        for fx in (-16.0, 14.0):
            plate(m, fx, -9.4, fx + 2.6, -7.4, 0.6, 4.2, "metal")
        plate(m, -14.0, -8.5, 16.0, -5.5, 0.6, 4.2, "hull")
        rivets(m, [(-12.5, -7.0), (-8.0, -7.0), (-3.5, -7.0), (1.0, -7.0), (5.5, -7.0), (10.0, -7.0), (14.5, -7.0)], 4.2, "white")
        plate(m, 6.0, -5.5, 16.0, 2.5, 0.8, 4.4, "hull")
        plate(m, 6.0, 2.5, 16.0, 3.3, 0.8, 4.6, "hull_light")
        for y in (-4.4, -2.9, -1.4, 0.1):
            plate(m, 7.0, y, 11.4, y + 0.7, 4.4, 4.7, "hull_dark")
        plate(m, 12.4, -1.0, 15.2, 1.6, 4.4, 4.7, "glow")
        plate(m, 12.4, -4.6, 15.2, -2.0, 4.4, 4.7, "hull_dark")
        plate(m, 13.4, 3.3, 13.9, 7.0, 2.4, 2.9, "metal")
        m.slab([(10.0, 7.4), (13.6, 9.4), (16.0, 7.0), (13.2, 6.0)], 2.0, 3.4, "hull_light")
        plate(m, 12.6, 7.2, 13.6, 8.2, 3.4, 3.7, "glow")
        plate(m, -1.0, -5.5, 4.4, -2.5, 1.0, 4.6, "hull_dark")
        wheel(m, 1.6, -2.6, 2.2, 2.0, 5.0, "metal", 10)
        plate(m, 1.2, -3.0, 2.0, -2.2, 5.0, 5.2, "warn")
        m.move, m.turn = (2.0, -2.6, 2.6), 58.0
        plate(m, -1.2, -1.5, 1.2, 15.5, -0.6, 0.6, "metal")
        for y in (2.0, 6.0, 10.0, 14.0):
            plate(m, -1.4, y, 1.4, y + 0.8, 0.6, 0.9, "hull_light")
        across = (math.cos(math.radians(58.0)), math.sin(math.radians(58.0)))
        for dx in (-1.9, 1.9):
            # one missile each side of the rail's middle
            m.move = (2.0 + across[0] * dx, -2.6 + across[1] * dx, 4.2)
            m.loft([(1.0, 1.25, 1.25, 0.0), (12.0, 1.25, 1.25, 0.0), (15.6, 0.15, 0.15, 0.0)], "white")
            m.loft([(1.0, 1.6, 1.6, 0.0), (2.8, 1.5, 1.5, 0.0)], "missile")
            m.loft([(9.6, 1.4, 1.4, 0.0), (10.6, 1.4, 1.4, 0.0)], "missile")
        m.move, m.turn = (0.0, 0.0, 0.0), 0.0
        barrel(m, -4.0, -6.0, 1.6, 8.0, 20.0, 0.8, "hull_light", "hull_light")
    elif base == "missile":
        m.turn = 90.0
        m.loft([(-6.0, 1.3, 1.3, 0.0), (2.6, 1.6, 1.6, 0.0), (6.4, 0.2, 0.2, 0.0)], "white")
        m.loft([(-6.4, 2.1, 2.1, 0.0), (-4.4, 1.5, 1.5, 0.0)], "missile")
        m.loft([(1.4, 1.75, 1.75, 0.0), (2.6, 1.75, 1.75, 0.0)], "missile")
        m.loft([(-2.4, 1.6, 1.6, 0.0), (-1.6, 1.6, 1.6, 0.0)], "hull_dark")
        m.turn = 0.0
    elif base == "flak_shot":
        m.loft([(-3.4, 1.4, 1.4, 0.0), (1.0, 1.4, 1.4, 0.0), (3.4, 0.3, 0.3, 0.0)], "warn")
        m.loft([(-3.5, 1.0, 1.0, 0.6), (-1.5, 1.0, 1.0, 0.6)], "white")
    elif base == "bunker_tower":
        # a heavy twin turret for a tower's top: a bolted ring, a faceted armored house with a rangefinder arm, a
        # hatch, vents and a red band, a mantlet, and two long guns laid up and to the left
        plate(m, -15.0, -13.5, 15.0, -11.5, 0.0, 4.6, stone_d)
        plate(m, -16.0, -11.5, 16.0, -9.5, 0.0, 5.0, stone_l)
        rivets(m, [(x, -10.5) for x in (-14.0, -10.0, -6.0, -2.0, 2.0, 6.0, 10.0, 14.0)], 5.0, "white" if not wreck else "burnt_light")
        plate(m, -12.0, -9.5, 12.0, -7.5, 0.6, 5.0, steel)
        if wreck:
            m.slab([(-11.0, -7.5), (-9.0, -1.0), (-4.0, -4.0), (1.0, 1.5), (5.0, -3.0), (10.0, -1.0), (11.0, -7.5)], 0.8, 4.8, body)
            m.slab([(-9.0, -1.0), (-4.0, -4.0), (-3.0, -3.0), (-8.0, 0.0)], 0.9, 5.0, light)
            plate(m, -3.0, -6.0, 0.6, -4.8, 5.0, 5.2, lamp)
            plate(m, 4.6, -5.6, 6.6, -4.6, 5.0, 5.2, lamp)
            plate(m, -7.0, -6.6, -5.6, -5.8, 5.0, 5.2, lamp)
            barrel(m, -6.0, -5.0, 3.0, 9.0, 112.0, 1.1, "burnt_light", "burnt_light")
            barrel(m, 6.0, -2.0, 2.6, 6.0, -70.0, 1.0, "burnt_light", "burnt_light")
        else:
            m.slab([(-10.5, -7.5), (-11.5, 0.0), (-7.5, 6.5), (6.0, 6.5), (11.0, 2.0), (10.5, -7.5)], 0.8, 5.2, body,
                   ridge=[(-9.5, -7.0, 5.2), (-10.3, 0.0, 5.2), (-7.0, 5.6, 5.2), (5.6, 5.6, 5.2), (10.0, 1.8, 5.2), (9.5, -7.0, 5.2)])
            m.slab([(-11.5, 0.0), (-7.5, 6.5), (-5.5, 6.5), (-9.5, 0.0)], 0.9, 5.5, light)
            m.slab([(-6.0, 6.5), (-4.5, 9.0), (3.0, 9.0), (5.0, 6.5)], 1.2, 4.8, light)
            plate(m, -3.4, 7.2, 1.6, 8.3, 4.8, 5.1, lamp)
            plate(m, 4.0, 8.6, 4.6, 12.5, 2.6, 3.1, steel)
            plate(m, 3.2, 12.0, 5.4, 12.6, 2.6, 3.1, "red")
            plate(m, -9.6, -4.2, 9.8, -3.4, 5.2, 5.5, "red")
            plate(m, 2.0, -1.6, 8.0, 3.6, 5.2, 5.5, dark)
            rivets(m, [(2.9, 2.8), (7.1, 2.8), (2.9, -0.8), (7.1, -0.8)], 5.5, "white")
            for y in (-6.6, -5.4):
                plate(m, 1.0, y, 8.6, y + 0.6, 5.2, 5.5, dark)
            rivets(m, [(-8.6, -6.2), (-8.6, -1.6), (-5.0, 4.6), (-0.4, 4.6), (4.2, 4.6)], 5.2, "white")
            plate(m, 9.0, 3.0, 13.6, 4.6, 2.0, 4.4, steel)
            plate(m, 12.8, 3.4, 13.6, 4.2, 4.4, 4.6, lamp)
            plate(m, -11.6, -1.0, -8.0, 5.0, 1.6, 5.6, steel)
            for dy, z in ((0.2, 3.2), (3.0, 4.0)):
                barrel(m, -9.4, dy + 0.4, z, 12.6, 62.0, 1.15, "hull_light", "white", sleeve=3.6)
    elif base == "bunker_battery":
        # a box of nine launch tubes on a turntable, tilted up to the left, with its loader, cables and lamps
        plate(m, -15.0, -11.5, 15.0, -9.5, 0.0, 4.6, stone_d)
        plate(m, -14.0, -9.5, 14.0, -7.5, 0.0, 5.0, stone_l)
        rivets(m, [(x, -8.5) for x in (-12.0, -8.0, -4.0, 0.0, 4.0, 8.0, 12.0)], 5.0, "white" if not wreck else "burnt_light")
        if wreck:
            m.slab([(-12.0, -7.5), (-10.0, -2.0), (-3.0, -4.5), (3.0, 0.0), (8.0, -3.0), (12.0, -7.5)], 0.6, 4.6, body)
            m.slab([(-10.0, -2.0), (-3.0, -4.5), (-2.4, -3.4), (-9.4, -1.0)], 0.7, 4.9, light)
            plate(m, -6.0, -6.4, -3.0, -5.4, 4.9, 5.1, lamp)
            plate(m, 3.0, -5.0, 5.0, -4.0, 4.9, 5.1, lamp)
            plate(m, -1.0, -6.6, 0.4, -5.8, 4.9, 5.1, lamp)
        else:
            wheel(m, 2.0, -6.4, 5.0, 0.6, 4.4, steel, 12)
            plate(m, 6.0, -7.5, 13.0, 1.5, 0.8, 4.4, body)
            plate(m, 6.0, 1.5, 13.0, 2.3, 0.8, 4.7, light)
            for y in (-6.0, -4.4, -2.8):
                plate(m, 7.0, y, 12.0, y + 0.7, 4.4, 4.7, dark)
            plate(m, 9.0, -0.8, 12.0, 0.8, 4.4, 4.7, lamp)
            m.move, m.turn = (-1.0, -2.0, 2.6), 28.0
            plate(m, -7.5, -5.0, 7.5, 9.0, -2.0, 2.0, body)
            plate(m, -7.5, 9.0, 7.5, 9.8, -2.0, 2.4, light)
            plate(m, -7.5, -5.6, 7.5, -5.0, -2.0, 2.4, dark)
            for row, y in enumerate((5.4, 1.4, -2.6)):
                for col, x in enumerate((-4.8, 0.0, 4.8)):
                    plate(m, x - 1.9, y - 1.6, x + 1.9, y + 1.6, 2.0, 2.3, "metal")
                    wheel(m, x, y, 1.25, 2.3, 2.6, "missile" if (row + col) % 2 == 0 else "white", 8)
                    plate(m, x - 0.35, y - 0.35, x + 0.35, y + 0.35, 2.6, 2.8, "white" if (row + col) % 2 == 0 else "red")
            rivets(m, [(-6.8, 8.2), (6.8, 8.2), (-6.8, -4.2), (6.8, -4.2)], 2.0, "white")
            plate(m, -7.4, 3.2, -7.0, 3.6, 2.0, 2.3, "warn")
            m.move, m.turn = (0.0, 0.0, 0.0), 0.0
            plate(m, -13.0, -7.5, -9.0, -4.5, 0.8, 4.2, dark)
            plate(m, -12.2, -6.6, -9.8, -5.4, 4.2, 4.5, "warn")
    elif base == "bunker_lift":
        # the lift's deck in its pit: a striped deck on scissor legs between two lamp posts
        plate(m, -17.0, -7.5, 17.0, -5.5, 0.0, 4.6, stone_d)
        if wreck:
            m.slab([(-15.0, -5.5), (-11.0, -1.0), (-2.0, -3.6), (6.0, -0.4), (15.0, -5.5)], 0.6, 4.4, body)
            m.slab([(-11.0, -1.0), (-2.0, -3.6), (-1.6, -2.6), (-10.4, 0.0)], 0.7, 4.7, light)
            plate(m, -6.0, -4.6, -3.0, -3.8, 4.7, 4.9, lamp)
            plate(m, 5.0, -4.2, 7.0, -3.4, 4.7, 4.9, lamp)
        else:
            for x in (-15.6, 15.6):
                plate(m, x - 1.4, -5.5, x + 1.4, 5.0, 0.6, 4.6, body)
                plate(m, x - 1.4, 5.0, x + 1.4, 5.8, 0.6, 4.9, light)
                plate(m, x - 0.7, 6.0, x + 0.7, 7.2, 3.0, 4.2, "warn")
                rivets(m, [(x, -3.0), (x, 0.0), (x, 3.0)], 4.6, "white")
            for a, b in (((-12.0, -5.0), (10.0, 0.6)), ((12.0, -5.0), (-10.0, 0.6))):
                m.slab([(a[0] - 0.6, a[1]), (a[0] + 0.6, a[1]), (b[0] + 0.6, b[1]), (b[0] - 0.6, b[1])], 1.6, 2.4, steel)
            wheel(m, 0.0, -2.2, 1.2, 2.4, 3.0, light, 8)
            plate(m, -13.6, 0.6, 13.6, 2.6, 0.8, 4.4, light)
            x = -13.6
            i = 0
            while x < 13.0:
                plate(m, x, 0.7, x + 2.2, 1.5, 4.4, 4.7, "warn" if i % 2 == 0 else "track")
                x += 2.26
                i += 1
            plate(m, -13.6, 2.6, 13.6, 3.2, 0.8, 4.7, dark)
            rivets(m, [(x, 2.0) for x in (-12.0, -8.0, -4.0, 0.0, 4.0, 8.0, 12.0)], 4.7, "white")
    elif base == "bunker_mast":
        # a lattice mast with a dish that looks left, two whip aerials and a red lamp
        plate(m, -7.0, -14.5, 7.0, -12.5, 0.0, 4.0, stone_d)
        plate(m, -5.0, -12.5, 5.0, -11.0, 0.4, 4.4, steel)
        if wreck:
            m.slab([(-4.0, -11.0), (-3.0, -5.0), (0.0, -8.0), (3.0, -6.0), (4.0, -11.0)], 0.6, 4.0, body)
            plate(m, -1.0, -9.6, 1.0, -8.8, 4.0, 4.2, lamp)
            m.slab([(2.0, -11.0), (8.0, -9.0), (8.4, -10.0), (2.6, -12.0)], 1.0, 2.0, light)
        else:
            for x in (-2.4, 2.4):
                plate(m, x - 0.5, -11.0, x + 0.5, 7.0, 1.6, 2.6, steel)
            for y in (-9.0, -5.0, -1.0, 3.0, 7.0):
                plate(m, -2.9, y - 0.4, 2.9, y + 0.4, 2.6, 3.0, light)
            for y in (-9.0, -5.0, -1.0, 3.0):
                m.slab([(-2.6, y), (-1.8, y), (2.6, y + 4.0), (1.8, y + 4.0)], 2.0, 2.5, dark)
            plate(m, -1.6, 7.0, 1.6, 9.0, 1.4, 3.4, body)
            m.slab([(-7.6, 6.0), (-5.6, 12.6), (-2.6, 13.4), (-1.0, 9.6), (-3.0, 6.6)], 1.8, 3.6, light)
            m.slab([(-6.6, 7.0), (-5.2, 11.6), (-3.2, 12.2), (-2.2, 9.6), (-3.4, 7.6)], 3.6, 3.9, body)
            plate(m, -5.2, 9.2, -4.0, 10.4, 3.9, 4.2, lamp)
            plate(m, 1.8, 9.0, 2.3, 13.6, 2.0, 2.5, steel)
            plate(m, 3.2, 8.0, 3.7, 11.6, 2.0, 2.5, steel)
            plate(m, -0.6, 9.0, 0.6, 10.2, 3.4, 3.8, "red")
    elif base == "bunker_core":
        # the keep's port: a bolted round frame of steel in stone, armored glass, and behind it one spool with its
        # strand wound round it (a nucleosome: DNA wound about a spool of eight histone proteins)
        plate(m, -16.0, -16.0, 16.0, 16.0, 0.0, 2.0, stone_d)
        for x0, y0, x1, y1 in ((-16.0, 13.0, 16.0, 16.0), (-16.0, -16.0, 16.0, -13.0), (-16.0, -13.0, -13.0, 13.0), (13.0, -13.0, 16.0, 13.0)):
            plate(m, x0, y0, x1, y1, 2.0, 3.0, stone)
        for x in (-11.0, -5.5, 0.0, 5.5, 11.0):
            plate(m, x - 0.3, 13.0, x + 0.3, 16.0, 3.0, 3.2, stone_d)
            plate(m, x - 0.3, -16.0, x + 0.3, -13.0, 3.0, 3.2, stone_d)
        for y in (-8.0, 0.0, 8.0):
            plate(m, -16.0, y - 0.3, -13.0, y + 0.3, 3.0, 3.2, stone_d)
            plate(m, 13.0, y - 0.3, 16.0, y + 0.3, 3.0, 3.2, stone_d)
        wheel(m, 0.0, 0.0, 13.6, 2.0, 3.6, steel, 20)
        wheel(m, 0.0, 0.0, 12.4, 3.6, 4.0, light, 20)
        for i in range(12):
            a = math.tau * i / 12.0
            rivets(m, [(math.sin(a) * 13.0, math.cos(a) * 13.0)], 4.0, "white" if not wreck else "burnt_light")
        wheel(m, 0.0, 0.0, 11.0, 4.0, 4.3, "shadow", 20)
        if wreck:
            m.slab([(-9.0, -9.0), (-6.0, -1.0), (-1.0, -4.6), (4.0, 2.0), (9.0, -9.0)], 4.3, 5.4, body)
            plate(m, -3.0, -7.0, 1.0, -5.8, 5.4, 5.6, lamp)
            plate(m, 4.0, -4.0, 6.0, -3.0, 5.4, 5.6, lamp)
            m.slab([(-10.0, 4.0), (-4.0, 9.0), (-3.4, 8.0), (-9.4, 3.0)], 4.3, 4.8, light)
        else:
            wheel(m, 0.0, 0.0, 9.6, 4.3, 4.5, "strand_dark", 20)
            for i in range(8):
                a = math.tau * i / 8.0
                wheel(m, math.sin(a) * 5.0, math.cos(a) * 5.0, 2.7, 4.5, 6.4, "spool", 8)
                wheel(m, math.sin(a) * 5.0, math.cos(a) * 5.0, 1.3, 6.4, 6.8, "white", 8)
            for y in (6.4, 2.2, -2.2, -6.4):
                m.slab([(-10.0, y + 1.9), (10.0, y - 0.5), (10.0, y - 1.7), (-10.0, y + 0.7)], 6.4, 7.0, "strand")
            wheel(m, 0.0, 0.0, 1.9, 6.8, 7.4, "glow", 8)
            plate(m, -0.6, -0.6, 0.6, 0.6, 7.4, 7.6, "white")
            m.slab([(-9.0, 4.0), (-4.0, 9.0), (-3.6, 8.4), (-8.4, 3.6)], 7.6, 7.8, "white")
        for x in (-14.5, 14.5):
            for y in (-10.5, 10.5):
                plate(m, x - 0.9, y - 0.9, x + 0.9, y + 0.9, 3.0, 3.6, "warn" if not wreck else "burnt_light")
    else:
        raise KeyError(name)
    return m
