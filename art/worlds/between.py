"""The Place Between: broken pieces of the three lives, and of Teague's front room, adrift over stars."""
import math
import random

import plan as T
from pieces import Block
from worlds import fell, house, school

try:
    import kit as K
    from kit import Move, spin
except ImportError:
    pass

# Middle, radius, and what each piece of ground is made of.
HUB, WEST, EAST, NORTH, SOUTH = (0.0, 0.0, 4.9), (-13.2, 0.3, 5.3), (13.7, 0.2, 5.9), (0.0, 14.1, 5.3), (0.0, -15.0, 4.5)
LANDS = dict(hub=HUB, west=WEST, east=EAST, north=NORTH, south=SOUTH)
TREE = (0.0, 1.6)
PATH = 1.05


def rim(land, a):
    """How far a piece reaches at an angle from east. Its edge is broken."""
    x, y, r = LANDS[land]
    s = len(land) + x
    return r + 0.22 * math.sin(5 * a + s) + 0.16 * math.sin(11 * a + 2 * s) + 0.1 * math.sin(23 * a + 3 * s)


def on_land(land, x, y, spare=0.0):
    cx, cy, _ = LANDS[land]
    return math.hypot(x - cx, y - cy) < rim(land, math.atan2(y - cy, x - cx)) - spare


def on_path(x, y, half=PATH):
    return (abs(y) < half and WEST[0] < x < EAST[0]) or (abs(x) < half and SOUTH[1] < y < NORTH[1])


def on_ground(x, y, spare=0.0):
    return any(on_land(land, x, y, spare) for land in LANDS) or on_path(x, y)


class Underside(T.Piece):
    """The rock that a piece of ground was torn out with, seen from the other pieces. It leaves out the sides where a
    path meets it, or it would be drawn over the path."""

    SIDES, DEEP = 12, 2.6

    def __init__(self, land, paint, skip):
        super().__init__(*LANDS[land][:2])
        self.land, self.kind, self.paint, self.skip = land, f"under-{land}", paint, skip

    def things(self):
        out = []
        r = self.radius()
        wide = 2 * r * math.tan(math.pi / self.SIDES)
        for k in range(self.SIDES):
            a = 360 * k / self.SIDES
            if a in self.skip:
                continue
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            t = self.thing(str(k), r * c, r * s)
            t.face("side", (r * c - r * c + s * -wide / 2, r * s - r * s + c * wide / 2, 0.02), (s * wide, -c * wide, 0), (0, 0, -self.DEEP), 1, (0.8, 3.0))
            u = t.faces[-1]["u"]
            t.faces[-1]["o"] = (self.x + r * c - u[0] / 2, self.y + r * s - u[1] / 2, 0.02)
            # A face is seen from where its right, crossed with up, points: outwards.
            if u[1] * c - u[0] * s < 0:
                t.faces[-1]["u"] = tuple(-v for v in u)
                t.faces[-1]["o"] = (self.x + r * c + u[0] / 2, self.y + r * s + u[1] / 2, 0.02)
            out.append(t)
        return out

    def radius(self):
        return LANDS[self.land][2]

    def model(self, kit):
        r = self.radius()
        ring = lambda q, z, n=48: [(q * rim(self.land, 2 * math.pi * k / n) * math.cos(2 * math.pi * k / n), q * rim(self.land, 2 * math.pi * k / n) * math.sin(2 * math.pi * k / n), z) for k in range(n)]
        band = [(k + 48, (k + 1) % 48 + 48, (k + 1) % 48, k) for k in range(48)]
        for q0, z0, q1, z1, name, tone in ((1.0, 0.0, 0.98, -0.28, self.paint, 0.9), (0.98, -0.28, 0.9, -0.7, "deep", 1.0), (0.9, -0.7, 0.62, -1.5, "deep", 0.8), (0.62, -1.5, 0.2, -2.5, "deep", 0.6)):
            kit.add(name, ring(q0, z0) + ring(q1, z1), band, None, tone)
        for k in range(54):
            a, z = 6.283 * k / 54 + kit.rng.uniform(-0.05, 0.05), -kit.rng.uniform(0.3, 1.7)
            q = r * (0.97 - 0.32 * (-z / 1.7) ** 1.6)
            kit.ball("deep", kit.rng.uniform(0.25, 0.55), Move((q * math.cos(a), q * math.sin(a), z)), (1, 1, kit.rng.uniform(0.8, 1.7)), 0.16, k, 7, 9, kit.shade(0.65, 1.15))
        for k in range(16):
            a = kit.rng.uniform(0, 6.283)
            kit.rod("bark", (r * 0.95 * math.cos(a), r * 0.95 * math.sin(a), -0.2), (r * 0.98 * math.cos(a + 0.05), r * 0.98 * math.sin(a + 0.05), -kit.rng.uniform(0.8, 1.9)), 0.05, 0.015)


