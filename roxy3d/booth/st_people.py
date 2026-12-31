"""Station "people": the house manager's position on the back wall (WALLS.md, 31 Dec 2026). A steel office desk with a 15 inch monochrome
monitor for the seating plan on its terminal box, a beige keyboard, a sloped control box for the ten functions, an intercom master station,
a key cabinet, a clipboard with the seating chart, visitor passes, a two-way radio.
After photos of real booths: S29 (monitors, clipboard, radio in its charger), S21 (dark blue console with a cream switch panel and bracketed
groups), S15 (terminal on its flat case, mug of pens, taped notes), M08 and C10 (clipboards on hooks, conduit, wall phone, bench light).
Local axes: u right as the viewer sees it, v out of the wall, z above the floor. Kept to u -.85..+.85, v 0..+.72."""
import bpy, bmesh, math, random
from mathutils import Matrix, Vector
from parts import *
from parts import _nodes, _mix, _noise, _range, _math, _bump
from parts90 import Kit90, TAPE
import kit

HP = math.pi / 2
X, F, WALL = 11.45, 4.2, 20.4
B = frame(X, F, WALL, math.pi)
W, H, BULGE = .270, .200, .018                                             # the visible picture
SCR = dict(u=-.300, z=1.060, v=.405, yaw=.10, lean=.11)                    # middle of the glass; turned a little toward the middle, tipped back
TOP = .745                                                                 # desk top
BOX = dict(u=.285, w=.275, f=.605, lip=.050, L=.312, lean=.70)             # the control box: middle, half width, front, front lip, length and tilt of the slope
SANS, BOLD, HAND, MONO = ('C:/Windows/Fonts/' + f for f in ('framd.ttf', 'arialbd.ttf', 'segoepr.ttf', 'courbd.ttf'))


# ---- materials ----
def aged(name, color, yellow, rough=.44, grain=.10):
    """ABS that yellowed in patches: dirt in the corners, rubbed edges, a few scratches (the desk PC's plastic)."""
    m, nt, b = _nodes(name); pos = nt.nodes.new('ShaderNodeNewGeometry').outputs['Position']
    col = _mix(nt, _range(nt, _noise(nt, 4.2, 4), .36, .66), color, yellow)
    col = _mix(nt, _range(nt, _noise(nt, 17, 6), .46, .72, 0, .50), col, tuple(c * .72 for c in yellow))
    e = _math(nt, 'MULTIPLY', _range(nt, edges(nt, .0028), .03, .26), _range(nt, _noise(nt, 60, 5), .40, .64))
    col = _mix(nt, _math(nt, 'MULTIPLY', e, .55), col, tuple(min(1, c * 1.32) for c in color))
    ao = nt.nodes.new('ShaderNodeAmbientOcclusion'); ao.samples = 12; ao.inputs['Distance'].default_value = .010
    d = _math(nt, 'MULTIPLY', _range(nt, ao.outputs['AO'], .80, .30), _range(nt, _noise(nt, 38, 5), .30, .62, .40, 1))
    col = _mix(nt, _math(nt, 'MULTIPLY', d, .75), col, (.070, .046, .024))
    mp = nt.nodes.new('ShaderNodeMapping'); nt.links.new(pos, mp.inputs[0]); mp.inputs['Rotation'].default_value = (.5, .9, .3); mp.inputs['Scale'].default_value = (12, 210, 210)
    s = _math(nt, 'MULTIPLY', _range(nt, _noise(nt, 1, 2, mp.outputs[0]), .735, .765), _range(nt, _noise(nt, 11, 3), .50, .62))
    col = _mix(nt, _math(nt, 'MULTIPLY', s, .7), col, (.13, .092, .055))
    grey = _math(nt, 'MULTIPLY', _range(nt, _noise(nt, 7.5, 7, rough=.68), .56, .70), _range(nt, _noise(nt, 90, 4), .35, .65, .35, 1))
    col = _mix(nt, _math(nt, 'MULTIPLY', grey, .38), col, (.115, .085, .055))
    nt.links.new(col, b.inputs['Base Color']); nt.links.new(_range(nt, _noise(nt, 24, 5), .3, .7, rough - .07, rough + .13), b.inputs['Roughness'])
    _bump(nt, b, _noise(nt, 900, 2), grain, .0005); return m


def lino(name, color):
    """Desk linoleum: fine marbling, a paler patch where the arms rest, cup rings, cuts."""
    m, nt, b = _nodes(name); n = _noise(nt, 60, 6, dist=.8); r = _noise(nt, 5, 5)
    col = _mix(nt, _range(nt, n, .38, .66), tuple(c * .72 for c in color), color); col = _mix(nt, _range(nt, r, .48, .70, 0, .55), col, tuple(c * 1.7 + .01 for c in color))
    col = _mix(nt, _range(nt, _noise(nt, 210, 2), .66, .70, 0, .5), col, tuple(c * 2.6 for c in color)); col = _mix(nt, _range(nt, _noise(nt, 14, 5), .60, .72, 0, .55), col, (.018, .015, .012))
    nt.links.new(col, b.inputs['Base Color']); nt.links.new(_range(nt, r, .3, .7, .56, .36), b.inputs['Roughness']); _bump(nt, b, n, .10, .0004); return m


# ---- shapes ----
def outline(hw, zb, zt, r, top=(), side=(), n=4, under=True):
    """A rounded rectangle in u/z, from the bottom right corner upward; extra points on the sides and the top at fractions -1..1."""
    c = [(hw - r, zb + r, -HP), (hw - r, zt - r, 0), (-hw + r, zt - r, HP), (-hw + r, zb + r, math.pi)]
    arc = lambda k: [(c[k][0] + r * math.cos(c[k][2] + HP * i / n), c[k][1] + r * math.sin(c[k][2] + HP * i / n)) for i in range(n + 1)]
    f = lambda a, b, t: a + (b - a) * (t + 1) / 2
    return (arc(0) + [(hw, f(zb + r, zt - r, t)) for t in side] + arc(1) + [(f(hw - r, -hw + r, t), zt) for t in top] + arc(2)
            + [(-hw, f(zt - r, zb + r, t)) for t in side] + arc(3) + [(f(-hw + r, hw - r, t), zb) for t in top if under])


def finish(name, bm, mats, sharp=38):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = add(name, me, None, smooth=True)
    for m in mats: me.materials.append(m)
    me.set_sharp_from_angle(angle=math.radians(sharp)); return o


def skin(name, rows, mats, caps=(True, True), slots=(), deep=.006, sharp=38):
    """Outlines (u, v, z) joined to a skin. slots = (row, point): faces pressed in as openings with a dark bottom (second material)."""
    bm = bmesh.new(); vs = [[bm.verts.new(P(*p)) for p in r] for r in rows]; n = len(rows[0]); grid = {}
    for k, (a, b) in enumerate(zip(vs, vs[1:])):
        for i in range(n): grid[k, i] = bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    if caps[0]: bm.faces.new(vs[0])
    if caps[1]: bm.faces.new(vs[-1])
    if caps[0] and caps[1]: bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    else:
        bm.normal_update(); k = sum(f.normal.dot(f.calc_center_median() - Vector((0, f.calc_center_median().y, 0))) for f in [grid[r, i] for r in (0, 1, 2) for i in range(n)])      # its first rings are the outer wall
        if k < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.normal_update()
    for s in slots:
        f = grid[s]; q = f.normal * deep
        for g in bmesh.ops.extrude_discrete_faces(bm, faces=[f])['faces']: g.material_index = 1; bmesh.ops.translate(bm, verts=g.verts, vec=-q)
    return finish(name, bm, mats, sharp)


def prism(name, prof, u0, u1, mat, bevel=.0015, seg=1, angle=25):
    """A side view [(v, z)] drawn from u0 to u1."""
    bm = bmesh.new(); A = [[bm.verts.new(P(u, v, z)) for v, z in prof] for u in (u0, u1)]; bm.faces.new(A[0]); bm.faces.new(A[1]); n = len(prof)
    for i in range(n): j = (i + 1) % n; bm.faces.new((A[0][i], A[0][j], A[1][j], A[1][i]))
    return from_bm(name, bm, mat, bevel=bevel, seg=seg, angle=angle)


def rects(name, qs, v, mat):
    """Flat marks (u0, u1, z0, z1) or four corners, all on one sheet that faces the viewer."""
    bm = bmesh.new()
    for q in qs:
        c = q if isinstance(q[0], tuple) else ((q[0], q[2]), (q[1], q[2]), (q[1], q[3]), (q[0], q[3])); bm.faces.new([bm.verts.new(P(u, v, z)) for u, z in c])
    bm.normal_update()
    for f in list(bm.faces):
        if f.normal.y > 0: f.normal_flip()
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return add(name, me, mat)


