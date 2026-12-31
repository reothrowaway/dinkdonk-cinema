"""blender -b -P bake.py -- <out> <atlas: far|desk|console|controls|machine|reels> <size> <samples>
Bakes one atlas of the booth with its light (scene-linear, sqrt PNG, scale in the json) and writes its meshes as GLB.
Metal shines as seen from the stool. Moving parts keep their own object, in their own axes, around the page's pivot."""
import bpy, bmesh, sys, json, math, random, struct, time, zlib
import numpy as np
from pathlib import Path
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon
here = Path(__file__).parent; sys.path[:0] = [str(here), str(here.parent / 'objects108')]; sys.dont_write_bytecode = True
out, atlas, N, spp = (lambda a: (Path(a[0]), a[1], int(a[2]), int(a[3])))(sys.argv[sys.argv.index('--') + 1:])
out.mkdir(parents=True, exist_ok=True); t0 = time.time()
say = lambda *a: print('[bake]', atlas, round(time.time() - t0, 1), 's', *a, flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
import booth, light, place
from parts import C, frame
import os
if os.environ.get('BOOTH_BLEND'):                                       # built once by assemble.py
    import json as _j
    bpy.ops.wm.open_mainfile(filepath=os.environ['BOOTH_BLEND']); booth.PIVOTS.update(_j.loads(Path(os.environ['BOOTH_BLEND']).with_suffix('.json').read_text()))
else: booth.build(); light.build()
s = bpy.context.scene; s.render.engine = 'CYCLES'; place.device(s); light.settings(s)
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
objs = [o for o in s.objects if o.type == 'MESH' and o.get('atlas') == atlas]
parts = sorted({o.get('part', '') for o in objs})
for o in s.objects:                     # these travel: their shadow at rest would stay behind
    if o.type == 'MESH' and booth.PIVOTS.get(o.get('part', ''), {}).get('kind') in ('house', 'slide', 'needle'): o.visible_shadow = False
if atlas == 'reels':                    # these turn: no loose film lying against them, and no reflections that would turn along
    for o in s.objects:
        if o.type == 'MESH' and o.get('atlas') == 'machine' and o.name.startswith('film'): o.hide_render = True
    for m in {m for o in objs for m in o.data.materials if m}:
        for n in m.node_tree.nodes if m.use_nodes else ():
            if n.type != 'BSDF_PRINCIPLED': continue
            for k, v in (('Roughness', .72), ('Coat Weight', 0)):
                for l in list(n.inputs[k].links): m.node_tree.links.remove(l)
                n.inputs[k].default_value = max(v, n.inputs[k].default_value) if v else 0
# every other moving object casts its shadow at rest; the baked mesh replaces its own originals
bm = bmesh.new(); tag = bm.faces.layers.int.new('part'); mats = []
for o in objs:
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
    w = o.matrix_world.copy(); me.transform(w)
    if w.determinant() < 0: me.flip_normals()
    k = []
    for m in me.materials:
        if m not in mats: mats.append(m)
        k.append(mats.index(m))
    for p in me.polygons: p.material_index = k[p.material_index]
    # letters are split into triangles here, around their own centre: fifteen metres from the origin rounding spoils shapes this small
    if any(len(p.vertices) > 4 for p in me.polygons):
        b0 = bmesh.new(); b0.from_mesh(me); old = []
        for f in [f for f in b0.faces if len(f.verts) > 4 and f.calc_perimeter() < .25]:
            c0 = f.calc_center_median(); vs = list(f.verts); nn = Vector()
            for a_, b_ in zip(vs, vs[1:] + vs[:1]): nn += (a_.co - c0).cross(b_.co - c0)
            new = []
            for t in tessellate_polygon([[(v.co - c0) * 100 for v in vs]]):
                q = [vs[i] for i in t]
                if len(set(q)) < 3 or b0.faces.get(q): continue
                if (q[1].co - q[0].co).cross(q[2].co - q[0].co).dot(nn) < 0: q.reverse()
                g = b0.faces.new(q); g.material_index = f.material_index; g.smooth = f.smooth; new.append(g)
            if new: old.append(f)
        bmesh.ops.delete(b0, geom=old, context='FACES_ONLY'); b0.to_mesh(me); b0.free()
    n = len(bm.faces); bm.from_mesh(me); bm.faces.ensure_lookup_table(); i = parts.index(o.get('part', ''))
    for f in bm.faces[n:]: f[tag] = i
    o.hide_render = True
full = len(bm.faces)
STATIC = ('far', 'desk', 'console', 'machine', 'stairs', 'hall', *(f'wall{n}' for n in range(1, 9)))
if atlas in STATIC:            # only what can be seen from the stool or from somewhere on the floor
    solid = bmesh.new()
    for o in s.objects:
        if o.type == 'MESH' and o.get('atlas') in STATIC:
            me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg); me.transform(o.matrix_world); solid.from_mesh(me)
    tree = BVHTree.FromBMesh(solid); solid.free(); random.seed(3)
    F = booth.F
    eyes = [Vector((booth.EYE[0] + dx, -booth.EYE[2], booth.EYE[1])) for dx in (-.1, 0, .1)] + [Vector((x, -z, F + 1.66)) for x, z in
            ((9.6, 17.6), (8.6, 17.0), (7.2, 17.2), (5.4, 16.0), (6.2, 16.6), (5.2, 18.5), (7.0, 19.4), (9.8, 19.4), (12.4, 19.4), (13.6, 17.8), (13.5, 16.0), (12.6, 15.8), (12.5, 17.6), (10.7, 16.7), (8.9, 16.5), (10.4, 18.2),
            (13.2, 16.9), (13.2, 18.7), (13.4, 19.2), (11.4, 19.1), (9.7, 19.4), (7.1, 19.0), (5.4, 19.1), (5.5, 18.4), (5.6, 17.0), (5.5, 16.2), (6.0, 16.4))]
    eyes += [Vector((x, -z, F + 1.15)) for x, z in ((13.0, 17.8), (11.4, 18.9), (13.3, 18.9), (6.4, 18.9), (5.8, 17.0), (5.6, 16.5))]
    # on the stairs, at the hall's back, down its aisles and along the front row (STAIRS.md)
    way = [(12.4, 15.55, F), (13.4, 15.55, 3.61), (14.2, 15.55, 2.88), (14.9, 15.55, 2.177), (15.6, 15.5, 2.177), (15.3, 15.3, 2.177), (15.3, 14.7, 2.177), (15.4, 13.6, 2.177), (15.4, 10.5, 1.633), (15.4, 7.0, 1.09), (15.4, 4.2, .33),
           (15.4, 1.6, .33), (12.0, 3.9, .33), (9.6, 4.6, .33), (6.0, 3.9, .33), (3.6, 4.2, .33), (1.2, 3.6, .33), (3.6, 7.6, 1.2), (3.6, 11.0, 1.74), (3.6, 14.0, 2.177), (9.6, 14.75, 2.177), (6.0, 14.75, 2.177), (12.6, 14.75, 2.177), (9.6, 9.4, 1.52)]
    eyes += [Vector((x, -z, y + 1.66)) for x, z, y in way] if atlas in ('stairs', 'hall') else [Vector((x, -z, y + 1.66)) for x, z, y in way[:8]] + [Vector((9.6, -4.4, 1.99)), Vector((13.0, -4.0, 1.99)), Vector((15.4, -8.0, 2.8))] if atlas in ('far', 'wall5') else []
    drop, turned = [], []
    for f in bm.faces:
        n, seen = f.normal.copy(), 0
        pts = [f.calc_center_median()] + ([v.co.lerp(f.calc_center_median(), .06) for v in f.verts] if f.calc_area() > 4e-5 else [])
        if len(f.verts) == 4 and max(e.calc_length() for e in f.edges) > .16:       # a long board: look at it every 12 cm
            a, b, c_, d_ = (v.co for v in f.verts); nu, nv = (max(1, math.ceil(x / .12)) for x in ((b - a).length, (d_ - a).length))
            pts += [a.lerp(b, (i + .5) / nu).lerp(d_.lerp(c_, (i + .5) / nu), (j + .5) / nv) for i in range(nu) for j in range(nv)]
        for side in (1, -1):                              # (-1: seen only from its back = it was built inside out: turn it over)
            for e in eyes:
                for p in pts:
                    d = e - p
                    if side * n.dot(d) <= 0: continue
                    L = d.length; d /= L
                    hit = tree.ray_cast(p + n * side * 2e-4 + d * 2e-4, d, L)
                    if hit[0] is None: seen = side; break
                if seen: break
            if seen: break
        if not seen: drop.append(f)
        elif seen == -1: turned.append(f)
    if turned: bmesh.ops.reverse_faces(bm, faces=turned, flip_multires=False); say('turned over', len(turned))
    bmesh.ops.delete(bm, geom=drop, context='FACES')
