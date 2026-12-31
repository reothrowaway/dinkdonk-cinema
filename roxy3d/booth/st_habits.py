"""Station "habits": the booth monitor and amplifier rack against the window wall, left of the projector. A two-channel graphic equalizer
carries the ten values (two banks of five faders), the unit below it the two choices and the litter switch, above them the monitor panel
with its round grille, below four power amplifiers. Beside it the jannies' things. After photos of 1996-2000 booths: Williamsburg
Theatre (W-sound1, W-oldsound: blue and black fronts, round grille, one knob, trims with masking tape), UA MacArthur 16 (macarthur10, 11:
black rack, perforated vents, lamp column, gray conduit), Tinseltown (ccosp11: amplifiers with slots over a blue stripe), Lincoln Square
(SLSquare29: two banks of faders), Pictureville (P-091: yellow pointers on square plates)."""
import bpy, bmesh, math, random
from mathutils import Matrix, Vector
from parts import *
from parts import _math, _mix, _range
from parts90 import Kit90, HV, LABEL
import kit

F, Z0, TAU = 4.2, 15.1, 2 * math.pi
XC, ZF, ZB = 5.560, 15.655, 15.205                       # rack: middle, front plates, back
U, W2, HO, HI = .04445, .2413, .2850, .2432              # one rack unit, half a 19 inch plate, half the rack outside and inside
YB = F + .110; YT = YB + 39 * U                          # opening: 39 units
HAND, BOLD = 'C:/Windows/Fonts/segoeprb.ttf', 'C:/Windows/Fonts/arialbd.ttf'


# ---------------------------------------------------------------- shapes
def flats(name, polys, mat):
    """Print and holes: flat pieces, [(corner points (u, v), height)], all looking along +h."""
    vs, fs = [], []
    for pts, h in polys:
        area = sum(a[0] * -b[1] - b[0] * -a[1] for a, b in zip(pts, pts[1:] + pts[:1]))
        pts = pts if area > 0 else pts[::-1]; fs.append(list(range(len(vs), len(vs) + len(pts)))); vs += [P(u, v, h) for u, v in pts]
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.update(); return add(name, me, mat)


R = lambda u0, u1, v0, v1, h=.0004: ([(u0, v0), (u1, v0), (u1, v1), (u0, v1)], h)
N = lambda u, v, r, n=6, h=.0004, a=0: ([(u + r * math.cos(a + TAU * i / n), v + r * math.sin(a + TAU * i / n)) for i in range(n)], h)


def letters(name, s, h, mat, w=None, font=LABEL, align='CENTER', res=None):
    """Flat print, h = height of a capital, narrowed to w. Centred in height; `align` places it along u."""
    c = bpy.data.curves.new(name, 'FONT'); c.body = s; c.size = 1; c.align_x = align; c.align_y = 'CENTER'; c.space_line = .92; c.resolution_u = res or (1 if h < .0125 else 2)
    c.font = bpy.data.fonts.load(font, check_existing=True); t = bpy.data.objects.new(name, c); kit.COL.objects.link(t)
    me = bpy.data.meshes.new_from_object(t); bpy.data.objects.remove(t)
    x = [p.co.x for p in me.vertices]; y = [p.co.y for p in me.vertices]; k = h / .70; kx = min(k, w / (max(x) - min(x))) if w else k
    me.transform(Matrix.Translation((0, -(min(y) + max(y)) / 2, 0))); me.transform(Matrix.Diagonal((kx, k, 1, 1))); return add(name, me, mat)


def smooth(pts, n=10):
    """Catmull-Rom through (u, v, z) points."""
    p = [Vector(P(*q)) for q in pts]; p = [p[0]] + p + [p[-1]]; out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        out += [.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for t in [i / n for i in range(n)]]
    return out + [p[-2]]


def even(line, step):
    out, rest = [line[0]], step
    for a, b in zip(line, line[1:]):
        L = (b - a).length; s = rest
        while s <= L: out.append(a.lerp(b, s / L)); s += step
        rest = s - L
    return out


def pipe(line, r, mat, seg=6, name='cable', caps=True):
    """A hose along points (Blender axes); r a number or r(i)."""
    bm = bmesh.new(); rows = []; side = None; n = len(line)
    for i, p in enumerate(line):
        d = (line[min(i + 1, n - 1)] - line[max(i - 1, 0)]).normalized(); side = side or d.orthogonal(); side = (side - d * side.dot(d)).normalized(); up = d.cross(side); q = r(i) if callable(r) else r
        rows.append([bm.verts.new(p + (side * math.cos(TAU * k / seg) + up * math.sin(TAU * k / seg)) * q) for k in range(seg)])
    for a, b in zip(rows, rows[1:]):
        for k in range(seg): bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
    if caps: bm.faces.new(rows[0]); bm.faces.new(rows[-1])
    return from_bm(name, bm, mat, smooth=True)


def loft(name, rings, mat, n=5, sharp=38):
    """Rounded rectangles (u, v, half width, half depth, corner radius, height) joined one after the other, closed at both ends."""
    bm = bmesh.new(); rows = []
    for u, v, a, b, r, z in rings:
        q = []
        for su, sv, a0 in ((1, 1, 0), (-1, 1, HV), (-1, -1, 2 * HV), (1, -1, 3 * HV)): q += [bm.verts.new(P(u + su * (a - r) + r * math.cos(a0 + HV * i / n), v + sv * (b - r) + r * math.sin(a0 + HV * i / n), z)) for i in range(n + 1)]
        rows.append(q)
    k = len(rows[0])
    for a, b in zip(rows, rows[1:]):
        for i in range(k): bm.faces.new((a[i], a[(i + 1) % k], b[(i + 1) % k], b[i]))
    bm.faces.new(rows[0]); bm.faces.new(rows[-1]); o = from_bm(name, bm, mat, smooth=True); o.data.set_sharp_from_angle(angle=math.radians(sharp)); return o


def upright(x, y, z, back=0):
    """Matrix of a face that looks along +z of the page: u right, v down, h out; its top leans back by `back`."""
    return Matrix.Translation(P(x, z, y)) @ Matrix.Rotation(HV - back, 4, 'X')


def ring(r0, r1, n=20, h=.0004): return [([(q * math.cos(a), q * math.sin(a)) for q, a in ((r0, TAU * i / n), (r1, TAU * i / n), (r1, TAU * (i + 1) / n), (r0, TAU * (i + 1) / n))], h) for i in range(n)]


