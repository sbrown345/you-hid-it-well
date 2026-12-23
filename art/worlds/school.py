"""The Drowning School: an island of white stone and coral, with the sea on every side."""
import math
import random

import plan as T
from pieces import Arch, Block, palm

try:
    import kit as K
    from kit import Move, spin
except ImportError:
    pass

HALF = 60.0

# The island's parts, each a line with land on both sides of it: from, to, and how far the land reaches.
LAND = [
    (-6, 2, 9, 5, 14.5), (0, 10, 2, 12, 8.5), (0, -12, -4, -30, 9.5), (-23, -35, 15, -33, 8.0),
    (-14, 6, -34, 8, 5.6), (-43, 9, -41, 11, 12.0), (41, 28, 43, 29, 8.0), (12, -9, 20, -11, 7.0), (24, -13, 38, -17, 8.2), (30, -20, 15, -32, 4.6),
]
# Where the sea comes in: the harbour's bay, and what was dug away beside the Vault.
BAYS = [(-4, -50, 13.0), (-33.5, 17.5, 5.2), (27, -31.5, 4.2)]
# Planks over the water, and the causeway of stone to the bell tower: from, to, and half its width.
PLANKS = [(-10, -35, -10, -48, 1.6), (2.5, -35, 2.5, -45.5, 1.5), (-37.5, -0.5, -27, -31, 1.5)]
CAUSEWAY = (18, 9.5, 37, 25, 2.0)


def off(x, y, ax, ay, bx, by):
    """Metres from a line."""
    t = min(max(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0), 1)
    return math.hypot(x - ax - t * (bx - ax), y - ay - t * (by - ay))


def shore(x, y):
    """Metres to the sea, below 0 in it. The parts of the land run into each other."""
    parts = [r - off(x, y, *line) for *line, r in LAND]
    most = max(parts)
    land = most + 1.7 * math.log(sum(math.exp((p - most) / 1.7) for p in parts))
    land = min([land, *(math.hypot(x - bx, y - by) - r for bx, by, r in BAYS)])
    return land + 0.42 * math.sin(0.62 * x + 1.1 * math.sin(0.31 * y)) * math.sin(0.55 * y + 0.8) + 0.24 * math.sin(1.3 * x + 0.9 * y)


def on_deck(x, y, spare=0.0):
    return any(off(x, y, *line) < half - spare for *line, half in (*PLANKS, CAUSEWAY))


def on_land(x, y, spare=0.0):
    return shore(x, y) > spare or on_deck(x, y, spare * 0.4)


class Hut(Block):
    kind, size, columns, over = "hut", (4.0, 4.0, 2.9), 2, 0.3

    def model(self, kit):
        w, d, h = self.size
        kit.box("lime", (w, d, h), Move((0, 0, h / 2)))
        kit.around(w + 0.1, d + 0.1, 0.5, paint="coral", back="lime", course=0.25)
        for turn in range(0, 360, 90):
            side = spin(turn) @ Move((0, -d / 2, 0))
            for k in range(9):
                kit.box("lime", (0.3, 0.3, 0.3), side @ Move((-w / 2 + 0.2 + k * (w - 0.4) / 8, 0.1, h + 0.1)), kit.shade(0.95, 1.1))
            kit.box("coral", (w + 0.16, 0.16, 0.16), side @ Move((0, 0, h - 0.22)), kit.shade(0.95, 1.1))
            if turn == 0:
                kit.lathe("blue", [(0.52, 0), (0.52, 0.12)], side @ Move((0, 0.02, 1.5)) @ spin(90, "X"), 20, smooth=False)
                kit.box("blue", (1.04, 0.24, 1.5), side @ Move((0, -0.0, 0.75)))
                for s in (-1, 1):
                    kit.box("coral", (0.14, 0.2, 1.6), side @ Move((s * 0.6, -0.05, 0.8)), kit.shade())
            for s in ((-1, 1) if turn == 0 else (0,)):
                kit.lathe("glass", [(0.3, 0), (0.3, 0.1)], side @ Move((s * 1.32, 0.02, 1.75)) @ spin(90, "X"), 16, smooth=False)
                for k in range(12):
                    kit.box("coral", (0.19, 0.14, 0.12), side @ Move((s * 1.32, -0.04, 1.75)) @ spin(30 * k, "Y") @ Move((0, 0, 0.37)), kit.shade(0.9, 1.1))


class Tower(Block):
    """The bell tower. Its bell is a sprite on the roof, and the west wall holds the scratches that spell AMMU."""

    kind, size, columns, over, reach = "belltower", (3.6, 3.6, 6.2), 2, 0.5, (0.5, 0.6)

    def model(self, kit):
        w, d, h = self.size
        kit.box("lime", (w, d, h), Move((0, 0, h / 2)))
        kit.around(w + 0.36, d + 0.36, 1.0, paint="coral", back="lime", block=0.6, course=0.33, deep=0.2)
        for turn in range(0, 360, 90):
            side = spin(turn) @ Move((0, -d / 2, 0))
            for s in (-1, 1):
                for j in range(13):
                    wide = 0.6 if j % 2 else 0.4
                    kit.box("coral", (wide, 0.14, 0.37), side @ Move((s * (w / 2 - wide / 2 + 0.05), -0.03, 1.2 + j * 0.4)), kit.shade())
            kit.box("coral", (w + 0.4, 0.34, 0.26), side @ Move((0, -0.02, h - 0.05)), kit.shade(0.95, 1.1))
            for k in range(6):
                kit.box("lime", (0.42, 0.34, 0.4), side @ Move((-w / 2 + 0.3 + k * (w - 0.6) / 5, 0.05, h + 0.26)), kit.shade(0.95, 1.08))
            if turn != 270:
                kit.lathe("glass", [(0.42, 0), (0.42, 0.1)], side @ Move((0, 0.02, 4.3)) @ spin(90, "X"), 20, smooth=False)
                for k in range(16):
                    kit.box("coral", (0.2, 0.16, 0.16), side @ Move((0, -0.04, 4.3)) @ spin(22.5 * k, "Y") @ Move((0, 0, 0.52)), kit.shade(0.9, 1.1))
        side = spin(270) @ Move((0, -d / 2, 0))
        # A long plaster patch with four letters cut into it, too shallow to see until the light comes from the side.
        kit.box("lime", (2.6, 0.1, 1.5), side @ Move((0, -0.02, 2.5)), 1.04)
        strokes = dict(A=[((0, 0), (0.5, 1)), ((0.5, 1), (1, 0)), ((0.22, 0.42), (0.78, 0.42))], M=[((0, 0), (0.1, 1)), ((0.1, 1), (0.5, 0.35)), ((0.5, 0.35), (0.9, 1)), ((0.9, 1), (1, 0))], U=[((0, 1), (0.1, 0.12)), ((0.1, 0.12), (0.5, 0)), ((0.5, 0), (0.9, 0.12)), ((0.9, 0.12), (1, 1))])
        for n, letter in enumerate("AMMU"):
            for (x0, z0), (x1, z1) in strokes[letter]:
                at = lambda x, z: (-1.12 + n * 0.58 + x * 0.46, 2.12 + z * 0.78)
                (ax, az), (bx, bz) = at(x0, z0), at(x1, z1)
                kit.box("scratch", (math.hypot(bx - ax, bz - az) + 0.05, 0.05, 0.075), side @ Move(((ax + bx) / 2, -0.075, (az + bz) / 2)) @ spin(-math.degrees(math.atan2(bz - az, bx - ax)), "Y"))


