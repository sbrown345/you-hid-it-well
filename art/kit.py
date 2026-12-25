"""What every model is built from in Blender: paints, simple solids, and the parts that buildings share."""
import math
import random

import bpy
from mathutils import Matrix, Vector

import plan as T

Move = Matrix.Translation
PARTS = {}
GLOWS = {"glass": (0xFFB454, 1.1), "lamp": (0xFFD27A, 2.2), "crystal": (0x7FF0E8, 1.7), "ember": (0xFF7A2A, 2.4)}

# colour, how much it mottles, size of the mottling, stretch
PAINTS = dict(
    cream=(0xF6E7C4, 0.10, 1.6, 1), sand=(0xEFCB8E, 0.10, 1.6, 1), rose=(0xEDB49A, 0.10, 1.6, 1), chalk=(0xD9D3C3, 0.12, 1.6, 1),
    timber=(0x7A4A2C, 0.22, 7, 9), plank=(0xA5673A, 0.20, 6, 8), dark=(0x4B3024, 0.15, 6, 6), red=(0xD9533A, 0.13, 5, 1), blue=(0x4C74C4, 0.13, 5, 1), green=(0x3FA57A, 0.10, 4, 1),
    stone=(0xB3A996, 0.16, 5, 1), slab=(0xDCC493, 0.10, 3, 1), mortar=(0x857A69, 0.12, 6, 1), iron=(0x39404E, 0.05, 6, 1), glass=(0xBFE2EE, 0.06, 2, 1), lamp=(0xFFF3D0, 0.0, 2, 1),
    crystal=(0xBDF7F0, 0.05, 3, 1), ember=(0xFFB060, 0.1, 6, 1),
    grass=(0x7DBB45, 0.22, 1.4, 1), blade=(0x69B23C, 0.10, 3, 1), leaf=(0x4FA045, 0.16, 5, 1), leaf2=(0x86BF44, 0.16, 5, 1), bark=(0x7F5B3C, 0.2, 7, 5), sail=(0xFFF6E2, 0.04, 3, 1), water=(0x4FB4E4, 0.10, 4, 1),
    pink=(0xFF7C9C, 0.05, 5, 1), yellow=(0xFFD84E, 0.05, 5, 1), violet=(0x9C78E0, 0.05, 5, 1), gold=(0xFFC94A, 0.04, 4, 1), earth=(0x7A5A3E, 0.2, 5, 1), white=(0xFFFFFF, 0.0, 1, 1), black=(0x0E1018, 0.0, 1, 1),
)


def linear(color):
    c = [((color >> s) & 255) / 255 for s in (16, 8, 0)]
    return (*[v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c], 1.0)


