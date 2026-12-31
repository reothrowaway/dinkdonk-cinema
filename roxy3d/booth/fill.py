"""Fills the empty texels of a baked picture, for encode.py and bake.py."""
import numpy as np


def fill(d):
    """Empty texels get the colour of what lies around them (averages of ever larger neighbourhoods)."""
    w = (d.max(2) > 0).astype('f4'); levels = [(d * w[..., None], w)]
    while levels[-1][1].shape[0] > 4:
        c, a = levels[-1]; p = lambda x: x[0::2, 0::2] + x[1::2, 0::2] + x[0::2, 1::2] + x[1::2, 1::2]
        c, a = p(c), p(a); k = np.maximum(a, 1e-6); m = np.minimum(a, 1); levels.append((c / k[..., None] * m[..., None], m))
    up = levels[-1][0] / np.maximum(levels[-1][1], 1e-6)[..., None]
    for c, a in levels[-2::-1]:
        up = up.repeat(2, 0).repeat(2, 1); up = c + up * (1 - np.minimum(a, 1))[..., None]
    return up
