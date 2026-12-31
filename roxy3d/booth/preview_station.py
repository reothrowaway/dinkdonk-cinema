"""Quick look at ONE station: blender -b -P preview_station.py -- <station> <out dir> [samples 16] [percent 50] [views a,b,c]
Views: front (1.6 m away), left, right (from the sides), near (0.55 m), nearl, nearr, low; or x,y,z,yaw,pitch,fov joined by ':' for your own. Its own light, only this station: about 10 s."""
import bpy, sys, math, importlib
from pathlib import Path
from mathutils import Matrix
here = Path(__file__).parent; sys.path[:0] = [str(here), str(here.parent / 'objects108')]; sys.dont_write_bytecode = True
a = sys.argv[sys.argv.index('--') + 1:]; name, out = a[0], Path(a[1]); spp = int(a[2]) if len(a) > 2 else 16; pct = int(a[3]) if len(a) > 3 else 50; views = (a[4] if len(a) > 4 else 'front,near').split(',')
bpy.ops.wm.read_factory_settings(use_empty=True)
import kit, booth, light, place as dev
from parts import *
from mathutils import Vector
kit.begin('Station'); M = booth.materials(); mod = importlib.import_module('st_' + name); PIV = mod.build(M); getattr(mod, 'lights', lambda: None)()
F = 4.2; side, mid = {'shows': ('right', 16.85), 'ropes': ('right', 18.65), 'cues': ('back', 13.40), 'people': ('back', 11.45), 'queue': ('back', 9.70), 'tube': ('back', 7.15), 'print': ('back', 5.40), 'weather': ('left', 19.40), 'lenses': ('left', 17.90), 'breakers': ('left', 16.20), 'habits': ('front', 5.60), 'dressing': ('front', 12.60)}[name]
ry = {'front': 0, 'left': math.pi / 2, 'back': math.pi, 'right': -math.pi / 2}[side]; o = {'right': (14.4, mid), 'back': (mid, 20.4), 'left': (4.4, mid), 'front': (mid, 15.1)}[side]
base = Matrix.Translation((o[0], 0, o[1])) @ Matrix.Rotation(ry, 4, 'Y')                     # x along the wall, z out of it
w = paint('test wall', (.030, .042, .066), .6); f = plain('test floor', (.10, .10, .10), .6)
for q, m in ((box('wall', -2, 2, -.05, 0, F, 6.95, w, bevel=0), 0), (box('floor', -2, 2, 0, 3, F - .05, F, f, bevel=0), 0)): place(q, C @ base @ C.inverted())
s = bpy.context.scene; s.render.engine = 'CYCLES'; dev.device(s); light.settings(s); s.cycles.samples = spp; s.cycles.use_denoising = True; s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1920, 1080, pct
for at, to, size, e, c in (((-.5, 6.85, 1.3), (0, 5.2, .1), 1.2, 34, (1, .925, .80)), ((1.4, 6.4, 2.4), (0, 5.2, .2), .6, 9, (.8, .9, 1))):
    l = bpy.data.lights.new('test', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = size, .15; l.energy = e; l.color = c; q = bpy.data.objects.new('test', l); kit.COL.objects.link(q)
    p, t = (C @ base @ Vector(x) for x in (at, to)); q.location = p; q.rotation_euler = (t - p).to_track_quat('-Z', 'Y').to_euler()
cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); s.collection.objects.link(co); s.camera = co; cam.sensor_fit = 'VERTICAL'; cam.clip_start = .02
V = {'front': (0, F + 1.5, 1.75, 0, -.12, 60), 'left': (-1.35, F + 1.6, 1.5, -.62, -.18, 60), 'right': (1.35, F + 1.6, 1.5, .62, -.18, 60), 'near': (0, F + 1.5, .95, 0, -.22, 50), 'nearl': (-.4, F + 1.45, .95, 0, -.2, 40), 'nearr': (.4, F + 1.45, .95, 0, -.2, 40), 'low': (0, F + 1.0, 1.4, 0, -.25, 60)}
for n, v in enumerate(views):
    q = V.get(v) or tuple(float(x) for x in v.split(':')); cam.angle = math.radians(q[5]); m = base if v in V else Matrix()
    co.matrix_world = C @ m @ Matrix.Translation(q[:3]) @ Matrix.Rotation(q[3], 4, 'Y') @ Matrix.Rotation(q[4], 4, 'X'); s.render.filepath = str(out / f'{name}-{v if v in V else n}.png'); bpy.ops.render.render(write_still=True); print('VIEW', s.render.filepath, flush=True)
tri = {}
for x in kit.COL.objects:
    if x.type == 'MESH' and x.get('atlas'): e = x.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); tri[x['atlas']] = tri.get(x['atlas'], 0) + sum(len(p.vertices) - 2 for p in e.polygons)
print('TRIANGLES', tri); print('CONTROLS', len(PIV)); doc = (here / 'WALLS.md').read_text(encoding='utf-8'); i = doc.find(f'\n### {name} ('); want = [] if i < 0 else [l.split('|')[1].strip() for l in doc[i + 5:].split('\n### ')[0].splitlines()[3:] if l.startswith('| ')]
print('MISSING', [w_ for w_ in want if w_ not in PIV]); print('EXTRA', [p for p in PIV if p not in want and not p.endswith(' cover') and not p.startswith(('display ', 'bar ', 'lamp ', 'crt '))])
