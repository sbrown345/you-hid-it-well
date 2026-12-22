"""The Drowning School: an island of white stone and coral, with the sea on every side."""
import math
import random

import plan as T
from pieces import Arch, Block, round_tree

try:
    import kit as K
    from kit import Move, spin
except ImportError:
    pass

SHORE = 17.4


def shore(a):
    """How far the land reaches, by angle from east."""
    return SHORE + 0.8 * math.sin(3 * a + 0.6) + 0.5 * math.sin(7 * a + 2)


def on_pier(x, y):
    return abs(x) < 1.7 and -19.9 < y < -15


def on_land(x, y, spare=0.0):
    return math.hypot(x, y) < shore(math.atan2(y, x)) - spare or on_pier(x, y)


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


def ground(kit):
    """White flags inside, coral sand at the edge, and nothing beyond it: the watch draws a moving sea there."""
    n = 160
    ring = lambda q, z: [(shore(2 * math.pi * k / n) * q * math.cos(2 * math.pi * k / n), shore(2 * math.pi * k / n) * q * math.sin(2 * math.pi * k / n), z) for k in range(n)]
    band = [(k, (k + 1) % n, (k + 1) % n + n, k + n) for k in range(n)]
    kit.add("wetsand", ring(1.0, 0.0) + ring(0.93, 0.01), band)
    kit.add("beach", ring(0.96, 0.012), [tuple(range(n))])
    paths = [((0, 0), (0, -16)), ((0, 0), (-9.5, 1)), ((0, 0), (0, 10)), ((0, 0), (9, 8.4)), ((0, 0), (11, -3.6))]

    def paved(x, y):
        if math.hypot(x, y) < 6.6 or math.hypot(x, y) > shore(math.atan2(y, x)) - 1.4:
            return math.hypot(x, y) < 6.6 and math.hypot(x, y) > 3.9
        for (ax, ay), (bx, by) in paths:
            t = min(max(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0), 1)
            if math.hypot(x - ax - t * (bx - ax), y - ay - t * (by - ay)) < 1.7:
                return True
        return False

    K.flagstones(kit, paved, paint="lime", under="beach", tones=(0.8, 1.06))
    K.ring_of_flags(kit, 0, 0, [(1.7, 2.4, 14), (2.4, 3.2, 20), (3.2, 4.0, 26)], ("lime", "coral"))
    # A spiral of blue tiles round the well: the School's sign, and a drain.
    a = 0.0
    while a < 4 * math.pi:
        r = 4.15 + 1.25 * a / (2 * math.pi)
        kit.box("blue", (0.3, 0.2, 0.07), spin(math.degrees(a)) @ Move((0, r, 0.035)), kit.shade(0.7, 1.2))
        a += 0.35 / r
    for k in range(18):
        kit.box("plank", (3.2, 0.24, 0.08), Move((0, -15.4 - 0.25 * k, 0.04)), kit.shade(0.8, 1.12))
    for _ in range(420):
        a, q = kit.rng.uniform(0, 6.3), kit.rng.uniform(7, 16.6)
        x, y = q * math.cos(a), q * math.sin(a)
        if paved(x, y):
            continue
        if kit.rng.random() < 0.5:
            kit.ball(kit.rng.choice(("coral", "lime", "pink")), kit.rng.uniform(0.05, 0.12), Move((x, y, 0.02)), (1.2, 1, 0.5), rings=4, sides=7)
        else:
            for _ in range(6):
                b = kit.rng.uniform(0, 6.3)
                kit.add("blade", [(x, y, 0.0), (x + 0.05, y + 0.04, 0.0), (x + 0.26 * math.cos(b), y + 0.26 * math.sin(b), 0.2)], [(0, 1, 2)], None, kit.shade(0.7, 1.15))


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