class Vault(Block):
    """A mound of stone with the Vault's door in its east side. The door has an ear."""

    kind, size, columns, over, reach = "vault", (5.6, 4.6, 3.2), 2, 0.35, (0.7, 0.6)

    def model(self, kit):
        w, d, h = self.size
        kit.box("deep", (w, d, h), Move((0, 0, h / 2)))
        kit.around(w + 0.1, d + 0.1, h + 0.1, paint="deep", back="black", block=0.9, course=0.53, deep=0.24)
        for k in range(26):
            x, y = kit.rng.uniform(-w / 2 + 0.3, w / 2 - 0.3), kit.rng.uniform(-d / 2 + 0.3, d / 2 - 0.3)
            kit.ball(kit.rng.choice(("figleaf", "coral", "deep", "verdigris")), kit.rng.uniform(0.3, 0.62), Move((x, y, h + 0.02)), (1.2, 1, 0.45), 0.1, k, 7, 9, kit.shade())
        side = spin(90) @ Move((0, -w / 2, 0))
        for r, name, out in ((1.45, "coral", 0.26), (1.2, "gold", 0.32), (1.1, "black", 0.36), (1.02, "verdigris", 0.42)):
            kit.lathe(name, [(r, 0), (r, 0.1)], side @ Move((0, -out + 0.1, 1.5)) @ spin(90, "X"), 32, smooth=False)
        ear = side @ Move((0, -0.52, 1.5))
        for k in range(22):
            a = -2.4 + k * 0.235
            r = 0.52 - 0.012 * k
            kit.ball("gold", 0.085, ear @ Move((r * math.sin(a) * 0.72, 0, r * math.cos(a))), rings=5, sides=8)
        for k in range(12):
            a = -1.6 + k * 0.3
            kit.ball("gold", 0.06, ear @ Move((0.27 * math.sin(a) * 0.8, -0.01, 0.06 + 0.27 * math.cos(a))), rings=5, sides=8)
        kit.ball("black", 0.13, ear @ Move((0, 0.02, 0)), (1, 0.4, 1.2))
        for s in (-1, 1):
            kit.box("crystal", (0.2, 0.2, 0.5), side @ Move((s * 1.85, -0.3, 2.2)) @ spin(45))
            kit.box("coral", (0.4, 0.4, 0.14), side @ Move((s * 1.85, -0.28, 1.88)))


class Step(Block):
    kind, size, columns = "step", (11.0, 6.4, 0.45), 3

    def model(self, kit):
        w, d, h = self.size
        kit.box("coral", (w - 0.1, d - 0.1, h - 0.06), Move((0, 0, h / 2 - 0.03)), 0.9)
        for turn, wide, deep in ((0, w, d), (90, d, w), (180, w, d), (270, d, w)):
            kit.masonry(wide, h, spin(turn) @ Move((-wide / 2, -deep / 2 + 0.05, 0)), block=0.9, course=0.45, paint="lime", back="coral")
        for i in range(12):
            for j in range(7):
                kit.box("lime", (w / 12 - 0.04, d / 7 - 0.04, 0.06), Move((-w / 2 + (i + 0.5) * w / 12, -d / 2 + (j + 0.5) * d / 7, h - 0.03)), kit.shade(0.84, 1.1))


class Roof(T.Piece):
    """The School's roof, on its columns. It is walked under, so it is not in the way."""

    kind, size, base = "schoolroof", (9.6, 5.0, 1.0), 4.1

    def things(self):
        w, d, h = self.size
        t = self.thing()
        t.box(w, d, h, 2, self.base, (0.4, 0.4), True)
        t.face("under", (-w / 2, -d / 2, self.base), (w, 0, 0), (0, d, 0), 2, (0.1, 0.4))
        return [t]

    def model(self, kit):
        w, d, h = self.size
        up = Move((0, 0, self.base))
        kit.box("lime", (w - 0.3, d - 0.3, h - 0.1), up @ Move((0, 0, h / 2)))
        for z, more, name in ((0.12, 0.0, "coral"), (0.86, 0.1, "coral")):
            kit.box(name, (w + more - 0.1, d + more - 0.1, 0.22), up @ Move((0, 0, z)), kit.shade(0.95, 1.05))
        for turn, wide, deep in ((0, w, d), (90, d, w), (180, w, d), (270, d, w)):
            side = up @ spin(turn) @ Move((0, -deep / 2 + 0.15, 0.5))
            n = int(wide / 0.55)
            for k in range(n):
                x = -wide / 2 + (k + 0.5) * wide / n
                for q in range(3):
                    kit.lathe("blue" if q % 2 == 0 else "lime", [(0.21 - 0.07 * q, 0), (0.21 - 0.07 * q, 0.05 + 0.02 * q)], side @ Move((x, 0, 0)) @ spin(90, "X"), 12, smooth=False)
        for i in range(10):
            for j in range(5):
                kit.box("lime", (w / 10 - 0.04, d / 5 - 0.04, 0.05), up @ Move((-w / 2 + (i + 0.5) * w / 10, -d / 2 + (j + 0.5) * d / 5, h - 0.02)), kit.shade(0.84, 1.08))


class NetHouse(Block):
    """Where the fishers keep their nets: long, low and flat."""

    kind, size, columns, over = "nethouse", (7.0, 3.8, 2.6), 3, 0.35

    def model(self, kit):
        w, d, h = self.size
        kit.box("lime", (w, d, h), Move((0, 0, h / 2)))
        kit.around(w + 0.1, d + 0.1, 0.7, paint="deep", back="lime", course=0.35)
        for turn, wide, deep in ((0, w, d), (90, d, w), (180, w, d), (270, d, w)):
            side = spin(turn) @ Move((0, -deep / 2, 0))
            kit.box("coral", (wide + 0.2, 0.2, 0.2), side @ Move((0, 0, h - 0.16)), kit.shade(0.95, 1.1))
            for k in range(round(wide / 0.7)):
                kit.box("lime", (0.4, 0.26, 0.34), side @ Move((-wide / 2 + (k + 0.5) * wide / round(wide / 0.7), 0.05, h + 0.14)), kit.shade(0.93, 1.08))
            if turn in (90, 270):
                kit.window(side @ Move((0, 0, 1.5)), 0.8, 0.8, "blue", "coral")
        front = Move((0, -d / 2, 0))
        for x in (-2.3, 0.0, 2.3):
            kit.box("black", (1.7, 0.1, 1.9), front @ Move((x, 0.0, 0.95)), 2.0)
            for s in (-1, 1):
                for k in range(3):
                    kit.box("blue", (0.26, 0.08, 1.9), front @ Move((x + s * (0.98 + 0.0 * k), -0.05 - 0.0 * k, 0.95)), kit.shade(0.8, 1.15))
            kit.box("coral", (2.3, 0.18, 0.18), front @ Move((x, -0.04, 1.98)), kit.shade())
            for k in range(9):
                kit.rod("sail", (x - 0.8 + 0.2 * k, -d / 2 - 0.05, 1.9), (x - 0.7 + 0.18 * k, -d / 2 - 0.08, 0.6 + 0.25 * math.sin(k)), 0.02, 0.02, tint=0.75)
        back = spin(180) @ Move((0, -d / 2, 0))
        for x in (-2.2, 0, 2.2):
            kit.window(back @ Move((x, 0, 1.55)), 0.7, 0.7, "blue", "coral")


