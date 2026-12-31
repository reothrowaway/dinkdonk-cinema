"""The booth's projector after the owner's photo (30 Dec 2026: "the old grey projector on the 2nd photo"): a cast pedestal, a tilted
bed, a big round-bellied lamphouse with its flue, the head with its round cover and the three-armed star that carries the spool.
Modelled at c = 7.60; booth.py moves it to its place. The plates are our own."""
import bpy, bmesh, math
from mathutils import Matrix, Vector
from parts import *
import kit

H = math.pi / 2
F, TOP = 4.2, 6.95
TILT = math.radians(5.5)                         # it looks down at the screen
C0 = 7.60


def tip(o=None, at=None):
    """The tilt around the lens mouth."""
    m = Matrix.Translation(P(0, 15.20, 5.45)) @ Matrix.Rotation(-TILT, 4, 'X') @ Matrix.Translation(-Vector(P(0, 15.20, 5.45)))
    if at is not None: q = m @ Vector(P(*at)); return q.x, -q.y, q.z
    o.matrix_world = m @ o.matrix_world; return o


def ring(cx, cy, hw, hh, e, n=72):
    """A rounded outline in the u/z plane, e = 2 round ... 8 square."""
    out = []
    for i in range(n):
        t = 2 * math.pi * i / n; c, s = math.cos(t), math.sin(t)
        out.append((cx + hw * math.copysign(abs(c) ** (2 / e), c), cy + hh * math.copysign(abs(s) ** (2 / e), s)))
    return out


