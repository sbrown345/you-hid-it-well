"""Saves a picture the way the watch keeps paint: 255 colours, and one that is clear."""
from pathlib import Path

import numpy as np
from PIL import Image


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
