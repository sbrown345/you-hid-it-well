"""The House of Life: a temple library on the east bank of the Nile, with a court, a pylon and an obelisk that points."""
import math
import random

import plan as T
from pieces import Block, palm

try:
    import kit as K
    from kit import Move, spin
    from mathutils import Matrix
except ImportError:
    pass

# The script says where the tip of the obelisk's shadow falls, and the suns follow from that.
OBELISK, TALL = (-4.0, -1.0), 7.0
EVENING_TIP, MORNING_TIP = (11.2, 2.6), (-8.4, 3.9)
COURT = (-6.9, -6.9, 8.9, 9.9)
POND, POND_WIDE, POND_DEEP = (3.6, -11.6), 2.3, 1.8


def sun_over(tip):
    way = (OBELISK[0] - tip[0], OBELISK[1] - tip[1], TALL)
    long = math.hypot(*way)
    return tuple(c / long for c in way)


# Flat shapes on a wall that faces -y: x to the right, z up, and `out` metres proud of it.


def shape(kit, paint, points, at, out=0.05, tint=1.0):
    n = len(points)
    verts = [(x, -out, z) for x, z in points] + [(x, 0.02, z) for x, z in points]
    kit.add(paint, verts, [tuple(range(n)), *[(k, k + n, (k + 1) % n + n, (k + 1) % n) for k in range(n)]], at, tint)


def bar(kit, paint, a, b, thick, at, out=0.05, tint=1.0):
    dx, dz = b[0] - a[0], b[1] - a[1]
    long = math.hypot(dx, dz) or 1
    nx, nz = -dz / long * thick / 2, dx / long * thick / 2
    shape(kit, paint, [(a[0] - nx, a[1] - nz), (b[0] - nx, b[1] - nz), (b[0] + nx, b[1] + nz), (a[0] + nx, a[1] + nz)], at, out, tint)


def line(kit, paint, points, thick, at, out=0.05, tint=1.0):
    for a, b in zip(points[:-1], points[1:]):
        bar(kit, paint, a, b, thick, at, out, tint)


def disc(kit, paint, x, z, r, at, out=0.05, tall=1.0, tint=1.0, n=20):
    shape(kit, paint, [(x + r * math.cos(2 * math.pi * k / n), z + r * tall * math.sin(2 * math.pi * k / n)) for k in range(n)], at, out, tint)


def oval(x, z, rx, rz, a=0, b=360, n=12):
    return [(x + rx * math.cos(math.radians(a + (b - a) * k / n)), z + rz * math.sin(math.radians(a + (b - a) * k / n))) for k in range(n + 1)]


def sign(kit, name, x, z, size, at, paint, out=0.05):
    """One hieroglyph, about `size` high, with its middle at x, z."""
    at = at @ Move((x, 0, z)) @ Matrix.Diagonal((size, 1, size, 1))
    draw = lambda points, thick=0.13: line(kit, paint, points, thick, at, out)
    if name == "ankh":
        draw(oval(0, 0.25, 0.17, 0.21))
        draw([(0, 0.04), (0, -0.5)])
        draw([(-0.32, -0.04), (0.32, -0.04)])
    elif name == "eye":
        draw(oval(0, -0.08, 0.42, 0.24, 0, 180), 0.11)
        draw(oval(0, -0.04, 0.42, 0.18, 180, 360), 0.09)
        disc(kit, paint, 0, 0.0, 0.14, at, out)
        draw(oval(0, 0.14, 0.44, 0.24, 20, 160), 0.1)
        draw([(0.02, -0.2), (-0.04, -0.46)], 0.1)
    elif name == "water":
        for dz in (0.22, -0.1, -0.42):
            draw([(-0.44 + 0.11 * k, dz + (0.07 if k % 2 else -0.07)) for k in range(9)], 0.11)
    elif name == "sun":
        draw(oval(0, 0, 0.32, 0.32), 0.12)
        disc(kit, paint, 0, 0, 0.12, at, out)
    elif name == "reed":
        shape(kit, paint, [(-0.05, -0.5), (0.05, -0.5), (0.06, -0.25), (0.22, 0.1), (0.18, 0.4), (0.02, 0.5), (-0.07, 0.3)], at, out)
    elif name == "ibis":
        shape(kit, paint, [(-0.44, -0.06), (-0.1, 0.16), (0.14, 0.12), (0.18, -0.02), (0.02, -0.16), (-0.24, -0.16)], at, out)
        draw([(0.12, 0.06), (0.2, 0.34)], 0.1)
        disc(kit, paint, 0.2, 0.38, 0.1, at, out)
        draw([(0.24, 0.4), (0.4, 0.32), (0.46, 0.16)], 0.07)
        draw([(-0.06, -0.12), (-0.06, -0.5), (0.08, -0.5)], 0.07)
        draw([(0.06, -0.12), (0.1, -0.44)], 0.07)
    elif name == "djed":
        shape(kit, paint, [(-0.2, -0.5), (0.2, -0.5), (0.1, -0.34), (0.1, 0.5), (-0.1, 0.5), (-0.1, -0.34)], at, out)
        for dz in (0.06, 0.22, 0.38):
            draw([(-0.27, dz), (0.27, dz)], 0.09)
    elif name == "scroll":
        shape(kit, paint, [(-0.4, -0.14), (0.4, -0.14), (0.4, 0.14), (-0.4, 0.14)], at, out)
        draw([(0, 0.14), (0.12, 0.36)], 0.08)
        draw([(0, 0.14), (-0.12, 0.36)], 0.08)
    elif name == "scarab":
        disc(kit, paint, 0, -0.08, 0.25, at, out, 1.3)
        disc(kit, paint, 0, 0.32, 0.13, at, out)
        for s in (-1, 1):
            for dz, up in ((0.14, 0.4), (-0.08, -0.04), (-0.24, -0.46)):
                draw([(s * 0.2, dz), (s * 0.4, (dz + up) / 2), (s * 0.4, up)], 0.07)
    elif name == "pr":
        draw([(-0.12, -0.3), (-0.42, -0.3), (-0.42, 0.3), (0.42, 0.3), (0.42, -0.3), (0.12, -0.3)], 0.13)


SIGNS = ("ankh", "eye", "reed", "ibis", "sun", "water", "djed", "scroll", "scarab", "pr")


def winged_sun(kit, at, wide, out=0.08):
    """A gold sun with a pair of wings, its middle at the origin."""
    u = wide / 2
    for s in (-1, 1):
        for row, (paint, long, high) in enumerate((("lapis", 1.0, 0.0), ("ochre", 0.82, -0.075), ("turquoise", 0.62, -0.15))):
            n = 9 - 2 * row
            for k in range(n):
                a, b = 0.12 + (long - 0.12) * k / n, 0.12 + (long - 0.12) * (k + 0.86) / n
                top, low = (0.13 + high - 0.05 * row) * u, (high - 0.03 - 0.02 * math.sin(3 * k / n)) * u
                lift = lambda q: 0.03 * u * math.sin(math.pi * q)
                shape(kit, paint, [(s * a * u, low + lift(a)), (s * b * u, low + lift(b) + 0.02 * u), (s * b * u, top + lift(b)), (s * a * u, top + lift(a))], at, out - 0.015 * row, kit.shade(0.85, 1.15))
    disc(kit, "gold", 0, 0.02 * u, 0.17 * u, at, out + 0.06, n=24)
    for s in (-1, 1):
        line(kit, "gold", [(s * 0.13 * u, -0.08 * u), (s * 0.2 * u, -0.17 * u), (s * 0.27 * u, -0.1 * u)], 0.05 * u, at, out + 0.05)


def figure(kit, at, tall, god, kilt="cotton", skin="skin", toward=1):
    """Someone in a temple picture, in profile and looking along x."""
    at = at @ Matrix.Diagonal((toward * tall, 1, tall, 1))
    put = lambda paint, points, out=0.05: shape(kit, paint, points, at, out)
    put(skin, [(-0.12, 0), (0.05, 0), (0.05, 0.035), (-0.03, 0.05), (0.03, 0.42), (-0.09, 0.42)])
    put(skin, [(0.11, 0), (0.3, 0), (0.29, 0.03), (0.2, 0.05), (0.12, 0.42), (-0.01, 0.42)], 0.065)
    put(kilt, [(-0.1, 0.48), (0.08, 0.48), (0.2, 0.22), (-0.12, 0.25)], 0.08)
    put("gold", [(-0.1, 0.5), (0.08, 0.5), (0.08, 0.46), (-0.1, 0.46)], 0.095)
    put(skin, [(-0.08, 0.5), (0.06, 0.5), (0.16, 0.72), (0.12, 0.76), (-0.13, 0.76), (-0.17, 0.72)], 0.07)
    line(kit, skin, [(-0.15, 0.72), (-0.2, 0.57), (-0.12, 0.46)], 0.06, at, 0.06)
    line(kit, skin, [(0.14, 0.72), (0.24, 0.6), (0.38, 0.68)], 0.06, at, 0.085)
    put("lapis", [(-0.14, 0.77), (0.13, 0.77), (0.08, 0.68), (-0.08, 0.68)], 0.1)
    put("gold", [(-0.09, 0.69), (0.09, 0.69), (0.05, 0.655), (-0.05, 0.655)], 0.105)
    bar(kit, "gold", (0.38, 0.42), (0.38, 1.0), 0.035, at, 0.07)
    if god == "ibis":
        put("lapis", [(-0.12, 0.72), (0.02, 0.72), (0.04, 0.9), (-0.03, 0.97), (-0.12, 0.92)], 0.11)
        disc(kit, "ink", 0.03, 0.88, 0.075, at, 0.12)
        line(kit, "ink", [(0.08, 0.89), (0.19, 0.86), (0.27, 0.77)], 0.045, at, 0.12)
        disc(kit, "cotton", 0.05, 0.9, 0.022, at, 0.14, n=10)
        line(kit, "gold", oval(0.0, 1.06, 0.12, 0.09, 180, 360, 8), 0.035, at, 0.09)
        disc(kit, "cotton", 0.0, 1.08, 0.065, at, 0.1)
    else:
        put(skin, [(0.0, 0.77), (0.07, 0.785), (0.1, 0.85), (0.08, 0.93), (0.0, 0.93)], 0.1)
        put("ink", [(-0.13, 0.72), (0.0, 0.72), (0.01, 0.86), (0.08, 0.915), (0.06, 0.96), (-0.04, 0.985), (-0.12, 0.93)], 0.12)
        disc(kit, "ink", 0.055, 0.87, 0.017, at, 0.13, n=10)
        for k in range(7):
            a = math.radians(-20 + 220 * k / 6)
            bar(kit, "gold", (-0.02, 1.07), (-0.02 + 0.09 * math.cos(a), 1.07 + 0.09 * math.sin(a)), 0.03, at, 0.1)


def battered(kit, low, high, tall, paint, course=0.6, block=1.05):
    """Courses of stone whose walls lean in, from the half width and half depth at the foot to those at the top."""
    rows = round(tall / course)
    step = tall / rows
    ring = lambda w, d, z: [(-w + 0.05, -d + 0.05, z), (w - 0.05, -d + 0.05, z), (w - 0.05, d - 0.05, z), (-w + 0.05, d - 0.05, z)]
    kit.add("mortar", ring(*low, 0) + ring(*high, tall), [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], None, 1.25)
    for j in range(rows):
        q = (j + 0.5) / rows
        w, d = (a + (b - a) * q for a, b in zip(low, high))
        for half, deep, turn in ((w, d, 0), (d, w, 90), (w, d, 180), (d, w, 270)):
            x = -half
            first = True
            while x < half - 0.01:
                long = min(block * (kit.rng.uniform(0.45, 0.7) if first and j % 2 else kit.rng.uniform(0.8, 1.25)), half - x)
                if half - x - long < block * 0.4:
                    long = half - x
                kit.box(paint, (long - 0.03, 0.16, step - 0.03), spin(turn) @ Move((x + long / 2, -deep + 0.08 - kit.rng.uniform(0, 0.02), (j + 0.5) * step)), kit.shade(0.88, 1.08))
                x, first = x + long, False


