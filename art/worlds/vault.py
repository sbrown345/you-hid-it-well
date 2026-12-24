"""The Vault, nine floors down through the middle of the School's island. Three of its floors can be walked, side by side
in one world and too far apart to see one another: the hall of sealed secrets, the oil store, and the flooded ninth."""
import math
import random

import plan as T
from pieces import Arch, Block

try:
    import kit as K
    from kit import Move, spin
except ImportError:
    pass

HALF = 60.0
# Every wall is this wide and high. Floors are eight-sided, with one wall across each corner.
WIDE, HIGH = 7.6, 5.6
CORNER = WIDE * math.sqrt(0.5)
# Each floor's middle, and how many walls long it is from west to east and from south to north.
FIRST, THIRD, NINTH = (-50.0, -40.0, 1, 3), (50.0, -40.0, 1, 2), (0.0, 40.0, 3, 3)
SHAFT, SPRING = 3.0, 3.2
# The stone that stands out of the ninth floor's water: boxes by west, south, east and north, then circles.
SLABS = [(-5, 23, 5, 29.6), (-1.5, 29, 1.5, 33), (-17, 35, -10.2, 45), (-11.6, 38.6, -7, 41.4), (10.2, 36, 17, 44), (7, 38.6, 11.6, 41.4), (-1.3, 47, 1.3, 51)]
ROUNDS = [(0, 40, 8.0), (0, 53, 3.4)]


def hall(x, y, floor):
    """Metres to the nearest wall of a floor, below 0 beyond it."""
    cx, cy, nx, ny = floor
    dx, dy = abs(x - cx), abs(y - cy)
    hx, hy = nx * WIDE / 2 + CORNER, ny * WIDE / 2 + CORNER
    return min(hx - dx, hy - dy, (hx + hy - CORNER - dx - dy) * math.sqrt(0.5))


def stone(x, y):
    """Metres to the nearest edge of what can be stood on, below 0 beyond it."""
    if y > 0:
        parts = [min(x - x0, x1 - x, y - y0, y1 - y) for x0, y0, x1, y1 in SLABS] + [r - math.hypot(x - cx, y - cy) for cx, cy, r in ROUNDS]
        return min(max(parts), math.hypot(x - NINTH[0], y - NINTH[1]) - SPRING, hall(x, y, NINTH))
    if x < 0:
        return min(hall(x, y, FIRST), math.hypot(x - FIRST[0], y - FIRST[1]) - SHAFT)
    return hall(x, y, THIRD)


class Side(T.Piece):
    """One wall of a floor, with its back to the rock. Only its front is ever seen."""

    def things(self):
        t = self.thing()
        t.face("front", (-WIDE / 2, 0, HIGH), (WIDE, 0, 0), (0, 0, -HIGH), 3, (1.3, 2.2))
        return [t]

    def solids(self):
        at = T.turned(self.x, self.y, self.turn)((0, 0.5, 0))
        return [(at[0], at[1], self.turn, WIDE + 0.8, 1.0, HIGH + 9)]

    def trim(self, kit, paint="deep"):
        """What all the walls share: a footing, a cornice, and a gold line."""
        kit.masonry(WIDE, 0.5, Move((-WIDE / 2, -0.1, 0)), block=0.95, course=0.5, paint=paint, back="black", deep=0.24)
        kit.masonry(WIDE, 0.44, Move((-WIDE / 2, -0.16, HIGH - 0.44)), block=0.76, course=0.44, paint=paint, back="black", deep=0.34)
        kit.box("gold", (WIDE, 0.1, 0.07), Move((0, -0.2, HIGH - 0.52)))


def cubby(kit, x, z, w, h):
    """A hole in the shelves with something in it that nobody may know."""
    r = kit.rng
    kit.box("black", (w, 0.1, h), Move((x, 0.3, z + h / 2)), 1.6)
    at = lambda dx, dz=0.0: Move((x + dx, 0.05, z + dz))
    what = r.random()
    if what < 0.34:
        for k in range(r.randint(1, 3)):
            size = r.uniform(0.1, 0.15)
            dx = (k - 1) * 0.24 + r.uniform(-0.04, 0.04)
            shell(kit, at(dx) @ spin(r.uniform(-40, 40)), size, r.choice(("pink", "sail", "coral", "sail")))
    elif what < 0.58:
        for k in range(r.randint(3, 6)):
            dx, dz = r.uniform(-w * 0.32, w * 0.32), 0.07 + 0.1 * (k % 2)
            kit.lathe("sail", [(0.055, 0), (0.055, 0.4)], at(dx, dz) @ spin(90, "X"), 10, False, tint=r.uniform(0.75, 1.05))
            kit.ball("red", 0.032, at(dx, dz) @ Move((0, -0.4, 0.05)), rings=4, sides=6)
    elif what < 0.76:
        jar(kit, at(r.uniform(-0.1, 0.1)), r.uniform(0.75, 1.0) * h * 0.86, r.choice(("terracotta", "verdigris", "blue", "terracotta")))
    elif what < 0.9:
        for k in range(r.randint(1, 2)):
            dz = 0.24 * k
            kit.box("plank", (0.5 - 0.08 * k, 0.4, 0.22), at(r.uniform(-0.06, 0.06), 0.11 + dz), kit.shade(0.75, 1.15))
            kit.ball("gold", 0.045, at(0, 0.11 + dz) @ Move((0, -0.22, 0)), rings=4, sides=8)
    else:
        kit.lathe("sail", [(0.09, 0), (0.08, 0.16)], at(0), 10)
        kit.ball("lamp", 0.06, at(0, 0.23), (0.7, 0.7, 1.5), rings=6, sides=8)


def shell(kit, at, size, paint):
    for k in range(7):
        a = 1.05 * k
        r = size * (1 - 0.12 * k)
        kit.ball(paint, r, at @ Move((size * 0.5 * math.cos(a) * (0.4 + 0.1 * k), -0.03 * k, size * 0.95 + size * 0.42 * math.sin(a))), (1, 0.8, 0.95), rings=6, sides=9, tint=0.82 + 0.05 * k)
    kit.ball("red", size * 0.34, at @ Move((size * 0.75, -size * 0.6, size * 0.7)), rings=5, sides=7)


def jar(kit, at, tall, paint):
    kit.lathe(paint, [(0.36 * tall, 0), (0.44 * tall, 0.3 * tall), (0.36 * tall, 0.66 * tall), (0.2 * tall, 0.82 * tall), (0.27 * tall, 0.94 * tall)], at, 14)
    kit.lathe("sail", [(0.25 * tall, 0.9 * tall), (0.2 * tall, 1.0 * tall), (0.02, 1.02 * tall)], at, 12)


def shelving(kit, x0, x1, z0, z1, wide=0.76, high=0.74):
    n, rows = round((x1 - x0) / wide), round((z1 - z0) / high)
    w, h = (x1 - x0) / n, (z1 - z0) / rows
    kit.box("dark", (x1 - x0, 0.1, z1 - z0), Move(((x0 + x1) / 2, 0.36, (z0 + z1) / 2)))
    for j in range(rows):
        for i in range(n):
            cubby(kit, x0 + (i + 0.5) * w, z0 + j * h + 0.04, w - 0.1, h - 0.08)
    for j in range(rows + 1):
        kit.box("plank", (x1 - x0 + 0.06, 0.5, 0.09), Move(((x0 + x1) / 2, 0.08, z0 + j * h)), kit.shade(0.72, 1.0))
    for i in range(n + 1):
        kit.box("timber", (0.09, 0.46, z1 - z0), Move((x0 + i * w, 0.08, (z0 + z1) / 2)), kit.shade(0.85, 1.15))