class Door(Block):
    """Nan's front door, with no house to it. There is a light on behind."""

    kind, size, over, top, reach = "door", (1.9, 0.5, 2.55), 0.5, False, (0.7, 0.4)

    def model(self, kit):
        w, d, h = self.size
        for s in (-1, 1):
            kit.masonry(0.42, h, Move((s * 0.74 - 0.21, -d / 2 + 0.04, 0)), block=0.42, course=0.34, paint="fieldstone")
            kit.masonry(0.42, h, spin(180) @ Move((s * 0.74 - 0.21, -d / 2 + 0.04, 0)), block=0.42, course=0.34, paint="fieldstone")
        kit.box("timber", (w + 0.1, d, 0.28), Move((0, 0, h - 0.1)))
        for k in range(7):
            kit.ball("snow", 0.24, Move((-0.8 + k * 0.27, 0, h + 0.08)), (1, 0.95, 0.6), 0.08, k)
        kit.box("lamp", (1.06, 0.06, 2.2), Move((0, 0.1, 1.12)))
        for k in range(4):
            kit.box("madder", (0.25, 0.09, 2.14), Move((-0.39 + k * 0.26, -0.06, 1.1)), kit.shade(0.8, 1.1))
        for z in (0.5, 1.7):
            kit.box("iron", (0.96, 0.03, 0.09), Move((0, -0.12, z)))
        kit.ball("gold", 0.06, Move((0.36, -0.15, 1.05)))
        for turn in (0, 180):
            kit.box("slab", (1.5, 0.75, 0.2), spin(turn) @ Move((0, -0.62, 0.1)), 0.95)


class Sofa(Block):
    """The one that Teague's clients lie down on."""

    kind, size, over, reach = "sofa", (2.9, 1.1, 0.62), 0.75, (0.3, 0.4)

    def model(self, kit):
        w, d, _ = self.size
        kit.box("verdigris", (w - 0.2, d - 0.1, 0.34), Move((0, 0, 0.26)), 0.85)
        for s in (-1, 0, 1):
            kit.ball("verdigris", 0.5, Move((s * 0.82, -0.08, 0.46)), (0.86, 0.95, 0.36), 0.02, 3 + s, 10, 16, 1.05)
            kit.ball("verdigris", 0.5, Move((s * 0.82, 0.4, 0.86)), (0.86, 0.32, 0.92), 0.02, 7 + s, 10, 16, 0.98)
        for s in (-1, 1):
            kit.lathe("verdigris", [(0.19, -0.5), (0.22, -0.4), (0.22, 0.42), (0.19, 0.5)], Move((s * 1.32, 0, 0.66)) @ spin(90, "X"), 14, tint=1.1)
            kit.box("verdigris", (0.3, 0.98, 0.5), Move((s * 1.32, 0, 0.34)), 0.95)
            for y in (-0.42, 0.42):
                kit.rod("timber", (s * 1.25, y, 0), (s * 1.25, y, 0.14), 0.04, 0.06)
        kit.ball("madder", 0.3, Move((-0.95, -0.1, 0.84)) @ spin(25), (1, 0.5, 0.9), 0.04, 2)
        for k in range(8):
            kit.box("coral" if k % 2 else "sail", (0.17, 1.06, 0.03), Move((0.3 + k * 0.17, -0.02, 0.67)), 1.0)


class Tapes(Block):
    """Forty years of clients."""

    kind, size, over, reach = "tapes", (2.3, 0.55, 2.3), 0.3, (0.2, 0.3)

    def model(self, kit):
        w, d, h = self.size
        kit.box("timber", (w, 0.06, h), Move((0, d / 2 - 0.05, h / 2)), 0.8)
        for s in (-1, 1):
            kit.box("timber", (0.08, d, h), Move((s * (w / 2 - 0.04), 0, h / 2)))
        for j in range(5):
            z = 0.1 + j * (h - 0.16) / 4
            kit.box("timber", (w, d, 0.07), Move((0, 0, z)), kit.shade())
            x = -w / 2 + 0.12
            while j < 4 and x < w / 2 - 0.2:
                t = kit.rng.uniform(0.08, 0.13)
                if kit.rng.random() < 0.9:
                    kit.box(kit.rng.choice(("sail", "blue", "madder", "gold", "verdigris", "rose")), (t - 0.015, 0.34, kit.rng.uniform(0.34, 0.42)), Move((x + t / 2, -0.05, z + 0.24)), kit.shade(0.75, 1.1))
                x += t
        kit.lathe("sail", [(0.2, 0), (0.2, 0.06)], Move((0.5, -0.02, h + 0.05)), 18)
        kit.lathe("dark", [(0.06, 0.06), (0.06, 0.1)], Move((0.5, -0.02, h + 0.05)), 10)


