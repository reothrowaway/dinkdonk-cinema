"""Box office link on the back wall next to the door (WALLS.md, station `queue`): who waits outside, who is let in, who sleeps inside.

A sheet steel wall cabinet with its own plates: the black counter with red digits after the automation unit in M13, the cream insert with
black rockers and ruled groups after S21, the covered pushes and paper labels after S22. Conduits go straight up the block wall (M06, M08);
clipboard on a nail (M08), gray relay box with papers beside it (Greenwood Plaza booth desk), push-button wall phone (M08, C10).
Face axes: u right, v down, h out of the wall; v = 0 is F + 1.37."""
import bpy, bmesh, math
from mathutils import Matrix, Vector
from parts import *
from parts90 import Kit90, LABEL, TAPE
import kit

F, XM, YM, WALL, HV = 4.2, 9.70, 4.2 + 1.37, 20.4, math.pi / 2
C0, C1, CT, CB, CD = -.600, .120, -.470, .430, .118                       # the cabinet: left, right, top, bottom, depth
INKF, BOLD = 'C:/Windows/Fonts/Inkfree.ttf', 'C:/Windows/Fonts/arialbd.ttf'


def materials(M):
    return dict(M, cab=paint('link cabinet gray', (.150, .165, .168), .46, crinkle=.30, wear=.80, radius=.006, dirt=.45, grime=.75, metal=(.42, .38, .32), chip=.03),
        boxgray=paint('relay box gray', (.215, .225, .220), .42, crinkle=.15, wear=.7, radius=.006, dirt=.40, grime=.6, metal=(.42, .38, .32)), inner=paint('relay plate', (.33, .33, .31), .5, wear=.2, dirt=.4, grime=.5),
        emt=metal('link conduit', (.50, .51, .52), .36, (.28, .28, .28), .06, .16), phone=plain('almond phone', (.52, .43, .30), .34, coat=.30, vary=.10), phonedark=plain('phone recess', (.115, .092, .064), .5),
        pkey=plain('phone key', (.60, .57, .50), .36, coat=.2, vary=.08), cord=plain('phone cord', (.42, .345, .235), .42, vary=.12), paper=plain('typed paper', (.66, .65, .60), .8, vary=.07), sheet2=plain('yellow paper', (.62, .52, .22), .8, vary=.08),
        lam=plain('laminated sheet', (.64, .64, .60), .16, coat=.9, vary=.05), film_=plain('laminate edge', (.36, .38, .38), .12, coat=1), board=plain('hardboard', (.170, .082, .036), .55, coat=.12, vary=.35), sign=plain('sign red', (.40, .022, .014), .4),
        cu=metal('coil copper', (.62, .25, .10), .34, (.34, .12, .05)), bake=plain('relay socket', (.020, .019, .018), .42), string=plain('string', (.55, .52, .44), .9), penblue=plain('pen blue', (.016, .045, .230), .28, coat=.4),
        wred=plain('wire red', (.42, .020, .014), .42), wblue=plain('wire blue', (.025, .075, .300), .42), wyel=plain('wire yellow', (.56, .36, .020), .42), wgrn=plain('wire green', (.020, .180, .060), .42), wwht=plain('wire white', (.55, .55, .52), .42),
        tko=plain('orange ticket', (.500, .190, .060), .85, vary=.22), tkb=plain('blue ticket', (.120, .200, .330), .85, vary=.22), core=plain('ticket core', (.30, .21, .12), .85), hand=plain('blue handwriting', (.010, .020, .150), .6), blackink=plain('marker', (.012, .012, .014), .6))


def flat(s, w, h, mat, font=LABEL, res=1, size=0):
    """Printing without thickness (a fifth of the triangles of parts.label), centred on the origin, as large as w x h allows."""
    c = bpy.data.curves.new('flat', 'FONT'); c.body = s; c.size = 1; c.dimensions = '2D'; c.fill_mode = 'FRONT'; c.align_x = 'CENTER'; c.font = bpy.data.fonts.load(font, check_existing=True); c.resolution_u = res; c.offset = .014 if font == INKF else 0      # (a ballpoint is thicker than the font)
    t = bpy.data.objects.new('flat', c); kit.COL.objects.link(t); me = bpy.data.meshes.new_from_object(t); bpy.data.objects.remove(t)
    bm = bmesh.new(); bm.from_mesh(me); area = sum(x.calc_area() for x in bm.faces); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.dissolve_limit(bm, angle_limit=.50 if font == INKF or h < .0070 else .24, use_dissolve_boundaries=False, verts=bm.verts, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces)
    if abs(sum(x.calc_area() for x in bm.faces) / area - 1) < (.20 if font == INKF else .08): bm.to_mesh(me)      # fewer points, unless a letter got lost
    bm.free()
    lo, hi = ([q(p.co[i] for p in me.vertices) for i in (0, 1)] for q in (min, max)); k = size or min(w / (hi[0] - lo[0]), h / (hi[1] - lo[1]))
    me.transform(Matrix.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, 0))); me.transform(Matrix.Diagonal((k, k, 1, 1))); return add('flat ' + s[:12], me, mat)


class Board:
    """parts90's face with the same tape and screws in fewer triangles: this station has many of both."""
    def __init__(self, f): self.f = f
    def __getattr__(self, n): return getattr(self.f, n)
    def panel(self, u0, u1, v0, v1, mat, h):
        t = self.f.panel(u0, u1, v0, v1, mat, h=h, screws=False); [self.screw(u, v, .0052, t) for u in (u0 + .011, u1 - .011) for v in (v0 + .011, v1 - .011)]
    def screw(self, u, v, r=.0052, h=0):
        g, t = self.f.k.M, (u * 37 + v * 91) % 3.1; self.f.fix(lathe('screw', 0, 0, [(r, -.0002), (r * .94, .0008), (r * .62, .0014), (0, .0015)], g['steel'], 8), u, v, h, t)
        for q in (0, HV): self.f.fix(flat_box(-r * .56, r * .56, -r * .13, r * .13, g['dark']), u, v, h + .00165, t + q)
    def tape(self, s, u, v, w=None, h=.0205):
        g, e = self.f.k.M, self.f.top; w = w or .0118 * len(s) * h / .0205 + .017; tilt = ((u * 53 + v * 17) % 1 - .5) * .03
        o = box('tape', -w / 2, w / 2, -h / 2, h / 2, 0, .0007, g['tape'], bevel=.00025, seg=1); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[x for x in bm.faces if max(q.co.z for q in x.verts) < 1e-5], context='FACES_ONLY'); bm.to_mesh(o.data); bm.free()      # (nobody sees the glued side)
        self.f.fix(o, u, v, e, tilt); self.f.fix(flat(s, w - .014, h * .52, g['raised'], TAPE), u, v, e + .0010, tilt)