def ear(kit, at, size):
    """The Vault's sign."""
    for k in range(22):
        a = -2.4 + k * 0.235
        r = size * (1 - 0.024 * k)
        kit.ball("gold", 0.16 * size, at @ Move((r * math.sin(a) * 0.72, 0, r * math.cos(a))), rings=5, sides=8)
    for k in range(12):
        a = -1.6 + k * 0.3
        kit.ball("gold", 0.12 * size, at @ Move((0.42 * size * math.sin(a), -0.01, 0.11 * size + 0.5 * size * math.cos(a))), rings=5, sides=8)


class Shelves(Side):
    """Shelves from floor to ceiling, with a ladder along them."""

    kind = "shelves"

    def model(self, kit):
        kit.box("deep", (WIDE, 0.4, HIGH), Move((0, 0.62, HIGH / 2)))
        shelving(kit, -WIDE / 2 + 0.1, WIDE / 2 - 0.1, 0.52, HIGH - 0.6)
        self.trim(kit)
        for s in (-1, 1):
            kit.rod("timber", (1.6 + s * 0.26, -0.75, 0), (1.6 + s * 0.22, -0.28, 4.7), 0.05, 0.045)
        for k in range(12):
            z = 0.3 + 0.37 * k
            kit.rod("timber", (1.34, -0.72 + 0.1 * z, z), (1.86, -0.72 + 0.1 * z, z), 0.03, 0.03, tint=1.2)


class Niche(Side):
    """Shelves on both sides of an arch with a lamp and three great jars in it."""

    kind = "niche"

    def model(self, kit):
        kit.box("deep", (WIDE, 0.3, HIGH), Move((0, 1.3, HIGH / 2)), 0.6)
        for s in (-1, 1):
            shelving(kit, *sorted((s * 1.62, s * (WIDE / 2 - 0.08))), 0.52, HIGH - 0.6)
            kit.masonry(0.5, HIGH - 0.6, Move((s * 1.36 - 0.25, -0.12, 0.4)), block=0.5, course=0.4, paint="lime", back="coral", deep=0.3)
        for k in range(13):
            a = math.pi * k / 12
            kit.box("lime" if k % 2 else "coral", (0.36, 0.36, 0.42), Move((-1.28 * math.cos(a), -0.12, 3.1 + 1.28 * math.sin(a))) @ spin(math.degrees(a) - 90, "Y"), kit.shade(0.9, 1.08))
        for s in (-1, 1):
            for k in range(6):
                a0, a1 = math.pi / 2 * k / 6, math.pi / 2 * (k + 1) / 6
                x0, x1 = s * 1.3 * math.cos(a0), s * 1.3 * math.cos(a1)
                kit.box("deep", (abs(x1 - x0) + 0.02, 0.3, HIGH - 3.1 - 1.3 * math.sin(a0)), Move(((x0 + x1) / 2, 0.1, (HIGH + 3.1 + 1.3 * math.sin(a0)) / 2)), kit.shade(0.9, 1.1))
        ear(kit, Move((0, -0.26, 4.86)), 0.3)
        for x, tall, name in ((-0.72, 1.5, "blue"), (0.72, 1.5, "blue"), (0.0, 1.9, "terracotta")):
            jar(kit, Move((x, 0.55 if x else 0.8, 0.5)), tall, name)
        kit.box("lime", (2.5, 1.3, 0.5), Move((0, 0.5, 0.25)), 0.9)
        kit.rod("iron", (0, 0.4, 4.3), (0, 0.4, 3.5), 0.02, 0.02)
        kit.lathe("gold", [(0.05, 3.55), (0.24, 3.36), (0.2, 3.26), (0.04, 3.2)], Move((0, 0.4, 0)), 14)
        kit.ball("lamp", 0.13, Move((0, 0.3, 3.46)), (1, 1, 1.3))
        self.trim(kit)


class Masonry(Side):
    """Plain blocks with hooks full of lamps that nobody has lit."""

    kind = "blocks"

    def model(self, kit):
        kit.masonry(WIDE, HIGH, Move((-WIDE / 2, 0.1, 0)), block=1.1, course=0.56, paint="warmstone", back="black", deep=0.3)
        for z in (2.3,):
            kit.box("timber", (WIDE - 0.5, 0.14, 0.2), Move((0, -0.14, z)), kit.shade())
            for k in range(11):
                x = -WIDE / 2 + 0.65 + 0.63 * k
                kit.rod("iron", (x, -0.24, z), (x, -0.24, z - 0.22), 0.02, 0.02)
                kit.lathe("gold" if k % 3 else "verdigris", [(0.03, -0.24), (0.15, -0.36), (0.13, -0.6), (0.17, -0.64), (0.05, -0.7)], Move((x, -0.26, z)), 12, tint=kit.rng.uniform(0.7, 1.0))
        for x in (-2.5, 0.0, 2.5):
            kit.box("black", (0.8, 0.3, 0.9), Move((x, 0.0, 3.5)), 2.0)
            kit.lathe("terracotta", [(0.2, 0), (0.24, 0.1), (0.05, 0.14)], Move((x, -0.05, 3.06)), 14)
            kit.ball("lamp", 0.1, Move((x, -0.08, 3.28)), (0.8, 0.8, 1.5))
            for s in (-1, 1):
                kit.box("coral", (0.16, 0.34, 1.0), Move((x + s * 0.46, -0.04, 3.5)), kit.shade())
            kit.box("coral", (1.16, 0.36, 0.17), Move((x, -0.05, 4.05)), kit.shade())
        self.trim(kit, "warmstone")


def rock_face(kit, near=lambda x, z: 1.0, across=46, up=34):
    """Hewn rock, with the marks of picks, and weed as high as the water has been."""
    r = kit.rng
    phases = [(r.uniform(0.5, 2.6), r.uniform(0.5, 2.6), r.uniform(0, 6)) for _ in range(9)]
    def out(x, z):
        v = sum(math.sin(a * x + b * z + c) * math.cos(b * x - a * z * 0.6 + c) for a, b, c in phases) / 9
        ledge = 0.16 * math.sin(4.4 * z + 0.7 * math.sin(1.4 * x))
        return 0.1 - (0.75 * v + ledge) * near(x, z)
    at = lambda i, j: (-WIDE / 2 + i * WIDE / across, j * HIGH / up)
    for j in range(up):
        for i in range(across):
            spots = [at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)]
            x, z = at(i + 0.5, j + 0.5)
            edge = lambda px, pz: out(px, pz) if abs(px) < WIDE / 2 - 0.01 else 0.05 + 0.1 * math.sin(3 * pz)
            line = 0.85 + 0.3 * math.sin(1.7 * x) + 0.16 * math.sin(5.1 * x)
            name = "weed" if z < line and r.random() < 0.8 else "deep"
            kit.add(name, [(px, edge(px, pz), pz) for px, pz in spots], [(0, 1, 2, 3)], None, r.uniform(0.86, 1.12) * (0.8 + 0.05 * z), True)
    for k in range(5):
        x = r.uniform(-WIDE / 2 + 0.3, WIDE / 2 - 0.3)
        z = r.uniform(3.4, HIGH)
        kit.rod("deepwater", (x, -0.75, z), (x + r.uniform(-0.1, 0.1), -0.72, 0), 0.02, 0.05, tint=2.4)


class Cliff(Side):
    kind = "cliff"

    def model(self, kit):
        rock_face(kit)
        for k in range(3):
            shell(kit, Move((-2.6 + 2.4 * k, -0.6, 1.4 + 0.9 * (k % 2))), 0.12, "sail")


