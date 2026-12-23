"""Models everybody in You Hid It Well and photographs them, as CAST.md says.

blender -b --factory-startup --python art/cast.py                       renders everything, over what is there
blender -b --factory-startup --python art/cast.py -- wren cat:2 fire    only these, and only pose 2 of the cat
for k in 0 1 2; do blender -b --factory-startup --python art/cast.py -- shard $k 3 & done; wait

Each process takes about 2.7 GB of the graphics card. Add `cpu` to use the processor instead.

Writes out/cast/MODEL/V-PP.exr and out/cast/props/NAME-KK.exr. Things that shine (a flame, the crystal of a headlamp, the
echo) are added to all four light groups evenly, and are also alone in a fifth, `Combined_glow`.
"""
import math
import random
import sys
from dataclasses import replace
from pathlib import Path

import bpy
import OpenImageIO as oiio
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from figures import LEFT, RIGHT, Build, Kit, Move, Person, Pose, along, blend, curve, ease, flame, glow, mix, parted, size, spin, streaks, tufts

OUT = Path(__file__).resolve().parents[1] / "out" / "cast"
CELL, FOOT, SUPER, SAMPLES = 128, 116, 3, 64
FOCAL, WHOLE, EYE, BACK = 320, 466, 2.1, 3.7
VIEWS = 5
LIGHTS = ("sky", "key", "rim", "fire")
SIDES = (LEFT, RIGHT)

WHITE, INK, EYES = 0xF6F1E6, 0x2A2A44, 0x241820
MUSTARD, SKYBLUE, DEEPRED = 0xE3A216, 0x72B4E6, 0xA01C1C
BURN = 0xF0301E
FLAMES = (0xF0501A, 0xFF8A1C, 0xFFC93A, 0xFFF3B0)


# Poses

def stride(phase, long, lift):
    """Where a running foot is: on the ground going back for the first 0.4, then through the air."""
    p = phase % 1
    if p < 0.4:
        t = p / 0.4
        return 0, mix(long, -long, t), 0.025 * (1 - t) ** 3, mix(14, -32, t)
    t = (p - 0.4) / 0.6
    return 0, mix(-long, long, ease(t)) - long * 0.35 * math.sin(math.pi * min(t * 1.6, 1)), lift * math.sin(math.pi * t ** 0.75), mix(-62, 16, ease(t * 1.1))


def hero(b, long=0.21, lift=0.15, lean=13, pump=0.55, wide=0.18, roll=0, bounce=0.028, stand=Pose(), kneel=Pose()):
    """The eleven poses of somebody the player can be."""
    s = b.hip / 0.40
    out = []
    for k in range(6):
        p = k / 6
        hands, feet = [], []
        for side in SIDES:
            q = p if side == RIGHT else p + 0.5
            feet.append(stride(q, long * s, lift * s))
            swing = -math.cos(2 * math.pi * (q - 0.02))
            hands.append((wide, 0.16 + pump * swing, -0.52 + 0.34 * max(swing, 0) + 0.12 * max(-swing, 0)))
        beat = -math.cos(4 * math.pi * (p - 0.2))
        out.append(Pose(hands=tuple(hands), feet=tuple(feet), elbows=((0.7, -1, -0.5),) * 2, lean=lean, turn=9 * math.cos(2 * math.pi * p), tilt=roll * math.cos(2 * math.pi * p),
                        head=(lean * 0.55, -6 * math.cos(2 * math.pi * p), -roll * 0.5 * math.cos(2 * math.pi * p)), bob=(0.012 + bounce * beat) * s, drag=0.10 * s, flutter=2 * math.pi * p))
    out.append(stand)
    out.append(Pose(hands=((0.72, 0.1, 0.62), (0.72, 0.25, 0.5)), feet=((0.01, -0.17 * s, 0.16 * s, -50), (0, 0.17 * s, 0.17 * s, 10)), lean=10, head=(12, 0, 0), bob=0.088 * s, drag=0.07 * s, flutter=1, elbows=((0.4, -0.6, -1),) * 2))
    for n, beat in enumerate((0.40, -0.28)):
        body = Move((0, 0, 0.70)) @ spin(-66, "X") @ Move((0, 0, -0.56 * s))
        out.append(Pose(hands=((0.95, -0.1, beat), (0.95, -0.1, beat)), feet=((-0.01, -0.05 * s, -0.01, -62), (-0.01, -0.02 * s, 0.05 * s, -62)), elbows=((0, 1, -0.5),) * 2, head=(38, 0, 0), drag=0.05 * s, flutter=n * 2.6, body=body, knees=(0.1, 1, 0)))
    out.append(kneel)
    return out


def kneeling(b, **more):
    s = b.hip / 0.40
    return Pose(**{**dict(feet=((0.02, 0.10 * s, 0, 0), (0, -0.15 * s, 0.02, -78)), bob=-0.19 * s, body=Move((0, 0.048 * s, 0)), lean=36, grab=((-0.055, 0.31 * s, 0.13 * s), (0.055, 0.31 * s, 0.13 * s)), head=(-6, 0, 0), elbows=((1, -0.4, 0.2),) * 2, knees=(0.25, 1, -0.4), beat=10), **more})


def people(first, second=None, third=None):
    """Standing, the weight shifted, and talking: each is the changes from the one before."""
    a = Pose(**first)
    b = replace(a, **{**dict(shift=0.018, tilt=-2.5, bob=-0.004, head=(a.head[0], a.head[1] - 7, a.head[2] + 5), beat=1), **(second or {})})
    c = replace(a, **{**dict(beat=2), **(third or {})})
    return [a, b, c]


WALK = [Pose(feet=tuple((0, 0.13 * math.cos(q), 0.045 * max(-math.sin(q), 0), 12 * math.cos(q)) for q in (a + math.pi, a)), hands=((-0.22, 0.52 + 0.04 * math.cos(a), -0.40), (0.52, 0.66 - 0.05 * math.cos(a), -0.42 + 0.03 * math.sin(2 * a))),
             elbows=((1, -0.5, -0.6), (0.9, -0.6, -0.8)), lean=5, turn=4 * math.cos(a), tilt=2 * math.sin(a), head=(-10, 0, -2 * math.sin(a)), bob=-0.008 * abs(math.cos(a)), drag=0.03, flutter=a, beat=3 + n)
        for n, a in enumerate(2 * math.pi * k / 4 for k in range(4))]
HELD_OUT = Pose(hands=((-0.15, 0.5, -0.45), (0.86, 0.46, 0.08)), feet=((0, 0.02, 0, 0), (0.04, 0.05, 0, 0)), elbows=((1, -0.5, -0.6), (0, -0.4, -1)), lean=-4, turn=6, tilt=-4, head=(-8, -48, -6), beat=7)


# The heroes

def buttons(p, paint, r, spots, off=0.004):
    for a, z in spots:
        at = p.around(z, a, off)
        p.kit.ball(paint, r, p.torso @ Move(at), (1, 0.6, 1), sides=12)


GIRL = Build(hip=0.33, shoulder=0.595, across=0.105, stance=0.062, neck=0.64, head=0.80, skull=(0.168, 0.162, 0.170), arm=0.29, arms=(0.036, 0.031), legs=(0.046, 0.038), hand=0.043, foot=(0.047, 0.078, 0.036))


def sael(k, pose):
    p = Person(k, GIRL, pose)
    skin, blush, hair, tunic, dark = 0xA5663E, 0xC4553A, 0x23202E, 0x3A927C, 0x2A6E60
    for side in SIDES:
        p.leg(side, skin)
        p.barefoot(side, skin)
    p.skin(skin, blush, ears=0.036)
    p.face(hair, blush, brows=(9, 9), brow_high=22, mouth=(-4, 8), nose=(0.026, 0.024, 0.023), eyes=(0.020, 0.031), low=-31)
    p.trunk(tunic, [(0.03, 0.655), (0.075, 0.645), (0.118, 0.60), (0.112, 0.50), (0.120, 0.40), (0.125, 0.37)])
    p.skirt(tunic, [(0.118, 0.42), (0.135, 0.34), (0.165, 0.20)], folds=0.06, count=7)
    p.skirt(dark, [(0.158, 0.232), (0.170, 0.195)], over=0.006, folds=0.06, count=7, rows=3)
    for side in SIDES:
        p.arm(side, skin, tunic, to=0.42, fat=0.016)
    cord = [(-0.085, 0.045, 0.635), (-0.05, 0.10, 0.585), (0.0, 0.122, 0.535), (0.05, 0.10, 0.585), (0.085, 0.045, 0.635), (0.075, -0.075, 0.640), (0, -0.105, 0.625), (-0.075, -0.075, 0.640)]
    k.tube(MUSTARD, curve(cord, 5, closed=True), 0.0155, p.torso, closed=True)
    k.ball(MUSTARD, 0.030, p.torso @ Move((0, -0.118, 0.615)), (1.15, 0.8, 0.9))
    for side in SIDES:
        blown = -0.8 * pose.drag
        k.tube(MUSTARD, curve([(0, -0.12, 0.61), (side * 0.030, -0.128 + blown * 0.4, 0.55), (side * 0.036, -0.128 + blown, 0.475 - side * 0.02)], 4), 0.0135, p.torso)
        k.ball(MUSTARD, 0.023, p.torso @ Move((side * 0.036, -0.128 + blown, 0.465 - side * 0.02)), (0.9, 0.9, 1.3))
    locks = lambda a: mix(0.085 + 0.035 * abs(math.sin(math.radians(a * 4.5 + 20))), -0.150 + 0.045 * abs(math.sin(math.radians(a * 4.5))), ease((abs(a) - 44) / 14))
    blown = lambda v, t: v + Vector((0, -pose.drag * 0.5 * t * t, pose.drag * 0.25 * t * t))
    p.hair(hair, [(0.002, 0.196), (0.075, 0.186), (0.142, 0.135), (0.180, 0.05), (0.188, -0.04), (0.184, -0.12), (0.196, -0.17)], locks, back=0.010, warp=blown, wave=lambda a, t: 1 + 0.022 * t * math.sin(math.radians(a * 9)))
    tufts(k, hair, p.head @ Move((0, -0.01, 0.02)), (0.165, 0.165, 0.17), 5, 0.055, 0.020, 3, lambda v: v.z > 0.75)


SCRIBE = Build(hip=0.37, shoulder=0.73, across=0.165, stance=0.095, neck=0.80, head=0.995, skull=(0.196, 0.190, 0.205), arm=0.35, arms=(0.055, 0.044), legs=(0.062, 0.050))


def senbi(k, pose):
    p = Person(k, SCRIBE, pose)
    skin, blush, linen, fold, hair = 0xB6733F, 0xCF5F3C, 0xF1E8D4, 0xD8CBB0, 0x5C534E
    p.skin(skin, blush, ears=0.052, jaw=((0, 0.03, -0.10), (0.150, 0.135, 0.105)))
    p.face(hair, blush, brows=(4, 4), brow_high=24, brow_thick=0.0135, mouth=(5, 15), nose=(0.044, 0.040, 0.038), low=-30, bags=0x9A5C34, eyes=(0.020, 0.029))
    k.ball(INK, 1, p.on(47, -22, 0.0), (0.016, 0.008, 0.022), sides=12)
    k.ball(INK, 1, p.on(36, -30, 0.0), (0.009, 0.008, 0.010), sides=10)
    pen = [p.head @ Vector(v) for v in ((0.196, 0.150, 0.082), (0.222, 0.0, 0.074), (0.232, -0.165, 0.066))]
    k.rod(0xDDB868, pen[0], pen[2], 0.012, 0.012)
    k.limb(INK, pen[0], pen[0] + (pen[0] - pen[2]).normalized() * 0.030, 0.0135, 0.005)
    for side in SIDES:
        p.leg(side, skin)
        p.sandal(side, skin, 0xC79A55)
        p.arm(side, skin)
        k.ball(INK, p.b.hand * 0.86, p.grip(side) @ Move((0, 0, p.b.hand * 0.42)), (0.86, 0.80, 0.84))
    p.trunk(skin, [(0.05, 0.815), (0.105, 0.795), (0.168, 0.735), (0.182, 0.62), (0.205, 0.50), (0.200, 0.42)], depth=0.88)
    k.ball(skin, 1, p.torso @ Move((0, 0.055, 0.505)), (0.178, 0.170, 0.125), sides=24)
    k.ball(0x8E5529, 0.011, p.torso @ Move((0, 0.222, 0.520)), sides=8)
    p.skirt(linen, [(0.196, 0.462), (0.216, 0.40), (0.222, 0.28), (0.232, 0.17)], folds=0.035, count=14)
    p.skirt(fold, [(0.206, 0.470), (0.222, 0.445), (0.218, 0.425)], folds=0, rows=4)
    p.skirt(fold, [(0.204, 0.460), (0.224, 0.40), (0.230, 0.28), (0.242, 0.185)], over=0.012, folds=0, panel=lambda t: mix(7, 14, t), sides=8)
    into = p.torso
    p.belt(MUSTARD, 0.600, 0.088, tilt=0.155, high=-78, off=0.012, thick=0.24)
    k.ball(MUSTARD, 0.043, into @ Move(p.around(0.450, 95, 0.026)), (0.7, 1, 1))
    for n, (y, z) in enumerate(((-0.02, 0.27), (0.045, 0.30))):
        k.tube(MUSTARD, curve([p.around(0.445, 95, 0.030), (0.252, y * 0.7 - pose.drag * 0.4, 0.37), (0.262 + 0.01 * n, y - pose.drag * 1.2, z)], 4), [0.026 + 0.0022 * i for i in range(9)], into, out=lambda q: (1, 0, 0), flat=0.3)
    roll = into @ Move((0.02, -0.196, 0.60)) @ spin(-62, "Y")
    k.rod(0xEAD9A8, (0, 0, -0.145), (0, 0, 0.145), 0.036, 0.036, roll)
    k.rod(0xB98F4E, (0, 0, -0.022), (0, 0, 0.022), 0.039, 0.039, roll)
    for end in (-0.146, 0.146):
        k.ball(0xA97F44, 0.022, roll @ Move((0, 0, end)), (1, 1, 0.3), sides=12)


WOMAN = Build(hip=0.40, shoulder=0.735, across=0.135, stance=0.080, neck=0.79, head=0.985, skull=(0.182, 0.178, 0.190), arm=0.345)


