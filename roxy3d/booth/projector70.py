"""The booth's white 15/70 large-format machine after the owner's photo (31 Dec 2026: "also have this as the projector, really detailed").
The photo shows the operator's side with the front on the left; here the front (lens) points to -z, so everything is mirrored along z.
build(mach, M): mach(o) puts an object into the 'machine' atlas, turning parts go into 'reels'; returns their pivots.
Flat work is drawn on faces: OP the operator's side (z, y), BK the back (x, y), WL the wall side (z, y), TP the top (x, z); n = out of the face."""
import bpy, bmesh, math, random
from mathutils import Matrix, Vector
from parts import *
from parts import _nodes, _mix, _noise, _range, _math, _bump
import kit

H, TAU = math.pi / 2, 2 * math.pi
F, TOP = 4.2, 6.95
XL, XR = 7.50, 8.45                              # both boxes, wall side and operator's side
L0, L1, LB, LT = 15.34, 16.66, 5.66, 6.35        # lamphouse: front, back, bottom, top
K0, K1, KB, KT = 15.25, 16.35, F + .205, 5.60    # lower cabinet
SEAM = 16.155                                    # where the lamphouse's sheets meet
LENS = (8.45, 5.45, 15.13)
TREE = (6.95, 17.35)
W70 = .070                                       # film width
XF = 8.520                                       # middle of the film on the operator's side
R = random.Random(70)

OP = lambda a, b, n=0: P(XR + n, a, b)
BK = lambda a, b, n=0: P(a, L1 + n, b)
CB = lambda a, b, n=0: P(a, K1 + n, b)
WL = lambda a, b, n=0: P(XL - n, a, b)
TP = lambda a, b, n=0: P(a, b, LT + n)
FL = lambda a, b, n=0: P(a, b, F + n)
AX = lambda a, b, n=0: P(n, a, b)                # around an axle along x, at the origin


# ---------------------------------------------------------------- materials
def _scratches(nt, col, tone, amount, scale=(9, 190, 170), rot=(.4, .2, .6), lo=.735):
    mp = nt.nodes.new('ShaderNodeMapping'); nt.links.new(nt.nodes.new('ShaderNodeNewGeometry').outputs['Position'], mp.inputs[0])
    mp.inputs['Scale'].default_value = scale; mp.inputs['Rotation'].default_value = rot
    s = _math(nt, 'MULTIPLY', _range(nt, _noise(nt, 1, 2, mp.outputs[0]), lo, lo + .025), _range(nt, _noise(nt, 5, 3), .48, .62))
    return _mix(nt, _math(nt, 'MULTIPLY', s, amount), col, tone)


def _dust(nt, col, tone, amount):
    """Dust lies on what faces the ceiling, thicker in patches."""
    s = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(nt.nodes.new('ShaderNodeNewGeometry').outputs['Normal'], s.inputs[0])
    return _mix(nt, _math(nt, 'MULTIPLY', _range(nt, s.outputs['Z'], .55, .98), _range(nt, _noise(nt, 13, 6), .28, .72, amount * .35, amount)), col, tone)


def _corner(nt, dist, lo=.85, hi=.35):
    ao = nt.nodes.new('ShaderNodeAmbientOcclusion'); ao.samples = 10; ao.inputs['Distance'].default_value = dist
    return _range(nt, ao.outputs['AO'], lo, hi)


def sheetwhite(name, color, grime=1, rough=.36):
    """Off-white enamel on sheet metal: not quite flat, yellowed in patches, hand marks, dirt in the seams, chipped rims, dust on top."""
    m, nt, b = _nodes(name)
    col = _mix(nt, _range(nt, _noise(nt, 2.6, 4), .35, .68), color, (color[0] * .93, color[1] * .90, color[2] * .80))
    col = _mix(nt, _range(nt, _noise(nt, 6.5, 7, None, 1.4), .54, .76, 0, .34 * grime), col, tuple(c * .60 for c in color))
    col = _mix(nt, _math(nt, 'MULTIPLY', _range(nt, _noise(nt, 75, 4), .60, .70), _range(nt, _noise(nt, 5, 3), .52, .66, 0, .24 * grime)), col, (.24, .21, .15))
    col = _mix(nt, _math(nt, 'MULTIPLY', _corner(nt, .016), _range(nt, _noise(nt, 30, 5), .28, .64, .25, .85 * grime)), col, (.105, .080, .052))
    col = _scratches(nt, col, (.20, .19, .17), .70 * grime)
    col = _scratches(nt, col, (.10, .095, .09), .60 * grime, (150, 7, 190), (.10, .06, .08), .75)
    chip = _math(nt, 'MULTIPLY', _range(nt, edges(nt, .0042), .03, .20), _range(nt, _noise(nt, 48, 6), .53, .60))
    col = _mix(nt, chip, col, (.075, .068, .060))
    col = _dust(nt, col, (.36, .34, .30), .75)
    nt.links.new(col, b.inputs['Base Color']); nt.links.new(_range(nt, _noise(nt, 15, 6), .3, .7, rough - .07, rough + .14), b.inputs['Roughness'])
    b.inputs['Coat Weight'].default_value = .12; b.inputs['Coat Roughness'].default_value = .22
    _bump(nt, b, _noise(nt, 3.4, 2), .55, .016)                       # the sheet gives a little between its screws
    return m


def powder(name, color=(.0078, .0078, .0084), rough=.46, wear=.8):
    """Black powder coat: grey rubs, fine scratches, bright rims where hands and cans hit it, grease near the axles, dust."""
    m, nt, b = _nodes(name)
    col = _mix(nt, _range(nt, _noise(nt, 14, 8, None, .8, .68), .50, .78, 0, .40), color, tuple(c * 1.9 + .003 for c in color))
    col = _scratches(nt, col, (.115, .115, .12), .75 * wear); col = _scratches(nt, col, (.085, .085, .09), .7 * wear, (170, 8, 190), (.12, .05, .30))
    rim = _math(nt, 'MULTIPLY', _range(nt, edges(nt, .0028), .03, .24), _range(nt, _noise(nt, 42, 6), .40, .60))
    col = _mix(nt, _math(nt, 'MULTIPLY', rim, wear), col, (.20, .20, .205))
    col = _dust(nt, col, (.085, .081, .074), .34)
    nt.links.new(col, b.inputs['Base Color']); nt.links.new(_range(nt, _noise(nt, 46, 7, rough=.7), .28, .72, rough - .07, rough + .09), b.inputs['Roughness'])
    b.inputs['Specular IOR Level'].default_value = .30; _bump(nt, b, _noise(nt, 520, 2), .16, .0005)
    return m


def woundfilm(name, cx, cz):
    """The edges of thousands of turns of film: fine rings around the deck's middle, a few light ones (splices, leader)."""
    m, nt, b = _nodes(name); s = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(nt.nodes.new('ShaderNodeNewGeometry').outputs['Position'], s.inputs[0])
    dx, dy = _math(nt, 'SUBTRACT', s.outputs[0], cx), _math(nt, 'ADD', s.outputs[1], cz)
    q = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(_math(nt, 'SQRT', _math(nt, 'ADD', _math(nt, 'MULTIPLY', dx, dx), _math(nt, 'MULTIPLY', dy, dy))), q.inputs[0])
    n1, n2 = _noise(nt, 420, 3, q.outputs[0]), _noise(nt, 60, 4, q.outputs[0])
    col = _mix(nt, _range(nt, n1, .35, .68), (.0085, .0060, .0050), (.052, .036, .027)); col = _mix(nt, _range(nt, n2, .62, .70, 0, .7), col, (.17, .145, .115))
    nt.links.new(col, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .30; b.inputs['Coat Weight'].default_value = .35; _bump(nt, b, n1, .35, .0006)
    return m


def hazard(name):
    m, nt, b = _nodes(name); s = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(nt.nodes.new('ShaderNodeNewGeometry').outputs['Position'], s.inputs[0])
    w = _math(nt, 'FRACT', _math(nt, 'MULTIPLY', _math(nt, 'ADD', s.outputs[0], s.outputs[1]), 7.2))
    col = _mix(nt, _range(nt, w, .49, .51), (.66, .43, .012), (.011, .010, .010))
    col = _mix(nt, _range(nt, _noise(nt, 26, 7), .52, .68, 0, .8), col, (.105, .105, .105))
    nt.links.new(col, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .5
    return m


# ---------------------------------------------------------------- shapes
def cube(f, a0, a1, b0, b1, n0, n1, mat, bevel=.0015, seg=1, name='part'):
    bm = bmesh.new(); v = [bm.verts.new(f(a, b, n)) for n in (n0, n1) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))]
    for q in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)): bm.faces.new([v[i] for i in q])
    return from_bm(name, bm, mat, bevel=bevel, seg=seg)


def rp(pts, r, n=4):
    """A polygon with round corners; r one radius or one per corner."""
    out = []; k = len(pts); r = r if isinstance(r, (list, tuple)) else [r] * k
    for i in range(k):
        a, b, c = Vector(pts[i - 1]), Vector(pts[i]), Vector(pts[(i + 1) % k]); u, w = (a - b), (c - b)
        if r[i] < 1e-5: out.append(tuple(b)); continue
        half = u.angle(w) / 2; t = min(r[i] / math.tan(half), u.length * .49, w.length * .49); s, e = b + u.normalized() * t, b + w.normalized() * t
        rr = t * math.tan(half); mid = b + (u.normalized() + w.normalized()).normalized() * (rr / math.sin(half)); a0 = math.atan2(*(s - mid).yx); d = (math.atan2(*(e - mid).yx) - a0 + math.pi) % TAU - math.pi
        out += [(mid.x + rr * math.cos(a0 + d * j / n), mid.y + rr * math.sin(a0 + d * j / n)) for j in range(n + 1)]
    return out


def quad(a0, a1, b0, b1): return [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]


def disc(a, b, r, n=16): return [(a + r * math.cos(TAU * i / n), b + r * math.sin(TAU * i / n)) for i in range(n)]