def lamp_tree(kit):
    """More lamps than anybody can count, although Wat would have a go."""
    for k in range(7):
        a = math.radians(51 * k + 9)
        kit.rod("bark", (0.95 * math.cos(a), 0.95 * math.sin(a), 0), (0.2 * math.cos(a), 0.2 * math.sin(a), 0.9), 0.08, 0.24, tint=0.8 + 0.06 * (k % 3))
    kit.lathe("bark", [(0.42, 0.4), (0.3, 1.0), (0.26, 1.7), (0.3, 2.2)], sides=11, tint=0.95)
    rng = random.Random(11)
    tips = []
    for k in range(11):
        a, out, up = math.radians(33 * k + 8), rng.uniform(1.2, 2.2), rng.uniform(2.9, 4.6)
        mid = (0.5 * out * math.cos(a), 0.5 * out * math.sin(a), (2.0 + up) / 2 + 0.25)
        tip = (out * math.cos(a), out * math.sin(a), up)
        kit.rod("bark", (0, 0, 1.7 + 0.05 * k), mid, 0.16, 0.09)
        kit.rod("bark", mid, tip, 0.09, 0.03)
        tips += [mid, tip]
    for k, (x, y, z) in enumerate(tips):
        kit.crown(Move((x * 1.02, y * 1.02, z + 0.12)), 0.62 if k % 2 else 0.5, k, 0.7, "dusk" if k % 3 else "violet", 26)
    for k in range(34):
        x, y, z = tips[k % len(tips)]
        x, y = x * rng.uniform(0.7, 1.25), y * rng.uniform(0.7, 1.25) - 0.4
        drop = rng.uniform(0.3, 0.95)
        kit.rod("iron", (x, y, z), (x, y, z - drop), 0.012, 0.012, sides=4)
        kit.ball("lamp", rng.uniform(0.09, 0.15), Move((x, y, z - drop - 0.1)), (0.9, 0.9, 1.25), rings=6, sides=8)
        kit.lathe("gold", [(0.07, 0), (0.02, 0.07)], Move((x, y, z - drop)), 8)


def umbrella(kit):
    at = Move((0, 0, 0.7)) @ spin(24, "Y") @ spin(10, "X")
    n = 8
    for k in range(n):
        a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        for i in range(5):
            p, q = i / 5, (i + 1) / 5
            point = lambda t, u: (0.98 * math.sin(u * 1.35) * math.cos(t), 0.98 * math.sin(u * 1.35) * math.sin(t), 0.35 + 0.62 * math.cos(u * 1.35))
            kit.add("red" if k % 2 else "sail", [point(a, p), point(a, q), point(b, q), point(b, p)], [(0, 1, 2, 3), (3, 2, 1, 0)], at, 1.0 - 0.1 * (k % 2))
    kit.rod("timber", (0, 0, -0.6), (0, 0, 1.06), 0.03, 0.025, at)
    for k in range(7):
        a = math.pi * k / 6
        kit.ball("timber", 0.045, at @ Move((0.13 - 0.13 * math.cos(a), 0, -0.6 - 0.13 * math.sin(a))), rings=5, sides=7)


def suitcase(kit):
    at = Move((0, 0, 0.6)) @ spin(-14, "Y") @ spin(18)
    kit.box("faggot", (1.15, 0.36, 0.76), at)
    for s in (-1, 1):
        kit.box("timber", (0.1, 0.4, 0.8), at @ Move((s * 0.36, 0, 0)))
        for z in (-1, 1):
            kit.box("dark", (0.16, 0.4, 0.16), at @ Move((s * 0.52, 0, z * 0.33)))
    for x in (-1, 1):
        kit.rod("dark", (0.17 * x, 0, 0.38), (0.13 * x, 0, 0.52), 0.03, 0.03, at)
    kit.rod("dark", (-0.14, 0, 0.52), (0.14, 0, 0.52), 0.035, 0.035, at)
    kit.box("sail", (0.24, 0.02, 0.15), at @ Move((0.05, -0.2, -0.05)) @ spin(12, "Y"))
    kit.box("blue", (0.2, 0.02, 0.2), at @ Move((-0.16, -0.2, 0.14)) @ spin(-20, "Y"))


