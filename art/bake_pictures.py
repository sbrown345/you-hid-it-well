# /// script
# dependencies = ["numpy", "pillow"]
# ///
"""Makes the watch's portraits and story pictures from the painted ones in art/images/raw, and the tiles of sea and stars.

uv run art/bake_pictures.py
"""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import plan as T
from develop_paint import save_paint

RAW = T.ROOT / "art" / "images" / "raw"
FACE, PLATE, TILE = 118, 466, 256


def faces(folder):
    names = []
    for path in sorted(RAW.glob("face-*.jpg")):
        name = path.stem.split("-")[1]
        im = Image.open(path).convert("RGB")
        im = im.resize((FACE, FACE), Image.Resampling.LANCZOS).filter(ImageFilter.UnsharpMask(1.2, 60, 2))
        round_ = Image.new("L", (FACE * 4, FACE * 4))
        ImageDraw.Draw(round_).ellipse((2, 2, FACE * 4 - 3, FACE * 4 - 3), fill=255)
        alpha = np.asarray(round_.resize((FACE, FACE), Image.Resampling.BOX)) / 255
        save_paint(folder / f"face-{name}.png", np.asarray(im) / 255, alpha)
        names.append(name)
    return names


def plates(folder):
    names = []
    for path in sorted(RAW.glob("plate-*.jpg")):
        name = path.stem.split("-")[1]
        im = Image.open(path).convert("RGB").resize((PLATE, PLATE), Image.Resampling.LANCZOS)
        im.save(folder / f"plate-{name}.jpg", quality=86)
        names.append(name)
    return names


def waves(rng, count, low, high):
    """A height map that joins up with itself on every side."""
    y, x = np.mgrid[0:TILE, 0:TILE] / TILE * 2 * math.pi
    out = np.zeros((TILE, TILE))
    for _ in range(count):
        size = rng.uniform(low, high)
        way = rng.uniform(0, 2 * math.pi)
        i, j = round(size * math.cos(way)), round(size * math.sin(way))
        out += np.sin(i * x + j * y + rng.uniform(0, 6.3)) / max(math.hypot(i, j), 1) ** 0.5
    return out / out.std()


def ramp(level, stops):
    level = np.clip(level, 0, 1)
    at = np.linspace(0, 1, len(stops))
    colours = np.array([[(c >> s & 255) / 255 for s in (16, 8, 0)] for c in stops])
    return np.stack([np.interp(level, at, colours[:, k]) for k in range(3)], -1)


def sea(folder):
    rng = np.random.default_rng(7)
    a, b = waves(rng, 26, 3, 14), waves(rng, 26, 3, 14)
    # The lines where two swells cancel out look like light on shallow water.
    lines = np.exp(-(np.abs(a * 0.8 + 0.3 * waves(rng, 12, 8, 20)) / 0.34) ** 1.4)
    colour = ramp(0.45 + 0.16 * b + 0.28 * lines, (0x2280B4, 0x38A0CC, 0x5CC4DC, 0xA0E8EC))
    save_paint(folder / "sea.png", colour, np.ones((TILE, TILE)), 200)
    crest = np.exp(-(np.abs(waves(rng, 22, 4, 12)) / 0.09) ** 2) * (waves(rng, 14, 2, 6) > 0.55)
    save_paint(folder / "sea-top.png", ramp(crest, (0xC8F4F4, 0xFFFFFF)), (crest > 0.35).astype(float), 30)
    print("sea's mean 0x%02X%02X%02X" % tuple(int(c * 255) for c in colour.mean((0, 1))))


def stars(folder):
    rng = np.random.default_rng(11)
    cloud = waves(rng, 22, 1, 5) * 0.5 + waves(rng, 20, 4, 11) * 0.25
    colour = ramp(0.3 + 0.24 * cloud, (0x060818, 0x0C1230, 0x241A58, 0x4A2A7A, 0x2C6A8C))
    dots(colour, rng, 260, (0.35, 0.9), 0.8)
    save_paint(folder / "deep.png", colour, np.ones((TILE, TILE)), 220)
    top = np.zeros((TILE, TILE, 3))
    dots(top, rng, 34, (0.9, 1.0), 1.5)
    save_paint(folder / "deep-top.png", np.clip(top * 1.2, 0, 1), (top.max(-1) > 0.35).astype(float), 60)


