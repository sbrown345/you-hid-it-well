"""The Countless Stones: a village under snow, high on a fell in the north of England, in 1646."""
import math
import random

import plan as T
from pieces import Block, Gable

try:
    import bpy
    import kit as K
    from kit import Move, spin
    from mathutils import Vector, noise

    # Things made of a paint that glows cast no shadow, even where it glows with nothing. The tenth stone and the pyre are there for some hours only, and
    # the floor has one picture for all of them.
    K.GLOWS.update(moonstone=(0x86B4FF, 0.22), moonmark=(0x9CFFE4, 1.5), faggot=(0x000000, 0.0), cloud=(0x000000, 0.0), rubyglass=(0xFF4A3C, 1.1), skyglass=(0x4F8CFF, 1.2))
except ImportError:
    pass

RING, ROUND = (0.0, 28.0), 5.5
HALF = 50.0
# The village green, the church tower's foot, and the middle and half sizes of the frozen tarn.
GREEN, CHURCH = (0.0, -26.0), (-19.0, -27.0)
TARN_AT, TARN_WIDE, TARN_DEEP = (19.6, 15.0), 8.8, 7.2


def on_map(x, y):
    """The snow goes on beyond this, but the picture of it doesn't."""
    return abs(y) < 48 and -29.4 < x < 29.4 or abs(y) < 9.4 and -44 < x < 0


def tarn(x, y):
    """Metres or so to the shore from on the ice, below 0 off it."""
    dx, dy = (x - TARN_AT[0]) / TARN_WIDE, (y - TARN_AT[1]) / TARN_DEEP
    a = math.atan2(dy, dx)
    return (1 + 0.07 * math.sin(3 * a + 1) + 0.05 * math.sin(5 * a) - math.hypot(dx, dy)) * TARN_DEEP


def ring_at(k, r=ROUND):
    """Place k of ten in the ring, clockwise from the north. Place 0 is the gap, and two stones stand a little aside from
    where the last hour's fires burn."""
    a = math.radians(36 * k)
    return RING[0] + r * math.sin(a), RING[1] + r * math.cos(a)


def puff(t):
    """The side of something round: 0 at its edge, 1 from a unit inwards."""
    t = min(max(t, 0.0), 1.0)
    return math.sqrt(1 - (1 - t) ** 2)


def wander(rng, size=1.0):
    """A smooth random line between -1 and 1, with bumps about `size` long."""
    waves = [(rng.uniform(0, 6.3), rng.uniform(1.6, 5.0) / size, w) for w in (0.5, 0.3, 0.2)]
    return lambda x: sum(w * math.sin(f * x + p) for p, f, w in waves)


def sheet(kit, paint, points, at, tint=1.0):
    """A smooth skin over rows of points."""
    n = len(points[0])
    faces = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(points) - 1) for i in range(n - 1)]
    kit.add(paint, [p for row in points for p in row], faces, at, tint, True)


def skin_of_colours(kit, paint, verts, faces, tints):
    """One smooth skin with a tint for each of its points, where `Kit.add` has one for all of them."""
    data = bpy.data.meshes.new(f"{kit.name}-skin")
    data.from_pydata(verts, [], faces)
    data.materials.append(bpy.data.materials[paint])
    data.color_attributes.new("tint", "FLOAT_COLOR", "POINT").data.foreach_set("color", [c for t in tints for c in (*t, 1.0)])
    data.polygons.foreach_set("use_smooth", [True] * len(faces))
    data.update()
    obj = bpy.data.objects.new(data.name, data)
    bpy.context.scene.collection.objects.link(obj)
    K.PARTS.setdefault(kit.name, []).append(obj)


def heap(kit, w, d, h, at, paint="snow", rough=0.05, tint=1.0):
    """Snow that has settled on something flat."""
    n = max(8, min(26, int(max(w, d) / 0.12)))
    a, b, c = wander(kit.rng, 0.7), wander(kit.rng, 0.7), wander(kit.rng, 0.5)
    points = []
    for j in range(n + 1):
        q = math.sin(math.pi * (j / n - 0.5))
        points.append([])
        for i in range(n + 1):
            p = math.sin(math.pi * (i / n - 0.5))
            top = (1 - abs(p) ** 5) ** 0.5 * (1 - abs(q) ** 5) ** 0.5
            points[-1].append((p * (w / 2 + rough * a(q * d)), q * (d / 2 + rough * b(p * w)), h * top * (1 + 0.16 * c(p * w + q * d))))
    sheet(kit, paint, points, at, tint)


def blanket(kit, at, wide, fall, cover=0.68, deep=0.12):
    """Snow on a slope that faces -y and goes down from the origin, with a wandering lower edge."""
    edge, lump, m = wander(kit.rng, 1.3), wander(kit.rng, 0.8), 12
    n = int(wide / 0.11)
    points = []
    for j in range(m + 1):
        s = 1 - (1 - j / m) ** 2
        points.append([])
        for i in range(n + 1):
            x = -wide / 2 + wide * i / n
            low = fall * (cover + 0.13 * edge(x))
            thick = deep * puff((1 - s) * low / 0.24) * puff((wide / 2 - abs(x)) / 0.16) * (1 + 0.2 * lump(x + 2 * s))
            points[-1].append((x, -thick, -s * low))
    sheet(kit, "snow", points, at)


def prism(kit, paint, outline, at, front, back, tint=1.0):
    """A flat shape in x and z, from y = `front` to y = `back`."""
    n = len(outline)
    kit.add(paint, [(x, y, z) for y in (front, back) for x, z in outline], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(k, k + n, (k + 1) % n + n, (k + 1) % n) for k in range(n)], at, tint)


def lancet(w, h, n=6):
    """The outline of a pointed window that stands on the origin."""
    spring = h - w * math.sqrt(3) / 2
    right = [(-w / 2 + w * math.cos(math.radians(60 * k / n)), spring + w * math.sin(math.radians(60 * k / n))) for k in range(n + 1)]
    return [(-w / 2, 0), (w / 2, 0), *right, *[(-x, z) for x, z in right[-2::-1]]]


def framed(kit, outline, at, paint, wide, front, deep, tint=(0.92, 1.1), shut=True):
    for (ax, az), (bx, bz) in zip(outline, outline[1:] + outline[:1] * shut):
        long = math.hypot(bx - ax, bz - az)
        kit.box(paint, (long + wide * 0.55, deep, wide), at @ Move(((ax + bx) / 2, front, (az + bz) / 2)) @ spin(-math.degrees(math.atan2(bz - az, bx - ax)), "Y"), kit.shade(*tint))


def church_window(kit, at, w, h, panes=True):
    prism(kit, "glass", lancet(w, h), at, -0.05, 0.1)
    framed(kit, lancet(w + 0.1, h + 0.08, 4), at @ Move((0, 0, -0.03)), "ashlar", 0.15, -0.08, 0.2)
    if panes:
        for k in range(int(h / 0.36)):
            for s in (-1, 1):
                kit.box("rubyglass" if (k + s) % 4 == 1 else "skyglass", (0.17, 0.03, 0.17), at @ Move((s * w * 0.24, -0.06, 0.26 + 0.36 * k)) @ spin(45, "Y"))
    kit.box("iron", (0.035, 0.05, h - 0.1), at @ Move((0, -0.07, h / 2)))
    heap(kit, w + 0.34, 0.3, 0.13, at @ Move((0, -0.12, -0.02)))


def drift(kit, side, wide, gap=None):
    """Snow blown against the foot of a wall, but for a gap from one x to another. It keeps close to the wall: the floor
    is black under whatever stands out from it, and the wall's picture is flat."""
    x = -wide / 2
    while x < wide / 2:
        r = kit.rng.uniform(0.3, 0.52)
        if abs(x) + 1.35 * r < wide / 2 + 0.05 and (not gap or not gap[0] - r < x < gap[1] + r):
            kit.ball("snow", r, side @ Move((x, 0.03, -0.02)), (1.35, 0.32, kit.rng.uniform(0.5, 0.85)), 0.05, kit.rng.random(), 8, 12)
        x += r * 0.9


def door(kit, at, w, h, wood, frame):
    """A door of planks without the kit's step, which would stand out too far."""
    for k in range(5):
        kit.box(wood, (w / 5 - 0.02, 0.1, h), at @ Move((-w / 2 + (k + 0.5) * w / 5, -0.08, h / 2)), kit.shade(0.8, 1.1))
    for s in (-1, 1):
        kit.box(frame, (0.15, 0.16, h + 0.1), at @ Move((s * (w / 2 + 0.07), -0.1, h / 2)))
    kit.box(frame, (w + 0.5, 0.2, 0.17), at @ Move((0, -0.1, h + 0.1)))
    kit.box("iron", (w * 0.8, 0.03, 0.06), at @ Move((-w * 0.08, -0.14, h * 0.22)))
    kit.box("iron", (w * 0.8, 0.03, 0.06), at @ Move((-w * 0.08, -0.14, h * 0.78)))
    kit.ball("gold", 0.055, at @ Move((w * 0.32, -0.16, h * 0.48)))


def icicles(kit, side, wide, z, n):
    for _ in range(n):
        long = kit.rng.uniform(0.12, 0.34)
        kit.lathe("ice", [(0.004, -long), (0.035, 0)], side @ Move((kit.rng.uniform(-wide / 2, wide / 2), 0, z)), 6)


def thatch(kit, at, long, fall):
    for k, (inset, tone) in enumerate(((0.0, 0.94), (0.05, 0.7), (0.09, 0.82))):
        kit.box("thatch", (long - inset * 2, 0.1, fall - inset), at @ Move((0, 0.05 + 0.1 * k, -(fall - inset) / 2)), tone)
    rows = 3
    for j in range(rows):
        n = int(long / 0.17)
        for k in range(n):
            low = (j + 1) * fall / rows + kit.rng.uniform(-0.09, 0.03)
            tall = fall / rows * (1.1 if j else 0.85)
            kit.box("thatch", (long / n + 0.01, 0.07, tall), at @ Move((-long / 2 + (k + 0.5) * long / n, -0.02 - 0.02 * (j < rows - 1), -low + tall / 2)) @ spin(-2, "X"), kit.shade(0.78, 1.14))
    # A rope of straw holds the eaves down.
    for k in range(int(long / 0.3)):
        kit.box("timber", (0.05, 0.05, 0.42), at @ Move((-long / 2 + 0.2 + k * 0.3, -0.07, -fall + 0.34)) @ spin(38 if k % 2 else -38, "Y"), 0.9)


def slates(color):
    def lay(kit, at, long, fall):
        kit.box("dark", (long - 0.06, 0.16, fall - 0.05), at @ Move((0, 0.1, -fall / 2)))
        kit.tiles(color, at @ Move((-long / 2, 0, 0)), long, fall, 0.34, 0.34)
    return lay


