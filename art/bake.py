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
from scipy.ndimage import maximum_filter, minimum_filter

import plan as T
from develop import LIGHTS, develop, gamma
from develop_paint import save_paint

# Pictures' pixels to one of light. The floor's makes 6.4 to a metre.
LIGHT_STEP, SPRITE_LIGHT_STEP, FLOOR_LIGHT_STEP, FAR_LIGHT_STEP = 5, 7, 6.25, 6
# Light comes in pages of this size. The watch holds as many as its slots, and takes others in as it paints.
LIGHT_COLUMNS, LIGHT_ROWS, PAGE = 2, 4, (192, 132)
# Squares of floor to a picture, across and down: an app can have 2047 pictures, and few large ones decode sooner.
SHEET_ACROSS = 2
# Pixels of light beyond each side of a chunk's floor.
FLOOR_RIM = 2
FAR_PIECES = 8
SKY_ROWS = 48
# Metres to a cell of the height map, and to a unit of height.
STEP, UNIT = 0.25, 0.06
# Metres the camera keeps from walls.
TRUNK = 0.6
EYE_ROOM = 0.5
# How much of the sky's light gets into the darkest corner.
SHADE = 0.12
KNEE = 0.75
# As in source/Lights.mc.
FIRE_REACH = 7.0
WARMTHS = 24
OUTSIDE = 15.0
# The most things and sprites that a chunk can have: what source/Town.mc sorts by.
CHUNK_THINGS = 63
# Metres from a chunk's middle that Town.mc can write down.
PLACE_HALF = 64

rgb = lambda c: np.array([((c >> s) & 255) / 255 for s in (16, 8, 0)])
word = lambda c: int("%02X%02X%02X" % tuple(int(round(min(max(float(v), 0), 1) * 255)) for v in c), 16)


class Pages:
    """Rectangles laid out in pages, each with a rim that repeats its edge."""

    def __init__(self):
        self.free, self.count = [], 0

    def open(self):
        """Starts a page. What was free in others stays free."""
        self.free.insert(0, (self.count, 0, 0, *PAGE))
        self.count += 1

    def place(self, w, h, since=0):
        w, h = w + 2, h + 2
        fits = [f for f in self.free if f[0] >= since and f[3] >= w and f[4] >= h]
        if not fits:
            assert w <= PAGE[0] and h <= PAGE[1], (w, h)
            self.open()
            fits = [self.free[0]]
        page, x, y, wide, high = one = min(fits, key=lambda f: min(f[3] - w, f[4] - h))
        self.free.remove(one)
        if wide - w > high - h:
            self.free += [(page, x + w, y, wide - w, high), (page, x, y + h, w, high - h)]
        else:
            self.free += [(page, x + w, y, wide - w, h), (page, x, y + h, wide, high - h)]
        return page, x + 1, y + 1


def put(sheet, x, y, picture):
    h, w = picture.shape[:2]
    sheet[y - 1:y + h + 1, x - 1:x + w + 1] = np.pad(picture, ((1, 1), (1, 1), (0, 0)), mode="edge")


def same_light(world):
    """For each hour the first with the same light, whose pages do for both."""
    look = [[h[key] for key in (*LIGHTS, "air")] for h in world.hours]
    return [look.index(one) for one in look]


def brighter(lit, gain):
    """By so much, but for what is bright already: that comes ever nearer to white. The watch darkens all of it again
    wherever no fire is (source/Lights.mc)."""
    if np.max(gain) == 1:
        return lit
    out = lit * np.array(gain)
    return np.where(out < KNEE, out, KNEE + (1 - KNEE) * (1 - np.exp((KNEE - out) / (1 - KNEE))))


