"""blender -b room.blend -P bake.py -- subway|cart up|down size samples out [passes]
Bakes one prop inside its lit room: base, light, gloss, emit as linear sqrt PNG, a floor ratio map and the GLB."""
import bpy, bmesh, sys, json, struct, zlib, time, numpy as np
from pathlib import Path
here = Path(__file__).parent
sys.path.insert(0, str(here)); sys.dont_write_bytecode = True
a = sys.argv[sys.argv.index('--') + 1:]
kind, state, N, samples, out = a[0], a[1], int(a[2]), int(a[3]), Path(a[4]).resolve()
passes = a[5].split(',') if len(a) > 5 else ['base', 'emit', 'gloss', 'light', 'floor', 'glb']
out.mkdir(parents=True, exist_ok=True)
import place, importlib
from mathutils import Vector
s = bpy.context.scene
if kind == 'cart': s.frame_set(2 if state == 'down' else 1)
col = place.install(kind)
mod = importlib.import_module(kind)
place.device(s)
dg = bpy.context.evaluated_depsgraph_get()
parts = [o for o in col.objects if o.type == 'MESH']
members = [c for c in place.receivers() if parts[0].name in c.objects]
bm = bmesh.new(); mats = []
for o in parts:
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
    me.transform(o.matrix_world)
    k = len(mats) if o.data.materials[0] not in mats else mats.index(o.data.materials[0])
    if k == len(mats): mats.append(o.data.materials[0])
    for p in me.polygons: p.material_index = k
    bm.from_mesh(me)
    o.hide_render = True; o.hide_set(True)
if kind == 'subway':      # nobody sees the earth side of the walls
    m = mod
    def buried(f):
        c, n = f.calc_center_median(), f.normal
        u, v = c.x, -c.y
        return c.z < -.03 and not (m.U0 - .76 < u < m.U1 + .001 and m.IV0 - .003 < v < m.IV1 + .003) or c.z < -.03 and n.z < -.9 and c.z < -m.DEEP
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if buried(f)], context='FACES')
me = bpy.data.meshes.new('prop108-' + kind)
bm.to_mesh(me); bm.free()
for m_ in mats: me.materials.append(m_)
obj = bpy.data.objects.new('Prop108 ' + kind, me)
s.collection.objects.link(obj)
for c in members: c.objects.link(obj)
bpy.ops.object.select_all(action='DESELECT')
obj.select_set(True); bpy.context.view_layer.objects.active = obj
while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
me.uv_layers.new(name='UVMap')
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0, area_weight=0, correct_aspect=False, scale_to_bounds=False)
bpy.ops.uv.average_islands_scale()
bpy.ops.uv.pack_islands(rotate=True, margin_method='FRACTION', margin=2.0 / N, shape_method='CONCAVE' if len(me.polygons) < 40000 else 'AABB')
bpy.ops.object.mode_set(mode='OBJECT')
tris = sum(len(p.vertices) - 2 for p in me.polygons)
uvs = np.empty(len(me.loops) * 2, 'f'); me.uv_layers[0].data.foreach_get('uv', uvs); uvs = uvs.reshape(-1, 2)
info = {'triangles': tris, 'uv': [float(uvs.min()), float(uvs.max())], 'materials': len(mats)}
s.cycles.use_denoising = False; s.cycles.use_adaptive_sampling = False
s.render.use_motion_blur = False
s.render.bake.margin = 4; s.render.bake.margin_type = 'EXTEND'
def target(o, im):
    for m_ in o.data.materials:
        nt = m_.node_tree
        n = nt.nodes.get('BakeTarget') or nt.nodes.new('ShaderNodeTexImage')
        n.name = 'BakeTarget'; n.image = im; nt.nodes.active = n
