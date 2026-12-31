"""The electrical wall (left wall, z 15.55-16.85): a breaker panel with its door open and a handwritten directory, a control cabinet that carries our ten functions, dimmer with cooling ribs, contactor box, locked
disconnect switch, emergency light, alarm bell, extinguisher, conduits from the floor to the ceiling. After photos of real booths: GCC Chestnut Hill 5 (chesnut11: gray panel, two groups of black breakers, four thin
risers, FIRE EXTINGUISHER sign with the arrow; chesnut17: small blue wall boxes), GCC Northpark 1&2 (gccnpw8: blue cabinet with skirted knobs, taped notes), Hazard 7 (hazard08: dimmers), Williamsburg W-ibooth2, macarthur13.
One face for everything: u right as the viewer sees it (toward the window wall), v DOWN from F + 1.80, h out of the wall."""
import bpy, bmesh, math, random
from mathutils import Matrix, Vector
from parts import *
from parts90 import Kit90, LABEL, TAPE, HV
from mathutils.bvhtree import BVHTree
import kit

F = 4.2
FLOOR, CEIL, TRUNK = 1.80, -.95, -.4665                                   # v of the floor, the ceiling and the underside of the room's cable trunking (58 mm deep)
CX = .195                                                                 # middle of the control cabinet
FRANKLIN = 'C:/Windows/Fonts/ariblk.ttf'

# one-stroke capitals on a 4 x 6 grid, for everything written by hand
PEN = {'A': '002640 1232', 'B': '0006365443230333413000', 'C': '4536160501103041', 'D': '000626454120 00 0020', 'E': '46060040 0333', 'F': '460600 0333', 'G': '453616050110304143 2343', 'H': '0006 4046 0343', 'I': '2026', 'J': '4641301001', 'K': '0006 4602 1340', 'L': '060040',
       'M': '0006234640', 'N': '00064046', 'O': '100105163645413010', 'P': '00063645443303', 'Q': '100105163645413010 2240', 'R': '00063645443303 2340', 'S': '4536160504424130 1001', 'T': '0646 2026', 'U': '060110304146', 'V': '062046', 'W': '0610233046', 'X': '0046 0640', 'Y': '062346 2320', 'Z': '06460040',
       '0': '100105163645413010', '1': '142620', '2': '0516364544010040', '3': '0516364534234241301001', '4': '30360242', '5': '460603334241301001', '6': '3616050110304142330302', '7': '064610', '8': '1304051636454433130201103041423 3'.replace(' ', ''), '9': '44331304051636454430', '?': '0516364543232 2'.replace('2 2', '22') + ' 2120', '!': '2622 2120', '.': '2021', '/': '0046', '-': '0343', '#': '1016 3036 0242 0444', "'": '2624', '+': '2125 0343', ',': '2110'}