def light_pages(world, light, groups, folder):
    """Lays out the light, what is near together on the same page, and saves each page for each hour."""
    pages, places = Pages(), {}
    for group in groups:
        since = pages.count if len(group) > 1 or group[0].startswith("floor") else 0
        if since:
            pages.open()
        for name in sorted(group, key=lambda n: (-light[n][0].shape[0], -light[n][0].shape[1])):
            h, w = light[name][0].shape[:2]
            places[name] = (*pages.place(w - 2 * name.startswith("floor"), h - 2 * name.startswith("floor"), since), w, h)
            if name.startswith("floor"):
                page, x, y, w, h = places[name]
                places[name] = (page, x - 1, y - 1, w, h)
    sheets = []
    for k, hour in enumerate(world.hours):
        if same_light(world)[k] < k:
            sheets.append(sheets[same_light(world)[k]])
            continue
        sheet = np.zeros((pages.count, PAGE[1], PAGE[0], 3))
        for name, (page, x, y, w, h) in places.items():
            lit = sum(l * np.array(hour[kind]) for l, kind in zip(light[name], LIGHTS))
            if name == "sky":
                stops = [rgb(c) for c in hour["air"]]
                t = np.linspace(0, 2, SKY_ROWS)
                ramp = np.stack([np.interp(t, (0, 1.05, 2), [s[c] for s in stops]) for c in range(3)], -1)
                put(sheet[page], x, y, np.repeat(ramp[:, None], 4, 1))
                continue
            if name.startswith("far"):
                lit = lit + 0.05 * np.array(hour["sky"])
            else:
                lit = lit + SHADE * np.array(hour["sky"]) * np.exp(-lit.mean(-1, keepdims=True) / SHADE)
            lit = gamma(np.clip(lit, 0, 1))
            if not name.startswith("far"):
                lit = brighter(lit, hour.get("gain", 1))
            if name.startswith("floor"):
                sheet[page, y:y + h, x:x + w] = lit
            else:
                put(sheet[page], x, y, lit)
        whole = (np.clip(sheet, 0, 1) * 255).round().astype(np.uint8)
        sheets.append(whole)
        for n in range(pages.count):
            Image.fromarray(whole[n]).save(folder / f"light{k}x{n}.png", optimize=True)
    return places, pages.count, sheets


def uncover(sheets, metre, rim, left, top, x, y, halves):
    """Makes the floor under something look as it does round about. The sheets have this many pixels to a metre, and a rim."""
    rows, columns = np.indices(sheets[0].shape[:2])
    far = np.hypot(((columns - rim + 0.5) / metre + left - x) / halves[0], (top - (rows - rim + 0.5) / metre - y) / halves[1])
    around = (far >= 1) & (far < 1.6)
    if around.any():
        for sheet in sheets:
            sheet[far < 1] = np.maximum(sheet[far < 1], np.median(sheet[around], 0))


