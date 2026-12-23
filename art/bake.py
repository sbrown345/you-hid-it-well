# /// script
# dependencies = ["numpy", "scipy", "openexr", "pillow"]
# ///
"""Turns a world's pictures into the watch's resources: the paint of every face, and one small sheet of light for each hour.

uv run art/bake.py WORLD
"""
import base64
import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image
from scipy.ndimage import maximum_filter

import plan as T
from develop import LIGHTS, develop, gamma
from develop_paint import save_paint

LIGHT_STEP, SPRITE_LIGHT_STEP, FLOOR_LIGHT_STEP, FAR_LIGHT_STEP = 5, 7, 6.4, 6
SHEET = 384
# The light comes in cuts of this size, so that no frame has to decode much.
LIGHT_COLUMNS, LIGHT_ROWS, LIGHT_CUT = 2, 4, (192, 132)
FLOOR_PIECES = 8
FAR_PIECES = 8
SKY_ROWS = 48
# Metres to a cell of the height map, and to a unit of height.
STEP, UNIT = 0.25, 0.06
# Metres the camera keeps from walls.
TRUNK = 0.6
EYE_ROOM = 0.5
# How much of the sky's light gets into the darkest corner.
SHADE = 0.12
OUTSIDE = 15.0

rgb = lambda c: np.array([((c >> s) & 255) / 255 for s in (16, 8, 0)])
word = lambda c: int("%02X%02X%02X" % tuple(int(round(min(max(float(v), 0), 1) * 255)) for v in c), 16)


class Packer:
    """Rectangles in rows, tallest first, each with a rim that repeats its edge."""

    def __init__(self, wide):
        self.wide, self.x, self.y, self.row = wide, 0, 0, 0

    def place(self, w, h):
        w, h = w + 2, h + 2
        if self.x + w > self.wide:
            self.x, self.y, self.row = 0, self.y + self.row, 0
        at = self.x + 1, self.y + 1
        self.x += w
        self.row = max(self.row, h)
        return at


def put(sheet, x, y, picture):
    h, w = picture.shape[:2]
    sheet[y - 1:y + h + 1, x - 1:x + w + 1] = np.pad(picture, ((1, 1), (1, 1), (0, 0)), mode="edge")


def light_sheets(world, done, folder):
    pack = Packer(SHEET)
    places = {}
    for name in sorted(done, key=lambda n: (-done[n][2][0].shape[0], -done[n][2][0].shape[1])):
        h, w = done[name][2][0].shape[:2]
        places[name] = (*pack.place(w, h), w, h)
    sky = pack.place(4, SKY_ROWS)
    high = pack.y + pack.row
    assert high <= LIGHT_ROWS * LIGHT_CUT[1], f"the light sheet needs {high} rows"
    sheets = []
    for k, hour in enumerate(world.hours):
        sheet = np.zeros((LIGHT_ROWS * LIGHT_CUT[1], SHEET, 3))
        for name, (x, y, w, h) in places.items():
            lit = sum(l * np.array(hour[light]) for l, light in zip(done[name][2], LIGHTS))
            if name == "far":
                lit = lit + 0.05 * np.array(hour["sky"])
            else:
                lit = lit + SHADE * np.array(hour["sky"]) * np.exp(-lit.mean(-1, keepdims=True) / SHADE)
            put(sheet, x, y, gamma(np.clip(lit, 0, 1)))
        stops = [rgb(c) for c in hour["air"]]
        t = np.linspace(0, 2, SKY_ROWS)
        ramp = np.stack([np.interp(t, (0, 1.05, 2), [s[c] for s in stops]) for c in range(3)], -1)
        put(sheet, *sky, np.repeat(ramp[:, None], 4, 1))
        whole = (np.clip(sheet, 0, 1) * 255).round().astype(np.uint8)
        sheets.append(whole)
        for j in range(LIGHT_ROWS):
            for i in range(LIGHT_COLUMNS):
                w, h = LIGHT_CUT
                Image.fromarray(whole[j * h:(j + 1) * h, i * w:(i + 1) * w]).save(folder / f"light{k}x{j * LIGHT_COLUMNS + i}.png", optimize=True)
    return places, sky, high, sheets


