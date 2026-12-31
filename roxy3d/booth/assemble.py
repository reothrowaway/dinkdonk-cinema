"""blender -b -P assemble.py -- <file.blend>   builds the whole booth with its lamps ONCE and saves it, with its pivots (<file>.json).
preview.py and bake.py open that file when BOOTH_BLEND names it: building everything takes minutes, opening it seconds."""
import bpy, sys, json, time
from pathlib import Path
here = Path(__file__).parent; sys.path[:0] = [str(here), str(here.parent / 'objects108')]; sys.dont_write_bytecode = True
out = Path(sys.argv[sys.argv.index('--') + 1]); t = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True)
import booth, light, kit
# (which part takes how long)
import importlib
for n in ['room90', 'console90', 'pc90', 'projector70', 'binoculars'] + ['st_' + s for s in booth.STATIONS]:
    try: m = importlib.import_module(n)
    except ImportError: print('[assemble] not there:', n); continue
    def timed(f, n=n):
        def g(*a, **k): q = time.time(); r = f(*a, **k); print('[assemble]', n, round(time.time() - q, 1), 's', flush=True); return r
        return g
    m.build = timed(m.build)
booth.build(); light.build(); s = bpy.context.scene; light.settings(s); bpy.context.view_layer.update()
bad = [o.name for o in kit.COL.objects if o.type == 'MESH' and not o.get('atlas')]
out.parent.mkdir(parents=True, exist_ok=True); out.with_suffix('.json').write_text(json.dumps(booth.PIVOTS)); bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=False)
print('[assemble] done', round(time.time() - t, 1), 's', len(bpy.data.objects), 'objects', len(booth.PIVOTS), 'pivots, without atlas:', bad[:8], out.stat().st_size >> 20, 'MB', flush=True)