LAMPS = [(5.6, 5.2), (-5.6, 5.0), (-5.2, -5.4), (5.4, -4.8), (-2.6, -9.6), (2.8, -14.2), (-3.0, -14.4), (-7.4, 7.0), (12.4, 3.6)]
COLUMNS = [(x, y) for x in (-4.0, -1.5, 1.5, 4.0) for y in (10.6, 14.4)]


def world():
    pieces = [
        Step(0, 12.5), Roof(0, 12.5), Tower(10.6, 8.6), Vault(-12.4, 1.0), SeaGate(0, -14.4),
        Hut(-9.2, 9.6, 40), Hut(-9.4, -8.4, 125), Hut(9.4, -10.4, 215), Hut(14.6, 2.6, 255),
    ]
    sprites = [
        T.Sprite("column", 0.9, 3.7, column, [(x, y, 1, 0.45) for x, y in COLUMNS], 40, 0.3, solid=(0.32, 4.0)),
        T.Sprite("dome", 3.8, 2.2, dome, [(0, 12.5, 1.25, 5.1), *[(x, y, 1.0, 2.95) for x, y in ((-9.2, 9.6), (-9.4, -8.4), (9.4, -10.4), (14.6, 2.6))]], 34),
        T.Sprite("bell", 2.7, 2.3, bell, [(10.6, 8.6, 1, 6.2)], 40),
        T.Sprite("well", 4.0, 3.0, well, [(0, 0)], 44, 1.6, solid=(1.95, 0.9)),
        T.Sprite("crystal", 0.8, 2.4, crystal, LAMPS, 44, 0.2, solid=(0.25, 1.6), glow=(1.9, 1.5)),
        T.Sprite("fig", 5.2, 5.0, fig, [(11.6, -3.8)], 30, 0.5, solid=(0.6, 4.0)),
        T.Sprite("boat", 3.6, 3.0, boat, [(-3.4, -17.8), (3.6, -18.2), (6.4, -17.0, 0.9)], 36, 0.4, solid=(1.2, 0.5), glow=(2.7, 1.1)),
        T.Sprite("jar", 1.1, 1.05, jar, [(-6.6, 8.2), (7.0, -9.0), (-7.0, -9.8), (3.6, 8.6), (12.2, 1.6)], 44, 0.3, 18, solid=(0.45, 0.95)),
    ]
    lamps = [(x, y, 1.95, 46, 0x8FF4E8, 0.15) for x, y in LAMPS]
    lamps += [(-9.0, 1.0, 2.2, 60, 0x8FF4E8, 0.2), (0, 11.5, 3.4, 90, 0xFFC26B, 0.3), (0, 0, 0.9, 26, 0x5FE8F0, 0.3), (10.6, 8.6, 7.4, 60, 0xFFC26B, 0.3)]
    lamps += [(x, y, 1.7, 22, 0xFFB55C, 0.12) for x, y in ((-7.4, 7.6), (-7.3, -7.0), (7.9, -8.3), (12.0, 2.0))]
    return T.World(
        "school", pieces, sprites, HOURS, ground, far, lamps,
        paints=dict(
            lime=(0xE9E1D0, 0.09, 2.2, 1), coral=(0xF2A98E, 0.14, 5, 1), deep=(0x5C6C7C, 0.18, 4, 1), scratch=(0xE9E2D2, 0.05, 5, 1), verdigris=(0x3E9C8E, 0.18, 5, 1),
            beach=(0xE4C795, 0.12, 2.2, 1), wetsand=(0xB79F7C, 0.14, 2.4, 1), deepwater=(0x1E6E96, 0.14, 3, 1), openwater=(0x3AA6CE, 0.08, 0.2, 1), figleaf=(0x3E8A58, 0.16, 5, 1), terracotta=(0xC46A42, 0.14, 5, 1),
        ),
        grounds=[(0, 0, 10.5), (0, -14, 4), (-6, 0, 7), (6, -3, 8), (3, 7, 6)],
        outside=lambda x, y: not on_land(x, y, 0.5),
    )