class Scratches(Side):
    """The oldest wall: somebody's child drew on it, as high as a child can reach."""

    kind = "scratches"

    def model(self, kit):
        flat = lambda x, z: 0.12 if abs(x) < 2.3 and 0.3 < z < 3.0 else 1.0
        rock_face(kit, flat)
        kit.box("rockface", (4.3, 0.12, 2.5), Move((0, -0.1, 1.75)))
        def line(ax, az, bx, bz, thick=0.05, paint="chalkmark"):
            kit.box(paint, (math.hypot(bx - ax, bz - az) + thick * 0.8, 0.05, thick), Move(((ax + bx) / 2, -0.19, (az + bz) / 2)) @ spin(-math.degrees(math.atan2(bz - az, bx - ax)), "Y"))
        def curve(points, thick=0.05):
            for a, b in zip(points[:-1], points[1:]):
                line(*a, *b, thick)
        curve([(-1.5 + 0.3 * k, 1.12 - 0.36 * math.sin(math.pi * k / 10)) for k in range(11)], 0.07)
        curve([(-1.5, 1.12), (1.5, 1.12)], 0.06)
        for x, tall in ((-0.45, 0.95), (0.42, 0.58)):
            line(x, 1.14, x, 1.14 + tall * 0.68)
            curve([(x + 0.13 * tall * math.cos(t), 1.14 + tall * 0.84 + 0.16 * tall * math.sin(t)) for t in [2 * math.pi * k / 10 for k in range(11)]])
        line(-0.45, 1.6, 0.0, 1.42)
        line(0.42, 1.42, 0.0, 1.42)
        line(-0.45, 1.6, -0.8, 1.36)
        for k in range(5):
            curve([(-2.0 + 0.8 * k + 0.1 * n, 0.66 + 0.06 * math.sin(math.pi * n / 2)) for n in range(6)], 0.035)
        strokes = dict(A=[((0, 0), (0.5, 1)), ((0.5, 1), (1, 0)), ((0.22, 0.42), (0.78, 0.42))], M=[((0, 0), (0.1, 1)), ((0.1, 1), (0.5, 0.35)), ((0.5, 0.35), (0.9, 1)), ((0.9, 1), (1, 0))], U=[((0, 1), (0.1, 0.12)), ((0.1, 0.12), (0.5, 0)), ((0.5, 0), (0.9, 0.12)), ((0.9, 0.12), (1, 1))])
        for n, letter in enumerate("AMMU"):
            for (x0, z0), (x1, z1) in strokes[letter]:
                at = lambda x, z: (-1.5 + n * 0.46 + x * 0.34, 2.34 + z * 0.4 + 0.03 * n)
                line(*at(x0, z0), *at(x1, z1), 0.05)


class Stairs(Side):
    """The way to the other floors: steps that wind up into the dark."""

    kind = "stairs"

    def model(self, kit):
        for x0, x1, z0 in ((-WIDE / 2, -1.5, 0.0), (1.5, WIDE / 2, 0.0), (-1.5, 1.5, 3.9)):
            kit.masonry(x1 - x0, HIGH - z0, Move((x0, 0.08, z0)), block=0.95, course=0.5, paint="deep", back="black", deep=0.3)
        kit.box("black", (3.2, 0.1, 4.2), Move((0, 2.0, 2.1)))
        for k in range(12):
            turn = 0.045 * k * k
            kit.box("lime", (2.9 - 0.02 * k, 0.4, 0.3), Move((0.05 * turn, 0.12 + 0.15 * k, 0.14 + 0.29 * k)) @ spin(-1.2 * k), (1.02 - 0.05 * k,) * 3)
            kit.box("coral", (2.9 - 0.02 * k, 0.06, 0.05), Move((0.05 * turn, -0.09 + 0.15 * k, 0.27 + 0.29 * k)) @ spin(-1.2 * k), (1.0 - 0.05 * k,) * 3)
        for s in (-1, 1):
            kit.masonry(0.46, 3.0, Move((s * 1.68 - 0.23, -0.12, 0)), block=0.46, course=0.43, paint="lime", back="coral", deep=0.34)
            kit.box("coral", (0.62, 0.5, 0.18), Move((s * 1.68, -0.14, 3.05)), kit.shade())
            kit.rod("gold", (s * 2.5, -0.2, 2.2), (s * 2.5, -0.5, 2.4), 0.04, 0.04)
            kit.lathe("gold", [(0.03, 2.3), (0.2, 2.42), (0.22, 2.56)], Move((s * 2.5, -0.52, 0)), 14)
            kit.ball("lamp", 0.14, Move((s * 2.5, -0.52, 2.72)), (0.8, 0.8, 1.5))
        for k in range(13):
            a = math.pi * k / 12
            kit.box("lime" if k % 2 else "coral", (0.4, 0.42, 0.46), Move((-1.68 * math.cos(a), -0.12, 3.15 + 0.98 * math.sin(a))) @ spin(math.degrees(a) - 90, "Y"), kit.shade(0.88, 1.08))
        kit.rod("sail", (-1.4, -0.3, 1.0), (1.2, 1.4, 3.6), 0.035, 0.03)
        ear(kit, Move((0, -0.24, 4.62)), 0.26)
        self.trim(kit)


class WayOut(Side):
    """The back of the round door. The bolts are on this side."""

    kind = "wayout"

    def model(self, kit):
        kit.masonry(WIDE, HIGH, Move((-WIDE / 2, 0.12, 0)), block=1.1, course=0.56, paint="deep", back="black", deep=0.3)
        middle = Move((0, -0.1, 2.15))
        flat = spin(90, "X")
        for r, name, out in ((2.1, "coral", 0.0), (1.92, "gold", 0.08), (1.84, "crystal", 0.1), (1.78, "verdigris", 0.2), (1.3, "deep", 0.26), (1.2, "verdigris", 0.32), (0.55, "gold", 0.4), (0.42, "verdigris", 0.46)):
            kit.lathe(name, [(r, 0), (r, 0.1)], middle @ Move((0, -out + 0.1, 0)) @ flat, 48, smooth=False)
        for k in range(24):
            a = 15 * k
            kit.box("coral" if k % 2 else "lime", (0.5, 0.3, 0.34), middle @ spin(a, "Y") @ Move((0, -0.02, 2.26)), kit.shade(0.9, 1.1))
        for k in range(8):
            kit.box("gold", (0.2, 0.16, 1.12), middle @ spin(45 * k, "Y") @ Move((0, -0.38, 1.16)), kit.shade(0.85, 1.05))
            kit.ball("gold", 0.12, middle @ spin(45 * k + 22.5, "Y") @ Move((0, -0.3, 1.54)), rings=6, sides=10)
        for x, z, r, n in ((-2.75, 3.6, 0.7, 12), (2.8, 1.2, 0.86, 14), (2.72, 2.86, 0.62, 10)):
            gear = Move((x, -0.1, z))
            kit.lathe("gold", [(r * 0.86, 0), (r * 0.86, 0.14)], gear @ flat, 28, smooth=False, tint=0.72)
            kit.lathe("deep", [(r * 0.5, 0), (r * 0.5, 0.18)], gear @ flat, 24, smooth=False)
            for k in range(n):
                kit.box("gold", (0.15, 0.13, 0.2), gear @ spin(360 * k / n, "Y") @ Move((0, -0.07, r * 0.94)), kit.shade(0.6, 0.85))
        for k in range(3):
            kit.box("lime", (3.4 - 0.3 * k, 1.2 - 0.36 * k, 0.16), Move((0, -0.5 + 0.12 * k, 0.08 + 0.16 * k)), kit.shade(0.9, 1.05))
        self.trim(kit)


class Rib(Arch):
    kind, paint, cap, crest = "rib", "deep", "lime", 0.7
    width, height, rise = 6.4, 4.4, 2.4

    def crown_model(self, kit):
        for s in (-1, 1):
            ear(kit, Move((0, s * 0.62, self.height + 1.06)), 0.3)
        kit.box("lime", (0.9, 0.9, 0.5), Move((0, 0, self.height + 1.1)), 0.9)
        for s in (-1, 1):
            kit.box("lime", (1.2, 1.3, 0.3), Move((s * (self.width / 2 + 0.55), 0, 0.15)), kit.shade())


