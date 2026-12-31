"""The 1990s console after N3 "The Cue Bench" (owner's pick, 30 Dec 2026): mismatched steel panels on a dark crinkled desk, blue label
tape, lit square scene buttons, LED bars, a guarded switch. Coordinates of a face: u right from the middle, v down the face toward the
operator, h out of the face. Every moving piece is its own part around its own pivot; the page reads kind, r, top ... and moves it."""
import bpy, bmesh, math
from mathutils import Matrix, Vector
from parts import *
import parts as q_
import kit

XC = 9.55
O = {'rake': (4.890, 15.410, .2014), 'face': (4.892, 15.404, 1.20), 'blue': (4.9235, 15.4035, .2014)}   # y, z of v = 0, lean; blue = the raised scene box
L_, R_ = -.965, 1.018                                                    # the console's ends (left of it stands the projector)
PIV = {}
LABEL, TAPE, HV = 'C:/Windows/Fonts/framd.ttf', 'C:/Windows/Fonts/bahnschrift.ttf', math.pi / 2


def at(face, u=0, v=0, h=0):
    y, z, a = O[face]
    return dict(x=XC + u, y=y - v * math.sin(a) + h * math.cos(a), z=z + v * math.cos(a) + h * math.sin(a), ry=0, lean=a)


def mat(face, u=0, v=0, h=0):
    k = at(face, u, v, h); return frame(k['x'], k['y'], k['z'], 0, k['lean'])



# ---------- the console's own worn finishes (the walls keep theirs from booth.py) ----------
def aged(m, contact=.86, reach=.026, rub=1, steel=(.60, .55, .47), lines=(), spots=(), chips=None, thin=.0032):
    """On top of a paint: dirt where something stands on it or meets it, bare metal where hands rub it.
    lines = (z, y, half width) of folds and lips along the console; spots = (x, z, y) of corners; chips = (chip, metal): paint off the free
    edges. (parts.edges also lights up where two things MEET, a pale halo where it should be dark: here an edge is where little stuff lies
    behind the surface, so `thin` stays under the plate's thickness.
    The back plates lie a millimetre deep in the desk: count from there.)"""
    nt = m.node_tree; b = nt.nodes['Principled BSDF']; R, X, N = q_._range, q_._math, q_._noise; src = lambda k: b.inputs[k].links[0].from_socket if b.inputs[k].links else b.inputs[k].default_value
    link = lambda v, k: nt.links.new(v, b.inputs[k]); col, metal_, ro = src('Base Color'), src('Metallic'), src('Roughness')
    ao = nt.nodes.new('ShaderNodeAmbientOcclusion'); ao.samples = 12; ao.inputs['Distance'].default_value = reach
    near = X(nt, 'MULTIPLY', R(nt, ao.outputs['AO'], .40, .99, contact, 0), R(nt, N(nt, 38, 5), .25, .60, .80, 1))
    col = q_._mix(nt, near, col, (.0060, .0042, .0028))
    open_ = R(nt, ao.outputs['AO'], .50, .78)                                  # 0 in a corner between two things, 1 on a free edge
    back = nt.nodes.new('ShaderNodeAmbientOcclusion'); back.samples = 12; back.inside = True; back.inputs['Distance'].default_value = thin; edge = X(nt, 'MULTIPLY', X(nt, 'SUBTRACT', 1, back.outputs['AO']), open_)
    if chips:
        c = X(nt, 'MULTIPLY', R(nt, edge, .08, .30), R(nt, X(nt, 'ADD', X(nt, 'MULTIPLY', N(nt, 48, 7), .6), X(nt, 'MULTIPLY', N(nt, 9, 3), .4)), .50 - chips[0], .56 - chips[0])); col = q_._mix(nt, c, col, chips[1]); metal_ = c
    if rub:
        sep = nt.nodes.new('ShaderNodeSeparateXYZ'); pos = nt.nodes.new('ShaderNodeNewGeometry').outputs['Position']; nt.links.new(pos, sep.inputs[0]); z = X(nt, 'MULTIPLY', sep.outputs[1], -1)
        hand = R(nt, z, 15.70, 15.85, .30, 1); fine = R(nt, N(nt, 120, 6), .38, .54)     # the nearer to the operator, the more it is touched
        worn = X(nt, 'MULTIPLY', X(nt, 'MULTIPLY', R(nt, edge, .16, .38), R(nt, N(nt, 13, 4), .38, .56)), X(nt, 'MULTIPLY', fine, hand))
        if spots:
            near_ = 9
            for x_, z_, y_ in spots:
                d = nt.nodes.new('ShaderNodeVectorMath'); d.operation = 'DISTANCE'; nt.links.new(pos, d.inputs[0]); d.inputs[1].default_value = P(x_, z_, y_); near_ = X(nt, 'MINIMUM', near_, d.outputs['Value'])
            near_ = X(nt, 'ADD', near_, X(nt, 'MULTIPLY', X(nt, 'SUBTRACT', N(nt, 60, 7), .5), .050)); worn = X(nt, 'MAXIMUM', worn, X(nt, 'MULTIPLY', R(nt, near_, .0060, .0230, 1, 0), R(nt, N(nt, 210, 5), .30, .52, .35, 1)))
        for lz, ly, half in lines:
            dist_ = X(nt, 'SQRT', X(nt, 'ADD', X(nt, 'POWER', X(nt, 'SUBTRACT', z, lz), 2), X(nt, 'POWER', X(nt, 'SUBTRACT', sep.outputs[2], ly), 2)))
            wide = X(nt, 'MULTIPLY', R(nt, N(nt, 9, 5), .40, .66, .08, 1), half)                       # here a hair, there the whole width
            band = R(nt, X(nt, 'DIVIDE', dist_, wide), .45, 1, 1, 0); worn = X(nt, 'MAXIMUM', worn, X(nt, 'MULTIPLY', band, R(nt, N(nt, 110, 7), .36, .62, 0, .75)))
        worn = X(nt, 'MULTIPLY', worn, X(nt, 'MULTIPLY', open_, rub)); col = q_._mix(nt, worn, col, steel); link(X(nt, 'MAXIMUM', metal_, X(nt, 'MULTIPLY', worn, .9)), 'Metallic')
        metal_ = None
        link(X(nt, 'SUBTRACT', ro, X(nt, 'MULTIPLY', worn, .16)), 'Roughness')
    if metal_ is not None and chips: link(metal_, 'Metallic')
    link(col, 'Base Color'); return m