def aurora(folder):
    """Two curtains of light on black, to be added to a sky. The right edge joins the left."""
    wide, high = 480, 132
    x = np.arange(wide) / wide * 2 * math.pi
    row = np.arange(high)[:, None]
    out = np.zeros((high, wide, 3))
    rng = np.random.default_rng(5)
    for turn, hem, part in ((0.0, 100, 1.0), (2.3, 82, 0.55)):
        hem = hem + 13 * np.sin(2 * x + turn) + 7 * np.sin(5 * x + 1 + turn)
        folds = 0.5 + 0.3 * np.sin(3 * x + turn) + 0.2 * np.sin(8 * x + 4 * np.sin(x))
        streaks = sum(np.sin(k * x + rng.uniform(0, 6.3)) for k in range(24, 90, 6)) / 11
        level = np.clip(folds + 0.55 * streaks, 0.05, 1.1) * part
        tall = 58 + 22 * np.sin(4 * x + 2 + turn)
        up = (hem - row) / tall
        body = np.where(up >= 0, np.exp(-2.6 * up) * np.clip(1.25 - up, 0, 1), np.exp(-((up * tall / 5) ** 2)))
        mix = np.clip(up, 0, 1)[..., None]
        out += (level * body)[..., None] * ((1 - mix) * np.array([0.16, 0.92, 0.62]) + mix * np.array([0.52, 0.22, 0.86]))
    out *= np.clip(row / 14, 0, 1)[..., None]
    save_paint(folder / "aurora.png", np.clip(out * 0.95, 0, 1), np.ones((high, wide)), 250)


def dots(picture, rng, count, bright, size):
    y, x = np.mgrid[0:TILE, 0:TILE]
    for _ in range(count):
        cx, cy, level, r = rng.uniform(0, TILE), rng.uniform(0, TILE), rng.uniform(*bright), size * rng.uniform(0.6, 1.4)
        tint = np.array([(1, 0.95, 0.8), (0.8, 0.9, 1), (1, 1, 1)][rng.integers(3)])
        dx, dy = (x - cx + TILE / 2) % TILE - TILE / 2, (y - cy + TILE / 2) % TILE - TILE / 2
        picture += (level * np.exp(-(dx * dx + dy * dy) / (r * r)))[..., None] * tint
    np.clip(picture, 0, 1, picture)


def icon(folder):
    """The cat's face on the night, for the watch's list of apps."""
    size = 70
    im = Image.open(RAW / "face-cat.jpg").convert("RGB").resize((size * 4, size * 4), Image.Resampling.LANCZOS)
    mask = Image.new("L", im.size)
    ImageDraw.Draw(mask).ellipse((4, 4, size * 4 - 5, size * 4 - 5), fill=255)
    im.putalpha(mask)
    folder.mkdir(parents=True, exist_ok=True)
    im.resize((size, size), Image.Resampling.LANCZOS).save(folder / "icon.png")
    (folder / "icon.xml").write_text('<drawables>\n    <bitmap id="LauncherIcon" filename="icon.png"/>\n</drawables>\n')


def main():
    folder = T.ROOT / "resources" / "pictures"
    folder.mkdir(parents=True, exist_ok=True)
    people, scenes = faces(folder), plates(folder)
    sea(folder)
    stars(folder)
    aurora(folder)
    icon(T.ROOT / "resources" / "icon")
    lines = [f'    <bitmap id="Face{n.capitalize()}" filename="face-{n}.png" automaticPalette="true" dithering="none"/>' for n in people]
    lines += [f'    <bitmap id="Plate{n.capitalize()}" filename="plate-{n}.jpg" packingFormat="jpg" automaticPalette="false" dithering="none"/>' for n in scenes]
    lines += [f'    <bitmap id="{i}" filename="{f}.png" automaticPalette="true" dithering="none"/>' for i, f in (("Sea", "sea"), ("SeaTop", "sea-top"), ("Deep", "deep"), ("DeepTop", "deep-top"), ("Aurora", "aurora"))]
    (folder / "pictures.xml").write_text("<drawables>\n" + "\n".join(lines) + "\n</drawables>\n")
    pick = lambda what, names: "\n".join(f'    if (name.equals("{n}")) {{ return Rez.Drawables.{what}{n.capitalize()}; }}' for n in names[1:]) + f"\n    return Rez.Drawables.{what}{names[0].capitalize()};"
    (T.ROOT / "source" / "baked" / "Pictures.mc").write_text(f"""// Written by art/bake_pictures.py.
import Toybox.Lang;

function portrait(name as String) as ResourceId {{
{pick("Face", people)}
}}

function plate(name as String) as ResourceId {{
{pick("Plate", scenes)}
}}
""")
    print(len(people), "faces,", len(scenes), "plates")


main()