if atlas == 'controls' or atlas in ('wall1c', 'wall2c', 'wall3c', 'wall4c', 'stairsc'):                 # undersides nobody sees
    inv = {i: frame(*[booth.PIVOTS[n][k] for k in ('x', 'y', 'z', 'ry', 'lean')]).inverted() for i, n in enumerate(parts)}; drop = []
    for f in bm.faces:
        m = inv[f[tag]]; n = m.to_3x3() @ f.normal
        if n.z < -.9 and (m @ f.calc_center_median()).z < .02: drop.append(f)
    bmesh.ops.delete(bm, geom=drop, context='FACES')
if atlas == 'reels': bmesh.ops.dissolve_limit(bm, angle_limit=.02, verts=bm.verts, edges=bm.edges, delimit={'MATERIAL'})
say('faces', full, '->', len(bm.faces))
before = len(bm.verts); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=4e-6); say('welded', before, '->', len(bm.verts))   # (loose triangles of one letter: one island)
if atlas in STATIC:                      # the sides of printed letters: less than a millimetre high, a third of all islands
    bm.faces.ensure_lookup_table(); gone = []; todo = set(bm.faces); flat_ = {}
    while todo:                          # letters = loose little pieces of one material whose thickness is under .8 mm
        f0 = todo.pop(); piece, stack = [f0], [f0]
        while stack and len(piece) < 400:
            f = stack.pop()
            for e in f.edges:
                for g_ in e.link_faces:
                    if g_ in todo: todo.discard(g_); piece.append(g_); stack.append(g_)
        if len(piece) >= 400: continue
        big = max(piece, key=lambda f: f.calc_area()); n = big.normal; hs = [v.co.dot(n) for f in piece for v in f.verts]
        if max(hs) - min(hs) < .0008 and sum(f.calc_area() for f in piece) < 6e-4: gone += [f for f in piece if abs(f.normal.dot(n)) < .5]
    bmesh.ops.delete(bm, geom=gone, context='FACES'); say('letter sides dropped', len(gone))
