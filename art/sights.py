# /// script
# dependencies = ["numpy", "pillow", "numba"]
# ///
"""Works out what is seen from every spot of a world, in the order to paint it, so that the watch needn't search for it.

uv run art/sights.py WORLD

Run it after art/bake.py, whose resources/WORLD it reads. All round many places in every cell it paints the world into
small pictures. A face is on a cell's list if it shows in any of them. The order starts as farthest first, and changes
wherever painting in that order puts something on top that ought to be behind.
"""
import json
import math
import sys

import numpy as np
from numba import njit, prange
from PIL import Image

import plan as T

# Metres to a cell, and cells to a side of the block that is loaded at once.
CELL, BLOCK = 2.5, 2
HEADINGS = 16
# One of the four pictures round a spot. Its pixels are two of the watch's wide.
SIDE, ABOVE, BELOW = 320, 100, 140
FOCAL = SIDE / 2
NEAR = 0.3
BINS = 64
# Half of what the watch sees, half a heading, and a little to spare, in bins.
WINDOW = round((36.1 + 180 / HEADINGS + 2) / 360 * BINS)
# Less than this many pixels, four times as many on the watch, is nothing.
LEAST = 4
# The upward part of a normal from which on somebody can stand on a face.
LEVEL = 0.6
# A thing this narrow may be left out by the watch when it is this near, so it hides nothing.
POST_WIDE, POST_NEAR = 2.8, 4.6
# Heights of the camera for each list of a cell: on the ground, in a leap or on a wall, and flying. A list serves up to
# its last height, which source/Sights.mc knows too.
HEIGHTS = ((1.1, 1.7, 2.4), (3.0, 4.2, 5.5), (6.6, 9.0, 11.9))
# The camera can be this far from where the hero can stand.
REACH = 4.2
# As in source/Town.mc: within this many metres of a face the watch may want its large picture, or load a group's faces.
LARGE_REACH, GROUP_SLACK, GROUP_AHEAD = 9.0, 1.5, 7.0
ALPHA = 64
ROUNDS = 4


def load(name):
    """Every face and sprite as a rectangle: which chunk's and which of its own it is, and when it shows."""
    folder = T.ROOT / "resources" / name
    book = json.loads((folder / "world.json").read_text())
    across = round(2 * book["half"] / T.CHUNK)
    files = [line.split('filename="')[1].split('"')[0] for line in (folder / "world.xml").read_text().splitlines() if "<bitmap" in line]
    alphas, faces = {}, []

    def alpha(paint):
        if paint not in alphas:
            im = Image.open(folder / files[paint]).convert("RGBA").getchannel("A").resize((ALPHA, ALPHA), Image.Resampling.BOX)
            alphas[paint] = (len(alphas), np.asarray(im) > 127)
        return alphas[paint][0]

    chunks = ["chunks", *[f"chunk{i}x{j}" for j in range(across) for i in range(across)]]
    for c, file in enumerate(chunks):
        if not (folder / f"{file}.json").exists():
            continue
        chunk, n = json.loads((folder / f"{file}.json").read_text()), 0
        for t in chunk["things"]:
            for f in t[3]:
                assert f[19] > 0, "a list can't tell yet which of a thing's pictures shows"
                u, v = f[13:16], f[16:19]
                plane = np.array([u[2] * v[1] - u[1] * v[2], u[0] * v[2] - u[2] * v[0], u[1] * v[0] - u[0] * v[1]])
                plane /= np.linalg.norm(plane)
                faces.append(dict(ref=(c, n), o=f[10:13], u=u, v=v, plane=[*plane, plane @ np.array(f[10:13])], both=f[4] % 2, sprite=0, until=f[19], at=t[:3], group=t[5], alpha=alpha(f[0]), wide=math.hypot(u[0], u[1]), view=[]))
                n += 1
        for k, x, y, scale, z, group in chunk["standing"]:
            s = book["sprites"][k]
            wide, tall, until = s[3] * scale, s[4] * scale, s[11]
            if not s[15] and s[3] < 2 * s[4]:
                until = min(until, int(s[4] * (20 if s[13] > 0 else 16)))
            faces.append(dict(ref=(c, n), o=[x, y, z + tall], u=[wide, 0, 0], v=[0, 0, -tall], plane=[0, 0, 0, 0], both=1, sprite=1, until=until if z < 2 else 99, at=[x, y, 0], group=group, alpha=alpha(s[0]), wide=wide, view=s[16:18]))
            n += 1
        assert n <= 128 and c < 32, (file, n)
    return book, across, faces, np.stack([a for _, a in sorted(alphas.values(), key=lambda a: a[0])])