def paint(name, color, mottle, size, stretch):
    """A colour times each block's own tint, times some noise that follows the model."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    tree = m.node_tree
    bsdf = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 1.0
    bsdf.inputs["Specular IOR Level"].default_value = 0.0
    tint = tree.nodes.new("ShaderNodeVertexColor")
    tint.layer_name = "tint"
    where = tree.nodes.new("ShaderNodeTexCoord")
    scale = tree.nodes.new("ShaderNodeMapping")
    scale.inputs["Scale"].default_value = (1, 1, 1 / stretch)
    noise = tree.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = size
    noise.inputs["Detail"].default_value = 5
    noise.inputs["Roughness"].default_value = 0.65
    level = tree.nodes.new("ShaderNodeMapRange")
    level.inputs["From Min"].default_value, level.inputs["From Max"].default_value = 0.3, 0.7
    level.inputs["To Min"].default_value, level.inputs["To Max"].default_value = 1 - mottle * 1.6, 1 + mottle * 0.6
    tree.links.new(where.outputs["Object"], scale.inputs["Vector"])
    tree.links.new(scale.outputs[0], noise.inputs["Vector"])
    tree.links.new(noise.outputs["Fac" if "Fac" in noise.outputs else 0], level.inputs["Value"])
    first = tree.nodes.new("ShaderNodeVectorMath")
    first.operation = "MULTIPLY"
    first.inputs[0].default_value = linear(color)[:3]
    tree.links.new(tint.outputs["Color"], first.inputs[1])
    second = tree.nodes.new("ShaderNodeVectorMath")
    second.operation = "SCALE"
    tree.links.new(first.outputs[0], second.inputs[0])
    tree.links.new(level.outputs[0], second.inputs["Scale"])
    tree.links.new(second.outputs[0], bsdf.inputs["Base Color"])
    if name in GLOWS:
        bsdf.inputs["Emission Color"].default_value = linear(GLOWS[name][0])
        bsdf.inputs["Emission Strength"].default_value = GLOWS[name][1]


def spin(degrees, axis="Z"):
    return Matrix.Rotation(math.radians(degrees), 4, axis)


def spot(x, y, turn=0.0, z=0.0):
    return Move((x, y, z)) @ spin(turn)


class Kit:
    """Collects simple solids for one model, in the model's own place, then makes one mesh of each paint.

    `rng` starts from the model's kind, so that every copy of a kind comes out the same."""

    def __init__(self, name, at=Matrix(), seed=None):
        self.name, self.at, self.meshes = name, at, {}
        self.rng = random.Random(seed or name)

    def add(self, paint, verts, faces, at=None, tint=1.0, smooth=False):
        vs, fs, ts = self.meshes.setdefault((paint, smooth), ([], [], []))
        base = len(vs)
        vs.extend((at @ Vector(v)) if at else Vector(v) for v in verts)
        fs.extend(tuple(i + base for i in f) for f in faces)
        ts.extend([(tint,) * 3 if isinstance(tint, (int, float)) else tint] * len(faces))

    def box(self, paint, size, at=Matrix(), tint=1.0):
        x, y, z = (s / 2 for s in size)
        verts = [(sx * x, sy * y, sz * z) for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]
        self.add(paint, verts, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], at, tint)

    def lathe(self, paint, profile, at=Matrix(), sides=16, smooth=True, caps=True, tint=1.0, wave=lambda a, i: 1.0):
        """A shape turned round z, from (radius, height) pairs."""
        verts, faces = [], []
        for i, (r, z) in enumerate(profile):
            verts += [(r * wave(2 * math.pi * k / sides, i) * math.cos(2 * math.pi * k / sides), r * wave(2 * math.pi * k / sides, i) * math.sin(2 * math.pi * k / sides), z) for k in range(sides)]
        for i in range(len(profile) - 1):
            for k in range(sides):
                a, b = i * sides + k, i * sides + (k + 1) % sides
                faces.append((a, b, b + sides, a + sides))
        if caps:
            faces += [tuple(range(sides))[::-1], tuple(range((len(profile) - 1) * sides, len(profile) * sides))]
        self.add(paint, verts, faces, at, tint, smooth)

    def ball(self, paint, radius, at=Matrix(), squash=(1, 1, 1), lumps=0.0, seed=0, rings=8, sides=12, tint=1.0):
        r = random.Random(seed)
        phases = [(r.uniform(0, 6.3), r.uniform(0, 6.3)) for _ in range(3)]
        verts, faces = [], []
        for i in range(rings + 1):
            th = math.pi * i / rings
            for k in range(sides):
                ph = 2 * math.pi * k / sides
                q = radius * (1 + lumps * sum(math.sin((n + 2) * ph + a) * math.sin((n + 2) * th + b) for n, (a, b) in enumerate(phases)))
                verts.append((q * squash[0] * math.sin(th) * math.cos(ph), q * squash[1] * math.sin(th) * math.sin(ph), q * squash[2] * math.cos(th)))
        for i in range(rings):
            for k in range(sides):
                a, b = i * sides + k, i * sides + (k + 1) % sides
                faces.append((a, a + sides, b + sides, b))
        self.add(paint, verts, faces, at, tint, True)

    def rod(self, paint, a, b, r0, r1, at=Matrix(), sides=8, tint=1.0):
        a, b = Vector(a), Vector(b)
        self.lathe(paint, [(r0, 0), (r1, (b - a).length)], at @ Move(a) @ (b - a).to_track_quat("Z", "Y").to_matrix().to_4x4(), sides, tint=tint)

    def finish(self):
        made = PARTS.setdefault(self.name, [])
        for (name, smooth), (verts, faces, tints) in self.meshes.items():
            data = bpy.data.meshes.new(f"{self.name}-{name}")
            data.from_pydata([tuple(v) for v in verts], [], faces)
            data.materials.append(bpy.data.materials[name])
            layer = data.color_attributes.new("tint", "FLOAT_COLOR", "CORNER")
            layer.data.foreach_set("color", [c for f, t in zip(faces, tints) for _ in f for c in (*t, 1.0)])
            data.polygons.foreach_set("use_smooth", [smooth] * len(faces))
            data.update()
            obj = bpy.data.objects.new(data.name, data)
            obj.matrix_world = self.at
            bpy.context.scene.collection.objects.link(obj)
            if name in GLOWS:
                obj.lightgroup = "lamps"
                obj.visible_shadow = False
            made.append(obj)
        return made

    # Parts that buildings share. Each faces -y.

    def shade(self, low=0.82, high=1.08):
        v = self.rng.uniform(low, high)
        return (v * self.rng.uniform(0.97, 1.03), v, v * self.rng.uniform(0.95, 1.02))

    def masonry(self, wide, high, at, block=0.42, course=0.24, paint="stone", deep=0.1, back="mortar", gap=0.035):
        """Blocks in courses, from the lower left corner."""
        rows = max(1, round(high / course))
        step = high / rows
        self.box(back, (wide, deep * 0.6, high), at @ Move((wide / 2, deep * 0.2, high / 2)))
        for j in range(rows):
            x = 0.0
            while x < wide - 0.01:
                w = min(block * self.rng.uniform(0.7, 1.35), wide - x)
                if wide - x - w < block * 0.4:
                    w = wide - x
                self.box(paint, (w - gap, deep, step - gap), at @ Move((x + w / 2, -self.rng.uniform(0, 0.035), (j + 0.5) * step)), self.shade())
                x += w

    def around(self, w, d, h, z=0.0, **more):
        for wide, deep, turn in ((w, d, 0), (d, w, 90), (w, d, 180), (d, w, 270)):
            self.masonry(wide, h, spin(turn) @ Move((-wide / 2, -deep / 2, z)), **more)

    def window(self, at, w=0.74, h=0.92, shutters=None, frame="timber", bars=True):
        self.box("glass", (w, 0.06, h), at @ Move((0, -0.02, 0)))
        for sx in (-1, 1):
            self.box(frame, (0.09, 0.16, h + 0.16), at @ Move((sx * (w / 2 + 0.03), -0.03, 0)), self.shade(0.9, 1.1))
        for sz in (-1, 1):
            self.box(frame, (w + 0.16, 0.16, 0.09), at @ Move((0, -0.03, sz * (h / 2 + 0.03))), self.shade(0.9, 1.1))
        if bars:
            self.box(frame, (0.05, 0.1, h), at @ Move((0, -0.03, 0)))
            self.box(frame, (w, 0.1, 0.05), at @ Move((0, -0.03, h * 0.12)))
        if shutters:
            for sx in (-1, 1):
                for k in range(3):
                    self.box(shutters, (0.115, 0.06, h + 0.1), at @ Move((sx * (w / 2 + 0.15 + k * 0.12), -0.07, 0)), self.shade(0.85, 1.05))

    def door(self, at, w=0.95, h=1.85, wood="plank", frame="timber"):
        for k in range(5):
            self.box(wood, (w / 5 - 0.02, 0.1, h), at @ Move((-w / 2 + (k + 0.5) * w / 5, -0.03, h / 2)), self.shade(0.8, 1.1))
        for sx in (-1, 1):
            self.box(frame, (0.13, 0.2, h + 0.1), at @ Move((sx * (w / 2 + 0.06), -0.05, h / 2)))
        self.box(frame, (w + 0.4, 0.24, 0.15), at @ Move((0, -0.06, h + 0.1)))
        self.box("stone", (w + 0.4, 0.5, 0.14), at @ Move((0, -0.2, 0.07)))
        self.ball("gold", 0.05, at @ Move((w * 0.32, -0.12, h * 0.48)))

    def tiles(self, color, at, wide, fall, across=0.3, course=0.36):
        """Rows of roof tiles going down from the origin along -z, lying on a plane that faces -y."""
        rows, n = round(fall / course), round(wide / across)
        for j in range(rows):
            for k in range(-1 if j % 2 else 0, n):
                u = (k + (0.5 if j % 2 else 0.0)) * wide / n
                left, right = max(u, 0), min(u + wide / n, wide)
                if right - left < 0.03:
                    continue
                self.box(color, (right - left - 0.018, 0.05, fall / rows * 1.22), at @ Move(((left + right) / 2, -0.045, -(j + 0.5) * fall / rows)) @ spin(-6, "X"), self.shade(0.72, 1.12))

    def crown(self, at, r, seed, tall=1.0, color="leaf", clumps=110):
        """A crown of leaf clumps over a dark core."""
        q = random.Random(seed)
        self.ball(color, r * 0.86, at, (1, 1, tall), 0.05, seed, 10, 16, 0.55)
        for n in range(clumps):
            z = 1 - 2 * (n + 0.5) / clumps
            a = n * 2.399963
            s = math.sqrt(1 - z * z)
            lit = 0.72 + 0.3 * (z + 1) / 2 + q.uniform(-0.1, 0.1)
            self.ball(color, r * q.uniform(0.2, 0.29), at @ Move((s * math.cos(a) * r * 0.83, s * math.sin(a) * r * 0.83, z * r * 0.83 * tall)), (1, 1, 0.8), 0.12, n, 5, 7, lit)


