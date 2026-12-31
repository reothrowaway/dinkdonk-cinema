"""blender -b -P preview.py -- <out dir> <samples> <view,view...> [percent]   views from the page's camera"""
import bpy, sys, math
from pathlib import Path
from mathutils import Matrix
here = Path(__file__).parent; sys.path[:0] = [str(here), str(here.parent / 'objects108')]; sys.dont_write_bytecode = True
a = sys.argv[sys.argv.index('--') + 1:]; out = Path(a[0]); spp = int(a[1]); views = a[2].split(','); pct = int(a[3]) if len(a) > 3 else 50
bpy.ops.wm.read_factory_settings(use_empty=True)
import booth, light, place
from parts import C
import os
if os.environ.get('BOOTH_BLEND'):                                       # built once by assemble.py
    import json as _j
    bpy.ops.wm.open_mainfile(filepath=os.environ['BOOTH_BLEND']); booth.PIVOTS.update(_j.loads(Path(os.environ['BOOTH_BLEND']).with_suffix('.json').read_text()))
else: booth.build(); light.build()
s = bpy.context.scene; s.render.engine = 'CYCLES'; place.device(s); light.settings(s)
s.cycles.samples = spp; s.cycles.use_denoising = True; s.render.resolution_x, s.render.resolution_y = 1920, 1080; s.render.resolution_percentage = pct
cam = bpy.data.cameras.new('page'); co = bpy.data.objects.new('page', cam); s.collection.objects.link(co); s.camera = co
cam.sensor_fit = 'VERTICAL'; cam.angle = math.radians(60); cam.clip_start = .02
V = {'seat': (booth.EYE, 0, -.48), 'right': (booth.EYE, -.75, -.6), 'left': (booth.EYE, .95, -.35), 'pc': (booth.EYE, -.55, -.32), 'pcnear': ((10.45, 5.60, 16.10), -.10, -.22), 'proj2': ((9.6, 5.5, 16.4), 1.2, -.12), 'room': ((12.6, 5.86, 19.4), .75, -.16), 'w1': ((11.6, 5.86, 17.7), -1.57, -.08), 'w2': ((11.8, 5.86, 17.6), 3.14159, -.08), 'w3': ((6.6, 5.86, 18.2), 3.14159, -.08), 'w4': ((6.6, 5.86, 18.45), 1.57, -.08), 'w5': ((5.7, 5.86, 17.4), 0, -.08), 'wallr': ((12.2, 5.86, 18.2), .05, -.02), 'bino': ((10.62, 5.98, 15.62), .02, -.10), 'room2': ((6.0, 5.86, 19.4), -.70, -.16), 'cl': ((9.05, 5.35, 15.95), 0, -.75), 'cm': ((9.50, 5.35, 15.95), 0, -.75), 'cr': ((10.12, 5.35, 15.95), 0, -.75), 'over': ((12.9, booth.F + 1.66, 19.2), .75, -.2),
     'proj': ((8.75, 5.5, 16.1), 1.25, -.12), 'keys': ((9.5, 5.35, 16.05), 0, -.95), 'hand': ((9.98, 5.25, 16.42), -.45, -.75), 'back': ((9.6, booth.F + 1.66, 16.9), math.pi, -.12)}
for v in views:
    (x, y, z), yaw, pitch = V[v]
    co.matrix_world = C @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(yaw, 4, 'Y') @ Matrix.Rotation(pitch, 4, 'X')
    s.render.filepath = str(out / (v + '.png')); bpy.ops.render.render(write_still=True); print('VIEW', v, flush=True)
print('OBJECTS', len(bpy.data.objects), 'FACES', sum(len(m.polygons) for m in bpy.data.meshes))