def build(M):
    before = {o.name for o in kit.COL.objects}; PIV = {}; k = Kit90(M, 'wall4', PIV); W = k.face(4.4, F + 1.80, 16.20, 'left'); rnd = random.Random(1995); fix = W.fix
    m = dict(M,
        panel=paint('breaker panel gray', (.300, .325, .330), .44, crinkle=.08, wear=.55, radius=.006, dirt=.40, grime=.55, metal=(.30, .27, .24), chip=.04),
        dead=paint('dead front gray', (.225, .240, .245), .48, wear=.4, dirt=.45, grime=.5, metal=(.32, .30, .27)), breaker=plain('breaker black', (.0125, .0122, .0125), .36, coat=.12, vary=.3),
        sign=paint('sign red', (.44, .020, .014), .34, wear=.25, coat=.25, dirt=.22), signw=plain('sign white', (.66, .65, .61), .42, vary=.10), signk=plain('sign black', (.010, .010, .010), .42), signy=paint('sign yellow', (.70, .40, .018), .42, wear=.2, dirt=.25),
        tapey=plain('hazard yellow', (.66, .37, .014), .46, vary=.25), tapek=plain('hazard black', (.011, .010, .010), .46, vary=.3),
        ext=paint('extinguisher red', (.46, .014, .010), .24, wear=.35, coat=.6, dirt=.15), pipe=metal('emt conduit', (.50, .51, .52), .36, (.33, .33, .33), .05), flex=plain('flexible conduit gray', (.115, .120, .126), .52, vary=.25), zinc=metal('zinc plate', (.56, .55, .50), .36, (.40, .37, .28)),
        paper=plain('yellowed card', (.60, .555, .43), .85, vary=.12), note=plain('white note', (.70, .69, .66), .85, vary=.06), pen=plain('blue ballpoint', (.020, .034, .165), .8), marker=plain('red marker', (.42, .016, .014), .8), rule=plain('form print', (.10, .11, .11), .8),
        fin=metal('heat sink', (.150, .152, .158), .42, (.09, .09, .095)), bone=paint('emergency light beige', (.46, .42, .335), .42, wear=.25, dirt=.35), lampglass=plain('sealed beam glass', (.50, .52, .52), .10, coat=.8), reflector=metal('reflector', (.80, .80, .78), .14),
        board=metal('galvanized backplate', (.46, .47, .46), .42, (.32, .32, .31)), copper=metal('copper', (.80, .36, .18), .3, (.36, .15, .08)), bake=plain('contactor brown', (.045, .026, .018), .42, coat=.2, vary=.25), cream=plain('contactor cream', (.42, .38, .28), .45, vary=.15),
        lit=glow('amber jewel', (1, .40, .06), 3.2), litg=glow('green led', (.15, 1, .30), 2.4), brassy=metal('padlock brass', (.72, .52, .24), .26, (.34, .22, .09)),
        wr=plain('wire red', (.36, .018, .014), .42), wb=plain('wire blue', (.020, .060, .30), .42), wk=plain('wire black', (.012, .012, .013), .42), ww=plain('wire white', (.56, .56, .53), .45), wg=plain('wire green', (.016, .17, .050), .42))

    # ---------- small helpers ----------
    def quads(name, polys, mat, m4):                                       # flat shapes (u, v) lying on a surface, one sided
        bm = bmesh.new()
        for q in polys:
            f = bm.faces.new([bm.verts.new(P(a, b, 0)) for a, b in q]); f.normal_update()
            if f.normal.z < 0: f.normal_flip()
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return place(k.fix(add(name, me, mat)), m4)
    at = lambda u, v, h=0, turn=0: W.mat(u, v, h) @ Matrix.Rotation(-turn, 4, 'Z')
    def hand(s, u, v, h, mat, m4, pen=None, adv=.80, wob=1.0):             # u = left end, v = foot of the line, h = height of a capital
        g = h / 6; w = (pen or h * .105) / 2; out = []; x = u
        for c in s.upper():
            if c == ' ': x += g * 4.2; continue
            sx, sk, dy = g * (1 + rnd.uniform(-.10, .10) * wob), rnd.uniform(.05, .22), rnd.uniform(-.35, .35) * g * wob
            for st in PEN[c].split():
                p = [(x + (int(st[i]) + sk * int(st[i + 1]) + rnd.uniform(-.16, .16) * wob) * sx, v - int(st[i + 1]) * g - dy) for i in range(0, len(st), 2)]
                for (a, b), (c_, d) in zip(p, p[1:]):
                    L = math.hypot(c_ - a, d - b) or 1; ex, ey = (c_ - a) / L * w, (d - b) / L * w; a, b, c2, d2 = a - ex * .7, b - ey * .7, c_ + ex * .7, d + ey * .7
                    out.append([(a - ey, b + ex), (c2 - ey, d2 + ex), (c2 + ey, d2 - ex), (a + ey, b - ex)])
            x += g * ((2.6 if c in '1.!I\',' else 4) + 1.5) * adv / .80
        quads('hand ' + s, out, mat, m4); return x
    def flat(s, u, v, w, h, mat, e, font=FRANKLIN, m4=None, res=1, deep=0):   # printed on a sign: no thickness
        c = bpy.data.curves.new(s, 'FONT'); c.body = s; c.size = 1; c.align_x = c.align_y = 'CENTER'; c.space_line = .86; c.font = bpy.data.fonts.load(font, check_existing=True); c.resolution_u = res; c.extrude = deep / 2; c.fill_mode = 'FRONT'
        t = bpy.data.objects.new(s, c); kit.COL.objects.link(t); me = bpy.data.meshes.new_from_object(t); bpy.data.objects.remove(t)
        lo = [min(p.co[i] for p in me.vertices) for i in (0, 1)]; hi = [max(p.co[i] for p in me.vertices) for i in (0, 1)]; q = min(w / (hi[0] - lo[0]), h / (hi[1] - lo[1]))
        me.transform(Matrix.Diagonal((q, q, 1, 1)) @ Matrix.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, deep / 2))); return place(k.fix(add('flat ' + s, me, mat)), (m4 or W.mat()) @ Matrix.Translation(P(u, v, e)))
    def clip(q, a, b, c):                                                    # keep a*u + b*v <= c
        o = []
        for (x, y), (z, w) in zip(q, q[1:] + q[:1]):
            s, t = a * x + b * y - c, a * z + b * w - c
            if s <= 0: o.append((x, y))
            if s * t < 0: r = s / (s - t); o.append((x + (z - x) * r, y + (w - y) * r))
        return o
    def hazard(u0, u1, v0, v1, h, step=.030, flip=1):                       # a run of black and yellow tape
        W.box('hazard tape', u0, u1, v0, v1, h, h + .0005, m['tapey'], bevel=0); q = []; n = int((u1 - u0 + v1 - v0) / step) + 3
        for i in range(-2 - int((v1 - v0) / step), n):
            x = u0 + i * step; d = v1 - v0; p = [(x, v0), (x + step / 2, v0), (x + step / 2 + d * flip, v1), (x + d * flip, v1)]
            for a in ((1, 0, u1), (-1, 0, -u0), (0, 1, v1), (0, -1, -v0)): p = clip(p, *a) if len(p) > 2 else p
            if len(p) > 2: q.append(p)
        quads('hazard stripes', q, m['tapek'], W.mat(0, 0, h + .0007))
    def pipe(pts, r, mat='pipe', res=5): return fix(tube('conduit', pts, r, m[mat], seg=12 if r > .015 else 8, res=res))
    def nut(u, v, h, r, s=1):                                                # a connector where a conduit enters a box: s = 1 box below, -1 box above
        a = lambda d: (u, v - s * d, h); fix(rod('lock nut', a(0), a(.0055), r * 1.42, m['zinc'], 8)); fix(rod('connector', a(.0055), a(.027), r * 1.22, m['zinc'], 12))
    def coupling(u, v, h, r): fix(rod('coupling', (u, v - .024, h), (u, v + .024, h), r * 1.2, m['zinc'], 12))
    def strap(u, v, h, r, base):                                             # one-piece clamp on a strut
        W.box('strap foot', u - r - .013, u + r + .013, v - .008, v + .008, base, base + .0018, m['zinc'], bevel=0); n = 6; bm = bmesh.new(); R = r + .0014; rows = []
        for i in range(n): q = math.pi * i / (n - 1); rows.append([bm.verts.new(P(u + R * math.cos(q), v + d, h + R * math.sin(q))) for d in (-.008, .008)])
        for z in (0, -1): c = R if z == 0 else -R; e = [bm.verts.new(P(u + c, v + d, base)) for d in (-.008, .008)]; rows.insert(0, e) if z == 0 else rows.append(e)
        for a, b in zip(rows, rows[1:]): bm.faces.new((a[0], a[1], b[1], b[0]))
        o = from_bm('strap', bm, m['zinc'], smooth=True); q = o.modifiers.new('t', 'SOLIDIFY'); q.thickness = .0016; q.offset = 1; fix(o)
        for a in (-1, 1): W.screw(u + a * (r + .0085), v, .0036, base + .0018)
    def screw(u, v, r=.0052, h=0):
        a = (u * 37 + v * 91) % 3.1; fix(lathe('screw', 0, 0, [(r, -.0002), (r * .82, .0014), (0, .0016)], M['steel'], 8), u, v, h, a); quads('cross', [[(-x, -y), (x, -y), (x, y), (-x, y)] for x, y in ((r * .56, r * .13), (r * .13, r * .56))], M['dark'], at(u, v, h + .00165, a))
    W.screw = screw                                                          # (the kit's own is finer than this wall can afford)
    def stud(u, v, h0, h1, r, mat): fix(lathe('stud', 0, 0, [(r, h0), (r * .9, h1), (0, h1)], mat, 6), u, v)
    def flange(u, h, r): fix(place(lathe('floor flange', 0, 0, [(r, .012), (r * 1.35, .012), (r * 1.45, .005), (r * 2.1, .003), (r * 2.15, 0), (r, 0)], m['zinc'], 12), Matrix.Translation(P(u, FLOOR, h)) @ Matrix.Rotation(-HV, 4, 'X')))

    def tape(s, u, v, w=None, h=.0205, t=None):                              # the desk's blue label tape with fewer corners in its letters
        w = w or .0118 * len(s) * h / .0205 + .017; e = W.top if t is None else t; x = at(u, v, e, ((u * 53 + v * 17) % 1 - .5) * .03)
        place(k.fix(box('tape', -w / 2, w / 2, -h / 2, h / 2, 0, .0007, m['tape'], bevel=0)), x); flat(s, 0, 0, (w - .011) * .86, h * .52, m['raised'], .0011, TAPE, x)
    W.tape = tape; W.word = lambda s, u, v, h=.0072, w=.060, c=None, t=None: flat(s, u, v, w * .86, h * .86, c or m['print'], (W.top if t is None else t) + .0002, LABEL)

    # ---------- breaker panel ----------
    U0, U1, V1, D = -.440, -.050, 1.000, .125; a0, a1, b0, b1 = -.402, -.088, .055, .868        # the box, and the opening in its front
    W.box('panel tub', U0 + .003, U1 - .003, .003, V1 - .003, 0, D, m['panel'], bevel=.002)
    for q in ((U0, U1, 0, b0), (U0, U1, b1, V1), (U0, a0, b0, b1), (a1, U1, b0, b1)): W.box('panel trim', *q, D, D + .0060, m['panel'], bevel=0)
    for q in ((a0, a1, b0, b0 + .0022), (a0, a1, b1 - .0022, b1), (a0, a0 + .0022, b0, b1), (a1 - .0022, a1, b0, b1)): W.box('panel return', *q, D, D + .0085, m['panel'], bevel=.0008, seg=1)
    W.box('dead front', a0 + .002, a1 - .002, b0 + .002, b1 - .002, D, D + .0012, m['dead'], bevel=0); T = D + .0012
    for u in (U0 + .014, U1 - .014):
        for v in (.018, .345, .655, V1 - .018): W.screw(u, v, .0062, D + .0060)
    uc = (a0 + a1) / 2
    # the main breaker
    W.box('main breaker', uc - .054, uc + .054, .074, .214, T, T + .019, m['breaker'], bevel=.0025); W.box('main window', uc - .030, uc + .030, .112, .176, T + .0190, T + .0196, m['tapek'], bevel=0); W.box('main raised', uc - .047, uc + .047, .080, .100, T + .0188, T + .0200, m['breaker'], bevel=.0008, seg=1)
    fix(box('main handle', -.021, .021, -.0115, .0115, 0, .024, m['breaker'], bevel=.0025, seg=2, taper=(-.003, -.002)), uc, .130, T + .0190); flat('200', uc, .130, .022, .0085, m['signw'], T + .0432); flat('ON', uc - .040, .128, .010, .0055, m['signw'], T + .0193); flat('OFF', uc - .040, .162, .013, .0055, m['signw'], T + .0193); flat('MAIN  200 A', uc, .090, .066, .0075, m['signw'], T + .0202)
    for s in (-1, 1):
        for v in (.084, .204): W.screw(uc + s * .045, v + (.0 if v > .1 else .022), .0040, T + .019)
    # two groups of branch breakers
    P_ = .0252; rows = [.236 + i * P_ + (.024 if i > 12 else 0) for i in range(20)]; off, blank, pair = {8, 31}, {34, 37, 39}, {5: 7, 16: 18, 21: 23, 28: 30}
    for g0, g1 in ((rows[0], rows[12] + P_), (rows[13], rows[19] + P_)): W.box('breaker bay', uc - .0745, uc + .0745, g0 - .004, g1 + .004, T, T + .0014, m['tapek'], bevel=0)
    nums, rate, wins = [], [], []
    for i, v0 in enumerate(rows):
        for s in (-1, 1):
            n = 2 * i + (1 if s < 0 else 2); v = v0 + P_ / 2; u = uc + s * .0365; e = T + .0014
            hand(str(n), uc + s * .087 - (.004 if n > 9 else .002), v + .0034, .0066, m['signw'], W.mat(0, 0, T + .0002), .0010, wob=.15)
            if n in blank: W.box('filler plate', u - .0345, u + .0345, v - .0117, v + .0117, e, e + .0035, m['dead'], bevel=.0008, seg=1); continue
            W.box('breaker', u - .0345, u + .0345, v - .0119, v + .0119, e, e + .0125, m['breaker'], bevel=.0013, seg=1)
            k_ = -1 if n in off else 1; x = uc + s * (.0245 - .0055 * k_)             # on: toward the middle
            wins.append([(uc + s * .0095, v - .0062), (uc + s * .0385, v - .0062), (uc + s * .0385, v + .0062), (uc + s * .0095, v + .0062)])
            fix(box('breaker handle', -.0052, .0052, -.0050, .0050, 0, .0125, m['breaker'], bevel=0, taper=(-.0018, -.0008)), x, v, e + .0125)
            quads('on mark', [[(uc + s * (.0345 if k_ > 0 else .0112) + d, v + y) for d, y in ((-.0014, -.0035), (.0014, -.0035), (.0014, .0035), (-.0014, .0035))]], m['signw'] if k_ > 0 else m['marker'], W.mat(0, 0, e + .0129))
            hand('15' if n in (9, 10, 13, 24) else '40' if n in pair or n in pair.values() else '20', uc + s * .0535 - .0040, v + .0030, .0060, m['signw'], W.mat(0, 0, e + .0127), .0009, wob=0)
            if n in pair: W.box('handle tie', x - .0042, x + .0042, v - .0052, v + P_ + .0052, e + .0205, e + .0268, m['breaker'], bevel=.0010, seg=1)
    quads('breaker wells', wins, m['dead'], W.mat(0, 0, T + .0014 + .0127))
    fix(box('lock-on clip', -.0095, .0095, -.0072, .0072, .0126, .0290, m['redcap'], bevel=.0016, seg=2), uc - .0190, rows[9] + P_ / 2, T + .0014)      # EXIT SIGNS must stay on: a red clip over the handle
    flat('DINK DONK ELECTRIC', uc, .834, .150, .0105, m['rule'], T + .0003)
    # the door, open: hinge on the left, its inside turned to the room
    Dw, Dh = a1 - a0 + .010, b1 - b0 + .010; vm = (b0 + b1) / 2; door = W.mat(a0 - .008, vm, D + .0100) @ Matrix.Rotation(-math.radians(122), 4, 'Y'); dfix = lambda o: place(k.fix(o), door)
    dfix(box('panel door', .004, Dw, -Dh / 2, Dh / 2, 0, .0016, m['panel'], bevel=0))
    for q in ((.004, Dw, -Dh / 2, -Dh / 2 + .0016), (.004, Dw, Dh / 2 - .0016, Dh / 2), (Dw - .0016, Dw, -Dh / 2, Dh / 2), (.004, .0056, -Dh / 2, Dh / 2)): dfix(box('door lip', *q, -.0105, .0008, m['panel'], bevel=.0005, seg=1))
    for y in (-.30, 0, .30): dfix(rod('hinge', (0, y - .030, -.0010), (0, y + .030, -.0010), .0042, m['zinc'], 12)); dfix(box('hinge leaf', 0, .020, y - .028, y + .028, -.0014, 0, m['zinc'], bevel=0)); W.box('hinge leaf', a0 - .010, a0 + .0005, vm + y - .028, vm + y + .028, D + .0060, D + .0078, m['zinc'], bevel=0)
    dfix(lathe('door lock', Dw - .024, 0, [(0, .0070), (.0100, .0070), (.0112, .0055), (.0112, .0016), (0, .0016)], m['chrome'], 22)); dfix(box('lock cam', Dw - .030, Dw - .003, -.0060, .0060, -.0050, -.0030, m['zinc'], bevel=.0008, seg=1)); dfix(rod('cam nut', (Dw - .024, 0, -.0090), (Dw - .024, 0, 0), .0062, m['zinc'], 6))
    ins = door @ Matrix.Translation(P(Dw / 2, 0, 0)) @ Matrix.Rotation(math.pi, 4, 'Y'); card = lambda o, h=0: place(k.fix(o), ins @ Matrix.Translation(P(0, -.085, h)))
    cw, ch = .1210, .2550; card(box('directory card', -cw, cw, -ch, ch, .0004, .0010, m['paper'], bevel=0))
    for q in ((-cw - .007, cw + .007, ch - .003, ch + .010), (-cw - .007, -cw + .003, -ch, ch), (cw - .003, cw + .007, -ch, ch)): card(box('card holder', *q, .0004, .0026, m['zinc'], bevel=.0006, seg=1))
    cm = ins @ Matrix.Translation(P(0, -.085, .0013)); r0, rp = -.186, .0212; line = lambda a, b, c, d: [(a, b), (c, b), (c, d), (a, d)]
    flat('CIRCUIT DIRECTORY', 0, -.236, .170, .0125, m['rule'], 0, m4=cm); flat('PANEL', -.093, -.2115, .030, .0060, m['rule'], 0, m4=cm); flat('FED FROM', .018, -.2115, .040, .0060, m['rule'], 0, m4=cm); hand('LP-2', -.070, -.207, .0100, m['pen'], cm); hand('MSB BSMT', .044, -.207, .0085, m['pen'], cm)
    quads('form lines', [line(-.114, r0 + i * rp - .0003, .114, r0 + i * rp + .0003) for i in range(21)] + [line(x - .0003, r0, x + .0003, r0 + 20 * rp) for x in (-.114, -.0975, 0, .0165, .114)], m['rule'], cm)
    what = ['PROJECTOR', 'SOUND RACK', 'BLOWER', 'AMPS', 'XENON', 'PLATTERS', '', 'BENCH', 'BOOTH LTS', 'BOOTH PLUGS', 'HOUSE LTS N', 'HOUSE LTS S', 'AISLE LTS', 'CURTAIN', 'EXHAUST', 'A/C 1', 'EXIT + EMERG', '', 'EXIT SIGNS', 'MARQUEE', 'A/C 2', 'NEON', '', 'BOX OFFICE', 'LOBBY N', 'ICE MACH', 'LOBBY S', 'POPCORN', 'SODA', '', '???', 'ARCADE', 'RESTROOMS', '', 'JANNY CLOSET', 'SNOW MACH', '', 'FIRE PANEL', '', 'SPARE']
    for i, s in enumerate(what):
        c, r = i % 2, i // 2; x = -.114 if c == 0 else 0; y = r0 + (r + 1) * rp; hand(str(i + 1), x + .0040, y - .0055, .0070, m['rule'], cm, .0009, wob=.1)
        if s: hand(s, x + .0205, y - .0050 + rnd.uniform(-.001, .001), min(.0100, .0092 * 11.2 / max(8, len(s))), m['marker'] if s in ('???', 'EXIT SIGNS') else m['pen'], cm, .00115)
        elif i + 1 in pair.values(): quads('ditto', [line(x + .050 + d, y - .0130, x + .0513 + d, y - .0060) for d in (0, .005)], m['pen'], cm)
    quads('crossed out', [[(.020, r0 + 18.42 * rp), (.080, r0 + 18.52 * rp), (.080, r0 + 18.60 * rp), (.020, r0 + 18.50 * rp)]], m['marker'], cm)
    nm = ins @ Matrix.Translation(P(.010, .272, .0012)) @ Matrix.Rotation(.05, 4, 'Z'); place(k.fix(box('note', -.070, .070, -.046, .046, 0, .0004, m['note'], bevel=0)), nm); q = nm @ Matrix.Translation((0, 0, .0006))
    hand("A/C 2 TRIPS", -.060, -.018, .0145, m['marker'], q); hand('WHEN POPCORN', -.061, .006, .0125, m['marker'], q); hand('IS ON !!', -.060, .031, .0145, m['marker'], q); [place(k.fix(box('masking tape', -.017, .017, -.008, .008, .0004, .0008, m['masking'], bevel=0)), nm @ Matrix.Translation(P(x, -.045, 0)) @ Matrix.Rotation(t, 4, 'Z')) for x, t in ((-.060, .5), (.058, -.4))]
    # what is written on the front
    W.tape('PANEL LP-2', uc, .029, h=.0205, t=D + .0060); fix(box('masking strip', -.120, .120, -.0125, .0125, 0, .0004, m['masking'], bevel=0), uc - .004, .912, D + .0060, .012); hand('NO. 24 BOX OFFICE - ASK FIRST', -.114, .0062, .0112, m['pen'], at(uc - .004, .912, D + .0066, .012), adv=.66)

    # ---------- control cabinet ----------
    A0, A1, C1, E = -.025, .415, .965, .150; t = E + .0040
    W.box('cabinet', A0 + .004, A1 - .004, .004, C1 - .004, 0, E, M['gun'], bevel=.004); W.box('cabinet door', A0, A1, 0, C1, E + .0006, t, M['gun'], bevel=.0022)
    for v in (.130, .815): fix(rod('cabinet hinge', (A1 + .0028, v - .035, E + .001), (A1 + .0028, v + .035, E + .001), .0052, M['steel'], 14))
    for v in (.085, .455, .880): fix(lathe('latch', 0, 0, [(0, 0), (.0090, 0), (.0090, .0016), (.0076, .0030), (0, .0030)], M['chrome'], 11), A0 + .0130, v, t); fix(box('latch slot', -.0055, .0055, -.0010, .0010, .0030, .0034, M['dark'], bevel=0), A0 + .0130, v, t, .5 + v)
    W.box('name plate', CX - .190, CX + .130, .012, .047, t, t + .0016, M['black'], bevel=.0006, seg=1)
    flat('DINK DONK ELECTRIC', CX - .030, .0225, .230, .0110, m['signw'], t + .0018); flat('POWER CONTROL   LC-2', CX - .030, .0385, .140, .0066, m['signw'], t + .0018)
    fix(lathe('jewel rim', 0, 0, [(0, 0), (.0125, 0), (.0125, .003), (.0100, .0055), (0, .0055)], M['chrome'], 16), CX + .165, .0295, t); fix(lathe('jewel', 0, 0, [(.0092, .0050), (.0088, .0082), (.0055, .0112), (0, .0122)], m['lit'], 20), CX + .165, .0295, t)
    # cataclysm and frame rate
    W.panel(CX - .195, CX + .195, .055, .408, M['blue'], .0030, h=t, inset=.0120); W.tape('CATACLYSM', CX, .0790, h=.0225)
    for u, name, a, b in ((-.125, 'Cataclysm sound', 'QUAKE', 'SOUND'), (0, 'Cataclysm shake: lobby', 'SHAKE', 'LOBBY'), (.125, 'Cataclysm shake: auditorium', 'SHAKE', 'HALL')):
        u += CX; W.knob(name, u, .1500, r=.0255, h=.0220); W.word('OFF', u - .0310, .1835, .0058, .022); W.word('MAX', u + .0310, .1835, .0058, .022); W.tape(a, u, .2085, .078); W.tape(b, u, .2305, .078)
    W.box('engraved line', CX - .176, CX + .176, .2520, .2532, W.top, W.top + .0002, M['print'], bevel=0)
    u, v = CX - .116, .3260; W.pointer('Frame rate', u, v, 3, r=.0245, h=.0190, sweep=.95)
    for a, s in ((-.95, '30'), (0, '60'), (.95, 'MAX')): W.word(s, u + .0480 * math.sin(a) * (1.10 if a else 1), v - .0470 * math.cos(a), .0082, .028)
    W.tape('FRAME RATE', u + .004, .3790, .137); W.text('display power', CX + .078, .3100, .196, .046, 20, 2, 'vfd'); W.tape('POWER', CX + .078, .3790)
    def push(n, u, v, r):                                                   # the kit's button with a lighter collar
        W.button(n, u, v, r, M['redcap'], .0115)
        for o in [o for o in kit.COL.objects if o.name.startswith('collar') and o.get('atlas') == k.atlas and abs((o.matrix_world.translation - (W.mat(u, v, W.top)).translation).length) < .001]: bpy.data.objects.remove(o)
        fix(lathe('ring', 0, 0, [(r * 1.32, 0), (r * 1.24, .0044), (r * 1.06, .0044), (r * 1.04, .0004)], M['plastic'], 16), u, v, W.top)
    # the guarded section: red covers inside hazard tape
    g0, g1, h0, h1, b = CX - .195, CX + .195, .4200, .8080, .0190; e = t
    hazard(g0, g1, h0, h0 + b, e); hazard(g0, g1, h1 - b, h1, e); 
    for x in (g0, g1 - b): hazard(x, x + b, h0 + b, h1 - b, e)
    W.panel(g0 + b + .003, g1 - b - .003, h0 + b + .003, h1 - b - .003, M['beige'], .0030, h=t, inset=.0100); W.word('LIFT COVER, THEN PRESS', CX, .4590, .0125, .230, M['ink'])
    for r, row in enumerate(((('Empty the lobby', 'EMPTY', 'LOBBY'), ('Empty the auditorium', 'EMPTY', 'HALL'), ('Empty both rooms', 'EMPTY', 'BOTH')), (('Undo the scene settings: lobby', 'UNDO', 'LOBBY'), ('Undo the scene settings: auditorium', 'UNDO', 'HALL'), ('Reset all', 'RESET', 'ALL')))):
        for i, (n, a, c) in enumerate(row): u, v = CX + (i - 1) * .1120, .5080 + r * .1560; push(n, u, v, .0125); W.cover(n, u, v, .0420, .0500); W.tape(a, u, v + .0480, .078); W.tape(c, u, v + .0700, .078)
    W.box('printed line', CX - .150, CX + .150, .6095, .6105, W.top, W.top + .0002, M['ink'], bevel=0)
    # below: louvers and the warning
    for i in range(5):
        v = .840 + i * .0215; W.box('louver gap', CX - .186, CX - .022, v - .0010, v + .0060, t, t + .0003, M['dark'], bevel=0); bm = bmesh.new(); L = [(v - .0085, 0), (v - .0065, .0040), (v + .0010, .0085), (v + .0022, .0085), (v + .0010, .0070), (v - .0010, 0)]
        A = [[bm.verts.new(P(x, y, z)) for y, z in L] for x in (CX - .186, CX - .022)]; bm.faces.new(A[0]); bm.faces.new(A[1])
        for j in range(6): q = (j + 1) % 6; bm.faces.new((A[0][j], A[0][q], A[1][q], A[1][j]))
        fix(from_bm('louver', bm, M['gun'], bevel=.0004, seg=1), 0, 0, t)
    def sign(u, v, w, h, e, head, top, body, base, ink, tilt=0):               # an old enamel sign: colored head, plain body
        x = at(u, v, e, tilt); place(k.fix(box('sign', -w / 2, w / 2, -h / 2, h / 2, 0, .0012, base, bevel=.0005, seg=1)), x); k_ = h * .34; quads('sign head', [[(-w / 2 + .003, -h / 2 + .003), (w / 2 - .003, -h / 2 + .003), (w / 2 - .003, -h / 2 + k_), (-w / 2 + .003, -h / 2 + k_)]], head, x @ Matrix.Translation((0, 0, .0014)))
        flat(top[0], 0, -h / 2 + .0015 + k_ / 2, w * .80, k_ * .56, top[1], .0016, m4=x); flat(body, 0, k_ / 2, w * .86, h * .50, ink, .0014, m4=x)
        for a in (-1, 1): [place(k.fix(rod('rivet', (a * (w / 2 - .0065), c * (h / 2 - .0065), .001), (a * (w / 2 - .0065), c * (h / 2 - .0065), .0026), .0026, M['steel'], 6)), x) for c in (-1, 1)]
    sign(CX + .096, .8840, .176, .114, t, m['signk'], ('CAUTION', m['signy']), 'THESE BUTTONS\nCLEAR THE ROOM\nFOR EVERYONE', m['signy'], m['signk'])

    # ---------- house light dimmer ----------
    R = .540; d0, d1, w0, w1 = .140, .500, R - .098, R + .098
    W.box('dimmer', w0, w1, d0, d1, 0, .062, M['black'], bevel=.003); W.box('fin base', w0 + .008, w1 - .008, d0 + .010, d0 + .242, .062, .070, m['fin'], bevel=.001, seg=1)
    for i in range(13): x = w0 + .0125 + i * (w1 - w0 - .025) / 12; W.box('cooling rib', x - .0017, x + .0017, d0 + .010, d0 + .242, .0695, .112, m['fin'], bevel=.0006, seg=1)
    W.panel(w0 + .006, w1 - .006, d0 + .254, d1 - .006, M['black'], .0025, h=.062, inset=.010); flat('HOUSE LIGHTS', R - .012, d0 + .281, .118, .0105, m['signw'], W.top + .0002); flat('DIMMER 2.4 KW', R - .012, d0 + .300, .090, .0070, m['signw'], W.top + .0002)
    fix(lathe('led rim', 0, 0, [(0, 0), (.0056, 0), (.0056, .0014), (.0040, .0020), (0, .0020)], M['plastic'], 18), w1 - .026, d0 + .282, W.top); fix(lathe('led', 0, 0, [(.0034, .0018), (.0028, .0044), (0, .0056)], m['litg'], 14), w1 - .026, d0 + .282, W.top)
    x = at(R, d0 + .327, W.top + .0002, .02); place(k.fix(box('hot label', -.052, .052, -.0095, .0095, 0, .0004, m['signy'], bevel=0)), x); flat('HOT SURFACE', 0, 0, .092, .0100, m['signk'], .0006, m4=x)
    fix(rod('nipple', (A1 - .004, .440, .036), (w0, .440, .036), .0135, m['pipe'], 18)); fix(rod('lock nut', (A1 - .004, .440, .036), (A1 + .004, .440, .036), .0195, m['zinc'], 8)); fix(rod('lock nut', (w0 - .006, .440, .036), (w0, .440, .036), .0195, m['zinc'], 8))

    # ---------- extinguisher, its sign, the emergency light, the bell ----------
    s0, s1 = .548, .752; W.box('extinguisher sign', R - .076, R + .076, s0, s1, 0, .0012, m['signw'], bevel=.0005, seg=1); q = []
    for i in range(-22, 44):
        a = R - .073 + i * .0125 - .06; p = [(a, s0 + .003), (a + .0062, s0 + .003), (a + .0062 + .198, s0 + .201), (a + .198, s0 + .201)]
        for c in ((1, 0, R + .073), (-1, 0, -R + .073), (0, 1, s1 - .003), (0, -1, -s0 - .003)): p = clip(p, *c) if len(p) > 2 else p
        if len(p) > 2: q.append(p)
    quads('sign stripes', q, m['sign'], W.mat(0, 0, .0014)); quads('sign field', [[(R - .060, s0 + .016), (R + .060, s0 + .016), (R + .060, s1 - .016), (R - .060, s1 - .016)]], m['sign'], W.mat(0, 0, .0016))
    flat('FIRE', R, s0 + .050, .098, .040, m['signw'], .0018); flat('EXTINGUISHER', R, s0 + .084, .108, .013, m['signw'], .0018); quads('arrow', [[(R - .015, s0 + .102), (R + .015, s0 + .102), (R + .015, s0 + .138), (R - .015, s0 + .138)], [(R - .034, s0 + .138), (R + .034, s0 + .138), (R, s0 + .176)]], m['signw'], W.mat(0, 0, .0018))
    x0, h_, vt = R, .083, .905; up = Matrix.Translation(P(x0, 1.300, h_)) @ Matrix.Rotation(-HV, 4, 'X'); e_ = lambda o: fix(place(o, up)); r = .0600        # local z runs up the bottle
    e_(lathe('bottle', 0, 0, [(0, .010), (r * .90, .010), (r * .93, 0), (r, .004), (r, .330), (r * .985, .345), (r * .90, .366), (r * .70, .384), (r * .42, .394), (r * .30, .397), (r * .30, .408), (0, .408)], m['ext'], 40))
    e_(lathe('valve', 0, 0, [(0, .404), (.0215, .404), (.0215, .420), (.0150, .424), (.0150, .452), (0, .454)], m['zinc'], 24))
    fix(box('valve body', -.013, .013, -.018, .012, -.014, .030, m['zinc'], bevel=.003), x0, vt - .036, h_)
    for a, y, z in ((0, -.021, .030), (-.24, -.040, .034)): o = box('lever', -.0085, .0085, -.0030, .0030, -.026, .082, M['black'], bevel=.0018, seg=2); fix(place(o, Matrix.Translation(P(x0, vt - .034 + y, h_)) @ Matrix.Rotation(a, 4, 'X')))
    fix(lathe('gauge', 0, 0, [(0, 0), (.0150, 0), (.0150, .0070), (.0135, .0082), (0, .0082)], m['zinc'], 24), x0, vt - .018 + .012, h_ + .028); fix(lathe('gauge face', 0, 0, [(0, .0084), (.0125, .0084), (0, .0085)], m['signw'], 24), x0, vt - .006, h_ + .028); quads('gauge green', [[(-.004, -.0100), (.004, -.0100), (.0025, -.0060), (-.0025, -.0060)]], m['wg'], at(x0, vt - .006, h_ + .0368)); quads('gauge needle', [[(-.0006, .002), (.0006, .002), (.0002, -.0095), (-.0002, -.0095)]], m['signk'], at(x0, vt - .006, h_ + .0370, .12))
    pipe([(x0 + .012, vt - .034, h_), (x0 + .052, vt - .034, h_ + .004), (x0 + .079, vt + .010, h_ + .008), (x0 + .080, vt + .120, h_ + .010), (x0 + .077, vt + .215, h_ + .012)], .0085, 'wk', 8); fix(rod('nozzle', (x0 + .077, vt + .205, h_ + .012), (x0 + .076, vt + .290, h_ + .012), .0100, M['plastic'], 16, r2=.0150))
    fix(rod('hose collar', (x0 + .011, vt - .034, h_), (x0 + .026, vt - .034, h_ + .001), .0115, m['zinc'], 14)); ring = [(x0 - .013, vt - .064, h_ + .038), (x0 - .026, vt - .062, h_ + .044), (x0 - .034, vt - .045, h_ + .044), (x0 - .024, vt - .036, h_ + .042), (x0 - .013, vt - .046, h_ + .040)]; pipe(ring, .0011, 'zinc'); fix(rod('pin', (x0 - .015, vt - .0645, h_ + .038), (x0 + .012, vt - .0645, h_ + .038), .0019, m['zinc'], 8))
    def wrap(rad, a, z0, z1, mat, nm, th=.0008):                             # a label or strap around the bottle
        n = 18; bm = bmesh.new(); A = [[bm.verts.new((rad * math.sin(q), -rad * math.cos(q), z)) for z in (z0, z1)] for q in [-a + 2 * a * i / n for i in range(n + 1)]]
        for p, q in zip(A, A[1:]): bm.faces.new((p[0], q[0], q[1], p[1]))
        return e_(from_bm(nm, bm, mat, smooth=True))
    wrap(r + .0007, 1.15, .150, .300, m['signw'], 'bottle label'); wrap(r + .0010, 1.15, .264, .292, m['signk'], 'bottle label head'); wrap(r + .0024, math.pi, .096, .114, m['zinc'], 'bracket strap')
    lm = lambda y: up @ Matrix.Translation((0, -r - .0018, y)) @ Matrix.Rotation(HV, 4, 'X'); FM = W.mat()
    def bend(o):                                                            # print follows the round bottle
        for v in o.data.vertices: a = v.co.x / r; v.co = ((r + v.co.z) * math.sin(a), v.co.y, (r + v.co.z) * math.cos(a) - r)
        return o
    o = flat('A B C', 0, 0, .040, .0125, m['signw'], 0, m4=Matrix()); o.data.transform(o.matrix_world); o.matrix_world = Matrix(); bend(o); place(o, FM @ lm(.278))
    place(bend(quads('small print', [[(a, y), (b, y), (b, y + .0024), (a, y + .0024)] for i, w_ in enumerate((5, 4, 5, 3, 0, 5, 5, 4)) for y in [-.040 + i * .0095] for a, b in [(-.030 + z * .012, -.018 + z * .012) for z in range(w_)]], m['signk'], Matrix())), FM @ lm(.200))
    W.box('bracket', x0 - .020, x0 + .020, .930, 1.335, 0, .0035, m['zinc'], bevel=.001, seg=1); W.box('bracket arm', x0 - .018, x0 + .018, 1.195, 1.213, .0030, h_ - r + .001, m['zinc'], bevel=.001, seg=1); W.box('bracket foot', x0 - .018, x0 + .018, 1.3005, 1.3040, .0030, h_ + .030, m['zinc'], bevel=.001, seg=1); W.box('strap clip', x0 - .009, x0 + .009, 1.186, 1.204 + .018, h_ + r + .0010, h_ + r + .0075, m['zinc'], bevel=.0015, seg=2)
    x = at(x0 - .032, vt + .030, h_ + .0545, -.10); place(k.fix(box('service tag', -.019, .019, -.004, .058, .0085, .0091, m['signy'], bevel=0)), x); [hand(s, -.015, .0205 + i * .0125, .0085, m['pen'], x @ Matrix.Translation((0, 0, .0094)), .0009) for i, s in enumerate(('3/96', '4/97', '3/98', 'OK'))]; pipe([(x0 - .031, vt - .044, h_ + .043), (x0 - .032, vt + .000, h_ + .060), (x0 - .032, vt + .028, h_ + .0632)], .0007, 'ww')
    # emergency light: battery box, two sealed beams
    l0, l1, y0, y1 = .428, .644, -.165, -.030; W.box('emergency light', l0, l1, y0, y1, 0, .092, m['bone'], bevel=.006, seg=3); W.box('emergency cover', l0 + .010, l1 - .010, y0 + .010, y1 - .010, .0915, .0945, m['bone'], bevel=.0012, seg=2)
    flat('EMERGENCY LIGHT', R + .010, y0 + .040, .120, .0085, m['sign'], .0947); fix(lathe('test led', 0, 0, [(0, 0), (.0050, 0), (.0048, .003), (0, .0052)], m['redcap'], 14), l0 + .030, y0 + .045, .0945)
    for i in range(5): W.box('vent', l0 + .040, l1 - .040, y1 - .046 + i * .0065, y1 - .0435 + i * .0065, .0945, .0948, M['dark'], bevel=0)
    for s, yaw, pitch in ((-1, .42, .30), (1, -.35, .36)):
        u = R - .004 + s * .062; fix(rod('swivel', (u, y0 + .002, .046), (u, y0 - .020, .046), .0095, M['black'], 16)); fix(lathe('swivel ball', 0, 0, [(0, -.011), (.0075, -.008), (.011, 0), (.0075, .008), (0, .011)], M['black'], 16), u, y0 - .024, .046)
        fix(rod('stalk', (u, y0 - .024, .043), (u, y0 - .062, .036), .0062, M['black'], 10)); hd = W.mat(u, y0 - .078, .060) @ Matrix.Rotation(-yaw * 1, 4, 'Y') @ Matrix.Rotation(pitch, 4, 'X'); R_ = .0430
        place(k.fix(lathe('beam housing', 0, 0, [(0, -.030), (.018, -.029), (.034, -.018), (R_ * .97, .004), (R_, .010), (R_, .0215), (R_ * .93, .0235), (R_ * .90, .0190)], m['bone'], 24)), hd); place(k.fix(lathe('beam glass', 0, 0, [(R_ * .915, .0190), (R_ * .60, .0225), (0, .0250)], m['lampglass'], 28)), hd)
        for d in range(-3, 4): b_ = math.sqrt(max(0, .036 ** 2 - (d * .0105) ** 2)); place(k.fix(box('beam flute', d * .0105 - .0007, d * .0105 + .0007, -b_, b_, .0195, .0251 - .0040 * (d * .0105 / .038) ** 2, m['lampglass'], bevel=0)), hd)
    pipe([(R - .004, y0, .024), (R - .004, TRUNK, .024)], .0085); nut(R - .004, y0, .024, .0085)
    # the bell
    u, v = -.560, -.215; W.box('bell box', u - .042, u + .042, v - .042, v + .042, 0, .036, m['sign'], bevel=.003); fix(lathe('gong', 0, 0, [(.0755, .040), (.0785, .039), (.0785, .043), (.0740, .056), (.0600, .068), (.0380, .0755), (.0140, .0780), (0, .0782)], m['ext'], 40), u, v); fix(lathe('gong back', 0, 0, [(0, .0415), (.0745, .0415), (.0750, .0412)], M['dark'], 40), u, v); fix(lathe('gong nut', 0, 0, [(0, .0775), (.0085, .0775), (.0080, .0830), (0, .0845)], M['chrome'], 6), u, v); fix(rod('gong post', (u, v, .034), (u, v, .070), .006, m['zinc'], 10)); pipe([(u, v - .042, .020), (u, TRUNK, .020)], .0085); nut(u, v - .042, .020, .0085)

    # ---------- the locked disconnect switch, under the panel ----------
    p0, p1, q0, q1, G = -.385, -.150, 1.095, 1.465, .120; W.box('disconnect', p0, p1, q0, q1, 0, G, m['panel'], bevel=.003); W.box('disconnect cover', p0 - .003, p1 + .003, q0 - .003, q1 + .003, G - .006, G + .0040, m['panel'], bevel=.003); W.box('cover hump', p0 + .022, p1 - .022, q0 + .022, q1 - .022, G + .0035, G + .0085, m['panel'], bevel=.0040, seg=2)
    sign((p0 + p1) / 2, q0 + .128, .150, .105, G + .0085, m['sign'], ('DANGER', m['signw']), 'HIGH VOLTAGE\nKEEP OUT', m['signw'], m['signk']); fix(box('masking strip', -.075, .075, -.011, .011, 0, .0004, m['masking'], bevel=0), (p0 + p1) / 2, q0 + .222, G + .0085, -.02); hand('OLD CARBON ARC', (p0 + p1) / 2 - .070, q0 + .2275, .0110, m['pen'], W.mat(0, 0, G + .0091), adv=.74)
    W.box('hasp', (p0 + p1) / 2 - .012, (p0 + p1) / 2 + .012, q1 - .046, q1 + .014, G + .0085, G + .0110, m['zinc'], bevel=.001, seg=1)
    hu, hv = p1 + .014, q0 + .085; fix(rod('handle hub', (p1, hv, .070), (hu + .006, hv, .070), .021, M['black'], 24)); arm = Matrix.Translation(P(hu, hv, .070)) @ Matrix.Rotation(math.radians(-22), 4, 'X')               # the lever at the side points down: off
    fix(place(box('handle arm', -.0035, .0035, -.012, .120, -.0095, .0095, m['zinc'], bevel=.002), arm)); fix(place(box('handle grip', -.0085, .0085, .085, .150, -.0125, .0125, m['redcap'], bevel=.005, seg=3), arm))
    flat('OFF', p1 - .040, q0 + .046, .026, .0100, m['signk'], G + .0088); flat('LOCKED', (p0 + p1) / 2 - .030, q0 + .046, .060, .0100, m['sign'], G + .0088)
    # a chain from the grip through the hasp, shut with a padlock
    hs = Vector(((p0 + p1) / 2, q1 - .004, G + .0135)); end = arm @ Vector(P(0, .076, .010)); end = Vector((end.x, -end.y, end.z)); A = [Vector((hu + .002, end.y, end.z + .008)), Vector((hu - .004, end.y + .070, G + .020)), Vector((hu - .050, end.y + .150, G + .024)), Vector((hs.x + .046, hs.y + .014, G + .021)), Vector((hs.x + .006, hs.y + .004, G + .0165))]
    w = [A[0]] + A + [A[-1]]; path = [.5 * (2 * b + (c - a) * t_ + (2 * a - 5 * b + 4 * c - d) * t_ * t_ + (3 * b - a - 3 * c + d) * t_ ** 3) for a, b, c, d in zip(w, w[1:], w[2:], w[3:]) for t_ in [i / 30 for i in range(30)]] + [A[-1]]
    step, run, j, last = .0162, 0, 0, path[0]
    def link(c, d, turn):
        d = Vector((d.x, -d.y, d.z)).normalized(); mt = Matrix.Translation(P(*c)) @ d.to_track_quat('X', 'Z').to_matrix().to_4x4() @ Matrix.Rotation(turn, 4, 'X'); pts = [((.0065 if math.cos(q) > 0 else -.0065) * (abs(math.cos(q)) > .01) + .0052 * math.cos(q), .0052 * math.sin(q), 0) for q in [2 * math.pi * (i + .5) / 8 for i in range(9)]]
        bm = bmesh.new(); rr = .0017; N = 8; Rg = []
        for i in range(N):
            a_, b_, c_ = (Vector(pts[(i + z) % N]) for z in (-1, 0, 1)); tn = (c_ - a_).normalized(); sd = tn.cross(Vector((0, 0, 1))); Rg.append([bm.verts.new(b_ + sd * rr * math.cos(y) + Vector((0, 0, rr * math.sin(y)))) for y in [2 * math.pi * z / 4 for z in range(4)]])
        for i in range(N):
            for z in range(4): bm.faces.new((Rg[i][z], Rg[(i + 1) % N][z], Rg[(i + 1) % N][(z + 1) % 4], Rg[i][(z + 1) % 4]))
        fix(place(from_bm('chain link', bm, m['zinc'], smooth=True), mt))
    for a, b in zip(path, path[1:]):
        run += (b - a).length
        if run >= step or j == 0: link(b, b - a, HV * (j % 2) + .3); run = 0; j += 1
    pl = Matrix.Translation(P(hs.x, hs.y + .036, G + .0190)) @ Matrix.Rotation(.10, 4, 'Z'); fix(place(box('padlock', -.0190, .0190, -.0040, .0300, -.0075, .0075, m['brassy'], bevel=.0022, seg=2), pl)); fix(place(tube('shackle', [(-.0125, 0, 0), (-.0125, -.022, 0), (-.0085, -.0310, 0), (0, -.0345, 0), (.0085, -.0310, 0), (.0125, -.022, 0), (.0125, 0, 0)], .0028, M['chrome'], seg=8, res=4), pl)); fix(place(rod('key way', (0, .017, .007), (0, .017, .0079), .0042, M['dark'], 14), pl))

    # ---------- contactor box under the cabinet, its cover is away ----------
    p0, p1, q0, q1, G = .035, .355, 1.065, 1.465, .118
    for q in ((p0, p1, q0, q0 + .002), (p0, p1, q1 - .002, q1), (p0, p0 + .002, q0, q1), (p1 - .002, p1, q0, q1)): W.box('contactor box', *q, 0, G, m['panel'], bevel=.0007, seg=1)
    for q in ((p0, p1, q0, q0 + .012), (p0, p1, q1 - .012, q1), (p0, p0 + .012, q0, q1), (p1 - .012, p1, q0, q1)): W.box('box lip', *q, G - .0015, G, m['panel'], bevel=0)
    W.box('box back', p0, p1, q0, q1, 0, .002, m['panel'], bevel=0); W.box('mounting plate', p0 + .020, p1 - .020, q0 + .022, q1 - .022, .010, .012, m['board'], bevel=0)
    for u in (p0 + .032, p1 - .032): [W.screw(u, v, .0055, .012) for v in (q0 + .034, q1 - .034)]
    wire = lambda pts, mat, r=.0021: fix(tube('wire', pts, r, m[mat], seg=0, res=1)); cols = ('wk', 'wr', 'wb')
    for i in range(3):
        u = p0 + .077 + i * .083; v = q0 + .112; W.box('contactor', u - .034, u + .034, v - .043, v + .043, .012, .050, m['bake'], bevel=.002); W.box('contactor front', u - .027, u + .027, v - .024, v + .024, .049, .078, m['cream'], bevel=.003); W.box('contactor bar', u - .017, u + .017, v - .005, v + .005, .0775, .0805 + (.002 if i == 1 else 0), m['bake'], bevel=.001, seg=1)
        flat('K%d' % (i + 1), u, v - .0145, .014, .0075, m['signk'], .0783)
        for j in range(3):
            x = u - .021 + j * .021
            for s in (-1, 1): W.box('terminal', x - .0070, x + .0070, v + s * .0345 - .0065, v + s * .0345 + .0065, .0495, .0530, m['copper'], bevel=0); stud(x, v + s * .0345, .053, .0558, .0042, M['steel'])
            tx = p0 + .052 + (i * 3 + j) * .0255; wire([(x, v + .040, .0545), (x, v + .064, .060 + j * .004), (tx, q0 + .212 - j * .004, .056 + j * .004), (tx, q0 + .243, .036)], cols[j]); wire([(x, v - .040, .0545), (x, v - .058, .056 + j * .003), (p0 + .086 + (i * 3 + j) * .0045, q0 + .024, .050 + j * .006), (p0 + .086 + (i * 3 + j) * .0045, q0 + .0025, .050 + j * .006)], cols[j])
    W.box('terminal strip', p0 + .036, p1 - .036, q0 + .236, q0 + .272, .012, .032, M['black'], bevel=.001, seg=1)
    for i in range(9): x = p0 + .052 + i * .0255; [stud(x, q0 + a, .032, .0345, .0045, m['brassy']) for a in (.246, .262)]; wire([(x, q0 + .264, .035), (x, q0 + .292, .046), (p0 + .130 + i * .0062, q1 - .045, .054 + (i % 3) * .006), (p0 + .137 + i * .0055, q1 - .0025, .052 + (i % 3) * .006)], ('ww', 'wk', 'wr', 'wg', 'wk', 'wb', 'ww', 'wr', 'wk')[i])
    x = at(p0 + .090, q1 - .058, G + .0002, .14); place(k.fix(box('paper tag', -.052, .052, -.030, .030, 0, .0005, m['note'], bevel=0)), x); hand('COVER IS IN', -.046, -.008, .0110, m['marker'], x @ Matrix.Translation((0, 0, .0007)), adv=.74); hand('THE SHOP', -.046, .014, .0110, m['marker'], x @ Matrix.Translation((0, 0, .0007)), adv=.74); place(k.fix(box('masking tape', -.022, .022, -.008, .008, .0005, .0009, m['masking'], bevel=0)), x @ Matrix.Translation(P(-.036, .029, 0)) @ Matrix.Rotation(.3, 4, 'Z'))

    # ---------- conduits ----------
    r = .0125; thin = (-.375, -.325, -.140, -.090); strut = -.250
    W.box('strut', -.420, .345, strut - .0205, strut + .0205, 0, .0165, m['zinc'], bevel=.002)
    for i in range(16): u = -.402 + i * .0485; W.box('strut slot', u - .011, u + .011, strut - .005, strut + .005, .0165, .0168, M['dark'], bevel=0)
    for u in thin + (.045, .095, .325): pipe([(u, 0, .0290), (u, TRUNK, .0290)], r); nut(u, 0, .0290, r); strap(u, strut, .0290, r, .0165)
    for u in (-.325, .095): coupling(u, -.150, .0290, r)
    for u, R_ in ((-.232, .0210), (.210, .0165)):                               # two feeders go on to the ceiling, in front of the trunking
        pipe([(u, 0, .0850), (u, CEIL + .001, .0850)], R_); nut(u, 0, .0850, R_); coupling(u, -.150, .0850, R_); W.box('strut block', u - .017, u + .017, strut - .015, strut + .015, .0165, .0850 - R_ - .0018, m['zinc'], bevel=.002, seg=1); strap(u, strut, .0850, R_, .0850 - R_ - .0018)
        fix(place(lathe('ceiling ring', 0, 0, [(R_, .006), (R_ * 1.9, .004), (R_ * 2.0, 0), (R_, 0)], m['bone'], 24), Matrix.Translation(P(u, CEIL + .0005, .085)) @ Matrix.Rotation(HV, 4, 'X')))
    for u, a, b, R_, h in ((-.268, V1 - .003, 1.095, .0210, .060), (.120, C1 - .004, 1.065, .0165, .055), (.270, C1 - .004, 1.065, .0165, .055)): pipe([(u, a, h), (u, b, h)], R_); nut(u, a, h, R_, -1); nut(u, b, h, R_)
    for u, a, R_, h in ((-.268, 1.465, .0210, .060), (.137, 1.465, .0165, .055), (.223, 1.465, .0165, .055), (-.095, V1 - .003, .0125, .035)): pipe([(u, a, h), (u, FLOOR, h)], R_); nut(u, a, h, R_, -1); flange(u, h, R_)
    W.box('strut', -.130, .262, 1.600, 1.638, 0, .0165, m['zinc'], bevel=.002)
    for u, R_, h in ((.137, .0165, .055), (.223, .0165, .055), (-.095, .0125, .035)): W.box('strut block', u - R_, u + R_, 1.606, 1.632, .0165, h - R_ - .0018, m['zinc'], bevel=.001, seg=1); strap(u, 1.619, h, R_, h - R_ - .0018) if R_ < .015 else W.box('strap', u - R_ - .002, u + R_ + .002, 1.611, 1.627, h - R_ - .0018, h + R_ + .002, m['zinc'], bevel=.004, seg=2)
    # a plastic hose with metal ends from the contactor box down to the floor
    fix(rod('hose nut', (.355, 1.405, .060), (.372, 1.405, .060), .0235, m['zinc'], 8)); pipe([(.370, 1.405, .060), (.425, 1.415, .064), (.462, 1.500, .080), (.470, 1.640, .098), (.470, 1.795, .100)], .0165, 'flex', 9); flange(.470, .100, .0175)
    for i in range(9): v = 1.660 + i * .014; fix(rod('hose rib', (.470, v - .0022, .0985 + i * .00015), (.470, v + .0022, .0985 + i * .00015), .0179, m['flex'], 10))
    # an outlet box low on the left, fed from the floor
    u, v = -.560, 1.360; W.box('outlet box', u - .052, u + .052, v - .052, v + .052, 0, .046, m['zinc'], bevel=.004); W.box('outlet cover', u - .055, u + .055, v - .055, v + .055, .046, .0485, m['zinc'], bevel=.0025); nut(u, v + .052, .024, .0125, -1); pipe([(u, v + .052, .024), (u, FLOOR, .024)], .0125); flange(u, .024, .0125)
    for s in (-1, 1): fix(lathe('outlet', 0, 0, [(0, 0), (.0170, 0), (.0165, .0022), (0, .0022)], m['cream'], 24), u, v + s * .021, .0485); [W.box('outlet slot', u + a - .0010, u + a + .0010, v + s * .021 - .0050 - .003, v + s * .021 + .0050 - .003, .0506, .0509, M['dark'], bevel=0) for a in (-.0062, .0062)]; fix(rod('outlet ground', (u, v + s * .021 + .0078, .0506), (u, v + s * .021 + .0078, .0509), .0026, M['dark'], 10))
    W.screw(u, v, .0038, .0485)
    trim([o for o in kit.COL.objects if o.name not in before and o.get('atlas') == k.atlas]); return PIV