class Cistern(Block):
    """A tank at each end of the waterway."""

    kind, size, columns, over = "cistern", (3.2, 3.2, 4.9), 2, 0.2

    def model(self, kit):
        w, d, h = self.size
        kit.box("lime", (w - 0.1, d - 0.1, h), Move((0, 0, h / 2)))
        kit.around(w, d, h - 0.3, paint="lime", back="coral", block=0.8, course=0.46)
        for turn in range(0, 360, 90):
            side = spin(turn) @ Move((0, -d / 2, 0))
            kit.box("coral", (w + 0.24, 0.3, 0.24), side @ Move((0, 0.02, h - 0.16)), kit.shade(0.95, 1.1))
            kit.box("lime", (w, 0.36, 0.26), side @ Move((0, 0.16, h + 0.06)), kit.shade(0.95, 1.1))
            kit.lathe("blue", [(0.4, 0), (0.4, 0.08)], side @ Move((0, 0.0, 3.4)) @ spin(90, "X"), 20, smooth=False)
        kit.box("deepwater", (w - 0.6, d - 0.6, 0.1), Move((0, 0, h - 0.03)), 1.3)


class Waterway(Arch):
    """One bay of the waterway that carries what is pumped out of the Vault. It stands on its left foot, and the next one
    is its right."""

    kind, paint, cap, crest = "waterway", "lime", "coral", 0.5
    height, rise = 3.9, 1.6

    feet = (-1,)

    def crown_model(self, kit):
        w = self.width + 1.1
        for s in (-1, 1):
            kit.box("lime", (w, 0.2, 0.4), Move((-0.55, s * 0.46, self.height + 1.2)), kit.shade(0.95, 1.1))
        kit.box("deepwater", (w, 0.7, 0.1), Move((-0.55, 0, self.height + 1.2)), 1.4)


class Cut(Block):
    """Stone out of the hole, squared and stacked."""

    kind, size, columns = "cut", (2.4, 1.7, 0.95), 1

    def model(self, kit):
        w, d, h = self.size
        for i in range(2):
            for j in range(2):
                for k in range(2):
                    kit.box("lime" if (i + j + k) % 3 else "deep", (w / 2 - 0.05, d / 2 - 0.05, h / 2 - 0.04), Move(((i - 0.5) * w / 2, (j - 0.5) * d / 2, (k + 0.5) * h / 2)), kit.shade(0.74, 1.02))
        kit.box("dark", (w - 0.16, d - 0.16, h - 0.1), Move((0, 0, h / 2)))


class LimeWall(T.Piece):
    """A low wall, as long as it is every time so that all are one picture."""

    kind, size = "limewall", (6.0, 0.6, 1.15)

    def things(self):
        w, d, h = self.size
        t = self.thing()
        t.face("side", (-w / 2, 0, h), (w, 0, 0), (0, 0, -h), 3, (0.5, 0.5), True)
        return [t]

    def solids(self):
        return [(self.x, self.y, self.turn, *self.size)]

    def model(self, kit):
        w, d, h = self.size
        for turn in (0, 180):
            kit.masonry(w, h - 0.2, spin(turn) @ Move((-w / 2, -d / 2 + 0.05, 0)), block=0.7, course=0.32, paint="lime", back="coral")
        for k in range(8):
            kit.box("coral", (w / 8 - 0.03, d + 0.06, 0.2), Move((-w / 2 + (k + 0.5) * w / 8, 0, h - 0.1)), kit.shade(0.9, 1.1))


class SeaGate(Arch):
    kind, paint, cap, crest = "seagate", "lime", "coral", 0.9

    def crown_model(self, kit):
        for k in range(5):
            r = 0.34 if k == 2 else 0.24
            kit.ball("coral" if k % 2 else "lime", r, Move((-1.7 + k * 0.85, 0, self.height + 1.04 + r * 0.7)), (1, 0.8, 1), rings=8, sides=12)


def column(kit):
    kit.lathe("lime", [(0.42, 0), (0.42, 0.16), (0.3, 0.26), (0.27, 0.4), (0.25, 3.2), (0.3, 3.3), (0.42, 3.5), (0.42, 3.65)], sides=20)
    for k in range(20):
        a = 18 * k
        kit.box("coral", (0.03, 0.02, 2.7), spin(a) @ Move((0, -0.268, 1.75)), 0.92)
    kit.lathe("blue", [(0.305, 3.0), (0.305, 3.14)], sides=20)


def dome(kit):
    kit.lathe("blue", [(1.75, 0), (1.72, 0.35), (1.5, 0.85), (1.05, 1.28), (0.5, 1.5), (0.03, 1.56)], sides=32)
    for k in range(16):
        a = 22.5 * k
        for r, z in ((1.74, 0.2), (1.62, 0.62), (1.3, 1.08), (0.8, 1.41)):
            kit.ball("lime", 0.09, spin(a) @ Move((0, -r, z)), rings=5, sides=8)
    kit.lathe("gold", [(0.12, 1.5), (0.06, 1.75), (0.17, 1.86), (0.02, 2.1)], sides=12)
    kit.lathe("coral", [(1.86, -0.02), (1.86, 0.1)], sides=32)


def bell(kit):
    for s in (-1, 1):
        kit.box("timber", (0.2, 0.24, 2.0), Move((s * 0.95, 0, 1.0)))
    kit.box("timber", (2.4, 0.3, 0.24), Move((0, 0, 2.05)))
    kit.lathe("gold", [(0.66, 0.5), (0.56, 0.66), (0.44, 1.1), (0.36, 1.5), (0.16, 1.7), (0.1, 1.9)], sides=24)
    kit.lathe("dark", [(0.6, 0.48), (0.05, 0.5)], sides=24)
    kit.ball("dark", 0.13, Move((0, 0, 0.42)))
    kit.lathe("lime", [(1.3, -0.02), (1.3, 0.1), (1.1, 0.16)], sides=24)