def clock(kit):
    """The one on platform four."""
    for turn in (0, 180):
        side = Move((0, 0, 1.0)) @ spin(turn)
        kit.lathe("iron", [(0.72, -0.16), (0.76, 0.0), (0.72, 0.16)], side @ spin(90, "X"), 32)
        kit.lathe("lamp", [(0.62, 0.17), (0.62, 0.19)], side @ spin(90, "X"), 32, smooth=False)
        for k in range(12):
            a = math.pi * k / 6
            kit.box("black", (0.045, 0.02, 0.13 if k % 3 == 0 else 0.07), side @ Move((0.51 * math.sin(a), -0.2, 0.51 * math.cos(a))) @ spin(math.degrees(a), "Y"))
        for a, long, wide in ((-52, 0.32, 0.06), (66, 0.46, 0.04)):
            kit.box("black", (wide, 0.02, long), side @ spin(a, "Y") @ Move((0, -0.215, long / 2)))
        kit.ball("gold", 0.05, side @ Move((0, -0.22, 0)))
    kit.rod("iron", (0, 0, 1.75), (0, 0, 2.1), 0.05, 0.05)
    kit.box("iron", (0.7, 0.1, 0.08), Move((0, 0, 2.1)))


def recorder(kit):
    """Teague's tape recorder on its little table."""
    for x in (-0.42, 0.42):
        for y in (-0.22, 0.22):
            kit.rod("timber", (x, y, 0), (x * 0.92, y, 0.62), 0.035, 0.045)
    kit.box("timber", (1.05, 0.62, 0.06), Move((0, 0, 0.64)))
    kit.box("verdigris", (0.82, 0.3, 0.52), Move((0, 0.05, 0.94)))
    kit.box("sail", (0.76, 0.02, 0.46), Move((0, -0.11, 0.94)), 0.92)
    for s in (-1, 1):
        kit.lathe("dark", [(0.15, 0), (0.15, 0.03)], Move((s * 0.19, -0.12, 1.0)) @ spin(90, "X"), 18)
        for k in range(3):
            kit.box("sail", (0.045, 0.02, 0.09), Move((s * 0.19, -0.16, 1.0)) @ spin(120 * k + 20, "Y") @ Move((0, 0, 0.07)))
    for k in range(4):
        kit.box("red" if k == 0 else "iron", (0.07, 0.04, 0.05), Move((-0.18 + 0.12 * k, -0.13, 0.76)))
    kit.lathe("sail", [(0.07, 0), (0.08, 0.13)], Move((0.42, -0.2, 0.67)), 12)


def dead_lamp(kit):
    kit.box("slab", (0.24, 0.24, 0.07), Move((0, 0, 0.04)))
    kit.lathe("dark", [(0.12, 0.07), (0.09, 0.12)], sides=10)
    kit.lathe("glass", [(0.09, 0.12), (0.14, 0.24), (0.1, 0.42), (0.05, 0.5)], sides=10, tint=0.5)
    kit.lathe("dark", [(0.12, 0.44), (0.03, 0.58)], sides=10)


def broken(kit):
    """What is left of one of the School's columns."""
    kit.lathe("lime", [(0.42, 0), (0.42, 0.16), (0.3, 0.26), (0.27, 0.4), (0.26, 1.7)], sides=20)
    kit.ball("lime", 0.26, Move((0.02, 0, 1.68)), (1, 1, 0.5), 0.3, 3)
    kit.lathe("lime", [(0.26, -0.5), (0.26, 0.5)], Move((0.75, -0.25, 0.27)) @ spin(38) @ spin(90, "X"), 18, tint=0.9)


LAMPS = [(-10.6, 3.6), (-16.4, -0.9), (2.9, -2.6), (-2.9, -2.6), (3.2, 2.9), (-3.2, 2.9)]
BRAZIERS = [(11.0, 0.0 + 1.5), (11.0, -1.4)]


def disc(kit, paint, land, z, inset=0.0, tint=1.0, n=120):
    x, y, _ = LANDS[land]
    kit.add(paint, [(x + (rim(land, 2 * math.pi * k / n) - inset) * math.cos(2 * math.pi * k / n), y + (rim(land, 2 * math.pi * k / n) - inset) * math.sin(2 * math.pi * k / n), z) for k in range(n)], [tuple(range(n))], None, tint)