class Stack(Block):
    """A double row of shelves out in the hall."""

    kind, size, columns, over, reach, top = "stack", (4.0, 0.95, 2.2), 2, 0.3, (0.3, 0.4), False

    def model(self, kit):
        w, d, h = self.size
        kit.box("dark", (w - 0.1, 0.16, h), Move((0, 0, h / 2)))
        for turn in (0, 180):
            side = K.Kit(kit.name, seed=f"stack{turn}")
            shelving(side, -w / 2 + 0.05, w / 2 - 0.05, 0.14, h - 0.04, 0.78, 0.68)
            for (paint, smooth), (verts, faces, tints) in side.meshes.items():
                for f, t in zip(faces, tints):
                    kit.add(paint, [(verts[i][0], verts[i][1] - 0.24, verts[i][2]) for i in f], [tuple(range(len(f)))], spin(turn), t, smooth)
        for s in (-1, 1):
            kit.box("timber", (0.12, d, h + 0.04), Move((s * (w / 2 - 0.04), 0, h / 2)), kit.shade())
            ear(kit, Move((s * (w / 2 + 0.03), 0, 1.4)) @ spin(90 * s), 0.24)
        kit.box("timber", (w + 0.1, d + 0.06, 0.1), Move((0, 0, h)), kit.shade())
        for k in range(9):
            x = -w / 2 + 0.4 + 0.4 * k
            if k % 3:
                kit.box("plank", (0.34, 0.5, 0.18), Move((x, kit.rng.uniform(-0.1, 0.1), h + 0.13)), kit.shade(0.7, 1.1))
            else:
                shell(kit, Move((x, -0.1, h + 0.05)), 0.12, "sail")


class Rack(Block):
    """Lamp oil, in rows, too low to hide behind and too long to see past."""

    kind, size, columns, over, reach = "rack", (4.0, 1.0, 1.15), 2, 0.32, (0.3, 0.4)

    def things(self):
        w, d, h = self.size
        t = self.thing()
        t.box(w, d, h + self.over, self.columns, reach=self.reach)
        t.face("top", (-w / 2, d / 2, h + 0.1), (w, 0, 0), (0, -d, 0), self.columns, (0.4, 0.4))
        return [t]

    def solids(self):
        return [(self.x, self.y, self.turn, *self.size[:2], self.size[2] + 0.2)]

    def model(self, kit):
        w, d, h = self.size
        for z in (0.12, h - 0.42):
            kit.box("plank", (w, d, 0.08), Move((0, 0, z)), kit.shade(0.8, 1.0))
        for x in (-w / 2 + 0.07, 0, w / 2 - 0.07):
            for y in (-d / 2 + 0.06, d / 2 - 0.06):
                kit.box("timber", (0.12, 0.1, h), Move((x, y, h / 2)), kit.shade())
        for z, tall in ((0.16, 0.5), (h - 0.38, 0.62)):
            for i in range(9):
                for y in (-0.24, 0.24):
                    kit.lathe(kit.rng.choice(("terracotta", "terracotta", "verdigris", "coral")), [(0.12, 0), (0.18, tall * 0.35), (0.15, tall * 0.65), (0.07, tall * 0.84), (0.1, tall * 0.92)], Move((-w / 2 + 0.24 + i * (w - 0.48) / 8, y, z)), 12, tint=kit.rng.uniform(0.8, 1.15))
                    kit.lathe("sail", [(0.09, tall * 0.88), (0.06, tall), (0.01, tall + 0.01)], Move((-w / 2 + 0.24 + i * (w - 0.48) / 8, y, z)), 10)


class Rail(T.Piece):
    """One side of the fence round a hole."""

    kind, size = "rail", (2.7, 0.2, 0.95)

    def things(self):
        w, d, h = self.size
        t = self.thing()
        t.face("side", (-w / 2, 0, h), (w, 0, 0), (0, 0, -h), 1, (0.4, 0.4), True)
        return [t]

    def solids(self):
        return [(self.x, self.y, self.turn, *self.size)]

    def model(self, kit):
        w, d, h = self.size
        kit.box("lime", (w, 0.3, 0.14), Move((0, 0, 0.07)), kit.shade())
        for s in (-1, 1):
            kit.lathe("lime", [(0.13, 0), (0.1, 0.2), (0.1, 0.76), (0.15, 0.84), (0.08, h)], Move((s * (w / 2 - 0.1), 0, 0)), 12)
        for k in range(7):
            x = -w / 2 + 0.42 + k * (w - 0.84) / 6
            kit.rod("gold", (x, 0, 0.12), (x, 0, 0.72), 0.028, 0.028)
            kit.ball("gold", 0.06, Move((x, 0, 0.44)), rings=5, sides=8)
        kit.rod("gold", (-w / 2, 0, 0.74), (w / 2, 0, 0.74), 0.055, 0.055)


class Wheel(T.Piece):
    """What lifts the sea out of the ninth floor."""

    kind, across = "wheel", 5.0

    def things(self):
        r = self.across / 2
        t = self.thing()
        t.face("side", (-r - 0.2, 0, 2 * r + 0.1), (2 * r + 0.4, 0, 0), (0, 0, -2 * r - 0.1), 2, (0.7, 0.7), True)
        return [t]

    def solids(self):
        return [(self.x, self.y, self.turn, self.across, 0.7, self.across)]

    def model(self, kit):
        r = self.across / 2 - 0.1
        hub = Move((0, 0, r - 0.35))
        for s in (-1, 1):
            for k in range(20):
                a = 18 * k
                kit.box("plank", (2 * math.pi * r / 20 + 0.04, 0.08, 0.2), hub @ spin(a, "Y") @ Move((0, s * 0.34, r - 0.24)), kit.shade(0.8, 1.15))
                kit.box("timber", (2 * math.pi * r * 0.55 / 20 + 0.04, 0.07, 0.13), hub @ spin(a, "Y") @ Move((0, s * 0.34, r * 0.52)), kit.shade(0.8, 1.1))
            for k in range(8):
                kit.rod("timber", (0, s * 0.34, r - 0.35), (r * 0.94 * math.sin(math.pi * k / 4), s * 0.34, r - 0.35 + r * 0.94 * math.cos(math.pi * k / 4)), 0.075, 0.055)
        for k in range(12):
            at = hub @ spin(30 * k, "Y") @ Move((0, 0, r - 0.12))
            kit.box("terracotta", (0.42, 0.6, 0.3), at, kit.shade(0.8, 1.1))
            kit.box("deepwater", (0.3, 0.5, 0.1), at @ Move((0, 0, 0.12)), 2.0)
        kit.lathe("iron", [(0.26, -0.5), (0.26, 0.5)], hub @ spin(90, "X"), 18, smooth=False)
        kit.lathe("gold", [(0.14, -0.56), (0.14, 0.56)], hub @ spin(90, "X"), 14, smooth=False)


def lectern(kit):
    kit.lathe("lime", [(0.42, 0), (0.42, 0.1), (0.16, 0.24), (0.13, 0.8), (0.3, 0.95)], sides=16)
    kit.box("plank", (0.96, 0.62, 0.08), Move((0, 0, 1.08)) @ spin(28, "X"), kit.shade())
    for s in (-1, 1):
        for k in range(3):
            kit.box("sail", (0.4, 0.5, 0.04), Move((s * 0.21, 0.0, 1.15 + 0.03 * k)) @ spin(28, "X") @ spin(-6 * s, "Y"), 0.9 + 0.05 * k)
    for s in (-1, 1):
        for k in range(6):
            kit.box("dark", (0.27, 0.012, 0.012), Move((s * 0.21, -0.2 + 0.055 * k, 1.13 + 0.03 * k)) @ spin(28, "X"), 1.4)
    kit.lathe("gold", [(0.09, 1.3), (0.03, 1.36), (0.03, 1.5), (0.1, 1.56)], Move((0.42, 0.16, 0)), 10)
    kit.ball("lamp", 0.08, Move((0.42, 0.14, 1.68)), (0.8, 0.8, 1.6))