def flat(s, w, h, mat, font=SANS, align='CENTER', res=1):
    """Printed letters without thickness lying in u/v, reading from above; as large as w x h allows (left edge at 0 with align LEFT)."""
    c = bpy.data.curves.new('flat', 'FONT'); c.body = s; c.size = 1; c.align_x = align; c.align_y = 'CENTER'; c.font = bpy.data.fonts.load(font, check_existing=True); c.resolution_u = res
    t = bpy.data.objects.new('flat', c); kit.COL.objects.link(t); me = bpy.data.meshes.new_from_object(t); bpy.data.objects.remove(t)
    if res == 1:                                                           # small print: join points nobody can tell apart
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.040 if font == HAND else .020 if font == TAPE else .036); bmesh.ops.dissolve_limit(bm, angle_limit=.34 if font == HAND else .40, verts=bm.verts, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    lo = [min(p.co[i] for p in me.vertices) for i in range(2)]; hi = [max(p.co[i] for p in me.vertices) for i in range(2)]; k = min(w / (hi[0] - lo[0]), h / (hi[1] - lo[1]))
    me.transform(Matrix.Translation((-(lo[0] + hi[0]) / 2 if align == 'CENTER' else -lo[0], -(lo[1] + hi[1]) / 2, 0))); me.transform(Matrix.Diagonal((k, k, 1, 1))); return add('flat ' + s[:12], me, mat)


def box(name, *a, bevel=.002, seg=1, **kw):
    """The kit's box; edges too fine to see stay sharp."""
    return kit.box(name, *a, bevel=bevel if bevel > .0010 else 0, seg=seg, **kw)


def rod(name, a, b, r, mat, seg=12, r2=None):
    """A round bar with sharp ends (the kit's one has bevels; far too many triangles for so many small things)."""
    a, b = P(*a), P(*b); d = b - a; bm = bmesh.new(); seg = max(5, round(seg * .8)) if r < .007 else seg
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=d.length, matrix=Matrix.Translation((a + b) / 2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4())
    return finish(name, bm, [mat], 40)


def screw(u, v, z, mat, r=.004, up='z'):
    d = {'z': (0, 0, 1), 'u': (1, 0, 0), '-u': (-1, 0, 0), 'v': (0, 1, 0)}[up]; return rod('screw', (u, v, z), tuple(a + b * r * .5 for a, b in zip((u, v, z), d)), r, mat, 9, r * .75)


def stand(o, u, v, z, turn=0): o.matrix_world = Matrix.Translation(P(u, v, z)) @ Matrix.Rotation(HP, 4, 'X') @ Matrix.Rotation(turn, 4, 'Z') @ o.matrix_world; return o


def curve(pts, step=.034):
    """A smooth line through points (u, v, z)."""
    ps = [Vector(P(*p)) for p in pts]; w = [ps[0]] + ps + [ps[-1]]; out = []
    for a, b, c, d in zip(w, w[1:], w[2:], w[3:]):
        n = max(2, int((c - b).length / step))
        for i in range(n): t = i / n; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [ps[-1]]


def wire(name, line, r, mat, sides=6):
    bm = bmesh.new(); rows = []; n = len(line); s = Vector((.31, .52, .79))
    for i, c in enumerate(line):
        d = (line[min(n - 1, i + 1)] - line[max(0, i - 1)]).normalized(); s = (s - d * s.dot(d)).normalized(); q = d.cross(s)
        rows.append([bm.verts.new(c + (s * math.cos(2 * math.pi * k / sides) + q * math.sin(2 * math.pi * k / sides)) * r) for k in range(sides)])
    for a, b in zip(rows, rows[1:]):
        for k in range(sides): bm.faces.new((a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]))
    bm.faces.new(rows[0]); bm.faces.new(rows[-1]); return from_bm(name, bm, mat, smooth=True)


def coil(line, r, pitch, n=8):
    """The same line wound to a spring; its ends run out straight."""
    L = [0]
    for a, b in zip(line, line[1:]): L.append(L[-1] + (b - a).length)
    out, s, k = [], Vector((.2, .9, .3)), 0; m = int(L[-1] / pitch * n)
    for i in range(m + 1):
        x = L[-1] * i / m
        while k < len(L) - 2 and L[k + 1] < x: k += 1
        d = (line[k + 1] - line[k]); c = line[k] + d * ((x - L[k]) / max(1e-9, L[k + 1] - L[k])); d.normalize(); s = (s - d * s.dot(d)).normalized(); f = min(1, x / .02, (L[-1] - x) / .02)
        a = 2 * math.pi * i / n; out.append(c + (s * math.cos(a) + d.cross(s) * math.sin(a)) * r * f)
    return out


