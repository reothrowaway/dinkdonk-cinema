"""Public address and sign control on the back wall, x 4.70-6.10 (WALLS.md, station `print`): a steel table with a slanted table rack (speaking tube
panel over a mixer amplifier and a double cassette deck), a gooseneck paging microphone, the sign terminal with its black keyboard, the wall cabinet with
the bubble and name tag selectors (LOBBY | LIMIT | HALL), the long red LED sign, a paging loudspeaker, a tray of marquee letters and the pole changer.
After L01 (decks on a shelf, conduits on an open wall), S35 (cassette decks, tapes and a handset in the rack), W07 (gray and blue rack panels, one round
monitor grille), C10 (pale worktop, clipboard leaning on the wall) and S15 (taped papers, a cup of markers) in booth172/research; the sign is a 1990s
one-line shop sign (black case, red window). T = the table's axes: u to the viewer's right from x 5.40, v = metres out of the wall, h = height over the floor."""
import bpy, bmesh, math
from mathutils import Matrix, Vector
from parts import *
from parts90 import Kit90, Face, LABEL, HV
import kit

X, F, WALL, TOP = 5.40, 4.2, 20.4, .76
ARIAL = 'C:/Windows/Fonts/arialbd.ttf'
LAMP = (-.16, 1.795, .125)                                                 # the tube under the sign: u, height, out of the wall


class Front(Face):
    def screw(self, u, v, r=.0052, h=0):                                     # the same screw with fewer corners
        M = self.k.M; t = (u * 37 + v * 91) % 3.1; self.fix(lathe('screw', 0, 0, [(r, 0), (r * .70, .0014)], M['steel'], 9), u, v, h, t)
        for q in (0, HV): self.fix(box('cross', -r * .56, r * .56, -r * .13, r * .13, .0013, .00155, M['dark'], bevel=0), u, v, h, t + q)


class Kit(Kit90):
    def face(self, x, y, z, side, lean=0): f = Kit90.face(self, x, y, z, side, lean); f.__class__ = Front; return f


def flat(o, angle):
    """Lettering without its unseen backs and sides, and without points nobody can see: a quarter of the triangles."""
    bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); z = max(v.co.z for v in bm.verts); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z < z - 1e-5], context='FACES')
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.dissolve_limit(bm, angle_limit=angle, use_dissolve_boundaries=False, verts=bm.verts, edges=bm.edges); bm.normal_update(); bmesh.ops.triangulate(bm, faces=bm.faces)
    for f in bm.faces: f.smooth = False
    bm.to_mesh(o.data); bm.free()


def unseen(o):
    """Take away what no visitor can see: faces that look at the wall, and undersides below eye height."""
    bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); m = o.matrix_world; q = m.to_3x3().normalized()
    bad = [f for f in bm.faces if (lambda n: n.y < -.93 or (n.z < -.93 and (m @ f.calc_center_median()).z < F + 1.15))(q @ f.normal)]
    if len(bad) < len(bm.faces): bmesh.ops.delete(bm, geom=bad, context='FACES'); bm.to_mesh(o.data)
    bm.free()


def spline(way, n):
    w = [way[0] * 2 - way[1]] + way + [way[-1] * 2 - way[-2]]; line = []
    for a, b, c, d in zip(w, w[1:], w[2:], w[3:]):
        for i in range(n): t = i / n; line.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return line + [way[-1]]


