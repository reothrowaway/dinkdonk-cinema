"""Small modelling kit for job 108. Coordinates everywhere: u (right), v (towards the camera), z (up), in room units."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, noise

COL = None


def begin(name):
    global COL
    COL = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(COL)
    return COL


def P(u, v, z):
    return Vector((u, -v, z))


def add(name, mesh, mat, smooth=False, bevel=0, seg=2, angle=35):
    o = bpy.data.objects.new(name, mesh)
    COL.objects.link(o)
    if mat:
        mesh.materials.append(mat)
    for p in mesh.polygons:
        p.use_smooth = smooth or bevel > 0
    if bevel:
        m = o.modifiers.new('Bevel', 'BEVEL')
        m.width = bevel
        m.segments = seg
        m.limit_method = 'ANGLE'
        m.angle_limit = math.radians(angle)
        m.harden_normals = True
    return o


def from_bm(name, bm, mat, **kw):
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return add(name, me, mat, **kw)


def box(name, u0, u1, v0, v1, z0, z1, mat, bevel=.004, taper=None, **kw):
    """taper = (du, dv): how much the bottom is pulled in on each side."""
    bm = bmesh.new()
    du, dv = taper or (0, 0)
    pts = [(u0 + du, v0 + dv, z0), (u1 - du, v0 + dv, z0), (u1 - du, v1 - dv, z0), (u0 + du, v1 - dv, z0),
           (u0, v0, z1), (u1, v0, z1), (u1, v1, z1), (u0, v1, z1)]
    vs = [bm.verts.new(P(*p)) for p in pts]
    for f in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        bm.faces.new([vs[i] for i in f])
    return from_bm(name, bm, mat, bevel=bevel, **kw)


def rod(name, a, b, r, mat, seg=12, r2=None, caps=True):
    a, b = P(*a), P(*b)
    d = b - a
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=caps, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=d.length,
                          matrix=Matrix.Translation((a + b) / 2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4())
    return from_bm(name, bm, mat, smooth=True, bevel=min(r * .18, .003), seg=1, angle=50)


def tube(name, pts, r, mat, seg=10, res=6, bez=True):
    """Round bar through points, with rounded corners."""
    c = bpy.data.curves.new(name, 'CURVE')
    c.dimensions = '3D'
    c.bevel_depth = r
    c.bevel_resolution = seg // 4 + 1
    c.use_fill_caps = True
    ps = [P(*p) for p in pts]
    path = [ps[0]]
    for i in range(1, len(ps) - 1):
        a, b, d = ps[i - 1], ps[i], ps[i + 1]
        k = min(r * 4, (b - a).length * .45, (d - b).length * .45)
        s, e = b + (a - b).normalized() * k, b + (d - b).normalized() * k
        for j in range(res + 1):
            t = j / res
            path.append(s * (1 - t) ** 2 + b * 2 * t * (1 - t) + e * t * t)
    path.append(ps[-1])
    sp = c.splines.new('POLY')
    sp.points.add(len(path) - 1)
    for q, p in zip(sp.points, path):
        q.co = (*p, 1)
    tmp = bpy.data.objects.new(name, c)
    COL.objects.link(tmp)
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp)
    return add(name, me, mat, smooth=True)


def lathe(name, u, v, prof, mat, seg=28, square=False, rot=0, smooth=True, bevel=0):
    """prof = [(radius, z)]. square makes a four-sided post with the same profile."""
    n = 4 if square else seg
    bm = bmesh.new()
    rings = []
    for r, z in prof:
        if r < 1e-5:
            rings.append([bm.verts.new(P(u, v, z))])
            continue
        q = r * (math.sqrt(2) if square else 1)
        rings.append([bm.verts.new(P(u + q * math.cos(2 * math.pi * (i + .5) / n + rot),
                                     v + q * math.sin(2 * math.pi * (i + .5) / n + rot), z)) for i in range(n)])
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            f = [a[i % len(a)], a[j % len(a)], b[j % len(b)], b[i % len(b)]]
            f = list(dict.fromkeys(f))
            if len(f) > 2:
                bm.faces.new(f)
    for r in (rings[0], rings[-1]):
        if len(r) > 2:
            bm.faces.new(r)
    return from_bm(name, bm, mat, smooth=smooth and not square, bevel=bevel)


def text(name, s, u, v, z, size, mat, depth=.004, face='v', font=None, squash=1):
    """Lettering standing on a wall that faces v (street side). u,z = center."""
    c = bpy.data.curves.new(name, 'FONT')
    c.body = s
    c.size = size
    c.extrude = depth / 2
    c.bevel_depth = depth * .12
    c.align_x = 'CENTER'
    c.align_y = 'CENTER'
    if font:
        c.font = bpy.data.fonts.load(font, check_existing=True)
    tmp = bpy.data.objects.new(name, c)
    COL.objects.link(tmp)
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp)
    lo = [min(p.co[i] for p in me.vertices) for i in range(3)]
    hi = [max(p.co[i] for p in me.vertices) for i in range(3)]
    me.transform(Matrix.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, 0)))
    me.transform(Matrix.Diagonal((squash, 1, 1, 1)))
    me.transform(Matrix.Rotation(math.pi / 2, 4, 'X'))
    me.transform(Matrix.Translation(P(u, v, z)))
    return add(name, me, mat)


def snowbar(name, a, b, w, h, mat, seed=0, step=.012, ends=True, lump=.35):
    """Snow lying along a rail or ledge: rounded section, lumpy height, thinned at the ends."""
    a, b = P(*a), P(*b)
    d = b - a
    n = max(6, int(d.length / step))
    side = d.normalized().cross(Vector((0, 0, 1))).normalized()
    m = 9
    bm = bmesh.new()
    rows = []
    for i in range(n + 1):
        t = i / n
        c = a + d * t
        k = 1 + lump * noise.noise(Vector((t * d.length * 9 + seed * 7.1, seed, .3))) + .5 * lump * noise.noise(
            Vector((t * d.length * 27 + seed * 3.3, seed, 1.7)))
        if ends:
            k *= max(.02, min(1, min(t, 1 - t) * d.length / (h * .9 + 1e-6))) ** .5
        wob = .16 * w * noise.noise(Vector((t * d.length * 7 + seed, 4.2, seed)))
        row = []
        for j in range(m):
            q = math.pi * j / (m - 1)
            y = -math.cos(q) * w / 2 * (.86 + .14 * k)
            z = math.sin(q) ** .72 * h * k
            row.append(bm.verts.new(c + side * (y + wob) + Vector((0, 0, z - .001))))
        rows.append(row)
    for r, s in zip(rows, rows[1:]):
        for j in range(m - 1):
            bm.faces.new((r[j], r[j + 1], s[j + 1], s[j]))
        bm.faces.new((r[m - 1], r[0], s[0], s[m - 1]))
    bm.faces.new(rows[0])
    bm.faces.new(rows[-1])
    return from_bm(name, bm, mat, smooth=True)


def heap(name, u, v, z, ru, rv, h, mat, seed=0, n=26):
    """A small low mound of snow with a flat, irregular foot."""
    bm = bmesh.new()
    rings = []
    m = 8
    for k in range(m):
        t = k / m
        ring = []
        for i in range(n):
            q = 2 * math.pi * i / n
            e = 1 + .2 * noise.noise(Vector((math.cos(q) * 1.7 + seed, math.sin(q) * 1.7, seed * .7)))
            r = (1 - t) * e
            zz = h * (1 - (1 - t) ** 2.2) * (1 + .3 * noise.noise(Vector((math.cos(q) * 2 * t + seed, math.sin(q) * 2, t * 3))))
            ring.append(bm.verts.new(P(u + ru * r * math.cos(q), v + rv * r * math.sin(q), z + max(0, zz) - .001)))
        rings.append(ring)
    top = bm.verts.new(P(u, v, z + h * 1.02))
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    for i in range(n):
        bm.faces.new((rings[-1][i], rings[-1][(i + 1) % n], top))
    return from_bm(name, bm, mat, smooth=True)


# --- materials ---------------------------------------------------------------------------------------------------
def material(name, color, rough=.5, metal=0, bump=0, scale=40, vary=0, emit=None, strength=0, coat=0, dark=None,
             detail=4, trans=0):
    m = bpy.data.materials.new('108 | ' + name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat
    b.inputs['Coat Roughness'].default_value = .18
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1)
        b.inputs['Emission Strength'].default_value = strength
    if bump or vary:
        geo = nt.nodes.new('ShaderNodeNewGeometry')
        n = nt.nodes.new('ShaderNodeTexNoise')
        n.inputs['Scale'].default_value = scale
        n.inputs['Detail'].default_value = detail
        nt.links.new(geo.outputs['Position'], n.inputs['Vector'])
        if vary:
            r = nt.nodes.new('ShaderNodeMapRange')
            r.inputs['From Min'].default_value = .3
            r.inputs['From Max'].default_value = .7
            mix = nt.nodes.new('ShaderNodeMix')
            mix.data_type = 'RGBA'
            lo = dark or tuple(c * (1 - vary) for c in color)
            mix.inputs['A'].default_value = (*lo, 1)
            mix.inputs['B'].default_value = (*color, 1)
            nt.links.new(n.outputs['Fac'], r.inputs['Value'])
            nt.links.new(r.outputs['Result'], mix.inputs['Factor'])
            nt.links.new(mix.outputs['Result'], b.inputs['Base Color'])
        if bump:
            k = nt.nodes.new('ShaderNodeBump')
            k.inputs['Strength'].default_value = bump
            k.inputs['Distance'].default_value = .004
            nt.links.new(n.outputs['Fac'], k.inputs['Height'])
            nt.links.new(k.outputs['Normal'], b.inputs['Normal'])
    return m


def tiles(name, a, b, grout, w, h, axis, rough=.22, vary=.12, offset=.5):
    """Glazed brick tiles laid on a vertical wall. axis = 'u' or 'v': the wall's horizontal direction."""
    m = bpy.data.materials.new('108 | ' + name)
    m.use_nodes = True
    nt = m.node_tree
    s = nt.nodes['Principled BSDF']
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    com = nt.nodes.new('ShaderNodeCombineXYZ')
    br = nt.nodes.new('ShaderNodeTexBrick')
    br.offset = offset
    nt.links.new(geo.outputs['Position'], sep.inputs[0])
    nt.links.new(sep.outputs['X' if axis == 'u' else 'Y'], com.inputs['X'])
    nt.links.new(sep.outputs['Z'], com.inputs['Y'])
    nt.links.new(com.outputs[0], br.inputs['Vector'])
    br.inputs['Color1'].default_value = (*a, 1)
    br.inputs['Color2'].default_value = (*b, 1)
    br.inputs['Mortar'].default_value = (*grout, 1)
    br.inputs['Scale'].default_value = 1
    br.inputs['Brick Width'].default_value = w
    br.inputs['Row Height'].default_value = h
    br.inputs['Mortar Size'].default_value = .0028
    br.inputs['Mortar Smooth'].default_value = .25
    nt.links.new(br.outputs['Color'], s.inputs['Base Color'])
    k = nt.nodes.new('ShaderNodeBump')
    k.invert = True
    k.inputs['Strength'].default_value = .5
    k.inputs['Distance'].default_value = .003
    nt.links.new(br.outputs['Fac'], k.inputs['Height'])
    nt.links.new(k.outputs['Normal'], s.inputs['Normal'])
    r = nt.nodes.new('ShaderNodeMapRange')
    r.inputs['To Min'].default_value = rough
    r.inputs['To Max'].default_value = .8
    nt.links.new(br.outputs['Fac'], r.inputs['Value'])
    nt.links.new(r.outputs['Result'], s.inputs['Roughness'])
    return m