def cap(name, prof, n, mat):
    """A turned head [(radius, height)] from its foot up, open underneath."""
    vs = [(q * math.cos(TAU * i / n), q * math.sin(TAU * i / n), h) for q, h in prof for i in range(n)]; k = len(prof)
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], [[a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i] for a in range(k - 1) for i in range(n)] + [[(k - 1) * n + i for i in range(n)]]); me.update(); return add(name, me, mat, smooth=True)


def cross(f, u, v, r=.0050, h=None):
    """A Phillips screw of few faces (a hundred of them hold the fronts)."""
    h = f.top if h is None else h; G = f.G; t = (u * 37 + v * 91) % 3.1; f.fix(cap('screw', [(r, 0), (r * .80, .0016)], 7, G['steel']), u, v, h, t); e = r * .55; g = r * .13; f.fix(flats('cross', [R(-e, e, -g, g, .0018), R(-g, g, -e, e, .00185)], G['dark']), u, v, h, t)


def bluetape(f, s, u, v, w, h=.0190, t=None):
    """Blue label tape, as Face.tape, with flat letters."""
    G = f.G; e = f.top if t is None else t; a = ((u * 53 + v * 17) % 1 - .5) * .03; f.fix(box('tape', -w / 2, w / 2, -h / 2, h / 2, 0, .0008, G['tape'], bevel=.0002, seg=1), u, v, e, a); f.fix(letters('tape ' + s, s, h * .47, G['raised'], w - .010, 'C:/Windows/Fonts/bahnschrift.ttf', res=2), u, v, e + .0010, a)


# ---------------------------------------------------------------- the station
def perforated(name, color, pitch, r, rough=.5):
    """Sheet steel full of round holes in staggered rows, as a picture: the rack's fillers and the speaker grilles hold thousands."""
    m = paint(name, color, rough, wear=0, dirt=.35); nt = m.node_tree; b = nt.nodes['Principled BSDF']; pos = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(nt.nodes.new('ShaderNodeNewGeometry').outputs['Position'], pos.inputs[0]); o = pos.outputs; row = pitch * math.sqrt(3); d = []
    for s in (0, .5):
        q = [_math(nt, 'MULTIPLY', _math(nt, 'SUBTRACT', _math(nt, 'FRACT', _math(nt, 'ADD', _math(nt, 'DIVIDE', o[k], w), s + 100)), .5), w) for k, w in ((0, pitch), (2, row))]; d.append(_math(nt, 'SQRT', _math(nt, 'ADD', _math(nt, 'MULTIPLY', q[0], q[0]), _math(nt, 'MULTIPLY', q[1], q[1]))))
    hole = _range(nt, _math(nt, 'MINIMUM', *d), r * .88, r * 1.10, 1, 0); old = b.inputs['Base Color'].links[0].from_socket; nt.links.new(_mix(nt, hole, old, (.0012, .0012, .0014)), b.inputs['Base Color']); nt.links.new(_range(nt, hole, 0, 1, rough, 1), b.inputs['Roughness']); nt.links.new(_range(nt, hole, 0, 1, .5, 0), b.inputs['Specular IOR Level']); return m


def materials(M):
    m = dict(M)
    m.update(mesh=perforated('perforated filler', (.034, .036, .040), .0070, .0024), cloth=perforated('perforated grille', (.040, .041, .044), .0066, .0023))
    m.update(rack=paint('rack black', (.0125, .0125, .0135), .50, crinkle=.35, wear=.75, radius=.006, dirt=.35, grime=.35, metal=(.30, .29, .28)),
             amp=paint('amplifier black', (.0165, .0165, .0180), .40, wear=.45, radius=.004, dirt=.3, metal=(.42, .42, .42)), hole=plain('perforation', (.0022, .0022, .0025), .9),
             stripe=plain('amplifier stripe', (.020, .085, .270), .42, vary=.15), silver=paint('silver front', (.36, .36, .345), .40, wear=.5, radius=.004, dirt=.3, grime=.5, metal=(.6, .6, .58)),
             ledg=glow('led green', (.08, 1, .22), 1.5), leda=glow('led amber', (1, .46, .04), 1.5), ledoff=plain('led off', (.10, .016, .012), .35, coat=.3),
             bucket=paint('janitor yellow', (.62, .37, .012), .40, wear=0, dirt=.35, grime=.75, coat=.1), water=plain('mop water', (.030, .029, .022), .06, coat=.6),
             cotton=plain('mop yarn', (.40, .375, .31), .95, vary=.45), stick=wood('broom handle', (.50, .34, .16), (.33, .20, .085), 'z', .45, grain=1.6, coat=.2, used=.5), bristle=plain('bristles', (.40, .27, .085), .85, vary=.4),
             rubber=plain('gray rubber', (.115, .118, .122), .62, vary=.25), duct=plain('slotted duct gray', (.225, .232, .238), .46, vary=.22), hose=plain('gray conduit hose', (.150, .155, .160), .46, vary=.25),
             paper=plain('paper', (.66, .65, .60), .85, vary=.08), card=plain('cardboard', (.300, .195, .100), .88, vary=.22), blackc=plain('black cable', (.0105, .0105, .0115), .5, vary=.3), grayc=plain('gray cable', (.135, .138, .142), .5, vary=.2),
             bluec=plain('blue cable', (.020, .060, .200), .45, vary=.2), redc=plain('red cable', (.270, .020, .015), .45, vary=.2))
    return m


def build(M):
    PIV = {}; k = Kit90(M, 'wall4', PIV); G = materials(M); random.seed(90)
    f = k.face(XC, YT, ZF, 'front'); f.G = G; rack(k, G)
    vent(f, G, 0); monitor(f, G, 1); vent(f, G, 6); equalizer(f, G, 7); jannies(f, G, 15); trims(f, G, 19); vent(f, G, 20)
    for i in range(4):
        amplifier(f, G, 21 + 4 * i, i)
        if i < 3: vent(f, G, 24 + 4 * i)
    supply(f, G, 36); vent(f, G, 38)
    cables(k, G); speaker(k, G); mopbucket(k, G); broom(k, G); dustpan(k, G); notes(k, G); clipboard(k, G); ontop(k, G)
    return PIV