def well(kit):
    n = 18
    for ring, (r, z, h) in enumerate(((1.72, 0, 0.36), (1.72, 0.36, 0.3))):
        for k in range(n):
            kit.box("coral" if (k + ring) % 3 == 0 else "lime", (2 * math.pi * r / n - 0.03, 0.34, h - 0.02), spin(360 * (k + ring / 2) / n) @ Move((0, -r + 0.05, z + h / 2)), kit.shade())
    for k in range(n):
        kit.box("lime", (2 * math.pi * 1.78 / n - 0.02, 0.5, 0.11), spin(360 * k / n) @ Move((0, -1.7, 0.72)), kit.shade(0.95, 1.12))
    kit.lathe("deepwater", [(1.55, 0.5), (0.02, 0.52)], sides=32, caps=False)
    for s in (-1, 1):
        kit.lathe("lime", [(0.17, 0.7), (0.13, 1.0), (0.12, 2.5), (0.2, 2.62)], Move((s * 1.5, 0, 0)), 12)
    kit.box("coral", (3.5, 0.3, 0.24), Move((0, 0, 2.74)))
    kit.rod("dark", (0, 0, 2.64), (0, 0, 1.9), 0.03, 0.03)
    kit.lathe("plank", [(0.17, 1.5), (0.22, 1.9)], sides=12)
    kit.lathe("iron", [(0.225, 1.8), (0.23, 1.86)], sides=12)


def crystal(kit):
    kit.lathe("lime", [(0.3, 0), (0.3, 0.12), (0.14, 0.24), (0.11, 1.3), (0.24, 1.42), (0.24, 1.5)], sides=12)
    kit.lathe("crystal", [(0.05, 1.46), (0.2, 1.7), (0.16, 2.0), (0.01, 2.32)], sides=6, smooth=False)
    for k in range(4):
        kit.rod("gold", (0.22 * math.cos(1.57 * k), 0.22 * math.sin(1.57 * k), 1.5), (0.27 * math.cos(1.57 * k), 0.27 * math.sin(1.57 * k), 1.78), 0.03, 0.015)


def fig(kit):
    for k in range(7):
        a = 51 * k
        kit.rod("bark", (0.75 * math.cos(math.radians(a)), 0.75 * math.sin(math.radians(a)), 0), (0.16 * math.cos(math.radians(a)), 0.16 * math.sin(math.radians(a)), 1.0), 0.09, 0.22, tint=0.9 + 0.05 * k)
    kit.lathe("bark", [(0.4, 0.5), (0.34, 1.2), (0.3, 1.9)], sides=10)
    for dx, z, r, seed in ((0, 3.2, 1.45, 1), (1.35, 2.7, 1.0, 2), (-1.4, 2.75, 1.05, 3), (0.5, 3.9, 0.9, 4)):
        kit.crown(Move((dx, 0.1 * seed, z)), r, seed, 0.85, "figleaf")
    for k in range(16):
        a = kit.rng.uniform(0, 6.3)
        kit.ball("violet", 0.1, Move((2.0 * math.cos(a) * kit.rng.uniform(0.4, 1), -1.1, kit.rng.uniform(2.1, 3.6))), (1, 1, 1.2), rings=5, sides=7, tint=0.7)


def boat(kit):
    ribs = [(-1.7, 0.05, 0.85), (-1.2, 0.5, 0.62), (-0.4, 0.68, 0.52), (0.5, 0.68, 0.52), (1.2, 0.5, 0.62), (1.7, 0.05, 0.9)]
    for (x0, w0, z0), (x1, w1, z1) in zip(ribs[:-1], ribs[1:]):
        for s in (-1, 1):
            for n in range(3):
                a, b = n / 3, (n + 1) / 3
                low, high = lambda w, q: s * w * (0.55 + 0.45 * q), lambda z, q: -0.1 + (z + 0.1) * q
                kit.add("blue" if n == 2 else "sail", [(x0, low(w0, a), high(z0, a)), (x1, low(w1, a), high(z1, a)), (x1, low(w1, b), high(z1, b)), (x0, low(w0, b), high(z0, b))], [(0, 1, 2, 3), (3, 2, 1, 0)], None, kit.shade(0.9, 1.05))
    for x in (-0.8, 0.1, 0.9):
        kit.box("plank", (0.24, 1.0, 0.06), Move((x, 0, 0.36)))
    kit.rod("timber", (0.3, 0, 0), (0.3, 0, 2.6), 0.05, 0.04)
    kit.lathe("lamp", [(0.1, 2.5), (0.13, 2.7), (0.06, 2.85)], Move((0.3, 0, 0)), 8)


def jar(kit):
    kit.lathe("terracotta", [(0.16, 0), (0.34, 0.3), (0.36, 0.5), (0.2, 0.82), (0.17, 0.9), (0.24, 0.98)], sides=18)
    kit.lathe("blue", [(0.365, 0.4), (0.37, 0.5)], sides=18)
    kit.lathe("terracotta", [(0.12, 0), (0.24, 0.2), (0.25, 0.36), (0.13, 0.56), (0.16, 0.64)], Move((0.42, -0.2, 0)), 16, tint=0.85)


def heap(kit):
    """What was dug out of the island, thrown down."""
    kit.lathe("deep", [(2.1, -0.1), (1.7, 0.5), (1.0, 1.3), (0.3, 1.95), (0.02, 2.05)], sides=22, wave=lambda a, i: 1 + 0.09 * math.sin(3 * a + i) + 0.05 * math.sin(7 * a + 2 * i), tint=1.25)
    for k in range(120):
        a, q = kit.rng.uniform(0, 6.3), kit.rng.uniform(0, 1) ** 0.6
        r = 2.1 * q
        z = 2.0 * (1 - q) ** 0.9
        size = kit.rng.uniform(0.09, 0.26) * (0.7 + 0.6 * q)
        kit.box(kit.rng.choice(("deep", "lime", "deep", "coral")), (size, size * 0.8, size * 0.7), Move((r * math.cos(a), r * math.sin(a), z + 0.05)) @ spin(kit.rng.uniform(0, 90)) @ spin(kit.rng.uniform(-30, 30), "X"), kit.shade(0.7, 1.15))


def crane(kit):
    for s in (-1, 1):
        kit.rod("timber", (s * 1.0, 0.5, 0), (0, 0, 4.0), 0.11, 0.09)
        kit.rod("timber", (s * 1.0, -0.5, 0), (0, 0, 4.0), 0.11, 0.09)
    kit.rod("timber", (-1.7, 0, 2.9), (2.0, 0, 5.2), 0.12, 0.08)
    kit.rod("dark", (1.95, 0, 5.1), (1.95, 0, 2.2), 0.025, 0.025)
    kit.box("deep", (0.8, 0.6, 0.6), Move((1.95, 0, 1.9)), 1.2)
    for x in (1.62, 2.28):
        kit.rod("dark", (1.95, 0, 2.5), (x, 0, 2.2), 0.02, 0.02)
    kit.lathe("plank", [(0.55, -0.12), (0.55, 0.12)], Move((-0.0, -0.45, 1.5)) @ spin(90, "X"), 14, smooth=False)
    kit.box("deep", (0.7, 0.6, 0.5), Move((-1.6, 0, 2.6)), 0.9)


