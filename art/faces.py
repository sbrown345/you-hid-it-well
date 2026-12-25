"""Chooses which faces the watch needs and how fine each one's picture is, from everywhere the camera can stand.

python3 art/faces.py WORLD          writes out/WORLD/faces.json and things.json
"""
import json
import math
import random
import sys

import plan as T


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def inside(p, solids, room):
    for x, y, turn, w, d, *_ in solids:
        a = math.radians(turn)
        dx, dy = p[0] - x, p[1] - y
        if abs(dx * math.cos(a) + dy * math.sin(a)) < w / 2 + room and abs(-dx * math.sin(a) + dy * math.cos(a)) < d / 2 + room:
            return True
    return False


def standing(world):
    """Places the camera can be, low and high."""
    rng = random.Random(3)
    tall = [s for p in world.pieces for s in p.solids() if s[5] > 2]
    out = []
    for x, y, r in world.grounds:
        for _ in range(70):
            a, q = rng.uniform(0, 2 * math.pi), r * math.sqrt(rng.random())
            p = (x + q * math.cos(a), y + q * math.sin(a))
            if not inside(p, tall, 0.5):
                out += [(*p, T.EYE), (*p, 7.0)]
    return out + world.lookouts


def nearest(face, places):
    """The least distance from which the face shows its front."""
    o, u, v = face["o"], face["u"], face["v"]
    n = cross(u, [-c for c in v])
    size = math.sqrt(sum(c * c for c in n))
    lu, lv = sum(c * c for c in u), sum(c * c for c in v)
    best = math.inf
    for p in places:
        d = [a - b for a, b in zip(p, o)]
        front = sum(a * b for a, b in zip(d, n)) / size
        if front < 0.05 and not (face["both"] and abs(front) > 0.05):
            continue
        s = min(max(sum(a * b for a, b in zip(d, u)) / lu, 0), 1)
        t = min(max(sum(a * b for a, b in zip(d, v)) / lv, 0), 1)
        best = min(best, math.dist(p, [o[k] + u[k] * s + v[k] * t for k in range(3)]))
    return best


def main():
    world = T.load(sys.argv[1])
    places = standing(world)
    things = [t for t in world.things() if t.faces]
    near = {f["name"]: nearest(f, places) for t in things for f in t.faces}
    # Things of one kind share a picture, so the one that is seen from nearest says how fine it is.
    closest = {}
    for t in things:
        for f in t.faces:
            closest[f["paint"]] = min(closest.get(f["paint"], math.inf), near[f["name"]])
    jobs, out = [], []
    for t in things:
        faces = []
        for f in t.faces:
            if near[f["name"]] > 26:
                continue
            by = closest[f["paint"]]
            fine = min(max(T.FINE / max(by, 1.5), T.COARSEST), T.FINEST)
            wide, tall = math.dist(f["u"], (0, 0, 0)), math.dist(f["v"], (0, 0, 0))
            columns = f["columns"] if by < 9 else 1
            cell = max(round(wide * fine / columns), 8)
            if cell > 96:
                columns = math.ceil(wide * fine / 96)
                cell = round(wide * fine / columns)
            high = min(max(round(tall * fine), 8), 180)
            # The watch paints a face in a buffer 200 pixels wide.
            cell = min(cell, 196 // columns)
            faces.append({**f, "columns": columns, "cell": cell, "high": high})
            jobs.append(dict(name=f["name"], paint=f["paint"], o=f["o"], u=f["u"], v=f["v"], part=t.name.split("/")[0], reach=f["reach"], size=(columns * cell, high)))
        if faces:
            out.append(dict(name=t.name, head=t.head, x=t.x, y=t.y, faces=faces))
    for s in world.sprites:
        if s.of:
            a, w = math.radians(s.view), s.wide
            right = (math.cos(a), math.sin(a))
            jobs.append(dict(name=f"sprite-{s.kind}", paint=f"sprite-{s.kind}", o=(s.around[0] - right[0] * w / 2, s.around[1] - right[1] * w / 2, s.tall), u=(right[0] * w, right[1] * w, 0), v=(0, 0, -s.tall), part=s.of, reach=(max(w, 9), max(w, 9)), size=(round(w * s.px), round(s.tall * s.px))))
            continue
        at = world.stands(s)[0]
        x, y, scale, z = (*at, *(1, 0)[len(at) - 2:])
        w, h = s.wide * scale, s.tall * scale
        name = f"sprite-{s.kind}"
        jobs.append(dict(name=name, paint=name, o=(x - w / 2, y, z + h), u=(w, 0, 0), v=(0, 0, -h), part=f"{name}@0", reach=(w, w), size=(round(s.wide * s.px), round(s.tall * s.px))))
    wide = T.CHUNK + 2 * T.FLOOR_SPARE
    size = round(wide * T.FLOOR_FINE)
    for i, j in world.lands():
        x, y = world.corner(i, j)
        jobs.append(dict(name=f"floor{i}x{j}", paint="floor", o=(x - T.FLOOR_SPARE, y + T.FLOOR_SPARE, 0), u=(wide, 0, 0), v=(0, -wide, 0), part="ground", reach=(0.8, 1), size=(size, size), super=2))
    folder = T.OUT / world.name
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "faces.json").write_text(json.dumps(jobs))
    (folder / "things.json").write_text(json.dumps(out))
    once = {j["paint"]: j["size"][0] * j["size"][1] for j in jobs if j["paint"] != "floor"}
    print(world.name, len(out), "things,", len(jobs), "pictures,", sum(f["columns"] for t in out for f in t["faces"]), "cells,", len(once), "paints of", sum(once.values()), "pixels")


main()
