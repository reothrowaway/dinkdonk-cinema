"""Station "cues": the film make-up and splicing bench on the back wall, after the rewind bench of the Williamsburg Theatre
(W-rewind.jpg, W-daters.jpg, W-smrewind.jpg, W-smreels.jpg, 1998-99): two hand rewinds with a strand of film between them, three
splicers, a footage counter, the wall rack with 4 x 10 film pockets, sheets held by masking tape, reels, cans and a bin below.
Only `display cues` works. Modelled in the bench's own metres: u to the right as the viewer sees it (0 = page x 13.40), v out of
the wall, z up from the floor; frame() turns that into page metres."""
import bpy, bmesh, math, random
from mathutils import Matrix, Vector
import parts as p
from parts import P, box, rod, lathe, from_bm, add, place, frame, paint, metal, plain, glow
from parts90 import Kit90
import kit

F, XM, ZW = 4.2, 13.40, 20.4                                             # floor, the bench's middle, the wall
H = math.pi / 2
TOP = .860                                                               # the bench top
HAND, BOLD, TAPE, TYPE = 'C:/Windows/Fonts/segoepr.ttf', 'C:/Windows/Fonts/segoeprb.ttf', 'C:/Windows/Fonts/bahnschrift.ttf', 'C:/Windows/Fonts/framd.ttf'
FILM = .035                                                              # width of the film
T = lambda u=0, v=0, z=0: Matrix.Translation(P(u, v, z))
S_ = lambda x=0, y=0, h=0: Matrix.Translation((x, y, h))                 # on a sheet: right, up, off the paper
RX, RY, RZ = (lambda a, x=x: Matrix.Rotation(a, 4, x) for x in 'XYZ')
UP = RX(H)                                                               # what lies on a table and reads from the front now stands and faces the viewer


class moved:
    """with moved(m): everything made inside is placed by m."""
    def __init__(self, m): self.m = m
    def __enter__(self): self.had = set(kit.COL.objects)
    def __exit__(self, *e):
        for o in [o for o in kit.COL.objects if o not in self.had]: place(o, self.m)


# ---------------------------------------------------------------- materials
def materials(M):
    G = dict(M); m, nt, b = p._nodes('bench top steel')                   # dark painted steel, rubbed to brown primer along the front, scratched
    pos = nt.nodes.new('ShaderNodeNewGeometry').outputs['Position']; sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(pos, sep.inputs[0])
    front = p._range(nt, sep.outputs['Y'], -(ZW - .30), -(ZW - .70)); n1 = p._noise(nt, 5.5, 7, None, .8); n2 = p._noise(nt, 38, 6)
    col = p._mix(nt, p._range(nt, n2, .30, .72), (.040, .049, .052), (.068, .080, .083))
    rub = p._math(nt, 'MULTIPLY', p._range(nt, p._math(nt, 'ADD', n1, p._math(nt, 'MULTIPLY', front, .26)), .54, .76), p._range(nt, n2, .28, .60, .45, 1))
    col = p._mix(nt, p._math(nt, 'MULTIPLY', rub, .85), col, (.095, .046, .031))
    for rot, sc, lim, amount in ((.35, (7, 230, 1), .635, .60), (-.9, (9, 260, 1), .645, .50), (1.35, (6, 210, 1), .650, .45)):
        q = nt.nodes.new('ShaderNodeMapping'); nt.links.new(pos, q.inputs[0]); q.inputs['Rotation'].default_value = (0, 0, rot); q.inputs['Scale'].default_value = sc
        s = p._math(nt, 'MULTIPLY', p._range(nt, p._noise(nt, 1, 2, q.outputs[0]), lim, lim + .02), p._range(nt, p._noise(nt, 6, 3), .47, .60)); col = p._mix(nt, p._math(nt, 'MULTIPLY', s, amount), col, (.20, .20, .19))
    blot = p._math(nt, 'MULTIPLY', p._range(nt, p._noise(nt, 60, 5), .58, .64), p._range(nt, p._noise(nt, 4.1, 2), .56, .66)); col = p._mix(nt, p._math(nt, 'MULTIPLY', blot, .42), col, (.24, .235, .22))   # old cement and scraped tape
    e = p._math(nt, 'MULTIPLY', p._range(nt, p.edges(nt, .006), .03, .22), p._range(nt, p._noise(nt, 50, 5), .40, .56)); col = p._mix(nt, e, col, (.30, .28, .25))
    nt.links.new(col, b.inputs['Base Color']); nt.links.new(p._range(nt, n1, .35, .7, .34, .56), b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value = .4
    G['top'] = m
    G['frame'] = paint('bench frame gray', (.080, .088, .090), .5, wear=.8, radius=.006, dirt=.5, grime=.8, metal=(.22, .19, .16))
    G['rack'] = paint('rack putty gray', (.215, .205, .165), .56, wear=.8, radius=.004, dirt=.35, grime=.7, metal=(.34, .32, .29))
    G['cast'] = metal('cast aluminium', (.46, .46, .455), .42, (.30, .30, .295), .10, .16)
    G['castdark'] = paint('gray cast enamel', (.165, .180, .178), .42, wear=.8, radius=.006, dirt=.35, grime=.5, metal=(.5, .49, .47))
    G['blackcast'] = paint('black cast enamel', (.020, .020, .022), .36, wear=1, radius=.005, dirt=.2, metal=(.42, .40, .36), coat=.2, chip=.05)
    G['dish'] = metal('spun aluminium', (.62, .62, .61), .42, (.54, .54, .53), .10, .05)
    G['reelgray'] = paint('reel gray paint', (.33, .345, .325), .5, wear=.7, radius=.004, dirt=.2, grime=.6, metal=(.10, .085, .07))
    G['reelsteel'] = metal('reel dark steel', (.36, .365, .37), .44, (.29, .295, .30), .1, .06)
    G['reeltan'] = paint('reel tan', (.19, .155, .11), .5, wear=.6, dirt=.3, grime=.6)
    G['paper'] = plain('white paper', (.70, .69, .65), .85, vary=.05); G['old'] = plain('yellowed paper', (.64, .59, .46), .85, vary=.10); G['gray'] = plain('typed gray', (.16, .16, .165), .9)
    G['pen'] = plain('blue pen', (.020, .035, .22), .7); G['marker'] = plain('marker', (.010, .010, .011), .6); G['redpen'] = plain('red pen', (.45, .018, .014), .7)
    G['perf'] = plain('perforation', (.34, .32, .27), .5); G['frameline'] = plain('frame line', (.085, .055, .035), .4)
    G['leader'] = plain('white leader', (.60, .60, .57), .4, coat=.3); G['clear'] = plain('clear leader', (.20, .19, .17), .15, coat=.8)
    for n, c in dict(warm=(.105, .034, .010), red=(.105, .010, .007), blue=(.012, .026, .058), green=(.014, .036, .018), sand=(.120, .072, .032)).items(): G['pic_' + n] = plain('film picture ' + n, c, .25, coat=.6, vary=.5)
    for n, c in dict(red=(.25, .018, .013), blue=(.016, .045, .17), green=(.022, .105, .042), yellow=(.50, .32, .035), white=(.52, .51, .46), amber=(.46, .32, .10)).items(): G['t_' + n] = plain('tape roll ' + n, c, .38, coat=.25, vary=.12)
    G['card'] = plain('cardboard', (.30, .19, .095), .85, vary=.2); G['core'] = plain('tape core', (.44, .34, .20), .8, vary=.15)
    G['lampyellow'] = plain('yellow rubber', (.70, .36, .010), .42, vary=.18, coat=.1); G['bulb'] = glow('bulb', (1, .80, .50), 7); G['tubeglow'] = glow('bench tube', (1, .93, .80), 9)
    G['case'] = paint('red leader case', (.30, .016, .013), .42, wear=.8, radius=.006, dirt=.35, grime=.4, metal=(.30, .24, .20), crinkle=.15)
    G['white'] = paint('white painted wood', (.58, .57, .52), .55, wear=1, radius=.008, dirt=.15, grime=.6, metal=(.22, .14, .08), chip=.06)
    G['wood'] = p.wood('handle wood', (.50, .27, .10), (.24, .11, .035), 'v', .4, coat=.3); G['cream'] = plain('cream knob', (.62, .50, .22), .32, coat=.4, vary=.15)
    G['bin'] = plain('gray bin plastic', (.060, .066, .072), .55, vary=.2); G['can'] = metal('film can tin', (.50, .50, .49), .36, (.30, .29, .27), .08, .2); G['enamel'] = paint('fixture white', (.52, .52, .48), .45, wear=.4, dirt=.2, grime=.4)
    G['trunk'] = metal('shipping case zinc', (.42, .43, .43), .46, (.27, .27, .265), .12, .2); G['orange'] = plain('orange label', (.62, .17, .015), .7)
    G['glassy'] = plain('lens glass', (.10, .13, .13), .04, coat=1, vary=.1); G['purple'] = plain('lever plastic', (.050, .022, .030), .35, coat=.3)
    G['brown'] = plain('brown glass', (.060, .018, .005), .08, coat=.8); G['plasticbag'] = plain('plastic bag', (.30, .30, .29), .12, coat=.8, vary=.5)
    return G


# ---------------------------------------------------------------- shapes
def circle(r, n, x=0, y=0, a0=0): return [(x + r * math.cos(a0 + 2 * math.pi * i / n), y + r * math.sin(a0 + 2 * math.pi * i / n)) for i in range(n)]
def slot(x0, y0, x1, y1, r0, r1=None, n=8):
    """A long hole or arm: a round end r0 at the first point, r1 at the second."""
    r1 = r1 or r0; a = math.atan2(y1 - y0, x1 - x0)
    return [(x0 + r0 * math.cos(a + H + math.pi * i / n), y0 + r0 * math.sin(a + H + math.pi * i / n)) for i in range(n + 1)] + [(x1 + r1 * math.cos(a - H + math.pi * i / n), y1 + r1 * math.sin(a - H + math.pi * i / n)) for i in range(n + 1)]


def sharp(o, a=50): o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=math.radians(a)); return o


def plate(name, outlines, t, mat, chamfer=0, h=0, smooth=0):
    """A flat piece with holes, lying on h, t thick; outlines in (right, up): the first is the edge, the others are holes."""
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = t / 2 - chamfer
    if chamfer: c.bevel_depth = chamfer; c.bevel_resolution = 0; c.offset = -chamfer
    for q in outlines:
        s = c.splines.new('POLY'); s.points.add(len(q) - 1); s.use_cyclic_u = True
        for a, b in zip(s.points, q): a.co = (*b, 0, 1)
    tmp = bpy.data.objects.new(name, c); kit.COL.objects.link(tmp); me = bpy.data.meshes.new_from_object(tmp); bpy.data.objects.remove(tmp)
    me.transform(Matrix.Translation((0, 0, h + t / 2))); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); o = from_bm(name, bm, mat)
    return sharp(o, smooth) if smooth else o


