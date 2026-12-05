"""Register native shelter snow swatches on the marquee's windward crests and rolled edge."""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image


def shelter_depth_limit(x, depths):
    """Last clean snow pixels before the sign, the dark front edge or the roof corner."""
    return np.interp(x, [89, 260, 280, 313, 345, 372, 414], depths)


def layout(source):
    v_grid, u_grid = np.indices((218, 640), dtype=float)

    def read(x, depth):
        y = 39 + .475 * (x - 90) + depth
        return source[np.rint(y).astype(int).clip(0, 307), np.rint(x).astype(int).clip(0, 487)]

    def swatch(x, depth, du, dv, scale, angle):
        # Reconstruct the camera axes before rotating. Each swatch keeps its original aspect.
        dx = du - .9 * dv
        dy = .5 * dx + dv
        cosine, sine = np.cos(angle) * scale, np.sin(angle) * scale
        sample_x = x + cosine * dx - sine * dy
        sample_depth = depth + (sine * dx + cosine * dy) - .475 * (sample_x - x)
        limit = shelter_depth_limit(sample_x, [119, 116, 91, 65, 58, 66, 39])
        clearance = np.minimum.reduce([sample_x - 89, 414 - sample_x, sample_depth - 19, limit - sample_depth])
        weight = np.clip(clearance / 9, 0, 1)
        return read(sample_x, sample_depth), weight * weight * (3 - 2 * weight)

    field = np.zeros((*v_grid.shape, 3))
    total = np.zeros(v_grid.shape)
    shoulders = [133, 217, 169, 244, 153, 225, 182]
    for v in (17, 72, 131, 186):
        for index, u in enumerate(range(-45, 721, 84)):
            du, dv = u_grid - u, v_grid - v
            weight = np.exp(-.5 * ((du / 34)**2 + (dv / 26)**2))
            x = shoulders[(index + v) % len(shoulders)]
            pixels, valid = swatch(x, 52 if v < 110 else 77, du, dv, .83, .07 * np.sin(index))
            weight *= valid
            field += weight[:, :, None] * pixels
            total += weight
    field /= np.maximum(total[:, :, None], .000001)

    # Real shelter highlights form the windward faces of the five modeled mounds.
    crests = [(48, 103, 63, 51, 349, -.36), (172, 64, 69, 55, 327, .34),
              (302, 120, 59, 46, 353, .08), (423, 58, 77, 52, 332, -.24),
              (548, 99, 67, 55, 349, .42)]
    for u, v, radius_u, radius_v, source_x, angle in crests:
        du, dv = u_grid - u, v_grid - v
        weight = np.exp(-.52 * ((du / radius_u)**2 + (dv / radius_v)**2)) * .97
        pixels, valid = swatch(source_x, 52, du, dv, .53, angle)
        field += (weight * valid)[:, :, None] * (pixels - field)

    lip_edge = 155 + 8 * np.sin(u_grid / 27) + 4 * np.cos(u_grid / 11)
    roll = np.clip((v_grid - lip_edge) / 43, 0, 1)
    roll = roll * roll * (3 - 2 * roll)
    depth = 74 + 47 * roll + 6 * np.sin(u_grid / 13)
    x = 176 + 64 * np.sin(u_grid / 53) + 20 * np.sin(u_grid / 26) + .45 * (197 - v_grid)
    field += roll[:, :, None] * (read(x, depth) - field)
    return field


def build(source, output):
    # The result stores only UV coordinates. Blender evaluates the original material,
    # packed image and physical light response for every exposure.
    image = np.asarray(Image.open(source).convert('RGB'), dtype=np.float32)
    if image.shape != (308, 488, 3):
        raise ValueError('Expected the native 488 x 308 shelter crop')
    target = layout(image)
    y, x = np.indices(image.shape[:2])
    depth = y - 39 - .475 * (x - 90)
    limit = shelter_depth_limit(x, [125, 122, 91, 65, 58, 66, 39])
    valid = (x >= 89) & (x <= 414) & (depth >= 20) & (depth <= limit)
    source_y, source_x = np.nonzero(valid)
    palette = image[valid]
    tones, inverse = np.unique(np.rint(target.reshape(-1, 3) / 1.5).astype(np.int16),
                               axis=0, return_inverse=True)
    chosen = np.empty(len(tones), np.int32)
    for begin in range(0, len(tones), 64):
        end = min(len(tones), begin + 64)
        error = np.sum((tones[begin:end, None, :] * 1.5 - palette[None, :, :])**2, axis=2)
        chosen[begin:end] = np.argmin(error, axis=1)
    ids = chosen[inverse].reshape(target.shape[:2])
    coords = np.stack((source_x[ids] + 622, source_y[ids] + 992), axis=-1).astype(np.uint16)
    np.savez_compressed(output, coords=coords)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('shelter', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    build(args.shelter, args.output)