def nan(k, pose):
    b = replace(WOMAN, across=0.150, foot=(0.069, 0.104, 0.054), legs=(0.064, 0.060), hand=0.058)
    p = Person(k, b, pose)
    skin, blush, hair, cloak, dress, boot = 0xE0A27C, 0xD0603F, 0x75625A, 0x7A4B2C, 0x4C5268, 0x4A3024
    p.skin(skin, blush, ears=0, jaw=((0, 0.035, -0.095), (0.128, 0.128, 0.098)))
    p.face(hair, blush, brows=(-3, -2), brow_high=20, brow_thick=0.0115, mouth=(2, 12), nose=(0.034, 0.036, 0.036), bags=0xC07F60, low=-31)
    for side in SIDES:
        p.leg(side, 0x8A6A4A)
        p.shoe(side, boot, 0x2A1C18, shaft=0.62, top=0xB9A98C)
        p.arm(side, skin, dress, to=0.90, fat=0.016, cuff=WHITE)
    p.trunk(dress, [(0.05, 0.80), (0.10, 0.785), (0.155, 0.73), (0.150, 0.60), (0.150, 0.48), (0.165, 0.42)])
    p.skirt(dress, [(0.155, 0.47), (0.205, 0.36), (0.232, 0.17)], folds=0.05, count=11)
    p.skirt(WHITE, [(0.166, 0.475), (0.218, 0.36), (0.245, 0.205)], over=0.014, folds=0.05, count=11, panel=lambda t: mix(30, 42, t), sides=16, thick=0.008)
    p.skirt(cloak, [(0.168, 0.70), (0.205, 0.60), (0.236, 0.44), (0.262, 0.30), (0.282, 0.150)], over=0.024, folds=0.07, count=8, gap=lambda t: mix(48, 62, t), depth=0.92, drag=1.4)
    # The shawl: a triangle whose point hangs down the back, tied in front.
    point = lambda a: mix(0.615, 0.405, ease((abs(a) - 95) / 85)) if abs(a) > 95 else mix(0.555, 0.615, ease(abs(a) / 95))
    sweep = lambda v, t: v + Vector((0, -pose.drag * 0.7 * t * t * (v.y < 0), 0))
    shawl = [(0.060, 0.822), (0.110, 0.806), (0.186, 0.745), (0.226, 0.655), (0.250, 0.55), (0.272, 0.40)]
    k.drape(MUSTARD, shawl, p.torso, hem=point, sides=72, depth=0.92, warp=sweep, wave=lambda a, t: 1 + 0.025 * t * math.sin(math.radians(a * 8)))
    k.drape(0xB87A10, [(r + 0.006, z) for r, z in shawl], p.torso, hem=lambda a: point(a) - 0.022, depth=0.92, warp=sweep, wave=lambda a, t: (1 + 0.025 * t * math.sin(math.radians(a * 8))) if t > 0.87 else 0.93, rows=24, sides=72)
    k.ball(MUSTARD, 0.040, p.torso @ Move((0, 0.212, 0.625)), (1.2, 0.8, 0.9))
    for side in SIDES:
        k.tube(MUSTARD, curve([(0, 0.215, 0.62), (side * 0.035, 0.236, 0.56), (side * 0.045, 0.240, 0.49)], 4), [0.020 + 0.0016 * i for i in range(9)], p.torso, out=lambda q: (0, 1, 0), flat=0.35)
    p.hair(hair, [(0.002, 0.205), (0.09, 0.195), (0.165, 0.125), (0.195, 0.03), (0.196, -0.06), (0.18, -0.12)], parted(0.105, -0.10, 60, 18), wave=lambda a, t: 1 + 0.02 * math.sin(math.radians(a * 10)))
    # The coif: a cap that covers her ears, a frill round her face, and a big soft bag behind.
    edge = lambda a: mix(0.120, -0.075, ease((abs(a) - 48) / 34))
    p.hair(WHITE, [(0.002, 0.225), (0.10, 0.214), (0.180, 0.150), (0.216, 0.05), (0.218, -0.03), (0.205, -0.085)], edge, back=0.012, thick=0.02)
    k.ball(WHITE, 1, p.head @ Move((0, -0.115 - pose.drag * 0.3, 0.055)), (0.205, 0.170, 0.195), sides=28)
    k.ball(WHITE, 1, p.head @ Move((0, -0.165 - pose.drag * 0.3, -0.105)), (0.090, 0.070, 0.055), sides=20)
    k.ball(0xD9D0C6, 1, p.head @ Move((0, -0.150 - pose.drag * 0.3, -0.072)), (0.112, 0.088, 0.016), sides=20)
    frill = []
    for a in range(-88, 89, 4):
        z = edge(a)
        r = along([(0.216, 0.05), (0.218, -0.03), (0.200, -0.085), (0.196, 0.120)], z) + 0.010 + 0.007 * math.sin(math.radians(a * 22))
        frill.append(p.head @ Vector((r * math.sin(math.radians(a)), r * math.cos(math.radians(a)) - 0.012, z)))
    k.tube(WHITE, frill, 0.0165, sides=8)


def wren(k, pose):
    p = Person(k, WOMAN, pose)
    skin, blush, hair, light, coat, shade, jumper, jeans, boot = 0xF2BC92, 0xE8785A, 0x4F2D1E, 0x74452A, 0xEBA81C, 0xBC7E12, 0x46547E, 0x3C4A74, 0xE9A41C
    p.skin(skin, blush, ears=0)
    p.face(hair, blush, brows=(2, 6), brow_high=20, mouth=(5, 13), nose=(0.031, 0.030, 0.028), lids=0xDB9E7C, bags=0xD9A088, eyes=(0.021, 0.030))
    for side in SIDES:
        p.leg(side, jeans)
        p.shoe(side, boot, 0x6E4A1C, shaft=0.42, top=shade)
        p.arm(side, skin, coat, to=0.92, fat=0.021, flare=1.12, cuff=shade)
    k.rod(jumper, (0, 0, 0.745), (0, 0.012, 0.83), 0.088, 0.080, p.torso)
    p.trunk(coat, [(0.060, 0.800), (0.115, 0.785), (0.160, 0.73), (0.165, 0.61), (0.175, 0.50), (0.182, 0.44)])
    p.skirt(coat, [(0.172, 0.50), (0.198, 0.41), (0.230, 0.285)], folds=0.03, count=6)
    p.skirt(shade, [(0.225, 0.312), (0.236, 0.275)], over=0.007, folds=0.03, count=6, rows=3)
    k.tube(shade, [p.around(z, 3, 0.005) for z in (0.75, 0.68, 0.60, 0.52, 0.46)], 0.019, p.torso, out=lambda q: (0, 1, 0), flat=0.25)
    buttons(p, 0x7C3E22, 0.017, [(3, 0.70), (3, 0.60), (3, 0.50)], 0.010)
    for side in SIDES:
        k.box(shade, 0.080, 0.022, 0.030, p.torso @ spin(-side * 42) @ Move((0, 0.170, 0.455)) @ spin(-6, "X"))
    # The hood is down: a fat roll round the neck that hangs in a bag behind.
    loop = [(0.052, 0.098, 0.745), (0.128, 0.050, 0.785), (0.142, -0.050, 0.795), (0.085, -0.135, 0.785), (0, -0.160, 0.775), (-0.085, -0.135, 0.785), (-0.142, -0.050, 0.795), (-0.128, 0.050, 0.785), (-0.052, 0.098, 0.745)]
    path = curve(loop, 4)
    k.tube(coat, path, [mix(0.030, 0.062, ease((0.10 - q.y) / 0.24)) for q in path], p.torso)
    sag = curve([(0, -0.120, 0.800), (0, -0.172 - pose.drag * 0.2, 0.745), (0, -0.186 - pose.drag * 0.4, 0.665), (0, -0.176 - pose.drag * 0.5, 0.575)], 5)
    k.tube(coat, sag, [mix(0.150, 0.018, (i / 15) ** 1.35) for i in range(16)], p.torso, out=lambda q: (0, -1, 0), flat=0.40, sides=20)
    k.ball(shade, 1, p.torso @ Move((0, -0.135, 0.815)) @ spin(14, "X"), (0.100, 0.062, 0.020), sides=20)
    k.tube(shade, [p.around(0.515, a, 0.008) for a in range(140, 221, 8)], 0.018, p.torso, out=lambda q: (q.x, q.y, 0), flat=0.4)
    buttons(p, 0x7C3E22, 0.015, [(148, 0.515), (212, 0.515)], 0.014)
    swept = lambda a: mix(0.075 + 0.055 * math.sin(math.radians(min(max(a + 12, -50), 50) * 1.8)), -0.170, ease((abs(a) - 50) / 14))
    swing = lambda v, t: v + Vector((0, -pose.drag * 0.75 * t ** 3, pose.drag * 0.45 * t ** 3))
    bob = [(0.002, 0.228), (0.095, 0.217), (0.172, 0.158), (0.212, 0.060), (0.228, -0.050), (0.238, -0.130), (0.218, -0.178)]
    p.hair(hair, bob, swept, back=0.012, warp=swing, thick=0.022)
    streaks(p, light, bob, (-150, -108, 100, 142, 176), swept, 0.195, 0.024, back=0.012, warp=swing, flat=0.28)


# Everybody else


# Everybody else

def oan(k, pose):
    b = Build(hip=0.35, shoulder=0.655, across=0.125, stance=0.07, neck=0.70, head=0.875, skull=(0.168, 0.164, 0.170), arm=0.31, arms=(0.042, 0.034), legs=(0.05, 0.045), hand=0.047, foot=(0.052, 0.08, 0.04))
    p = Person(k, b, pose)
    skin, blush, crease, dress, coral = 0x9A5E3A, 0xBC5A3A, 0x6E3E26, 0x2C7C80, 0xF0583C
    p.skin(skin, blush, ears=0)
    p.face(0xE6E0D8, blush, eye=0xD3DEE2, eyes=(0.023, 0.0175), brows=(9, 9), brow_high=21, brow_thick=0.010, mouth=(8, 16), nose=(0.031, 0.031, 0.026), glint=False, low=-34, cheeks=0.040)
    for side in SIDES:
        p.line(crease, [(side * 12, -12), (side * 21, -20), (side * 23, -30)], 0.005, 0.0)
        p.line(crease, [(side * 17, 11), (side * 26, 14), (side * 37, 8)], 0.007, 0.003)
        p.shoe(side, 0x7A5634)
        p.arm(side, skin, dress, to=0.78, fat=0.014, flare=1.35)
    p.line(crease, [(-14, 34), (0, 36), (14, 34)], 0.004, 0.0)
    p.trunk(dress, [(0.05, 0.71), (0.09, 0.70), (0.138, 0.645), (0.148, 0.52), (0.155, 0.38)])
    p.skirt(dress, [(0.150, 0.42), (0.185, 0.30), (0.222, 0.045)], folds=0.05, count=9)
    for n in range(13):
        a = mix(-118, 118, n / 12)
        k.ball(coral, 0.0235, p.torso @ Move((0.108 * math.sin(math.radians(a)), 0.045 + 0.105 * math.cos(math.radians(a)), 0.69 - 0.075 * max(math.cos(math.radians(a)), -0.2) ** 1 if math.cos(math.radians(a)) > 0 else 0.69)), sides=12)
    # The shawl goes over her head and hangs to the elbows.
    edge = lambda a: mix(0.110, -0.235, ease((abs(a) - 44) / 30))
    hood = [(0.002, 0.212), (0.080, 0.202), (0.160, 0.140), (0.198, 0.045), (0.200, -0.060), (0.206, -0.150), (0.232, -0.240)]
    p.hair(0xEDE8E2, [(0.002, 0.180), (0.08, 0.172), (0.150, 0.110), (0.176, 0.03), (0.174, -0.08)], parted(0.085, -0.06, 58, 20))
    p.hair(WHITE, hood, edge, back=0.012, thick=0.018)
    trim = []
    for a in range(-74, 75, 4):
        trim.append(p.head @ Vector((along(hood, edge(a)) * 1.02 * math.sin(math.radians(a)), along(hood, edge(a)) * 1.02 * math.cos(math.radians(a)) - 0.012, edge(a))))
    k.tube(coral, trim, 0.011, sides=8)
    over = [(0.095, 0.790), (0.165, 0.740), (0.200, 0.655), (0.220, 0.55), (0.238, 0.40)]
    tail = lambda a: mix(0.53, 0.375, ease((abs(a) - 70) / 110))
    k.drape(WHITE, over, p.torso, hem=tail, gap=lambda t: mix(34, 52, t), depth=0.96, wave=lambda a, t: 1 + 0.04 * t * math.sin(math.radians(a * 9)))
    k.drape(coral, [(r + 0.005, z) for r, z in over], p.torso, hem=lambda a: tail(a) + 0.020, gap=lambda t: mix(34, 52, t), depth=0.96, wave=lambda a, t: (1 + 0.04 * t * math.sin(math.radians(a * 9))) if t > 0.90 else 0.92, rows=26)


def dovic(k, pose):
    b = Build(hip=0.38, shoulder=0.735, across=0.205, stance=0.105, neck=0.80, head=0.975, skull=(0.198, 0.188, 0.192), arm=0.37, arms=(0.072, 0.058), legs=(0.078, 0.070), hand=0.068, foot=(0.075, 0.115, 0.058))
    p = Person(k, b, pose)
    skin, blush, beard, shirt, apron, dust = 0xC98A60, 0xD2603E, 0x5E3A26, 0xD9C8A6, 0x3E66AE, 0xEDE6DA
    p.skin(skin, blush, ears=0.046)
    p.face(beard, blush, brows=(3, 3), brow_high=20, brow_thick=0.015, mouth=None, nose=(0.046, 0.044, 0.042), eyes=(0.020, 0.028), cheeks=0.036)
    for side in SIDES:
        p.leg(side, 0x6A5440)
        p.shoe(side, 0x4A3226, 0x2A1C18, shaft=0.45, top=0x7A5638)
        p.arm(side, skin, shirt, to=0.55, fat=0.018, cuff=dust, point=side == RIGHT)
    p.trunk(shirt, [(0.06, 0.82), (0.12, 0.80), (0.215, 0.735), (0.240, 0.61), (0.238, 0.48), (0.222, 0.36)], depth=0.82)
    p.skirt(0x6A5440, [(0.215, 0.42), (0.205, 0.34), (0.185, 0.27)], folds=0)
    # The apron: a bib, a skirt that nearly meets behind, and crossed straps.
    k.drape(apron, [(0.226, 0.690), (0.250, 0.61), (0.250, 0.48), (0.240, 0.42)], p.torso, panel=lambda t: mix(36, 62, t), sides=20, depth=0.86, thick=0.012)
    p.skirt(apron, [(0.246, 0.455), (0.262, 0.34), (0.272, 0.185)], over=0.01, folds=0.03, count=7, depth=0.86)
    p.belt(0x24458A, 0.450, 0.050, off=0.016)
    for side in SIDES:
        up = [p.around(0.68, side * 28, 0.016), p.around(0.745, side * 42, 0.012), (side * 0.115, 0, 0.812), p.around(0.72, side * 142, 0.014), p.around(0.60, 180, 0.016), p.around(0.46, side * -150, 0.016)]
        k.tube(apron, curve(up, 5), 0.022, p.torso, out=lambda q: (q.x, q.y, max(q.z - 0.70, 0) * 3), flat=0.35)
    k.ball(0x24458A, 1, p.torso @ Move(p.around(0.54, 18, 0.012)), (0.05, 0.012, 0.035), sides=14)
    # The beard, with half the Vault in it.
    for a, l, q in ((-62, -12, 0.058), (62, -12, 0.058), (-48, -32, 0.076), (48, -32, 0.076), (-24, -46, 0.084), (24, -46, 0.084), (0, -52, 0.092)):
        k.ball(beard, q, p.on(a, l, 0.010), (1, 0.85, 1.1))
    k.ball(beard, 1, p.head @ Move((0, 0.150, -0.215)), (0.110, 0.066, 0.110))
    for side in SIDES:
        k.limb(beard, p.on(side * 5, -20, 0.022).translation, p.on(side * 32, -27, 0.026).translation, 0.026, 0.015)
    for a, l, q in ((-40, -36, 0.028), (30, -44, 0.034), (52, -24, 0.022), (-14, -60, 0.026), (8, -40, 0.018)):
        k.ball(dust, q, p.on(a, l, 0.082 if abs(a) < 45 else 0.066), (1, 0.7, 0.8), sides=12)
    p.hair(beard, [(0.002, 0.195), (0.10, 0.18), (0.18, 0.11), (0.206, 0.02), (0.204, -0.08), (0.19, -0.13)], parted(0.10, -0.12, 78, 14))
    p.hair(0x8A5A34, [(0.002, 0.212), (0.095, 0.203), (0.175, 0.145), (0.214, 0.065)], lambda a: 0.065, thick=0.02)
    k.ring(0x5A3820, 0.212, 0.021, p.head @ Move((0, 0, 0.070)) @ size(1.0, 0.96, 1))
    lamp = p.head @ Move((0, 0.190, 0.125)) @ spin(-10, "X")
    k.lathe(0x5A3820, [(0.050, -0.020), (0.058, 0.0), (0.050, 0.022)], lamp, 14)
    for x, long, lean, thick in ((0, 0.170, 0, 0.044), (-0.036, 0.105, -24, 0.029), (0.038, 0.115, 26, 0.030)):
        k.lathe(glow(0x8FF6E4 if x else 0xC8FFF2), [(thick * 0.75, 0), (thick, long * 0.55), (0.002, long)], lamp @ Move((x, 0, 0.012)) @ spin(lean, "Y"), 6)
    # The pick stands on the ground under his left hand.
    h = p.root.inverted() @ p.hands[LEFT]
    foot = Vector((h.x - 0.035, h.y - 0.05, 0.0))
    top = h + (h - foot).normalized() * 0.10
    k.rod(0xB07A46, foot, top, 0.019, 0.022, p.root)
    head = curve([(-0.17, 0, -0.050), (-0.09, 0, 0.004), (0, 0, 0.020), (0.09, 0, 0.004), (0.17, 0, -0.050)], 4)
    k.tube(0x707A88, head, [mix(0.032, 0.009, abs(i / 8 - 1) ** 1.4) for i in range(17)], p.root @ Move(top) @ spin(35))