def main():
    world = T.load(sys.argv[1])
    out = T.OUT / world.name
    folder = T.ROOT / "resources" / world.name
    folder.mkdir(parents=True, exist_ok=True)
    for old in (*folder.glob("*.png"), *folder.glob("*.json")):
        old.unlink()
    things = json.loads((out / "things.json").read_text())
    jobs = json.loads((out / "faces.json").read_text())
    step = lambda name: FLOOR_LIGHT_STEP if name.startswith("floor") else SPRITE_LIGHT_STEP if name.startswith("sprite") else LIGHT_STEP
    work = [(j["name"], str(out / "raw" / f"{j['name']}.exr"), step(j["name"]), j.get("super", 3), world.hours[0], j["u"][2] == j["v"][2] == 0) for j in jobs]
    work.append(("far", str(out / "far.exr"), FAR_LIGHT_STEP, 2, world.hours[0], False))
    with ProcessPoolExecutor(12) as pool:
        done = {name: rest for name, *rest in pool.map(develop, work)}

    lands = world.lands()
    chunks = {at: dict(things=[], standing=[]) for at in lands}
    always = dict(things=[], standing=[])
    spare = round(T.FLOOR_SPARE * T.FLOOR_FINE)
    light = {name: d[2] for name, d in done.items() if name != "far"}
    for i, j in lands:
        rim = round(spare / FLOOR_LIGHT_STEP) - FLOOR_RIM
        light[f"floor{i}x{j}"] = [l[rim:-rim, rim:-rim] for l in light[f"floor{i}x{j}"]]
        for s in world.sprites:
            if s.covers:
                for at in s.at:
                    covers = [half * (at[2] if len(at) > 2 else 1) for half in s.covers]
                    uncover(light[f"floor{i}x{j}"], T.FLOOR_FINE / FLOOR_LIGHT_STEP, FLOOR_RIM, *world.corner(i, j), *at[:2], covers)
                    uncover(done[f"floor{i}x{j}"][:1], T.FLOOR_FINE, spare, *world.corner(i, j), *at[:2], covers)
    far, clear, far_light = done["far"]
    part = far_light[0].shape[1] // FAR_PIECES
    for i in range(FAR_PIECES):
        light[f"far{i}"] = [np.take(l, range(i * part - 1, (i + 1) * part + 1), 1, mode="wrap") for l in far_light]
    light["sky"] = [np.zeros((SKY_ROWS, 4, 3))] * len(LIGHTS)

    # A thing belongs to the chunk it stands in, and the parts of an arch to the one of its simple picture.
    where = {t["name"]: (t["x"], t["y"]) for t in things}
    home, own = {}, {at: [f"floor{at[0]}x{at[1]}"] for at in lands}
    common = ["sky", *[f"far{i}" for i in range(FAR_PIECES)], *[f"sprite-{s.kind}" for s in world.sprites]]
    for t in things:
        head = f"{t['name'].split('/')[0]}/{t['head']}"
        whose = t["name"].split("@")[0]
        home[t["name"]] = None if whose in world.landmarks else world.chunk(*(where[head] if t["head"] else (t["x"], t["y"])))
        (common if home[t["name"]] is None else own[home[t["name"]]]).extend(f["name"] for f in t["faces"])
    places, pages, sheets = light_pages(world, light, [common, *own.values()], folder)

    index, names = {}, []

    def paint(name, colour, alpha):
        index[name] = len(names)
        names.append(name)
        save_paint(folder / f"{name}.png", colour, alpha)
        return index[name]

    sharers, opaque = {}, {}
    for j in jobs:
        sharers.setdefault(j["paint"], []).append(j["name"])
    for kind, copies in sharers.items():
        if kind != "floor":
            assert done[copies[0]][1].max() > 0.5, f"nothing shows in {copies[0]}"
            paint(kind, np.mean([done[n][0] for n in copies], 0), done[copies[0]][1])
            opaque[kind] = done[copies[0]][1].min() > 0.99

    ground = heights(world, True)
    roomy = maximum_filter(heights(world, False), round(2 * EYE_ROOM / STEP) + 1)
    cells = round(T.CHUNK / STEP)
    holes, fine = False, 0
    overview = [None] * world.across ** 2
    for i, j in lands:
        floor, solid = (a[spare:-spare, spare:-spare] for a in done[f"floor{i}x{j}"][:2])
        holes = holes or bool(solid.min() < 0.5)

        def shrunk(a, to):
            return np.asarray(Image.fromarray((a * 255).round().astype(np.uint8)).resize((to, to), Image.Resampling.BOX)) / 255

        def cuts(side, colour, alpha, name, wanted=lambda a, b: True, across=SHEET_ACROSS):
            """The picture that each square is in: one for so many squares across and down. -1 for an empty square."""
            n = colour.shape[0] // side
            found = [-1] * (n * n)
            for top in range(0, n, across):
                for left in range(0, n, across):
                    spots = [(a, b) for b in range(top, top + across) for a in range(left, left + across)]
                    square = lambda a, b, wide: np.s_[b * side:(b + wide) * side, a * side:(a + wide) * side]
                    full = [(a, b) for a, b in spots if alpha[square(a, b, 1)].max() > 0.5]
                    if not full or not any(wanted(*at) for at in spots):
                        continue
                    whole = square(left, top, across)
                    which = paint(f"{name}{i:x}{j:x}{top:x}{left:x}", colour[whole], alpha[whole])
                    for a, b in full:
                        found[b * n + a] = which
            return found

        coarse = round(T.CHUNK * T.FLOOR_COARSE)
        whole = round(T.CHUNK * T.FLOOR_WHOLE)
        tile = round(T.FLOOR_TILE * T.FLOOR_FINE)
        x, y = world.corner(i, j)
        near = lambda a, b: walked(world, ground, x + (a + 0.5) * T.FLOOR_TILE, y - (b + 0.5) * T.FLOOR_TILE)
        # The map of the whole world lies under the middle one, and must not show past its edge.
        inner = minimum_filter(shrunk(solid, whole), 3, mode="nearest")
        page, lx, ly, *_ = places[f"floor{i}x{j}"]
        chunk = chunks[i, j]
        chunk["light"] = [page, lx + FLOOR_RIM, ly + FLOOR_RIM]
        overview[j * world.across + i] = [cuts(whole, shrunk(floor, whole), inner, "map", across=1)[0], *chunk["light"]]
        chunk["floor"] = cuts(round(T.FLOOR_PIECE * T.FLOOR_COARSE), shrunk(floor, coarse), shrunk(solid, coarse), "floor")
        chunk["tiles"] = cuts(tile, floor, solid, "stone", near)
        chunk["solid"] = [int(solid[b * tile:(b + 1) * tile, a * tile:(a + 1) * tile].min() > 0.97) for b in range(round(T.CHUNK / T.FLOOR_TILE)) for a in range(round(T.CHUNK / T.FLOOR_TILE))]
        fine += sum(t >= 0 for t in chunk["tiles"])
        cut = np.s_[j * cells:(j + 1) * cells, i * cells:(i + 1) * cells]
        for kind, heights_ in (("ground", ground), ("roomy", roomy)):
            (folder / f"{kind}{i}x{j}.json").write_text(json.dumps({kind: packed(heights_[cut])}, separators=(",", ":")))

    part = far.shape[1] // FAR_PIECES
    first_far = len(names)
    for i in range(FAR_PIECES):
        cut = np.s_[:, i * part:(i + 1) * part]
        paint(f"far{i}", far[cut], clear[cut])

    # What lies beyond the map has the colour of the sunniest three metres by the edge, for a shadow there would lie on all of it.
    i, j = world.chunk(*world.edge) if world.edge else lands[0]
    page, left, top, *_ = places[f"floor{i}x{j}"]
    across = round(T.FLOOR_FINE * 3)
    lit = round(3 * T.FLOOR_FINE / FLOOR_LIGHT_STEP)
    spots = [(left + 2 + lit * a, top + 2 + lit * b, spare + across * a, spare + across * b) for a in range(6) for b in range(6)]
    x, y, a, b = max(spots, key=lambda s: sum(sheets[hour][page, s[1]:s[1] + lit, s[0]:s[0] + lit].mean() for hour in (0, 1)))
    border = done[f"floor{i}x{j}"][0][b:b + across, a:a + across].mean((0, 1))
    grounds = [word(sheet[page, y:y + lit, x:x + lit].mean((0, 1)) / 255 * border) for sheet in sheets]
    r = lambda v, n=3: [round(float(c), n) for c in v]
    for t in things:
        chunk = always if home[t["name"]] is None else chunks[home[t["name"]]]
        reach = max(math.dist((t["x"], t["y"]), [f["o"][k] + f["u"][k] * a + f["v"][k] * b for k in (0, 1)]) for f in t["faces"] for a in (0, 1) for b in (0, 1))
        faces = [[index[f["paint"]], f["columns"], f["cell"], f["high"], int(f["both"]) + 2 * int(opaque[f["paint"]]), *places[f["name"]], *r(f["o"]), *r(f["u"]), *r(f["v"]), farthest(f)] for f in t["faces"]]
        chunk["things"].append([round(t["x"], 3), round(t["y"], 3), round(reach, 3), faces, f"{t['name'].split('/')[0]}/{t['head']}" if t["head"] else "", t["name"]])
    for chunk in (always, *chunks.values()):
        order = [t[5] for t in chunk["things"]]
        chunk["things"] = [[*t[:4], order.index(t[4]) if t[4] else -1, world.group(t[5].split("@")[0], t[0], t[1])] for t in chunk["things"]]
    kinds = []
    for k, s in enumerate(world.sprites):
        name = f"sprite-{s.kind}"
        hours = sum(1 << h for h in s.hours)
        kinds.append([index[name], round(s.wide * s.px), round(s.tall * s.px), s.wide, s.tall, *places[name], s.foot, s.until, *s.glow, hours, int(not s.at), *([s.view, s.within] if s.of else [])])
        for at in s.at:
            x, y, scale, z = (*at, *(1, 0)[len(at) - 2:])
            chunk = always if s.kind in world.landmarks else chunks[world.chunk(x, y)]
            chunk["standing"].append([k, round(x, 3), round(y, 3), scale, z, world.group(s.kind, x, y)])
    order = [s.kind for s in world.sprites]
    # What stands in for a building is always held, so that far places show before their chunks are there.
    for n, g in enumerate(world.groups):
        views = [g.stand_in] if isinstance(g.stand_in, str) else g.stand_in
        chunk = always if isinstance(g.stand_in, str) or set(g.kinds) & set(world.landmarks) else chunks[world.chunk(g.x, g.y)]
        chunk["standing"] += [[order.index(view), g.x, g.y, 1, 0, -n - 1] for view in views]
    fires = [[x, y, round((up[1] if len(up) > 1 else 0) + s.glow[0], 2), min(s.glow[1] / 1.7, 1)] for s in world.sprites if s.glow[1] > 0 for x, y, *up in s.at] if any("gain" in h for h in world.hours) else []
    for at, chunk in [(None, always), *chunks.items()]:
        many = len(chunk["things"]) + len(chunk["standing"])
        assert many <= CHUNK_THINGS, f"{many} things in chunk {at}"
        x, y = (0, 0) if at is None else (world.corner(*at)[0] + T.CHUNK / 2, world.corner(*at)[1] - T.CHUNK / 2)
        reaches = [math.dist((x, y), t[:2]) + t[2] for t in chunk["things"]] + [math.dist((x, y), t[1:3]) + kinds[t[0]][3] * t[3] for t in chunk["standing"]]
        chunk["at"] = [x, y, round(max(reaches, default=0), 2)]
        spots = [t[:2] for t in chunk["things"]] + [t[1:3] for t in chunk["standing"]]
        assert all(abs(a - x) < PLACE_HALF and abs(b - y) < PLACE_HALF for a, b in spots), f"chunk {at} reaches too far"
        if fires:
            chunk["warm"] = [warmth(fires, f) for t in chunk["things"] for f in t[3]] + [warmth_round(fires, t, kinds[t[0]]) for t in chunk["standing"]]
        (folder / f"chunk{'s' if at is None else f'{at[0]}x{at[1]}'}.json").write_text(json.dumps(chunk, separators=(",", ":")))
    book = dict(
        sprites=kinds, groups=[[g.x, g.y, g.until] for g in world.groups], holes=holes, overview=overview, half=world.half, away=world.away, far=first_far, farLight=[places[f"far{i}"] for i in range(FAR_PIECES)], sky=places["sky"], border=grounds,
        tint=[word(np.array(h["hero"]) / 255) for h in world.hours], lamps=[h["lamps"] for h in world.hours], air=[h["air"][2] for h in world.hours])
    if fires:
        book["gain"] = [h.get("gain", (1, 1, 1)) for h in world.hours]
        book["fires"] = fires
    (folder / "world.json").write_text(json.dumps(book, separators=(",", ":")))
    write_resources(world, names, lands, pages, folder)
    write_shared()
    print(world.name, len(lands), "chunks,", len(names), "paints,", fine, "fine tiles,", pages, "pages of light")