def olive(kit):
    kit.rod("bark", (0.1, 0, 0), (-0.12, 0, 0.8), 0.24, 0.17)
    kit.rod("bark", (-0.12, 0, 0.75), (0.45, 0, 1.6), 0.14, 0.09)
    kit.rod("bark", (-0.12, 0, 0.75), (-0.55, 0, 1.6), 0.13, 0.08)
    for dx, z, r, seed in ((0.55, 2.0, 0.78, 1), (-0.6, 2.0, 0.74, 2), (0.0, 2.45, 0.86, 3)):
        kit.crown(Move((dx, 0.1 * seed, z)), r, seed, 0.8, "oliveleaf", 70)


def beach_palm(kit):
    palm(kit, 4.2, 13, False)


def stack(kit):
    """A rock out in the sea, in layers, with grass on top."""
    wave = lambda a, i: 1 + 0.16 * math.sin(3 * a + 1.3 * i) + 0.09 * math.sin(7 * a - i) + 0.05 * math.sin(11 * a + 2 * i)
    z, r = -0.3, 2.0
    for k in range(9):
        high = 0.5 + 0.16 * (k % 3)
        r = 1.75 - 0.05 * k + 0.22 * math.sin(k * 1.9)
        kit.lathe(("deep", "rock", "rock")[k % 3], [(r * 0.94, z), (r * 1.05, z + high * 0.4), (r * 0.98, z + high * 0.9), (r * 0.8, z + high)], Move((0.05 * k, 0, 0)), 26, False, wave=lambda a, i, k=k: wave(a, 0.6 * k + 0.2 * i), tint=kit.rng.uniform(0.75, 1.05))
        z += high * 0.92
    for k in range(16):
        a, q = kit.rng.uniform(0, 6.3), kit.rng.uniform(0, 1.35)
        kit.ball("figleaf", kit.rng.uniform(0.3, 0.6), Move((0.4 + q * math.cos(a), q * math.sin(a), z)), (1.2, 1, 0.55), 0.1, k, 7, 9, kit.shade())
    for k in range(6):
        a = kit.rng.uniform(3.4, 6.0)
        kit.ball("deep", kit.rng.uniform(0.3, 0.6), Move((2.0 * math.cos(a), 1.6 * math.sin(a), 0.05)), (1.2, 1, 0.8), 0.15, k, 6, 8, kit.shade())
    kit.lathe("sail", [(2.35, -0.05), (2.3, 0.05), (1.7, 0.1)], sides=26, wave=lambda a, i: 1 + 0.08 * math.sin(6 * a))


def stall(kit):
    for x in (-1.25, 1.25):
        for y in (-0.6, 0.6):
            kit.rod("timber", (x, y, 0), (x, y, 2.1 if y < 0 else 2.5), 0.06, 0.05)
    for k in range(8):
        x = -1.4 + 0.35 * (k + 0.5)
        kit.add("coral" if k % 2 else "sail", [(x - 0.175, -0.95, 1.95), (x + 0.175, -0.95, 1.95), (x + 0.175, 0.7, 2.6), (x - 0.175, 0.7, 2.6)], [(0, 1, 2, 3)], None, kit.shade(0.9, 1.05))
        kit.add("coral" if k % 2 else "sail", [(x - 0.175, -0.95, 1.95), (x + 0.175, -0.95, 1.95), (x + 0.12, -0.95, 1.72), (x - 0.12, -0.95, 1.72)], [(3, 2, 1, 0)], None, kit.shade(0.85, 1.0))
    kit.box("plank", (2.7, 0.9, 0.1), Move((0, -0.2, 0.86)), kit.shade())
    kit.box("blue", (2.6, 0.06, 0.8), Move((0, -0.6, 0.42)), 0.9)
    for k in range(20):
        kit.ball(kit.rng.choice(("deepwater", "pink", "yellow", "sail")), 0.11, Move((-1.15 + 0.12 * k, -0.35 + 0.22 * (k % 3), 0.97)), (1.5, 0.8, 0.7), rings=5, sides=8)


def nets(kit):
    """Nets on poles, drying."""
    for x in (-1.6, 0, 1.6):
        kit.rod("timber", (x, 0, 0), (x, 0, 1.9), 0.06, 0.05)
    kit.rod("timber", (-1.7, 0, 1.85), (1.7, 0, 1.85), 0.04, 0.04)
    for k in range(17):
        x = -1.6 + 0.2 * k
        kit.rod("verdigris", (x, -0.03, 1.85), (x + 0.12, -0.03, 0.45 + 0.18 * math.sin(k * 0.9)), 0.022, 0.022)
    for j in range(6):
        for k in range(16):
            x, z = -1.6 + 0.2 * k, 1.7 - 0.21 * j - 0.05 * math.sin(k * 0.8)
            kit.rod("verdigris", (x, -0.04, z), (x + 0.2, -0.04, z - 0.05 * math.sin(k * 0.8 + 0.8)), 0.02, 0.02)
    for k in range(7):
        kit.ball("coral", 0.09, Move((-1.5 + 0.5 * k, -0.08, 0.5 + 0.1 * (k % 2))), rings=5, sides=8)


# Where there is paving: along these lines, and over the court and the quay.
PATHS = [
    (0, -8, 0, -16), (0, -16, -2, -23), (-2, -23, -5, -32), (-8, 5, -19, 7.2), (-19, 7.2, -33, 7), (-33, 7, -42, 8), (8, 8, 19, 9.8), (7, -8, 13, -9.6),
    (-5, -33, -20, -34.5), (-5, -33, 12, -33.5), (38, 25.6, 41, 27), (0, 6, 0, 10),
]


def paved(x, y):
    if math.hypot(x, y) < 3.9 or shore(x, y) < 1.0:
        return False
    if -9.6 < x < 10.4 and -9.0 < y < 9.0:
        return True
    return any(off(x, y, *line) < 1.75 for line in PATHS) or (math.hypot(x - 41, y - 27.6) < 4.4)


def land(kit, paint, least, z, step=0.5):
    """Everything that lies more than `least` metres from the sea, cut cleanly along that line."""
    n = round(2 * HALF / step)
    at = lambda k: -HALF + k * step
    high = [[shore(at(i), at(j)) - least for i in range(n + 1)] for j in range(n + 1)]
    for j in range(n):
        for i in range(n):
            round_it = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            values = [high[b][a] for a, b in round_it]
            if max(values) <= 0:
                continue
            verts = []
            for k in range(4):
                (a, b), (c, d), p, q = round_it[k], round_it[(k + 1) % 4], values[k], values[(k + 1) % 4]
                if p > 0:
                    verts.append((at(a), at(b), z))
                if (p > 0) != (q > 0):
                    t = p / (p - q)
                    verts.append((at(a) + t * (c - a) * step, at(b) + t * (d - b) * step, z))
            kit.add(paint, verts, [tuple(range(len(verts)))])


