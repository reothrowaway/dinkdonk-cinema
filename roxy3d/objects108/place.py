"""Put a job 108 object into its room scene: cut the paving, join the room's light links, choose the GPU."""
import bpy, bmesh, importlib
from mathutils import Vector


def device(s):
    p = bpy.context.preferences.addons['cycles'].preferences
    for t in ('OPTIX', 'CUDA'):
        try:
            p.compute_device_type = t
            p.get_devices()
            if any(d.type == t for d in p.devices):
                for d in p.devices:
                    d.use = d.type == t
                s.cycles.device = 'GPU'
                print('GPU', t)
                return
        except TypeError:
            pass


def cut(rect):
    """Remove the paving, its snow and its dirt inside u0..u1, v0..v1 (top faces near street level only)."""
    u0, u1, v0, v1 = rect
    s = bpy.context.scene
    dg = bpy.context.evaluated_depsgraph_get()
    done = []
    for o in list(s.objects):
        if o.type not in ('MESH', 'CURVE') or o.hide_render or o.name.startswith('108'):
            continue
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        lo = [min(p[i] for p in bb) for i in range(3)]
        hi = [max(p[i] for p in bb) for i in range(3)]
        if hi[0] < u0 or lo[0] > u1 or hi[1] < -v1 or lo[1] > -v0 or lo[2] > .05 or hi[2] < -.13:
            continue
        if any(k in o.name for k in ('cloud sky', 'D5 ', 'D10 ', 'P8 wet gutter', 'lamp strings', 'miniature bulb')):
            continue
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        me.transform(o.matrix_world)
        bm = bmesh.new()
        bm.from_mesh(me)
        n = len(bm.faces)
        near = lambda f: all(-.14 < v.co.z < .05 for v in f.verts)
        for co, no in (((u0, 0, 0), (1, 0, 0)), ((u1, 0, 0), (1, 0, 0)), ((0, -v0, 0), (0, 1, 0)), ((0, -v1, 0), (0, 1, 0))):
            fs = [f for f in bm.faces if near(f)]
            geo = list({v for f in fs for v in f.verts}) + list({e for f in fs for e in f.edges}) + fs
            bmesh.ops.bisect_plane(bm, geom=geo, plane_co=co, plane_no=no)
        kill = []
        for f in bm.faces:
            c = f.calc_center_median()
            if near(f) and u0 < c.x < u1 and -v1 < c.y < -v0:
                kill.append(f)
        if kill:
            bmesh.ops.delete(bm, geom=kill, context='FACES')
            bm.to_mesh(me)
            new = bpy.data.objects.new(o.name + ' cut108', me)
            for col in o.users_collection:
                col.objects.link(new)
            link(new, like=o)
            o.hide_render = True
            o.hide_viewport = True
            done.append((o.name, len(kill)))
        bm.free()
    print('CUT', done)


def receivers():
    return {l.light_linking.receiver_collection for l in bpy.context.scene.objects
            if l.type == 'LIGHT' and l.light_linking.receiver_collection}


def link(new, like):
    for c in receivers():
        if like.name in c.objects:
            i = list(c.objects).index(like)
            state = c.collection_objects[i].light_linking.link_state
            if new.name not in c.objects:
                c.objects.link(new)
            c.collection_objects[-1].light_linking.link_state = state


# The object is lit like this neighbour in each room.
LIKE = {'subway': 'D5 cabbage crate slat', 'cart': 'Front and cross aisle carpet'}


def install(kind, hole=True):
    m = importlib.import_module(kind)
    if hole and hasattr(m, 'HOLE'):
        cut(m.HOLE)
    col = m.build()
    like = bpy.context.scene.objects[LIKE[kind]]
    names = m.LINKS if hasattr(m, 'LINKS') else None
    for o in col.objects:
        if o.type == 'MESH':
            if names is None:
                link(o, like)
            else:
                for c in receivers():
                    if c.name in names:
                        c.objects.link(o)
    bpy.context.view_layer.update()
    print('INSTALLED', kind, len(col.objects), sum(len(o.data.polygons) for o in col.objects if o.type == 'MESH'))
    return col