def warmed(fires, off):
    """How much the nearest fire lights something, and which way it flickers, packed as Lights.near packs it. `off` says how far that is from a fire."""
    strength, which = max((1 - off(fire) / (FIRE_REACH * fire[3]), -k) for k, fire in enumerate(fires))
    return (int(strength * strength * 1.25 * WARMTHS) if strength > 0 else 0) << 3 | (-which % 8 if strength > 0 else 0)


def warmth(fires, face):
    o, u, v = (np.array(face[k:k + 3]) for k in (10, 13, 16))
    if abs(u[2]) + abs(v[0]) + abs(v[1]) >= 0.001:
        middle = o + (u + v) / 2
        return warmed(fires, lambda fire: math.dist(middle, fire[:3]))

    def off(fire):
        dx, dy = fire[0] - o[0], fire[1] - o[1]
        if not face[4] % 2 and u[0] * dy - u[1] * dx > 0:
            return math.inf
        part = min(max((dx * u[0] + dy * u[1]) / (u[0] ** 2 + u[1] ** 2), 0), 1)
        return math.hypot(dx - u[0] * part, dy - u[1] * part, max(abs(fire[2] - (o[2] + v[2] / 2)) - abs(v[2]) / 2, 0))
    return warmed(fires, off)


def warmth_round(fires, at, kind):
    middle = (at[1], at[2], at[4] + kind[4] * at[3] / 2)
    return warmed(fires, lambda fire: math.dist(middle, fire[:3]))


