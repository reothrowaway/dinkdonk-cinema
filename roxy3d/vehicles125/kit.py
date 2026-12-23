"""Street vehicle kit (Brief 125). Local coordinates everywhere: x forward, s to the vehicle's right (the camera's side when it drives
to the lower right), h up from the road, in room units (a sedan is 1.75 long, 0.79 wide, 0.42 high).
Every object carries a tint and a kind; the page's shader (shared/three-traffic.js) turns the kind into paint, chrome, lamp..."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, noise

KINDS = ['matte', 'paint', 'chrome', 'glass', 'snow', 'head', 'tail', 'amber', 'beaconA', 'beaconB', 'warm', 'bulb', 'satin', 'flag', 'tree', 'lit', 'coat', 'cabin', 'bright']
MATS = {}
COL = None
PART = 'body'
ARIAL, IMPACT = 'C:/Windows/Fonts/ariblk.ttf', 'C:/Windows/Fonts/impact.ttf'


def mat(hexa, kind='matte'):
    key = f'{hexa}|{kind}'
    if key not in MATS:
        m = bpy.data.materials.new(f'{kind} {hexa}')
        m.use_nodes = True
        b = m.node_tree.nodes['Principled BSDF']
        c = [int(hexa[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        lin = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in c]
        b.inputs['Base Color'].default_value = (*lin, 1)
        b.inputs['Roughness'].default_value = {'chrome': .18, 'glass': .12, 'paint': .3, 'coat': .3, 'satin': .45}.get(kind, .75)
        b.inputs['Metallic'].default_value = 1 if kind == 'chrome' else 0
        if kind in ('head', 'tail', 'amber', 'beaconA', 'beaconB', 'warm', 'bulb', 'lit', 'cabin', 'bright'):
            b.inputs['Emission Color'].default_value = (*lin, 1)
            b.inputs['Emission Strength'].default_value = {'lit': .5, 'head': 4, 'warm': 1.2, 'cabin': .7, 'bright': .15}.get(kind, 2)
        m['tint'] = [round(v * 255) for v in c]
        m['kind'] = KINDS.index(kind)
        MATS[key] = m
    return MATS[key]


def begin(name):
    global COL, PART
    COL = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(COL)
    PART = 'body'


def part(name):
    global PART
    PART = name


def V(x, s, h):
    return Vector((x, -s, h))


def add(me, m, smooth=False, bevel=0, seg=1, angle=35):
    o = bpy.data.objects.new(PART, me)
    COL.objects.link(o)
    me.materials.append(m)
    o['part'] = PART
    for p in me.polygons:
        p.use_smooth = bool(smooth or bevel)
    if bevel:
        b = o.modifiers.new('Bevel', 'BEVEL')
        b.width, b.segments, b.limit_method, b.angle_limit, b.harden_normals = bevel, seg, 'ANGLE', math.radians(angle), True
    return o


def bmo(bm, m, **k):
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    me = bpy.data.meshes.new('m')
    bm.to_mesh(me)
    bm.free()
    return add(me, m, **k)


def box(x0, x1, s0, s1, h0, h1, m, bevel=.006, seg=1, top=(0, 0), **k):
    """top = (dx, ds): how far the top is pulled in on each side"""
    bm = bmesh.new()
    a, b = top
    vs = [bm.verts.new(V(*p)) for p in ((x0, s0, h0), (x1, s0, h0), (x1, s1, h0), (x0, s1, h0), (x0 + a, s0 + b, h1), (x1 - a, s0 + b, h1), (x1 - a, s1 - b, h1), (x0 + a, s1 - b, h1))]
    for f in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        bm.faces.new([vs[i] for i in f])
    return bmo(bm, m, bevel=bevel, seg=seg, **k)


def pair(x0, x1, s0, s1, h0, h1, m, **k):
    """the same box on both sides, s0..s1 from the middle outwards"""
    box(x0, x1, s0, s1, h0, h1, m, **k)
    box(x0, x1, -s1, -s0, h0, h1, m, **k)


def prism(profile, w, m, bevel=.012, seg=2, angle=35, shift=0):
    """a side view (x, h) pulled across the vehicle; w = half width or a function of (x, h)"""
    f = w if callable(w) else (lambda x, h: w)
    bm = bmesh.new()
    a = [bm.verts.new(V(x, 1, h)) for x, h in profile]
    b = [bm.verts.new(V(x, -1, h)) for x, h in profile]
    bm.faces.new(a)
    bm.faces.new(b[::-1])
    n = len(a)
    for i in range(n):
        bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    if callable(w):                                                           # cut the flat sides where their width bends, so no crease runs across a panel
        x0, x1 = min(p[0] for p in profile), max(p[0] for p in profile)
        h0, h1 = min(p[1] for p in profile), max(p[1] for p in profile)
        cuts = [((0, 0, h), (0, 0, 1)) for h in (.15, .21, .30, .40, .50, .60, .70, .78, .84) if h0 + .012 < h < h1 - .012]
        cuts += [((x, 0, 0), (1, 0, 0)) for x in (x0 + .08, x0 + .16, x0 + .27, x1 - .27, x1 - .16, x1 - .08) if x0 + .5 < x1]
        for co, no in cuts:
            bmesh.ops.bisect_plane(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces), plane_co=co, plane_no=no, dist=.002)
    for v in bm.verts:
        v.co.y = -(shift + (1 if v.co.y < 0 else -1) * f(v.co.x, v.co.z))
    return bmo(bm, m, bevel=bevel, seg=seg, angle=angle)


def arches(x_rear, x_front, h, wheels, r, n=9):
    """the lower edge from front to rear with round wheel openings"""
    out = [(x_front, h)]
    for x in sorted(wheels, reverse=True):
        c = r  # axle height
        a0 = math.asin(max(-1, min(1, (h - c) / (r * 1.2))))
        for i in range(n + 1):
            q = a0 + (math.pi - 2 * a0) * i / n
            out.append((x + r * 1.2 * math.cos(q), c + r * 1.2 * math.sin(q)))
    out.append((x_rear, h))
    return out


def poly(pts, m):
    bm = bmesh.new()
    bm.faces.new([bm.verts.new(V(*p)) for p in pts])
    me = bpy.data.meshes.new('m')
    bm.to_mesh(me)
    bm.free()
    return add(me, m)


def pane(pts, w, m, off=.003):
    """a flat panel (x, h) laid on both sides of a body of half width w"""
    f = w if callable(w) else (lambda x, h: w)
    for k in (1, -1):
        poly([(x, k * (f(x, h) + off), h) for x, h in pts], m)


def rod(a, b, r, m, seg=8, r2=None):
    a, b = V(*a), V(*b)
    d = b - a
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=d.length,
                          matrix=Matrix.Translation((a + b) / 2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4())
    o = bmo(bm, m)
    for p in o.data.polygons:
        p.use_smooth = len(p.vertices) == 4
    return o


def tube(pts, r, m, seg=6):
    """a bent round bar"""
    ps = [V(*p) for p in pts]
    bm = bmesh.new()
    rows = []
    up = Vector((.123, .47, .87)).normalized()
    for i, p in enumerate(ps):
        d = (ps[min(i + 1, len(ps) - 1)] - ps[max(i - 1, 0)]).normalized()
        a = d.cross(up).normalized()
        b = d.cross(a)
        rows.append([bm.verts.new(p + a * r * math.cos(2 * math.pi * k / seg) + b * r * math.sin(2 * math.pi * k / seg)) for k in range(seg)])
    for q, t in zip(rows, rows[1:]):
        for k in range(seg):
            bm.faces.new((q[k], q[(k + 1) % seg], t[(k + 1) % seg], t[k]))
    bm.faces.new(rows[0])
    bm.faces.new(rows[-1])
    return bmo(bm, m, smooth=True)


def lathe(center, prof, m, seg=16, axis='h', smooth=True, wob=None, keep=None):
    """prof = [(radius, along)] turned round an axis through center; wob(i, k) scales a radius"""
    cx, cs, ch = center
    bm = bmesh.new()
    rings = []
    for k, (r, z) in enumerate(prof):
        def at(q, rr):
            a, b = rr * math.cos(q), rr * math.sin(q)
            p = {'h': (cx + a, cs + b, ch + z), 's': (cx + a, cs + z, ch + b), 'x': (cx + z, cs + a, ch + b)}[axis]
            return V(*(keep(*p) if keep else p))
        rings.append([bm.verts.new(at(0, 0))] if r < 1e-6 else [bm.verts.new(at(2 * math.pi * i / seg, r * (wob(i, k) if wob else 1))) for i in range(seg)])
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            f = list(dict.fromkeys([a[i % len(a)], a[(i + 1) % len(a)], b[(i + 1) % len(b)], b[i % len(b)]]))
            if len(f) > 2:
                bm.faces.new(f)
    for r in (rings[0], rings[-1]):
        if len(r) > 2:
            bm.faces.new(r)
    return bmo(bm, m, smooth=smooth)


def ball(center, r, m, seg=12, rows=7, squash=(1, 1, 1), noise_=0, seed=0):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rows, radius=1)
    c = V(*center)
    for v in bm.verts:
        k = 1 + noise_ * noise.noise(v.co * 2.1 + Vector((seed, 0, 0)))
        v.co = c + Vector((v.co.x * r * squash[0] * k, v.co.y * r * squash[1] * k, v.co.z * r * squash[2] * k))
    return bmo(bm, m, smooth=True)


def text(s, x, h, side, size, m, font=ARIAL, off=.004, stretch=1):
    """flat lettering in the middle of (x, h) on both sides, at the half width `side`"""
    for k in (1, -1):
        c = bpy.data.curves.new('t', 'FONT')
        c.body, c.size, c.align_x, c.resolution_u, c.space_line = s, size, 'CENTER', 3, .82
        c.font = bpy.data.fonts.load(font, check_existing=True)
        o = bpy.data.objects.new('t', c)
        COL.objects.link(o)
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(o)
        xs, ys = [v.co.x for v in me.vertices], [v.co.y for v in me.vertices]
        me.transform(Matrix.Translation((-(min(xs) + max(xs)) / 2, -(min(ys) + max(ys)) / 2, 0)))
        me.transform(Matrix.Diagonal((stretch, 1, 1, 1)))
        me.transform(Matrix.Rotation(math.pi / 2, 4, 'X'))
        if k < 0:
            me.transform(Matrix.Rotation(math.pi, 4, 'Z'))
        me.transform(Matrix.Translation(V(x, k * (side + off), h)))
        me.materials.clear()
        add(me, m)


def snow(x0, x1, s0, s1, base, th, seed=0, n=(22, 10), m=None, lip=.012, ragged=.022):
    """a pillow of snow on a roof or a hood; base = height or a function of x"""
    f = base if callable(base) else (lambda x: base)
    nx, ns = n
    bm = bmesh.new()
    g = []
    for i in range(nx + 1):
        row = []
        for j in range(ns + 1):
            a, b = 2 * i / nx - 1, 2 * j / ns - 1
            e = max(abs(a), abs(b))
            x, s = (x0 + x1) / 2 + a * (x1 - x0) / 2, (s0 + s1) / 2 + b * (s1 - s0) / 2
            q = noise.noise(Vector((x * 6 + seed * 9.7, s * 6, seed)))
            t = noise.noise(Vector((x * 15 + seed * 3.1, s * 15, seed + 4)))
            z = f(x) + th * (1 - (abs(a) ** 7)) * (1 - (abs(b) ** 5)) * (1 + .38 * q + .2 * t)
            if e > .999:
                pull = ragged * (.6 + 1.3 * noise.noise(Vector((x * 11 + seed, s * 11, 7.7))))
                x -= math.copysign(pull, a) * (abs(a) > .999)
                s -= math.copysign(pull, b) * (abs(b) > .999)
                z = f(x) - lip * (.6 + t)
            row.append(bm.verts.new(V(x, s, z)))
        g.append(row)
    for i in range(nx):
        for j in range(ns):
            bm.faces.new((g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]))
    return bmo(bm, m or mat('dfe6f2', 'snow'), smooth=True)


def axle(name, x, r, track, tw=.075, cap='chrome', white=False, holes=5):
    """two wheels on one axle, a part of its own that the page turns"""
    old = PART
    part(name)
    rub, rim = mat('17181b'), mat('b9bec6', 'chrome') if cap == 'chrome' else mat(cap, 'satin')
    rod((x, -track + .02, r), (x, track - .02, r), .016, mat('26282d'), seg=6)
    for k in (1, -1):
        s = k * track
        prof = [(r * .55, -tw), (r * .9, -tw), (r, -tw * .75), (r, -tw * .25), (r * .9, 0), (r * .66, 0), (r * .62, -.012)]
        lathe((x, s, r), [(a, k * b) for a, b in prof], rub, seg=20, axis='s')
        if white:
            lathe((x, s, r), [(r * .87, k * .0025), (r * .7, k * .0025)], mat('e8e4da'), seg=20, axis='s')
        lathe((x, s, r), [(r * .64, -k * .013), (r * .5, -k * .004), (r * .2, -k * .001), (r * .16, k * .012), (0, k * .014)], rim, seg=14, axis='s')
        for i in range(holes):
            q = 2 * math.pi * i / holes
            cx, ch = x + r * .4 * math.cos(q), r + r * .4 * math.sin(q)
            poly([(cx + r * .09 * math.cos(p), s + k * .0015, ch + r * .09 * math.sin(p)) for p in (0, 1.05, 2.1, 3.14, 4.19, 5.24)], mat('202227'))
    part(old)


def lamp(x, s, h, w, t, kind='head', color='fff0cf', bezel=True, depth=.012):
    """a lamp in the nose (x > 0) or the tail (x < 0), both sides"""
    d = math.copysign(1, x)
    for k in (1, -1):
        c = k * s
        if bezel:
            box(*sorted((x - d * .02, x + d * .004)), c - w - .008, c + w + .008, h - t - .008, h + t + .008, mat('aeb4bd', 'chrome'), bevel=.004)
        box(*sorted((x, x + d * depth)), c - w, c + w, h - t, h + t, mat(color, kind), bevel=.005)


def mirrors(x, s, h, m, size=(.018, .03, .045)):
    for k in (1, -1):
        rod((x, k * s, h - size[2] * .8), (x + .012, k * (s + size[1] * 1.2), h), .005, mat('17181b'), seg=5)
        c = k * (s + size[1] * 1.5)
        box(x - size[0], x + size[0], c - size[1], c + size[1], h - size[2], h + size[2], m, bevel=.007)


def grille(x, half, h0, h1, n, m=None, back=None):
    box(x - .02, x + .004, -half, half, h0, h1, back or mat('121417'), bevel=.003)
    for i in range(n):
        h = h0 + (h1 - h0) * (i + .5) / n
        box(x, x + .01, -half * .97, half * .97, h - .004, h + .004, m or mat('b9bec6', 'chrome'), bevel=0)