def rack(k, G):
    fx = k.fix; b = G['rack']; L, R_ = XC - HO, XC + HO
    for s in (-1, 1):                                                       # side panels behind a folded front post
        a, c = sorted((XC + s * HI, XC + s * HO)); fx(box('rack post', a, c, ZF - .045, ZF + .008, F + .045, F + 1.8445, b, bevel=.004, seg=2))
        a, c = sorted((XC + s * (HO - .012), XC + s * HO)); fx(box('rack side', a, c, ZB, ZF - .046, F + .046, F + 1.844, b, bevel=.002, seg=1))
        a, c = sorted((XC + s * (HO + .0002), XC + s * (HO + .0045)))
        fx(box('side sheet', a, c, ZB + .030, ZF - .075, F + .115, F + 1.820, b, bevel=.0018, seg=1)); side = k.face(XC + s * (HO + .0045), F + 1.820, (ZB + ZF - .045) / 2, 'left' if s > 0 else 'right')
        rows = [(v, i) for v in (.070, .195, 1.470) for i in range(9)]
        side.fix(flats('louvres', [R(-.130 + i * .030, -.114 + i * .030, v, v + .105) for v, i in rows], G['hole'])); side.fix(flats('louvre lips', [R(-.1325 + i * .030, -.130 + i * .030, v - .001, v + .106, .0009) for v, i in rows], G['gun']))
        for u in (-.155, .155):
            for v in (.016, .85, 1.688): side.G = G; cross(side, u, v, .0060, 0)
    fx(box('rack top', L, R_, ZB, ZF + .008, F + 1.845, F + 1.900, b, bevel=.004, seg=2)); fx(box('rack bottom', L + .001, R_ - .001, ZB, ZF + .007, F + .045, YB - .0005, b, bevel=.003, seg=2))
    fx(box('rack plinth', L + .02, R_ - .02, ZB + .02, ZF - .03, F, F + .046, G['dark'], bevel=0)); fx(box('rack inside', XC - HI, XC + HI, ZF - .044, ZF - .040, YB, YT, G['dark'], bevel=0))
    f = k.face(XC, F + 1.872, ZF + .008, 'front'); f.fix(box('maker plate', -.052, .052, -.0125, .0125, 0, .0012, G['alu'], bevel=.0006, seg=1)); f.fix(letters('maker', 'DINKSOUND', .0088, G['ink'], .088, BOLD), h=.0014)
    f.fix(letters('rack no', 'RACK 1', .0068, G['print']), .218, 0, .0003)


def plate(f, u, n, mat, t=.0030):
    """A front of n rack units from unit u on; returns v of its top edge."""
    v0, v1 = u * U + .0004, (u + n) * U - .0004; f.box('front', -W2, W2, v0, v1, 0, t, mat, bevel=.0009, seg=1); f.top = t
    for a in (-W2 + .0110, W2 - .0110):
        for v in ((v0 + .0110, v1 - .0110) if n > 1 else ((v0 + v1) / 2,)): cross(f, a, v)
    return u * U


def writer(f, mat):
    t = f.top; return lambda s, u, v, h, **kw: f.fix(letters(s.replace('\n', ' '), s, h, mat, **kw), u, v, t + .0003)


def vent(f, G, u):
    v = plate(f, u, 1, G['rack']); f.fix(flats('mesh', [R(-.212, .212, v + .0050, v + .0394)], G['mesh']), h=f.top)


def led(f, G, u, v, m, r=.0026):
    f.fix(flats('led', [N(0, 0, r * 1.7, 10, .0003)], G['plastic']), u, v, f.top); f.fix(cap('led glass', [(r, 0), (r * .62, .0024)], 7, G[m]), u, v, f.top)


def monitor(f, G, u):
    v0 = plate(f, u, 5, G['rack']); t = f.top; P_ = G['print']; w = writer(f, P_)
    c, vc, r = -.108, v0 + .1110, .0850                                      # the round grille: a steel ring and a perforated dome
    f.fix(lathe('grille', 0, 0, [(r, .0008), (r - .002, .0032), (r * .70, .0062), (r * .35, .0078), (0, .0082)], G['cloth'], 36), c, vc, t)
    f.fix(lathe('grille ring', 0, 0, [(r - .001, 0), (r + .0085, 0), (r + .0085, .0022), (r + .0050, .0042), (r, .0042), (r - .001, .0036)], G['gun'], 36), c, vc, t)
    for i in range(6): a = TAU * (i + .5) / 6; cross(f, c + (r + .0150) * math.cos(a), vc + (r + .0150) * math.sin(a), .0040)
    w('BOOTH MONITOR', .098, v0 + .0225, .0100); w('DINKSOUND  BM-5', .098, v0 + .0385, .0062)
    x, y = .062, v0 + .104; f.ticks(x, y, .0265, .0325, 11, -2.36, 2.36, .0011, 5)                # one plain knob, as in the Williamsburg rack
    f.fix(lathe('level knob', 0, 0, [(0, 0), (.0225, 0), (.0225, .003), (.0185, .0055), (.0172, .0190), (.0150, .0205), (0, .0205)], G['plastic'], 26), x, y, t); f.fix(box('knob line', -.0009, .0009, -.0160, -.0050, .0203, .0209, P_, bevel=0), x, y, t, .75)
    for i in (0, 5, 10): a = -2.36 + .472 * i; w(str(i), x + .0400 * math.sin(a), y - .0400 * math.cos(a), .0056)
    w('LEVEL', x, y + .0420, .0062)
    q = (.062, v0 + .1790); f.fix(box('jack plate', -.0150, .0150, -.0150, .0150, 0, .0016, G['alu'], bevel=.0007, seg=1), *q, t); f.fix(lathe('jack', 0, 0, [(.0035, .0016), (.0072, .0016), (.0072, .0046), (.0056, .0056), (.0035, .0050)], G['chrome'], 20), *q, t); f.fix(flats('jack hole', [N(0, 0, .0037, 12, .0021)], G['hole']), *q, t); w('PHONES', q[0] + .0400, q[1], .0052)
    for s, uu, lit in (('L', .134, 7), ('C', .160, 9), ('R', .186, 6)):          # level lamps
        f.fix(box('lamp field', -.0065, .0065, -.0505, .0505, 0, .0010, G['plastic'], bevel=.0004, seg=1), uu, v0 + .1040, t); w(s, uu, v0 + .1620, .0058)
        for i in range(12): f.fix(flats('level lamp', [R(-.0042, .0042, -.0026, .0026, .0014)], G['ledoff' if i >= lit else 'leda' if i > 7 else 'ledg']), uu, v0 + .1480 - i * .0080, t)
    for i, s in ((0, '-30'), (4, '-10'), (8, '0'), (11, '+3')): w(s, .2060, v0 + .1480 - i * .0080, .0046)