def _bent(me, f, name, mat, **kw):
    bm = bmesh.new(); bm.from_mesh(me); bpy.data.meshes.remove(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    for v in bm.verts: v.co = f(*v.co)
    return bm if mat is None else from_bm(name, bm, mat, **kw)


def _curve(c):
    t = bpy.data.objects.new('t', c); kit.COL.objects.link(t); me = bpy.data.meshes.new_from_object(t); bpy.data.objects.remove(t); return me


def plate(f, outer, holes, n0, n1, mat, bevel=.0012, name='plate'):
    """Sheet or plate of any outline with holes."""
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = (n1 - n0) / 2 - bevel; c.bevel_depth = bevel; c.bevel_resolution = 0; c.offset = -bevel
    for q in (outer, *holes):
        s = c.splines.new('POLY'); s.points.add(len(q) - 1); s.use_cyclic_u = True
        for p, (a, b) in zip(s.points, q): p.co = (a, b, 0, 1)
    mid = (n0 + n1) / 2; o = _bent(_curve(c), lambda a, b, n: f(a, b, n + mid), name, mat, smooth=False)
    return o


def turn(f, a, b, prof, mat, seg=24, name='round', rot=0):
    """prof = [(radius, n)] around the face's normal."""
    big = max(r for r, n in prof); seg = seg if name == 'button' else min(seg, 8 if big < .0062 else 10 if big < .0095 else 14 if big < .0165 else 18 if big < .024 else 24 if big < .034 else 40 if big < .15 else 99)
    bm = bmesh.new(); rings = []
    for r, n in prof:
        rings.append([bm.verts.new(f(a, b, n))] if r < 1e-6 else [bm.verts.new(f(a + r * math.cos(rot + TAU * i / seg), b + r * math.sin(rot + TAU * i / seg), n)) for i in range(seg)])
    for x, y in zip(rings, rings[1:]):
        for i in range(seg):
            q = list(dict.fromkeys((x[i % len(x)], x[(i + 1) % seg % len(x)], y[(i + 1) % seg % len(y)], y[i % len(y)])))
            if len(q) > 2: bm.faces.new(q)
    for q in (rings[0], rings[-1]):
        if len(q) > 2: bm.faces.new(q)
    o = from_bm(name, bm, mat, smooth=True); o.data.set_sharp_from_angle(angle=math.radians(38)); return o


def bar(a, b, r, mat, seg=14, name='bar'):
    """A round bar between two page points (x, z, y)."""
    a, b = P(*a), P(*b); q = (b - a).to_track_quat('Z', 'Y').to_matrix(); L = (b - a).length; e = min(r * .2, .002)
    return turn(lambda u, v, n: a + q @ Vector((u, v, n)), 0, 0, [(r - e, 0), (r, e), (r, L - e), (r - e, L)], mat, seg, name)


def screws(f, pts, black, slot, n=0, r=.0052, seg=8):
    """Socket button heads, all in one mesh."""
    seg = 6 if r < .0050 else seg; bm = bmesh.new()
    for a, b in pts:
        q = R.random() * TAU; rings = [[bm.verts.new(f(a + k * r * math.cos(q + TAU * i / seg), b + k * r * math.sin(q + TAU * i / seg), n + h * r)) for i in range(seg)] for k, h in (((1.0, 0), (.96, .26), (.62, .50)) if r > .0055 else ((1.0, 0), (.72, .48)))]
        for x, y in zip(rings, rings[1:]):
            for i in range(seg): bm.faces.new((x[i], x[(i + 1) % seg], y[(i + 1) % seg], y[i]))
        bm.faces.new(rings[-1])
    o = from_bm('screws', bm, black, smooth=True); o.data.set_sharp_from_angle(angle=math.radians(45)); bm = bmesh.new()
    for a, b in pts:
        q = R.random() * TAU; v = [f(a + .36 * r * math.cos(q + TAU * i / 6), b + .36 * r * math.sin(q + TAU * i / 6), n + .53 * r) for i in range(6)]
        c = bm.faces.new([bm.verts.new(x) for x in v]); c.normal_update()
        if c.normal.dot(f(a, b, n + 1) - f(a, b, n)) < 0: c.normal_flip()
    me = bpy.data.meshes.new('sockets'); bm.to_mesh(me); bm.free(); return [o, add('sockets', me, slot)]


def word(f, s, a, b, w, h, mat, n=.0004, d=1, font='arialbd', grow=0, res=2, stretch=None, gap=1.06):
    """Flat print on a face; d = -1 where a runs against the reading direction. grow fattens the letters (for outlines)."""
    c = bpy.data.curves.new('print', 'FONT'); c.body = s; c.size = 1; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.resolution_u = res; c.offset = 0; c.space_character = gap
    c.font = bpy.data.fonts.load(f'C:/Windows/Fonts/{font}.ttf', check_existing=True)
    me = _curve(c); lo = [min(p.co[i] for p in me.vertices) for i in (0, 1)]; hi = [max(p.co[i] for p in me.vertices) for i in (0, 1)]; bpy.data.meshes.remove(me)
    kx, ky = w / (hi[0] - lo[0]), h / (hi[1] - lo[1])
    if not stretch: kx = ky = min(kx, ky)
    if grow: c.offset = grow / ky
    me = _curve(c); mx, my = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2; want = f(a, b, 1) - f(a, b, 0)
    bm = _bent(me, lambda x, y, z: f(a + d * (x - mx) * kx, b + (y - my) * ky, n), 'print', None)
    for q in bm.faces:
        q.normal_update()
        if q.normal.dot(want) < 0: q.normal_flip()
    me = bpy.data.meshes.new('print'); bm.to_mesh(me); bm.free(); return add('print', me, mat)


def dashes(f, rects, mat, n=.0004):
    """Flat printed rectangles (a0, a1, b0, b1), one mesh."""
    bm = bmesh.new()
    for a0, a1, b0, b1 in rects:
        q = bm.faces.new([bm.verts.new(f(a, b, n)) for a, b in quad(a0, a1, b0, b1)]); q.normal_update()
        if q.normal.dot(f(a0, b0, n + 1) - f(a0, b0, n)) < 0: q.normal_flip()
    me = bpy.data.meshes.new('dashes'); bm.to_mesh(me); bm.free(); return add('dashes', me, mat)


def smooth(pts, n=14):
    """Page points (x, z, y) -> an even smooth line."""
    q = [Vector(P(*p)) for p in pts]; q = [q[0] * 2 - q[1]] + q + [q[-1] * 2 - q[-2]]; out = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        for i in range(n): t = i / n; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [q[-2]]


def even(line, step):
    L = [0]
    for a, b in zip(line, line[1:]): L.append(L[-1] + (b - a).length)
    n = max(2, round(L[-1] / step)); out = []; j = 0
    for i in range(n + 1):
        s = L[-1] * i / n
        while j < len(L) - 2 and L[j + 1] < s: j += 1
        out.append(line[j].lerp(line[j + 1], (s - L[j]) / max(1e-9, L[j + 1] - L[j])))
    return out


def pipe(line, r, mat, seg=12, name='hose', wob=0):
    """r = a number or a function of the ring's index."""
    bm = bmesh.new(); rows = []; side = None
    for i, p in enumerate(line):
        d = (line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]).normalized()
        if side is None: side = d.orthogonal()
        side = (side - d * side.dot(d)).normalized(); up = d.cross(side); k = r(i) if callable(r) else r
        rows.append([bm.verts.new(p + (side * math.cos(a) + up * math.sin(a)) * k * (1 + (wob * (R.random() - .5) if wob else 0))) for a in (TAU * j / seg for j in range(seg))])
    for x, y in zip(rows, rows[1:]):
        for i in range(seg): bm.faces.new((x[i], x[(i + 1) % seg], y[(i + 1) % seg], y[i]))
    bm.faces.new(rows[0]); bm.faces.new(rows[-1]); return from_bm(name, bm, mat, smooth=True)


def clampring(line, i, r, w, mat, seg=20):
    d = (line[i + 1] - line[i - 1]).normalized(); return pipe([line[i] - d * w / 2, line[i] + d * w / 2], r, mat, seg, 'clamp')


# ---------------------------------------------------------------- film
def belt(circles, x, start, end, k=9):
    """Film over rollers: circles (z, y, r, way round), from a point to a point; rows of (left, right) edges at x +- half a film."""
    c = [(*start, 0, 1)] + list(circles) + [(*end, 0, 1)]; pts = []; at = None
    for (z0, y0, r0, s0), (z1, y1, r1, s1) in zip(c, c[1:]):
        d = Vector((z1 - z0, y1 - y0)); L = d.length; t = math.atan2(d.y, d.x) - math.asin(max(-1, min(1, (s1 * r1 - s0 * r0) / L))); n = Vector((-math.sin(t), math.cos(t)))
        a, b = Vector((z0, y0)) - n * s0 * r0, Vector((z1, y1)) - n * s1 * r1
        if at is not None and r0:
            q0, q1 = math.atan2(at.y - y0, at.x - z0), math.atan2(a.y - y0, a.x - z0); w = ((q1 - q0) * s0) % TAU
            pts += [Vector((z0 + r0 * math.cos(q0 + s0 * w * i / k), y0 + r0 * math.sin(q0 + s0 * w * i / k))) for i in range(1, k)]
        pts += [a, b]; at = b
    return [(P(x - W70 / 2, *p), P(x + W70 / 2, *p)) for p in pts]


def fold(c, din, dout, r, k=8):
    """Film turned by a slanting post: comes along din, leaves along dout one post width further on (a square row before and after)."""
    din, dout = din.normalized(), dout.normalized(); N = din.cross(dout).normalized(); a = (din + dout).normalized(); b = (din - a * din.dot(a)).normalized(); run = din.dot(a) / din.dot(b)
    w = N.cross(din); tau = W70 / 2 / abs(w.dot(a))
    s = 1 if w.dot(a) > 0 else -1; w2 = a * 2 * w.dot(a) - w; m = c - N * r - din * .085; rows = [(m - w * W70 / 2, m + w * W70 / 2)]
    for i in range(k + 1):
        q = math.pi * i / k; m = c - N * r * math.cos(q) + b * r * math.sin(q) + a * r * q * run; rows.append((m - a * s * tau, m + a * s * tau))
    m += dout * .085; rows.append((m - w2 * W70 / 2, m + w2 * W70 / 2)); return rows, a


def film(rows, base, line=None, holes=None, pitch=.0713, thick=.0005, back=True):
    """A strip through rows of edge points, with frame lines and perforations as print on both sides."""
    fixed = [rows[0]]
    for a, b in rows[1:]: p = fixed[-1]; fixed.append((b, a) if (b - a).dot(p[1] - p[0]) < 0 else (a, b))
    rows = fixed; bm = bmesh.new(); vs = []; mids = [(a + b) / 2 for a, b in rows]; nor = []
    for i, (a, b) in enumerate(rows):
        d = mids[min(i + 1, len(rows) - 1)] - mids[max(i - 1, 0)]; n = d.cross(b - a); nor.append(n.normalized() if n.length > 1e-9 else nor[-1])
        n = nor[-1] * thick / 2; vs.append([bm.verts.new(x) for x in (a + n, b + n, b - n, a - n)])
    for x, y in zip(vs, vs[1:]):
        for i in range(4): bm.faces.new((x[i], x[(i + 1) % 4], y[(i + 1) % 4], y[i]))
    out = [from_bm('film', bm, base, smooth=False)]
    for step, length, bands, mat in ((pitch, .0022, ((.07, .93),), line), (.00475, .0021, ((.026, .070), (.930, .974)), holes)):
        if not mat: continue
        bm = bmesh.new(); s = step / 2; j = 0; acc = 0
        def spot(i, t, k): a, b = rows[i][0].lerp(rows[i + 1][0], t), rows[i][1].lerp(rows[i + 1][1], t); return a.lerp(b, k)
        for i in range(len(rows) - 1):
            L = (mids[i + 1] - mids[i]).length
            while s < acc + L:
                t = (s - acc) / L; t2 = min(1, t + length / L)
                for k0, k1 in bands:
                    for sg in (1, -1):
                        n = nor[i] * sg * (thick / 2 + .0004)
                        if not back and n.y > 0: continue
                        q = bm.faces.new([bm.verts.new(spot(i, u, k) + n) for u, k in ((t, k0), (t, k1), (t2, k1), (t2, k0))]); q.normal_update()
                        if q.normal.dot(n) < 0: q.normal_flip()
                s += step
            acc += L
        me = bpy.data.meshes.new('film print'); bm.to_mesh(me); bm.free(); out.append(add('film print', me, mat))
    return out


# ---------------------------------------------------------------- the machine
def build(mach, M):
    white = sheetwhite('off-white enamel', (.62, .605, .525)); frame_ = sheetwhite('frame enamel', (.60, .60, .55), 1.35, .42)
    black = powder('black powder coat'); soft = powder('black cover', (.0062, .0062, .0068), .58, .45); body = plain('black roller', (.0085, .0085, .0095), .30, coat=.25, vary=.3)
    teal = plain('teal rubber', (.0060, .098, .090), .42, coat=.12, vary=.35); tealdark = plain('dark teal rubber', (.0050, .036, .036), .40, coat=.12, vary=.35)
    hose = plain('water hose', (.0140, .0140, .0150), .40, coat=.10, vary=.4); foil = plain('exhaust hose', (.0095, .0095, .0105), .17, coat=.7, vary=.35)
    red = plain('red label', (.50, .020, .018), .45, vary=.12); paper = plain('white print', (.74, .73, .69), .55, vary=.08); redhose = plain('red coil', (.62, .016, .014), .24, coat=.5, vary=.2)
    dial = plain('dial', (.70, .69, .63), .5, vary=.10); smoke = plain('leader film', (.135, .137, .140), .16, coat=.7, vary=.35); tail = plain('film edge', (.022, .016, .013), .2, coat=.6, vary=.4); lineink = plain('frame line', (.012, .012, .013), .4); hole = plain('perforation', (.46, .46, .44), .5)
    grey = paint('blower grey', (.115, .125, .130), .42, crinkle=.15, wear=.5, dirt=.5); deckalu = metal('platter aluminium', (.46, .46, .455), .46, (.41, .405, .395), .05, .10)
    steel, chrome, brass, dark, ink = (M[k] for k in 'steel chrome brass dark ink'.split()); tape = hazard('hazard tape'); pack = woundfilm('wound film', *TREE)
    PIV = {}; t = lambda o: [mach(q) for q in o] if isinstance(o, list) else mach(o)
    sc = lambda f, pts, n=0, r=.0052, m=None: t(screws(f, pts, m or black, dark, n, r))

    def mover(name, x, y, z, objs, spin, speed):
        PIV[name] = dict(x=x, y=y, z=z, ry=0, lean=0, spin=spin, speed=speed)
        for o in objs: o['atlas'] = 'reels'; o['part'] = name; place(o, frame(x, y, z))

    def roller(name, z, y, r, x0, x1, kind='cap', speed=0, sgn=1, seg=28, skin=None):
        """A film roller on an axle along x: standoff, body with a lip at each end, bearing ring and cap; it turns if it has a speed."""
        x = (x0 + x1) / 2; L = x1 - x0; h = L / 2; f = lambda a, b, n: AX(a, b, sgn * n); s = skin or body
        if kind == 'flange':
            o = [turn(f, 0, 0, [(r, -h), (r, -h + .006), (r * .42, -h + .010), (r * .42, h - .012), (r * .96, h - .009), (r, h - .007), (r, h - .001), (r * .95, h), (r * .34, h), (r * .30, h - .004), (0, h - .004)], s, seg + 8)]
            o += [turn(f, 0, 0, [(r * .28, h - .005), (r * .28, h - .0015), (r * .24, h), (0, h)], chrome, 18), turn(f, r * .12, 0, [(r * .055, h), (0, h + .0003)], dark, 6)]
            o += [turn(f, r * .66 * math.cos(q), r * .66 * math.sin(q), [(r * .05, h), (0, h + .0004)], dark, 8) for q in (0, TAU / 3, 2 * TAU / 3)]
        else:
            o = [turn(f, 0, 0, [(r * .92, -h), (r, -h + .002), (r, -h + .010), (r * .95, -h + .012), (r * .95, h - .012), (r, h - .010), (r, h - .0025), (r * .93, h), (r * .80, h), (r * .78, h - .003), (0, h - .003)], s, seg)]
            o += [turn(f, 0, 0, [(r * .775, h - .0035), (r * .775, h - .0008), (r * .66, h - .0008), (r * .64, h - .003)], chrome if kind == 'cap' else M['steel'], seg), turn(f, 0, 0, [(r * .40, h - .0035), (r * .40, h + .0010), (r * .34, h + .0024), (0, h + .0028)], chrome, 18)]
            o += [dashes(f, [(-r * .27, r * .27, -r * .035, r * .035)], dark, h + .0032), turn(f, r * .72, 0, [(r * .06, h - .0007), (0, h - .0003)], dark, 6), turn(f, -r * .72, 0, [(r * .06, h - .0007), (0, h - .0003)], dark, 6)]
        if speed: mover(name, x, y, z, o, 'x', speed)
        else:
            for q in o: mach(place(q, frame(x, y, z)))

    lamphouse(t, sc, white, black, body, chrome, steel, brass, dark, ink, red, paper, dial, M, hose, foil, grey)
    cabinet(t, sc, white, frame_, black, body, chrome, steel, brass, dark, ink, paper, redhose, tape, hose, M)
    deck(t, sc, roller, mover, white, black, soft, body, teal, tealdark, chrome, steel, dark, ink, paper, red, M)
    extras(t, sc, black, body, chrome, steel, brass, dark, ink, paper, dial, hose, grey, red, M)
    tree(t, sc, mover, roller, black, body, chrome, steel, deckalu, pack, dark, ink, paper, smoke, lineink, hole, tail, M)
    return PIV