@njit(cache=True)
def paint(o, u, v, sprite, alpha, masks, which, some, eye, by_order, ids, depth):
    """The four pictures round a spot: what is in front at each pixel, or with `by_order` what was painted last."""
    ids[:] = -1
    depth[:] = 1e9
    xs, ys = np.empty(8), np.empty(8)
    ca, ch, cz = np.empty(4), np.empty(4), np.empty(4)
    for k in range(which.shape[0]):
        f = which[k]
        if not some[k]:
            continue
        dx, dy, dz = o[f, 0] - eye[0], o[f, 1] - eye[1], o[f, 2] - eye[2]
        ux, uy, uz = u[f, 0], u[f, 1], u[f, 2]
        if sprite[f]:
            far = math.hypot(dx, dy)
            if far < 0.6:
                continue
            half = ux / 2
            ux, uy, uz = dy / far * 2 * half, -dx / far * 2 * half, 0.0
            dx -= ux / 2
            dy -= uy / 2
        vx, vy, vz = v[f, 0], v[f, 1], v[f, 2]
        mask = masks[alpha[f]]
        for side in range(4):
            s, c = (0.0, 1.0, 0.0, -1.0)[side], (1.0, 0.0, -1.0, 0.0)[side]
            oa, oh, ua, uh, va, vh = dx * c - dy * s, dx * s + dy * c, ux * c - uy * s, ux * s + uy * c, vx * c - vy * s, vx * s + vy * c
            for n in range(4):
                p, q = 1.0 if n in (1, 2) else 0.0, 1.0 if n > 1 else 0.0
                ca[n], ch[n], cz[n] = oa + p * ua + q * va, oh + p * uh + q * vh, dz + p * uz + q * vz
            m = 0
            for n in range(4):
                q = (n + 1) % 4
                if ch[n] >= NEAR:
                    xs[m], ys[m] = SIDE / 2 + ca[n] / ch[n] * FOCAL, ABOVE - cz[n] / ch[n] * FOCAL
                    m += 1
                if (ch[n] >= NEAR) != (ch[q] >= NEAR):
                    t = (NEAR - ch[n]) / (ch[q] - ch[n])
                    xs[m], ys[m] = SIDE / 2 + (ca[n] + (ca[q] - ca[n]) * t) / NEAR * FOCAL, ABOVE - (cz[n] + (cz[q] - cz[n]) * t) / NEAR * FOCAL
                    m += 1
            if m < 3:
                continue
            left, right = max(0.0, math.floor(xs[:m].min())), min(SIDE - 1.0, math.ceil(xs[:m].max()))
            top, low = max(0.0, math.floor(ys[:m].min())), min(ABOVE + BELOW - 1.0, math.ceil(ys[:m].max()))
            nx, ny, nz = uh * vz - uz * vh, uz * va - ua * vz, ua * vh - uh * va
            over = oa * nx + oh * ny + dz * nz
            uu, vv, uv = ua * ua + uh * uh + uz * uz, va * va + vh * vh + vz * vz, ua * va + uh * vh + uz * vz
            det = uu * vv - uv * uv
            for y in range(int(top), int(low) + 1):
                rz = (ABOVE - y - 0.5) / FOCAL
                for x in range(int(left), int(right) + 1):
                    ra = (x + 0.5 - SIDE / 2) / FOCAL
                    down = ra * nx + ny + rz * nz
                    if down == 0:
                        continue
                    t = over / down
                    if t < NEAR or (not by_order and t >= depth[side, y, x]):
                        continue
                    pa, ph, pz = ra * t - oa, t - oh, rz * t - dz
                    pu, pv = pa * ua + ph * uh + pz * uz, pa * va + ph * vh + pz * vz
                    p, q = (pu * vv - pv * uv) / det, (pv * uu - pu * uv) / det
                    if 0 <= p < 1 and 0 <= q < 1 and mask[int(q * ALPHA), int(p * ALPHA)]:
                        depth[side, y, x] = t
                        ids[side, y, x] = k