LEAVES = ("lapis", "plaster", "ochre", "plaster", "turquoise", "plaster")


def cornice(kit, w, d, z, tall, out, leaf=0.3, sides=(0, 90, 180, 270)):
    """The hollow moulding of painted leaves on top of every wall in Egypt. `w` and `d` are the wall's own width and depth."""
    kit.box("plaster", (w, d, tall), Move((0, 0, z + tall / 2)))
    for turn in sides:
        wide, deep = (w, d) if turn % 180 == 0 else (d, w)
        side = spin(turn) @ Move((0, -deep / 2, z))
        kit.rod("gold", (-wide / 2 - 0.05, -0.03, 0), (wide / 2 + 0.05, -0.03, 0), 0.075, 0.075, side)
        n = max(round((wide + out) / leaf / 2) * 2 + 1, 3)
        for k in range(n):
            for q in range(4):
                at, half = out * ((q + 1) / 4) ** 2, tall / 4
                span = wide + 2 * at
                kit.box(LEAVES[k % 6], (span / n - 0.02, at + 0.12, half + 0.01), side @ Move((-span / 2 + (k + 0.5) * span / n, 0.06 - at / 2, 0.05 + (q + 0.5) * (tall - 0.05) / 4)), kit.shade(0.95, 1.08))
    kit.box("limestone", (w + 2 * out + 0.12, d + 2 * out + 0.12, 0.16), Move((0, 0, z + tall + 0.06)), 1.08)