me = bpy.data.meshes.new('booth-' + atlas); bm.to_mesh(me); bm.free()
for m in mats: me.materials.append(m)
obj = bpy.data.objects.new('booth-' + atlas, me); s.collection.objects.link(obj)
for o in s.objects: o.select_set(False)
obj.select_set(True); bpy.context.view_layer.objects.active = obj
me.uv_layers.new(name='UVMap')
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0, area_weight=0, correct_aspect=False, scale_to_bounds=False)
bpy.ops.uv.average_islands_scale()
# more pixels where the eye is close, fewer where nobody looks closely: by material name, times the average
WEIGHT = {'console': (('blue label', 1.6), ('raised', 1.8), ('white print', 1.6), ('black legend', 1.6), ('dark inside', .5), ('charcoal', .6)), 'controls': (('milky', .8), ('worn steel', .6)), 'machine': (('legend', 1.8), ('film', 1.6), ('steel', 1.3)),
          'desk': (('yellowed beige', 2.2), ('beige slot', 1.8), ('floppy', 2.4), ('badge', 2), ('shelf laminate', 1.5), ('crt', 1.4), ('counter laminate', 1.1), ('gray desk steel', .7), ('chair', .6), ('kick', .5)),
          'far': (('fluorescent', .5), ('duct', 1.3), ('clock', 2), ('film can', 1.3))}
for w_ in ('stairs', 'hall', *(f'wall{n}' for n in range(1, 9))): WEIGHT[w_] = WEIGHT[w_ + 'c'] = (('label tape', 1.5), ('raised', 1.7), ('print', 1.6), ('legend', 1.6), ('ink', 1.5), ('letter', 1.6), ('hand', 1.5), ('dark inside', .5))
WEIGHT['hall'] = (('ceiling void', .12), ('ceiling baffle', .35), *WEIGHT['hall'])
if atlas in WEIGHT:
    k = [next((w for n, w in WEIGHT[atlas] if n in m.name), 1) for m in mats]
    b2 = bmesh.from_edit_mesh(me); lay = b2.loops.layers.uv.active
    for f in b2.faces:
        if k[f.material_index] != 1:
            for l in f.loops: l[lay].uv *= k[f.material_index]
    bmesh.update_edit_mesh(me)
