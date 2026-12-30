# /// script
# dependencies = ["numpy", "scipy", "openexr", "pillow"]
# ///
"""Turns the figures' pictures into numbers of paints, with a table of what each hour's light makes of every paint.

uv run art/bake_cast.py [CAST FOLDER]     reads out/cast by default
"""
import base64
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

# One process for each figure is faster than many threads inside each.
os.environ["OMP_NUM_THREADS"] = os.environ["OPENBLAS_NUM_THREADS"] = "1"

import numpy as np
from PIL import Image
from scipy.cluster.vq import kmeans2
from scipy.spatial import cKDTree

import plan as T
from develop import blocks, gamma, read
from develop_paint import solid_part

GROUPS = ("sky", "key", "rim", "fire", "glow")
CELL, FOOT, SUPER, PAINTS = 128, 116, 3, 255
# Pictures to a sheet, one below another: an app can have 2047 bitmaps.
SHEET = 4
WORLD_OF = dict(
    sael=("school", "vault", "between"), oan=("school",), dovic=("school", "vault"), pim=("school",), athren=("school",),
    senbi=("house", "between"), iput=("house",), hori=("house",), meret=("house",), setna=("house",), goose=("house",),
    nan=("fell", "between"), wat=("fell",), tamsin=("fell",), pell=("fell",), crale=("fell",), sheep=("fell",),
    wren=("between",), teague=("between",))
FIRE = np.array((1.0, 0.46, 0.16))


def number_colour(i):
    """The colour that stands for a number in the files, which source/Cast.mc turns back."""
    return (i >> 5 << 5, (i >> 2 & 7) << 5, (i & 3) << 6)


def sheet(pictures):
    """Pictures one below another without their empty rows, and without the columns that are empty in all of them.

    Also where each goes in its own box: its left, its top and its rows, as source/Cast.mc reads them.
    """
    solid = [p.any(-1) for p in pictures]
    columns = solid_part(np.any(solid, 0))[1]
    rows = [solid_part(s)[0] for s in solid]
    cuts = [(columns.start or 0) << 16 | (r.start or 0) << 8 | r.stop - (r.start or 0) for r in rows]
    return np.concatenate([p[r, columns] for p, r in zip(pictures, rows)]), cuts


def cell(path):
    paint, alpha, lights = read(path, GROUPS)
    a = blocks(alpha, SUPER)
    solid = np.maximum(a, 1e-3)[..., None]
    p = blocks(paint, SUPER) / solid
    *lights, glow = lights
    # How much of each light every pixel gets, whatever its paint. What glows by itself is in each of them by a quarter.
    got = [np.maximum(blocks(l - glow / len(lights), SUPER).sum(-1), 0) / np.maximum(blocks(paint, SUPER).sum(-1), 1e-3) for l in lights]
    return a, p, np.stack(got, -1), np.clip(blocks(glow, SUPER) / solid, 0, 1)


def lit(paints, got, glow, hour):
    """The colours of paints under one hour: the shade, the sun or moon from one side, an edge of light, and fire."""
    sun = np.array(hour["key"]) if "key" in hour else np.array(hour["morning"]) + np.array(hour["evening"])
    sky = np.array(hour["sky"])
    fire = FIRE * hour["lamps"] * (0.9 if hour["name"] == "last" else 0.28)
    light = got[:, :1] * sky * 1.15 + got[:, 1:2] * (sun * 0.72 + sky * 0.1) + got[:, 2:3] * (sun * 0.55 + sky * 0.75) + got[:, 3:4] * fire
    # A little of the shade's own colour everywhere, so that nobody is a hole in the night.
    return gamma(np.clip(paints * (light + sky * 0.35 + 0.012) + glow, 0, 1))