def stepping(kit, a, b, paints):
    """Stones that hang in a line between two pieces, with stars in the gaps."""
    long = math.dist(a, b)
    ux, uy = (b[0] - a[0]) / long, (b[1] - a[1]) / long
    t = 0.0
    while t < long:
        step = kit.rng.uniform(0.8, 1.15)
        at = (a[0] + ux * (t + step / 2), a[1] + uy * (t + step / 2))
        paint = paints[min(int(len(paints) * t / long), len(paints) - 1)]
        wide = kit.rng.uniform(1.75, 2.1)
        w, d = (step - 0.14, wide) if abs(ux) > 0.5 else (wide, step - 0.14)
        side = kit.rng.uniform(-0.12, 0.12)
        K.flag(kit, paint, at[0] + side * abs(uy), at[1] + side * abs(ux), w, d, (0.85, 1.1))
        t += step


def ground(kit):
    rng = kit.rng
    disc(kit, "night", "hub", 0.0)
    K.ring_of_flags(kit, 0, 0, [(2.55, 3.3, 18), (3.3, 4.1, 24), (4.1, 4.75, 30)], ("dusk", "slate", "dusk"))
    # The three lines of the song run round the tree as three rings of gold, each broken in another place.
    for r, gap in ((2.42, 90), (3.3, 210), (4.12, 330)):
        for k in range(120):
            a = 3 * k
            if abs((a - gap + 180) % 360 - 180) > 16:
                kit.box("gold", (2 * math.pi * r / 120 + 0.01, 0.075, 0.03), spin(a) @ Move((0, r, 0.062)), kit.shade(0.85, 1.1))
    for k in range(46):
        a, q = rng.uniform(0, 6.283), 2.3 * math.sqrt(rng.random())
        kit.ball("lamp" if k % 5 == 0 else "gold", 0.035, Move((q * math.cos(a), q * math.sin(a) + 0.2, 0.01)), rings=4, sides=6)

    disc(kit, "beach", "west", 0.0)
    K.flagstones(kit, lambda x, y: on_land("west", x, y, 0.7) and math.hypot(x + 11.4, y - 0.2) > 2.3, box=(-19, -6, -7, 6), paint="lime", under="beach", tones=(0.8, 1.06))
    K.ring_of_flags(kit, -11.4, 0.2, [(1.6, 2.3, 14)], ("coral",))
    for k in range(34):
        a, q = rng.uniform(0, 6.283), rng.uniform(3.8, 5.0)
        kit.ball(rng.choice(("coral", "lime", "pink")), rng.uniform(0.06, 0.13), Move((WEST[0] + q * math.cos(a), WEST[1] + q * math.sin(a), 0.03)), (1.2, 1, 0.5), rings=4, sides=7)

    disc(kit, "sand", "east", 0.0)
    K.flagstones(kit, lambda x, y: abs(y - 0.1) < 1.5 and 8.2 < x < 14.4, box=(8, -2, 15, 2), paint="limestone", under="joint", tones=(0.84, 1.08))
    x, y = 11.6, 3.2
    for name, r, z in (("grass", 1.75, 0.012), ("shallows", 1.3, 0.03), ("deepwater", 0.95, 0.034)):
        kit.add(name, [(x + r * math.cos(2 * math.pi * k / 40), y + 0.86 * r * math.sin(2 * math.pi * k / 40), z) for k in range(40)], [tuple(range(40))])
    for k in range(22):
        a = 2 * math.pi * k / 22
        kit.box("limestone" if k % 4 else "lapis", (0.4, 0.3, 0.12), Move((x + 1.42 * math.cos(a), y + 1.22 * math.sin(a), 0.05)) @ spin(math.degrees(a) + 90), kit.shade(0.88, 1.1))
    for k in range(7):
        a = k * 2.4
        px, py = x + 0.8 * math.cos(a), y + 0.66 * math.sin(a)
        kit.lathe("leaf" if k % 2 else "leaf2", [(0.2, 0), (0.2, 0.012)], Move((px, py, 0.045)), 12)
        if k % 3 == 0:
            kit.ball("pink", 0.1, Move((px, py, 0.09)), (1, 1, 0.7), 0.1, k, 5, 8)
    for k in range(30):
        a, q = rng.uniform(0, 6.283), rng.uniform(3.4, 5.6)
        px, py = EAST[0] + q * math.cos(a), EAST[1] + q * math.sin(a)
        for n in range(5):
            kit.add("sand", [(px + n * 0.16, py - 0.5, 0.012), (px + n * 0.16 + 0.07, py - 0.5, 0.012), (px + n * 0.16 + 0.12, py + 0.5, 0.012), (px + n * 0.16 + 0.05, py + 0.5, 0.012)], [(0, 1, 2, 3)], None, 0.86)

    disc(kit, "snow", "north", 0.0)
    for k in range(60):
        a, q = rng.uniform(0, 6.283), 4.9 * math.sqrt(rng.random())
        px, py = q * math.cos(a), NORTH[1] + q * math.sin(a)
        kit.ball("snow", rng.uniform(0.3, 0.8), Move((px, py, -0.1)), (1.3, 1, 0.24), 0.1, k, 6, 10, rng.uniform(0.95, 1.08))
    for k in range(14):
        # Footprints up to the step.
        kit.ball("slate", 0.1, Move((0.14 * (-1) ** k, 9.4 + 0.36 * k, 0.045)), (0.8, 1.5, 0.12), rings=4, sides=8, tint=1.5)

    inside = lambda px, py: on_land("south", px, py, 0.12)
    disc(kit, "dark", "south", 0.0, 0.1)
    for i in range(34):
        px = -4.7 + i * 0.28
        py = SOUTH[1] - 5
        while py < SOUTH[1] + 5:
            long = rng.uniform(1.0, 2.2)
            low, high = py, py + long
            while low < high and not inside(px, low):
                low += 0.12
            while high > low and not inside(px, high):
                high -= 0.12
            if high - low > 0.2:
                kit.box("plank", (0.25, high - low - 0.03, 0.05), Move((px, (low + high) / 2, 0.03)), kit.shade(0.72, 1.06))
            py += long
    for r, name, z in ((2.35, "madder", 0.062), (2.15, "gold", 0.066), (2.05, "madder", 0.07), (1.5, "verdigris", 0.074), (1.35, "sail", 0.078), (1.25, "madder", 0.082), (0.6, "gold", 0.086), (0.5, "verdigris", 0.09)):
        kit.add(name, [(r * math.cos(2 * math.pi * k / 48), -14.6 + 0.8 * r * math.sin(2 * math.pi * k / 48), z) for k in range(48)], [tuple(range(48))], None, 0.95)
    for k in range(24):
        a = 2 * math.pi * k / 24
        kit.lathe("gold" if k % 2 else "sail", [(0.1, 0), (0.1, 0.01)], Move((1.78 * math.cos(a), -14.6 + 1.42 * math.sin(a), 0.082)), 8)

    stepping(kit, (-4.7, 0), (-8.1, 0), ("slate", "dusk", "lime", "coral"))
    stepping(kit, (4.7, 0), (8.0, 0), ("slate", "dusk", "limestone", "sandstone"))
    stepping(kit, (0, 4.7), (0, 9.0), ("slate", "dusk", "fieldstone", "fieldstone"))
    stepping(kit, (0, -4.7), (0, -10.7), ("slate", "dusk", "dusk", "rose", "plank"))