class House(Gable):
    """A gabled house under snow. Its two sides are alike, and so are its two slopes, so each pair shares one paint."""

    over, lip, above, pitch = 0.36, 0.32, 0.5, 0.82
    wall, footing, corner = "limewash", "fieldstone", "fieldstone"
    roof = staticmethod(thatch)
    cover = 0.66
    # The walls are of stones, not smooth.
    rubble = False

    def things(self):
        [t] = super().things()
        for f in t.faces:
            part = f["paint"].rsplit("-", 1)
            if part[1] in ("east", "west"):
                f["paint"] = part[0] + "-" + ("slope" if part[0].endswith("slope") else "side")
                if not part[0].endswith("slope"):
                    f["reach"] = (0.62, 0.7)
        return [t]

    def twice(self, kit, name, places, make):
        for at in places:
            kit.rng = random.Random(self.kind + name)
            make(at)

    def model(self, kit):
        w, d, h = self.size
        peak = self.peak()
        shape = [(-w / 2, 0), (w / 2, 0), (w / 2, h), (0, h + peak), (-w / 2, h)]
        prism(kit, self.wall if not self.rubble else "mortar", shape, Move((0, 0, 0)), -d / 2 + 0.03, d / 2 - 0.03)
        fore, aft = Move((0, -d / 2, 0)), spin(180) @ Move((0, -d / 2, 0))
        sides = [spin(turn) @ Move((0, -w / 2, 0)) for turn in (90, 270)]
        self.twice(kit, "gable", (fore, aft), lambda at: self.dress(kit, at, w, True))
        self.twice(kit, "side", sides, lambda at: self.dress(kit, at, d, False))
        self.twice(kit, "roof", [plane[0] for plane in self.roof_planes()], lambda at: self.lay(kit, at))
        long = d + 2 * self.lip
        kit.lathe("snow", [(0.02, 0.02), (0.15, 0.05), (0.21, 0.2), *[(0.19 + 0.03 * math.sin(2.1 * k), 0.2 + (long - 0.4) * k / 14) for k in range(1, 14)], (0.21, long - 0.2), (0.15, long - 0.05), (0.02, long - 0.02)], Move((0, -long / 2, h + peak + 0.14)) @ spin(-90, "X"), 12)
        self.front(kit, fore)
        self.back(kit, aft)
        self.twice(kit, "windows", sides, lambda at: self.side(kit, at))
        drift(kit, fore, w, (-0.8, 0.8))
        drift(kit, aft, w)
        self.twice(kit, "drift", sides, lambda at: drift(kit, at, d))

    def lay(self, kit, at):
        _, long, fall = self.roof_planes()[0]
        self.roof(kit, at, long, fall)
        blanket(kit, at @ Move((0, -0.05, 0)), long - 0.06, fall, self.cover)

    def dress(self, kit, at, wide, gabled):
        """The stones of one wall."""
        w, d, h = self.size
        course = 0.3
        if self.rubble:
            rows = round((h + (self.peak() if gabled else 0)) / course)
            for j in range(rows):
                z = j * course
                half = wide / 2 if z + course < h + 0.05 or not gabled else wide / 2 * (1 - (z + course / 2 - h) / self.peak())
                if half > 0.15:
                    kit.masonry(2 * half, course, at @ Move((-half, 0, z)), block=0.5, course=course, paint=self.wall)
            return
        kit.masonry(wide + 0.1, 0.45, at @ Move((-wide / 2 - 0.05, -0.02, 0)), block=0.5, course=0.24, paint=self.footing)
        for s in (-1, 1):
            for j in range(int((h - 0.5) / 0.3)):
                long = 0.42 if j % 2 else 0.27
                kit.box(self.corner, (long, 0.1, 0.27), at @ Move((s * (wide / 2 - long / 2 + 0.03), -0.02, 0.6 + 0.3 * j)), kit.shade())

    def sill(self, kit, at, w, h):
        heap(kit, w + 0.3, 0.26, 0.12, at @ Move((0, -0.14, -h / 2 + 0.01)))
        heap(kit, w + 0.26, 0.2, 0.09, at @ Move((0, -0.1, h / 2 + 0.07)))

    def front(self, kit, at):
        pass

    def back(self, kit, at):
        pass

    def side(self, kit, at):
        pass


def lantern_on(kit, at):
    kit.rod("iron", (0, 0, 0.3), (0, -0.28, 0.34), 0.025, 0.02, at)
    kit.box("lamp", (0.15, 0.15, 0.22), at @ Move((0, -0.28, 0.08)))
    kit.box("iron", (0.2, 0.2, 0.04), at @ Move((0, -0.28, -0.05)))
    kit.lathe("iron", [(0.15, 0.2), (0.03, 0.32)], at @ Move((0, -0.28, 0)), 4, False)


class Nan(House):
    kind, size, pitch = "nan", (5.0, 4.8, 2.2), 0.52

    def front(self, kit, at):
        door(kit, at, 0.98, 1.8, "madder", "timber")
        kit.box("timber", (1.6, 0.2, 0.18), at @ Move((0, -0.08, 1.98)))
        heap(kit, 1.6, 0.36, 0.13, at @ Move((0, -0.12, 2.06)))
        # A horseshoe over the door, and holly round the glass above it.
        for k in range(9):
            a = math.radians(-140 + 35 * k)
            kit.ball("gold", 0.035, at @ Move((0.13 * math.sin(a), -0.21, 2.0 + 0.117 * math.cos(a))), rings=4, sides=6)
        up = at @ Move((0, 0, self.size[2] + 0.72))
        kit.lathe("glass", [(0.3, 0), (0.3, 0.1)], up @ Move((0, 0.02, 0)) @ spin(90, "X"), 18, smooth=False)
        for bar in (0, 90):
            kit.box("timber", (0.6, 0.05, 0.045), up @ Move((0, -0.09, 0)) @ spin(bar, "Y"))
        for k in range(18):
            a = 20 * k
            kit.ball("holly", 0.12, up @ spin(a, "Y") @ Move((0, -0.1, 0.38)), (1, 0.7, 0.8), 0.1, k, 5, 7, kit.shade(0.7, 1.2))
            if k % 3 == 0:
                kit.ball("berry", 0.055, up @ spin(a, "Y") @ Move((0, -0.2, 0.37)), rings=5, sides=7)
        for s in (-1, 1):
            pane = at @ Move((s * 1.62, 0, 1.32))
            kit.window(pane, 0.64, 0.78, "woad")
            self.sill(kit, pane, 0.64, 0.78)
        lantern_on(kit, at @ Move((0.78, -0.02, 1.55)))
        # Herbs hung up to dry, and a broom.
        for k in range(4):
            kit.lathe(("sage", "violet", "sage", "straw")[k], [(0.02, 0), (0.09, -0.12), (0.05, -0.36)], at @ Move((-0.98 + 0.13 * k, -0.12, 2.12)), 7, tint=kit.shade())
        kit.rod("plank", (2.25, -0.3, 0.35), (2.13, -0.12, 1.5), 0.03, 0.025, at)
        kit.lathe("straw", [(0.16, 0), (0.12, 0.25), (0.04, 0.42)], at @ Move((2.27, -0.32, 0.02)) @ spin(-6, "Y"), 9)

    def side(self, kit, at):
        for x in (-1.15, 1.15):
            pane = at @ Move((x, 0, 1.3))
            kit.window(pane, 0.64, 0.78, "woad")
            self.sill(kit, pane, 0.64, 0.78)
        for row in range(3):
            for k in range(6 - row):
                kit.lathe("log", [(0.115, 0), (0.115, 0.34)], at @ Move((-0.55 + 0.22 * k + 0.11 * row, 0.2, 0.14 + 0.2 * row)) @ spin(90, "X"), 9, False, tint=kit.shade(0.75, 1.15))
        heap(kit, 1.15, 0.36, 0.12, at @ Move((0.0, -0.06, 0.62)))
        icicles(kit, at @ Move((0, -0.32, 0)), 4.4, 1.84, 16)


class Cottage(House):
    kind, size, pitch = "cottage", (4.3, 4.3, 2.1), 0.7
    rubble, wall = True, "fieldstone"

    def front(self, kit, at):
        door(kit, at, 0.95, 1.7, "teal", "ashlar")
        heap(kit, 1.4, 0.34, 0.12, at @ Move((0, -0.12, 1.88)))
        for s in (-1, 1):
            pane = at @ Move((s * 1.36, -0.04, 1.3))
            kit.window(pane, 0.6, 0.72, None, "ashlar")
            self.sill(kit, pane, 0.6, 0.72)
        pane = at @ Move((0, -0.04, 2.95))
        kit.window(pane, 0.5, 0.56, None, "ashlar")
        self.sill(kit, pane, 0.5, 0.56)

    def side(self, kit, at):
        for x in (-1.0, 1.0):
            pane = at @ Move((x, -0.04, 1.25))
            kit.window(pane, 0.6, 0.7, "teal", "timber")
            self.sill(kit, pane, 0.6, 0.7)
        icicles(kit, at @ Move((0, -0.32, 0)), 4.0, 1.86, 14)


class Vicarage(House):
    kind, size, pitch = "vicarage", (5.8, 4.8, 3.5), 0.56
    rubble, wall = True, "redstone"
    roof = staticmethod(slates("slate"))
    cover = 0.6

    def front(self, kit, at):
        door(kit, at, 1.1, 1.85, "holly", "ashlar")
        # A porch of stone with snow on it.
        for s in (-1, 1):
            kit.box("ashlar", (0.24, 0.2, 2.05), at @ Move((s * 0.84, -0.1, 1.02)), kit.shade(0.95, 1.08))
        prism(kit, "ashlar", [(-1.12, 2.02), (1.12, 2.02), (0, 2.62)], at, -0.36, 0.0)
        kit.ball("gold", 0.11, at @ Move((0, -0.38, 2.22)), (1, 0.4, 1))
        for s in (-1, 1):
            blanket(kit, at @ Move((0, -0.18, 2.66)) @ spin(s * 90) @ spin(-62, "X"), 0.4, 1.34, 0.9, 0.1)
        for z, h, places in ((1.25, 0.95, (-1.95, 1.95)), (2.95, 0.85, (-1.95, 0, 1.95))):
            for x in places:
                pane = at @ Move((x, -0.05, z + (0.22 if x == 0 else 0)))
                kit.window(pane, 0.72, h, None, "ashlar")
                self.sill(kit, pane, 0.72, h)
        up = at @ Move((0, -0.05, 4.55))
        kit.lathe("glass", [(0.26, 0), (0.26, 0.1)], up @ Move((0, 0.02, 0)) @ spin(90, "X"), 16, smooth=False)
        for k in range(12):
            kit.box("ashlar", (0.17, 0.16, 0.12), up @ spin(30 * k, "Y") @ Move((0, -0.05, 0.33)), kit.shade(0.92, 1.1))

    def side(self, kit, at):
        for z in (1.25, 2.8):
            for x in (-1.35, 1.35):
                pane = at @ Move((x, -0.05, z))
                kit.window(pane, 0.7, 0.9, None, "ashlar")
                self.sill(kit, pane, 0.7, 0.9)
        icicles(kit, at @ Move((0, -0.32, 0)), 4.5, 3.24, 14)


class Nave(House):
    kind, size, pitch, lip, over = "nave", (4.3, 4.4, 2.9), 0.8, 0.24, 0.3
    rubble, wall = True, "ashlar"
    roof = staticmethod(slates("slate"))
    cover = 0.6

    def side(self, kit, at):
        for x in (-1.05, 1.05):
            church_window(kit, at @ Move((x, -0.05, 0.95)), 0.72, 1.6)
        for x in (-2.0, 0, 2.0):
            kit.box("ashlar", (0.36, 0.2, 1.9), at @ Move((x, -0.08, 0.95)), kit.shade(0.95, 1.08))
            heap(kit, 0.44, 0.3, 0.2, at @ Move((x, -0.08, 1.88)))

    def back(self, kit, at):
        church_window(kit, at @ Move((0, -0.05, 1.1)), 1.5, 2.6)


class Tower(Block):
    """The church's tower. Its spire is a sprite on the roof."""

    kind, size, columns, over, reach = "tower", (2.9, 2.9, 5.3), 2, 0.62, (0.6, 0.6)

    def model(self, kit):
        w, d, h = self.size
        kit.box("mortar", (w, d, h), Move((0, 0, h / 2)))
        kit.around(w, d, h, paint="ashlar", block=0.62, course=0.36)
        kit.around(w + 0.1, d + 0.1, 0.6, paint="fieldstone", block=0.6, course=0.3)
        for turn in range(0, 360, 90):
            side = spin(turn) @ Move((0, -d / 2, 0))
            for z in (3.15, h - 0.08):
                kit.box("ashlar", (w + 0.3, 0.3, 0.2), side @ Move((0, -0.02, z)), kit.shade(0.98, 1.1))
                heap(kit, w + 0.3, 0.3, 0.1, side @ Move((0, -0.04, z + 0.09)))
            for s in (-1, 1):
                church_window(kit, side @ Move((s * 0.52, -0.05, 3.62)), 0.56, 1.25, False)
            for s in (-1, 1):
                pinnacle = side @ Move((s * (w / 2 - 0.12), 0.12, h))
                kit.box("ashlar", (0.3, 0.3, 0.34), pinnacle @ Move((0, 0, 0.17)), 1.02)
                heap(kit, 0.36, 0.36, 0.2, pinnacle @ Move((0, 0, 0.33)))
            if turn:
                church_window(kit, side @ Move((0, -0.05, 1.1)), 0.7, 1.6)
            drift(kit, side, w, None if turn else (-0.8, 0.8))
        heap(kit, w - 0.2, d - 0.2, 0.14, Move((0, 0, h - 0.02)))
        way_in = Move((0, -d / 2 - 0.05, 0))
        prism(kit, "madder", lancet(1.2, 2.15), way_in, -0.06, 0.1)
        for x in (-0.36, -0.12, 0.12, 0.36):
            kit.box("dark", (0.03, 0.03, 1.6), way_in @ Move((x, -0.07, 0.8)))
        for z in (0.5, 1.3):
            kit.box("iron", (1.1, 0.04, 0.09), way_in @ Move((0, -0.08, z)))
        framed(kit, lancet(1.36, 2.3, 4), way_in, "ashlar", 0.24, -0.04, 0.22, (1.0, 1.14))
        framed(kit, lancet(1.8, 2.66, 4)[2:-1], way_in, "redstone", 0.2, -0.06, 0.26, (0.9, 1.1), False)
        lantern_on(kit, way_in @ Move((1.08, 0, 1.55)))


