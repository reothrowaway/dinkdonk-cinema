"""blender -b --factory-startup -P build.py -- <out folder> <names or all> [render] : builds, exports vehicles.glb pieces, saves the .blend, renders a check"""
import sys, os, json, struct, math
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
sys.dont_write_bytecode = True
import bpy
import kit
import batch1
BUILD = dict(batch1.BUILD)
for more in ('batch2', 'batch3'):
    if os.path.exists(os.path.join(here, more + '.py')):
        BUILD.update(__import__(more).BUILD)
args = sys.argv[sys.argv.index('--') + 1:]
out, names = args[0], (list(BUILD) if args[1] == 'all' else args[1].split(','))
bpy.ops.wm.read_factory_settings(use_empty=True)
kit.MATS.clear()
for n in names:
    BUILD[n]()
dep = bpy.context.evaluated_depsgraph_get()


SWAY = {'limo': lambda x, s, h: (1.196 - x) / .17, 'treewagon': lambda x, s, h: ((.30 - x) / 1.35) ** 2, 'pickup': lambda x, s, h: (math.hypot(x + .52, s) - .092) / .12}   # how far a flag, fir or scarf end moves


def pieces(col):
    parts = {}
    for o in col.objects:
        ev = o.evaluated_get(dep)
        me = ev.to_mesh()
        me.calc_loop_triangles()
        m = o.data.materials[0]
        tint = (*m['tint'], m['kind'])
        loose = SWAY.get(col.name) if m['kind'] in (kit.KINDS.index('flag'), kit.KINDS.index('tree')) else None
        vs, ix, seen = parts.setdefault(o['part'], ([], [], {}))
        nor = me.corner_normals
        for t in me.loop_triangles:
            for li, vi in zip(t.loops, t.vertices):
                c, n = me.vertices[vi].co, nor[li].vector
                key = (round(c.x, 5), round(c.z, 5), round(-c.y, 5), round(n.x * 127), round(n.z * 127), round(-n.y * 127), *tint, round(127 * max(0, min(1, loose(c.x, -c.y, c.z)))) if loose else 0)
                if key not in seen:
                    seen[key] = len(vs)
                    vs.append(key)
                ix.append(seen[key])
        ev.to_mesh_clear()
    return parts


buf, views, accs, meshes, nodes, top, report = bytearray(), [], [], [], [], [], {}


def view(data, target):
    while len(buf) % 4:
        buf.append(0)
    views.append({'buffer': 0, 'byteOffset': len(buf), 'byteLength': len(data), 'target': target})
    buf.extend(data)
    return len(views) - 1


for n in names:
    col, kids, tris, box = bpy.data.collections[n], [], 0, [[9, 9, 9], [-9, -9, -9]]
    for p, (vs, ix, _) in pieces(col).items():
        pivot = (0, 0, 0)
        lo, hi = [min(v[i] for v in vs) for i in range(3)], [max(v[i] for v in vs) for i in range(3)]
        if p.startswith('axle') or p == 'spinner':
            pivot = tuple((a + b) / 2 for a, b in zip(lo, hi))
        elif p == 'doorF':
            pivot = (1.21, 0, hi[2])
        elif p == 'doorR':
            pivot = (.88, 0, hi[2])
        elif p == 'blade':
            pivot = (.84, .15, 0)
        elif p == 'turn':
            pivot = ((lo[0] + hi[0]) / 2, 0, 0) if 'turnat' not in col else (*col['turnat'],)
        for i in range(3):
            box[0][i], box[1][i] = min(box[0][i], lo[i]), max(box[1][i], hi[i])
        pos = b''.join(struct.pack('<3f', *(v[i] - pivot[i] for i in range(3))) for v in vs)
        nrm = b''.join(struct.pack('<4b', *v[3:6], v[10]) for v in vs)
        tin = b''.join(struct.pack('<4B', *v[6:10]) for v in vs)
        wide = len(vs) > 65535
        idx = struct.pack(f'<{len(ix)}{"I" if wide else "H"}', *ix)
        a = len(accs)
        accs += [{'bufferView': view(pos, 34962), 'componentType': 5126, 'count': len(vs), 'type': 'VEC3', 'min': [lo[i] - pivot[i] for i in range(3)], 'max': [hi[i] - pivot[i] for i in range(3)]},
                 {'bufferView': view(nrm, 34962), 'componentType': 5120, 'normalized': True, 'count': len(vs), 'type': 'VEC4'},
                 {'bufferView': view(tin, 34962), 'componentType': 5121, 'count': len(vs), 'type': 'VEC4'},
                 {'bufferView': view(idx, 34963), 'componentType': 5125 if wide else 5123, 'count': len(ix), 'type': 'SCALAR'}]
        meshes.append({'primitives': [{'attributes': {'POSITION': a, '_FACING': a + 1, '_TINT': a + 2}, 'indices': a + 3}]})
        nodes.append({'name': f'{n}:{p}', 'mesh': len(meshes) - 1, **({'translation': list(pivot)} if any(pivot) else {})})
        kids.append(len(nodes) - 1)
        tris += len(ix) // 3
    nodes.append({'name': n, 'children': kids})
    top.append(len(nodes) - 1)
    report[n] = {'tris': tris, 'parts': len(kids), 'min': [round(v, 3) for v in box[0]], 'max': [round(v, 3) for v in box[1]]}