def strip(name, line, w, t, mat, across):
    """A flat band (lanyard) along a line; `across` = the direction of its width."""
    bm = bmesh.new(); a = Vector(across).normalized(); rows = []; n = len(line)
    for i, c in enumerate(line):
        d = (line[min(n - 1, i + 1)] - line[max(0, i - 1)]).normalized(); q = d.cross(a).normalized(); s = q.cross(d).normalized()
        rows.append([bm.verts.new(c + s * x * w / 2 + q * y * t / 2) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    for r, s in zip(rows, rows[1:]):
        for k in range(4): bm.faces.new((r[k], r[(k + 1) % 4], s[(k + 1) % 4], s[k]))
    bm.faces.new(rows[0]); bm.faces.new(rows[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bm.calc_volume(signed=True) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    return finish(name, bm, [mat], 30)


def upper_shell(name, rim, wells, deep, skirt, mat, dark):
    """The top half of a keyboard case: a deck at height 0 with sunk wells (u0, u1, v0, v1; they may overlap), a rounded rim and a skirt that hangs down."""
    u0, u1, v0, v1 = rim; cut = lambda a, b, qs: sorted({round(x, 5) for x in [a, b] + qs}); us = cut(u0, u1, [x for w in wells for x in w[:2]]); vs = cut(v0, v1, [x for w in wells for x in w[2:]]); bm = bmesh.new(); pts = {}
    def pt(i, j, h): return pts.setdefault((i, j, h), None) or pts.__setitem__((i, j, h), bm.verts.new(P(us[i], vs[j], h))) or pts[i, j, h]
    sunk = lambda i, j: any(w[0] - 1e-5 < us[i] and us[i + 1] < w[1] + 1e-5 and w[2] - 1e-5 < vs[j] and vs[j + 1] < w[3] + 1e-5 for w in wells) if 0 <= i < len(us) - 1 and 0 <= j < len(vs) - 1 else None
    for i in range(len(us) - 1):
        for j in range(len(vs) - 1):
            me = sunk(i, j); h = -deep if me else 0; bm.faces.new([pt(a, b, h) for a, b in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))]).material_index = int(me)
            for (di, dj), (p, q) in {(-1, 0): ((i, j), (i, j + 1)), (1, 0): ((i + 1, j + 1), (i + 1, j)), (0, -1): ((i + 1, j), (i, j)), (0, 1): ((i, j + 1), (i + 1, j + 1))}.items():
                o = sunk(i + di, j + dj)
                if not me and (o or o is None): z = -deep if o else -skirt; bm.faces.new((pt(*p, 0), pt(*p, z), pt(*q, z), pt(*q, 0)))
    bm.normal_update(); bmesh.ops.dissolve_limit(bm, angle_limit=.01, verts=bm.verts, edges=bm.edges, delimit={'MATERIAL'}); bm.normal_update()
    up = lambda e: len(e.link_faces) == 2 and all(abs(v.co.z) < 1e-6 for v in e.verts) and any(abs(f.normal.z) < .5 for f in e.link_faces); edge = lambda e: all(abs(v.co.x - u0) < 1e-5 or abs(v.co.x - u1) < 1e-5 or abs(v.co.y + v0) < 1e-5 or abs(v.co.y + v1) < 1e-5 for v in e.verts)
    bmesh.ops.bevel(bm, geom=[e for e in bm.edges if up(e) and not edge(e)], offset=.0009, segments=1, affect='EDGES', profile=.5)
    bmesh.ops.bevel(bm, geom=[e for e in bm.edges if up(e) and edge(e)], offset=.0030, segments=3, affect='EDGES', profile=.5)
    bm.normal_update(); top = max(bm.faces, key=lambda f: f.calc_area() * (f.material_index == 0) * (abs(f.normal.z) > .9))
    if top.normal.z < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    return finish(name, bm, [mat, dark], 30)


def build(M):
    PIV = {}; k = Kit90(M, 'wall2', PIV); rnd = random.Random(11)
    put = lambda o, m=None: k.fix(place(o, B if m is None else B @ m))
    b = lambda name, *a, **kw: put(box(name, *a, **{'seg': 1, **kw}))
    G = dict(desk=paint('tanker desk', (.112, .120, .112), .42, crinkle=.18, wear=.9, radius=.006, dirt=.5, grime=.6, chip=.05), lino=lino('desk linoleum', (.030, .044, .036)),
             beige=aged('terminal beige', (.430, .345, .225), (.385, .272, .140)), cream=aged('terminal key', (.520, .440, .310), (.470, .355, .205), .40), mid=aged('terminal key dark', (.215, .180, .128), (.190, .142, .084), .42),
             slot=plain('people slot', (.016, .013, .010), .8), tube=plain('people crt glass', (.0062, .0082, .0070), .085, coat=.6, vary=.1), led=glow('people led', (.10, 1, .16), 1.5), amb=glow('people led amber', (1, .42, .05), 1.3),
             ink=plain('people ink', (.022, .022, .028), .85), fade=plain('people form ink', (.10, .16, .24), .85), pen=plain('red pen', (.42, .020, .016), .7), blue=plain('blue pen', (.020, .045, .26), .7),
             paper=plain('people paper', (.60, .575, .50), .85, vary=.10), board=plain('hardboard', (.155, .080, .036), .55, vary=.35), yel=plain('sticky yellow', (.66, .52, .10), .85, vary=.08), pink=plain('sticky pink', (.62, .18, .23), .85, vary=.08),
             cable=plain('people beige cable', (.17, .155, .125), .55, vary=.25), black=plain('people black', (.012, .0118, .012), .50, vary=.3), rubber=plain('people rubber', (.016, .015, .015), .72, vary=.3),
             silver=plain('people silver', (.46, .45, .42), .45, vary=.2), mug=plain('mug glaze', (.52, .50, .44), .20, coat=.5, vary=.12), coffee=plain('coffee', (.012, .0055, .003), .08, coat=.5), conduit=metal('people conduit', (.46, .47, .48), .38, (.26, .26, .26)),
             lamp=glow('bench tube', (1, .90, .74), 7), cab=paint('key cabinet enamel', (.225, .205, .165), .45, crinkle=.15, wear=.9, radius=.005, dirt=.5, grime=.7, chip=.06), tray=plain('smoke tray', (.040, .034, .028), .28, coat=.4, vary=.25),
             tags=[plain('tag ' + n, c, .5, vary=.2) for n, c in (('red', (.40, .022, .018)), ('green', (.018, .17, .055)), ('blue', (.018, .060, .28)), ('yellow', (.56, .36, .030)), ('white', (.55, .52, .44)))],
             band=[plain('lanyard ' + n, c, .85, vary=.3) for n, c in (('blue', (.016, .040, .20)), ('red', (.30, .014, .014)), ('green', (.014, .110, .045)), ('gray', (.090, .092, .100)))])
    s = G['desk']

    # ================================================ the desk ================================================
    U, D0, D1 = .795, .022, .700
    b('desk frame', -U, U, D0, D1, TOP - .036, TOP - .0045, s, bevel=.006, seg=2); b('desk linoleum', -U + .014, U - .014, D0 + .012, D1 - .014, TOP - .008, TOP, G['lino'], bevel=.0012)
    b('desk trim', -U + .004, U - .004, D1 - .004, D1 + .0045, TOP - .0215, TOP - .0165, M['alu'], bevel=.0012)
    b('desk end', -.775, -.742, .045, .672, .055, TOP - .035, s, bevel=.004, seg=2); b('desk end foot', -.772, -.745, .075, .640, 0, .056, G['black'], bevel=.003)
    b('desk end recess', -.7765, -.7740, .100, .615, .13, TOP - .10, s, bevel=.001)
    b('modesty panel', -.744, .345, .120, .132, .16, TOP - .036, s, bevel=.002); b('modesty rib', -.744, .345, .131, .140, .16, .175, s, bevel=.002)
    b('knee rail', -.744, .345, .640, .668, TOP - .062, TOP - .035, s, bevel=.003)
    b('pedestal', .345, .775, .045, .668, .055, TOP - .035, s, bevel=.004, seg=2); b('pedestal foot', .355, .765, .075, .635, 0, .056, G['black'], bevel=.003)
    for y0, y1, n in ((.067, .340, 'LOST + FOUND'), (.346, .521, 'PASSES'), (.527, .702, 'ROTA')):
        b('drawer', .353, .767, .660, .684, y0, y1, s, bevel=.0045, seg=2); q = y1 - .048
        for u in (.505, .615): b('pull post', u - .005, u + .005, .683, .705, q - .005, q + .005, M['chrome'], bevel=.001)
        b('pull', .494, .626, .7015, .7090, q - .0065, q + .0065, M['chrome'], bevel=.0025, seg=2)
        b('card holder', .522, .598, .683, .6862, q - .045, q - .020, M['chrome'], bevel=.0008); b('card', .5265, .5935, .686, .6866, q - .0415, q - .0235, G['paper'], bevel=0); put(stand(flat(n, .056, .009, G['ink'], MONO), .560, .6869, q - .0325))
    put(rod('desk lock', (.738, .683, .672), (.738, .6885, .672), .0085, M['chrome'], 16)); b('desk lock slot', .7372, .7388, .688, .6889, .667, .677, M['dark'], bevel=0)
    # under it: power strip on the panel, cables down through the grommet, a bin with paper
    b('power strip', -.420, -.060, .132, .168, .500, .552, G['cream'], bevel=.004, seg=2); b('power switch', -.408, -.388, .1675, .1715, .516, .536, plain('people switch red', (.40, .02, .015), .35), bevel=.0015)
    for i in range(5):
        u = -.345 + i * .062; b('outlet', u - .017, u + .017, .1675, .1688, .509, .543, G['mid'], bevel=.0004)
        if i in (0, 1, 3): b('plug', u - .013, u + .013, .1685, .196, .512, .538, G['black'], bevel=.004); put(wire('mains', curve([(u, .188, .536), (u + .005, .186, .580), (u * .5 - .16, .170, .640), (-.190 + i * .008, .150, .700)]), .0036, G['black']))
    put(wire('strip lead', curve([(-.062, .150, .526), (-.030, .152, .500), (-.010, .150, .300), (.020, .152, .190), (.060, .160, .012), (.200, .160, .006), (.338, .150, .006)]), .0042, G['cable']))
    put(skin('bin', [[(q[0], q[1] - .0, z) for q in [((r - t) * math.cos(2 * math.pi * i / 18), (r - t) * math.sin(2 * math.pi * i / 18)) for i in range(18)]] for r, t, z in ((.103, 0, .002), (.106, 0, .012), (.132, 0, .285), (.1365, 0, .287), (.1365, 0, .297), (.130, 0, .297), (.128, 0, .284), (.101, 0, .012))], [M['gun']], (True, True)), Matrix.Translation(P(-.560, .420, 0)))
    for i, (u, v, z, r) in enumerate(((-.600, .400, .225, .047), (-.520, .455, .232, .050), (-.555, .375, .270, .044))):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)
        for q in bm.verts: q.co *= 1 + rnd.uniform(-.17, .10)
        put(from_bm('crumpled paper', bm, G['yel'] if i == 1 else G['paper']), Matrix.Translation(P(u, v, z)))

    # the round stool, pushed under (C10)
    T = Matrix.Translation(P(.060, .455, 0)); t = lambda o: put(o, T)
    t(lathe('stool seat', 0, 0, [(0, .560), (.160, .560), (.172, .566), (.176, .580), (.176, .600), (.170, .614), (.150, .622), (0, .626)], G['black'], 26)); t(lathe('stool band', 0, 0, [(.1765, .572), (.1785, .574), (.1785, .588), (.1765, .590)], M['chrome'], 32))
    for i in range(4): x, y = math.cos(.4 + HP * i), math.sin(.4 + HP * i); t(rod('stool leg', (.120 * x, .120 * y, .562), (.172 * x, .172 * y, .012), .0105, M['chrome'], 12)); t(rod('stool tip', (.171 * x, .171 * y, .016), (.173 * x, .173 * y, 0), .0135, G['rubber'], 12))
    t(wire('stool ring', [Vector(P(.146 * math.cos(2 * math.pi * i / 24), .146 * math.sin(2 * math.pi * i / 24), .200)) for i in range(25)], .0080, M['chrome'], 5))

    # ================================================ terminal box and monitor ================================================
    T = Matrix.Translation(P(SCR['u'], SCR['v'], 0)) @ Matrix.Rotation(SCR['yaw'], 4, 'Z'); t = lambda o: put(o, T); z0, z1 = TOP + .008, TOP + .092         # its own axes: 0 = under the glass
    for u in (-.155, .155):
        for v in (-.020, -.270): t(rod('box foot', (u, v, TOP - .0005), (u, v, z0 + .002), .011, G['rubber'], 14))
    t(box('terminal box', -.186, .186, -.300, .010, z0, z1, G['beige'], bevel=.004, seg=2)); t(box('terminal front', -.187, .187, .006, .0220, z0 - .001, z1 + .001, G['beige'], bevel=.0045, seg=3))
    for i in range(7): t(box('terminal vent', -.166, .010, .0212, .0226, z0 + .0145 + i * .0086, z0 + .0182 + i * .0086, G['slot'], bevel=0))
    t(box('terminal badge', .052, .118, .0212, .0236, z1 - .029, z1 - .013, G['black'], bevel=.0008)); t(stand(flat('DINK DONK', .054, .0075, G['silver'], BOLD), .085, .0239, z1 - .021)); t(stand(flat('SEATING TERMINAL 4', .072, .005, G['ink']), .088, .0223, z1 - .039))
    t(box('terminal switch frame', .140, .166, .0212, .0238, z0 + .018, z0 + .040, G['black'], bevel=.001)); t(prism('terminal switch', [(.0225, z0 + .021), (.0290, z0 + .021), (.0250, z0 + .029), (.0245, z0 + .037), (.0225, z0 + .037)], .1435, .1625, G['black'], .0006))
    for i, m in enumerate((G['led'], G['amb'])): t(box('terminal led', .058 + i * .022, .067 + i * .022, .0212, .0230, z0 + .025, z0 + .0285, m, bevel=.0004)); t(stand(flat(('POWER', 'LINE')[i], .014, .0032, G['ink']), .0625 + i * .022, .0222, z0 + .020))
    for i in range(9): t(box('terminal side vent', .1855, .1866, -.235 + i * .014, -.228 + i * .014, z0 + .020, z1 - .018, G['slot'], bevel=0)); t(box('terminal side vent', -.1866, -.1855, -.235 + i * .014, -.228 + i * .014, z0 + .020, z1 - .018, G['slot'], bevel=0))
    # the turning foot
    t(lathe('foot plate', 0, -.105, [(0, z1 - .001), (.108, z1 - .001), (.110, z1 + .002), (.109, z1 + .009), (.100, z1 + .0135), (.080, z1 + .0145), (0, z1 + .0145)], G['beige'], 30)); t(lathe('foot turn', 0, -.105, [(0, z1 + .012), (.074, z1 + .012), (.074, z1 + .019), (0, z1 + .019)], G['slot'], 32))
    t(skin('foot neck', [[(u, v - .105, z) for u, v in outline(a, -d, d, .018, n=4)] for a, d, z in ((.082, .066, z1 + .0185), (.084, .068, z1 + .021), (.095, .072, z1 + .040), (.102, .075, z1 + .064))], [G['beige']]))
    # housing: front frame with a funnel into the bowed glass, chin with two knobs and a push switch, stepped back with air slots
    N = Matrix.Translation(P(SCR['u'], SCR['v'], SCR['z'])) @ Matrix.Rotation(SCR['yaw'], 4, 'Z') @ Matrix.Rotation(-SCR['lean'], 4, 'X'); t = lambda o: put(o, N)
    surf = lambda u, z: -BULGE * ((2 * u / W) ** 2 + (2 * z / H) ** 2) / 2; HW, HB, HT, fr, kk = .181, .167, .131, .021, .0055
    tops = [x for i in range(9) for x in (-.80 + i * .187, -.80 + i * .187 + .105)]; sides = []
    ftop, fside = [-.8 + i * .32 for i in range(6)], [-.6 + i * .4 for i in range(4)]
    ol = lambda d, r, v: [(u, v, z) for u, z in outline(HW - d, -HB + d, HT - d, max(.003, r - d * .6), ftop, fside)]
    def mouth(gw, a, c_, r, v, bow=0):
        out = []
        for u, z in outline(gw, a, c_, r, ftop, fside): c = (a + c_) / 2; h = (c_ - a) / 2; q = u * (1 + bow * (1 - ((z - c) / h) ** 2)); z = c + (z - c) * (1 + bow * (1 - (u / gw) ** 2)); out.append((q, v if v is not None else surf(q, z), z))
        return out
    OW, O0, O1, gw, gh = .1515, -.1135, .1125, W / 2 + .0012, H / 2 + .0012
    rows = [ol(.005, .010, -.046), ol(0, .010, -.046), ol(0, .010, fr - kk)] + [ol(kk * (1 - math.cos(a)), .010, fr - kk + kk * math.sin(a)) for a in (HP / 3, HP * 2 / 3)] + [ol(kk, .010, fr), ol(kk + .0014, .010, fr), mouth(OW + .0014, O0 - .0014, O1 + .0014, .013, fr)]
    rows += [mouth(OW - .003 * math.sin(a), O0 + .003 * math.sin(a), O1 - .003 * math.sin(a), .0125, fr - .003 * (1 - math.cos(a))) for a in (0, HP / 2, HP * .95)]
    rows += [[(u, v + a, z) for u, v, z in mouth(gw + d, -gh - d, gh + d, .020, None, .014)] for d, a in ((.0024, .0038), (.0008, .0026), (0, .0010), (-.0002, -.0040))]
    t(skin('monitor frame', rows, [G['beige']], (False, False), sharp=50))
    ring_ = [(u, z) for u, _, z in mouth(gw + .003, -gh - .003, gh + .003, .023, None, .014)]; bm = bmesh.new(); mid = bm.verts.new(P(0, -.0015, 0)); last = None
    for j in range(1, 6):
        r = [bm.verts.new(P(u * j / 5, surf(u * j / 5, z * j / 5) - .0015, z * j / 5)) for u, z in ring_]; n = len(r)
        for i in range(n): bm.faces.new((mid, r[i], r[(i + 1) % n]) if last is None else (last[i], r[i], r[(i + 1) % n], last[(i + 1) % n]))
        last = r
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.normal_update()
    if sum(f.normal.y for f in bm.faces) > 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    t(finish('monitor glass', bm, [G['tube']], 60))
    back = lambda v, w, d, h, r: [(u, v, z) for u, z in outline(w, -d, h, r, tops, sides, under=False)]
    rows = [back(-.0460, .1745, .1605, .1245, .008), back(-.0485, .1745, .1605, .1245, .008), back(-.0490, .1785, .1645, .1285, .009), back(-.0500, .1790, .1650, .1290, .009), back(-.0600, .1785, .1645, .1290, .010), back(-.0960, .1770, .1625, .1285, .010), back(-.1020, .1765, .1620, .1285, .010), back(-.1380, .1745, .1585, .1275, .011),
            back(-.1440, .1740, .1575, .1270, .011), back(-.1660, .1700, .1530, .1240, .012), back(-.1700, .1560, .1400, .1140, .014), back(-.2700, .1360, .1120, .1010, .016), back(-.2750, .1310, .1070, .0960, .015)]
    tp = 10                                                               # first extra point of the top
    t(skin('monitor back', rows, [G['beige'], G['slot']], slots=[(r, tp + 2 * i) for r in (4, 6) for i in range(9)]))
    for sd in (-1, 1):                                                     # nine air slots down each side, flush with the slightly tapering wall
        bm = bmesh.new(); w = lambda v: sd * (.1785 - (-.060 - v) / .078 * .0040 + .0005)
        for i in range(9):
            z = -.092 + i * .0190; q = [bm.verts.new(P(w(v), v, a)) for v, a in ((-.068, z), (-.130, z + .001), (-.130, z + .0075), (-.068, z + .0070))]; g = bm.faces.new(q); g.normal_update()
            if g.normal.x * sd < 0: g.normal_flip()
        t(finish('monitor side slots', bm, [G['slot']]))
    zc = -.1415
    for u, w in ((.030, 'BRIGHT'), (.066, 'CONTRAST')):
        t(rod('monitor knob well', (u, fr - .002, zc), (u, fr + .0008, zc), .0112, G['slot'], 22)); q = 20
        t(skin('monitor knob', [[(u + r * (1 - .07 * (i % 2)) * math.cos(2 * math.pi * i / q), v, zc + r * (1 - .07 * (i % 2)) * math.sin(2 * math.pi * i / q)) for i in range(q)] for r, v in ((.0092, fr), (.0090, fr + .0070), (.0078, fr + .0082))], [G['mid']], sharp=30)); t(stand(flat(w, .024, .0034, G['ink']), u, fr + .0002, zc + .0158))
    t(box('monitor power frame', .117, .143, fr - .002, fr + .0012, zc - .0085, zc + .0085, G['slot'], bevel=.0006)); t(box('monitor power', .1190, .1410, fr, fr + .0052, zc - .0065, zc + .0065, G['cream'], bevel=.0014, seg=2)); t(rod('monitor led', (.1025, fr - .001, zc), (.1025, fr + .0014, zc), .0022, G['led'], 14))
    t(box('monitor badge', -.1600, -.0900, fr - .001, fr + .0012, zc - .0065, zc + .0065, G['black'], bevel=.0006)); t(stand(flat('DINK DONK  M15', .062, .0068, G['silver'], BOLD), -.1250, fr + .0015, zc))
    f = k.face(X - SCR['u'], F + SCR['z'], WALL - SCR['v'], math.pi + SCR['yaw'], lean=SCR['lean']); f.crt('crt seats', 0, 0, W, H, BULGE, 0)
    put(wire('monitor cable', curve([(-.330, .120, 1.010), (-.335, .066, .990), (-.330, .055, .900), (-.300, .050, .800), (-.250, .055, .7515), (-.190, .060, .7500)]), .0042, G['cable']))
    put(rod('strain relief', (-.330, .130, 1.012), (-.332, .100, 1.006), .0078, G['cable'], 12, r2=.0055))
    put(lathe('desk grommet', -.185, .066, [(0, TOP), (.030, TOP), (.030, TOP + .003), (.024, TOP + .0045), (0, TOP + .0035)], G['black'], 24))

    # ================================================ keyboard: 101 keys ================================================
    KB = Matrix.Translation(P(-.285, .565, TOP)) @ Matrix.Rotation(.035, 4, 'Z'); t = lambda o: put(o, KB); KW, KD, tilt = .226, .083, .085
    t(prism('keyboard', [(-KD + .0060, .0010), (-KD + .0012, .0060), (-KD + .0012, .0262), (KD - .0012, .0070), (KD - .0012, .0048), (KD - .0050, .0010)], -KW + .0012, KW - .0012, G['beige'], 0))        # the lower shell; a fine seam under the upper one
    kd = KB @ Matrix.Translation(P(0, -KD + .024, .0318)) @ Matrix.Rotation(math.atan2(.0153, 2 * KD - .034), 4, 'X'); t = lambda o: put(o, kd); PT = .0190        # the sloping key bed: v toward the hands
    keys = [[], []]; wells = []
    def key(x, y, w=1, dark=0, tall=1): keys[dark].append((x * PT, y * PT, w * PT, tall * PT))
    y0 = .55
    for x in [0] + [2 + i for i in range(4)] + [6.5 + i for i in range(4)] + [11 + i for i in range(4)]: key(x, 0, 1, 1 if x == 0 or 6 < x < 11 else 0)
    for i in range(13): key(i, 1 + y0)
    key(13, 1 + y0, 2, 1); key(0, 2 + y0, 1.5, 1); [key(1.5 + i, 2 + y0) for i in range(12)]; key(13.5, 2 + y0, 1.5); key(0, 3 + y0, 1.75, 1); [key(1.75 + i, 3 + y0) for i in range(11)]; key(12.75, 3 + y0, 2.25, 1)
    key(0, 4 + y0, 2.25, 1); [key(2.25 + i, 4 + y0) for i in range(10)]; key(12.25, 4 + y0, 2.75, 1); key(0, 5 + y0, 1.5, 1); key(2.5, 5 + y0, 1.5, 1); key(4, 5 + y0, 7); key(11, 5 + y0, 1.5, 1); key(13.5, 5 + y0, 1.5, 1)
    for i in range(3): key(15.4 + i, 0, 1, 1); key(15.4 + i, 1 + y0, 1, 1); key(15.4 + i, 2 + y0, 1, 1); key(15.4 + i, 5 + y0, 1, 1)
    key(16.4, 4 + y0, 1, 1)
    for j in range(4):
        for i in range(3): key(18.8 + i, 1 + y0 + j, 1, 1 if j == 0 else 0)
    key(21.8, 1 + y0, 1, 1); key(21.8, 2 + y0, 1, 1, 2); key(18.8, 5 + y0, 2); key(20.8, 5 + y0); key(21.8, 4 + y0, 1, 1, 2)
    ox, oy = -22.8 * PT / 2, .004
    wells = [(ox + a * PT - .0021, ox + d * PT + .0021, oy + c * PT - .0021, oy + e * PT + .0021) for a, c, d, e in ((0, 0, 1, 1), (2, 0, 6, 1), (6.5, 0, 10.5, 1), (11, 0, 15, 1), (0, 1 + y0, 15, 5 + y0), (0, 4.9 + y0, 1.5, 6 + y0), (2.5, 4.9 + y0, 12.5, 6 + y0), (13.5, 4.9 + y0, 15, 6 + y0),
             (15.4, 0, 18.4, 1), (15.4, 1 + y0, 18.4, 3 + y0), (16.4, 4 + y0, 17.4, 5.1 + y0), (15.4, 5 + y0, 18.4, 6 + y0), (18.8, 1 + y0, 22.8, 6 + y0))]
    t(upper_shell('keyboard top', (-KW, KW, -.0243, .1428), wells, .0068, .0086, G['beige'], G['slot']))
    for ks, m in zip(keys, (G['cream'], G['mid'])):
        bm = bmesh.new()
        for x, y, w, d in ks:
            g = .0009; e = .0032; r = [[(x + g, y + g), (x + w - g, y + g), (x + w - g, y + d - g), (x + g, y + d - g)], [(x + e, y + .0018), (x + w - e, y + .0018), (x + w - e, y + d - .0046), (x + e, y + d - .0046)]]
            lo, hi = ([bm.verts.new(P(ox + u, oy + v, h)) for u, v in q] for q, h in zip(r, (-.0066, .0062))); bm.faces.new(hi)
            for i in range(4): bm.faces.new((lo[i], lo[(i + 1) % 4], hi[(i + 1) % 4], hi[i]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.normal_update()
        t(from_bm('keys', bm, m))
    for y, x0, s_ in ((1, .0, '`1234567890-='), (2, 1.5, 'QWERTYUIOP[]'), (3, 1.75, "ASDFGHJKL;'"), (4, 2.25, 'ZXCVBNM,./')):
        for i, c in enumerate(s_): o = flat(c, .0050, .0050 if c not in "`-,.'" else .0022, G['ink'], BOLD); o.matrix_world = Matrix.Translation(P(ox + (x0 + i + .40) * PT, oy + (y + y0 + .36) * PT, .0064)); t(o)
    for i in range(3): t(box('key led', ox + (19.3 + i * 1.1) * PT, ox + (19.3 + i * 1.1) * PT + .005, oy + .45 * PT, oy + .45 * PT + .0024, 0, .0010, G['led'] if i == 0 else G['slot'], bevel=0))
    o = flat('DINK DONK', .030, .0050, G['ink'], BOLD); o.matrix_world = Matrix.Translation(P(ox + 20.85 * PT, oy + .10 * PT, .0004)); t(o)
    put(wire('keyboard cable', curve([(-.360, .485, .757), (-.374, .466, .7515), (-.440, .456, .7495), (-.510, .440, .7495), (-.536, .390, .7495), (-.540, .200, .7495), (-.500, .082, .7495), (-.360, .062, .7495), (-.200, .066, .7510)]), .0034, G['cable']))

    # ================================================ the control box ================================================
    u0, w_, fz, lip, L, ln = BOX['u'], BOX['w'], BOX['f'], BOX['lip'], BOX['L'], BOX['lean']; zf = TOP + .007; a1 = zf + lip; bv, bz = fz - L * math.sin(ln), a1 + L * math.cos(ln)
    prof = lambda d: [(fz + d - .004, zf), (fz + d, zf + .006), (fz + d, a1 + d * .3), (bv + d * .4, bz + d), (bv - .115 - d, bz + d), (bv - .125 - d, bz - .010), (bv - .125 - d, zf)]
    put(prism('control box', prof(0), u0 - w_ + .008, u0 + w_ - .008, M['blue'], .003, 2)); [put(prism('control box cheek', prof(.0065), a, a + .012, M['blue'], .0022, 1)) for a in (u0 - w_ - .002, u0 + w_ - .010)]
    for u in (u0 - w_ + .03, u0 + w_ - .03):
        for v in (fz - .04, bv - .09): put(rod('control box foot', (u, v, TOP - .0005), (u, v, zf + .001), .012, G['rubber'], 14))
    for su, uu in (('u', u0 + w_ + .002), ('-u', u0 - w_ - .002)):
        for v, z in ((bv - .10, zf + .03), (fz - .03, zf + .03), (bv - .10, bz - .03), (bv + .02, bz - .055)): put(screw(uu, v, z, M['steel'], .0045, su))
        for i in range(7): x = bv - .070 + i * .013; e = .0004 if su == 'u' else -.0004; put(box('cheek vent', min(uu, uu + e), max(uu, uu + e), x, x + .006, zf + .075, zf + .165, G['slot'], bevel=0))
    for i in range(3): put(screw(u0 - .18 + i * .18, bv - .058, bz, M['steel'], .0045))
    mid_ = (bv + fz) / 2, (bz + a1) / 2; f = k.face(X - u0, F + mid_[1], WALL - mid_[0], 'back', lean=ln); top = f.panel(-.258, .258, -.148, .148, M['beige'], r=.004, screws=False)
    ink, red = M['ink'], G['pen']
    def word(s_, u, v, h=.0072, w=.060, m=None, t=None):                     # the kit's printed legend and tape, with flat letters
        for i, l in enumerate(s_.split('\n')): f.fix(flat(l, w, h, m or M['print']), u, v + (i - s_.count('\n') / 2) * h * 1.65, (f.top if t is None else t) + .0002)
    def tape(s_, u, v, w, h):
        tilt = ((u * 53 + v * 17) % 1 - .5) * .03; f.fix(box('tape', -w / 2, w / 2, -h / 2, h / 2, 0, .0007, M['tape'], bevel=.00025, seg=1), u, v, f.top, tilt); f.fix(flat(s_, w - .011, h * .56, M['raised'], TAPE), u, v, f.top + .0009, tilt)
    def group(a, c, v, s_, w, m=ink):                                       # a printed bracket with its title in the gap, as on the real panels
        mid = (a + c) / 2; g = w / 2 + .006
        for x0_, x1_ in ((a, mid - g), (mid + g, c)): f.box('bracket', x0_, x1_, v - .0005, v + .0005, top, top + .0002, m, bevel=0)
        for x in (a, c): f.box('bracket', x - .0005, x + .0005, v - .010, v, top, top + .0002, m, bevel=0)
        word(s_, mid, v, .0062, w, m)
    f.text('display people', -.0640, -.1100, .300, .036, 24, 2, 'vfd')
    word('HOUSE', .1180, -.1190, .0058, .030, ink); word('MANAGER', .1180, -.1090, .0058, .036, ink); word('PANEL 4', .1180, -.0990, .0050, .030, ink)
    cap = lambda n, c, u, v, kd_=.0082: f.mov(flat(c, .024, .0085, ink, BOLD, res=2), n, f.mat(u, v, top) @ Matrix.Translation((0, 0, kd_)))
    U4 = (-.2080, -.1120, -.0160, .0800)
    for i, (n, w) in enumerate((('Find a chatter', 'FIND'), ('Follow a chatter', 'FOLLOW'), ('Step out and hold the seat', 'STEP OUT'), ('Reeducate a chatter', 'REEDUCATE'))):
        tape(w, U4[i], -.0620, min(.086, .0088 * len(w) + .016), .0150); f.key(n, U4[i], -.0330, .044, .028); cap(n, f'F{i + 1}', U4[i], -.0330)
    group(-.244, .122, -.0060, 'PRESS, THEN TYPE THE NAME', .118)
    for i, (n, w) in enumerate((('Seat to hold', 'PICK A SEAT'), ('Hold the seat for a guest', 'HOLD SEAT'), ('Release a held seat', 'RELEASE SEAT'))):
        tape(w, U4[i], .0330, min(.086, .0088 * len(w) + .016), .0150); f.key(n, U4[i], .0620, .044, .028); cap(n, f'F{i + 5}', U4[i], .0620)
    group(-.244, .020, .0890, 'SEATS', .024)
    tape('YEE FRONT', U4[3], .0330, .080, .0150); f.button('Yee to the front', U4[3], .0640, .0140, M['yellow'])
    f.box('serial plate', -.244, -.176, .108, .130, top, top + .0008, M['alu'], bevel=.0003); word('DGG CONTROLS\nMODEL HM-10  NO. 0417', -.210, .119, .0045, .060, ink, top + .0008)
    f.box('masking note', -.135, -.010, .1080, .1290, top, top + .0004, M['masking'], bevel=0); f.fix(flat('ask first, kick later', .108, .0125, G['blue'], HAND), -.0725, .1185, top + .0006, .01)
    # the two that hurt: their own red-lined plate, both under covers
    f.panel(.142, .250, -.139, .106, M['gun'], t=.0018, h=top, screws=False); word('CAREFUL', .196, -.1260, .0070, .050); f.box('stripe', .160, .232, -.1170, -.1155, f.top, f.top + .0002, red, bevel=0)
    f.key('Remove a chatter', .196, -.0800, .026, .022, M['redcap']); f.cover('Remove a chatter', .196, -.0800, .042, .044); tape('REMOVE', .196, -.0390, .070, .0150)
    f.lens('Everyone leaves', .196, .0230, .0240); f.cover('Everyone leaves', .196, .0230, .042, .044); tape('EVERYONE OUT', .196, .0660, .094, .0150); word('LIFT COVER FIRST', .196, .0890, .0050, .060); f.top = top
    for u, v, h in [(x, y, top) for x in (-.247, .247) for y in (-.137, .137)] + [(x, y, top + .0018) for x in (.149, .243) for y in (-.132, .099)]: f.fix(lathe('screw', 0, 0, [(.0048, 0), (.0046, .0009), (.0032, .0015), (0, .0016)], M['steel'], 12), u, v, h); f.fix(box('screw slot', -.0034, .0034, -.0006, .0006, .0014, .0018, M['dark'], bevel=0), u, v, h, u * 37 + v * 91)
    # on its flat top: an engraved sign
    q = Matrix.Translation(P(u0, bv - .052, bz + .003))
    put(prism('sign foot', [(-.018, 0), (.018, 0), (.004, .010), (-.004, .010)], -.085, .085, M['alu'], .001), q); q = q @ Matrix.Translation(P(0, .001, .006)) @ Matrix.Rotation(-.20, 4, 'X')
    put(box('sign', -.092, .092, -.0015, .0015, 0, .040, G['black'], bevel=.0008, seg=1), q); put(stand(flat('HOUSE MANAGER', .160, .0165, G['paper'], BOLD), 0, .0018, .0235), q); put(rects('sign rule', [(-.086, .086, .0050, .0058), (-.086, .086, .0345, .0353)], .0018, G['paper']), q)
    for i, u in enumerate((.12, .18)): put(wire('box cable', curve([(u, bv - .124, .800), (u - .004, bv - .165, .790), (u - .04, .110, .7510), (u - .16, .080, .7500), (-.165, .070, .7515)]), .0036, (G['black'], G['cable'])[i]))
    # ================================================ the intercom master station ================================================
    q = Matrix.Translation(P(.300, 0, 1.285)); t = lambda o: put(o, q); iw, ih = .132, .222                                  # its middle, its foot
    t(box('intercom back', -iw + .004, iw - .004, 0, .016, .004, ih - .004, G['black'], bevel=.002)); t(prism('intercom', [(.012, 0), (.050, 0), (.056, .006), (.046, ih - .006), (.040, ih), (.012, ih)], -iw, iw, G['beige'], .0035, 3))
    slope = math.atan2(.010, ih - .012); q2 = q @ Matrix.Translation(P(0, .056, .006)) @ Matrix.Rotation(slope, 4, 'X'); t2 = lambda o: put(o, q2)            # on its sloping front: v = out
    t2(box('cradle', -.122, -.052, -.002, .0012, .006, ih - .018, G['mid'], bevel=.0006))
    for a in (.022, ih - .062): t2(box('cradle cup', -.112, -.062, -.002, .0080, a, a + .030, G['mid'], bevel=.003, seg=2))
    rows = []                                                              # the handset
    for z, hw, v0, v1 in ((-.004, .017, .010, .020), (-.001, .023, .006, .026), (.012, .0255, .0045, .031), (.040, .0255, .0050, .034), (.055, .020, .013, .037), (.075, .0165, .020, .040), (.108, .0155, .022, .0415), (.141, .0165, .020, .040), (.161, .020, .013, .037), (.176, .0255, .0050, .034), (.204, .0255, .0045, .031), (.217, .023, .006, .026), (.220, .017, .010, .020)):
        rows.append([(-.087 + u, (v0 + v1) / 2 + v, z - .004) for u, v in outline(hw, -(v1 - v0) / 2, (v1 - v0) / 2, min(hw, (v1 - v0) / 2) * .62, n=2)])
    t2(skin('handset', rows, [G['black']], sharp=50)); t2(box('hook', -.092, -.082, 0, .012, .128, .134, G['black'], bevel=.001))
    t2(box('grille', -.040, .118, -.002, .0004, .122, .200, G['slot'], bevel=0))
    for i in range(12): t2(box('grille bar', -.0405, .1185, -.001, .0022, .1215 + i * .00673, .1215 + i * .00673 + .0040, G['beige'], bevel=0))
    t2(box('directory', -.040, .118, -.002, .0008, .022, .114, G['black'], bevel=.0004))
    names = ('LOBBY', 'BOX OFFICE', 'HALL LEFT', 'HALL RIGHT', 'JANNIES', 'CANDY BAR', 'DOORS', 'STAFF ROOM', 'ROOF', 'ALL CALL')
    for i, n in enumerate(names):
        u, z = (-.036, .040)[i % 2], .098 - (i // 2) * .0172; t2(box('station key', u, u + .013, 0, .0046, z - .0055, z + .0055, G['mid'] if n != 'ALL CALL' else G['tags'][0], bevel=0)); t2(box('station strip', u + .016, u + .0725, 0, .0012, z - .0060, z + .0060, G['paper'], bevel=0)); o = flat(n, .050, .0054, G['ink'], MONO, 'LEFT'); t2(stand(o, u + .019, .0015, z))
    t2(rod('call lamp', (.108, -.001, .0125), (.108, .0022, .0125), .0030, G['amb'], 14)); t2(stand(flat('DINKSOUND', .040, .0052, G['ink'], BOLD), -.018, .0003, .0125)); t2(stand(flat('CALL', .012, .0036, G['ink']), .096, .0003, .0125))
    put(wire('handset cord', coil(curve([(.213, .072, 1.281), (.211, .076, 1.262), (.190, .072, 1.190), (.140, .060, 1.128), (.110, .050, 1.150), (.120, .040, 1.215), (.166, .034, 1.262), (.180, .030, 1.292)], .012), .0058, .0125, 6), .0020, G['black'], 3))
    # ---- conduit from the ceiling, junction box, feed to the light and the intercom
    c = G['conduit']; put(rod('conduit', (.300, .024, 2.745), (.300, .024, 2.235), .0105, c, 14)); b('junction box', .245, .355, .001, .048, 2.130, 2.240, c, bevel=.003); b('junction lid', .243, .357, .047, .0505, 2.128, 2.242, c, bevel=.001)
    for u, z in ((.254, 2.139), (.346, 2.231)): put(screw(u, .0505, z, M['steel'], .004, 'v'))
    put(rod('conduit nut', (.300, .024, 2.238), (.300, .024, 2.250), .0165, c, 6)); put(rod('conduit', (.300, .024, 2.135), (.300, .024, 1.560), .0085, c, 14)); put(rod('conduit nut', (.300, .024, 2.118), (.300, .024, 2.131), .014, c, 6))
    b('wire box', .272, .328, .001, .040, 1.506, 1.566, G['cream'], bevel=.004, seg=2)
    for z in (2.50, 1.80): b('conduit strap', .272, .328, .001, .0045, z - .008, z + .008, c, bevel=.0008); b('conduit strap', .287, .313, .004, .0365, z - .008, z + .008, c, bevel=.002)
    put(tube('conduit', [(.246, .024, 2.185), (.205, .024, 2.185)], .0085, c, seg=8, res=3))
    # ---- the light over the desk: an enamel trough with one short tube
    b('light spine', -.340, .206, .001, .040, 2.155, 2.215, G['cab'], bevel=.003, seg=2); put(prism('light hood', [(.030, 2.212), (.150, 2.182), (.168, 2.135), (.166, 2.1335), (.1475, 2.1795), (.030, 2.209)], -.345, .211, G['cab'], .0006))
    for u in (-.348, .209): put(prism('light end', [(.001, 2.213), (.032, 2.213), (.151, 2.184), (.169, 2.135), (.140, 2.120), (.001, 2.150)], u, u + .004, G['cab'], .0008))
    for u in (-.330, .182): b('tube socket', u, u + .012, .072, .108, 2.140, 2.186, G['cream'], bevel=.003); b('socket arm', u, u + .012, .038, .080, 2.165, 2.180, G['cab'], bevel=.001)
    put(rod('light tube', (-.319, .090, 2.155), (.183, .090, 2.155), .0080, G['lamp'], 14))

    # ================================================ key cabinet, open ================================================
    c = G['cab']; a, e, z0, z1, d = -.665, -.345, 1.400, 1.860, .062
    b('cabinet back', a, e, .001, .005, z0, z1, c, bevel=0); b('cabinet side', a, a + .003, .004, d, z0, z1, c, bevel=.0008); b('cabinet side', e - .003, e, .004, d, z0, z1, c, bevel=.0008); b('cabinet top', a, e, .004, d, z1 - .003, z1, c, bevel=.0008); b('cabinet bottom', a, e, .004, d, z0, z0 + .003, c, bevel=.0008)
    b('cabinet lip', e - .014, e, d - .003, d, z0, z1, c, bevel=.0006)
    bmK = bmesh.new(); nr = 0
    def prong(bm, pts, v, t_):                                             # a flat cut-out
        lo, hi = ([bm.verts.new(P(u, x, z)) for u, z in pts] for x in (v, v + t_)); bm.faces.new(hi); n = len(pts)                 # (nobody sees the back)
        for i in range(n): bm.faces.new((lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]))
    disc = lambda u, z, r, n=12, sq=1: [(u + r * math.cos(2 * math.pi * i / n), z + r * sq * math.sin(2 * math.pi * i / n)) for i in range(n)]
    for j in range(4):
        z = z1 - .046 - j * .104; b('hook rail', a + .012, e - .018, .005, .0085, z - .009, z + .018, M['gun'], bevel=.0008)
        for i in range(6):
            u = a + .040 + i * .0480; nr += 1; put(stand(flat(str(nr), .012, .0070, M['print'], SANS), u, .0087, z + .010))
            put(wire('hook', [Vector(P(*p)) for p in ((u, .008, z - .002), (u, .020, z - .004), (u, .026, z - .001), (u, .027, z + .004))], .0014, M['chrome'], 3))
            if nr in (3, 8, 11, 14, 17, 20, 23): continue
            sw = rnd.uniform(-.10, .10); T_ = Matrix.Translation(P(u, .020, z - .004)) @ Matrix.Rotation(sw, 4, 'Y'); o = [Vector(P(.0065 * math.cos(x), 0, -.0065 + .0065 * math.sin(x))) for x in [2 * math.pi * g / 6 for g in range(7)]]; put(wire('key ring', o, .0008, M['steel'], 3), T_)
            bm = bmesh.new(); prong(bm, disc(0, -.026, .0135, 8) if nr % 3 else [(-.011, -.013), (.011, -.013), (.011, -.044), (-.011, -.044)], .0010, .0016); put(from_bm('key tag', bm, G['tags'][(j * 2 + i // 3) % 5]), T_)
            for w in range(1 + (nr % 4 == 1)):                               # bow, blade with teeth
                bm = bmesh.new(); prong(bm, disc(0, -.019, .0095, 8, .9), -.0012 - .003 * w, .0014); prong(bm, [(-.0032, -.027), (.0032, -.027), (.0032, -.058), (.0004, -.061), (-.0032, -.056), (-.0014, -.052), (-.0032, -.047), (-.0014, -.043), (-.0032, -.039)], -.0012 - .003 * w, .0014)
                put(from_bm('key', bm, M['chrome'] if nr % 5 else M['steel']), T_ @ Matrix.Translation(P(0, -.001, 0)) @ Matrix.Rotation(.16 - .42 * w, 4, 'Y'))
    dr = Matrix.Translation(P(a, d + .001, 0)) @ Matrix.Rotation(math.radians(118), 4, 'Z').inverted(); w = e - a; t = lambda o: put(o, dr)             # the door swings left: its inside faces the viewer
    t(box('cabinet door', .001, w, 0, .003, z0, z1, c, bevel=.0008, seg=1))
    for q in ((.001, w, z0, z0 + .002), (.001, w, z1 - .002, z1), (w - .002, w, z0, z1)): t(box('door rim', q[0], q[1], -.013, .001, q[2], q[3], c, bevel=.0005, seg=1))
    for z in (z0 + .07, z1 - .07): put(rod('cabinet hinge', (a - .002, d + .001, z - .022), (a - .002, d + .001, z + .022), .0042, M['steel'], 10))
    t(rod('cabinet lock', (w - .030, -.014, (z0 + z1) / 2), (w - .030, .009, (z0 + z1) / 2), .0085, M['chrome'], 14)); t(box('lock cam', w - .034, w - .006, -.0155, -.0135, (z0 + z1) / 2 - .005, (z0 + z1) / 2 + .005, M['steel'], bevel=.0008, seg=1))
    inside = lambda o: t(place(o, Matrix.Translation(P(w / 2, -.0005, 0)) @ Matrix.Rotation(math.pi, 4, 'Z')))                                      # reads from the inside
    inside(box('key index', -.105, .100, 0, .0004, z0 + .085, z1 - .050, G['paper'], bevel=0)); inside(rects('index lines', [(-.095, .090, z1 - .092 - i * .0215, z1 - .0914 - i * .0215) for i in range(12)] + [(-.070, -.0694, z1 - .335, z1 - .085)], .0006, G['fade'])); inside(stand(flat('KEYS  -  SIGN FOR THEM', .150, .0095, G['ink'], BOLD), -.002, .0007, z1 - .068))
    for i, n in enumerate(('Doors', 'Box office', 'Booth', 'Candy', 'Roof', 'Safe: ask!')): inside(stand(flat(str(i + 1), .010, .0080, G['blue'], HAND), -.082, .0007, z1 - .1035 - i * .0215 + .004)); inside(stand(flat(n, .120, .0125, G['blue'], HAND, 'LEFT'), -.062, .0007, z1 - .1035 - i * .0215 + .005))

    # ================================================ paper on the wall ================================================
    q = Matrix.Translation(P(-.100, .003, 1.440)) @ Matrix.Rotation(.018, 4, 'Y'); t = lambda o: put(o, q)                     # the clipboard with the chart; hangs from its clip
    t(box('clipboard', -.122, .122, 0, .0034, 0, .345, G['board'], bevel=.0012, seg=1)); t(box('chart sheet', -.110, .110, .0036, .0042, .010, .312, G['paper'], bevel=0)); t(box('chart sheet below', -.107, .112, .0034, .0037, .007, .310, G['paper'], bevel=0))
    t(prism('clip', [(.0034, .300), (.0095, .302), (.0150, .322), (.0110, .338), (.0034, .340)], -.055, .055, M['chrome'], .0012, 1)); t(rod('clip roll', (-.055, .0125, .334), (.055, .0125, .334), .0048, M['chrome'], 12)); t(box('clip ear', -.018, .018, .0034, .0060, .336, .366, M['chrome'], bevel=.002, seg=1)); t(rod('nail', (0, -.004, .358), (0, .012, .358), .0030, M['steel'], 10))
    t(stand(flat('SEATING CHART', .120, .0095, G['ink'], BOLD), 0, .0045, .288)); t(rects('chart screen', [((-.062, .2690), (.062, .2690), (.066, .2738), (-.066, .2738))], .0044, G['ink'])); t(stand(flat('SCREEN', .022, .0040, G['ink']), 0, .0045, .2645))
    seats, taken = [], []
    for r in range(11):
        n = 7 + r // 3
        for side in (-1, 1):
            for i in range(n):
                u = side * (.0085 + i * .0092); z = .2480 - r * .0182 + .10 * u * u * 10; g = seats; w = .0034
                if rnd.random() < .16: g = taken
                g.append((u - w, u + w, z - .0045, z + .0045))
    t(rects('chart seats', seats, .0044, G['fade'])); t(rects('chart seats taken', taken, .0044, G['pen']))
    for r in range(11): t(stand(flat('ABCDEFGHIJK'[r], .0040, .0050, G['ink']), -.1010, .0045, .2560 - r * .0182))
    o = [Vector(P(.044 + .022 * math.cos(x) * (1 + .06 * math.sin(3 * x)), .0049, .1580 + .0155 * math.sin(x + .2))) for x in [2 * math.pi * g / 26 for g in range(28)]]; t(wire('pen ring', o, .0006, G['blue'], 4)); t(stand(flat('Yee', .022, .014, G['blue'], HAND), .078, .0050, .0370, .12)); t(stand(flat('held for guests', .080, .013, G['blue'], HAND), -.045, .0050, .0330, .03))
    # who to call, taped up, and the notes
    def paper(u, z, w, h, m, tilt, lift=.010, seg=5):                        # a sheet whose lower end stands off the wall; returns its placing
        q = Matrix.Translation(P(u, .0012, z)) @ Matrix.Rotation(tilt, 4, 'Y'); bm = bmesh.new(); r = [[bm.verts.new(P(x, lift * (i / seg) ** 2.4 + e, h / 2 - h * i / seg)) for x in (-w / 2, w / 2) for e in (0, .0005)] for i in range(seg + 1)]
        for x, y in zip(r, r[1:]):
            for c, d_ in ((0, 1), (1, 3), (3, 2), (2, 0)): bm.faces.new((x[c], x[d_], y[d_], y[c]))
        bm.faces.new((r[0][0], r[0][1], r[0][3], r[0][2])); bm.faces.new((r[-1][0], r[-1][1], r[-1][3], r[-1][2])); put(from_bm('sheet', bm, m, smooth=False), q)
        bend = lambda zz: lift * ((h / 2 - zz) / h) ** 2.4 + .0010; return lambda s_, x, zz, ww, hh, mt, font=HAND, al='CENTER': put(stand(flat(s_, ww, hh, mt, font, al), x, bend(zz - hh / 2), zz), q)
    wr = paper(.525, 1.795, .150, .200, G['paper'], -.02, .006); wr('WHO TO CALL', 0, .082, .120, .0100, G['ink'], BOLD)
    for i, (n, m) in enumerate((('Boss', '11'), ('Jannies', '20'), ('Heating', '31'), ('Plumber !', '46'), ('Films', '57'))): wr(n, -.064, .050 - i * .0290, .085, .0145, G['blue'], HAND, 'LEFT'); wr(m, .052, .050 - i * .0290, .022, .0120, G['blue'])
    for u in (.455, .595): b('tape bit', u - .016, u + .016, .0020, .0024, 1.886, 1.900, M['masking'], bevel=0)
    wr = paper(.110, 1.700, .076, .076, G['yel'], .05, .012); wr('row C sticks', 0, .018, .062, .012, G['ink']); wr('to shoes', 0, -.002, .048, .012, G['ink'])
    wr = paper(.108, 1.585, .076, .076, G['pink'], -.06, .014); wr('no yeeting', 0, .018, .062, .013, G['ink']); wr('the guests', 0, -.002, .060, .012, G['ink'])
    q = N @ Matrix.Translation(P(-.148, fr + .0006, .102)) @ Matrix.Rotation(-.07, 4, 'Y')                                                          # one on the monitor's corner
    put(box('monitor note', -.028, .028, 0, .0005, -.004, .052, G['yel'], bevel=0), q); put(stand(flat('save the', .044, .0095, G['ink'], HAND), 0, .0008, .034), q); put(stand(flat('front row!', .046, .0100, G['ink'], HAND), 0, .0008, .018), q)

    # ================================================ visitor passes ================================================
    b('pass rail', .455, .815, .001, .016, 1.600, 1.640, G['board'], bevel=.002); [put(screw(u, .016, 1.620, M['steel'], .004, 'v')) for u in (.470, .800)]
    b('pass rail tape', .592, .678, .0158, .0165, 1.6125, 1.6275, M['tape'], bevel=.0002); put(stand(flat('PASSES', .062, .0078, M['raised'], BOLD), .635, .0168, 1.620))
    for i, (n, who) in enumerate((('VISITOR', '1'), ('VISITOR', '2'), ('USHER', 'T'), ('CREW', '7'))):
        u = .500 + i * .0900; m = G['band'][i]; dz = (-.012, .016, 0, -.024)[i]; z = 1.605
        put(wire('pass hook', [Vector(P(*p)) for p in ((u, .014, z + .002), (u, .034, z - .004), (u, .040, z + .003), (u, .041, z + .012))], .0018, M['chrome'], 6)); zz = z - .205 + dz
        for sd in (-1, 1): put(strip('lanyard', curve([(u, .033, z + .0005), (u + sd * .006, .0325, z - .006), (u + sd * .017, .028 + sd * .002, z - .070), (u + sd * .004, .018 + sd * .0015, zz)], .050), .010, .0010, m, (1, 0, 0)))
        b('pass clip', u - .006, u + .006, .0145, .0215, zz - .022, zz + .004, M['chrome'], bevel=.0015); T_ = Matrix.Translation(P(u, .0135, zz - .018)) @ Matrix.Rotation((.05, -.04, .03, -.06)[i], 4, 'Y')
        put(box('pass', -.0360, .0360, -.0008, .0010, -.104, 0, G['paper'], bevel=.0006, seg=1), T_); put(rects('pass head', [(-.0345, .0345, -.040, -.012)], .0013, m), T_); put(rects('pass slot', [(-.007, .007, -.0075, -.0045)], .0013, G['slot']), T_)
        put(stand(flat(n, .056, .0120, G['paper'], BOLD), 0, .0015, -.026), T_); put(stand(flat(who, .030, .030, G['ink'], BOLD, res=2), 0, .0013, -.065), T_); put(rects('pass foot', [(-.0345, .0345, -.102, -.097)], .0013, m), T_)

    # ================================================ on the desk ================================================
    # letter tray, two high, left
    T_ = Matrix.Translation(P(-.668, .215, TOP)) @ Matrix.Rotation(-.02, 4, 'Z'); t = lambda o: put(o, T_)
    for j in range(2):
        h = .004 + j * .066; t(box('tray floor', -.112, .112, -.150, .150, h, h + .003, G['tray'], bevel=.0008, seg=1)); t(box('tray back', -.112, .112, -.152, -.149, h, h + .050, G['tray'], bevel=.0008, seg=1))
        for a, c_ in ((-.115, -.112), (.112, .115)): t(box('tray side', a, c_, -.152, .150, h, h + .050, G['tray'], bevel=.0008, seg=1))
        for i in range(4 + 3 * j): e = rnd.uniform(-.004, .004); g = rnd.uniform(-.004, .006); t(box('tray paper', -.103 + e, .103 + e, -.143 + g, .143 + g, h + .0032 + i * .0022, h + .0032 + i * .0022 + .0019, (G['paper'], G['paper'], G['yel'] if j else G['paper'], G['paper'], G['pink'])[(i + j) % 5], bevel=0))
    for a in (-.1080, .1080):
        for v in (-.140, .135): t(rod('tray post', (a, v, 0), (a, v, .071), .0028, M['chrome'], 8))
    # sticky pad, pen, stapler in front of the tray
    T_ = Matrix.Translation(P(-.700, .480, TOP)) @ Matrix.Rotation(.18, 4, 'Z'); put(box('sticky pad', -.038, .038, -.038, .038, 0, .014, G['yel'], bevel=.0006, seg=1), T_); o = flat('Yee?', .040, .022, G['blue'], HAND); o.matrix_world = Matrix.Translation((0, .004, .0143)) @ o.matrix_world; put(o, T_)
    put(rod('pen', (-.735, .565, TOP + .0045), (-.615, .600, TOP + .0045), .0043, G['black'], 10)); put(rod('pen tip', (-.615, .600, TOP + .0045), (-.603, .6035, TOP + .0030), .0040, G['silver'], 10, r2=.0008)); put(rod('pen cap', (-.735, .565, TOP + .0045), (-.744, .5624, TOP + .0045), .0046, G['tags'][0], 10))
    # the radio in its charger
    T_ = Matrix.Translation(P(.690, .190, TOP)) @ Matrix.Rotation(-.12, 4, 'Z'); t = lambda o: put(o, T_)
    t(prism('charger', [(-.045, .001), (.052, .001), (.055, .006), (.048, .026), (.022, .046), (-.034, .046), (-.045, .040)], -.046, .046, G['black'], .004, 1)); t(box('charger well', -.034, .034, -.024, .019, .044, .0466, M['dark'], bevel=0)); t(box('charger lamp', .024, .031, .0480, .0520, .016, .020, G['amb'], bevel=.0006, seg=1))
    t(box('radio', -.029, .029, -.019, .014, .030, .172, G['black'], bevel=.005, seg=3)); t(box('radio front', -.024, .024, .0135, .0162, .072, .160, G['rubber'], bevel=.002, seg=1))
    for i in range(6): t(box('radio slot', -.017, .017, .0160, .0166, .124 + i * .0052, .1262 + i * .0052, M['dark'], bevel=0))
    t(box('radio badge', -.012, .012, .0158, .0168, .108, .115, G['silver'], bevel=.0003, seg=1)); t(box('radio tape', -.021, .021, .0158, .0166, .080, .098, M['masking'], bevel=0)); t(stand(flat('BOSS', .034, .011, G['blue'], HAND), 0, .0169, .089))
    t(rod('radio aerial foot', (-.016, -.004, .170), (-.016, -.004, .186), .0072, G['rubber'], 14)); t(rod('radio aerial', (-.016, -.004, .184), (-.016, -.004, .318), .0052, G['rubber'], 12, r2=.0040)); t(rod('radio aerial end', (-.016, -.004, .316), (-.016, -.004, .323), .0050, G['rubber'], 12))
    for u, r in ((.004, .0062), (.019, .0062)): t(rod('radio knob', (u, -.004, .170), (u, -.004, .183), r, G['black'], 12))
    put(wire('charger lead', curve([(.690, .145, .760), (.685, .115, .7510), (.630, .085, .7500), (.500, .070, .7500), (.300, .060, .7500), (.050, .060, .7500), (-.165, .068, .7510)], .05), .0024, G['black'], 4))
    # coffee and pens
    T_ = Matrix.Translation(P(.683, .545, TOP)); t = lambda o: put(o, T_)
    t(lathe('mug', 0, 0, [(0, .0015), (.034, .0015), (.037, .004), (.0385, .010), (.0395, .088), (.0408, .092), (.0395, .0945), (.0365, .092), (.0360, .078), (0, .078)], G['mug'], 22)); t(lathe('coffee', 0, 0, [(0, .0775), (.0362, .0775), (.0362, .0785), (0, .0785)], G['coffee'], 24))
    t(wire('mug handle', curve([(.0375, .004, .074), (.054, .008, .078), (.066, .011, .064), (.066, .011, .042), (.053, .008, .026), (.0370, .004, .026)], .008), .0050, G['mug'], 8))
    for i, ch in enumerate('NO.1 BOSS'):
        if ch == ' ': continue
        a_ = (i - 4) * .20; o = stand(flat(ch, .010, .014 if ch != '.' else .003, G['tags'][0], BOLD), 0, .0397, .052 if ch != '.' else .0465); t(place(o, Matrix.Rotation(a_, 4, 'Z')))
    T_ = Matrix.Translation(P(.700, .385, TOP)); t = lambda o: put(o, T_)                                              # tin with pens
    t(lathe('pen tin', 0, 0, [(0, .001), (.031, .001), (.0325, .003), (.0325, .098), (.0335, .100), (.0320, .1015), (.0305, .100), (.0305, .006), (0, .006)], M['alu'], 20)); t(lathe('tin label', 0, 0, [(.0329, .020), (.0332, .0205), (.0332, .0835), (.0329, .084)], G['tags'][2], 20))
    for i, (x, y, tx, ty, h, m, r) in enumerate(((-.012, -.010, -.024, -.020, .150, G['tags'][0], .0042), (.012, -.008, .022, -.022, .158, G['black'], .0048), (.002, .014, -.006, .026, .143, G['tags'][3], .0036), (.014, .008, .027, .008, .152, G['tags'][2], .0042), (-.014, .008, -.026, .012, .160, G['tags'][4], .0045))): t(rod('pen in tin', (x, y, .007), (tx, ty, h), r, m, 8)); t(rod('pen end', (tx, ty, h), (tx * 1.03, ty * 1.03, h + .005), r * .8, G['black'], 8))
    return PIV


def lights():
    """The small tube over the desk."""
    l = bpy.data.lights.new('people tube', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = .46, .03; l.energy = 3.2; l.color = (1, .885, .72)
    o = bpy.data.objects.new('people tube', l); kit.COL.objects.link(o); o.visible_camera = False
    p, q = B @ P(-.068, .105, 2.138), B @ P(-.068, .330, 1.10); o.location = p; o.rotation_euler = (q - p).to_track_quat('-Z', 'Y').to_euler()