def extrude(name, prof, u0, u1, mat, bevel=.0015, seg=1, angle=30):
    """A side profile [(v, z)] pulled along u."""
    bm = bmesh.new(); A = [[bm.verts.new(P(u, v, z)) for v, z in prof] for u in (u0, u1)]; bm.faces.new(A[0]); bm.faces.new(A[1]); n = len(prof)
    for i in range(n): j = (i + 1) % n; bm.faces.new((A[0][i], A[0][j], A[1][j], A[1][i]))
    return from_bm(name, bm, mat, bevel=bevel, seg=seg, angle=angle)


def letters(s, w, h, mat, font=HAND, res=1, left=False):
    """Flat lettering in the u/v plane, at most w x h, centred (or starting) at the origin."""
    if font == HAND and mat.name != 'booth | blue pen': font = BOLD                 # a marker is thicker than a pen
    c = bpy.data.curves.new('text', 'FONT'); c.body = s; c.size = 1; c.fill_mode = 'FRONT'; c.align_x = 'LEFT' if left else 'CENTER'; c.space_line = .82; c.font = bpy.data.fonts.load(font, check_existing=True); c.resolution_u = res
    t = bpy.data.objects.new('text', c); kit.COL.objects.link(t); me = bpy.data.meshes.new_from_object(t); bpy.data.objects.remove(t)
    lo = [min(q.co[i] for q in me.vertices) for i in (0, 1)]; hi = [max(q.co[i] for q in me.vertices) for i in (0, 1)]; k = min(w / (hi[0] - lo[0]), h / (.57 if left else hi[1] - lo[1])); mid = .33 if left else (lo[1] + hi[1]) / 2         # lines of a list share their size
    me.transform(Matrix.Diagonal((k, k, 1, 1)) @ Matrix.Translation((-(lo[0] if left else (lo[0] + hi[0]) / 2), -mid, 0))); bm = bmesh.new(); bm.from_mesh(me); bm.normal_update()
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=k * .008); bmesh.ops.dissolve_limit(bm, angle_limit=.30 if h > .012 else .46, use_dissolve_boundaries=False, verts=bm.verts, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces); bm.normal_update()
    for f in bm.faces:
        if f.normal.z < 0: f.normal_flip()
    bm.to_mesh(me); bm.free(); return add('text ' + s[:12], me, mat)


def quads(name, qs, mat):
    """Many separate small faces, corners in Blender axes, already turned the right way."""
    bm = bmesh.new()
    for q in qs: bm.faces.new([bm.verts.new(c) for c in q])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return add(name, me, mat)


def rect(x, y, w, h, z=0): return [Vector((a, b, z)) for a, b in ((x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2))]


def torn(L, w, mat, seed=0, t=.0004):
    """A torn strip of masking tape lying flat: one face with ragged ends."""
    r = random.Random(seed); n = 5
    a = [(L / 2 + r.uniform(-.0028, .0022), -w / 2 + w * i / n) for i in range(n + 1)]; b = [(-L / 2 + r.uniform(-.0022, .0028), w / 2 - w * i / n) for i in range(n + 1)]
    return quads('masking tape', [[Vector((x, y, t)) for x, y in a + b]], mat)


def strip(path, side, mats, width=FILM, holes=True, both=True, pictures=None, lines=True, under=True):
    """Film along a path of Blender points; side = the direction across it (one vector or one per point); its picture side is path x side.
    mats = film, hole, line."""
    n = len(path); S = side if isinstance(side, list) else [side] * n; S = [s.normalized() for s in S]; N = []
    for i in range(n): d = (path[min(n - 1, i + 1)] - path[max(0, i - 1)]).normalized(); N.append(d.cross(S[i]).normalized())
    bm = bmesh.new()
    for sg in ((1, -1) if both else (1,)):
        R = [[bm.verts.new(c + N[i] * .0001 * sg + S[i] * e * width / 2) for e in (-1, 1)] for i, c in enumerate(path)]
        for a, b in zip(R, R[1:]): bm.faces.new((a[0], b[0], b[1], a[1]) if sg > 0 else (a[1], b[1], b[0], a[0]))
    me = bpy.data.meshes.new('film'); bm.to_mesh(me); bm.free(); add('film', me, mats[0], smooth=True)
    L = [0]
    for a, b in zip(path, path[1:]): L.append(L[-1] + (b - a).length)
    def at(s):
        i = 0
        while i < n - 2 and L[i + 1] < s: i += 1
        k = (s - L[i]) / max(1e-9, L[i + 1] - L[i]); return path[i].lerp(path[i + 1], k), S[i].lerp(S[i + 1], k).normalized(), N[i].lerp(N[i + 1], k).normalized(), (path[i + 1] - path[i]).normalized()
    def patch(s, e0, e1, l, sg):
        c, a, nn, d = at(s); c = c + nn * .0006 * sg; q = [c - d * l / 2 + a * e0, c + d * l / 2 + a * e0, c + d * l / 2 + a * e1, c - d * l / 2 + a * e1]; return q if sg > 0 else q[::-1]
    if holes:
        q = []; s = .0024
        while s < L[-1] - .002:
            for sg in ((1, -1) if both and under else (1,)):
                for e in (-1, 1): q.append(patch(s, *sorted((e * width * .397, e * width * .478)), .0020, sg))
            s += .00475
        quads('film holes', q, mats[1])
    if lines:
        q = []; s = .0118; pics = {}
        while s < L[-1] - .006:
            for sg in ((1, -1) if both and under else (1,)): q.append(patch(s, -width * .36, width * .36, .0014, sg))
            if pictures and s + .019 < L[-1]:
                a = pics.setdefault(pictures[int(s / .019 / 7) % len(pictures)], [])
                a.append(patch(s + .0095, -width * .33, width * .33, .0150, 1))
            s += .019
        quads('frame lines', q, mats[2])
        for m, a in pics.items(): quads('film pictures', a, m)


def smooth(pts, k=8):
    """A smooth line (Catmull-Rom) through page-like points (u, v, z), as Blender points."""
    q = [pts[0]] + list(pts) + [pts[-1]]; out = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        for i in range(k): t = i / k; out.append(P(*[.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in range(3)]))
    return out + [P(*pts[-1])]


def cord(name, pts, r, mat, sides=8, k=8):
    line = smooth(pts, k); bm = bmesh.new(); rows = []; side = Vector((.31, .87, .39))
    for i, c in enumerate(line):
        d = (line[min(len(line) - 1, i + 1)] - line[max(0, i - 1)]).normalized(); side = (side - d * side.dot(d)).normalized(); up = d.cross(side); rows.append([bm.verts.new(c + (side * math.cos(a) + up * math.sin(a)) * r) for a in (2 * math.pi * j / sides for j in range(sides))])
    for a, b in zip(rows, rows[1:]):
        for j in range(sides): bm.faces.new((a[j], a[(j + 1) % sides], b[(j + 1) % sides], b[j]))
    bm.faces.new(rows[0]); bm.faces.new(rows[-1]); return from_bm(name, bm, mat, smooth=True)


def ring_(name, r0, r1, h0, h1, mat, seg=32, c=.0008):
    """A flat ring or tube standing on h0 (lying flat): a roll of tape, a rim."""
    bm = bmesh.new(); q = ((r0, h0), (r1 - c, h0), (r1, h0 + c), (r1, h1 - c), (r1 - c, h1), (r0, h1)); R = [[bm.verts.new((r * math.cos(a), r * math.sin(a), h)) for a in (2 * math.pi * j / seg for j in range(seg))] for r, h in q]
    for a, b in zip(R, R[1:] + R[:1]):
        for j in range(seg): bm.faces.new((a[j], a[(j + 1) % seg], b[(j + 1) % seg], b[j]))
    return sharp(from_bm(name, bm, mat))


def reel(r, w, mat, film=None, fill=.6, holes=6, hr=.27, hc=.56, seg=60, hub=None, rim=.0032, small=True, G=None, win=16, n=4):
    """A film reel lying flat, its middle at the origin: two flanges with round windows, rolled rims, hub, the wound film."""
    for s in (-1, 1):
        q = [circle(r, seg)] + [circle(hr * r, win, hc * r * math.cos(2 * math.pi * i / holes + .3), hc * r * math.sin(2 * math.pi * i / holes + .3)) for i in range(holes)]
        q.append(circle(.0080, 10))
        if small: q += [circle(.0065, 8, .155 * r * math.cos(2 * math.pi * i / 4), .155 * r * math.sin(2 * math.pi * i / 4)) for i in range(4)]
        plate('flange', q, .0014, mat, h=s * w / 2 - .0007)
        bm = bmesh.new(); R = [[bm.verts.new(((r + rim * .55 + rim * math.cos(b)) * math.cos(a), (r + rim * .55 + rim * math.cos(b)) * math.sin(a), s * w / 2 + rim * math.sin(b))) for b in (2 * math.pi * i / n for i in range(n))] for a in (2 * math.pi * j / seg for j in range(seg))]
        for j in range(seg):
            for i in range(n): bm.faces.new((R[j][i], R[(j + 1) % seg][i], R[(j + 1) % seg][(i + 1) % n], R[j][(i + 1) % n]))
        from_bm('reel rim', bm, mat, smooth=True)
    core = r * .24; ring_('hub', .0080, core, -w / 2 + .0008, w / 2 - .0008, hub or mat, 18)
    if film:
        k = FILM / 2; ring_('wound film', core + .0002, r * fill, -k, k, film, 56 if G else 30, .0004)
        if G:
            for f, m in ((.55, 'frameline'), (.78, 'leader'), (.90, 'frameline')):
                a = core + (r * fill - core) * f; q = []
                for j in range(56): c0, c1 = (2 * math.pi * x / 56 for x in (j, j + 1)); q.append([Vector((rr * math.cos(c), rr * math.sin(c), k + .0004)) for rr, c in ((a, c0), (a + .0011, c0), (a + .0011, c1), (a, c1))])
                quads('film layer', q, G[m])