CHILD = Build(hip=0.25, shoulder=0.475, across=0.088, stance=0.055, neck=0.52, head=0.67, skull=(0.160, 0.154, 0.158), arm=0.235, arms=(0.034, 0.029), legs=(0.042, 0.035), hand=0.039, foot=(0.043, 0.068, 0.033))


def pim(k, pose):
    p = Person(k, CHILD, pose)
    skin, blush, hair, light, smock = 0xB26F45, 0xD05A3C, 0xE2B25E, 0xF6D88E, SKYBLUE
    p.skin(skin, blush, ears=0.034)
    p.face(0x9A6A34, blush, brows=(4, 4), brow_high=25, mouth=None, nose=(0.024, 0.023, 0.021), eyes=(0.021, 0.032), high=6, cheeks=0.036)
    p.line(0x6E2222, [(-21, -21), (-11, -30), (0, -33), (11, -30), (21, -21)], 0.0165, -0.002)
    for a in (-6.5, 6.5):
        k.box(0xFFFDF4, 0.017, 0.012, 0.019, p.on(a, -28.5, 0.013))
    for side in SIDES:
        p.leg(side, skin)
        p.barefoot(side, skin)
        p.arm(side, skin, smock, to=0.52, fat=0.020, flare=1.2)
    p.trunk(smock, [(0.04, 0.525), (0.075, 0.515), (0.100, 0.475), (0.110, 0.38), (0.125, 0.30)], depth=0.92)
    p.skirt(smock, [(0.110, 0.36), (0.150, 0.25), (0.178, 0.135)], folds=0.07, count=8)
    k.drape(0xB6DDF6, [(0.045, 0.536), (0.080, 0.524), (0.114, 0.478)], p.torso, gap=lambda t: mix(4, 16, t), depth=0.95, thick=0.01, rows=5)
    face = lambda a: mix(0.085, -0.115, ease((abs(a) - 48) / 18))
    p.hair(hair, [(0.002, 0.205), (0.09, 0.195), (0.170, 0.135), (0.208, 0.04), (0.210, -0.06), (0.180, -0.13)], face, back=0.02, thick=0.03, wave=lambda a, t: 1 + 0.07 * t * math.sin(math.radians(a * 7)) + 0.04 * math.sin(math.radians(a * 5 + 200 * t)))
    outside = lambda v: v.y < 0.12
    top = p.head @ Move((0, -0.02, 0.012))
    for paint, many, seed in ((hair, 34, 11), (light, 18, 7)):
        tufts(k, paint, top, (0.186, 0.186, 0.184), many, 0.105, 0.030 if paint == hair else 0.022, seed, lambda v: outside(v) and v.z > -0.5, curl=1.5, fall=0.75)


LONG = Build(hip=0.415, shoulder=0.755, across=0.135, stance=0.082, neck=0.80, head=0.985, skull=(0.158, 0.165, 0.205), arm=0.37, arms=(0.048, 0.040), hand=0.055, foot=(0.060, 0.104, 0.048))


def tired(p, skin, crease, brow):
    """The face that comes back in every life."""
    blush = 0xD4583E
    p.skin(skin, blush, ears=0.054, jaw=((0, 0.022, -0.105), (0.122, 0.128, 0.128)))
    p.face(brow, blush, brows=(10, 10), brow_high=21, brow_thick=0.0125, wide=25, eyes=(0.021, 0.029), lids=blend(skin, crease, 0.35), bags=crease, mouth=(-3, 13), nose=(0.036, 0.040, 0.050), cheeks=0.036, low=-35)
    for side in SIDES:
        p.line(crease, [(side * 17, -17), (side * 24, -28), (side * 23, -40)], 0.0055, 0.0)


def torch(p, pose):
    """In the right hand, upright whatever the arm does."""
    k = p.kit
    at = Move(p.hands[RIGHT]) @ spin(12 if pose.beat < 7 else 16, "Y") @ spin(-26 if pose.beat < 7 else -10, "X")
    k.rod(0x7A4E2C, (0, 0, -0.17), (0, 0, 0.17), 0.019, 0.025, at)
    k.lathe(0x3A2620, [(0.030, 0.135), (0.048, 0.165), (0.050, 0.225), (0.036, 0.245)], at, 12)
    turned = at @ Move((0, 0, 0.20))
    sway = 0.03 * math.sin(2 * math.pi * (pose.beat % 4) / 4)
    tongue = lambda wide, tall: ([(sway * (i / 9) ** 1.5, 0, tall * i / 9) for i in range(10)], [wide / 2 * max(math.sin(math.pi * min(i / 9 * 0.84 + 0.16, 1) ** 0.8), 0.03) for i in range(10)])
    k.tube(glow(FLAMES[0]), *tongue(0.150, 0.270), turned, sides=14)
    # The hotter colours are petals round the outside, so that they show from every side.
    for paint, wide, tall, off in ((FLAMES[1], 0.090, 0.200, 0.036), (FLAMES[2], 0.064, 0.130, 0.056)):
        for a in range(0, 360, 60):
            k.tube(glow(paint), *tongue(wide, tall), turned @ spin(a) @ Move((0, off, -0.004)) @ spin(-4, "X"), sides=8)


def athren(k, pose):
    p = Person(k, LONG, pose)
    skin, crease, grey, tunic, belt = 0xE4AC86, 0xB97A5C, 0xA9A3A6, 0xDCCDB0, 0x6A4630
    tired(p, skin, crease, 0x8C868C)
    p.hair(grey, [(0.002, 0.219), (0.075, 0.210), (0.138, 0.158), (0.170, 0.075), (0.174, 0.0), (0.160, -0.09)], lambda a: mix(0.125 - 0.02 * math.sin(math.radians(a * 5)), -0.085, ease((abs(a) - 52) / 40)) if abs(a) < 80 or abs(a) > 106 else 0.0, wave=lambda a, t: 1 + 0.012 * math.sin(math.radians(a * 15)))
    for side in SIDES:
        p.leg(side, 0x8A6A4A)
        p.shoe(side, 0x5E3E28, 0x33221A)
        p.arm(side, skin, tunic, to=0.60, fat=0.014, flare=1.2)
    p.wristband(LEFT, BURN)
    p.trunk(tunic, [(0.05, 0.81), (0.095, 0.795), (0.145, 0.745), (0.142, 0.62), (0.142, 0.50), (0.150, 0.42)])
    p.skirt(tunic, [(0.146, 0.47), (0.172, 0.36), (0.190, 0.16)], folds=0.04, count=9)
    p.belt(belt, 0.478, 0.036, off=0.008)
    cloak = [(0.110, 0.850), (0.182, 0.815), (0.222, 0.745), (0.230, 0.60), (0.236, 0.40), (0.268, 0.085)]
    p.skirt(DEEPRED, cloak, over=0.024, folds=0.09, count=7, gap=lambda t: mix(20, 66, ease(t * 2.6)), depth=0.96, drag=1.5, rows=20)
    hood = curve([(0.050, 0.115, 0.790), (0.115, 0.070, 0.815), (0.138, -0.030, 0.822), (0.085, -0.125, 0.815), (0, -0.150, 0.805), (-0.085, -0.125, 0.815), (-0.138, -0.030, 0.822), (-0.115, 0.070, 0.815), (-0.050, 0.115, 0.790)], 4)
    k.tube(DEEPRED, hood, [mix(0.026, 0.056, ease((0.10 - q.y) / 0.22)) for q in hood], p.torso)
    k.ball(0x86161A, 1, p.torso @ Move((0, -0.185, 0.725)) @ spin(-12, "X"), (0.115, 0.050, 0.110), sides=24)
    k.ball(0xE0A040, 0.026, p.torso @ Move((0, 0.150, 0.780)), (1, 0.6, 1), sides=14)
    if pose.beat >= 3:
        torch(p, pose)


def setna(k, pose):
    p = Person(k, LONG, pose)
    skin, crease, linen = 0xCF9266, 0xA0643F, 0xF3EAD6
    tired(p, skin, crease, 0x6E5A50)
    for side in SIDES:
        p.leg(side, skin)
        p.sandal(side, skin, 0xB98A4A)
        p.arm(side, skin, linen, to=0.40, fat=0.020, flare=1.3)
    p.wristband(LEFT, BURN)
    p.wristband(RIGHT, 0xE0A93A, t=0.72, wide=0.045)
    p.trunk(linen, [(0.05, 0.808), (0.095, 0.795), (0.146, 0.745), (0.144, 0.62), (0.144, 0.50), (0.152, 0.42)])
    p.skirt(linen, [(0.148, 0.47), (0.180, 0.36), (0.196, 0.20), (0.212, 0.075)], folds=0.035, count=16)
    k.drape(0xE0A93A, [(0.062, 0.826), (0.110, 0.808), (0.140, 0.782)], p.torso, depth=0.92, rows=4)
    # The sash of office: broad, over the left shoulder, round the waist, with one end down behind and one in front.
    p.belt(DEEPRED, 0.640, 0.115, tilt=0.135, high=-82, off=0.012, thick=0.2)
    p.belt(DEEPRED, 0.470, 0.085, off=0.014, thick=0.28)
    end = [(0.166, 0.470), (0.192, 0.36), (0.206, 0.22)]
    k.tube(DEEPRED, curve([(-0.095, -0.055, 0.795), (-0.100, -0.140, 0.735), (-0.090, -0.160, 0.60), (-0.075, -0.158, 0.44)], 5), [mix(0.050, 0.058, i / 15) for i in range(16)], p.torso, out=lambda q: (0, -1, 0.3), flat=0.2)
    for facing, wide, long in ((-20, 13, 0.0), (-152, 18, -0.02)):
        p.skirt(DEEPRED, [(r, z + long * (z < 0.3)) for r, z in end], over=0.012, folds=0, panel=lambda t: wide, facing=facing, sides=8)
        for n in range(-1, 2):
            p.skirt(0xE0A93A, [(0.207, 0.225 + long), (0.210, 0.185 + long)], over=0.012, folds=0, panel=lambda t: 2.5, facing=facing + n * wide * 0.62, sides=2, rows=2)
    if pose.beat >= 3:
        torch(p, pose)


def crale(k, pose):
    p = Person(k, replace(LONG, head=0.955, neck=0.785, shoulder=0.735, hip=0.405), pose)
    skin, crease, grey, black, breeches = 0xE4AE8A, 0xB87C60, 0x9C969A, 0x25222C, 0x3A3440
    tired(p, skin, crease, 0x8C868C)
    p.hair(grey, [(0.002, 0.215), (0.080, 0.206), (0.140, 0.155), (0.172, 0.070), (0.178, -0.02), (0.172, -0.115)], parted(0.12, -0.115, 98, 16))
    for side in SIDES:
        p.leg(side, breeches)
        p.shoe(side, black, 0x15131A, shaft=0.80, top=0x4A4048)
        p.arm(side, skin, DEEPRED, to=0.68, fat=0.020, flare=1.25, cuff=0x7A1418)
    p.wristband(LEFT, BURN, t=0.84, wide=0.034)
    p.trunk(DEEPRED, [(0.05, 0.80), (0.105, 0.785), (0.152, 0.73), (0.150, 0.60), (0.148, 0.50), (0.156, 0.44)])
    p.skirt(DEEPRED, [(0.152, 0.49), (0.190, 0.39), (0.240, 0.22)], folds=0.05, count=7, gap=lambda t: mix(1, 12, t))
    p.belt(black, 0.500, 0.042, off=0.007)
    k.box(0xC9C2B4, 0.050, 0.02, 0.046, p.torso @ Move(p.around(0.500, 0, 0.014)))
    buttons(p, 0xC9C2B4, 0.0125, [(0, 0.70), (0, 0.64), (0, 0.58)])
    k.drape(WHITE, [(0.070, 0.812), (0.115, 0.796), (0.172, 0.738), (0.180, 0.715)], p.torso, gap=lambda t: mix(3, 14, t), depth=0.90, rows=6)
    hat = p.head @ Move((0, -0.016, 0.124)) @ spin(7, "X")
    k.lathe(black, [(0.150, -0.02), (0.262, -0.010), (0.268, 0.003), (0.258, 0.012), (0.165, 0.016), (0.158, 0.03), (0.140, 0.12), (0.127, 0.184), (0.113, 0.196), (0.002, 0.198)], hat @ size(1, 0.97, 1), 36)
    k.lathe(0x6E1A1C, [(0.166, 0.018), (0.165, 0.058), (0.155, 0.058)], hat @ size(1, 0.97, 1), 36)
    k.box(0xD8D0BE, 0.052, 0.018, 0.046, hat @ Move((0, 0.160, 0.040)))
    if pose.beat >= 3:
        torch(p, pose)


