"""blender -b -P encode.py -- <bake folder> <pack folder>   cube root of (linear / 4) as WebP, plus the meshes and json"""
import bpy, sys, shutil, numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); from fill import fill
src, dst, *only = (Path(x) if i < 2 else x for i, x in enumerate(sys.argv[sys.argv.index('--') + 1:]))   # (only: names of atlases)
dst.mkdir(parents=True, exist_ok=True)
for f in sorted(src.glob('*.npy')):
    if only and f.stem not in only: continue
    d = np.nan_to_num(np.load(f)); n = d.shape[0]
    if (d.max(2) == 0).any(): d = fill(d).astype('f4'); np.save(f, d)      # (compress.py reads it too)
    im = bpy.data.images.new(f.stem, n, n, alpha=False); im.colorspace_settings.name = 'Non-Color'
    p = np.ones((n, n, 4), 'f'); p[:, :, :3] = np.cbrt(np.clip(d / 4, 0, 1)); im.pixels.foreach_set(p.ravel())
    im.file_format = 'WEBP'; im.save(filepath=str(dst / (f.stem + '.webp')), quality=96)
    for e in ('.glb', '.json'): shutil.copy2(f.with_suffix(e), dst / (f.stem + e))
    print('[encode]', f.stem, n, (dst / (f.stem + '.webp')).stat().st_size, flush=True)

# the page's list of everything that moves or lights up, from the room as it was last assembled (assemble.py)
import os, json
room = os.environ.get('BOOTH_BLEND')
if room and (dst / 'controls.json').exists():
    piv = json.loads(Path(room).with_suffix('.json').read_text()); piv = piv.get('pivots', piv); file = dst / 'controls.json'; info = json.loads(file.read_text())
    for p in piv.values():
        if p.get('atlas') == 'stairsc': p['atlas'] = 'stairs'
    if info['pivots'] != piv: info['pivots'] = piv; file.write_text(json.dumps(info)); print('[encode] controls listed:', len(piv))
