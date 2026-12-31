"""Station "ropes" on the right wall (z 17.95-19.35): the cue automation cabinet for the 15 timed events (WALLS.md, 31 Dec 2026).

A gray steel wall cabinet as booths had them: the door stands open (wiring diagram, service card and manual inside it), the left bay shows
supply, fuses, a cage of relay cards, plug-in relays and terminal strips between slotted ducts; the right bay carries the programmer: display,
a putty cue board with a lit button and a paper card per event (two groups) and its supply vent. Conduits run up into the room's trunking and
down into a wire trough. After: W-cp50 (card cage, numbered strip, diagram on the lid), SLSquare21 (cream panel, printed brackets), SLSquare22
(meters, small lit cue keys with labels), macarthur13 (black unit with a display), macarthur6 (wall box, silver conduit with clips).

Coordinates: the face of the wall, u right (page +z), v down from F + 1.42, h out of the wall."""
import bpy, bmesh, math, random
from mathutils import Matrix, Vector
from parts import *
from parts90 import Kit90, LABEL, TAPE
import kit

F, ZC, YC = 4.2, 18.65, 5.62
U0, U1, UD, V, D = -.300, .680, .159, .580, .200          # cabinet: left, right, divider, half height, depth
DW, OPEN = .445, math.radians(150)                        # door: width, how far it stands open
LOBBY = ['Black Hole', 'Mirrorball', 'Infinity Foyer', 'Glyph Cascade', 'PEPE vs. YEE', 'Restroom', 'Quickdraw', 'Aristortle', 'Marquee photo']
HALL = ['Aisle vendor', 'Popcorn run', 'Pass the popcorn', 'Beach ball', 'Ice creams', 'Phone Check']
# hand printing in single strokes on a grid 4 wide, 6 high (y up): x y pairs, strokes apart by a blank
PEN = {k: [[(int(q[i]), int(q[i + 1])) for i in range(0, len(q), 2)] for q in v.split()] for k, v in {
    'A': '002640 1333', 'B': '00063635330333423000', 'C': '4515040111 1141', 'D': '00062644422000', 'E': '46060040 0333', 'F': '460600 0333', 'G': '45260511204143', 'H': '0006 4046 0343', 'I': '2620', 'K': '0006 460340', 'L': '060040', 'M': '0006234640',
    'N': '00064046', 'O': '160401103041453616', 'P': '000636453303', 'R': '000636453303 2340', 'S': '463616050413334241301001', 'T': '0646 2620', 'U': '060110304146', 'V': '062046', 'W': '0610233046', 'X': '0046 0640', 'Y': '062346 2320',
    '0': '160402103042443616', '1': '152620', '2': '05163645440040', '3': '06462343413010', '4': '360242 3036', '5': '4606033342413000', '6': '3614021030424303', '7': '064610', '8': '13040516364544331302011030414233', '9': '4333130516364540', '-': '1333', '.': '2021'}.items()}
CUBE = ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))


class Pile:
    """Many small shapes on one face, joined per material: cheap in objects and triangles."""
    def __init__(self, f, back=False): self.f, self.back, self.solid, self.flat = f, back, {}, {}     # back: boxes keep the side that faces the wall
    def _bm(self, mat, bev=0): return self.solid.setdefault((mat.name, bev), (mat, bmesh.new()))[1]
    def hull(self, pts, faces, mat, bev=0):
        bm = self._bm(mat, bev); vs = [bm.verts.new(P(*p)) for p in pts]
        for f in faces: bm.faces.new([vs[i] for i in f])
    def box(self, u0, u1, v0, v1, h0, h1, mat, bev=0): self.hull([(u, v, h) for h in (h0, h1) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))], CUBE if self.back else CUBE[1:], mat, bev)
    def wedge(self, u0, u1, v0, v1, h, d, mat):              # a louver: flush at v0, d proud at v1
        self.hull([(u0, v0, h), (u1, v0, h), (u0, v1, h), (u1, v1, h), (u0, v1, h + d), (u1, v1, h + d)], ((0, 1, 5, 4), (2, 3, 5, 4), (0, 2, 4), (1, 3, 5), (0, 1, 3, 2)), mat)
    def pipe(self, pts, r, mat, n=8, res=3, bend=4, caps=(0, 1)):    # round bar through points with rounded corners; caps: which ends are closed
        ps = [P(*p) for p in pts]; path = [ps[0]]
        for a, b, c in zip(ps, ps[1:], ps[2:]):
            k = min(r * bend, (b - a).length * .48, (c - b).length * .48); s, e = b + (a - b).normalized() * k, b + (c - b).normalized() * k
            path += [s * (1 - t) ** 2 + b * 2 * t * (1 - t) + e * t * t for t in ((i / res for i in range(res + 1)) if res else (.5,))]
        self.sweep(path + [ps[-1]], r, mat, n, None, caps)
    def sweep(self, path, r, mat, n=8, rr=None, caps=(0, 1)):             # rr(i) = factor on the radius
        path = [p for i, p in enumerate(path) if not i or (p - path[i - 1]).length > 1e-5]; bm = self._bm(mat, 'smooth'); d = (path[1] - path[0]).normalized(); x = d.orthogonal().normalized(); rows = []
        for i, p in enumerate(path):
            e = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized(); x = d.rotation_difference(e) @ x; d = e; y = e.cross(x); q = r * (rr(i) if rr else 1)
            rows.append([bm.verts.new(p + (x * math.cos(a) + y * math.sin(a)) * q) for a in (2 * math.pi * j / n for j in range(n))])
        for a, b in zip(rows, rows[1:]):
            for j in range(n): bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j])).smooth = True
        for i in caps:
            for e in bm.faces.new(rows[-i]).edges: e.smooth = False
    def disc(self, u, v, r, h0, h1, mat, n=12): self.pipe([(u, v, h0), (u, v, h1)], r, mat, n, caps=(1,))
    def screw(self, u, v, h, r=.0042, cross=True):
        M = self.f.k.M; self.disc(u, v, r, h - .0002, h + r * .32, M['steel'], 8); a = (u * 37 + v * 91) % 3.1
        self.lines([((u - math.cos(q) * r * .62, v - math.sin(q) * r * .62), (u + math.cos(q) * r * .62, v + math.sin(q) * r * .62)) for q in ((a, a + 1.571) if cross else (a,))], r * .30, M['dark'], h + r * .32 + .0001)
    # flat things with a sure front: printing
    def _quad(self, q, h, mat): self.flat.setdefault(mat.name, (mat, []))[1].append([P(u, v, h) for u, v in q])
    def lines(self, segs, w, mat, h):
        for a, b in segs:
            a, b = Vector(a), Vector(b); d = (b - a).normalized() * w / 2; n = Vector((-d.y, d.x)); self._quad([a - d - n, b + d - n, b + d + n, a - d + n][::-1], h, mat)
    def patch(self, u0, u1, v0, v1, h, mat): self._quad([(u0, v1), (u1, v1), (u1, v0), (u0, v0)], h, mat)
    def ring(self, u, v, r, w, mat, h, n=14, a0=0, a1=2 * math.pi): p = [(u + r * math.cos(a0 + (a1 - a0) * i / n), v + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]; self.lines(list(zip(p, p[1:])), w, mat, h)
    def text(self, s, u, v, w, cap, mat, h, font=LABEL, res=None, align='CENTER', turn=0):
        """One line, capitals `cap` high, squeezed into w."""
        c = bpy.data.curves.new('t', 'FONT'); c.body = s; c.size = 1; c.font = bpy.data.fonts.load(font, check_existing=True); c.resolution_u = res or (2 if cap > .011 else 1); o = bpy.data.objects.new('t', c); me = bpy.data.meshes.new_from_object(o)
        if cap < .02: bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.028 if cap > .011 else .060); bm.to_mesh(me); bm.free()            # small print: fewer points
        q = [p.co.copy() for p in me.vertices]; x0, x1 = min(p.x for p in q), max(p.x for p in q); k = cap / .70; kx = min(k, w / (x1 - x0)); off = {'CENTER': (x0 + x1) / 2, 'LEFT': x0, 'RIGHT': x1}[align]; R = Matrix.Rotation(turn, 2); out = self.flat.setdefault(mat.name, (mat, []))[1]
        for f in me.polygons:
            pts = [R @ Vector(((q[i].x - off) * kx, q[i].y * k - cap / 2)) for i in f.vertices]; a = sum(p.x * r.y - r.x * p.y for p, r in zip(pts, pts[1:] + pts[:1])); out.append([Vector((u + p.x, -v + p.y, h)) for p in (pts if a > 0 else pts[::-1])])
        bpy.data.meshes.remove(me); bpy.data.objects.remove(o); bpy.data.curves.remove(c)
    def hand(self, s, u, v, w, cap, mat, h):                 # handwriting from u to the right, at most w wide
        k = min(cap / 6, w / (5.6 * len(s))); segs = []
        for i, c in enumerate(s.upper()):
            j = ((i * 37 + ord(c)) % 7 - 3) * .12
            for q in PEN.get(c, []): pts = [(u + (i * 5.6 + x + y * .18) * k, v + (3 - y + j) * cap / 6) for x, y in q]; segs += [(a, b) for a, b in zip(pts, pts[1:]) if a != b]
        self.lines(segs, cap * .10, mat, h)
    def tape(self, s, u, v, h, cap=.0105, w=None):           # blue embossed label tape
        M = self.f.k.M; w = w or .0118 * len(s) + .017; self.box(u - w / 2, u + w / 2, v - .0102, v + .0102, h, h + .0008, M['tape']); self.text(s, u, v, w - .013, cap, M['raised'], h + .0011, TAPE, 1)
    def done(self, name):
        for (_, bev), (mat, bm) in self.solid.items():
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
            if bev == 'smooth': me.materials.append(mat); o = bpy.data.objects.new(name, me); kit.COL.objects.link(o)
            else: o = add(name, me, mat, bevel=bev, seg=1, angle=50)
            self.f.fix(o)
        for mat, polys in self.flat.values():
            faces, n = [], 0
            for q in polys: faces.append(range(n, n + len(q))); n += len(q)
            me = bpy.data.meshes.new(name + ' print'); me.from_pydata([p for q in polys for p in q], [], faces); self.f.fix(add(name + ' print', me, mat))