def iput(k, pose):
    p = Person(k, WOMAN, pose)
    skin, blush, wig, silver, linen, blue, deep, gold = 0xC0834F, 0xCC5E40, 0x201C24, 0xA8A2A8, 0xF6F0E2, 0x1F86C8, 0x145A94, 0xE2A93A
    p.skin(skin, blush, ears=0)
    p.face(wig, blush, brows=(-3, 5), brow_high=21, brow_thick=0.0125, mouth=(1.5, 10), nose=(0.030, 0.032, 0.030), bags=0xA0663E, lids=0xA0663E, high=1, low=-30)
    # One eyebrow up, and the paint that runs out from the corner of each eye.
    p.line(wig, [(14, 27), (25, 33), (37, 27)], 0.0125, 0.004)
    for side in SIDES:
        p.line(EYES, [(side * 30, 2), (side * 42, 3)], 0.0065)
        p.leg(side, skin)
        p.sandal(side, skin, gold)
        p.arm(side, skin, linen, to=0.36, fat=0.016, flare=1.25)
        p.wristband(side, blue, t=0.78, wide=0.04)
    p.trunk(linen, [(0.05, 0.80), (0.090, 0.785), (0.140, 0.735), (0.140, 0.63), (0.124, 0.53), (0.146, 0.43)])
    p.skirt(linen, [(0.136, 0.48), (0.160, 0.38), (0.165, 0.22), (0.186, 0.055)], folds=0.035, count=18)
    p.belt(blue, 0.525, 0.040, off=0.006)
    p.skirt(blue, [(0.146, 0.520), (0.156, 0.46), (0.172, 0.38), (0.176, 0.26)], over=0.010, folds=0, panel=lambda t: mix(8, 10, t), facing=-10, sides=6)
    collar = [(0.075, 0.822), (0.128, 0.796), (0.178, 0.735), (0.192, 0.695)]
    for paint, a, b in ((gold, 0.0, 0.18), (blue, 0.16, 0.50), (gold, 0.48, 0.58), (deep, 0.56, 0.88), (gold, 0.86, 1.0)):
        line = curve([(r, z, 0) for r, z in collar], 8)
        at = lambda t: line[min(int(t * (len(line) - 1)), len(line) - 1)]
        k.drape(paint, [at(mix(a, b, i / 4))[:2] for i in range(5)], p.torso, depth=0.93, rows=5, thick=0.02)
    hem = lambda a: mix(0.062, -0.205, ease((abs(a) - 47) / 7))
    shape = [(0.002, 0.232), (0.105, 0.226), (0.185, 0.170), (0.212, 0.070), (0.232, -0.040), (0.258, -0.160), (0.266, -0.215)]
    ribbed = lambda a, t: 1 + 0.010 * math.sin(math.radians(a * 24))
    p.hair(wig, shape, hem, back=0.012, thick=0.030, wave=ribbed)
    for a0 in (-162, -124, -76, -26, 26, 76, 124, 162, 180):
        rows = [(r + 0.0015, z) for r, z in shape]
        spots = [q for q in curve([(r, z, 0) for r, z in rows], 5) if hem(a0) + 0.004 < q[1] < 0.205]
        k.tube(silver, [p.head @ Vector((q[0] * math.sin(math.radians(a0)), q[0] * math.cos(math.radians(a0)) - 0.012, q[1])) for q in spots], 0.0105, out=lambda v, c=p.head.translation: v - c, flat=0.5, sides=8)
    k.ring(gold, 0.199, 0.0125, p.head @ Move((0, -0.012, 0.128)))
    for side in SIDES:
        k.ball(gold, 0.024, p.head @ Move((side * 0.172, 0.105, -0.105)), sides=12)
    # A roll of the catalogue, held as if somebody might borrow it.
    at = p.grip(LEFT) @ spin(90, "X")
    k.rod(0xEAD9A8, (0, 0, -0.12), (0, 0, 0.15), 0.034, 0.034, at)
    k.rod(DEEPRED, (0, 0, 0.055), (0, 0, 0.085), 0.0375, 0.0375, at)


def hori(k, pose):
    b = Build(hip=0.42, shoulder=0.755, across=0.142, stance=0.088, neck=0.805, head=0.985, skull=(0.176, 0.172, 0.188), arm=0.36, arms=(0.050, 0.042))
    p = Person(k, b, pose)
    skin, blush, hair, linen, green = 0xA9683B, 0xC8553A, 0x2A2022, 0xEFE6D2, 0x27A05A
    dabs = (0xE8503A, 0x2F86D0, 0x33B06A, 0xF4EFE4)
    p.skin(skin, blush, ears=0.044)
    p.face(hair, blush, brows=(-2, 7), brow_high=22, brow_thick=0.0125, mouth=None, nose=(0.031, 0.034, 0.032))
    p.line(0x6E2620, [(-13, -29), (-3, -33), (9, -30), (19, -20)], 0.0085, 0.001)
    k.ball(dabs[1], 1, p.on(-44, -8), (0.020, 0.009, 0.014), sides=10)
    for side in SIDES:
        p.leg(side, skin)
        p.sandal(side, skin, 0x8A5E34)
        p.arm(side, skin)
    k.ball(dabs[0], 0.022, Move(p.elbows[RIGHT].lerp(p.hands[RIGHT], 0.55)) @ Move((0.026, 0, 0.012)), sides=10)
    p.trunk(skin, [(0.05, 0.815), (0.10, 0.80), (0.152, 0.745), (0.148, 0.64), (0.130, 0.53), (0.138, 0.45)])
    p.skirt(linen, [(0.140, 0.500), (0.165, 0.42), (0.192, 0.235)], folds=0.05, count=9)
    p.belt(0x8A5E34, 0.492, 0.036, off=0.010)
    r = random.Random(12)
    for n in range(16):
        a, z = r.uniform(-180, 180), r.uniform(0.27, 0.45)
        rad = mix(0.192, 0.150, (z - 0.235) / 0.26) + 0.013
        ang = math.radians(a)
        k.ball(dabs[n % 3], r.uniform(0.013, 0.022), p.torso @ Move((rad * math.sin(ang), rad * math.cos(ang) * 0.87, z)) @ spin(-a), (1, 0.45, 1), sides=8)
    # The neckerchief: knotted in front, with its corner down the back.
    corner = lambda a: mix(0.735, 0.600, ease((abs(a) - 90) / 90)) if abs(a) > 90 else mix(0.700, 0.735, abs(a) / 90)
    k.drape(green, [(0.080, 0.842), (0.110, 0.822), (0.160, 0.765), (0.176, 0.70), (0.182, 0.59)], p.torso, hem=corner, depth=0.88, rows=8)
    k.ball(green, 0.034, p.torso @ Move((0, 0.150, 0.725)), (1.1, 0.8, 0.9))
    for side in SIDES:
        k.tube(green, curve([(0, 0.155, 0.72), (side * 0.035, 0.165, 0.685), (side * 0.055, 0.160, 0.635)], 4), [0.016 + 0.0016 * i for i in range(9)], p.torso, out=lambda q: (0, 1, 0), flat=0.4)
    p.hair(hair, [(0.002, 0.212), (0.09, 0.204), (0.160, 0.145), (0.190, 0.05), (0.190, -0.04), (0.175, -0.11)], lambda a: mix(0.110, -0.09, ease((abs(a) - 58) / 22)), back=0.008, thick=0.02)
    up = p.head @ Move((0, -0.008, 0.03))
    tufts(k, hair, up, (0.155, 0.155, 0.165), 20, 0.105, 0.038, 21, lambda v: v.z > 0.35 or (v.y < -0.3 and v.z > -0.2))
    for n, (a, l) in enumerate(((-30, 62), (55, 48), (150, 40), (-140, 52), (180, 12), (110, 20), (-95, 30))):
        k.ball(dabs[(0, 3, 1, 0, 2, 3, 1)[n]], 0.026, p.on(a, l, 0.036), (1.2, 0.5, 0.8), sides=10)
    k.tube(0xB07A46, [p.head @ Vector((-0.200, 0.120, 0.06)), p.head @ Vector((-0.200, -0.150, 0.035))], 0.011)
    k.limb(dabs[1], p.head @ Vector((-0.200, 0.120, 0.06)), p.head @ Vector((-0.200, 0.165, 0.066)), 0.018, 0.007)
    # The brush, and the pot it goes in.
    at = p.grip(RIGHT) @ spin(80, "X")
    k.rod(0xB07A46, (0, 0, -0.10), (0, 0, 0.14), 0.011, 0.014, at)
    k.rod(0xC9C2B4, (0, 0, 0.13), (0, 0, 0.165), 0.017, 0.017, at)
    k.lathe(dabs[0], [(0.018, 0.16), (0.028, 0.19), (0.018, 0.225), (0.002, 0.25)], at, 12)
    pot = Move(p.hands[LEFT] + Vector((0, 0, -0.115)))
    k.lathe(0x3F7FA8, [(0.040, -0.05), (0.062, -0.02), (0.060, 0.03), (0.048, 0.045), (0.053, 0.055)], pot, 18)
    k.ball(WHITE, 1, pot @ Move((0, 0, 0.052)), (0.052, 0.052, 0.014), sides=14)
    for a, long in ((20, 0.055), (110, 0.035), (200, 0.06), (290, 0.04)):
        k.limb(WHITE, (0.054 * math.sin(math.radians(a)), 0.054 * math.cos(math.radians(a)), 0.048), (0.060 * math.sin(math.radians(a)), 0.060 * math.cos(math.radians(a)), 0.045 - long), 0.012, 0.013, pot, 8)
    k.tube(0x8A5E34, [(0.052 * math.cos(q), 0, 0.05 + 0.062 * math.sin(q)) for q in (math.pi * i / 10 for i in range(11))], 0.007, pot)


def goose_neck(k, points, at, look, beak=0.0, big=1.0):
    """A neck with a goose's head on the end of it, looking along `look` degrees."""
    white, orange = 0xF8F5EC, 0xF28A1E
    path = curve(points, 5)
    k.tube(white, path, [mix(0.052, 0.036, i / (len(path) - 1)) * big for i in range(len(path))], at)
    head = at @ Move(path[-1]) @ look
    k.ball(white, 1, head @ Move((0, 0.012 * big, 0.006)), (0.050 * big, 0.066 * big, 0.050 * big))
    for tilt, thick, mouth in ((beak * 0.5, 1.0, 0), (-beak * 0.5, 0.75, 1)):
        jaw = head @ Move((0, 0.055 * big, -0.006 * big - 0.008 * mouth * big)) @ spin(tilt, "X")
        k.lathe(orange, [(0.030 * big, 0), (0.026 * big, 0.045 * big), (0.013 * big, 0.082 * big), (0.002, 0.088 * big)], jaw @ spin(-90, "X") @ size(1, 0.52 * thick, 1), 14)
    k.ball(orange, 0.020 * big, head @ Move((0, 0.062 * big, 0.022 * big)), sides=10)
    for side in SIDES:
        k.ball(EYES, 0.0115 * big, head @ Move((side * 0.044 * big, 0.030 * big, 0.018 * big)), sides=10)
    return head


def meret(k, pose):
    b = replace(CHILD, hip=0.27, shoulder=0.495, neck=0.545, head=0.692)
    p = Person(k, b, pose)
    skin, blush, hair, wrap, deep = 0xAC6C3E, 0xC8553A, 0x241C22, SKYBLUE, 0x3F86C4
    p.skin(skin, blush, ears=0.036)
    p.face(hair, blush, brows=(1, 1), brow_high=23, mouth=(5, 11), nose=(0.024, 0.023, 0.021), eyes=(0.021, 0.031), high=4)
    # Shaved, but for one long plait on the right.
    k.ball(blend(skin, hair, 0.42), 1, p.head @ Move((0, -0.010, 0.014)), (0.158, 0.153, 0.153), sides=28)
    k.ball(hair, 1, p.on(82, 40, -0.02), (0.075, 0.050, 0.070))
    plait = curve([(0.135, 0.0, 0.085), (0.195, 0.004, 0.030), (0.212, 0.006, -0.050), (0.205, 0.006 - pose.drag, -0.135), (0.212, 0.008, -0.200)], 3)
    for i, q in enumerate(plait):
        k.ball(hair, mix(0.040, 0.027, i / len(plait)), p.head @ Move(q), (1.05, 1, 0.75), sides=14)
    k.ball(0xF0583C, 0.029, p.head @ Move((0.211, 0.007, -0.205)), (1.1, 1.1, 0.55), sides=12)
    k.limb(hair, (0.212, 0.008, -0.215), (0.222, 0.010, -0.250), 0.024, 0.010, p.head)
    for side in SIDES:
        p.leg(side, skin)
        p.barefoot(side, skin)
    p.arm(RIGHT, skin)
    p.trunk(skin, [(0.04, 0.545), (0.070, 0.535), (0.098, 0.495), (0.100, 0.40), (0.105, 0.30)], depth=0.92)
    k.drape(wrap, [(0.108, 0.470), (0.112, 0.40), (0.112, 0.33), (0.118, 0.30)], p.torso, depth=0.93, rows=6)
    p.shape = [(0.112, 0.30), (0.110, 0.45), (0.106, 0.50), (0.080, 0.54)]
    p.skirt(wrap, [(0.112, 0.36), (0.138, 0.26), (0.150, 0.145)], folds=0.05, count=7)
    p.belt(deep, 0.345, 0.034, off=0.012)
    p.belt(wrap, 0.470, 0.056, tilt=0.050, high=90, off=0.006, thick=0.3)
    # The goose under her left arm, tail to the back, looking over her shoulder.
    white = 0xF8F5EC
    at = p.torso @ Move((-0.178, 0.0, 0.400)) @ spin(8)
    honk = 26 if pose.beat == 2 else 0
    k.ball(white, 1, at, (0.090, 0.170, 0.098), sides=24)
    k.limb(white, (0, -0.120, 0.015), (0, -0.215, 0.060), 0.056, 0.018, at)
    k.ball(0xDDD8CC, 1, at @ Move((-0.066, -0.020, 0.012)), (0.040, 0.125, 0.066), sides=18)
    for dx in (-0.025, 0.030):
        k.limb(0xF28A1E, (dx, -0.03, -0.085), (dx, -0.075, -0.150), 0.011, 0.010, at, 8)
        k.ball(0xF28A1E, 1, at @ Move((dx, -0.085, -0.160)), (0.024, 0.032, 0.010), sides=10)
    rise = 0.02 * (pose.beat == 1)
    goose_neck(k, [(0, 0.115, 0.02), (-0.012, 0.185, 0.090), (-0.034, 0.165, 0.195), (-0.040, 0.115, 0.290 + rise)], at, spin(-12 if pose.beat != 1 else 34) @ spin(honk * 0.4, "X"), beak=honk, big=0.95)
    # Her arm goes round it.
    s, e = p.shoulders[LEFT], p.torso @ Vector((-0.272, 0.020, 0.400))
    h = p.torso @ Vector((-0.190, 0.150, 0.330))
    k.limb(skin, s, e, 0.034, 0.032)
    k.limb(skin, e, h, 0.032, 0.029)
    k.ball(skin, p.b.hand, Move(h))