def coil(r, mats, front=(-.75, 1.35), pictures=None, seg=16, seed=0):
    """A small roll of film standing in a pocket, its axis along u: the edge holes show toward the viewer. The origin is where it stands."""
    w = FILM / 2; bm = bmesh.new(); A = [[bm.verts.new((x, -r * math.cos(a), r + r * math.sin(a))) for a in (2 * math.pi * i / seg for i in range(seg))] for x in (-w, w)]
    for i in range(seg): bm.faces.new((A[0][i], A[0][(i + 1) % seg], A[1][(i + 1) % seg], A[1][i]))
    bm.faces.new(A[0]); bm.faces.new(A[1]); sharp(from_bm('small roll', bm, mats[0]))
    rr = r + .0003; a0, a1 = front; n = int((a1 - a0) * rr / .00475); q, l, pics = [], [], {}
    def patch(a, e0, e1, len_): d = len_ / rr / 2; return [Vector((x, -rr * math.cos(b), r + rr * math.sin(b))) for x, b in ((e0, a - d), (e1, a - d), (e1, a + d), (e0, a + d))]
    for i in range(n):
        a = a0 + (i + .5) * .00475 / rr
        for e in (-1, 1): q.append(patch(a, *sorted((e * FILM * .397, e * FILM * .478)), .0022))
        if (i + seed) % 4 == 0: l.append(patch(a, -FILM * .36, FILM * .36, .0015))
        elif pictures: pics.setdefault(pictures[((i + seed) // 4) % len(pictures)], []).append(patch(a, -FILM * .33, FILM * .33, .0046))
    quads('roll holes', q, mats[1]); quads('roll lines', l, mats[2])
    for m, x in pics.items(): quads('roll pictures', x, m)


def pin(a, b, r, mat):
    return lathe('pin', a[0], a[1], [(r, a[2]), (r, b[2] - r * .5), (0, b[2])], mat, 7)


def lathe_u(name, u, v, z, prof, mat, seg=20, d=1):
    """A turned part whose axis runs along u (d = -1: to the left)."""
    return place(lathe(name, 0, 0, prof, mat, seg), T(u, v, z) @ RY(d * H))


# ---------------------------------------------------------------- the bench
def bench(G):
    t, f, s = G['top'], G['frame'], G['steel']; a, b = -.735, .735; v0, v1 = .030, .665; Z = TOP
    box('bench top', a, b, v0, v1, Z - .034, Z, t, bevel=.0035, seg=2)
    leg = .042
    for u in (a + .025, .300, b - .025 - leg):
        for v in (v0 + .020, v1 - .030 - leg):
            box('leg', u, u + leg, v, v + leg, .012, Z - .0345, f, bevel=.003, seg=1); rod('foot', (u + leg / 2, v + leg / 2, 0), (u + leg / 2, v + leg / 2, .0118), .019, G['dark'], 12)
    y0, y1 = Z - .125, Z - .0345; u0, u1 = a + .025 + leg, .300                                                        # aprons between the legs
    box('apron', u0 + .0005, u1 - .0005, v1 - .046, v1 - .034, y0, y1, f, bevel=.0015, seg=1); box('apron', .3425, b - .0675, v1 - .046, v1 - .034, y0, y1, f, bevel=.0015, seg=1)
    for u in (a + .031, b - .025 - leg + .024): box('side rail', u, u + .012, v0 + .063, v1 - .073, y0, y1, f, bevel=.0015, seg=1)
    x0, x1 = -.40, .06                                                                                                  # the drawer
    box('drawer', x0, x1, v1 - .0335, v1 - .0265, y0 + .008, y1 - .006, f, bevel=.002, seg=2)
    with moved(T((x0 + x1) / 2, v1 - .0265, (y0 + y1) / 2 + .004) @ UP):
        plate('pull back', [slot(-.045, 0, .045, 0, .011)], .0015, s, .0004)
        extrude('cup pull', [(-.012, .0016), (-.010, .010), (-.002, .0175), (.007, .0185), (.0075, .0165), (0, .0150), (-.007, .0085), (-.0085, .0016)], -.040, .040, s, .0006)
        for x in (-.050, .050): rod('pull screw', (x, 0, .0015), (x, 0, .0030), .0032, G['chrome'], 8)
    with moved(T(-.300, v1 - .0264, y1 - .027) @ UP @ RZ(.02)): torn(.082, .018, G['masking'], 4); place(letters('SPARE BLADES', .070, .0085, G['marker']), S_(0, 0, .0009))
    for u in (u0 + .02, u1 - .02, .3625, b - .0875):
        for z in (y0 + .02, y1 - .02): lathe_v('apron bolt', u, z, [(.0068, v1 - .034), (.0064, v1 - .0300), (0, v1 - .0296)], s, 6)
    # lower shelf with a lip
    zs = .215; box('shelf', a + .0265, .3405, v0 + .063, v1 - .0735, zs - .020, zs, f, bevel=.002, seg=1); box('shelf lip', u0 + .001, u1 - .001, v1 - .0725, v1 - .066, zs - .024, zs + .014, f, bevel=.0015, seg=1)
    with moved(T(.50, v1 - .034, y0 + .045) @ UP): plate('maker plate', [slot(-.030, 0, .030, 0, .011, n=3)], .0010, G['alu'], .0002); place(letters('DINK DONK  BENCH No. 4', .058, .0050, G['ink'], TYPE), S_(0, 0, .0014))


# ---------------------------------------------------------------- rewinds
def column(h, G, mat, w0=.058, w1=.026):
    """The cast stand of a hand rewind, facing the viewer at v = 0; h = height of the shaft over the base plate."""
    web = [(-w0, .012), (w0, .012), (w1, h - .004), (-w1, h - .004)]; holes = []
    for z, l in ((.050, .020), (.110, .030), (.180, .030)):
        if z + l < h - .045: holes.append(slot(0, z, 0, z + l, .0115 * (1 - z * .9), None, 6))
    with moved(T(0, .006, 0) @ UP): plate('web', [web] + holes, .012, mat, .0012, -.006)
    for s in (-1, 1):
        d0, d1 = .030, .020; bm = bmesh.new(); g = lambda w, d, z: [P(s * w, -d, z), P(s * w, d, z), P(s * (w - .009), d, z), P(s * (w - .009), -d, z)]; A = [[bm.verts.new(c) for c in g(*r)] for r in ((w0 + .006, d0, .0122), (w1 + .006, d1, h - .010))]
        bm.faces.new(A[0]); bm.faces.new(A[1])
        for i in range(4): j = (i + 1) % 4; bm.faces.new((A[0][i], A[0][j], A[1][j], A[1][i]))
        from_bm('flange rib', bm, mat, bevel=.002, seg=1)
    box('base', -.085, .085, -.058, .058, 0, .0125, mat, bevel=.004, seg=2)
    for x in (-.070, .070):
        for y in (-.043, .043): lathe('base bolt', x, y, [(.0074, .0124), (.0070, .0180), (0, .0186)], G['steel'], 6)


def head(G, front):
    rod('shaft', (0, 0, -.140), (0, 0, front), .0072, G['steel'], 14); lathe('bearing', 0, 0, [(0, -.034), (.033, -.034), (.036, -.030), (.036, .024), (.032, .030), (0, .030)], G['castdark'], 30)
    lathe('collar', 0, 0, [(0, -.066), (.017, -.066), (.017, -.036), (0, -.036)], G['steel'], 20); lathe('reel lock', 0, 0, [(0, -.142), (.004, -.142), (.012, -.138), (.012, -.123), (0, -.123)], G['steel'], 16)


def rewinds(G):
    fm = (G['film'], G['perf'], G['frameline']); vs, vr = .420, .325; za, zb = TOP + .305, TOP + .345; ua, ub = -.530, .500
    with moved(T(ua, vs, TOP + .0001)):                                  # left: dark steel reel, crank with a wooden grip
        column(.305, G, G['castdark'])
        with moved(T(0, 0, .305) @ UP):
            head(G, .058)
            with moved(RZ(-2.25) @ S_(0, 0, .040)):
                plate('crank', [slot(0, 0, .108, 0, .0150, .0095)], .009, G['steel'], .0012); lathe('crank nut', 0, 0, [(0, .009), (.0115, .009), (.0115, .015), (.008, .018), (0, .018)], G['chrome'], 6)
                rod('crank pin', (.108, 0, .009), (.108, 0, .016), .005, G['chrome'], 12); lathe('grip', .108, 0, [(0, .0155), (.0085, .0155), (.0105, .021), (.0095, .034), (.0125, .058), (.0130, .072), (.0105, .080), (.004, .083), (0, .083)], G['wood'], 18)
    with moved(T(ua, vr, za) @ UP @ RZ(.2)): reel(.185, .044, G['reelsteel'], G['film'], .60, 6, .235, .60, 48, G=G)
    with moved(T(ub, vs, TOP + .0001)):                                  # right: a big gray reel, the spun drive plate with its cream knob in front of the stand
        column(.345, G, G['castdark'])
        with moved(T(0, 0, .345) @ UP):
            head(G, .040)
            r = .150; lathe('drive plate', 0, 0, [(0, .034), (r - .010, .034), (r - .002, .036), (r, .040), (r - .002, .0445), (r - .007, .046), (r - .013, .0435), (r - .030, .0410), (r - .046, .0425), (r - .050, .0455), (r - .056, .0465), (.044, .0465), (.039, .0445), (.034, .0445), (.030, .0480), (0, .0480)], G['dish'], 44)
            lathe('plate nut', 0, 0, [(0, .048), (.0145, .048), (.0145, .0545), (.0105, .057), (0, .057)], G['steel'], 6); rod('shaft end', (0, 0, .057), (0, 0, .0615), .0065, G['chrome'], 14)
            with moved(RZ(-2.62) @ S_(.126, 0, 0)): rod('knob pin', (0, 0, .041), (0, 0, .052), .0055, G['chrome'], 12); lathe('knob', 0, 0, [(0, .0515), (.009, .0515), (.0125, .055), (.0145, .064), (.0150, .074), (.0125, .082), (.006, .0855), (0, .086)], G['cream'], 22); lathe('knob screw', 0, 0, [(0, .0858), (.0045, .0858), (.0035, .0880), (0, .0885)], G['chrome'], 12)
    with moved(T(ub, vr, zb) @ UP @ RZ(-.35)): reel(.222, .046, G['reelgray'], G['film'], .70, 5, .215, .62, 56, G['alu'], G=G)
    # the strand: off the top of the left roll, slack and a little twisted, onto the top of the right one
    ra, rb = .185 * .60 + .0006, .222 * .70 + .0006; tilt = math.atan2(zb + rb - za - ra, ub - ua); path, side = [], []
    for i in range(7): q = H + tilt + .9 - .9 * i / 6; path.append(P(ua + ra * math.cos(q), vr, za + ra * math.sin(q)))
    a, b = path[-1], P(ub + rb * math.cos(H + tilt), vr, zb + rb * math.sin(H + tilt)); n = 40
    for i in range(1, n): k = i / n; path.append(a.lerp(b, k) + Vector((0, 0, -.022 * 4 * k * (1 - k))))
    for i in range(7): q = H + tilt - .9 * i / 6; path.append(P(ub + rb * math.cos(q), vr, zb + rb * math.sin(q)))
    for i in range(len(path)): k = min(1, max(0, (i - 6) / n)); w = .55 * math.sin(math.pi * k) ** 2; side.append(Vector((0, math.cos(w), math.sin(w))))
    strip(path, side, fm, pictures=[G['pic_warm'], G['pic_blue'], G['pic_warm'], G['pic_sand']], under=False)


# ---------------------------------------------------------------- on the bench: counter and three splicers
def counter(G):
    """Footage counter: two sprocket drums under black bridges, on a chipped white board."""
    k, s = G['blackcast'], G['steel']; box('board', -.100, .092, -.075, .078, 0, .020, G['white'], bevel=.003, seg=2)
    for x in (-.086, .078):
        for y in (-.062, .064): rod('board screw', (x, y, .0200), (x, y, .0212), .004, s, 10)
    with moved(T(0, 0, .020)):
        box('counter base', -.062, .062, -.052, .056, 0, .010, k, bevel=.003, seg=2)
        extrude('cheek', [(-.046, .0102), (.050, .0102), (.050, .030), (.038, .058), (.018, .082), (-.022, .090), (-.040, .078), (-.046, .050)], .036, .052, k, .003, 2)
        extrude('cheek', [(-.046, .0102), (.050, .0102), (.050, .030), (.030, .060), (.006, .088), (-.030, .088), (-.046, .070)], -.052, -.040, k, .003, 2)
        box('counter box', -.0395, .0355, -.044, -.004, .044, .092, k, bevel=.003, seg=2)
        with moved(T(-.002, -.004, .068) @ UP):
            plate('window rim', [slot(-.022, 0, .022, 0, .0125, n=5)], .0018, s, .0004)
            for i, d in enumerate('02741'): box('digit wheel', -.0245 + i * .0098, -.0157 + i * .0098, -.0072, .0072, .0018, .0030, G['ink'] if i < 4 else G['redpen'], bevel=0); place(letters(d, .006, .0092, G['raised'], TYPE), S_(-.0201 + i * .0098, 0, .0035))
        for y, z, r in ((.030, .032, .0165), (.004, .0245, .0090)):
            rod('drum', (-.0390, y, z), (.0350, y, z), r, s if r > .015 else k, 24)
            if r > .015:
                for x in (-.026, .002):
                    for i in range(12): a = math.pi * i / 6; box('tooth', x - .001, x + .001, y + (r + .0007) * math.cos(a) - .001, y + (r + .0007) * math.cos(a) + .001, z + (r + .0007) * math.sin(a) - .001, z + (r + .0007) * math.sin(a) + .001, G['chrome'], bevel=0)
        for y, z, x in ((.030, .032, -.074), (.004, .066, -.066)): rod('arbor', (-.0525, y, z), (x, y, z), .0055, s, 12); lathe_u('arbor knob', x, y, z, [(0, 0), (.0095, 0), (.0110, .003), (.0110, .012), (.0085, .015), (0, .015)], G['brass'], 18, -1)
        rod('reset', (.0525, -.012, .058), (.066, -.012, .058), .004, s, 10); lathe_u('reset wing', .066, -.012, .058, [(0, 0), (.010, 0), (.010, .007), (.008, .009), (0, .009)], s, 14)
        with moved(T(.044, .0502, .021) @ UP): place(letters('FEET', .010, .0042, G['raised'], TYPE), S_(0, 0, .0004))


def cement(G):
    """Small cement splicer: a cast base, two hinged pressure plates, a curved black lever."""
    c, s = G['cast'], G['steel']
    extrude('cement base', [(-.070, 0), (-.050, 0), (-.040, .012), (.028, .012), (.040, 0), (.066, 0), (.066, .010), (.056, .034), (-.066, .034), (-.070, .028)], -.056, .056, c, .003, 2)
    box('bed', -.066, .066, -.052, .050, .0342, .0420, s, bevel=.0015, seg=1); box('film groove', -.0655, .0655, -.0178, .0178, .0421, .0425, G['dark'], bevel=0)
    for x in (-.040, .040):
        for y in (-.0148, .0148): pin((x, y, .0426), (x, y, .0462), .0016, G['chrome'])
    box('left plate', -.062, -.010, -.034, .034, .0465, .0530, s, bevel=.002, seg=2); box('right plate', .004, .062, -.036, .036, .0465, .0545, s, bevel=.002, seg=2)
    for x in (-.036, .033): rod('hinge', (x - .024, -.0425, .0500), (x + .024, -.0425, .0500), .0062, c, 14)
    lathe('press post', .033, .006, [(0, .0545), (.0145, .0545), (.0145, .078), (.0125, .081), (0, .081)], c, 24); lathe('press screw', .033, .006, [(0, .081), (.006, .081), (.006, .0835), (0, .0835)], G['chrome'], 6)
    extrude('lever', [(-.030, .0800), (-.008, .0885), (.020, .0910), (.050, .0845), (.082, .0755), (.083, .0785), (.051, .0885), (.020, .0955), (-.010, .0930), (-.032, .0850)], -.046, -.014, G['blackcast'], .0012, 1, 40)
    box('lever yoke', -.040, -.020, -.029, .006, .0532, .0805, c, bevel=.002, seg=1)
    rod('side knob', (-.0665, .020, .024), (-.074, .020, .024), .0085, G['blackcast'], 16); rod('side knob', (-.0562, .020, .024), (-.0665, .020, .024), .004, s, 10); rod('side rod', (.0562, -.020, .022), (.070, -.020, .022), .0042, s, 10); lathe_u('rod ball', .069, -.020, .022, [(0, 0), (.005, .001), (.0075, .006), (.005, .011), (0, .012)], G['wood'], 14)


def tapesplicer(G):
    """The guillotine tape splicer everybody had: cast body, steel bed with pins, the long black lever over its punch, the tape roll in front."""
    c, s, k = G['cast'], G['steel'], G['blackcast']
    for x in (-.066, .054): extrude('body side', [(-.090, 0), (-.058, 0), (-.046, .016), (.018, .016), (.032, 0), (.060, 0), (.064, .010), (.050, .036), (.040, .046), (-.090, .046)], x, x + .012, c, .003, 2)
    box('body', -.0535, .0535, -.086, .036, .018, .0455, c, bevel=.002, seg=1); box('bed', -.074, .074, -.092, .046, .0462, .0540, s, bevel=.0015, seg=1)
    for y in (-.0245, .0195): box('film guide', -.073, .073, y, y + .005, .0541, .0585, s, bevel=.0008, seg=1)
    for x in (-.060, -.046, .046, .060):
        for y in (-.0148, .0148): pin((x, y, .0541), (x, y, .0582), .0014, G['chrome'])
    for x in (-.030, .030):                                               # punch head on two sprung posts
        rod('post', (x, -.046, .0541), (x, -.046, .1080), .0062, G['chrome'], 16); lathe('post cap', x, -.046, [(0, .1075), (.0105, .1075), (.0118, .110), (.0118, .124), (.0095, .127), (0, .127)], c, 20)
        lathe('spring', x, -.046, [(.0063 + .0022 * (i % 2), .0560 + i * .0020) for i in range(11)], s, 10)
    box('punch head', -.044, .044, -.058, .022, .0780, .0960, c, bevel=.003, seg=2); box('punch die', -.030, .030, -.018, .0185, .0665, .0779, s, bevel=.001, seg=1); box('knife bar', -.031, .031, .0225, .0265, .0700, .0900, s, bevel=.0006, seg=1)
    extrude('lever arm', [(-.060, .1005), (-.052, .1105), (-.020, .1235), (.020, .1315), (.070, .1360), (.112, .1370), (.116, .1395), (.112, .1425), (.066, .1415), (.014, .1370), (-.026, .1290), (-.060, .1155), (-.066, .1060)], -.0165, .0165, k, .0014, 2, 40)
    box('lever grip', -.0190, .0190, .078, .114, .1345, .1440, G['purple'], bevel=.0040, seg=2); box('lever yoke', -.0150, .0150, -.050, -.010, .0961, .1090, k, bevel=.002, seg=1)
    # guillotine at the right
    extrude('knife arm', [(-.086, .060), (-.070, .074), (.050, .078), (.078, .088), (.084, .096), (.079, .098), (.070, .093), (.046, .084), (-.074, .080), (-.092, .066)], .0750, .0800, s, .0008, 1, 40); rod('knife pivot', (.0739, -.080, .066), (.0840, -.080, .066), .0060, G['chrome'], 14); box('knife bracket', .058, .0738, -.090, -.068, .0541, .0720, c, bevel=.0015, seg=1)
    lathe('knife ball', .0775, .0810, [(0, .0935), (.006, .095), (.009, .101), (.006, .107), (0, .1085)], G['t_red'], 14)
    for x, d in ((-.066, -1), (.066, 1)): rod('knob shaft', (x, .008, .031), (x + d * .010, .008, .031), .0040, s, 10); lathe_u('pin knob', x + d * .009, .008, .031, [(0, 0), (.0090, 0), (.0100, .002), (.0100, .008), (.0080, .010), (0, .010)], k, 18, d)
    # the tape roll on its bent bracket
    cord('bracket', [(-.052, .055, .012), (-.054, .082, .010), (-.050, .100, .016), (-.040, .104, .030), (-.0365, .102, .034)], .0040, c, 6, 4); cord('bracket', [(.052, .055, .012), (.052, .082, .010), (.044, .100, .016), (.034, .104, .030), (.0285, .102, .034)], .0040, c, 6, 4)
    rod('tape axle', (-.0375, .102, .034), (.0295, .102, .034), .0030, G['chrome'], 10); m = T(-.004, .102, .034) @ RY(H); place(ring_('splicing tape', .0125, .0230, -.0190, .0190, G['t_amber'], 28), m); place(ring_('tape core', .0032, .0123, -.0200, .0200, k, 18), m)
    quads('tape end', [[P(-.0230, .0806, .040), P(.0150, .0806, .040), P(.0150, .0480, .0592), P(-.0230, .0480, .0592)]], G['t_amber'])


def guillotine(G):
    """The small straight-cut splicer on a plain steel block."""
    s, c = G['steel'], G['cast']; box('block', -.072, .072, -.052, .088, .0020, .0240, s, bevel=.003, seg=2)
    for x in (-.058, .058):
        for y in (-.040, .076): rod('rubber foot', (x, y, 0), (x, y, .0021), .008, G['dark'], 10)
    box('rail', -.070, .070, -.0230, -.0180, .0241, .0300, s, bevel=.0008, seg=1); box('rail', -.070, .070, .0180, .0230, .0241, .0300, s, bevel=.0008, seg=1)
    for x in (-.034, .034):
        for y in (-.0148, .0148): pin((x, y, .0241), (x, y, .0278), .0015, G['chrome'])
    box('knife slot', -.0002, .0100, -.0175, .0175, .0241, .0244, G['dark'], bevel=0)
    box('hinge block', -.022, .030, -.0510, -.0260, .0241, .0560, c, bevel=.002, seg=2); rod('hinge pin', (-.030, -.038, .046), (.038, -.038, .046), .0050, G['chrome'], 14)
    extrude('press arm', [(-.0255, .0385), (-.0255, .0520), (.000, .0600), (.040, .0650), (.092, .0660), (.098, .0635), (.092, .0610), (.044, .0600), (.004, .0520)], -.020, .000, G['purple'], .0014, 2, 40)
    extrude('knife blade', [(-.0250, .0550), (.036, .0550), (.036, .0390), (-.0250, .0340)], .0045, .0061, s, .0004); box('knife back', .0020, .0110, -.0250, .042, .0545, .0620, c, bevel=.001, seg=1); lathe('knife knob', .0065, .034, [(0, .0620), (.004, .0620), (.004, .068), (.0095, .071), (.0105, .078), (.007, .083), (0, .084)], G['blackcast'], 16)
    for x in (-.057, .054): box('clamp', x - .012, x + .012, -.0290, .0290, .0302, .0350, s, bevel=.001, seg=1); rod('clamp screw', (x, -.024, .0350), (x, -.024, .0385), .0050, G['chrome'], 6)


def onbench(G):
    fm = (G['film'], G['perf'], G['frameline']); Z = TOP + .0002
    with moved(T(-.335, .200, Z) @ RZ(.10)): counter(G)
    with moved(T(-.125, .195, Z) @ RZ(-.30)): cement(G)
    with moved(T(.062, .212, Z) @ RZ(-.24)):
        tapesplicer(G); strip([P(-.068, 0, .0548), P(0, 0, .0548), P(.0735, 0, .0548)], Vector((0, 1, 0)), fm, pictures=[G['pic_sand'], G['pic_blue']], both=False)      # a join under the punch
    with moved(T(.258, .190, Z) @ RZ(-.20)): guillotine(G)
    # a small roll tied with string and its tag, as in the photo
    with moved(T(-.250, .420, Z)):
        r = .023; ring_('tied roll', r - .006, r, .0002, .0350, G['film'], 30, .0003); q = []
        for i in range(30):
            a = 2 * math.pi * i / 30
            for z in (.0030, .0322): rr = r + .0004; q.append([Vector((rr * math.cos(b), rr * math.sin(b), h)) for b, h in ((a, z - .0014), (a + .09, z - .0014), (a + .09, z + .0014), (a, z + .0014))])
        quads('roll holes', q, G['perf']); ring_('roll lining', r - .0066, r - .0061, .0006, .0346, G['core'], 30, .0002)
        cord('string', [((r + .0020) * math.cos(a), (r + .0020) * math.sin(a), .019 + .001 * math.sin(3 * a)) for a in (2 * math.pi * i / 14 for i in range(15))] + [(r + .010, .010, .012), (r + .024, .012, .0014), (r + .040, .004, .0014), (r + .052, .006, .0016)], .0008, G['paper'], 4, 2)
        with moved(T(r + .069, .010, .0005) @ RZ(-.25)): plate('tag', [[(-.020, -.004), (-.014, -.010), (.020, -.010), (.020, .010), (-.014, .010), (-.020, .004)], circle(.0020, 8, -.0150, 0)], .0006, G['old']); place(letters('R4 tail', .026, .0085, G['pen']), S_(.003, 0, .0011))
    # masking tape stuck to the bench with a note on it, the cue list with a roll of tape on it
    with moved(T(-.385, .575, Z) @ RZ(.30)): torn(.115, .024, G['masking'], 11); place(letters('HEADS OUT !!', .094, .012, G['marker']), S_(0, 0, .0009))
    with moved(T(.235, .500, Z) @ RZ(-.16)):
        quads('note', [rect(0, 0, .216, .140, .0004)], G['paper'])
        for t, m, y, h in (('CUES  screen 1', 'marker', .054, .010), ('R1  lights 1/2', 'pen', .034, .0085), ('R1  curtain', 'pen', .015, .0085), ('R3  changeover', 'pen', -.004, .0085), ('R5  lights up', 'pen', -.023, .0085), ('R5  ding dong !', 'redpen', -.043, .0095)): place(letters(t, .11, h, G[m], left=True), S_(-.098, y, .0010))
        quads('ruled lines', [rect(0, l, .200, .0005, .0007) for l in (.045, .026, .007, -.012, -.031, -.050)], G['gray'])
        for i, t in enumerate(('0:14', '0:52', '18:30', '96:05', '96:20')): place(letters(t, .030, .0075, G['pen'], left=True), S_(.030, .034 - i * .019, .0010))
    def roll(u, v, z, r, h, m, core='core'):
        with moved(T(u, v, z)): ring_('tape roll', r * .66, r, 0, h, G[m], 28); ring_('core', r * .60, r * .655, .0004, h - .0004, G[core], 18, .0003)
    roll(.372, .560, Z + .0012, .034, .019, 't_yellow'); roll(.372, .561, Z + .0207, .031, .012, 't_white')
    roll(-.010, .430, Z, .036, .019, 't_red'); roll(-.004, .428, Z + .0194, .034, .019, 't_blue'); roll(-.012, .431, Z + .0388, .035, .013, 't_green'); roll(-.095, .400, Z, .030, .025, 'masking')
    pencil(G, .165, .598, Z, .22, 'yellow', .155); pencil(G, .010, .570, Z, -.20, 'white', .130); pencil(G, .010, .612, Z, .06, 'red', .148)
    scissors(G, -.165, .545, Z); loupe(G, -.052, .500, Z); bottle(G, -.212, .315, Z)
    for u, v, a, m in ((.090, .385, .5, 'pic_blue'), (-.325, .345, -.4, 'pic_warm')):                 # clippings
        with moved(T(u, v, Z) @ RZ(a)): strip([Vector((x, 0, .0004 + 6 * x * x * (x > 0))) for x in (-.034, -.012, .006, .020, .033, .044)], Vector((0, 1, 0)), fm, pictures=[G[m]], both=True)


def pencil(G, u, v, z, a, color, L):
    """A peel-off grease pencil."""
    with moved(T(u, v, z + .0058) @ RZ(a) @ RY(H)):
        c = G['t_' + color]; lathe('grease pencil', 0, 0, [(0, -L / 2), (.0044, -L / 2), (.0044, L / 2 - .020), (.0036, L / 2 - .016), (.0036, L / 2 - .014)], c, 10); lathe('wax', 0, 0, [(.0030, L / 2 - .0142), (.0028, L / 2 - .006), (.0012, L / 2), (0, L / 2)], G['marker'] if color == 'white' else c, 10)
        lathe('paper wrap', 0, 0, [(.0045, L / 2 - .046), (.0047, L / 2 - .045), (.0047, L / 2 - .031), (.0045, L / 2 - .030)], G['paper'], 10)


def scissors(G, u, v, z):
    with moved(T(u, v, z) @ RZ(2.80)):
        for s, h in ((1, .0006), (-1, .0032)):
            with moved(RZ(s * .16)):
                plate('scissor blade', [[(-.010, -s * .0055), (.082, -s * .0010), (.086, s * .0005), (.070, s * .0060), (-.010, s * .0070), (-.026, s * .0040), (-.026, -s * .0045)][::s]], .0024, G['chrome'], .0004, h)
                bow = [(-.046 + .025 * math.cos(a), -s * .0185 + .0155 * math.sin(a)) for a in (2 * math.pi * i / 20 for i in range(20))]; inn = [(-.046 + .0175 * math.cos(a), -s * .0185 + .0085 * math.sin(a)) for a in (2 * math.pi * i / 16 for i in range(16))]
                plate('scissor bow', [bow, inn], .0060, G['blackcast'], .0012, .0003)
        lathe('scissor pin', 0, 0, [(0, .0056), (.0045, .0056), (.0038, .0076), (0, .0080)], G['steel'], 14)


def loupe(G, u, v, z):
    """A little standing magnifier for looking at frames."""
    with moved(T(u, v, z)):
        ring_('loupe foot', .0165, .0205, 0, .006, G['blackcast'], 20); ring_('loupe body', .0155, .0185, .0062, .030, G['clear'], 20); ring_('loupe head', .0140, .0225, .0302, .0440, G['blackcast'], 26, .0015); lathe('loupe lens', 0, 0, [(.0139, .0395), (.0100, .0420), (.005, .0432), (0, .0436)], G['glassy'], 24)


def bottle(G, u, v, z):
    """Film cement with its brush cap."""
    with moved(T(u, v, z)):
        lathe('cement bottle', 0, 0, [(0, 0), (.0165, 0), (.0180, .002), (.0180, .034), (.0150, .041), (.0085, .044), (.0085, .049), (0, .049)], G['brown'], 22); lathe('bottle cap', 0, 0, [(0, .0492), (.0105, .0492), (.0105, .062), (.0090, .0640), (0, .0640)], G['blackcast'], 14)
        q = []; n = 9
        for i in range(n): a, b = (-H + (-.95 + 1.9 * (i + j) / n) for j in (0, 1)); q.append([Vector((.0184 * math.cos(c), .0184 * math.sin(c), h)) for c, h in ((a, .007), (b, .007), (b, .031), (a, .031))])
        quads('bottle label', q, G['old'])
        with moved(T(0, .0188, .020) @ UP): letters('FILM\nCEMENT', .014, .011, G['redpen'], TYPE)


# ---------------------------------------------------------------- the rack of film pockets
ROWS = (('MONDAY', 'TUESDAY', 'WEDNESDAY', 'THURSDAY', 'FRIDAY', 'SATURDAY', 'SUNDAY', '*LEAD', '*LEAD', '*LEAD'),
        ('LETS GO', 'FEATURE', 'NO TALKING', 'PHONES OFF', 'EXITS', 'CANDY BAR', 'TRASH', '*COMING', '*SOON', '*ADDED'),
        ('YEE WINS', 'PEPE WINS', 'DAN CLANCY', 'MATINEE', 'MIDNIGHT', 'HELD OVER', 'LAST DAY', '*NEXT', '*FRI -\nSUN', '*AND'),
        ('DINK DONK', 'COUNTDOWN', 'POPCORN', 'BIRTHDAY', 'BLACK 10 FT', 'TAILS', 'CORES', '*NO\nSMOKING', '*5\nDAYS', '*ODD\nBITS'))
FILL = ('ab|b|bb|ab|b|bb|ab|L|Lb|bL', 'b|ab|B|b|Bb|B|b|bb|P|bL', 'B|B|aB|bb|Bb|b|K|bb|bL|B', 'g|bb|o|b|bb|B|c|Bb|b|bb')
RU0, RU1, RZ0, RZ1, RD = -.125, .495, 1.400, 1.872, .128


def rack(G):
    m = G['rack']; t = .0022; cw = (RU1 - RU0 - t) / 10; lip = .0215; ph = (RZ1 - RZ0 - .010) / 4; r = random.Random(7); fm = (G['film'], G['perf'], G['frameline'])
    box('rack back', RU0 + .0031, RU1 - .0031, .003, .0050, RZ0, RZ1, m, bevel=0)
    for u in (RU0, RU1 - .0030): box('rack side', u, u + .0030, .003, RD, RZ0, RZ1, m, bevel=.0008, seg=1)
    a, b = RU0 + .0031, RU1 - .0031; box('rack roof', a, b, .0051, RD, RZ1 - .0030, RZ1, m, bevel=.0008, seg=1); box('rack crown', a, b, RD - .0022, RD, RZ1 - .0100, RZ1 - .0031, m, bevel=0)
    for u in (RU0 + .05, RU1 - .05): box('rack ear', u - .012, u + .012, .003, .0050, RZ1 + .0002, RZ1 + .020, m, bevel=.0006, seg=1); rod('ear screw', (u, .0050, RZ1 + .011), (u, .0078, RZ1 + .011), .0050, G['steel'], 10)
    pics = [[G['pic_warm']], [G['pic_blue']], None, None, [G['pic_green']], None, [G['pic_sand']], None]; white = (G['leader'], G['dark'], G['gray'])
    for j in range(4):
        z = RZ1 - .010 - (j + 1) * ph                                     # the lip hangs in front of the pocket's floor
        fl = z + lip - .0030; box('pocket floor', a, b, .0051, RD - .0022, fl - .0016, fl, m, bevel=0); box('pocket lip', a, b, RD - .0021, RD, z, z + lip, m, bevel=.0007, seg=1)
        top = (z + ph + lip - .0047) if j else RZ1 - .0101
        for i in range(1, 10): u = RU0 + t / 2 + i * cw; box('divider', u - .0008, u + .0008, .0051, RD - .0022, fl + .0001, top, m, bevel=0); box('divider hem', u - .0016, u + .0016, RD - .0021, RD, z + lip + .0001, z + ph - .0001, m, bevel=0)
        for i, name in enumerate(ROWS[j]):
            u = RU0 + t / 2 + (i + .5) * cw
            with moved(T(u, RD, z + lip / 2 + (0 if name[0] == '*' else r.uniform(-.0012, .0012))) @ UP @ RZ(r.uniform(-.022, .022))):
                if name[0] == '*': place(letters(name[1:], .046, .0170 if '\n' in name else .0125, G['marker']), S_(r.uniform(-.002, .002), 0, .0005))
                else: w = min(.050, .0052 * len(name) + .009); quads('pocket label', [rect(0, 0, w, .0108, .0004)], G['tape']); place(letters(name, w - .006, .0062, G['raised'], TAPE), S_(0, 0, .0008))
            z0, k = fl + .0002, 0
            for c in FILL[j].split('|')[i]:
                v = RD - .030 - r.uniform(0, .012); q = pics[r.randrange(8)]
                if c in 'aAbBLP':
                    rr = {'a': .0165, 'b': .0185, 'B': .0245, 'L': .0205, 'P': .0255}[c] * r.uniform(.94, 1.05); rr = min(rr, (z + ph - .002 - z0) / 2)
                    if rr < .010: continue
                    with moved(T(u + r.uniform(-.004, .004), v if not k else v - .003, z0) @ RZ(r.uniform(-.05, .05))): coil(rr, white if c in 'LP' else fm, pictures=None if c in 'LP' else q, seed=r.randrange(4))
                    if c == 'P':
                        with moved(T(u, v + rr + .0014, z0 + rr) @ UP): quads('paper band', [rect(0, 0, .026, .040)], G['paper']); place(typed(.022, .034, 9, G, 3), S_(0, 0, .0004))
                    z0 += 2 * rr + .0004; k += 1
                elif c == 'c':                                             # loose cores
                    for x, y, h, q in ((-.0125, .030, .0115, .25), (.0130, .027, .0115, -.25), (0, .0285, .0345, .1)): place(ring_('core', .004, .0112, -.0100, .0100, G['leader'], 12), T(u + x, RD - y - .012, z0 + h) @ RZ(q) @ RY(H))
                elif c == 'o': q = T(u, RD - .034, z0 + .0217) @ RY(H); place(ring_('spare tape', .0125, .0215, -.0170, .0170, G['t_amber'], 24), q); place(ring_('spare core', .0100, .0123, -.0170, .0170, G['core'], 20, .0002), q)
                elif c == 'g': bag(G, u, RD - .042, z0)
                elif c == 'K':                                             # a carton
                    box('carton', u - .022, u + .022, RD - .060, RD - .022, z0, z0 + .062, G['card'], bevel=.0008, seg=1)
                    with moved(T(u, RD - .0220, z0 + .032) @ UP): quads('carton label', [rect(0, 0, .034, .024, .0004)], G['paper']); place(letters('10 CORES', .028, .0065, G['redpen'], TYPE), S_(0, 0, .0008))
    zt = RZ1 + .0002                                                      # what stands on the rack
    def can_(u, v, z, r, h, mat, s=None):
        with moved(T(u, v, z)): lathe('small can', 0, 0, [(0, 0), (r - .002, 0), (r - .001, .0015), (r - .001, h * .50), (r, h * .52), (r, h - .0018), (r - .002, h), (r - .006, h), (r - .008, h - .0012), (0, h - .0012)], mat, 22)
        if s: wrap(G, u, v, z, r + .0006, h * .06, h * .48, .070, s, .0090)
    can_(-.060, .074, zt, .060, .028, G['can'], 'snipes 98'); can_(-.056, .076, zt + .0282, .057, .026, G['leader'], 'policy'); can_(-.064, .074, zt + .0544, .052, .016, G['can'])
    for i, (m, h) in enumerate((('t_white', .038), ('t_yellow', .019))): q = T(.034, .078, zt + (0, .0383)[i]); place(ring_('tape roll', .020, .0290, 0, h, G[m], 28), q); place(ring_('core', .0180, .0197, .0003, h - .0003, G['core'], 18, .0002), q)
    with moved(T(.428, .066, zt)):                                        # the red leader case: a round cast box on a foot, its lid latched
        box('case foot', -.062, .062, -.036, .036, 0, .0065, G['case'], bevel=.002, seg=1)
        with moved(T(0, 0, .0835) @ UP):
            lathe('case', 0, 0, [(0, -.030), (.072, -.030), (.077, -.026), (.077, .002), (.081, .003), (.081, .010), (.077, .012), (.077, .024), (.072, .029), (.050, .029), (.046, .026), (.018, .026), (.015, .031), (0, .032)], G['case'], 40)
            for i in range(3): a = .5 + i * 2.09; rod('case screw', (.0615 * math.cos(a), .0615 * math.sin(a), .029), (.0615 * math.cos(a), .0615 * math.sin(a), .0315), .0045, G['steel'], 8)
            place(letters('LEADER', .046, .0090, G['raised'], TYPE), S_(0, -.036, .0264)); rod('case hinge', (-.018, -.0835, .0065), (.018, -.0835, .0065), .0050, G['steel'], 10)
        box('case latch', .0775, .0890, -.008, .001, .076, .092, G['steel'], bevel=.0015, seg=1)


def wrap(G, u, v, z, r, h0, h1, w, s, size, turn=0, mat='masking'):
    """A strip of tape around the front of a can, with hand lettering that follows it."""
    n = 8; a0 = -H - w / r / 2 + turn; q = []
    for i in range(n): a, b = a0 + w / r * i / n, a0 + w / r * (i + 1) / n; q.append([P(u, v, z) + Vector((r * math.cos(c), r * math.sin(c), y)) for c, y in ((a, h0), (b, h0), (b, h1), (a, h1))])
    quads('can label', q, G[mat]); o = letters(s, w * .84, size, G['marker'])
    for x in o.data.vertices: c = -H + turn + x.co.x / r; x.co = P(u, v, z) + Vector(((r + .0005) * math.cos(c), (r + .0005) * math.sin(c), (h0 + h1) / 2 + x.co.y))


def typed(w, h, n, G, seed=1, ends=.3):
    """Lines of typed words, too small to read: little dark bars."""
    r = random.Random(seed); q = []; d = h / n
    for i in range(n):
        x, y = -w / 2, h / 2 - (i + .5) * d; stop = w / 2 - (r.uniform(.1, .7) * w if r.random() < ends else r.uniform(0, .05) * w)
        while x < stop: l = min(r.uniform(.05, .17) * w, stop - x); q.append(rect(x + l / 2, y, l, d * .44)); x += l + .022 * w
    return quads('typed lines', q, G['gray'])


def bag(G, u, v, z):
    bm = bmesh.new(); R = []; n = 14; r = random.Random(5)
    for k, (h, a, b) in enumerate(((0, .018, .022), (.016, .0215, .026), (.034, .020, .022), (.046, .010, .011), (.053, .006, .006), (.064, .013, .009))): R.append([bm.verts.new(P(u + a * math.cos(q) * r.uniform(.80, 1.10), v + b * math.sin(q) * r.uniform(.80, 1.1), z + h + (r.uniform(-.003, .003) if k else 0))) for q in (2 * math.pi * i / n for i in range(n))])
    for a, b in zip(R, R[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(R[0]); bm.faces.new(R[-1]); from_bm('plastic bag', bm, G['plasticbag'])


# ---------------------------------------------------------------- the wall: lamp, sheets, display, power
def handlamp(G):
    """The yellow hand lamp: lying on the rack, cage to the left, its cord over the side and down to the outlet."""
    y = G['lampyellow']; u, v, z = .185, .072, RZ1 + .038
    with moved(T(u, v, z) @ RZ(-.10) @ RY(H)):                             # local z now runs to the right along the lamp
        lathe('lamp handle', 0, 0, [(0, .012), (.0225, .012), (.0240, .016), (.0240, .026), (.0195, .031), (.0165, .040), (.0175, .062), (.0155, .080), (.0165, .098), (.0140, .112), (.0085, .118), (.0075, .140), (0, .140)], y, 22)
        for i in range(5): lathe('grip ring', 0, 0, [(.0155, .050 + i * .009), (.0188, .0528 + i * .009), (.0155, .0555 + i * .009)], y, 14)
        lathe('bulb', 0, 0, [(0, -.078), (.012, -.075), (.0205, -.064), (.0230, -.050), (.0200, -.034), (.0125, -.016), (.0110, .012)], G['bulb'], 20)
        for h in (-.070, -.030, .006): lathe('cage hoop', 0, 0, [(.0335, h - .0011), (.0357, h - .0011), (.0357, h + .0011), (.0335, h + .0011), (.0335, h - .0011)], G['steel'], 14)
        for i in range(6): a = 2 * math.pi * i / 6 + .26; c, s = math.cos(a), math.sin(a); cord('cage wire', [(.0236 * c, .0236 * s, .020), (.0370 * c, .0370 * s, .004), (.0372 * c, .0372 * s, -.040), (.0340 * c, .0340 * s, -.078), (.0180 * c, .0180 * s, -.096), (.0050 * c, .0050 * s, -.099)], .0011, G['steel'], 4, 3)
        lathe('cage cap', 0, 0, [(0, -.104), (.008, -.104), (.0095, -.101), (.0095, -.0965), (0, -.0965)], G['steel'], 14)
    a = P(u, v, z) + (RZ(-.10) @ Vector((.139, 0, 0)))                     # out of the handle, past the case, down the rack's side, a slack loop, the outlet
    cord('lamp cord', [(a.x, -a.y, a.z), (a.x + .016, -a.y + .016, z - .002), (.366, .126, RZ1 + .024), (.430, .140, RZ1 + .012), (.500, .140, RZ1 + .004), (.538, .112, RZ1 - .040), (.553, .062, RZ1 - .150), (.560, .034, 1.56), (.572, .028, 1.38), (.600, .026, 1.22), (.632, .032, 1.12), (.662, .056, 1.090), (.684, .072, 1.108), (.6985, .074, 1.126)], .0046, y, 7, 4)
    lathe_v('lamp plug', .7005, 1.126, [(0, .0496), (.0145, .0496), (.0150, .053), (.0135, .066), (.0100, .078), (0, .079)], y, 18)


def lathe_v(name, u, z, prof, mat, seg=20):
    """A turned part whose axis points at the viewer: prof = [(radius, v)]."""
    return place(lathe(name, 0, 0, prof, mat, seg), T(u, 0, z) @ UP)


def sheet(G, w, h, mat='paper', curl=.010, seed=0):
    """A sheet of paper on the wall, its lower edge lifting a little."""
    bm = bmesh.new(); ys = [h / 2, -h * .26, -h * .36, -h * .43, -h / 2]; xs = (-w / 2, -w / 4, 0, w / 4, w / 2); r = random.Random(seed); lean = r.uniform(-.5, .5); V = [[bm.verts.new(Vector((x, y, .0010 + curl * max(0, (-y / h - .26) / .24) ** 2 * (.6 + lean * x / w * 2)))) for x in xs] for y in ys]
    for A, B in zip(V, V[1:]):
        for i in range(4): bm.faces.new((A[i], B[i], B[i + 1], A[i + 1]))
    me = bpy.data.meshes.new('sheet'); bm.to_mesh(me); bm.free(); return add('sheet', me, G[mat], smooth=True)


def wall(G, k):
    s = G['steel']; e = G['enamel']; tape = G['masking']
    # power: conduit from the ceiling, junction box, outlet, the tube over the bench
    uo = .7005
    box('outlet box', uo - .036, uo + .034, .002, .044, 1.045, 1.160, G['frame'], bevel=.004, seg=2); box('outlet plate', uo - .034, uo + .032, .0441, .0460, 1.048, 1.157, s, bevel=.0008, seg=1)
    for z in (1.078, 1.126): lathe_v('socket', uo, z, [(0, .0460), (.0165, .0460), (.0165, .0482), (.0155, .0490), (0, .0490)], G['pcdark'], 22)
    for x in (-.0055, .0055): box('socket slit', uo + x - .0009, uo + x + .0009, .0490, .0494, 1.077, 1.0845, G['dark'], bevel=0)
    zc = 2.735; rod('conduit', (uo, .020, 1.1605), (uo, .020, 2.1955), .0105, s, 12); rod('conduit', (uo, .020, 2.2745), (uo, .020, zc), .0105, s, 12); box('junction box', uo - .030, uo + .030, .002, .040, 2.196, 2.274, G['frame'], bevel=.003, seg=1); rod('connector', (uo, .020, 1.1605), (uo, .020, 1.176), .0150, s, 6)
    for z in (1.44, 1.98, 2.52): box('conduit strap', uo - .028, uo - .0112, .002, .0040, z - .008, z + .008, s, bevel=0); box('conduit strap', uo - .0125, uo + .0125, .0308, .0325, z - .008, z + .008, s, bevel=0); rod('strap screw', (uo - .0200, .0040, z), (uo - .0200, .0062, z), .0036, s, 8)
    a, b, z = -.300, .560, 2.235; rod('conduit', (b + .0005, .020, z), (uo - .0305, .020, z), .0095, s, 12)
    extrude('tube fixture', [(.002, z - .026), (.060, z - .026), (.066, z - .020), (.066, z + .012), (.054, z + .024), (.002, z + .024)], a, b, e, .002, 1)
    extrude('reflector', [(.0664, z + .0085), (.0664, z + .0100), (.158, z - .014), (.162, z - .030), (.1605, z - .030), (.156, z - .0155)], a, b, e, .0004)
    for x in (a, b - .022): box('tube holder', x + .002, x + .020, .0665, .098, z - .046, z - .0075, G['leader'], bevel=.002, seg=1)
    rod('tube', (a + .0202, .084, z - .032), (b - .0222, .084, z - .032), .0125, G['tubeglow'], 16)
    for x in (a + .0205, b - .0475): rod('tube cap', (x, .084, z - .032), (x + .025, .084, z - .032), .0131, s, 16)
    cord('pull chain', [(b - .10, .030, z - .0262), (b - .10, .0305, z - .10), (b - .098, .030, z - .118)], .0011, G['chrome'], 5, 3); lathe('chain knob', b - .098, .030, [(0, z - .135), (.004, z - .133), (.005, z - .126), (.003, z - .118), (0, z - .117)], G['cream'], 10)

    # ---- the cue sheet display: a small framed unit, the only thing that works here
    ud, zd = -.462, 1.735; f = k.face(XM - ud, F + zd, ZW - .034, 'back')
    box('display housing', ud - .246, ud + .246, .002, .0338, zd - .066, zd + .066, G['black'], bevel=.005, seg=2); f.panel(-.238, .238, -.058, .058, G['gun'], t=.0030, r=.005, inset=.0095)
    f.text('display cues', 0, .0105, .410, .0478, 30, 2, 'lcd')
    with moved(T(ud, .0370, zd) @ UP):                                    # its printing
        with moved(S_(-.143, .0365) @ RZ(.012)): quads('unit label', [rect(0, 0, .122, .0165, .0004)], G['tape']); place(letters('CUE SHEET', .104, .0100, G['raised'], TAPE), S_(0, 0, .0009))
        place(letters('SCREEN 1   AUTOMATION READOUT', .165, .0062, G['print'], TYPE), S_(.118, .0365, .0004)); place(letters('DGG AUDIO  CR-2', .080, .0046, G['print'], TYPE), S_(0, -.0490, .0004))
    cord('display cable', [(ud + .180, .014, zd + .0655), (ud + .181, .010, zd + .12), (ud + .186, .008, 2.02), (ud + .185, .009, 2.12), (ud + .186, .018, 2.2085)], .0034, G['plastic'], 6, 6)
    for z in (1.90, 2.07): box('cable clip', ud + .176, ud + .200, .0128, .0142, z - .005, z + .005, G['leader'], bevel=0); rod('clip nail', (ud + .1965, .002, z), (ud + .1965, .0127, z), .0016, s, 6)

    # ---- sheets
    def tack(x, y, L, a, seed): place(torn(L, .019, tape, seed), S_(x, y, .0012 + seed * .00001) @ RZ(a))
    def write(t, x, y, h, w, m='marker'): place(letters(t, w, h, G[m], left=True), S_(x, y, .0016))
    with moved(T(-.232, .002, 1.535) @ UP @ RZ(-.012)):                    # the typed letter
        sheet(G, .176, .232, seed=1, curl=0); place(letters('TO: ALL PROJECTIONISTS', .11, .0060, G['ink'], TYPE), S_(0, .092, .0015)); place(typed(.146, .058, 9, G, 1), S_(0, .050, .0015)); place(typed(.146, .064, 10, G, 2), S_(0, -.018, .0015))
        tack(0, .114, .150, .01, 21); tack(-.080, -.112, .055, .75, 22); tack(.076, -.112, .050, -.8, 23)
    with moved(T(-.262, .002, 1.250) @ UP @ RZ(.018)):                     # how to splice, by hand
        sheet(G, .200, .262, seed=2, curl=0); write('How to make a', -.066, .100, .0095, .135); write('splice that holds', -.066, .082, .0095, .135); y = .052
        for n, t in (('1.', 'Cut on the frame line'), ('2.', 'Match the sprockets'), ('3.', 'Tape BOTH sides'), ('4.', 'Pull on it. Again!')): write(n, -.090, y, .0094, .02, 'redpen'); write(t, -.070, y, .0094, .162, 'pen'); y -= .0245
        tack(-.095, .124, .060, .78, 31); tack(.094, .124, .062, -.8, 32); tack(-.096, -.122, .062, -.78, 33)
    with moved(T(-.094, .002, 1.240) @ UP @ RZ(-.02)):                     # samples: strips of film taped next to it
        sheet(G, .080, .200, mat='old', seed=3, curl=.004)
        for x, m, n in ((-.0205, 'YES', 'pic_blue'), (.0205, 'NO!', 'pic_warm')):
            strip([Vector((x, y, .0024)) for y in (.056, 0, -.066)], Vector((1, 0, 0)), (G['film'], G['perf'], G['frameline']), pictures=[G[n]], both=False); place(letters(m, .024, .0085, G['redpen' if m == 'NO!' else 'marker']), S_(x, .078, .0016))
            place(torn(.032, .010, tape, 44 + int(x > 0)), S_(x, .056, .0032) @ RZ(.05)); place(torn(.032, .010, tape, 47 + int(x > 0)), S_(x, -.066, .0062) @ RZ(-.07))
        tack(0, .098, .066, -.04, 41)
    with moved(T(-.545, .002, 1.505) @ UP @ RZ(.030)):                     # clipboard with this week's make-up list
        plate('clipboard', [[(-.112, -.150), (.112, -.150), (.112, .150), (-.112, .150)]], .0035, G['card'], .0004)
        with moved(S_(0, -.010, .0032)):
            sheet(G, .204, .262, seed=4, curl=.012); write('MAKE-UP  THIS WEEK', -.090, .090, .0100, .160); quads('ruled lines', [rect(0, .054 - .0225 * i, .184, .0005, .0014) for i in range(6)], G['gray']); write('call Dan C. !', -.050, -.062, .011, .12, 'redpen')
            for i, t in enumerate(('R1  ok', 'R2  ok', 'R3  2 bad splices', 'R4  ok', 'R5  tails out!')): write(t, -.078, .064 - i * .0225, .0088, .15, 'pen')
        with moved(S_(0, .128, .0050)): plate('clip', [[(-.050, -.012), (.050, -.012), (.050, .004), (.022, .010), (.018, .024), (-.018, .024), (-.022, .010), (-.050, .004)], circle(.0055, 12, 0, .015)], .0022, G['chrome'], .0004); rod('clip spring', (-.040, 0, .0052), (.040, 0, .0052), .0036, s, 12)
        rod('nail', (0, -.143, -.0005), (0, -.143, .0120), .0024, s, 8)
    for i, (u, z, L, a) in enumerate(((-.640, 1.300, .030, .9), (-.385, 1.090, .046, -.5), (-.030, 1.330, .040, .7), (-.180, 1.985, .038, -.7))): place(torn(L, .019, tape, 60 + i), T(u, .002, z) @ UP @ RZ(a))
    # a spare reel on its peg, strips of film hanging from a nail
    with moved(T(-.560, .026, 1.975) @ UP @ RZ(.4)): reel(.122, .040, G['reeltan'], None, .6, 5, .20, .60, 32, win=12)
    lathe_v('reel peg', -.560, 1.975, [(0, .002), (.0060, .002), (.0060, .056), (.010, .056), (.010, .060), (0, .062)], s, 12)
    fm = (G['film'], G['perf'], G['frameline']); lathe_v('nail', .612, 1.985, [(0, .002), (.0018, .002), (.0018, .029), (.004, .029), (.004, .0305), (0, .0305)], s, 10)
    for i, (L, d, x, m) in enumerate(((.62, .008, .004, 'pic_warm'), (.47, .0185, .012, 'pic_blue'))): strip([P(.612 + x * q * 1.6 + .004 * math.sin(q * 5 + i), d + .005 * math.sin(q * 3.1) * (1 - .4 * i), 1.998 - L * q) for q in (j / 12 for j in range(13))], [Vector((math.cos(a), math.sin(a), 0)) for a in (.10 * math.sin(j * .5) for j in range(13))], fm, pictures=[G[m], G['pic_sand']], both=False)


# ---------------------------------------------------------------- under the bench
def below(G):
    zs = .2152; fm = (G['film'], G['perf'], G['frameline']); r = .178; rd = random.Random(3)
    for a, b in ((.2230, .2330), (.4370, .4470)): box('reel rail', -.664, -.336, a, b, zs, zs + .028, G['frame'], bevel=.002, seg=1)
    for i in range(5):                                                    # reels standing in a row, each with its paper tail
        u = -.633 + i * .0655; v = .335; zc = zs + r + .0052
        with moved(T(u, v, zc) @ RY(H) @ RZ(rd.uniform(0, 1))): reel(r, .043, G[('alu', 'reelsteel', 'alu', 'reelsteel', 'reelgray')[i]], G['film'] if i else None, .86, 5, .22, .60, 26, small=False, rim=.0028, win=8, n=4)
        if i:
            rr = r * .86 + .0014; path = [P(u, v + rr * math.cos(a), zc + rr * math.sin(a)) for a in (1.15 - .115 * j for j in range(11))] + [P(u, v + rr + .002, zc - .05), P(u, v + rr + .004, zc - .10 - .012 * i)]
            strip(path, Vector((1, 0, 0)), (G['leader'], G['dark'], G['gray']), both=False, lines=False)
            with moved(T(u, v + rr + .0052, zc - .030) @ UP): place(letters(str(i), .022, .022, G['pen']), S_(0, -.050, .001)); place(letters(('head', 'flat')[i % 2], .044, .0100, G['pen']), S_(0, .002, .0006) @ RZ(-H))
    def can(u, v, z, r, h, s, turn, last):
        with moved(T(u, v, z)): lathe('film can', 0, 0, [(r - .012, 0), (r - .004, .001), (r - .004, h * .42), (r + .0008, h * .46), (r, h * .50), (r, h - .002), (r - .003, h), (r * .70, h)], G['can'], 36) if not last else lathe('film can', 0, 0, [(0, 0), (r - .006, 0), (r - .004, .002), (r - .004, h * .42), (r, h * .44), (r + .0012, h * .47), (r, h * .50), (r, h - .003), (r - .003, h), (r - .010, h), (r - .014, h - .0022), (r * .62, h - .0022), (r * .60, h - .0005), (r * .30, h - .0005), (r * .28, h - .0022), (0, h - .0022)], G['can'], 36)
        wrap(G, u, v, z, r + .0006, h * .53, h * .93, .125, s, h * .27, turn)
    z = zs
    for i, (s, du, dv) in enumerate((('R 1', 0, 0), ('R 2', .004, .003), ('R 3', -.005, 0), ('R 4  tails', .003, -.004), ('R 5', -.002, .004), ('R 6 ?', .003, .002), ('TRAILERS', .010, .002))): can(.020 + du, .345 + dv, z + .0002, .186 if i < 6 else .140, .0405, s, (i % 3 - 1) * .15, i > 4); z += .0407
    # silver shipping cases on end behind the bin, their handles folded
    for i, (u, m) in enumerate(((.362, 'paper'), (.459, 'orange'), (.556, 'paper'))):
        w, v0, v1, h = .090, .045, .390, .392; c, s = G['trunk'], G['steel']; box('shipping case', u, u + w, v0, v1, .001, h, c, bevel=.006, seg=2)
        for z in (.045, h - .075): box('case hoop', u - .0012, u + w + .0012, v0 + .01, v1 + .0012, z, z + .014, s, bevel=.0006, seg=1)
        for v in (.150, .285): box('handle ear', u + w / 2 - .010, u + w / 2 + .010, v - .008, v + .008, h, h + .007, s, bevel=.001, seg=1)
        cord('case handle', [(u + w / 2, .150, h + .004), (u + w / 2, .158, h + .010), (u + w / 2, .2175, h + .012), (u + w / 2, .277, h + .010), (u + w / 2, .285, h + .004)], .0042, G['blackcast'], 6, 3)
        with moved(T(u + w / 2, v1 + .0004, .245) @ UP):
            quads('case label', [rect(0, 0, .066, .086, .0002)], G[m]); place(letters(('SCREEN 1', 'RUSH', 'RETURN')[i], .056, .011, G['ink'], TYPE), S_(0, .030, .0007)); place(typed(.054, .042, 6, G, 8 + i), S_(0, -.008, .0007))
            for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)): q = [Vector((x * .036, y * .046, .0010)), Vector((x * .022, y * .046, .0010)), Vector((x * .036, y * .032, .0010))]; quads('label corner', [q if x * y < 0 else q[::-1]], s)
        for z in (.340,): box('case latch', u + w / 2 - .011, u + w / 2 + .011, v1 + .0013, v1 + .0055, z, z + .036, s, bevel=.0012, seg=1)
    # the waste bin: tapered plastic, full of film clippings
    ub, vb = .505, .535; h = .330; R0, R1 = .098, .122
    with moved(T(ub, vb, 0)):
        lathe('bin', 0, 0, [(0, .0005), (R0 - .006, .0005), (R0, .006), (R1, h - .016), (R1 + .006, h - .014), (R1 + .008, h - .008), (R1 + .006, h - .001), (R1 - .001, h), (R1 - .005, h - .004), (R1 - .014, h * .70), (0, h * .70)], G['bin'], 36)
        rd = random.Random(21)
        for i in range(17):                                               # each clipping has its own curl, one end in the bin
            a = 6.283 * i / 17 + rd.uniform(-.2, .2); d = (.018, .048, .076)[i % 3]; L = rd.uniform(.10, .17); lean = rd.uniform(-.06, .03); turn = rd.uniform(-1.0, 1.0); c, s = math.cos(a), math.sin(a); path = []
            for j in range(9): q = j / 8; out = d + lean * q * q * .55; z = h * .702 + L * (q - .52 * q * q * (1 + abs(turn) * .6)) * 1.5; path.append(Vector((c * out - s * turn * .035 * q * q, s * out + c * turn * .035 * q * q, z)))
            strip(path, [Vector((-s * math.cos(turn * q / 8) - c * math.sin(turn * q / 8), c * math.cos(turn * q / 8) - s * math.sin(turn * q / 8), 0)) for q in range(9)], fm if i % 5 else (G['leader'], G['dark'], G['gray']), both=True, holes=i % 6 == 1, lines=False, width=FILM * .9)
    with moved(T(.250, .690, .0004) @ RZ(.6)): strip([Vector((x, 0, .0004 + abs(x) ** 2 * 9)) for x in (-.050, -.030, -.012, .006, .024, .040)], Vector((0, 1, 0)), fm, both=True)


def lights():
    """The tube over the bench and the hand lamp on the rack."""
    m = frame(XM, F, ZW, math.pi); l = bpy.data.lights.new('bench tube', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = .78, .05; l.energy = 12; l.color = (1, .91, .77)
    o = bpy.data.objects.new('bench tube', l); kit.COL.objects.link(o); o.matrix_world = m @ T(.13, .105, 2.180) @ RX(math.radians(14)); o.visible_camera = False
    l = bpy.data.lights.new('hand lamp', 'POINT'); l.energy = .8; l.color = (1, .66, .34); l.shadow_soft_size = .02; o = bpy.data.objects.new('hand lamp', l); kit.COL.objects.link(o); o.matrix_world = m @ T(.140, .122, RZ1 + .040)


def settle(objs, W, k):
    """One mesh per material, without the faces that neither a visitor nor a lamp can see (insides, backs, undersides)."""
    from mathutils.bvhtree import BVHTree
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); bm = bmesh.new(); mats = []
    for o in objs:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg); me.transform(o.matrix_world); m = o.data.materials[0]; n = len(bm.faces)
        if m not in mats: mats.append(m)
        if me.polygons and me.polygons[0].use_smooth: me.set_sharp_from_angle(angle=math.radians(42))
        bm.from_mesh(me); bm.faces.ensure_lookup_table(); i = mats.index(m); bpy.data.meshes.remove(me)
        for f in bm.faces[n:]: f.material_index = i
    tree = BVHTree.FromBMesh(bm); eyes = [P(u, v, z) for u, v, z in ((0, 1.7, 1.62), (-.75, .95, 1.62), (0, .95, 1.62), (.75, .95, 1.62), (-1.25, 1.25, 1.62), (-2.2, 2.2, 1.62), (1.5, 1.2, 1.62), (2.4, 1.8, 1.62), (-.35, .80, 1.25), (.40, .80, 1.25), (-.6, 1.5, 1.05), (.6, 1.5, 1.05), (0, 1.1, 1.95),
            (-.25, .10, 2.17), (.13, .10, 2.17), (.50, .10, 2.17), (1.55, 1.45, 2.57), (-3.6, 2.4, 2.57))]; drop = []
    for f in bm.faces:
        n, c, seen = f.normal, f.calc_center_median(), False; pts = [c] + [v.co.lerp(c, .08) for v in f.verts]
        for e in eyes:
            if n.dot(e - c) <= 0: continue
            for q in pts:
                d = e - q; L = d.length; d /= L
                if tree.ray_cast(q + n * 2e-4 + d * 1e-4, d, L - .02)[0] is None: seen = True; break
            if seen: break
        if not seen: drop.append(f)
    bmesh.ops.delete(bm, geom=drop, context='FACES'); bm.transform(W)
    for o in objs: bpy.data.objects.remove(o)
    for i, m in enumerate(mats):
        q = bm.copy(); bmesh.ops.delete(q, geom=[f for f in q.faces if f.material_index != i], context='FACES')
        if q.faces:
            for f in q.faces: f.material_index = 0
            me = bpy.data.meshes.new('cues ' + m.name); q.to_mesh(me); me.materials.append(m); o = bpy.data.objects.new(me.name, me); kit.COL.objects.link(o); k.fix(o)
        q.free()
    bm.free()


def build(M):
    PIV = {}; k = Kit90(M, 'wall2', PIV); G = materials(M); had = set(kit.COL.objects); W = frame(XM, F, ZW, math.pi)
    bench(G); rewinds(G); onbench(G); rack(G); handlamp(G); wall(G, k); below(G)
    settle([o for o in kit.COL.objects if o not in had and not o.get('atlas')], W, k)
    return PIV