def walked(world, ground, x, y):
    """Whether the camera can stand near enough to a tile to see it finely."""
    a, b = (x + world.half) / STEP, (world.half - y) / STEP
    cells = ground[max(int(b - 5), 0):int(b + 5), max(int(a - 5), 0):int(a + 5)]
    return cells.min() < 0.3 and any(math.dist((x, y), (gx, gy)) < r + 3.5 for gx, gy, r in world.fine or world.grounds)


def packed(ground):
    return base64.b64encode((ground / UNIT).round().clip(0, 255).astype(np.uint8).tobytes()).decode()


def heights(world, solid):
    """How high one stands at every place, by row from the north. The camera passes through posts, but not trunks, and over the edge."""
    n = round(2 * world.half / STEP)
    at = -world.half + (np.arange(n) + 0.5) * STEP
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
        edge = np.maximum(abs(x), abs(y)) > world.half - 0.8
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


def write_resources(world, names, lands, pages, folder):
    title = world.name.capitalize()
    lines = [f'    <bitmap id="{title}{k:03d}" filename="{name}.png" automaticPalette="true" dithering="none"/>' for k, name in enumerate(names)]
    lights = [f"light{k}x{i}" for k in same_light(world) for i in range(pages)]
    lines += [f'    <bitmap id="{title}{name.capitalize()}" filename="{name}.png" automaticPalette="false" dithering="none" packingFormat="png"/>' for name in dict.fromkeys(lights)]
    books = ["chunks", *[f"{kind}{i}x{j}" for i, j in lands for kind in ("chunk", "ground", "roomy")]]
    data = [f'    <jsonData id="{title}{b.capitalize()}" filename="{b}.json"/>' for b in books]
    (folder / "world.xml").write_text("<resources>\n<drawables>\n" + "\n".join(lines) + f'\n</drawables>\n    <jsonData id="{title}" filename="world.json"/>\n' + "\n".join(data) + "\n</resources>\n")
    table = lambda ids: ",".join((chr(10) + "    " if k and k % 8 == 0 else " " if k else "") + i for k, i in enumerate(ids))
    every = [(i, j) for j in range(world.across) for i in range(world.across)]
    squares = lambda *kinds: table([f"Rez.JsonData.{title}{kind}{i}x{j}" if (i, j) in lands else "null" for kind in kinds for i, j in every])
    source = T.ROOT / "source" / "baked"
    source.mkdir(parents=True, exist_ok=True)
    (source / f"{title}.mc").write_text(f"""// Written by art/bake.py.
import Toybox.Lang;

function {world.name}Paints() as Array<ResourceId> {{
    return [
    {table([f"Rez.Drawables.{title}{k:03d}" for k in range(len(names))])}
    ] as Array<ResourceId>;
}}

function {world.name}Lights() as Array<ResourceId> {{
    return [
    {table([f"Rez.Drawables.{title}{n.capitalize()}" for n in lights])}
    ] as Array<ResourceId>;
}}

// By row from the north. The chunks without floor are null.
function {world.name}Chunks() as Array<ResourceId?> {{
    return [
    {squares("Chunk")}
    ] as Array<ResourceId?>;
}}

// The heights to stand at, and then those for the camera.
function {world.name}Grounds() as Array<ResourceId?> {{
    return [
    {squares("Ground", "Roomy")}
    ] as Array<ResourceId?>;
}}
""")


