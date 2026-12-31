"""Station `tube`: film booking (movie suggestions from chat and their rules), back wall, x 6.35-7.95.

A full 19 inch rack whose units look like a cinema sound processor with its trim cards (W-sound1, W-cp50, L-000002010026, macarthur10, film-tech embassy5),
a laminate bench (macarthur8, SLSquare14) with a serial terminal (`crt films`) and a dot matrix printer (SLSquare15) spilling green-bar paper, trailers with
green and lemon labels on wall shelves (SLSquare14, embassy2), orange octagonal shipping cases with depot labels (embassy3), a carton of leader (W-daters).
Station axes: u right as the viewer sees it (0 = middle, x 7.15), v out of the wall, z up from the floor; face axes as in parts90."""
import bpy, bmesh, math, random
from mathutils import Matrix, Vector
from parts import *
import parts90
from parts90 import Kit90, Face, HV
from pc90 import aged, outline, skin, finish, plate, stand, lathe_v
import kit

F, XM, ZW = 4.2, 7.15, 20.4                                               # floor, the station's middle, the wall
WALL = frame(XM, F, ZW, math.pi)
U = .04445                                                                # one rack unit
RU, RV, RT = -.520, .585, 1.962                                           # rack: its middle, the front plane of its panels, the top of the first unit
TT = .745                                                                 # table top
CRT = dict(u=.030, z=1.108, v=.392, yaw=.05, lean=.13, w=.224, h=.168, bulge=.016)
G = {}
PLAIN = ('hinge pin', 'patch plug', 'pen', 'latch pin', 'case hinge', 'plug', 'printer foot', 'head rail', 'hex')


def cull(o):
    """Leave out what faces the wall or the floor, and the bevels of small rods."""
    if any(o.name.startswith(n) for n in PLAIN): o.modifiers.clear()
    if o.name.startswith('paper'): return
    bm = bmesh.new(); bm.from_mesh(o.data); r = o.matrix_world.to_3x3().inverted().transposed(); z = o.matrix_world.translation.z; k = []
    for f in bm.faces:
        n = (r @ f.normal).normalized()
        if n.y < -.97 or (n.z < -.97 and (o.matrix_world @ f.calc_center_median()).z < F + 1.40): k.append(f)              # (the wall is on Blender's -y side)
    if k: bmesh.ops.delete(bm, geom=k, context='FACES'); bm.to_mesh(o.data)
    bm.free()


# ---------------------------------------------------------------- lettering and small shapes with few triangles
# engraved and embossed lettering: one flat bar per stroke, on a grid 4 wide (M and W 6) and 6 high (y up)
STROKES = {k: [[(int(p[0]), int(p[1])) for p in part.split()] for part in v.split('/')] for k, v in {
    'A': '00 02 26 42 40/02 42', 'B': '00 06 36 45 33 03/33 42 41 30 00', 'C': '40 10 01 05 16 46', 'D': '00 06 26 44 42 20 00', 'E': '40 00 06 46/03 33', 'F': '00 06 46/03 33', 'G': '46 16 05 01 10 40 43 23', 'H': '00 06/40 46/03 43', 'I': '20 26',
    'J': '46 41 30 10 01', 'K': '00 06/46 03 40', 'L': '06 00 40', 'M': '00 06 32 66 60', 'N': '00 06 40 46', 'O': '10 01 05 16 36 45 41 30 10', 'P': '00 06 36 45 44 33 03', 'Q': '10 01 05 16 36 45 41 30 10/22 40', 'R': '00 06 36 45 44 33 03/23 40', 'S': '46 16 05 04 42 41 30 00',
    'T': '20 26/06 46', 'U': '06 01 10 30 41 46', 'V': '06 20 46', 'W': '06 10 35 50 66', 'X': '00 46/06 40', 'Y': '06 23 46/23 20', 'Z': '06 46 00 40', '0': '10 01 05 16 36 45 41 30 10', '1': '05 26 20', '2': '05 16 36 45 44 00 40', '3': '06 46 23 42 41 30 00', '4': '30 36 02 42',
    '5': '46 06 03 33 42 41 30 00', '6': '36 16 05 01 10 30 41 42 33 03', '7': '06 46 10', '8': '13 04 05 16 36 45 44 33 13 02 01 10 30 41 42 33', '9': '10 30 41 45 36 16 05 04 13 43', '-': '13 33', '/': '00 46', ',': '10 21', '.': '10 11', '!': '20 21/22 26'}.items()}


def advance(c): return 3.4 if c in ' I1.,!' else 7.4 if c in 'MW' else 5.4


def strokes(s, w, h, mat, weight=1.0):
    """s in stroke letters, centred, as large as w x h allows; lines apart by '\\n'."""
    lines = s.split('\n'); W = max(sum(map(advance, l)) for l in lines) - 1.4; HH = 6 + 9.2 * (len(lines) - 1); k = min(w / W, h / HH); bm = bmesh.new(); t = weight / 2
    for j, l in enumerate(lines):
        x = -(sum(map(advance, l)) - 1.4) / 2; y = HH / 2 - 6 - 9.2 * j
        for c in l:
            if c in 'I1.,!': x -= 1
            for q in STROKES.get(c, []):
                loop = q[0] == q[-1]; V = [Vector(p) for p in q]; rows = []
                for i, p in enumerate(V):
                    a = V[i - 1] if i else (V[-2] if loop else None); b = V[i + 1] if i < len(V) - 1 else (V[1] if loop else None); d = [(p - a).normalized() if a else None, (b - p).normalized() if b else None]; n = [Vector((-e.y, e.x)) for e in d if e]
                    m = sum(n, Vector((0, 0))).normalized(); m = m * min(1.9, 1 / max(.3, m.dot(n[0]))) * t; o = Vector((0, 0)) if a and b else (d[1] * -t if b else d[0] * t)
                    rows.append([bm.verts.new((k * (x + p.x + o.x + g * m.x), k * (y + p.y + o.y + g * m.y), 0)) for g in (1, -1)])
                for A, B in zip(rows, rows[1:]): bm.faces.new((A[1], B[1], B[0], A[0]))
            x += advance(c) + (c in 'I1.,!')
    bm.normal_update(); me = bpy.data.meshes.new('t'); bm.to_mesh(me); bm.free(); return add('print ' + s.replace('\n', ' '), me, mat)


def quads(rects, mat, name='marks'):
    """Many flat rectangles (u0, u1, v0, v1) as one mesh, facing up."""
    bm = bmesh.new()
    for a, b, c, d in rects: bm.faces.new([bm.verts.new(P(*q, 0)) for q in ((a, d), (b, d), (b, c), (a, c))])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return add(name, me, mat)


def lathe(*a, **k):                                                       # turned parts keep their crisp edges
    o = kit.lathe(*a, **k); o.data.set_sharp_from_angle(angle=.65); return o


def shell(name, prof, mat, seg, a0=-math.pi, a1=math.pi, cap=False, sharp=40):
    """Part of a turned shape around z, open below and behind: (radius, z) from the bottom up; angles from +v."""
    n = seg if a1 - a0 > 6.28 else seg + 1; bm = bmesh.new(); R = [[bm.verts.new(P(r * math.sin(a), r * math.cos(a), z)) for a in [a0 + (a1 - a0) * i / seg for i in range(n)]] for r, z in prof]
    for A, B in zip(R, R[1:]):
        for i in range(seg): bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
    if cap: bm.faces.new(R[-1])
    bm.normal_update(); f = bm.faces[0] if not hasattr(bm.faces, 'ensure_lookup_table') else (bm.faces.ensure_lookup_table(), bm.faces[0])[1]; c = f.calc_center_median()
    if f.normal.x * c.x + f.normal.y * c.y < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    return finish(name, bm, [mat], sharp)


def disc(r, n, mat):
    bm = bmesh.new(); bm.faces.new([bm.verts.new((r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), 0)) for i in range(n)]); bm.normal_update(); return finish('disc', bm, [mat], 180)