def wat(k, pose):
    b = Build(hip=0.38, shoulder=0.715, across=0.165, stance=0.095, neck=0.78, head=0.955, skull=(0.182, 0.176, 0.186), arm=0.35, arms=(0.060, 0.050), foot=(0.072, 0.110, 0.055), hand=0.058)
    p = Person(k, b, pose)
    skin, blush, white, fleece, coat, green, boot = 0xE0A17A, 0xDC5A3C, 0xF7F4EE, 0xE8DAB8, 0x8A5C38, 0x2F9950, 0x4A3226
    p.skin(skin, blush, ears=0)
    p.face(white, blush, brows=(3, 3), brow_high=20, brow_thick=0.019, mouth=None, nose=(0.044, 0.044, 0.040), eyes=(0.019, 0.026), cheeks=0.042)
    for side in SIDES:
        p.leg(side, 0x5E5148)
        p.shoe(side, boot, 0x2A1C18, shaft=0.55, top=fleece)
        p.arm(side, skin, coat, to=0.88, fat=0.022, flare=1.08, cuff=fleece)
    p.trunk(coat, [(0.06, 0.80), (0.115, 0.785), (0.185, 0.72), (0.205, 0.60), (0.212, 0.48), (0.215, 0.42)], depth=0.88)
    p.skirt(coat, [(0.210, 0.47), (0.230, 0.36), (0.248, 0.215)], folds=0.04, count=7)
    lumps = random.Random(2)
    for n in range(20):
        a = math.radians(360 * n / 20)
        k.ball(fleece, lumps.uniform(0.032, 0.040), p.torso @ Move((0.238 * math.sin(a), 0.238 * 0.92 * math.cos(a), 0.212)), sides=10)
    p.belt(0x5A3820, 0.480, 0.044, off=0.010)
    # The beard has a life of its own.
    for a, l, q in ((-70, -8, 0.058), (70, -8, 0.058), (-54, -28, 0.080), (54, -28, 0.080), (-28, -42, 0.092), (28, -42, 0.092), (0, -46, 0.096)):
        k.ball(white, q, p.on(a, l, 0.012), (1, 0.85, 1.1))
    for x, y, z, q in ((0, 0.165, -0.225, 0.118), (-0.082, 0.140, -0.200, 0.080), (0.082, 0.140, -0.200, 0.080), (-0.045, 0.180, -0.320, 0.076), (0.045, 0.180, -0.320, 0.076), (0.006, 0.192, -0.405, 0.052)):
        k.ball(white, q, p.head @ Move((x, y, z)), (1, 0.72, 1.05))
    for side in SIDES:
        k.limb(white, p.on(side * 4, -21, 0.028).translation, p.on(side * 40, -24, 0.034).translation, 0.032, 0.016)
    p.hair(white, [(0.002, 0.19), (0.10, 0.175), (0.17, 0.11), (0.194, 0.03), (0.200, -0.07), (0.19, -0.13)], parted(0.12, -0.12, 78, 12))
    # The hat was a sheep.
    k.ball(fleece, 1, p.head @ Move((0, -0.012, 0.170)), (0.205, 0.200, 0.100), sides=24)
    for n in range(13):
        a = 2 * math.pi * n / 13
        k.ball(fleece, lumps.uniform(0.058, 0.066), p.head @ Move((0.190 * math.sin(a), 0.186 * math.cos(a) - 0.012, 0.118)), sides=12)
    for n in range(8):
        a = 2 * math.pi * n / 8 + 0.3
        k.ball(fleece, lumps.uniform(0.060, 0.070), p.head @ Move((0.120 * math.sin(a), 0.118 * math.cos(a) - 0.012, 0.205)), sides=12)
    k.ball(fleece, 0.075, p.head @ Move((0, -0.012, 0.222)), sides=12)
    scarf = [(0.075, 0.130, 0.755), (0.150, 0.045, 0.785), (0.140, -0.080, 0.800), (0, -0.140, 0.800), (-0.140, -0.080, 0.800), (-0.150, 0.045, 0.785), (-0.075, 0.130, 0.755)]
    k.tube(green, curve(scarf, 4, closed=True), 0.043, p.torso, closed=True)
    k.tube(green, curve([(-0.075, -0.150, 0.800), (-0.085, -0.225, 0.70), (-0.080, -0.232, 0.545)], 5), [mix(0.036, 0.046, i / 10) for i in range(11)], p.torso, out=lambda q: (0, -1, 0), flat=0.4)
    for d in (-0.030, 0, 0.030):
        k.limb(0xBFE0A8, (-0.080 + d, -0.232, 0.55), (-0.080 + d, -0.234, 0.515), 0.011, 0.009, p.torso, 8)
    # Counting: a finger for each sheep so far.
    at = p.grip(LEFT)
    for n in range(4):
        up = n < (2, 3, 4)[pose.beat]
        x = (n - 1.5) * 0.030
        k.limb(skin, (0, x, b.hand * 0.5), (0, x * 1.5, b.hand * (1.85 if up else 0.95)), 0.0155, 0.014, at, 10)
    crook = p.root.inverted() @ p.hands[RIGHT]
    foot = Vector((0.215, 0.0, 0))
    way = (crook - foot).normalized()
    top = foot + way * 1.05
    wood = 0x9A6232
    k.rod(wood, foot, top, 0.018, 0.0185, p.root)
    k.tube(wood, [top + Vector((-0.070 + 0.070 * math.cos(q), 0, 0.105 * math.sin(q))) for q in (math.pi * 1.28 * i / 14 for i in range(15))], 0.0185, p.root)