@njit(cache=True)
def shows(eye, f, plane, both, until, at, group, groups):
    """Whether the watch may draw a face from here: 0 for no, 1 for perhaps, 2 for sure."""
    if math.hypot(at[f, 0] - eye[0], at[f, 1] - eye[1]) - at[f, 2] > until[f]:
        return 0
    if not both[f] and plane[f, 0] * eye[0] + plane[f, 1] * eye[1] + plane[f, 2] * eye[2] < plane[f, 3]:
        return 0
    g = group[f]
    if g == 0:
        return 2
    near = math.hypot(groups[abs(g) - 1, 0] - eye[0], groups[abs(g) - 1, 1] - eye[1]) - groups[abs(g) - 1, 2]
    if g > 0:
        return 0 if near > GROUP_AHEAD else 2 if near < -3 else 1
    return 0 if near < -8 else 2 if near > GROUP_SLACK else 1


@njit(cache=True)
def arrange(start, weight):
    """The order that keeps every pair the way `weight` says, and otherwise stays as near to `start` as it can."""
    n = len(start)
    waits = np.zeros(n)
    left = np.ones(n, np.bool_)
    for i in range(n):
        for j in range(n):
            if weight[i, j] > weight[j, i]:
                waits[i] += weight[i, j]
    out = np.empty(n, np.int64)
    for k in range(n):
        best = -1
        for i in start:
            if left[i] and waits[i] <= 0.5:
                best = i
                break
        if best < 0:
            for i in start:
                if left[i] and (best < 0 or waits[i] < waits[best]):
                    best = i
        out[k] = best
        left[best] = False
        for i in range(n):
            if left[i] and weight[i, best] > weight[best, i]:
                waits[i] -= weight[i, best]
    return out