def equalizer(f, G, u):
    v0 = plate(f, u, 8, G['blue'], .0036); t = f.top; P_ = G['print']; w = writer(f, P_)
    w('DINKSOUND', -.205, v0 + .0165, .0095, font=BOLD, align='LEFT'); w('HE-10  HABIT EQUALIZER', -.205, v0 + .0310, .0058, align='LEFT'); f.text('display habits', .102, v0 + .0225, .192, .0215, 24); led(f, G, -.026, v0 + .0165, 'ledg'); w('ON', -.026, v0 + .0290, .0045)
    banks = ((('Give up in the ticket line', 'LEAVE THE LINE', 'GIVE UP', '100', '0', '%'), ('Fall asleep after', 'NO CHAT FOR', 'SLEEP', '2 H', '10 S', ''), ('Sleepers go home after', 'SLEEPERS LEAVE', 'GO HOME', '4 H', 'OFF', ''), ('Phone comes out after', 'MESSAGES A MIN', 'PHONE', '20', '2', ''), ('People with a phone', 'HOW MANY HAVE', 'PHONES', '100', '0', '%')),
             (('An usher visit ends in a kick', 'THROWN OUT', 'USHER KICK', '100', '0', '%'), ('Seated emote size', 'EMOTE SIZE', 'SEAT SIZE', '2 X', '.5 X', ''), ('Seated emote height', 'ABOVE THE SEAT', 'SEAT HEIGHT', '120', '0', ''), ('Jannies go home after: lobby', 'GOES HOME AFTER', 'JANNY LOBBY', '1 H', '20 S', ''), ('Jannies go home after: auditorium', 'GOES HOME AFTER', 'JANNY HALL', '1 H', '20 S', '')))
    T, B = .0440, .0840; q = [R(-.212, .212, v0 + .0415, v0 + .0422, .0003), R(-.212, .212, v0 + .1975, v0 + .1982, .0003)]
    for b, bank in enumerate(banks):
        top = v0 + .0445 + b * .1560; c = top + .0690
        for i, (n, over, name, hi, lo, unit) in enumerate(bank):
            x = -.168 + i * B; e = .0004
            for j in range(11): d = .0195 if j % 5 == 0 else .0150; y = c - T + j * T / 5; q += [R(x - d, x - .0050, y - e * (j % 5 == 0) * .4 - .0002, y + e * (j % 5 == 0) * .4 + .0002, .0002), R(x + .0050, x + d, y - e * (j % 5 == 0) * .4 - .0002, y + e * (j % 5 == 0) * .4 + .0002, .0002)]
            w(over, x, top + .0095, .0052, w=.074); f.fader(n, x, c, T, .0250); bluetape(f, name, x, top + .1345, .0770, .0185)
            for s, y in ((hi, c - T), (lo, c + T)): w(s, x + .0305, y, .0054)
            if unit: w(unit, x + .0305, c, .0054)
    f.fix(flats('grid', q, P_), h=t)


def jannies(f, G, u):
    v0 = plate(f, u, 4, G['beige'], .0036); t = f.top; K, P_ = G['ink'], G['print']; w = writer(f, K); vc = v0 + .0830
    w('DINKSOUND', -.205, v0 + .0140, .0078, font=BOLD, align='LEFT'); w('JC-3  JANNY CONTROL', .205, v0 + .0140, .0062, align='RIGHT')
    for a, b in ((-.2070, -.0560), (-.0480, .1080), (.1160, .2070)):          # square plates under the selectors, after the Pictureville dubber
        f.fix(box('selector plate', a, b, v0 + .0270, v0 + .1330, 0, .0012, G['gun'], bevel=.0005, seg=1), h=t)
    f.top = t + .0012; p = writer(f, P_)
    for x, name, n, opts, tape in ((-.1315, 'Who mops the lobby', 3, ('MODS', 'PENGUIN', '3D'), 'LOBBY MOP'), (.0300, 'Where the jannies mop', 4, ('AUTO', 'SCREEN', 'FRONT', 'ALL'), 'MOP WHERE')):
        f.ticks(x, vc, .0275, .0345, n, -2.2, 2.2, .0014); f.pointer(name, x, vc, n, .0235, .0190, marks=False)
        for i, s in enumerate(opts): a = -2.2 + 4.4 * i / (n - 1); p(s, x + .0385 * math.sin(a), vc - .0415 * math.cos(a), .0066, align='LEFT' if math.sin(a) > .1 else 'RIGHT' if math.sin(a) < -.1 else 'CENTER')
        bluetape(f, tape, x, v0 + .1520, .118, t=t)
    x = .1615; f.toggle('Litter', x, vc, 1.15); p('ON', x, vc - .0390, .0070); p('OFF', x, vc + .0350, .0070); bluetape(f, 'LITTER', x, v0 + .1520, .082, t=t); f.top = t


def note(f, G, s, u, v, w, turn=0, h=.0150):
    f.fix(box('masking tape', -w / 2, w / 2, -h / 2, h / 2, 0, .0005, G['masking'], bevel=0), u, v, f.top, turn); f.fix(letters('note ' + s, s, h * .56, G['ink'], w * .94, HAND, res=1), u, v, f.top + .0007, turn)


def trims(f, G, u):
    v0 = plate(f, u, 1, G['silver']); t = f.top; v = v0 + .0150
    for i in range(16):
        x = -.196 + i * .0205; f.fix(flats('trimmer', [N(0, 0, .0064, 12, .0003)], G['ink']), x, v, t); f.fix(flats('trimmer', [N(0, 0, .0050, 10, .0005)], G['alu']), x, v, t); f.fix(flats('slot', [R(-.0040, .0040, -.0008, .0008, .0007)], G['dark']), x, v, t, i * 1.7 % 3)
    f.fix(letters('hall trim', 'HALL EQ', .0060, G['ink']), .175, v, t + .0003); note(f, G, 'DO NOT TOUCH !!', -.075, v0 + .0330, .170, -.008, .0135)