def main():
    world = T.load(sys.argv[1])
    out = T.OUT / world.name
    folder = T.ROOT / "resources" / world.name
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.glob("*.png"):
        old.unlink()
    things = json.loads((out / "things.json").read_text())
    jobs = json.loads((out / "faces.json").read_text())
    step = lambda name: FLOOR_LIGHT_STEP if name == "floor" else SPRITE_LIGHT_STEP if name.startswith("sprite") else LIGHT_STEP
    work = [(j["name"], str(out / "raw" / f"{j['name']}.exr"), step(j["name"]), j.get("super", 3), world.hours[0]) for j in jobs]
    work.append(("far", str(out / "far.exr"), FAR_LIGHT_STEP, 2, world.hours[0]))
    with ProcessPoolExecutor(12) as pool:
        done = {name: rest for name, *rest in pool.map(develop, work)}
    places, sky, high, sheets = light_sheets(world, done, folder)

    index, names = {}, []

    def paint(name, colour, alpha):
        index[name] = len(names)
        names.append(name)
        save_paint(folder / f"{name}.png", colour, alpha)

    sharers = {}
    for j in jobs:
        sharers.setdefault(j["paint"], []).append(j["name"])
    for kind, own in sharers.items():
        if kind != "floor":
            paint(kind, np.mean([done[n][0] for n in own], 0), done[own[0]][1])
    floor, solid, _ = done["floor"]
    coarse = round(2 * T.FLOOR * T.FLOOR_COARSE)
    size = lambda a: np.asarray(Image.fromarray((a * 255).round().astype(np.uint8)).resize((coarse, coarse), Image.Resampling.BOX)) / 255
    small, small_solid = size(floor), size(solid)
    side = coarse // FLOOR_PIECES
    first_floor = len(names)
    for j in range(FLOOR_PIECES):
        for i in range(FLOOR_PIECES):
            cut = np.s_[j * side:(j + 1) * side, i * side:(i + 1) * side]
            paint(f"floor{j}{i}", small[cut], small_solid[cut])
    ground = heights(world, True)
    roomy = maximum_filter(heights(world, False), round(2 * EYE_ROOM / STEP) + 1)
    tile = round(T.FLOOR_TILE * T.FLOOR_FINE)
    across = round(2 * T.FLOOR / T.FLOOR_TILE)
    tiles, whole = [], []
    for j in range(across):
        for i in range(across):
            cut = np.s_[j * tile:(j + 1) * tile, i * tile:(i + 1) * tile]
            near = walked(world, ground, i, j) and solid[cut].max() > 0.5
            tiles.append(len(names) if near else -1)
            whole.append(int(solid[cut].min() > 0.97))
            if near:
                paint(f"stone{j:02d}{i:02d}", floor[cut], solid[cut])
    far, clear, _ = done["far"]
    part = far.shape[1] // FAR_PIECES
    first_far = len(names)
    for i in range(FAR_PIECES):
        cut = np.s_[:, i * part:(i + 1) * part]
        paint(f"far{i}", far[cut], clear[cut])

    x, y, w, h = places["floor"]
    border = floor[:120, :120].mean((0, 1))
    grounds = [word(sheet[y + 2:y + 22, x + 2:x + 22].mean((0, 1)) / 255 * border) for sheet in sheets]
    r = lambda v, n=3: [round(float(c), n) for c in v]
    listed = []
    for t in things:
        reach = max(math.dist((t["x"], t["y"]), [f["o"][k] + f["u"][k] * a + f["v"][k] * b for k in (0, 1)]) for f in t["faces"] for a in (0, 1) for b in (0, 1))
        faces = [[index[f["paint"]], f["columns"], f["cell"], f["high"], int(f["both"]), *places[f["name"]], *r(f["o"]), *r(f["u"]), *r(f["v"]), farthest(f)] for f in t["faces"]]
        whose = f"{t['name'].split('/')[0]}/{t['head']}"
        head = next((k for k, other in enumerate(things) if t["head"] and other["name"] == whose), -1)
        listed.append([round(t["x"], 3), round(t["y"], 3), round(reach, 3), faces, head])
    kinds, standing = [], []
    for k, s in enumerate(world.sprites):
        name = f"sprite-{s.kind}"
        hours = sum(1 << h for h in s.hours)
        kinds.append([index[name], round(s.wide * s.px), round(s.tall * s.px), s.wide, s.tall, *places[name], s.foot, s.until, *s.glow, hours])
        for at in s.at:
            x, y, scale, z = (*at, *(1, 0)[len(at) - 2:])
            standing.append([k, round(x, 3), round(y, 3), scale, z])
    book = dict(
        things=listed, sprites=kinds, standing=standing, tiles=tiles, ground=packed(ground), roomy=packed(roomy), holes=bool(solid.min() < 0.5), solid=whole,
        floor=first_floor, far=first_far, floorLight=places["floor"], farLight=places["far"], sky=sky, border=grounds, tint=[word(np.array(h["hero"]) / 255) for h in world.hours],
        lamps=[h["lamps"] for h in world.hours], air=[h["air"][2] for h in world.hours])
    (folder / "world.json").write_text(json.dumps(book, separators=(",", ":")))
    write_resources(world, names, folder)
    write_shared()
    print(world.name, len(names), "paints,", sum(Image.open(folder / f"{n}.png").size[0] * Image.open(folder / f"{n}.png").size[1] for n in names), "pixels,", sum(t >= 0 for t in tiles), "fine tiles, light sheet", high, "rows")