def far():
    """Stars, a river of them, and the three lives as they are from very far off, each on a rock of its own."""
    rng = random.Random(9)
    at = lambda deg, r, z=0.0: Move((math.sin(math.radians(deg)) * r, math.cos(math.radians(deg)) * r, z))
    kit = K.Kit("stars")
    for k in range(560):
        deg, up = rng.uniform(0, 360), rng.uniform(0.02, 0.72)
        river = 0.36 + 0.24 * math.sin(math.radians(deg * 2 + 40))
        if k % 2:
            up = river + rng.gauss(0, 0.05)
        kit.ball("lamp" if k % 4 == 0 else "crystal", 700 * rng.choice((0.0016, 0.002, 0.0026, 0.0042)), at(deg, 700, 700 * max(up, 0.01)), rings=5, sides=7)
    kit.finish()
    kit = K.Kit("river")
    for k in range(230):
        deg = rng.uniform(0, 360)
        up = 0.36 + 0.24 * math.sin(math.radians(deg * 2 + 40)) + rng.gauss(0, 0.028)
        kit.ball("mist", 900 * rng.uniform(0.012, 0.034), at(deg, 900, 900 * up), (1.5, 1.5, 0.8), 0.1, k, 7, 9, rng.uniform(0.75, 1.1))
    kit.finish()
    kit = K.Kit("lives")

    def rock(deg, wide, z):
        base = at(deg, 230, z)
        kit.lathe("deep", [(0.5, -wide * 1.1), (wide * 0.35, -wide * 0.7), (wide * 0.8, -wide * 0.25), (wide, 0)], base, 18, wave=lambda a, i: 1 + 0.1 * math.sin(5 * a + i * 2))
        return base

    home = rock(278, 34, 20)
    kit.lathe("beach", [(33, 0), (31, 2)], home, 24)
    kit.lathe("deep", [(17, 0), (9, 14), (4, 26), (2, 27)], home @ Move((6, 4, 0)), 18)
    for k in range(9):
        kit.ball("white", 2.2 + 0.5 * k, home @ Move((6 + 0.35 * k * k, 4, 28 + 3.6 * k)), (1.2, 1, 0.9), 0.1, k, 7, 9, 0.75)
    for x, y in ((-18, -9), (-10, -15), (-22, 3)):
        kit.box("lime", (7, 7, 8), home @ Move((x, y, 5)))
        kit.ball("blue", 3.6, home @ Move((x, y, 9)), (1, 1, 0.9))
    home = rock(82, 36, 26)
    kit.lathe("sand", [(35, 0), (33, 2)], home, 24)
    for x, y, r, h in ((4, 0, 17, 25), (-17, -6, 10, 15), (22, -8, 6, 9)):
        kit.lathe("sandstone", [(r * 1.3, 1), (0.1, h)], home @ Move((x, y, 1)) @ spin(45), 4, smooth=False)
    kit.lathe("granite", [(1.6, 0), (1.0, 19), (0.05, 21)], home @ Move((-28, 0, 1)) @ spin(45), 4, smooth=False)
    home = rock(8, 32, 32)
    kit.ball("snow", 31, home, (1, 1, 0.34), 0.05, 5, 12, 20)
    kit.box("redstone", (8, 8, 19), home @ Move((-5, 0, 17)))
    kit.lathe("slate", [(5.8, 0), (0.1, 15)], home @ Move((-5, 0, 26)) @ spin(45), 4, smooth=False)
    kit.box("redstone", (18, 8, 8), home @ Move((7, 0, 13)))
    kit.lathe("snow", [(8, 0), (6.5, 6)], home @ Move((7, 0, 17)) @ spin(45), 4, smooth=False)
    for x, y, s in ((-22, -4, 1.0), (22, 2, 0.8), (17, -9, 1.1), (-16, -11, 0.8)):
        for j in range(3):
            kit.lathe("fir", [(4.4 * s * (1 - 0.25 * j), 0), (0.1, 7 * s)], home @ Move((x, y, 6 + 3.6 * j * s)), 10)
    kit.finish()
    kit = K.Kit("sea")
    # A sea of cloud all round, low enough to look down on. In the morning it is what the sun comes up out of.
    for k in range(150):
        deg = k * 2.4 + rng.uniform(-1, 1)
        kit.ball("mist", rng.uniform(16, 34), at(deg, rng.uniform(330, 480), -rng.uniform(16, 34)), (1.7, 1.7, 0.6), 0.06, k, 8, 11, rng.uniform(0.9, 1.1))
    kit.finish()