class DryWall(Block):
    """A length of drystone wall. All of them are alike, so they share their paints."""

    kind, size, columns, over, reach = "drywall", (3.24, 0.56, 1.05), 2, 0.2, (0.35, 0.4)

    def __init__(self, a, b, ends=()):
        super().__init__((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
        self.ends = ends

    def things(self):
        [t] = super().things()
        t.faces = [f for f in t.faces if f["paint"].endswith(("front", "back", "top", *self.ends))]
        return [t]

    def model(self, kit):
        w, d, h = self.size
        kit.box("fieldstone", (w, d - 0.2, h - 0.1), Move((0, 0, h / 2 - 0.05)), 0.4)
        for turn in (0, 180):
            side = spin(turn) @ Move((0, -d / 2 + 0.1, 0))
            for j in range(4):
                x = -w / 2
                while x < w / 2 - 0.05:
                    long = min(kit.rng.uniform(0.26, 0.58), w / 2 - x)
                    kit.ball("fieldstone", 0.5, side @ Move((x + long / 2, 0, 0.12 + 0.215 * j)), (long * 1.08, 0.34, 0.25), 0.06, kit.rng.random(), 7, 10, kit.shade(0.72, 1.16))
                    x += long
        for turn in (90, 270):
            for j in range(4):
                kit.ball("fieldstone", 0.5, spin(turn) @ Move((0, -w / 2 + 0.12, 0.12 + 0.215 * j)), (0.5, 0.3, 0.25), 0.06, j, 7, 10, kit.shade(0.8, 1.1))
        x = -w / 2 + 0.1
        while x < w / 2 - 0.05:
            kit.ball("fieldstone", 0.2, Move((x, 0, h - 0.12)) @ spin(kit.rng.uniform(-12, 12), "Y"), (0.5, 1.4, 0.9), 0.05, kit.rng.random(), 7, 10, kit.shade(0.75, 1.12))
            x += 0.22
        heap(kit, w + 0.02, d + 0.04, 0.24, Move((0, 0, h - 0.07)), rough=0.07)
        for turn in (0, 180):
            drift(kit, spin(turn) @ Move((0, -d / 2 + 0.14, 0)), w - 0.3)


class Logs(Block):
    """Split logs in a stack, their ends to the front."""

    kind, size, columns, reach = "logs", (2.7, 1.05, 1.3), 2, (0.35, 0.4)
    over = 0.22

    def model(self, kit):
        w, d, h = self.size
        kit.box("dark", (w - 0.3, d - 0.2, h - 0.15), Move((0, 0, h / 2)))
        for s in (-1, 1):
            for y in (-0.36, 0.36):
                kit.rod("timber", (s * (w / 2 - 0.07), y, 0), (s * (w / 2 - 0.02), y, h + 0.1), 0.07, 0.06)
        for j in range(6):
            for k in range(11):
                x, z = -w / 2 + 0.24 + 0.22 * k + 0.11 * (j % 2), 0.13 + 0.2 * j
                if x > w / 2 - 0.16:
                    continue
                r, out = kit.rng.uniform(0.1, 0.118), kit.rng.uniform(-0.04, 0.03)
                kit.lathe("bark", [(r, 0), (r, d)], Move((x, d / 2 + out, z)) @ spin(90, "X"), 9, False)
                for y in (-d / 2 + out - 0.005, d / 2 + out + 0.005):
                    kit.lathe("log", [(r * 0.86, -0.01), (r * 0.86, 0.01)], Move((x, y, z)) @ spin(90, "X"), 9, False, tint=kit.shade(0.72, 1.16))
        heap(kit, w + 0.05, d + 0.12, 0.26, Move((0, 0, h - 0.08)), rough=0.07)


# What always faces the camera.


def rough_stone(tall, wide, deep, lean=0.0, top=0.72, seed=1, squarish=0.75):
    """A standing stone's surface, as a place for each angle and each height from 0 to 1."""
    r = random.Random(seed)
    bumps = [(r.uniform(0, 6.3), r.uniform(0, 6.3), n) for n in (1, 2, 3)]

    def at(a, t, out=0.0):
        swell = (1.0 + 0.1 * math.sin(3.2 * t + 0.3)) * (1 - (1 - top) * t ** 1.6)
        swell *= puff((1.04 - t) / 0.2) if t > 0.84 else 1
        swell *= 1 + 0.045 * sum(math.sin(n * a + p) * math.cos(2.6 * n * t + q) for p, q, n in bumps)
        c, s = math.cos(a), math.sin(a)
        box = (abs(c) ** 3 + abs(s) ** 3) ** (-1 / 3)
        q = swell * (1 + (box - 1) * squarish) + out / wide * 2
        return (q * wide / 2 * c + lean * t * tall, q * deep / 2 * s, tall * t * (1 + 0.03 * math.sin(a + 1)))

    return at


def spiral(turns, n, size):
    return [(size * (k / n) * math.sin(turns * 6.283 * k / n), size * (k / n) * math.cos(turns * 6.283 * k / n)) for k in range(n + 1)]


def circle(r, n=20):
    return [(r * math.sin(6.283 * k / n), r * math.cos(6.283 * k / n)) for k in range(n + 1)]


def standing_stone(kit, at, tall, marks, body="menhir", mark="carving", cap="snow", moss=True, wide=1.2, thick=0.036):
    """`marks` are lines cut in the stone: an angle, a height, and points across and up from there, in metres."""
    rows, sides = 22, 28
    for band in range(rows):
        lower, upper = band / rows, (band + 1) / rows
        tone = 0.62 + 0.42 * min(1, lower * 2.2) + 0.05 * math.sin(band * 1.7)
        sheet(kit, body, [[at(6.283 * k / sides, t) for k in range(sides + 1)] for t in (lower, upper)], None, (tone, tone, tone * 1.02))
    kit.add(body, [at(6.283 * k / sides, 1.0) for k in range(sides)], [tuple(range(sides))])
    for angle, height, points in marks:
        line = [at(math.radians(angle) + x * 2 / wide, height + z / tall, -0.012) for x, z in points]
        for a, b in zip(line[:-1], line[1:]):
            if math.dist(a, b) > 0.004:
                kit.rod(mark, a, b, thick, thick, sides=6)
        for p in line[:: max(1, len(line) // 40)]:
            kit.ball(mark, thick * 1.02, Move(p), rings=5, sides=7)
    if moss:
        for k in range(8):
            a, t = kit.rng.uniform(0, 6.28), kit.rng.uniform(0.05, 0.8)
            kit.ball(kit.rng.choice(("lichen", "moss")), kit.rng.uniform(0.07, 0.17), Move(at(a, t, -0.02)) @ spin(math.degrees(a)), (0.16, 1, 0.8), 0.18, k, 6, 11, kit.shade())
    # Snow on its head, running down a little way, and at its foot.
    drip = wander(random.Random(tall), 0.8)
    n = 32
    edge = lambda k: 0.86 + 0.045 * drip(3 * math.sin(6.283 * k / n)) + 0.035 * drip(3 * math.cos(6.283 * k / n))
    skin = []
    for j in range(9):
        s = j / 8
        skin.append([])
        for k in range(n + 1):
            t = edge(k) + (1.0 - edge(k)) * s
            x, y, z = at(6.283 * k / n, t, 0.0)
            cx, cy, _ = at(0, t, -wide / 2)
            grow = 1 + 0.13 * puff(s / 0.35)
            skin[-1].append((cx + (x - cx) * grow, y * grow, z + 0.12 * puff(s)))
    mid = [sum(p[i] for p in skin[-1]) / len(skin[-1]) for i in range(3)]
    skin.append([tuple(mid[i] + (p[i] - mid[i]) * 0.5 + (0.06 if i == 2 else 0) for i in range(3)) for p in skin[-1]])
    skin.append([(mid[0], mid[1], mid[2] + 0.08)] * (n + 1))
    sheet(kit, cap, skin, None)
    if cap == "snow":
        for k in range(9):
            a = 0.698 * k
            kit.ball("snow", 0.21, Move((wide * 0.44 * math.cos(a), wide * 0.36 * math.sin(a), -0.02)), (1.2, 1.1, 0.6), 0.06, k, 7, 10)


FOUR = (-90, 0, 90, 180)


def tall_stone(kit):
    at = rough_stone(2.5, 1.15, 0.95, 0.04, 0.66, 3)
    standing_stone(kit, at, 2.5, [(a, 0.6, spiral(2.4, 46, 0.36)) for a in FOUR] + [(a, 0.27, circle(0.1)) for a in FOUR])


def broad_stone(kit):
    at = rough_stone(1.75, 1.5, 1.2, -0.02, 0.8, 8)
    rings = [(a, 0.5, circle(r)) for a in FOUR for r in (0.09, 0.22, 0.35)]
    standing_stone(kit, at, 1.75, rings + [(a, 0.5, [(0, -0.09), (0.03, -0.55)]) for a in FOUR], wide=1.5)


def leaning_stone(kit):
    at = rough_stone(2.1, 1.15, 0.9, 0.12, 0.5, 14, 0.5)
    cups = [(x, z) for x, z in ((-0.22, 0.2), (0.05, 0.28), (0.25, 0.08), (-0.12, -0.08), (0.14, -0.24), (-0.24, -0.36), (0.02, -0.5))]
    standing_stone(kit, at, 2.1, [(a, 0.52, [(x + p * 0.5, z + q * 0.5) for p, q in circle(0.1, 10)]) for a in FOUR for x, z in cups])


def tenth_stone(kit):
    """The stone that comes with the moon. The ear on it is the one on the Vault's door."""
    at = rough_stone(2.55, 1.2, 1.0, 0.0, 0.7, 21)
    ear = [((0.52 - 0.012 * k) * 0.62 * math.sin(-2.4 + k * 0.235) * 0.72, (0.52 - 0.012 * k) * 0.62 * math.cos(-2.4 + k * 0.235)) for k in range(22)]
    inner = [(0.17 * 0.8 * math.sin(-1.6 + k * 0.3), 0.04 + 0.17 * math.cos(-1.6 + k * 0.3)) for k in range(12)]
    marks = [(-90, 0.6, ear), (-90, 0.6, inner)] + [(a, 0.55, spiral(2.4, 40, 0.34)) for a in FOUR[1:]] + [(a, 0.22, circle(0.09)) for a in FOUR]
    standing_stone(kit, at, 2.55, marks, "moonstone", "moonmark", "moonstone", False)
    for k in range(26):
        a, t = kit.rng.uniform(0, 6.28), kit.rng.uniform(0.02, 0.9)
        kit.ball("moonmark", kit.rng.uniform(0.012, 0.028), Move(at(a, t, 0.01)), rings=4, sides=6)


def spire(kit):
    """Eight sides of slate under snow, and a gold cock."""
    high, foot = 2.95, 1.34
    rows = 9
    for j in range(rows):
        r0, r1 = foot * (1 - j / rows), foot * (1 - (j + 1) / rows)
        for k in range(8):
            for half in (0, 1):
                a, b = math.radians(45 * k + 22.5 * half), math.radians(45 * k + 22.5 * (half + 1))
                corner = lambda r, t: r / math.cos((t - math.radians(45 * k + 22.5)))
                lip = 1.03
                verts = [(corner(r, t) * math.cos(t), corner(r, t) * math.sin(t), z) for r, t, z in ((r0 * lip, a, high * j / rows), (r0 * lip, b, high * j / rows), (r1 * lip * 0.98, b, high * (j + 1) / rows), (r1 * lip * 0.98, a, high * (j + 1) / rows))]
                kit.add("slate", verts, [(0, 1, 2, 3)], None, kit.shade(0.74, 1.14))
    n = 64
    ragged = wander(kit.rng, 0.4)
    top = [0.36 + 0.13 * ragged(4 * math.sin(6.283 * k / n)) + 0.12 * math.sin(8 * 6.283 * k / n + 0.7) for k in range(n)]
    top.append(top[0])
    skin = []
    for j in range(9):
        s = j / 8
        skin.append([])
        for k in range(n + 1):
            a, t = 6.283 * k / n, s * top[k]
            r = foot * (1 - t) * 1.05 + 0.11 * puff((1 - s) / 0.3)
            skin[-1].append((r * math.cos(a), r * math.sin(a), high * t))
    sheet(kit, "snow", skin, None)
    kit.lathe("snow", [(0.24, high * 0.86), (0.17, high * 0.93), (0.06, high * 1.0)], sides=12)
    kit.lathe("gold", [(0.05, high - 0.05), (0.045, high + 0.12), (0.13, high + 0.2), (0.045, high + 0.29), (0.03, high + 0.45)], sides=12)
    cock = [(-0.36, 0.3), (-0.22, 0.12), (-0.05, 0.05), (0.14, 0.1), (0.2, 0.3), (0.34, 0.36), (0.24, 0.44), (0.16, 0.54), (0.09, 0.42), (0.02, 0.24), (-0.14, 0.24), (-0.22, 0.5)]
    prism(kit, "gold", cock, Move((0, 0, high + 0.38)), -0.03, 0.03)


def chimney(kit):
    kit.box("mortar", (0.62, 0.62, 1.0), Move((0, 0, 0.5)))
    kit.around(0.66, 0.66, 1.0, paint="fieldstone", block=0.34, course=0.2, deep=0.08)
    kit.box("ashlar", (0.86, 0.86, 0.13), Move((0, 0, 1.03)))
    heap(kit, 0.88, 0.88, 0.17, Move((0, 0, 1.08)))
    kit.lathe("clay", [(0.17, 1.1), (0.15, 1.42), (0.19, 1.46), (0.19, 1.52)], sides=14)
    kit.lathe("black", [(0.14, 1.521), (0.01, 1.522)], sides=14)
    kit.lathe("snow", [(0.38, -0.05), (0.36, 0.06), (0.3, 0.14)], sides=14)


def snowy_crown(kit, at, r, seed, tall, color, clumps=90):
    kit.crown(at, r, seed, tall, color, clumps)
    q = random.Random(seed + 40)
    for n in range(clumps):
        z = 1 - 2 * (n + 0.5) / clumps
        if z < 0.12:
            break
        a, s = n * 2.399963, math.sqrt(1 - z * z)
        if q.random() < 0.35 + 0.65 * z:
            kit.ball("snow", r * q.uniform(0.2, 0.3), at @ Move((s * math.cos(a) * r * 0.9, s * math.sin(a) * r * 0.9, z * r * 0.93 * tall + 0.07 * r)), (1.1, 1.1, 0.62), 0.08, n, 6, 9)


def yew(kit):
    for k in range(8):
        a = math.radians(45 * k + 10)
        kit.rod("yewbark", (0.62 * math.cos(a), 0.62 * math.sin(a), -0.05), (0.2 * math.cos(a), 0.2 * math.sin(a), 1.3), 0.13, 0.2, tint=0.8 + 0.06 * (k % 5))
    kit.lathe("yewbark", [(0.36, 0.5), (0.34, 1.6), (0.3, 2.4)], sides=12)
    for dx, dy, z, r, seed in ((1.45, 0.3, 2.05, 1.05, 2), (-1.45, -0.2, 2.1, 1.1, 3), (0.2, 1.4, 2.1, 1.05, 5), (-0.1, -1.4, 2.0, 1.0, 6), (0, 0, 3.0, 1.55, 1)):
        snowy_crown(kit, Move((dx, dy, z)), r, seed, 0.82, "yew", 80)
    for k in range(34):
        a, z = kit.rng.uniform(0, 6.28), kit.rng.uniform(1.5, 3.3)
        out = 2.35 if z < 2.4 else 1.62
        kit.ball("berry", 0.075, Move((out * math.cos(a), out * math.sin(a), z)), rings=5, sides=7)
    # The crow's nest.
    for k in range(34):
        a, tip = kit.rng.uniform(0, 6.28), kit.rng.uniform(1.7, 2.5)
        z = 4.36 + kit.rng.uniform(0, 0.24)
        kit.rod("bark", (0.42 * math.cos(a), 0.42 * math.sin(a), z), (0.46 * math.cos(a + tip), 0.46 * math.sin(a + tip), z + 0.05), 0.035, 0.025, tint=kit.shade(0.6, 1.2))
    kit.lathe("dark", [(0.3, 4.24), (0.46, 4.4), (0.44, 4.52)], sides=14)


def fir(kit):
    kit.lathe("bark", [(0.24, -0.05), (0.18, 0.8)], sides=9)
    for j, (r, z, h) in enumerate(((1.4, 0.55, 1.5), (1.16, 1.35, 1.35), (0.9, 2.15, 1.2), (0.62, 2.9, 1.15))):
        scallop = lambda a, i: 1 + (0.09 * math.sin(9 * a + 2 * j) if i < 2 else 0)
        kit.lathe("fir", [(r * 0.55, z + 0.1), (r, z - 0.05), (r * 0.8, z + 0.3 * h), (0.05, z + h)], sides=36, wave=scallop, tint=0.8 + 0.09 * j)
        spread = lambda a, i: 1 + 0.17 * (1 - i / 4) * math.sin(5 * a + j) + 0.08 * (1 - i / 4) * math.sin(11 * a + 2 * j)
        kit.lathe("snow", [(r * 0.66, z + 0.38 * h), (r * 0.74, z + 0.41 * h), (r * 0.56, z + 0.56 * h), (r * 0.33, z + 0.76 * h), (0.05, z + h + 0.07)], sides=36, wave=spread, caps=False)
    kit.ball("snow", 0.13, Move((0, 0, 4.06)), rings=6, sides=9)
    for k in range(8):
        kit.ball("snow", 0.26, spin(45 * k) @ Move((0.32, 0, 0)), (1.2, 1.2, 0.5), 0.06, k, 6, 9)


def snowman(kit):
    kit.ball("snow", 0.62, Move((0, 0, 0.46)), (1.05, 1.02, 0.9), 0.03, 1, 14, 20)
    kit.ball("snow", 0.45, Move((0, 0, 1.18)), (1, 1, 0.94), 0.03, 2, 14, 20)
    kit.ball("snow", 0.33, Move((0, 0, 1.73)), (1, 1, 0.98), 0.02, 3, 14, 20)
    for s in (-1, 1):
        kit.ball("black", 0.055, Move((s * 0.12, -0.29, 1.82)), rings=6, sides=8)
        kit.ball("rose", 0.06, Move((s * 0.2, -0.26, 1.68)), (1, 0.4, 0.8), rings=6, sides=8)
    for k in range(5):
        a = -0.62 + 0.31 * k
        kit.ball("black", 0.026, Move((0.17 * math.sin(a), -0.315, 1.7 - 0.13 * math.cos(a))), rings=5, sides=6)
    kit.lathe("carrot", [(0.066, 0), (0.05, 0.16), (0.008, 0.38)], Move((0, -0.29, 1.74)) @ spin(80, "X") @ spin(8, "Y"), 10)
    for k in range(3):
        kit.ball("black", 0.05, Move((0, -0.45 + 0.02 * k, 1.38 - 0.18 * k)), (1, 0.6, 1), rings=5, sides=8)
    kit.lathe("madder", [(0.3, 1.42), (0.37, 1.46), (0.37, 1.54), (0.28, 1.59)], sides=20)
    kit.box("madder", (0.17, 0.09, 0.5), Move((0.2, -0.43, 1.22)) @ spin(-9, "Y"))
    for k in range(3):
        kit.box("gold", (0.175, 0.1, 0.05), Move((0.2, -0.43, 1.22)) @ spin(-9, "Y") @ Move((0, 0, -0.18 + 0.15 * k)))
    # A bishop needs a proper hat.
    kit.lathe("felt", [(0.5, 1.98), (0.5, 2.03), (0.31, 2.05), (0.27, 2.42), (0.24, 2.46), (0.02, 2.47)], Move((0.0, 0, 0.0)) @ spin(-4, "Y"), 22)
    kit.lathe("gold", [(0.312, 2.06), (0.302, 2.15)], spin(-4, "Y"), 22)
    heap(kit, 0.5, 0.5, 0.1, Move((-0.17, 0, 2.44)))
    for s in (-1, 1):
        kit.rod("bark", (s * 0.38, -0.05, 1.24), (s * 0.86, -0.12, 1.55), 0.035, 0.025)
        for da in (-0.09, 0.1):
            kit.rod("bark", (s * 0.8, -0.11, 1.51), (s * (0.93 + da * 0.4), -0.12, 1.6 + da), 0.02, 0.012)


def brazier(kit):
    for k in range(3):
        a = 2.094 * k + 0.52
        kit.rod("iron", (0.4 * math.cos(a), 0.4 * math.sin(a), 0), (0.2 * math.cos(a), 0.2 * math.sin(a), 0.62), 0.04, 0.04)
    kit.lathe("iron", [(0.18, 0.55), (0.3, 0.6), (0.33, 0.66)], sides=18)
    for r, z in ((0.36, 0.82), (0.42, 1.05)):
        kit.lathe("iron", [(r, z - 0.035), (r + 0.03, z), (r, z + 0.035)], sides=18, caps=False)
    for k in range(12):
        kit.rod("iron", (0.31 * math.cos(0.5236 * k), 0.31 * math.sin(0.5236 * k), 0.62), (0.44 * math.cos(0.5236 * k), 0.44 * math.sin(0.5236 * k), 1.12), 0.024, 0.024, sides=6)
    kit.lathe("ember", [(0.24, 0.62), (0.31, 0.84), (0.33, 0.92)], sides=14)
    for k in range(20):
        a, r = kit.rng.uniform(0, 6.28), 0.33 * math.sqrt(kit.rng.random())
        kit.ball(("ember", "coal", "ember")[k % 3], kit.rng.uniform(0.07, 0.12), Move((r * math.cos(a), r * math.sin(a), 0.95 + kit.rng.uniform(-0.02, 0.06))), lumps=0.15, seed=k, rings=5, sides=7)
    for k in range(4):
        a = 1.57 * k + 0.4
        kit.rod("bark", (0.3 * math.cos(a), 0.3 * math.sin(a), 0.86), (-0.1 * math.cos(a), -0.1 * math.sin(a), 1.24), 0.045, 0.035, tint=0.55)


def lantern(kit):
    kit.lathe("snow", [(0.32, -0.03), (0.28, 0.08), (0.12, 0.17)], sides=14)
    kit.lathe("timber", [(0.09, 0), (0.07, 1.86)], sides=8, smooth=False)
    kit.lathe("iron", [(0.09, 1.82), (0.2, 1.88), (0.2, 1.93)], sides=8, smooth=False)
    kit.lathe("lamp", [(0.13, 1.93), (0.17, 2.3)], sides=8, smooth=False)
    for k in range(4):
        a = 0.785 + 1.571 * k
        kit.rod("iron", (0.17 * math.cos(a), 0.17 * math.sin(a), 1.92), (0.21 * math.cos(a), 0.21 * math.sin(a), 2.32), 0.018, 0.018, sides=5)
    kit.lathe("iron", [(0.27, 2.31), (0.08, 2.48)], sides=8, smooth=False)
    kit.lathe("snow", [(0.27, 2.34), (0.25, 2.42), (0.13, 2.54), (0.02, 2.58)], sides=14)
    kit.rod("timber", (-0.09, 0, 1.5), (0.09, 0, 1.5), 0.09, 0.09, tint=1.2)


def pyre(kit):
    """What Crale has brought: bundles of sticks, stood round a stake."""
    kit.rod("faggot", (0, 0, 0), (0, 0, 2.5), 0.09, 0.08, tint=0.8)
    for ring, (n, r, high, lean) in enumerate(((9, 0.92, 1.05, 24), (6, 0.5, 1.55, 14))):
        for k in range(n):
            at = spin(360 * k / n + 17 * ring) @ Move((r, 0, 0)) @ spin(-lean, "Y")
            for q in range(12):
                a, out = 2.4 * q, 0.056 * math.sqrt(q)
                kit.rod("faggot", (out * math.cos(a), out * math.sin(a), 0), (out * 1.35 * math.cos(a), out * 1.35 * math.sin(a), high + kit.rng.uniform(-0.14, 0.14)), 0.034, 0.028, at, 5, tint=kit.shade(0.6, 1.3))
            kit.lathe("faggot", [(0.215, 0.42 * high), (0.23, 0.5 * high), (0.215, 0.58 * high)], at, 12, caps=False, tint=(1.9, 1.7, 1.2))


def rick(kit):
    """A round stack of hay with a hat of snow."""
    for j, (r0, r1, z0, z1) in enumerate(((0.8, 0.95, 0, 0.42), (0.95, 1.06, 0.42, 0.86), (1.06, 1.08, 0.86, 1.3), (1.08, 0.72, 1.3, 1.78), (0.72, 0.1, 1.78, 2.3))):
        kit.lathe("hay", [(r0, z0), (r1, z1)], sides=30, wave=lambda a, i: 1 + 0.03 * math.sin(13 * a + 3 * j), tint=0.86 + 0.07 * (j % 3))
    for k in range(230):
        a, z = kit.rng.uniform(0, 6.283), kit.rng.uniform(0.1, 1.5)
        r = 0.82 + 0.28 * min(z / 1.0, 1)
        kit.rod("hay", (r * math.cos(a), r * math.sin(a), z), ((r + 0.07) * math.cos(a), (r + 0.07) * math.sin(a), z - kit.rng.uniform(0.16, 0.34)), 0.02, 0.012, sides=4, tint=kit.shade(0.66, 1.3))
    droop = lambda a, i: 1 + (0.07 * math.sin(5 * a + 1) + 0.05 * math.sin(9 * a)) * (i < 3)
    kit.lathe("snow", [(1.02, 1.42), (1.13, 1.4), (1.1, 1.56), (0.82, 1.92), (0.42, 2.3), (0.02, 2.46)], sides=36, wave=droop)
    kit.rod("timber", (0, 0, 2.3), (0, 0, 2.72), 0.05, 0.04)


def grave(kit):
    """A wheel cross, worn round."""
    kit.box("fieldstone", (0.72, 0.56, 0.2), Move((0, 0, 0.08)), 0.9)
    prism(kit, "menhir", [(-0.2, 0.1), (0.2, 0.1), (0.13, 1.2), (-0.13, 1.2)], Move((0, 0, 0)), -0.12, 0.12)
    kit.box("menhir", (0.82, 0.22, 0.22), Move((0, 0, 0.92)), 1.05)
    kit.lathe("menhir", [(0.3, -0.08), (0.3, 0.08)], Move((0, 0, 0.92)) @ spin(90, "X"), 20, False, tint=0.86)
    kit.ball("menhir", 0.09, Move((0, -0.13, 0.92)), rings=6, sides=9, tint=1.15)
    heap(kit, 0.34, 0.32, 0.13, Move((0, 0, 1.17)))
    for s in (-1, 1):
        heap(kit, 0.24, 0.28, 0.1, Move((s * 0.32, 0, 1.01)))
    heap(kit, 0.9, 0.72, 0.18, Move((0, 0, 0.14)))


def signpost(kit):
    kit.lathe("snow", [(0.36, -0.03), (0.3, 0.1), (0.1, 0.2)], sides=14)
    kit.lathe("timber", [(0.09, 0), (0.07, 2.2)], sides=8, smooth=False)
    for z, way, paint in ((1.85, 1, "limewash"), (1.5, -1, "limewash")):
        shape = [(0.0, z - 0.13), (way * 0.95, z - 0.13), (way * 1.14, z), (way * 0.95, z + 0.13), (0.0, z + 0.13)]
        prism(kit, paint, shape if way > 0 else shape[::-1], Move((0, 0, 0)), -0.12, -0.06)
        for k in range(6):
            kit.box("black", (0.05, 0.02, 0.05 + 0.08 * ((k * 5 + (way > 0)) % 2)), Move((way * (0.2 + 0.12 * k), -0.13, z)))
        heap(kit, 0.9, 0.12, 0.08, Move((way * 0.48, -0.09, z + 0.13)))
    kit.lathe("snow", [(0.12, 2.18), (0.1, 2.28), (0.02, 2.34)], sides=10)


def cairn(kit):
    """A stone from everybody who has ever come up here."""
    for ring, (r, z, n, size) in enumerate(((0.86, 0.12, 9, 0.36), (0.74, 0.42, 8, 0.33), (0.56, 0.72, 7, 0.3), (0.4, 1.0, 5, 0.28), (0.22, 1.26, 4, 0.24), (0.0, 1.5, 1, 0.24))):
        for k in range(n):
            a = 6.283 * (k + ring / 2) / n
            kit.ball("fieldstone", size, Move((r * math.cos(a), r * math.sin(a), z)) @ spin(math.degrees(a)), (0.8, 1.15, 0.62), 0.12, ring * 10 + k, 7, 10, kit.shade(0.7, 1.15))
            if (k + ring) % 2 == 0:
                kit.ball("snow", size * 0.72, Move((r * 1.05 * math.cos(a), r * 1.05 * math.sin(a), z + size * 0.42)), (1, 1.1, 0.4), 0.08, k, 6, 9)
    heap(kit, 0.5, 0.5, 0.2, Move((0, 0, 1.6)))


def crag(kit):
    """Rock that the snow won't stay on."""
    for x, y, r, tall, seed in ((-0.7, 0.2, 1.1, 2.0, 3), (0.6, 0.0, 1.25, 1.5, 7), (1.7, 0.2, 0.8, 0.9, 4), (-1.8, 0.0, 0.75, 1.0, 9)):
        kit.ball("menhir", 1.0, Move((x, y, tall * 0.42)) @ spin(20 * seed), (r, r * 0.75, tall * 0.62), 0.16, seed, 12, 14, kit.shade(0.72, 0.95))
        kit.ball("snow", 1.0, Move((x + 0.06, y - 0.02, tall * 0.84)) @ spin(20 * seed), (r * 0.72, r * 0.6, tall * 0.2), 0.12, seed + 1, 9, 14)
    kit.ball("snow", 1.0, Move((0, 0, -0.05)), (2.7, 1.1, 0.34), 0.08, 5, 9, 20)


def rowboat(kit):
    """Turned over for the winter."""
    ribs = [(-1.3, 0.1, 0.3), (-0.8, 0.46, 0.5), (0, 0.6, 0.58), (0.8, 0.46, 0.5), (1.3, 0.1, 0.3)]
    for (x0, w0, z0), (x1, w1, z1) in zip(ribs[:-1], ribs[1:]):
        for s in (-1, 1):
            for n, paint in enumerate(("madder", "timber", "madder")):
                a, b = n / 3, (n + 1) / 3
                at = lambda x, w, z, q: (x, s * w * math.cos(q * 1.35), 0.06 + z * math.sin(q * 1.35))
                kit.add(paint, [at(x0, w0, z0, a), at(x1, w1, z1, a), at(x1, w1, z1, b), at(x0, w0, z0, b)], [(0, 1, 2, 3), (3, 2, 1, 0)], None, kit.shade(0.85, 1.1))
    kit.box("timber", (2.5, 0.09, 0.09), Move((0, 0, 0.62)))
    heap(kit, 2.0, 0.6, 0.18, Move((0.05, 0, 0.6)))
    kit.rod("plank", (-1.5, -0.5, 0.05), (0.6, -0.72, 0.09), 0.04, 0.04)


def snowbank(kit):
    """Where the wind has left it."""
    for x, y, wide, high, seed in ((0, 0.3, 3.0, 1.2, 1), (-1.7, 0.0, 1.8, 0.75, 2), (1.8, -0.1, 1.7, 0.6, 3)):
        kit.ball("snow", wide, Move((x, y, -0.1)), (1, 0.42, high / wide), 0.04, seed, 14, 26)
    for k in range(9):
        x = kit.rng.uniform(-2.4, 2.4)
        kit.rod("straw", (x, -1.1, 0), (x + kit.rng.uniform(-0.2, 0.2), -1.15, kit.rng.uniform(0.3, 0.6)), 0.02, 0.008, sides=4, tint=kit.shade(0.6, 1.1))


def far_nan(kit):
    Nan(0, 0).model(kit)


def far_cottage(kit):
    Cottage(0, 0).model(kit)


def far_vicarage(kit):
    Vicarage(0, 0).model(kit)


# The ground.

STEP = (22.9, -8.64)
PATHS = [
    # A width, and the places it goes by.
    (1.15, [(0.2, -48.0), (0.5, -40.0), (0.0, -33.0), (0.5, -26.0), (-0.6, -18.0), (-0.3, -8.0), (0.5, 2.0), (-0.5, 12.0), (0.3, 20.5), (0.0, 23.4)]),
    (0.85, [(-0.4, -19.5), (7.0, -17.0), (15.0, -12.4), (22.0, -8.9)]),
    (0.85, [(0.4, -28.0), (6.0, -29.6), (12.8, -31.2)]),
    (0.85, [(0.0, -27.0), (-8.0, -28.0), (-17.4, -27.8)]),
    (0.75, [(0.0, -34.4), (-4.4, -36.0), (-7.0, -37.0)]),
    (0.75, [(0.2, -36.0), (4.0, -38.4), (7.4, -39.4)]),
    (0.7, [(2.0, -19.4), (7.0, -20.6), (11.2, -22.0)]),
    (0.7, [(-0.5, -13.0), (-4.6, -14.8), (-7.4, -16.4)]),
    (0.7, [(-0.3, -10.0), (-9.0, -6.6), (-16.6, -2.6), (-21.4, 0.4)]),
    (0.5, [(-21.0, 0.8), (-19.0, 5.6), (-13.6, 13.0), (-5.0, 21.4)]),
    (0.5, [(-20.6, -2.4), (-25.0, -4.6), (-30.4, 2.6)]),
    (0.45, [(-14.4, 12.4), (-21.0, 19.0), (-23.4, 25.6)]),
    (0.5, [(21.8, -8.0), (18.4, -2.0), (17.6, 7.4)]),
    (0.5, [(13.0, 18.4), (8.6, 21.4), (4.6, 24.0)]),
    (0.45, [(-14.4, -28.0), (-15.0, -23.4), (-16.0, -20.6)]),
    (0.45, [(9.4, -29.6), (10.6, -27.4), (12.4, -24.4)]),
]
TWIST = [(4.45 - 3.8 * k / 90, math.radians(163 + 640 * k / 90)) for k in range(91)]
SPIRAL = [(RING[0] + r * math.sin(a), RING[1] + r * math.cos(a)) for r, a in TWIST]
POND = (6.4, -34.2, 1.7, 1.2)


def off_line(x, y, line):
    best = 99.0
    for (ax, ay), (bx, by) in zip(line[:-1], line[1:]):
        dx, dy = bx - ax, by - ay
        t = min(max(((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy), 0), 1)
        best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


def worn(x, y):
    """How trodden the snow is, from 0 to 1."""
    rag = 0.22 * noise.noise(Vector((x * 1.3, y * 1.3, 3)))
    # Most places are nowhere near most paths, and there are 70,000 places.
    near = [(wide, line) for wide, line in PATHS if min(p[0] for p in line) - 2 < x < max(p[0] for p in line) + 2 and min(p[1] for p in line) - 2 < y < max(p[1] for p in line) + 2]
    much = max((min(1, max(0, (wide + 0.12 - off_line(x, y, line) + rag * 1.3) / 0.36)) for wide, line in near), default=0)
    q = math.hypot(x - RING[0], y - RING[1])
    if q < 5.2:
        much = max(much, min(1, max(0, (0.46 - off_line(x, y, SPIRAL) + rag * 0.6) / 0.24)))
    for cx, cy, r in ((-2.8, -25.6, 1.7), (5.0, -24.4, 1.6), (0.4, -25.6, 2.6), (-22.6, 0.8, 1.7), (10.0, -28.0, 1.0), (0, 33.6, 0.75), (-24.0, 27.0, 1.2)):
        much = max(much, min(1, max(0, (r - math.hypot(x - cx, y - cy) + 2 * rag) / 0.6)))
    return much


def lie(x, y, much):
    """The snow's height. The ice of the tarn lies over it."""
    if tarn(x, y) > 0.2:
        return -0.05
    return 0.055 * noise.noise(Vector((x * 0.42, y * 0.6, 0))) + 0.03 * noise.noise(Vector((x * 1.3, y * 1.5, 7))) + 0.02 - 0.075 * much + 0.012 * much * noise.noise(Vector((x * 6, y * 6, 1)))


def mix(a, b, t):
    return tuple(p + (q - p) * t for p, q in zip(a, b))


def ground(kit):
    """Snow with paths trodden in it, and a spiral walked round and round inside the ring by people losing count."""
    rng = kit.rng
    n, size = 520, 101.0
    step = size / n
    spots = [[(-size / 2 + i * step, -size / 2 + j * step) for i in range(n + 1)] for j in range(n + 1)]
    wear = [[worn(x, y) for x, y in row] for row in spots]
    verts = [(x, y, lie(x, y, much)) for row, marks in zip(spots, wear) for (x, y), much in zip(row, marks)]
    trod, slush, turf = (0.42, 0.53, 0.76), (0.42, 0.44, 0.52), (0.40, 0.34, 0.20)
    tints = []
    for row, trodden in zip(spots, wear):
        for (x, y), much in zip(row, trodden):
            soft = noise.noise(Vector((x * 0.3, y * 0.3, 5)))
            tone = mix((0.99, 0.99, 1.0), (0.80, 0.88, 1.0), min(1, max(0, 0.3 + soft)))
            q = math.hypot(x - RING[0], y - RING[1])
            grime = 0.35 + 0.9 * noise.noise(Vector((x * 0.9, y * 0.9, 9)))
            tone = mix(tone, mix(trod, slush, min(1, max(0, grime))), much)
            bare = min(1, max(0, 2.2 * noise.noise(Vector((x * 1.1, y * 1.1, 12))) - (0.0 if q < 5 else 0.5)))
            tints.append(mix(tone, turf, bare * max(0, much - 0.35)))
    faces = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]
    skin_of_colours(kit, "snow", verts, faces, tints)
    marks(kit, rng)
    frozen(kit, rng)


def frozen(kit, rng):
    """The tarn: black ice in the middle, white at the edges, and what people have done on it."""
    box = (TARN_AT[0] - 11, TARN_AT[1] - 9, TARN_AT[0] + 11, TARN_AT[1] + 9)
    for less, z, tone in ((0.0, 0.03, 1.12), (0.9, 0.034, 0.94), (2.2, 0.038, 0.76), (3.9, 0.042, 0.6)):
        K.cut_out(kit, "ice" if tone > 1 else "deepice", lambda x, y: tarn(x, y) - less - 0.3 * math.sin(1.3 * x + y), box, z, 0.25)
    for k in range(34):
        x, y = TARN_AT[0] + rng.uniform(-7, 7), TARN_AT[1] + rng.uniform(-6, 6)
        a = rng.uniform(0, 6.283)
        for _ in range(rng.randint(3, 8)):
            nx, ny = x + 0.7 * math.cos(a), y + 0.7 * math.sin(a)
            if tarn(nx, ny) < 0.5:
                break
            kit.box("white", (0.72, rng.uniform(0.02, 0.05), 0.004), K.spot((x + nx) / 2, (y + ny) / 2, math.degrees(a), 0.048))
            x, y, a = nx, ny, a + rng.uniform(-0.7, 0.7)
    # Somebody has been skating, and thought about it afterwards.
    for r, cx, cy in ((1.7, -1.6, 0.6), (1.7, 1.8, 0.6)):
        for k in range(60):
            a = 6.283 * k / 60
            kit.box("white", (r * 0.11, 0.035, 0.004), K.spot(TARN_AT[0] + cx + r * math.cos(a), TARN_AT[1] + cy + r * math.sin(a), math.degrees(a) + 90, 0.05))
    kit.lathe("black", [(0.42, 0.05), (0.01, 0.0505)], Move((TARN_AT[0] + 4.4, TARN_AT[1] - 2.6, 0)), 20, caps=False)
    for k in range(60):
        a = rng.uniform(0, 6.283)
        x, y = TARN_AT[0] + TARN_WIDE * 1.04 * math.cos(a), TARN_AT[1] + TARN_DEEP * 1.04 * math.sin(a)
        for _ in range(5):
            kit.rod("straw", (x, y, 0.02), (x + rng.uniform(-0.12, 0.12), y + rng.uniform(-0.12, 0.12), rng.uniform(0.25, 0.55)), 0.018, 0.008, sides=4, tint=kit.shade(0.6, 1.1))


def mark(kit, x, y, turn, long, wide, tint):
    at = K.spot(x, y, turn, lie(x, y, worn(x, y)) + 0.008)
    kit.add("snow", [(wide / 2 * math.sin(6.283 * k / 9), long / 2 * math.cos(6.283 * k / 9), 0) for k in range(9)], [tuple(range(9))[::-1]], at, tint)


def marks(kit, rng):
    """Boots, hooves, flags, tufts and a frozen pond."""
    dent, dark = (0.52, 0.63, 0.86), (0.36, 0.44, 0.62)

    def walk(line, stride, gait, make):
        for (ax, ay), (bx, by) in zip(line[:-1], line[1:]):
            long, turn = math.dist((ax, ay), (bx, by)), math.degrees(math.atan2(by - ay, bx - ax)) - 90
            for k in range(int(long / stride)):
                t = (k + 0.5) * stride / long
                side = gait if k % 2 else -gait
                c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
                make(ax + (bx - ax) * t + side * c, ay + (by - ay) * t + side * s, turn + rng.uniform(-9, 9))

    def boot(x, y, turn):
        c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        tint = dark if worn(x, y) > 0.5 else dent
        mark(kit, x + 0.05 * -s, y + 0.05 * c, turn, 0.22, 0.14, tint)
        mark(kit, x - 0.1 * -s, y - 0.1 * c, turn, 0.12, 0.11, tint)

    def hoof(x, y, turn):
        c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        for side in (-0.035, 0.035):
            mark(kit, x + side * c, y + side * s, turn, 0.13, 0.055, dent)

    for _, line in PATHS[:9]:
        walk(line, 0.42, 0.2, boot)
    # Somebody has been over to the tenth stone and back.
    walk([(5.6, 28.4), (4.4, 31.6), (2.4, 34.6), (0.6, 34.6)], 0.34, 0.12, boot)
    walk([(22.4, -12.0), (16.0, -20.0), (12.4, -26.0)], 0.4, 0.14, boot)
    walk([(9.0, -29.6), (8.0, -30.8), (12.2, -31.0), (11.6, -28.8), (10.4, -29.2)], 0.3, 0.1, boot)
    walk([(17.6, 7.4), (18.2, 11.0), (21.0, 14.0)], 0.4, 0.14, boot)
    for line in ([(-21.0, 1.4), (-18.6, 0.2), (-14.0, -5.2), (-9.2, -8.6)], [(-22.0, 2.4), (-19.0, 6.6), (-14.8, 16.8), (-9.0, 24.2)], [(-21.8, 0.2), (-19.6, -4.6), (-13.8, -9.8), (-6.4, -11.6)], [(-20.6, 3.4), (-17.2, 9.2), (-19.4, 17.4)], [(3.0, 35.4), (7.6, 32.4), (12.4, 26.0)], [(-10.0, 16.4), (-4.4, 10.0), (5.2, 9.6)], [(6.0, -4.0), (12.4, -2.2), (15.6, 4.0)]):
        for off in (0, 0.45):
            walk([(x + off * 0.6 + rng.uniform(-0.2, 0.2), y - off + rng.uniform(-0.2, 0.2)) for x, y in line], 0.36, 0.08, hoof)

    stones = [(*STEP, 1.8, 1.05, -78.3), (21.4, -9.3, 0.9, 0.7, 20), (19.8, -10.2, 0.8, 0.7, 35), (18.0, -11.0, 0.95, 0.65, 30), (12.6, -31.1, 1.7, 0.9, 60), (11.2, -30.9, 0.8, 0.7, -10), (9.6, -30.4, 0.85, 0.7, -12), (-17.2, -27.7, 2.0, 1.0, 70), (-15.6, -27.9, 0.9, 0.8, 5), (-13.8, -27.9, 0.8, 0.9, 5), (-11.8, -28.0, 0.9, 0.7, 10), (-9.6, -28.1, 0.8, 0.7, 0),
              (-7.1, -36.9, 1.5, 0.9, 140), (-5.6, -36.4, 0.8, 0.7, 20), (7.5, -39.5, 1.5, 0.9, 200), (6.0, -39.0, 0.8, 0.7, 20), (11.4, -22.2, 1.5, 0.9, -70), (-7.5, -16.3, 1.5, 0.9, 40), (-30.6, 3.3, 1.5, 0.9, 75), *[(0.3 + 0.2 * math.sin(2 * k), -23.0 + 2.1 * k, 0.9, 0.7, 14 * math.sin(3 * k)) for k in range(12)]]
    for x, y, w, d, turn in stones:
        at = K.spot(x, y, turn, lie(x, y, worn(x, y)))
        tone = kit.shade(0.86, 1.1)
        rim = lambda q, z: [(w / 2 * q * math.copysign(abs(math.cos(6.283 * k / 20)) ** 0.5, math.cos(6.283 * k / 20)), d / 2 * q * math.copysign(abs(math.sin(6.283 * k / 20)) ** 0.5, math.sin(6.283 * k / 20)), z) for k in range(20)]
        kit.add("snow", rim(1.09, 0.025), [tuple(range(20))], at, (0.34, 0.41, 0.58))
        kit.add("flag", rim(1.0, 0.0) + rim(1.0, 0.04) + rim(0.93, 0.055), [(k + r, (k + 1) % 20 + r, (k + 1) % 20 + 20 + r, k + 20 + r) for r in (0, 20) for k in range(20)] + [tuple(range(40, 60))], at, tone)
        kit.ball("snow", min(w, d) * 0.3, at @ Move((w * rng.uniform(-0.3, 0.3), d * 0.4, 0.05)), (1.5, 0.7, 0.14), 0.1, w, 6, 10)

    px, py, pw, pd = POND
    shore = wander(rng, 0.8)
    ring = lambda q, z: [(px + pw * q * (1 + 0.07 * shore(3 * math.sin(6.283 * k / 40))) * math.cos(6.283 * k / 40), py + pd * q * (1 + 0.07 * shore(3 * math.sin(6.283 * k / 40))) * math.sin(6.283 * k / 40), z) for k in range(40)]
    for q, tone in ((1.05, (0.5, 0.62, 0.7)), (0.93, 0.78), (0.66, 1.0), (0.36, 1.14)):
        kit.add("ice", ring(q, 0.075 + 0.004 * (1.1 - q)), [tuple(range(40))], None, tone)
    for ax, ay, bx, by in ((-1.0, -0.1, 0.1, 0.25), (0.1, 0.25, 0.9, 0.0), (0.1, 0.25, 0.3, 0.8), (-0.4, 0.08, -0.6, -0.6), (0.9, 0.0, 1.2, -0.4)):
        turn = math.degrees(math.atan2(by - ay, bx - ax))
        kit.box("white", (math.dist((ax, ay), (bx, by)), 0.035, 0.004), K.spot(px + (ax + bx) / 2, py + (ay + by) / 2, turn, 0.084))
    for k in range(26):
        a = rng.uniform(0, 6.283)
        x, y = px + (pw + 0.12) * math.cos(a), py + (pd + 0.12) * math.sin(a)
        for _ in range(4):
            kit.rod("straw", (x, y, 0.02), (x + rng.uniform(-0.12, 0.12), y + rng.uniform(-0.12, 0.12), rng.uniform(0.25, 0.5)), 0.018, 0.008, sides=4, tint=kit.shade(0.6, 1.1))

    for _ in range(620):
        x, y = rng.uniform(-42, 29), rng.uniform(-47, 47)
        if not on_map(x, y) or tarn(x, y) > -0.4 or worn(x, y) > 0.35 or math.hypot((x - px) / pw, (y - py) / pd) < 1.2:
            continue
        kit.add("snow", [(x + 0.2 * math.cos(0.7 * k), y + 0.2 * math.sin(0.7 * k), lie(x, y, 0) + 0.014) for k in range(9)], [tuple(range(9))], None, (0.62, 0.68, 0.78))
        for _ in range(11):
            b, long = rng.uniform(0, 6.283), rng.uniform(0.18, 0.42)
            side = (0.03 * math.sin(b), -0.03 * math.cos(b))
            kit.add("straw", [(x + side[0], y + side[1], 0.02), (x - side[0], y - side[1], 0.02), (x + long * math.cos(b), y + long * math.sin(b), rng.uniform(0.12, 0.26))], [(0, 1, 2)], None, kit.shade(0.6, 1.2))
    for _ in range(300):
        x, y = rng.uniform(-42, 29), rng.uniform(-47, 47)
        if on_map(x, y):
            kit.ball("fieldstone", rng.uniform(0.06, 0.15), Move((x, y, 0.02)), (1.2, 1, 0.6), 0.1, x, 5, 8, kit.shade())
    # Fallen needles and berries under the yew, ash round the brazier, chips by the logs.
    for cx, cy, r, count, paint, big in ((-16.4, -20.0, 2.0, 260, "yew", 0.07), (-2.8, -25.6, 0.8, 70, "coal", 0.06), (5.0, -24.4, 1.3, 60, "log", 0.06), (22.4, -13.8, 1.2, 60, "log", 0.06)):
        for _ in range(count):
            a, q = rng.uniform(0, 6.283), r * math.sqrt(rng.random())
            kit.box("berry" if paint == "yew" and rng.random() < 0.1 else paint, (big * rng.uniform(0.6, 1.7), big * 0.7, 0.02), K.spot(cx + q * math.cos(a), cy + q * math.sin(a), rng.uniform(0, 180), 0.05), kit.shade(0.6, 1.2))


# What is far off.


# Which way, how far, how high, and how broad across and along.
PEAKS = (
    (-14, 900, 330, 260, 300), (-31, 980, 215, 240, 260), (4, 1000, 205, 230, 240), (17, 930, 265, 210, 260), (34, 1040, 185, 260, 240), (54, 900, 225, 260, 260), (70, 1080, 140, 300, 240), (93, 900, 165, 300, 240),
    (112, 1040, 215, 240, 240), (133, 900, 190, 260, 260), (156, 1060, 160, 300, 240), (178, 960, 205, 240, 260), (197, 1060, 150, 280, 240), (216, 860, 200, 240, 260), (238, 1020, 175, 280, 240), (261, 900, 255, 250, 280), (283, 1040, 180, 270, 240), (305, 860, 215, 230, 260),
)
TARN = (74, 235, 24, 105)


def apart(a, b):
    return (a - b + 180) % 360 - 180


def ice_at(r):
    """The tarn is tipped towards the village, or it would be a line."""
    return -9.4 + 13.4 * (r - 130) / 210


def hill(deg, r):
    """The height of the land, by degrees clockwise from north and metres away."""
    a = math.radians(deg)
    x, y = r * math.sin(a), r * math.cos(a)
    ridge = lambda size, seed: 1 - 2 * abs(noise.fractal(Vector((x / size, y / size, seed)), 1.0, 2.1, 4))
    shelf = -0.5 - 9 * min(1, max(0, (r - 62) / 90))
    near = min(62, max(0, (r - 150) / 210) ** 1.3 * (30 + 12 * ridge(170, 2)))
    peaks = 0.0
    if r > 420:
        sharp = 0.82 + 0.17 * ridge(190, 5) + 0.05 * ridge(60, 6)
        for at, away, high, wide, long in PEAKS:
            if abs(apart(deg, at)) < 50:
                off = math.hypot(away * math.radians(apart(deg, at)) / wide, (r - away) / long)
                peaks = max(peaks, high * (0.5 + 0.5 * math.cos(min(math.pi, 1.75 * off))) ** 0.8 * sharp)
    land = shelf + near + peaks
    at, away, wide, long = TARN
    wet = 1.25 - math.hypot(apart(deg, at) / wide, (r - away) / long)
    t = min(1, max(0, wet / 0.25))
    return land + (ice_at(r) - 0.8 - land) * t * t * (3 - 2 * t)


def far():
    """Fells on every side with walls and woods on them, a frozen tarn, farms with their windows lit, and low cloud."""
    rng = random.Random(9)
    around, radii = 960, [24 * 1.05 ** j for j in range(59)] + [420 * 1.017 ** j for j in range(1, 62)]
    place = lambda deg, r, up=0.0: (r * math.sin(math.radians(deg)), r * math.cos(math.radians(deg)), hill(deg, r) + up)
    kit = K.Kit("fells")
    high = [[hill(360 * k / around, r) for k in range(around)] for r in radii]
    verts = [(r * math.sin(math.radians(360 * k / around)), r * math.cos(math.radians(360 * k / around)), z) for r, row in zip(radii, high) for k, z in enumerate(row)]
    tints = []
    for j, r in enumerate(radii):
        for k in range(around):
            m = min(j, len(radii) - 2)
            steep = (high[m + 1][k] - high[m][k]) / (radii[m + 1] - radii[m])
            across = abs(high[j][(k + 1) % around] - high[j][k]) / (r * 6.283 / around)
            x, y, z = verts[j * around + k]
            rock = noise.noise(Vector((x / 48, y / 48, z / 24)))
            tone = mix((0.95, 0.97, 1.0), (0.72, 0.84, 1.0), min(1, max(0, 0.5 + 0.8 * noise.noise(Vector((x / 70, y / 70, 3))))))
            tone = mix(tone, (0.25, 0.32, 0.48), min(1, max(0, (steep + across * 0.7 + rock * 0.75 - 0.5) / 0.12)))
            tints.append(mix(tone, (0.66, 0.78, 0.98), min(1, max(0, (r - 160) / 900)) * 0.42))
    faces = [(j * around + k, j * around + (k + 1) % around, (j + 1) * around + (k + 1) % around, (j + 1) * around + k) for j in range(len(radii) - 1) for k in range(around)]
    skin_of_colours(kit, "farsnow", verts, faces, tints)

    def wall(points, tall, thick):
        for (d0, r0), (d1, r1) in zip(points[:-1], points[1:]):
            a, b = Vector(place(d0, r0)), Vector(place(d1, r1))
            up, side = Vector((0, 0, tall)), Vector((b - a)).cross(Vector((0, 0, 1))).normalized() * thick / 2
            kit.add("fieldstone", [a - side, a + side, a + side + up, a - side + up, b - side, b + side, b + side + up, b - side + up], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], None, 0.62)

    # Fields on the lower slopes: walls up the fell, and walls along it between them.
    by_the_tarn = lambda deg: abs(apart(deg, TARN[0])) < 33
    lines = [15 * k + rng.uniform(-4, 4) for k in range(24)]
    up = lambda k, r: lines[k % 24] + 360 * (k // 24) + 2.2 * math.sin(r / 45 + k)
    for k in range(24):
        if not by_the_tarn(lines[k]):
            wall([(up(k, r), r) for r in range(190, 470, 14)], 1.7, 1.3)
        for r in sorted(rng.sample((225, 262, 305, 355, 415), 3)):
            a, b = up(k, r), up(k + 1, r)
            if not by_the_tarn(a) and not by_the_tarn(b % 360):
                wall([(a + (b - a) * q / 8, r * (1 + 0.025 * math.sin(q * 0.9 + k))) for q in range(9)], 1.7, 1.3)

    def tree(deg, r, tall):
        at = Move(place(deg, r, -0.3))
        shade = rng.uniform(0.7, 1.05)
        for q, z in ((1.0, 0.1), (0.72, 0.4), (0.45, 0.66)):
            kit.lathe("fir", [(tall * 0.24 * q, tall * z), (0.02, tall * (z + 0.36))], at, 8, tint=shade)
            kit.lathe("farsnow", [(tall * 0.15 * q, tall * (z + 0.15)), (0.02, tall * (z + 0.38))], at, 8, caps=False)

    for deg, r, wide, deep, count, tall in ((-24, 250, 10, 50, 90, 11), (24, 290, 9, 40, 70, 12), (112, 230, 12, 50, 100, 11), (160, 270, 8, 40, 60, 11), (196, 220, 11, 40, 90, 10), (238, 300, 13, 60, 110, 12), (300, 240, 9, 40, 70, 11)):
        for _ in range(count):
            tree(deg + rng.gauss(0, wide / 2), r + rng.uniform(-deep, deep), tall * rng.uniform(0.7, 1.2))
    for deg, count in ((-34, 6), (31, 5), (58, 3), (104, 5), (131, 4), (168, 6), (203, 4), (226, 6), (279, 4), (311, 5)):
        for _ in range(count):
            tree(deg + rng.gauss(0, 4), rng.uniform(84, 135), rng.uniform(8, 13))

    # The tarn lies in the gap to the east.
    n = 60
    for q, tone in ((1.02, 0.8), (0.86, 1.05), (0.5, 1.2)):
        rim = [(TARN[0] + TARN[2] * q * math.sin(6.283 * k / n) * (1 + 0.06 * math.sin(5 * 6.283 * k / n)), TARN[1] + TARN[3] * q * math.cos(6.283 * k / n)) for k in range(n)]
        kit.add("ice", [(r * math.sin(math.radians(deg)), r * math.cos(math.radians(deg)), ice_at(r) + 0.15 * (1 - q)) for deg, r in rim], [tuple(range(n))], None, tone)

    for deg, r in ((41, 255), (120, 210), (184, 235), (228, 250), (330, 265)):
        at = Move(place(deg, r, -0.5)) @ spin(-deg)
        kit.box("limewash", (13, 8, 6), at @ Move((0, 0, 3)))
        for s in (-1, 1):
            kit.box("farsnow", (14.4, 6.4, 0.9), at @ Move((0, s * 2.4, 7.4)) @ spin(-s * 40, "X"))
            kit.box("glass", (2.4, 0.3, 2.2), at @ Move((s * 3.4, -4.1, 3)))
        kit.box("fieldstone", (1.8, 1.8, 4), at @ Move((5, 0, 10)))
    kit.finish()

    kit = K.Kit("clouds")
    for k in range(13):
        deg, r = k * 27.7 + rng.uniform(-8, 8), rng.uniform(560, 700)
        z, wide = rng.uniform(58, 105), rng.uniform(90, 170)
        for n in range(34):
            u = max(-0.9, min(0.9, rng.gauss(0, 0.42)))
            size = wide * (0.1 + 0.15 * (1 - u * u) * rng.uniform(0.2, 1))
            b, along = math.radians(deg), u * wide
            kit.ball("cloud", size, Move((r * math.sin(b) + along * math.cos(b), r * math.cos(b) - along * math.sin(b) + rng.uniform(-14, 14), z + size * 0.5)), (1.25, 1.1, 0.7), 0.05, n, 10, 14)
    kit.finish()


HOURS = [
    dict(name="day", hero=(250, 246, 244), morning=(1.12, 0.94, 0.68), evening=(0, 0, 0), sky=(0.31, 0.43, 0.64), lamps=0.45, air=(0x4C8CCB, 0x93C1E4, 0xF3E6CC)),
    dict(name="gold", hero=(255, 208, 190), morning=(0, 0, 0), evening=(1.42, 0.68, 0.46), sky=(0.30, 0.34, 0.60), lamps=0.6, air=(0x4A63B4, 0xC58FBE, 0xFFB9A0)),
    dict(name="dusk", hero=(176, 160, 210), morning=(0, 0, 0), evening=(0.30, 0.11, 0.20), sky=(0.17, 0.19, 0.46), lamps=1.0, air=(0x1A1F5C, 0x5A4796, 0xD87FA6)),
    dict(name="night", hero=(112, 134, 196), morning=(0.09, 0.14, 0.24), evening=(0, 0, 0), sky=(0.05, 0.085, 0.20), lamps=1.0, air=(0x0B0A2C, 0x271F5E, 0x1F6B62)),
    dict(name="last", hero=(200, 150, 140), morning=(0.05, 0.07, 0.14), evening=(0.62, 0.15, 0.05), sky=(0.12, 0.09, 0.20), lamps=1.0, air=(0x150A22, 0x5A1626, 0xE0502A)),
]

LAMPS = [(1.8, -43.0), (-1.6, -36.4), (3.2, -30.8), (-4.0, -22.6), (6.6, -18.2), (-11.6, -26.4), (14.4, -28.6), (1.4, -13.4), (13.0, -14.6), (20.4, -6.6), (-1.4, -4.6), (-12.8, -6.0), (-18.6, -0.8), (1.6, 6.0), (-1.8, 16.4), (15.4, 6.4), (-28.6, 2.0)]
FOLD = [(-22.6, -1.6), (-25.76, -1.1), (-28.0, 1.2), (-26.9, 4.22), (-23.9, 5.36), (-20.8, 4.6)]
FIRS = [
    (7.4, 36.6), (3.6, 39.2, 0.85), (-3.4, 38.0, 1.05), (-7.3, 36.4, 0.8), (-6.6, 41.0), (12.4, 33.0, 1.1), (14.9, 29.2, 0.8), (-11.4, 33.6, 1.05), (-12.6, 29.0, 0.8), (17.6, 36.0, 0.95), (10.4, 42.0), (0.6, 43.6, 1.1), (-13.0, 41.8, 0.9), (22.6, 29.6, 1.05), (24.6, 38.0, 0.9),
    (5.4, 8.6, 0.9), (6.8, 12.2, 1.05), (4.6, 15.4, 0.8), (-5.4, 7.4, 1.05), (-7.6, 10.6, 0.85), (-4.8, 14.4, 0.95), (-9.4, 6.4), (9.0, 6.4, 0.8), (-27.4, 13.6), (-27.0, 19.6, 0.85), (-19.4, 27.0, 0.9), (-26.6, 33.0, 1.05), (-18.6, 36.6),
    (28.0, 4.6, 0.9), (27.6, -1.4), (28.0, -15.6, 1.05), (26.4, -20.8, 0.85), (24.4, -26.8), (26.4, -36.0, 0.95), (20.4, -42.6), (12.6, -45.0, 0.9), (-4.6, -45.6, 0.85), (-13.0, -44.6), (-19.6, -40.6, 0.9), (-26.4, -36.6, 1.05), (-27.6, -20.0, 0.9), (-25.0, -13.0), (-28.0, -7.4, 0.8), (-38.6, -4.6), (-40.4, 1.0, 0.9), (-37.6, 7.6, 1.05),
]
COTTAGES = [(-8.6, -38.6, 140), (8.2, -41.4, 200), (13.6, -21.4, -70), (-9.0, -14.6, 40), (-33.0, 4.0, 75)]
CRAGS = [(-9.6, 25.4, 0.8), (-22.0, 30.6), (-16.6, 20.6, 0.7), (8.8, 38.8, 0.9), (27.4, 24.0, 1.05), (12.0, 1.2, 0.7), (-24.6, 41.6, 1.1), (20.6, 43.0), (-13.8, 3.4, 0.65)]


def rim():
    """Snowbanks along the edge of what can be walked."""
    along = [(x, -47.0) for x in range(-25, 29, 7) if abs(x) > 3.6] + [(x, 47.0) for x in range(-25, 29, 7)]
    along += [(28.6, y) for y in (-44, -31, -11, 10, 18, 33, 42)] + [(-28.8, y) for y in (-43, -30, -25, -14, 27, 38, 44)] + [(-43.4, -7.0), (-43.6, 5.4), (-37.0, -8.6), (-34.0, 9.0)]
    return [(x, y, 0.8 + 0.07 * ((k * 5) % 6)) for k, (x, y) in enumerate(along)]


def world():
    nan, vicarage = Nan(26.0, -8.0, -78.3), Vicarage(17.0, -33.5, -120)
    cottages = [Cottage(*spot) for spot in COTTAGES]
    walls = [DryWall(a, b, (("west",) if k == 0 else ("east",) if k == 4 else ())) for k, (a, b) in enumerate(zip(FOLD[:-1], FOLD[1:]))]
    # The wall between the village and the fell, with a gap for the lane.
    long = 3.24
    walls += [DryWall((s * (1.9 + long * k), 3.4 + 0.5 * math.sin(k)), (s * (1.9 + long * (k + 1)), 3.4 + 0.5 * math.sin(k + 1)), (("west" if s > 0 else "east",) if k == 0 else ())) for s in (-1, 1) for k in range(3)]
    walls += [DryWall((-1.9, -47.0), (-1.7, -43.8), ("east",)), DryWall((2.6, -47.0), (2.9, -43.8), ("east",)), DryWall((-12.4, -33.4), (-15.4, -32.2), ("west", "east")), DryWall((-15.4, -32.2), (-18.6, -31.6), ("east",)), DryWall((21.4, -4.8), (24.0, -3.0), ("west", "east")), DryWall((12.6, -37.2), (15.0, -39.4), ("west", "east"))]
    tower, nave = Tower(*CHURCH, 70), Nave(CHURCH[0] - 3.25, CHURCH[1] + 1.18, 70)
    pieces = [tower, nave, nan, vicarage, *cottages, *walls, Logs(22.4, -14.0, -20), Logs(-30.2, 7.4, 10)]

    def stack(house, y):
        x, y, _ = T.turned(house.x, house.y, house.turn)((0, y, 0))
        return x, y, 1, house.size[2] + house.peak() + 0.02

    stones = {name: [(*ring_at(k), scale, 0) for k, scale in places] for name, places in dict(
        tall=((3, 1.0), (6, 0.94), (9, 1.04)), broad=((5, 0.94), (2.15, 1.0), (7, 1.06)), leaning=((4, 1.0), (8.15, 1.12), (1, 0.98))).items()}
    sprites = [
        T.Sprite("tall", 1.6, 2.8, tall_stone, stones["tall"], 44, 0.65, solid=(0.55, 2.5)),
        T.Sprite("broad", 1.9, 2.1, broad_stone, stones["broad"], 44, 0.8, solid=(0.7, 1.8)),
        T.Sprite("leaning", 1.7, 2.4, leaning_stone, stones["leaning"], 44, 0.65, solid=(0.55, 2.1)),
        T.Sprite("tenth", 1.5, 2.9, tenth_stone, [(0, 33.6)], 44, 0.5, solid=(0.55, 2.5), glow=(1.5, 2.2), hours=(3, 4)),
        T.Sprite("spire", 3.2, 3.95, spire, [(*CHURCH, 1, 5.35)], 34),
        T.Sprite("chimney", 1.0, 1.6, chimney, [stack(nan, 1.3), *[stack(c, 1.3) for c in cottages], stack(vicarage, 1.5), stack(vicarage, -1.5)], 40),
        T.Sprite("yew", 5.4, 4.8, yew, [(-16.4, -20.0)], 32, 0.75, solid=(0.7, 4.2)),
        T.Sprite("fir", 3.2, 4.3, fir, FIRS, 32, 0.6, solid=(0.5, 3.6)),
        T.Sprite("snowman", 2.0, 2.65, snowman, [(10.0, -28.0)], 44, 0.65, solid=(0.45, 2.2)),
        T.Sprite("brazier", 1.1, 1.35, brazier, [(-2.8, -25.6)], 44, 0.45, solid=(0.4, 1.1), glow=(1.05, 1.9)),
        T.Sprite("lantern", 0.8, 2.65, lantern, LAMPS, 44, 0.32, solid=(0.2, 2.3), glow=(2.12, 1.5)),
        T.Sprite("pyre", 2.7, 2.6, pyre, [(5.0, -24.4)], 36, 1.1, solid=(1.0, 1.4), hours=(2, 3, 4)),
        T.Sprite("rick", 2.5, 2.8, rick, [(-25.6, 2.0), (-35.0, -0.6, 0.85), (-31.0, -3.6)], 36, 0.95, solid=(1.0, 2.2)),
        T.Sprite("grave", 1.0, 1.4, grave, [(-13.4, -30.6), (-15.6, -30.2, 0.9), (-17.8, -29.8), (-13.2, -23.6, 1.1), (-19.4, -21.6, 0.85), (-21.6, -30.4, 0.9)], 40, 0.3, 24, solid=(0.35, 1.1)),
        T.Sprite("signpost", 2.4, 2.45, signpost, [(2.2, -39.4)], 44, 0.35, 40, solid=(0.2, 2.0)),
        T.Sprite("cairn", 2.3, 2.0, cairn, [(-24.0, 28.6)], 42, 0.9, 60, solid=(0.95, 1.6)),
        T.Sprite("crag", 5.4, 2.5, crag, CRAGS, 28, 1.0, 70, solid=(1.3, 1.6), covers=(2.5, 1.3)),
        T.Sprite("rowboat", 2.9, 1.0, rowboat, [(12.4, 9.0)], 40, 0.6, 40, solid=(0.8, 0.7)),
        T.Sprite("snowbank", 7.2, 1.5, snowbank, rim(), 24, 1.3, 70, covers=(3.7, 1.7)),
        T.Sprite("farnan", 6.0, 5.4, far_nan, [], 30, 2.4),
        T.Sprite("farcottage", 5.4, 5.4, far_cottage, [], 30, 2.2),
        T.Sprite("farvicarage", 6.9, 7.2, far_vicarage, [], 26, 2.4),
    ]
    groups = [T.Group(nan.x, nan.y, 22, ("nan", "chimney"), 2.4, "farnan"), T.Group(vicarage.x, vicarage.y, 24, ("vicarage", "chimney"), 2.6, "farvicarage"), *[T.Group(c.x, c.y, 22, ("cottage", "chimney"), 2.4, "farcottage") for c in cottages]]
    lamps = [(x, y, 2.12, 120, 0xFFB45A, 0.15) for x, y in LAMPS]
    lamps += [(-2.8, -25.6, 1.5, 190, 0xFF8A3A, 0.25), (0, 32.4, 1.0, 22, 0x7FE8FF, 0.4)]
    for house, x, out, z, watts in ((nan, 0, 0.9, 1.7, 90), (nan, 1.62, 0.7, 1.2, 40), (nan, -1.62, 0.7, 1.2, 40), *[(c, 0, 0.8, 1.5, 80) for c in cottages], (vicarage, 0, 1.1, 1.8, 100), (pieces[0], 1.1, 0.9, 1.7, 90), (pieces[0], -0.9, 1.2, 4.2, 50)):
        w, d, _ = house.size
        lamps.append((*T.turned(house.x, house.y, house.turn)((x, -d / 2 - out, 0))[:2], z, watts, 0xFFA94E, 0.15))
    for house in (nan, vicarage, *cottages, pieces[1]):
        for s in (-1, 1):
            lamps.append((*T.turned(house.x, house.y, house.turn)((s * (house.size[0] / 2 + 0.8), 0, 0))[:2], 1.4, 60, 0xFFA94E, 0.15))
    lamps += [(T.STUDIO + 40 * k, -4.0, 2.2, 90, 0xFFA94E, 0.2) for k, sprite in enumerate(sprites) if not sprite.at]
    return T.World(
        "fell", pieces, sprites, HOURS, ground, far, lamps,
        paints=dict(
            snow=(0xD8E2EE, 0.05, 2.4, 1), farsnow=(0xD8E2EE, 0.02, 0.05, 1), cloud=(0xDCE2EC, 0.0, 1, 1), ice=(0x8FCBD8, 0.08, 1.6, 1), deepice=(0x5AA6C0, 0.1, 0.8, 1),
            limewash=(0xF0D9A8, 0.12, 1.8, 1), fieldstone=(0x8C93A4, 0.18, 5, 1), ashlar=(0xCDBFA4, 0.14, 4, 1), redstone=(0xBE6E58, 0.17, 5, 1), menhir=(0x8390A6, 0.2, 3.2, 1),
            slate=(0x4A6890, 0.16, 5, 1), thatch=(0xC99648, 0.2, 9, 6), hay=(0xE0B24E, 0.16, 7, 3), straw=(0xC7AC6A, 0.12, 5, 1), madder=(0xC23B34, 0.12, 5, 1), woad=(0x3E6FB4, 0.13, 5, 1), teal=(0x2B8C8A, 0.12, 5, 1),
            carving=(0xDCE8F4, 0.02, 4, 1), lichen=(0xC9B54A, 0.14, 6, 1), moss=(0x6C9A5A, 0.16, 6, 1), holly=(0x2C7350, 0.14, 5, 1), berry=(0xE23A3A, 0.04, 5, 1), sage=(0x7FA06A, 0.12, 6, 1),
            yew=(0x2F6B50, 0.18, 5, 1), yewbark=(0x8A5240, 0.2, 7, 5), fir=(0x2B6660, 0.16, 5, 1), log=(0xDDA868, 0.12, 6, 1), faggot=(0x9A6A44, 0.18, 7, 4), clay=(0xC9693F, 0.12, 5, 1), carrot=(0xF08A2C, 0.05, 5, 1), felt=(0x2B2A3A, 0.08, 6, 1), coal=(0x2A2630, 0.12, 6, 1), flag=(0xC4B8A2, 0.14, 4, 1),
            moonstone=(0xA9C6EE, 0.12, 3, 1), moonmark=(0xCFFFF2, 0.0, 3, 1), rubyglass=(0xE2544A, 0.0, 3, 1), skyglass=(0x5C94F0, 0.0, 3, 1),
        ),
        grounds=[
            (0, -42, 4), (0, -35, 5), (0, -26, 8), (-9, -28, 5), (-14, -26, 5), (9, -30, 5), (7, -19, 5), (15, -13, 5), (20, -9, 4), (0, -16, 5), (0, -8, 5), (-9, -7, 4), (-17, -2, 5), (-24, -3, 4), (-29, 3, 3), (0, 1, 4), (0, 10, 4), (0, 18, 4), (0, 28, 8.5), (-14, 12, 5), (-22, 22, 5), (18, 0, 4), (17, 6, 4), (20, 15, 8), (9, 21, 4)],
        fine=[(0, -26, 6), (0, -38, 3), (-14, -27.5, 4), (10.4, -29.6, 3.5), (20.6, -9.4, 4), (-21.5, -0.5, 4), (0, 28, 7.5), (0, 33, 3), (0, -10, 2.5), (0, 3, 2.5), (0, 19, 2.5), (19, 12, 5)],
        outside=lambda x, y: not on_map(x, y),
        edge=(-22.0, -45.0), half=HALF, away=150.0, landmarks=("tower", "spire"), groups=groups,
        suns=dict(morning=(0.42, -0.88, 0.50), evening=(-0.96, 0.03, 0.42)),
    )