def tamsin(k, pose):
    p = Person(k, CHILD, pose)
    skin, blush, hair, gown, shawl, cap = 0xF6C6A2, 0xE8694A, 0xB8542A, 0xF4EEE2, SKYBLUE, 0xF4EEE2
    p.skin(skin, blush, ears=0.032)
    p.face(hair, blush, brows=(6, 2), brow_high=24, mouth=(6, 9), nose=(0.029, 0.029, 0.027), nose_paint=0xE8402E, high=4, eyes=(0.021, 0.031))
    for side in SIDES:
        for a, l in ((14, -10), (22, -13), (18, -18), (28, -8)):
            k.ball(0xC07048, 0.0068, p.on(side * a, l), (1, 0.6, 1), sides=6)
        p.leg(side, skin)
        # Her father's boots.
        p.shoe(side, 0x5A3E2E, 0x2A1C18, shaft=0.62, big=1.28)
        p.arm(side, skin, gown, to=0.86, fat=0.016, flare=1.3)
    p.trunk(gown, [(0.04, 0.525), (0.075, 0.515), (0.100, 0.475), (0.108, 0.38), (0.125, 0.30)], depth=0.92)
    p.skirt(gown, [(0.112, 0.36), (0.150, 0.24), (0.178, 0.085)], folds=0.06, count=8)
    k.drape(shawl, [(0.055, 0.550), (0.090, 0.530), (0.136, 0.468), (0.160, 0.39), (0.172, 0.27)], p.torso, hem=lambda a: mix(0.385, 0.265, ease((abs(a) - 100) / 80)), gap=lambda t: mix(3, 26, t), depth=0.94, wave=lambda a, t: 1 + 0.04 * t * math.sin(math.radians(a * 8)))
    k.ball(shawl, 0.030, p.torso @ Move((0, 0.112, 0.490)), (1.2, 0.8, 0.9))
    p.hair(hair, [(0.002, 0.160), (0.080, 0.150), (0.140, 0.090), (0.168, 0.02), (0.172, -0.06), (0.16, -0.10)], lambda a: mix(0.055 + 0.02 * math.sin(math.radians(a * 6)), -0.09, ease((abs(a) - 52) / 14)))
    for side in SIDES:
        plait = curve([(side * 0.150, 0.020, -0.075), (side * 0.172, 0.045, -0.125), (side * 0.165, 0.065, -0.185)], 3)
        for i, q in enumerate(plait):
            k.ball(hair, mix(0.031, 0.024, i / 6), p.head @ Move(q), (1, 1, 0.8), sides=12)
        k.ball(shawl, 0.024, p.head @ Move((side * 0.165, 0.066, -0.195)), (1.2, 1.2, 0.5), sides=10)
    # The nightcap: a cone that falls over to her left, with a bobble.
    sway = 0.025 * (pose.beat == 1)
    path = curve([(0, -0.008, 0.055), (0, -0.018, 0.150), (-0.035, -0.030, 0.220), (-0.115, -0.045, 0.238), (-0.190 - sway, -0.050, 0.170), (-0.222 - sway, -0.045, 0.070)], 6)
    n = len(path) - 1
    k.tube(lambda i: shawl if i // 4 % 2 else cap, path, [mix(0.166, 0.030, (i / n) ** 0.72) for i in range(n + 1)], p.head, sides=22, out=lambda q: (0, 1, 0))
    k.ring(cap, 0.166, 0.027, p.head @ Move((0, -0.006, 0.082)) @ size(1, 0.97, 1))
    k.ball(0xF0583C, 0.044, p.head @ Move(path[-1]), sides=16)


def pell(k, pose):
    b = Build(hip=0.42, shoulder=0.755, across=0.118, stance=0.066, neck=0.81, head=0.990, skull=(0.158, 0.158, 0.192), arm=0.36, arms=(0.040, 0.034), legs=(0.046, 0.040), hand=0.050, foot=(0.055, 0.102, 0.045))
    p = Person(k, b, pose)
    skin, blush, hair, black, seam = 0xF2C4A4, 0xE0725A, 0x8A6038, 0x2E2B38, 0x4A4658
    p.skin(skin, blush, ears=0.046)
    p.face(hair, blush, brows=(14, 14), brow_high=22, mouth=(-4, 9), nose=(0.026, 0.040, 0.034), nose_paint=0xE8907A, eyes=(0.019, 0.028), low=-33)
    k.ball(0xE8B898, 1, p.torso @ Move((0, 0.055, 0.815)), (0.020, 0.024, 0.024), sides=10)
    for side in SIDES:
        p.leg(side, black)
        p.shoe(side, 0x1C1A22, 0x100E14)
        p.arm(side, skin, black, to=0.88, fat=0.014, flare=1.1, cuff=WHITE)
    p.trunk(black, [(0.05, 0.80), (0.090, 0.788), (0.126, 0.745), (0.122, 0.62), (0.118, 0.52), (0.128, 0.44)])
    p.skirt(black, [(0.122, 0.49), (0.148, 0.36), (0.178, 0.085)], folds=0.05, count=8)
    k.tube(seam, [p.around(z, 0, 0.003) for z in (0.74, 0.66, 0.58, 0.50, 0.45)], 0.007, p.torso, out=lambda q: (0, 1, 0), flat=0.4, sides=6)
    k.drape(WHITE, [(0.072, 0.842), (0.092, 0.822), (0.126, 0.782), (0.134, 0.765)], p.torso, depth=0.92, rows=5)
    for side in SIDES:
        k.box(WHITE, 0.040, 0.014, 0.115, p.torso @ Move((side * 0.023, 0.124, 0.715)) @ spin(side * -7, "Y") @ spin(-4, "X"))
    # Hair combed across, and a bald patch he believes nobody has noticed.
    p.hair(hair, [(0.100, 0.150), (0.140, 0.110), (0.166, 0.045), (0.172, -0.03), (0.162, -0.10)], lambda a: mix(0.075, -0.09, ease((abs(a) - 62) / 24)) if abs(a) > 60 else 0.105, thick=0.02, wave=lambda a, t: 1 + 0.02 * math.sin(math.radians(a * 11)))
    for n in range(6):
        y = 0.105 - 0.030 * n
        k.tube(hair, curve([p.head @ Vector((x * 0.158, (y + 0.02 * x) , 0.192 * math.sqrt(max(1 - x * x * 0.96 - (y / 0.158) ** 2, 0.02)) + 0.004)) for x in (-0.92, -0.6, -0.2, 0.25, 0.62)], 3), 0.0125, sides=8)
    # The hat he is wringing.
    if pose.beat == 2:
        at = p.grip(RIGHT) @ Move((0, 0, 0.07)) @ spin(50, "X")
    else:
        a, c = p.hands[LEFT], p.hands[RIGHT]
        at = Move((a + c) / 2 + Vector((0, 0.03, -0.015))) @ p.torso.to_3x3().to_4x4() @ spin(28 * (pose.beat == 1), "Y") @ spin(-62, "X") @ spin(18 * (pose.beat == 1))
    brim = lambda a, i: 1 + 0.07 * math.sin(2 * a + 0.6)
    k.lathe(0x3E3A4C, [(0.080, -0.006), (0.158, -0.002), (0.163, 0.006), (0.155, 0.013), (0.085, 0.015), (0.080, 0.03), (0.070, 0.082), (0.050, 0.096), (0.002, 0.099)], at, 28, wave=brim)
    k.lathe(0x8A8494, [(0.088, 0.016), (0.085, 0.036), (0.078, 0.036)], at, 28)


def teague(k, pose):
    b = Build(hip=0.40, shoulder=0.735, across=0.150, stance=0.10, neck=0.79, head=0.975, skull=(0.186, 0.178, 0.194), arm=0.345, arms=(0.050, 0.044), foot=(0.066, 0.108, 0.050))
    p = Person(k, b, pose)
    skin, blush, white, red, deep, blouse, ribbon, tweed, stocking, brown = 0xF0B78F, 0xE26E50, 0xF1ECEA, 0xA62A24, 0x741A1A, 0xEFE6D4, 0x2F5A4C, 0x7A5A40, 0xB08A70, 0x6A4028
    p.skin(skin, blush, ears=0.046, jaw=((0, 0.030, -0.085), (0.168, 0.145, 0.110)))
    p.face(0xC9BFC0, blush, brows=(4, 4), brow_high=25, brow_thick=0.0105, mouth=(6, 13), mouth_paint=0xA03C34, nose=(0.034, 0.035, 0.032), eyes=(0.020, 0.030), low=-31, cheeks=0.048)
    for side in SIDES:
        at = p.on(side * 25, 3, 0.022)
        k.tube(0x5A3322, [(0.052 * math.cos(q), 0, 0.050 * math.sin(q)) for q in (2 * math.pi * i / 24 for i in range(24))], 0.0068, at, closed=True, out=lambda v: (v.x, 0, v.z), sides=8)
        k.tube(0x5A3322, [at @ Vector((side * 0.052, 0, 0.008)), p.on(side * 74, 4, 0.016).translation, p.on(side * 92, 5, 0.012).translation], 0.0065, sides=8)
    k.tube(0x5A3322, [p.on(-8, 6, 0.028).translation, p.on(0, 8, 0.030).translation, p.on(8, 6, 0.028).translation], 0.0068, sides=8)
    k.lathe(0x9A6A3C, [(0.140, 0), (0.158, 0.012), (0.158, 0.036), (0.140, 0.046)], p.ground @ Move((0, -0.015, 0.250)), 24)
    for n in range(3):
        a = math.radians(120 * n + 180)
        k.rod(0x7E5430, (0.112 * math.sin(a), 0.112 * math.cos(a) - 0.010, 0), (0.095 * math.sin(a), 0.095 * math.cos(a) - 0.015, 0.255), 0.019, 0.024, p.ground)
    for side in SIDES:
        p.leg(side, stocking, (0.062, 0.050))
        p.shoe(side, brown, 0x3A241A)
        p.arm(side, skin, red, to=0.82, fat=0.020, flare=1.05, cuff=blouse)
    p.trunk(blouse, [(0.06, 0.815), (0.100, 0.795), (0.155, 0.735), (0.172, 0.60), (0.180, 0.48), (0.170, 0.39)], depth=0.92)
    # Her skirt over her lap and down past her knees.
    k.ball(tweed, 1, p.torso @ Move((0, 0.01, 0.385)), (0.172, 0.160, 0.080), sides=24)
    hems = [p.knees[side].lerp(p.ankles[side], 0.50) for side in SIDES]
    for side, hem in zip(SIDES, hems):
        k.limb(tweed, p.hips[side], p.knees[side], 0.084, 0.080)
        k.limb(tweed, p.knees[side], hem, 0.080, 0.086)
    for t in (0.35, 0.7, 1.0):
        k.limb(tweed, p.hips[LEFT].lerp(p.knees[LEFT], t), p.hips[RIGHT].lerp(p.knees[RIGHT], t), 0.080, 0.080)
    for t in (0.35, 0.7, 1.0):
        k.limb(tweed, p.knees[LEFT].lerp(hems[0], t), p.knees[RIGHT].lerp(hems[1], t), 0.080 + 0.006 * t, 0.080 + 0.006 * t)
    knit = [(0.092, 0.822), (0.122, 0.800), (0.176, 0.740), (0.192, 0.60), (0.202, 0.47), (0.198, 0.345)]
    k.drape(red, knit, p.torso, gap=lambda t: mix(12, 24, math.sin(math.pi * min(t * 1.5, 1))) if t < 0.62 else 9, depth=0.93)
    k.drape(deep, [(0.202, 0.385), (0.206, 0.335)], p.torso, gap=lambda t: 8, depth=0.93, rows=3)
    for side in SIDES:
        k.tube(deep, curve([(side * 0.050, -0.105, 0.825), (side * 0.105, 0.010, 0.822), (side * 0.080, 0.118, 0.765), (side * 0.076, 0.176, 0.64), (side * 0.028, 0.194, 0.50), (side * 0.024, 0.194, 0.385)], 5), 0.017, p.torso)
        k.box(WHITE, 0.055, 0.014, 0.045, p.torso @ Move((side * 0.040, 0.112, 0.785)) @ spin(side * 28, "Y") @ spin(-25, "X"))
    k.tube(deep, curve([(-0.05, -0.105, 0.825), (0, -0.115, 0.825), (0.05, -0.105, 0.825)], 3), 0.017, p.torso)
    bow = p.torso @ Move((0, 0.150, 0.765)) @ spin(-18, "X")
    for side in SIDES:
        k.ball(ribbon, 1, bow @ Move((side * 0.040, 0, 0.004)) @ spin(side * -14, "Y"), (0.040, 0.016, 0.025), sides=14)
        k.tube(ribbon, curve([(side * 0.006, 0.004, 0), (side * 0.022, 0.010, -0.045), (side * 0.030, 0.012, -0.095)], 4), 0.012, bow, out=lambda q: (0, 1, 0), flat=0.4)
    k.ball(ribbon, 1, bow @ Move((0, 0.008, 0)), (0.015, 0.014, 0.017), sides=12)
    for z in (0.44, 0.52):
        k.ball(0xD8964A, 0.0165, p.torso @ Move((0.026, 0.204, z)), (1, 0.6, 1), sides=12)
    # White hair drawn back into a bun.
    p.hair(white, [(0.002, 0.204), (0.088, 0.196), (0.154, 0.144), (0.190, 0.056), (0.192, -0.03), (0.176, -0.105)], parted(0.098, -0.10, 74, 34), back=0.008, thick=0.02)
    k.ball(white, 1, p.head @ Move((0, -0.182, 0.105)), (0.088, 0.074, 0.080), sides=24)
    k.tube(0xD5CDD0, [(0.066 * math.cos(q), -0.128 - 0.010 * math.sin(q), 0.092 + 0.062 * math.sin(q)) for q in (2 * math.pi * i / 24 for i in range(24))], 0.010, p.head, closed=True, sides=8)
    for x in (-0.10, -0.05, 0.0, 0.05, 0.10):
        k.tube(0xD5CDD0, curve([(x * 1.25, 0.150 - x * x * 3, 0.120), (x, 0.055, 0.203 - x * x * 2.4), (x * 0.55, -0.075, 0.190 - x * x * 1.2)], 4), 0.006, p.head, sides=8)
    for side in SIDES:
        k.tube(white, curve([(side * 0.168, 0.066, 0.035), (side * 0.190, 0.080, -0.030), (side * 0.182, 0.084, -0.090)], 4), [0.012] * 6 + [0.009, 0.006, 0.003], p.head, sides=8)


# Animals

FUR, STRIPE, CREAM = 0x8D8683, 0x4A4346, 0xF1DFC8


def cat_head(k, at, ears=0.0):
    """Unimpressed. Its left ear is white."""
    k.ball(FUR, 1, at, (0.128, 0.104, 0.098), sides=28)
    for side in SIDES:
        k.ball(FUR, 1, at @ Move((side * 0.056, 0.036, -0.030)), (0.068, 0.066, 0.054), sides=18)
        ear = at @ Move((side * 0.077, -0.006, 0.066)) @ spin(side * (22 + ears), "Y") @ spin(-6, "X")
        k.lathe(FUR if side == RIGHT else 0xFFFBF2, [(0.050, -0.01), (0.043, 0.035), (0.024, 0.078), (0.010, 0.094), (0.002, 0.097)], ear @ size(1, 0.52, 1), 16)
        k.lathe(0xD98A7E if side == RIGHT else 0xEBD3C2, [(0.030, 0.0), (0.026, 0.035), (0.010, 0.066), (0.002, 0.072)], ear @ Move((0, 0.014, 0.004)) @ size(1, 0.45, 1), 12)
        eye = at @ Move((side * 0.053, 0.0870, 0.008)) @ spin(-side * 24)
        k.ball(0xF6AE1E if side == RIGHT else 0x86C23A, 1, eye, (0.0330, 0.014, 0.0290), sides=16)
        k.ball(0x120E14, 1, eye @ Move((-side * 0.002, 0.009, -0.001)), (0.0100, 0.008, 0.0215), sides=12)
        k.box(FUR, 0.074, 0.024, 0.026, eye @ Move((0, 0.003, 0.0265)))
        k.box(0x201A20, 0.074, 0.026, 0.0085, eye @ Move((0, 0.0045, 0.0125)) @ spin(side * 5, "Y"))
        for z, tilt in ((-0.022, 4), (-0.040, -10)):
            k.limb(0xFFF6E6, (side * 0.070, 0.080, z), (side * 0.150, 0.066, z + math.sin(math.radians(tilt)) * 0.08), 0.0038, 0.0024, at, 6)
        for z in (0.004, -0.030):
            k.limb(STRIPE, (side * 0.116, 0.034, z), (side * 0.122, -0.030, z + 0.010), 0.011, 0.007, at, 8)
    k.ball(CREAM, 1, at @ Move((0, 0.070, -0.040)), (0.060, 0.047, 0.042), sides=20)
    k.ball(0x8A3E3E, 1, at @ Move((0, 0.1135, -0.018)), (0.0165, 0.010, 0.0105), sides=12)
    for side in SIDES:
        k.limb(0x5A3230, (0, 0.1165, -0.042), (side * 0.022, 0.110, -0.056), 0.0048, 0.0040, at, 8)
    for x in (-0.040, 0.0, 0.040):
        k.tube(STRIPE, [(x * (1.05 if y < 0 else 0.92), 0.104 * math.cos(q) * 1.0, 0.098 * math.sin(q) * math.sqrt(max(1 - (x / 0.128) ** 2, 0)) + 0.001) for q, y in ((math.radians(d), 90 - d) for d in range(38, 122, 9))], [0.0125 * math.sin(math.pi * mix(0.18, 0.86, i / 9)) for i in range(10)], at, out=lambda v: v, flat=0.5, sides=8)


def cat_tail(k, points, at=Move((0, 0, 0)), thick=0.030):
    path = curve(points, 6)
    n = len(path) - 1
    for i in range(n):
        ring = (i // 3) % 2 or i > n - 5
        k.limb(STRIPE if ring else FUR, path[i], path[i + 1], thick * (1.03 if ring else 1), thick * (1.03 if ring else 1), at, 12)


def cat_sit(flick=False, up=False):
    def build(k):
        profile = [(0.002, 0.330), (0.052, 0.315), (0.076, 0.265), (0.094, 0.190), (0.119, 0.100), (0.126, 0.050), (0.108, 0.010), (0.05, 0.0)]
        body = Move((0, -0.030, 0)) @ size(1, 1.12, 1)
        k.lathe(FUR, [(max(q[0], 0.002), q[1]) for q in curve([(r, z, 0) for r, z in profile], 4)][::-1], body, 28)
        for z, half in ((0.245, 62), (0.190, 66), (0.135, 62), (0.080, 52)):
            spots = []
            for i in range(15):
                a = math.radians(180 + mix(-half, half, i / 14))
                h = z + 0.020 * math.cos(math.radians(mix(-half, half, i / 14)) * 2)
                r = [q for q in curve([(r, zz, 0) for r, zz in profile], 8)]
                rad = min(r, key=lambda q: abs(q[1] - h))[0] + 0.0005
                spots.append((rad * math.sin(a), rad * math.cos(a), h))
            k.tube(STRIPE, spots, [0.0165 * math.sin(math.pi * mix(0.10, 0.90, i / 14)) for i in range(15)], body, out=lambda v: (v.x, v.y, 0), flat=0.4, sides=8)
        k.ball(CREAM, 1, Move((0, 0.052, 0.215)) @ spin(10, "X"), (0.056, 0.036, 0.085), sides=18)
        for side in SIDES:
            k.ball(FUR, 1, Move((side * 0.082, 0.010, 0.066)), (0.062, 0.098, 0.066), sides=18)
            k.limb(FUR, (side * 0.044, 0.062, 0.200), (side * 0.040, 0.104, 0.035), 0.033, 0.026)
            k.ball(CREAM, 1, Move((side * 0.041, 0.120, 0.020)), (0.031, 0.042, 0.021), sides=14)
            k.ball(CREAM, 1, Move((side * 0.096, 0.076, 0.016)), (0.027, 0.040, 0.017), sides=12)
        if flick:
            cat_tail(k, [(0.04, -0.140, 0.035), (0.135, -0.150, 0.035), (0.212, -0.085, 0.060), (0.232, -0.030, 0.150), (0.198, -0.015, 0.215), (0.225, 0.0, 0.262)])
        else:
            cat_tail(k, [(0.03, -0.140, 0.032), (0.120, -0.125, 0.030), (0.172, -0.030, 0.030), (0.158, 0.080, 0.030), (0.090, 0.158, 0.030), (0.010, 0.172, 0.032)])
        if up:
            cat_head(k, Move((0, -0.012, 0.365)) @ spin(62, "X"), 8)
        else:
            cat_head(k, Move((0, 0.030, 0.345)) @ spin(-3, "X") @ (spin(7, "Y") if flick else spin(0)), 10 if flick else 0)
    return build


def cat_trot(way):
    def build(k):
        at = Move((0, -0.015, 0.215 + 0.008 * way))
        k.limb(FUR, (0, -0.115, 0), (0, 0.105, 0.012), 0.086, 0.080, at, 24)
        for y in (-0.135, -0.075, -0.012, 0.050):
            k.tube(STRIPE, [((0.0875) * math.sin(math.radians(a)), y + 0.004 * math.cos(math.radians(a)), 0.0875 * math.cos(math.radians(a)) + 0.004) for a in range(-78, 79, 12)], [0.0155 * math.sin(math.pi * mix(0.12, 0.88, i / 13)) for i in range(14)], at, out=lambda v: (v.x, 0, v.z), flat=0.4, sides=8)
        k.ball(CREAM, 1, at @ Move((0, 0.125, -0.030)), (0.052, 0.058, 0.055), sides=16)
        for side in SIDES:
            for y, one in ((0.090, 1), (-0.125, -1)):
                swing = 0.075 * side * one * way
                lift = 0.035 * (swing > 0)
                hip = (side * 0.046, y, 0.165)
                knee = (side * 0.050, y + swing * 0.35 + (0.018 if one > 0 else -0.022), 0.100 + lift * 0.4)
                paw = (side * 0.050, y + swing, 0.028 + lift)
                k.limb(FUR, hip, knee, 0.042, 0.029)
                k.limb(FUR, knee, paw, 0.029, 0.024)
                k.ball(CREAM, 1, Move(paw) @ Move((0, 0.010, -0.008)), (0.028, 0.037, 0.020), sides=12)
        cat_tail(k, [(0, -0.195, 0.245), (0, -0.262, 0.290), (0.012 * way, -0.275, 0.385), (0.030 * way, -0.230, 0.455), (0.052 * way, -0.255, 0.510)], thick=0.028)
        k.limb(FUR, (0, 0.090, 0.235), (0, 0.140, 0.290), 0.070, 0.060)
        cat_head(k, Move((0, 0.180, 0.330 + 0.006 * way)) @ spin(3, "X") @ spin(3 * way, "Y"))
    return build


def goose(pose):
    white, shade, orange = 0xF8F5EC, 0xDDD8CC, 0xF28A1E

    def build(k):
        back = -0.10 * (pose == 1)
        at = Move((0, -0.02 + back, 0.255)) @ spin((4, -10, 10)[pose], "X")
        k.ball(white, 1, at, (0.142, 0.215, 0.138), sides=28)
        k.ball(white, 1, at @ Move((0, 0.110, 0.010)), (0.105, 0.110, 0.112), sides=20)
        k.limb(white, (0, -0.150, 0.030), (0, -0.285, 0.105), 0.075, 0.022, at)
        for side in SIDES:
            step = 0.030 * side
            k.limb(orange, (side * 0.058, step + back, 0.150), (side * 0.062, step + back + 0.005, 0.030), 0.017, 0.015, sides=10)
            k.ball(orange, 1, Move((side * 0.066, step + back + 0.035, 0.012)), (0.045, 0.062, 0.013), sides=14)
            if pose == 2:
                wing = at @ Move((side * 0.085, 0.035, 0.055)) @ spin(-side * 34, "Y") @ spin(side * 10)
                for paint, grow, lift in ((shade, 1.0, 0.0), (white, 0.80, 0.008)):
                    edge = [(0, 0.075), (0.14, 0.105), (0.28, 0.095), (0.385, 0.050), (0.395, 0.015), (0.345, -0.010), (0.350, -0.050), (0.285, -0.060), (0.280, -0.105), (0.205, -0.105), (0.190, -0.150), (0.110, -0.135), (0.0, -0.110)]
                    top = [Vector((side * x * mix(1, grow, 0.6), mix(0.04, y, grow), 0)) for x, y in edge]
                    n = len(top)
                    arch = lambda v: 0.045 * math.sin(math.pi * min(abs(v.x) / 0.40, 1))
                    k.add(paint, [(v.x, v.y, arch(v) + h) for h in (0.010 + lift, -0.010 - lift) for v in top] + [(side * 0.19, 0, 0.055 + lift), (side * 0.19, 0, 0.030 - lift)],
                          [(i, (i + 1) % n, 2 * n) for i in range(n)] + [((i + 1) % n + n, i + n, 2 * n + 1) for i in range(n)] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)], wing)
            else:
                k.ball(shade, 1, at @ Move((side * 0.112, -0.040, 0.022)) @ spin(side * 4), (0.052, 0.180, 0.092), sides=20)
        if pose == 0:
            goose_neck(k, [(0, 0.135, 0.325), (0, 0.215, 0.405), (0, 0.195, 0.510), (0, 0.190, 0.600)], Move((0, 0, 0)), spin(-4, "X"), big=1.18)
        elif pose == 1:
            goose_neck(k, [(0, 0.150, 0.300), (0, 0.250, 0.325), (0, 0.292, 0.240), (0, 0.268, 0.140)], Move((0, back, 0)), spin(-74, "X"), big=1.18)
        else:
            goose_neck(k, [(0, 0.120, 0.345), (0, 0.205, 0.420), (0, 0.245, 0.500), (0, 0.300, 0.575)], Move((0, 0, 0)), spin(18, "X"), beak=46, big=1.18)
    return build