def finishes(M):
    spec = lambda m, v: (setattr(m.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'], 'default_value', v), m)[1]
    LINE = lambda v, h, half: (lambda k: (k['z'], k['y'], half))(at('blue', 0, v, h))
    SPOT = lambda f, u, v, h=.005: (lambda k: (k['x'], k['z'], k['y']))(at(f, u, v, h)); S = lambda v: v * .955 + .032
    return {**M, 'cap': M['black'],
        'crinkle': spec(aged(paint('charcoal crinkle desk', (.0165, .0140, .0125), .66, crinkle=.55, wear=0, dirt=.5, grime=.4), .80, .022, .8, (.40, .36, .31), [(15.9895, 4.7725, .0065)], chips=(-.02, (.20, .15, .11)), thin=.006), .22),
        'sage': spec(aged(paint('sage hammer enamel desk', (.0450, .0495, .0430), .52, crinkle=.35, wear=0, dirt=.80, grime=1.25), spots=[SPOT('rake', L_ + .012, .425), SPOT('rake', S(-.602), .425), SPOT('rake', S(.478), .470), SPOT('rake', S(.795), .470), SPOT('rake', S(.801), .470), SPOT('rake', R_ - .012, .470)], chips=(.035, (.46, .35, .23))), .26),
        'beige': spec(aged(paint('putty enamel desk', (.232, .186, .132), .54, crinkle=.25, wear=0, dirt=.60, grime=1.15), .88, chips=(.045, (.20, .11, .06))), .26),
        'blue': spec(aged(paint('dusty blue enamel desk', (.078, .120, .164), .50, crinkle=.30, wear=0, dirt=.55, grime=1.1), .84, lines=[LINE(.402, 0, .0024), LINE(.4780, -.0170, .0050)], spots=[SPOT('blue', S(-.560), .4780, -.0170), SPOT('blue', S(.468), .4780, -.0170)], chips=(.075, (.52, .40, .27)), thin=.0045), .28),
        'black': spec(aged(paint('black enamel desk', (.0095, .0090, .0088), .48, crinkle=.4, wear=0), .7, .014, .25, (.30, .26, .22), chips=(-.02, (.10, .085, .07)), thin=.0014), .22),
        'key': aged(plain('cream key desk', (.600, .485, .300), .38, coat=.2, vary=.26), .55, .006, 0),
        'lens': aged(plain('milky lens desk', (.385, .345, .280), .34, coat=.25, vary=.12), .75, .007, 0),
        'bezel': spec(aged(paint('black plastic bezel', (.0088, .0076, .0066), .50, wear=.35, radius=.0025, dirt=.4, metal=(.055, .045, .036)), .6, .006, 0), .28),
        'gate': spec(paint('lamp gate bronze', (.026, .021, .017), .46, crinkle=.15, wear=.9, radius=.003, dirt=.5, metal=(.34, .21, .12)), .3),
        'gap': spec(plain('dark inside gap', (.0016, .0014, .0012), .95), 0)}



def gatelight(G):
    """Warm glass before the lamp: yellow-white along the middle, amber toward its rim."""
    m, nt, b = q_._nodes('gate glass'); I = G.inverted(); p = nt.nodes.new('ShaderNodeNewGeometry').outputs['Position']; at = []
    for i, half in ((0, .0092), (1, .050)):                                    # how far across and along the slot, 0 to 1
        d = nt.nodes.new('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; nt.links.new(p, d.inputs[0]); d.inputs[1].default_value = tuple(I[i][:3]); at.append(q_._math(nt, 'ABSOLUTE', q_._math(nt, 'DIVIDE', q_._math(nt, 'ADD', d.outputs['Value'], I[i][3]), half)))
    k = q_._math(nt, 'MAXIMUM', q_._range(nt, at[0], .25, 1), q_._range(nt, at[1], .55, 1))
    nt.links.new(q_._mix(nt, k, (1, .46, .004), (.50, .135, .001)), b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 2.1
    b.inputs['Base Color'].default_value = (.030, .009, .001, 1); b.inputs['Roughness'].default_value = .5; b.inputs['Specular IOR Level'].default_value = .1; return m


def build(M):
    PIV.clear(); M = finishes(M); g = lambda n: M[n]
    def fix(o, m): o['atlas'] = 'console'; return place(o, m)
    def mov(o, name, m): o['atlas'] = 'controls'; o['part'] = name; return place(o, m)
    def pivot(name, face, u, v, h=0, **kw): PIV[name] = {**at(face, u, v, h), 'face': face, **kw}; return mat(face, u, v, h)

    # ---------- the body: a dark crinkled desk top that runs up into the back panel ----------
    pts = [(15.985, 4.752), (15.992, 4.764), (15.985, 4.782), (15.965, 4.7905), (15.905, 4.7862), (15.420, 4.8850), (15.404, 4.8945), (15.3435, 5.0520), (15.332, 5.0640), (15.312, 5.0690), (15.238, 5.0690), (15.238, 4.752)]
    bm = bmesh.new(); a, b = XC + L_, XC + R_; rows = [[bm.verts.new(P(x, z, y)) for z, y in pts] for x in (a, b)]
    bm.faces.new(rows[0]); bm.faces.new(rows[1])
    for i in range(len(pts)): j = (i + 1) % len(pts); bm.faces.new((rows[0][i], rows[0][j], rows[1][j], rows[1][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = from_bm('body', bm, g('crinkle'), bevel=.006, seg=3, angle=20); o['atlas'] = 'console'

    # ---------- small parts ----------
    def cross(face, u, v, r=.0056, h=0):                                    # a Phillips screw in a little countersink
        m = mat(face, u, v, h) @ Matrix.Rotation((u * 37 + v * 91) % 3.1, 4, 'Z')
        fix(lathe('screw', 0, 0, [(0, -.0002), (r, -.0002), (r * .96, .0007), (r * .70, .0013), (0, .0015)], g('steel'), 20), m)
        for q in (0, HV): fix(box('cross', -r * .56, r * .56, -r * .13, r * .13, .0011, .00165, g('dark'), bevel=0), m @ Matrix.Rotation(q, 4, 'Z'))
    def panel(face, u0, u1, v0, v1, m, t=.0050, r=.009, screws=True, inset=.0135):
        n = 6; q = []
        for cu, cv, a0 in ((u1 - r, v0 + r, -HV), (u1 - r, v1 - r, 0), (u0 + r, v1 - r, HV), (u0 + r, v0 + r, math.pi)):
            q += [(cu + r * math.cos(a0 + HV * i / n), cv + r * math.sin(a0 + HV * i / n)) for i in range(n + 1)]
        bm = bmesh.new(); lo, hi = ([bm.verts.new(P(u, v, h)) for u, v in q] for h in (0, t)); bm.faces.new(lo); bm.faces.new(hi)
        for i in range(len(q)): j = (i + 1) % len(q); bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); fix(from_bm('panel', bm, m, bevel=.0016, seg=2, angle=50), mat(face))
        if screws:
            for u in (u0 + inset, u1 - inset):
                for v in (v0 + inset, v1 - inset): cross(face, u, v, h=t)
    def floor(o):                                                          # the last face (the bottom of a recess) is black
        o.data.materials.append(g('gap')); o.data.polygons[len(o.data.polygons) - 1].material_index = 1; return o
    def seat(face, u, v, r, t, h=.0005): fix(lathe('seat', 0, 0, [(r, 0), (r, h), (0, h)], g('gap'), 28), mat(face, u, v, t))      # rubber washer, a hair wider than what stands on it
    def ring(face, u, v, a, b, r, prof, t, name, n=3):                      # a rounded frame round an opening 2a x 2b; prof = (out from the opening, height)
        bm = bmesh.new(); rows = []
        for k, h in prof:
            rows.append([bm.verts.new(P(sx * (a - r) + (r + k) * math.cos(q), sy * (b - r) + (r + k) * math.sin(q), h)) for sx, sy, q0 in ((1, 1, 0), (-1, 1, HV), (-1, -1, math.pi), (1, -1, 3 * HV)) for q in [q0 + HV * i / n for i in range(n + 1)]])
        for A, B in zip(rows, rows[1:]):
            for i in range(len(A)): j = (i + 1) % len(A); bm.faces.new((A[i], A[j], B[j], B[i]))
        bm.faces.new(rows[-1]); fix(floor(from_bm(name, bm, g('bezel'))), mat(face, u, v, t))
    T = .0050                                                              # panels stand this far out of the desk
    def tape(face, s, u, v, w=None, h=.0205, k=.52, t=T):                    # embossed label tape: white letters stand out of blue
        w = w or .0118 * len(s) + .017; tilt = Matrix.Rotation(((u * 53 + v * 17) % 1 - .5) * .035, 4, 'Z'); m = mat(face, u, v, t) @ tilt
        fix(box('tape', -w / 2, w / 2, -h / 2, h / 2, 0, .0007, g('tape'), bevel=.00025, seg=1), m)
        fix(label('tape ' + s, [s], w - .011, h * k / .86, g('raised'), .0006, TAPE, 1), m @ Matrix.Translation((0, 0, .0009)))
    def word(face, s, u, v, h=.0072, w=.060, m=None, t=T): fix(label('print ' + s, s.split('\n'), w, h * (1 + 1.1 * s.count('\n')), m or g('print'), .0003, LABEL, 1), mat(face, u, v, t + .0001))
    def ticks(face, u, v, r0, r1, n, a0, a1, w=.0011, big=1, t=T, m=None):
        for i in range(n):
            q = a0 + (a1 - a0) * i / (n - 1); r = r1 if i % big == 0 else r1 - (r1 - r0) * .42
            fix(box('tick', -w / 2, w / 2, -r, -r0, 0, .0003, m or g('print'), bevel=0), mat(face, u, v, t) @ Matrix.Rotation(-q, 4, 'Z'))
    def toggle(name, face, u, v, k=1.0, t=T):
        fix(lathe('washer', 0, 0, [(0, 0), (.0170 * k, 0), (.0170 * k, .0012), (.0128 * k, .0016), (0, .0016)], g('steel'), 32), mat(face, u, v, t))
        fix(rod('hex', (0, 0, .0014), (0, 0, .0052 * k), .0126 * k, g('chrome'), 6), mat(face, u, v, t)); fix(lathe('neck', 0, 0, [(.0092 * k, .004), (.0092 * k, .0098 * k), (.0078 * k, .0112 * k), (.0050 * k, .0100 * k), (0, .0080 * k)], g('chrome'), 28), mat(face, u, v, t))
        p = pivot(name, face, u, v, t + .0075 * k, r=.019 * k, top=.034 * k, kind='toggle')
        mov(lathe(name, 0, 0, [(0, -.002), (.0030 * k, -.002), (.0034 * k, .008 * k), (.0050 * k, .024 * k), (.0064 * k, .0315 * k), (.0064 * k, .0350 * k), (.0048 * k, .0388 * k), (0, .0402 * k)], g('chrome'), 26), name, p)
    def button(name, face, u, v, r, m, up=.0125, t=T, ring='bezel'):        # round push button in a collar
        seat(face, u, v, r * 1.36, t)
        fix(floor(lathe('collar', 0, 0, [(r * 1.31, 0), (r * 1.32, .0010), (r * 1.26, .0046), (r + .0027, .0056), (r + .0017, .0044), (r + .0017, .0007)], g(ring), 36)), mat(face, u, v, t))
        p = pivot(name, face, u, v, t, r=r * 1.5, top=up, kind='push', travel=.0060)
        mov(lathe(name, 0, 0, [(0, .001), (r, .001), (r, up - .0030), (r * .95, up - .0010), (r * .84, up), (r * .5, up - .0006), (0, up - .0009)], m, 36), name, p)
    def rocker(name, face, u, v, w, d, m, t=T):                              # a cream paddle in a black frame
        ring(face, u, v, w / 2 + .0015, d / 2 + .0015, .0016, [(.0030, 0), (.0030, .0024), (.0022, .0032), (.0008, .0032), (0, .0024), (0, .0004)], t, 'rocker frame')
        p = pivot(name, face, u, v, t + .0028, r=max(w, d) * .72, top=.012, kind='rocker')
        s = [(-d / 2, .0010), (-d / 2 + .0010, .0036), (-d * .08, .0062), (d / 2 - .0014, .0168), (d / 2, .0148), (d / 2, -.004), (-d / 2, -.004)]
        bm = bmesh.new(); A = [[bm.verts.new((x, -y, z)) for y, z in s] for x in (-w / 2, w / 2)]; bm.faces.new(A[0]); bm.faces.new(A[1])
        for i in range(len(s)): j = (i + 1) % len(s); bm.faces.new((A[0][i], A[0][j], A[1][j], A[1][i]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); mov(from_bm(name, bm, m, bevel=.0010, seg=2, angle=25), name, p)
    def knob(name, face, u, v, r, h, sweep, t=T, flutes=26, line='print'):    # big ribbed instrument knob
        p = pivot(name, face, u, v, t + .0004, r=r * 1.2, top=h, kind='turn', sweep=sweep); bm = bmesh.new(); n = flutes * 6; rows = []; seat(face, u, v, r * .95, t, .0014)
        for hh, kr, fl in ((.0018, .985, 0), (h * .08, 1.0, 0), (h * .10, .955, .045), (h * .86, .925, .045), (h * .93, .90, .01), (h, .82, 0)):
            rows.append([bm.verts.new((r * (kr - fl * (.5 + .5 * math.cos(flutes * q))) * math.cos(q), r * (kr - fl * (.5 + .5 * math.cos(flutes * q))) * math.sin(q), hh)) for q in [2 * math.pi * i / n for i in range(n)]])
        for x, y in zip(rows, rows[1:]):
            for i in range(n): bm.faces.new((x[i], x[(i + 1) % n], y[(i + 1) % n], y[i]))
        bm.faces.new(rows[-1]); mov(from_bm(name, bm, g('plastic'), smooth=True, bevel=.0003, seg=1), name, p)
        mov(lathe(name + ' cap', 0, 0, [(0, h - .0008), (r * .66, h - .0008), (r * .66, h + .0006), (r * .62, h + .0011), (0, h + .0007)], g('cap'), 40), name, p)
        mov(box(name + ' line', -.0014, .0014, -r * .80, -r * .30, h + .0006, h + .0016, g(line), bevel=0), name, p)
    def pointer(name, face, u, v, r, h, m, sweep, t=T, line='print', skirt='plastic'):   # bar-shaped selector
        p = pivot(name, face, u, v, t + .0004, r=r * 1.3, top=h, kind='turn', sweep=sweep)
        seat(face, u, v, r * .95, t, .0014)
        mov(lathe(name, 0, 0, [(0, .0016), (r * .985, .0016), (r, h * .22), (r * .93, h * .34), (r * .80, h * .38), (0, h * .38)], g(skirt), 44), name, p)
        bm = bmesh.new(); bar = [(-.30, .62), (.30, .62), (.36, .1), (.25, -.62), (.10, -1.02), (-.10, -1.02), (-.25, -.62), (-.36, .1)]
        lo, hi = ([bm.verts.new(P(r * x * k, r * y * k, z)) for x, y in bar] for z, k in ((h * .30, 1), (h, .86))); bm.faces.new(lo); bm.faces.new(hi)
        for i in range(8): j = (i + 1) % 8; bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); mov(from_bm(name + ' bar', bm, m, bevel=.0016, seg=3, angle=25), name, p)
        mov(box(name + ' line', -.0010, .0010, -r * .84, -r * .28, h - .0002, h + .0006, g(line), bevel=0), name, p)
    S = lambda v: v * .955 + .032                                            # the picture's u, squeezed to leave the projector its corner

    # ---------- back panel ----------
    V = -.088
    panel('face', L_ + .022, S(-.512), -.172, -.010, g('sage')); tape('face', 'WEATHER', S(-.866), -.146); tape('face', 'CITY', S(-.686), -.146); tape('face', 'EVENTS', S(-.591), -.146)
    for u, n, w in ((-.930, 'Snow', 'SNOW'), (-.866, 'Snowstorm', 'STORM'), (-.802, 'Blizzard', 'BLIZZARD'), (-.686, 'City view', 'VIEW'), (-.623, 'Timed events: lobby', 'LOBBY'), (-.559, 'Timed events: auditorium', 'HALL')):
        toggle(n, 'face', S(u), V + .004); word('face', w, S(u), V + .044, .0066, .050)
    panel('face', S(-.503), S(.476), -.172, -.010, g('black'), .0030, screws=False)
    for u, n, s in ((-.3395, 'Seats filled', 'SEATS'), (-.016, 'Chat speed', 'CHAT'), (.307, 'Film download', 'FILM')):   # LED bars: the page lights them
        u = S(u); panel('face', u - .149, u + .149, -.166, -.016, g('black'), .0062, .007, inset=.0115); tape('face', s, u, -.137, t=.0062)
        fix(box('window rim', -.121, .121, -.0235, .0235, .0060, .0080, g('bezel'), bevel=.0010, seg=2), mat('face', u, V + .022)); fix(box('window', -.117, .117, -.0195, .0195, .0070, .0086, g('glass'), bevel=0), mat('face', u, V + .022))
        PIV[n] = {**at('face', u, V + .022, .0088), 'face': 'face', 'kind': 'bar', 'r': .06, 'w': .212, 'h': .021, 'n': 14}
    panel('face', S(.482), S(.690), -.172, -.010, g('sage')); panel('face', S(.694), S(.925), -.172, -.010, g('sage'))
    sc = [math.radians(a) for a in (-80, -40, 0, 40, 80)]; u = S(.586)
    tape('face', 'SCREEN', u, -.147); ticks('face', u, V + .024, .037, .045, 5, sc[0], sc[-1]); pointer('Cinema screen', 'face', u, V + .024, .0315, .022, g('plastic'), 1.396)
    for a, w in zip(sc, ('AUTO', 'NEXT', 'LOAD', 'CROWD', 'FILM')): word('face', w, u + .064 * math.sin(a) * 1.05, V + .024 - .0515 * math.cos(a), .0054, .028)
    u = S(.8095); tape('face', 'FILTER', u, -.147); ticks('face', u, V + .012, .041, .053, 13, -2.3, 2.3); pointer('Filter for the auditorium', 'face', u, V + .012, .034, .022, g('plastic'), 2.3); word('face', 'OFF', u - .046, V + .062, .0056, .03)
    # film shots: a narrow strip where desk and back panel meet
    panel('rake', S(-.335), S(.292), .0015, .0465, g('sage'), .0060, .005, inset=.0105); tape('rake', 'SHOTS', S(-.255), .0240, t=.0060)
    for i, (n, w) in enumerate((('Film shot T1: into the film', 'T1'), ('Film shot T2: out of the film', 'T2'), ('Film shot T3: back to the room', 'T3'), ('Film shot T3 reversed: over the heads', 'T3 R'), ('Film shot T2 reversed: into the film', 'T2 R'), ('Stop the film shot', 'STOP'))):
        u = S(-.150 + i * .0745); button(n, 'rake', u, .0195, .0128, g('key'), .0115, .0060); word('rake', w, u, .0405, .0055, .034, t=.0060)

    # ---------- camera ----------
    panel('rake', L_ + .012, S(-.602), .058, .425, g('sage')); tape('rake', 'CAMERA', S(-.810), .083)
    for i, (n, w) in enumerate((('Wide shot', 'WIDE'), ('Follow the next arrival', 'NEXT'), ('Follow someone now', 'ANYONE'), ('Push to the screen', 'PUSH IN'), ('Ease out', 'EASE'), ('Automatic director', 'AUTO'))):
        u = S(-.972 + i * .0635); rocker(n, 'rake', u, .150, .0265, .046, g('key')); word('rake', w, u, .189, .0062, .050)
    for u, n, w, lo, hi in ((-.940, 'Follow someone every', 'EVERY', '30 S', '30 M'), (-.806, 'Follow zoom', 'ZOOM', '1.2X', '3X')):
        u = S(u); ticks('rake', u, .300, .053, .0600, 11, -2.2, 2.2, .0010, 5); knob(n, 'rake', u, .300, .0465, .034, 2.2); word('rake', w, u, .378, .0078, .06); word('rake', lo, u - .040, .357, .0050, .03); word('rake', hi, u + .040, .357, .0050, .03)
    u = S(-.672); ticks('rake', u, .300, .046, .058, 21, -2.2, 2.2, .0011, 5); pointer('City view zoom', 'rake', u, .300, .0345, .030, g('yellow'), 2.2, line='dark'); word('rake', 'CITY ZOOM', u, .378, .0078, .078)

    # ---------- middle row ----------
    panel('rake', S(-.592), S(-.216), .062, .214, g('beige')); tape('rake', 'AUDIENCE', S(-.404), .087)
    for i, (n, w) in enumerate((('Audience: wave', 'WAVE'), ('Audience: phone lights', 'PHONES'), ('Audience: standing ovation', 'OVATION'), ('Audience: wrong row', 'WRONG ROW'))):
        u = S(-.518 + i * .0765); button(n, 'rake', u, .144, .0205, g('plastic'), .0165); word('rake', w, u, .186, .0062, .062, g('ink'))
    panel('rake', S(-.210), S(.118), .062, .214, g('beige')); tape('rake', 'BREAK', S(-.046), .087)
    for i, (n, w) in enumerate((('Intermission: 5 minutes', '5'), ('Intermission: 10 minutes', '10'), ('Intermission: 15 minutes', '15'), ('End the intermission', 'END'))):
        u = S(-.146 + i * .0668); rocker(n, 'rake', u, .143, .0285, .050, g('key')); word('rake', w, u, .186, .0068, .04, g('ink'))
    panel('rake', S(.124), S(.470), .062, .214, g('sage')); tape('rake', 'EVENT', S(.297), .087)
    for u, n, w, m in ((.217, 'Start the loaded event', 'START', 'greencap'), (.377, 'Stop the event', 'STOP', 'redcap')):
        u = S(u); ring('rake', u, .137, .0325, .0178, .0100, [(.0042, 0), (.0042, .0030), (.0030, .0044), (.0012, .0044), (0, .0032), (0, .0005)], T, 'oval well', 4); p = pivot(n, 'rake', u, .137, T, r=.034, top=.0150, kind='push', travel=.0055)
        q = [(.0305 * math.copysign(abs(math.cos(t)) ** .55, math.cos(t)), .0158 * math.copysign(abs(math.sin(t)) ** .55, math.sin(t))) for t in [2 * math.pi * i / 48 for i in range(48)]]
        bm = bmesh.new(); rows = [[bm.verts.new((x * k, y * k, h)) for x, y in q] for h, k in ((.001, 1), (.0110, 1), (.0136, .95), (.0150, .84))]
        for A, B in zip(rows, rows[1:]):
            for i in range(48): bm.faces.new((A[i], A[(i + 1) % 48], B[(i + 1) % 48], B[i]))
        bm.faces.new(rows[-1]); mov(from_bm(n, bm, g(m), smooth=True), n, p); tape('rake', w, u, .183, h=.0180)

    # ---------- the blue box: scenes ----------
    s = [(.222, -.034), (.2275, .0000), (.402, .0000), (.4235, -.0125), (.4780, -.0170), (.4780, -.036)]; u0, u1 = S(-.560), S(.468)
    bm = bmesh.new(); A = [[bm.verts.new(P(u, v - .0065 * 0, h)) for v, h in s] for u in (u0, u1)]; bm.faces.new(A[0]); bm.faces.new(A[1])
    for i in range(len(s)): j = (i + 1) % len(s); bm.faces.new((A[0][i], A[0][j], A[1][j], A[1][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); fix(from_bm('scene box', bm, g('blue'), bevel=.0032, seg=3, angle=8), mat('blue'))
    for u in (u0 + .017, u1 - .017):
        for v in (.241, .388): cross('blue', u, v, .0066)
        cross('blue', u, .462, .0056, -.0157)
    for i, (n, w) in enumerate((('Seating', 'SEAT'), ('Pre-show', 'PRE'), ('Film', 'FILM'), ('Film, no zoom', 'FIXED'), ('Credits', 'CREDITS'), ('After the film', 'AFTER'))):
        u = S(-.449 + i * .1374); B, L = .0390, .0262                            # black bezel, lens
        for a, b, c, d in ((-B, B, -B, -L), (-B, B, L, B), (-B, -L, -L, L), (L, B, -L, L)): fix(box('bezel', a, b, c, d, 0, .0120, g('bezel'), bevel=.0022, seg=2), mat('blue', u, .293))
        fix(box('bezel floor', -L, L, -L, L, 0, .0012, g('gap'), bevel=0), mat('blue', u, .293))
        for a in (-1, 1):
            for b in (-1, 1): cross('blue', u + a * (B - .0062), .293 + b * (B - .0062), .0030, .0120)
        p = pivot(n, 'blue', u, .293, 0, r=.034, top=.0095, kind='lens', travel=.0045, w=2 * L)
        mov(box(n, -L + .0020, L - .0020, -L + .0020, L - .0020, .001, .0090, g('lens'), bevel=.0018, seg=3), n, p); tape('blue', w, u, .359, max(.074, .0118 * len(w) + .017), .0235, t=0)
    toggle('Automatic scenes', 'blue', S(.380), .290, 1.25, 0); tape('blue', 'AUTO', S(.380), .356, .078, .0235, t=0)
    # a strip of film, taped and clamped to the sloping edge
    lo = Matrix.Translation(P(0, .4285, -.0121)) @ Matrix.Rotation(-math.atan2(.0045, .0545), 4, 'X'); E = mat('blue') @ lo; a, b = S(-.345), S(.190)
    fix(box('film strip', a, b, .0035, .0385, .0004, .0010, g('film'), bevel=0), E); bm = bmesh.new(); hole = glow('film window', (.80, .26, .045), .060); n = int((b - a) / .0072)
    for i in range(n):
        for v in (.0056, .0364): fix(box('perforation', a + .002 + i * .0072, a + .0052 + i * .0072, v - .0011, v + .0011, .0010, .0012, g('print'), bevel=0), E)
    for i in range(14):                                                  # two people in every picture, moving a little from one to the next
        x = a + .012 + i * (b - a - .024) / 14; q = (b - a - .024) / 14 - .0045; fix(box('frame', x, x + q, .0098, .0322, .0010, .0013, hole, bevel=0), E); j = i - (i > 5) * 6
        fix(box('ground', x, x + q, .0288, .0322, .0013, .00142, g('ink'), bevel=0), E); fix(box('sky', x, x + q * (.30 + .02 * j), .0098, .0150, .0013, .0014, g('film'), bevel=0), E)
        for o_, r in ((.34 + .02 * j, .0034), (.66 - .016 * j, .0030)):
            y = .0186 + (.0034 - r) * 3; fix(rod('head', (x + q * o_, y, .0013), (x + q * o_, y, .00145), r, g('ink'), 16), E)
            fix(box('body', x + q * o_ - r * 1.55, x + q * o_ + r * 1.55, y + r * .9, .0300, .0013, .0015, g('ink'), bevel=0), E)
    for x in (a, b): fix(box('masking', x - .017, x + .015, -.0015, .0445, .0012, .0017, g('masking'), bevel=.0002, seg=1), E @ Matrix.Translation((x, -.02, 0)) @ Matrix.Rotation(.05 if x == a else -.04, 4, 'Z') @ Matrix.Translation((-x, .02, 0)))
    for x in (a + (b - a) * .335, a + (b - a) * .665):
        fix(box('clamp', x - .0155, x + .0155, .0005, .0425, .0012, .0052, g('steel'), bevel=.0022, seg=3), E); fix(lathe('clamp screw', x, .0215, [(0, .005), (.0068, .005), (.0064, .0068), (.0040, .0078), (0, .0080)], g('chrome'), 22), E); fix(box('clamp slot', x - .0048, x + .0048, .0208, .0222, .0074, .0082, g('dark'), bevel=0), E)
    # the coiled lead that leaves through a grommet
    q = mat('blue', u0 + .030, .4500, -.0148); fix(lathe('grommet', 0, 0, [(.0100, 0), (.0205, 0), (.0205, .0040), (.0165, .0068), (.0125, .0060), (.0100, .0020)], g('plastic'), 30), q)
    start = Vector(P(XC + u0 + .030, *(lambda k: (k['z'], k['y']))(at('blue', 0, .4500, -.0110)))); way = [start, start + Vector((-.012, -.022, .020)), start + Vector((-.045, -.052, .006)), start + Vector((-.105, -.092, -.010)), Vector(P(XC + u0 - .150, 15.990, 4.803)), Vector(P(XC + u0 - .185, 16.018, 4.765)), Vector(P(XC + u0 - .195, 16.024, 4.60))]
    line = []; w = [way[0]] + way + [way[-1]]
    for A, B, C_, D_ in zip(w, w[1:], w[2:], w[3:]):
        for i in range(40): t = i / 40; line.append(.5 * (2 * B + (C_ - A) * t + (2 * A - 5 * B + 4 * C_ - D_) * t * t + (3 * B - A - 3 * C_ + D_) * t ** 3))
    pts, s_, side = [], 0, Vector((0, 0, 1))
    for A, B in zip(line, line[1:]):
        d = B - A; k = max(1, int(d.length / .0011)); dn = d.normalized() if d.length else Vector((1, 0, 0)); side = (side - dn * side.dot(dn)).normalized(); up = dn.cross(side)
        for i in range(k): s_ += d.length / k; r = .0088 * min(1, max(0, (s_ - .022) / .018)); f = s_ / .0092 * 2 * math.pi; c = A + d * i / k + (side * math.cos(f) + up * math.sin(f)) * r; pts.append((c.x, -c.y, c.z))
    o = tube('coiled lead', pts, .0036, g('plastic'), seg=8, bez=False); o['atlas'] = 'console'

    # ---------- right: speeds, lobby, cataclysm, house ----------
    panel('rake', S(.478), S(.795), .058, .288, g('sage')); tape('rake', 'SPEED', S(.636), .083)
    for i, (n, w) in enumerate((('Storm speed', 'WIND'), ('Crowd limit outside', 'CROWD'), ('Walking speed', 'WALK'), ('Chat bubble time', 'BUBBLE'))):
        u = S(.528 + i * .0715); v = .179; fix(box('fader slot', -.0040, .0040, -.069, .069, -.0002, .0004, g('gap'), bevel=0), mat('rake', u, v, T))
        for j in range(9): e = .0165 if j % 4 == 0 else .0125; [fix(box('mark', a, b, -.056 + j * .014 - .0005, -.056 + j * .014 + .0005, 0, .0003, g('print'), bevel=0), mat('rake', u, v, T)) for a, b in ((-e, -.0070), (.0070, e))]
        p = pivot(n, 'rake', u, v, T + .001, r=.024, top=.017, kind='slide', travel=.0545)
        mov(box(n, -.0030, .0030, -.004, .004, -.001, .010, g('steel'), bevel=0), n, p); s = [(-.0125, .0085), (-.0118, .0205), (-.0060, .0215), (0, .0168), (.0060, .0215), (.0118, .0205), (.0125, .0085)]
        bm = bmesh.new(); A = [[bm.verts.new(P(x, y, z)) for y, z in s] for x in (-.0170, .0170)]; bm.faces.new(A[0]); bm.faces.new(A[1])
        for a in range(7): b = (a + 1) % 7; bm.faces.new((A[0][a], A[0][b], A[1][b], A[1][a]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); mov(from_bm(n + ' cap', bm, g('steel'), bevel=.0010, seg=2, angle=25), n, p); mov(box(n + ' line', -.0171, .0171, -.0007, .0007, .0166, .0174, g('dark'), bevel=0), n, p); word('rake', w, u, .264, .0064, .056)
    panel('rake', S(.801), R_ - .012, .058, .470, g('sage')); tape('rake', 'LOBBY', S(.866), .083)
    for u, n, w in ((.832, 'Fly to the lobby', 'FLY'), (.902, 'Cut to the lobby', 'CUT')): toggle(n, 'rake', S(u), .128); word('rake', w, S(u), .160, .0066, .04)
    u, v = S(.858), .222; fix(lathe('lock', 0, 0, [(0, 0), (.0230, 0), (.0235, .0016), (.0205, .0040), (.0180, .0044), (.0172, .0092), (.0140, .0100), (0, .0098)], g('chrome'), 40), mat('rake', u, v, T))
    p = pivot('Cataclysm key', 'rake', u, v, T + .0098, r=.030, top=.030, kind='key'); mov(box('key blade', -.0010, .0010, -.0056, .0056, -.004, .014, g('chrome'), bevel=.0003, seg=1), 'Cataclysm key', p)
    n = 28; bm = bmesh.new(); A = [[bm.verts.new((x, .0125 * math.cos(2 * math.pi * i / n), .0245 + .0125 * math.sin(2 * math.pi * i / n))) for i in range(n)] for x in (-.0011, .0011)]; bm.faces.new(A[0]); bm.faces.new(A[1])
    for i in range(n): bm.faces.new((A[0][i], A[0][(i + 1) % n], A[1][(i + 1) % n], A[1][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); mov(from_bm('key bow', bm, g('chrome'), bevel=.0004, seg=1, angle=40), 'Cataclysm key', p); mov(rod('key hole', (-.0013, 0, .0305), (.0013, 0, .0305), .0032, g('dark'), 14), 'Cataclysm key', p)
    ring = [(.0115 * math.sin(t) * .35, .0135 * math.sin(t) + .004, .0305 - .0135 + .0135 * math.cos(t)) for t in [2 * math.pi * i / 26 for i in range(27)]]; mov(tube('key ring', ring, .0011, g('steel'), seg=8, bez=False), 'Cataclysm key', p); word('rake', 'UNLOCK', u, v + .044, .0062, .05)
    # guarded switch: a small toggle under a red cover that swings up
    panel('rake', S(.478), S(.795), .296, .470, g('sage')); u, v = S(.566), .366; tape('rake', 'CATACLYSM', u, .440, .118, .0215); tape('rake', 'REPAIR', S(.716), .440, h=.0215)
    fix(box('guard base', -.0245, .0245, -.0440, .0420, 0, .0040, g('steel'), bevel=.0014, seg=2), mat('rake', u, v, T)); fix(box('guard well', -.0190, .0190, -.0330, .0400, .0040, .0046, g('gap'), bevel=0), mat('rake', u, v, T)); toggle('Cataclysm', 'rake', u, v + .006, .62, T + .0040)
    for a in (-1, 1): fix(box('guard ear', a * .0215 - .0016, a * .0215 + .0016, -.0420, -.0260, .0035, .0190, g('steel'), bevel=.0012, seg=2), mat('rake', u, v, T))
    p = pivot('Cataclysm guard', 'rake', u, v - .0350, T + .0135, r=.036, top=.030, kind='guard'); W = .0195; s = [(-.0075, -.0065), (-.0085, .0060), (-.0010, .0205), (.0120, .0265), (.0480, .0265), (.0640, .0150), (.0600, -.0030), (.0560, -.0070), (.0500, -.0085), (0, -.0085)]
    bm = bmesh.new(); A = [[bm.verts.new(P(x, y, z)) for y, z in s] for x in (-W, -W + .0022, W - .0022, W)]
    for i in (0, 1, 2, 3): bm.faces.new(A[i])
    for a, b in ((0, 1), (2, 3)):
        for i in range(len(s)): j = (i + 1) % len(s); bm.faces.new((A[a][i], A[a][j], A[b][j], A[b][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); mov(from_bm('guard cheeks', bm, g('red'), bevel=.0006, seg=1, angle=30), 'Cataclysm guard', p)
    bm = bmesh.new(); t = .0022; top_ = s[1:6]; inn = [(-.0062, .0058), (.0006, .0186), (.0126, .0243), (.0472, .0243), (.0628, .0133)]
    A = [[bm.verts.new(P(x, y, z)) for y, z in top_ + inn[::-1]] for x in (-W + .001, W - .001)]; bm.faces.new(A[0]); bm.faces.new(A[1]); k = len(A[0])
    for i in range(k): j = (i + 1) % k; bm.faces.new((A[0][i], A[0][j], A[1][j], A[1][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); mov(from_bm('guard roof', bm, g('red'), bevel=.0008, seg=2, angle=20), 'Cataclysm guard', p); mov(rod('guard pin', (-.0245, 0, 0), (.0245, 0, 0), .0030, g('chrome'), 14), 'Cataclysm guard', p)
    button('Repair everything', 'rake', S(.716), .368, .0290, g('redcap'), .0240, T, 'chrome')
    # house lights: a curved steel plate with a slot, the big black handle
    u, v = R_ - .060, .330; fix(box('house plate', -.0320, .0320, -.108, .108, 0, .0040, g('steel'), bevel=.0025, seg=2), mat('rake', u, v, T)); fix(box('house slot', -.0085, .0085, -.084, .084, .0036, .0044, g('gap'), bevel=0), mat('rake', u, v, T))
    for a in (-1, 1): [cross('rake', u + a * .0235, v + b * .099, .0048, T + .0040) for b in (-1, 1)]
    for j in range(9): e = .0245 if j % 4 == 0 else .0195; fix(box('house mark', -e, -.0125, -.072 + j * .018 - .0005, -.072 + j * .018 + .0005, .0040, .0043, g('ink'), bevel=0), mat('rake', u, v, T))
    word('rake', 'UP', u + .0205, v - .076, .0060, .02, g('ink'), T + .004); word('rake', 'DN', u + .0205, v + .076, .0060, .02, g('ink'), T + .004); tape('rake', 'HOUSE', u - .004, .4530, h=.0195)
    p = pivot('House lights', 'rake', u, v, -.045, r=.046, top=.235, kind='house')
    mov(rod('house rod', (0, 0, 0), (0, 0, .182), .0068, g('chrome'), 24), 'House lights', p); mov(lathe('house nut', 0, 0, [(0, .160), (.0120, .160), (.0128, .164), (.0120, .176), (0, .177)], g('chrome'), 28), 'House lights', p)
    mov(lathe('house grip', 0, 0, [(0, .174), (.0145, .174), (.0165, .180), (.0185, .200), (.0235, .232), (.0275, .258), (.0283, .272), (.0255, .289), (.0180, .300), (.0080, .305), (0, .306)], g('plastic'), 44), 'House lights', p)
    # ---------- the projector's lamp gate: a lit slot in a steel frame on the turret's corner, beside the lens as seen from the seat ----------
    a, b, y0, y1 = (8.584, 15.424), (8.609, 15.4020), 5.376, 5.524; way = Vector((b[0] - a[0], -(b[1] - a[1]), 0)); w = way.length; way.normalize(); out = Vector((-way.y, way.x, 0))
    if out.y > 0: out = -out
    G = Matrix(((way.x, 0, out.x, (a[0] + b[0]) / 2), (way.y, 0, out.y, -(a[1] + b[1]) / 2), (0, 1, 0, (y0 + y1) / 2), (0, 0, 0, 1)))     # local x across, y up, z toward the seat
    foot = [(8.560, 15.366), (b[0], 15.366), b, a, (8.560, 15.424)]; bm = bmesh.new(); lo, hi = ([bm.verts.new(P(x, z, y)) for x, z in foot] for y in (y0, y1)); bm.faces.new(lo); bm.faces.new(hi)
    for i in range(5): j = (i + 1) % 5; bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); fix(from_bm('lamp gate', bm, g('gate'), bevel=.0015, seg=2), Matrix())
    H, W, s, e = (y1 - y0) / 2, w / 2, .0092, .050                              # the slot's half width and half height
    for x0, x1, v0, v1, k in ((-W, -s, -H, H, .0085), (s, W, -H, H, .0085), (-s, s, e, H, .0070), (-s, s, -H, -e, .0070)): fix(box('gate frame', x0, x1, v0, v1, 0, k, g('gate'), bevel=.0012, seg=2), G)
    fix(box('gate glass', -s, s, -e, e, .0004, .0022, gatelight(G), bevel=0), G)
    for v in (-1, 1): fix(lathe('gate screw', 0, v * (H - .0115), [(.0042, .0068), (.0040, .0080), (.0024, .0089), (0, .0091)], g('chrome'), 16), G)
    return PIV