def bake(o, kind_, n, spp, view='ABOVE_SURFACE', **kw):
    t = time.time()
    im = bpy.data.images.new(kind_, n, n, float_buffer=True, alpha=False); im.colorspace_settings.name = 'Non-Color'
    target(o, im); s.cycles.samples = spp; s.render.bake.view_from = view
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    assert 'FINISHED' in bpy.ops.object.bake(type=kind_, use_clear=True, **kw)
    p = np.empty(n * n * 4, 'f'); im.pixels.foreach_get(p)
    p = p.reshape(n, n, 4)[:, :, :3].copy(); bpy.data.images.remove(im)
    print('BAKED', kind_, n, spp, round(time.time() - t, 1), 's mean', p.mean(), 'max', p.max(), flush=True)
    return p
def png(name, d, scale):
    q = np.rint(np.sqrt(np.clip(d / scale, 0, 1)) * 255).astype('u1')
    ch = lambda t, x: struct.pack('>I', len(x)) + t + x + struct.pack('>I', zlib.crc32(t + x))
    raw = b''.join(b'\0' + r.tobytes() for r in q[::-1])
    (out / name).write_bytes(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', d.shape[1], d.shape[0], 8, 2, 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw, 6)) + ch(b'IEND', b''))
tag = kind + ('-down' if state == 'down' else '')
if 'base' in passes:
    b = bake(obj, 'DIFFUSE', N, 8, pass_filter={'COLOR'}); png(tag + '-base.png', b, 1); np.save(out / (tag + '-albedo.npy'), b)
    nrm = bake(obj, 'NORMAL', N, 8); np.save(out / (tag + '-normal.npy'), nrm)
if 'emit' in passes: png(tag + '-emit.png', bake(obj, 'EMIT', N, 8), 16)
if 'light' in passes: np.save(out / (tag + '-light.npy'), bake(obj, 'DIFFUSE', N, samples, pass_filter={'DIRECT', 'INDIRECT'}))
if 'gloss' in passes:
    s.cycles.sample_clamp_direct = 12; s.cycles.sample_clamp_indirect = 6
    np.save(out / (tag + '-gloss.npy'), bake(obj, 'GLOSSY', N, max(32, samples // 2), 'ACTIVE_CAMERA', pass_filter={'DIRECT', 'INDIRECT', 'COLOR'}))
    s.cycles.sample_clamp_direct = 0; s.cycles.sample_clamp_indirect = 10
if 'floor' in passes:
    u0, u1, v0, v1, z = mod.FLOOR
    fm = bpy.data.meshes.new('floor108'); fm.from_pydata([(u0, -v1, z), (u1, -v1, z), (u1, -v0, z), (u0, -v0, z)], [], [(0, 1, 2, 3)])
    fm.uv_layers.new(name='UVMap')
    for i, uv in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): fm.uv_layers[0].data[i].uv = uv
    w = bpy.data.materials.new('floor108'); w.use_nodes = True; w.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0
    fm.materials.append(w); fo = bpy.data.objects.new('floor108', fm); s.collection.objects.link(fo)
    place.link(fo, bpy.context.scene.objects[place.LIKE[kind]]); fo.visible_diffuse = fo.visible_shadow = fo.visible_glossy = False
    A = bake(fo, 'DIFFUSE', 512, samples, pass_filter={'DIRECT', 'INDIRECT'})
    obj.hide_render = True
    for o in col.objects: o.hide_render = True
    B = bake(fo, 'DIFFUSE', 512, samples, pass_filter={'DIRECT', 'INDIRECT'})
    obj.hide_render = False
    np.save(out / (tag + '-floorA.npy'), A); np.save(out / (tag + '-floorB.npy'), B)
if 'glb' in passes and state == 'up':
    g = bpy.data.materials.new('prop108-' + kind); me.materials.clear(); me.materials.append(g)
    for p in me.polygons: p.material_index = 0
    l2 = me.uv_layers.new(name='Light'); l2.data.foreach_set('uv', uvs.ravel())
    bpy.ops.object.select_all(action='DESELECT'); obj.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(out / (kind + '.glb')), export_format='GLB', use_selection=True, export_normals=False, export_materials='EXPORT', export_yup=True, export_apply=False, export_animations=False)
    info['glb'] = (out / (kind + '.glb')).stat().st_size
(out / (tag + '-info.json')).write_text(json.dumps(info)); print('INFO', info, flush=True)