def keeper(kit):
    """The First Keeper, with a finger to their lips."""
    kit.lathe("lime", [(0.7, 0), (0.7, 0.34), (0.6, 0.4)], sides=8, smooth=False)
    kit.lathe("coral", [(0.52, 0.4), (0.46, 0.9), (0.4, 1.5), (0.36, 1.95), (0.42, 2.2), (0.3, 2.42), (0.13, 2.5)], sides=22, wave=lambda a, i: 1 + 0.06 * math.sin(9 * a), tint=0.92)
    kit.ball("coral", 0.25, Move((0, 0, 2.7)), (0.9, 0.95, 1.12), tint=1.02)
    kit.lathe("lime", [(0.34, 2.36), (0.33, 2.7), (0.24, 2.96), (0.04, 3.06)], Move((0, 0.09, 0)), 18, tint=0.95)
    kit.rod("coral", (0.38, -0.1, 2.1), (0.42, -0.42, 1.76), 0.11, 0.1)
    kit.rod("coral", (0.42, -0.42, 1.76), (0.06, -0.36, 2.44), 0.09, 0.07)
    kit.rod("coral", (0.05, -0.36, 2.44), (0.0, -0.33, 2.68), 0.035, 0.03, tint=1.06)
    kit.rod("coral", (-0.38, -0.1, 2.1), (-0.5, -0.3, 1.55), 0.11, 0.09)
    kit.rod("coral", (-0.5, -0.3, 1.55), (-0.2, -0.52, 1.5), 0.09, 0.08)
    shell(kit, Move((-0.14, -0.6, 1.46)), 0.14, "gold")
    for s in (-1, 1):
        kit.box("dark", (0.07, 0.02, 0.02), Move((s * 0.09, -0.24, 2.74)))
    for k in range(5):
        kit.add("sail", [(-0.62 + 0.05 * k, -0.42, 1.68), (-0.57 + 0.05 * k, -0.42, 1.68), (-0.57 + 0.05 * k, -0.45, 1.05), (-0.62 + 0.05 * k, -0.45, 1.05)], [(3, 2, 1, 0)], None, 1.0 if k % 2 else 0.8)


def crates(kit):
    for x, y, z, turn, size in ((-0.5, 0.1, 0, 8, 0.8), (0.42, 0.0, 0, -12, 0.76), (-0.08, 0.05, 0.78, 20, 0.66)):
        at = Move((x, y, z + size / 2)) @ spin(turn)
        kit.box("plank", (size, size, size), at, kit.shade(0.75, 1.0))
        for s in (-1, 1):
            for q in (0, 90):
                kit.box("timber", (size + 0.04, 0.05, 0.1), at @ spin(q) @ Move((0, -size / 2, s * (size / 2 - 0.05))), kit.shade())
        kit.ball("red", 0.09, at @ Move((0, -size / 2 - 0.03, 0)), (1, 0.4, 1))
    shell(kit, Move((0.4, -0.1, 0.76)), 0.13, "pink")


def oillamp(kit):
    kit.lathe("gold", [(0.26, 0), (0.24, 0.06), (0.06, 0.16), (0.045, 1.3), (0.08, 1.36), (0.05, 1.44), (0.24, 1.6), (0.26, 1.7)], sides=16, tint=0.8)
    kit.ball("lamp", 0.15, Move((0, 0, 1.86)), (0.8, 0.8, 1.6))
    for k in range(3):
        a = math.radians(120 * k + 90)
        kit.rod("gold", (0.05 * math.cos(a), 0.05 * math.sin(a), 0.3), (0.34 * math.cos(a), 0.34 * math.sin(a), 0.0), 0.035, 0.03, tint=0.8)


def pendant(kit):
    for k in range(17):
        kit.lathe("iron", [(0.05, 0), (0.05, 0.03)], Move((0, 0, 0.72 + 0.13 * k)) @ spin(90 * (k % 2)) @ spin(90, "X"), 8, tint=1.6)
    kit.lathe("verdigris", [(0.04, 0.72), (0.34, 0.52), (0.36, 0.46), (0.3, 0.44)], sides=20)
    for k in range(6):
        a = math.radians(60 * k)
        kit.rod("gold", (0.3 * math.cos(a), 0.3 * math.sin(a), 0.46), (0.24 * math.cos(a), 0.24 * math.sin(a), 0.06), 0.02, 0.02)
    kit.lathe("gold", [(0.27, 0.06), (0.2, 0.0), (0.03, -0.06)], sides=18)
    kit.ball("lamp", 0.17, Move((0, 0, 0.25)), (0.9, 0.9, 1.2))


def pithos(kit):
    kit.lathe("terracotta", [(0.22, 0), (0.5, 0.5), (0.56, 0.95), (0.42, 1.35), (0.26, 1.5), (0.34, 1.62)], sides=26)
    for z, r in ((0.62, 0.535), (0.98, 0.565)):
        kit.lathe("verdigris", [(r, z), (r + 0.015, z + 0.05), (r, z + 0.1)], sides=26)
        for k in range(14):
            kit.ball("sail", 0.035, spin(25.7 * k) @ Move((0, -r - 0.01, z + 0.17)), rings=4, sides=6)
    kit.lathe("plank", [(0.32, 1.6), (0.32, 1.68)], sides=18)
    kit.ball("timber", 0.07, Move((0, 0, 1.72)))
    for s in (-1, 1):
        for k in range(6):
            a = math.pi * k / 6
            kit.ball("terracotta", 0.05, Move((s * (0.42 + 0.14 * math.sin(a)), 0, 1.24 + 0.2 * math.cos(a))), rings=4, sides=6)


def pillar(kit):
    """Rock that was left standing to hold up all the rest."""
    wave = lambda a, i: 1 + 0.12 * math.sin(3 * a + 0.8 * i) + 0.06 * math.sin(7 * a - i)
    profile = [(1.5, -0.3), (1.25, 0.4), (0.95, 1.2), (0.8, 2.4), (0.74, 3.6), (0.8, 4.8), (1.0, 6.0), (1.4, 7.2)]
    for (r0, z0), (r1, z1) in zip(profile[:-1], profile[1:]):
        for n in range(3):
            a, b = n / 3, (n + 1) / 3
            kit.lathe("weed" if z0 + (z1 - z0) * a < 0.9 else "deep", [(r0 + (r1 - r0) * a, z0 + (z1 - z0) * a), (r0 + (r1 - r0) * (a + 0.24), z0 + (z1 - z0) * (a + 0.26)), (r0 + (r1 - r0) * b, z0 + (z1 - z0) * b)], sides=22, smooth=False, caps=False, wave=lambda t, i, n=n: wave(t, i + n), tint=kit.rng.uniform(0.85, 1.15))
    for k in range(5):
        a = kit.rng.uniform(3.4, 6.0)
        shell(kit, Move((0.9 * math.cos(a), 0.9 * math.sin(a), 1.3 + 0.5 * k)), 0.1, "sail")
    kit.rod("timber", (-1.0, -0.5, 3.0), (1.0, -0.8, 3.1), 0.07, 0.07)
    kit.lathe("gold", [(0.03, 2.66), (0.2, 2.78), (0.22, 2.9)], Move((0.85, -0.9, 0)), 12)
    kit.ball("lamp", 0.13, Move((0.85, -0.9, 3.06)), (0.8, 0.8, 1.5))


def plinth(kit):
    kit.lathe("lime", [(0.78, 0), (0.78, 0.16), (0.56, 0.26)], sides=8, smooth=False)
    kit.lathe("lime", [(0.48, 0.24), (0.44, 0.98)], sides=8, smooth=False, tint=0.95)
    kit.lathe("coral", [(0.6, 0.96), (0.64, 1.06), (0.64, 1.12)], sides=8, smooth=False)
    for k in range(8):
        ear(kit, spin(45 * k + 22.5) @ Move((0, -0.47, 0.6)), 0.16)
    kit.lathe("red", [(0.46, 1.12), (0.48, 1.2), (0.3, 1.24), (0.02, 1.2)], sides=20)
    kit.lathe("sail", [(0.2, 1.235), (0.25, 1.25), (0.3, 1.235)], sides=20, caps=False, tint=0.8)