def walked(world, ground, i, j):
    """Whether the camera can stand near enough to a tile to see it finely."""
    x, y = -T.FLOOR + (i + 0.5) * T.FLOOR_TILE, T.FLOOR - (j + 0.5) * T.FLOOR_TILE
    cells = ground[max(int((T.FLOOR - y - 1.25) / STEP), 0):int((T.FLOOR - y + 1.25) / STEP), max(int((x + T.FLOOR - 1.25) / STEP), 0):int((x + T.FLOOR + 1.25) / STEP)]
    return cells.min() < 0.3 and any(math.dist((x, y), (gx, gy)) < r + 3.5 for gx, gy, r in world.grounds)


def packed(ground):
    return base64.b64encode((ground / UNIT).round().clip(0, 255).astype(np.uint8).tobytes()).decode()


def heights(world, solid):
    """How high one stands at every place, by row from the north. The camera passes through posts, but not trunks, and over the edge."""
    n = round(2 * T.FLOOR / STEP)
    at = -T.FLOOR + (np.arange(n) + 0.5) * STEP
    x, y = np.meshgrid(at, -at)
    out = np.zeros((n, n))
    for px, py, turn, w, d, h, *fall in [s for p in world.pieces for s in p.solids()]:
        c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        u, v = (x - px) * c + (y - py) * s, (y - py) * c - (x - px) * s
        top = h - abs(u) * fall[0] if fall else h
        out = np.where((abs(u) < w / 2 + 0.12) & (abs(v) < d / 2 + 0.12), np.maximum(out, top), out)
    for s in world.sprites:
        radius, high = s.solid
        for a in s.at if radius and (solid or radius >= TRUNK) else ():
            px, py, scale, z = (*a, *(1, 0)[len(a) - 2:])
            out = np.where(np.hypot(x - px, y - py) < radius * scale + 0.12, np.maximum(out, high * scale + z), out)
    if solid:
        edge = np.maximum(abs(x), abs(y)) > T.FLOOR - 0.8
        if world.outside:
            edge |= np.vectorize(world.outside)(x, y)
        out = np.where(edge, OUTSIDE, out)
    return np.minimum(out, OUTSIDE)


def farthest(face):
    """Metres beyond which a face is left out, or if negative within which."""
    if face["until"]:
        return face["until"]
    size = math.sqrt(math.dist(face["u"], (0, 0, 0)) * math.dist(face["v"], (0, 0, 0)))
    return round(min(T.FOCAL * size / 22, 99))