class Obelisk(T.Piece):
    """Khay's. The step comes first in its list of faces because the watch draws them in that order."""

    kind = "obelisk"
    step, high = 2.7, 0.42
    foot, neck, shoulder = 0.6, 0.43, 6.05

    def things(self):
        t = self.thing()
        t.box(self.step, self.step, self.high)
        t.face("steptop", (-self.step / 2, self.step / 2, self.high), (self.step, 0, 0), (0, -self.step, 0), 1, (0.1, 0.3))
        in_, half, cap = 0.47, self.foot + 0.06, self.shoulder + 0.12
        ways = [(name, T.turned(0, 0, turn)) for name, turn in (("south", 0), ("east", 90), ("north", 180), ("west", 270))]
        for name, at in ways:
            t.face(f"shaft-{name}", at((-half, -in_, cap)), at((2 * half, 0, 0)), (0, 0, self.high - cap), 1, (0.3, 0.44))
        # Four upright pictures of a point would show four points, so these lean in and meet.
        for name, at in ways:
            t.face(f"cap-{name}", at((-self.neck, 0, TALL)), at((2 * self.neck, 0, 0)), at((0, -self.neck, cap - TALL)), 1, (0.1, 0.1))
        return [t]

    def solids(self):
        return [(self.x, self.y, self.turn, self.step, self.step, self.high), (self.x, self.y, self.turn, 1.1, 1.1, TALL)]

    def model(self, kit):
        s, z = self.step, self.high
        kit.box("mortar", (s - 0.1, s - 0.1, z - 0.04), Move((0, 0, z / 2 - 0.02)))
        for turn in range(0, 360, 90):
            side = spin(turn) @ Move((0, -s / 2, 0))
            kit.masonry(s, z - 0.12, side @ Move((-s / 2, 0.06, 0)), block=0.7, course=0.3, paint="limestone")
            for k in range(9):
                kit.box(("lapis", "gold", "ochre")[k % 3], (s / 9 - 0.02, 0.14, 0.12), side @ Move((-s / 2 + (k + 0.5) * s / 9, 0.07, z - 0.06)), kit.shade(0.9, 1.1))
        for i in range(4):
            for j in range(4):
                kit.box("limestone", (0.58, 0.58, 0.06), Move(((i - 1.5) * 0.61, (j - 1.5) * 0.61, z - 0.03)), kit.shade(0.88, 1.08))
        a, b, h = self.foot, self.neck, self.shoulder
        ring = lambda r, z: [(-r, -r, z), (r, -r, z), (r, r, z), (-r, r, z)]
        walls = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        kit.add("granite", ring(a, z) + ring(b, h), walls)
        kit.box("gold", (2 * a + 0.1, 2 * a + 0.1, 0.16), Move((0, 0, z + 0.08)))
        kit.add("gold", ring(b + 0.05, h) + ring(b + 0.05, h + 0.12), [*walls, (3, 2, 1, 0)], None, 0.92)
        kit.add("gold", ring(b, h + 0.12) + [(0, 0, TALL)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], None, 1.05)
        lean = math.degrees(math.atan2(a - b, h - z))
        for turn in range(0, 360, 90):
            face = spin(turn) @ Move((0, -a, z)) @ spin(-lean, "X")
            names = [SIGNS[(k * 3 + turn // 90 * 2) % len(SIGNS)] for k in range(8)]
            for k, name in enumerate(names):
                sign(kit, name, 0, 0.62 + 0.655 * k, 0.58 - 0.013 * k, face, "carved" if k % 3 else "turquoise", 0.03)
            for sx in (-1, 1):
                bar(kit, "carved", (sx * (a - 0.13), 0.25), (sx * (b - 0.08), h - z - 0.1), 0.05, face, 0.025)


class Pylon(Block):
    """One tower of the great gate. Its poles go on above it as sprites."""

    kind, size = "pylon", (4.6, 2.4, 7.6)
    foot, neck, shoulder = (2.36, 1.22), (2.1, 1.0), 6.55
    pole = 1.72
    # Its pictures reach below the floor, to cover the dark strip between a leaning wall's foot and its upright picture.
    sunk = 0.08

    def things(self):
        t = self.thing()
        h = self.size[2]
        for name, turn, out, half in (("front", 0, 1.06, 2.56), ("back", 180, 1.06, 2.56), ("east", 90, 2.16, 1.46), ("west", 270, 2.16, 1.46)):
            at = T.turned(0, 0, turn)
            t.face(name, at((-half, -out, h)), at((2 * half, 0, 0)), (0, 0, -h - self.sunk), 2 if half > 2 else 1, (0.75, 0.6))
        t.face("top", (-2.5, 1.4, h), (5.0, 0, 0), (0, -2.8, 0), 2, (0.3, 0.4))
        return [t]

    def model(self, kit):
        h = self.shoulder
        battered(kit, self.foot, self.neck, h, "limestone")
        kit.box("ochre", (2 * self.foot[0] + 0.1, 2 * self.foot[1] + 0.1, 0.2), Move((0, 0, -0.08)))
        for sx in (-1, 1):
            for sy in (-1, 1):
                kit.rod("sandstone", (sx * self.foot[0], sy * self.foot[1], 0), (sx * self.neck[0], sy * self.neck[1], h), 0.12, 0.1)
        cornice(kit, 2 * self.neck[0], 2 * self.neck[1], h, 0.87, 0.3, 0.27)
        for i in range(6):
            for j in range(3):
                kit.box("limestone", (0.8, 0.86, 0.05), Move(((i - 2.5) * 0.82, (j - 1) * 0.88, self.size[2] - 0.02)), kit.shade(0.85, 1.08))
        tilt = lambda half, top: -math.degrees(math.atan2(half - top, h))
        for turn, k, wide in ((0, 1, self.foot[0]), (180, 1, self.foot[0]), (90, 0, self.foot[1]), (270, 0, self.foot[1])):
            side = spin(turn) @ Move((0, -self.foot[k], 0)) @ spin(tilt(self.foot[k], self.neck[k]), "X")
            for z, high, paint in ((0.16, 0.32, "ochre"), (0.4, 0.14, "gold"), (0.7, 0.42, "lapis"), (0.99, 0.12, "gold")):
                shape(kit, paint, [(-wide + 0.1, z - high / 2), (wide - 0.1, z - high / 2), (wide - 0.12, z + high / 2), (-wide + 0.12, z + high / 2)], side, 0.05)
            n = round(wide * 2.6)
            for q in range(n):
                sign(kit, "reed", -wide + 0.1 + (q + 0.5) * (2 * wide - 0.2) / n, 0.7, 0.34, side, "gold", 0.075)
            if k == 0:
                for q, name in enumerate(("sun", "ibis", "scroll", "ankh", "eye")):
                    sign(kit, name, 0, 1.75 + 0.95 * q, 0.85, side, ("lapis", "ochre", "turquoise")[q % 3], 0.05)
                continue
            winged_sun(kit, side @ Move((0, 0, 5.75)), 3.2)
            if turn == 0:
                bar(kit, "ochre", (-1.45, 1.36), (1.45, 1.36), 0.1, side, 0.05)
                figure(kit, side @ Move((-0.9, 0, 1.42)), 3.0, "ibis")
                figure(kit, side @ Move((0.9, 0, 1.42)), 3.0, "star", "turquoise", "honey", -1)
                shape(kit, "papyrus", [(-0.24, 3.1), (0.24, 3.1), (0.24, 4.3), (-0.24, 4.3)], side, 0.05)
                for q, name in enumerate(("eye", "water", "ankh")):
                    sign(kit, name, 0, 4.08 - 0.38 * q, 0.32, side, "ink", 0.07)
                for sx in (-1, 1):
                    kit.box("plank", (0.34, 0.3, 0.5), Move((sx * self.pole, -self.foot[1] - 0.2, 0.25)))
                    kit.rod("ochre", (sx * self.pole, -self.foot[1] - 0.2, 0.3), (sx * self.pole, -self.foot[1] - 0.1, self.size[2]), 0.1, 0.085)
                    for z in (0.62, 3.4, 5.6):
                        kit.lathe("gold", [(0.13, 0), (0.13, 0.16)], Move((sx * self.pole, -self.foot[1] - 0.2 + 0.0135 * z, z)), 12)
            else:
                for q in range(5):
                    for r in range(3):
                        sign(kit, SIGNS[(q * 3 + r * 4) % 10], -1.5 + 0.75 * q, 2.1 + 1.05 * r, 0.7, side, ("lapis", "ochre", "turquoise")[(q + r) % 3], 0.05)


class Gate(Block):
    """The door between the towers. The sign on it is a house with a life in it, which is its name."""

    kind, size = "gate", (3.2, 1.9, 5.3)

    def things(self):
        w, d, h = self.size
        t = self.thing()
        t.face("front", (-w / 2 - 0.1, -d / 2, h), (w + 0.2, 0, 0), (0, 0, -h - Pylon.sunk), 2, (0.6, 0.5))
        t.face("back", (w / 2 + 0.1, d / 2, h), (-w - 0.2, 0, 0), (0, 0, -h), 2, (0.6, 0.5))
        t.face("top", (-w / 2 - 0.1, d / 2 + 0.25, h), (w + 0.2, 0, 0), (0, -d - 0.5, 0), 1, (0.3, 0.3))
        return [t]

    def model(self, kit):
        w, d, h = self.size
        # It fills the gap between two walls that lean apart.
        battered(kit, (1.5, d / 2), (1.66, d / 2), 4.4, "limestone")
        kit.box("limestone", (3.0, d + 0.24, 0.2), Move((0, 0, -0.08)))
        kit.box("plaster", (3.3, d, 0.8), Move((0, 0, 4.8)))
        for turn in (0, 180):
            side = spin(turn) @ Move((0, -d / 2, 0))
            for k in range(11):
                for q in range(4):
                    at = 0.26 * ((q + 1) / 4) ** 2
                    kit.box(LEAVES[k % 6], (0.285, at + 0.12, 0.2), side @ Move(((k - 5) * 0.3, 0.06 - at / 2, 4.5 + 0.18 * q)), kit.shade(0.95, 1.08))
            kit.rod("gold", (-1.6, -0.03, 4.4), (1.6, -0.03, 4.4), 0.08, 0.08, side)
            kit.box("limestone", (3.36, 0.4, 0.14), side @ Move((0, -0.1, h - 0.07)), 1.08)
            for paint, half, top, out in (("ochre", 1.24, 3.36, 0.06), ("gold", 1.12, 3.24, 0.085), ("ink", 1.0, 3.12, 0.1)):
                shape(kit, paint, [(-half, 0), (half, 0), (half, top), (-half, top)], side, out)
            for sx in (-1, 1):
                for k in range(4):
                    kit.box("cedar", (0.235, 0.1, 3.0), side @ Move((sx * (0.13 + 0.243 * k), -0.14, 1.52)), kit.shade(0.85, 1.12))
                for z in (0.4, 1.02, 2.72):
                    kit.box("gold", (0.94, 0.06, 0.13), side @ Move((sx * 0.49, -0.21, z)))
                    for k in range(4):
                        kit.ball("gold", 0.055, side @ Move((sx * (0.13 + 0.243 * k), -0.24, z)), rings=5, sides=8)
                kit.lathe("gold", [(0.13, 0), (0.13, 0.05)], side @ Move((sx * 0.2, -0.2, 1.36)) @ spin(90, "X"), 14, smooth=False)
                for k, name in enumerate(("reed", "ankh", "scarab", "eye", "djed")):
                    sign(kit, name, sx * 1.42 if k else sx * 1.4, 0.55 + 0.62 * k, 0.34, side, ("lapis", "ochre")[k % 2], 0.12)
            name = side @ Move((0, -0.19, 0))
            shape(kit, "gold", [(-0.62, 1.64), (0.62, 1.64), (0.62, 2.54), (-0.62, 2.54)], name, 0.03)
            shape(kit, "lapis", [(-0.55, 1.71), (0.55, 1.71), (0.55, 2.47), (-0.55, 2.47)], name, 0.05)
            sign(kit, "pr", 0, 2.09, 0.98, name, "plaster", 0.08)
            sign(kit, "ankh", 0, 2.06, 0.4, name, "gold", 0.08)
            winged_sun(kit, side @ Move((0, 0, 3.86)), 2.9)
        for i in range(4):
            for j in range(3):
                kit.box("limestone", (0.8, 0.6, 0.06), Move(((i - 1.5) * 0.82, (j - 1) * 0.63, h - 0.05)), kit.shade(0.85, 1.05))


class Jars(Block):
    """Shelves of jars with a book in each."""

    kind, size, columns, over, reach = "shelves", (4.8, 1.3, 2.7), 2, 0.62, (0.45, 0.6)

    def model(self, kit):
        w, d, h = self.size
        kit.box("dark", (w - 0.2, 0.2, h - 0.1), Move((0, 0, h / 2)))
        for sx in (-1, 0, 1):
            kit.box("limestone", (0.24, d, h), Move((sx * (w / 2 - 0.12), 0, h / 2)), 1.04)
        kit.box("limestone", (w, d, 0.3), Move((0, 0, 0.15)))
        for turn in (0, 180):
            side = spin(turn) @ Move((0, -d / 2, 0))
            for sx in (-1, 1):
                for row in range(3):
                    z = 0.3 + 0.76 * row
                    for k in range(4):
                        self.jar(kit, side @ Move((sx * (0.42 + 0.515 * k), 0.3, z)), k + row * 4 + (sx + turn) * 3)
            for row in range(1, 4):
                kit.box("cedar", (w - 0.1, 0.62, 0.11), side @ Move((0, 0.3, 0.25 + 0.76 * row)), kit.shade(0.95, 1.1))
            for sx in (-1, 0, 1):
                for k in range(5):
                    kit.box(("lapis", "gold", "ochre", "gold", "turquoise")[k], (0.26, 0.06, 0.46), side @ Move((sx * (w / 2 - 0.12), 0.0, 0.42 + 0.49 * k)), kit.shade(0.92, 1.1))
        kit.box("limestone", (w + 0.16, d + 0.1, 0.18), Move((0, 0, h - 0.09)), 1.08)
        for turn in (90, 270):
            side = spin(turn) @ Move((0, -w / 2, 0))
            shape(kit, "ochre", [(-0.52, 0.42), (0.52, 0.42), (0.52, 2.4), (-0.52, 2.4)], side, 0.03)
            shape(kit, "plaster", [(-0.44, 0.5), (0.44, 0.5), (0.44, 2.32), (-0.44, 2.32)], side, 0.045)
            for k, name in enumerate(("scroll", "ibis", "eye")):
                sign(kit, name, 0, 0.84 + 0.56 * k, 0.6, side, ("lapis", "ochre", "turquoise")[k], 0.06)
        for k in range(8):
            x = -w / 2 + 0.4 + k * (w - 0.8) / 7
            if k in (2, 5):
                for n in range(3):
                    kit.rod("papyrus", (x - 0.2 + 0.2 * n if n < 2 else x - 0.1, -0.3, h + (0.11 if n < 2 else 0.28)), (x - 0.2 + 0.2 * n if n < 2 else x - 0.1, 0.3, h + (0.11 if n < 2 else 0.28)), 0.1, 0.1, sides=12, tint=0.9 + 0.08 * n)
            else:
                self.jar(kit, Move((x, 0, h)), k)

    @staticmethod
    def jar(kit, at, k):
        body, band = (("clay", "lapis"), ("plaster", "ochre"), ("turquoise", "gold"), ("clay", "plaster"), ("papyrus", "lapis"), ("ochre", "gold"), ("lapis", "gold"))[k % 7]
        tone = kit.shade(0.88, 1.1)
        kit.lathe(body, [(0.14, 0), (0.22, 0.14), (0.235, 0.28), (0.15, 0.45), (0.15, 0.5)], at, 14, tint=tone)
        kit.lathe(band, [(0.234, 0.2), (0.243, 0.28), (0.205, 0.36)], at, 14, caps=False)
        kit.lathe("cotton", [(0.18, 0.47), (0.17, 0.55), (0.05, 0.6)], at, 12, tint=0.95)


class Sphinx(T.Piece):
    """It faces -y, and its place is the gap between its paws."""

    kind = "sphinx"
    # The middles, half sizes and heights of its paws, its front with the head, and its back.
    paw, front, back = (0.68, 0.0, 0.3, 1.0, 0.62), (0.0, 1.72, 0.86, 0.72, 3.5), (0.0, 3.75, 0.86, 1.35, 1.85)

    def things(self):
        x, y, w, d, h = self.paw
        out = []
        for s, side in ((-1, "left"), (1, "right")):
            t = self.thing("paw" + side, s * x, y)
            t.kind = f"{self.kind}-paw"
            t.box(2 * w, 2 * d, h, sides=("front", "east", "west"), reach=(0.15, 0.4))
            t.face("top", (-w, d, h), (2 * w, 0, 0), (0, -2 * d, 0), 1, (0.15, 0.4))
            out.append(t)
        x, y, w, d, h = self.front
        t = self.thing("front", x, y)
        t.face("front", (-1.08, -d, h), (2.16, 0, 0), (0, 0, -h), 1, (0.35, 0.7))
        t.face("back", (1.08, 0.5, h), (-2.16, 0, 0), (0, 0, -h), 1, (0.35, 0.6))
        t.face("east", (0.8, -d - 0.32, h), (0, 2 * d + 0.32, 0), (0, 0, -h), 1, (0.35, 0.8))
        t.face("west", (-0.8, d, h), (0, -2 * d - 0.32, 0), (0, 0, -h), 1, (0.35, 0.8))
        t.face("top", (-1.0, d, 3.2), (2.0, 0, 0), (0, -2 * d, 0), 1, (0.35, 1.5))
        out.append(t)
        x, y, w, d, h = self.back
        t = self.thing("back", x, y)
        t.face("back", (w + 0.16, d, h), (-2 * w - 0.32, 0, 0), (0, 0, -h), 1, (0.35, 0.8))
        t.face("east", (w, -d, h), (0, 2 * d + 0.1, 0), (0, 0, -h), 1, (0.35, 0.8))
        t.face("west", (-w, d + 0.1, h), (0, -2 * d - 0.1, 0), (0, 0, -h), 1, (0.35, 0.8))
        t.face("top", (-w, d, h - 0.05), (2 * w, 0, 0), (0, -2 * d, 0), 1, (0.35, 1.0))
        return [*out, t]

    def solids(self):
        at = T.turned(self.x, self.y, self.turn)
        x, y, w, d, h = self.paw
        out = [(*at((s * x, y, 0))[:2], self.turn, 2 * w, 2 * d, h) for s in (-1, 1)]
        for x, y, w, d, h in (self.front, self.back):
            out.append((*at((x, y, 0))[:2], self.turn, 2 * w, 2 * d, h))
        return out

    def model(self, kit):
        x, y, w, d, h = self.paw
        for s in (-1, 1):
            at = Move((s * x, y, 0))
            kit.box("lion", (2 * w - 0.02, 2 * d + 0.4, h), at @ Move((0, 0.3, h / 2)))
            for k in range(3):
                kit.ball("lion", 0.125, at @ Move(((k - 1) * 0.19, -d + 0.12, 0.2)), (1, 1.1, 1.5), rings=6, sides=10, tint=1.06)
                kit.box("ink", (0.035, 0.05, 0.12), at @ Move(((k - 1) * 0.19, -d - 0.02, 0.1)))
            kit.box("lapis", (2 * w, 0.2, h + 0.01), at @ Move((0, 0.55, h / 2)))
            for q in (0.4, 0.7):
                kit.box("gold", (2 * w + 0.01, 0.07, h + 0.02), at @ Move((0, q, h / 2)))
        self.body(kit, Move((0, self.back[1], 0)))
        self.head(kit, Move((0, self.front[1], 0)))

    def body(self, kit, at):
        _, _, w, d, h = self.back
        kit.box("lion", (2 * w - 0.24, 2 * d + 0.7, h - 0.12), at @ Move((0, -0.35, (h - 0.12) / 2)))
        kit.box("lion", (2 * w - 0.5, 2 * d + 0.4, h - 0.02), at @ Move((0, -0.2, (h - 0.02) / 2)), 1.05)
        for s in (-1, 1):
            kit.ball("lion", 0.82, at @ Move((s * 0.42, d - 0.78, 0.86)), (0.62, 0.98, 1.05), rings=10, sides=16, tint=1.05)
            kit.ball("lion", 0.3, at @ Move((s * 0.74, d - 1.5, 0.2)), (0.6, 1.7, 0.7), rings=7, sides=12, tint=1.08)
            for k in range(4):
                kit.box("carved", (0.05, 0.07, 0.72 - 0.08 * k), at @ Move((s * (w - 0.11), -d + 0.25 + 0.27 * k, 1.05 + 0.03 * k)) @ spin(8, "X"))
            for z, paint in ((1.45, "gold"), (1.3, "lapis"), (1.15, "gold")):
                kit.box(paint, (0.06, 0.7, 0.13), at @ Move((s * (w - 0.1), -d - 0.05, z)))
        kit.box("lapis", (2 * w - 0.44, 0.6, 0.05), at @ Move((0, -d + 0.35, h - 0.02)))
        for k in range(8):
            a = 0.35 * k
            kit.ball("lion", 0.11, at @ Move((0.7 * math.sin(a) * 0.7, d - 0.02 + 0.04 * math.sin(a), 0.35 + 0.17 * k)), rings=6, sides=9, tint=0.95)
        kit.ball("ochre", 0.17, at @ Move((0.3, d, 1.6)), rings=7, sides=10)

    def head(self, kit, at):
        _, _, w, d, h = self.front
        kit.box("lion", (1.66, 2 * d - 0.1, 1.75), at @ Move((0, 0.02, 0.875)))
        kit.ball("lion", 0.84, at @ Move((0, -0.18, 1.0)), (0.98, 0.7, 1.12), rings=12, sides=18, tint=1.04)
        # A broad collar.
        for k, paint in enumerate(("lapis", "gold", "ochre", "gold", "turquoise")):
            line(kit, paint, oval(0, 2.0, 0.42 + 0.115 * k, 0.5 + 0.125 * k, 200, 340, 12), 0.125, at @ Move((0, -d - 0.05 - 0.005 * k, 0)), 0.03)
        # The striped headcloth: a cap, two sides that widen to the shoulders, and a tail behind.
        rows = 12
        for k in range(rows):
            q = k / (rows - 1)
            z, paint = 1.72 + 1.3 * q, "lapis" if k % 2 else "gold"
            half = 0.99 - 0.24 * q ** 1.6
            for s in (-1, 1):
                kit.box(paint, (half - 0.44, 0.95 - 0.1 * (1 - q), 1.3 / rows + 0.005), at @ Move((s * (half + 0.44) / 2, 0.05, z)))
            kit.box(paint, (2 * half, 0.6, 1.3 / rows + 0.005), at @ Move((0, 0.3, z)))
        for k, (r, z) in enumerate(((0.76, 3.1), (0.72, 3.2), (0.64, 3.29), (0.5, 3.37))):
            kit.box("lapis" if k % 2 else "gold", (2 * r, 1.0 - 0.13 * k, 0.1), at @ Move((0, 0.08, z)))
        kit.box("gold", (1.4, 0.1, 0.15), at @ Move((0, -0.5, 3.03)), 1.08)
        # The face.
        kit.box("honey", (1.0, 0.7, 1.05), at @ Move((0, -0.15, 2.48)))
        kit.box("honey", (0.95, 0.62, 0.5), at @ Move((0, -0.12, 1.84)), 0.9)
        kit.ball("honey", 0.56, at @ Move((0, -0.38, 2.45)), (0.95, 0.5, 1.02), rings=12, sides=18, tint=1.03)
        kit.ball("honey", 0.12, at @ Move((0, -0.69, 2.4)), (0.8, 0.9, 1.25), rings=7, sides=10, tint=1.08)
        face = at @ Move((0, -0.66, 0))
        for s in (-1, 1):
            disc(kit, "cotton", s * 0.24, 2.58, 0.13, face, 0.0, 0.72)
            disc(kit, "ink", s * 0.23, 2.58, 0.075, face, 0.02, 1.0)
            line(kit, "ink", oval(s * 0.24, 2.57, 0.15, 0.12, 10, 170, 8), 0.045, face, 0.02)
            line(kit, "ink", [(s * 0.37, 2.58), (s * 0.49, 2.55)], 0.05, face, 0.0)
            line(kit, "ink", oval(s * 0.25, 2.66, 0.18, 0.12, 20, 160, 6), 0.05, face, 0.0)
            kit.ball("rose", 0.1, at @ Move((s * 0.35, -0.58, 2.31)), (1, 0.4, 0.8), rings=6, sides=9)
            kit.ball("honey", 0.13, at @ Move((s * 0.5, -0.36, 2.5)), (0.5, 0.7, 1.3), rings=6, sides=9)
        line(kit, "ochre", oval(0, 2.27, 0.15, 0.08, 200, 340, 6), 0.05, face, 0.02)
        for k in range(5):
            kit.box("lapis" if k % 2 == 0 else "gold", (0.24 - 0.012 * k, 0.22, 0.12), at @ Move((0, -0.72, 1.96 - 0.115 * k)))
        # The snake on its brow.
        kit.rod("gold", (0, -0.6, 3.0), (0, -0.74, 3.28), 0.08, 0.1, at)
        kit.ball("turquoise", 0.11, at @ Move((0, -0.78, 3.3)), (1, 1, 1.2), rings=6, sides=9)


class House(Block):
    """Mud brick with a flat roof, its beams sticking out. There is a mat on the roof for hot nights."""

    kind, size, columns, over, reach = "house", (4.4, 4.0, 3.7), 2, 0.42, (0.5, 0.6)
    wall, foot, door, trim = "ochrewall", "mudbrick", "lapis", "plaster"

    def model(self, kit):
        w, d, h = self.size
        kit.box(self.wall, (w, d, h), Move((0, 0, h / 2)))
        kit.around(w + 0.1, d + 0.1, 0.72, paint=self.foot, back=self.foot, block=0.52, course=0.24)
        for turn in range(0, 360, 90):
            wide, deep = (w, d) if turn % 180 == 0 else (d, w)
            side = spin(turn) @ Move((0, -deep / 2, 0))
            # Bricks that show where the plaster has gone.
            for _ in range(9):
                x, z = kit.rng.uniform(-wide / 2 + 0.4, wide / 2 - 0.4), kit.rng.choice((1.2, 1.44, 2.6, 2.84))
                kit.box(self.foot, (0.4, 0.05, 0.19), side @ Move((x, 0, z)), kit.shade())
            for k, paint in enumerate((self.door, self.trim, "ochre")):
                kit.box(paint, (wide + 0.06, 0.08, 0.11), side @ Move((0, 0.01, 3.02 - 0.11 * k)))
            for k in range(7):
                kit.lathe("cedar", [(0.115, 0), (0.115, 0.32)], side @ Move((-wide / 2 + 0.36 + k * (wide - 0.72) / 6, 0.02, 3.3)) @ spin(90, "X"), 10, smooth=False)
                kit.lathe("papyrus", [(0.08, 0), (0.08, 0.01)], side @ Move((-wide / 2 + 0.36 + k * (wide - 0.72) / 6, -0.3, 3.3)) @ spin(90, "X"), 10, smooth=False)
            kit.box(self.wall, (wide + 0.1, 0.3, 0.3), side @ Move((0, 0.1, h)), 1.06)
            for s in (-1, 1):
                for n, z in ((3, 0.18), (2, 0.29), (1, 0.4)):
                    kit.box(self.trim, (0.2 * n, 0.3, 0.12), side @ Move((s * (wide / 2 - 0.1 * n + 0.05), 0.1, h + z - 0.03)), kit.shade(0.96, 1.06))
            kit.box(self.trim, (0.7, 0.3, 0.12), side @ Move((0, 0.1, h + 0.2)))
            if turn == 0:
                self.entry(kit, side @ Move((-1.05, 0, 0)))
                self.lattice(kit, side @ Move((1.05, 0, 1.75)), 1.0, 0.9)
            elif turn == 180:
                self.lattice(kit, side @ Move((0, 0, 2.05)), 0.9, 0.7)
            else:
                self.lattice(kit, side @ Move((0.75, 0, 2.05)), 0.8, 0.75)
                figure_at = side @ Move((-0.75, 0, 1.0))
                sign(kit, "eye" if turn == 90 else "ankh", 0, 0.95, 1.05, figure_at, self.door, 0.04)
        kit.box("papyrus", (w - 0.4, d - 0.4, 0.04), Move((0, 0, h + 0.0)), 0.92)
        for k in range(9):
            kit.box(("ochre", "papyrus", self.door)[k % 3], (1.9, 0.19, 0.05), Move((-0.6, -0.8 + 0.2 * k, h + 0.03)), kit.shade(0.9, 1.1))
        for x, y in ((1.3, 1.2), (0.95, 1.4), (1.4, -1.2)):
            kit.lathe("clay", [(0.14, 0), (0.24, 0.1), (0.16, 0.24), (0.19, 0.28)], Move((x, y, h)), 14)
            kit.lathe("dark", [(0.14, 0.285), (0.02, 0.286)], Move((x, y, h)), 12)

    def entry(self, kit, at):
        for paint, half, top, out in (("ochre", 0.74, 2.2, 0.08), (self.trim, 0.62, 2.08, 0.1), ("ink", 0.52, 1.98, 0.11)):
            shape(kit, paint, [(-half, 0), (half, 0), (half * 0.94, top), (-half * 0.94, top)], at, out)
        for k in range(4):
            kit.box(self.door, (0.225, 0.08, 1.9), at @ Move(((k - 1.5) * 0.235, -0.13, 0.98)), kit.shade(0.9, 1.12))
        for z in (0.4, 1.55):
            kit.box("gold", (0.94, 0.04, 0.1), at @ Move((0, -0.18, z)))
        sign(kit, "eye", 0, 1.05, 0.62, at @ Move((0, -0.17, 0)), "gold", 0.03)
        kit.box("limestone", (1.5, 0.5, 0.12), at @ Move((0, -0.2, 0.06)))
        for k in range(5):
            kit.box((self.door, "plaster", "ochre", "plaster", self.door)[k], (0.3, 0.2, 0.22), at @ Move(((k - 2) * 0.31, -0.08, 2.32)), kit.shade(0.95, 1.1))

    def lattice(self, kit, at, w, h):
        kit.box("glass", (w, 0.06, h), at @ Move((0, -0.01, 0)))
        n = round(w / 0.24)
        for k in range(n + 1):
            kit.box("cedar", (0.07, 0.12, h), at @ Move((-w / 2 + k * w / n, -0.04, 0)))
        for k in (-1, 1):
            kit.box("ochre", (w + 0.3, 0.18, 0.13), at @ Move((0, -0.05, k * (h / 2 + 0.05))))
            kit.box("ochre", (0.13, 0.18, h + 0.2), at @ Move((k * (w / 2 + 0.05), -0.05, 0)))
        kit.box("cedar", (w, 0.12, 0.07), at @ Move((0, -0.04, 0)))


class WhiteHouse(House):
    kind, wall, foot, door, trim = "whitehouse", "plaster", "sandstone", "turquoise", "rose"


class Stall(T.Piece):
    """Hori's: a striped awning before a screen on which every picture hangs twice. It stands with its back to a wall."""

    kind = "stall"
    wide, deep, high, low = 3.3, 2.1, 2.75, 2.1

    def things(self):
        w, d = self.wide, self.deep
        t = self.thing()
        t.face("screen", (-w / 2, d / 2, self.high), (w, 0, 0), (0, 0, -self.high), 2, (0.4, 0.3), True)
        t.face("cloth", (-w / 2 - 0.15, d / 2 + 0.1, self.high + 0.04), (w + 0.3, 0, 0), (0, -d - 0.35, self.low - self.high), 2, (0.2, 0.12), True)
        t.face("frame", (-w / 2 - 0.15, -d / 2 - 0.2, self.low + 0.06), (w + 0.3, 0, 0), (0, 0, -self.low - 0.06), 2, (0.15, 0.3), True)
        return [t]

    def solids(self):
        at = T.turned(self.x, self.y, self.turn)
        back = (*at((0, self.deep / 2, 0))[:2], self.turn, self.wide, 0.3, self.high)
        return [back, *[(*at((s * self.wide / 2, -self.deep / 2 - 0.05, 0))[:2], self.turn, 0.2, 0.2, self.low) for s in (-1, 1)]]

    def model(self, kit):
        w, d = self.wide, self.deep
        back = Move((0, d / 2, 0))
        for k in range(14):
            kit.box("plank", (w / 14 - 0.015, 0.08, self.high - 0.05), back @ Move((-w / 2 + (k + 0.5) * w / 14, 0.06, self.high / 2)), kit.shade(0.8, 1.05))
        for s, done in ((-1, True), (1, False)):
            sheet = back @ Move((s * 0.78, 0, 1.08))
            shape(kit, "cedar", [(-0.7, -0.08), (0.7, -0.08), (0.7, 1.4), (-0.7, 1.4)], sheet, 0.06)
            shape(kit, "papyrus" if done else "cotton", [(-0.63, 0), (0.63, 0), (0.63, 1.32), (-0.63, 1.32)], sheet, 0.08)
            if not done:
                for k in range(1, 7):
                    bar(kit, "ochre", (-0.63, 0.19 * k), (0.63, 0.19 * k), 0.018, sheet, 0.085)
                    bar(kit, "ochre", (-0.63 + 0.18 * k, 0), (-0.63 + 0.18 * k, 1.32), 0.018, sheet, 0.085)
            figure(kit, sheet @ Move((-0.16, -0.05, 0.1)), 1.04, "ibis" if done else "star", "cotton" if done else "turquoise")
            sign(kit, "scroll", 0.42, 0.24, 0.3, sheet @ Move((0, -0.05, 0)), "lapis", 0.04)
        kit.box("cedar", (w, 0.42, 0.09), back @ Move((0, -0.2, 0.86)))
        for k in range(9):
            paint = ("ochre", "lapis", "gold", "turquoise", "clay", "pink", "plaster", "violet", "leaf")[k]
            at = back @ Move((-w / 2 + 0.25 + k * (w - 0.5) / 8, -0.22, 0.9))
            kit.lathe("clay", [(0.11, 0), (0.14, 0.1), (0.13, 0.2)], at, 12)
            kit.lathe(paint, [(0.12, 0.2), (0.12, 0.25)], at, 12)
        run = math.hypot(d + 0.35, self.high - self.low)
        cloth = Move((-w / 2 - 0.15, d / 2 + 0.1, self.high + 0.04)) @ spin(math.degrees(math.atan2(self.high - self.low, d + 0.35)), "X")
        n = 9
        for k in range(n):
            kit.box("cotton" if k % 2 else "ochre", ((w + 0.3) / n, run, 0.05), cloth @ Move(((k + 0.5) * (w + 0.3) / n, -run / 2, 0)), 1.02)
            at = Move((-w / 2 - 0.15 + (k + 0.5) * (w + 0.3) / n, -d / 2 - 0.23, self.low + 0.05))
            half = (w + 0.3) / n / 2
            shape(kit, "cotton" if k % 2 else "ochre", [(-half, 0), (-half, -0.2), (-half * 0.6, -0.31), (0, -0.35), (half * 0.6, -0.31), (half, -0.2), (half, 0)], at, 0.03)
        for s in (-1, 1):
            kit.rod("lapis", (s * w / 2, -d / 2 - 0.08, 0), (s * w / 2, -d / 2 - 0.08, self.low), 0.075, 0.075)
            for z in (0.12, 1.2):
                kit.lathe("gold", [(0.1, 0), (0.1, 0.14)], Move((s * w / 2, -d / 2 - 0.08, z)), 10)


# No light falls on the floor under a model, so a sprite's foot is narrow or its picture of the floor shows a black disc.


def date_palm(kit):
    palm(kit, 4.75, 17)


def papyrus_reeds(kit):
    for k in range(17):
        a, r = k * 2.4, 0.09 * math.sqrt(k)
        x, y, tall = r * math.cos(a), r * math.sin(a), kit.rng.uniform(1.25, 1.95) - 0.8 * r
        lean = (x * 2.0, y * 2.0, tall)
        kit.rod("reed", (x, y, 0), lean, 0.03, 0.022, sides=6, tint=kit.shade(0.85, 1.1))
        for n in range(11):
            b, up = 2 * math.pi * n / 11, kit.rng.uniform(0.35, 1.0)
            kit.rod("blade", lean, (lean[0] + 0.24 * math.cos(b), lean[1] + 0.24 * math.sin(b), lean[2] + 0.2 * up), 0.016, 0.024, sides=4, tint=kit.shade(0.9, 1.25))


def lotus(kit):
    for ring, (n, r, up, paint) in enumerate(((9, 0.27, 28, "pink"), (7, 0.2, 52, "lotus"), (5, 0.13, 74, "cotton"))):
        for k in range(n):
            kit.ball(paint, 0.17, Move((0, 0, 0.12)) @ spin(360 * (k + ring / 2) / n) @ spin(-up, "Y") @ Move((r * 0.75, 0, 0)), (1.0, 0.42, 0.22), rings=6, sides=8, tint=kit.shade(0.95, 1.1))
    kit.ball("gold", 0.08, Move((0, 0, 0.26)), rings=6, sides=8)


def brazier(kit):
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.5
        kit.rod("bronze", (0.34 * math.cos(a), 0.34 * math.sin(a), 0), (0.1 * math.cos(a), 0.1 * math.sin(a), 0.98), 0.045, 0.04)
        kit.ball("gold", 0.075, Move((0.34 * math.cos(a), 0.34 * math.sin(a), 0.05)), rings=5, sides=8)
    kit.lathe("gold", [(0.2, 0.42), (0.2, 0.48)], sides=16)
    kit.lathe("bronze", [(0.1, 0.9), (0.3, 1.0), (0.43, 1.2), (0.45, 1.3)], sides=20)
    kit.lathe("gold", [(0.47, 1.24), (0.47, 1.32)], sides=20)
    kit.ball("dark", 0.38, Move((0, 0, 1.28)), (1, 1, 0.35), 0.1, 3, 8, 12)
    for k in range(9):
        kit.ball("ember", 0.09, spin(40 * k) @ Move((0.28 - 0.08 * (k % 2), 0, 1.36)), rings=5, sides=7)
    for k in range(7):
        kit.lathe("lamp", [(0.02, 0), (0.075, 0.07), (0.06, 0.18), (0.004, 0.34 + 0.05 * (k % 3))], spin(51.4 * k + 20) @ Move((0.27, 0, 1.36)), 8)
    for k, (r, tall) in enumerate(((0.0, 0.92), (0.15, 0.62), (0.17, 0.74), (0.15, 0.56), (0.18, 0.66), (0.15, 0.7))):
        kit.lathe("ember", [(0.03, 0), (0.15 * tall, 0.16 * tall), (0.13 * tall, 0.42 * tall), (0.05 * tall, 0.78 * tall), (0.005, tall)], spin(72 * k) @ Move((r, 0, 1.34)) @ spin(9 if r else 0, "Y"), 9)


def flag(kit):
    kit.lathe("ochre", [(0.085, 0), (0.06, 2.55)], sides=10)
    kit.ball("gold", 0.14, Move((0, 0, 2.62)), rings=7, sides=10)
    kit.lathe("gold", [(0.12, 0.7), (0.12, 0.84)], sides=10)
    for k in range(8):
        a, b = k / 8, (k + 1) / 8
        wave = lambda q: 0.12 * math.sin(q * 6.5)
        for n, paint in enumerate(("lapis", "gold", "ochre")):
            high = lambda q, m: 2.42 - 0.13 * q - (0.92 - 0.42 * q) * m / 3
            pts = [(0.05 + 1.3 * a, wave(a), high(a, n)), (0.05 + 1.3 * b, wave(b), high(b, n)), (0.05 + 1.3 * b, wave(b), high(b, n + 1)), (0.05 + 1.3 * a, wave(a), high(a, n + 1))]
            kit.add(paint, pts, [(0, 1, 2, 3)], None, 1.0 + 0.6 * wave(a + 0.1))


def oil_jars(kit):
    """Five of Setna's ten."""
    for k in range(5):
        a = 2 * math.pi * k / 4
        x, y = (0, 0) if k == 4 else (0.5 * math.cos(a + 0.4), 0.5 * math.sin(a + 0.4))
        at = Move((x, y, 0.0)) @ Matrix.Scale(1.18 if k == 4 else 0.92 + 0.05 * (k % 3), 4)
        kit.lathe("clay", [(0.13, 0), (0.28, 0.3), (0.31, 0.58), (0.24, 0.84), (0.12, 0.98), (0.12, 1.1)], at, 18, tint=kit.shade(0.85, 1.1))
        kit.lathe("ink", [(0.31, 0.52), (0.317, 0.6), (0.297, 0.68)], at, 18, caps=False)
        kit.lathe("ochre", [(0.17, 1.06), (0.16, 1.16), (0.06, 1.2)], at, 14)
        for s in (-1, 1):
            kit.rod("clay", (s * 0.12, 0, 1.0), (s * 0.27, 0, 0.92), 0.035, 0.035, at)
            kit.rod("clay", (s * 0.27, 0, 0.93), (s * 0.25, 0, 0.76), 0.035, 0.035, at)


def jar(kit):
    kit.lathe("plaster", [(0.2, 0), (0.36, 0.28), (0.38, 0.52), (0.26, 0.84), (0.25, 0.92)], sides=20)
    kit.lathe("lapis", [(0.383, 0.4), (0.39, 0.5), (0.36, 0.6)], sides=20, caps=False)
    kit.lathe("gold", [(0.36, 0.6), (0.34, 0.66)], sides=20, caps=False)
    kit.lathe("ochre", [(0.32, 0.18), (0.355, 0.26)], sides=20, caps=False)
    for k, (x, y, tall) in enumerate(((0, 0, 1.5), (0.12, 0.06, 1.36), (-0.12, 0.05, 1.42), (0.02, -0.12, 1.3), (-0.06, 0.14, 1.24))):
        kit.rod("papyrus", (x * 0.5, y * 0.5, 0.5), (x * 1.5, y * 1.5, tall), 0.075, 0.075, sides=12, tint=kit.shade(0.9, 1.1))
        kit.rod("ochre", (x * 1.18, y * 1.18, tall - 0.24), (x * 1.26, y * 1.26, tall - 0.16), 0.083, 0.083, sides=12)


def paint_pots(kit):
    kit.lathe("cedar", [(0.12, 0), (0.12, 0.5)], sides=12)
    kit.lathe("cedar", [(0.16, 0), (0.42, 0.08), (0.34, 0.14)], sides=18)
    kit.lathe("plank", [(0.62, 0.5), (0.62, 0.6)], sides=24, smooth=False)
    for k, paint in enumerate(("ochre", "lapis", "gold", "turquoise", "pink", "leaf")):
        at = spin(60 * k) @ Move((0.42, 0, 0.6))
        kit.lathe("clay", [(0.11, 0), (0.15, 0.1), (0.14, 0.21)], at, 14)
        kit.lathe(paint, [(0.125, 0.21), (0.125, 0.25), (0.03, 0.27)], at, 14)
    kit.lathe("plaster", [(0.13, 0.6), (0.17, 0.76), (0.12, 0.96)], sides=14)
    for k in range(5):
        a = 72 * k
        kit.rod("reed", (0, 0, 0.7), (0.2 * math.cos(math.radians(a)), 0.2 * math.sin(math.radians(a)), 1.28), 0.018, 0.018, sides=6)
        kit.ball(("ochre", "lapis", "gold", "turquoise", "ink")[k], 0.05, Move((0.21 * math.cos(math.radians(a)), 0.21 * math.sin(math.radians(a)), 1.31)), (1, 1, 1.5), rings=5, sides=7)


def column(kit):
    """A papyrus column: bound stems and an open flower, with a sun on it."""
    kit.lathe("limestone", [(0.24, 0), (0.46, 0.09), (0.46, 0.18), (0.38, 0.22)], sides=24)
    kit.lathe("plaster", [(0.24, 0.2), (0.31, 0.45), (0.3, 1.0), (0.24, 2.75)], sides=24)
    for k in range(12):
        shape(kit, "turquoise" if k % 2 else "lapis", [(-0.075, 0.2), (0.075, 0.2), (0.0, 0.92)], spin(30 * k) @ Move((0, -0.3, 0)), 0.02)
    for z, paint in ((1.15, "ochre"), (1.27, "gold"), (1.39, "lapis"), (2.3, "ochre"), (2.42, "gold"), (2.54, "lapis"), (2.66, "gold")):
        r = 0.3 - 0.06 * (z - 1) / 1.75 + 0.02
        kit.lathe(paint, [(r, z), (r, z + 0.12)], sides=24)
    for k in range(8):
        sign(kit, SIGNS[k], 0, 1.88, 0.24, spin(45 * k) @ Move((0, -0.272, 0)), "ochre", 0.02)
    kit.lathe("turquoise", [(0.24, 2.76), (0.29, 2.95), (0.42, 3.15), (0.56, 3.27), (0.56, 3.33)], sides=24)
    for k in range(12):
        shape(kit, "plaster" if k % 2 else "gold", [(-0.03, 0), (0.03, 0), (0.09, 0.46), (0, 0.52), (-0.09, 0.46)], spin(30 * k) @ Move((0, -0.27, 2.78)) @ spin(26, "X"), 0.03)
    kit.lathe("limestone", [(0.3, 3.33), (0.3, 3.45)], sides=20)
    kit.ball("gold", 0.3, Move((0, 0, 3.7)), rings=12, sides=20)


def oleander(kit):
    kit.lathe("bark", [(0.12, 0), (0.08, 0.5)], sides=8)
    for x, y, z, r, seed in ((0, 0, 0.75, 0.62, 5), (0.48, 0.1, 0.5, 0.42, 6), (-0.46, -0.1, 0.48, 0.42, 7), (0.05, -0.45, 0.45, 0.4, 8), (-0.05, 0.45, 0.45, 0.4, 9)):
        kit.crown(Move((x, y, z)), r, seed, 0.92, "leaf", 60)
    for k in range(46):
        z = 1 - 1.25 * (k + 0.5) / 46
        a, s = k * 2.4, math.sqrt(1 - z * z)
        kit.ball("pink" if k % 4 else "cotton", 0.085, Move((0.78 * s * math.cos(a), 0.78 * s * math.sin(a), 0.7 + 0.66 * z)), (1, 1, 0.8), rings=5, sides=7, tint=kit.shade(0.95, 1.1))


def sycamore(kit):
    """A round fig tree, for its shade."""
    kit.lathe("bark", [(0.42, 0), (0.25, 0.4), (0.21, 1.9)], sides=10)
    for k in range(4):
        a = 90 * k + 20
        kit.rod("bark", (0, 0, 1.5), (0.7 * math.cos(math.radians(a)), 0.7 * math.sin(math.radians(a)), 2.3), 0.12, 0.07)
    for x, y, z, r, seed in ((0, 0, 3.1, 1.25, 11), (0.85, 0.3, 2.6, 0.85, 12), (-0.8, -0.3, 2.65, 0.88, 13), (0.2, -0.85, 2.6, 0.8, 14), (-0.2, 0.85, 2.6, 0.8, 15)):
        kit.crown(Move((x, y, z)), r, seed, 0.86, "leaf2", 90)
    for k in range(34):
        z = 0.75 - 1.4 * (k + 0.5) / 34
        a, s = k * 2.4, math.sqrt(1 - z * z)
        kit.ball("ochre", 0.095, Move((1.62 * s * math.cos(a), 1.62 * s * math.sin(a), 2.72 + 1.05 * z)), rings=6, sides=8, tint=kit.shade(0.9, 1.1))


def basket(kit):
    """Figs, dates and melons, in a heap."""
    for n, (r0, r1) in enumerate(((0.2, 0.42), (0.42, 0.5), (0.5, 0.54), (0.54, 0.55))):
        kit.lathe("papyrus" if n % 2 == 0 else "cedar", [(r0, 0.1 * n), (r1, 0.1 * (n + 1))], sides=24)
    kit.lathe("papyrus", [(0.58, 0.38), (0.58, 0.46), (0.48, 0.46)], sides=24)
    for n in range(46):
        a, q = n * 2.4, 0.074 * math.sqrt(n)
        paint, r = (("ochre", 0.1), ("leaf2", 0.125), ("bark", 0.09))[n % 3]
        kit.ball(paint, r, Move((q * math.cos(a), q * math.sin(a), 0.72 - 1.1 * q * q)), rings=6, sides=9, tint=kit.shade(0.88, 1.15))


def near_path(x, y, paths):
    """How far a place is from the nearest path, in widths of it."""
    best = math.inf
    for (ax, ay), (bx, by), half in paths:
        t = min(max(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0), 1)
        best = min(best, math.hypot(x - ax - t * (bx - ax), y - ay - t * (by - ay)) / half)
    return best


def in_pond(x, y, more=0.0):
    return math.hypot((x - POND[0]) / (POND_WIDE + more), (y - POND[1]) / (POND_DEEP + more)) < 1


def ground(kit):
    rng = kit.rng
    x0, y0, x1, y1 = COURT
    edge = T.FLOOR + 0.6
    kit.add("sand", [(-edge, -edge, 0), (edge, -edge, 0), (edge, edge, 0), (-edge, edge, 0)], [(0, 1, 2, 3)])
    dunes(kit, edge)
    paths = [((x0, -3.0), (-8.6, -2.8), 0.9), ((-4.5, y0), (-7.4, -8.2), 0.9), ((x1, -3.2), (12.0, -3.4), 0.9), ((x1, 7.4), (10.4, 7.6), 0.9), ((1.0, -9.8), (3.0, -9.4), 0.6)]
    way = lambda x, y: abs(x) < 1.35 and y < 11.6
    court = lambda x, y: x0 < x < x1 and y0 < y < y1
    rosette = (0.0, 5.6)
    for a, b in ((x0 + 0.82, -1.46), (1.46, x1 - 0.82)):
        pave(kit, a, y0 + 0.82, b, y1 - 0.82)
    K.flagstones(kit, lambda x, y: near_path(x, y, paths) < 1 and not court(x, y), (-10, -10, 13, 9), "court", "sand", (0.55, 1.1), (0.5, 0.8), 0.7, (0.84, 1.08))
    # The processional way: broad worn slabs between two painted kerbs.
    y = -edge
    while y < 11.5:
        d = rng.uniform(0.8, 1.15)
        if abs(y + d / 2 - rosette[1]) > 2.35:
            worn = 0.94 + 0.1 * rng.random()
            kit.box("joint", (2.5, d, 0.012), Move((0, y + d / 2, 0.006)))
            split = rng.choice((0, 0, -0.35, 0.4))
            for a, b in (((-1.22, 1.22),) if not split else ((-1.22, split), (split, 1.22))):
                K.flag(kit, "way", (a + b) / 2, y + d / 2, b - a - 0.05, d - 0.06, (0.86 * worn, 1.04 * worn))
        for s in (-1, 1):
            if abs(y + d / 2 - rosette[1]) > 2.2:
                for k in range(3):
                    kit.box(("lapis", "gold", "ochre")[k], (0.17, d / 3 - 0.03, 0.05), Move((s * 1.36, y + (k + 0.5) * d / 3, 0.035)), kit.shade(0.9, 1.1))
        y += d
    # The court's border, as on a rug: a line of ochre, triangles of lapis and turquoise, and a line of gold.
    inner = lambda s: (x0 + s, y0 + s, x1 - s, y1 - s)
    for s, wide, paint, high in ((0.08, 0.16, "ochre", 0.062), (0.41, 0.5, "plaster", 0.058), (0.74, 0.14, "gold", 0.062)):
        a, b, c, d = inner(s)
        for p, q in (((a, b), (c, b)), ((c, b), (c, d)), ((c, d), (a, d)), ((a, d), (a, b))):
            long = math.dist(p, q) + wide
            n = round(long / 0.62)
            turn = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
            at = Move((*p, 0)) @ spin(turn)
            for k in range(n):
                u = -wide / 2 + (k + 0.5) * long / n
                where = at @ Move((u, 0, high / 2))
                if abs(where.translation.x) < 1.5:
                    continue
                kit.box(paint, (long / n - 0.025, wide - 0.03, high), where, kit.shade(0.92, 1.08))
                if paint == "plaster":
                    half = long / n / 2 - 0.05
                    tone = "lapis" if k % 2 else "turquoise"
                    kit.add(tone, [(u - half, -0.2, high + 0.006), (u + half, -0.2, high + 0.006), (u, 0.2, high + 0.006)], [(0, 1, 2)], at, kit.shade(0.92, 1.12))
    flower(kit, *rosette)
    kit.lathe("joint", [(2.8, 0.0), (2.8, 0.052)], Move((*OBELISK, 0)), 48, smooth=False)
    K.ring_of_flags(kit, *OBELISK, [(0.9, 1.95, 12), (1.95, 2.2, 28), (2.2, 2.75, 22)], ("court", "ochre", "court"))
    pond(kit)
    scatter(kit, lambda x, y: court(x, y) or way(x, y) or in_pond(x, y, 0.7) or near_path(x, y, paths) < 1.1 or built(x, y, 0) or min(math.dist((x, y), tip) for tip in (EVENING_TIP, MORNING_TIP)) < 1.1)


def pave(kit, x0, y0, x1, y1):
    """Rows of flags that fill a rectangle to its edges."""
    rng = kit.rng
    kit.box("joint", (x1 - x0 + 0.1, y1 - y0 + 0.1, 0.012), Move(((x0 + x1) / 2, (y0 + y1) / 2, 0.006)))
    rows = round((y1 - y0) / 0.95)
    deep = (y1 - y0) / rows
    for j in range(rows):
        x = x0
        while x < x1 - 0.01:
            wide = rng.uniform(0.85, 1.6)
            wide = x1 - x if x1 - x - wide < 0.7 else wide
            K.flag(kit, "court", x + wide / 2, y0 + (j + 0.5) * deep, wide - 0.06, deep - 0.06, (0.86, 1.08))
            x += wide


def flower(kit, x, y):
    """A lotus seen from above, laid in coloured stone where the way meets the gate."""
    kit.lathe("joint", [(2.3, 0.0), (2.3, 0.052)], Move((x, y, 0)), 48, smooth=False)
    K.ring_of_flags(kit, x, y, [(2.02, 2.27, 40)], ("gold",))
    K.ring_of_flags(kit, x, y, [(1.8, 2.02, 32)], ("ochre",))
    for n, r0, r1, wide, paint, z, half in ((16, 0.5, 1.76, 0.33, "plaster", 0.056, 0.0), (8, 0.4, 1.7, 0.36, "lapis", 0.06, 0.5), (8, 0.36, 1.35, 0.3, "turquoise", 0.064, 0.0), (8, 0.3, 0.95, 0.2, "pink", 0.068, 0.5)):
        for k in range(n):
            at = Move((x, y, 0)) @ spin(360 * (k + half) / n)
            pts = [(0.02, r0), (wide * 0.8, r0 + (r1 - r0) * 0.45), (wide * 0.6, r0 + (r1 - r0) * 0.78), (0, r1), (-wide * 0.6, r0 + (r1 - r0) * 0.78), (-wide * 0.8, r0 + (r1 - r0) * 0.45)]
            kit.add(paint, [(a, b, z) for a, b in pts], [tuple(range(5, -1, -1))], at, kit.shade(0.92, 1.1))
    kit.lathe("gold", [(0.42, 0.0), (0.42, 0.075)], Move((x, y, 0)), 28, smooth=False)


def dunes(kit, edge):
    """Swells of sand outside the court, low enough for a flat floor, each with a pale crest and a shaded lee."""
    rng = kit.rng
    for k in range(34):
        a = 2 * math.pi * k / 34 + rng.uniform(-0.08, 0.08)
        r = rng.uniform(16.4, 24)
        x, y, long, wide = r * math.cos(a), r * math.sin(a), rng.uniform(3, 5.5), rng.uniform(1.0, 1.8)
        if abs(x) < 4.5 and y < 0 or max(abs(x), abs(y)) > 17.8 or built(x, y, 3.0):
            continue
        turn = 20 + 14 * math.sin(3 * a) + rng.uniform(-8, 8)
        at = K.spot(x, y, turn)
        n, rows = 14, 5
        verts = []
        for i in range(n + 1):
            u = i / n * 2 - 1
            full = 1 - u * u
            bend = 0.5 * u * u * wide
            for j in range(rows):
                v = j / (rows - 1)
                verts.append((u * long / 2, bend + (v - 0.35) * wide * full, 0.004 + 0.13 * full * (v / 0.65 if v < 0.65 else (1 - v) / 0.35)))
        faces = [(i * rows + j, (i + 1) * rows + j, (i + 1) * rows + j + 1, i * rows + j + 1) for i in range(n) for j in range(rows - 1)]
        kit.add("sand", verts, faces, at, (1.05, 1.03, 0.98), True)


def pond(kit):
    x, y = POND
    ring = lambda more, z, n=48: [(x + (POND_WIDE + more) * math.cos(2 * math.pi * k / n), y + (POND_DEEP + more) * math.sin(2 * math.pi * k / n), z) for k in range(n)]
    kit.add("grass", ring(0.75, 0.012), [tuple(range(48))])
    kit.add("mortar", ring(0.32, 0.02), [tuple(range(48))])
    kit.add("shallows", ring(0.0, 0.03), [tuple(range(48))])
    kit.add("deepwater", ring(-0.45, 0.034), [tuple(range(48))])
    for k in range(30):
        a = 2 * math.pi * (k + 0.5) / 30
        turn = math.degrees(math.atan2(POND_DEEP * math.cos(a), -POND_WIDE * math.sin(a)))
        kit.box("limestone" if k % 5 else "lapis", (0.41, 0.34, 0.12), Move((x + (POND_WIDE + 0.15) * math.cos(a), y + (POND_DEEP + 0.15) * math.sin(a), 0.05)) @ spin(turn), kit.shade(0.9, 1.1))
    rng = kit.rng
    for r, n in ((0.9, 3), (1.35, 4)):
        for k in range(n):
            a = 2 * math.pi * k / n + r
            pts = oval(x + 0.6 * r * math.cos(a), y + 0.45 * r * math.sin(a), 0.3, 0.12, 0, 300, 12)
            for p, q in zip(pts[:-1], pts[1:]):
                kit.rod("foam", (*p, 0.036), (*q, 0.036), 0.015, 0.015, sides=4)
    for px, py, size in LOTUSES:
        for k in range(3):
            at = Move((px, py, 0.05 + 0.002 * k)) @ spin(120 * k + 40 * size) @ Move((0.27 * size, 0, 0))
            kit.add("leaf" if k else "leaf2", [(0.33 * size * math.cos(t), 0.33 * size * math.sin(t), 0) for t in (2 * math.pi * n / 16 for n in range(16))], [tuple(range(16))], at, kit.shade(0.9, 1.1))
    for k in range(15):
        a, q = k * 2.4, 0.92 - 0.3 * rng.random()
        px, py, r = x + POND_WIDE * q * math.cos(a), y + POND_DEEP * q * math.sin(a), rng.uniform(0.16, 0.27)
        kit.add("leaf" if k % 2 else "leaf2", [(px, py, 0.05)] + [(px + r * math.cos(t), py + r * math.sin(t), 0.05) for t in (a + 0.3 + 5.7 * n / 14 for n in range(15))], [tuple(range(16))], None, kit.shade(0.85, 1.1))
        if k % 4 == 0:
            for n in range(6):
                kit.ball("pink", 0.09, Move((px + 0.08 * math.cos(n * 1.05), py + 0.08 * math.sin(n * 1.05), 0.09)), (1, 1, 0.6), rings=5, sides=7)
            kit.ball("gold", 0.05, Move((px, py, 0.14)), rings=5, sides=7)


def built(x, y, room):
    return any(math.hypot(x - a, y - b) < r + room for a, b, r in [(*spot[:2], 3.1) for spot in HOUSES] + [(-11.0, -3.5, 1.6), (-13.6, -4.4, 1.9)])


def scatter(kit, taken):
    rng = kit.rng
    for _ in range(620):
        x, y = rng.uniform(-19, 19), rng.uniform(-19, 19)
        if taken(x, y):
            continue
        what = rng.random()
        if what < 0.55:
            kit.ball(rng.choice(("limestone", "sandstone", "granite", "clay")), rng.uniform(0.05, 0.13), Move((x, y, 0.02)), (1.25, 1, 0.55), rings=4, sides=7, tint=kit.shade(0.85, 1.1))
        else:
            tuft(kit, x, y, 6, 0.24)
    for k in range(120):
        a = 2 * math.pi * rng.random()
        q = rng.uniform(1.18, 1.36)
        tuft(kit, POND[0] + POND_WIDE * q * math.cos(a), POND[1] + POND_DEEP * q * math.sin(a), 6, 0.26)


def tuft(kit, x, y, n, long):
    for _ in range(n):
        b = kit.rng.uniform(0, 6.3)
        kit.add("blade", [(x - 0.03 * math.sin(b), y + 0.03 * math.cos(b), 0.0), (x + 0.03 * math.sin(b), y - 0.03 * math.cos(b), 0.0), (x + long * math.cos(b), y + long * math.sin(b), 0.2)], [(0, 1, 2)], None, kit.shade(0.75, 1.15))


def far():
    """The Nile from south round to the north-west with fields, palms and pyramids beyond it, and cliffs behind the House."""
    rng = random.Random(8)
    way = lambda deg: (math.sin(math.radians(deg)), math.cos(math.radians(deg)))
    at = lambda deg, r, z=0.0: Move((way(deg)[0] * r, way(deg)[1] * r, z))
    # The land rises a little with distance, or the river would be a line: the eye is only two metres up.
    level = lambda r: -0.15 + max(r - 40, 0) * 0.0125
    river = lambda deg: math.cos(math.radians(deg - 246)) > math.cos(math.radians(88))
    near = lambda deg: 42 + 10 * math.sin(math.radians(3 * deg)) + 60 * max(0, abs((deg - 246 + 180) % 360 - 180) - 62) / 26
    beyond = lambda deg: 215 + 18 * math.sin(math.radians(4 * deg))
    kit = K.Kit("land")
    for j in range(72):
        r0, r1 = 20 * 1.055 ** j, 20 * 1.055 ** (j + 1)
        for k in range(180):
            mid, r = (k + 0.5) * 2, (r0 + r1) / 2
            wet = river(mid) and near(mid) < r < beyond(mid)
            field = river(mid) and beyond(mid) <= r < beyond(mid) + 190
            if wet:
                paint, tone = "openwater", (0.92 + rng.uniform(-0.07, 0.07) + 0.12 * (r / 215))
            elif field:
                paint, tone = ("grass", "leaf2", "sand")[int(mid / 5 + j / 2) % 3], rng.uniform(0.85, 1.05)
            elif river(mid) and near(mid) - 7 < r <= near(mid):
                paint, tone = "grass", rng.uniform(0.85, 1.05)
            else:
                paint, tone = "sand", 1 + 0.05 * math.sin(j * 1.7 + 3 * math.sin(k / 9)) + rng.uniform(-0.015, 0.015)
            corners = [(r0, 2 * k), (r1, 2 * k), (r1, 2 * k + 2), (r0, 2 * k + 2)]
            kit.add(paint, [(way(a)[0] * r, way(a)[1] * r, level(r)) for r, a in corners], [(3, 2, 1, 0)], None, tone)
    for k in range(70):
        deg = 246 + rng.uniform(-84, 84)
        r = near(deg) - rng.uniform(1, 6)
        for n in range(12):
            kit.rod("reed", (at(deg, r) @ Move((rng.uniform(-0.9, 0.9), rng.uniform(-0.9, 0.9), -0.4))).translation, (at(deg, r) @ Move((rng.uniform(-1.2, 1.2), rng.uniform(-1.2, 1.2), rng.uniform(0.7, 1.9)))).translation, 0.05, 0.13, sides=5, tint=kit.shade(0.8, 1.15))
    kit.finish()
    kit = K.Kit("pyramids")
    for deg, r, half, high in ((262, 620, 150, 190), (289, 760, 124, 158), (236, 700, 78, 100)):
        pyramid(kit, at(deg, r, level(r) - 2) @ spin(-deg + 38), half, high)
    kit.finish()
    kit = K.Kit("banks")
    for k in range(64):
        deg = 246 + (k - 31.5) * 2.7 + rng.uniform(-1.2, 1.2)
        r = beyond(deg) + rng.uniform(4, 40)
        if k % 5 == 4:
            hamlet(kit, at(deg, r, level(r)) @ spin(-deg), rng)
        else:
            small_palm(kit, at(deg, r, level(r) - 1), rng.uniform(13, 21), rng)
    for deg, r, tall in ((206, 95, 17), (226, 150, 23), (252, 120, 20), (277, 170, 24), (303, 110, 17), (184, 160, 22)):
        felucca(kit, at(deg, r, level(r)) @ spin(-deg + rng.choice((-14, 16))), tall)
    kit.finish()
    cliffs(at, level, rng)
    clouds(at, rng)


def pyramid(kit, at, half, high):
    rows = 15
    for j in range(rows):
        a, b, z0, z1 = half * (1 - j / rows), half * (1 - (j + 1) / rows), high * j / rows, high * (j + 1) / rows
        ring = lambda r, z: [(-r, -r, z), (r, -r, z), (r, r, z), (-r, r, z)]
        paint = "gold" if j == rows - 1 else "plaster" if j > rows - 5 else "sandstone"
        kit.add(paint, ring(a, z0) + ring(b + (a - b) * 0.25, z1) , [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], at, 0.98 + 0.05 * (j % 2))


def small_palm(kit, at, tall, rng):
    lean = rng.uniform(-0.16, 0.16) * tall
    kit.rod("bark", (0, 0, 0), (lean, 0, tall), 0.75, 0.5, at, 6)
    for k in range(11):
        a = 2 * math.pi * k / 11 + rng.uniform(-0.2, 0.2)
        x, z, up = 0.0, 0.0, rng.uniform(0.5, 1.0)
        for n in range(4):
            step, wide = tall * 0.13, tall * (0.07, 0.085, 0.06, 0.02)[n]
            nx, nz = x + step * math.cos(up), z + step * math.sin(up)
            c, s = math.cos(a), math.sin(a)
            kit.add("leaf" if k % 2 else "leaf2", [(lean + x * c - wide * s, x * s + wide * c, tall + z), (lean + nx * c, nx * s, tall + nz), (lean + x * c + wide * s, x * s - wide * c, tall + z), (lean + x * c, x * s, tall + z + wide)], [(0, 1, 3), (3, 1, 2)], at, kit.shade(0.75, 1.1))
            x, z, up = nx, nz, up - 0.55


def hamlet(kit, at, rng):
    for k in range(3):
        w, h = rng.uniform(9, 14), rng.uniform(6, 11)
        here = at @ Move(((k - 1) * 11, rng.uniform(-3, 3), 0))
        kit.box(("plaster", "ochrewall", "rose")[k], (w, 9, h), here @ Move((0, 0, h / 2)))
        kit.box("ink", (2, 1, 3.4), here @ Move((0, -4.2, 1.7)), 2.5)
        kit.box("ochre", (w + 0.6, 9.6, 0.9), here @ Move((0, 0, h)))


def felucca(kit, at, tall):
    """A boat that shows its side."""
    long = tall * 0.7
    hull = [(-long * 0.62, 0.32), (-long * 0.42, 0.02), (long * 0.42, 0.02), (long * 0.66, 0.36), (long * 0.4, 0.17), (-long * 0.4, 0.17)]
    shape(kit, "ochre", [(x, z * tall * 0.36 - 0.2) for x, z in hull], at, 0.8)
    kit.rod("bark", (0, -0.3, 0), (0, -0.3, tall * 0.72), 0.3, 0.2, at)
    pts = [(-long * 0.42, tall * 0.13), (long * 0.34, tall * 0.2), (long * 0.22, tall * 0.55), (long * 0.06, tall * 1.02), (-long * 0.2, tall * 0.62)]
    shape(kit, "sail", pts, at, 1.0)
    bar(kit, "rose", (-long * 0.31, tall * 0.4), (long * 0.27, tall * 0.4), tall * 0.075, at, 1.15)


def cliffs(at, level, rng):
    """Banded desert cliffs from north round to south-east, lower at their ends."""
    kit = K.Kit("cliffs")
    for row, (away, high, tone) in enumerate(((560, 84, 0.92), (430, 46, 1.04))):
        deg = -34.0 + 4 * row
        while deg < 152:
            fade = min(1, (deg + 40) / 34, (158 - deg) / 40)
            wide = rng.uniform(5, 9)
            tall = max(high * fade * rng.uniform(0.72, 1.1), 5)
            here = at(deg + wide / 2, away + rng.uniform(-24, 24), level(away) - 3) @ spin(-(deg + wide / 2))
            half = away * math.radians(wide) * 0.62
            z = 0.0
            for n, (share, paint) in enumerate(((0.34, "sandstone"), (0.1, "rose"), (0.26, "sandstone"), (0.08, "plaster"), (0.22, "clay"))):
                step = tall * share
                inset = n * tall * 0.05
                kit.lathe(paint, [(1.0, z), (0.975, z + step)], here @ Matrix.Diagonal((half - inset, 40 - inset, 1, 1)), 14, smooth=False, tint=tuple(tone * v for v in kit.shade(0.93, 1.05)), wave=lambda a, i, p=rng.uniform(0, 6): 1 + 0.05 * math.sin(5 * a + p) + 0.03 * math.sin(9 * a + p))
                z += step
            deg += wide * 0.86
    kit.finish()


def clouds(at, rng):
    kit = K.Kit("clouds")
    for deg, high, wide in ((14, 175, 112), (58, 268, 70), (98, 190, 122), (146, 250, 84), (196, 172, 96), (229, 285, 62), (318, 205, 118), (345, 330, 54)):
        base, along = at(deg, 820, high).translation, at(deg + 90, 1).translation
        for n in range(44):
            u = rng.uniform(-1, 1)
            full = 1 - u * u
            size = wide * (0.13 + 0.2 * full * rng.uniform(0.5, 1))
            p = base + along * u * wide * 1.15
            kit.ball("white", size, Move((p.x, p.y, p.z + size * 0.7 + 0.42 * wide * full * rng.random())), (1, 1, 0.9), 0.03, n, 10, 16)
    kit.finish()


HOURS = [
    dict(name="day", hero=(255, 250, 236), morning=(1.04, 0.95, 0.78), evening=(0, 0, 0), sky=(0.38, 0.47, 0.62), lamps=0.0, air=(0x2A8ADF, 0x6CC0EE, 0xFBE9C4)),
    dict(name="gold", hero=(255, 212, 166), morning=(0, 0, 0), evening=(1.55, 0.88, 0.36), sky=(0.36, 0.34, 0.5), lamps=0.1, air=(0x4A78C0, 0xF2A874, 0xFFD67A)),
    dict(name="dusk", hero=(206, 156, 182), morning=(0, 0, 0), evening=(0.4, 0.12, 0.11), sky=(0.24, 0.19, 0.42), lamps=0.8, air=(0x2A1E62, 0x8E4A92, 0xFF8A6A)),
    dict(name="night", hero=(112, 130, 184), morning=(0.055, 0.085, 0.16), evening=(0, 0, 0), sky=(0.045, 0.07, 0.17), lamps=1.0, air=(0x060A26, 0x122254, 0x2C4A78)),
    dict(name="last", hero=(214, 156, 130), morning=(0.07, 0.07, 0.13), evening=(0.62, 0.2, 0.05), sky=(0.15, 0.11, 0.18), lamps=1.0, air=(0x140A1E, 0x5A1E2A, 0xE8641E)),
]

LOTUSES = [(4.3, -11.3, 1.15), (3.0, -12.2, 1.0), (4.9, -12.1, 0.85), (2.4, -11.2, 0.75)]
BRAZIERS = [(-2.5, 10.3), (2.5, 10.3), (6.7, 4.9), (6.2, -4.4), (-8.6, 6.4), (-7.9, -0.9), (-8.3, -5.7), (-2.2, -9.6), (9.0, -9.9)]
COLUMNS = [(sx * 2.7, y) for y in (3.3, -5.6) for sx in (-1, 1)] + [(-2.4, -13.6), (2.4, -15.0)]
HOUSES = [(-12.0, -12.3, 136), (12.6, 9.4, -52), (14.9, -3.2, -96), (10.0, -14.4, -146)]
TOWERS = [(-3.9, 12.6), (3.9, 12.6)]
FLAGS = [(x + s * Pylon.pole, y - Pylon.foot[1] + 0.02, 1, Pylon.size[2] - 0.06) for x, y in TOWERS for s in (-1, 1)]


def world():
    pieces = [
        Obelisk(*OBELISK), *[Pylon(x, y) for x, y in TOWERS], Gate(0, 12.6), Jars(-5.6, 9.4, 14), Sphinx(-10.6, -3.4, 107.8),
        *[kind(*spot) for kind, spot in zip((House, House, WhiteHouse, WhiteHouse), HOUSES)],
        Stall(-10.2, -9.3, 136),
    ]
    sprites = [
        T.Sprite("datepalm", 4.6, 6.0, date_palm, [(11.6, -7.4), (-15.2, 3.4, 0.92), (-10.6, 10.6, 1.0), (6.2, -15.6, 0.8), (14.6, 3.4, 0.86), (-15.0, -7.6, 0.84), (-7.0, -15.4, 0.94), (9.0, 13.2, 0.95)], 28, 0.3, solid=(0.32, 4.7)),
        T.Sprite("papyrus", 2.2, 2.2, papyrus_reeds, [(5.9, -12.6), (5.3, -13.4, 0.85), (2.0, -13.4, 0.9), (6.3, -11.5, 0.75), (1.2, -12.7, 0.7)], 40, 0.35, 18),
        T.Sprite("lotus", 0.9, 0.55, lotus, [(*spot, 0.07) for spot in LOTUSES], 40, 0.1, 14),
        T.Sprite("brazier", 1.04, 2.35, brazier, BRAZIERS, 44, 0.38, solid=(0.36, 1.3), glow=(1.6, 1.7)),
        T.Sprite("flag", 2.8, 2.8, flag, FLAGS, 32),
        T.Sprite("oiljars", 1.76, 1.5, oil_jars, [(8.6, 8.2), (7.5, 9.7)], 42, 0.8, 20, solid=(0.75, 1.3)),
        T.Sprite("jar", 0.9, 1.55, jar, [(-8.8, 8.4), (-2.6, 9.4, 0.9), (10.3, 5.6), (12.2, -0.4), (6.7, -13.2, 0.9)], 42, 0.2, 18, solid=(0.4, 1.0)),
        T.Sprite("paintpots", 1.4, 1.45, paint_pots, [(-9.3, -7.4)], 44, 0.18, 18, solid=(0.6, 0.8)),
        T.Sprite("column", 1.2, 4.05, column, COLUMNS, 40, 0.26, solid=(0.4, 3.9)),
        T.Sprite("sycamore", 4.0, 4.4, sycamore, [(-13.6, 7.6), (12.9, -12.2, 0.9), (-4.0, -12.6, 0.85)], 28, 0.42, solid=(0.45, 3.6)),
        T.Sprite("basket", 1.24, 0.88, basket, [(12.1, -5.2), (10.3, 7.0, 0.95), (-7.6, -10.6), (7.9, -12.0, 0.9)], 42, 0.22, 18, solid=(0.55, 0.5)),
        T.Sprite("oleander", 2.0, 1.55, oleander, [(-10.4, 7.8), (12.0, 5.4, 0.9), (9.8, -8.6, 0.85), (-13.6, -6.9), (13.0, -7.2, 0.8), (-4.6, -9.6, 0.8), (7.2, 11.2, 0.95)], 34, 0.45, solid=(0.6, 0.9)),
    ]
    lamps = [(x, y, 2.9, 100, 0xFFA648, 0.25) for x, y in BRAZIERS]
    lamps += [(-9.6, -8.7, 1.7, 26, 0xFFC26B, 0.2), (-5.2, 7.9, 1.9, 34, 0xFFC26B, 0.3), (0, 10.6, 3.2, 60, 0xFFC26B, 0.3), (-9.4, -3.0, 0.9, 24, 0xFFB55C, 0.2)]
    return T.World(
        "house", pieces, sprites, HOURS, ground, far, lamps,
        paints=dict(
            limestone=(0xF1DDB2, 0.09, 2.2, 1), sandstone=(0xE3B274, 0.12, 2.6, 1), plaster=(0xFBEFD6, 0.06, 2.2, 1), mudbrick=(0xC4824F, 0.14, 4, 1), ochrewall=(0xF0BC72, 0.10, 1.8, 1),
            granite=(0xE39A80, 0.14, 9, 1), carved=(0x9C4B3E, 0.08, 5, 1), lapis=(0x2B5FC4, 0.12, 4, 1), turquoise=(0x27B3A6, 0.12, 4, 1), ochre=(0xD24B30, 0.11, 4, 1), clay=(0xC9693F, 0.13, 5, 1),
            cedar=(0x9A5630, 0.2, 6, 7), papyrus=(0xEBCF8C, 0.12, 6, 3), cotton=(0xFFF8E8, 0.04, 3, 1), ink=(0x1E1A2C, 0.05, 3, 1), skin=(0xB4603A, 0.05, 3, 1), honey=(0xF0AE62, 0.05, 3, 1), lion=(0xF0C070, 0.09, 2.6, 1),
            bronze=(0x9A6034, 0.12, 5, 1), reed=(0x5C9A3C, 0.14, 5, 3), lotus=(0xFFB0C8, 0.05, 5, 1),
            ember=(0xFF7A22, 0.10, 6, 1), lamp=(0xFFD23C, 0.0, 2, 1),
            sand=(0xEBBE78, 0.10, 0.9, 1), court=(0xE8CE9E, 0.09, 2, 1), joint=(0xBE9050, 0.10, 3, 1), way=(0xD99A68, 0.12, 2.2, 1),
            shallows=(0x57C8C4, 0.10, 2, 1), deepwater=(0x2A95BE, 0.12, 2, 1), foam=(0xC8F2EC, 0.02, 2, 1), openwater=(0x35A3CC, 0.06, 0.2, 1),
        ),
        grounds=[(0, 0, 10.8), (-9.4, 0, 4.4), (-7.4, -6.2, 3.2), (9.6, -3.0, 4.2), (3.4, -10.4, 3.4), (6.0, 6.0, 4.2)],
        suns=dict(morning=sun_over(MORNING_TIP), evening=sun_over(EVENING_TIP)),
    )