def amplifier(f, G, u, i):
    v0 = plate(f, u, 3, G['amp'], .0040); t = f.top; w = writer(f, G['print']); fan = i % 2 == 0
    f.fix(flats('stripe', [R(-.186, .186, v0 + .0985, v0 + .1035, .0003)], G['stripe']), h=t); w('DGG AUDIO', -.184, v0 + .1170, .0085, align='LEFT'); w(('PA-900' if fan else 'PA-1400') + '  STEREO', .184, v0 + .1170, .0056, align='RIGHT')
    for s in (-1, 1):
        a = s * .2050; f.fix(tube('handle', [(a, v0 + .0240, -.001), (a, v0 + .0240, .0340), (a, v0 + .1090, .0340), (a, v0 + .1090, -.001)], .0048, G['chrome'], seg=0, res=2), h=t)
        for v in (.0240, .1090): f.fix(cap('handle foot', [(.0088, 0), (.0080, .0020)], 10, G['steel']), a, v0 + v, t)
    if fan:                                                                   # two fans behind wire guards
        for c in (-.136, -.044):
            vc = v0 + .0500; f.fix(flats('fan hole', [N(0, 0, .0385, 32, .0003)], G['hole']), c, vc, t); f.fix(flats('fan rim', ring(.0385, .0415, 32, .0006), G['gun']), c, vc, t)
            bl = [([(.012 * math.cos(a), .012 * math.sin(a)), (.012 * math.cos(a + .55), .012 * math.sin(a + .55)), (.036 * math.cos(a + .95), .036 * math.sin(a + .95)), (.036 * math.cos(a + .35), .036 * math.sin(a + .35))], .0005) for a in [TAU * q / 7 for q in range(7)]]; f.fix(flats('blades', bl + [N(0, 0, .0125, 18, .0006)], G['plastic']), c, vc, t)
            f.fix(flats('guard', sum((ring(r - .0008, r + .0008, 16, .0060) for r in (.0130, .0220, .0310, .0395)), []), G['chrome']), c, vc, t)
            f.fix(flats('guard bars', [([(.044 * math.cos(a) + e * math.sin(a), .044 * math.sin(a) - e * math.cos(a)) for a, e in ((q, .001), (q, -.001), (q + math.pi, .001), (q + math.pi, -.001))], .0056) for q in (HV / 2, HV * 1.5)], G['chrome']), c, vc, t)
            for a in range(4): f.fix(cap('guard foot', [(.0042, 0), (.0036, .0066)], 6, G['steel']), c + .0440 * math.cos((a + .5) * HV), vc + .0440 * math.sin((a + .5) * HV), t)
        x0 = .040
    else:                                                                     # upright slots with the heat sink behind them
        S = [(a, -.182 + j * .0085) for a in (v0 + .0125, v0 + .0545) for j in range(25)]
        f.fix(flats('slots', [R(x, x + .0052, a, a + .0370, .0003) for a, x in S], G['hole']), h=t); f.fix(flats('fins', [R(x + .0020, x + .0032, a, a + .0370, .0005) for a, x in S], G['steel']), h=t); x0 = .050
    for j, s in enumerate(('CH 1', 'CH 2')):                                  # screwdriver trims under caps, lamps
        x = x0 + .022 + j * .040; f.fix(cap('gain cap', [(.0105, 0), (.0096, .0016)], 14, G['steel']), x, v0 + .0640, t); f.fix(flats('slot', [R(-.0055, .0055, -.0010, .0010, .0020)], G['dark']), x, v0 + .0640, t, .5 + i * .7 + j)
        w(s, x, v0 + .0850, .0056); led(f, G, x, v0 + .0190, 'ledoff'); led(f, G, x, v0 + .0330, 'ledg' if (i + j) % 3 else 'leda'); led(f, G, x, v0 + .0470, 'ledg')
    for v, s in ((.0190, 'CLIP'), (.0330, 'SIG'), (.0470, 'ON')): w(s, x0 + .090, v0 + v, .0050)
    b = .172; f.fix(box('breaker', -.0095, .0095, -.0150, .0150, 0, .0020, G['plastic'], bevel=.0006, seg=1), b, v0 + .0330, t); f.fix(cap('breaker cap', [(.0055, .0020), (.0050, .0045)], 10, G['blackc']), b, v0 + .0330, t); w('15 A', b, v0 + .0560, .0050)
    note(f, G, ('left + right', 'center', 'sub (loud!)', 'surround')[i], -.020, v0 + .1165, .078, (.03, -.025, .02, -.03)[i], .0145)


def supply(f, G, u):
    v0 = plate(f, u, 2, G['blue']); t = f.top; w = writer(f, G['print']); w('BOOTH POWER', -.205, v0 + .0360, .0072, align='LEFT')
    for i in range(6): x = -.040 + i * .042; f.fix(flats('socket', [N(0, 0, .0160, 20, .0006)], G['plastic']), x, v0 + .0380, t); f.fix(flats('pins', [R(-.0062, -.0040, -.0070, .0010, .0025), R(.0040, .0062, -.0070, .0010, .0025), N(0, .0072, .0026, 8, .0025)], G['hole']), x, v0 + .0380, t); w(str(i + 1), x, v0 + .0660, .0050)
    led(f, G, -.100, v0 + .0360, 'leda', .0042); w('LIVE', -.100, v0 + .0520, .0050)


