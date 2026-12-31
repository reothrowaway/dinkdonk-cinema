"""python compress.py <pack folder> [<bake folder>]      after encode.py: makes <atlas>.ktx2 next to every new <atlas>.webp
python compress.py --check <pack folder>               exit code 1 when a .ktx2 is missing or older art than its .webp
(python = tools/blender-5.2.3-windows-x64/5.2/python/bin/python.exe; blender -b -P compress.py -- ... works too)

BC7 blocks with every mip level, the same cube-root numbers as the .webp, for shared/three-booth-textures.js. The encoder is the
one that made the room's textures: KTX-Software 4.4.2 (UASTC, then BC7), at ~/tools/ktx-4.4.2/bin or in $KTX. No GPU.
With the bake folder the picture comes from the .npy, so the .webp's own losses stay out. Every file is unpacked again with
another decoder (OpenImageIO) and measured; the results and the .webp's hash go to bc7.json."""
import sys, os, json, struct, hashlib, subprocess, tempfile, time
import numpy as np, OpenImageIO as oiio, zstandard
from pathlib import Path
QUALITY = '2'                           # UASTC 0-4: 3 took three times as long for the same error
KTX = os.environ.get('KTX') or str(Path.home() / 'tools/ktx-4.4.2/bin/ktx.exe')
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
check = '--check' in args; args = [Path(a) for a in args if a != '--check']
pack, bake = args[0], args[1] if len(args) > 1 else None
note = pack / 'bc7.json'; sha = lambda f: hashlib.sha256(f.read_bytes()).hexdigest()
atlases = sorted(f for f in pack.glob('*.webp') if not f.stem.endswith('-dim')); old = json.loads(note.read_text()) if note.exists() else {}
if not atlases: sys.exit(f'no .webp in {pack}')
def fresh(f):
    k, o = f.with_suffix('.ktx2'), old.get(f.stem, {})
    return k.exists() and o.get('webp') == sha(f) and o.get('ktx2') == sha(k)
if check:
    bad = [f.stem for f in atlases if not fresh(f)]
    print('[compress] run compress.py again for: ' + ', '.join(bad) if bad else f'[compress] {len(atlases)} atlases up to date'); sys.exit(bool(bad))

def ktx(*a):
    r = subprocess.run([KTX, *map(str, a)], capture_output=True, text=True)
    if r.returncode: raise RuntimeError(f'ktx {a[0]}: {r.stdout}{r.stderr}')

