# /// script
# dependencies = ["numpy", "openexr", "pillow"]
# ///
"""Lights the renders of the cast as the watch will, to look at them.

uv run art/cast_sheet.py [MODEL...]      writes out/cast/sheet-MODEL.png, and out/cast/sheet.png of everybody

A model's sheet has a column for each pose. Its rows are the five views, by day at twice the real size, then the five views
by day, by night and by fire at the real size.
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import OpenEXR
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parents[1] / "out" / "cast"
CELL = 128
LIGHTS = ("sky", "key", "rim", "fire")
HOURS = dict(
    day=(dict(sky=(0.40, 0.48, 0.66), key=(1.02, 0.95, 0.80), rim=(0.28, 0.28, 0.26), fire=(0, 0, 0)), 0x8FA9B8),
    night=(dict(sky=(0.10, 0.14, 0.32), key=(0.02, 0.03, 0.07), rim=(0.22, 0.34, 0.72), fire=(0, 0, 0)), 0x101830),
    fire=(dict(sky=(0.05, 0.06, 0.13), key=(0, 0, 0), rim=(0.04, 0.05, 0.12), fire=(1.35, 0.62, 0.22)), 0x1A1420),
)
ORDER = "sael senbi nan wren oan dovic pim athren iput hori meret setna wat tamsin pell crale teague cat goose sheep".split()
PROPS = "shell whistle bell tag echo fire lamp".split()


def gamma(a):
    a = np.clip(a, 0, 1)
    return np.where(a <= 0.0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - 0.055)


def linear(color):
    c = np.array([(color >> s) & 255 for s in (16, 8, 0)]) / 255
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def read(path):
    with OpenEXR.File(str(path), separate_channels=True) as exr:
        ch = {k: v.pixels.astype(np.float32) for part in exr.parts for k, v in part.channels.items()}
    get = lambda name: np.stack([next(v for k, v in ch.items() if k.endswith(f"{name}.{c}")) for c in "RGB"], -1)
    return next(v for k, v in ch.items() if k.endswith("Combined.A")), {name: get(f"Combined_{name}") for name in LIGHTS}


def shrink(a, n):
    h, w = a.shape[0] // n, a.shape[1] // n
    return a.reshape(h, n, w, n, -1).mean((1, 3))


def develop(path):
    """The picture at every hour, at the real size and at twice that, and its silhouette."""
    alpha, lights = read(path)
    out = {}
    for hour, (tints, back) in HOURS.items():
        lit = sum(lights[name] * np.array(tint) for name, tint in tints.items())
        whole = np.clip(lit, 0, 1) + (1 - alpha[..., None]) * linear(back)
        out[hour, 1] = (gamma(shrink(whole, alpha.shape[0] // CELL)) * 255).astype(np.uint8)
        out[hour, 2] = np.asarray(Image.fromarray((gamma(whole) * 255).astype(np.uint8)).resize((CELL * 2, CELL * 2), Image.LANCZOS))
    out["shape", 1] = np.repeat((255 - 225 * shrink(alpha[..., None], alpha.shape[0] // CELL)).astype(np.uint8), 3, 2)
    return out


def grid(rows):
    return Image.fromarray(np.vstack([np.hstack(row) for row in rows]))


def sheet(name, shots):
    if name in PROPS:
        frames = sorted(shots)
        rows = [[shots[f][hour, scale] for f in frames] for hour, scale in (("day", 2), ("night", 2))]
        grid(rows + [[np.hstack([shots[f][hour, 1] for hour in ("day", "fire")]) for f in frames]]).save(OUT / f"sheet-{name}.png")
        return
    poses = sorted({pose for _, pose in shots})
    rows = [[shots[view, pose]["day", 2] for pose in poses] for view in range(5)]
    small = [np.hstack([shots[view, pose][hour, 1] for pose in poses]) for hour in HOURS for view in range(5)]
    blank = np.full_like(small[0], 255)
    small += [blank] * (len(small) % 2)
    grid(rows + [[a, b] for a, b in zip(small[::2], small[1::2])]).save(OUT / f"sheet-{name}.png")


def everybody(all_shots):
    """A row each: the five views by day, two by night, two by fire, and the five as black shapes."""
    rows, names = [], []
    for name in ORDER:
        if name not in all_shots:
            continue
        shots, pose = all_shots[name], 6 if name in ORDER[:4] else 0
        rows.append([shots[v, pose]["day", 1] for v in range(5)] + [shots[v, pose][hour, 1] for hour in ("night", "fire") for v in (0, 3, 4)] + [shots[v, pose]["shape", 1] for v in range(5)])
        names.append(name)
    wide = len(rows[0]) if rows else 16
    blank = np.full((CELL, CELL, 3), 90, np.uint8)
    for name in PROPS:
        if name in all_shots:
            frames = [all_shots[name][f][hour, 1] for hour in ("day", "night") for f in sorted(all_shots[name])]
            rows.append((frames + [blank] * wide)[:wide])
            names.append(name)
    picture = grid(rows)
    draw = ImageDraw.Draw(picture)
    for n, name in enumerate(names):
        draw.text((4, n * CELL + 2), name, fill=(255, 255, 255), stroke_width=1, stroke_fill=(0, 0, 0))
    picture.save(OUT / "sheet.png")


def main():
    want = sys.argv[1:]
    files = {}
    for path in sorted(OUT.glob("*/*.exr")):
        prop = path.parent.name == "props"
        name = path.stem.rsplit("-", 1)[0] if prop else path.parent.name
        key = int(path.stem.rsplit("-", 1)[1]) if prop else tuple(int(v) for v in path.stem.split("-"))
        if not want or name in want:
            files.setdefault(name, {})[key] = path
    missing = [n for n in want or [*ORDER, *PROPS] if n not in files]
    with ProcessPoolExecutor() as pool:
        flat = [(name, key, path) for name, shots in files.items() for key, path in shots.items()]
        done = pool.map(develop, [path for *_, path in flat], chunksize=4)
        all_shots = {}
        for (name, key, _), shot in zip(flat, done):
            all_shots.setdefault(name, {})[key] = shot
    for name, shots in all_shots.items():
        sheet(name, shots)
    if not want:
        everybody(all_shots)
    if missing:
        raise SystemExit(f"not rendered: {' '.join(missing)}")


if __name__ == "__main__":
    main()