def pump(kit):
    kit.lathe("lime", [(0.7, 0), (0.7, 0.2), (0.4, 0.24)], sides=12, smooth=False)
    kit.lathe("verdigris", [(0.3, 0.2), (0.27, 0.4), (0.27, 1.5), (0.34, 1.56), (0.34, 1.7), (0.1, 1.9)], sides=18)
    kit.rod("verdigris", (0, 0, 1.2), (0.62, -0.1, 1.15), 0.1, 0.09)
    kit.rod("verdigris", (0.6, -0.1, 1.18), (0.66, -0.1, 0.9), 0.09, 0.1)
    kit.rod("deepwater", (0.66, -0.1, 0.92), (0.68, -0.1, 0.1), 0.05, 0.07, tint=2.6)
    kit.rod("iron", (0, 0, 1.86), (0, 0, 2.2), 0.04, 0.04, tint=1.4)
    kit.rod("timber", (0.35, 0, 2.02), (-1.1, 0, 2.42), 0.06, 0.05)
    kit.ball("gold", 0.08, Move((-1.1, 0, 2.42)))
    kit.lathe("plank", [(0.26, 0), (0.32, 0.36)], Move((0.76, -0.1, 0)), 14)


def buckets(kit):
    for x, y, z, tip in ((-0.4, 0, 0, 0), (0.2, 0.1, 0, 0), (-0.1, 0.05, 0.4, 0), (0.68, -0.15, 0.2, 80)):
        at = Move((x, y, z)) @ spin(tip, "Y")
        kit.lathe("plank", [(0.2, 0), (0.27, 0.38)], at, 14, tint=kit.rng.uniform(0.8, 1.1))
        for q in (0.08, 0.28):
            kit.lathe("iron", [(0.215 + 0.18 * q, q), (0.22 + 0.18 * q, q + 0.05)], at, 14, tint=1.3)
        kit.lathe("deepwater", [(0.24, 0.33), (0.01, 0.34)], at, 14, caps=False, tint=1.8)


def jelly(kit):
    """The sea sent somebody to look round."""
    kit.lathe("jelly", [(0.5, 0.5), (0.52, 0.62), (0.42, 0.84), (0.22, 0.98), (0.01, 1.02)], sides=22, wave=lambda a, i: 1 + 0.03 * math.sin(8 * a))
    kit.lathe("crystal", [(0.34, 0.56), (0.24, 0.78), (0.02, 0.86)], Move((0, -0.16, 0.02)), 18)
    for k in range(9):
        a = 40 * k
        x, z = 0.36, 0.54
        for n in range(6):
            nx, nz = x + 0.03 * math.sin(n * 1.4 + k), z - 0.09
            kit.rod("jelly", (x, 0, z), (nx, 0, nz), 0.022 - 0.002 * n, 0.02 - 0.002 * n, spin(a), 5)
            x, z = nx, nz


def skiff(kit):
    """Dovic's way about, now that he needs one."""
    ribs = [(-1.3, 0.05, 0.6), (-0.8, 0.42, 0.42), (0.0, 0.52, 0.36), (0.8, 0.42, 0.42), (1.3, 0.05, 0.62)]
    for (x0, w0, z0), (x1, w1, z1) in zip(ribs[:-1], ribs[1:]):
        for s in (-1, 1):
            for n in range(3):
                a, b = n / 3, (n + 1) / 3
                low, high = lambda w, q: s * w * (0.55 + 0.45 * q), lambda z, q: -0.1 + (z + 0.1) * q
                kit.add("coral" if n == 2 else "plank", [(x0, low(w0, a), high(z0, a)), (x1, low(w1, a), high(z1, a)), (x1, low(w1, b), high(z1, b)), (x0, low(w0, b), high(z0, b))], [(0, 1, 2, 3), (3, 2, 1, 0)], None, kit.shade(0.85, 1.05))
    kit.box("plank", (0.2, 0.8, 0.05), Move((0.2, 0, 0.28)))
    kit.rod("timber", (-1.0, 0, 0.2), (-1.0, 0, 1.7), 0.04, 0.035)
    kit.lathe("gold", [(0.02, 1.68), (0.16, 1.62), (0.14, 1.3), (0.04, 1.24)], Move((-1.0, -0.02, 0)), 12, tint=0.8)
    kit.ball("lamp", 0.11, Move((-1.0, -0.12, 1.45)), (0.9, 0.9, 1.2))


def ground(kit):
    """Old flags on the first floor with gold laid round the shaft, brick on the third, and wet stone on the ninth."""
    K.cut_out(kit, "deepfloor", lambda x, y: hall(x, y, FIRST) + 0.8 if math.hypot(x - FIRST[0], y - FIRST[1]) > SHAFT + 2 else math.hypot(x - FIRST[0], y - FIRST[1]) - SHAFT, (-60, -58, -40, -22), 0.0)
    K.cut_out(kit, "brickbed", lambda x, y: hall(x, y, THIRD) + 0.8, (40, -54, 60, -26), 0.0)
    K.cut_out(kit, "weed", stone, (-18, 22, 18, 58), 0.0, 0.25)
    K.cut_out(kit, "deepfloor", lambda x, y: stone(x, y) - 0.3, (-18, 22, 18, 58), 0.012, 0.25)
    first = lambda x, y: hall(x, y, FIRST) > 0.1 and math.hypot(x - FIRST[0], y - FIRST[1]) > SHAFT + 2.1
    K.flagstones(kit, first, (-60, -58, -40, -22), paint="floorstone", under="deepfloor", tones=(0.7, 1.08))
    K.ring_of_flags(kit, *FIRST[:2], [(SHAFT + 0.05, SHAFT + 0.8, 24), (SHAFT + 0.8, SHAFT + 1.0, 48), (SHAFT + 1.0, SHAFT + 2.1, 26)], ("lime", "gold", "coral"))
    # A line of gold down the middle from the door to the stairs, and a runner of blue tiles.
    for k in range(82):
        y = -24.0 - 0.4 * k
        if abs(y - FIRST[1]) > SHAFT + 2.3:
            kit.box("gold", (0.12, 0.34, 0.02), Move((FIRST[0], y, 0.062)), kit.shade(0.7, 1.1))
            for s in (-1, 1):
                kit.box("blue" if (k + (s > 0)) % 2 else "verdigris", (0.32, 0.36, 0.02), Move((FIRST[0] + s * 0.95, y, 0.06)), kit.shade(0.6, 1.0))
    for j in range(106):
        for i in range(36):
            x, y = 41.0 + (i + 0.5 * (j % 2)) * 0.52, -53.2 + j * 0.25
            if hall(x, y, THIRD) > 0.05:
                kit.box("brick", (0.49, 0.22, 0.05), Move((x, y, 0.03)), kit.shade(0.7, 1.12))
    for _ in range(26):
        x, y, r = kit.rng.uniform(42, 58), kit.rng.uniform(-52, -28), kit.rng.uniform(0.2, 0.7)
        if hall(x, y, THIRD) > 1:
            kit.lathe("oilstain", [(r, 0.056), (0.01, 0.0565)], Move((x, y, 0)), 18, caps=False, wave=lambda a, i, r=r: 1 + 0.16 * math.sin(3 * a + 9 * r))
    ninth = lambda x, y: stone(x, y) > 0.35 and math.hypot(x, y - 40) > SPRING + 1.9
    K.flagstones(kit, ninth, (-18, 22, 18, 58), paint="wetstone", under="deepfloor", tones=(0.62, 1.05))
    K.ring_of_flags(kit, 0, 40, [(SPRING + 0.1, SPRING + 0.9, 24), (SPRING + 0.9, SPRING + 1.8, 28)], ("lime", "wetstone"))
    K.ring_of_flags(kit, 0, 53, [(0.0, 0.9, 8), (0.9, 1.1, 24), (1.1, 1.9, 16)], ("lime", "gold", "coral"))
    for _ in range(900):
        x, y = kit.rng.uniform(-17, 17), kit.rng.uniform(23, 57)
        edge = stone(x, y)
        if 0.05 < edge < 1.3:
            if kit.rng.random() < 0.5:
                kit.ball("weed", kit.rng.uniform(0.06, 0.22), Move((x, y, 0.05)), (1.4, 1, 0.3), 0.1, rings=4, sides=8, tint=kit.rng.uniform(0.8, 1.4))
            elif edge > 0.4:
                kit.ball(kit.rng.choice(("sail", "coral", "pink")), kit.rng.uniform(0.04, 0.08), Move((x, y, 0.07)), (1.2, 1, 0.6), rings=4, sides=7)


