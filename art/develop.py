"""Splits a picture from Blender into its paint and its light."""
import numpy as np
import OpenEXR
from scipy.ndimage import distance_transform_edt, gaussian_filter, zoom

LIGHTS = ("morning", "evening", "sky", "lamps")
# Less than this part of all the light together reaches only what something stands on. The deepest shade gets more.
COVERED = 0.1

linear = lambda c: np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
gamma = lambda c: np.where(c <= 0.0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - 0.055)


def read(path, lights=LIGHTS):
    with OpenEXR.File(str(path), separate_channels=True) as exr:
        ch = {k: v.pixels.astype(np.float32) for part in exr.parts for k, v in part.channels.items()}
    get = lambda name: np.stack([next(v for k, v in ch.items() if k.endswith(f"{name}.{c}")) for c in "RGB"], -1)
    alpha = next(v for k, v in ch.items() if k.endswith("Combined.A"))
    return get("Diffuse Color"), alpha, [get(f"Combined_{name}") for name in lights]


def blocks(a, n):
    h, w = a.shape[0] // n, a.shape[1] // n
    return a[: h * n, : w * n].reshape(h, n, w, n, *a.shape[2:]).mean((1, 3))


def shrink(a, h, w):
    return np.stack([zoom(a[..., c], (h / a.shape[0], w / a.shape[1]), order=1, grid_mode=True, mode="nearest") for c in range(a.shape[-1])], -1)


def uncover(paint, lights, soft):
    """Lights a surface under what stands on it as it is beside it. The watch draws the two a little apart."""
    grey = paint.mean(-1)
    covered = (sum(lights).mean(-1) < COVERED * grey) & (grey > 0)
    if not covered.any() or covered.all():
        return lights
    blur = lambda c: gaussian_filter(np.where(covered[..., None], 0, c), (soft, soft, 0), mode="nearest")
    beside = tuple(distance_transform_edt(covered, return_distances=False, return_indices=True))
    under = np.maximum(blur(paint), 1e-4)
    return [np.where(covered[..., None], (blur(l) / under)[beside] * paint, l) for l in lights]


def develop(job):
    """The paint in sRGB with its alpha, and a small picture of each light."""
    name, path, step, by, day, level = job
    paint, alpha, lights = read(path)
    if name == "far":
        half = -paint.shape[1] // 2
        paint, alpha, lights = np.roll(paint, half, 1), np.roll(alpha, half, 1), [np.roll(a, half, 1) for a in lights]
    a, p = blocks(alpha, by), blocks(paint, by)
    full = [blocks(l, by) for l in lights]
    colour = p / np.maximum(a, 1e-3)[..., None]
    h, w = a.shape
    lh, lw = max(round(h / step), 2), max(round(w / step), 2)
    soft = step * 0.45
    if level:
        full = uncover(p, full, soft)
    blur = lambda c, s: gaussian_filter(c, (s, s, 0) if c.ndim == 3 else s, mode="nearest")
    trust = np.clip((blur(p.mean(-1), soft) + 1e-5) / 0.02, 0, 1)[..., None]
    under = [np.maximum(blur(p, s), 1e-4) for s in (soft, soft * 5)]
    small = []
    for l in full:
        near, wide = (blur(l, s) / u for s, u in zip((soft, soft * 5), under))
        small.append(shrink(near * trust + wide * (1 - trust), lh, lw))
    # Relief too fine for the light sheet goes into the paint, as daylight shows it.
    mix = sum(l * np.array(day[k]) for l, k in zip(full[:3], LIGHTS[:3])).mean(-1)
    true = mix / np.maximum(p.mean(-1), 1e-3)
    seen = blur(mix, soft) / np.maximum(blur(p.mean(-1), soft), 1e-3)
    relief = np.clip(gamma(np.clip(true, 0, 2)) / np.maximum(gamma(np.clip(seen, 0, 2)), 0.05), 0.62, 1.22)
    out = np.clip(gamma(np.clip(colour, 0, 1)) * np.where(a > 0.3, relief, 1)[..., None], 0, 1)
    return name, out, a, small