class Plate(Face):
    """parts90's face with cheap screws, ticks and lettering."""
    def screw(self, u, v, r=.0050, h=0):
        t = (u * 37 + v * 91) % 3.1; self.fix(shell('screw', [(r, 0), (r * .80, .0014)], G['steel'], 7, cap=True), u, v, h, t); a = r * .62; b = r * .14
        self.fix(quads([(-a, a, -b, b)], G['dark']), u, v, h + .0017, t)
    def panel(self, u0, u1, v0, v1, mat, t=.0030, r=.003, h=0, screws=True, inset=.0110):
        """parts90's plate with one chamfer: the same outline for a tenth of the triangles."""
        e = .0010; o = lambda d: [(u1 - d, v0 + r), (u1 - d, v1 - r), (u1 - r, v1 - d), (u0 + r, v1 - d), (u0 + d, v1 - r), (u0 + d, v0 + r), (u0 + r, v0 + d), (u1 - r, v0 + d)]
        bm = bmesh.new(); R = [[bm.verts.new(P(u, v, z)) for u, v in o(d)] for d, z in ((0, h), (0, h + t - e), (e, h + t))]; bm.faces.new(R[2])
        for A, B in zip(R, R[1:]):
            for i in range(8): bm.faces.new((A[i], A[(i + 1) % 8], B[(i + 1) % 8], B[i]))
        bm.normal_update()
        if R[2][0].link_faces[0].normal.z < 0 and sum(f.normal.z for f in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
        self.fix(finish('panel', bm, [mat], 25)); self.top = h + t
        if screws:
            for u in (u0 + inset, u1 - inset):
                for v in ((v0 + inset, v1 - inset) if v1 - v0 > .05 else ((v0 + v1) / 2,)): self.screw(u, v, h=h + t)
        return h + t
    def knob(self, name, u, v, r=.017, h=.018, sweep=2.36, n=11, line=None):   # parts90's fluted knob, drawn with fewer points (nine of them)
        M, t = self.k.M, self.top; self.ticks(u, v, r * 1.18, r * 1.42, n, -sweep, sweep, .0009, 5)
        p = self.pivot(name, u, v, t + .0003, r=r * 1.25, top=h, kind='turn', sweep=sweep); bm = bmesh.new(); f = 16; c = f * 4; rows = []
        for hh, kr, fl in ((0, 1.0, 0), (h * .10, 1.0, 0), (h * .13, .95, .055), (h * .90, .91, .055), (h, .82, 0)): rows.append([bm.verts.new((r * (kr - fl * (.5 + .5 * math.cos(f * q))) * math.cos(q), r * (kr - fl * (.5 + .5 * math.cos(f * q))) * math.sin(q), hh)) for q in [2 * math.pi * i / c for i in range(c)]])
        for x, y in zip(rows, rows[1:]):
            for i in range(c): bm.faces.new((x[i], x[(i + 1) % c], y[(i + 1) % c], y[i]))
        bm.faces.new(rows[-1]); bm.normal_update(); self.mov(finish(name, bm, [M['plastic']], 40), name, p); self.mov(box(name + ' line', -.0011, .0011, -r * .80, -r * .10, h - .0002, h + .0005, line or M['print'], bevel=0), name, p)
    def tape(self, s, u, v, w=None, h=.0150, t=None):
        n = s.count('\n') + 1; L = max(len(x) for x in s.split('\n')); w = w or .0080 * L * h / .0150 + .012; H = h * (1 + .80 * (n - 1)); e = self.top if t is None else t; tilt = ((u * 53 + v * 17) % 1 - .5) * .030
        self.fix(box('tape', -w / 2, w / 2, -H / 2, H / 2, 0, .0007, G['tape'], bevel=0), u, v, e, tilt); self.fix(strokes(s, w - .009, H - h * .46, G['raised'], .92), u, v, e + .0011, tilt)
    def word(self, s, u, v, h=.0060, w=.060, m=None, t=None):
        n = s.count('\n'); self.fix(strokes(s, w, h * (1 + 1.5 * n), m or G['print']), u, v, (self.top if t is None else t) + .0004)
    def ticks(self, u, v, r0, r1, n, a0, a1, w=.0010, big=1, m=None):
        for i in range(n):
            q = a0 + (a1 - a0) * i / (n - 1); r = r1 if i % big == 0 else r1 - (r1 - r0) * .42; self.fix(quads([(-w / 2, w / 2, -r, -r0)], m or self.tick), u, v, self.top + .0004, q)
    def marks(self, rects, m, t=None): self.fix(quads(rects, m), 0, 0, (self.top if t is None else t) + .0004)
    def frame(self, u0, u1, v0, v1, m=None, w=.0010, gap=None):           # a thin printed border around a group; gap = (u0, u1) left open in its top line
        a, b = gap or (u1, u1); self.marks([(u0, a, v0, v0 + w), (b, u1, v0, v0 + w), (u0, u1, v1 - w, v1), (u0, u0 + w, v0 + w, v1 - w), (u1 - w, u1, v0 + w, v1 - w)], m or G['print'])


def S(o, m=None): o['atlas'] = 'wall3'; return place(o, WALL @ m if m else WALL)          # static things in station axes
def on(k, u, v, z, turn=0, lean=0):                                       # a face at a station point, looking into the room
    return Plate(k, XM - u, F + z, ZW - v, math.pi + turn, HV - lean)


def web(name, pts, u0, u1, mats, band=.0127, phase=0, printed=True, seed=1, holes=True, back=True, plain_from=9):
    """Continuous green-bar paper along (v, z) points: half-inch bars, lines of print, tractor holes; its printed side looks up while the way runs forward, and to the wall while it runs up."""
    R = random.Random(seed); d = [0]
    for a, b in zip(pts, pts[1:]): d.append(d[-1] + math.dist(a, b))
    def at(s):
        s = max(0, min(d[-1], s)); i = next((i for i in range(1, len(d)) if d[i] >= s), len(d) - 1); t = (s - d[i - 1]) / max(1e-9, d[i] - d[i - 1]); a, b = pts[i - 1], pts[i]; L = max(1e-9, math.dist(a, b))
        return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, -(b[1] - a[1]) / L, (b[0] - a[0]) / L
    bm = bmesh.new(); E = .014
    def patch(s0, s1, a, b, lift, mi, flip=False):
        q = []
        for s, u in ((s0, a), (s0, b), (s1, b), (s1, a)): v, z, nv, nz = at(s); q.append(bm.verts.new(P(u, v + nv * lift, z + nz * lift)))
        f = bm.faces.new(q); f.material_index = mi; f.normal_update(); k = at((s0 + s1) / 2)
        if (f.normal.dot(P(0, k[2], k[3])) < 0) != flip: f.normal_flip()
        return f
    n = max(1, round(d[-1] / band)); st = d[-1] / n
    for i in range(n):
        if i * st >= plain_from:
            if (i * st - plain_from) < st or i % 4 == 0: patch(i * st, min(d[-1], (i // 4 * 4 + 4) * st), u0, u1, 0, 0)
            continue
        green = (i + phase) % 2; bend = abs(at(i * st)[2] - at((i + 1) * st)[2]) + abs(at(i * st)[3] - at((i + 1) * st)[3]) > .12; m = 2 if bend else 1; cut = [i * st + st * j / m for j in range(m + 1)]
        for s0, s1 in zip(cut, cut[1:]):
            patch(s0, s1, u0, u0 + E, 0, 0); patch(s0, s1, u1 - E, u1, 0, 0); patch(s0, s1, u0 + E, u1 - E, 0, green); back and patch(s0, s1, u0, u1, -.0010, 0, True)
        if holes: patch(i * st + st * .36, i * st + st * .64, u0 + .0050, u0 + .0086, .0004, 2); patch(i * st + st * .36, i * st + st * .64, u1 - .0086, u1 - .0050, .0004, 2)
        if printed and R.random() < .93:
            for j in (.30, .74):
                a = u0 + E + .008
                while a < u1 - E - .03:
                    L = R.uniform(.026, .092)
                    if R.random() < .74: patch(i * st + st * (j - .060), i * st + st * (j + .060), a, min(a + L, u1 - E - .006), .0004, 3)
                    a += L + R.uniform(.004, .012)
    return finish(name, bm, mats, 180)


def arc(a, b, c, n=8):                                                    # rounded way from a to c around b
    return [tuple(a[i] * (1 - t) ** 2 + b[i] * 2 * t * (1 - t) + c[i] * t * t for i in (0, 1)) for t in [j / n for j in range(n + 1)]]


def roll(u, v, z, r, h, mat, lab, turn=0, text=None, ink=None, seg=22, core=False, seed=0, top=False):
    """A trailer or a length of leader wound on a core, with a paper band around it."""
    if core:                                                              # seen from above: film, core and hole
        S(lathe('film roll', u, v, [(r, z), (r, z + h - .0010), (r - .0012, z + h), (.026, z + h), (.0245, z + h + .0010), (.014, z + h + .0010), (.013, z + h - .012)], mat, seg))
    else: S(shell('film roll', [(r, z + .0008), (r, z + h - .0016), (r - .0012, z + h)], mat, 10, -2.0, 2.0, cap=top), Matrix.Translation(P(u, v, 0)))
    if lab is None: return
    n, w = 5, min(.075, r * 1.25); q0 = w / r / 2; bm = bmesh.new(); rows = [[bm.verts.new(P(u + (r + .0008) * math.sin(turn + a), v + (r + .0008) * math.cos(turn + a), zz)) for zz in (z + h * .16, z + h * .84)] for a in [-q0 + 2 * q0 * i / n for i in range(n + 1)]]
    for a, b in zip(rows, rows[1:]): bm.faces.new((a[0], b[0], b[1], a[1]))
    bm.normal_update(); S(finish('roll label', bm, [lab], 180))
    R = random.Random(seed)
    if text: o = strokes(text, w * .86, h * .34, ink or G['ink'], .95)
    else:                                                                 # handwriting too small to read
        q, a = [], -w * .40
        while a < w * .30: L = R.uniform(.007, .018); q.append((a, a + L, -h * .07 + R.uniform(-.0010, .0010), h * .03 + R.uniform(-.0010, .0010))); a += L + .0030
        o = quads(q, ink or G['ink'])
    for p in o.data.vertices: a = p.co.x / (r + .0016); p.co = P(u + (r + .0016) * math.sin(turn + a), v + (r + .0016) * math.cos(turn + a), z + h * .51 + p.co.y)
    S(o)


# ---------------------------------------------------------------- the rack
def rack(k, M):
    f = on(k, RU, RV, RT); f.tick = M['print']; W = .2413; blk, dk = M['crinkle'], M['dark']
    # the cabinet: posts and caps stand 15 mm in front of the units
    S(box('rack body', RU - .280, RU + .280, .020, RV - .020, .060, 2.020, blk, bevel=.003, seg=1))
    for a in (-1, 1):
        x = sorted((RU + a * (W + .0012), RU + a * .280)); S(box('rack post', *x, RV - .021, RV + .015, .060, 2.020, blk, bevel=.0035, seg=2))
    S(box('rack cap', RU - W - .002, RU + W + .002, RV - .021, RV + .015, RT + .0012, 2.020, blk, bevel=.003, seg=2)); S(box('rack foot', RU - W - .002, RU + W + .002, RV - .021, RV + .015, .060, RT - 41 * U - .0012, blk, bevel=.003, seg=2))
    S(box('rack plinth', RU - .268, RU + .268, .045, RV - .015, 0, .061, dk, bevel=0))
    for side, x in ((1, RU + .2806), (-1, RU - .2806)):                    # air slots in the side sheets, in three blocks near the top and the foot
        q = [(v0 + i * .0125, v0 + i * .0125 + .0062, z, z + .055) for z0 in (1.790, .160) for z in (z0, z0 + .068) for v0 in (.085, .235, .385) for i in range(9)]
        bm = bmesh.new()
        for a, b, c, d in q:
            p = [bm.verts.new(P(x, *y)) for y in ((a, c), (b, c), (b, d), (a, d))]; bm.faces.new(p if side < 0 else p[::-1])
        bm.normal_update()
        if sum(g.normal.x for g in bm.faces) * side < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
        S(finish('side vent', bm, [dk], 180))
    v = [0.0]
    def unit(n, mat, t=.0030, screws=True, h=0):
        a = v[0]; v[0] += n * U
        if mat: f.panel(-W, W, a + .0007, v[0] - .0007, mat, t, .0025, h, screws, .0098)
        return a
    def slots(rects, m=None): f.marks(rects, m or dk)
    def handles(a, n, m=None):
        for s in (-1, 1): f.fix(tube('rack handle', [(s * .2170, a + .014, f.top), (s * .2170, a + .014, f.top + .030), (s * .2170, a + n * U - .014, f.top + .030), (s * .2170, a + n * U - .014, f.top)], .0042, m or M['chrome'], seg=0, res=3))

    # air, then the booth monitor: one speaker behind a round grille, as in every old rack
    a = unit(1, M['black']); slots([(-.180 + i * .0125, -.180 + i * .0125 + .0070, a + .011, a + .034) for i in range(29)])
    a = unit(4, M['black']); c = a + 2 * U; f.fix(lathe('grille', 0, 0, [(.0780, 0), (.0780, .0022), (.0755, .0032), (.0725, .0022), (.0725, .0008), (0, .0008)], M['gun'], 26), 0, c, f.top)
    bm = bmesh.new()
    for i in range(-7, 8):
        for j in range(-8, 9):
            x, y = i * .0100 + (j % 2) * .0050, j * .0087
            if math.hypot(x, y) < .0700: bm.faces.new([bm.verts.new(P(x + .0033 * math.cos(t), y - .0033 * math.sin(t), 0)) for t in [math.pi / 2.5 * s for s in range(5)]])
    bm.normal_update(); f.fix(finish('grille holes', bm, [dk], 180), 0, c, f.top + .0012); f.word('BOOTH MONITOR', -.160, a + .018, .0062, .07); note(f, -.150, a + .150, .110, .024, G['masking'], 'BUZZES', -.02); f.word('DGG AUDIO', .165, a + .160, .0056, .05)
    for u in (-.0600, .0600):
        for w in (-.0600, .0600): f.screw(u, c + w, .0042, f.top)

    # the booking unit: what is on the list
    a = unit(3, G['blue']); f.tape('SUGGESTIONS', -.166, a + .027, .104, .0165); f.toggle('Movie suggestions', -.182, a + .076, 1.05); f.word('OPEN', -.182, a + .0460, .0058); f.word('CLOSED', -.182, a + .1085, .0058)
    f.lamp('lamp films', -.130, a + .076, .0042, 'green'); f.word('TAKING\nFILMS', -.130, a + .0925, .0048, .034)
    f.text('display films', .062, a + .046, .276, .040, 28, 2); f.word('ON THE LIST', -.052, a + .0145, .0055); f.word('FILM BOOK 2', .160, a + .0145, .0060, .080)
    f.bar('bar films', .050, a + .097, .190, .0135, 16); f.word('BUILDER', -.076, a + .097, .0060); f.word('FULL', .168, a + .097, .0060)
    for i in range(3): f.word(('0', '1/2', 'CAP')[i], -.045 + i * .0950, a + .1130, .0052)
    # films in and out: three of the four empty something, so they sit under red covers
    a = unit(3, M['beige'])
    for u, n, s, w, g in ((-.166, 'Bench film into the builder', 'ADD NOW', 'FROM BENCH', 0), (-.056, 'Take a film out', 'REMOVE FILM', 'ONE FILM', 1), (.056, 'New round', 'NEW ROUND', 'EMPTY LIST', 1), (.166, 'Reset the rules', 'RESET RULES', 'ALL CARDS', 1)):
        f.tape(s, u, a + .025, .098, .0165); f.button(n, u, a + .073, .0115 if g else .0140, M['redcap'] if g else M['key'], .0095 if g else .0115)
        if g: f.cover(n, u, a + .073)
        f.word(w, u, a + .1175, .0064, .094, M['ink'])
    f.marks([(-.1115, -.1105, a + .016, a + .117)], M['ink'])
    # what the last touched rule says
    a = unit(2, M['black']); f.tape('RULES', -.186, a + .031, .058, .0175); f.word('LAST\nTOUCHED', -.186, a + .061, .0050, .05); f.text('display rules', .032, a + U, .330, .046, 30, 2)

    # two card cages: every rule is a trim card
    def cage(n, title, cards, right):
        a = unit(n, None); b = v[0]; H, B = .0180, .0085; alu = M['alu']
        f.box('cage floor', -.2226, .2226, a + .002, b - .002, -.0150, -.0140, dk, 0)
        for q in ((-W, W, a + .0007, a + H), (-W, W, b - B, b - .0007), (-W, -.2226, a + H, b - B), (.2226, W, a + H, b - B)): f.box('cage frame', *q, 0, .0030, alu, .0006, 1)
        f.top = .0030
        for u in (-.2315, .2315):
            for y in (a + .0098, b - .0052): f.screw(u, y, .0044, f.top)
        f.word(title, -.150, a + .0096, .0084, .13, M['ink']); f.word(right, .160, a + .0096, .0084, .12, M['ink']); p = .4452 / 6; edges = [-.2226]
        for span, mat, ink, fill in cards:
            u0 = edges[-1] + .0022; u1 = edges[-1] + p * span - .0022; edges.append(edges[-1] + p * span); f.panel(u0, u1, a + H + .0016, b - B - .0016, mat, .0030, .0016, -.0070, False); f.tick = ink
            for u in (u0 + .0055, u1 - .0055): f.fix(disc(.0027, 8, M['steel']), u, b - B - .0075, f.top + .0005)
            fill((u0 + u1) / 2, a + H, ink)
        for e in edges:                                                    # the boards' edges in the gaps, red guides at their feet
            q = max(-.2212, min(.2212, e)); f.box('board', q - .0008, q + .0008, a + H + .003, b - B - .003, -.0135, -.0085, G['pcb'], 0); f.box('guide', q - .0016, q + .0016, b - B - .0062, b - B, -.0135, -.0050, M['redcap'], 0)
    KV = .0850                                                            # the knobs' height on a card
    def value(name, s, lo, hi, unit_, n=11, r=.0170):
        def fill(u, y, ink):
            f.tape(s, u, y + .0235, .0610, .0145); f.knob(name, u, y + KV, r, .0165, n=n); f.word(lo, u - .0215, y + KV + .0265, .0062, .021, ink); f.word(hi, u + .0205, y + KV + .0265, .0062, .021, ink); f.word(unit_, u, y + KV + .0390, .0060, .058, ink)
        return fill
    def entries(u, y, ink):
        f.tape('ENTRIES\nEACH', u, y + .0235, .0610, .0145); f.pointer('Rule: entries per person', u, y + KV, 5, .0165, .0155); f.word('FILMS A HEAD', u, y + KV + .0390, .0060, .058, ink)
        for i in range(5): q = -2.2 + 1.1 * i; f.word(str(i + 1), u + .0290 * math.sin(q), y + KV - .0290 * math.cos(q), .0062, .01, ink)
    def switch(name, s, up_, down, u, y, ink):
        f.tape(s, u, y + .0235, .0610, .0145); f.toggle(name, u, y + KV, .86); f.word(up_, u, y + KV - .0275, .0062, .05, ink); f.word(down, u, y + KV + .0270, .0062, .05, ink)
    def runtime(u, y, ink):
        switch('Rule: longest runtime on', 'RUNTIME\nLIMIT', 'ON', 'OFF', u - .0365, y, ink); value('Rule: longest runtime', 'MAX\nRUNTIME', '30', '600', 'MINUTES')(u + .0365, y, ink); link(u - .0195, u + .0110, y + KV, ink)
    def window(u, y, ink):
        switch('Rule: release window on', 'RELEASE\nWINDOW', 'ON', 'OFF', u - .0735, y, ink); value('Rule: not newer than', 'NOT\nNEWER', '0', '3650', 'DAYS OLD')(u, y, ink); value('Rule: not older than', 'NOT\nOLDER', '1888', '2100', 'YEAR')(u + .0735, y, ink); link(u - .0565, u - .0255, y + KV, ink)
    def link(a, b, y, ink): f.marks([(a, b, y - .0005, y + .0005)], ink)      # printed line: this switch turns these knobs on
    cream, red, slate = G['card'], G['cardred'], G['cardblue']; K, Pr = M['ink'], M['print']
    cage(4, 'LIMITS', ((1, cream, K, entries), (1, cream, K, value('Rule: builder cap', 'BUILDER\nCAP', '2', '40', 'FILMS')), (1, cream, K, value('Rule: not watched within', 'WATCHED\nWITHIN', 'OFF', '3650', 'DAYS')),
                      (1, cream, K, value('Rule: reject if shown more than', 'SHOWN\nBEFORE', 'OFF', '100', 'TIMES')), (1, red, Pr, value('Rule: lowest TMDB score', 'MIN\nSCORE', '0', '100', 'PERCENT')), (1, red, Pr, value('Rule: fewest TMDB votes', 'MIN\nVOTES', '0', '100K', 'VOTES'))), 'SCORES')
    cage(4, 'YEARS AND RUNTIME', ((2, slate, Pr, runtime), (3, slate, Pr, window), (1, cream, K, lambda u, y, ink: switch('Rule: films only, no TV', 'FILMS\nONLY', 'NO TV', 'TV TOO', u, y, ink))), 'KIND')

    # chat commands and the banned lists: a cream key takes typing
    f.tick = M['print']; a = unit(3, M['sage']); p = .0735; y = a + .076
    f.frame(-.2195, .0725, a + .0135, a + .1215, gap=(-.112, -.035)); f.word('CHAT COMMANDS', -.0735, a + .0140, .0066, .070); f.frame(.0785, .2195, a + .0135, a + .1215, gap=(.117, .181)); f.word('BANNED LISTS', .149, a + .0140, .0066, .058)
    for i, (n, s, typ) in enumerate((('Rule: chat command on', 'COMMAND', 0), ('Rule: chat command', 'COMMAND\nWORD', 1), ('Rule: tag trigger on', 'TAG\nTRIGGER', 0), ('Rule: tag name', 'TAG\nNAME', 1), ('Rule: banned films, one per line', 'BANNED\nFILMS', 1), ('Rule: banned genres, with commas', 'BANNED\nGENRES', 1))):
        u = -.1838 + i * p; f.tape(s, u, a + .0350, .0620, .0135)
        if typ: f.key(n, u, y + .0020, .0300, .0200); f.word('TYPE', u, a + .1040, .0062, .03)
        else: f.toggle(n, u, y + .0040, .82); f.word('ON', u, y - .0205, .0060, .02); f.word('OFF', u, y + .0290, .0060, .02)
    # rehearsal and the poll screen
    a = unit(3, M['gun']); y = a + .080
    f.frame(-.2195, -.0035, a + .0135, a + .1215, gap=(-.133, -.090)); f.word('TESTING', -.1115, a + .0140, .0066, .05); f.frame(.0035, .2195, a + .0135, a + .1215, gap=(.082, .141)); f.word('POLL SCREEN', .1115, a + .0140, .0066, .054)
    for u, n, s, lo, hi in ((-.1838, 'Rule: dry run', 'DRY RUN', 'ON', 'OFF'), (-.1115, 'Rule: test feed', 'TEST FEED', 'ON', 'OFF'), (.0400, 'Poll screen down', 'POLL\nSCREEN', 'DOWN', 'UP'), (.1115, 'Poll screen on the wall', 'ON THE\nWALL', 'WALL', 'OFF')):
        f.tape(s, u, a + .0350, .0620, .0135); f.toggle(n, u, y, .82); f.word(lo, u, y - .0245, .0060, .03); f.word(hi, u, y + .0250, .0060, .03)
    f.tape('TEST\nEVERY', -.0390, a + .0350, .0580, .0135); f.knob('Rule: test feed, one message in', -.0390, y + .0010, .0150, .0155, n=11); f.word('1', -.0590, y + .0240, .0050, .02); f.word('200', -.0190, y + .0240, .0050, .02); f.word('CHAT LINES', -.0390, y + .0335, .0044, .05)
    f.tape('POLL\nZOOM', .1838, a + .0350, .0620, .0135); f.button('Zoom to the poll', .1838, y, .0130, M['key'], .0110); f.word('CAMERA', .1838, y + .0290, .0050, .04)

    # below the controls: dead equipment, dark and without blue tape. Patch bay with two cords in it
    a = unit(1, G['card']); q = [-.178 + i * .0142 + (.012 if i > 12 else 0) for i in range(25)]
    for i, u in enumerate(q):
        for y in (a + .0165, a + .0310): f.fix(disc(.0046, 6, M['steel']), u, y, f.top + .0004); f.fix(disc(.0028, 4, dk), u, y, f.top + .0008)
        if i % 4 == 0: f.word(str(i + 1), u, a + .0070, .0036, .012, M['ink'])
    def cord(i, j, ri, rj, sag, mat, out=.050):
        A, B = (q[i], a + (.0165, .0310)[ri]), (q[j], a + (.0165, .0310)[rj]); t = f.top
        for u, y in (A, B): f.fix(rod('patch plug', (u, y, t + .0008), (u, y, t + .026), .0044, mat, 8))
        f.fix(tube('patch cord', [(*A, t + .024), (A[0], A[1] + .006, t + out), (A[0] + (B[0] - A[0]) * .25, A[1] + sag, t + out - .012), (A[0] + (B[0] - A[0]) * .75, A[1] + sag, t + out - .012), (B[0], B[1] + .006, t + out), (*B, t + .024)], .0024, mat, seg=0, res=3))
    cord(2, 7, 0, 1, .135, M['redcap']); cord(16, 21, 1, 1, .155, G['wireyellow'])
    a = unit(1, M['black'])
    for n in range(2):                                                    # two power amplifiers
        a = unit(2, M['black'], .0042, True); handles(a, 2); slots([(-.150 + i * .0085, -.150 + i * .0085 + .0045, a + .044, a + .076) for i in range(27)]); f.box('amp stripe', -.150, .075, a + .0185, a + .0210, f.top - .001, f.top + .0004, G['stripe'], 0); f.word('1400', -.132, a + .0290, .0070, .085)
        f.box('amp window', .100, .185, a + .014, a + .034, f.top - .001, f.top + .0010, M['glass'], .0005, 1)
        for i in range(2): f.fix(lathe('amp light', 0, 0, [(.0022, 0), (.0018, .0010), (0, .0013)], G['led'], 8), .115 + i * .055, a + .024, f.top + .0010)
    a = unit(2, G['blue']); f.word('EXCITER 2', -.120, a + .018, .0056, .09); f.word('5 A', .150, a + .068, .0050, .02)
    for u in (.150, .185): f.fix(lathe('fuse', 0, 0, [(.0085, 0), (.0085, .006), (.0065, .012), (0, .012)], M['plastic'], 10), u, a + U, f.top)
    note(f, -.060, a + .049, .095, .042, G['masking'], 'DO NOT\nPATCH', .03)
    a = unit(3, M['gun']); slots([(-.170 + i * .0125, -.170 + i * .0125 + .0065, a + .020, a + .062) for i in range(28)] + [(-.170 + i * .0125, -.170 + i * .0125 + .0065, a + .072, a + .114) for i in range(28)])
    a = unit(3, M['black']); f.word('RACK 3', -.185, a + .018, .0070, .05)
    # the maker's plate on the cap, and a run of conduit to the ceiling
    c = on(k, RU, RV + .0150, 1.9925); c.box('maker plate', -.055, .055, -.0125, .0125, 0, .0014, M['alu'], .0008, 1); c.word('DINKSOUND', 0, 0, .0120, .092, M['ink'], .0014)
    S(box('rack gland', RU - .235, RU - .125, .060, .150, 2.0195, 2.052, M['gun'], bevel=.003, seg=1)); S(tube('rack conduit', [(RU - .180, .105, 2.050), (RU - .180, .105, 2.30), (RU - .180, .030, 2.42), (RU - .180, .030, 2.750)], .0135, M['steel'], seg=4, res=3))
    for z in (2.50, 2.68): S(box('conduit clip', RU - .206, RU - .154, .0005, .046, z - .009, z + .009, M['steel'], bevel=0))


def note(f, u, v, w, h, mat, s, turn=0, ink=None, size=None):             # a strip of masking tape or a sheet, hand lettered
    f.fix(box('note', -w / 2, w / 2, -h / 2, h / 2, 0, .0005, mat, bevel=0), u, v, f.top + .0003, turn); f.fix(strokes(s, w * .84, size or h * .60, ink or G['pen'], .95), u, v, f.top + .0013, turn)


# ---------------------------------------------------------------- the bench and what stands on it
def bench(k, M):
    dk, blk = M['dark'], M['crinkle']; a, b, c, d = -.214, .800, .075, .600
    S(box('bench top', a, b, c, d, TT - .028, TT, G['laminate'], bevel=.0016, seg=1)); S(box('bench edge', a - .0005, b, d - .001, d + .0030, TT - .0285, TT - .0006, M['plastic'], bevel=.0012, seg=1))
    for x in (a + .002, b - .037):
        for y in (c + .004, d - .040): S(box('bench leg', x, x + .035, y, y + .035, .012, TT - .028, blk, bevel=.0025, seg=1)); S(lathe('leg foot', x + .0175, y + .0175, [(.020, 0), (.020, .006), (.010, .013)], M['plastic'], 9))
        S(box('bench rail', x + .003, x + .032, c + .038, d - .039, TT - .075, TT - .040, blk, bevel=.002, seg=1)); S(box('bench rail', x + .003, x + .032, c + .038, d - .039, .100, .130, blk, bevel=.002, seg=1))
    S(box('bench apron', a + .037, b - .037, d - .030, d - .012, TT - .083, TT - .028, blk, bevel=.002, seg=1)); S(box('bench stretcher', a + .037, b - .037, c + .010, c + .028, .330, .370, blk, bevel=.002, seg=1))
    # the riser: a folded steel shelf with binders under it
    r0, r1, v0, v1, zt = -.170, .226, .095, .420, TT + .165; mt = M['gun']
    S(box('riser top', r0, r1, v0, v1, zt - .012, zt, mt, bevel=.003, seg=2))
    for x in (r0, r1 - .012): S(box('riser side', x, x + .012, v0, v1, TT, zt - .012, mt, bevel=.002, seg=1))
    S(box('riser back', r0 + .012, r1 - .012, v0, v0 + .004, TT, zt - .012, mt, bevel=0)); z = TT; R = random.Random(4)
    for i, (h, w, m, s) in enumerate(((.046, .300, G['binderred'], 'BOOKINGS 1998'), (.040, .310, M['plastic'], 'PRINT RETURNS'), (.036, .285, G['binderblue'], 'TRAILER LOG'))):
        x = .028 + R.uniform(-.014, .014); y1 = v1 - .010 - R.uniform(0, .018); S(box('binder', x - w / 2, x + w / 2, v0 + .050, y1, z + .0006, z + h, m, bevel=.0025, seg=2)); q = on(k, x, y1, z + h / 2); q.box('spine card', -.055, .055, -h * .30, h * .30, 0, .0008, G['paper'], 0); q.word(s, 0, 0, h * .30, .100, M['ink'], .0008); z += h
    terminal(k, M, zt); keyboard(M, .040, .510, TT, -.03); printer(k, M)
    # between the two machines: a mug of pens, two trailers waiting to go up
    mug = (.292, .455); S(lathe('mug', *mug, [(.036, TT), (.0385, TT + .003), (.0385, TT + .090), (.0365, TT + .0925), (.0350, TT + .090), (.0350, TT + .040), (0, TT + .040)], G['mug'], 18)); S(tube('mug ear', [(mug[0] + .034, mug[1] + .010, TT + .074), (mug[0] + .064, mug[1] + .018, TT + .070), (mug[0] + .064, mug[1] + .018, TT + .030), (mug[0] + .034, mug[1] + .010, TT + .024)], .0048, G['mug'], seg=0, res=3))
    for i, (x, y, dx, dy, m) in enumerate(((-.012, .004, -.022, .006, G['binderblue']), (.006, -.012, .016, -.020, M['yellow']), (.012, .010, .024, .010, M['redcap']), (-.004, .016, -.004, .024, M['plastic']))):
        S(rod('pen', (mug[0] + x * .5, mug[1] + y * .5, TT + .042), (mug[0] + x + dx * .6, mug[1] + y + dy * .6, TT + .150 + .006 * (i % 3)), .0036, m, 7))
    roll(.288, .235, TT, .056, .036, G['trailer'], G['paper'], .10, 'POLICY - FLAT'); roll(.291, .240, TT + .0362, .050, .036, G['trailer'], G['labgreen'], -.05, 'SNIPE 3', seg=18, core=True)


def terminal(k, M, zt):
    """A 12 inch serial terminal on a tilting foot: deep chin, sloping back."""
    c = CRT; W, H, B = c['w'], c['h'], c['bulge']; m = frame(XM - c['u'], F + c['z'], ZW - c['v'], math.pi + c['yaw'], -c['lean'])
    def t(o): o['atlas'] = 'wall3'; return place(o, m)
    body, slot = G['terminal'], M['pcdark']; surf = lambda u, z: -B * ((2 * u / W) ** 2 + (2 * z / H) ** 2) / 2
    HW, HB, HT = .1500, .1360, .1080; tops = [x for i in range(6) for x in (-.75 + i * .26, -.75 + i * .26 + .16)]
    ol = lambda d, r, v: [(u, v, z) for u, z in outline(HW - d, -HB + d, HT - d, max(.003, r - d * .6), (-.6, -.2, .2, .6), (-.5, 0, .5), 3)]
    ft = .0260; rows = [ol(.005, .011, -.050), ol(.0010, .011, -.050), ol(0, .011, -.048), ol(0, .011, ft - .006), ol(.0018, .011, ft - .0018), ol(.006, .011, ft)]
    def mouth(gw, z0, z1, r, v, bow=0):
        out = []
        for u, z in outline(gw, z0, z1, r, (-.6, -.2, .2, .6), (-.5, 0, .5), 3): q = (z0 + z1) / 2; h = (z1 - z0) / 2; out.append((u * (1 + bow * (1 - ((z - q) / h) ** 2)), v, q + (z - q) * (1 + bow * (1 - (u / gw) ** 2))))
        return out
    rows += [mouth(.1330, -.1030, .0985, .014, ft), mouth(.1300, -.1000, .0955, .013, ft - .003)]
    gw, gh = W / 2 + .001, H / 2 + .001
    for d, e in ((.0020, .0040), (0, .0012), (0, -.0050)): rows.append([(u, surf(u, z) + e, z) for u, _, z in mouth(gw + d, -gh - d, gh + d, .019, 0, .014)])
    t(skin('terminal front', rows, [body], (False, False), sharp=45))
    ring = [(u, z) for u, _, z in mouth(gw + .003, -gh - .003, gh + .003, .021, 0, .014)]; bm = bmesh.new(); last = None; mid = bm.verts.new(P(0, -.0015, 0)); n = len(ring)   # the glass, a hair behind the page's picture
    for j in range(1, 6):
        q = j / 5; r = [bm.verts.new(P(u * q, surf(u * q, z * q) - .0015, z * q)) for u, z in ring]
        for i in range(n): bm.faces.new((mid, r[i], r[(i + 1) % n]) if last is None else (last[i], r[i], r[(i + 1) % n], last[(i + 1) % n]))
        last = r
    bm.normal_update()
    if sum(g.normal.y for g in bm.faces) > 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    t(finish('terminal glass', bm, [G['tube']], 60))
    bk = lambda v, w, b, h, r: [(u, v, z) for u, z in outline(w, -b, h, r, tops, (), 3)]
    rows = [bk(-.050, .1440, .1300, .1020, .012), bk(-.0525, .1480, .1340, .1060, .013), bk(-.074, .1470, .1300, .1050, .015), bk(-.080, .1465, .1290, .1045, .015), bk(-.130, .1350, .1050, .0960, .020), bk(-.215, .1040, .0660, .0750, .020)]
    tp = 8; t(skin('terminal back', rows, [body, slot], slots=[(3, tp + 2 * i) for i in range(6)], deep=.005))
    # chin: name plate, light, one thumb wheel behind a slot
    zc = -.1195; t(box('terminal plate', -.1300, -.0480, ft - .001, ft + .0011, zc - .0056, zc + .0056, M['alu'], bevel=.0005, seg=1)); t(box('terminal plate in', -.1290, -.0490, ft, ft + .0014, zc - .0046, zc + .0046, M['black'], bevel=0)); t(stand(strokes('DINK DONK  T-90', .074, .0052, M['print']), -.0890, ft + .0019, zc))
    t(box('terminal slot', .0700, .0920, ft - .001, ft + .0003, zc - .0040, zc + .0040, M['dark'], bevel=0)); t(rod('terminal wheel', (.0730, ft - .0062, zc), (.0890, ft - .0062, zc), .0085, slot, 20)); t(lathe_v('terminal light', .1150, ft, zc, .0022, .0014, G['led']))
    # the foot stands on the riser: a round base, a ball under the housing
    p = m @ P(0, -.085, -.1180); q = WALL.inverted() @ p; u, v, z = q.x, -q.y, q.z
    S(lathe('terminal foot', u, v, [(.108, zt), (.112, zt + .003), (.110, zt + .010), (.070, zt + .0170), (.062, zt + .0175), (.062, z + .006)], body, 20))
    y = m @ P(0, 0, 0); f = Plate(k, y.x, y.z, -y.y, math.pi + c['yaw'], HV - c['lean']); f.crt('crt films', 0, 0, W, H, B, 0)
    S(tube('terminal cable', [(u + .03, v - .125, z + .050), (u + .055, .062, z + .02), (.150, .045, TT + .12), (.238, .066, TT + .200), (.262, .062, TT + .238), (.268, .046, TT + .257)], .0042, G['greycable'], seg=0, res=3))


def keyboard(M, uc, vc, z0, turn):
    m = Matrix.Translation(P(uc, vc, z0)) @ Matrix.Rotation(turn, 4, 'Z'); w, d = .205, .082; body = G['terminal']
    prof = [(-d, .0), (-d, .030), (-d + .004, .033), (-d + .016, .0325), (d - .012, .0170), (d - .002, .0145), (d, .0125), (d, 0)]; bm = bmesh.new(); A = [[bm.verts.new(P(x, v, z)) for v, z in prof] for x in (-w, w)]; bm.faces.new(A[0]); bm.faces.new(A[1]); n = len(prof)
    for i in range(n): bm.faces.new((A[0][i], A[0][(i + 1) % n], A[1][(i + 1) % n], A[1][i]))
    S(from_bm('keyboard', bm, body, bevel=.0014, seg=1), m); sl = (.0170 - .0325) / (2 * d - .028); hz = lambda v: .0325 + (v + d - .016) * sl
    keys = {0: bmesh.new(), 1: bmesh.new()}
    def key(u0, u1, v0, v1, dark):
        bm = keys[dark]; q = .0022; lo = [bm.verts.new(P(u, v, hz(v) - .0005)) for u, v in ((u0, v1), (u1, v1), (u1, v0), (u0, v0))]; hi = [bm.verts.new(P(u, v, hz(v) + .0085)) for u, v in ((u0 + q, v1 - q * 1.2), (u1 - q, v1 - q * 1.2), (u1 - q, v0 + q * .5), (u0 + q, v0 + q * .5))]
        bm.faces.new(hi)
        for i in range(4): bm.faces.new((lo[i], lo[(i + 1) % 4], hi[(i + 1) % 4], hi[i]))
    p = .0188; g = .0014
    for row, (v, wide) in enumerate(((-.0560, [1] * 13 + [2]), (-.0560 + p, [1.5] + [1] * 12 + [1.5]), (-.0560 + 2 * p, [1.8] + [1] * 11 + [2.2]), (-.0560 + 3 * p, [2.3] + [1] * 10 + [2.7]), (-.0560 + 4 * p, [1.5, 1.2, 1.4, 6.6, 1.4, 1.2, 1.7]))):
        u = -w + .014
        for i, x in enumerate(wide): key(u, u + x * p - g, v, v + p - g, int((i in (0, len(wide) - 1) and x > 1) or (row == 4 and i != 3))); u += x * p
        for i in range(5): key(u + .012 + i * p, u + .012 + i * p + p - g, v, v + p - g, int(i == 4))
    for i, bm in keys.items(): bm.normal_update(); S(finish('keys', bm, [G['keylight'] if not i else G['keydark']], 20), m)
    S(tube('keyboard cable', [(uc - .150, vc - .079, z0 + .012), (uc - .165, vc - .072, z0 + .0050), (-.1925, .430, z0 + .0045), (-.1925, .300, z0 + .0045), (-.1925, .080, z0 + .0045)], .0028, G['greycable'], seg=0, res=3))


def printer(k, M):
    """Nine needles, tractor feed; the paper comes up out of its slot and falls behind the bench into its carton."""
    uc, hw = .560, .200; b = G['printer']; z = TT; m = Matrix.Translation(P(uc, 0, z)); dk = M['dark']
    for x in (-hw + .03, hw - .03):
        for y in (.130, .385): S(rod('printer foot', (x, y, 0), (x, y, .008), .010, M['plastic'], 10), m)
    def prism(name, prof, u0, u1, mat, bevel):
        bm = bmesh.new(); A = [[bm.verts.new(P(x, *p)) for p in prof] for x in (u0, u1)]; bm.faces.new(A[0]); bm.faces.new(A[1]); n = len(prof)
        for i in range(n): bm.faces.new((A[0][i], A[0][(i + 1) % n], A[1][(i + 1) % n], A[1][i]))
        S(from_bm(name, bm, mat, bevel=bevel, seg=2, angle=20), m)
    prism('printer tray', [(.108, .007), (.108, .050), (.418, .050), (.418, .012), (.410, .007)], -hw + .003, hw - .003, b, .003)
    side = [(.105, .052), (.105, .118), (.120, .132), (.262, .132), (.330, .117), (.412, .076), (.420, .066), (.420, .052)]
    prism('printer left', side, -hw, -.1400, b, .003); prism('printer right', side, .1400, hw, b, .003)
    prism('printer back', [(.105, .052), (.105, .118), (.120, .132), (.206, .132), (.212, .124), (.212, .052)], -.1398, .1398, b, .002); prism('printer front', [(.330, .052), (.330, .1165), (.412, .0755), (.420, .0655), (.420, .052)], -.1398, .1398, b, .003)
    S(box('printer well', -.1398, .1398, .2115, .3305, .052, .056, dk, bevel=0), m); S(rod('platen', (-.1396, .240, .094), (.1396, .240, .094), .0185, M['plastic'], 20), m); S(rod('head rail', (-.1396, .290, .082), (.1396, .290, .082), .004, M['steel'], 8), m)
    S(box('print head', .030, .066, .268, .312, .070, .100, M['black'], bevel=.003, seg=1), m); S(box('ribbon', -.050, .138, .3125, .326, .078, .092, M['plastic'], bevel=.003, seg=1), m)
    for x in (-.1270, .1270): S(box('tractor', x - .0095, x + .0095, .2235, .258, .1125, .1270, M['pcdark'], bevel=.002, seg=1), m)
    # smoked lid over the head
    S(from_quad('smoked lid', [(-.138, .262, .1315), (.138, .262, .1315), (.138, .331, .1165), (-.138, .331, .1165)], .0022, G['smoke']), m)
    S(rod('platen knob', (hw, .240, .094), (hw + .016, .240, .094), .0170, M['plastic'], 18), m); S(rod('platen knob cap', (hw + .015, .240, .094), (hw + .019, .240, .094), .0130, M['plastic'], 18), m)
    # panel on the right front slope: flat keys and lights
    a = math.atan2(.117 - .076, .412 - .330); f = Plate(k, XM - uc - .170, F + z + .0965, ZW - .371, math.pi, a); f.top = 0
    f.box('printer panel', -.021, .021, -.036, .034, 0, .0008, M['black'], .0004, 1)
    for i, s in enumerate(('ON LINE', 'FEED')): f.box('flat key', -.015, .004, -.026 + i * .026, -.012 + i * .026, .0004, .0020, M['pc'], .0006, 1); f.word(s, -.0055, -.0075 + i * .026, .0032, .019, None, .0008); f.fix(lathe('light', 0, 0, [(.0018, 0), (.0014, .0008), (0, .001)], G['led'] if i == 0 else M['redcap'], 8), .013, -.019 + i * .026, .0008)
    q = on(k, uc - .125, .4185, z + .032); q.box('printer name', -.040, .040, -.0060, .0060, 0, .0014, M['alu'], .0004, 1); q.word('DGG 9-PIN', 0, 0, .0062, .066, M['ink'], .0014)
    # the paper
    pap = [G['paper'], G['green'], dk, G['greyink']]; w = .1205
    up_ = [(.2180, z + .100), (.2180, z + .150), (.215, z + .235)] + arc((.214, z + .250), (.200, z + .345), (.135, z + .325), 10) + arc((.130, z + .323), (.052, z + .300), (.0485, z + .190), 10)[1:] + [(.047, z + .02), (.046, .420), (.050, .300)] + arc((.051, .290), (.056, .215), (.110, .205), 6)
    S(web('paper up', up_[:21][::-1], uc - w, uc + w, pap, seed=3)); S(web('paper down', up_[20:][::-1], uc - w, uc + w, pap, back=False, plain_from=0))
    # an earlier list, torn off, lies in front and hangs over the edge
    e = .6035; x = uc - .012; low = [(e - .012, TT + .0022), (.440, TT + .0016)] + arc((.440, TT + .0016), (.4285, TT + .0055), (.440, TT + .0100), 4)[1:]
    top = [low[-1], (e - .012, TT + .0085)] + arc((e - .012, TT + .0085), (e + .0065, TT + .0095), (e + .0065, TT - .016), 6)[1:] + [(e + .0075, TT - .090), (e + .0190, TT - .172), (e + .0200, TT - .177), (e + .0185, TT - .182), (e + .0050, TT - .285)]
    S(web('paper list under', low, x - w, x + w, pap, printed=False, holes=False)); S(web('paper list', top, x - w, x + w, pap, seed=9))


def from_quad(name, pts, t, mat):
    bm = bmesh.new(); a = [bm.verts.new(P(*p)) for p in pts]; b = [bm.verts.new(P(p[0], p[1], p[2] + t)) for p in pts]; bm.faces.new(a); bm.faces.new(b)
    for i in range(4): j = (i + 1) % 4; bm.faces.new((a[i], a[j], b[j], b[i]))
    return from_bm(name, bm, mat, bevel=.0006, seg=1)


# ---------------------------------------------------------------- shipping cases, cartons
def case(k, u, v, z, turn, w, mat, tags, lie=False, seed=0, A=.200):
    """A hinged octagonal steel case for two 2,000 foot reels: turn 0 shows its narrow side with the latch, turn 90 degrees its octagon. lie = on its side."""
    m = Matrix.Translation(P(u, v, z)) @ Matrix.Rotation(turn, 4, 'Z')
    if lie: m = m @ Matrix.Translation((0, 0, w / 2)) @ Matrix.Rotation(-HV, 4, 'Y') @ Matrix.Translation((0, 0, -A))
    t = lambda o: S(o, m); st = G['steel']; R = random.Random(seed); c22 = math.cos(math.pi / 8)
    ring = lambda x, d: [(x, (A + d) / c22 * math.cos(math.pi / 8 + math.pi / 4 * i), A + (A + d) / c22 * math.sin(math.pi / 8 + math.pi / 4 * i)) for i in range(8)]
    h = w / 2; t(skin('film case', [ring(-h + .0050, -.0600), ring(-h + .0015, -.0560), ring(-h + .0015, -.0075), ring(-h, -.0055), ring(-h, .0010), ring(-h + .0070, .0016), ring(-h + .0080, -.0020), ring(h - .0080, -.0020), ring(h - .0070, .0016), ring(h, .0010), ring(h, -.0055), ring(h - .0015, -.0075), ring(h - .0015, -.0560), ring(h - .0050, -.0600)], [mat], sharp=25))
    t(box('case seam', -h - .0020, h + .0020, -A - .0024, A + .0024, A - .0050, A + .0050, mat, bevel=.0012, seg=1))
    t(box('latch plate', -.019, .019, A - .0022, A + .0012, A + .010, A + .050, st, bevel=0)); t(box('latch lever', -.0125, .0125, A + .0012, A + .0120, A - .0100, A + .032, st, bevel=.0025, seg=1)); t(box('latch catch', -.017, .017, A - .0022, A + .0050, A - .048, A - .013, st, bevel=0))
    t(rod('latch pin', (-.018, A + .0070, A + .030), (.018, A + .0070, A + .030), .0034, st, 8)); t(rod('case hinge', (-h * .7, -A - .0030, A), (h * .7, -A - .0030, A), .0045, st, 8))
    t(box('handle plate', -.030, .030, -.052, .052, 2 * A - .0022, 2 * A + .0010, st, bevel=0)); t(box('handle', -.0055, .0055, -.046, .046, 2 * A + .0005, 2 * A + .0095, G['plastic'], bevel=.003, seg=1))
    def face(x, y, zz, ax):                                               # a lettering plane on the case: ax = its normal in the case's axes
        n = Vector(ax).normalized(); up = Vector((0, 0, 1)); r = up.cross(n).normalized(); o = Matrix((r, n.cross(r), n)).transposed().to_4x4(); o.translation = P(x, y, zz) + n * .0006; return m @ o
    q45 = math.sqrt(.5)
    for where, x, y, tw, th, mt, s, tl in tags:                           # labels: 'top' = the upper sloping side, 'front', 'left' / 'right' = the octagons
        q = {'top': lambda: face(x, A * q45 - y * q45, A + A * q45 + y * q45, (0, -q45, q45)), 'front': lambda: face(x, A - .0020, A + y, (0, -1, 0)), 'left': lambda: face(-h + .0050, -x, A + y, (-1, 0, 0)), 'right': lambda: face(h - .0050, x, A + y, (1, 0, 0))}[where]() @ Matrix.Rotation(tl, 4, 'Z')
        S(quads([(-tw / 2, tw / 2, -th / 2, th / 2)], mt), q); lines = s.split('|')
        S(strokes(lines[0], tw * .84, th * (.30 if len(lines) > 1 else .56), G['ink'], 1.0), q @ Matrix.Translation((0, th * .22 if len(lines) > 1 else 0, .0006)))
        if len(lines) > 1:                                                 # an address in small type and a bar code
            r = [(-tw * .42, -tw * .42 + tw * R.uniform(.25, .42), th * (.04 + .11 * i), th * (.075 + .11 * i)) for i in range(4)] + [(tw * (.06 + .030 * i), tw * (.06 + .030 * i + R.choice((.010, .018))), th * .10, th * .42) for i in range(12)]
            S(quads(r, G['ink']), q @ Matrix.Translation((0, 0, .0006)))


def carton(name, u, v, w, d, h, turn, mat, flaps):
    """An open cardboard box standing on the floor; flaps = (left, right, front, back) angles from upright, outward."""
    m = Matrix.Translation(P(u, v, 0)) @ Matrix.Rotation(turn, 4, 'Z'); t = .004; a, b = w / 2, d / 2
    for q in ((-a, a, b - t, b), (-a, a, -b, -b + t), (-a, -a + t, -b + t, b - t), (a - t, a, -b + t, b - t)): S(box(name, *q, .001, h, mat, bevel=.0008, seg=1), m)
    S(box(name, -a + t, a - t, -b + t, b - t, .001, .006, mat, bevel=0), m); L = min(w, d) * .30
    for ang, (cx, cy), rot, ln in zip(flaps, ((-a, 0), (a, 0), (0, b), (0, -b)), (-HV, HV, 0, math.pi), (d, d, w, w)):
        if ang is not None: S(place(box(name + ' flap', -ln / 2 + .003, ln / 2 - .003, -.0012, .0012, 0, L, mat, bevel=0), Matrix.Translation(P(cx, cy, h - .001)) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Rotation(ang, 4, 'X')), m)


def floor(k, M):
    P_, O, W_, Y = G['paper'], G['laborange'], G['white'], G['labyellow']
    case(k, -.078, .345, 0, .015, .160, G['orange'], (('top', -.004, .010, .105, .075, P_, 'DEPOT 14|x', .05), ('top', .010, -.052, .062, .026, O, 'REEL 1-2', -.03), ('front', .030, -.062, .070, .024, Y, 'FLAT', .04)), seed=1)
    case(k, .107, .330, 0, -.03, .160, G['orange2'], (('top', .012, .014, .100, .070, P_, 'RETURN TO|x', -.07), ('top', -.020, -.050, .075, .028, O, 'REEL 3-4', .02), ('front', -.034, .061, .050, .022, P_, '2 OF 3', -.05)), seed=2)
    case(k, .292, .350, 0, .02, .160, G['orange'], (('top', 0, .006, .110, .085, W_, 'DEPOT 14|x', .02), ('top', .015, -.056, .070, .026, O, 'REEL 5-6', .06), ('front', .036, -.066, .060, .022, Y, 'FLAT', -.02)), seed=3)
    case(k, .120, .325, .4125, .10, .150, G['silver'], (('front', -.042, .048, .042, .054, P_, 'HOLD|x', .03), ('front', .047, -.040, .044, .024, O, 'REEL 7', 0)), True, seed=4)
    case(k, RU + .030, .330, 2.0205, -HV + .16, .160, G['orange2'], (('right', -.012, .062, .130, .082, P_, 'DEPOT 14|x', -.05), ('right', .054, -.070, .080, .032, O, 'REEL 1-2', .08), ('right', -.070, -.075, .062, .030, Y, 'SCOPE', -.10), ('top', 0, 0, .10, .07, P_, 'RETURN|x', .1)), seed=5)
    # the printer's carton on the floor behind, the box of leader before it
    carton('paper carton', .560, .195, .300, .290, .230, 0, G['cardboard'], (None,) * 4); q = on(k, .560, .3412, .125); q.box('carton label', -.095, .095, -.045, .045, 0, .0004, P_, 0); q.word('GREEN BAR', 0, -.020, .024, .150, M['ink'], .0004); q.word('2700 SHEETS', 0, .016, .0085, .165, M['ink'], .0004)
    for i in range(5): S(box('paper stack', .4395 + .001 * (i % 2), .6805 + .001 * (i % 2), .060 + .0015 * (i % 2), .333, .0065 + i * .036, .0065 + i * .036 + .0352, P_, bevel=0))
    x, y, tn = .590, .490, .10; carton('leader box', x, y, .270, .190, .125, tn, G['cardboard'], (.95, .42, 2.75, .35)); mm = (M['film'], G['white'], G['leadgreen'], G['white'], M['film'], G['leadyellow']); c, s = math.cos(tn), math.sin(tn)
    for i in range(6):
        a, b = -.084 + (i % 3) * .084, -.043 + (i // 3) * .086; pu, pv = x + a * c + b * s, y - a * s + b * c; up = .050 if i in (1, 5) else 0; roll(pu, pv, .0425 + up, .0400, .0350, mm[i], None, core=True, seg=12); S(shell('roll under', [(.038, .007), (.038, .042 + up)], M['film'], 12), Matrix.Translation(P(pu, pv, 0)))
    q = Plate(k, XM - (x + .0962 * s), F + .062, ZW - (y + .0962 * c), math.pi + tn, HV); note(q, 0, 0, .150, .050, G['masking'], 'LEADER', .02, size=.028)


# ---------------------------------------------------------------- the wall above the bench: trailers, sheets, light
def shelf(k, M):
    u0, u1, v0, v1 = -.190, .800, .030, .235; mt = G['shelfwhite']; Z = (1.515, 1.735, 1.955); R = random.Random(12)
    for x in (u0 + .020, (u0 + u1) / 2, u1 - .020):                       # slotted uprights, brackets
        S(box('upright', x - .0125, x + .0125, .0005, .0170, 1.440, 2.080, mt, bevel=.0015, seg=1)); f = on(k, x, .0170, 1.76); f.marks([(s - .0016, s + .0016, y * .050 - .30, y * .050 - .286) for y in range(13) for s in (-.005, .005)], M['dark'], 0)
        for z in Z: S(from_prism('bracket', [(.0168, z - .0032), (v1 - .030, z - .0032), (v1 - .030, z - .020), (.0168, z - .070)], x - .0016, x + .0016, mt))
    for z in Z:
        S(box('shelf', u0, u1, v0, v1, z - .0030, z, mt, bevel=0)); S(box('shelf lip', u0, u1, v1, v1 + .0022, z - .0230, z + .0030, mt, bevel=.0008, seg=1))
    for z, s in zip(Z, ('SNIPES AND POLICY', 'TRAILERS FLAT', 'TRAILERS SCOPE')): on(k, .305, v1 + .0022, z - .0100).tape(s, -.360, 0, None, .0190, 0)
    col = (G['labgreen'], G['labyellow'], G['labgreen'], G['paper'], G['labyellow'], G['labgreen'], G['labblue']); names = iter('FEATURE|SNIPE 2|WINTER|HOUSE ID|TRAILER 4|PEPE 2|YEE 3|GLORP|DATER'.split('|'))
    for tier, stacks in enumerate((((-.120, .052, 4), (-.004, .046, 3), (.100, .050, 4), (.212, .054, 4), (.324, .046, 3), (.430, .052, 4), (.548, .058, 4), (.668, .050, 5)), ((-.115, .062, 4), (.018, .056, 4), (.134, .050, 3), (.256, .062, 4), (.386, .056, 4), (.512, .058, 3), (.648, .064, 4)))):
        for i, (u, r, n) in enumerate(stacks):
            z = Z[tier] + .0003; tint = col[R.randrange(7)]
            for j in range(n):
                h = .0352; mt_ = G['trailer'] if R.random() < .90 else G['leadblue']; rr = r - R.uniform(0, .006); tx = next(names, None) if j == n - 2 and i % 2 == tier else None
                roll(u + R.uniform(-.003, .003), .133 + R.uniform(-.006, .004), z, rr, h, mt_, tint if R.random() < .7 else col[R.randrange(7)], R.uniform(-.35, .35) - u * .25, tx, seed=i * 9 + j, top=j == n - 1); z += h + .0002
    # cans on the top board, out of reach
    for u, r, n in ((-.085, .098, 3), (.130, .098, 2), (.345, .100, 3), (.560, .092, 2)):
        z = Z[2] + .0003
        for j in range(n):
            x = u + R.uniform(-.004, .004); S(shell('film can', [(r, z), (r, z + .0205), (r + .0022, z + .0205), (r + .0022, z + .037), (r - .001, z + .0400)], G['can'] if (j + n) % 3 else M['alu'], 13, -1.8, 1.8), Matrix.Translation(P(x, .134, 0)))
            if j != 1: roll_label(x, .134, z + .0285, r + .0026, .060, .0135, G['paper'] if j else G['labyellow'], R.uniform(-.3, .3))
            z += .0402
    S(box('core box', .665, .785, .060, .215, Z[2] + .0005, Z[2] + .125, G['cardboard'], bevel=.0015, seg=1)); f = on(k, .725, .215, Z[2] + .062); note(f, 0, 0, .080, .040, G['masking'], 'CORES', -.03)
    # a small tube under the lowest board lights the bench
    S(box('bench light', .325, .765, .085, .145, 1.4730, 1.4985, G['white'], bevel=.003, seg=1)); S(rod('bench tube', (.340, .115, 1.4640), (.750, .115, 1.4640), .0075, G['glow'], 12))
    for x in (.345, .735): S(box('bench light hanger', x, x + .012, .100, .130, 1.4980, 1.5125, M['steel'], bevel=0))
    for x in (.329, .751): S(box('bench light end', x, x + .010, .098, .132, 1.4540, 1.4740, G['white'], bevel=.001, seg=1))
    S(tube('light cable', [(.326, .115, 1.480), (.316, .108, 1.470), (.314, .060, 1.420), (.289, .020, 1.360), (.289, .018, 1.120), (.289, .020, TT + .288)], .0032, G['greycable'], seg=0, res=3))
    # outlet box with two plugs, its conduit running up behind the shelf
    S(box('outlet box', .232, .304, .0005, .0300, TT + .160, TT + .290, M['steel'], bevel=.004, seg=2)); f = on(k, .268, .0300, TT + .225); f.box('outlet plate', -.032, .032, -.060, .060, 0, .0018, M['alu'], .0008, 1); f.screw(0, 0, .0036, .0018)
    for y in (-.032, .032): f.fix(rod('plug', (0, y, .0016), (0, y, .0170), .0150, M['plastic'], 16))
    S(tube('outlet conduit', [(.248, .0150, TT + .288), (.248, .0150, 1.95), (.248, .0150, 2.750)], .0095, M['steel'], seg=4, res=2))
    for z in (1.40, 2.30, 2.60): S(box('conduit clip', .222, .274, .0005, .0270, z - .007, z + .007, M['steel'], bevel=0))
    S(tube('printer cable', [(.470, .112, TT + .040), (.440, .070, TT + .035), (.345, .040, TT + .060), (.300, .058, TT + .110), (.268, .060, TT + .150), (.268, .042, TT + .193)], .0040, M['plastic'], seg=0, res=3))
    # sheets taped to the wall between shelf and printer
    sheet(k, M, .415, 1.290, .200, .265, -.02, 'BOOKINGS', 'grid'); sheet(k, M, .655, 1.278, .185, .245, .035, 'TRAILER ORDER', 'list'); f = on(k, .725, .0024, 1.180); note(f, 0, 0, .080, .062, G['labyellow'], 'ASK CHAT\nFIRST!', .07)


def roll_label(u, v, z, r, w, h, mat, turn):
    n = 5; bm = bmesh.new(); rows = [[bm.verts.new(P(u + r * math.sin(turn + a), v + r * math.cos(turn + a), zz)) for zz in (z - h / 2, z + h / 2)] for a in [w / r * (i / n - .5) for i in range(n + 1)]]
    for a, b in zip(rows, rows[1:]): bm.faces.new((a[0], b[0], b[1], a[1]))
    bm.normal_update(); S(finish('can label', bm, [mat], 180))


def from_prism(name, prof, u0, u1, mat):
    bm = bmesh.new(); A = [[bm.verts.new(P(x, *p)) for p in prof] for x in (u0, u1)]; bm.faces.new(A[0]); bm.faces.new(A[1]); n = len(prof)
    for i in range(n): bm.faces.new((A[0][i], A[0][(i + 1) % n], A[1][(i + 1) % n], A[1][i]))
    return from_bm(name, bm, mat)


def sheet(k, M, u, z, w, h, turn, title, kind):
    f = on(k, u, .0010, z); R = random.Random(int(u * 1000)); f.fix(box('sheet', -w / 2, w / 2, -h / 2, h / 2, 0, .0008, G['paper'], bevel=0), 0, 0, 0, turn); q = []; g = []
    for x in (-w * .36, w * .36): f.fix(quads([(x - .016, x + .016, -h / 2 - .008, -h / 2 + .010)], G['masking']), 0, 0, .0013, turn)
    o = strokes(title, w * .66, .0110, M['ink'], 1.0); o.data.transform(Matrix.Translation(P(0, -h * .40, 0))); f.fix(o, 0, 0, .0013, turn)
    rows = 13; y0, y1 = -h * .32, h * .45
    for i in range(rows + 1): y = y0 + (y1 - y0) * i / rows; g.append((-w * .44, w * .44, y - .0003, y + .0003))
    if kind == 'grid':
        for x in (-.44, -.26, .08, .27, .44): g.append((w * x - .0003, w * x + .0003, y0, y1))
    for i in range(rows):
        y = y0 + (y1 - y0) * (i + .62) / rows
        for a, b in ((-.42, -.29), (-.23, .05), (.10, .25), (.29, .42)) if kind == 'grid' else ((-.42, -.36), (-.32, .30)):
            x = a
            while x < b - .03 and R.random() < .90: L = min(R.uniform(.03, .10), b - x); q.append((w * x, w * (x + L), y - .0022, y + .0018)); x += L + .018
    f.fix(quads(g, G['greyink']), 0, 0, .0012, turn); f.fix(quads(q, G['pen']), 0, 0, .0014, turn)


def lights():
    """One small tube under the trailer shelf."""
    l = bpy.data.lights.new('bench tube', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = .40, .03; l.energy = 2.6; l.color = (1, .93, .80)
    o = bpy.data.objects.new('bench tube', l); kit.COL.objects.link(o); o.matrix_world = WALL @ Matrix.Translation(P(.545, .122, 1.452)) @ Matrix.Rotation(.25, 4, 'X'); o.visible_camera = False


def build(M):
    was = parts90.lathe; parts90.lathe = lambda n, u, v, p, m, seg=28, **k: was(n, u, v, p, m, max(8, int(seg * .38)), **k)       # small controls seen from half a metre: fewer facets
    try: return make(M)
    finally: parts90.lathe = was


def make(M):
    PIV = {}; k = Kit90(M, 'wall3', PIV); G.clear(); G.update(M)
    G.update(blue=paint('booking unit blue', (.050, .105, .190), .46, crinkle=.12, wear=.7, dirt=.4, grime=.4, metal=(.50, .47, .42)),
             card=paint('white card', (.52, .50, .44), .50, wear=.35, dirt=.25, grime=.25, metal=(.20, .19, .17)), cardred=paint('red card', (.40, .022, .016), .40, wear=.45, dirt=.3, grime=.2, metal=(.55, .50, .45)),
             cardblue=paint('slate card', (.070, .092, .112), .46, wear=.5, dirt=.3, grime=.3), pcb=plain('circuit board', (.012, .085, .040), .5), shelfwhite=paint('white shelf', (.42, .42, .40), .45, wear=.6, dirt=.35, grime=.5, metal=(.16, .13, .10)),
             stripe=plain('amp stripe', (.02, .10, .30), .5), trailer=plain('trailer film', (.013, .0085, .0065), .24, coat=.5, vary=.3), pen=plain('pen blue', (.012, .020, .110), .8), greyink=plain('dot print', (.10, .10, .115), .9),
             led=glow('rack led green', (.10, 1, .16), 1.6), greycable=plain('grey lead', (.15, .14, .12), .55, vary=.25), wireyellow=plain('yellow lead', (.55, .30, .020), .5),
             laminate=plain('bench laminate', (.44, .42, .37), .42, vary=.22), paper=plain('sheet paper', (.62, .60, .54), .8, vary=.06), white=plain('white leader', (.60, .59, .56), .45, vary=.12), green=plain('green bar', (.33, .52, .36), .8, vary=.05),
             labgreen=plain('label green', (.10, .46, .16), .75), labyellow=plain('label lemon', (.66, .64, .06), .75), laborange=plain('label orange', (.72, .26, .03), .7), labblue=plain('label blue', (.10, .24, .52), .75),
             leadgreen=plain('leader green', (.02, .22, .10), .3, coat=.4), leadyellow=plain('leader yellow', (.52, .34, .04), .3, coat=.4), leadblue=plain('leader blue', (.014, .040, .120), .3, coat=.4),
             binderred=plain('binder red', (.22, .022, .016), .55, vary=.25), binderblue=plain('binder blue', (.018, .050, .17), .55, vary=.25), mug=plain('mug white', (.52, .50, .46), .22, coat=.5),
             orange=paint('case orange', (.560, .078, .012), .46, wear=1.0, radius=.007, dirt=.5, grime=.9, metal=(.30, .28, .26), chip=.10), orange2=paint('case orange, older', (.500, .115, .018), .50, wear=1.0, radius=.008, dirt=.65, grime=1, metal=(.28, .24, .20), chip=.12),
             silver=paint('case grey', (.33, .34, .34), .42, wear=.9, radius=.007, dirt=.5, grime=.8, metal=(.55, .54, .52), chip=.08), can=metal('film can tin', (.56, .55, .52), .34, (.36, .33, .28), .1, .16), cardboard=plain('cardboard', (.30, .190, .095), .85, vary=.22),
             terminal=aged('terminal ivory', (.430, .390, .310), (.400, .330, .220), .46), printer=aged('printer beige', (.450, .400, .300), (.420, .330, .200), .48), keylight=plain('keyboard key', (.50, .46, .38), .5, vary=.12), keydark=plain('keyboard key dark', (.235, .205, .160), .5, vary=.15),
             tube=plain('crt glass', (.0062, .0082, .0070), .085, coat=.6, vary=.1), smoke=plain('smoked lid', (.020, .017, .014), .12, coat=.6, vary=.1), glow=glow('bench tube glass', (1, .92, .78), 4))
    seen = set(kit.COL.objects); rack(k, M); bench(k, M); shelf(k, M); floor(k, M); bpy.context.view_layer.update()
    for o in kit.COL.objects:
        if o not in seen and o.type == 'MESH' and o.get('atlas') == 'wall3': cull(o)
    return PIV