def far():
    """The inside of the hole that Dovic dug: ring above ring of galleries, and the lamps of whoever is still at work."""
    rng = random.Random(9)
    away = 46.0
    kit = K.Kit("shaft")
    n = 96
    for ring in range(9):
        z, r = -6 + 6.4 * ring, away + 1.2 * (ring % 2)
        for k in range(n):
            a = 360 * k / n
            at = spin(a) @ Move((0, r, z))
            wide = 2 * math.pi * r / n
            kit.box("deep", (wide + 0.1, 1.2, 1.5), at @ Move((0, -0.7, 0.75)), kit.shade(0.7, 1.1))
            kit.box("lime", (wide + 0.1, 2.2, 0.36), at @ Move((0, -1.0, 1.6)), kit.shade(0.75, 1.0))
            if k % 2 == 0:
                kit.box("deep", (1.1, 1.0, 5.0), at @ Move((0, -0.6, 3.9)), kit.shade(0.75, 1.1))
                kit.box("lime", (1.5, 1.4, 0.3), at @ Move((0, -0.7, 5.6)), kit.shade(0.8, 1.0))
            else:
                kit.box("black", (wide * 1.7, 0.2, 5.0), at @ Move((0, 0.9, 3.9)), 1.4)
                kit.box("rockface", (wide * 1.6, 0.5, 1.0), at @ Move((0, -0.4, 5.9)), kit.shade(0.5, 0.8))
                if rng.random() < 0.3:
                    kit.ball("lamp", 0.38, at @ Move((rng.uniform(-0.6, 0.6), -1.2, 3.1)), (0.8, 0.8, 1.3))
                elif rng.random() < 0.2:
                    kit.ball("crystal", 0.34, at @ Move((0, -1.2, 2.9)), (0.7, 0.7, 1.7), rings=5, sides=6)
    # A stair that goes all the way round, and ropes down the middle.
    for k in range(330):
        a, z = 2.2 * k, -4 + 0.16 * k
        kit.box("lime", (1.7, 3.0, 0.3), spin(a) @ Move((0, away - 3.0, z)), kit.shade(0.7, 1.05))
        if k % 3 == 0:
            kit.rod("gold", (0, 0, 0), (0, 0, 1.3), 0.07, 0.07, spin(a) @ Move((0, away - 4.4, z)))
        if k % 30 == 0:
            kit.ball("lamp", 0.34, spin(a) @ Move((0, away - 4.4, z + 1.6)))
    for deg, r, low in ((20, 30, 12), (75, 26, 20), (140, 32, 9), (205, 28, 16), (262, 31, 24), (318, 25, 11)):
        x, y = r * math.sin(math.radians(deg)), r * math.cos(math.radians(deg))
        kit.rod("timber", (x, y, low), (x, y, 70), 0.09, 0.09)
        kit.box("plank", (2.6, 2.6, 0.3), Move((x, y, low)) @ spin(deg), kit.shade())
        kit.box("deep", (1.5, 1.3, 1.1), Move((x, y, low + 0.7)) @ spin(deg), kit.shade())
        for s in (-1, 1):
            kit.rod("timber", (x + s * 1.2, y, low), (x, y, low + 4), 0.05, 0.05)
        kit.ball("lamp", 0.4, Move((x + 0.9, y - 0.8, low + 0.9)))
    kit.lathe("daylight", [(away + 3, 74), (0.1, 75)], sides=40, caps=False)
    kit.finish()


HOURS = [
    dict(name="day", hero=(255, 214, 160), key=(0.92, 0.6, 0.32), morning=(0.16, 0.24, 0.34), evening=(0.08, 0.6, 0.55), sky=(0.13, 0.15, 0.30), lamps=1.15, air=(0x0A1026, 0x14264A, 0x2C6478)),
    dict(name="gold", hero=(255, 214, 160), key=(0.92, 0.6, 0.32), morning=(0.16, 0.24, 0.34), evening=(0.08, 0.6, 0.55), sky=(0.13, 0.15, 0.30), lamps=1.15, air=(0x0A1026, 0x14264A, 0x2C6478)),
    dict(name="dusk", hero=(255, 214, 160), key=(0.92, 0.6, 0.32), morning=(0.16, 0.24, 0.34), evening=(0.08, 0.6, 0.55), sky=(0.13, 0.15, 0.30), lamps=1.15, air=(0x0A1026, 0x14264A, 0x2C6478)),
    dict(name="night", hero=(178, 190, 200), key=(0.34, 0.5, 0.5), morning=(0.03, 0.06, 0.12), evening=(0.1, 0.85, 0.78), sky=(0.05, 0.09, 0.21), lamps=0.8, air=(0x04081A, 0x0A1A36, 0x1C5468)),
    dict(name="last", hero=(178, 190, 200), key=(0.34, 0.5, 0.5), morning=(0.03, 0.06, 0.12), evening=(0.1, 0.85, 0.78), sky=(0.05, 0.09, 0.21), lamps=0.8, air=(0x04081A, 0x0A1A36, 0x1C5468)),
]

STANDS = [
    (-53.0, -26.4), (-47.0, -26.4), (-44.4, -29.0), (-57.8, -37.4), (-57.8, -42.6), (-42.2, -42.6), (-53.4, -54.0), (-46.6, -54.0),
    (46.4, -28.8), (53.6, -28.8), (42.0, -35.4), (58.2, -39.8), (42.0, -44.2), (57.6, -47.0), (50.0, -51.8),
    (-4.2, 25.2), (4.2, 25.2), (-10.9, 36.0), (-16.0, 36.0), (10.9, 43.0), (10.9, 37.0), (-2.6, 53.8), (2.6, 53.8), (-5.4, 45.0), (5.4, 45.0),
]
HANGING = [(-50, -29.6), (-50, -35.6), (-50, -44.6), (-50, -51.4), (50, -34.0), (45.4, -37.4), (54.4, -41.8), (47.0, -46.6), (0, 29.8), (-7.0, 40), (7.0, 40), (0, 48.6)]


def sides(floor, kinds, special):
    """The walls round a floor. `special` is by which side and which wall along it, from the west or the south."""
    cx, cy, nx, ny = floor
    hx, hy = nx * WIDE / 2 + CORNER, ny * WIDE / 2 + CORNER
    out, k = [], 0
    for side, n, turn, at in (
        ("north", nx, 0, lambda t: (cx + t, cy + hy)), ("south", nx, 180, lambda t: (cx + t, cy - hy)),
        ("east", ny, 270, lambda t: (cx + hx, cy + t)), ("west", ny, 90, lambda t: (cx - hx, cy + t))):
        for i in range(n):
            kind = special.get((side, i)) or kinds[(k := k + 1) % len(kinds)]
            out.append(kind(*at((i - (n - 1) / 2) * WIDE), turn))
    for sx, sy, turn in ((1, 1, 315), (-1, 1, 45), (1, -1, 225), (-1, -1, 135)):
        out.append(kinds[(k := k + 1) % len(kinds)](cx + sx * (hx - CORNER / 2), cy + sy * (hy - CORNER / 2), turn))
    return out