HOURS = [
    dict(name="day", hero=(150, 160, 214), morning=(0, 0, 0), evening=(0, 0, 0), sky=(0.15, 0.17, 0.36), lamps=1.0, air=(0x03051A, 0x0B0F34, 0x241E5C)),
    dict(name="gold", hero=(166, 168, 216), morning=(0, 0, 0), evening=(0.10, 0.06, 0.14), sky=(0.19, 0.19, 0.42), lamps=1.0, air=(0x070A26, 0x1A1850, 0x4A3480)),
    dict(name="dusk", hero=(206, 178, 208), morning=(0, 0, 0), evening=(0.46, 0.22, 0.30), sky=(0.26, 0.24, 0.48), lamps=0.9, air=(0x141848, 0x4A3A86, 0xB0629A)),
    dict(name="night", hero=(248, 210, 198), morning=(0, 0, 0), evening=(1.02, 0.56, 0.42), sky=(0.32, 0.33, 0.54), lamps=0.6, air=(0x32408A, 0xA8689E, 0xFFA888)),
    dict(name="last", hero=(255, 246, 228), morning=(1.10, 0.90, 0.66), evening=(0, 0, 0), sky=(0.38, 0.46, 0.64), lamps=0.3, air=(0x5C9ADC, 0xF0C4B8, 0xFFE8B8)),
]