def far_hut(kit):
    Hut(0, 0).model(kit)
    dome_at(kit, 0, 0, 2.95, 1.0)


def far_temple(kit):
    Step(0, 0).model(kit)
    for x, y in COLUMNS:
        column_at(kit, x, y - 12.5, 0.45, 1.0)
    Roof(0, 0).model(kit)
    dome_at(kit, 0, 0, 5.1, 1.25)


def far_cloister(kit):
    """Seen from its long side."""
    Roof(0, 0).model(kit)
    for x in (-4.0, -1.4, 1.4, 4.0):
        for y in (-1.9, 1.9):
            column_at(kit, x, y, 0, 1.08)


def moved(kit, model, x, y, z, scale):
    """Adds another model to this one."""
    other = K.Kit(kit.name, seed="part")
    model(other)
    for (paint, smooth), (verts, faces, tints) in other.meshes.items():
        for f, t in zip(faces, tints):
            kit.add(paint, [(verts[i][0] * scale + x, verts[i][1] * scale + y, verts[i][2] * scale + z) for i in f], [tuple(range(len(f)))], None, t, smooth)


dome_at = lambda kit, x, y, z, scale: moved(kit, dome, x, y, z, scale)
column_at = lambda kit, x, y, z, scale: moved(kit, column, x, y, z, scale)


def ground(kit):
    """White flags where people walk, coral sand elsewhere, and nothing beyond it: the watch draws a moving sea there."""
    land(kit, "wetsand", 0.0, 0.0)
    land(kit, "beach", 0.75, 0.012)
    K.flagstones(kit, paved, (-46, -40, 46, 33), paint="lime", under="beach", tones=(0.8, 1.06))
    K.ring_of_flags(kit, 0, 0, [(1.7, 2.4, 14), (2.4, 3.2, 20), (3.2, 4.0, 26)], ("lime", "coral"))
    # A spiral of blue tiles round the well: the School's sign, and a drain.
    a = 0.0
    while a < 4 * math.pi:
        r = 4.15 + 1.25 * a / (2 * math.pi)
        kit.box("blue", (0.3, 0.2, 0.07), spin(math.degrees(a)) @ Move((0, r, 0.035)), kit.shade(0.7, 1.2))
        a += 0.35 / r
    # A border of coral and blue round the court.
    for x0, y0, x1, y1 in ((-9.6, -9, 10.4, -9), (-9.6, 9, 10.4, 9), (-9.6, -9, -9.6, 9), (10.4, -9, 10.4, 9)):
        long = math.hypot(x1 - x0, y1 - y0)
        for k in range(round(long / 0.5)):
            t = (k + 0.5) / round(long / 0.5)
            kit.box("blue" if k % 3 == 0 else "coral", (0.44, 0.44, 0.08), Move((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, 0.04)), kit.shade(0.8, 1.15))
    for ax, ay, bx, by, half in PLANKS:
        long, way = math.hypot(bx - ax, by - ay), spin(math.degrees(math.atan2(by - ay, bx - ax)))
        for k in range(round(long / 0.25)):
            kit.box("plank", (0.23, 2 * half, 0.08), Move((ax, ay, 0.04)) @ way @ Move((0.25 * (k + 0.5), kit.rng.uniform(-0.05, 0.05), 0)), kit.shade(0.78, 1.12))
        for s in (-1, 1):
            for k in range(round(long / 2.0) + 1):
                kit.lathe("timber", [(0.12, 0), (0.12, 0.12)], Move((ax, ay, 0.05)) @ way @ Move((2.0 * k, s * (half - 0.12), 0)), 9, tint=0.8)
    ax, ay, bx, by, half = CAUSEWAY
    long, way = math.hypot(bx - ax, by - ay), Move((ax, ay, 0)) @ spin(math.degrees(math.atan2(by - ay, bx - ax)))
    kit.box("mortar", (long, 2 * half, 0.05), way @ Move((long / 2, 0, 0.02)))
    x = 0.0
    while x < long:
        w = kit.rng.uniform(0.7, 1.2)
        for s in (-1, 1):
            kit.box("coral", (w - 0.05, 0.42, 0.1), way @ Move((x + w / 2, s * (half - 0.21), 0.05)), kit.shade(0.85, 1.12))
        y = -half + 0.45
        while y < half - 0.5:
            d = min(kit.rng.uniform(0.7, 1.3), half - 0.45 - y)
            kit.box("lime", (w - 0.05, d - 0.05, 0.08), way @ Move((x + w / 2, y + d / 2, 0.04)), kit.shade(0.78, 1.06))
            y += d
        x += w
    # Dust and broken stone round the Vault, dry grass under the trees, shells on the beach.
    for _ in range(5200):
        x, y = kit.rng.uniform(-56, 52), kit.rng.uniform(-44, 38)
        deep = shore(x, y)
        if deep < 0.4 or paved(x, y):
            continue
        what = kit.rng.random()
        if x < -30 and y > -4:
            if what < 0.75:
                size = kit.rng.uniform(0.05, 0.2)
                kit.box(kit.rng.choice(("deep", "lime", "deep")), (size * 1.4, size, size * 0.6), Move((x, y, size * 0.25)) @ spin(kit.rng.uniform(0, 180)), kit.shade(0.7, 1.1))
        elif (x > 12 and y < -2 and deep > 2.6) or (deep > 2.2 and what < 0.45):
            for _ in range(9 if x > 12 else 6):
                b = kit.rng.uniform(0, 6.3)
                px, py = x + kit.rng.uniform(-0.3, 0.3), y + kit.rng.uniform(-0.3, 0.3)
                kit.add("blade", [(px, py, 0.0), (px + 0.05, py + 0.04, 0.0), (px + 0.28 * math.cos(b), py + 0.28 * math.sin(b), 0.2)], [(0, 1, 2)], None, kit.shade(0.7, 1.15))
        elif what < 0.8:
            kit.ball(kit.rng.choice(("coral", "lime", "pink")), kit.rng.uniform(0.05, 0.12), Move((x, y, 0.02)), (1.2, 1, 0.5), rings=4, sides=7)