def write_resources(world, names, folder):
    title = world.name.capitalize()
    lines = [f'    <bitmap id="{title}{k:03d}" filename="{name}.png" automaticPalette="true" dithering="none"/>' for k, name in enumerate(names)]
    lights = [f"light{k}x{i}" for k in range(len(world.hours)) for i in range(LIGHT_ROWS * LIGHT_COLUMNS)]
    lines += [f'    <bitmap id="{title}{name.capitalize()}" filename="{name}.png" automaticPalette="false" dithering="none" packingFormat="png"/>' for name in lights]
    (folder / "world.xml").write_text("<resources>\n<drawables>\n" + "\n".join(lines) + f'\n</drawables>\n    <jsonData id="{title}" filename="world.json"/>\n</resources>\n')
    table = lambda ids: ",".join((chr(10) + "    " if k and k % 8 == 0 else " " if k else "") + f"Rez.Drawables.{title}{i}" for k, i in enumerate(ids))
    source = T.ROOT / "source" / "baked"
    source.mkdir(parents=True, exist_ok=True)
    (source / f"{title}.mc").write_text(f"""// Written by art/bake.py.
import Toybox.Lang;

function {world.name}Paints() as Array<ResourceId> {{
    return [
    {table([f"{k:03d}" for k in range(len(names))])}
    ] as Array<ResourceId>;
}}

function {world.name}Lights() as Array<ResourceId> {{
    return [
    {table([n.capitalize() for n in lights])}
    ] as Array<ResourceId>;
}}
""")


def write_shared():
    numbers = lambda v: json.dumps([round(float(n), 4) for n in v])
    near, far = T.plan_scales()
    (T.ROOT / "source" / "baked" / "Shared.mc").write_text(f"""// Written by art/bake.py.
import Toybox.Lang;

const FOCAL = {T.FOCAL}.0;
const HORIZON = {T.HORIZON}.0;
const LIGHT_WIDE = {SHEET};
const LIGHT_HIGH = {LIGHT_ROWS * LIGHT_CUT[1]};
const LIGHT_CUTS = {LIGHT_ROWS * LIGHT_COLUMNS};
const LIGHT_COLUMNS = {LIGHT_COLUMNS};
const LIGHT_CUT_WIDE = {LIGHT_CUT[0]};
const LIGHT_CUT_HIGH = {LIGHT_CUT[1]};
const SKY_ROWS = {SKY_ROWS};
const FLOOR_PIECES = {FLOOR_PIECES};
const FLOOR_SIDE = {round(2 * T.FLOOR * T.FLOOR_COARSE) // FLOOR_PIECES};
const FLOOR_HALF = {T.FLOOR};
const FLOOR_COARSE = {T.FLOOR_COARSE}.0;
const FLOOR_FINE = {T.FLOOR_FINE}.0;
const TILE_METRES = {T.FLOOR_TILE};
const TILE_PIXELS = {round(T.FLOOR_TILE * T.FLOOR_FINE)};
const TILES_ACROSS = {round(2 * T.FLOOR / T.FLOOR_TILE)};
const PLAN_WIDE = {T.PLAN_WIDE};
const NEAR_ROWS = {T.NEAR_ROWS};
const FAR_ROWS = {T.FAR_ROWS};
const PLAN_NEAREST = {T.PLAN_NEAREST};
const PLAN_MIDDLE = {T.PLAN_MIDDLE};
const PLAN_FARTHEST = {T.PLAN_FARTHEST};
// The edges of the floor's strips, in camera heights from the camera.
const NEAR_STRIPS = {numbers(T.strips(T.PLAN_NEAREST, T.PLAN_MIDDLE))} as Array<Float>;
const FAR_STRIPS = {numbers(T.strips(T.PLAN_MIDDLE, T.PLAN_FARTHEST))} as Array<Float>;
// Pixels of the floor's buffer to a camera height, across and along.
const NEAR_SCALE = {numbers(near)} as Array<Float>;
const FAR_SCALE = {numbers(far)} as Array<Float>;
const GROUND_STEP = {STEP};
const GROUND_UNIT = {UNIT};
const GROUND_ACROSS = {round(2 * T.FLOOR / STEP)};
const FAR_PIECES = {FAR_PIECES};
const FAR_FOCAL = {T.FAR_FOCAL:.3f};
const FAR_WIDE = {T.FAR_AROUND};
const FAR_HIGH = {T.FAR_ABOVE + T.FAR_BELOW};
const FAR_ABOVE = {T.FAR_ABOVE};
const FAR_AWAY = {T.FAR_AWAY};
""")


if __name__ == "__main__":
    main()