def flagstones(kit, inside, box=(-19, -19, 19, 19), paint="slab", under="mortar", size=(0.7, 1.7), deep=(0.7, 1.1), ragged=0.72, tones=(0.74, 1.08)):
    """Paving laid by hand wherever `inside(x, y)`, with stones missing at its edge."""
    rng = kit.rng
    y = box[1]
    while y < box[3]:
        d = rng.uniform(*deep)
        x = box[0]
        while x < box[2]:
            w = rng.uniform(*size)
            cx, cy = x + w / 2, y + d / 2
            if inside(cx, cy):
                edge = not all(inside(cx + dx, cy + dy) for dx, dy in ((-1.2, 0), (1.2, 0), (0, -1.0), (0, 1.0)))
                if not edge or rng.random() < ragged:
                    if under:
                        kit.box(under, (w, d, 0.012), Move((cx, cy, 0.006)))
                    flag(kit, paint, cx, cy, w - 0.07, d - 0.07, tones)
            x += w
        y += d


def cut_out(kit, paint, high, box, z, step=0.5):
    """All of a box, from west and south to east and north, where `high` is above 0, cut cleanly along that line."""
    x0, y0, x1, y1 = box
    wide, tall = round((x1 - x0) / step), round((y1 - y0) / step)
    at = lambda i, j: (x0 + i * step, y0 + j * step)
    level = [[high(*at(i, j)) for i in range(wide + 1)] for j in range(tall + 1)]
    for j in range(tall):
        for i in range(wide):
            corners = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            values = [level[b][a] for a, b in corners]
            if max(values) <= 0:
                continue
            verts = []
            for k in range(4):
                a, b, p, q = at(*corners[k]), at(*corners[(k + 1) % 4]), values[k], values[(k + 1) % 4]
                if p > 0:
                    verts.append((*a, z))
                if (p > 0) != (q > 0):
                    t = p / (p - q)
                    verts.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]), z))
            kit.add(paint, verts, [tuple(range(len(verts)))])