# ---------------------------------------------------------------- behind and beside it
def cables(k, G):
    fx = k.fix; D = G['duct']; a, b, d, lo, hi = 6.030, 6.095, .064, F + .640, F + 2.2665
    fx(box('slotted duct', a, b, Z0, Z0 + d, lo, hi, D, bevel=.002, seg=1)); fx(box('duct lid', a - .003, b + .003, Z0 + d - .004, Z0 + d + .005, lo - .001, hi, D, bevel=.0015, seg=1))
    n = int((hi - lo - .02) / .025)
    for s, x, u0, u1 in (('right', a, -.020, .028), ('left', b, -.028, .020)): k.face(x, hi, Z0 + d / 2, s).fix(flats('duct slots', [R(u0, u1, .014 + i * .025, .023 + i * .025) for i in range(n)], G['hole']))
    x0, z0 = XC + HO - .035, 15.158; mats = ['blackc', 'grayc', 'blackc', 'bluec', 'blackc', 'grayc', 'redc', 'blackc']     # the loom leaves the open back of the rack and fans out into the duct's slots
    for i in range(15):
        y1 = hi - (.0185 + int(4 + i * 3.4) * .025); y0 = F + 1.250 + (7.5 - i) * .0125; dz = (i % 3 - 1) * .010; sag = .030 + .012 * (i % 4)
        fx(pipe(smooth([(x0 - .02, z0 + dz, y0), (XC + HO + .012, z0 + dz, y0), (XC + HO + .075, z0 + dz * .8, y0 + (y1 - y0) * .30 - sag), (a - .045, Z0 + d / 2 + dz * .4, y1 - sag * .45), (a + .004, Z0 + d / 2, y1)], 3), (.0044, .0036, .0052)[i % 3], G[mats[i % 8]], 4))
    x, y = 6.062, F + .500; fx(box('pull box', x - .070, x + .070, Z0, Z0 + .085, y - .090, y + .090, G['gun'], bevel=.004)); fx(box('pull box lid', x - .066, x + .066, Z0 + .085, Z0 + .089, y - .086, y + .086, G['gun'], bevel=.0015, seg=1))
    fx(box('duct foot', x - .020, x + .020, Z0 + .012, Z0 + .052, y + .089, lo + .001, D, bevel=0)); g = k.face(x, y, Z0 + .089, 'front'); g.G = G
    for u in (-.055, .055):
        for v in (-.075, .075): cross(g, u, v, .0050, 0)
    g.fix(box('sticker', -.034, .034, -.024, .024, 0, .0004, G['bucket'], bevel=0), 0, -.010); g.fix(letters('sticker', '120 V', .0140, G['ink'], .052, BOLD), 0, -.010, .0006)
    ln = even(smooth([(x, Z0 + .044, y - .110), (x, Z0 + .046, y - .200), (x - .004, Z0 + .060, F + .185), (x - .040, Z0 + .090, F + .048), (x - .110, Z0 + .120, F + .0222), (x - .190, Z0 + .148, F + .0222), (x - .243, Z0 + .155, F + .0222)], 12), .0100); fx(pipe(ln, lambda i: (.0195, .0215)[i % 2], G['hose'], 8, 'conduit hose'))   # fat gray hose down to the floor, in under the rack
    fx(lathe('hose nut', x, Z0 + .044, [(0, y - .089), (.030, y - .089), (.030, y - .104), (.026, y - .108), (.026, y - .128), (0, y - .128)], G['steel'], 20))


def speaker(k, G):
    """The booth's own loudspeaker on its bracket, up beside the rack."""
    x, y, z = 5.010, F + 1.985, 15.300; m = frame(x, y, z, .16, .24); h, w, d = .185, .130, .095; put = lambda o: k.fix(place(o, m)); g = m @ Matrix.Translation(P(0, d + .010, 0)) @ Matrix.Rotation(HV, 4, 'X'); on = lambda o, u=0, v=0, e=0: k.fix(place(o, g @ Matrix.Translation(P(u, v, e))))
    put(box('speaker box', -w, w, -d, d, -h, h, G['black'], bevel=.006, seg=2)); put(box('speaker frame', -w + .008, w - .008, d - .001, d + .010, -h + .008, h - .008, G['plastic'], bevel=.004, seg=2))
    on(flats('speaker grille', [R(-.110, .110, -.165, .165)], G['cloth'])); on(box('badge', -.034, .034, -.008, .008, 0, .0014, G['alu'], bevel=.0005, seg=1), .070, .152); on(letters('badge', 'DINKSOUND', .0066, G['ink'], .056, BOLD), .070, .152, .0016)
    k.fix(box('wall plate', x - .045, x + .045, Z0, Z0 + .006, y - .075, y + .075, G['gun'], bevel=.002, seg=1)); k.fix(box('bracket arm', x - .016, x + .016, Z0 + .005, z - .088, y - .012, y + .012, G['gun'], bevel=.003, seg=1))
    for a in (-.03, .03):
        for b in (-.055, .055): k.fix(screw(x + a, Z0 + .006, y + b, G['steel'], .005, 'v'))
    k.fix(pipe(smooth([(x + .055, z - .085, y + .045), (x + .060, z - .125, y + .035), (x + .072, Z0 + .030, y + .080), (x + .075, Z0 + .012, y + .160), (x + .075, Z0 + .012, F + 2.266)], 7), .0036, G['blackc'], 6))