def flat_box(a, b, c, d, mat):
    bm = bmesh.new(); bm.faces.new([bm.verts.new(P(u, v, 0)) for u, v in ((a, d), (b, d), (b, c), (a, c))]); return from_bm('mark', bm, mat)


def lighten(first):
    """Small static things do not need rounded edges: their bevels go, larger ones keep one step."""
    for o in list(kit.COL.objects)[first:]:
        if o.type != 'MESH' or o.get('part'): continue
        m = o.modifiers.get('Bevel')
        if not m:
            if o.name.split('.')[0] not in ('wire', 'loom', 'string', 'phone cord', 'handset', 'phone body', 'ticket strip'): o.data.set_sharp_from_angle(angle=.7)
            continue
        q = [[v.co[i] for v in o.data.vertices] for i in range(3)]; d = sorted(max(x) - min(x) for x in q)
        if d[2] < .030 or d[1] < .012 and d[2] < .07 or m.width < .0007: o.modifiers.remove(m); o.data.set_sharp_from_angle(angle=.7)
        elif d[1] < .35: m.segments = min(m.segments, 1 if m.width < .003 else 2)


def smooth(way, n=14):
    """Catmull-Rom through (u, v, h)."""
    p = [Vector(P(*q)) for q in way]; p = [p[0]] + p + [p[-1]]; out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for i in range(n): t = i / n; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [p[-1]]


def sweep(name, line, r, mat, sides=6):
    """A round wire along points, its frame carried along so that it does not twist."""
    bm = bmesh.new(); rows = []; side = None
    for i, q in enumerate(line):
        d = (line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]).normalized()
        if side is None: side = d.orthogonal()
        side = (side - d * side.dot(d)).normalized(); up = d.cross(side); rows.append([bm.verts.new(q + (side * math.cos(2 * math.pi * k / sides) + up * math.sin(2 * math.pi * k / sides)) * r) for k in range(sides)])
    for a, b in zip(rows, rows[1:]):
        for k in range(sides): bm.faces.new((a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]))
    bm.faces.new(rows[0]); bm.faces.new(rows[-1]); return from_bm(name, bm, mat, smooth=True)


def coil(name, way, R, r, pitch, mat, per=8, sides=4, lead=.022):
    """A coiled lead: a helix around a path, straight at both ends."""
    line = smooth(way, 24); s = [0]
    for a, b in zip(line, line[1:]): s.append(s[-1] + (b - a).length)
    L = s[-1]; n = int(L / pitch * per); pts, side, j = [], None, 0
    for i in range(n + 1):
        q = L * i / n
        while j < len(s) - 2 and s[j + 1] < q: j += 1
        d = line[j + 1] - line[j]; c = line[j] + d * ((q - s[j]) / max(d.length, 1e-9)); d = d.normalized()
        if side is None: side = d.orthogonal()
        side = (side - d * side.dot(d)).normalized(); k = R * min(1, max(0, (min(q, L - q) - lead) / .012)); a = 2 * math.pi * i / per; pts.append(c + (side * math.cos(a) + d.cross(side) * math.sin(a)) * k)
    return sweep(name, pts, r, mat, sides)