density0 = N * math.sqrt(.42 / max(1e-9, sum(p.area for p in me.polygons))); b2 = bmesh.from_edit_mesh(me); lay = b2.loops.layers.uv.active; done = set(); grown = 0
unit = math.sqrt(sum(f.calc_area() for f in b2.faces) / max(1e-12, sum(abs(sum(f.loops[i][lay].uv.cross(f.loops[(i + 1) % len(f.loops)][lay].uv) for i in range(len(f.loops)))) / 2 for f in b2.faces)))   # metres per UV unit
for f0 in b2.faces:
    if f0.index in done: continue
    isle, todo = [], [f0]; done.add(f0.index)
    while todo:
        f = todo.pop(); isle.append(f)
        for l in f.loops:
            for m_ in l.edge.link_loops:
                g_ = m_.face
                if g_.index in done: continue
                ends = {(round(x[lay].uv.x, 6), round(x[lay].uv.y, 6)) for x in (l, l.link_loop_next)}
                if ends == {(round(x[lay].uv.x, 6), round(x[lay].uv.y, 6)) for x in (m_, m_.link_loop_next)}: done.add(g_.index); todo.append(g_)
    # its mean thickness: area over half the outline's length
    A = sum(f.calc_area() for f in isle); rim = sum(e.calc_length() for f in isle for e in f.edges if sum(1 for g_ in e.link_faces if g_ in set(isle)) < 2) if len(isle) < 200 else 0
    if not rim: continue
    cs = [v.co for f in isle for v in f.verts]; span = max(max(c[i] for c in cs) - min(c[i] for c in cs) for i in range(3))
    thick = max(1e-6, 2 * A / rim * density0); k_ = min(3.5, 2.6 / thick) if thick < 2.6 and span < .016 else 1      # (letters and the like, not long thin edges)
    if k_ > 1.05:
        grown += 1
        for f in isle:
            for l in f.loops: l[lay].uv *= k_
names = {}
for f in b2.faces: names[f.material_index] = names.get(f.material_index, 0) + 1
bmesh.update_edit_mesh(me); say('small islands enlarged', grown, 'most faces:', ', '.join(f'{mats[i].name[8:]} {c}' for i, c in sorted(names.items(), key=lambda x: -x[1])[:7]))
bpy.ops.uv.pack_islands(rotate=True, margin_method='FRACTION', margin=2.5 / N, shape_method='CONCAVE' if len(me.polygons) < 90000 else 'AABB')
bpy.ops.object.mode_set(mode='OBJECT')
uv = np.empty(len(me.loops) * 2, 'f'); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
area3 = sum(p.area for p in me.polygons); area2 = 0
for p in me.polygons:
    q = uv[p.loop_start:p.loop_start + p.loop_total]; x, y = q[:, 0], q[:, 1]; area2 += abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))) / 2
density = N * math.sqrt(area2 / area3)
say('uv fill', round(area2, 3), 'pixels per metre', round(density))

cam = bpy.data.cameras.new('eye'); co = bpy.data.objects.new('eye', cam); s.collection.objects.link(co); s.camera = co
co.matrix_world = C @ Matrix.Translation(booth.EYE)
im = bpy.data.images.new('bake', N, N, float_buffer=True, alpha=False); im.colorspace_settings.name = 'Non-Color'
for m in mats:
    n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = im; m.node_tree.nodes.active = n
s.cycles.samples = max(1, spp); s.cycles.use_adaptive_sampling = False; s.cycles.use_denoising = True
s.render.bake.margin = 10; s.render.bake.margin_type = 'ADJACENT_FACES'; s.render.bake.view_from = 'ABOVE_SURFACE' if atlas == 'far' or atlas.startswith(('wall', 'stairs', 'hall')) else 'ACTIVE_CAMERA'
DIM = os.environ.get('DIM') == '1'       # the same room with only its small lamps on: how much of the light each spot keeps (three-booth.js, the light switches)
if DIM:
    for o in s.objects:
        if o.type == 'LIGHT' and o.data.name.startswith('tubes'): o.hide_render = True
    for m in bpy.data.materials:
        if 'fluorescent tube' in m.name and m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type == 'EMISSION': n.inputs['Strength'].default_value = 0
                elif n.type == 'BSDF_PRINCIPLED': n.inputs['Emission Strength'].default_value = 0
    S_ = 1024; im.scale(S_, S_); s.render.bake.margin = 3
