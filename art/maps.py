"""Writes the names of places on the pictures of the worlds from above, for the README.

for w in school house fell; do blender -b --factory-startup --python art/render.py -- $w map 38; done
blender -b --factory-startup --python art/render.py -- vault map 20 4800
uv run -q --with pillow python art/maps.py          writes assets/map-WORLD.webp
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
WIDE = 1200
FONT = "/usr/share/fonts/liberation/LiberationSerif-Italic.ttf"

# What lies round each world, half its width in metres, how far its camera leaned in degrees, the parts to show side by
# side, each by west, south, east and north, and its places.
WORLDS = dict(
    school=((0x4F, 0xB4, 0xD4), 60, 38, [(-58, -58, 54, 50)], [
        ("The Vault", -46, 14.5), ("The quarry", -34, -3), ("The waterway", -22, 13), ("The cloister", -15, -10.5), ("The well", 0, -5.4), ("The temple", 0, 21.5), ("Bell tower", 43, 38), ("The causeway", 26, 12.4),
        ("The sea gate", 8, -12.6), ("The orchard", 26, -7.2), ("The fig tree", 42, -20.4), ("Lane of domes", -15, -23), ("The harbour", -3, -50), ("The cove", 30, -30)]),
    vault=((0x0C, 0x16, 0x2A), 60, 20, [(-60, -57, -39, -21), (39, -57, 60, -21), (-17, 21, 17, 59.5)], [
        ("First floor", -50, -55.6), ("Third floor", 50, -55.6), ("Ninth floor", 0, 23.8)]),
    house=((0x57, 0xB2, 0xB6), 50, 38, [(-49, -49, 49, 49)], [
        ("The Nile", -40, 24), ("The quay", -36, 12), ("Granaries", -23, 22), ("Barley", -19, -40.5), ("Way of the sphinxes", 14, -30), ("Where the god rests", 16, -43), ("The Sphinx", -14, -8.4), ("The obelisk", -10, 3.4),
        ("Goose pond", 6.6, -17.6), ("The towers", 0, 9), ("The library", 0, 29), ("Seshat", 0, 46.6), ("The village", 22, 7), ("The market", 38, -12), ("Khay's yard", 25, 27)]),
    fell=((0xC9, 0xD8, 0xEA), 50, 38, [(-49, -49, 38, 49)], [
        ("The Countless Stones", 0, 37), ("The tarn", 20, 15), ("The cairn", -24, 33), ("The fold", -22, 8), ("Wat's bothy", -37, 11), ("Nan's house", 25, -1.4), ("The green", 0, -15.4), ("The church", -26, -18), ("The yew", -11, -19.6),
        ("The vicarage", 23, -28), ("The snowman", 12.4, -22.4), ("The lane to Thornby", 11, -45.4), ("The way up the fell", 9, 4)]),
)


def main():
    font = ImageFont.truetype(FONT, 38)
    for name, (round_it, half, tilt, parts, places) in WORLDS.items():
        top = Image.open(ROOT / "out" / name / "map.png").convert("RGBA")
        scale = top.width / (2 * half)
        spot = lambda x, y: (top.width / 2 + x * scale, top.height / 2 - y * math.cos(math.radians(tilt)) * scale)
        whole = Image.alpha_composite(Image.new("RGBA", top.size, (*round_it, 255)), top)
        boxes = [tuple(round(v) for v in (*spot(west, north), *spot(east, south))) for west, south, east, north in parts]
        out = Image.new("RGB", (WIDE, round(max(b - t for _, t, _, b in boxes) * WIDE / sum(r - l for l, _, r, _ in boxes))), round_it)
        more = WIDE / sum(r - l for l, _, r, _ in boxes)
        ink = ImageDraw.Draw(out)
        across = 0
        for left, high, right, low in boxes:
            part = whole.crop((left, high, right, low)).convert("RGB")
            out.paste(part.resize((round(part.width * more), round(part.height * more)), Image.LANCZOS), (round(across), (out.height - round(part.height * more)) // 2))
            down = (out.height - part.height * more) / 2
            for text, x, y in places:
                px, py = spot(x, y)
                if left <= px < right and high <= py < low:
                    ink.text((across + (px - left) * more, down + (py - high) * more), text, font=font, anchor="mm", fill=(255, 250, 236), stroke_width=5, stroke_fill=(34, 26, 48))
            across += part.width * more
        file = ROOT / "assets" / f"map-{name}.webp"
        out.save(file, quality=86, method=6)
        print(file.relative_to(ROOT), out.size, round(file.stat().st_size / 1024), "KB")


main()