def label(t, f, a, b, w, h, red, paper, d, head='CAUTION', lines=4):
    """A red warning sticker: its headline, then rows of small print."""
    t(cube(f, a - w / 2, a + w / 2, b - h / 2, b + h / 2, .0002, .0008, red, 0)); t(word(f, head, a, b + h * .34, w * .5, h * .17, paper, .0012, d, res=1)); rows = []
    for i in range(lines):
        y = b + h * (.14 - i * .60 / lines); x = -w * .40
        while x < w * .30: L = w * R.uniform(.06, .16); L = min(L, w * .41 - x); rows.append((a + d * x, a + d * (x + L), y - h * .024, y + h * .024)); x += L + w * .03
    t(dashes(f, rows, paper, .0012))


def lamphouse(t, sc, white, black, body, chrome, steel, brass, dark, ink, red, paper, dial, M, hose, foil, grey):
    th = .008; g = .0009; cut = [(L0, LB), (SEAM - g, LB), (SEAM - g, LT), (L0 + .15, LT), (L0, LT - .066)]
    t(cube(lambda a, b, n: P(n, a, b), L0 + .02, L1 - .022, LB + .004, LT - .070, XL + .030, XR - .030, dark, 0))               # what shows in the seams
    win = quad(16.512, 16.566, 5.944, 6.034)
    t(plate(OP, rp(cut, (.003, 0, 0, .006, .006), 3), [], -th, 0, white, .0016)); t(plate(OP, rp(quad(SEAM + g, L1, LB, LT), (0, .003, .003, 0), 3), [win], -th, 0, white, .0016))
    t(plate(WL, rp(cut, (.003, 0, 0, .006, .006), 3), [], -th, 0, white, .0016)); t(plate(WL, rp(quad(SEAM + g, L1, LB, LT), (0, .003, .003, 0), 3), [], -th, 0, white, .0016))
    a, b = XL + th + g, XR - th - g                                       # top, slope and front between the two sides
    t(cube(TP, a, b, L0 + .155, SEAM - g, -th, -.0012, white, .0016)); t(cube(TP, a, b, SEAM + g, L1 - .001, -th, -.0012, white, .0016))
    d = Vector((.15, .066)).normalized(); s0 = Vector((L0, LT - .066)); f = lambda x, s, n: P(x, L0 + d.x * s - d.y * n, LT - .066 + d.y * s + d.x * n)
    t(cube(f, a, b, .004, .160, -th, -.001, white, .0016)); t(cube(lambda x, y, n: P(x, L0 - n, y), a, b, LB, LT - .068, -th, -.001, white, .0016))
    # the back: a folded lip on the operator's sheet, then the back sheet, an upper and a lower one
    lip = XR - .020; t(cube(BK, lip + g, XR - .0012, LB + .001, LT - .001, -.012, -.0006, white, .0014)); mid = 6.105
    holes_u = [disc(8.336, 6.248, .070, 32)]
    t(plate(BK, quad(XL + .001, lip - g, mid + g, LT - .002), holes_u, -.010, 0, white, .0014)); t(plate(BK, quad(XL + .001, lip - g, LB, mid - g), [], -.010, 0, white, .0014))
    edge = [(z, LT - .010) for z in (15.52, 15.70, 15.89, SEAM - .016, SEAM + .012, 16.27, 16.44, 16.62)] + [(z, LB + .012) for z in (15.36, 15.55, 15.80, SEAM - .012, SEAM + .012, 16.29, 16.46, 16.632)] + [(16.640, y) for y in (6.225, 6.10, 5.86)]
    edge += [(L0 + .010, y) for y in (6.262, 6.05, 5.86)] + [(L0 + .185, LT - .020), (15.500, 6.10), (15.512, 6.10), (SEAM - .008, 5.885), (SEAM + .008, 5.885)]
    sc(OP, edge); sc(WL, edge)
    sc(BK, [(lip + .010, y) for y in (6.325, 6.17, 6.02, 5.86, 5.70)] + [(lip - .012, y) for y in (6.315, 6.142, 6.090, 5.885, 5.672)] + [(x, LB + .012) for x in (8.30, 8.17, 8.03, 7.88, 7.74, 7.60, 7.515)] + [(7.515, y) for y in (6.32, 6.13, 6.08, 5.90)] + [(8.22, 6.118), (7.70, 6.118), (7.60, LT - .012), (8.05, LT - .012)])
    sc(TP, [(x, z) for z in (15.53, SEAM - .014, SEAM + .014, 16.63) for x in (7.53, 7.75, 7.975, 8.20, 8.42)], -.0012)
    t(turn(TP, 8.18, 16.42, [(.017, 0), (.017, .010), (.012, .014), (.012, .030), (0, .030)], black, 16)); 
    for dx, dz in ((.004, .003), (-.004, -.003)): t(pipe(even(smooth([(8.18 + dx, 16.42 + dz, LT + .02), (8.19 + dx * 2, 16.43, LT + .20), (8.17 + dx * 5, 16.42, LT + .42), (8.18 + dx * 5, 16.40, TOP)]), .045), .0032, paper, 6))
    # ------ operator's side: the oval plate, two gauges, button, window with the strip
    pz, py = 16.374, 6.226; hw, hh = .138, .047
    t(plate(OP, rp(quad(pz - hw, pz + hw, py - hh, py + hh), hh * .98, 10), [], 0, .0016, plainblack(M), .0005))
    for g_, n_, m_ in ((.0008, .0021, paper), (-.0009, .0026, plainblack(M))): t(word(OP, 'DINKMAX', pz, py + .010, .204, .044, m_, n_, -1, 'arialbd', g_, 3, True, 1.16))
    t(word(OP, 'DINK DONK CORPORATION', pz, py - .030, .182, .0090, paper, .0021, -1, res=1))
    face = plain('gauge face', (.84, .80, .67), .5, vary=.07)                 # (its own sheet of ivory, well clear of the case's floor: a tenth of a millimetre baked black)
    for i, (z, y, v, name) in enumerate(((16.258, 6.052, .62, 'WATER PRESSURE'), (16.264, 5.925, -.52, 'AIR PRESSURE'))):
        r = .0366; h = .0150; t(turn(OP, z, y, [(.0400, 0), (.0408, .003), (.0408, .0172), (.0402, .0190), (.0388, .0196), (r + .0004, .0186), (r, .0120), (0, .0120)], body, 40))
        def flat(polys, n, mat, what):                                     # faces of one sheet, looking out
            bm = bmesh.new()
            for q in polys: fc = bm.faces.new([bm.verts.new(OP(*p, n)) for p in q]); fc.normal_update(); fc.normal_flip() if fc.normal.x < 0 else None
            me = bpy.data.meshes.new(what); bm.to_mesh(me); bm.free(); t(add(what, me, mat))
        flat([disc(z, y, r + .0001, 40)], h, face, 'gauge face'); ticks = []
        for k in range(31):                                                # the scale: long and short marks over three quarters of the round
            q = math.radians(225 - k * 9); L = .0078 if k % 5 == 0 else .0042; w = .00055 if k % 5 else .00100; c, s = math.cos(q), math.sin(q)
            ticks.append([(z - (rr * c - e * s), y + rr * s + e * c) for rr, e in ((.0342, -w), (.0342, w), (.0342 - L, w), (.0342 - L, -w))])
        flat(ticks, h + .0006, ink, 'ticks')
        for k in range(7): q = math.radians(225 - k * 45); t(word(OP, str(k), z - .0212 * math.cos(q), y + .0212 * math.sin(q), .009, .0070, ink, h + .0006, -1, res=1))
        t(word(OP, 'BAR', z, y - .0205, .012, .0046, ink, h + .0006, -1, res=1)); q = H - v * 2.1; c, s = math.cos(q), math.sin(q); m = lambda a, e: (z - (a * c - e * s), y + a * s + e * c)
        t(plate(OP, [m(-.0100, -.0021), m(.0290, -.0006), m(.0290, .0006), m(-.0100, .0021)], [], h + .0012, h + .0021, ink if i else plainred(M), .0001)); t(turn(OP, z, y, [(.0040, h), (.0040, h + .0030), (0, h + .0036)], body, 12))
        sc(OP, [(z - .048, y + .006), (z + .050, y - .004)], r=.0046); t(word(OP, name, z, y - .053, .044, .0050, ink, .0004, -1, res=1))
    z, y = 16.388, 5.990; t(turn(OP, z, y, [(.0225, 0), (.0225, .006), (.0205, .010), (.0205, .013), (.0165, .0145), (.0160, .010), (0, .010)], M['red'], 32, 'button')); t(turn(OP, z, y, [(.0145, .010), (.0148, .0165), (.0125, .0185), (0, .0190)], M['redcap'], 28, 'button')); t(turn(OP, z, y, [(.0085, .0191), (0, .0193)], paper, 24, 'button'))
    a, b, c, d = 16.512, 16.566, 5.944, 6.034; t(cube(OP, a - .004, b + .004, c - .004, d + .004, -.028, -.022, dial, 0)); t(cube(OP, 16.5325, 16.5445, c + .008, d - .006, -.0218, -.016, body, .002)); t(cube(OP, 16.5355, 16.5415, c + .010, c + .044, -.0160, -.0152, M['redcap'], 0))
    t(dashes(OP, [q for i in range(12) for q in ((16.517, 16.526 if i % 3 else 16.531, c + .009 + i * .0066, c + .0098 + i * .0066), (16.551, 16.560, c + .009 + i * .0066, c + .0098 + i * .0066))], ink, -.0216))
    t(plate(OP, [(16.458, 5.930), (16.506, 5.930), (16.506, 6.056), (16.470, 6.056), (16.470, 5.942), (16.458, 5.942)][::-1], [], .0002, .0020, white, .0004)); sc(OP, [(16.488, 6.035), (16.488, 5.953)], .002, .0036); sc(OP, [(16.452, 6.072), (16.575, 6.085), (16.585, 5.930), (16.452, 5.928)]); t(word(OP, 'LAMP HOURS', 16.545, 5.916, .034, .0050, ink, .0004, -1, res=1))
    label(t, OP, 16.114, 5.808, .054, .034, red, paper, -1, 'CAUTION', 4); label(t, OP, 16.110, 5.752, .054, .062, red, paper, -1, 'WARNING', 6)
    # ------ the back: collar with the water couplings, drum, exhaust collar, hatches, vents
    x, y = 8.336, 6.248; t(turn(BK, x, y, [(.090, 0), (.090, .003), (.0855, .004), (.0855, .058), (.0825, .061), (.0795, .058), (.0790, -.02), (0, -.02)], white, 48)); t(turn(BK, x, y, [(.0785, -.019), (0, -.018)], dark, 32)); t(turn(BK, x, y, [(.066, -.018), (.066, .010), (.058, .016), (0, .016)], body, 32))
    sc(BK, [(x + .098 * math.cos(q), y + .098 * math.sin(q)) for q in (-2.7, -1.57, .15)], 0, .0046); ends = []
    for i, (dx, dy) in enumerate(((.006, .036), (.024, -.022), (-.030, -.030))):
        u, w = x + dx, y + dy; t(turn(BK, u, w, [(.017, .015), (.017, .030), (.014, .032), (.014, .040)], steel, 16)); t(turn(BK, u, w, [(.021, .038), (.022, .040), (.022, .054), (.021, .056)], brass, 6, rot=i * .4)); t(turn(BK, u, w, [(.0175, .056), (.0175, .062), (.0205, .063), (.0205, .070), (.0180, .072), (.0180, .078)], brass, 20))
        t(turn(BK, u, w, [(.0225, .076), (.0245, .078), (.0245, .102), (.0225, .104)], brass, 6, rot=.2 + i * .7)); t(turn(BK, u, w, [(.0262, .100), (.0262, .106), (.022, .108)], M['yellow'], 20)); ends.append((u, w))
    lines = []
    for i, (u, w) in enumerate(ends):                                      # they bulge out, droop behind the machine and end in the floor box
        k = (.010, -.040, .046)[i]; q = (0, .032, -.028)[i]
        lines.append(even(smooth([(u, L1 + .085, w), (u + .004, L1 + .20, w + (.045, .020, .005)[i]), (u - .02 + k * .5, L1 + .36, w - .035 + q), (8.175 + k, 17.16 + q, 5.86 + q), (8.02 + k, 17.225 + q, 5.40), (7.90 + k, 17.18 + q, 4.92), (7.875 + k, 17.06 + q, 4.52), (7.875 + k, 17.03 + q, F + .05)]), .034))
        t(pipe(lines[-1], .0232, hose, 8)); t(pipe(lines[-1][-4:-1], .026, black, 14))
    for i, look in ((14, .15), (21, .75), (30, .40)):                        # cable ties: a flat band pulled around the cables' common outline, its lock, the cut tail
        o = lines[0][i]; d = sum(((l[i + 1] - l[i - 1]).normalized() for l in lines), Vector()).normalized(); s = d.orthogonal().normalized(); u = d.cross(s); cs = []
        for l in lines:                                                    # where each cable goes through the tie's plane
            p, q = min(((p, q) for p, q in zip(l, l[1:]) if (p - o).dot(d) <= 0 < (q - o).dot(d)), key=lambda e: (e[0] - o).length); p = p.lerp(q, (o - p).dot(d) / (q - p).dot(d)) - o; cs.append((p.dot(s), p.dot(u)))
        r, w, k = .0236, .0040, 24; ps = sorted((x + r * math.cos(TAU * j / k), z + r * math.sin(TAU * j / k), TAU * j / k) for x, z in cs for j in range(k)); ring = []
        for row in (ps, ps[::-1]):                                         # convex hull
            h = []
            for p in row:
                while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 1e-9: h.pop()
                h.append(p)
            ring += h[:-1]
        at = lambda x, z, n: o + s * x + u * z + d * n; bm = bmesh.new()
        rows = [[bm.verts.new(at(x + e * math.cos(q), z + e * math.sin(q), n)) for e, n in ((0, -w), (.0019, -w), (.0019, w), (0, w))] for x, z, q in ring]
        for a, b in zip(rows, rows[1:] + rows[:1]):
            for j in range(4): bm.faces.new((a[j], b[j], b[(j + 1) % 4], a[(j + 1) % 4]))
        g_ = from_bm('tie', bm, body, smooth=True); g_.data.set_sharp_from_angle(angle=math.radians(38)); t(g_)
        v = Vector((math.cos(look), math.sin(look), 0)); out = lambda q: s * math.cos(q) + u * math.sin(q)
        x, z, q = max(ring, key=lambda e: out(e[2]).dot(v)); n = out(q); tt = d.cross(n); f = lambda a, b, c: at(x, z, 0) + tt * a + d * b + n * c
        t(cube(f, -.0055, .0055, -.0062, .0062, .0004, .0072, body, .0012)); t(cube(lambda a, b, c: f(a + (c - .006) * .55, b, c), -.0010, .0010, -.0034, .0034, .0060, .0130, body, 0))
    rowsp = []; l = lines[1]                                                   # the maker's print runs along them
    for i in range(3, 38):
        a, b = l[i], l[i + 1]; d = b - a; v = (d.cross(Vector((0, 0, 1)))).normalized(); o = d.cross(v).normalized(); o = o if o.y < 0 else -o; o = (o + v * (1 if v.x > 0 else -1) * .8).normalized(); s = d.cross(o).normalized() * .0021; x_ = 0
        while x_ < .85: L = R.uniform(.05, .16); rowsp.append([p + o * .0238 for p in (a + d * x_ - s, a + d * min(1, x_ + L) - s, a + d * min(1, x_ + L) + s, a + d * x_ + s)]); x_ += L + .05
    bm = bmesh.new()
    for q in rowsp: w = bm.faces.new([bm.verts.new(p) for p in q]); w.normal_update(); mid = min(l, key=lambda p: (p - q[0]).length); w.normal_flip() if w.normal.dot(q[0] - mid) < 0 else None
    me = bpy.data.meshes.new('hose print'); bm.to_mesh(me); bm.free(); t(add('hose print', me, paper))
    bx = 7.878; t(cube(FL, bx - .115, bx + .115, 16.93, 17.13, 0, .055, black, .006, 2)); sc(FL, [(bx - .10, 16.945), (bx + .10, 16.945), (bx - .10, 17.115), (bx + .10, 17.115)], .055)
    x, y = 8.132, 6.255; t(turn(BK, x, y, [(.079, 0), (.079, .178), (.076, .181), (.072, .181)], white, 44)); t(turn(BK, x, y, [(.0735, .176), (.0735, .1805), (0, .1805)], body, 36)); t(turn(BK, x, y, [(.012, .180), (.012, .186), (0, .187)], steel, 6))
    # exhaust: a cone collar, a cuff with its steel band, the big ribbed hose up to the duct
    x, y = 7.90, 6.020; t(turn(BK, x, y, [(.186, 0), (.186, .003), (.176, .006), (.166, .050), (.160, .100), (.158, .118), (.154, .118)], white, 56)); t(cube(BK, 7.985, 7.990, 5.857, 5.863, 0, .003, steel, 0))
    ln = even(smooth([(x, L1 + .100, y), (x, L1 + .24, y), (x - .005, L1 + .42, y + .05), (x - .010, L1 + .565, y + .185), (x - .010, L1 + .680, y + .335)], 20), .0112); n = len(ln)
    def rr(i):                                                               # wire rib, slack plastic between
        if i < 4 or i > n - 3: return .1625
        return (.1700, .1575, .1510)[i % 3]
    t(pipe(ln, rr, foil, 32, 'exhaust', .020)); t(pipe([ln[0], ln[7]], .1660, body, 44, 'cuff')); t(clampring(ln, 4, .1685, .014, steel, 44)); p = ln[4]; t(cube(lambda a, b, c: P(a, -p.y + c, b), x + .162, x + .182, y - .012, y + .012, -.010, .010, steel, .002)); t(bar((x + .172, -p.y, y - .030), (x + .172, -p.y, y + .026), .0035, steel, 8))
    t(clampring(ln, n - 4, .1705, .016, steel, 40)); d = (ln[-1] - ln[-4]).normalized(); e = ln[-1]; mid = P(x - .010, 17.55, 6.745); d = (mid - e).normalized(); g_ = metal('spigot', (.50, .52, .54), .36, (.37, .38, .40), 0, .2)
    t(pipe([e - d * .06, e + d * .045, e + d * .046, e + d * .058, e + d * .059, mid], lambda i: (.150, .150, .158, .158, .138, .136)[i], g_, 40, 'spigot')); q = mid - d * .150; t(pipe([q - d * .034, q - d * .028, q + d * .02], lambda i: (.186, .190, .190)[i], g_, 40, 'saddle'))
    s = d.orthogonal().normalized(); u = d.cross(s); t(screws(lambda a, b, n: q - d * (.034 + n) + s * a + u * b, [(.171 * math.cos(TAU * k / 10), .171 * math.sin(TAU * k / 10)) for k in range(10)], steel, dark, 0, .006))
    for s in (-1, 1): t(bar((x + s * .176, L1 + .50, y + .10), (x + s * .176, L1 + .50, TOP), .0042, steel, 8))
    i = min(range(n), key=lambda k: abs(-ln[k].y - (L1 + .50))); t(clampring(ln, i, .1745, .020, steel, 40))
    # hatches, their latches and stickers
    seam = lambda f, a0, a1, b0, b1, w=.0011: t(dashes(f, [(a0, a1, b0 - w, b0 + w), (a0, a1, b1 - w, b1 + w), (a0 - w, a0 + w, b0, b1), (a1 - w, a1 + w, b0, b1)], dark, .0003))
    a0, a1, b0, b1 = 8.148, 8.296, 5.855, 6.075; t(cube(BK, a0 + .001, a1 - .001, b0 + .001, b1 - .001, 0, .0014, white, .0005)); seam(BK, a0, a1, b0, b1); t(turn(BK, 8.232, 6.040, [(.011, .001), (.011, .004), (.006, .005), (.006, .012), (0, .013)], steel, 18)); t(cube(BK, 8.217, 8.247, 6.037, 6.043, .009, .016, steel, .001))
    up_ = lambda a, b, n=0: BK(a, b, n + .0014); label(t, up_, 8.234, 5.962, .056, .036, red, paper, 1, 'CAUTION', 4); label(t, up_, 8.234, 5.916, .048, .028, red, paper, 1, 'DANGER', 3)
    a0, a1, b0, b1 = 7.560, 7.700, 5.800, 5.905; t(cube(BK, a0 + .001, a1 - .001, b0 + .001, b1 - .001, 0, .0014, white, .0005)); seam(BK, a0, a1, b0, b1); sc(BK, [(7.690, 5.893), (7.570, 5.812)], .0014, .0042)
    t(dashes(BK, [(7.520 + j * .018, 7.532 + j * .018, 5.745 + i * .010, 5.7485 + i * .010) for i in range(4) for j in range(2)], dark, .0006)); t(turn(BK, 8.055, 5.795, [(.006, 0), (.006, .004), (0, .005)], brass, 10)); t(dashes(BK, [(8.030, 8.082, 5.7935, 5.7965)], dark, .0005))
    # wall side: louvres, the second hose with its blower under the ceiling
    for i in range(9):
        y = 5.78 + i * .030; f = lambda a, b, n, y=y: P(XL - n, a, y + b); t(cube(f, 16.24, 16.52, -.0085, .0085, .0005, .0015, dark, 0)); t(cube(lambda a, b, n, y=y: P(XL - n, a, y + b - n * .5), 16.236, 16.524, .006, .0095, 0, .014, white, 0))
    label(t, WL, 15.98, 5.80, .054, .034, red, paper, 1)
    x, y, z = 7.33, 6.665, 15.70; f = lambda a, b, n: P(x + n, a, b); vol = [(z + (.118 + .052 * q / TAU) * math.cos(q + .5), y + (.118 + .052 * q / TAU) * math.sin(q + .5)) for q in [TAU * i / 40 for i in range(41)]]
    t(plate(f, vol, [], -.060, .060, grey, .010, 'blower')); t(turn(f, z, y, [(.082, .055), (.082, .068), (.070, .074), (.030, .078), (0, .078)], grey, 36)); t(turn(lambda a, b, n: f(a, b, -n), z, y, [(.070, .055), (.070, .150), (.062, .158), (0, .160)], grey, 32))
    for i in range(12): q = TAU * i / 12; t(cube(lambda a, b, n: P(x - n, z + a * math.cos(q) - b * math.sin(q), y + a * math.sin(q) + b * math.cos(q)), .068, .078, -.002, .002, .066, .146, grey, 0))
    sc(f, [(z + .100 * math.cos(q), y + .100 * math.sin(q)) for q in [TAU * i / 6 for i in range(6)]], .060, .006, steel)
    for s in (-1, 1): t(cube(lambda a, b, n: P(x + n, a, b), z - .030, z + .030, y + .05, TOP, s * .066 - .002, s * .066 + .002, grey, 0))
    t(cube(f, z - .05, z + .05, TOP - .008, TOP, -.085, .085, grey, .002)); t(cube(f, z + .105, z + .180, y - .070, y - .005, .035, .085, paper, .005, 2)); t(dashes(lambda a, b, n: f(a, b, .0855 + n), [(z + .118 + i * .008, z + .123 + i * .008, y - .060, y - .040) for i in range(6)], ink))
    ho = even(smooth([(x, z - .10, y - .02), (x, z - .22, y - .04), (x - .03, z - .29, y - .22), (x - .01, z - .25, y - .44), (x + .10, z - .17, y - .52), (XL + .01, z - .15, y - .53)], 16), .0130); t(pipe(ho, lambda i: (.058, .050)[i % 2], foil, 18, 'second hose', .02)); t(turn(WL, z - .15, y - .53, [(.075, 0), (.075, .004), (.064, .006), (.064, .035), (.058, .035)], white, 32)); t(clampring(ho, 5, .0605, .010, steel, 24))
    cord = even(smooth([(x + .06, z + .14, y - .07), (x + .07, z + .15, y - .16), (x + .10, z + .10, y - .20), (x + .12, z + .02, y - .10), (x + .10, z - .02, TOP)]), .03); t(pipe(cord, .0045, hose, 6))