if spp: bpy.ops.object.bake(type='COMBINED', use_clear=True, pass_filter={'EMIT', 'DIRECT', 'INDIRECT', 'DIFFUSE', 'GLOSSY', 'TRANSMISSION'})
if DIM:
    from fill import fill
    read = lambda i, n: (i.pixels.foreach_get(b := np.empty(n * n * 4, 'f')), b.reshape(n, n, 4)[:, :, :3])[1]
    dark = read(im, S_) @ np.array([.3, .6, .1], 'f'); full = np.load(out / f'{atlas}.npy') @ np.array([.3, .6, .1], 'f'); k = full.shape[0] // S_
    full = full.reshape(S_, k, S_, k).mean((1, 3)); ok = full > 1e-5; d = np.zeros((S_, S_, 3), 'f'); d[ok] = np.clip(np.sqrt(np.clip(dark[ok] / full[ok], 0, 1)), 4e-3, 1)[:, None]
    d = np.nan_to_num(fill(d)).astype('f4'); w = bpy.data.images.new('dim', S_, S_, alpha=False); w.colorspace_settings.name = 'Non-Color'; q = np.ones((S_, S_, 4), 'f'); q[:, :, :3] = d; w.pixels.foreach_set(q.ravel())
    w.file_format = 'WEBP'; w.save(filepath=str(Path(__file__).resolve().parents[1] / 'three/booth' / f'{atlas}-dim.webp'), quality=92); say('dim', S_, 'keeps', round(float((d[ok] ** 2).mean()), 3)); spp = 0; real, out = out, out / 'check'; out.mkdir(exist_ok=True)
if spp:                                 # (samples 0: only the meshes again, for the picture that is already there)
    p = np.empty(N * N * 4, 'f'); im.pixels.foreach_get(p); p = p.reshape(N, N, 4)[:, :, :3].copy()
    np.save(out / f'{atlas}.npy', p); say('baked', N, spp, 'mean', round(float(p.mean()), 4), 'p99.9', round(float(np.percentile(p, 99.9)), 2))

for o in list(s.objects):               # (the export's names must be free)
    o.name = 'built ' + o.name
# meshes: one object per part, in the pivot's own axes (Blender's), named after the page's control
g = bpy.data.materials.new('booth-' + atlas); ids = np.empty(len(me.polygons), 'i'); me.attributes['part'].data.foreach_get('value', ids)
bpy.ops.object.select_all(action='DESELECT'); info = {'pivots': booth.PIVOTS if atlas == 'controls' else {}, 'size': N, 'samples': spp, 'density': round(density), 'triangles': 0, 'parts': {}}
for i, name in enumerate(parts):
    q = bmesh.new(); q.from_mesh(me); layer = q.faces.layers.int['part']
    bmesh.ops.delete(q, geom=[f for f in q.faces if f[layer] != i], context='FACES')
    m2 = bpy.data.meshes.new(name or atlas); q.to_mesh(m2); q.free()
    if name:
        k = booth.PIVOTS[name]; m2.transform(frame(k['x'], k['y'], k['z'], k['ry'], k['lean']).inverted()); info['parts'][name] = k
    m2.materials.clear(); m2.materials.append(g); m2.attributes.remove(m2.attributes['part'])
    o = bpy.data.objects.new(name.replace('\n', ' ').strip() + (' key' if name.endswith(' ') else '') or 'booth-' + atlas, m2)
    s.collection.objects.link(o); o.select_set(True); info['triangles'] += sum(len(p.vertices) - 2 for p in m2.polygons)
bpy.ops.export_scene.gltf(filepath=str(out / f'{atlas}.glb'), export_format='GLB', use_selection=True, export_normals=False, export_materials='EXPORT', export_yup=True, export_apply=False, export_animations=False)
(out / f'{atlas}.json').write_text(json.dumps(info))
if DIM: say('same model as its picture:', (out / f'{atlas}.glb').read_bytes() == (Path(__file__).resolve().parents[1] / 'three/booth' / f'{atlas}.glb').read_bytes())   # (else: bake it again)
if 1: say('done', info['triangles'], 'triangles', (out / f'{atlas}.glb').stat().st_size, 'bytes')