def write_shared():
    numbers = lambda v: json.dumps([round(float(n), 4) for n in v])
    near, far = T.plan_scales()
    (T.ROOT / "source" / "baked" / "Shared.mc").write_text(f"""// Written by art/bake.py.
import Toybox.Lang;

const FOCAL = {T.FOCAL}.0;
const HORIZON = {T.HORIZON}.0;
const LIGHT_COLUMNS = {LIGHT_COLUMNS};
const LIGHT_SLOTS = {LIGHT_ROWS * LIGHT_COLUMNS};
const PAGE_WIDE = {PAGE[0]};
const PAGE_HIGH = {PAGE[1]};
const SKY_ROWS = {SKY_ROWS};
const CHUNK_METRES = {T.CHUNK};
// Pixels to a metre of the floor's light, and of its maps.
const FLOOR_LIGHT = {T.FLOOR_FINE / FLOOR_LIGHT_STEP};
const FLOOR_FINE = {T.FLOOR_FINE}.0;
const FLOOR_COARSE = {T.FLOOR_COARSE}.0;
const FLOOR_WHOLE = {T.FLOOR_WHOLE};
const TILE_METRES = {T.FLOOR_TILE};
const TILE_PIXELS = {round(T.FLOOR_TILE * T.FLOOR_FINE)};
const TILES_ACROSS = {round(T.CHUNK / T.FLOOR_TILE)};
const PIECE_METRES = {T.FLOOR_PIECE};
const PIECE_PIXELS = {round(T.FLOOR_PIECE * T.FLOOR_COARSE)};
const PIECES_ACROSS = {round(T.CHUNK / T.FLOOR_PIECE)};
const WHOLE_PIXELS = {round(T.CHUNK * T.FLOOR_WHOLE)};
const SHEET_ACROSS = {SHEET_ACROSS};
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
const GROUND_ACROSS = {round(T.CHUNK / STEP)};
const FAR_PIECES = {FAR_PIECES};
const FAR_FOCAL = {T.FAR_FOCAL:.3f};
const FAR_WIDE = {T.FAR_AROUND};
const FAR_HIGH = {T.FAR_ABOVE + T.FAR_BELOW};
const FAR_ABOVE = {T.FAR_ABOVE};
""")


if __name__ == "__main__":
    main()