def mopbucket(k, G):
    fx = k.fix; x, z = 5.005, 15.365; Y = G['bucket']; b0, b1 = F + .075, F + .345
    fx(loft('mop bucket', [(x, z, .120, .160, .040, b0), (x, z, .126, .166, .045, b0 + .010), (x, z, .150, .196, .055, b1 - .022), (x, z, .162, .208, .062, b1 - .018), (x, z, .164, .210, .063, b1 - .006), (x, z, .160, .206, .061, b1), (x, z, .148, .194, .052, b1 - .001), (x, z, .143, .189, .050, b1 - .020), (x, z, .137, .182, .047, b1 - .085)], Y, 6))
    q = [(x + (.1365 - .047) * sx + .047 * math.cos(a), z + (.1815 - .047) * sz + .047 * math.sin(a)) for sx, sz, a0 in ((1, 1, 0), (-1, 1, HV), (-1, -1, 2 * HV), (1, -1, 3 * HV)) for a in [a0 + HV * i / 5 for i in range(6)]]; fx(flats('water', [(q, b1 - .083)], G['water']))
    for sx in (-1, 1):                                                          # castors
        for sz in (-1, 1):
            a, c = x + sx * .098, z + sz * .134; fx(rod('wheel', (a - .010, c, F + .028), (a + .010, c, F + .028), .028, G['rubber'], 14)); fx(box('fork', a - .016, a + .016, c - .014, c + .014, F + .057, b0 + .002, G['steel'], bevel=.002, seg=1))
            for s in (-1, 1): fx(box('fork leg', a + s * .0145 - .0015, a + s * .0145 + .0015, c - .009, c + .009, F + .020, F + .058, G['steel'], bevel=0))
    face = upright(x, (b0 + b1) / 2, z + .1815, -math.atan2(.030, .238))          # print on the sloping front
    for s, h, v in (('CAUTION', .0300, -.054), ('WET FLOOR', .0230, -.012), ('JANNY DEPT.', .0130, .022)): fx(place(letters(s, s, h, G['ink'], .150, BOLD), face @ Matrix.Translation(P(0, v, .0016))))
    zc, y0, y1 = z - .090, b1 - .060, b1 + .165; w, d = .118, .080                # the wringer hangs in the back of the bucket: a slatted hopper with its long handle
    fx(loft('wringer', [(x, zc, w - .020, d - .024, .020, y0), (x, zc, w - .012, d - .014, .022, b1 + .012), (x, zc, w, d, .026, y1 - .012), (x, zc, w + .009, d + .009, .030, y1 - .010), (x, zc, w + .009, d + .009, .030, y1), (x, zc, w - .008, d - .008, .022, y1), (x, zc, w - .020, d - .022, .016, b1 + .020)], Y, 5))
    fx(place(flats('wringer slots', [R(-.071 + i * .022, -.061 + i * .022, -.052, .048, .0014) for i in range(7)], G['hole']), upright(x, b1 + .0825, zc + d - .007, -math.atan2(.014, .141))))
    ax = x + w + .012; fx(rod('wringer axle', (ax - .012, zc, y1 - .045), (ax + .018, zc, y1 - .045), .010, G['steel'], 14)); fx(tube('wringer lever', [(ax + .012, zc, y1 - .045), (ax + .012, zc + .050, y1 + .100), (ax + .012, zc + .150, y1 + .235)], .0085, G['steel'], seg=6)); fx(rod('lever grip', (ax + .012, zc + .100, y1 + .1675), (ax + .012, zc + .158, y1 + .2460), .0140, G['blackc'], 14))
    A, B = (x - .004, zc - .006, y1 + .015), (x - .062, Z0 + .0165, F + 1.560); fx(rod('mop handle', A, B, .0130, G['stick'], 14))       # the mop stands in it, its handle against the wall
    fx(place(lathe('handle end', 0, 0, [(0, -.040), (.0140, -.040), (.0140, .004), (.0080, .010), (0, .011)], G['redc'], 14), Matrix.Translation(P(*B)) @ (P(*B) - P(*A)).to_track_quat('Z', 'Y').to_matrix().to_4x4()))
    fx(box('mop clamp', x - .060, x + .060, zc - .024, zc + .018, y1 - .012, y1 + .034, G['steel'], bevel=.006, seg=2)); fx(rod('clamp bolt', (x + .030, zc + .016, y1 + .023), (x + .030, zc + .026, y1 + .023), .008, G['chrome'], 6)); r = random.uniform
    for i in range(24):                                                         # wet yarn, squeezed into the hopper; some ends hang over its lip
        u = -.056 + .112 * (i % 12) / 11; s = 1 if i < 12 else -1
        if s > 0 and i % 5 in (0, 2): pts = [(x + u, zc + .014, y1 - .004), (x + u * 1.25, zc + .050, y1 + .016), (x + u * 1.40, zc + d + .004, y1 + .012), (x + u * 1.42 + r(-.006, .006), zc + d + .0165, y1 - .020), (x + u * 1.45 + r(-.012, .012), zc + d + .0150, y1 - r(.045, .100))]
        else: pts = [(x + u, zc + s * .012, y1 - .004), (x + u * 1.2, zc + s * r(.024, .040), y1 + r(.004, .014)), (x + u * 1.35 + r(-.008, .008), zc + s * r(.034, .045), y1 - .020), (x + u * 1.2 + r(-.01, .01), zc + s * r(.020, .044), y1 - .070)]
        fx(pipe(smooth(pts, 2), .0066, G['cotton'], 4, 'yarn', False))


