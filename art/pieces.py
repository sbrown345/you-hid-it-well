"""Pieces that more than one world uses. The faces need plain Python only, and the models need Blender."""
import math

import plan as T

try:
    from kit import Move, spin
except ImportError:
    pass


class Block(T.Piece):
    """A box one can stand on: a platform, a step, a flat-roofed hut. A subclass models it."""

    size = (1.0, 1.0, 1.0)
    columns = 1
    reach = (0.4, 0.5)
    top = True
    # How much taller than the size its pictures are, for what stands up from the roof.
    over = 0.0

    def things(self):
        w, d, h = self.size
        t = self.thing()
        t.box(w, d, h + self.over, self.columns, reach=self.reach)
        if self.top:
            t.face("top", (-w / 2, d / 2, h), (w, 0, 0), (0, -d, 0), self.columns, (0.6 + self.over, 0.3))
        return [t]

    def solids(self):
        return [(self.x, self.y, self.turn, *self.size)]


def arch_ring(width, spring, rise, n):
    return [(-math.cos(math.pi * k / n) * width / 2, spring + math.sin(math.pi * k / n) * rise) for k in range(n + 1)]


class Arch(T.Piece):
    """A gate to walk through. From afar it is one picture."""

    kind = "arch"
    width, height, paint, cap = 4.2, 3.3, "stone", "stone"
    rise = 1.05
    crest = 0.55
    # Which of its feet are its own, left and right.
    feet = (-1, 1)

    def things(self):
        out = []
        w, h = self.width, self.height
        for s in self.feet:
            part = "left" if s < 0 else "right"
            t = self.thing(part, s * (w / 2 + 0.55), 0, "span")
            out.append(t.box(1.1, 1.2, h + 1.0, reach=(0.3, 0.3), until=T.SIMPLE))
        t = self.thing("span", head="span")
        up, low = h + 1.0 + self.crest, h - self.rise
        t.face("front", (-w / 2 - 0.02, -0.55, up), (w + 0.04, 0, 0), (0, 0, low - up), 2, (0.3, 0.2), until=T.SIMPLE)
        t.face("back", (w / 2 + 0.02, 0.55, up), (-w - 0.04, 0, 0), (0, 0, low - up), 2, (0.3, 0.2), until=T.SIMPLE)
        ring = arch_ring(w, low, self.rise, 3)
        for i, ((ax, az), (bx, bz)) in enumerate(zip(ring[:-1], ring[1:])):
            t.face(f"under{i}", (ax, -0.55, az), (bx - ax, 0, bz - az), (0, 1.1, 0), 1, (0.25, 0.4), until=T.SIMPLE)
        half = w / 2 + 1.12
        t.face("whole", (-half, 0, up), (2 * half, 0, 0), (0, 0, -up), 1, (1.0, 0.1), True, until=-T.SIMPLE)
        return [*out, t]

    def solids(self):
        out = []
        for s in self.feet:
            at = T.turned(self.x, self.y, self.turn)((s * (self.width / 2 + 0.55), 0, 0))
            out.append((at[0], at[1], self.turn, 1.1, 1.2, self.height + 1.4))
        return out

    def model(self, kit):
        w, h = self.width, self.height
        for s in self.feet:
            base = Move((s * (w / 2 + 0.55), 0, 0))
            for wide, deep, way in ((1.0, 1.1, 0), (1.1, 1.0, 90), (1.0, 1.1, 180), (1.1, 1.0, 270)):
                kit.masonry(wide, h + 0.8, base @ spin(way) @ Move((-wide / 2, -deep / 2, 0)), block=0.5, course=0.36, paint=self.paint)
            kit.box(self.cap, (1.26, 1.36, 0.2), base @ Move((0, 0, h + 0.9)), kit.shade(0.95, 1.1))
        ring = arch_ring(w, h - self.rise, self.rise, 11)
        for (ax, az), (bx, bz) in zip(ring[:-1], ring[1:]):
            a = math.degrees(math.atan2(bz - az, bx - ax))
            kit.box(self.paint, (math.hypot(bx - ax, bz - az) - 0.03, 1.12, 0.36), Move(((ax + bx) / 2, 0, (az + bz) / 2)) @ spin(-a, "Y") @ Move((0, 0, 0.18)), kit.shade(0.8, 1.12))
            x0, x1, low = min(ax, bx), max(ax, bx), min(az, bz) + 0.2
            kit.box(self.paint, (x1 - x0, 0.9, h + 0.9 - low), Move(((ax + bx) / 2, 0, (h + 0.9 + low) / 2)), 0.94)
        kit.box(self.cap, (w + 0.05, 1.2, 0.18), Move((0, 0, h + 0.95)), kit.shade(0.95, 1.1))
        self.crown_model(kit)

    def crown_model(self, kit):
        """What stands on the span, up to `crest` above it."""