def trim(mine):
    """Drops what nobody can see: everything turned to the wall, and what stays hidden from every place a visitor can stand (feet of plates, insides of boxes, half of every connector)."""
    dg = bpy.context.evaluated_depsgraph_get()
    eyes = [Vector((x, -z, F + y)) for z in (16.2, 15.95, 16.55, 17.1, 18.2, 15.7) for x in (6.0, 5.2, 4.95) for y in (1.55, 1.15, 1.85)]; solid = bmesh.new(); got = []
    for o in mine: me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg); q = me.copy(); q.transform(o.matrix_world); solid.from_mesh(q); got.append((o, me))
    tree = BVHTree.FromBMesh(solid); solid.free()
    for o, me in got:
        w = o.matrix_world; r = w.to_3x3(); bm = bmesh.new(); bm.from_mesh(me); drop = []
        for f in bm.faces:
            n = (r @ f.normal).normalized(); c = f.calc_center_median(); seen = False
            if n.x > -.97:
                pts = [w @ c + n * 2e-4] + [w @ v.co.lerp(c, .08) + n * 2e-4 for v in f.verts][:6]
                for e in eyes:
                    for p in pts:
                        d = e - p
                        if n.dot(d) > 0 and tree.ray_cast(p, d.normalized(), d.length)[0] is None: seen = True; break
                    if seen: break
            if not seen: drop.append(f)
        bmesh.ops.delete(bm, geom=drop, context='FACES'); bm.to_mesh(me); bm.free(); o.modifiers.clear(); o.data = me