def sheep(pose):
    wool, shade, face = 0xF3EAD8, 0xE0D3BC, 0x38323C

    def build(k):
        r = random.Random(8)
        hop = 0.035 * (pose == 2)
        at = Move((0, -0.03, 0.365 + hop))
        reach = (0.175, 0.255, 0.165)
        k.ball(wool, 1, at, reach, sides=24)
        many = 64
        for n in range(many):
            z = 1 - 2 * (n + 0.5) / many
            a = n * 2.39996
            v = Vector((math.sqrt(1 - z * z) * math.cos(a), math.sqrt(1 - z * z) * math.sin(a), z))
            k.ball(wool if n % 5 else shade, r.uniform(0.050, 0.064) * (1.12 if pose == 2 else 1), at @ Move([v[i] * reach[i] for i in range(3)]), sides=12)
        k.ball(wool, 0.052, at @ Move((0, -0.300, 0.020)), (0.8, 1.1, 1.1), sides=12)
        for side in SIDES:
            for y in (0.115, -0.170):
                splay = 1.55 if pose == 2 else 1.0
                k.limb(face, (side * 0.085, y, 0.27 + hop), (side * 0.092 * splay ** 0.7, y * splay ** 0.55, 0.030), 0.035, 0.027)
                k.ball(0x211C24, 1, Move((side * 0.092 * splay ** 0.7, y * splay ** 0.55 + 0.006, 0.020)), (0.033, 0.040, 0.021), sides=12)
        head = (Move((0, 0.290, 0.475)) @ spin(-14, "X"), Move((0, 0.290, 0.240)) @ spin(-66, "X"), Move((0, 0.275, 0.560 + hop)) @ spin(10, "X"))[pose]
        k.limb(wool, at @ Vector((0, 0.17, 0.03)), head @ Vector((0, -0.04, -0.01)), 0.105, 0.082)
        k.limb(face, (0, 0.0, 0.0), (0, 0.105, -0.045), 0.080, 0.056, head, 20)
        for n in range(7):
            a = 2 * math.pi * n / 7
            k.ball(wool, 0.043, head @ Move((0.052 * math.cos(a), -0.012 + 0.040 * math.sin(a), 0.076)), sides=12)
        k.ball(wool, 0.045, head @ Move((0, -0.01, 0.098)), sides=12)
        for side in SIDES:
            droop = (24, 24, -38)[pose]
            ear = head @ Move((side * 0.074, -0.004, 0.028)) @ spin(side * (90 + droop), "Y")
            k.ball(face, 1, ear @ Move((0, 0, 0.052)), (0.026, 0.014, 0.060), sides=14)
            k.ball(0xC98A86, 1, ear @ Move((0, 0.007, 0.054)), (0.014, 0.010, 0.040), sides=10)
            big = 1.45 if pose == 2 else 1.0
            eye = head @ Move((side * 0.050, 0.062, 0.028)) @ spin(-side * 30)
            k.ball(0xFFFDF6, 1, eye, (0.024 * big, 0.014, 0.024 * big), sides=14)
            k.ball(0x120E14, 1, eye @ Move((-side * 0.003, 0.0105, 0 if pose == 2 else -0.004)), (0.0105, 0.007, 0.0125), sides=10)
            k.ball(0x120E14, 0.0065, head @ Move((side * 0.014, 0.160, -0.040)), sides=6)
        if pose == 2:
            k.ball(0xC8564E, 1, head @ Move((0, 0.145, -0.078)) @ spin(-40, "X"), (0.022, 0.012, 0.026), sides=12)
    return build


# Props

def shell(k, n):
    """A conch on its point, the same from both sides, so that half a turn is a whole loop."""
    at = Move((0, 0, 0.60)) @ spin(180 * n / 8)
    pink, sand, inside = 0xF4C9A8, 0xD98E66, 0xF07F78
    sides = 72
    profile = [(0.002, 0.270), (0.026, 0.235), (0.030, 0.215), (0.062, 0.185), (0.066, 0.160), (0.108, 0.128), (0.114, 0.104), (0.182, 0.062), (0.194, 0.020), (0.170, -0.050), (0.120, -0.130), (0.070, -0.200), (0.040, -0.240), (0.026, -0.262)]
    rows = [q for q in curve([(r, z, 0) for r, z in profile], 5)]
    verts, faces, colours = [], [], []
    for q in rows:
        for j in range(sides):
            a = 2 * math.pi * j / sides
            rib = 1 + 0.05 * math.sin(2 * a + q[1] * 26)
            verts.append((q[0] * rib * math.cos(a), q[0] * rib * math.sin(a), q[1]))
    for i in range(len(rows) - 1):
        for j in range(sides):
            stripe = math.sin(2 * 2 * math.pi * (j + 0.5) / sides + rows[i][1] * 26) > 0.45
            colours.append(sand if stripe else pink)
            faces.append((i * sides + j, i * sides + (j + 1) % sides, (i + 1) * sides + (j + 1) % sides, (i + 1) * sides + j))
    for paint in (sand, pink):
        k.add(paint, verts, [f for f, c in zip(faces, colours) if c == paint], at)
    for side in SIDES:
        lip = at @ spin(90 if side > 0 else -90) @ Move((0.0, 0.118, -0.060)) @ spin(-22, "X") @ spin(12, "Y")
        k.ball(0xFFF0DC, 1, lip, (0.108, 0.058, 0.172), sides=24)
        k.ball(inside, 1, lip @ Move((0, 0.034, -0.004)), (0.074, 0.036, 0.138), sides=20)


def whistle(k, n):
    """Clay, with three holes, stopped with wax. The same from both sides."""
    at = Move((0, 0, 0.60)) @ spin(180 * n / 8)
    clay, band, dark, wax = 0xCC7044, 0x2F86B4, 0x4A2218, 0xF6D67A
    shape = curve([(0.030, -0.245, 0), (0.078, -0.225, 0), (0.092, -0.170, 0), (0.080, -0.090, 0), (0.070, 0.020, 0), (0.070, 0.100, 0), (0.060, 0.125, 0)], 4)
    k.lathe(clay, [(q[0], q[1]) for q in shape], at, 28)
    # The mouthpiece is pinched flat.
    k.lathe(clay, [(1.0, 0.085), (1.0, 0.125), (0.82, 0.185), (0.70, 0.235), (0.62, 0.245)], at @ size(0.074, 0.050, 1), 24)
    for z in (0.066, -0.195):
        k.ring(band, along([q[:2] for q in shape], z) + 0.002, 0.013, at @ Move((0, 0, z)))
    for side in SIDES:
        out = at @ spin(0 if side > 0 else 180)
        for z in (0.015, -0.055, -0.125):
            k.ball(dark, 1, out @ Move((0, along([q[:2] for q in shape], z) - 0.002, z)), (0.021, 0.010, 0.021), sides=16)
        k.box(dark, 0.066, 0.02, 0.034, out @ Move((0, 0.046, 0.128)))
        # The wax has run out of the window and down.
        k.ball(wax, 1, out @ Move((0, 0.053, 0.126)), (0.030, 0.018, 0.022), sides=16)
        for x, long in ((-0.014, 0.050), (0.010, 0.072)):
            k.limb(wax, (x, 0.060, 0.115), (x * 1.3, 0.074, 0.120 - long), 0.011, 0.013, out, 10)


def bell(k, n):
    at = Move((0, 0, 0.58)) @ spin(180 * n / 8)
    brass, dark, ribbon = 0xE8B040, 0xA8701C, DEEPRED
    k.lathe(brass, [(q[0], q[1]) for q in curve([(0.215, -0.170, 0), (0.205, -0.150, 0), (0.160, -0.095, 0), (0.135, 0.0, 0), (0.118, 0.080, 0), (0.070, 0.130, 0), (0.002, 0.142, 0)], 5)], at, 32)
    k.ring(dark, 0.209, 0.018, at @ Move((0, 0, -0.158)))
    k.ring(dark, 0.140, 0.010, at @ Move((0, 0, -0.030)))
    k.ball(dark, 0.052, at @ Move((0, 0, -0.190)))
    k.tube(brass, [(0.062 * math.cos(q), 0, 0.140 + 0.095 * math.sin(q)) for q in (math.pi * i / 12 for i in range(13))], 0.020, at)
    k.ball(ribbon, 0.034, at @ Move((0, 0, 0.158)), (1, 1.4, 0.8))
    for side in SIDES:
        k.tube(ribbon, curve([(0, side * 0.02, 0.158), (side * 0.070, side * 0.095, 0.165), (side * 0.110, side * 0.130, 0.090), (side * 0.165, side * 0.150, 0.045)], 5), [0.020 + 0.0008 * i for i in range(16)], at, out=lambda q: (q.x, q.y, 0.05), flat=0.3)


def tag(k, n):
    at = Move((0, 0, 0.555)) @ spin(180 * n / 8)
    card, edge = 0xE6CB96, 0xB98E55
    shape = [(-0.125, -0.205), (0.125, -0.205), (0.130, -0.198), (0.130, 0.100), (0.068, 0.172), (-0.068, 0.172), (-0.130, 0.100), (-0.130, -0.198)]
    k.slab(edge, [(x * 1.05, z * 1.035) for x, z in shape], 0.018, at)
    k.slab(card, [(x * 0.95, z * 0.955) for x, z in shape], 0.026, at)
    for side in SIDES:
        k.lathe(DEEPRED, [(0.040, 0.0), (0.040, 0.006), (0.034, 0.009)], at @ Move((0, side * 0.012, 0.108)) @ spin(-90 * side, "X"), 20)
        k.ball(0x4A2A1C, 1, at @ Move((0, side * 0.020, 0.108)), (0.018, 0.004, 0.018), sides=14)
    loop = curve([(0, 0.026, 0.108), (0.012, 0.030, 0.180), (0.060, 0.018, 0.255), (0.040, 0.0, 0.315), (0, 0, 0.330), (-0.040, 0.0, 0.315), (-0.060, -0.018, 0.255), (-0.012, -0.030, 0.180), (0, -0.026, 0.108)], 5)
    k.tube(0xF4E8CC, loop, 0.0115, at)


def echo(k, n):
    """A paper lantern in the shape of a moth."""
    beat = 0.5 - 0.5 * math.cos(2 * math.pi * n / 8)
    lift = mix(6, 62, beat)
    at = Move((0, 0, 0.60 - 0.02 * beat)) @ spin(56, "X")
    warm, pale, edge = 0xFFC860, 0xFFF0BC, 0xE88A3C
    for side in SIDES:
        wing = at @ spin(-side * lift, "Y")
        for shape, y in ((((0, 0.045), (0.10, 0.165), (0.21, 0.205), (0.275, 0.165), (0.262, 0.070), (0.18, 0.010), (0, -0.005)), 0), (((0, 0.010), (0.12, 0.000), (0.200, -0.055), (0.205, -0.135), (0.130, -0.185), (0.045, -0.120), (0, -0.045)), 0)):
            outline = curve([(side * x, z, 0) for x, z in shape], 4, closed=True)
            middle = sum(outline, Vector()) / len(outline)
            for paint, grow, z in ((edge, 1.0, 0.0), (warm, 0.86, 0.006), (pale, 0.46, 0.012)):
                rim = [middle + (q - middle) * grow for q in outline]
                k.add(glow(paint), [(q.x, q.y, h) for h in (z, -z - 0.004) for q in rim], [tuple(range(len(rim))), tuple(range(len(rim), 2 * len(rim)))[::-1]] + [(i, (i + 1) % len(rim), (i + 1) % len(rim) + len(rim), i + len(rim)) for i in range(len(rim))], wing)
        for x, y in ((0.215, 0.180), (0.245, 0.095), (0.180, -0.115)):
            k.tube(glow(edge), curve([(0, 0.01, 0.014), (side * x * 0.5, y * 0.62, 0.0145), (side * x, y, 0.012)], 4), 0.0045, wing, sides=6)
    k.limb(glow(warm), (0, 0.075, 0.012), (0, -0.130, 0.0), 0.034, 0.020, at)
    for y in (0.045, 0.0, -0.045, -0.088):
        k.ring(glow(edge), 0.034 - max(-y, 0) * 0.08, 0.008, at @ Move((0, y, 0.008)) @ spin(90, "X"), 16)
    k.ball(glow(pale), 0.040, at @ Move((0, 0.105, 0.018)))
    for side in SIDES:
        k.tube(glow(edge), curve([(side * 0.014, 0.130, 0.030), (side * 0.045, 0.185, 0.050), (side * 0.095, 0.205, 0.052)], 4), 0.0085, at)


def fire(k, n):
    beat = n / 8
    turn = 2 * math.pi * beat
    # Each row is a colour, nearer and lower than the last: where, how wide, how tall, when.
    rows = (
        (0, 0.0, ((-0.29, 0.34, 0.74, 0.0), (0.30, 0.33, 0.86, 2.2), (-0.09, 0.46, 1.42, 4.0), (0.13, 0.42, 1.18, 1.2))),
        (1, -0.05, ((-0.22, 0.29, 0.56, 1.0), (0.22, 0.30, 0.64, 3.4), (-0.03, 0.40, 1.00, 5.0))),
        (2, -0.10, ((-0.12, 0.27, 0.44, 2.6), (0.12, 0.27, 0.48, 0.4), (0.0, 0.30, 0.68, 4.4))),
        (3, -0.15, ((-0.01, 0.25, 0.36, 3.0),)),
    )
    for paint, y, tongues in rows:
        for x, wide, tall, when in tongues:
            h = tall * 0.975 * (1 + 0.075 * math.sin(turn + when) - 0.075 * (tall > 1.3))
            points, radii = [], []
            for i in range(17):
                t = i / 16
                points.append((x * mix(1, 0.72, t) + 0.055 * t * math.sin(turn + when - 4.2 * t) + 0.03 * t * math.sin(2 * turn + when - 7 * t), y, h * t))
                radii.append(max(wide * 0.5 * math.sin(math.pi * min(t * 0.88 + 0.12, 1) ** 0.80) ** 0.92, 0.004))
            # Flat, like cut paper, so that one row never pokes through the next.
            k.tube(glow(FLAMES[paint]), points, radii, sides=16, out=lambda q: (0, 1, 0), flat=0.08)
    # Two sparks go up and come round again.
    for x, when in ((0.27, 0.15), (-0.30, 0.65)):
        t = (beat + when) % 1
        k.ball(glow(FLAMES[1]), 0.034 * math.sin(math.pi * t) + 0.002, Move((x + 0.05 * math.sin(6 * t), -0.05, mix(0.70, 1.28, t))), sides=10)


def lamp(k, n):
    wood, clay, deep = 0x8A5E38, 0xC8713F, 0x8E4526
    k.rod(wood, (0, 0, 0), (0, 0, 0.72), 0.042, 0.034)
    k.lathe(0x6E4828, [(0.100, 0), (0.095, 0.035), (0.045, 0.060)], sides=20)
    k.lathe(0x6E4828, [(0.036, 0.690), (0.105, 0.720), (0.110, 0.745)], sides=20)
    bowl = Move((0, 0, 0.745))
    k.lathe(clay, [(0.070, 0), (0.125, 0.025), (0.155, 0.070), (0.150, 0.090), (0.128, 0.086), (0.115, 0.066), (0.002, 0.060)], bowl, 28)
    k.limb(clay, (0.120, -0.02, 0.060), (0.205, -0.035, 0.088), 0.044, 0.030, bowl)
    k.ring(clay, 0.036, 0.013, bowl @ Move((-0.175, 0.0, 0.055)) @ spin(90, "X"), 16)
    k.ball(deep, 1, bowl @ Move((0, 0, 0.064)), (0.118, 0.118, 0.006), sides=20)
    k.limb(0xE8DCC4 if n else 0x3A302E, (0.190, -0.035, 0.095), (0.212, -0.037, 0.135), 0.011, 0.009, bowl)
    if n:
        k.ball(glow(0xFFC050), 1, bowl @ Move((0, 0, 0.066)), (0.110, 0.110, 0.007), sides=20)
        flame(k, bowl @ Move((0.212, -0.037, 0.112)) @ spin(6, "Y"), 0.115, 0.215, FLAMES[1:], 0.1)


# Who does what