def fence(x, y, r):
    return [Rail(x + r * math.sin(math.pi * k / 4), y + r * math.cos(math.pi * k / 4), -45 * k) for k in range(8)]


def world():
    pieces = [
        *sides(FIRST, (Shelves, Niche), {("north", 0): WayOut, ("south", 0): Stairs, ("west", 1): Niche, ("east", 1): Shelves}),
        *sides(THIRD, (Masonry,), {("north", 0): Stairs}),
        *sides(NINTH, (Cliff,), {("south", 1): Stairs, ("east", 1): Scratches}),
        Rib(-50, -32.6), Rib(-50, -47.6), Rib(50, -32.6), Rib(0, 31.2), Rib(0, 49.2),
        *[Stack(x, y) for x, ys in ((-56.6, (-30.6, -34.6, -45.4, -49.4)), (-43.4, (-34.6, -45.4, -49.4))) for y in ys],
        *[Rack(x, y) for y, xs in ((-35.3, (48.8, 52.8, 56.8)), (-39.6, (43.2, 47.2, 51.2)), (-44.0, (48.8, 52.8, 56.8))) for x in xs],
        *fence(*FIRST[:2], SHAFT + 0.26), *fence(*NINTH[:2], SPRING + 0.2), Wheel(-13.4, 45.8),
    ]
    sprites = [
        T.Sprite("oillamp", 0.8, 2.2, oillamp, STANDS, 44, 0.2, 40, solid=(0.25, 1.4), glow=(1.86, 1.5)),
        T.Sprite("pendant", 0.8, 3.0, pendant, [(x, y, 1, 3.15) for x, y in HANGING], 40, 0.1, 40, glow=(0.25, 1.9)),
        T.Sprite("lectern", 1.2, 1.9, lectern, [(-45.4, -31.0)], 48, 0.3, 40, solid=(0.45, 1.1), glow=(1.7, 0.9)),
        T.Sprite("keeper", 1.5, 3.1, keeper, [(-57.9, -40.0)], 44, 0.6, 50, solid=(0.75, 3.0)),
        T.Sprite("crates", 2.0, 1.5, crates, [(-42.3, -37.2), (-57.6, -27.8), (-45.2, -54.4), (57.0, -30.6), (3.9, 27.8)], 40, 0.5, 40, solid=(0.8, 1.3)),
        T.Sprite("pithos", 1.3, 1.8, pithos, [(47.2, -28.4, 0.9), (43.2, -30.2), (56.6, -32.4), (58.3, -36.8), (58.3, -42.2), (41.8, -40.9, 0.9), (41.7, -46.4), (44.0, -50.0), (47.4, -51.6), (52.8, -51.4), (57.9, -48.9), (54.2, -47.0, 0.9)], 40, 0.4, 45, solid=(0.55, 1.6)),
        T.Sprite("pillar", 3.6, 7.6, pillar, [(-9.4, 30.6), (9.6, 30.2, 0.95), (-8.8, 51.2, 0.95), (9.2, 50.4)], 26, 1.0, solid=(1.0, 7.0), glow=(3.06, 1.5)),
        T.Sprite("plinth", 1.7, 1.4, plinth, [(0, 54.0)], 48, 0.6, 45, solid=(0.6, 1.2)),
        T.Sprite("pump", 2.4, 2.6, pump, [(-15.2, 41.2)], 42, 0.5, 45, solid=(0.6, 1.8)),
        T.Sprite("buckets", 1.6, 1.0, buckets, [(-11.6, 43.6), (-14.4, 35.9), (-3.8, 28.4)], 44, 0.4, 30, solid=(0.5, 0.7)),
        T.Sprite("jelly", 1.2, 1.2, jelly, [(-4.6, 32.0, 0.8, -0.25), (6.2, 50.6, 1, -0.2), (-12.6, 49.4, 0.9, -0.3), (12.4, 48.0, 0.7, -0.3), (12.8, 32.6, 1, -0.2), (-13.0, 31.4, 0.75, -0.3), (0.4, 40.6, 1.1, -0.1)], 40, 0.2, 45, glow=(0.7, 1.3)),
        T.Sprite("skiff", 2.8, 1.8, skiff, [(6.6, 33.0, 1, -0.1)], 40, 0.4, 50, glow=(1.45, 1.1)),
    ]
    warm, cold = 0xFFB866, 0x5FF0E0
    lamps = [(x, y, 1.95, 85, warm, 0.12) for x, y in STANDS] + [(x, y, 3.2, 170, warm, 0.16) for x, y in HANGING]
    lamps += [(-45.2, -31.4, 1.8, 14, warm, 0.1), (0, 40, -0.6, 160, cold, 0.8), (-50, -40, -1.2, 70, cold, 0.8), (6.0, 32.4, 1.4, 20, warm, 0.1), (56.0, -48.6, 1.2, 18, warm, 0.15)]
    lamps += [(x, y, -0.7, 60, cold, 0.9) for x, y in ((-7, 30), (7, 48), (-7, 50), (13, 31), (13, 49), (-13, 32))]
    return T.World(
        "vault", pieces, sprites, HOURS, ground, far, lamps,
        paints=dict(
            lime=(0xD9D0BE, 0.12, 2.2, 1), coral=(0xE39A80, 0.14, 5, 1), deep=(0x5E7086, 0.18, 4, 1), rockface=(0x8D93A0, 0.16, 3, 1), chalkmark=(0xFFF1D6, 0.04, 5, 1), warmstone=(0xA98468, 0.16, 4, 1),
            verdigris=(0x3E9C8E, 0.18, 5, 1), terracotta=(0xC46A42, 0.14, 5, 1), brick=(0xA8573C, 0.18, 5, 1), brickbed=(0x4A2A22, 0.1, 5, 1), oilstain=(0x7A3E2C, 0.1, 5, 1),
            floorstone=(0x6E7F9C, 0.14, 2.6, 1), deepfloor=(0x2C3548, 0.12, 4, 1), wetstone=(0x51788A, 0.2, 2.6, 1), weed=(0x2F6E50, 0.24, 5, 1), deepwater=(0x1E6E96, 0.14, 3, 1), jelly=(0xD9A6E8, 0.05, 5, 1), daylight=(0xBFE0F0, 0.0, 2, 1),
        ),
        grounds=[(-50, -28, 4), (-50, -33, 3), (-55, -40, 4), (-45, -40, 4), (-50, -51, 5), (-56, -32.6, 2), (-55, -47.4, 3), (-45, -47.4, 3), (-45, -30, 3),
                 (50, -30.6, 5), (44, -33, 3), (44, -37.4, 3), (56, -37.6, 3), (50, -37.4, 3), (56, -41.8, 3), (50, -41.8, 3), (44, -44, 4), (50, -48, 5), (55, -48, 3),
                 (0, 26, 5), (0, 32, 2), (0, 40, 8), (-13, 40, 5), (13, 40, 4), (0, 49, 2), (0, 53, 3.5)],
        fine=[(-50, -28, 1), (-50, -40, 2.2), (-50, -52, 1), (-46, -31, 0.5), (50, -30.6, 1), (44, -37, 0.5), (55, -47.4, 1), (0, 26, 1), (0, 40, 5), (0, 53, 0.5), (-13, 40, 1.5), (14.5, 40, 0.5)],
        suns=dict(morning=(0.16, -0.22, 0.96), evening=(-0.42, 0.3, -0.6)),
        outside=lambda x, y: stone(x, y) < 0.3, half=HALF, away=200.0,
    )