def far():
    """Islets and sea stacks, a volcano that smokes to the north, and towers of cloud."""
    rng = random.Random(4)
    at = lambda deg, r, z=0.0: Move((math.sin(math.radians(deg)) * r, math.cos(math.radians(deg)) * r, z))
    kit = K.Kit("sea")
    for j in range(60):
        r0, r1 = 24 * 1.1 ** j, 24 * 1.1 ** (j + 1)
        for k in range(72):
            a, b = 2 * math.pi * k / 72, 2 * math.pi * (k + 1) / 72
            v = 0.72 + 0.35 * min(j / 40, 1) + rng.uniform(-0.05, 0.05)
            kit.add("openwater", [(math.sin(t) * r, math.cos(t) * r, -0.4) for r, t in ((r0, a), (r1, a), (r1, b), (r0, b))], [(3, 2, 1, 0)], None, (v * 0.8, v * 0.95, v))
    kit.finish()
    kit = K.Kit("isles")
    for deg, r, wide, high in ((24, 260, 26, 34), (62, 180, 12, 40), (70, 200, 9, 26), (118, 320, 40, 26), (156, 210, 11, 44), (163, 230, 8, 30), (208, 380, 60, 34), (252, 200, 13, 36), (292, 300, 34, 28), (300, 260, 10, 52)):
        base = at(deg, r, -3)
        kit.ball("lime", wide, base, (1, 1, high / wide * 0.8), 0.1, int(deg), 12, 14, (0.86, 0.84, 0.86))
        kit.ball("figleaf", wide * 0.82, base @ Move((0, 0, high * 0.46)), (1, 1, high / wide * 0.42), 0.08, int(deg) + 1, 10, 14)
    peak = at(342, 420, -4)
    kit.lathe("deep", [(170, 0), (110, 34), (60, 78), (26, 120), (20, 122), (14, 112)], peak, 40, wave=lambda a, i: 1 + 0.05 * math.sin(5 * a + i) + 0.04 * math.sin(11 * a))
    kit.lathe("ember", [(16, 114), (2, 116)], peak, 20)
    for k in range(26):
        u = k / 25
        kit.ball("white", 14 + 34 * u, peak @ Move((70 * u * u + rng.uniform(-8, 8), rng.uniform(-8, 8), 128 + 120 * u)), (1.2, 1, 0.8), 0.08, k, 9, 12, 0.5 + 0.35 * u)
    kit.finish()
    kit = K.Kit("clouds")
    for k in range(13):
        deg = k * 27 + rng.uniform(-7, 7)
        if abs((deg - 342 + 180) % 360 - 180) < 14:
            continue
        base, wide = at(deg, 560, rng.uniform(70, 210)).translation, rng.uniform(30, 74)
        along = Move((0, 0, 0)).translation + at(deg + 90, 1).translation
        for n in range(24):
            u = rng.uniform(-1, 1)
            size = wide * (0.16 + 0.26 * (1 - u * u) * rng.uniform(0.6, 1))
            p = base + along * u * wide
            kit.ball("white", size, Move((p.x, p.y, p.z + size * 0.7)), (1, 1, 0.85), 0.04, n, 9, 12)
    kit.finish()


HOURS = [
    dict(name="day", hero=(255, 252, 244), morning=(1.02, 0.96, 0.84), evening=(0, 0, 0), sky=(0.36, 0.48, 0.66), lamps=0.0, air=(0x2F86E0, 0x62B6F2, 0xC6EEF8)),
    dict(name="gold", hero=(255, 216, 178), morning=(0, 0, 0), evening=(1.45, 0.88, 0.42), sky=(0.34, 0.36, 0.52), lamps=0.1, air=(0x3F74C8, 0xE8B08C, 0xFFDA90)),
    dict(name="dusk", hero=(198, 158, 192), morning=(0, 0, 0), evening=(0.34, 0.11, 0.14), sky=(0.22, 0.19, 0.44), lamps=0.8, air=(0x241F66, 0x7A4A9A, 0xF0808A)),
    dict(name="night", hero=(108, 130, 186), morning=(0.05, 0.085, 0.16), evening=(0, 0, 0), sky=(0.04, 0.075, 0.18), lamps=1.0, air=(0x050B24, 0x0E2450, 0x1E5272)),
    dict(name="last", hero=(170, 176, 150), morning=(0.10, 0.16, 0.12), evening=(0.55, 0.16, 0.05), sky=(0.10, 0.17, 0.15), lamps=0.9, air=(0x0A1614, 0x25443A, 0xC05A30)),
]

LAMPS = [
    (5.6, 5.2), (-5.6, 5.0), (-5.2, -5.4), (5.4, -4.8), (-2.6, -11.4), (2.8, -17.4), (-4.6, -22.6), (1.0, -26.6), (-12.8, -32.8), (-1.4, -35.6), (7.4, -31.6), (-18.6, -33.2),
    (-11.0, 7.6), (-19.4, 5.0), (-27.6, 5.0), (-35.8, 3.4), (-40.6, 12.6), (12.4, 11.0), (20.4, 14.2), (27.0, 14.2), (32.2, 23.8), (38.4, 23.8), (12.6, -7.4), (23.0, -10.0), (32.4, -13.0), (24.8, -23.6),
]
COLUMNS = [(x, y) for x in (-4.0, -1.5, 1.5, 4.0) for y in (10.6, 14.4)]
CLOISTER = (-14.0, -2.6)
HUTS = [(14.6, 3.0, 268), (15.0, -3.6, 280), (-10.4, 12.6, 35), (5.0, -20.6, 262), (-8.8, -20.0, 82), (4.4, -28.0, 290), (-23.0, -36.2, 160), (17.4, -30.8, 230), (24.0, -8.6, 200)]
TREES = [(18.6, -14.4), (22.0, -16.8), (26.4, -14.2), (25.4, -19.0), (29.6, -17.4), (30.2, -11.0), (21.0, -5.6), (38.4, -11.6), (18.4, 5.6), (-16.4, 12.0), (7.4, 14.6)]
PALMS = [(41.8, -14.0), (33.8, -21.6), (40.0, -21.4, 0.9), (21.6, -28.4), (10.8, -37.0), (-28.6, -37.8), (-29.4, -33.6, 0.85), (45.8, 25.0, 0.8), (-13.0, 16.4)]
HEAPS = [(-49.6, 15.6, 1.2), (-44.4, 17.0), (-51.6, 3.4, 1.1), (-47.6, -0.6), (-40.4, 0.6, 0.8), (-28.2, 3.4, 0.7)]
STACKS = [(27.4, 1.6), (34.0, 8.8, 0.7), (51.6, 16.0, 1.2), (-24.0, -9.0, 1.1), (-19.0, -15.6, 0.7), (-46.0, -16.0, 1.3), (-22.0, 23.0), (18.0, 26.0, 1.3), (48.0, -4.0), (12.0, -48.0, 1.1), (-24.0, -52.0, 1.3)]