class Gable(T.Piece):
    """A house with a ridge from front to back. The front faces -y."""

    size = (5.0, 5.0, 2.7)
    pitch = 0.62
    over, lip = 0.38, 0.35
    # Metres of chimney and the like above the ridge that the front and back pictures take in.
    above = 0.24

    def peak(self):
        return self.size[0] * self.pitch

    def things(self):
        w, d, h = self.size
        t = self.thing()
        peak, over, lip = self.peak(), self.over, self.lip
        top = h + peak + self.above
        wide = w + 2 * over + 0.1
        t.face("front", (-wide / 2, -d / 2, top), (wide, 0, 0), (0, 0, -top), 2, (0.6, 0.7))
        t.face("back", (wide / 2, d / 2, top), (-wide, 0, 0), (0, 0, -top), 2, (0.6, 0.7))
        t.face("east", (w / 2, -d / 2, h + 0.1), (0, d, 0), (0, 0, -h - 0.1), 2, (0.35, 0.7))
        t.face("west", (-w / 2, d / 2, h + 0.1), (0, -d, 0), (0, 0, -h - 0.1), 2, (0.35, 0.7))
        fall = over * peak / (w / 2)
        long = d + 2 * lip
        down = (w / 2 + over, 0, -(peak + fall))
        ridge = h + peak + 0.2
        t.face("slope-east", (0, -long / 2, ridge), (0, long, 0), down, 2, (0.5, 0.4))
        t.face("slope-west", (0, long / 2, ridge), (0, -long, 0), (-down[0], 0, down[2]), 2, (0.5, 0.4))
        return [t]

    def solids(self):
        w, d, h = self.size
        return [(self.x, self.y, self.turn, w + 0.36, d + 0.36, h + self.peak() + 0.2, 2 * self.pitch)]

    def roof_planes(self):
        """Each slope as a plane with its origin on the ridge that faces -y and falls along -z, its length and its fall."""
        w, d, h = self.size
        peak = self.peak()
        run = math.hypot(w / 2 + self.over, peak * (1 + self.over / (w / 2)))
        tilt = math.degrees(math.atan2(w / 2 + self.over, peak * (1 + self.over / (w / 2))))
        return [(Move((0, 0, h + peak + 0.1)) @ spin(turned) @ spin(-tilt, "X"), d + 2 * self.lip, run) for turned in (90, 270)]


class Wall(T.Piece):
    """A low wall from one place to another, one picture for each few metres, seen from both sides."""

    kind = "wall"
    tall, thick, step = 1.2, 0.5, 3.6

    def __init__(self, a, b):
        super().__init__((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
        self.long = math.dist(a, b)
        self.kind = f"{type(self).kind}{self.long:.1f}"

    def things(self):
        n = max(round(self.long / self.step), 1)
        out = []
        for i in range(n):
            t = self.thing(str(i), -self.long / 2 + (i + 0.5) * self.long / n)
            t.face("side", (-self.long / n / 2, 0, self.tall), (self.long / n, 0, 0), (0, 0, -self.tall), 2, (self.thick / 2 + 0.2, self.thick / 2 + 0.2), True)
            out.append(t)
        return out

    def solids(self):
        return [(self.x, self.y, self.turn, self.long, self.thick, self.tall)]


def round_tree(kit, bark="bark", leaf="leaf"):
    kit.lathe(bark, [(0.34, 0), (0.2, 0.5), (0.17, 2.0)], sides=10)
    kit.crown(Move((0, 0, 2.95)), 1.4, 1, 0.92, leaf)
    kit.crown(Move((1.05, 0.2, 2.35)), 0.85, 2, 0.9, leaf)
    kit.crown(Move((-1.0, -0.3, 2.45)), 0.8, 3, 0.9, leaf)


def palm(kit, tall=4.6, fronds=15, dates=True):
    for k in range(12):
        z = tall * k / 12
        lean = 0.35 * (k / 12) ** 2
        kit.lathe("bark", [(0.2 - 0.006 * k, 0), (0.25 - 0.006 * k, tall / 12)], Move((lean, 0, z)), 9, tint=0.8 + 0.3 * (k % 2))
    top = Move((0.35, 0, tall))
    for k in range(fronds):
        a = 360 * k / fronds + kit.rng.uniform(-8, 8)
        lift = kit.rng.uniform(15, 65)
        x, z, up = 0.0, 0.0, math.radians(lift)
        tone = kit.rng.uniform(0.7, 1.15)
        for n in range(8):
            step = 0.27
            nx, nz = x + step * math.cos(up), z + step * math.sin(up)
            half = 0.34 * math.sin(math.pi * (n + 1.2) / 10)
            verts = [(x, -half, z - 0.1), (nx, -half * 0.9, nz - 0.1), (nx, 0, nz + 0.05), (x, 0, z + 0.05), (x, half, z - 0.1), (nx, half * 0.9, nz - 0.1)]
            kit.add("leaf" if k % 2 else "leaf2", verts, [(0, 1, 2, 3), (3, 2, 5, 4)], top @ spin(a), tone * (0.85 + 0.04 * n))
            x, z, up = nx, nz, up - 0.27
    if dates:
        for k in range(9):
            kit.ball("timber", 0.13, top @ spin(40 * k) @ Move((0.24, 0, -0.18 - 0.05 * (k % 3))), rings=5, sides=7, tint=1.3)