@njit(parallel=True, cache=True)
def look(cells, bars, spots, many, o, u, v, plane, both, sprite, until, at, alpha, masks, group, groups, wide, masked, places, wrong):
    """For each cell the headings each face shows at, its place in the order, and the pixels that are wrong before and after."""
    n = o.shape[0]
    everything = np.arange(n)
    for c in prange(cells.shape[0]):
        ids, depth = np.empty((4, ABOVE + BELOW, SIDE), np.int32), np.empty((4, ABOVE + BELOW, SIDE))
        ids2, depth2 = np.empty((4, ABOVE + BELOW, SIDE), np.int32), np.empty((4, ABOVE + BELOW, SIDE))
        some = np.zeros(n, np.bool_)
        for e in range(many[c]):
            eye = spots[c, e]
            loose = np.zeros(n, np.bool_)
            for f in range(n):
                sure = 0 if bars[c, f] else shows(eye, f, plane, both, until, at, group, groups)
                some[f] = sure == 2
                far = math.hypot(at[f, 0] - eye[0], at[f, 1] - eye[1])
                if sure == 1 or (sure == 2 and wide[f] < POST_WIDE and far < POST_NEAR + wide[f] / 2):
                    some[f] = False
                    loose[f] = True
            paint(o, u, v, sprite, alpha, masks, everything, some, eye, False, ids, depth)
            counts = np.zeros((n, BINS), np.int64)
            for side in range(4):
                for x in range(SIDE):
                    way = side * math.pi / 2 + math.atan((x + 0.5 - SIDE / 2) / FOCAL)
                    b = int(way / (2 * math.pi) * BINS + BINS) % BINS
                    for y in range(ABOVE + BELOW):
                        if ids[side, y, x] >= 0:
                            counts[ids[side, y, x], b] += 1
            for f in range(n):
                if loose[f]:
                    dx, dy = at[f, 0] - eye[0], at[f, 1] - eye[1]
                    far = math.hypot(dx, dy)
                    half = math.pi if far < 1.5 * at[f, 2] + wide[f] / 2 + 0.6 else math.asin(min(1.0, (at[f, 2] + wide[f] / 2) / far))
                    way = math.atan2(dx, dy) / (2 * math.pi) * BINS
                    for b in range(BINS):
                        off = abs((b + 0.5 - way + 1.5 * BINS) % BINS - BINS / 2)
                        if off <= half / (2 * math.pi) * BINS + 1:
                            counts[f, b] += LEAST
                for h in range(HEADINGS):
                    total = 0
                    for b in range(-WINDOW, WINDOW):
                        total += counts[f, (h * BINS // HEADINGS + b + BINS) % BINS]
                    if total >= LEAST:
                        masked[c, f] |= 1 << h
        listed = np.nonzero(masked[c])[0]
        if len(listed) == 0:
            continue
        key = np.empty(len(listed))
        for k in range(len(listed)):
            key[k] = -math.hypot(at[listed[k], 0] - cells[c, 0], at[listed[k], 1] - cells[c, 1]) + k * 1e-6
            # A floor or a flight of stairs comes before what stands on it, or the watch would paint it over people there.
            if plane[listed[k], 2] > LEVEL:
                key[k] -= at[listed[k], 2]
        start = np.argsort(key)
        order, best, least = start.copy(), start.copy(), 1e18
        weight = np.zeros((len(listed), len(listed)))
        shown = np.zeros(len(listed), np.bool_)
        for turn in range(ROUNDS + 1):
            bad = 0
            for e in range(many[c]):
                eye = spots[c, e]
                in_order = listed[order]
                for k in range(len(listed)):
                    shown[k] = not bars[c, in_order[k]] and shows(eye, in_order[k], plane, both, until, at, group, groups) == 2
                paint(o, u, v, sprite, alpha, masks, in_order, shown, eye, False, ids, depth)
                paint(o, u, v, sprite, alpha, masks, in_order, shown, eye, True, ids2, depth2)
                for side in range(4):
                    for y in range(ABOVE + BELOW):
                        for x in range(SIDE):
                            if ids[side, y, x] != ids2[side, y, x] and depth2[side, y, x] > depth[side, y, x] + 0.05:
                                weight[order[ids[side, y, x]], order[ids2[side, y, x]]] += 1
                                bad += 1
            if turn == 0:
                wrong[c, 0] = bad / many[c]
            if bad < least:
                least, best = bad, order.copy()
                wrong[c, 1] = bad / many[c]
            if bad == 0 or turn == ROUNDS:
                break
            order = arrange(start, weight)
        for k in range(len(listed)):
            places[c, listed[best[k]]] = k


def eyes(name, book, across):
    """Every cell the camera can be in, and for each height in it the places to look from."""
    import base64
    n, step = round(T.CHUNK / 0.25), 0.25
    maps = dict(ground=np.full((across * n, across * n), 15.0), roomy=np.zeros((across * n, across * n)))
    for j in range(across):
        for i in range(across):
            for key in maps:
                path = T.ROOT / "resources" / name / f"{key}{i}x{j}.json"
                if path.exists():
                    bytes_ = json.loads(path.read_text())[key]
                    maps[key][j * n:(j + 1) * n, i * n:(i + 1) * n] = np.frombuffer(base64.b64decode(bytes_), np.uint8).reshape(n, n) * 0.06
    each = round(CELL / step)
    many = across * n // each
    stood = maps["ground"].reshape(many, each, many, each).min((1, 3)) < 14
    reach = math.ceil(REACH / CELL)
    cells = []
    for j in range(many):
        for i in range(many):
            if stood[max(j - reach, 0):j + reach + 1, max(i - reach, 0):i + reach + 1].any():
                cells.append((i, j))
    half = book["half"]
    out = []
    for level in HEIGHTS:
        middles, spots = [], []
        # Higher up everything is farther off, so fewer places show the same.
        around = [(dx, dy) for dx in (-1.2, 0, 1.2) for dy in (-1.2, 0, 1.2) if level is HEIGHTS[0] or abs(dx) == abs(dy)]
        for i, j in cells:
            x, y = (i + 0.5) * CELL - half, half - (j + 0.5) * CELL
            middles.append((x, y))
            some = []
            for z in level:
                for dx, dy in around:
                    a, b = min(max(int((half - y - dy) / step), 0), across * n - 1), min(max(int((x + dx + half) / step), 0), across * n - 1)
                    if maps["roomy"][a, b] <= z:
                        some.append((x + dx, y + dy, z))
            spots.append(some or [(x + dx, y + dy, level[1]) for dx, dy in around])
        most = max(map(len, spots))
        out.append((np.array(middles), np.array([s + [s[0]] * (most - len(s)) for s in spots], float), np.array([len(s) for s in spots])))
    return cells, many, out


def turned_away(middles, faces):
    """Which pictures that are only right from one side are of another than each cell's."""
    out = np.zeros((len(middles), len(faces)), bool)
    for f, one in enumerate(faces):
        if one["view"]:
            way = np.degrees(np.arctan2(middles[:, 0] - one["at"][0], one["at"][1] - middles[:, 1]))
            out[:, f] = abs((way - one["view"][0] + 540) % 360 - 180) > one["view"][1]
    return out


def main():
    name = sys.argv[1]
    book, across, faces, masks = load(name)
    get = lambda key, kind=float: np.array([f[key] for f in faces], kind)
    groups = np.array(book["groups"], float).reshape(-1, 3)
    cells, many, levels = eyes(name, book, across)
    blocks = {}
    for level, (middles, spots, count) in enumerate(levels):
        masked, places, wrong = np.zeros((len(cells), len(faces)), np.int64), np.zeros((len(cells), len(faces)), np.int64), np.zeros((len(cells), 2))
        look(middles, turned_away(middles, faces), spots, count, get("o"), get("u"), get("v"), get("plane"), get("both", bool), get("sprite", bool), get("until"), get("at"), get("alpha", np.int64), masks, get("group", np.int64), groups, get("wide"), masked, places, wrong)
        long = (masked > 0).sum(1)
        seen = np.array([[(masked[c] >> h & 1).sum() for h in range(HEADINGS)] for c in range(len(cells))])
        print(f"{name}, eye up to {HEIGHTS[level][-1]}: {len(cells)} cells of {long.mean():.0f} on average and {long.max()} at most, {seen.mean():.0f} a heading and {seen.max()} at most, pixels in the wrong order {wrong[:, 0].mean():.0f} before and {wrong[:, 1].mean():.0f} after, {np.percentile(wrong[:, 1], 95):.0f} at p95", flush=True)
        for c, (i, j) in enumerate(cells):
            order = sorted(np.nonzero(masked[c])[0], key=lambda f: places[c, f])
            row = []
            for f in order:
                one = faces[f]
                far = math.hypot(one["at"][0] - middles[c][0], one["at"][1] - middles[c][1]) - one["at"][2]
                row.append(int(one["group"] != 0) << 29 | int(far < LARGE_REACH + 1.8) << 28 | one["ref"][0] << 23 | one["ref"][1] << 16 | int(masked[c, f]))
            blocks.setdefault((i // BLOCK, j // BLOCK), [[[] for _ in range(BLOCK * BLOCK)] for _ in HEIGHTS])[level][j % BLOCK * BLOCK + i % BLOCK] = row
    write(name, blocks, many // BLOCK)


def write(name, blocks, across):
    folder = T.ROOT / "resources" / name
    for old in folder.glob("sights*"):
        old.unlink()
    for (i, j), levels in blocks.items():
        for level, lists in enumerate(levels):
            (folder / f"sights{i}x{j}x{level}.json").write_text(json.dumps(lists, separators=(",", ":")))
    title = name.capitalize()
    names = [f"{i}x{j}x{level}" for i, j in sorted(blocks) for level in range(len(HEIGHTS))]
    (folder / "sights.xml").write_text("<resources>\n" + "\n".join(f'    <jsonData id="{title}Sights{n}" filename="sights{n}.json"/>' for n in names) + "\n</resources>\n")
    rows = []
    for j in range(across):
        ids = [f"Rez.JsonData.{title}Sights{i}x{j}x{level}" if (i, j) in blocks else "null" for i in range(across) for level in range(len(HEIGHTS))]
        rows.append(f"        case {j}: return [\n            " + ",\n            ".join(", ".join(ids[k:k + 6]) for k in range(0, len(ids), 6)) + "\n        ] as Array<ResourceId?>;")
    lines = "\n".join(rows)
    (T.ROOT / "source" / "baked" / f"{title}Sights.mc").write_text(f"""// Written by art/sights.py.
import Toybox.Lang;

// A row, counted from the north, from west to east, each for the eye at every height in turn. Where nobody can be it is
// null.
function {name}Sights(row as Number) as Array<ResourceId?> {{
    switch (row) {{
{lines}
    }}
    return [];
}}
""")


if __name__ == "__main__":
    main()