def broom(k, G):
    fx = k.fix; x, z = 6.262, Z0 + .036; y = F + .060; r = random.uniform
    fx(rod('broom handle', (x, z, y + .330), (x, z, F + 1.500), .0120, G['stick'], 14)); fx(lathe('broom end', x, z, [(.0125, F + 1.470), (.0132, F + 1.472), (.0132, F + 1.500), (.0080, F + 1.508), (0, F + 1.509)], G['redc'], 14))
    fx(loft('broom cap', [(x, z, .100, .0200, .012, y + .205), (x, z, .102, .0220, .013, y + .212), (x, z, .096, .0215, .013, y + .262), (x, z, .050, .0190, .013, y + .300), (x, z, .020, .0180, .012, y + .345), (x, z, .016, .0160, .012, y + .350)], G['redc'], 4, 40)); fx(loft('bristle core', [(x, z, .112, .0130, .006, y + .020), (x, z, .094, .0150, .006, y + .208)], G['bristle'], 2))
    for i in range(54): t = (i % 18) / 17 * 2 - 1; d = (i // 18 - 1) * .0150; fx(rod('bristle', (x + t * .094 + r(-.002, .002), z + d, y + .210), (x + t * .124 + r(-.004, .004), z + d * 1.25 + r(-.002, .002), y + r(0, .012)), .0046, G['bristle'], 3, .0030, caps=False))
    yc = F + 1.330; fx(box('broom clip', x - .030, x + .030, Z0, Z0 + .012, yc - .022, yc + .022, G['steel'], bevel=.002, seg=1))
    for s in (-1, 1): fx(box('clip jaw', x + s * .0165 - .0030, x + s * .0165 + .0030, Z0 + .010, z + .016, yc - .014, yc + .014, G['rubber'], bevel=.002, seg=1))


def dustpan(k, G):
    """The lobby dustpan every cinema usher carried: a black upright pan on a long handle."""
    fx = k.fix; x, z = 6.300, 15.360; B = G['blackc']; w = .128; y = F + .004; prof = [(z + .135, y), (z - .095, y), (z - .110, y + .012), (z - .112, y + .130), (z - .060, y + .138), (z + .020, y + .060), (z + .135, y + .005)]
    for s in (-1, 1):
        bm = bmesh.new(); A = [[bm.verts.new(P(x + s * e, a, b)) for a, b in prof] for e in (w - .003, w)]; bm.faces.new(A[0]); bm.faces.new(A[1])
        for i in range(len(prof)): j = (i + 1) % len(prof); bm.faces.new((A[0][i], A[0][j], A[1][j], A[1][i]))
        fx(from_bm('pan cheek', bm, B, bevel=0))
    fx(box('pan floor', x - w + .003, x + w - .003, z - .110, z + .134, y, y + .004, B, bevel=.0008, seg=1)); fx(box('pan back', x - w + .003, x + w - .003, z - .112, z - .108, y + .004, y + .130, B, bevel=0)); fx(box('pan hood', x - w + .003, x + w - .003, z - .108, z - .060, y + .130, y + .1345, B, bevel=0)); fx(box('pan lip', x - w, x + w, z + .134, z + .146, y - .002, y + .003, G['steel'], bevel=0))
    for u, v, r in ((-.06, .03, .011), (-.02, .06, .009), (.05, .02, .012), (.02, -.01, .010), (.075, .055, .008)): fx(lathe('popcorn', x + u, z + v, [(0, y + .003), (r, y + .006), (r * 1.1, y + .003 + r), (r * .5, y + .003 + r * 1.7), (0, y + .003 + r * 1.8)], G['key'], 7))
    fx(rod('pan handle', (x, z - .096, y + .130), (x, z - .096, F + .800), .0095, G['alu'], 14)); fx(rod('pan grip', (x, z - .096, F + .720), (x, z - .096, F + .845), .0150, B, 14)); fx(box('pan socket', x - .022, x + .022, z - .1115, z - .080, y + .1346, y + .185, B, bevel=.004, seg=2))


def notes(k, G):
    m = upright(6.290, F + 1.720, Z0 + .0012) @ Matrix.Rotation(-.02, 4, 'Z'); put = lambda o, u=0, v=0, h=0, a=0: k.fix(place(o, m @ Matrix.Translation(P(u, v, h)) @ Matrix.Rotation(a, 4, 'Z'))); K = G['ink']
    put(box('rota', -.090, .090, -.120, .120, 0, .0008, G['paper'], bevel=0)); put(letters('rota', 'JANNY ROTA', .0150, K, .150, BOLD), 0, -.094, .0011)
    put(flats('table', [R(-.080, .080, -.076 + i * .034, -.0754 + i * .034, .0011) for i in range(5)] + [R(a, a + .0006, -.076, .060, .0011) for a in (-.080, .010, .034, .058, .0794)], K))
    for i, s in enumerate(('LOBBY', 'HALL', 'RESTROOMS', 'BOOTH')): put(letters(s, s, .0085, K, .078, align='LEFT'), -.075, -.059 + i * .034, .0011)
    x_ = lambda u, v: [([(u - .007, v - .006), (u - .005, v - .008), (u + .007, v + .006), (u + .005, v + .008)], .0012), ([(u + .007, v - .006), (u + .005, v - .008), (u - .007, v + .006), (u - .005, v + .008)], .0013)]
    put(flats('crosses', sum((x_(.0225 + .024 * c, -.059 + .034 * r) for r, c in ((0, 0), (0, 1), (0, 2), (1, 0), (1, 2), (2, 1))), []), G['stripe'])); put(letters('hand', 'who left popcorn ?', .0110, G['redc'], .150, HAND), 0, .084, .0011)
    for a, b, r in ((-.080, -.112, .7), (.080, -.114, -.8)): put(box('tape', -.022, .022, -.009, .009, .0010, .0016, G['masking'], bevel=0), a, b, 0, r)


def clipboard(k, G):
    """The amplifier log, on a hook on the rack's side over the mop."""
    f = k.face(XC - HO - .0050, F + 1.300, 15.415, 'right'); K = G['ink']; a = .025; on = lambda o, u=0, v=0, h=0: f.fix(o, u - v * math.sin(a), v, h, a)
    on(box('clipboard', -.112, .112, -.155, .160, 0, .0032, G['card'], bevel=.0012, seg=1)); on(box('log', -.100, .101, -.128, .150, .0034, .0044, G['paper'], bevel=0)); on(box('log below', -.103, .098, -.126, .153, .0032, .0036, G['paper'], bevel=0))
    on(box('clip', -.045, .045, -.158, -.120, .0032, .0090, G['chrome'], bevel=.0025, seg=1)); on(rod('clip roll', (-.036, -.122, .0100), (.036, -.122, .0100), .0050, G['chrome'], 8)); on(cap('hook', [(.0050, 0), (.0040, .0140)], 8, G['steel']), 0, -.146, .008)
    on(letters('log', 'AMPLIFIER LOG', .0095, K, .120, BOLD), 0, -.104, .0047); on(flats('log lines', [R(-.090, .092, -.082 + i * .0205, -.0815 + i * .0205, .0047) for i in range(11)] + [R(x, x + .0005, -.082, .123, .0047) for x in (-.040, .030)], K))
    for i, (d, n) in enumerate((('12/4', 'ok'), ('12/18', 'loud'), ('12/24', 'ok'))): on(letters('date', d, .0095, G['stripe'], .040, HAND, res=1), -.065, -.071 + i * .0205, .0047); on(letters('entry', n, .0095, G['stripe'], .055, HAND, res=1), .061, -.071 + i * .0205, .0047)
    line = smooth([(-.050, -.120, .012), (-.075, -.080, .012), (-.092, .020, .010), (-.088, .100, .010)], 4); on(pipe(line, .0012, G['grayc'], 3, 'pen string')); on(rod('pen', (-.088, .100, .0098), (-.080, .235, .0098), .0042, G['bluec'], 7))


def ontop(k, G):
    fx = k.fix; y = F + 1.900; m = frame(XC - .130, y, 15.400, .20); put = lambda o: fx(place(o, m)); put(box('carton', -.120, .120, -.090, .090, .0005, .135, G['card'], bevel=.002, seg=1)); put(box('carton tape', -.026, .026, -.0905, .0905, .080, .1356, G['masking'], bevel=0))
    g = m @ Matrix.Translation(P(-.066, .0908, .060)) @ Matrix.Rotation(HV, 4, 'X'); fx(place(box('carton label', -.040, .040, -.024, .024, 0, .0006, G['paper'], bevel=0), g)); fx(place(letters('fuses', 'FUSES', .0170, G['ink'], .070, HAND, res=1), g @ Matrix.Translation(P(0, 0, .0009))))
    line = []                                                                    # a coil of spare cable
    for i in range(4 * 22 + 1): a = TAU * i / 22; r = .084 + .010 * math.sin(a * .77 + 1); line.append(P(XC + .160 + r * math.cos(a), 15.420 + r * math.sin(a), y + .0085 + (i / 88) * .040 + .002 * math.sin(a * 1.7)))
    fx(pipe(line[::2], .0058, G['grayc'], 4, 'spare cable'))