def plainblack(M):
    return M.setdefault('_oval', plain('oval plate', (.0085, .0085, .0090), .34, coat=.3, vary=.2))


def plainred(M):
    return M.setdefault('_needle', plain('red needle', (.42, .015, .012), .4))


def cabinet(t, sc, white, frame_, black, body, chrome, steel, brass, dark, ink, paper, redhose, tape, hose, M):
    g = .0012; th = .010; q = 15.985; f = lambda a, b, n: P(n, a, b)
    t(cube(f, K0 + .012, K1 - .012, KB + .006, KT - .004, XL + .012, XR - .012, dark, 0))
    for S in (OP, WL):                                                      # two sheets a side, the slot between them open at its ends
        t(plate(S, rp(quad(K0, q - g * 2, KB, KT), (.004, 0, 0, .004), 3), [], -th, 0, white, .0020)); t(plate(S, rp(quad(q + g * 2, K1, KB, KT), (0, .004, .004, 0), 3), [], -th, 0, white, .0020))
        t(dashes(S, [(q - .0065, q + .0065, KT - .33, KT), (q - .005, q + .005, KB, KB + .085)], dark, .0004)); sc(S, [(q - .014, y) for y in (5.02, 4.50)] + [(q + .014, y) for y in (5.02, 4.50)] + [(K0 + .012, y) for y in (5.18, 4.98, 4.44)] + [(K1 - .012, y) for y in (5.22, 4.44)] + [(15.60, KB + .012), (16.17, KB + .012)])
    t(cube(f, K0, K1, KT - .006, KT, XL + .01, XR - .01, white, .001)); t(cube(lambda a, b, n: P(a, K0 - n, b), XL + th, XR - th, KB, KT, -th, 0, white, .002)); t(cube(f, K0 + .05, L1 - .05, KT, LB + .002, XL + .030, XR - .030, black, .002))
    t(cube(f, L0 + .01, L1 - .005, LB - .022, LB + .001, XR - .040, XR - .006, black, .002)); t(cube(f, L0 + .01, L1 - .005, LB - .022, LB + .001, XL + .006, XL + .040, black, .002)); t(cube(f, L1 - .045, L1 - .010, LB - .022, LB + .001, XL + .006, XR - .006, black, .002))
    for x in (XL + .055, XR - .055): t(cube(lambda a, b, n: P(a, b, n), x - .016, x + .016, K1 + .10, K1 + .13, 5.30, LB, black, .002)); t(cube(lambda a, b, n: P(a, b, n), x - .016, x + .016, K1 - .002, K1 + .13, 5.30, 5.335, black, .002))
    # ------ the back door: a sheet with its seam all around, two grips, the big outlined name
    t(cube(CB, XL + th, XR - th, KB, KT, -th, -.004, white, .001)); a0, a1, b0, b1 = 7.530, 8.424, KB + .055, KT - .035; t(plate(CB, rp(quad(a0, a1, b0, b1), .004, 2), [], -.004, .0022, white, .0016)); t(dashes(CB, [(a0 - .003, a0, b0, b1), (a1, a1 + .003, b0, b1), (a0, a1, b0 - .003, b0), (a0, a1, b1, b1 + .003)], dark, -.0036))
    for x in (7.690, 8.215):                                                 # moulded grips
        ln = even(smooth([(x, K1 - .002, 4.915), (x, K1 + .020, 4.920), (x, K1 + .040, 4.945), (x, K1 + .042, 5.005), (x, K1 + .040, 5.065), (x, K1 + .020, 5.090), (x, K1 - .002, 5.095)]), .012); o = t(pipe(ln, .0115, body, 10))
        for y in (4.915, 5.095): t(cube(CB, x - .015, x + .015, y - .017, y + .017, .001, .010, body, .004, 2))
    k = CB; xm, ym, w, h = 7.975, 4.742, .770, .142
    t(word(k, 'DINKMAX', xm, ym, w, h, ink, .0028, 1, 'arialbd', .0072, 4, True, 1.16)); t(word(k, 'DINKMAX', xm, ym, w, h, white, .0034, 1, 'arialbd', 0, 4, True, 1.16))
    sc(CB, [(a0 + .014, y) for y in (4.50, 5.02, 5.53)] + [(a1 - .012, y) for y in (4.50, 5.02, 5.53)], .0022); sc(CB, [(XL + .016, y) for y in (4.44, 5.58)], -.004, .0046)
    t(cube(CB, 7.548, 7.602, 5.120, 5.190, .002, .012, body, .004, 2)); t(turn(CB, 7.575, 5.155, [(.017, .012), (.0165, .032), (.014, .035), (0, .036)], paper, 24)); t(cube(CB, 7.573, 7.577, 5.155, 5.171, .034, .0365, ink, 0)); t(word(CB, 'MAIN', 7.575, 5.202, .030, .0065, ink, .003, 1, res=1))
    for i, (x, y) in enumerate(((7.545, 5.33), (7.560, 5.30), (7.575, 5.345))): t(pipe(even(smooth([(x, K1 + .006, y), (x - .01, K1 + .07, y + .03), (x - .015, K1 + .10, y - .08), (x + .005, K1 + .07, y - .20), (x + .01, K1 + .012, y - .24 - .03 * i)]), .018), .0052, hose, 7)); t(bar((x, K1, y), (x, K1 + .022, y), .008, M['yellow'] if i == 1 else steel, 10))
    # wall side: louvred vents low in both sheets
    for z0, z1 in ((15.36, 15.88), (16.06, 16.28)):
        for i in range(10): y = 4.56 + i * .034; t(cube(lambda a, b, n: P(XL - n, a, y + b), z0, z1, -.009, .009, .0004, .0012, dark, 0)); t(cube(lambda a, b, n: P(XL - n, a, y + b - n * .5), z0 - .004, z1 + .004, .007, .0105, 0, .015, white, 0))
    # ------ welded tube frame, pads and isolators, wheels on the two floor rails
    x0, x1, z0, z1, s = XL - .025, XR + .038, K0 - .020, K1 + .085, .044; lo, up = (F + .030, F + .030 + s), (F + .142, F + .142 + s); b = lambda *a: t(cube(lambda x, z, n: P(x, z, n), *a, frame_, .010, 3))
    for x in (x0, x1 - s):
        for y in (lo, up): b(x, x + s, z0, z1, *y)
        for z in (z0, z1 - s): b(x + .0005, x + s - .0005, z + .0005, z + s - .0005, lo[0] + .005, up[1] - .002)
        for z in (z0 + s, z1 - s - .12):                                      # bolted pads in the corners
            t(cube(lambda a, c, n: P(a, c, n), x + .003, x + s + .050, z, z + .12, lo[1] - .002, lo[1] + .020, frame_, .004, 2)); t(turn(lambda a, c, n: P(a, c, lo[1] + .020 + n), x + .060, z + .06, [(.017, 0), (.017, .003), (.011, .003), (.011, .012), (0, .013)], steel, 12)); t(turn(lambda a, c, n: P(a, c, lo[1] + .020 + n), x + .025, z + .06, [(.012, 0), (.012, .002), (.0085, .002), (.0085, .009), (0, .010)], steel, 6))
    for z in (z0, z1 - s): b(x0 + .01, x1 - .01, z, z + s, *lo)
    b(x0 + .01, x1 - .01, z0, z0 + s, *up)
    for x in (XL + .10, XR - .10):
        for z in (K0 + .13, K1 - .13): t(turn(lambda a, c, n: P(a, c, n), x, z, [(.030, F + .10), (.036, F + .115), (.036, KB - .012), (.030, KB)], body, 20)); t(cube(lambda a, c, n: P(a, c, n), x - .05, x + .05, z - .05, z + .05, F + .072, F + .102, frame_, .004))
    t(cube(lambda a, c, n: P(a, c, n), XL + .06, XR - .06, K0 + .06, K1 - .06, F + .085, F + .10, dark, 0))
    for x in (7.66, 8.30):
        t(cube(FL, x - .030, x + .030, K0 - .04, 16.985, 0, .005, steel, .001)); t(cube(FL, x - .021, x - .013, K0 - .04, 16.985, .004, .013, steel, .001)); t(cube(FL, x + .013, x + .021, K0 - .04, 16.985, .004, .013, steel, .001))
        for z in (K0 + .16, K1 - .10): t(turn(lambda a, c, n: P(x + n, a, c), z, F + .037, [(.010, -.018), (.031, -.016), (.031, -.011), (.026, -.010), (.026, .010), (.031, .011), (.031, .016), (.010, .018)], steel, 14))
        sc(FL, [(x + s * .026, 16.42 + i * .18) for i in range(4) for s in (-1, 1)], .005, .0042, steel)
    q = []                                                                     # tape: two corners of the walkway in yellow and black, a white strip
    for a in ((8.735, 8.780, 16.50, 17.12), (8.36, 8.735, 17.075, 17.12), (7.27, 7.315, 15.30, 15.62), (7.10, 7.27, 15.30, 15.345)): t(dashes(FL, [a], tape, .0012))
    bm = bmesh.new(); c, s = math.cos(.5), math.sin(.5); me = bpy.data.meshes.new('strip'); v = [bm.verts.new(FL(9.04 + a * c - e * s, 17.26 + a * s + e * c, .0011)) for a, e in ((-.16, .02), (.16, .02), (.16, -.02), (-.16, -.02))]; w = bm.faces.new(v); w.normal_update(); w.normal_flip() if w.normal.z < 0 else None; bm.to_mesh(me); bm.free(); t(add('strip', me, paper))
    # ------ air: brass quick coupling low on the side sheet, the red coil down to the floor and up to the wall
    z, y = 15.315, 4.660; t(turn(OP, z, y, [(.012, 0), (.012, .002), (.0085, .003), (.0085, .012)], steel, 6)); t(turn(OP, z, y, [(.0075, .010), (.0105, .012), (.0105, .034), (.0075, .036), (.0062, .052)], brass, 16)); t(turn(OP, z, y, [(.0088, .018), (.0118, .020), (.0118, .028), (.0088, .030)], chrome, 16))
    core = even(smooth([(8.545, z - .020, y - .20), (8.560, z - .010, y - .30), (8.590, z + .03, F + .075), (8.655, z + .09, F + .043), (8.690, z + .015, F + .060), (8.680, z - .06, F + .19), (8.668, z - .10, F + .28)], 24), .0021); turns = 34; coil = []; side = None
    for i, p in enumerate(core):
        d = (core[min(i + 1, len(core) - 1)] - core[max(i - 1, 0)]).normalized(); side = side or d.orthogonal(); side = (side - d * side.dot(d)).normalized(); u = d.cross(side); a = TAU * turns * i / (len(core) - 1); k = .0265 * min(1, i / 8, (len(core) - 1 - i) / 8); coil.append(p + side * k * math.cos(a) + u * k * math.sin(a))
    coil = even(coil, .0210); t(pipe(coil, .0040, redhose, 4, 'coil')); t(pipe(even(smooth([(XR + .050, z, y), (XR + .080, z - .002, y - .02), (8.545, z - .012, y - .10), (8.545, z - .020, y - .20)]), .012), .0040, redhose, 7)); t(pipe(even(smooth([(8.668, z - .10, F + .28), (8.665, z - .14, F + .38), (8.66, 15.135, F + .43), (8.66, 15.105, F + .43)]), .015), .0040, redhose, 7)); t(turn(lambda a, c, n: P(a, 15.1 + n, c), 8.66, F + .43, [(.020, 0), (.020, .004), (.010, .005), (.010, .030), (.006, .032)], brass, 14))