def bake(job):
    name, folder, hours = job
    files = sorted(folder.glob("*.exr"))
    cells = [cell(f) for f in files]
    whole = np.max([c[0] for c in cells], 0) > 0.5
    rows, columns = np.where(whole.any(1))[0], np.where(whole.any(0))[0]
    half = int(max(CELL // 2 - columns[0], columns[-1] + 1 - CELL // 2)) + 1
    left, top, low = CELL // 2 - half, int(max(rows[0] - 1, 0)), min(int(rows[-1]) + 2, CELL)
    cut = np.s_[top:low, left:left + 2 * half]
    solid = [c[0][cut] > 0.5 for c in cells]
    # A flame looks the same at every hour.
    own_glow = name in ("fire", "echo")
    paints = np.concatenate([gamma(np.clip(c[1][cut][s], 0, 1)) for c, s in zip(cells, solid)])
    glow = np.concatenate([gamma(c[3][cut][s]) for c, s in zip(cells, solid)])
    got = np.concatenate([np.clip(c[2][cut][s], 0, 2) for c, s in zip(cells, solid)])
    looks = np.concatenate([paints * (0.0 if own_glow else 2.2), glow * 2.2, np.sqrt(got) * (0.0 if own_glow else 1.0)], 1)
    rng = np.random.default_rng(3)
    some = looks[rng.choice(len(looks), min(len(looks), 24000), replace=False)]
    centres, _ = kmeans2(some.astype(np.float64), PAINTS, 12, minit="++", seed=3)
    centres = centres[np.isfinite(centres).all(1)]
    _, which = cKDTree(centres).query(looks)
    linear = lambda c: np.where(c <= 0.04045, c / 12.92, ((np.maximum(c, 0) + 0.055) / 1.055) ** 2.4)
    count = np.bincount(which, minlength=len(centres))
    mean = lambda v: np.stack([np.bincount(which, v[:, k], len(centres)) for k in range(v.shape[1])], 1) / np.maximum(count, 1)[:, None]
    colour, lights, shine = linear(mean(paints)), mean(got), linear(mean(glow))
    out = T.ROOT / "resources" / "cast"
    table = np.array([number_colour(i) for i in range(256)], np.uint8)
    at, pictures = 0, []
    for s in solid:
        index = np.zeros(s.shape, np.uint8)
        n = s.sum()
        index[s] = which[at:at + n] + 1
        at += n
        pictures.append(table[index])
    cuts = []
    for k in range(0, len(pictures), SHEET):
        whole, some = sheet(pictures[k:k + SHEET])
        cuts += some
        Image.fromarray(whole).save(out / f"{name}-{k // SHEET:02d}.png", optimize=True)
    light = {}
    for world, days in hours.items():
        rows_ = []
        for hour in days:
            row = np.zeros((256, 3))
            row[1:len(centres) + 1] = gamma(np.clip(shine, 0, 1)) if own_glow else lit(colour, lights, shine, hour)
            rows_.append((row * 255).round().astype(np.uint8))
        light[world] = base64.b64encode(np.stack(rows_[:1] if own_glow else rows_).tobytes()).decode()
        if own_glow:
            light = {"all": light[world]}
            break
    views = 1 if folder.parent.name == "props" else len({f.stem.split("-")[0] for f in files})
    (out / f"{name}.json").write_text(json.dumps(dict(box=[2 * half, int(low - top), FOOT - int(top), half], poses=len(files) // views, cuts=cuts, light=light), separators=(",", ":")))
    return name, len(range(0, len(files), SHEET)), 2 * half * int(low - top) * len(files)


def main():
    cast = Path(sys.argv[1]) if len(sys.argv) > 1 else T.OUT / "cast"
    out = T.ROOT / "resources" / "cast"
    out.mkdir(parents=True, exist_ok=True)
    hours = {}
    for w in T.WORLDS:
        try:
            hours[w] = T.load(w).hours
        except ModuleNotFoundError:
            hours[w] = T.load("school").hours
    folders = [f for f in sorted(cast.iterdir()) if f.is_dir() and f.name != "props" and list(f.glob("*.exr"))]
    jobs = [(f.name, f, {w: hours[w] for w in WORLD_OF.get(f.name, T.WORLDS)}) for f in folders]
    props = {}
    for f in (cast / "props").glob("*.exr") if (cast / "props").exists() else ():
        props.setdefault(f.stem.rsplit("-", 1)[0], []).append(f)
    # Each prop's pictures go into a folder of their own, so that they bake like a figure's.
    for name, files in props.items():
        own = T.OUT / "props" / name
        own.mkdir(parents=True, exist_ok=True)
        for f in files:
            link = own / f.name
            link.unlink(missing_ok=True)
            link.symlink_to(f.resolve())
        jobs.append((name, own, hours))
    for old in out.glob("*"):
        old.unlink()
    with ProcessPoolExecutor(16) as pool:
        done = list(pool.map(bake, jobs))
    colours = "".join("<color>%02x%02x%02x</color>" % number_colour(i) for i in range(256))
    names = [f"{n}-{k:02d}" for n, many, _ in done for k in range(many)]
    ident = lambda n: "Cast" + n.capitalize().replace("-", "x")
    (out / "cast.xml").write_text("<resources>\n<drawables>\n" + "\n".join(f'    <bitmap id="{ident(n)}" filename="{n}.png" dithering="none"><palette disableTransparency="true">{colours}</palette></bitmap>' for n in names)
        + "\n</drawables>\n" + "\n".join(f'    <jsonData id="Cast{n.capitalize()}" filename="{n}.json"/>' for n, _, _ in done) + "\n</resources>\n")
    case = lambda n, many: f'    if (name.equals("{n}")) {{ return [Rez.JsonData.Cast{n.capitalize()}, [' + ", ".join(f"Rez.Drawables.{ident(f'{n}-{k:02d}')}" for k in range(many)) + "] as Array<ResourceId>]; }"
    (T.ROOT / "source" / "baked" / "Cast.mc").write_text("// Written by art/bake_cast.py.\nimport Toybox.Lang;\n\nconst CAST_SHEET = " + str(SHEET) + ";\n\n// A model's numbers and its sheets of pictures, by view and then by pose.\nfunction castKit(name as String) as Array<ResourceId or Array<ResourceId>> {\n"
        + "\n".join(case(n, many) for n, many, _ in done) + '\n    throw new Lang.InvalidValueException("no model " + name);\n}\n')
    print(", ".join(f"{n} {many}" for n, many, _ in done), "-", sum(size for _, _, size in done), "pixels")


if __name__ == "__main__":
    main()
