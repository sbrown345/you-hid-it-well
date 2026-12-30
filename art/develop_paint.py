"""Saves a picture the way the watch keeps paint: 255 colours, and one that is clear."""
from pathlib import Path

import numpy as np
from PIL import Image


def solid_part(solid):
    """The rows and columns of a picture that have anything in them."""
    if not solid.any():
        return np.s_[:1, :1]
    rows, columns = np.where(solid.any(1))[0], np.where(solid.any(0))[0]
    return np.s_[int(rows[0]):int(rows[-1]) + 1, int(columns[0]):int(columns[-1]) + 1]


def corner(part):
    """Where a part of a picture starts, as source/Shop.mc reads it."""
    return (part[1].start or 0) << 8 | (part[0].start or 0)


def even(colours):
    """Colours in the middle of the watch's 16-bit steps, which pack much smaller than any others.

    Only for pictures the game copies into a 16-bit buffer: there they come out the same, whether the watch rounds or cuts off.
    """
    out = colours // np.array((8, 4, 8), np.uint8) * np.array((8, 4, 8), np.uint8) + np.array((3, 1, 3), np.uint8)
    out[(colours < (8, 4, 8)).all(-1)] = 0
    return out


def save_paint(path, colour, alpha, colours=255):
    clear = alpha < 0.5
    flat = Image.fromarray((colour * 255).round().astype(np.uint8))
    pixels = np.asarray(flat)
    sample = pixels[~clear] if clear.any() else pixels.reshape(-1, 3)
    if not len(sample):
        sample = np.zeros((1, 3), np.uint8)
    few = Image.fromarray(sample[None]).quantize(colours, Image.Quantize.MEDIANCUT, kmeans=1, dither=Image.Dither.NONE)
    index = np.asarray(flat.quantize(palette=few, dither=Image.Dither.NONE)).copy()
    palette = few.getpalette()[: colours * 3]
    palette += [0] * (768 - len(palette))
    if clear.any():
        index[clear] = 255
    im = Image.fromarray(index, "P")
    im.putpalette(palette)
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    im.save(path, optimize=True, **(dict(transparency=255) if clear.any() else {}))