def deck(t, sc, roller, mover, white, black, soft, body, teal, tealdark, chrome, steel, dark, ink, paper, red, M):
    x0, x1 = .006, .016                                                        # the plate, in front of the white sheet
    leg = [(15.300, 5.278), (16.430, 5.278), (16.445, 5.24), (16.462, 4.775), (16.480, 4.755), (16.780, 4.735), (16.800, 4.765), (16.675, 5.300), (16.665, 5.505), (16.600, 5.515), (16.560, 5.560), (16.555, 5.632), (15.300, 5.632)]
    rr = (.004, .02, .02, .018, .01, .028, .03, .05, .022, .02, .02, .026, .004); cuts = [[(16.520, 5.185), (16.622, 5.185), (16.640, 5.080), (16.522, 5.080)], [(16.524, 5.030), (16.650, 5.030), (16.674, 4.925), (16.526, 4.925)]]
    for S in (OP, WL):
        t(plate(S, rp(leg, rr, 5), [rp(c, .012, 4) for c in cuts], x0, x1, black, .0018, 'deck plate')); t(cube(S, 16.32, 16.52, 5.36, 5.40, -.05, x0, black, .003)); t(cube(S, 16.32, 16.50, 5.50, 5.60, -.05, x0, black, .003))
        for y in (5.585, 5.318): t(cube(S, 15.98, 16.42, y - .0035, y + .0035, x1 - .001, x1 + .0022, black, .0020, 2))      # pressed ribs
        t(cube(S, 16.4775, 16.4825, 4.84, 5.20, x1 - .001, x1 + .003, black, .0015)); sc(S, [(16.525, 5.610), (16.502, 5.600), (16.640, 5.480), (16.612, 5.488), (16.12, 5.560), (16.60, 5.40), (16.55, 5.27)], x1); sc(S, [(16.10, 5.480), (16.14, 5.420), (15.47, 5.60)], x1, .0045, chrome)
    t(cube(OP, 15.36, 16.435, 5.274, 5.286, 0, .252, black, .002, 2)); t(cube(OP, 15.36, 16.435, 5.262, 5.292, .246, .256, black, .003, 2))
    sc(lambda a, b, n: P(XR + b, a, 5.286 + n), [(16.24, .125), (16.24, .20), (16.36, .20), (15.58, .20), (15.45, .20)], 0, .0045, chrome); t(plate(lambda a, b, n: OP(a, b, n), rp([(16.06, 5.274), (16.06, 5.155), (16.33, 5.135), (16.33, 5.274)], (0, .035, .045, 0), 6), [], .004, .105, soft, .006, 'guard'))
    # ------ the bevelled cover: outer plate, folded rim, open behind and below
    z0, z1, top = 15.620, 16.066, 5.742; out = [(z0, 5.294), (z0, top - .018), (z1 - .038, top), (z1 - .004, top - .040), (z1, 5.480), (z1 - .150, 5.294)]
    t(plate(OP, rp(out, (.003, .004, .004, .004, .006, .006), 3), [], .247, .254, soft, .0022, 'cover')); rim = out[:5]; bm = bmesh.new(); vs = []
    for z, y in rim: vs.append([bm.verts.new(OP(z, y, n)) for n in (.018, .2475)])
    for a, b in zip(vs, vs[1:]): bm.faces.new((a[0], a[1], b[1], b[0]))
    o = from_bm('cover rim', bm, soft); k = o.modifiers.new('t', 'SOLIDIFY'); k.thickness = .005; k.offset = 0; k = o.modifiers.new('b', 'BEVEL'); k.width = .0012; k.segments = 1; t(o)
    bm = bmesh.new(); v = [bm.verts.new(OP(*q)) for q in ((z1 - .036, top + .003, .010), (z1 - .036, top + .003, .236), (z1 + .002, top - .040, .246), (z1 + .002, top - .040, .010), (z1 + .004, top - .092, .010), (z1 + .004, top - .092, .247))]; bm.faces.new((v[0], v[1], v[2], v[3])); bm.faces.new((v[3], v[2], v[5], v[4])); o = from_bm('cap', bm, M['black']); k = o.modifiers.new('t', 'SOLIDIFY'); k.thickness = .003; k.offset = 1; t(o)
    t(cube(OP, z1 - .002, z1 + .0065, top - .100, top - .094, .010, .247, paper, 0)); sc(OP, [(z0 + .05, 5.315), (15.86, 5.315)], .254, .0045); t(cube(OP, 15.845, 15.905, 5.286, 5.325, .253, .2555, black, .001))
    # ------ the crank arm that lifts the cover
    arm = [(15.630, 5.752), (15.910, 5.752), (16.136, 6.030), (16.152, 6.075), (16.114, 6.140), (16.066, 6.135)]
    lerp = lambda a, b, k: (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k); up, dn = lambda k: lerp((15.668, 5.752), (16.056, 6.090), k), lambda k: lerp((15.886, 5.752), (16.112, 6.030), k)
    wins = [rp([up(a), up(b), dn(c), dn(d)], (.010, .016, .010, .012), 4) for a, b, c, d in ((.07, .30, .22, .04), (.38, .58, .52, .32), (.67, .83, .80, .62))]
    t(plate(OP, rp(arm, (.012, .012, .05, .035, .035, .06), 6), wins, .024, .032, black, .0014, 'crank arm')); kz, ky = 16.110, 6.088
    t(cube(OP, kz - .034, kz + .040, ky - .042, ky + .042, 0, .024, black, .005, 2)); sc(OP, [(kz - .025, ky + .033), (kz + .030, ky - .033)], .024, .0045); t(bar((XR + .030, kz, ky), (XR + .042, kz, ky), .020, steel, 24))
    bm = bmesh.new(); fl = 26; nn = fl * 4; rows = []                             # knurled knob
    for n, kr, d in ((.040, .040, .0028), (.043, .0415, .0030), (.068, .0415, .0030), (.073, .0385, .0010), (.0745, .030, 0), (.0730, .026, 0)): rows.append([bm.verts.new(OP(kz + (kr - d * (.5 + .5 * math.cos(fl * q))) * math.cos(q), ky + (kr - d * (.5 + .5 * math.cos(fl * q))) * math.sin(q), n)) for q in [TAU * i / nn for i in range(nn)]])
    for a, b in zip(rows, rows[1:]):
        for i in range(nn): bm.faces.new((a[i], a[(i + 1) % nn], b[(i + 1) % nn], b[i]))
    bm.faces.new(rows[0]); bm.faces.new(rows[-1]); t(from_bm('knob', bm, body, smooth=True)); t(cube(OP, 15.640, 15.90, top - .012, 5.762, .020, .036, black, .003)); sc(OP, [(15.665, 5.752), (15.875, 5.752)], .036, .0045, chrome)
    # ------ lens: turret block, barrel with its rings, tilted down at the screen
    t(cube(lambda a, b, n: P(a, n, b), 8.312, 8.566, 5.292, 5.612, 15.360, 15.424, black, .008, 3))
    sc(lambda a, b, n: P(a, 15.360 - n, b), [(8.328, 5.31), (8.550, 5.31), (8.328, 5.596), (8.550, 5.596)], 0, .006, steel)
    tl = math.radians(5); C0 = P(LENS[0], 15.362, LENS[1] + .0200); D = Vector((0, math.cos(tl), -math.sin(tl))); U = Vector((0, math.sin(tl), math.cos(tl))); f = lambda a, b, n: C0 + Vector((1, 0, 0)) * a + U * b + D * n * 1.42
    for prof, m, s in (([(.098, -.010), (.098, .012), (.094, .016), (.082, .018)], black, 48), ([(.0815, .010), (.0815, .040), (.0785, .043)], steel, 48), ([(.084, .043), (.086, .045), (.086, .078), (.084, .080)], body, 60), ([(.0775, .078), (.0775, .118), (.075, .120)], black, 48), ([(.0815, .118), (.0835, .120), (.0835, .150), (.0815, .153), (.077, .153), (.074, .140), (.066, .130)], body, 56), ([(.0785, .1535), (.0785, .1560), (.0755, .1560)], chrome, 48)): t(turn(f, 0, 0, prof, m, s, 'lens'))
    bulge = [(.068 * math.cos(a), .128 + .012 * math.sin(a)) for a in (0, .35, .75, 1.15, H)]; t(turn(f, 0, 0, bulge, glow('lens glass', (.82, .92, 1), 1.1), 32, 'lens glass'))
    for i in range(48): q = TAU * i / 48; c, s = math.cos(q), math.sin(q); t(cube(lambda a, b, n: f(a * c - b * s, a * s + b * c, n), .0855, .0885, -.0024, .0024, .048, .075, body, 0))
    for q in (.35, 1.9): c, s = math.cos(q), math.sin(q); t(bar(*[(p.x, -p.y, p.z) for p in (f(.076 * c, .076 * s, .100), f(.100 * c, .100 * s, .100))], .0065, chrome, 12))
    t(turn(f, 0, 0, [(.0838, .131), (.0842, .1315), (.0842, .1335), (.0838, .134)], paper, 56))
    # behind the turret: the gate with its warm light, film coming out of the cover over two rollers
    t(cube(OP, 15.424, 15.452, 5.380, 5.520, .020, .130, steel, .003, 2)); t(cube(OP, 15.4515, 15.4530, 5.444, 5.456, .034, .106, glow('gate slit', (1, .42, .10), 1.3), 0)); t(cube(OP, 15.450, 15.462, 5.400, 5.436, .030, .110, black, .002)); t(cube(OP, 15.450, 15.462, 5.464, 5.500, .030, .110, black, .002)); sc(lambda a, b, n: P(XR + a, 15.452 + n, b), [(.026, 5.39), (.122, 5.39), (.026, 5.51), (.122, 5.51)], 0, .0045, steel)
    t(turn(OP, 15.505, 5.592, [(.013, .016), (.013, .050), (.011, .053), (0, .053)], chrome, 20)); t(turn(OP, 15.590, 5.592, [(.017, .016), (.017, .036), (.015, .040), (0, .041)], body, 20)); t(turn(OP, 15.590, 5.592, [(.006, .041), (0, .0415)], paper, 10))
    # ------ rollers on the plate (z, y, radius) and on the hanging leg
    a, b = XR + x1 + .004, XR + x1 + .110; ax = XR + x1
    TH = [('Front roller 1', 15.500, 5.535, .0240), ('Front roller 2', 15.560, 5.372, .0290), ('Sprocket', 16.185, 5.336, .0235), ('Teal roller 1', 16.288, 5.346, .0455), ('Teal roller 2', 16.394, 5.346, .0470), ('Deck roller 1', 16.205, 5.535, .0235), ('Deck roller 2', 16.272, 5.466, .0285), ('Deck roller 3', 16.386, 5.468, .0290), ('Leg roller 1', 16.505, 4.812, .0270), ('Leg roller 2', 16.722, 4.800, .0270), ('Leg roller 3', 16.572, 4.895, .0250), ('Tension roller', 16.4755, 5.250, .0230)]
    for n, z, y, r in TH:
        t(turn(lambda u, v, w: P(ax + w, u, v), z, y, [(r * 1.18, -.001), (r * 1.18, .0025), (r * 1.05, .0035)], black, 24)); v = .35 + r * 9
        roller(n, z, y, r, a, b + (.012 if r > .04 else 0), 'ring' if r > .04 else 'cap', v, 1, 36 if r > .04 else 26, teal if n == 'Teal roller 1' else tealdark if n == 'Teal roller 2' else None)
    z, y, r = TH[2][1:]; teeth = [(TAU * i / 16) for i in range(16)]; o = []
    bm = bmesh.new()
    for q in teeth:
        c, s = math.cos(q), math.sin(q)
        for n in (-.032, .030):
            v = [bm.verts.new(AX(rr * c - e * s, rr * s + e * c, n + d)) for rr, e, d in ((r * .94, -.0018, 0), (r * .94, .0018, 0), (r * .94, .0018, .0024), (r * .94, -.0018, .0024), (r * 1.10, 0, .0012))]
            for i in range(4): bm.faces.new((v[i], v[(i + 1) % 4], v[4]))
    o = from_bm('teeth', bm, steel); PX = (a + b) / 2; o['atlas'] = 'reels'; o['part'] = 'Sprocket'; place(o, frame(PX, y, z))
    for z, y in ((16.572, 4.895), (16.722, 4.800)): t(cube(OP, z + .030, z + .066, y - .0045, y + .0045, x1 - .001, x1 + .006, chrome, .002))                    # adjusting slots with their steel strips
    t(plate(OP, rp([(16.460, 5.236), (16.488, 5.232), (16.606, 5.318), (16.590, 5.350), (16.572, 5.350)], .010, 4), [], x1 + .0005, x1 + .0035, steel, .0008)); t(turn(OP, 16.590, 5.332, [(.012, x1), (.012, x1 + .012), (.009, x1 + .015), (0, x1 + .015)], chrome, 16))
    t(pipe(even([OP(16.500, 5.262, x1 + .010), OP(16.630, 5.262, x1 + .010)], .010), .0035, steel, 6)); t(turn(OP, 16.630, 5.262, [(.006, x1), (.006, x1 + .016), (0, x1 + .017)], chrome, 10))
    t(cube(WL, 15.42, 16.10, 5.300, 5.615, x1, .105, soft, .006, 2)); sc(WL, [(15.44, 5.32), (16.08, 5.32), (15.44, 5.595), (16.08, 5.595)], .105, .0045, chrome)
    # flanged spool in its clamp at the plate's corner
    roller('Guide spool', 16.618, 5.562, .0360, XR + .012, XR + .100, 'flange', .8, 1, 28); t(cube(OP, 16.570, 16.650, 5.603, 5.609, .010, .070, black, .0015)); t(cube(OP, 16.566, 16.574, 5.530, 5.609, .008, .060, black, .0015))
    kn = lambda x, z, y: (t(turn(lambda u, v, n: P(u, v, y + n), x, z, [(.0265, 0), (.0275, .002), (.0275, .011), (.0255, .013), (.010, .013), (.010, .020), (0, .021)], body, 24)), t(turn(lambda u, v, n: P(u, v, y + .020 + n), x, z, [(.0065, 0), (.0065, .007), (0, .008)], chrome, 6)))
    kn(XR + .040, 16.622, 5.609)
    # wall side: the same leg carries the returning film
    for z, y, r in ((16.288, 5.346, .040), (16.394, 5.400, .030), (16.505, 4.812, .027), (16.722, 4.800, .027), (16.572, 4.895, .025), (16.205, 5.50, .0235)): roller('w', z, y, r, XL - x1 - .110, XL - x1 - .004, 'cap', 0, -1, 12)
    # filter bowl: hangs behind the plate, beside the clamp
    fz = lambda u, v, n: P(u, v, n); x, z = XR - .036, 16.628; t(cube(fz, x - .024, x + .024, z - .026, z + .024, 5.604, LB - .001, black, .004, 2)); t(turn(fz, x, z, [(.020, 5.606), (.0265, 5.602), (.0265, 5.588), (.0245, 5.585), (.0245, 5.500), (.020, 5.488), (.008, 5.485), (.008, 5.466), (.0045, 5.464), (0, 5.464)], body, 24)); t(bar((x, z, 5.472), (x, z + .022, 5.472), .0025, steel, 6))