def loft(name, rows, mat, n=20, e=2.8):
    """Rounded cross sections in the u/h plane stacked along v: (v, middle u, middle h, width, height)."""
    bm = bmesh.new(); R = []; c = lambda x: math.copysign(abs(x) ** (2 / e), x)
    for v, u, h, w, t in rows: R.append([bm.verts.new(P(u + w / 2 * c(math.cos(2 * math.pi * i / n)), v, h + t / 2 * c(math.sin(2 * math.pi * i / n)))) for i in range(n)])
    for a, b in zip(R, R[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(R[0]); bm.faces.new(R[-1]); return from_bm(name, bm, mat, smooth=True)


def build(M):
    PIV = {}; G = materials(M); first = len(kit.COL.objects); k = Kit90(G, 'wall2', PIV); f = Board(k.face(XM, YM, WALL, 'back')); g = lambda n: G[n]
    say = lambda s, u, v, h=.0078, w=.085, m='print', t=None, font=LABEL: f.fix(flat(s, w, h * (1 + 1.15 * s.count('\n')), g(m), font), u, v, (f.top if t is None else t) + .00035)
    line = lambda u0, u1, v0, v1, m='print': f.fix(flat_box(u0, u1, v0, v1, g(m)), 0, 0, f.top + .0003)
    cabinet(f, g, say); D = CD + .010                                      # D = the front of the cabinet's door

    # ---------- the counter: who waits outside ----------
    f.panel(-.572, .092, -.452, -.274, g('black'), h=D); f.tape('WAITING OUTSIDE', -.452, -.429)
    f.text('display queue', -.452, -.350, .186, .088, 3, 1, 'led'); say('GUESTS IN THE LINE', -.452, -.2875, .0062, .13)
    f.tape('LINE', -.170, -.429); f.bar('bar queue', -.170, -.362, .270, .026, 16)
    for i in range(9): line(-.305 + i * .03375 - .0005, -.305 + i * .03375 + .0005, -.3400, -.3330 if i % 4 == 0 else -.3360)
    for u, s in ((-.303, '0'), (-.170, 'HALF'), (-.037, 'FULL')): say(s, u, -.3245, .0068, .05)
    f.lamp('lamp queue', .044, -.362, .0075, 'green'); say('QUEUE ON', .044, -.336, .0076, .070)
    for q in ((-.004, .086, -.392, -.3912), (-.004, .086, -.3208, -.320), (-.004, -.0032, -.392, -.320), (.0852, .086, -.392, -.320)): line(*q)
    say('BOX OFFICE LINK', -.170, -.2915, .0088, .20, font=BOLD); say('ENTRANCE 1', .040, -.2910, .0062, .09)

    # ---------- the door: black rockers on a cream insert ----------
    f.panel(-.572, .092, -.264, -.068, g('beige'), h=D); f.tape('DOOR RELEASE', -.482, -.241); v = -.154
    f.toggle('Arrivals queue', -.515, v, .46); f.cover('Arrivals queue', -.515, v, .036, .046); f.lens('Release the queue', -.245, v, .040)
    for u, n in ((-.385, 'Queue signups'), (-.108, 'Fast fill'), (.026, 'Join overlay')): f.rocker(n, u, v, .022, .036, g('plastic')); say('OFF', u, v - .0275, .0064, .02, 'ink'); say('ON', u, v + .0310, .0064, .02, 'ink')
    for u, s in ((-.515, 'QUEUE'), (-.385, 'SIGNUPS'), (-.108, 'FAST FILL'), (.026, 'JOIN OVERLAY')): say(s, u, v + .0490, .0092, .108, 'ink')
    f.tape('RELEASE', -.245, v + .0480, .092, .0205)
    for a, b, s in ((-.556, -.332, 'ARRIVALS'), (-.304, -.052, 'DOOR'), (-.026, .078, 'SCREEN')):
        w = .0062 * len(s) + .010; m = (a + b) / 2; e = -.0820; line(a, m - w / 2, e - .0004, e + .0004, 'ink'); line(m + w / 2, b, e - .0004, e + .0004, 'ink'); say(s, m, e, .0068, .09, 'ink')
        for x in (a, b): line(x - .0004, x + .0004, e - .010, e + .0004, 'ink')

    # ---------- guarded: clear and kick ----------
    f.panel(-.572, -.262, -.058, .158, g('gun'), h=D); f.tape('CLEAR AND KICK', -.417, -.034); v = .040
    for u, n, s in ((-.520, 'Clear the waiting queue', ('CLEAR', 'QUEUE')), (-.417, 'Kick sleepers and refill', ('KICK +', 'REFILL')), (-.314, 'Kick sleepers only', ('KICK', 'ONLY'))):
        f.button(n, u, v, .0112, g('redcap'), .0100); f.cover(n, u, v, .036, .046); [f.tape(q, u, v + .0470 + i * .0220, .082) for i, q in enumerate(s)]
    f.box('hazard tape', -.548, -.286, .1310, .1465, f.top, f.top + .0004, g('yellow'), bevel=0); bm = bmesh.new()
    for i in range(13): x = -.545 + i * .0190; bm.faces.new([bm.verts.new(P(*q, 0)) for q in ((x, .1463), (x + .0095, .1463), (x + .0190, .1312), (x + .0095, .1312))])
    f.fix(from_bm('hazard stripes', bm, g('ink')), 0, 0, f.top + .0007)

    # ---------- the sleepers inside ----------
    f.panel(-.252, .092, -.058, .158, g('blue'), h=D); f.tape('SLEEPERS', -.166, -.034); u, v, r, SW = -.166, .056, .0265, 2.36
    for m in (0, 15, 30, 60, 120, 240, 480, 720, 1080, 1440):             # the page turns this knob on a curve (2.4): the scale follows it
        a = -SW + 2 * SW * (m / 1440) ** (1 / 2.4); big = m in (0, 60, 240, 720, 1440); f.fix(flat_box(-.0006, .0006, -r * (1.44 if big else 1.32), -r * 1.16, g('print')), u, v, f.top + .0003, a)
        if big: say({0: '0', 60: '1 H', 240: '4 H', 720: '12 H', 1440: '24 H'}[m], u + math.sin(a) * r * 1.92, v - math.cos(a) * r * 1.72, .0064, .024)
    f.knob('Minutes asleep', u, v, r, .024, SW, scale=False); say('ASLEEP LONGER THAN', u, .1290, .0086, .125); say('THEN THE SEAT IS FREE', u, .1435, .0060, .115)
    u = .010; say('ASLEEP NOW', u, -.0400, .0076, .10); f.bar('bar sleepers', u, -.0200, .128, .016, 10)
    for x, s in ((-.052, '0'), (.010, 'HALF'), (.070, 'ALL')): say(s, x, -.0020, .0056, .03)
    v = .063; f.rocker('Auto refill', u, v, .022, .036, g('plastic')); say('OFF', u, v - .0275, .0064, .02); say('ON', u, v + .0310, .0064, .02); say('AUTO REFILL', u, .1290, .0086, .115); say('FREE SEAT, NEXT GUEST IN', u, .1435, .0060, .124)

    # ---------- who may walk in ----------
    f.panel(-.572, .092, .168, .372, g('beige'), h=D); f.tape('WHO WALKS IN', -.476, .1935); say('ONE AT A TIME', -.330, .1940, .0070, .10, 'ink'); v = .2620
    for u, n, s in ((-.512, 'Everyone who chats', 'EVERYONE'), (-.396, 'Only who tags the name', 'TAG ONLY'), (-.280, 'Tag or !cinema', 'TAG OR\n!CINEMA'), (-.164, '!cinema only', '!CINEMA\nONLY')):
        f.lens('Walk in: ' + n, u, v, .034); say(s, u, v + (.0470 if '\n' in s else .0420), .0090, .102, 'ink')
    e = .3420; line(-.548, -.128, e, e + .0008, 'ink'); [line(x - .0004, x + .0004, e - .009, e, 'ink') for x in (-.548, -.128)]; say('CHAT GOES IN BY', -.338, .3535, .0070, .13, 'ink')
    line(-.1010, -.1002, .186, .354, 'ink'); u = -.004                              # the name: a card in a holder, a key to type a new one
    f.box('card holder', u - .066, u + .066, .186, .232, f.top, f.top + .0016, g('steel'), bevel=.0006, seg=1); f.box('name card', u - .060, u + .060, .1905, .2275, f.top + .0016, f.top + .0021, g('paper'), bevel=0)
    say('THE NAME TO TAG', u, .1965, .0056, .10, 'ink', f.top + .0021); say('@ see tonight\'s list', u, .2140, .0150, .105, 'hand', f.top + .0021, INKF)
    f.key('Walk in: the name to tag', u, .2700, .046, .026, up=.0095); say('TAG NAME', u, .2990, .0092, .10, 'ink'); say('PRESS AND TYPE', u, .3140, .0062, .10, 'ink')

    door(f, g, say); conduits(f, g); relays(f, g, say); clipboard(f, g); notice(f, g); phone(f, g); tickets(f, g); lighten(first)
    return PIV


def cabinet(f, g, say):
    """Folded sheet steel: body, a door with a seam, hinges, two cam locks, louvres, ears on the wall."""
    f.box('cabinet', C0, C1, CT, CB, -.004, CD, g('cab'), bevel=.004, seg=3); f.box('door seam', C0 + .005, C1 - .005, CT + .005, CB - .005, CD - .001, CD + .0022, g('dark'), bevel=0)
    f.box('cabinet door', C0 + .004, C1 - .004, CT + .004, CB - .004, CD + .0020, CD + .010, g('cab'), bevel=.003, seg=3); D = CD + .010
    for v in (-.36, 0, .33): f.fix(rod('hinge', (C0 - .0015, v - .034, CD + .003), (C0 - .0015, v + .034, CD + .003), .0052, g('steel'), 12)); [f.fix(rod('hinge gap', (C0 - .0015, v + s * .0115 - .0006, CD + .003), (C0 - .0015, v + s * .0115 + .0006, CD + .003), .0056, g('dark'), 8)) for s in (-1, 1)]
    for v in (-.31, .27):
        f.fix(lathe('cam lock', 0, 0, [(.0092, 0), (.0092, .0012), (.0080, .0030), (.0060, .0032), (.0058, .0026), (0, .0026)], g('chrome'), 16), .1035, v, D); f.fix(box('cam slot', -.0011, .0011, -.0046, .0046, .0026, .0030, g('dark'), bevel=0), .1035, v, D)
    for s, u in ((-1, C0), (1, C1)):                                       # louvres in both sides
        for v0 in ((-.40, .20) if s < 0 else (.02, .20)):
            for i in range(7):
                v = v0 + i * .0165; f.fix(place(box('louvre', -.0030, .0030, -.0055, .0055, -.034, .034, g('cab'), bevel=.0012, seg=1), Matrix.Rotation(-s * .42, 4, 'Z')), u + s * .0014, v, .060); f.box('louvre slot', u + min(0, s * .0008), u + max(0, s * .0008), v + .0050, v + .0085, .028, .092, g('dark'), bevel=0)
    for u in (C0 + .045, C1 - .045):                                       # mounting ears, bolted into the blocks
        for v, s in ((CT, -1), (CB, 1)): f.box('ear', u - .020, u + .020, min(v, v + s * .030), max(v, v + s * .030), -.002, .0035, g('cab'), bevel=.0015); f.fix(rod('bolt', (0, 0, 0), (0, 0, .0055), .0068, g('steel'), 6), u, v + s * .0175, .0034)
    for i in range(11): f.box('vent', -.560 + i * .0145, -.5525 + i * .0145, .3865, .4170, D - .0002, D + .0004, g('dark'), bevel=0)
    f.box('maker plate', -.120, .084, .3850, .4185, D, D + .0014, g('alu'), bevel=.0008, seg=1); [f.fix(lathe('rivet', 0, 0, [(.0022, 0), (.0018, .0010), (0, .0014)], g('steel'), 10), x, .4018, D + .0014) for x in (-.1155, .0795)]
    say('DINK DONK SIGNAL CO.', -.018, .3945, .0072, .170, 'ink', D + .0014, BOLD); say('LINK UNIT QL-3   24 V DC   SER. 0417   1994', -.018, .4085, .0052, .165, 'ink', D + .0014)
    f.box('service tag', -.340, -.236, .3830, .4190, D, D + .0005, g('sheet2'), bevel=0); say('LAMP TEST OK  9/96', -.288, .3920, .0054, .090, 'ink', D + .0005); say('fuse: 2A slow!', -.288, .4065, .0115, .088, 'hand', D + .0005, INKF)


def strap(f, g, u, v, r=.0106, h=.030, w=.019):
    """One-hole pipe strap on a little stand-off."""
    f.box('standoff', u - .013, u + .034, v - w / 2, v + w / 2, -.002, h - r + .001, g('emt'), bevel=.001, seg=1); f.fix(rod('strap', (u, v - w / 2, h), (u, v + w / 2, h), r + .0018, g('emt'), 16)); f.box('strap foot', u + .010, u + .034, v - w / 2, v + w / 2, h - r + .001, h - r + .0030, g('emt'), bevel=.0006, seg=1); f.screw(u + .0245, v, .0050, h - r + .0030)


def fitting(f, g, u, v, h, axis, s=1, r=.0106):
    """Where a conduit meets a box: locknut, connector body, collar."""
    q = lambda a: (u, v + s * a, h) if axis == 'v' else (u + s * a, v, h)
    f.fix(rod('locknut', q(-.001), q(.0050), r * 1.75, g('steel'), 8)); f.fix(rod('connector', q(.0050), q(.030), r * 1.32, g('steel'), 12)); f.fix(rod('collar', q(.0265), q(.0300), r * 1.45, g('steel'), 12))


def conduits(f, g):
    top, H = -1.3785, .030; pipe = lambda *w: f.fix(tube('conduit', w, .0106, g('emt'), seg=12))
    for u in (-.505, -.455):                                               # a pair from the cabinet straight up through the ceiling
        pipe((u, CT - .004, H), (u, top, H)); fitting(f, g, u, CT, H, 'v', -1); f.fix(rod('coupling', (u, -.985, H), (u, -.942, H), .0138, g('steel'), 12)); [f.screw(u, x, .0032, H + .0134) for x in (-.975, -.952)]
    for v in (-.66, -1.17):
        f.box('double strap', -.545, -.415, v - .011, v + .011, -.002, .0185, g('emt'), bevel=.001, seg=1)
        for u in (-.505, -.455): f.fix(rod('strap', (u, v - .011, H), (u, v + .011, H), .0126, g('emt'), 16))
        for u in (-.533, -.427): f.screw(u, v, .0050, .0185)
    u = .268; pipe((u, -.474, H), (u, top, H)); fitting(f, g, u, -.470, H, 'v', -1); [strap(f, g, u, v) for v in (-.70, -1.20)]
    h = .046; pipe((C1 - .002, -.330, h), (.172, -.330, h)); f.fix(rod('locknut', (C1 - .001, -.330, h), (C1 + .005, -.330, h), .0180, g('steel'), 8)); f.fix(rod('connector', (C1 + .005, -.330, h), (C1 + .022, -.330, h), .0140, g('steel'), 18)); f.fix(rod('locknut', (.1645, -.330, h), (.1705, -.330, h), .0180, g('steel'), 8))
    u, v = -.215, -.735; pipe((u, CT - .004, H), (u, v + .046, H)); fitting(f, g, u, CT, H, 'v', -1); strap(f, g, u, -.580); f.fix(rod('locknut', (u, v + .040, H), (u, v + .0475, H), .0180, g('steel'), 8))      # the bell over the cabinet
    f.box('bell box', u - .042, u + .042, v - .042, v + .042, -.002, .050, g('boxgray'), bevel=.004); f.fix(lathe('bell', 0, 0, [(.020, .050), (.030, .060), (.0725, .060), (.0760, .0605), (.0765, .0640), (.0745, .0690), (.0690, .0745), (.0560, .0800), (.0300, .0835), (.0150, .0840), (.0145, .0825), (0, .0825)], g('boxgray'), 28), u, v)
    f.box('striker', u + .040, u + .074, v + .062, v + .088, .010, .046, g('bake'), bevel=.003); f.fix(rod('striker rod', (u + .060, v + .064, .050), (u + .066, v + .040, .056), .0030, g('steel'), 8)); f.fix(rod('bell nut', (0, 0, .082), (0, 0, .089), .0085, g('steel'), 6), u, v); f.fix(rod('bell bolt', (0, 0, .088), (0, 0, .094), .0040, g('steel'), 12), u, v)


def door(f, g, say):
    """The strike wire to the door in a flat raceway, and the supply below the cabinet."""
    v = .352; f.box('raceway', C1 - .002, .694, v - .010, v + .010, -.002, .0125, g('boxgray'), bevel=.0022); [f.box('raceway clip', u - .009, u + .009, v - .0118, v + .0118, -.002, .0142, g('boxgray'), bevel=.0016) for u in (.205, .420, .620)]
    f.box('strike box', .690, .738, v - .042, v + .042, -.002, .030, g('boxgray'), bevel=.004); [f.screw(.714, v + s * .031, .0046, .030) for s in (-1, 1)]; say('DOOR 1', .714, v - .008, .0074, .036, 'ink', .030); say('24 V', .714, v + .007, .0056, .03, 'ink', .030)
    u, h = -.505, .030; f.fix(tube('conduit', [(u, CB - .004, h), (u, .934, h)], .0106, g('emt'), seg=12)); fitting(f, g, u, CB, h, 'v', 1); strap(f, g, u, .700); fitting(f, g, u, .930, h, 'v', -1)
    f.box('outlet box', u - .036, u + .036, .930, 1.050, -.002, .050, g('emt'), bevel=.005, seg=3); f.box('outlet cover', u - .037, u + .037, .929, 1.051, .050, .0525, g('steel'), bevel=.0012, seg=1); f.screw(u, .990, .0042, .0525)
    for s in (-1, 1):
        v = .990 + s * .0260; f.box('socket', u - .0165, u + .0165, v - .0140, v + .0140, .0520, .0545, g('pc'), bevel=.0045, seg=3)
        for a in (-1, 1): f.box('blade', u + a * .0062 - .0010, u + a * .0062 + .0010, v - .0065, v + .0020, .0543, .0547, g('dark'), bevel=0)
        f.fix(rod('earth', (u, v + .0070, .0542), (u, v + .0070, .0547), .0024, g('dark'), 10))


def relays(f, g, say):
    """The relay box with its cover off: open frame relays, a terminal strip, the wiring that lets the door go."""
    a, b, c, d, dep, W, L = .170, .366, -.470, -.196, .086, .0032, .013; mat = g('boxgray'); f.box('box back', a, b, c, d, -.002, .004, mat, bevel=.001, seg=1)
    for q in ((a, a + W, c, d), (b - W, b, c, d), (a + W, b - W, c, c + W), (a + W, b - W, d - W, d)): f.box('box side', *q, .002, dep - .002, mat, bevel=0)
    for q in ((a, a + L, c, d), (b - L, b, c, d), (a + L, b - L, c, c + L), (a + L, b - L, d - L, d)): f.box('box lip', *q, dep - .002, dep, mat, bevel=.0007, seg=1)
    for u in (a + .0065, b - .0065):
        for v in (c + .0065, d - .0065): f.fix(rod('cover hole', (u, v, dep - .001), (u, v, dep + .0004), .0026, g('dark'), 8))
    f.box('relay plate', a + .014, b - .014, c + .014, d - .014, .004, .0070, g('inner'), bevel=.0006, seg=1); m = (a + b) / 2
    rows = [(m - .044, c + .063), (m + .044, c + .063), (m - .044, c + .143), (m + .044, c + .143)]; x_ = lambda i: m - .0665 + i * .019; vt = d - .034
    for j, (u, v) in enumerate(rows):
        f.box('socket', u - .029, u + .029, v - .033, v + .033, .007, .020, g('bake'), bevel=.002)
        for s in (-1, 1):
            for i in range(4): f.fix(lathe('terminal', 0, 0, [(.0040, 0), (.0036, .0018), (0, .0020)], g('brass'), 5), u - .0205 + i * .01367, v + s * .0272, .020)
        f.box('relay foot', u - .024, u + .024, v - .0195, v + .0195, .020, .0235, g('bake'), bevel=.001, seg=1); f.box('yoke', u - .0230, u - .0212, v - .0165, v + .0165, .0235, .0500, g('steel'), bevel=.0006, seg=1); q = u - .0095
        f.fix(rod('coil', (q, v - .0115, .0350), (q, v + .0115, .0350), .0094, g('cu'), 16)); [f.fix(rod('coil flange', (q, v + e - .0009, .0350), (q, v + e + .0009, .0350), .0110, g('bake'), 14)) for e in (-.0122, .0122)]
        f.box('armature', u - .0235, u + .0060, v - .0175, v - .0140, .0480, .0500, g('steel'), bevel=0); say(('K1 LINE', 'K2 DOOR', 'K3 FILL', 'K4 BELL')[j], u, v - .0395, .0058, .05, 'ink', .0072)
        for i in (-1, 0, 1): w = v + i * .0095; f.box('contact arm', u + .0050, u + .0062, w - .0030, w + .0030, .0235, .058, g('brass'), bevel=0); f.box('contact arm', u + .0125, u + .0137, w - .0030, w + .0030, .0235, .054, g('brass'), bevel=0); f.box('contact', u + .0060, u + .0095, w - .0018, w + .0018, .0482, .0518, g('chrome'), bevel=0)
    f.box('terminal strip', a + .018, b - .018, vt - .0135, vt + .0135, .007, .0190, g('bake'), bevel=.0012, seg=1); col = ('wred', 'wyel', 'wblue', 'wwht', 'wgrn', 'wred', 'wwht', 'wblue')
    for i in range(8):                                                     # the strip, and from it up into the sockets
        f.fix(lathe('strip screw', 0, 0, [(.0052, 0), (.0052, .0014), (.0040, .0024), (0, .0024)], g('brass'), 8), x_(i), vt, .0190); f.fix(flat_box(x_(i) - .0040, x_(i) + .0040, vt - .0006, vt + .0006, g('dark')), 0, 0, .0216)
        if i: f.box('barrier', x_(i) - .0101, x_(i) - .0089, vt - .0135, vt + .0135, .0185, .0265, g('bake'), bevel=0)
        u, v = rows[2 + i // 4]; e = u - .0205 + (i % 4) * .01367; f.fix(sweep('wire', smooth([(x_(i), vt - .004, .0215), (x_(i), vt - .016, .030), ((x_(i) + e) / 2, vt - .0225, .031), (e, v + .034, .030), (e, v + .0272, .0222)], 3), .0014, g(col[i]), 4))
    for i, c0 in enumerate(('wred', 'wwht', 'wblue', 'wyel', 'wgrn')):       # the loom: in at the top, down the middle, a tail to every socket
        o = (i - 2) * .0024; u, v = rows[(0, 1, 2, 3, 1)[i]]; e = u + ((.0205 if u < m else -.0205) if i < 4 else -.0068); y = v - .0385; f.fix(sweep('loom', smooth([(m + o, c + .004, .030), (m + o, c + .016, .0325)] + ([(m + o, c + .060, .0400), (m + o, y - .020, .0400)] if i in (2, 3) else []) + [(m + o * .6 + (e - m) * .35, y - .002, .036), (e, v - .0345, .029), (e, v - .0272, .0222)], 4), .0014, g(c0), 4))


def clipboard(f, g):
    """Tonight's sign-ups on a hardboard clipboard on a nail, the pen on its string."""
    u, v, t = .268, .040, -.018; put = lambda o, x=0, y=0, h=0: place(f.k.fix(o), f.mat(u, v, 0) @ Matrix.Rotation(t, 4, 'Z') @ Matrix.Translation(P(x, y, h))); W, H = .113, .160
    put(box('clipboard', -W, W, -H, H, .004, .0072, g('board'), bevel=.0014, seg=2)); put(box('sheet', -.1010, .1055, -.1315, .1530, .0072, .0078, g('sheet2'), bevel=0)); put(box('sheet', -.1045, .1015, -.1330, .1505, .0079, .0088, g('paper'), bevel=0))
    w = lambda s, x, y, h, ww, mt='ink', font=LABEL: put(flat(s, ww, h, g(mt), font), x, y, .0091); r = lambda a, b, c, d: put(flat_box(a, b, c, d, g('ink')), 0, 0, .00900)
    w('BOX OFFICE  SIGN-UPS', -.001, -.0935, .0098, .180, 'ink', BOLD); w('SHOW', -.082, -.0755, .0056, .03); w('8 o\'clock', -.040, -.0765, .0120, .06, 'hand', INKF); w('SEATS OPEN', .030, -.0755, .0056, .05); w('12', .076, -.0775, .0130, .03, 'hand', INKF)
    for i in range(11): y = -.0620 + i * .0195; r(-.098, .095, y, y + .0005)
    for x in (-.098, -.074, .046, .0945): r(x, x + .0005, -.0620, .1335)
    w('NO.', -.086, -.0520, .0052, .02); w('NAME', -.014, -.0520, .0052, .04); w('IN', .070, -.0520, .0052, .03)
    for i, (s, q) in enumerate((('Glorp', 1), ('Yee + 1', 1), ('Pepe', 1), ('Miss Popcorn', 1), ('Memes', 0), ('Buddy', 1), ('the Janny', 0), ('Aristortle', 0))):
        y = -.0322 + i * .0195; w(str(i + 1), -.086, y, .0085, .02, 'hand', INKF); w(s, -.018 + (i * 7 % 5 - 2) * .003, y, .0125, .010 * len(s), 'hand', INKF)
        if q: put(tube('tick mark', [(.063, y - .001, .0092), (.068, y + .0045, .0092), (.079, y - .0075, .0092)], .0006, g('sign'), seg=4, res=1))
    put(box('clip plate', -.060, .060, -.158, -.124, .0088, .0108, g('steel'), bevel=.0010, seg=2)); put(rod('clip bar', (-.060, -.1240, .0125), (.060, -.1240, .0125), .0036, g('steel'), 12)); put(rod('clip spring', (-.026, -.1440, .0155), (.026, -.1440, .0155), .0052, g('steel'), 14))
    put(place(box('clip lever', -.034, .034, -.030, .006, -.0010, .0010, g('chrome'), bevel=.0008, seg=2), Matrix.Rotation(-.34, 4, 'X')), 0, -.144, .0215); put(box('hang tab', -.016, .016, -.184, -.156, .0085, .0100, g('steel'), bevel=.0010, seg=2)); put(rod('hang hole', (0, -.174, .0095), (0, -.174, .0103), .0052, g('dark'), 16)); put(rod('nail', (0, -.1758, -.004), (0, -.1758, .0165), .0019, g('steel'), 10)); put(rod('nail head', (0, -.1758, .0160), (0, -.1758, .0175), .0042, g('steel'), 12))
    f.fix(sweep('string', smooth([(u + x, v + y, h) for x, y, h in ((.054, -.136, .014), (.080, -.118, .020), (.112, -.040, .018), (.1225, .070, .014), (.1235, .152, .013))], 7), .0009, g('string'), 4)); x, y = u + .1235, v + .152
    f.fix(rod('pen cap', (x, y, .013), (x, y + .050, .013), .0048, g('penblue'), 12, .0052)); f.box('pen clip', x - .0012, x + .0012, y + .004, y + .040, .0176, .0192, g('penblue'), bevel=.0005, seg=1); f.fix(rod('pen', (x, y + .050, .013), (x, y + .126, .013), .0040, g('pkey'), 8)); f.fix(rod('pen end', (x, y + .126, .013), (x, y + .131, .013), .0042, g('penblue'), 10))


def notice(f, g):
    """House rules under laminate, held by four bits of tape."""
    u, v, W, H, t = .487, -.362, .098, .088, .012; put = lambda o, x=0, y=0, h=0, a=0: place(f.k.fix(o), f.mat(u, v, 0) @ Matrix.Rotation(t, 4, 'Z') @ Matrix.Translation(P(x, y, h)) @ Matrix.Rotation(a, 4, 'Z'))
    put(box('laminate', -W, W, -H, H, .0012, .0022, g('film_'), bevel=.0006, seg=1)); put(box('laminated sheet', -W + .006, W - .006, -H + .006, H - .006, .0022, .0026, g('lam'), bevel=0)); put(box('notice head', -W + .006, W - .006, -H + .006, -H + .040, .0026, .0028, g('sign'), bevel=0))
    w = lambda s, x, y, h, ww, mt='ink', font=LABEL: put(flat(s, ww, h, g(mt), font), x, y, .0031); w('DOOR IS ON THE LINK', 0, -H + .023, .0135, .168, 'print', BOLD)
    for i, s in enumerate(('1  Queue on before the film', '2  Watch the count', '3  Release when seats open', '4  Never prop the door')): o = flat(s, 1, .0098, g('ink'), BOLD if i == 3 else LABEL, size=.0122 if i == 3 else .0132); x0 = min(q.co.x for q in o.data.vertices); put(o, -W + .014 - x0, -H + .058 + i * .0215, .0029)
    w('BOX OFFICE: DIAL 21', 0, H - .0165, .0088, .150, 'sign', BOLD)
    for s, q in ((-1, -1), (1, -1), (-1, 1), (1, 1)): put(box('tape bit', -.016, .016, -.0065, .0065, .0030, .0034, g('masking'), bevel=0), s * (W - .004), q * (H - .004), 0, s * q * .72)


def phone(f, g):
    """Almond push-button wall phone: handset on the left, keys on the right, a coiled cord."""
    u, v = .487, -.092; f.box('wall plate', u - .050, u + .050, v - .070, v + .070, -.002, .012, g('phone'), bevel=.002, seg=1)
    f.fix(loft('phone body', [(v - .1160, u, .030, .176, .036), (v - .1145, u, .0305, .190, .043), (v - .1080, u, .031, .1985, .0465), (v - .060, u, .031, .2000, .0470), (v + .040, u, .0335, .2000, .0520), (v + .1020, u, .036, .1985, .0570), (v + .1100, u, .036, .1900, .0530), (v + .1120, u, .036, .1760, .0440)], g('phone'), 36, 9))
    h = lambda y: .0545 if y < -.060 else .0545 + (y + .060) * .050 if y < .040 else .0595 + (y - .040) * .080       # the body's front, a little thicker below
    on = lambda o, x, y, up=0: f.fix(place(o, Matrix.Rotation(-math.atan(.050), 4, 'X') if y > -.060 else Matrix()), x, v + y, h(y) + up); q, x = u + .044, u - .0560
    on(box('key field', -.0440, .0440, -.0460, .0460, -.004, .0010, g('phonedark'), bevel=.0015, seg=1), q, -.012)
    for i, s in enumerate('123456789*0#'): a, b = q + (i % 3 - 1) * .0270, -.0440 + (i // 3) * .0215; on(box('phone key', -.0105, .0105, -.0080, .0080, .0008, .0062, g('pkey'), bevel=.0018, seg=2), a, b); on(flat(s, .010, .0074 if s != '*' else .005, g('ink'), BOLD), a, b, .0064)
    on(box('number card', -.0420, .0420, -.0085, .0085, -.001, .0006, g('paper'), bevel=0), q, .0600); on(flat('BOOTH 14', .066, .0080, g('ink'), BOLD), q, .0600, .0010); on(flat('DINK DONK', .040, .0046, g('phonedark'), BOLD), q, .0830, .0006)
    y = -.0860; on(box('speaker field', -.0400, .0400, -.0130, .0130, -.002, .0004, g('phonedark'), bevel=.001, seg=1), q, y); [on(box('speaker rib', -.0385, .0385, -.0009, .0009, 0, .0013, g('phone'), bevel=0), q, y - .0105 + i * .0042) for i in range(6)]
    f.box('handset well', x - .0275, x + .0275, v - .0960, v - .0500, .0500, .0553, g('phonedark'), bevel=.004); f.box('handset well', x - .0275, x + .0275, v + .0480, v + .0960, .0520, .0640, g('phonedark'), bevel=.004)
    for s in (-1, 1): f.box('cradle', x + s * .0290 - .0032, x + s * .0290 + .0032, v - .1050, v - .0830, .0500, .0800, g('phone'), bevel=.0022)
    f.box('hook switch', x - .0070, x + .0070, v - .0420, v - .0300, .0500, .0640, g('phonedark'), bevel=.002)
    S = [(v + t, x, (lo + hi) / 2, w, hi - lo) for t, w, lo, hi in ((-.1130, .030, .0720, .0850), (-.1115, .042, .0650, .0920), (-.1060, .0490, .0585, .0965), (-.0900, .0505, .0560, .0990), (-.0680, .0500, .0565, .1005), (-.0560, .0460, .0640, .1015), (-.0460, .0410, .0755, .1025), (-.0200, .0375, .0805, .1040), (.0200, .0375, .0820, .1055), (.0460, .0410, .0790, .1060), (.0560, .0460, .0690, .1055), (.0680, .0500, .0645, .1050), (.0900, .0505, .0645, .1040), (.1060, .0490, .0660, .1015), (.1115, .042, .0715, .0970), (.1130, .030, .0780, .0905))]
    f.fix(loft('handset', S, g('phone'), 20, 3.4)); a, b = (x + .002, v + .1120, .0840), (u + .030, v + .1100, .0300)      # the handset: deep cups at both ends, an arched handle between them
    for p in (a, b): f.fix(rod('cord plug', (p[0], p[1] - .002, p[2]), (p[0], p[1] + .012, p[2]), .0042, g('phonedark'), 7))
    f.fix(coil('phone cord', [(a[0], a[1] + .010, a[2]), (a[0] - .001, a[1] + .060, .068), (a[0] + .004, a[1] + .170, .036), (a[0] + .022, a[1] + .262, .0290), (a[0] + .050, a[1] + .292, .0270), (a[0] + .078, a[1] + .252, .0265), (b[0] + .004, b[1] + .130, .0265), (b[0] + .001, b[1] + .050, .0285), (b[0], b[1] + .010, b[2])], .0066, .0020, .0098, g('cord'), 6, 3))


def tickets(f, g):
    """A steel shelf under the cabinet: rolls of ADMIT ONE tickets for the box office, the stub box."""
    a, b, v, d = -.400, .085, .640, .168; s = g('cab'); f.box('shelf', a, b, v, v + .0030, -.002, d, s, bevel=.0008, seg=1); f.box('shelf lip', a, b, v - .010, v + .016, d - .0025, d, s, bevel=.0009, seg=1); f.box('shelf back', a, b, v - .040, v, -.002, .0025, s, bevel=.0008, seg=1)
    for u in (a + .055, b - .055):
        bm = bmesh.new(); q = [(v + .003, .002), (v + .003, d - .020), (v + .014, d - .020), (v + .105, .010), (v + .105, .002)]; A = [[bm.verts.new(P(u + e, y, h)) for y, h in q] for e in (-.0012, .0012)]; bm.faces.new(A[0]); bm.faces.new(A[1])
        for i in range(5): bm.faces.new((A[0][i], A[0][(i + 1) % 5], A[1][(i + 1) % 5], A[1][i]))
        f.fix(from_bm('bracket', bm, s)); f.box('bracket foot', u - .013, u + .013, v + .003, v + .112, -.002, .0026, s, bevel=.0008, seg=1); [f.screw(u + .0072, y, .0045, .0026) for y in (v + .058, v + .100)]
    def roll(u, h, top, r, t, mat):                                          # lying flat, `top` above the shelf; the wound layers show on the end
        prof, n = [(.0130, .001), (.0130, 0), (r, 0), (r, t)], 6
        for i in range(n, 0, -1): q = .0150 + (r - .0150) * i / n; prof += [(q - .0004, t - (i % 2) * .0012), (q - .0018, t - .0016)]
        up = f.mat(u, v - top - .0001, h) @ Matrix.Rotation(-HV, 4, 'X')      # the roll's axis up the wall
        for o in (lathe('ticket roll', 0, 0, prof + [(.0130, t), (.0130, .002)], mat, 20), lathe('roll core', 0, 0, [(.0090, .0004), (.0132, .0002), (.0132, t + .0006), (.0090, t + .0006), (.0090, .0010)], g('core'), 9)): place(f.k.fix(o), up)
    roll(-.318, .086, 0, .062, .048, g('tko')); roll(-.312, .083, .0490, .056, .048, g('tkb')); roll(-.172, .088, 0, .058, .048, g('tko'))
    x = -.172; ln = [(v - .0465, .1466), (v - .0330, .1470), (v - .0230, .1520), (v - .0165, .1615), (v - .0110, .1695), (v + .004, .1735), (v + .020, .1740), (v + .172, .1740), (v + .182, .1765), (v + .188, .1805)]      # the tail of the loose roll: over the lip and down
    bm = bmesh.new(); R = [[bm.verts.new(P(x + e, y, h)) for e in (-.0215, .0215)] for y, h in ln]; [bm.faces.new((p[0], p[1], q[1], q[0])) for p, q in zip(R, R[1:])]
    o = from_bm('ticket strip', bm, g('tko'), smooth=True); m = o.modifiers.new('t', 'SOLIDIFY'); m.thickness = .0005; m.offset = 0; f.fix(o)
    for i, h in enumerate((.1746, .1746, .1746)):
        y = v + .037 + i * .054; f.fix(flat_box(x - .0213, x + .0213, y + .0258, y + .0264, g('core')), 0, 0, h); f.fix(flat('ADMIT\nONE', .034, .021, g('blackink'), BOLD), x, y - .003, h); f.fix(flat('0417%02d' % (31 + i), .034, .0071, g('sign'), BOLD), x, y + .0170, h)
    f.box('stub box', -.085, .045, v - .092, v, .020, .142, g('gun'), bevel=.003); f.box('stub lid', -.088, .048, v - .104, v - .090, .017, .145, g('gun'), bevel=.003); f.box('stub slot', -.055, .015, v - .1045, v - .1035, .074, .082, g('dark'), bevel=0); f.box('stub label', -.056, .016, v - .066, v - .032, .1415, .1426, g('paper'), bevel=0); f.fix(flat('STUBS', .056, .0150, g('blackink'), BOLD), -.020, v - .049, .1430)