def flag(kit, paint, x, y, w, d, tones=(0.74, 1.08)):
    j = lambda: kit.rng.uniform(-0.035, 0.035)
    c = min(w, d) * 0.12
    verts = [(x - w / 2 + c + j(), y - d / 2), (x + w / 2 - c + j(), y - d / 2), (x + w / 2, y - d / 2 + c), (x + w / 2, y + d / 2 - c), (x + w / 2 - c, y + d / 2), (x - w / 2 + c + j(), y + d / 2), (x - w / 2, y + d / 2 - c), (x - w / 2, y - d / 2 + c)]
    v = kit.shade(*tones)
    if kit.rng.random() < 0.22:
        v = tuple(a * b for a, b in zip(v, (0.86, 0.92, 1.12)))
    kit.add(paint, [(a, b, 0.05) for a, b in verts] + [(a, b, 0) for a, b in verts], [tuple(range(8))] + [(k + 8, (k + 1) % 8 + 8, (k + 1) % 8, k) for k in range(8)], None, v)


def ring_of_flags(kit, x, y, rings, paints=("slab", "stone")):
    for i, (r0, r1, n) in enumerate(rings):
        for k in range(n):
            a, b = 2 * math.pi * k / n + 0.013, 2 * math.pi * (k + 1) / n - 0.013
            q0, q1 = r0 + 0.035, r1 - 0.035
            verts = [(x + r * math.cos(t), y + r * math.sin(t), 0.055) for r, t in ((q0, a), (q1, a), (q1, (a + b) / 2), (q1, b), (q0, b), (q0, (a + b) / 2))]
            kit.add(paints[i % len(paints)], verts, [(0, 1, 2, 3, 4, 5)], None, kit.shade(0.78, 1.08))