def extras(t, sc, black, body, chrome, steel, brass, dark, ink, paper, dial, hose, grey, red, M):
    """More than the photo shows, asked for by the owner: a lamp panel, run buttons, spare connectors, power cables to a floor box."""
    face = lambda a0, a1, b0, b1: (t(plate(OP, rp(quad(a0, a1, b0, b1), .006, 3), [], .0002, .0045, black, .0012)), sc(OP, [(a, b) for a in (a0 + .010, a1 - .010) for b in (b0 + .010, b1 - .010)], .0045, .0042, chrome))
    n = .0045; W = lambda s, a, b, w=.03, h=.0055, m=paper: t(word(OP, s, a, b, w, h, m, n + .0004, -1, res=1))
    def push(a, b, m, r=.0105):
        t(turn(OP, a, b, [(r * 1.45, n), (r * 1.45, n + .0030), (r * 1.25, n + .0055), (r * 1.08, n + .0055), (r * 1.05, n + .002), (0, n + .002)], chrome, 24)); t(turn(OP, a, b, [(r, n + .002), (r, n + .0095), (r * .85, n + .0110), (0, n + .0104)], m, 22))
    # ------ lamp panel on the front sheet: two square meters, selector, buttons, pilot lights
    face(15.392, 15.606, 5.845, 6.165)
    for a, v, s, u in ((15.445, .35, 'A', 'LAMP CURRENT'), (15.553, -.25, 'V', 'LAMP VOLTAGE')):
        b = 6.095; t(cube(OP, a - .046, a + .046, b - .040, b + .040, n, .016, body, .003, 2)); t(cube(OP, a - .040, a + .040, b - .020, b + .034, .0158, .0164, dial, 0)); c = (a, b - .026); bm = bmesh.new()
        for k in range(21):
            q = math.radians(140 - k * 5); L = .0065 if k % 5 == 0 else .0036; w = .00075 if k % 5 == 0 else .00045; co, si = math.cos(q), math.sin(q); f_ = bm.faces.new([bm.verts.new(OP(c[0] - (rr * co - e * si), c[1] + rr * si + e * co, .0168)) for rr, e in ((.050, -w), (.050, w), (.050 - L, w), (.050 - L, -w))]); f_.normal_update(); f_.normal_flip() if f_.normal.x < 0 else None
        me = bpy.data.meshes.new('ticks'); bm.to_mesh(me); bm.free(); t(add('ticks', me, ink)); q = H + v * .8; co, si = math.cos(q), math.sin(q); m_ = lambda x, e: (c[0] - (x * co - e * si), c[1] + x * si + e * co)
        t(plate(OP, [m_(.012, -.0008), m_(.047, -.0003), m_(.047, .0003), m_(.012, .0008)], [], .0172, .0178, plainred(M), .0001)); t(word(OP, s, a, b - .006, .010, .010, ink, .0168, -1, res=2)); t(cube(OP, a - .040, a + .040, b - .036, b - .022, .0155, .0175, body, .001)); t(turn(OP, a, b - .029, [(.0035, .0175), (0, .0182)], chrome, 10)); W(u, a, b - .050, .050, .0052)
    a, b = 15.440, 5.958                                                       # lamp selector
    for k in range(5): q = math.radians(150 - 30 * k); t(turn(OP, a - .034 * math.cos(q), b + .034 * math.sin(q), [(.0018, n + .0002), (0, n + .0004)], paper, 6))
    t(turn(OP, a, b, [(.0255, n), (.0255, .009), (.022, .011), (.020, .026), (.0185, .028), (0, .028)], body, 28)); t(cube(lambda u, v, w: OP(a - (u * .5 + v * .866), b + (u * -.866 + v * .5) * -1, w), -.0035, .0035, -.004, .019, .0275, .0300, paper, .0008)); W('LAMP TRIM', a, b - .037, .036)
    for i, (m_, s) in enumerate(((M['greencap'], 'IGNITE'), (M['key'], 'BLOWER'), (M['redcap'], 'LAMP OFF'))): push(15.492 + i * .037, 5.962, m_, .0100); W(s, 15.492 + i * .037, 5.939, .028)
    for i, (m_, s) in enumerate(((M['greencap'], 'WATER'), (M['yellow'], 'AIR'), (M['redcap'], 'HEAT'))): t(turn(OP, 15.496 + i * .033, 5.900, [(.0085, n), (.0085, .0075), (.0065, .0085), (.0062, .0085), (.0050, .0115), (0, .0130)], m_, 16)); t(turn(OP, 15.496 + i * .033, 5.900, [(.0095, n), (.0095, .0070), (.0083, .0075)], chrome, 16)); W(s, 15.496 + i * .033, 5.878, .022)
    t(turn(OP, 15.440, 5.888, [(.0135, n), (.0135, .008), (.011, .010), (0, .010)], chrome, 24)); t(dashes(OP, [(15.4388, 15.4412, 5.882, 5.894)], dark, .0104)); W('KEY', 15.440, 5.868, .016)
    # ------ run buttons on the lower cabinet, under the guard
    face(16.018, 16.332, 4.955, 5.085)
    for a, m_, s in ((16.290, M['key'], 'THREAD'), (16.235, M['greencap'], 'RUN'), (16.180, M['redcap'], 'STOP'), (16.125, M['black'], 'INCH')): push(a, 5.030, m_, .0125); W(s, a, 5.000, .030)
    t(turn(OP, 16.062, 5.028, [(.0255, n), (.0255, .0065), (0, .0066)], M['yellow'], 32, 'button')); t(turn(OP, 16.062, 5.028, [(.011, .006), (.011, .018), (.0205, .021), (.0215, .026), (.0195, .031), (.010, .0335), (0, .034)], M['redcap'], 28, 'button')); t(word(OP, 'EMERGENCY STOP', 16.066, 4.989, .046, .0052, paper, n + .0004, -1, res=1))
    # ------ connector panel: spare multi-pin sockets, two of them capped, breakers, glands with the power cables
    face(16.018, 16.332, 4.480, 4.930); W('AUXILIARY', 16.175, 4.912, .060, .0075)
    def socket(a, b, r, pins, cap, s):
        t(plate(OP, rp(quad(a - r * 1.28, a + r * 1.28, b - r * 1.28, b + r * 1.28), r * .3, 3), [], n, n + .0025, steel, .0006)); sc(OP, [(a + i * r * 1.02, b + j * r * 1.02) for i in (-1, 1) for j in (-1, 1)], n + .0025, .0030, black)
        if cap:                                                                     # turned cap on its little chain
            t(turn(OP, a, b, [(r * 1.02, .006), (r * 1.06, .008), (r * 1.06, .020), (r * .98, .0225), (r * .70, .0235), (r * .66, .0225), (0, .0225)], M['alu'], 28)); t(pipe(even(smooth([(XR + .016, a + r * 1.05, b), (XR + .022, a + r * 1.35, b - r * .7), (XR + .016, a + r * 1.2, b - r * 1.5), (XR + .008, a + r * .9, b - r * 1.18)]), .006), .0012, chrome, 5))
        else:
            t(turn(OP, a, b, [(r * .98, .006), (r * .98, .022), (r * .88, .022), (r * .86, .009), (0, .009)], M['alu'], 28)); t(turn(OP, a, b, [(r * 1.02, .010), (r * 1.02, .012)], M['alu'], 28)); t(turn(OP, a, b, [(r * .80, .009), (r * .80, .0125), (0, .0128)], body, 24))
            for k in range(pins): q = TAU * k / pins + .3; t(turn(OP, a + r * .54 * math.cos(q), b + r * .54 * math.sin(q), [(r * .075, .0125), (r * .075, .0185), (0, .0190)], brass, 6))
            for k in range(3 if pins > 6 else 1): q = TAU * k / 3 + .6; e = r * .22 if pins > 6 else 0; t(turn(OP, a + e * math.cos(q), b + e * math.sin(q), [(r * .075, .0125), (r * .075, .0185), (0, .0190)], brass, 6))
            t(cube(OP, a - r * .09, a + r * .09, b + r * .72, b + r * .88, .010, .020, body, 0))
        W(s, a, b - r * 1.62, .026)
    socket(16.268, 4.850, .0235, 9, False, 'J1 SOUND'); socket(16.175, 4.850, .0235, 0, True, 'J2 SPARE'); socket(16.082, 4.850, .0235, 7, False, 'J3 SYNC')
    socket(16.268, 4.752, .0195, 5, False, 'J4 REEL'); socket(16.182, 4.752, .0195, 4, False, 'J5 SPARE'); socket(16.096, 4.752, .0195, 0, True, 'J6 SPARE')
    for i in range(4):                                                            # breakers and fuses
        a = 16.290 - i * .034; t(cube(OP, a - .0135, a + .0135, 4.648, 4.694, n, .0115, body, .0015)); t(cube(OP, a - .0045, a + .0045, 4.668, 4.684, .011, .0205, M['key'] if i else M['redcap'], .0012)); W(str((20, 16, 16, 10)[i]) + ' A', a, 4.640, .014)
    for i in range(3): a = 16.130 - i * .034; t(turn(OP, a, 4.672, [(.0125, n), (.0125, .010), (.0105, .012), (.0100, .022), (.0085, .0235), (0, .0235)], body, 18)); t(dashes(OP, [(a - .006, a + .006, 4.6712, 4.6728)], paper, .0240)); W('FUSE', a, 4.648, .016)
    box_ = (8.150, 17.03); ends = ((16.285, .0150, 'LAMP +', hose), (16.222, .0150, 'LAMP -', hose), (16.155, .0125, 'MAINS', hose), (16.088, .0095, 'MOTOR', grey))
    for i, (a, rad, s, m_) in enumerate(ends):
        b = 4.572; t(turn(OP, a, b, [(rad * 1.75, n), (rad * 1.75, .012), (rad * 1.62, .014)], steel, 6)); t(turn(OP, a, b, [(rad * 1.45, .012), (rad * 1.45, .026), (rad * 1.55, .027), (rad * 1.55, .040), (rad * 1.15, .046), (0, .046)], body if i != 2 else M['yellow'], 18)); W(s, a, b + .036, .030)
        u = 8.532 + i * .029; z_ = 16.86 + i * .030; x_ = box_[0] + (.052, .018, -.018, -.052)[i]                                 # out, down, along the floor beside the rail, over it into the box
        ln = even(smooth([(XR + .030, a, b), (XR + .070, a + .004, b - .012), (u, a + .015, b - .10), (u + .004, a + .035, F + .14), (u, a + .10, F + rad + .008), (u - .004, 16.56 + i * .02, F + rad + .001), (u - .030, z_ - .10, F + rad + .001), (8.40, z_, F + rad + .010), (8.30, z_ + .012, F + rad + .016), (x_ + .07, z_ + .02, F + .050), (x_ + .010, 17.005, F + .088), (x_, 17.028, F + .052)]), .036); t(pipe(ln, rad, m_, 8, 'power cable')); k = ln[-3:]; t(pipe(k, rad * 1.45, body, 12))
    a, b = box_; t(cube(FL, a - .098, a + .098, b - .100, b + .100, 0, .055, black, .006, 2)); sc(FL, [(a + i * .084, b + j * .086) for i in (-1, 1) for j in (-1, 1)], .055); t(cube(lambda u, v, n: P(8.575 + u, 16.60 + v, F + n), -.062, .062, -.012, .012, .0325, .0350, steel, .0006)); t(cube(lambda u, v, n: P(8.575 + u, 16.60 + v, F + n), -.064, -.060, -.012, .012, 0, .0345, steel, .0006)); t(cube(lambda u, v, n: P(8.575 + u, 16.60 + v, F + n), .060, .064, -.012, .012, 0, .0345, steel, .0006))
    label(t, lambda u, v, n: P(u, v, F + .055 + n), a, b + .068, .060, .030, red, paper, 1, 'DANGER', 3)
    for x_, z_, y_ in ((8.36, L1, 5.722), (8.30, L1, 5.722), (8.24, L1, 5.722)): t(turn(BK, x_, y_, [(.0135, .0005), (.0135, .004), (.0110, .005), (.0110, .016), (.0090, .017), (.0085, .008), (0, .008)], M['alu'], 18)); t(turn(BK, x_, y_, [(.0025, .008), (.0025, .0145), (0, .015)], brass, 6))       # three spare sockets at the back