def levels(file):                       # the blocks of every level, checked against what the page's loader expects
    b = file.read_bytes(); fmt, _, w, h, _, _, _, n, packing = struct.unpack_from('<9I', b, 12); out = []
    if fmt != 145 or packing != 2 or n != w.bit_length() or w != h: raise RuntimeError(f'{file.name}: not BC7 with zstd and all mips')
    for i in range(n):
        at, size, raw = struct.unpack_from('<3Q', b, 80 + 24 * i); s = max(1, w >> i)
        d = zstandard.ZstdDecompressor().decompress(b[at:at + size], raw)
        if len(d) != 16 * ((s + 3) // 4) ** 2: raise RuntimeError(f'{file.name}: level {i}')
        out.append(d)
    return out

def unpack(blocks, n, tmp):             # as a DDS file, which OpenImageIO decodes
    head = struct.pack('<4s7I44x8I5I5I', b'DDS ', 124, 0x81007, n, n, len(blocks), 0, 0, 32, 4, int.from_bytes(b'DX10', 'little'), 0, 0, 0, 0, 0, 0x1000, 0, 0, 0, 0, 98, 3, 0, 1, 0)
    tmp.write_bytes(head + blocks); return oiio.ImageBuf(str(tmp)).get_pixels(oiio.UINT8)

tiles = lambda a: a.reshape(a.shape[0] // 4, 4, a.shape[1] // 4, 4, -1).swapaxes(1, 2)
before = after = vram0 = vram1 = 0
print('[compress] atlas      size   webp MB  ktx2 MB  card MB before / after   error mean  p99.9  max | dark smooth blocks p99.9 | lettering p99.9 | mips mean')
for f in atlases:
    raw = bake / (f.stem + '.npy') if bake else None
    if fresh(f) and (not raw or old[f.stem]['from'] == 'npy'): print('[compress]', f.stem, 'is up to date'); continue
    t0 = time.time(); webp = oiio.ImageBuf(str(f)).get_pixels(oiio.UINT8)[..., :3]; n = webp.shape[0]; src = webp
    if n != webp.shape[1] or n & n - 1: raise RuntimeError(f'{f.name}: {webp.shape} is not a square power of two')
    if raw and raw.exists():            # (Blender's rows run from the bottom up)
        src = np.rint(np.cbrt(np.clip(np.nan_to_num(np.load(raw))[::-1] / 4, 0, 1)) * 255).astype('u1')
        if src.shape != webp.shape or np.abs(src.astype('i2') - webp).mean() > 3: print('[compress]', f.stem, 'was baked again after encode.py: using the .webp'); src = webp
    elif raw: print('[compress]', f.stem, 'has no .npy, using the .webp')
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp); s = oiio.ImageSpec(n, n, 3, oiio.UINT8); s.attribute('png:compressionLevel', 1)
        o = oiio.ImageOutput.create('a.png'); o.open(str(tmp / 'a.png'), s); o.write_image(np.ascontiguousarray(src)); o.close()
        # box: the same mips the graphics card makes from the .webp
        ktx('create', '--format', 'R8G8B8_UNORM', '--assign-tf', 'linear', '--generate-mipmap', '--mipmap-filter', 'box', '--encode', 'uastc', '--uastc-quality', QUALITY, tmp / 'a.png', tmp / 'u.ktx2')
        ktx('transcode', '--target', 'bc7', '--zstd', '19', tmp / 'u.ktx2', tmp / 'b.ktx2'); ktx('validate', tmp / 'b.ktx2')
        lv = levels(tmp / 'b.ktx2'); seen = unpack(lv[0], n, tmp / 'd.dds'); half = unpack(lv[1], n // 2, tmp / 'd.dds')
        done = (tmp / 'b.ktx2').read_bytes()
    if seen[..., 3].min() < 250: raise RuntimeError(f'{f.stem}: see-through blocks')       # (some blocks carry 254; the page's material is solid)
    seen = seen[..., :3]; used = src.max(-1) > 0; d = np.abs(seen.astype('i2') - src); e = d[used]
    # flat dark blocks show steps: how far a block's average moved. Blocks with strong contrast hold the lettering.
    a, b = tiles(src).astype('f4'), tiles(seen).astype('f4'); lo, hi = a.min((2, 3)), a.max((2, 3)); span = (hi - lo).max(-1); lit = lo.max(-1) > 0
    move = np.abs(a.mean((2, 3)) - b.mean((2, 3))).max(-1)
    dark = move[lit & (span <= 4) & (hi.max(-1) <= 40)]; letters = np.abs(a - b)[lit & (span >= 60)]
    p = lambda v: round(float(np.percentile(v, 99.9)), 2) if v.size else 0.0
    m = src.astype('f4').reshape(n // 2, 2, n // 2, 2, 3).mean((1, 3)); mm = m.max(-1) > 0
    r = {'webp': sha(f), 'ktx2': hashlib.sha256(done).hexdigest(), 'from': 'npy' if src is not webp else 'webp', 'size': n, 'bytes': len(done), 'card': sum(map(len, lv)),
         'mean': round(float(e.mean()), 3), 'p999': p(e), 'max': int(e.max()), 'dark': p(dark), 'letters': p(letters), 'mips': round(float(np.abs(half[..., :3] - m)[mm].mean()), 3)}
    if src is not webp: w = np.abs(webp.astype('i2') - src)[used]; r['webpMean'], r['webpP999'] = round(float(w.mean()), 3), p(w)
    f.with_suffix('.ktx2').write_bytes(done); old[f.stem] = r
    note.write_bytes((json.dumps({k: old[k] for k in sorted(old) if (pack / (k + '.webp')).exists()}, indent=1) + '\n').encode())
    full = sum(max(1, n >> i) ** 2 * 4 for i in range(len(lv)))
    before += f.stat().st_size; after += len(done); vram0 += full; vram1 += r['card']
    print(f"[compress] {f.stem:9}{n:6}{f.stat().st_size / 1e6:9.2f}{len(done) / 1e6:9.2f}{full / 1e6:12.1f} /{r['card'] / 1e6:6.1f}{r['mean']:16.3f}{r['p999']:7.1f}{r['max']:5}{r['dark']:14.2f}{r['letters']:22.1f}{r['mips']:16.3f}"
          + (f"   (webp itself: {r['webpMean']} / {r['webpP999']})" if 'webpMean' in r else '') + f"   {time.time() - t0:.0f} s", flush=True)
    if r['mean'] > 1 or r['dark'] > 1.5 or r['letters'] > 16: print('[compress] LOOK AT', f.stem, '- steps in the dark or rough lettering may show', flush=True)
if vram0: print(f'[compress] files {before / 1e6:.1f} -> {after / 1e6:.1f} MB, graphics memory {vram0 / 1e6:.0f} -> {vram1 / 1e6:.0f} MB')