g = {'asset': {'version': '2.0', 'generator': 'vehicles125/build.py'}, 'scene': 0, 'scenes': [{'nodes': top}], 'nodes': nodes, 'meshes': meshes, 'accessors': accs, 'bufferViews': views, 'buffers': [{'byteLength': len(buf)}]}
j = json.dumps(g, separators=(',', ':')).encode()
j += b' ' * (-len(j) % 4)
while len(buf) % 4:
    buf.append(0)
os.makedirs(out, exist_ok=True)
with open(os.path.join(out, 'vehicles.glb'), 'wb') as f:
    f.write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(buf)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(buf), b'BIN\0') + buf)
json.dump(report, open(os.path.join(out, 'report.json'), 'w'), indent=1)
for n in names:
    print(n, report[n])
print('glb', os.path.getsize(os.path.join(out, 'vehicles.glb')))
# the check picture: the room's view, a row of vehicles
per, gapx, gapy = 3, 2.75, 1.75
for i, n in enumerate(names):
    c, rr = i % per, i // per
    for o in bpy.data.collections[n].objects:
        o.location.x += c * gapx * .72 + rr * gapy * .72
        o.location.y += c * gapx * .72 - rr * gapy * .72
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'vehicles.blend'), compress=True)
if 'render' in args:
    from mathutils import Vector
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = 12
    sc.cycles.use_denoising = True
    sc.render.threads_mode, sc.render.threads = 'FIXED', 7
    sc.render.resolution_x, sc.render.resolution_y = 2100, 260 + 420 * math.ceil(len(names) / per)
    rows = math.ceil(len(names) / per)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    sc.collection.objects.link(cam)
    cam.data.type = 'ORTHO'
    d = Vector((1, -1, .8165)).normalized()
    mid = Vector(((per - 1) / 2 * gapx * .72 + (rows - 1) / 2 * gapy * .72, (per - 1) / 2 * gapx * .72 - (rows - 1) / 2 * gapy * .72, .35))
    cam.location = mid + d * 20
    cam.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    cam.data.ortho_scale = gapx * per * 1.0 * (1 if per * gapx > 0 else 1)
    sc.camera = cam
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0))
    fl = bpy.data.materials.new('road')
    fl.use_nodes = True
    fl.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.05, .055, .075, 1)
    bpy.context.object.data.materials.append(fl)
    w = bpy.data.worlds.new('w')
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (.42, .5, .72, 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = .8
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
    sun.data.energy, sun.data.angle = 2.2, .3
    sun.rotation_euler = (math.radians(38), math.radians(12), math.radians(60))
    sc.collection.objects.link(sun)
    sc.view_settings.view_transform = 'AgX'
    sc.render.image_settings.file_format = 'JPEG'
    sc.render.filepath = os.path.join(out, 'check.jpg')
    bpy.ops.render.render(write_still=True)