def tree(t, sc, mover, roller, black, body, chrome, steel, alu, pack, dark, ink, paper, smoke, line, hole, tail, M):
    cx, cz = TREE; up = lambda a, b, n=0: P(a, b, n); o0 = lambda a, b, n=0: P(a, b, n)
    y_ = (4.700, 5.150, 5.600)                                                  # the three decks' tops
    t(turn(up, cx, cz, [(.260, F), (.260, F + .012), (.252, F + .016), (.075, F + .020), (.070, F + .060), (.050, F + .066)], black, 48)); sc(lambda a, b, n: P(a, b, F + .016 + n), [(cx + .225 * math.cos(q), cz + .225 * math.sin(q)) for q in [TAU * i / 6 for i in range(6)]], 0, .010, steel)
    t(turn(up, cx, cz, [(.036, F + .05), (.036, 6.395), (.032, 6.400), (0, 6.400)], steel, 28))
    for i, y in enumerate(y_):                                                    # a drive under each deck: hub, belt box, motor
        t(turn(up, cx, cz, [(.036, y - .100), (.105, y - .096), (.110, y - .090), (.110, y - .034), (.036, y - .030)], black, 36)); q = 2.5 + i * .25; c, s = math.cos(q), math.sin(q); f = lambda a, b, n, c=c, s=s: P(cx + a * c - b * s, cz + a * s + b * c, n)
        t(cube(f, .06, .330, -.045, .045, y - .092, y - .050, black, .006, 2)); t(turn(f, .275, 0, [(.036, y - .175), (.040, y - .170), (.040, y - .092)], M['gun'], 24)); t(turn(f, .300, 0, [(.020, y - .050), (.020, y - .020), (.017, y - .014)], body, 20)); sc(lambda a, b, n: f(a, b, y - .050 + n), [(.10, .032), (.10, -.032), (.22, .032), (.22, -.032)], 0, .005, steel)
        t(pipe(even(smooth([(cx + .275 * c, cz + .275 * s, y - .175), (cx + .24 * c, cz + .24 * s, y - .215), (cx + .10 * c, cz + .10 * s, y - .20), (cx + .040 * c, cz + .040 * s, y - .26), (cx + .040 * c, cz + .040 * s, y - .34)]), .03), .0045, body, 5))
    def disk(z0, r_in, r_out):                                                   # local: a deck with a turned rim, its film, the center ring with three pins
        o = [turn(o0, 0, 0, [(.045, -.024), (.500, -.018), (.522, -.016), (.525, -.013), (.525, -.002), (.522, 0), (.506, 0), (.504, -.0022), (.060, -.0022), (.045, -.0022), (.045, -.024)], alu, 72, 'deck')]
        for i in range(12): q = TAU * i / 12; o.append(turn(o0, .490 * math.cos(q), .490 * math.sin(q), [(.0062, -.0018), (0, -.0014)], dark, 8))
        if r_out: o.append(turn(o0, 0, 0, [(r_in, -.002), (r_in, .069), (r_in + .002, .070), (r_out * .72, .0705), (r_out * .721, .0690), (r_out - .001, .070), (r_out, .069), (r_out, -.002)], pack, 72, 'wound film'))
        o.append(turn(o0, 0, 0, [(.118, -.002), (.118, .040), (.112, .044), (.098, .044), (.096, .004), (.060, .004)], body, 40))
        for i in range(3): q = TAU * i / 3 + .4; o += [turn(o0, .107 * math.cos(q), .107 * math.sin(q), [(.009, .042), (.009, .085), (.012, .087), (.012, .097), (0, .098)], chrome, 12)]
        if r_out: a = .9; o.append(dashes(lambda u, v, n: P(u * math.cos(a) - v * math.sin(a), u * math.sin(a) + v * math.cos(a), n), [(r_out - .055, r_out - .002, -.012, .012)], paper, .0715))
        return o
    mover('Platter deck 2', cx, y_[1], cz, disk(0, .130, .445), 'y', 3.4); mover('Platter deck 3', cx, y_[2], cz, disk(0, .130, .300), 'y', 2.3)
    for q in disk(0, 0, 0): t(place(q, frame(cx, y_[0], cz)))
    # ------ film: from the leg over a slanting post to the head of the tree, down, onto the middle deck
    V = Vector; X, Z = V((1, 0, 0)), V((0, 0, 1)); r = .021
    def post(c, a, r, foot=None, L=.150):
        q = a.to_track_quat('Z', 'Y').to_matrix(); f = lambda u, v, n: c + a * .035 + q @ V((u, v, n)); h = L / 2
        t(turn(f, 0, 0, [(r * .4, -h - .012), (r * 1.6, -h - .010), (r * 1.6, -h - .003), (r - .001, -h), (r - .001, h), (r * 1.6, h + .003), (r * 1.6, h + .010), (r * .4, h + .012)], body, 24)); t(turn(f, 0, 0, [(r * .5, h + .012), (r * .45, h + .019), (0, h + .020)], chrome, 14)); t(turn(lambda u, v, n: f(u, v, -n), 0, 0, [(r * .5, h + .012), (r * .45, h + .019), (0, h + .020)], chrome, 14)); return f(0, 0, -h - .012), f(0, 0, h + .012)
    def onto(p, rad, y, sgn, k=16, span=1.5):                                         # tangent from p (x, z) to the winding, and along it
        d = V((p[0] - cx, p[1] - cz)); b = math.atan2(d.y, d.x) + sgn * math.acos(rad / d.length); return V((math.cos(b), math.sin(b))), [(P(cx + rad * math.cos(b + sgn * span * i / k), cz + rad * math.sin(b + sgn * span * i / k), y - W70 / 2), P(cx + rad * math.cos(b + sgn * span * i / k), cz + rad * math.sin(b + sgn * span * i / k), y + W70 / 2)) for i in range(k + 1)]
    c1, c2, c3 = P(XF, 16.770, 5.455), P(7.335, 16.905, 6.070), P(7.335, 16.905, 5.225)
    rows = belt([(16.185, 5.336, .024, -1), (16.288, 5.346, .046, 1), (16.394, 5.346, .0475, -1), (16.505, 4.812, .0275, 1), (16.722, 4.800, .0275, 1)], XF, (15.95, 5.38), (16.7495, 5.30))
    for q in film(belt([(15.560, 5.372, .0295, 1), (15.500, 5.535, .0245, -1)], XF, (15.90, 5.355), (15.4535, 5.470)), smoke, line, hole): t(q)
    f1, a1 = fold(c1, Z, c2 - c1, r); f2, a2 = fold(c2, c2 - c1, -Z, r); tan, wind = onto((7.335, 16.905), .4455, y_[1] + .036, 1); g = wind[0][0] - c3; g.z = 0; f3, a3 = fold(c3, -Z, g, r)
    for q in film(rows, smoke, line, hole): t(q)
    for q in film([rows[-1]] + f1 + f2, smoke, line, hole, back=False) + film(f2[-1:] + f3 + wind[:2], smoke, line) + film(wind[1:], tail): t(q)
    e1, e2 = post(c1, a1, r); t(cube(OP, 16.640, 16.790, 5.500, 5.507, .008, .060, black, .0015)); p = e2 if e2.z > e1.z else e1
    t(turn(lambda u, v, n: P(u, v, 5.507 + n), XR + .034, 16.735, [(.0265, 0), (.0275, .002), (.0275, .011), (.0255, .013), (.010, .013), (.010, .018), (0, .019)], body, 24)); t(bar((p.x, -p.y, p.z), (XR + .034, 16.762, 5.503), .006, steel, 10)); t(cube(OP, 16.742, 16.790, 5.455, 5.503, .016, .024, M['red'], .002))
    e1, e2 = post(c2, a2, r); hy = 6.330; p = e2 if e2.z > e1.z else e1; t(cube(up, cx - .048, cx + .048, cz - .048, cz + .048, hy - .035, hy + .035, black, .006, 2)); d = V((p.x - cx, -p.y - cz)); t(bar((cx, cz, hy), (p.x, -p.y, hy), .013, steel, 14)); t(bar((p.x, -p.y, hy + .012), (p.x, -p.y, p.z), .009, steel, 12))
    e1, e2 = post(c3, a3, r); p = e2 if e2.z > e1.z else e1; hy = 5.375; t(cube(up, cx - .046, cx + .046, cz - .046, cz + .046, hy - .025, hy + .025, black, .006, 2)); t(bar((cx, cz, hy), (p.x, -p.y, hy), .010, steel, 12)); t(bar((p.x, -p.y, hy + .008), (p.x, -p.y, p.z), .008, steel, 12))
    # ------ the other strand: from the wall side leg straight onto the upper deck
    xw = 2 * 7.975 - XF; c4 = P(xw, 16.770, 5.590); wt, wind = onto((xw, 16.79), .3005, y_[2] + .036, 1); g = wind[0][0] - c4; f4, a4 = fold(c4, Z, g, r)
    rows = belt([(16.288, 5.346, .041, 1), (16.394, 5.400, .031, -1), (16.505, 4.812, .0275, 1), (16.722, 4.800, .0275, 1)], xw, (15.95, 5.31), (16.7495, 5.30))
    for q in film(rows + f4 + wind[:2], smoke, line) + film(wind[1:], tail): t(q)
    e1, e2 = post(c4, a4, r); p = min((e1, e2), key=lambda v: abs(v.x - XL)); t(bar((p.x, -p.y, p.z), (XL - .010, 16.66, 5.47), .007, steel, 10)); t(cube(WL, 16.62, 16.70, 5.44, 5.50, .008, .024, black, .003))