def world():
    pieces = [
        house.Sphinx(14.2, 0.2, 270), Door(0, 15.75), Sofa(0, -17.3), Tapes(-3.0, -16.4, 52),
        Underside("hub", "slate", (0, 90, 180, 270)), Underside("west", "beach", (0,)), Underside("east", "sand", (180,)), Underside("north", "snow", (270,)), Underside("south", "plank", (90,)),
    ]
    sprites = [
        T.Sprite("lamptree", 5.6, 5.6, lamp_tree, [TREE], 34, 0.9, solid=(0.75, 5.0), glow=(3.1, 3.2)),
        T.Sprite("bell", 2.7, 2.3, school.bell, [(-13.6, 3.4)], 40, 0.4, solid=(1.0, 2.0)),
        T.Sprite("well", 4.0, 3.0, school.well, [(-11.4, 0.2)], 44, 1.6, solid=(1.75, 0.9)),
        T.Sprite("fig", 5.2, 5.0, school.fig, [(-14.2, -2.8)], 30, 0.5, solid=(0.6, 4.0)),
        T.Sprite("broken", 1.6, 2.0, broken, [(-17.2, 1.8), (-16.6, 3.4, 0.85)], 40, 0.4, solid=(0.45, 1.7)),
        T.Sprite("crystal", 0.8, 2.4, school.crystal, LAMPS, 44, 0.2, solid=(0.25, 1.6), glow=(1.9, 1.5)),
        T.Sprite("datepalm", 4.6, 6.0, house.date_palm, [(11.6, -3.2), (16.6, 4.4, 0.86)], 28, 0.3, solid=(0.32, 4.7)),
        T.Sprite("papyrus", 2.2, 2.2, house.papyrus_reeds, [(12.9, 4.5, 0.85), (10.3, 4.5, 0.7)], 40, 0.35, 18),
        T.Sprite("brazier", 1.04, 2.35, house.brazier, BRAZIERS, 44, 0.38, solid=(0.36, 1.3), glow=(1.6, 1.7)),
        T.Sprite("yew", 5.4, 4.8, fell.yew, [(-3.4, 13.8)], 32, 0.75, solid=(0.7, 4.2)),
        T.Sprite("snowman", 2.0, 2.65, fell.snowman, [(3.4, 13.6)], 44, 0.65, solid=(0.45, 2.2)),
        T.Sprite("tall", 1.6, 2.8, fell.tall_stone, [(-1.9, 17.9), (2.3, 17.8, 0.92)], 44, 0.65, solid=(0.55, 2.5)),
        T.Sprite("recorder", 1.3, 1.3, recorder, [(2.5, -15.6)], 44, 0.3, solid=(0.5, 1.2)),
        T.Sprite("deadlamp", 0.5, 0.65, dead_lamp, [(-1.9, -12.2), (-2.6, -13.1), (2.1, -12.3), (2.8, -13.3), (3.3, -14.4), (-3.1, -14.1)], 50, 0.1, 16),
        T.Sprite("umbrella", 2.2, 2.0, umbrella, [(-7.0, 7.4, 1, 1.6), (6.6, -8.4, 0.9, 0.6), (9.0, 10.4, 0.8, 3.0)], 36),
        T.Sprite("suitcase", 1.7, 1.3, suitcase, [(6.4, 6.8, 1, 0.7), (-6.4, -9.2, 1.1, 1.7), (-9.4, 11.0, 0.9, 0.4)], 36),
        T.Sprite("clock", 1.6, 2.2, clock, [(-5.6, -5.6, 1, 1.5), (7.6, 14.6, 1.1, 1.6)], 40, glow=(1.0, 1.9)),
    ]
    lamps = [(x, y, 1.95, 46, 0x8FF4E8, 0.15) for x, y in LAMPS]
    lamps += [(x, y, 2.9, 150, 0xFFA648, 0.25) for x, y in BRAZIERS]
    lamps += [(0, 1.0, 2.9, 300, 0xFFC878, 0.8), (1.8, 0.4, 2.4, 90, 0xFFC878, 0.3), (-1.8, 0.4, 2.4, 90, 0xFFC878, 0.3), (0, 15.0, 1.5, 120, 0xFFB45A, 0.2), (3.0, -17.4, 2.2, 150, 0xFFB45A, 0.3), (-5.6, -5.2, 2.4, 60, 0xFFE0A0, 0.4)]
    paints = {**house.world().paints, **fell.world().paints, **school.world().paints}
    return T.World(
        "between", pieces, sprites, HOURS, ground, far, lamps,
        paints={**paints, "night": (0x2C3068, 0.16, 2.2, 1), "dusk": (0x6E68A8, 0.16, 4, 1), "slate": (0x55608E, 0.16, 4, 1), "mist": (0xC8C4E0, 0.0, 1, 1)},
        grounds=[(0, 0, 4.4), (-13, 0.3, 4.6), (13, 0.2, 4.8), (0, 14, 4.4), (0, -14.6, 3.6), (7, 0, 1), (-7, 0, 1), (0, 7, 1), (0, -8, 2)],
        suns=dict(morning=(0.12, -0.92, 0.55), evening=(0.12, -0.95, 0.24)),
        outside=lambda x, y: not on_ground(x, y, 0.45),
    )