def build(M):
    PIV = {}; k = Kit90(M, 'wall1', PIV); f = k.face(14.4, YC, ZC, 'right'); p = Pile(f); rnd = random.Random(90)
    cab = paint('cabinet gray enamel', (.125, .134, .132), .46, crinkle=.25, wear=.8, radius=.006, dirt=.5, grime=.8, metal=(.40, .36, .30), chip=.05)
    inner = paint('cabinet inside', (.235, .245, .235), .50, wear=.4, dirt=.45, grime=.5); zinc = metal('zinc plate', (.46, .47, .47), .46, (.36, .36, .35), .1, .16)
    duct = plain('gray wire duct', (.205, .215, .220), .55, vary=.2); paper = plain('diagram paper', (.66, .62, .50), .8, vary=.16); card = plain('cue card', (.70, .64, .50), .6, vary=.14)
    pcb = plain('green board', (.010, .070, .030), .35, coat=.3, vary=.35); smoke = plain('smoky relay cover', (.115, .100, .072), .16, coat=.6, vary=.25); copper = metal('copper', (.72, .33, .16), .34, (.40, .17, .08))
    cream = plain('white module', (.56, .55, .50), .42, vary=.14); kraft = plain('carton', (.32, .205, .105), .85, vary=.22); bake = plain('barrier strip', (.020, .017, .015), .42, coat=.2)
    wires = [plain('wire ' + n, c, .42, coat=.15, vary=.15) for n, c in dict(red=(.42, .020, .014), blue=(.020, .070, .32), yellow=(.60, .40, .025), white=(.60, .59, .54), black=(.012, .012, .013), orange=(.55, .16, .015), brown=(.13, .055, .022), violet=(.13, .045, .22)).items()]
    green = plain('wire green', (.018, .20, .050), .42, coat=.15); sky = plain('blue relay', (.030, .120, .30), .34, coat=.3); lit = glow('cabinet tube', (1, .93, .80), 2.4); redpen = plain('red pen', (.50, .02, .02), .7); pen = plain('blue pen', (.02, .04, .22), .7)
    slat = plain('louver gray', (.085, .092, .092), .42, vary=.35); silver = metal('galvanized conduit', (.50, .51, .51), .40, (.36, .36, .35), .08, .2); ink, steel, chrome, dark, plastic, alu = (M[n] for n in ('ink', 'steel', 'chrome', 'dark', 'plastic', 'alu'))
    wire = lambda pts, i, r=.0013: p.pipe(pts, r, wires[i % 8] if isinstance(i, int) else i, 4, 0, 5, ())

    # ---------- the cabinet ----------
    for a in ((U0, U1, -V, V, .002, .005), (U0, U1, -V, -V + .003, .002, D), (U0, U1, V - .003, V, .002, D), (U0, U0 + .003, -V, V, .002, D), (U1 - .003, U1, -V, V, .002, D), (UD - .0015, UD + .0015, -V + .003, V - .003, .005, D - .003)): p.box(*a, cab, .0010)
    for a in ((U0, U1, -V, -V + .016), (U0, U1, V - .016, V), (U0, U0 + .014, -V, V), (U1 - .010, U1, -V, V), (UD - .011, UD + .011, -V, V)): p.box(*a, D - .003, D, cab, .0010)
    a, b = U0 + .014, UD - .011                                           # rubber lip around the door's opening
    for e in ((a, a + .0025, -V + .016, V - .016), (b - .0025, b, -V + .016, V - .016), (a, b, -V + .016, -V + .0185), (a, b, V - .0185, V - .016)): p.box(*e, D - .003, D + .005, plastic)
    p.box(U0 + .003, U0 + .0045, -V + .003, V - .003, .005, D - .003, inner); p.box(U0 + .003, UD - .0015, -V + .003, V - .003, .005, .0062, inner)
    for u in (U0 + .05, U1 - .05):                                        # wall lugs
        for s in (-1, 1): p.box(u - .016, u + .016, *sorted((s * V, s * (V + .032))), .002, .006, cab, .0010); p.screw(u, s * (V + .019), .006, .0075)
    BU0, BU1, G = U0 + .016, UD - .013, .0145                             # the left bay: a zinc mounting plate
    p.box(BU0, BU1, -.560, .560, .012, G, zinc, .0008)
    for u in (BU0 + .009, BU1 - .009):
        for v in (-.550, .550): p.screw(u, v, G, .0052)
    # work light at the top
    p.box(BU0 + .045, BU1 - .045, -V + .003, -V + .015, .115, .165, cream, .002); p.pipe([(BU0 + .070, -V + .0215, .140), (BU1 - .070, -V + .0215, .140)], .0068, lit, 10)
    for s in (BU0 + .060, BU1 - .070): p.box(s, s + .010, -V + .015, -V + .031, .131, .149, cream, .001)
    # supply: transformer, capacitors, fuse block
    a, v = BU0 + .058, -.483
    p.box(a - .040, a + .040, v - .033, v + .033, G, G + .050, M['gun'], .0015); p.box(a - .024, a + .024, v - .044, v + .044, G + .010, G + .058, M['masking'], .004); p.box(a - .046, a + .046, v + .029, v + .034, G, G + .004, steel)
    for i in range(5): p.lines([((a - .0400, v - .026 + i * .013), (a - .0245, v - .026 + i * .013)), ((a + .0245, v - .026 + i * .013), (a + .0400, v - .026 + i * .013))], .0008, dark, G + .0502)
    p.text('24 V 6 A', a, v, .040, .0050, ink, G + .0583); p.text('T1', a, v + .013, .02, .0050, ink, G + .0583)
    for i, u in enumerate((a + .068, a + .100)):
        p.disc(u, v + .004, .0135, G, G + .066, sky, 14); p.disc(u, v + .004, .0118, G + .066, G + .0668, plastic, 14); p.disc(u, v + .004, .0146, G + .016, G + .024, steel, 14)
        for s in (-.005, .005): p.disc(u + s, v + .004, .0022, G + .0668, G + .072, chrome, 6)
        p.text('C%d' % (i + 1), u, v - .021, .02, .0050, ink, G + .0002)
    fu0 = a + .130; p.box(fu0, BU1 - .008, v - .036, v + .036, G, G + .012, cream, .0015); p.text('F1        F5       F10', (fu0 + BU1 - .008) / 2, v + .0300, .125, .0048, ink, G + .0122); fuses = 10; pitch = (BU1 - .008 - fu0 - .008) / fuses
    for i in range(fuses):
        u = fu0 + .004 + (i + .5) * pitch
        for s in (-1, 1): p.box(u - .0045, u + .0045, v + s * .0165 - .004, v + s * .0165 + .004, G + .012, G + .0165, M['brass']); p.pipe([(u, v + s * .0115, G + .0205), (u, v + s * .0215, G + .0205)], .0042, chrome, 6)
        p.pipe([(u, v - .0115, G + .0205), (u, v + .0115, G + .0205)], .0036, card if i != 6 else smoke, 6, caps=())
        wire([(u, v - .024, G + .015), (u, v - .044, G + .022), (u, -.545, G + .010)], (i * 3) % 8)
    # slotted ducts: dark teeth on both long sides, a lid
    def ductwork(u0, u1, v0, v1):
        w = u1 - u0 > v1 - v0; e = .0010; p.box(u0, u1, v0, v1, G, G + .042, duct, .0008); n = int(max(u1 - u0, v1 - v0) / .0125)
        if w:
            for i in range(n):
                for y, s in ((v0 - .0002, -1), (v1 + .0002, 1)): x = u0 + (u1 - u0) * (i + .5) / n; p.flat.setdefault(dark.name, (dark, []))[1].append([P(x + e_, y, h_) for e_, h_ in ((-.0026, G + .006), (.0026, G + .006), (.0026, G + .036), (-.0026, G + .036))][::s])
        p.box(*((u0, u1, v0 - e, v1 + e) if w else (u0 - e, u1 + e, v0, v1)), G + .039, G + .0445, duct, .0008)
    L0, L1 = BU0 + .006, BU0 + .034; ductwork(L0, L1, -.150, .545)
    for v0 in (-.150, .078, .196, .314): ductwork(L1 + .002, BU1 - .006, v0, v0 + .026)
    # card cage: numbered strip, 13 cards, some with a white front, one gold can, one red supply
    c0, c1 = BU0 + .006, BU1 - .006; t0, t1 = -.424, -.166
    for v0, v1 in ((t0 + .018, t0 + .024), (t1 - .010, t1 - .004)): p.box(c0, c1, v0, v1, G, .148, alu, .0008)
    for u in (c0, c1 - .003): p.box(u, u + .003, t0, t1, G, .150, alu, .0008)
    p.box(c0 - .003, c1 + .003, t0 - .002, t0 + .020, .148, .152, cream, .0008); p.box(c0 - .003, c1 + .003, t1 - .012, t1 + .004, .148, .152, alu, .0008); p.box(c0 + .003, c1 - .003, t0 + .024, t1 - .010, G, G + .004, pcb)
    for u in (c0 + .004, c1 - .004): p.screw(u, t1 - .004, .152, .0036)
    n = 13; pit = (c1 - c0 - .010) / n; lo, hi = t0 + .026, t1 - .012; mid = (lo + hi) / 2
    for i in range(n):
        u = c0 + .005 + (i + .5) * pit; p.text(('PWR', 'CLK', *('K%d' % j for j in range(1, 11)), 'OUT')[i], u, t0 + .009, pit * .76, .0062, ink, .1522); kind = 'gwwbbwbbwbbwr'[i]
        p.box(u - .0008, u + .0008, lo, hi, G + .004, .138, pcb)
        if kind == 'g': p.box(u + .001, u + .0125, lo + .016, hi - .016, .030, .136, M['brass'], .0012)
        elif kind == 'r':
            p.box(u - .012, u + .0125, lo, hi, .138, .141, M['red'], .0008); p.text('SUPPLY', u, mid - .072, .020, .0040, M['print'], .1412); p.screw(u, mid + .088, .141, .0032); p.screw(u, mid - .096, .141, .0032)
            for q in (-.030, .012, .050): p.disc(u, mid + q, .0062, .141, .1425, steel, 12); p.disc(u, mid + q, .0044, .1425, .1427, dark, 10)
        elif kind == 'w':
            p.box(u - .0095, u + .0095, lo + .012, hi - .012, .138, .1405, cream, .0008)
            for s in (-1, 1): p.disc(u - .004, mid + s * .082, .0019, .1405, .1415, chrome, 5); p.disc(u + .004, mid + s * .082, .0019, .1405, .1415, chrome, 6)
            i % 6 == 1 or p.text('DD-%d' % (40 + i), u, mid + .010, .088, .0075, ink, .1407, turn=math.pi / 2); p.hand('CDEFGHIJKLM'[i % 11], u - .0035, mid - .060, .008, .0095, pen, .1407)
        else:
            for j in range(4):
                q = lo + .020 + j * .044; p.box(u + .001, u + .0135, q, q + .032, .070, .128, (sky, cream, M['yellow'], sky)[(i + j) % 4], .0009); p.box(u + .0025, u + .0120, q + .006, q + .011, .128, .1284, dark); p.patch(u + .0052, u + .0092, q + .022, q + .026, .1284, (M['redcap'], M['greencap'])[(i * j) % 2])
        if kind in 'bg':
            for q in (lo + .002, hi - .013): p.box(u - .0030, u + .0055, q, q + .011, .130, .1445, M['key'] if i % 3 else M['redcap'], .0008)
    # plug-in relays, two rows of seven; one is out
    ru0, ru1 = L1 + .006, BU1 - .006; rp = (ru1 - ru0) / 7; no = 0
    for v in (-.081, .031):
        p.box(ru0, ru1, v - .0175, v + .0175, G, G + .005, steel)
        for i in range(7):
            u = ru0 + (i + .5) * rp; no += 1; w = rp * .43; e = w * .84; p.box(u - w, u + w, v - .038, v + .038, G + .005, G + .018, bake, .0010)
            if no == 11:
                for x in (-.007, 0, .007):
                    for y in (-.010, .004, .012): p.box(u + x - .0009, u + x + .0009, v + y - .003, v + y + .003, G + .018, G + .0182, M['brass'])
            else:
                p.box(u - e, u + e, v - .0225, v + .0225, G + .018, G + .066, smoke, .0016); p.patch(u - w * .55, u + w * .55, v - .002, v + .0145, G + .0663, copper); p.lines([((u - w * .5, v + y), (u + w * .5, v + y)) for y in (.0005, .0035, .0065, .0095, .0125)], .0006, dark, G + .0665)
                p.lines([((u + x, v - .0165), (u + x, v - .006)) for x in (-.0062, -.0021, .0021, .0062)], .0016, chrome, G + .0664); p.lines([((u - e + .003, v + .0190), (u + e - .003, v + .0190))], .0030, cream, G + .0664)
            for s in (-1, 1):
                p.lines([((u + x - .0025, v + s * .0305), (u + x + .0025, v + s * .0305)) for x in (-.0085, 0, .0085)], .0050, chrome, G + .0182); p.lines([((u + x - .0022, v + s * .0305 - .0008), (u + x + .0022, v + s * .0305 + .0008)) for x in (-.0085, 0, .0085)], .0008, dark, G + .0184)
                for x in (-.0085, .0085): wire([(u + x, v + s * .0315, G + .021), (u + x, v + s * .039, G + .026), (u + x * 1.1, v + s * .047, G + .020)], rnd.randrange(8))
    # barrier strips
    tn = 18; tp = (ru1 - ru0 - .006) / tn
    for r_, v in enumerate((.150, .268)):
        p.box(ru0, ru1, v - .0190, v + .0190, G, G + .010, bake, .0010); p.box(ru0, ru1, v - .0032, v + .0032, G + .010, G + .0165, cream)
        for i in range(tn + 1): u = ru0 + .003 + i * tp; p.lines([((u, v - .0032), (u, v + .0032))], .0016, bake, G + .0166)
        for i in range(tn):
            u = ru0 + .003 + (i + .5) * tp
            if i % 3 == 0: p.text(str(i + 1 + r_ * tn), u, v, tp * .9, .0046, ink, G + .0167)
            for s in (-1, 1):
                p.lines([((u - .0033, v + s * .0108), (u + .0033, v + s * .0108))], .0066, chrome, G + .0104); p.lines([((u - .0026, v + s * .0108 - .0008), (u + .0026, v + s * .0108 + .0008))], .0010, dark, G + .0106)
                if rnd.random() < .84: wire([(u, v + s * .0135, G + .0125), (u, v + s * .0220, G + .018), (u + rnd.uniform(-.001, .001), v + s * .0300, G + .018)], rnd.randrange(8))
    # bottom: two contactors, ground bar, the looms going down through the floor of the cabinet
    for i, u in enumerate((ru0 + .037, ru0 + .110)):
        v = .420; p.box(u - .032, u + .032, v - .044, v + .044, G, G + .038, bake, .0015); p.box(u - .024, u + .024, v - .024, v + .024, G + .038, G + .060, cream, .0018); p.box(u - .009, u + .009, v - .006, v + .006, G + .060, G + .064, M['pcdark'], .0008); p.text('MC%d' % (i + 1), u, v + .0155, .03, .0055, ink, G + .0602)
        for s in (-1, 1):
            for j in range(3):
                x = u + (j - 1) * .019; p.disc(x, v + s * .034, .0046, G + .038, G + .0400, steel, 8); p.lines([((x - .003, v + s * .034), (x + .003, v + s * .034))], .0010, dark, G + .0402)
                wire([(x, v + s * .040, G + .040), (x, v + s * .052, G + .036), (x + (.002, -.001, .001)[j], v - .0795, G + .022) if s < 0 else (ru0 + .045 + i * .050 + (j - 1) * .0046, .548, .0470), (ru0 + .045 + i * .050 + (j - 1) * .0046, V - .003, .0470)], (4, 0, 3)[j], .0021)
    gu = ru0 + .162; p.box(gu, BU1 - .010, .384, .396, G + .006, G + .012, M['brass'], .0008); p.text('GROUND', (gu + BU1 - .010) / 2, .374, .05, .0050, ink, G + .0002)
    for x in (gu + .004, BU1 - .014): p.box(x - .003, x + .003, .386, .394, G, G + .006, cream)
    for i in range(8): x = gu + .012 + i * (BU1 - .022 - gu) / 7.8; y = gu + .050 + (i % 4) * .0036; z = G + .014 + (i // 4) * .0036; p.screw(x, .390, G + .012, .0034, cross=False); wire([(x, .394, G + .013), (x, .408, G + .020), (x + (4 - i) * .0022, .470, G + .016), (y, .530, z), (y, V - .003, z)], green, .0016)
    hx = (L0 + L1) / 2; p.patch(hx - .010, hx + .010, .492, .512, G + .0447, dark); rx = BU1 - .024
    for way, m, step in (([(ru0 + .045, V - .003, .058), (ru0 + .045, .522, .068), (hx + .004, .502, .078), (hx, .502, .058)], 0, 1), ([(ru0 + .095, V - .003, .058), (ru0 + .095, .520, .070), (rx, .490, .100), (rx, .150, .102), (rx + .003, -.080, .100), (rx, -.166, .084)], 3, 2)):       # laced looms: to the duct, and up in front of everything to the cage
        for j in range(7): q = 2 * math.pi * j / 6; e = 0 if j == 6 else .0042; p.pipe([(u + e * math.cos(q), v + (e * math.sin(q) if n in (1, 2) else 0), h + e * math.sin(q)) for n, (u, v, h) in enumerate(way)], .0022, wires[(j + m) % 8], 4, 2, 9, ())
        p.pipe([(way[0][0], V - .012, .058), (way[0][0], V - .003, .058)], .0165, steel, 8, caps=(1,))
    for v in (.43, .36, .29, .22, .15, .08, .01, -.06): p.pipe([(rx + (.0015 if v < 0 else 0), v - .0016, .1015), (rx + (.0015 if v < 0 else 0), v + .0016, .1015)], .0074, cream, 7, caps=())
    # the loom to the programmer: from under the cage across the divider
    for j in range(8):
        q = 2 * math.pi * j / 7; e = 0 if j == 7 else .0050; y, z = e * math.cos(q), e * math.sin(q); p.pipe([(BU1 - .052 + y, -.1610, .080 + z), (BU1 - .052 + y, -.138 + y, .0675 + z), (UD - .002, -.138 + y, .0675 + z)], .0022, wires[j], 4, 1, 4, ())
    p.box(UD - .0040, UD - .0015, -.154, -.122, .0515, .0835, plastic, .0010)

    # ---------- the door, standing open ----------
    ca, sa = -math.cos(OPEN), math.sin(OPEN); at = lambda w, h=0: (U0 - w * ca + h * sa, D + w * sa + h * ca)                                    # w from the hinge, h out of its inner side -> u, h of the wall
    g = k.face(14.4 - D, YC, ZC + U0, -math.pi / 2 + math.pi - OPEN); q = Pile(g, True); a, b, T = -DW, -.006, .018; y0, y1 = -V + .003, V - .003
    q.box(a, b, y0, y1, -T, -T + .0016, cab, .0006)
    for e in ((a, a + .0016, y0, y1), (b - .0016, b, y0, y1), (a, b, y0, y0 + .0016), (a, b, y1 - .0016, y1)): q.box(*e, -T, 0, cab, .0006)
    for e in ((a, a + .012, y0, y1), (b - .012, b, y0, y1), (a, b, y0, y0 + .012), (a, b, y1 - .012, y1)): q.box(*e, -.0014, 0, cab, .0006)
    H0 = -T + .0020; q.box(a + .0145, b - .0145, y0 + .015, y1 - .015, H0 - .0006, H0, inner)
    for e in ((a + .018, a + .023, y0 + .018, y1 - .018), (b - .023, b - .018, y0 + .018, y1 - .018), (a + .018, b - .018, y0 + .018, y0 + .023), (a + .018, b - .018, y1 - .023, y1 - .018)): q.box(*e, H0, H0 + .0060, plastic, .0012)
    for v in (-.44, 0, .44):                                                # hinges
        p.pipe([(U0 - .0045, v - .034, D + .0055), (U0 - .0045, v + .034, D + .0055)], .0052, steel, 8); p.pipe([(U0 - .0045, v - .0370, D + .0055), (U0 - .0045, v + .0370, D + .0055)], .0032, chrome, 6); p.box(U0 - .0012, U0 + .0004, v - .030, v + .030, D - .030, D + .001, steel); q.box(b - .034, b - .001, v - .030, v + .030, -T - .0014, -T, steel, .0004)
    # quarter-turn latch on the free edge, handle and plate outside
    q.box(a + .024, a + .062, .020, .070, H0, H0 + .0070, steel, .0015); q.disc(a + .042, .045, .0090, H0 + .007, H0 + .0190, chrome, 6); q.box(a - .004, a + .050, .0395, .0505, H0 + .0190, H0 + .0220, steel, .0008)
    q.disc(a + .042, .045, .019, -T - .004, -T, chrome, 20); q.box(a + .035, a + .049, -.005, .058, -T - .020, -T - .010, chrome, .003); q.disc(a + .042, .045, .007, -T - .011, -T - .003, chrome, 10); q.box(a + .12, b - .12, -.40, -.33, -T - .0014, -T, alu, .0004)
    # copper braid from the door to the cabinet
    q.disc(b - .040, .505, .0055, H0, H0 + .011, steel, 6); (u1, h1), (u2, h2) = at(-(b - .040), H0 + .010), at(-(b - .040), H0 + .030)
    p.pipe([(u1, .505, h1), (u2, .507, h2), (U0 + .040, .530, D + .030), (U0 + .046, .534, D - .040), (U0 + .036, .510, .080), (U0 + .036, .4985, .062)], .0030, copper, 6, 4, 14); p.disc(U0 + .036, .4985, .0070, G + .0445, .066, steel, 6)
    # wiring diagram, taped
    PU0, PU1, PV0, PV1 = a + .050, b - .044, -.505, -.020; h = H0 + .0006; z = h + .0002; pw = PU1 - PU0; q.box(PU0, PU1, PV0, PV1, H0, h, paper)
    for u, v, t in ((PU0, PV0, .7), (PU1, PV0, -.75), (PU0, PV1, -.8), (PU1, PV1, .72)):
        c_, s_ = math.cos(t), math.sin(t); w, d = .024, .0095; q._quad([(u + x * c_ - y * s_, v - (x * s_ + y * c_)) for x, y in ((-w, -d), (w, -d), (w, d), (-w, d))], h + .0005, M['masking'])
    e0, e1, f0, f1 = PU0 + .008, PU1 - .008, PV0 + .008, PV1 - .008; q.lines([((e0, f0), (e1, f0)), ((e1, f0), (e1, f1)), ((e1, f1), (e0, f1)), ((e0, f1), (e0, f0)), ((e0, PV1 - .050), (e1, PV1 - .050)), ((PU0 + pw * .64, PV1 - .050), (PU0 + pw * .64, f1))], .0009, ink, z)
    q.text('CUE AUTOMATION', PU0 + .020, PV1 - .036, pw * .54, .0088, ink, z, align='LEFT'); q.text('WIRING  2 / 5', PU0 + .020, PV1 - .019, pw * .54, .0052, ink, z, align='LEFT'); q.text('DD-1690', PU0 + pw * .80, PV1 - .036, pw * .27, .0088, ink, z); q.text('REV C  3-94', PU0 + pw * .80, PV1 - .019, pw * .27, .0052, ink, z)
    rl, rr = PU0 + .036, PU1 - .030; r0, rs = PV0 + .040, .0225; seg = [((rl, r0 - .012), (rl, r0 + 16.4 * rs)), ((rr, r0 - .012), (rr, r0 + 16.4 * rs))]; q.text('L1', rl, r0 - .020, .02, .0055, ink, z); q.text('24 V', rr, r0 - .020, .03, .0055, ink, z)
    for i in range(17):
        y = r0 + i * rs; x1, x2, xc = rl + .055 + (i % 3) * .020, rl + .150 + (i * 7 % 4) * .012, rr - .042
        seg += [((rl, y), (x1 - .004, y)), ((x1 - .004, y - .0055), (x1 - .004, y + .0055)), ((x1 + .004, y - .0055), (x1 + .004, y + .0055)), ((x1 + .004, y), (x2 - .004, y)), ((x2 - .004, y - .0055), (x2 - .004, y + .0055)), ((x2 + .004, y - .0055), (x2 + .004, y + .0055)), ((x2 + .004, y), (xc - .0075, y)), ((xc + .0075, y), (rr, y))]
        if i % 4 == 1: seg.append(((x2 - .007, y + .0065), (x2 + .007, y - .0065)))
        if i % 3 == 0 and i < 15: seg.append(((x1 + .022, y), (x1 + .022, y + rs))); q.ring(x1 + .022, y, .0010, .0016, ink, z, 6)
        q.ring(xc, y, .0075, .0009, ink, z, 9); q.text('K%d' % (i + 1), xc, y, .011, .0040, ink, z, res=1); q.text('L%d' % (i + 1) if i < 9 else 'A%d' % (i - 8) if i < 15 else 'R%d' % (i - 14), rl - .013, y, .016, .0052, ink, z)
    q.lines(seg, .0008, ink, z); q.ring(rl + .170, r0 + 6 * rs, .017, .0012, redpen, h + .0004, 18, .3, 6.9); q.hand('moved to K12', rl + .192, r0 + 6 * rs - .0115, .07, .0075, redpen, h + .0004)
    # service card, warning plate, pocket with the manual
    s0, s1, v0, v1 = a + .076, a + .231, .095, .235; q.box(s0, s1, v0, v1, H0, H0 + .0005, card); h = H0 + .0007; q.text('SERVICE', (s0 + s1) / 2, v0 + .014, .10, .0080, ink, h); q.lines([((s0 + .008, v0 + .026 + i * .0165), (s1 - .008, v0 + .026 + i * .0165)) for i in range(7)] + [((s0 + .052, v0 + .026), (s0 + .052, v1 - .015))], .0005, ink, h)
    for i, (d_, t) in enumerate((('6-2-95', 'new F7'), ('11-14-95', 'cleaned K1-K9'), ('3-8-96', 'K11 bad'), ('12-20-96', 'L7 sticks'), ('8-5-97', 'fixed again'))): q.hand(d_, s0 + .010, v0 + .035 + i * .0165, .040, .0075, pen, h); q.hand(t, s0 + .056, v0 + .035 + i * .0165, .092, .0075, pen, h)
    for u in (s0 + .012, s1 - .012): q.box(u - .010, u + .010, v0 - .009, v0 + .009, H0 + .0005, H0 + .0009, M['masking'])
    w0, w1 = b - .188, b - .042; wm = (w0 + w1) / 2; q.box(w0, w1, .105, .200, H0, H0 + .0008, M['yellow'], .0002); q.patch(w0 + .005, w1 - .005, .110, .138, H0 + .0010, dark); q.text('DANGER', wm, .124, .11, .0160, M['yellow'], H0 + .0012)
    for s, v, e in (('115 VOLTS INSIDE', .155, .0085), ('SWITCH OFF FIRST', .180, .0085)): q.text(s, wm, v, .125, e, ink, H0 + .0010)
    q0, q1 = a + .060, b - .060; q.box(q0, q1, .360, .510, H0 + .030, H0 + .0320, cab, .0006); q.box(q0, q1, .506, .510, H0, H0 + .032, cab)
    for u in (q0, q1 - .002): q.hull([(u + e, v, h_) for e in (0, .002) for v, h_ in ((.330, H0), (.510, H0), (.510, H0 + .032), (.360, H0 + .032))], CUBE, cab)
    q.box(q0 + .015, q0 + .205, .275, .505, H0 + .004, H0 + .016, M['blue'], .0015); q.patch(q0 + .030, q0 + .190, .285, .322, H0 + .0162, card); q.text('OPERATION MANUAL', q0 + .110, .298, .145, .0085, ink, H0 + .0164); q.text('DD-1690', q0 + .110, .313, .145, .0058, ink, H0 + .0164); q.box(q0 + .165, q1 - .015, .300, .505, H0 + .019, H0 + .024, paper, .0010)
    q.tape('SPARE FUSES', (q0 + q1) / 2, .435, H0 + .032)

    # ---------- the programmer (right bay) ----------
    R0, R1, RC = UD + .013, U1 - .012, (UD + U1 + .001) / 2; corners = lambda v0, v1, t: [p.screw(u, v, t, .0050) for u in (R0 + .010, R1 - .010) for v in (v0, v1)]
    t = f.panel(R0, R1, -.562, -.372, M['black'], .0030, h=D, screws=False); corners(-.551, -.383, t); f.text('display events', RC, -.450, .400, .064, 24, 2, 'amber'); z = t + .0002
    p.text('DINK DONK', R0 + .026, -.529, .14, .0125, M['print'], z, align='LEFT'); p.text('CUE AUTOMATION', R0 + .026, -.5095, .14, .0085, M['print'], z, align='LEFT'); p.text('16 CUES', R1 - .026, -.529, .16, .0085, M['print'], z, align='RIGHT'); p.text('MODEL DD-1690', R1 - .026, -.5125, .16, .0085, M['print'], z, align='RIGHT')
    p.lines([((R0 + .026, -.4975), (R1 - .026, -.4975))], .0010, M['print'], z); p.text('CUE STATUS', RC, -.393, .1, .0080, M['print'], z)
    # the cue board
    t = f.panel(R0, R1, -.366, .312, M['beige'], .0030, h=D, screws=False); corners(-.355, .301, t); z = t + .0002; cw = (R1 - R0) / 2
    def lamp_key(name, u, v, s=.0262):                                     # Kit90's lens, its frame in one piece instead of four bars (a third of the triangles)
        was = set(kit.COL.objects); f.lens(name, u, v, s)
        for o in set(kit.COL.objects) - was:
            if o.name.startswith('bezel'): bpy.data.objects.remove(o)
        sq = lambda e, h: [(u - e, v - e, h), (u + e, v - e, h), (u + e, v + e, h), (u - e, v + e, h)]; e, b = s / 2, s / 2 + .0050
        p.hull(sq(b, t) + sq(b, t + .0065) + sq(e, t + .0065) + sq(e, t), [(i + n, (i + 1) % 4 + n, (i + 1) % 4 + n + 4, i + n + 4) for n in (0, 4, 8) for i in range(4)], plastic, .0011)
    def group(col, title, letter, names, rnd_name):
        x = R0 + col * cw + (.030, .026)[col]; c0, c1 = x + .024, x + .024 + (.182, .176)[col]; p.tape(title, (x - .018 + c1) / 2, -.336, t, .0128, .176)
        for i, nm in enumerate(names):
            v = -.284 + i * .0520; lamp_key('Event: ' + nm, x, v); p.box(c0, c1, v - .0205, v + .0205, t, t + .0016, alu, .0005); p.box(c0 + .0035, c1 - .0035, v - .0177, v + .0177, t + .0016, t + .0021, card)
            p.text(letter + str(i + 1), c0 + .0070, v, .014, .0070, M['redcap'], t + .0023, align='LEFT'); p.text(nm.upper(), c0 + .0235, v, c1 - c0 - .031, .0165, ink, t + .0023, align='LEFT')
        v = .240; f.button(rnd_name, x + .008, v, .0170, M['yellow'], .0130); p.tape('RANDOM', x + .112, v - .009, t, .0128, .124); p.text('ANY ' + title + ' CUE', x + .112, v + .015, .124, .0090, ink, z)
        e0, e1, eb = x - .023, c1 + .003, .281; p.lines([((e0, .206), (e0, eb)), ((e0, eb), (e1, eb)), ((e1, eb), (e1, .206))], .0012, ink, z)     # printed bracket, as on the real panels
    group(0, 'LOBBY', 'L', LOBBY, 'Random event: lobby'); group(1, 'AUDITORIUM', 'A', HALL, 'Random event: auditorium'); p.lines([((R0 + cw - .0015, -.352), (R0 + cw - .0015, .296))], .0012, ink, z)
    # a moving coil meter where the hall has no more cues: 24 V on the cue bus
    mu, v, w, hh = R0 + cw + .115, .098, .062, .047; p.box(mu - w, mu + w, v - hh, v + hh, t, t + .010, plastic, .0030); p.patch(mu - w + .006, mu + w - .006, v - hh + .006, v + hh - .022, t + .0102, card); z = t + .0104; py = v + .040; span = .72
    arc = lambda x, r: (mu + r * math.sin(x), py - r * math.cos(x)); p.lines([(arc(-span + span * i / 8, .060), arc(-span + span * (i + 1) / 8, .060)) for i in range(16)], .0009, ink, z); p.lines([(arc(-span + span * i / 10, .060), arc(-span + span * i / 10, .0660 if i % 5 == 0 else .0632)) for i in range(21)], .0007, ink, z)
    p.lines([(arc(.12 + .04 * i, .0572), arc(.16 + .04 * i, .0572)) for i in range(6)], .0030, M['greencap'], z)
    for i, s in enumerate(('0', '10', '20', '30', '40')): p.text(s, *arc(-span + span * i / 2, .0715), .012, .0050, ink, z, res=1)
    p.text('V DC', mu - .030, v + .017, .03, .0060, ink, z); p.lines([(arc(.17, .021), arc(.17, .0615))], .0011, M['redcap'], z + .0002); p.box(mu - w + .003, mu + w - .003, v + hh - .022, v + hh - .003, t + .0095, t + .0120, plastic, .0010); p.disc(mu, v + hh - .0125, .0036, t + .0120, t + .0130, steel, 8); p.text('CUE BUS', mu, v + hh + .0125, .06, .0085, ink, t + .0002)
    # its foot: louvers, maker's plate, a note
    t = f.panel(R0, R1, .318, .562, M['gun'], .0030, h=D, screws=False); corners(.329, .551, t)
    for c in range(3):
        for i in range(7): x = R0 + .040 + c * .150; v = .368 + i * .0175; p.patch(x, x + .125, v + .0055, v + .0105, t + .0002, dark); p.wedge(x, x + .125, v - .005, v + .0055, t, .0060, slat)
    p.box(R1 - .180, R1 - .030, .500, .546, t, t + .0008, alu)
    for s, v, c in (('DINK DONK', .510, .0060), ('SERIAL 0412', .523, .0050), ('115 V  60 HZ  3 A', .535, .0050)): p.text(s, R1 - .105, v, .135, c, ink, t + .0010)
    p.box(R0 + .034, R0 + .222, .506, .536, t, t + .0004, M['masking']); p.hand('L7 sticks - push twice', R0 + .042, .521, .174, .0120, pen, t + .0006)
    # right side of the cabinet: louvers and knockouts
    y = Pile(k.face(14.4 - D / 2, YC, ZC + U1, 0))
    for i in range(9): v = -.470 + i * .020; y.patch(-.060, .060, v + .0055, v + .0110, .0002, dark); y.wedge(-.060, .060, v - .005, v + .0055, 0, .0055, cab)
    for v in (.30, .40, .50): y.ring(0, v, .0125, .0009, dark, .0002, 16); y.ring(0, v, .0175, .0007, dark, .0002, 16)
    y.done('ropes side')

    # ---------- conduits, trough, what stands below ----------
    def conduit(u, h, v0, v1, r=.0128, strap=None):
        p.pipe([(u, v0, h), (u, v1, h)], r, silver, 10, caps=())
        for v, s in ((v0, 1), (v1, -1)): p.pipe([(u, v, h), (u, v + s * .016, h)], r * 1.42, steel, 6, caps=(1,)); p.pipe([(u, v + s * .016, h), (u, v + s * .036, h)], r * 1.20, silver, 10, caps=(1,))
        if strap:
            p.box(u - r - .016, u + r + .016, strap - .009, strap + .009, 0, .003, steel, .0006); p.pipe([(u + s * r * 1.02, strap, z) for s, z in ((-1, .002), (-1, h + r), (1, h + r), (1, .002))], .0040, steel, 4, 1, 3, ())
            for s in (-1, 1): p.screw(u + s * (r + .0105), strap, .003, .0042)
    for u, r in ((.360, .0128), (.460, .0128), (.560, .0092)): conduit(u, .029, YC - F - 2.267, -V, r, -.700)
    TV0, TV1, TH, TU0, TU1 = .800, .915, .112, -.640, .680; TM = (TV0 + TV1) / 2
    for u in (ru0 + .045, ru0 + .095, .300, .440): conduit(u, .058, V, TV0)
    for e in ((TU0, TU1, TV0, TV1, .001, .004), (TU0, TU1, TV0, TV0 + .003, .001, TH), (TU0, TU1, TV1 - .003, TV1, .001, TH), (TU0, TU0 + .003, TV0, TV1, .001, TH), (TU1 - .003, TU1, TV0, TV1, .001, TH), (TU0, TU1, TV0, TV0 + .012, TH - .0025, TH), (TU0, TU1, TV1 - .012, TV1, TH - .0025, TH)): p.box(*e, cab, .0008)
    for x0, x1 in ((TU0 + .002, -.300), (.085, .378), (.381, TU1 - .002)):   # one lid is off: the wires show
        p.box(x0, x1, TV0 + .002, TV1 - .002, TH, TH + .0020, cab, .0010)
        for u in (x0 + .012, x1 - .012):
            for v in (TV0 + .009, TV1 - .009): p.screw(u, v, TH + .002, .0040)
    p.tape('CUE LINES', .230, TM, TH + .002); p.tape('TO LOBBY', -.470, TM, TH + .002)
    for j in range(12):                                                    # the runs inside
        v, h = TV0 + .026 + (j % 8) * .0088 + (j // 8) * .003, .030 + (j // 8) * .010 + (j * 5 % 3) * .003
        p.pipe([(TU0 + .006, v, h), (-.330, v, h), (-.24 + j * .012, v + math.sin(j * 2.1) * .006, h + .012), (-.02 + j * .003, v + math.cos(j * 1.7) * .006, h + .006), (.120, v, h), (TU1 - .008, v, h)], .0026, wires[j % 8], 4, 1, 12, ())
    FL = YC - F; conduit(.600, .058, TV1, FL - .006, .0165, 1.170); p.box(.560, .640, FL - .006, FL - .0002, .018, .098, steel, .0010)
    # isolation transformer on the floor
    X0, X1, Y0, Y1, Z0, Z1 = -.600, -.260, 1.085, FL - .030, .040, .285; g_ = M['gun']; xm = (X0 + X1) / 2
    p.box(X0, X1, Y0, Y1, Z0, Z1, g_, .0045); p.box(X0 - .004, X1 + .004, Y0 - .003, Y0 + .014, Z0 - .004, Z1 + .004, g_, .0025)
    for u in (X0 + .010, X1 - .050): p.box(u, u + .040, Y1 - .002, FL - .0005, Z0 - .006, Z1 + .014, plastic, .0020)
    for i in range(6): v = Y0 + .165 + i * .0190; p.patch(X0 + .040, X1 - .040, v + .006, v + .0115, Z1 + .0002, dark); p.wedge(X0 + .040, X1 - .040, v - .005, v + .006, Z1, .0070, slat)
    p.box(X0 + .070, X1 - .070, Y0 + .040, Y0 + .125, Z1, Z1 + .0010, alu)
    for s, v, c in (('ISOLATION', .058, .0120), ('TRANSFORMER', .077, .0120), ('115 V / 24 V   500 VA', .096, .0065), ('NO OTHER LOADS', .111, .0065)): p.text(s, xm, Y0 + v, .170, c, ink, Z1 + .0012)
    for u in (X0 + .012, X1 - .012): p.screw(u, Y0 + .028, Z1, .0050); p.screw(u, Y1 - .012, Z1, .0050)
    A = [Vector(e) for e in ((X1 + .018, 1.215, .150), (X1 + .075, 1.215, .150), (X1 + .110, 1.200, .125), (X1 + .118, 1.060, .070), (X1 + .118, .965, .058), (X1 + .118, TV1 + .018, .058))]; path = []       # armored cable from its side up into the trough
    for i in range(len(A) - 1):
        a_, b_, c_, d_ = A[max(i - 1, 0)], A[i], A[i + 1], A[min(i + 2, len(A) - 1)]; n = max(3, round((c_ - b_).length / .0076))
        path += [.5 * ((2 * b_) + (c_ - a_) * s + (2 * a_ - 5 * b_ + 4 * c_ - d_) * s * s + (3 * b_ - a_ - 3 * c_ + d_) * s ** 3) for s in (j / n for j in range(n))]
    p.sweep([P(*e) for e in path + [A[-1]]], .0108, silver, 7, lambda i: (1, .86)[i % 2]); p.pipe([(X1, 1.215, .150), (X1 + .022, 1.215, .150)], .0165, steel, 6); p.pipe([(X1 + .118, TV1, .058), (X1 + .118, TV1 + .022, .058)], .0165, steel, 6)
    # a carton of spare relays, open
    c = Pile(k.face(14.4 - .185, F, ZC + .270, -math.pi / 2 + .16), True); w, d, ht, s, fl = .165, .120, .215, .0035, .085
    for e in ((-w, w, -ht, -.001, d - s, d), (-w, w, -ht, -.001, -d, -d + s), (-w, -w + s, -ht, -.001, -d, d), (w - s, w, -ht, -.001, -d, d), (-w, w, -.006, -.001, -d, d)): c.box(*e, kraft)
    FLAP = ((0, 1, 3, 2), (2, 3, 5, 4), (4, 5, 7, 6), (6, 7, 1, 0), (0, 2, 4, 6), (1, 3, 5, 7))
    for sgn in (-1, 1): c.hull([(sgn * (w + x), -ht + y, h_) for x, y in ((0, 0), (fl * .80, fl * .55), (fl * .80 - .002, fl * .55 + .003), (0, .003)) for h_ in (-d + .004, d - .004)], FLAP, kraft)
    c.hull([(x, -ht + y, d + h_) for h_, y in ((0, 0), (fl * .42, fl * .88), (fl * .42 - .003, fl * .88 + .001), (0, .003)) for x in (-w + .003, w - .003)], FLAP, kraft)
    c.text('SPARE RELAYS', 0, -.082, .24, .0190, ink, d + .0003); c.text('24 V   QTY 12', 0, -.052, .24, .0090, ink, d + .0003); c.box(-w + .004, w - .004, -ht + .050, -ht + .056, -d + .004, d - .004, paper)
    for i in range(5):
        x = -.115 + i * .038; e = (i * 7 % 3) * .014; c.box(x, x + .0016, -ht - .055 + e, -ht + .052, -d + .030, d - .030, pcb)
        for h0, h1, m in ((-d + .045, -.010, (sky, cream)[i % 2]), (.005, d - .045, cream)): c.box(x + .0016, x + .015, -ht - .038 + e, -ht + .010, h0, h1, m, .0010)
    c.box(.082, .140, -ht - .030, -ht + .050, -.060, .055, M['blue'], .0015); c.done('ropes carton')
    # on top of the cabinet: two manuals and a small box
    p.box(U0 + .060, U0 + .300, -V - .034, -V - .0004, .030, .185, M['blue'], .0020); p.box(U0 + .064, U0 + .302, -V - .031, -V - .004, .034, .1865, paper); p.box(U0 + .075, U0 + .290, -V - .062, -V - .0345, .040, .178, M['redcap'], .0020); p.box(U0 + .390, U0 + .550, -V - .095, -V - .0004, .035, .165, kraft, .0020); p.text('LAMPS 28 V', U0 + .470, -V - .050, .12, .0120, ink, .1653)
    p.done('ropes'); q.done('ropes door')
    return PIV


def lights():
    """The tube inside the cabinet's top."""
    l = bpy.data.lights.new('cue cabinet', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = .26, .02; l.energy = 1.1; l.color = (1, .92, .78); o = bpy.data.objects.new('cue cabinet', l); kit.COL.objects.link(o)
    o.matrix_world = frame(14.4, YC, ZC, -math.pi / 2, math.pi / 2) @ Matrix.Translation(P((U0 + UD) / 2, -V + .032, .150)) @ Matrix.Rotation(-math.pi / 2 - .22, 4, 'X'); o.visible_camera = False
