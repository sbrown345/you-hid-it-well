"""The solids that the cast is built from, and a person who can be posed.

Everything faces +Y with its feet on z = 0, in metres. Its right hand is on +X. A paint is a colour, 0xRRGGBB, and
`glow(colour)` is one that shines by itself.
"""
import math
import random
from dataclasses import dataclass

import bpy
from mathutils import Matrix, Vector

Move = Matrix.Translation
LEFT, RIGHT = -1, 1


def spin(degrees, axis="Z"):
    return Matrix.Rotation(math.radians(degrees), 4, axis)


def size(x, y=None, z=None):
    return Matrix.Diagonal((x, x if y is None else y, x if z is None else z, 1))


def mix(a, b, t):
    return a + (b - a) * t


def ease(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def glow(color):
    return color, True


def linear(color):
    c = [((color >> s) & 255) / 255 for s in (16, 8, 0)]
    return (*[v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c], 1.0)


def blend(a, b, t):
    """A colour t of the way from a to b."""
    return sum(round(mix((a >> s) & 255, (b >> s) & 255, t)) << s for s in (16, 8, 0))


def curve(points, steps=6, closed=False):
    """A smooth line through the points (Catmull-Rom)."""
    points = [Vector(p) for p in points]
    n = len(points)
    at = (lambda i: points[i % n]) if closed else (lambda i: points[min(max(i, 0), n - 1)])
    out = []
    for i in range(n if closed else n - 1):
        a, b, c, d = at(i - 1), at(i), at(i + 1), at(i + 2)
        for k in range(steps):
            t = k / steps
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out if closed else out + [points[-1]]


def aim(way, up="Y"):
    return Vector(way).to_track_quat("Z", up).to_matrix().to_4x4()


def along(profile, z):
    """The radius of a (radius, height) profile at a height."""
    rows = sorted(profile, key=lambda p: p[1])
    if z <= rows[0][1]:
        return rows[0][0]
    for (r0, z0), (r1, z1) in zip(rows, rows[1:]):
        if z <= z1:
            return mix(r0, r1, (z - z0) / max(z1 - z0, 1e-6))
    return rows[-1][0]


def material(paint):
    color, shines = paint if isinstance(paint, tuple) else (paint, False)
    name = f"{'glow' if shines else 'paint'}-{color:06X}"
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    tree = m.node_tree
    out = next(n for n in tree.nodes if n.type == "OUTPUT_MATERIAL")
    if shines:
        shader = tree.nodes.new("ShaderNodeEmission")
    else:
        shader = tree.nodes.new("ShaderNodeBsdfDiffuse")
    shader.inputs["Color"].default_value = linear(color)
    tree.links.new(shader.outputs[0], out.inputs["Surface"])
    return m


class Kit:
    """Collects solids, then makes one mesh of each paint."""

    def __init__(self):
        self.meshes = {}

    def add(self, paint, verts, faces, at=Matrix()):
        vs, fs = self.meshes.setdefault(paint, ([], []))
        base = len(vs)
        # Hems and knees rest on the ground, never under it.
        vs.extend((x, y, max(z, 0.0)) for x, y, z in (at @ Vector(v) for v in verts))
        fs.extend(tuple(i + base for i in f) for f in faces)

    def finish(self, scene):
        made = []
        for paint, (verts, faces) in self.meshes.items():
            stuff = material(paint)
            data = bpy.data.meshes.new(stuff.name)
            data.from_pydata(verts, [], faces)
            data.materials.append(stuff)
            data.polygons.foreach_set("use_smooth", [True] * len(faces))
            data.update()
            data.set_sharp_from_angle(angle=math.radians(55))
            obj = bpy.data.objects.new(stuff.name, data)
            if isinstance(paint, tuple):
                obj.lightgroup = "glow"
            scene.collection.objects.link(obj)
            made.append(obj)
        return made

    def lathe(self, paint, profile, at=Matrix(), sides=24, wave=None):
        """Turns a (radius, height) profile round Z. wave(angle, row) scales the radius."""
        verts = []
        for i, (r, z) in enumerate(profile):
            for k in range(sides):
                a = 2 * math.pi * k / sides
                q = max(r, 0.0005) * (wave(a, i) if wave else 1)
                verts.append((q * math.cos(a), q * math.sin(a), z))
        last = len(profile) - 1
        faces = [(i * sides + k, i * sides + (k + 1) % sides, (i + 1) * sides + (k + 1) % sides, (i + 1) * sides + k) for i in range(last) for k in range(sides)]
        faces += [tuple(range(sides))[::-1], tuple(range(last * sides, (last + 1) * sides))]
        self.add(paint, verts, faces, at)

    def ball(self, paint, radius, at=Matrix(), squash=(1, 1, 1), sides=20):
        n = max(sides // 2, 5)
        self.lathe(paint, [(math.sin(math.pi * i / n) * radius, -math.cos(math.pi * i / n) * radius) for i in range(n + 1)], at @ size(*squash), sides)

    def limb(self, paint, a, b, r0, r1, at=Matrix(), sides=14):
        """A sausage from a to b."""
        a, b = Vector(a), Vector(b)
        far = max((b - a).length, 1e-4)
        quarter = [math.pi / 2 * i / 4 for i in range(5)]
        profile = [(r0 * math.sin(q), -r0 * math.cos(q)) for q in quarter] + [(r1 * math.cos(q), far + r1 * math.sin(q)) for q in quarter]
        self.lathe(paint, profile, at @ Move(a) @ aim(b - a if (b - a).length > 1e-4 else (0, 0, 1)), sides)

    def rod(self, paint, a, b, r0, r1, at=Matrix(), sides=14):
        """A cone or cylinder with flat ends."""
        a, b = Vector(a), Vector(b)
        self.lathe(paint, [(r0, 0), (r1, (b - a).length)], at @ Move(a) @ aim(b - a), sides)

    def tube(self, paint, points, radius, at=Matrix(), closed=False, out=None, flat=1.0, sides=10):
        """A pipe along points. paint can be a function of which stretch it is, for stripes. radius is a number or one for each point. With out(point), the way out of a body there, it is a strap `flat` times as thick as it is wide."""
        points = [Vector(p) for p in points]
        n = len(points)
        radii = radius if isinstance(radius, (list, tuple)) else [radius] * n
        verts, side = [], None
        for i, p in enumerate(points):
            before = points[(i - 1) % n] if closed or i else p
            after = points[(i + 1) % n] if closed or i < n - 1 else p
            way = (after - before).normalized()
            if out:
                up = Vector(out(p))
                up = (up - way * up.dot(way)).normalized()
            else:
                if side is None:
                    side = way.orthogonal().normalized()
                up = side = (side - way * side.dot(way)).normalized()
            across = way.cross(up)
            for k in range(sides):
                a = 2 * math.pi * k / sides
                verts.append(p + up * (math.sin(a) * radii[i] * flat) + across * (math.cos(a) * radii[i]))
        faces = [(i * sides + k, i * sides + (k + 1) % sides, ((i + 1) % n) * sides + (k + 1) % sides, ((i + 1) % n) * sides + k) for i in range(n if closed else n - 1) for k in range(sides)]
        if closed and not out:
            # The frame has turned on its way round, so the last ring is joined to the nearest corner of the first.
            faces = faces[: (n - 1) * sides]
            gap = min(range(sides), key=lambda s: (verts[(n - 1) * sides] - verts[s]).length)
            faces += [((n - 1) * sides + k, (n - 1) * sides + (k + 1) % sides, (gap + k + 1) % sides, (gap + k) % sides) for k in range(sides)]
        if not closed:
            faces += [tuple(range(sides))[::-1], tuple(range((n - 1) * sides, n * sides))]
            for end, one, r in ((0, points[0] - points[1], radii[0]), (n - 1, points[-1] - points[-2], radii[-1])):
                if not out and r > 0.004:
                    self.ball(paint, r, at @ Move(points[end]), sides=sides)
        if callable(paint):
            for one in dict.fromkeys(paint(i) for i in range(n)):
                self.add(one, verts, [f for i, f in enumerate(faces) if paint(min(i // sides, n - 1)) == one], at)
        else:
            self.add(paint, verts, faces, at)

    def ring(self, paint, radius, thick, at=Matrix(), sides=28):
        self.tube(paint, [(radius * math.cos(2 * math.pi * k / sides), radius * math.sin(2 * math.pi * k / sides), 0) for k in range(sides)], thick, at, closed=True, out=lambda p: p, sides=8)

    def box(self, paint, x, y, z, at=Matrix(), soft=0.25):
        """A block with its long edges taken off."""
        b = min(x, z) * soft
        edge = [(-x / 2 + b, -z / 2), (x / 2 - b, -z / 2), (x / 2, -z / 2 + b), (x / 2, z / 2 - b), (x / 2 - b, z / 2), (-x / 2 + b, z / 2), (-x / 2, z / 2 - b), (-x / 2, -z / 2 + b)]
        self.slab(paint, edge, y, at)

    def slab(self, paint, edge, thick, at=Matrix()):
        """A flat shape in XZ, `thick` deep."""
        n = len(edge)
        verts = [(x, thick / 2, z) for x, z in edge] + [(x, -thick / 2, z) for x, z in edge]
        faces = [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(k, k + n, (k + 1) % n + n, (k + 1) % n) for k in range(n)]
        self.add(paint, verts, faces, at)

    def drape(self, paint, profile, at=Matrix(), hem=None, gap=None, panel=None, facing=0, wave=None, warp=None, thick=0.014, depth=1.0, sides=48, rows=16):
        """Cloth or hair hung round Z: a shell with an inside, following a (radius, height) profile from the top down.

        Angles are in degrees from the front, + to the figure's right, -180 to 180. hem(angle) is the height it is cut at,
        gap(t) half the opening in front at t from top 0 to hem 1, or panel(t) half of what there is, round the angle `facing`, wave(angle, t) scales the radius, warp(point, t) moves it.
        """
        line = [tuple(p) for p in curve([(r, z, 0) for r, z in profile], 8)]
        turned = lambda i: (lambda d: (-d[1] / d[2], d[0] / d[2]))((lambda a, b: (b[0] - a[0], b[1] - a[1], max(math.hypot(b[0] - a[0], b[1] - a[1]), 1e-6)))(line[max(i - 1, 0)], line[min(i + 1, len(line) - 1)]))
        way = [turned(i) for i in range(len(line))]
        open_ = gap or panel
        count = sides + 1 if open_ else sides
        outer, inner = [], []
        for j in range(rows + 1):
            t = j / rows
            for k in range(count):
                g = gap(t) if gap else 0
                a = facing + panel(t) * (2 * k / sides - 1) if panel else g + (360 - 2 * g) * k / sides
                signed = (a + 180) % 360 - 180 if a != 180 else 180
                end = len(line) - 1.0
                if hem:
                    cut = hem(signed)
                    for i in range(1, len(line)):
                        if line[i][1] <= cut:
                            end = i - 1 + (line[i - 1][1] - cut) / max(line[i - 1][1] - line[i][1], 1e-6)
                            break
                s = max(end, 0) * t
                i = min(int(s), len(line) - 2)
                r, z = mix(line[i][0], line[i + 1][0], s - i), mix(line[i][1], line[i + 1][1], s - i)
                w = wave(signed, t) if wave else 1
                rad = math.radians(a)
                place = lambda rr, zz: Vector((rr * math.sin(rad), rr * math.cos(rad) * depth, zz))
                p = place(r * w, z)
                inward = place(max(r * w - way[i][0] * thick, 0.0), z - way[i][1] * thick) - p
                if warp:
                    p = warp(p, t)
                outer.append(p)
                inner.append(p + inward)
        n = len(outer)
        step = lambda k: k + 1 if open_ else (k + 1) % sides
        faces = []
        for j in range(rows):
            for k in range(sides):
                a, b, c, d = j * count + k, j * count + step(k), (j + 1) * count + step(k), (j + 1) * count + k
                faces += [(a, b, c, d), (d + n, c + n, b + n, a + n)]
        for k in range(sides):
            faces.append((rows * count + k, rows * count + step(k), rows * count + step(k) + n, rows * count + k + n))
            faces.append((step(k), k, k + n, step(k) + n))
        if open_:
            for j in range(rows):
                for k in (0, sides):
                    a, b = j * count + k, (j + 1) * count + k
                    faces.append((a, b, b + n, a + n))
        self.add(paint, outer + inner, faces, at)


def bend(a, b, upper, lower, pole, stretch=1.0):
    """Where the elbow or knee is, and the end, which comes nearer if it is out of reach."""
    a, b = Vector(a), Vector(b)
    line = b - a
    reach = (upper + lower) * stretch
    if line.length > reach:
        b = a + line.normalized() * reach
        line = b - a
    grow = max(line.length * 1.002 / (upper + lower), 1.0)
    u, l = upper * grow, lower * grow
    d = max(line.length, 1e-4)
    x = (u * u - l * l + d * d) / (2 * d)
    way = line / d
    pole = Vector(pole)
    pole = (pole - way * pole.dot(way)).normalized()
    return a + way * x + pole * math.sqrt(max(u * u - x * x, 0.0)), b


@dataclass(frozen=True)
class Build:
    """How somebody is made. Lengths in metres."""
    hip: float = 0.40
    shoulder: float = 0.74
    across: float = 0.145
    stance: float = 0.085
    neck: float = 0.80
    head: float = 1.0
    skull: tuple = (0.195, 0.188, 0.2)
    arm: float = 0.36
    arms: tuple = (0.052, 0.042)
    legs: tuple = (0.066, 0.056)
    hand: float = 0.056
    foot: tuple = (0.062, 0.098, 0.05)


@dataclass(frozen=True)
class Pose:
    """hands and feet are for the left, then the right.

    A hand is (out, forward, up) from its shoulder in arm's lengths. A foot is (out, forward, up, toe) in metres from where
    it stands, and how many degrees its toe is raised.
    """
    hands: tuple = ((0.28, 0.12, -0.9), (0.28, 0.12, -0.9))
    feet: tuple = ((0, 0, 0, 0), (0, 0, 0, 0))
    elbows: tuple = ((0.6, -1, -0.2), (0.6, -1, -0.2))
    grab: tuple = (None, None)
    lean: float = 0
    turn: float = 0
    tilt: float = 0
    head: tuple = (0, 0, 0)
    bob: float = 0
    shift: float = 0
    # Where cloth and hair go: how far they are blown back, and where they are in their waving.
    drag: float = 0
    flutter: float = 0
    body: Matrix = None
    knees: tuple = (0.15, 1, 0)
    # Which of its own gestures a figure makes.
    beat: int = 0


class Person:
    def __init__(self, kit, build, pose):
        self.kit, self.b, self.pose = kit, build, pose
        b = build
        # The middle of the feet is what it turns on, not the ankles.
        self.ground = Move((0, -b.foot[1] * 0.4, 0)) @ (pose.body or Matrix())
        self.root = self.ground @ Move((pose.shift, 0, pose.bob))
        self.torso = self.root @ Move((0, 0, b.hip)) @ spin(-pose.turn) @ spin(pose.tilt, "Y") @ spin(-pose.lean, "X") @ Move((0, 0, -b.hip))
        nod, yaw, roll = pose.head
        self.head = self.torso @ Move((0, 0.01, b.neck)) @ spin(-yaw) @ spin(roll, "Y") @ spin(nod, "X") @ Move((0, 0, b.head - b.neck))
        self.shoulders, self.elbows, self.hands, self.hips, self.knees, self.ankles = {}, {}, {}, {}, {}, {}
        for n, side in enumerate((LEFT, RIGHT)):
            start = Vector((b.across * side, 0, b.shoulder))
            o, f, u = pose.hands[n]
            end = start + Vector((o * side, f, u)) * b.arm
            if pose.grab[n]:
                end = self.torso.inverted() @ self.ground @ Vector(pose.grab[n])
            eo, ef, eu = pose.elbows[n]
            elbow, end = bend(start, end, b.arm * 0.5, b.arm * 0.5, (eo * side, ef, eu))
            self.shoulders[side], self.elbows[side], self.hands[side] = self.torso @ start, self.torso @ elbow, self.torso @ end
            out, forward, up, toe = pose.feet[n]
            hip = self.torso @ Vector((b.stance * 0.85 * side, 0, b.hip))
            tall = b.foot[2]
            ankle = Vector(((b.stance + out) * side, forward, tall * 1.5 + up))
            knee, ankle = bend(hip, self.ground @ ankle, (b.hip - tall) * 0.5, (b.hip - tall) * 0.5, self.ground.to_3x3() @ Vector((pose.knees[0] * side, *pose.knees[1:])), 1.25)
            self.hips[side], self.knees[side], self.ankles[side] = hip, knee, ankle
        self.toes = {LEFT: pose.feet[0][3], RIGHT: pose.feet[1][3]}
        self.shape, self.depth = [(0.15, 0)], 0.85

    # Body

    def trunk(self, paint, profile, depth=0.85, **more):
        """The clothes or skin of the body, from the neck down. Belts and sashes are laid on the last one made."""
        self.shape, self.depth = [tuple(p[:2]) for p in curve([(r, z, 0) for r, z in profile], 6)], depth
        self.kit.drape(paint, profile, self.torso, depth=depth, **more)

    def around(self, z, angle, off=0.0):
        r = along(self.shape, z) + off
        a = math.radians(angle)
        return Vector((r * math.sin(a), r * math.cos(a) * self.depth, z))

    def belt(self, paint, z, wide, tilt=0.0, high=0.0, off=0.004, thick=0.35, steps=40):
        """A strap round the trunk. tilt lifts it at the angle `high`, so a sash goes over one shoulder."""
        points = [self.around(z + tilt * math.cos(math.radians(a - high)), a, off) for a in (360 * k / steps for k in range(steps))]
        self.kit.tube(paint, points, wide / 2, self.torso, closed=True, out=lambda p: (p.x, p.y / self.depth, 0), flat=thick)

    def skirt(self, paint, profile, folds=0.05, count=9, drag=1.0, over=0.0, **more):
        """Hangs from the waist and gives way to the legs under it. over is how far it stays off another skirt that does too."""
        into = self.torso.inverted()
        legs = []
        for side in (LEFT, RIGHT):
            hip, knee, ankle = (into @ v for v in (self.hips[side], self.knees[side], self.ankles[side]))
            legs += [hip.lerp(knee, k / 8) for k in range(9)] + [knee.lerp(ankle, k / 8) for k in range(1, 9)]
        room = self.b.legs[0] + 0.022 + over
        pose = self.pose

        def reach(z, axis, way):
            return max(way * p[axis] - max(abs(p.z - z) - 0.03, 0) * 0.9 for p in legs) + room

        def warp(p, t):
            a = math.atan2(p.x, p.y)
            push = reach(p.z, 1, 1 if p.y >= 0 else -1)
            share = min(abs(math.cos(a)) * 1.3, 1)
            y = p.y
            if push * share > abs(p.y):
                y = math.copysign(push * share, p.y)
            x = p.x
            wide = reach(p.z, 0, 1 if x >= 0 else -1) * min(abs(math.sin(a)) * 1.3, 1)
            if wide > abs(x):
                x = math.copysign(wide, x)
            y -= pose.drag * drag * t * t * (0.6 if p.y < 0 else 0.25)
            return Vector((x, y, p.z + pose.drag * drag * t * t * (0.35 if p.y < 0 else 0)))

        ripple = lambda a, t: 1 + folds * t * math.sin(math.radians(a) * count + pose.flutter)
        self.kit.drape(paint, profile, self.torso, wave=ripple, warp=warp, depth=more.pop("depth", self.depth), **more)

    # Limbs

    def arm(self, side, skin, sleeve=None, to=0.9, fat=0.012, flare=1.0, cuff=None, hand=True, point=False):
        k, b = self.kit, self.b
        s, e, h = self.shoulders[side], self.elbows[side], self.hands[side]
        r0, r1 = b.arms
        mid = (r0 + r1) / 2
        k.limb(skin, s, e, r0, mid)
        k.limb(skin, e, h, mid, r1 * 0.92)
        if sleeve is not None:
            k.limb(sleeve, s, e if to > 0.5 else s.lerp(e, to * 2), r0 + fat, mid + fat)
            if to > 0.5:
                end = e.lerp(h, to * 2 - 1)
                k.ball(sleeve, mid + fat, Move(e))
                k.rod(sleeve, e, end, mid + fat, (r1 + fat) * flare)
                if cuff is not None:
                    k.rod(cuff, end - (h - e).normalized() * 0.012, end + (h - e).normalized() * 0.02, (r1 + fat) * flare * 1.08, (r1 + fat) * flare * 1.08)
        if hand:
            self.mitten(side, skin, point)

    def grip(self, side):
        """The hand's own place: its fingers point along +Z."""
        e, h = self.elbows[side], self.hands[side]
        return Move(h) @ aim(h - e) @ Move((0, 0, self.b.hand * 0.5))

    def mitten(self, side, skin, point=False):
        k, r, at = self.kit, self.b.hand, self.grip(side)
        k.ball(skin, r, at, (1, 0.88, 1.1))
        up = at.to_3x3().inverted() @ Vector((-side * 0.7, 0.4, 0.6))
        thumb = Vector((up.x, up.y, 0)).normalized() * r * 0.85 + Vector((0, 0, r * 0.35))
        k.ball(skin, r * 0.42, at @ Move(thumb), (1, 1, 1.25))
        if point:
            k.limb(skin, (0, 0, r * 0.4), (0, 0, r * 2.2), r * 0.42, r * 0.36, at)

    def wristband(self, side, paint, t=0.80, wide=0.036, off=0.006):
        e, h = self.elbows[side], self.hands[side]
        way = (h - e).normalized()
        mid = e.lerp(h, t)
        r = mix(sum(self.b.arms) / 2, self.b.arms[1] * 0.92, t) + off
        self.kit.lathe(paint, [(r * 0.9, -wide / 2), (r, -wide / 2 + 0.004), (r, wide / 2 - 0.004), (r * 0.9, wide / 2)], Move(mid) @ aim(way), 16)

    def leg(self, side, paint, r=None):
        k = self.kit
        r0, r1 = r or self.b.legs
        k.limb(paint, self.hips[side], self.knees[side], r0, (r0 + r1) / 2)
        k.limb(paint, self.knees[side], self.ankles[side], (r0 + r1) / 2, r1 * 0.85)

    def sole(self, side):
        """The foot's own place, on the ground under the heel, with the toe along +Y."""
        wide, long, tall = self.b.foot
        return Move(self.ankles[side]) @ self.ground.to_3x3().to_4x4() @ spin(-side * 9) @ spin(self.toes[side], "X") @ Move((0, 0, -tall * 1.5))

    def shoe(self, side, paint, sole=None, shaft=0.0, top=None, big=1.0):
        """shaft is how far up the shin the boot goes, 0 to 1."""
        k, at = self.kit, self.sole(side)
        wide, long, tall = (v * big for v in self.b.foot)
        k.ball(paint, 1, at @ Move((0, long * 0.42, tall * 0.95)), (wide, long, tall))
        k.ball(paint, 1, at @ Move((0, -long * 0.05, tall * 1.1)), (wide * 0.9, long * 0.62, tall * 1.1))
        if sole is not None:
            k.lathe(sole, [(0.96, -0.12), (1.06, -0.02), (1.06, 0.30), (0.98, 0.40)], at @ Move((0, long * 0.34, 0)) @ size(wide * 1.02, long * 1.10, tall))
        if shaft:
            a, n = self.ankles[side], self.knees[side]
            end = a.lerp(n, shaft)
            r = self.b.legs[1] + 0.012
            k.limb(paint, a, end, r, r * 1.08)
            if top is not None:
                way = (end - a).normalized()
                k.rod(top, end + way * 0.0, end + way * r * 0.55, r * 1.2, r * 1.28)

    def barefoot(self, side, skin):
        k, at = self.kit, self.sole(side)
        wide, long, tall = self.b.foot
        k.ball(skin, 1, at @ Move((0, long * 0.36, tall * 0.72)), (wide * 0.86, long * 0.92, tall * 0.72))
        for n in range(4):
            k.ball(skin, wide * (0.36 - n * 0.045), at @ Move((-side * wide * (0.56 - n * 0.38), long * (1.16 - n * n * 0.035), tall * 0.5)))

    def sandal(self, side, skin, strap):
        self.barefoot(side, skin)
        k, at = self.kit, self.sole(side)
        wide, long, tall = self.b.foot
        k.lathe(strap, [(1.0, 0), (1.08, tall * 0.12), (1.0, tall * 0.34)], at @ Move((0, long * 0.42, 0)) @ size(wide * 1.02, long * 1.06, 1))
        k.tube(strap, [(wide * 0.98 * math.cos(q), long * 0.45, tall * (0.35 + 1.18 * math.sin(q))) for q in (math.pi * i / 8 for i in range(9))], 0.011, at)

    # Head

    def on(self, angle, lift, off=0.0):
        """A place on the skull, `angle` to the figure's right and `lift` up. Its +Y points out and its +Z up."""
        a, l = math.radians(angle), math.radians(lift)
        n = Vector((math.sin(a) * math.cos(l), math.cos(a) * math.cos(l), math.sin(l)))
        s = Vector(self.b.skull)
        p = Vector((n.x * s.x, n.y * s.y, n.z * s.z))
        y = Vector((n.x / s.x, n.y / s.y, n.z / s.z)).normalized()
        x = y.cross(Vector((0, 0, 1))).normalized()
        z = x.cross(y)
        return self.head @ Move(p + y * off) @ Matrix((x, y, z)).transposed().to_4x4()

    def line(self, paint, spots, thick, off=0.002):
        """A stroke across the face through (angle, lift) spots."""
        self.kit.tube(paint, [self.on(a, l, off).translation for a, l in (p[:2] for p in curve([(a, l, 0) for a, l in spots], 5))], thick, sides=8)

    def skin(self, paint, blush, ears=0.045, jaw=None):
        k = self.kit
        self.tone = paint
        k.ball(paint, 1, self.head, self.b.skull, sides=28)
        b = self.b
        k.limb(paint, (0, 0, b.shoulder - 0.02), (0, 0.01, b.head - b.skull[2] * 0.6), b.skull[0] * 0.42, b.skull[0] * 0.42, self.torso)
        if jaw:
            k.ball(paint, 1, self.head @ Move(jaw[0]), jaw[1], sides=24)
        for side in (LEFT, RIGHT):
            if ears:
                at = self.on(side * 92, -6) @ spin(side * -20, "Z")
                k.ball(paint, ears, at @ Move((0, ears * 0.25, 0)), (0.8, 0.95, 1.15))
                k.ball(blend(paint, blush, 0.55), ears * 0.62, at @ Move((side * ears * -0.38, ears * 0.45, 0)), (0.7, 0.9, 1.1))

    def face(self, brow, blush, eye=0x241820, wide=25, high=3, eyes=(0.021, 0.031), brows=(0, 0), brow_high=21, brow_thick=0.0095, nose=(0.034, 0.03, 0.03), nose_paint=None, mouth=(0.0, 12), mouth_paint=0x7A2E2A, cheeks=0.042, lids=None, bags=None, glint=True, low=-28, brow_out=11):
        """brows is how many degrees the inner ends are raised, left then right. mouth is (smile, half width)."""
        k = self.kit
        for n, side in enumerate((LEFT, RIGHT)):
            at = self.on(side * wide, high)
            k.ball(eye, 1, at, (eyes[0], 0.011, eyes[1]), sides=16)
            if glint:
                k.ball(0xFFFFFF, eyes[0] * 0.36, at @ Move((-eyes[0] * 0.32, 0.0105, eyes[1] * 0.42)), (1, 0.4, 1), sides=8)
            if lids is not None:
                k.ball(lids, 1, at @ Move((0, 0.002, eyes[1] * 0.72)), (eyes[0] * 1.62, 0.014, eyes[1] * 0.62), sides=16)
            if bags is not None:
                self.line(bags, [(side * (wide - 8), high - 11), (side * wide, high - 14), (side * (wide + 8), high - 11)], 0.0065, 0.0)
            up = brows[n]
            self.line(brow, [(side * (wide - brow_out), brow_high + up), (side * wide, brow_high + 2.5), (side * (wide + brow_out), brow_high - up * 0.6)], brow_thick, 0.004)
            if cheeks:
                # Blood under the skin, not paint on it.
                k.ball(blend(self.tone, blush, 0.60), 1, self.on(side * (wide + 17), high - 18, -0.004), (cheeks, 0.0085, cheeks * 0.82), sides=16)
        k.ball(nose_paint or blend(self.tone, blush, 0.50), 1, self.on(0, high - 10, nose[1] * 0.45), nose, sides=16)
        if mouth:
            smile, half = mouth
            self.line(mouth_paint, [(-half, low + smile), (-half * 0.5, low - smile * 0.4), (half * 0.5, low - smile * 0.4), (half, low + smile)], 0.0075, 0.001)

    def hair(self, paint, profile, hem, back=0.0, up=0.0, **more):
        """Hung on the skull. Heights are from the middle of the head."""
        self.kit.drape(paint, profile, self.head @ Move((0, -back, up)), hem=hem, **more)


def streaks(p, paint, profile, angles, hem, top, thick, back=0.0, warp=None, flat=0.5):
    """Locks of another colour that lie on hair of this profile, from height `top` down to its hem."""
    line = curve([(r, z, 0) for r, z in profile], 5)
    for a in angles:
        q = [v for v in line if hem(a) + 0.004 < v.y < top]
        first, last = line.index(q[0]), sum(v.y > hem(a) for v in line)
        points = [Vector((v.x * math.sin(math.radians(a)), v.x * math.cos(math.radians(a)), v.y)) for v in q]
        if warp:
            points = [warp(v, (first + i) / last) for i, v in enumerate(points)]
        n = len(points)
        radii = [thick * math.sin(math.pi * mix(0.12, 0.94, i / (n - 1))) for i in range(n)]
        p.kit.tube(paint, points, radii, p.head @ Move((0, -back, 0)), out=lambda v: v, flat=flat, sides=8)


def parted(front, back, edge=55, soft=16):
    """A hem at height `front` across the face and `back` round the rest."""
    return lambda a: mix(front, back, ease((abs(a) - edge + soft / 2) / soft))


def tufts(kit, paint, at, reach, many, long, thick, seed, where=lambda v: True, curl=1.0, fall=0.0):
    """Locks that stick out of a ball of hair, bent by chance. fall is how far their tips hang."""
    r = random.Random(seed)
    made = 0
    while made < many:
        v = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized()
        if not where(v):
            continue
        made += 1
        base = Vector([v[i] * reach[i] for i in range(3)])
        side = v.orthogonal().normalized() * r.uniform(-0.6, 0.6) + v.cross(v.orthogonal()).normalized() * r.uniform(-0.6, 0.6)
        l = long * r.uniform(0.7, 1.25)
        down = Vector((0, 0, -fall * l))
        points = curve([base * 0.8, base + v * l * 0.40 + side * l * 0.25 * curl, base + v * l * 0.70 + side * l * 0.9 * curl + down * 0.6, base + v * l * 0.55 + side * l * 1.3 * curl + down * 1.3][: 4 if fall else 3], 4)
        kit.tube(paint, points, [thick * mix(1, 0.35, i / (len(points) - 1)) for i in range(len(points))], at, sides=8)


def flame(kit, at, wide, tall, paints, beat=0.0):
    """Nested tongues, each in front of the last as seen from -Y, so that all the colours show. beat is 0 to 1 of a loop."""
    turn = 2 * math.pi * beat
    for n, paint in enumerate(paints):
        s = 1 - 0.27 * n
        lean = 0.16 * math.sin(turn + n * 1.3)
        h = tall * s * (1 + 0.07 * math.sin(turn + n * 2.1))
        points, radii = [], []
        for i in range(13):
            t = i / 12
            points.append((wide * lean * t * t * 1.4 + wide * 0.10 * math.sin(turn - t * 5 + n) * t, -wide * 0.30 * n, h * t))
            radii.append(wide * 0.5 * s * max(math.sin(math.pi * min(t * 0.86 + 0.14, 1) ** 0.72) ** 0.9, 0.02))
        kit.tube(glow(paint), points, radii, at, sides=14)