def build(M):
    PIV = {}; k = Kit(M, 'wall3', PIV); T = k.face(X, F, WALL, 'back', HV); W = k.face(X, F, WALL, 'back')
    putty, sage, blue, black, crinkle, gun, steel, chrome, dark, ink, plastic = (M[n] for n in 'beige sage blue black crinkle gun steel chrome dark ink plastic'.split())
    top_ = plain('pale laminate', (.300, .275, .215), .50, vary=.16); paper = plain('typed sheet', (.60, .57, .49), .85, vary=.12); rubber = plain('cable rubber', (.012, .012, .013), .55)
    silver = plain('champagne front', (.250, .232, .195), .40, coat=.1, vary=.14); redletter = plain('red letter', (.42, .018, .012), .34, coat=.25, vary=.2); whiteletter = plain('white letter', (.56, .54, .48), .36, coat=.2, vary=.2)
    clear = plain('cassette shell', (.16, .16, .155), .30, coat=.4); meter = glow('meter light', (1, .62, .24), .30); emt = metal('conduit', (.46, .46, .45), .42, (.32, .31, .30), .10, .2); cloth = plain('grille cloth', (.020, .019, .018), .9)

    # ---------- helpers ----------
    def prism(name, face, u0, u1, pts, mat, bevel=.003, seg=2):              # a side view (v, h) pulled along u
        bm = bmesh.new(); A = [[bm.verts.new(P(u, v, h)) for v, h in pts] for u in (u0, u1)]; bm.faces.new(A[0]); bm.faces.new(A[1]); n = len(pts)
        for i in range(n): j = (i + 1) % n; bm.faces.new((A[0][i], A[0][j], A[1][j], A[1][i]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return face.fix(from_bm(name, bm, mat, bevel=bevel, seg=seg, angle=20))
    def dots(name, face, pts, r, mat, h, n=8):                               # punched holes: flat discs in one mesh
        bm = bmesh.new()
        for u, v in pts: bm.faces.new([bm.verts.new(P(u + r * math.cos(2 * math.pi * i / n), v - r * math.sin(2 * math.pi * i / n), h)) for i in range(n)])
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return face.fix(add(name, me, mat))
    def ring(name, prof, mat, seg):                                          # a turned part with an open middle (lathe closes its ends)
        o = lathe(name, 0, 0, prof + prof[:1], mat, seg); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if len(f.verts) > 4], context='FACES'); bm.to_mesh(o.data); bm.free(); return o
    def slots(face, u0, u1, v0, n, dv, h, w=.0032):
        for i in range(n): face.fix(box('vent', u0, u1, v0 + i * dv - w / 2, v0 + i * dv + w / 2, h, h + .0003, dark, bevel=0))
    def cable(pts, r=.0034, mat=None): return T.fix(tube('cable', pts, r, mat or rubber, seg=4, res=3))
    def dead(face, u, v, r=.0085, a=0, h=.012):                              # small silver knob of a dead unit: no tape, no fluting
        face.fix(lathe('small knob', 0, 0, [(0, 0), (r, 0), (r, h * .80), (r * .90, h), (0, h)], silver, 14), u, v, face.top); face.fix(box('knob line', -.0006, .0006, -r * .9, -r * .2, h, h + .0003, ink, bevel=0), u, v, face.top, a)
    def sheet(face, u, v, w, h, lines, tilt, size=.0062, m=None, t=0, tapes=True, gap=1.9):
        face.fix(box('sheet', -w / 2, w / 2, -h / 2, h / 2, 0, .0005, m or paper, bevel=0), u, v, t, tilt); q = face.mat(u, v, t) @ Matrix.Rotation(-tilt, 4, 'Z')
        for i, (s, z) in enumerate(lines): place(k.fix(label('typed ' + s, [s], w * .84, size * z, ink, .0002, LABEL, 1)), q @ Matrix.Translation(P(0, -h / 2 + .022 + i * size * gap, .0007)))
        if tapes:
            for a in (-1, 1): place(k.fix(box('masking', -.017, .017, -.0085, .0085, .0006, .0011, M['masking'], bevel=0)), q @ Matrix.Translation(P(a * (w / 2 - .004), -h / 2 + .003, 0)) @ Matrix.Rotation(-a * .6, 4, 'Z'))
    def jewel(face, u, v, m): face.fix(lathe('jewel', 0, 0, [(0, 0), (.0062, 0), (.0062, .0020), (.0045, .0026), (.0040, .0050), (0, .0062)], m, 12), u, v, face.top)

    # ---------- the table ----------
    U0, U1, D0, D1 = -.690, .690, .036, .640; SH = .243
    T.fix(box('table top', U0, U1, D0, D1, TOP - .026, TOP - .001, gun, bevel=.003)); T.fix(box('table laminate', U0 + .006, U1 - .006, D0 + .006, D1 - .006, TOP - .002, TOP, top_, bevel=0))
    for a, b, c, d in ((U0 - .002, U1 + .002, D1 - .002, D1 + .002), (U0 - .002, U0 + .002, D0, D1), (U1 - .002, U1 + .002, D0, D1)): T.fix(box('table edge', a, b, c, d, TOP - .024, TOP + .0012, steel, bevel=.0008, seg=1))
    for u in (U0 + .030, U1 - .030):
        for d in (D0 + .030, D1 - .035): T.fix(box('leg', u - .017, u + .017, d - .017, d + .017, .018, TOP - .026, gun, bevel=.004)); T.fix(lathe('foot', u, d, [(0, 0), (.020, 0), (.020, .006), (.010, .010), (.010, .020), (0, .020)], plastic, 10))
        for z0, z1 in ((TOP - .075, TOP - .026), (.205, .235)): T.fix(box('rail', u - .010, u + .010, D0 + .047, D1 - .052, z0, z1, gun, bevel=.002, seg=1))
    for d in (D1 - .035, D0 + .030):
        for z0, z1 in ((TOP - .075, TOP - .026), (.205, .235)): T.fix(box('apron', U0 + .047, U1 - .047, d - .010, d + .010, z0, z1, gun, bevel=.002, seg=1))
    T.fix(box('low shelf', U0 + .012, U1 - .012, D0 + .012, D1 - .014, .235, SH, gun, bevel=.002, seg=1))
    A = k.face(X, F, WALL - (D1 - .025), 'back')
    for u in (-.60, .60): A.screw(u, -TOP + .050, .006)
    A.box('maker plate', .431, .509, -TOP + .0405, -TOP + .0595, 0, .0010, steel, .0008, 1); A.word('DINK DONK STEEL FURNITURE', .47, -TOP + .050, .0045, .070, ink, .0010)

    # ---------- the slanted table rack ----------
    RU, a = -.424, .20; L, f0, z0 = .372, .452, TOP + .022; f1, z1 = f0 - L * math.sin(a), z0 + L * math.cos(a); ZT = z1 + .008
    prism('rack body', T, RU - .262, RU + .262, [(.110, TOP + .010), (f0 - .002, TOP + .010), (f0, z0), (f1, z1), (f1 - .010, ZT), (.110, ZT)], crinkle, .004)
    for u in (RU - .235, RU + .235):
        for d in (.145, .415): T.fix(lathe('rack foot', u, d, [(0, TOP), (.013, TOP), (.015, TOP + .0105), (0, TOP + .0105)], rubber, 9))
    R = k.face(X - RU, F + (z0 + z1) / 2, WALL - (f0 + f1) / 2, 'back', a); H = L / 2
    for s in (-1, 1): R.box('rack flange', s * .2525 - .0095, s * .2525 + .0095, -H, H, -.002, .014, crinkle, .002)
    U = .04445; edge = lambda n: (n - 4) * U
    # speaking tube panel, 3 units
    R.panel(-.2415, .2415, edge(0) + .0004, edge(3) - .0004, sage); c = (edge(0) + edge(3)) / 2; R.tape('SPEAKING TUBE', -.070, edge(0) + .022, h=.0215)
    for u, n, w, s in ((-.146, 'Speaking tube: who', 'WHO', '1'), (.006, 'Speaking tube: looks like', 'LOOKS LIKE', '2')): R.key(n, u, c + .004, .066, .030, up=.0095); R.tape(w, u, c + .043, h=.0185); R.word(s, u - .049, c + .004, .012, .012)
    sp = (.160, c - .012); R.fix(ring('monitor ring', [(.040, 0), (.0475, 0), (.0475, .0022), (.0455, .0036), (.0410, .0036), (.0400, .0022)], black, 32), *sp, R.top); R.fix(lathe('monitor cloth', 0, 0, [(0, .0004), (.0402, .0004), (.0402, .0010), (0, .0010)], cloth, 28), *sp, R.top)
    dots('monitor holes', R, [(sp[0] + x * .0066 + (y % 2) * .0033, sp[1] + y * .0057) for x in range(-6, 7) for y in range(-6, 7) if math.hypot(x * .0066 + (y % 2) * .0033, y * .0057) < .037], .0021, steel, R.top + .0012, 6); R.word('3  SAY IT AT THE MICROPHONE', sp[0], c + .050, .0056, .125)
    # mixer amplifier, 2 units: dead, only its meter glows
    R.panel(-.2415, .2415, edge(3) + .0004, edge(5) - .0004, black); c = (edge(3) + edge(5)) / 2; t = R.top
    for i, s in enumerate(('MIC 1', 'MIC 2', 'TAPE', 'AUX', 'BASS', 'TREBLE')): u = -.196 + i * .0385; R.ticks(u, c - .002, .0105, .0135, 7, -2.3, 2.3, .0006, 6); dead(R, u, c - .002, a=-1.5 + (i * 1.7) % 2.6); R.word(s, u, c + .023, .0042, .030)
    m0 = .088; R.box('meter rim', m0 - .036, m0 + .036, c - .026, c + .022, t, t + .005, plastic, .0015); R.box('meter card', m0 - .031, m0 + .031, c - .021, c + .017, t + .004, t + .0054, meter, 0)
    for i in range(11): R.fix(box('meter tick', -.0004, .0004, -.0345, -.0300 if i % 5 else -.0280, .0054, .0057, ink if i < 8 else M['redcap'], bevel=0), m0, c + .016, t, -.80 + i * .16)
    R.fix(box('needle', -.0004, .0004, -.0310, 0, .0057, .0061, ink, bevel=0), m0, c + .016, t, -.62); R.box('meter foot', m0 - .031, m0 + .031, c + .010, c + .017, t + .0054, t + .0066, plastic, .0005, 1)
    dead(R, .165, c - .002, .0135, .4, .015); R.ticks(.165, c - .002, .0160, .0195, 11, -2.3, 2.3, .0007, 5); R.word('MASTER', .165, c + .027, .0046, .034); R.word('DINKSOUND PA 60', -.100, c - .029, .0054, .070); R.word('POWER', .208, c + .023, .0042, .026); jewel(R, .208, c - .002, M['redcap'])
    # double cassette deck, 3 units: dead
    R.panel(-.2415, .2415, edge(5) + .0004, edge(8) - .0004, silver); c = (edge(5) + edge(8)) / 2; t = R.top; R.word('DINKSOUND  NON-SYNC DOUBLE DECK', 0, edge(5) + .010, .0050, .130, ink)
    for s in (-1, 1):
        u = s * .137; R.box('door', u - .068, u + .068, c - .044, c + .030, t, t + .0055, plastic, .002); R.box('door window', u - .058, u + .058, c - .035, c + .021, t + .0048, t + .0060, M['glass'], 0)
        if s < 0:                                                          # a tape is in the left one
            R.box('reel in door', u - .050, u + .050, c - .030, c + .016, t + .0060, t + .0064, clear, 0); R.box('reel label', u - .044, u + .044, c - .027, c + .005, t + .0064, t + .0067, paper, 0); R.box('reel window', u - .024, u + .024, c - .012, c + .000, t + .0067, t + .0069, dark, 0)
            for q in (-1, 1): R.fix(lathe('hub', 0, 0, [(.0030, .0067), (.0052, .0067), (.0052, .0073), (.0030, .0073)], M['print'], 9), u + q * .0205, c - .006, t)
        for i in range(6): R.box('deck key', u - .0580 + i * .0196, u - .0400 + i * .0196, c + .038, c + .050, t, t + .0052, plastic if i else M['redcap'], .0010, 1)
    R.box('counter', -.020, .020, c - .040, c - .026, t, t + .0022, plastic, .0008, 1); R.box('counter roll', -.016, .016, c - .0375, c - .0285, t + .002, t + .0026, dark, 0); R.word('0 4 7', 0, c - .033, .0062, .026, t=t + .0026)
    for i in range(2): R.box('level window', -.052, .052, c - .012 + i * .014, c - .005 + i * .014, t, t + .0008, dark, 0)
    dead(R, 0, c + .032, .0110, -.5, .013); R.word('LEVEL', 0, c + .051, .0045, .03, ink)
    # louvres and handles on the cheeks, the handset and the tapes on top
    for s in (-1, 1):
        u = RU + s * .262
        for i in range(7): T.fix(box('louvre', min(u - s * .001, u + s * .003), max(u - s * .001, u + s * .003), .150 + i * .022, .163 + i * .022, TOP + .10, TOP + .24, crinkle, bevel=0))
        T.fix(tube('rack handle', [(u - s * .002, .190, TOP + .300), (u + s * .024, .190, TOP + .300), (u + s * .024, .310, TOP + .300), (u - s * .002, .310, TOP + .300)], .0045, chrome, seg=4))
    def cassette(u, d, z, turn, shell, case=False):
        m = T.mat(u, d, z) @ Matrix.Rotation(turn, 4, 'Z'); g = lambda o: place(k.fix(o), m); hh = .0165 if case else .0120; g(box('cassette', -.0545, .0545, -.0345, .0345, 0, hh, shell, bevel=.0015, seg=1))
        if case: g(box('case card', -.0535, .0535, -.0335, .0335, hh, hh + .0003, paper, bevel=0)); g(box('case edge', -.0500, .0500, .0345, .0348, .003, hh - .003, paper, bevel=0)); return hh
        g(box('cassette label', -.0460, .0460, -.0300, .0140, hh, hh + .0003, paper, bevel=0)); g(box('cassette window', -.0200, .0200, -.0130, -.0010, hh + .0003, hh + .0005, dark, bevel=0)); g(box('cassette lip', -.0330, .0330, .0190, .0345, hh, hh + .0014, shell, bevel=.0004, seg=1))
        for q in (-1, 1): g(lathe('hub', q * .0212, -.007, [(.0030, hh + .0003), (.0054, hh + .0003), (.0054, hh + .0009), (.0030, hh + .0009)], M['print'], 9))
        return hh
    z = ZT
    for tu, sh, cs in ((.10, plastic, True), (.02, clear, True), (-.09, plastic, False)): z += cassette(RU + .170, .220, z, tu, sh, cs) + .0002
    cassette(RU + .035, .240, ZT, -.42, M['key'])
    hu = RU - .135; g = lambda o: place(k.fix(o), T.mat(hu, .235, ZT) @ Matrix.Rotation(.10, 4, 'Z'))
    g(box('handset cradle', -.104, .104, -.036, .036, 0, .018, plastic, bevel=.004)); bm = bmesh.new(); s_ = [(-.106, .024), (-.106, .046), (-.092, .055), (-.055, .058), (.055, .058), (.092, .055), (.106, .046), (.106, .024), (.092, .0185), (.064, .0185), (.056, .036), (-.056, .036), (-.064, .0185), (-.092, .0185)]
    A_ = [[bm.verts.new(P(u, v, h)) for u, h in s_] for v in (-.021, .021)]; bm.faces.new(A_[0]); bm.faces.new(A_[1])
    for i in range(len(s_)): j = (i + 1) % len(s_); bm.faces.new((A_[0][i], A_[0][j], A_[1][j], A_[1][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); g(from_bm('handset', bm, plastic, bevel=.005, seg=2, angle=25))
    def coil(pts, turns, R_, r, n=10, m=5):                                  # a curly cord along points
        line = spline([Vector(p) for p in pts], 60); N_ = len(line) - 1; out = []; c_ = turns * n; bm = bmesh.new(); rows = []
        for i in range(c_ + 1):
            f = i / c_ * N_; j = min(int(f), N_ - 1); p = line[j].lerp(line[j + 1], f - j); d = (line[j + 1] - line[j]).normalized(); e1 = Vector((0, 0, 1)); e2 = d.cross(e1).normalized(); q = i / n * 2 * math.pi; w = min(1, i / n, (c_ - i) / n) * R_; out.append(p + e1 * w * math.cos(q) + e2 * w * math.sin(q))
        for i, p in enumerate(out):
            d = (out[min(i + 1, c_)] - out[max(i - 1, 0)]).normalized(); e1 = d.cross(Vector((.13, .21, 1))).normalized(); e2 = d.cross(e1); rows.append([bm.verts.new(P(*(p + e1 * r * math.cos(q) + e2 * r * math.sin(q)))) for q in [2 * math.pi * a / m for a in range(m)]])
        for A_, B in zip(rows, rows[1:]):
            for a in range(m): bm.faces.new((A_[a], A_[(a + 1) % m], B[(a + 1) % m], B[a]))
        T.fix(from_bm('curly cord', bm, rubber, smooth=True))
    cable([(hu - .100, .226, ZT + .028), (RU - .275, .215, ZT + .010), (RU - .276, .160, ZT - .06), (RU - .275, .100, ZT - .14), (RU - .24, .095, ZT - .16), (RU - .22, .112, ZT - .17)], .0024)

    # ---------- the paging microphone ----------
    mu, d0, d1, h0, h1 = -.090, .430, .588, .020, .044; b = math.atan2(h1 - h0, d1 - d0); hw = .054
    prism('microphone foot', T, mu - hw, mu + hw, [(d0, TOP), (d1, TOP), (d1, TOP + h0), (d0, TOP + h1)], crinkle, .0055, 3)
    G = k.face(X - mu, F + TOP + (h0 + h1) / 2, WALL - (d0 + d1) / 2, 'back', HV - b); G.box('talk frame', -.0400, .0400, .0030, .0520, -.001, .0024, steel, .0010); G.top = .0024; G.key('Speaking tube: say it', 0, .0275, .070, .040, up=.0125); G.top = 0; G.tape('SAY IT', 0, -.0150, h=.0195)
    G.fix(lathe('neck collar', 0, 0, [(0, 0), (.0150, 0), (.0150, .0040), (.0110, .0060), (.0105, .0160), (.0080, .0180), (0, .0180)], chrome, 24), 0, -.0520)
    cd = d0 + .027; zt = TOP + h1; line = spline([Vector(p) for p in ((mu, cd, zt), (mu, cd - .012, zt + .10), (mu, cd - .002, zt + .20), (mu, cd + .045, zt + .262), (mu, cd + .100, zt + .274))], 18); bm = bmesh.new(); rings = []; e1 = Vector((1, 0, 0))
    for i, p in enumerate(line):                                             # ribbed all the way: every second ring is thinner
        d = (line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]).normalized(); e2 = d.cross(e1); r = .0054 if i % 2 else .0045; rings.append([bm.verts.new(P(*(p + e1 * r * math.cos(q) + e2 * r * math.sin(q)))) for q in [2 * math.pi * j / 8 for j in range(8)]])
    for A_, B in zip(rings, rings[1:]):
        for j in range(8): bm.faces.new((A_[j], A_[(j + 1) % 8], B[(j + 1) % 8], B[j]))
    T.fix(from_bm('gooseneck', bm, chrome, smooth=True)); d = (line[-1] - line[-3]).normalized(); q = T.mat() @ Matrix.Translation(P(*line[-1])) @ P(*d).to_track_quat('Z', 'Y').to_matrix().to_4x4()
    for o in (lathe('microphone', 0, 0, [(0, -.004), (.0075, -.004), (.0085, .004), (.0135, .020), (.0145, .026), (.0145, .040)], plastic, 26), lathe('microphone band', 0, 0, [(.0140, .038), (.0165, .038), (.0165, .044), (.0140, .044)], chrome, 26), lathe('microphone head', 0, 0, [(.0150, .042), (.0168, .050), (.0168, .066), (.0140, .076), (.0080, .082), (0, .0835)], steel, 26)): place(k.fix(o), q)
    for z in (.050, .056, .062): place(k.fix(lathe('head slot', 0, 0, [(.0150, z), (.0171, z), (.0171, z + .0022), (.0150, z + .0022)], dark, 26)), q)

    # ---------- the sign terminal and its keyboard ----------
    c0, c1, e0, e1_, g0, g1 = .010, .520, .150, .428, .036, .132; b = math.atan2(g1 - g0, e1_ - e0 - .02); SL = math.hypot(g1 - g0, e1_ - e0 - .02)
    prism('terminal', T, c0, c1, [(e0, TOP + .006), (e1_, TOP + .006), (e1_, TOP + g0), (e0 + .020, TOP + g1), (e0, TOP + g1)], blue, .0045, 3)
    for u in (c0 + .03, c1 - .03):
        for d in (e0 + .03, e1_ - .03): T.fix(lathe('terminal foot', u, d, [(0, TOP), (.010, TOP), (.011, TOP + .0065), (0, TOP + .0065)], rubber, 9))
    N = k.face(X - (c0 + c1) / 2, F + TOP + (g0 + g1) / 2, WALL - (e1_ + e0 + .020) / 2, 'back', HV - b); q = SL / 2
    for u0, u1 in ((-.246, -.004), (.004, .246)): N.panel(u0, u1, -q + .012, q - .010, black, .0026, .006, inset=.0125)
    N.tape('ANNOUNCEMENT', -.125, -q + .036, h=.0215); N.tape('MARQUEE', .125, -q + .036, h=.0215)
    for u, n, w in ((-.182, 'Announcement', 'WRITE'), (.068, 'Marquee line 1', 'LINE 1'), (.182, 'Marquee line 2', 'LINE 2')): N.key(n, u, .026, .068, .036, up=.0100); N.tape(w, u, .074, h=.0195)
    N.button('Take the announcement down', -.068, .026, .0205, M['redcap'], .0135); N.tape('TAKE DOWN', -.068, .074, h=.0195)
    for u, w in ((-.182, 'TYPE, THEN ENTER'), (-.068, 'SIGN GOES DARK'), (.125, 'THE TWO LINES OVER THE STREET DOOR')): N.word(w, u, .103, .0062, .012 + .0043 * len(w))
    B0, B1, k0, k1, y0, y1 = .030, .500, .452, .612, .014, .028; b = math.atan2(y1 - y0, k1 - k0); KL = math.hypot(y1 - y0, k1 - k0)
    prism('keyboard', T, B0, B1, [(k0, TOP + .002), (k1, TOP + .002), (k1, TOP + y0), (k0, TOP + y1)], plastic, .0035, 2); K = k.face(X - (B0 + B1) / 2, F + TOP + (y0 + y1) / 2, WALL - (k0 + k1) / 2, 'back', HV - b)
    for u in (B0 + .03, B1 - .03): T.fix(box('keyboard foot', u - .012, u + .012, k0 + .010, k1 - .010, TOP, TOP + .0025, rubber, bevel=0))
    cap = plain('keyboard key', (.030, .029, .028), .46, vary=.25); gray = plain('keyboard side key', (.105, .100, .092), .46, vary=.2); PK = .0166; left = -.2230; tk = -KL / 2 + .037
    def keycap(u, v, w, m, s=''):
        bm = bmesh.new(); lo, hi = ([bm.verts.new(P(u + x * (w / 2 - e), v + y * (.0075 - e) - f, h)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for h, e, f in ((0, .0004, 0), (.0072, .0026, .0006))); bm.faces.new(hi)
        for i in range(4): j = (i + 1) % 4; bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
        K.fix(from_bm('keycap', bm, m, bevel=.0006, seg=1, angle=30))
        if s: K.word(s, u, v - .0008, .0050, w * .62, t=.0072)
    for r_, (s, a_) in enumerate((('1234567890-=', 1.0), ('QWERTYUIOP[]', 1.5), ("ASDFGHJKL;'", 1.8), ('ZXCVBNM,./', 2.3))):
        u = left; v = tk + r_ * PK; keycap(u + a_ * PK / 2, v, a_ * PK - .0012, gray); u += a_ * PK
        for ch in s: keycap(u + PK / 2, v, PK - .0012, cap, ch); u += PK
        end = left + 15 * PK; keycap((u + end) / 2, v, end - u - .0012, gray)
    for a_, w, m in ((0, 2, gray), (2, 1.6, gray), (3.6, 7, cap), (10.6, 2, gray), (12.6, 2.4, gray)): keycap(left + (a_ + w / 2) * PK, tk + 4 * PK, w * PK - .0012, m)
    for r_ in range(5):                                                      # numbers and arrows
        for i in range(4): keycap(left + (15.6 + i) * PK + PK / 2, tk + r_ * PK, PK - .0012, gray if r_ == 0 or i == 3 else cap)
        for i in range(3): keycap(left + (20.2 + i) * PK + PK / 2, tk + r_ * PK, PK - .0012, gray) if r_ in (0, 1, 4) or (r_ == 3 and i == 1) else None
    K.word('DINK DONK SIGN SYSTEMS', left + .055, -KL / 2 + .015, .0056, .11)
    for i in range(3): K.fix(lathe('key lamp', 0, 0, [(0, 0), (.0022, 0), (.0022, .0008), (0, .0012)], M['greencap'], 10), .130 + i * .020, -KL / 2 + .015)
    coil([(B1 - .003, .478, TOP + .013), (c1 + .012, .482, TOP + .0095), (c1 + .046, .452, TOP + .0095), (c1 + .044, .400, TOP + .0095), (c1 + .014, .368, TOP + .0095), (c1 - .004, .366, TOP + .016)], 15, .0062, .0020)
    # beside it: tapes, a cup of markers, a roll of label tape
    z = TOP
    for tu, sh, cs in ((.08, plastic, True), (-.05, clear, True), (.03, M['key'], False)): z += cassette(.632, .208, z, HV + tu, sh, cs) + .0002
    cup = (.632, .330); T.fix(lathe('cup', *cup, [(0, TOP), (.030, TOP), (.036, TOP + .004), (.038, TOP + .088), (.0355, TOP + .088), (.0335, TOP + .010), (0, TOP + .010)], plain('white cup', (.55, .53, .47), .30, coat=.3), 22))
    for i, (m, l) in enumerate(((plastic, .150), (M['redcap'], .142), (M['tape'], .138), (M['yellow'], .155))):
        q = .6 + i * 1.55; lo_, hi_ = Vector((cup[0] - .016 * math.cos(q), cup[1] - .016 * math.sin(q), TOP + .014)), Vector((cup[0] + .030 * math.cos(q), cup[1] + .030 * math.sin(q), TOP + .014 + l * .93)); T.fix(rod('marker', tuple(lo_), tuple(hi_), .0058, m if i != 3 else plastic, 8)); T.fix(rod('marker cap', tuple(lo_.lerp(hi_, .72)), tuple(lo_.lerp(hi_, 1.02)), .0068, m, 8))
    T.fix(ring('roll', [(.0123, 0), (.030, 0), (.030, .019), (.0123, .019)], M['tape'], 18), .634, .432, TOP); T.fix(ring('core', [(.0105, 0), (.0123, 0), (.0123, .0193), (.0105, .0193)], paper, 12), .634, .432, TOP)

    # ---------- the selector cabinet ----------
    a0, a1, b0, b1, D = -.690, .372, 1.302, 1.712, .092
    W.box('cabinet', a0, a1, -b1, -b0, .001, D, crinkle, .005, 3); V = k.face(X, F + b1, WALL - D, 'back')           # v from the cabinet's upper edge
    for u in (a0 + .06, a1 - .06): W.box('cabinet ear', u - .016, u + .016, -b1 - .020, -b1 + .004, .001, .005, steel, .001, 1); W.screw(u, -b1 - .010, .0055, .005)
    def choice(name, u, v, words, r, sweep, rw, h):
        V.pointer(name, u, v, len(words), r=r, h=r * .85, sweep=sweep)
        for i, s in enumerate(words): q = -sweep + 2 * sweep * i / (len(words) - 1); w = len(s) * h * .75; V.word(s, u + (rw + w * .42 * abs(math.sin(q))) * math.sin(q), v - rw * math.cos(q), h, w)
    for u0, u1, mat, big, room in ((-.677, -.262, sage, 'LOBBY', 'lobby'), (-.055, .359, blue, 'HALL', 'auditorium')):
        V.panel(u0, u1, .014, .396, mat, .0034, .005, inset=.0125); m = (u0 + u1) / 2; V.tape(big, m, .040, h=.0300)
        for e, f in ((u0 + .030, m - .078), (m + .078, u1 - .030)): V.box('rule', e, f, .0394, .0406, V.top, V.top + .0003, M['print'], 0)
        choice('Bubble style: ' + room, m, .139, ('DIALOG', 'MARQUEE', 'TICKET', 'NEON', 'COMIC', 'RPG'), .035, 2.0, .063, .0084); V.tape('BUBBLES', m, .203)
        choice('Where bubbles sit: ' + room, m - .102, .294, ('ABOVE', 'LINE', 'FREE'), .028, .95, .052, .0080); V.tape('BUBBLE PLACE', m - .102, .354)
        choice('Name tags: ' + room, m + .102, .294, ('ALL', 'RECENT', 'OFF'), .028, .95, .052, .0080); V.tape('NAME TAGS', m + .102, .354)
    u0, u1 = -.252, -.065; m = (u0 + u1) / 2; V.panel(u0, u1, .014, .396, putty, .0034, .005, inset=.0125)
    V.box('nameplate', m - .058, m + .058, .030, .062, V.top, V.top + .0010, M['alu'], .0008, 1); V.word('DGG AUDIO', m, .041, .0085, .080, ink, V.top + .0010); V.word('SPEECH AND SIGN CONTROL', m, .0540, .0046, .098, ink, V.top + .0010)
    V.knob('Most chat bubbles at once', m, .150, .040, .026, 2.36, 13, scale=False); V.ticks(m, .150, .045, .052, 13, -2.36, 2.36, .0011, 1, ink)
    for i in range(13): q = -2.36 + i * 4.72 / 12; V.word(str(i + 2), m + .063 * math.sin(q), .150 - .063 * math.cos(q), .0088, .017, ink)
    V.tape('BUBBLE LIMIT', m, .238); V.word('BOTH ROOMS', m, .266, .0084, .09, ink); slots(V, m - .055, m + .055, .300, 8, .0098, V.top, .0040)

    # ---------- the red message sign and the tube under it ----------
    sy, sw = 1.965, .556; W.box('sign case', -sw, sw, -sy - .094, -sy + .094, .020, .082, black, .006, 3); Q = k.face(X, F + sy, WALL - .082, 'back')
    for s in (-1, 1): W.box('sign end', min(s * sw, s * (sw + .012)), max(s * sw, s * (sw + .012)), -sy - .098, -sy + .098, .016, .087, plastic, .004); W.box('sign bracket', s * .40 - .020, s * .40 + .020, -sy - .128, -sy + .080, .001, .0045, steel, .001, 1); W.box('sign hook', s * .40 - .020, s * .40 + .020, -sy - .0985, -sy - .0940, .003, .060, steel, .001, 1); W.screw(s * .40, -sy - .113, .0060, .0045)
    Q.text('display print', 0, -.006, 1.0, .130, 20, 1, 'led'); Q.word('DINK DONK', -.460, .0795, .0078, .07, t=0); Q.word('ONE LINE MESSAGE SIGN', .440, .0795, .0052, .10, t=0)
    lu, ly, ld = LAMP
    for s in (-1, 1): W.box('lamp arm', lu + s * .140 - .010, lu + s * .140 + .010, -ly - .034, -ly - .026, .001, ld + .004, gun, .001, 1); W.box('lamp foot', lu + s * .140 - .014, lu + s * .140 + .014, -ly - .050, -ly - .008, .001, .005, gun, .001, 1); W.box('lamp end', min(lu + s * .262, lu + s * .268), max(lu + s * .262, lu + s * .268), -ly - .026, -ly + .012, ld - .037, ld + .040, gun, .002, 1); W.fix(rod('tube cap', (lu + s * .264, -ly - .001, ld), (lu + s * .240, -ly - .001, ld), .0092, steel, 14))
    prism('lamp hood', k.face(X, F + ly, WALL, 'back'), lu - .265, lu + .265, [(-.020, ld - .030), (-.026, ld), (-.016, ld + .030), (-.004, ld + .040), (-.004, ld + .037), (-.014, ld + .028), (-.022, ld), (-.016, ld - .028), (.006, ld - .034), (.006, ld - .037)], gun, 0, 1); W.fix(rod('tube', (lu - .245, -ly - .001, ld), (lu + .245, -ly - .001, ld), .0075, glow('lamp tube', (1, .86, .66), 3.2), 14))

    # ---------- the paging loudspeaker ----------
    s0, s1, t0, t1 = .452, .690, 1.425, 1.690; prism('speaker box', W, s0, s1, [(-t1, .001), (-t1, .140), (-t0, .088), (-t0, .001)], putty, .004, 3); b = math.atan2(.052, t1 - t0); Y = k.face(X - (s0 + s1) / 2, F + (t0 + t1) / 2, WALL - .114, 'back', -b); Y.panel(-.107, .107, -.122, .122, gun, .0024, .004, inset=.0110)
    Y.fix(ring('speaker ring', [(.084, 0), (.0915, 0), (.0915, .0020), (.0890, .0032), (.0855, .0032), (.084, .0020)], steel, 32), 0, 0, Y.top); dots('speaker holes', Y, [(x * .0112 + (y % 2) * .0056, y * .0097) for x in range(-9, 10) for y in range(-9, 10) if math.hypot(x * .0112 + (y % 2) * .0056, y * .0097) < .081], .0038, dark, Y.top + .0002, 6)

    # ---------- conduits, boxes, leads ----------
    def pipe(pts, r=.0105): W.fix(tube('conduit', [(u, -y, d) for u, y, d in pts], r, emt, seg=6, res=4))
    ju, jy = .412, 1.165; W.box('junction box', ju - .036, ju + .036, -jy - .055, -jy + .055, .001, .046, gun, .003); W.box('junction lid', ju - .038, ju + .038, -jy - .057, -jy + .057, .045, .0475, gun, .001, 1)
    for a_, c_ in ((-1, -1), (1, 1), (-1, 1), (1, -1)): W.screw(ju + a_ * .030, -jy + c_ * .049, .0042, .0475)
    pipe([(ju, jy + .050, .018), (ju, sy - .090, .018)]); pipe([(ju + .034, jy + .020, .018), (.571, jy + .020, .018), (.571, t0 + .004, .018)], .0090); pipe([(-.560, b0 + .004, .030), (-.560, .78, .030)]); pipe([(-.480, sy + .090, .040), (-.480, sy + .150, .018), (-.480, 2.752, .018)])
    for u, y, d in ((ju, jy + .062, .018), (ju, 1.862, .018), (-.560, b0 - .010, .030), (-.480, sy + .104, .040)): W.fix(rod('conduit nut', (u, -y - .008, d), (u, -y + .008, d), .0150, steel, 8))
    for u, y, r in ((ju, 1.40, .0105), (ju, 1.62, .0105), (-.480, 2.30, .0105), (-.480, 2.62, .0105), (.571, 1.30, .0090)): W.box('conduit strap', u - .024, u + .024, -y - .007, -y + .007, .0005, .0025, steel, .0006, 1); W.fix(tube('strap', [(u - r - .0015, -y, .002), (u - r - .0015, -y, .0195 + r), (u + r + .0015, -y, .0195 + r), (u + r + .0015, -y, .002)], .0018, steel, seg=3, res=2))
    cable([(c0 + .30, e0 + .004, TOP + .055), (c0 + .30, .075, TOP + .040), (.33, .035, TOP + .13), (ju - .018, .026, TOP + .28), (ju - .018, .026, jy - .050)], .0040); cable([(c0 + .39, e0 + .004, TOP + .055), (c0 + .39, .085, TOP + .030), (ju + .010, .040, TOP + .14), (ju + .012, .026, jy - .050)], .0034)
    cable([(mu, d0 + .004, TOP + .014), (mu, .36, TOP + .0045), (mu + .010, .22, TOP + .0045), (-.120, .060, TOP + .0045), (-.200, .055, TOP + .0045), (-.250, .070, TOP + .040), (-.260, .115, TOP + .070)], .0036)
    for i in range(3): cable([(-.545 + i * .030, .114, TOP + .10 + i * .04), (-.545 + i * .028, .019, TOP + .11 + i * .02), (-.550 + i * .024, .019, TOP - .10), (-.40 + i * .05, .020, .42), (.20 + i * .03, .110, .34), (.26 + i * .03, .195, .32)], .0036)

    ou, oy = -.055, 1.055; W.box('outlet box', ou - .036, ou + .036, -oy - .058, -oy + .058, .001, .040, gun, .003); W.box('outlet plate', ou - .038, ou + .038, -oy - .060, -oy + .060, .039, .0415, steel, .001, 1); W.screw(ou, -oy, .0040, .0415)       # mains, with two plugs in it
    for i, s in enumerate((-1, 1)): W.box('outlet', ou - .017, ou + .017, -oy + s * .026 - .014, -oy + s * .026 + .014, .0415, .0430, M['key'], .0006, 1); W.box('plug', ou - .012, ou + .012, -oy + s * .026 - .010, -oy + s * .026 + .010, .0430, .068, rubber, .003, 1)
    cable([(ou, .066, oy + .026), (ou, .092, oy + .024), (ou + .030, .094, oy - .030), (ou + .040, .070, TOP + .10), (ou + .060, .068, TOP + .006), (c0 + .06, .090, TOP + .0045), (c0 + .06, e0 + .004, TOP + .030)], .0036); cable([(ou, .066, oy - .026), (ou, .088, oy - .030), (ou - .020, .084, oy - .11), (ou - .060, .072, TOP + .006), (-.140, .085, TOP + .0045), (-.200, .098, TOP + .030), (-.205, .113, TOP + .050)], .0036)
    W.fix(tube('conduit', [(ou, -oy - .056, .018), (ou, -b0 - .006, .018)], .0090, emt, seg=6, res=4)); W.fix(rod('conduit nut', (ou, -oy - .070, .018), (ou, -oy - .056, .018), .0135, steel, 8))

    # ---------- papers ----------
    sheet(W, .150, -1.135, .155, .215, (('MAKING SOMEONE TALK', 1.15), ('1  WHO', 1), ('2  LOOKS LIKE', 1), ('3  SAY IT', 1), ('ONE AT A TIME', 1), ('AND NOT DURING THE FILM', 1)), .035, .0095, gap=2.7)
    sheet(W, .292, -1.165, .090, .070, (('NO SONGS', 1.2), ('AFTER MIDNIGHT', 1)), -.07, .0085, M['masking'], tapes=False, gap=2.4); W.fix(lathe('pin', 0, 0, [(0, 0), (.0045, .001), (.0045, .005), (.0030, .0065), (0, .007)], M['redcap'], 14), .292, -1.192)
    b = math.atan2(.070, .30); E = k.face(X - .592, F + TOP + .150, WALL - .052, 'back', b); E.box('clipboard', -.092, .092, -.152, .152, 0, .0032, gun, .0010, 1); E.top = .0032                  # it leans on the wall
    sheet(E, 0, .008, .160, .245, (('TONIGHT', 1.5), ('DOORS OPEN', 1), ('LAST CALL FOR POPCORN', 1), ('CAR WITH ITS LIGHTS ON', 1), ('FOUND: ONE GLOVE', 1), ('PHONES OFF', 1), ('GOOD NIGHT, GET HOME SAFE', 1)), .01, .0090, t=E.top, tapes=False, gap=2.7)
    E.box('clip', -.042, .042, -.146, -.118, .003, .0085, steel, .002); E.fix(rod('clip bar', (-.034, -.138, .0095), (.034, -.138, .0095), .0040, chrome, 12))

    # ---------- under the table: marquee letters in their gray tray, the power amplifier ----------
    r0, r1, q0, q1, hh = -.640, .070, .150, .590, .105; T.fix(box('tray floor', r0, r1, q0, q1, SH, SH + .003, gun, bevel=0))
    for a_, b_, c_, d_, h_ in ((r0, r1, q1 - .003, q1, .062), (r0, r1, q0, q0 + .003, hh + .05), (r0, r0 + .003, q0, q1, hh), (r1 - .003, r1, q0, q1, hh)): T.fix(box('tray side', a_, b_, c_, d_, SH, SH + h_, gun, bevel=.001, seg=1)); T.fix(box('tray lip', a_ - .003, b_ + .003, c_ - .003, d_ + .003, SH + h_ - .004, SH + h_ + .002, gun, bevel=.0012, seg=1))
    J = k.face(X, F + SH, WALL - q1, 'back'); n = 5; sx = (r1 - r0 - .006) / n
    for i, ch in enumerate('AENST'):                                         # one row per letter, as they come from the sign shop
        u = r0 + .003 + (i + .5) * sx; J.tape(ch, u, -.030, .036, .0215)
        if i: T.fix(box('tray divider', u - sx / 2 - .001, u - sx / 2 + .001, q0 + .003, q1 - .003, SH, SH + .062, gun, bevel=0))
        for r_ in range(4):
            E = k.face(X, F + SH + .004, WALL - (q1 - .062 - r_ * .088), 'back', .16 + .05 * ((i * 3 + r_) % 3)); o = label('letter ' + ch, [ch], sx * 1.16, .130 / .86, redletter if (i * 2 + r_ * 3) % 5 not in (1, 2) else whiteletter, .012, ARIAL); lo = min(v.co.y for v in o.data.vertices); E.fix(o, u + ((i * 5 + r_ * 3) % 5 - 2) * .0015, lo, .006)
    p0, p1 = .130, .610; T.fix(box('power amplifier', p0 + .012, p1 - .012, .190, .560, SH + .008, SH + .145, black, bevel=.003)); Z = k.face(X - (p0 + p1) / 2, F + SH + .0765, WALL - .560, 'back'); Z.panel(-.2415, .2415, -.0668, .0668, black, .004, inset=.012)
    for u in (p0 + .05, p1 - .05):
        for d in (.22, .53): T.fix(lathe('amplifier foot', u, d, [(0, SH), (.012, SH), (.013, SH + .009), (0, SH + .009)], rubber, 9))
    for s in (-1, 1): Z.fix(tube('amplifier handle', [(s * .205, -.045, Z.top - .001), (s * .205, -.045, Z.top + .034), (s * .205, .045, Z.top + .034), (s * .205, .045, Z.top - .001)], .0050, chrome, seg=4)); dead(Z, s * .125, .020, .0150, s * .7, .016); Z.ticks(s * .125, .020, .018, .022, 11, -2.3, 2.3, .0007, 5)
    slots(Z, -.080, .080, -.045, 6, .0105, Z.top, .0045); Z.word('DINKSOUND 240', 0, .030, .0072, .10); jewel(Z, 0, .048, M['greencap'])

    # ---------- the pole changer in the corner ----------
    b_, t_ = Vector((.800, .230, .012)), Vector((.888, .040, 2.40)); d = (t_ - b_).normalized(); at = lambda s: tuple(b_ + d * s); n = (t_ - b_).length
    for nm, a_, c_, r, m in (('pole', 0, 1.30, .0125, M['alu']), ('pole upper', 1.24, n, .0098, M['alu']), ('pole lock', 1.255, 1.325, .0168, plastic), ('pole grip', .72, 1.02, .0155, rubber), ('pole foot', -.008, .045, .0155, rubber), ('pole sleeve', n - .09, n + .02, .0125, steel)): T.fix(rod(nm, at(a_), at(c_), r, m, 12))
    h_ = b_ + d * (n + .012); e = Vector((-.55, .83, 0)).normalized(); T.fix(rod('cup arm', tuple(h_), tuple(h_ + e * .055), .0060, steel, 12))      # the cup looks into the room
    place(k.fix(lathe('suction cup', 0, 0, [(0, 0), (.010, 0), (.013, .010), (.024, .020), (.039, .030), (.040, .032), (.036, .031), (.018, .022), (0, .018)], plain('red rubber', (.17, .030, .020), .55, vary=.3), 18)), T.mat() @ Matrix.Translation(P(*(h_ + e * .050))) @ P(*e).to_track_quat('Z', 'Y').to_matrix().to_4x4())
    l_ = b_ + d * .66 + Vector((-.014, .020, 0)); T.fix(tube('cup line', [tuple(h_ + e * .046 + Vector((0, .012, 0))), tuple(h_ + Vector((-.012, .030, -.10))), tuple(b_ + d * 1.5 + Vector((-.014, .022, 0))), tuple(l_)], .0011, M['print'], seg=4, res=5)); T.fix(tube('pull ring', [tuple(l_ + Vector((.013 * math.sin(q_), .001, -.013 + .013 * math.cos(q_)))) for q_ in [2 * math.pi * i / 9 for i in range(10)]], .0016, steel, seg=4, bez=False, res=1))
    for o in kit.COL.objects:
        if o.get('atlas') != 'wall3' or o.get('lean print'): continue
        o['lean print'] = 1; n = o.name.split('.')[0]
        if n.startswith(('print ', 'typed ', 'tape ')): flat(o, .30 if n.startswith('tape ') else .60)
        elif n in ('tick', 'meter tick', 'cross', 'vent', 'sheet', 'rule', 'knob line', 'key well', 'needle', 'mark'): flat(o, 0)
        else: unseen(o)
    return PIV


def lights():
    """The tube under the sign, on the cabinet and the table."""
    u, y, d = LAMP; l = bpy.data.lights.new('sign lamp', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = .48, .03; l.energy = 4.0; l.color = (1, .86, .66)
    o = bpy.data.objects.new('sign lamp', l); kit.COL.objects.link(o); o.visible_camera = False; a, b = P(X - u, WALL - d, F + y - .012), P(X - u, WALL - .12, F + 1.0); o.location = a; o.rotation_euler = (b - a).to_track_quat('-Z', 'Y').to_euler()