def world():
    east, north = CLOISTER
    pieces = [
        Step(0, 12.5), Roof(0, 12.5), Roof(east, north, 90), Tower(43.0, 29.0), Vault(-46.0, 8.0), SeaGate(0, -14.6),
        *[Hut(*at) for at in HUTS], NetHouse(-15.6, -30.6, 8), NetHouse(10.6, -28.6, 344),
        Cistern(-16.1, 10.4), *[Waterway(-31.0 + 5.3 * k, 10.4) for k in range(3)], Cistern(-35.9, 10.4),
        Cut(-37.6, 3.2, 20), Cut(-42.4, 14.0, 70), Cut(-49.2, 11.8, 10), Cut(-31.8, 4.0, 95),
        LimeWall(-6.2, -14.2, 172), LimeWall(6.2, -14.2, 8), LimeWall(5.0, -24.4, 104), LimeWall(-7.4, -25.6, 98),
        LimeWall(17.0, -8.0, 350), LimeWall(30.4, -9.0, 344),
    ]
    huts = [(x, y, 1.0, 2.95) for x, y, _ in HUTS]
    sprites = [
        T.Sprite("column", 0.9, 3.7, column, [*[(x, y, 1, 0.45) for x, y in COLUMNS], *[(east + s * 1.9, north + k, 1.08, 0) for s in (-1, 1) for k in (-4.0, -1.4, 1.4, 4.0)]], 40, 0.3, solid=(0.32, 4.0)),
        T.Sprite("greatdome", 3.8, 2.2, dome, [(0, 12.5, 1.25, 5.1)], 34),
        T.Sprite("dome", 3.8, 2.2, dome, huts, 34),
        T.Sprite("bell", 2.7, 2.3, bell, [(43.0, 29.0, 1, 6.2)], 40),
        T.Sprite("well", 4.0, 3.0, well, [(0, 0)], 44, 1.6, solid=(1.95, 0.9)),
        T.Sprite("crystal", 0.8, 2.4, crystal, LAMPS, 44, 0.2, 32, solid=(0.25, 1.6), glow=(1.9, 1.5)),
        T.Sprite("fig", 5.2, 5.0, fig, [(36.4, -16.2)], 30, 0.5, solid=(0.6, 4.0)),
        T.Sprite("olive", 3.0, 3.3, olive, TREES, 34, 0.3, 55, solid=(0.35, 2.6)),
        T.Sprite("palm", 4.6, 5.6, beach_palm, PALMS, 28, 0.3, 60, solid=(0.3, 4.0)),
        T.Sprite("heap", 4.6, 2.4, heap, HEAPS, 32, 1.4, 60, solid=(1.7, 1.5)),
        T.Sprite("crane", 4.4, 5.6, crane, [(-38.6, 16.4)], 30, 0.5, solid=(1.0, 4.0)),
        T.Sprite("stack", 5.2, 5.9, stack, STACKS, 24, 1.0),
        T.Sprite("stall", 3.0, 2.8, stall, [(-10.6, -31.0), (-0.2, -30.6), (14.6, -38.0)], 36, 0.8, 45, solid=(1.2, 1.2)),
        T.Sprite("nets", 3.7, 2.1, nets, [(-14.4, -36.4), (6.8, -36.2), (-25.4, -31.4)], 36, 0.2, 45, solid=(0.5, 1.2)),
        T.Sprite("boat", 3.6, 3.0, boat, [(-13.2, -40.4), (-12.9, -45.2, 0.9), (-6.7, -43.6), (5.6, -41.2), (-0.4, -44.4, 0.9), (43.4, -19.2, 0.9)], 36, 0.4, 60, solid=(1.2, 0.5), glow=(2.7, 1.1)),
        T.Sprite("farhut", 4.8, 5.1, far_hut, [], 30, 1.9),
        T.Sprite("fartemple", 11.4, 7.9, far_temple, [], 22, 3.0),
        T.Sprite("farcloister", 9.8, 5.1, far_cloister, [], 22, 2.2),
        T.Sprite("jar", 1.1, 1.05, jar, [(-7.6, 11.0), (12.0, 5.4), (-6.2, -18.2), (2.6, -22.8), (6.6, 10.4), (12.2, -1.4), (-19.8, -31.8), (6.4, -30.4), (21.4, -10.6), (-41.6, 4.4)], 44, 0.3, 18, solid=(0.45, 0.95)),
    ]
    lamps = [(x, y, 1.95, 46, 0x8FF4E8, 0.15) for x, y in LAMPS]
    lamps += [(-42.6, 8.0, 2.2, 60, 0x8FF4E8, 0.2), (0, 11.5, 3.4, 90, 0xFFC26B, 0.3), (0, 0, 0.9, 26, 0x5FE8F0, 0.3), (43.0, 29.0, 7.4, 60, 0xFFC26B, 0.3), (east, north, 3.2, 50, 0xFFC26B, 0.3)]
    for x, y, turn in HUTS:
        a = math.radians(turn)
        lamps.append((x + 2.8 * math.sin(a), y - 2.8 * math.cos(a), 1.7, 22, 0xFFB55C, 0.12))
    lamps += [(-15.2, -33.4, 1.8, 34, 0xFFB55C, 0.12), (10.0, -31.4, 1.8, 34, 0xFFB55C, 0.12)]
    groups = [T.Group(x, y, 19, ("hut", "dome"), 1, "farhut") for x, y, _ in HUTS]
    groups += [T.Group(0, 12.5, 27, ("step", "schoolroof", "column", "greatdome"), 7, "fartemple"), T.Group(east, north, 24, ("schoolroof", "column"), 5, "farcloister")]
    for k, s in enumerate(sprites):
        if not s.at:
            lamps += [(T.STUDIO + 40 * k, -3.4, 2.4, 60, 0xFFB55C, 0.2)]
    return T.World(
        "school", pieces, sprites, HOURS, ground, far, lamps,
        paints=dict(
            lime=(0xE9E1D0, 0.09, 2.2, 1), coral=(0xF2A98E, 0.14, 5, 1), deep=(0x5C6C7C, 0.18, 4, 1), scratch=(0xE9E2D2, 0.05, 5, 1), verdigris=(0x3E9C8E, 0.18, 5, 1),
            beach=(0xE4C795, 0.12, 2.2, 1), wetsand=(0xB79F7C, 0.14, 2.4, 1), deepwater=(0x1E6E96, 0.14, 3, 1), openwater=(0x3AA6CE, 0.08, 0.2, 1), rock=(0xC9A07C, 0.2, 3, 1), figleaf=(0x3E8A58, 0.16, 5, 1), oliveleaf=(0x8FA872, 0.16, 5, 1), terracotta=(0xC46A42, 0.14, 5, 1),
        ),
        grounds=[(0, 0, 11), (6, 6, 5), (-4, 7, 4), (0, -14, 4), (-1, -20, 4), (-3, -27, 5), (-12, -34, 6), (0, -34, 5), (10, -33, 5), (-10, -42, 3), (2.5, -40, 3), (-20, 7, 4), (-28, 7, 5), (-38, 8, 5), (-41, 4, 5), (-32, -14, 4),
                 (20, 11, 4), (28, 18, 4), (37, 25, 4), (39, 29, 5), (18, -11, 5), (26, -15, 6), (35, -16, 6), (28, -22, 5), (18, -30, 4)],
        fine=[(0, 0, 11), (0, 8, 5), (0, -14, 3), (-2, -22, 3), (-4, -30, 4), (-8, -33, 3), (-41.5, 8, 4), (40, 27.5, 4), (35, -16, 3)],
        outside=lambda x, y: not on_land(x, y, 0.5),
        half=HALF, away=260.0, landmarks=("belltower", "bell", "vault", "stack"), groups=groups,
    )
