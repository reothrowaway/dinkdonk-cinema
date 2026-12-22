"""python finish.py subway|cart : denoise the noisy bakes, write the page's pack into roxy3d/three/props108."""
import sys, json, hashlib, shutil, struct, zlib, numpy as np
from pathlib import Path
class nd:
    @staticmethod
    def median_filter(a, n): return np.median(np.stack([np.roll(a, (y, x), (0, 1)) for y in (-1, 0, 1) for x in (-1, 0, 1)]), 0)
    @staticmethod
    def gaussian_filter(a, s):
        k = np.exp(-np.arange(-5, 6) ** 2 / (2 * s[0] ** 2)); k /= k.sum()
        for ax in (0, 1):
            p = np.pad(a, [(5, 5) if i == ax else (0, 0) for i in range(3)], 'edge')
            a = sum(w * np.take(p, range(i, i + a.shape[ax]), ax) for i, w in enumerate(k))
        return a
kind = sys.argv[1]; here = Path(__file__).parent; src = here / 'bk'
dst = here.parents[1] / 'three' / 'props108'; dst.mkdir(exist_ok=True)
gain = float(sys.argv[2]) if len(sys.argv) > 2 else 1
def png(path, d, scale):
    q = np.rint(np.sqrt(np.clip(d / scale, 0, 1)) * 255).astype('u1')
    ch = lambda t, x: struct.pack('>I', len(x)) + t + x + struct.pack('>I', zlib.crc32(t + x))
    raw = b''.join(b'\0' + r.tobytes() for r in q[::-1])
    path.write_bytes(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', d.shape[1], d.shape[0], 8, 2, 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw, 6)) + ch(b'IEND', b''))
def clean(x, guide, sig=1.6, rng=.10):
    """joint bilateral on log light, guided by normal and albedo, so nothing bleeds between surfaces"""
    x = x.astype('f4'); L = np.log(x + .004); w = np.zeros(x.shape[:2]); acc = np.zeros_like(L); R = 4
    med = np.stack([nd.median_filter(L[..., i], 3) for i in range(3)], -1)
    L = np.where(np.abs(L - med) > .7, med, L)                       # single hot pixels
    for dy in range(-R, R + 1):
        for dx in range(-R, R + 1):
            g = np.roll(guide, (dy, dx), (0, 1)); l = np.roll(med, (dy, dx), (0, 1))
            k = np.exp(-(dx * dx + dy * dy) / (2 * sig * sig) - ((g - guide) ** 2).sum(-1) / (2 * rng * rng) - ((l - med) ** 2).mean(-1) / (2 * .35 ** 2))
            acc += np.roll(L, (dy, dx), (0, 1)) * k[..., None]; w += k
    return np.clip(np.exp(acc / w[..., None]) - .004, 0, None)
np.seterr(all='ignore')
guide = np.concatenate([np.load(src / f'{kind}-normal.npy'), .5 * np.load(src / f'{kind}-albedo.npy')], -1).astype('f4')
maps = {}
def put(path):
    h = hashlib.sha256(path.read_bytes()).hexdigest()[:12]; f = dst / f'{path.stem}-{h}.png'; shutil.move(path, f); return f.name
def state(tag):
    out = {}
    for m, key in (('light', 'lightMap'), ('gloss', 'glossy')):
        x = np.load(src / f'{tag}-{m}.npy') * gain
        if kind == 'subway': x = x / np.sqrt(1 + (x.max(-1, keepdims=True) / (1.5 if m == 'light' else .7)) ** 2)      # no glare round the stair lamp
        c = clean(x, guide); print(tag, m, 'mean', x.mean(), 'noise', np.abs(x - c).mean() / x.mean())
        p = dst / f'{tag}-{m}.png'; png(p, c, 4); out[key] = put(p)
    return out
for old in dst.glob(f'{kind}*'): old.unlink()
for m, key in (('base', 'baseColor'), ('emit', 'emissive')):
    p = dst / f'{kind}-{m}.png'; shutil.copy(src / f'{kind}-{m}.png', p)
    if m == 'base' and kind == 'cart': png(p, np.load(src / 'cart-albedo.npy') * .62, 1)      # deeper colors: the hall's shader adds its own fill
    if m == 'base' and kind == 'subway':                               # the night street swallows dark green: a lighter enamel
        q = np.load(src / 'subway-albedo.npy'); g = (q[..., 1] > q[..., 0] * 1.9) & (q[..., 1] > q[..., 2] * 1.15)
        png(p, np.where(g[..., None], np.clip(q * np.array([1.9, 2.5, 2.1], 'f4'), 0, 1), q), 1)
    if m == 'emit' and len(sys.argv) > 3:                             # the page dims the street at night, its lamps are stronger
        glow = float(sys.argv[3])
        raw = p.read_bytes(); w, h = struct.unpack('>II', raw[16:24]); pos, z = 8, b''
        while pos < len(raw):
            n = struct.unpack('>I', raw[pos:pos + 4])[0]
            if raw[pos + 4:pos + 8] == b'IDAT': z += raw[pos + 8:pos + 8 + n]
            pos += n + 12
        a = np.frombuffer(zlib.decompress(z), 'u1').reshape(h, 1 + w * 3)[:, 1:].reshape(h, w, 3)[::-1]
        e = (a / 255.) ** 2 * 16
        e = np.where(e.max(-1, keepdims=True) > 4, e * .35, e)          # the stair lamp's own lens, seen under the sign
        q = np.load(src / 'subway-albedo.npy'); r_, g_, b_ = q[..., 0], q[..., 1], q[..., 2]
        rim = (r_ > .5) & (g_ > r_ * .74) & (g_ < r_ * .9) & (b_ < r_ * .52)      # painted step edges: a little light of their own, so the flight reads
        png(p, e * glow + rim[..., None] * q * .16, 16)
    maps[key] = put(p)
one = dict(maps); one.update(state(kind))
if (src / f'{kind}-down-light.npy').exists(): one['down'] = {**maps, **state(kind + '-down')}
A, B = (nd.gaussian_filter(np.load(src / f'{kind}-floor{x}.npy'), (1.6, 1.6, 0)) for x in 'AB')
r = np.clip(((A + .0005) / (B + .0005)) ** (1.7 if kind == 'cart' else 1), 0, 2)      # the page's floor is flatter lit: a firmer shadow
n = r.shape[0]; e = np.minimum.outer(np.minimum(np.arange(n), n - 1 - np.arange(n)), np.full(n, n)); e = np.minimum(e, e.T) / (n * .06)
r = 1 + (r - 1) * np.clip(e, 0, 1)[..., None]                          # fades out before the map ends
p = dst / f'{kind}-floor.png'; png(p, r / 2, 1); floor = put(p)
g = src / f'{kind}.glb'; h = hashlib.sha256(g.read_bytes()).hexdigest()[:12]; shutil.copy(g, dst / f'{kind}-{h}.glb')
import time
j = dst / 'props.json'; spec = json.loads(j.read_text()) if j.exists() else {}
spec[kind] = {'model': f'{kind}-{h}.glb', 'maps': one, 'floor': floor}
j.write_text(json.dumps(spec, indent=1), newline='\n'); print(json.dumps(spec[kind], indent=1), 'floor ratio', r.min(), r.max())