def loft(name, rows, mat, **kw):
    """rows = lists of page points (u, v, z), closed outlines of the same length."""
    bm = bmesh.new(); vs = [[bm.verts.new(P(*p)) for p in r] for r in rows]; n = len(rows[0])
    for a, b in zip(vs, vs[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(vs[0]); bm.faces.new(vs[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return from_bm(name, bm, mat, smooth=True, **kw)


def flex(name, pts, r, mat, pitch=.021):
    """A ribbed flexible duct along a smooth line."""
    line = []
    q = [pts[0]] + list(pts) + [pts[-1]]
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        for i in range(60):
            t = i / 60; line.append(Vector([.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in range(3)]))
    L = [0]
    for a, b in zip(line, line[1:]): L.append(L[-1] + (b - a).length)
    steps = int(L[-1] / (pitch / 4)); rows = []; j = 0; side = Vector((1, 0, 0))
    for i in range(steps + 1):
        s = L[-1] * i / steps
        while j < len(L) - 2 and L[j + 1] < s: j += 1
        d = line[j + 1] - line[j]; p = line[j] + d * ((s - L[j]) / max(1e-9, L[j + 1] - L[j])); d = d.normalized()
        side = (side - d * side.dot(d)).normalized(); up = d.cross(side); k = r + .0065 * (0, 1, 0, -1)[i % 4]
        rows.append([p + (side * math.cos(a) + up * math.sin(a)) * k for a in (2 * math.pi * n / 32 for n in range(32))])
    return loft(name, rows, mat)


def build(mach, M, PIVOTS, film, amber, alu):
    black, gun, steel, chrome, brass, ink, pale = (M[k] for k in 'black gun steel chrome brass ink pale'.split())
    grey = paint('old grey hammer enamel', (.066, .076, .073), .34, crinkle=.42, wear=.42, coat=.22, dirt=.5)
    dark = paint('dark grey enamel', (.030, .036, .039), .36, crinkle=.3, wear=.5, coat=.12)
    rubber = plain('ribbed duct', (.026, .028, .030), .5, vary=.3)
    t = lambda o: mach(tip(o)); near = mach; c = C0

    # ---------- pedestal: one casting, wide at the floor, slim under the bed ----------
    e_ = c - .055                                                        # (the foot keeps clear of the desk's leg)
    near(box('plinth', e_ - .23, e_ + .23, 15.60, 16.36, F, F + .030, dark, bevel=.010, seg=3))
    prof = ((.030, .215, .350, 6, 0), (.075, .205, .335, 6, 0), (.105, .172, .285, 5, 0), (.18, .140, .225, 4.5, -.004), (.30, .116, .172, 4, -.010), (.45, .100, .136, 4, -.016), (.60, .093, .116, 4, -.018), (.72, .096, .118, 4, -.014),
            (.80, .112, .140, 4.5, -.006), (.855, .140, .185, 5, 0), (.905, .150, .205, 6, 0))
    near(loft('pedestal', [[(x, z, F + h) for x, z in ring(e_, 15.98 + dz, hw, hl, e)] for h, hw, hl, e, dz in prof], grey, angle=50))
    for a in (-1, 1):
        for z in (15.66, 16.30): near(rod('foot bolt', (e_ + a * .200, z, F + .028), (e_ + a * .200, z, F + .050), .014, steel, 6))
    near(box('pedestal hatch', e_ + .096, e_ + .1035, 15.905, 16.025, F + .42, F + .62, grey, bevel=.012, seg=3))
    for z in (15.918, 16.012):
        for h in (.435, .605): near(screw(e_ + .1035, z, F + h, steel, .0055, 'u'))
    near(rod('tilt pin', (c - .17, 15.98, F + .885), (c + .17, 15.98, F + .885), .020, steel, 24)); near(rod('tilt nut', (c + .165, 15.98, F + .885), (c + .190, 15.98, F + .885), .030, steel, 6))

    # ---------- the bed: a long tilted beam, a deep box under its back end ----------
    t(box('bed', c - .165, c + .125, 15.415, 16.60, 5.000, 5.060, grey, bevel=.010, seg=3))
    t(box('bed rail', c + .112, c + .132, 15.42, 16.59, 5.044, 5.068, steel, bevel=.004)); t(box('bed rail', c - .172, c - .150, 15.42, 16.59, 5.044, 5.068, steel, bevel=.004))
    t(box('bed box', c - .135, c + .150, 16.12, 16.52, 4.905, 5.002, grey, bevel=.012, seg=3))
    for z in (16.15, 16.49): t(screw(c + .150, z, 4.925, steel, .006, 'u')); t(screw(c + .150, z, 4.982, steel, .006, 'u'))
    t(rod('bed clamp', (c + .125, 15.86, 5.030), (c + .160, 15.86, 5.030), .010, steel, 14)); t(rod('bed clamp', (c + .154, 15.86, 5.085), (c + .154, 15.86, 4.965), .006, steel, 12))
    for h in (5.087, 4.963): t(lathe('clamp ball', c + .154, 15.86, [(0, h - .012), (.009, h - .008), (.012, h), (.009, h + .008), (0, h + .012)], dark, 16))

    # ---------- lamphouse ----------
    lc, y0, y1 = c - .02, 5.068, 5.600; my = (y0 + y1) / 2; Z0, Z1 = 15.900, 16.440
    t(box('skirt', lc - .172, lc + .186, Z0 - .010, Z1 + .010, y0, y0 + .080, grey, bevel=.010, seg=3))
    for i in range(10):                                                    # the row of air holes along the skirt
        z = Z0 + .045 + i * (Z1 - Z0 - .09) / 9
        t(rod('air hole rim', (lc + .184, z, y0 + .040), (lc + .1895, z, y0 + .040), .0145, steel, 24)); t(rod('air hole', (lc + .1885, z, y0 + .040), (lc + .1902, z, y0 + .040), .0098, M['dark'], 20))
    cy, hh = y0 + .080 + .215, .222                                        # the belly, between two end castings
    rows = [[(x, z, y) for x, y in ring(lc, cy, .205 * k, hh * k, 2.7)] for z, k in ((Z0 + .012, .985), (Z0 + .030, 1), (Z1 - .030, 1), (Z1 - .012, .985))]
    t(loft('belly', rows, grey, angle=50))
    for a, b in ((Z0 - .022, Z0 + .016), (Z1 - .016, Z1 + .022)):
        t(loft('end casting', [[(x, z, y) for x, y in ring(lc, cy, .216 * k, (hh + .012) * k, 3.4)] for z, k in ((a, .965), (a + .007, 1), (b - .007, 1), (b, .965))], grey, angle=50))
        for i in range(7):                                                 # bolts around the casting toward the operator
            q = -1.15 + i * .38; zf = b if b > 16.2 else a; x, y = lc + .190 * math.cos(q), cy + (hh - .014) * math.sin(q)
            t(rod('casting bolt', (x, zf - .002, y), (x, zf + (.007 if zf == b else -.007), y), .0075, steel, 6))
    seam = lambda q: (lc + .2062 * math.copysign(abs(math.cos(q)) ** (2 / 2.7), math.cos(q)), cy + (hh + .0012) * math.copysign(abs(math.sin(q)) ** (2 / 2.7), math.sin(q)))
    for q in (.98, -.86):                                                  # the door: two long seams, its hinge and its bar
        x, y = seam(q); t(rod('door seam', (x, Z0 + .020, y), (x, Z1 - .020, y), .0034, M['dark'], 10))
    x, y = seam(1.04)
    for i in range(3): z = Z0 + .09 + i * .18; t(rod('hinge', (x + .002, z - .035, y + .004), (x + .002, z + .035, y + .004), .0088, steel, 16))
    x, y = seam(-.60)
    t(rod('door bar', (x + .030, Z0 + .075, y), (x + .030, Z1 - .075, y), .0085, chrome, 20))
    for z in (Z0 + .095, Z1 - .095): t(rod('bar foot', (x - .004, z, y), (x + .030, z, y), .0070, chrome, 16))
    # inspection glass and badge
    x, y = seam(.02); t(rod('spy ring', (x - .004, 16.02, y), (x + .011, 16.02, y), .034, steel, 36)); t(rod('spy glass', (x + .010, 16.02, y), (x + .0118, 16.02, y), .023, amber, 30))
    x, y = seam(.10); t(box('badge', x - .003, x + .0052, 16.170, 16.330, y - .034, y + .034, chrome, bevel=.007, seg=3)); t(box('badge in', x + .003, x + .0060, 16.177, 16.323, y - .027, y + .027, dark, bevel=.004))
    b = label('badge name', ['DINK DONK'], .132, .040, pale, .0012); b.matrix_world = Matrix.Translation(P(x + .0064, 16.250, y)) @ Matrix.Rotation(H, 4, 'Z') @ Matrix.Rotation(H, 4, 'X') @ b.matrix_world; t(b)
    t(box('ridge', lc - .060, lc + .060, Z0 + .03, Z1 - .03, cy + hh - .012, cy + hh + .016, grey, bevel=.009, seg=3))
    # the cap at the back, with the carbon knobs
    t(loft('back cap', [[(x, z, y) for x, y in ring(lc, cy - .010, .150 * k, .165 * k, 4)] for z, k in ((Z1 + .018, 1), (Z1 + .110, .98), (Z1 + .150, .90), (Z1 + .168, .74))], dark, angle=60))
    for dx, dy in ((.05, .05), (.05, -.06), (-.05, -.005)):
        t(rod('carbon rod', (lc + dx, Z1 + .15, cy + dy), (lc + dx, Z1 + .205, cy + dy), .007, steel, 14)); t(rod('carbon knob', (lc + dx, Z1 + .200, cy + dy), (lc + dx, Z1 + .226, cy + dy), .021, dark, 24))
    t(rod('strike lever', (lc + .150, Z1 + .075, cy + .02), (lc + .186, Z1 + .075, cy + .02), .008, steel, 14)); t(rod('strike lever', (lc + .182, Z1 + .075, cy + .015), (lc + .196, Z1 + .095, cy + .100), .0055, steel, 14))
    t(lathe('lever ball', lc + .1965, Z1 + .0955, [(0, cy + .098), (.010, cy + .101), (.0135, cy + .110), (.010, cy + .119), (0, cy + .122)], M['redcap'], 18))
    # the snoot between lamp and head
    for a, b_, r1, r2, m in ((15.885, 15.850, .118, .104, dark), (15.850, 15.790, .092, .070, grey)): t(rod('snoot', (c, a, 5.45), (c, b_, 5.45), r1, m, 44, r2=r2))
    # flue: a turned drum on the ridge, then the ribbed duct into the ceiling
    u, v, h = tip(at=(lc, 16.075, cy + hh + .010))
    near(lathe('flue', u, v, [(0, h - .03), (.094, h - .03), (.094, h + .012), (.084, h + .018), (.084, h + .135), (.090, h + .139), (.090, h + .152), (.074, h + .164), (.066, h + .180), (.066, h + .235), (0, h + .235)], grey, 48))
    near(rod('duct clamp', (u, v, h + .196), (u, v, h + .210), .0800, steel, 40)); near(box('clamp screw', u + .074, u + .092, v - .012, v + .012, h + .194, h + .212, steel, bevel=.003))
    near(flex('duct', [(u, v, h + .19), (u, v + .02, h + .36), (u - .01, v + .14, 6.60), (u - .02, v + .34, 6.62), (u - .02, v + .50, 6.74), (u - .02, v + .53, TOP + .02)], .068, rubber))
    near(lathe('ceiling collar', u - .02, v + .53, [(.075, TOP - .001), (.118, TOP - .001), (.118, TOP - .012), (.090, TOP - .016), (.086, TOP - .055), (.075, TOP - .055)], steel, 44))
    # mains lead from the lamphouse down to the floor
    a = tip(at=(lc + .06, Z1 + .02, y0 + .03)); near(tube('mains lead', [a, (a[0] + .02, a[1] + .10, a[2] - .05), (a[0] + .02, a[1] + .15, a[2] - .30), (a[0] + .03, a[1] + .07, F + .38), (a[0] - .02, a[1] + .05, F + .030), (a[0] - .20, a[1] + .10, F + .012), (a[0] - .55, a[1] + .06, F + .012)], .0085, rubber, seg=12, res=16))

    # ---------- head ----------
    t(loft('head', [[(x, z, y) for z, y in ring(15.58, 5.452, hw, hy, 7)] for x, hw, hy in ((c - .185, .200, .320), (c - .172, .226, .345), (c - .012, .230, .350), (c, .226, .346))], grey, angle=50))
    t(box('sound head', c - .160, c + .098, 15.40, 15.79, 5.050, 5.128, grey, bevel=.016, seg=4)); f = c + .016
    t(box('film side', c - .004, f, 15.372, 15.788, 5.135, 5.775, dark, bevel=.010, seg=3))
    t(box('gate', f, f + .060, 15.554, 15.576, 5.33, 5.57, steel, bevel=.004)); t(box('gate shoe', f, f + .058, 15.498, 15.520, 5.35, 5.55, steel, bevel=.004))
    t(box('gate light', f + .010, f + .053, 15.519, 15.555, 5.405, 5.495, amber, bevel=0))
    for a, b in ((5.36, 5.40), (5.50, 5.54)): t(box('gate door', f + .058, f + .066, 15.50, 15.58, a, b, steel, bevel=.002))
    def sprocket(z, y, r):
        t(rod('sprocket', (f, z, y), (f + .052, z, y), r, steel, 32)); t(rod('sprocket hub', (f + .052, z, y), (f + .066, z, y), r * .45, chrome, 20))
        for i in range(16):
            a = i * math.pi / 8
            for u in (.010, .042): t(box('tooth', f + u - .0015, f + u + .0015, z + (r + .001) * math.cos(a) - .0016, z + (r + .001) * math.cos(a) + .0016, y + (r + .001) * math.sin(a) - .0016, y + (r + .001) * math.sin(a) + .0016, steel, bevel=0))
    sprocket(15.60, 5.705, .031); sprocket(15.56, 5.275, .024); sprocket(15.62, 5.165, .031)
    for z, y, r in ((15.655, 5.735, .013), (15.548, 5.735, .012), (15.675, 5.185, .013), (15.60, 5.235, .011), (15.46, 5.76, .015)): t(rod('roller', (f, z, y), (f + .050, z, y), r, chrome, 20))
    reels = (('Upper reel', c + .040, 6.17, 15.50, .36, .80), ('Lower reel', c - .020, 4.690, 15.440, .265, .52))
    u = f + .008; arc = lambda z, y, r, a, b, k=10: [(u, z + r * math.cos(a + (b - a) * i / k), y + r * math.sin(a + (b - a) * i / k)) for i in range(k + 1)]
    path = [(u, 15.232, 6.07), (u, 15.34, 5.90), (u, 15.442, 5.775)] + arc(15.46, 5.76, .016, math.pi, math.pi * 1.4, 4) + [(u, 15.53, 5.745)] + arc(15.60, 5.705, .0325, 2.2, -.5, 10)
    path += arc(15.572, 5.63, .046, .5, -1.0, 8) + [(u, 15.540, 5.565), (u, 15.539, 5.45), (u, 15.539, 5.34)] + arc(15.56, 5.275, .0255, 2.7, 4.6, 8) + arc(15.585, 5.225, .035, 3.6, 5.2, 6)
    path += arc(15.62, 5.165, .0325, 2.6, 5.3, 10) + [(u, 15.640, 5.10)]
    t(ribbon('film path', path, .035, film)); t(ribbon('film to the take-up', [(c - .0375, 15.655, 5.07), (c - .0375, 15.640, 4.95), (c - .0375, 15.612, 4.79)], .035, film))
    bm = bmesh.new(); left = 0                                              # the holes along both edges catch the light
    for a, b in zip(path, path[1:]):
        a, b = Vector((a[1], a[2])), Vector((b[1], b[2])); d = b - a; L = d.length; d /= L; q = left
        while q < L:
            p0, p1 = a + d * q, a + d * min(L, q + .0026)
            for s0 in (.0022, .0302):
                for off in (.0009, -.0009):
                    k = Vector((-d.y, d.x)) * off; vs = [bm.verts.new(P(u + s0 + w, e.x + k.x, e.y + k.y)) for e, w in ((p0, 0), (p0, .0026), (p1, .0026), (p1, 0))]; bm.faces.new(vs if off > 0 else vs[::-1])
            q += .0062
        left = q - L
    me = bpy.data.meshes.new('film holes'); bm.to_mesh(me); bm.free(); t(add('film holes', me, glow('film holes', (1, .50, .16), .55)))
    # the big round cover under the lens, with its boss and bolts
    z, y = 15.425, 5.205; side = Matrix.Translation(P(f, z, y)) @ Matrix.Rotation(H, 4, 'Y')
    t(place(lathe('round cover', 0, 0, [(0, 0), (.094, 0), (.096, .006), (.096, .026), (.090, .033), (.078, .034), (.074, .029), (.046, .029), (.042, .034), (.038, .046), (.026, .050), (0, .050)], grey, 60), side))
    for i in range(6): a = i * math.pi / 3 + .3; t(rod('cover bolt', (f + .030, z + .085 * math.cos(a), y + .085 * math.sin(a)), (f + .039, z + .085 * math.cos(a), y + .085 * math.sin(a)), .0065, steel, 6))
    t(rod('inching knob', (f + .048, z, y), (f + .064, z, y), .019, chrome, 30))
    for zz, yy, r in ((15.72, 5.50, .021), (15.72, 5.60, .017), (15.44, 5.41, .020)): t(rod('knob', (f, zz, yy), (f + .030, zz, yy), r, dark, 28)); t(rod('knob cap', (f + .030, zz, yy), (f + .034, zz, yy), r * .72, chrome, 28))
    t(rod('oil glass', (f, 15.745, 5.245), (f + .010, 15.745, 5.245), .020, steel, 28)); t(rod('oil', (f + .008, 15.745, 5.245), (f + .0112, 15.745, 5.245), .0145, film, 24))
    t(box('maker plate', f, f + .003, 15.665, 15.775, 5.36, 5.42, brass, bevel=.001, seg=1))
    b = label('maker', ['DINK DONK', 'PROJECTOR No. 2'], .100, .046, ink); b.matrix_world = Matrix.Translation(P(f + .0032, 15.720, 5.39)) @ Matrix.Rotation(H, 4, 'Z') @ Matrix.Rotation(H, 4, 'X') @ b.matrix_world; t(b)
    for zz in (15.385, 15.775):
        for yy in (5.15, 5.76): t(screw(f, zz, yy, steel, .0055, 'u'))
    # lens: black barrel, steel rings, two thumb screws, through the port
    for a, b, r, m in ((15.50, 15.40, .040, dark), (15.40, 15.335, .060, grey), (15.335, 15.325, .066, chrome), (15.325, 15.20, .060, dark), (15.20, 15.185, .068, steel), (15.185, 15.09, .063, dark), (15.09, 15.075, .071, steel)): t(rod('lens', (c + .02, a, 5.45), (c + .02, b, 5.45), r, m, 48))
    for i in range(36): a = i * math.pi / 18; t(rod('knurl', (c + .02 + .0605 * math.cos(a), 15.31, 5.45 + .0605 * math.sin(a)), (c + .02 + .0605 * math.cos(a), 15.275, 5.45 + .0605 * math.sin(a)), .0024, steel, 6))
    for a in (.5, 2.1): t(rod('thumb screw', (c + .02 + .058 * math.cos(a), 15.245, 5.45 + .058 * math.sin(a)), (c + .02 + .094 * math.cos(a), 15.245, 5.45 + .094 * math.sin(a)), .009, chrome, 14))

    # ---------- the star: a post on the head, three arms with rollers at their ends, the spool in front ----------
    t(rod('star post', (c - .050, 15.50, 5.78), (c - .050, 15.50, 6.17), .024, grey, 28)); t(lathe('star foot', c - .050, 15.50, [(0, 5.785), (.052, 5.785), (.052, 5.810), (.036, 5.832), (.026, 5.860), (0, 5.860)], grey, 36))
    t(rod('star hub', (c - .095, 15.50, 6.17), (c - .010, 15.50, 6.17), .046, grey, 36)); t(rod('spindle', (c - .06, 15.50, 6.17), (c + .110, 15.50, 6.17), .011, chrome, 18)); t(rod('spool nut', (c + .066, 15.50, 6.17), (c + .088, 15.50, 6.17), .022, chrome, 6))
    for i in range(3):
        a = H + i * 2 * math.pi / 3; e = (15.50 + .425 * math.cos(a), 6.17 + .425 * math.sin(a))
        t(rod('star arm', (c - .05, 15.50, 6.17), (c - .05, *e), .024, grey, 22, r2=.015)); t(rod('arm end', (c - .080, *e), (c + .046, *e), .027, dark, 26)); t(rod('arm cap', (c + .044, *e), (c + .054, *e), .017, chrome, 22))
    # take-up arm under the head
    t(box('take-up arm', c - .115, c - .080, 15.405, 15.475, 4.66, 5.06, grey, bevel=.012, seg=3)); t(rod('take-up spindle', (c - .11, 15.44, 4.69), (c + .022, 15.44, 4.69), .011, chrome, 18))
    for name, x, y, z, r, k in reels:
        x, z, y = tip(at=(x, z, y)); PIVOTS[name] = dict(x=x, y=y, z=z, ry=0, lean=0)
        for o in reel(name, r, .046, alu, film, k): o['atlas'] = 'reels'; o['part'] = name; place(o, frame(x, y, z))