def light_up(scene, world):
    layer = bpy.context.view_layer
    for name in T.LIGHTS:
        layer.lightgroups.add(name=name)
    scene.world = bpy.data.worlds.new("world")
    scene.world.use_nodes = True
    scene.world.lightgroup = "sky"
    next(n for n in scene.world.node_tree.nodes if n.type == "BACKGROUND").inputs[0].default_value = (1, 1, 1, 1)
    for name, way in world.suns.items():
        sun = bpy.data.objects.new(name, bpy.data.lights.new(name, "SUN"))
        sun.data.energy = math.pi
        sun.data.angle = 0.02
        sun.rotation_mode = "QUATERNION"
        sun.rotation_quaternion = Vector(way).to_track_quat("Z", "Y")
        sun.lightgroup = name
        scene.collection.objects.link(sun)
    for x, y, z, watts, color, size in world.lamps:
        lamp(scene, (x, y, z), watts, color, size)


def lamp(scene, at, watts, color, size):
    data = bpy.data.lights.new("lamp", "POINT")
    data.energy, data.color, data.shadow_soft_size = watts, linear(color)[:3], size
    obj = bpy.data.objects.new("lamp", data)
    obj.location = at
    obj.lightgroup = "lamps"
    scene.collection.objects.link(obj)


def empty(world):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.preferences.addon_enable(module="cycles")
    for name, spec in {**PAINTS, **world.paints}.items():
        paint(name, *spec)


def build(world):
    empty(world)
    kit = Kit("ground", seed=world.name)
    world.ground(kit)
    kit.finish()
    for p in world.pieces:
        kit = Kit(p.name, spot(p.x, p.y, p.turn), p.kind)
        p.model(kit)
        kit.finish()
    for s in world.sprites:
        if s.of:
            continue
        for n, at in enumerate(world.stands(s)):
            x, y, scale, z = (*at, 1, 0)[:4] if len(at) == 2 else (*at, 0)[:4]
            kit = Kit(f"sprite-{s.kind}@{n}", Move((x, y, z)) @ Matrix.Scale(scale, 4), s.kind)
            s.model(kit)
            kit.finish()


def cycles(samples):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type == "OPTIX"
    scene.cycles.device = "GPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = False
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 3
    scene.render.use_persistent_data = True
    scene.view_settings.view_transform = "Standard"
    cam = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    return scene, cam


def layered(scene):
    """Pictures with the paint's colour and each light apart."""
    bpy.context.view_layer.use_pass_diffuse_color = True
    scene.render.film_transparent = True
    scene.render.image_settings.media_type = "MULTI_LAYER_IMAGE"
    scene.render.image_settings.file_format = "OPEN_EXR_MULTILAYER"
    scene.render.image_settings.color_depth = "16"