def cast_list():
    """Every model's poses, each a function that puts its solids into a Kit."""
    figure = lambda who, poses: [lambda k, one=one: who(k, one) for one in poses]
    burner = [
        dict(hands=((-0.22, 0.56, -0.52), (-0.34, 0.52, -0.62)), elbows=((1, -0.4, -0.3),) * 2, lean=3, head=(-9, 0, 0)),
        dict(head=(-12, 12, 6)),
        dict(hands=((0.10, 0.62, 0.02), (-0.20, 0.45, -0.66)), elbows=((0.9, -0.3, -0.9), (1, -0.4, -0.3)), head=(-4, -6, -5), lean=4),
    ]
    models = {
        "sael": figure(sael, hero(GIRL, long=0.22, lift=0.17, lean=11, pump=0.42, wide=0.30, bounce=0.036,
                                  stand=Pose(hands=((-0.10, 0.34, -0.72), (-0.22, 0.34, -0.74)), feet=((-0.012, 0, 0, 0), (-0.012, 0.012, 0, 0)), lean=2, head=(-4, 0, 4), elbows=((1, -0.5, 0),) * 2),
                                  kneel=kneeling(GIRL))),
        "senbi": figure(senbi, hero(SCRIBE, long=0.16, lift=0.10, lean=7, pump=0.34, wide=0.55, roll=6, bounce=0.022,
                                    stand=Pose(hands=((0.02, 0.62, -0.42), (0.30, 0.10, -0.90)), feet=((0.012, 0.0, 0, 0), (0.012, 0.02, 0, 0)), lean=-3, head=(0, 0, -3), elbows=((1, -0.4, -0.4), (0.6, -1, 0))),
                                    kneel=kneeling(SCRIBE, lean=33, head=(-2, 0, 0)))),
        "nan": figure(nan, hero(WOMAN, long=0.195, lift=0.14, lean=15, pump=0.52, wide=0.26, bounce=0.024,
                                stand=Pose(hands=((0.42, 0.10, -0.52), (0.42, 0.10, -0.52)), grab=((-0.225, 0.045, 0.500), (0.225, 0.045, 0.500)), feet=((0.02, 0, 0, 0), (0.02, 0, 0, 0)), head=(-2, 0, 0), elbows=((1, -0.35, 0),) * 2),
                                kneel=kneeling(WOMAN))),
        "wren": figure(wren, hero(WOMAN, long=0.20, lift=0.17, lean=14, pump=0.55, wide=0.20,
                                  stand=Pose(hands=((0.24, 0.10, -0.90), (0.24, 0.10, -0.90)), head=(0, 0, 5), feet=((0, 0, 0, 0), (0.012, 0.018, 0, 0))),
                                  kneel=kneeling(WOMAN))),
        "oan": figure(oan, people(
            dict(hands=((-0.30, 0.78, -0.22), (-0.42, 0.86, -0.34)), elbows=((1, -0.4, -0.5),) * 2, lean=19, head=(6, 0, 0)),
            dict(hands=((-0.42, 0.86, -0.34), (-0.30, 0.78, -0.22)), head=(3, 8, 7)),
            dict(hands=((0.42, 0.66, 0.30), (-0.30, 0.70, -0.40)), elbows=((0.8, -0.2, -1), (1, -0.4, -0.5)), head=(13, 8, 8)))),
        "dovic": figure(dovic, people(
            dict(hands=((0.42, 0.55, -0.30), (0.46, 0.62, -0.56)), elbows=((1, -0.5, -0.5), (0.8, -0.8, 0.2)), feet=((0.02, 0, 0, 0), (0.03, 0.02, 0, 0)), head=(-8, 10, 0), lean=2),
            dict(hands=((0.42, 0.55, -0.30), (0.40, 0.62, -0.68)), head=(-12, 18, 6)),
            dict(hands=((0.42, 0.55, -0.30), (0.74, 0.16, 0.56)), elbows=((1, -0.5, -0.5), (0.9, 0, -1)), head=(8, 0, -4), lean=-3))),
        "pim": figure(pim, people(
            dict(hands=((0.32, -0.30, -0.80), (0.32, -0.30, -0.80)), grab=((-0.02, -0.150, 0.300), (0.02, -0.155, 0.300)), elbows=((1, -0.3, 0),) * 2, head=(10, 0, 6), lean=5),
            dict(feet=((0, 0, 0, -8), (0.01, 0, 0.05, -40)), head=(10, 12, -9), tilt=4, shift=-0.015),
            dict(hands=((0.52, 0.16, 0.90), (0.42, 0.10, -0.80)), grab=(None, None), elbows=((1, 0, -0.4), (0.6, -1, 0)), feet=((0, 0, 0, -10), (0, 0, 0, -10)), bob=0.012, head=(16, 0, -5)))),
        "athren": figure(athren, people(*burner) + WALK + [HELD_OUT]),
        "setna": figure(setna, people(*burner) + WALK + [HELD_OUT]),
        "crale": figure(crale, people(*burner) + WALK + [HELD_OUT]),
        "iput": figure(iput, people(
            dict(hands=((-0.06, 0.60, -0.10), (0.40, 0.0, -0.55)), grab=(None, (0.165, 0.050, 0.500)), elbows=((1, -0.4, -0.6), (1, -0.45, 0)), lean=-2, head=(5, 0, 0)),
            dict(head=(4, -12, 7), shift=0.024, tilt=-4),
            dict(hands=((-0.06, 0.60, -0.10), (0.78, 0.18, 0.44)), grab=(None, None), elbows=((1, -0.4, -0.6), (0.8, 0, -1)), head=(8, 8, -3)))),
        "hori": figure(hori, people(
            dict(hands=((0.30, 0.18, -0.80), (0.34, 0.62, 0.10)), elbows=((0.8, -1, 0), (1, -0.3, -0.8)), shift=0.030, tilt=-6, feet=((0.045, 0.03, 0, 0), (-0.01, 0, 0, 0)), head=(3, 0, 9)),
            dict(hands=((0.30, 0.18, -0.80), (0.46, 0.60, 0.02)), shift=-0.028, tilt=6, head=(2, -14, -8)),
            dict(hands=((0.30, 0.18, -0.80), (0.80, 0.10, 0.52)), elbows=((0.8, -1, 0), (1, 0, -0.8)), head=(7, 8, 9)))),
        "meret": figure(meret, people(
            dict(hands=((0, 0, 0), (0.30, 0.14, -0.86)), head=(3, 0, -3), lean=1, tilt=3),
            dict(tilt=6, head=(2, -16, -5)),
            dict(hands=((0, 0, 0), (0.80, 0.16, 0.50)), elbows=((0.6, -1, 0), (1, 0, -0.7)), head=(8, 6, -5)))),
        "wat": figure(wat, people(
            dict(hands=((0.18, 0.72, 0.12), (0.74, 0.36, -0.30)), elbows=((0.9, -0.4, -1), (1, -0.5, -0.5)), lean=5, head=(-3, -14, 0)),
            dict(hands=((0.18, 0.72, 0.16), (0.74, 0.36, -0.30)), head=(-5, -20, -6)),
            dict(hands=((0.40, 0.42, 0.62), (0.74, 0.36, -0.30)), elbows=((1, 0, -1), (1, -0.5, -0.5)), head=(8, 0, 5), lean=1))),
        "tamsin": figure(tamsin, people(
            dict(hands=((-0.20, 0.52, -0.30), (-0.16, 0.56, -0.42)), elbows=((1, -0.4, -0.5),) * 2, head=(2, 0, 4), lean=3),
            dict(feet=((0, 0, 0, 0), (0.012, 0.02, 0, 10)), head=(0, 14, 9)),
            dict(hands=((0.04, 0.84, 0.36), (-0.20, 0.52, -0.30)), elbows=((1, 0, -0.8), (1, -0.4, -0.5)), lean=10, head=(6, 10, 9)))),
        "pell": figure(pell, people(
            dict(hands=((0.02, 0.66, -0.52), (0.02, 0.66, -0.52)), elbows=((1, -0.5, -0.2),) * 2, lean=7, head=(-12, 0, -4), feet=((-0.006, 0, 0, 0), (-0.006, 0, 0, 0))),
            dict(hands=((0.02, 0.68, -0.40), (0.02, 0.64, -0.62)), head=(-14, 14, 6)),
            dict(hands=((0.40, 0.56, 0.34), (0.16, 0.60, -0.56)), elbows=((1, -0.1, -1), (1, -0.5, -0.2)), head=(-2, 0, 7), lean=4))),
        "teague": figure(teague, [replace(one, body=Move((0, -0.065, 0)), bob=-0.075, feet=((0.030, 0.172, 0, 0), (0.030, 0.160, 0, 0)), knees=(0.35, 1, 0.8)) for one in people(
            dict(grab=((-0.150, 0.235, 0.345), (0.150, 0.225, 0.345)), elbows=((1, -0.5, 0.1),) * 2, lean=9, head=(4, 0, -7)),
            dict(grab=((-0.045, 0.240, 0.435), (0.060, 0.285, 0.455)), elbows=((1, -0.4, -0.1),) * 2, head=(-16, 10, 3), shift=0),
            dict(grab=(None, (0.150, 0.225, 0.345)), hands=((0.42, 0.56, 0.38), (0, 0, 0)), elbows=((1, 0, -1), (1, -0.5, 0.1)), lean=4, head=(7, 0, 5)))]),
        "cat": [cat_sit(), cat_sit(flick=True), cat_trot(1), cat_trot(-1), cat_sit(up=True)],
        "goose": [goose(n) for n in range(3)],
        "sheep": [sheep(n) for n in range(3)],
    }
    turning = lambda make, frames: [lambda k, n=n: make(k, n) for n in range(frames)]
    props = {make.__name__: turning(make, frames) for make, frames in ((shell, 8), (whistle, 8), (bell, 8), (tag, 8), (echo, 8), (fire, 8), (lamp, 2))}
    return models, props


# The studio

def light_up(scene):
    layer = bpy.context.view_layer
    for name in (*LIGHTS, "glow"):
        layer.lightgroups.add(name=name)
    scene.world = bpy.data.worlds.new("world")
    scene.world.use_nodes = True
    scene.world.lightgroup = "sky"
    next(n for n in scene.world.node_tree.nodes if n.type == "BACKGROUND").inputs[0].default_value = (1, 1, 1, 1)
    # A sun of pi makes white paint that faces it come out as 1.
    for name, way in (("key", (-0.62, -0.62, 0.95)), ("rim", (0.75, 0.85, 0.55))):
        sun = bpy.data.objects.new(name, bpy.data.lights.new(name, "SUN"))
        sun.data.energy = math.pi
        sun.data.angle = 0.06
        sun.rotation_mode = "QUATERNION"
        sun.rotation_quaternion = Vector(way).to_track_quat("Z", "Y")
        sun.lightgroup = name
        scene.collection.objects.link(sun)
    where = Vector((-0.65, -1.45, 0.22))
    fire = bpy.data.objects.new("fire", bpy.data.lights.new("fire", "POINT"))
    fire.location = where
    # Wide, or every nose throws a blot on its own forehead.
    fire.data.shadow_soft_size = 0.50
    # As bright as the suns on what faces it at the figure's waist.
    fire.data.energy = 4 * math.pi ** 2 * (where - Vector((0, 0, 0.6))).length ** 2
    fire.lightgroup = "fire"
    scene.collection.objects.link(fire)


def studio(cpu=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.preferences.addon_enable(module="cycles")
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type == "OPTIX"
    scene.cycles.device = "CPU" if cpu else "GPU"
    scene.cycles.samples = SAMPLES
    scene.cycles.use_adaptive_sampling = False
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 2
    scene.view_settings.view_transform = "Standard"
    scene.render.film_transparent = True
    scene.render.use_persistent_data = True
    layer = bpy.context.view_layer
    layer.use_pass_diffuse_color = True
    layer.use_pass_emit = True
    light_up(scene)
    cam = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    cam.data.sensor_width = 36
    cam.data.lens = FOCAL / CELL * 36
    cam.matrix_world = Move((0, -BACK, EYE)) @ spin(90, "X")
    scene.collection.objects.link(cam)
    scene.camera = cam
    scene.render.resolution_x = scene.render.resolution_y = CELL * SUPER
    scene.render.image_settings.media_type = "MULTI_LAYER_IMAGE"
    scene.render.image_settings.file_format = "OPEN_EXR_MULTILAYER"
    scene.render.image_settings.color_depth = "16"
    return scene


def share_glow(path):
    """Adds what shines by itself to the paint and to each light, since an object can be in only one light group."""
    file = oiio.ImageInput.open(str(path))
    parts = []
    while file.seek_subimage(len(parts), 0):
        parts.append([file.spec().copy(), file.read_image(len(parts), 0, 0, 4, oiio.FLOAT)])
    file.close()
    named = {spec.channelnames[0].split(".")[-2]: n for n, (spec, _) in enumerate(parts)}
    look = lambda name: parts[named[name]][1]
    shine, emit = look("Combined_glow"), look("Emission")
    look("Diffuse Color")[..., :3] += emit[..., :3]
    look("Combined")[..., :3] += shine[..., :3] * (len(LIGHTS) - 1)
    for light in LIGHTS:
        look(f"Combined_{light}")[..., :3] += shine[..., :3]
    del parts[named["Emission"]]
    out = oiio.ImageOutput.create(str(path))
    good = out.open(str(path), tuple(spec for spec, _ in parts))
    for n, (spec, px) in enumerate(parts):
        good = good and (n == 0 or out.open(str(path), spec, "AppendSubimage")) and out.write_image(px)
    if not (good and out.close()):
        raise SystemExit(f"cannot write {path}: {out.geterror()}")


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    cpu = "cpu" in args
    args = [a for a in args if a != "cpu"]
    shard, shards = 0, 1
    if "shard" in args:
        i = args.index("shard")
        shard, shards = int(args[i + 1]), int(args[i + 2])
        args = args[:i] + args[i + 3:]
    models, props = cast_list()
    every = [(name, n, build, name in props) for name, builds in (models | props).items() for n, build in enumerate(builds)]
    known = {name for name, *_ in every} | {f"{name}:{n}" for name, n, *_ in every}
    if set(args) - known:
        raise SystemExit(f"no such model or pose: {' '.join(sorted(set(args) - known))}. There are {' '.join(models | props)}")
    jobs = [job for job in every if not args or job[0] in args or f"{job[0]}:{job[1]}" in args]
    jobs = jobs[shard::shards]
    scene = studio(cpu)
    camera = scene.camera.data
    foot = FOCAL * EYE / BACK
    middles = {name: middle(props[name]) for name in {name for name, *_, prop in jobs if prop}}
    wrote = 0
    for name, n, build, prop in jobs:
        kit = Kit()
        build(kit)
        made = kit.finish(scene)
        if prop:
            camera.shift_y = -middles[name] / CELL
            files = [(0, OUT / "props" / f"{name}-{n:02d}.exr")]
        else:
            camera.shift_y = -(foot - (FOOT - CELL / 2)) / CELL
            files = [(view, OUT / name / f"{view}-{n:02d}.exr") for view in range(VIEWS)]
        for view, path in files:
            for obj in made:
                obj.matrix_world = spin(-45 * view)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.unlink(missing_ok=True)
            scene.render.filepath = str(path)
            bpy.ops.render.render(write_still=True)
            if not path.exists():
                raise SystemExit(f"nothing was written to {path}")
            share_glow(path)
            wrote += 1
        for obj in made:
            data = obj.data
            bpy.data.objects.remove(obj)
            bpy.data.meshes.remove(data)
        print(f"cast: {name} {n:02d}", flush=True)
    print(f"cast: shard {shard} of {shards} wrote {wrote} pictures", flush=True)


def middle(builds):
    """How far below the horizon, in pixels, the middle of a prop is over all its frames."""
    rows = []
    for build in builds:
        kit = Kit()
        build(kit)
        rows += [FOCAL * (EYE - z) / (BACK + y) for verts, _ in kit.meshes.values() for _, y, z in verts]
    return (min(rows) + max(rows)) / 2


if __name__ == "__main__":
    main()
