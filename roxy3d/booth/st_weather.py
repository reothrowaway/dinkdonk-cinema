"""Station "weather" on the left wall (x 4.4, faces +x), z 18.85-20.00: the building's control corner. A gray wall cabinet carries snow, mist and the
city view's travel time; above it a round chart recorder, two receiver gauges and a thermostat cover; left of it the mist machine blows into a small
fan box, a white flexible hose and a galvanized duct with a damper motor, up through the ceiling; right of it two chilled water risers.
Rests on (NOTES-172): white ribbed exhaust hose with a metal collar, flush gray wall box, taped notes (W02 W03 W14), galvanized duct at the ceiling
(T07), straight silver risers and conduit (M06), long numbered faders on a cream lighting desk (S29), a black plate of cue controls (S22).
Local axes: u right as the viewer sees it, y up from the floor, h out of the wall. (Page z = 19.425 - u.)"""
import bpy, bmesh, math
from mathutils import Matrix, Vector
from parts import *
from parts import _nodes, _mix, _noise, _range, _math, _bump
from parts90 import Kit90, LABEL, TAPE, HV
import kit

F, ZC = 4.2, 19.425
HAND = 'C:/Windows/Fonts/Inkfree.ttf'
UP, SIDE = Matrix.Rotation(-HV, 4, 'X'), Matrix.Rotation(HV, 4, 'Y')            # a lathe's axis: up, or to the right


# ---------------------------------------------------------------- materials
def paper(name, cu, cy, k=1):
    """A round chart: green rings and curved hour lines, two ink traces, all in the shader."""
    m, nt, b = _nodes(name); s = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(nt.nodes.new('ShaderNodeNewGeometry').outputs['Position'], s.inputs[0])
    x, y = _math(nt, 'ADD', s.outputs[1], ZC - cu), _math(nt, 'SUBTRACT', s.outputs[2], F + cy)
    r = _math(nt, 'SQRT', _math(nt, 'ADD', _math(nt, 'MULTIPLY', x, x), _math(nt, 'MULTIPLY', y, y))); a = _math(nt, 'ARCTAN2', y, x)
    near = lambda v, w: _math(nt, 'LESS_THAN', _math(nt, 'ABSOLUTE', v), w)
    saw = lambda v: _math(nt, 'SUBTRACT', _math(nt, 'FRACT', v), .5)
    inside = _math(nt, 'MULTIPLY', _math(nt, 'GREATER_THAN', r, .026), _math(nt, 'LESS_THAN', r, .1155))
    ring = near(saw(_math(nt, 'DIVIDE', r, .0076)), .055); thick = near(saw(_math(nt, 'DIVIDE', r, .0380)), .020)
    bent = _math(nt, 'ADD', a, _math(nt, 'MULTIPLY', _math(nt, 'MULTIPLY', r, r), 38)); w = _math(nt, 'DIVIDE', .00036 * 24 / math.tau, r)
    hour = near(saw(_math(nt, 'ADD', _math(nt, 'MULTIPLY', bent, 24 / math.tau), 24)), w)
    col = _mix(nt, _range(nt, _noise(nt, 14, 5), .4, .7, 0, 1), (.62, .61, .54), (.52, .50, .42))
    col = _mix(nt, _math(nt, 'MULTIPLY', inside, _math(nt, 'MAXIMUM', _math(nt, 'MAXIMUM', ring, hour), thick)), col, (.16, .33, .25))
    co = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(_math(nt, 'COSINE', a), co.inputs[0]); nt.links.new(_math(nt, 'SINE', a), co.inputs[1])
    for z, r0, amp, c, sc in ((.3, .094, .030, (.012, .035, .30), 3.2), (4.1, .058, .040, (.42, .018, .014), 1.9)):
        v = nt.nodes.new('ShaderNodeVectorMath'); v.operation = 'ADD'; nt.links.new(co.outputs[0], v.inputs[0]); v.inputs[1].default_value = (z, z, z)
        path = _math(nt, 'ADD', r0 - amp / 2, _math(nt, 'MULTIPLY', _noise(nt, sc, 6, v.outputs[0]), amp)); drawn = _math(nt, 'LESS_THAN', a, 2.75)
        col = _mix(nt, _math(nt, 'MULTIPLY', drawn, near(_math(nt, 'SUBTRACT', r, path), .0008)), col, c)
    nt.links.new(col, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .75; return m


def jugskin(name, level):
    """Milky polyethylene, the fluid shows through up to `level`."""
    m, nt, b = _nodes(name); s = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(nt.nodes.new('ShaderNodeNewGeometry').outputs['Position'], s.inputs[0])
    col = _mix(nt, _range(nt, s.outputs[2], level - .002, level + .002), (.32, .39, .40), (.56, .55, .49)); col = _mix(nt, _range(nt, _noise(nt, 20, 5), .5, .75, 0, .4), col, (.25, .24, .20))
    nt.links.new(col, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .38; return m


def materials(M):
    return dict(M,
        cab=paint('hvac cabinet gray', (.200, .208, .204), .42, crinkle=.22, wear=.75, radius=.006, dirt=.40, grime=.8, metal=(.42, .40, .37), chip=.05),
        cream=paint('light board cream', (.420, .390, .310), .46, crinkle=.18, wear=.7, radius=.005, dirt=.35, grime=.6, metal=(.26, .23, .19)),
        rec=paint('recorder case', (.050, .056, .060), .44, crinkle=.45, wear=.7, radius=.005, dirt=.4, grime=.4),
        fog=paint('fog machine enamel', (.020, .040, .082), .42, crinkle=.35, wear=.95, radius=.006, dirt=.5, grime=.8, metal=(.44, .42, .39), chip=.09),
        zinc=metal('booth duct zinc', (.50, .52, .54), .36, (.34, .355, .37), .05, .2), pipe=metal('booth conduit', (.46, .47, .48), .38, (.25, .25, .25)),
        hose=paint('white exhaust hose', (.46, .455, .42), .50, wear=0, dirt=.55, grime=.5), copper=metal('riser copper', (.62, .28, .15), .34, (.23, .115, .070)),
        bronze=metal('valve bronze', (.50, .33, .15), .42, (.19, .125, .065)), wheel=paint('valve wheel red', (.34, .018, .013), .42, wear=.9, radius=.004, dirt=.5),
        jacket=paint('pipe jacket', (.40, .385, .335), .70, wear=0, dirt=.5, grime=.9), white=plain('gauge dial', (.62, .61, .56), .5, vary=.10), card=plain('booth carton', (.30, .205, .115), .8, vary=.25),
        paper=plain('note paper', (.60, .57, .46), .8, vary=.15), cover=plain('thermostat beige', (.46, .41, .315), .46, vary=.18), redink=plain('red needle', (.46, .020, .014), .5),
        blue2=plain('sticker blue', (.022, .105, .300), .42, coat=.3, vary=.22), ice=plain('sticker white', (.68, .72, .76), .45, vary=.08), green2=plain('pipe marker green', (.016, .170, .070), .5, vary=.25),
        cord=plain('black cord', (.011, .011, .0115), .52, vary=.3), pvc=plain('clear hose', (.33, .35, .32), .22, coat=.4, vary=.2))


# ---------------------------------------------------------------- build
def build(M):
    PIV = {}; M = materials(M); k = Kit90(M, 'wall4', PIV); W = k.face(4.4, F, ZC, 'left')
    def B(n, u0, u1, y0, y1, h0, h1, mat, bevel=.002, seg=1, **kw): return W.box(n, u0, u1, -y1, -y0, h0, h1, mat, bevel=bevel, seg=seg, **kw)
    def put(o, u, y, h, r=Matrix(), plain_=False):
        if plain_: o.modifiers.clear(); o.data.set_sharp_from_angle(angle=.9)
        return place(k.fix(o), W.mat(u, -y, h) @ r)
    def disc(n, u, y, h, prof, mat, seg=32, r=Matrix(), **kw): return put(lathe(n, 0, 0, prof, mat, seg, **kw), u, y, h, r)
    def bar(n, a, b, r, mat, seg=12, **kw): return put(rod(n, (a[0], -a[1], a[2]), (b[0], -b[1], b[2]), r, mat, seg, **kw), 0, 0, 0, plain_=True)
    def cable(n, pts, r, mat, seg=4, res=4): return put(tube(n, [(p[0], -p[1], p[2]) for p in pts], r, mat, seg=seg, res=res), 0, 0, 0)
    def say(s, u, y, h, w, t, mat, font=LABEL, turn=0): return put(label('text ' + s, s.split('\n'), w, t, mat, .0003, font, 1), u, y, h, Matrix.Rotation(turn, 4, 'Z'))
    def bolt(u, y, h, r=.006, r_=Matrix()): put(lathe('bolt', 0, 0, [(r, 0), (r, r * .6), (r * .75, r * .78)], M['pipe'], 6, smooth=False), u, y, h, r_)
    def ringplate(n, u, y, w, r, h0, h1, mat, seg=40, bevel=.0020):
        """A square plate (half width w) and a round window r."""
        bm = bmesh.new(); A = []
        for h in (h0, h1):
            o, i = [], []
            for j in range(seg):
                a = math.tau * j / seg; c, s = math.cos(a), math.sin(a); d = w / max(abs(c), abs(s)); o.append(bm.verts.new((d * c, d * s, h))); i.append(bm.verts.new((r * c, r * s, h)))
            A.append((o, i))
        for j in range(seg):
            q = (j + 1) % seg; (o0, i0), (o1, i1) = A
            for f in ((o1[j], o1[q], i1[q], i1[j]), (o0[q], o0[j], i0[j], i0[q]), (o0[j], o0[q], o1[q], o1[j]), (i0[q], i0[j], i1[j], i1[q])): bm.faces.new(f)
        put(from_bm(n, bm, mat, bevel=bevel, seg=1, angle=40), u, y, 0)

    T = (M, k, W, B, put, disc, bar, cable, say, bolt)
    duct(*T); cabinet(*T); recorder(*T, ringplate); risers(*T); machine(*T); lamp(M, put, B); flat_text()
    return PIV


def flat_text():
    """Lettering costs most of the triangles: keep only its front, with fewer points along the curves."""
    flat = {'g', 't', 'fader mark', 'tick', 'mark', 'flake', 'rule', 'group line', 'panel cross', 'vent', 'blade slot', 'strut slot', 'louver slot', 'fog slot', 'caution', 'mercury', 'fader slot',
            'tag head', 'test tag', 'note', 'fader plate', 'hot sticker', 'lock slot', 'latch slot', 'maker plate', 'box label'}
    for o in kit.COL.objects:
        if o.get('atlas') == 'wall4' and o.name.split('.')[0] in flat:
            bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < .5], context='FACES'); bm.to_mesh(o.data); bm.free(); o.modifiers.clear(); continue
        if o.get('atlas') != 'wall4' or not o.name.startswith(('text ', 'print ', 'tape ', 'note ', 'hand ')): continue
        bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < .5], context='FACES')
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.dissolve_limit(bm, angle_limit=.44, use_dissolve_boundaries=False, verts=bm.verts, edges=bm.edges); bm.to_mesh(o.data); bm.free()


LAMP = (-.065, 2.135, .285)                                                     # a little tube under a hood over the recorder: middle of the tube


def lamp(M, put, B):
    u, y, h = LAMP; w = .150; bm = bmesh.new(); A = [[bm.verts.new((x, a, b)) for a, b in ((-.012, -.034), (.012, -.028), (.026, -.010), (.026, .010), (.012, .028), (-.012, .034))] for x in (-w, w)]
    for i in range(5): bm.faces.new((A[0][i], A[1][i], A[1][i + 1], A[0][i + 1]))
    o = put(from_bm('lamp hood', bm, M['cab']), u, y, h); m = o.modifiers.new('t', 'SOLIDIFY'); m.thickness = .0016; m.offset = 0
    for s in (-1, 1): B('lamp end', u + s * w - .0015, u + s * w + .0015, y - .012, y + .026, h - .028, h + .028, M['cab'], 0); put(rod('lamp arm', (s * .11, -.020, -h), (s * .11, -.020, -.008), .0050, M['pipe'], 5), u, y, h, plain_=True)
    put(rod('lamp tube', (-w + .006, .002, 0), (w - .006, .002, 0), .0085, glow('recorder lamp tube', (1, .90, .74), 5), 8, caps=False), u, y, h, plain_=True)


def lights():
    u, y, h = LAMP; l = bpy.data.lights.new('recorder lamp', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = .27, .03; l.energy = 3.2; l.color = (1, .89, .74)
    o = bpy.data.objects.new('recorder lamp', l); kit.COL.objects.link(o); at, to = P(4.4 + h, ZC - u, F + y - .016), P(4.4 + .13, ZC - u - .06, F + 1.2)
    z = (at - to).normalized(); x = Vector((0, 1, 0)); x = (x - z * x.dot(z)).normalized(); m = Matrix((x, z.cross(x), z)).transposed().to_4x4(); o.matrix_world = Matrix.Translation(at) @ m; o.visible_camera = False


CU = .06                                                                       # middle of the cabinet


def cabinet(M, k, W, B, put, disc, bar, cable, say, bolt):
    a, b, y0, y1 = CU - .31, CU + .31, .970, 1.600
    B('cabinet', a, b, y0, y1, .010, .156, M['cab'], .004, 3); B('cabinet gap', a + .006, b - .006, y0 + .006, y1 - .006, .150, .1585, M['dark'], 0)
    B('cabinet back', a + .02, b - .02, y0 + .02, y1 - .02, 0, .012, M['pipe'], 0)
    B('cabinet door', a + .003, b - .003, y0 + .003, y1 - .003, .1585, .1740, M['cab'], .004, 3); B('drip edge', a - .004, b + .004, y1 - .001, y1 + .003, .010, .182, M['cab'], .0012, 1)
    for y in (1.045, 1.285, 1.525): bar('hinge', (a - .004, y - .026, .160), (a - .004, y + .026, .160), .0062, M['steel'], 12); B('hinge leaf', a - .0035, a + .001, y - .024, y + .024, .130, .158, M['steel'], .0006, 1)
    f = k.face(4.4 + .1740, F, ZC, 'left'); I = M['ink']
    def screw(u, y, h, r=.0048): t = Matrix.Rotation(u * 57 + y * 91, 4, 'Z'); put(lathe('panel screw', 0, 0, [(r, 0), (r * .92, .0008), (r * .55, .0014)], M['steel'], 9), u, y, h, t); [put(box('panel cross', -r * .56, r * .56, -r * .13, r * .13, .0012, .0016, M['dark'], bevel=0), u, y, h, t @ Matrix.Rotation(q, 4, 'Z')) for q in (0, HV)]
    def R(u0, u1, y0, y1, m): f.top = .0030; B('front plate', u0, u1, y0, y1, .1738, .1770, m, .0011); [screw(u, y, .1740 + f.top) for u in (u0 + .0095, u1 - .0095) for y in (y0 + .0095, y1 - .0095)]
    word = lambda s, u, y, h=.0072, w=.06, m=None: f.word(s, u, -y, h, w, m)

    # display
    R(-.226, .346, 1.497, 1.581, M['black']); f.text('display weather', -.088, -1.539, .222, .048, 14, 2, 'lcd'); f.tape('HVAC / EFFECTS', .190, -1.555, w=.196, h=.0225)
    word('DINK DONK CLIMATE CONTROL', .190, 1.5305, .0078, .20); word('STREET  +  HALL', .190, 1.5145, .0056, .20)

    # three long faders on a cream plate: snow light, snow speed, mist light
    R(-.226, .036, 1.216, 1.489, M['cream']); f.tape('SNOW', -.136, -1.4645, w=.150); f.tape('MIST', .000, -1.4645, w=.066); top = f.top
    f.fix(box('group line', -.0005, .0005, -.108, .080, 0, .0003, I, bevel=0), -.0390, -1.340, top)
    for u, n, w, marks in ((-.186, 'Snow brightness', 'BRIGHTNESS', ('4', '3', '2', '1', '0.1')), (-.099, 'Snow fall speed', 'FALL SPEED', ('2', '1.5', '1', '0.5', '0')), (-.012, 'Mist brightness', 'MIST LIGHT', ('4', '3', '2', '1', '0.1'))):
        y, T = 1.354, .066; f.fix(box('fader plate', -.0155, .0155, -T - .014, T + .014, 0, .0005, M['black'], bevel=0), u, -y, top); f.top = top + .0005; f.fader(n, u, -y, T, .030); f.top = top
        for j in range(17): e = .0090 if j % 4 == 0 else .0050; f.fix(box('fader mark', .0180, .0180 + e, -T + j * T / 8 - .0004, -T + j * T / 8 + .0004, 0, .0003, I, bevel=0), u, -y, top)
        for j, s in enumerate(marks): word(s, u + .0360, y + T - j * T / 2, .0076, .018, I)
        word(w, u + .006, 1.2440, .0092, .080, I)

    # what kind of mist
    u, y, sw = .129, 1.362, 2.0; R(.042, .216, 1.216, 1.489, M['sage']); f.tape('MIST TYPE', u, -1.4645, w=.122)
    f.ticks(u, -y, .0400, .0480, 5, -sw, sw, .0018); f.pointer('Mist', u, -y, 5, r=.0325, h=.023, sweep=sw, marks=False)
    for t, s, dx, dy in ((-sw, 'OFF', -.008, -.003), (-sw / 2, 'SPARKLE', -.0115, .008), (0, 'SPRAY', 0, 0), (sw / 2, 'LAMPLIT', .0115, .008), (sw, 'WIND', .010, -.003)): word(s, u + .0560 * math.sin(t) + dx, y + .0570 * math.cos(t) + dy, .0076, .036)
    f.fix(box('rule', -.070, .070, -.0004, .0004, 0, .0003, M['print'], bevel=0), u, -1.2640, f.top); word('CHECK FLUID LEVEL\nBEFORE EACH SHOW', u, 1.2435, .0062, .13)

    # city view: how long the camera travels
    u, y = .284, 1.374; R(.222, .346, 1.216, 1.489, M['sage']); f.tape('CITY VIEW', u, -1.4645, w=.106, h=.0195)
    f.ticks(u, -y, .0375, .0450, 19, -2.36, 2.36, .0011, 9); f.knob('City view move time', u, -y, r=.0315, h=.026, scale=False)
    for t, s in ((-2.36, '2'), (0, '11'), (2.36, '20')): word(s, u + .0550 * math.sin(t), y + .0545 * math.cos(t), .0080, .02)
    word('MOVE TIME', u, 1.3010, .0092, .090); word('SECONDS', u, 1.2865, .0062, .06)
    q = f.top; t = Matrix.Rotation(-.02, 4, 'Z'); h = .1740 + q; put(box('test tag', -.044, .044, -.0185, .0185, 0, .0004, M['paper'], bevel=0), u, 1.2495, h, t); put(box('tag head', -.044, .044, -.0185, -.0085, .0003, .0007, M['green2'], bevel=0), u, 1.2495, h, t)
    put(label('text t', ['CHECKED'], .06, .0062, M['ice'], .0003, LABEL, 1), u, 1.2630, h + .0009, t); put(label('text t', ['14 DEC 98  dd'], .074, .0130, I, .0003, HAND, 1), u, 1.2440, h + .0006, t)

    # the plain lower part of the door: pressed louvers, a sticker, a quarter-turn latch
    h = .1740
    for c in (-.155, -.030):
        for j in range(6):
            y = 1.182 - j * .0275; B('louver slot', c - .050, c + .050, y - .0080, y - .0010, h - .0005, h + .0003, M['dark'], 0); bm = bmesh.new(); s = [(-.0010, 0), (-.0010, .0085), (.0010, .0088), (.0085, .0002), (.0085, 0)]
            s = [(z, q) for z, q in s]; A = [[bm.verts.new((x, z, q)) for z, q in s] for x in (-.052, .052)]; bm.faces.new(A[0]); bm.faces.new(A[1])
            for i in range(5): bm.faces.new((A[0][i], A[0][(i + 1) % 5], A[1][(i + 1) % 5], A[1][i]))
            put(from_bm('louver', bm, M['cab']), c, y, h)
    c, y, r = .150, 1.108, .076; disc('sticker', c, y, h, [(r, 0), (r, .0005)], M['ice'], 44, smooth=False); disc('sticker', c, y, h, [(r - .005, 0), (r - .005, .0009)], M['blue2'], 44, smooth=False)
    for i in range(6):
        t = Matrix.Rotation(math.tau * i / 6, 4, 'Z'); q = lambda o: put(o, c, y + .0070, h + .0009, t)
        q(box('flake', -.0022, .0022, -.0460, 0, 0, .0005, M['ice'], bevel=0))
        for d, l in ((.0170, .0125), (.0290, .0160), (.0390, .0085)):
            for s in (-1, 1): o = box('flake', -.0017, .0017, -l, 0, 0, .0004, M['ice'], bevel=0); o.matrix_world = Matrix.Translation((0, d, 0)) @ Matrix.Rotation(s * .96, 4, 'Z'); q(o)
    say('LET IT DINK', c, y - .0530, h + .0010, .066, .0085, M['ice'], TAPE)
    y = 1.105; disc('latch', .300, y, h, [(0, 0), (.0190, 0), (.0190, .0015), (.0165, .0032), (.0125, .0036), (.0120, .0080)], M['chrome'], 20, smooth=False); put(box('latch slot', -.0095, .0095, -.0018, .0018, .0080, .0084, M['dark'], bevel=0), .300, y, h, Matrix.Rotation(.5, 4, 'Z'))
    say('OPEN', .300, 1.137, h + .0002, .03, .0062, I); B('caution', -.162, -.022, .9930, 1.0090, h - .0002, h + .0006, M['yellow'], 0); say('CAUTION  230 V INSIDE', -.092, 1.0010, h + .0008, .130, .0085, I)
    # conduit up to the trunking, a gland and the mist machine's control cable down
    u = .121; bar('conduit', (u, 1.603, .034), (u, 2.268, .034), .0125, M['pipe'], 14)
    for y, r in ((1.603, .021), (2.246, .021)): disc('conduit nut', u, y, .034, [(0, 0), (r, 0), (r, .008), (r * .82, .010), (r * .82, .022), (0, .022)], M['pipe'], 8, UP, smooth=False)
    for y in (1.850, 2.110): B('conduit strap', u - .020, u + .020, y, y + .016, 0, .0220, M['pipe'], .0008, 1); disc('strap', u, y, .034, [(.0145, 0), (.0145, .016)], M['pipe'], 16, UP, smooth=False)
    disc('gland', .345, .946, .070, [(0, 0), (.0075, 0), (.0125, .006), (.0125, .014), (.0150, .015), (.0150, .024), (0, .024)], M['plastic'], 14, UP)
    cable('control cable', [(.345, .955, .070), (.347, .88, .062), (.350, .66, .030), (.352, .42, .028), (.350, .27, .090), (.330, .224, .160), (.292, .220, .170)], .0052, M['cord'], 3, 3)


RC, RY = -.065, 1.880                                                           # the chart's middle


def recorder(M, k, W, B, put, disc, bar, cable, say, bolt, ringplate):
    c, y = RC, RY; w = .160; t = .014
    B('recorder back', c - w, c + w, 1.660, y + w, 0, .012, M['rec'], .003)
    for q in ((c - w, c - w + t, 1.660, y + w), (c + w - t, c + w, 1.660, y + w), (c - w, c + w, y + w - t, y + w), (c - w, c + w, 1.660, y - w + t + .001)): B('recorder case', *q, .010, .094, M['rec'], .003)
    B('recorder plate', c - w + t, c + w - t, y - w + t, y + w - t, .050, .056, M['pipe'], 0)
    ringplate('recorder door', c, y, w + .001, .1360, .096, .114, M['rec']); hoop(put, 'window rim', c, y, .108, [(.1300, -.0100), (.1395, 0), (.1395, .0080), (.1360, .0100), (.1300, .0070)], M['alu'], 48)
    for s in (-1, 1): bar('recorder hinge', (c - w - .004, y + s * .10 - .018, .098), (c - w - .004, y + s * .10 + .018, .098), .0055, M['steel'], 10)
    disc('chart', c, y, .0600, [(.1240, 0), (.1240, .0008)], paper('round chart', c, y), 72, smooth=False)
    disc('chart hub', c, y, .0605, [(0, 0), (.0215, 0), (.0215, .0012), (.0140, .0020), (.0125, .0090), (.0100, .0105), (0, .0108)], M['alu'], 18)
    for i in range(8): t = math.tau * i / 8; say(('12', '3', '6', '9', '12', '3', '6', '9')[i], c + .1195 * math.sin(t), y + .1195 * math.cos(t), .0610, .011, .0058, M['ink'], turn=-t)
    for (du, dy), (eu, ey), m, h in (((.100, .076), (.062, .052), M['blue2'], .0720), ((.104, .058), (.046, .021), M['redink'], .0680)):       # pen arms
        L = math.hypot(eu - du, ey - dy); t = math.atan2(ey - dy, eu - du); q = Matrix.Rotation(t, 4, 'Z')
        put(box('pen arm', -.004, L, -.0022, .0022, 0, .0009, M['steel'], bevel=0), c + du, y + dy, h, q); put(box('pen', L - .010, L + .004, -.0032, .0032, -.0040, .0030, m, bevel=.0008, seg=1), c + du, y + dy, h, q)
    B('pen block', c + .088, c + .117, y + .044, y + .090, .0560, .0780, M['black'], .003)
    B('recorder foot', c - w + .002, c + w - .002, 1.662, 1.713, .092, .108, M['rec'], .003); B('maker plate', c - .148, c - .020, 1.6735, 1.7015, .1075, .1090, M['alu'], .0004, 1)
    say('DINK DONK', c - .084, 1.6920, .1092, .105, .0092, M['ink'], TAPE); say('CHART RECORDER  24', c - .084, 1.6795, .1092, .100, .0056, M['ink'])
    disc('door lock', c + .128, 1.6875, .108, [(0, 0), (.0105, 0), (.0105, .0020), (.0080, .0032), (0, .0034)], M['chrome'], 20); put(box('lock slot', -.0008, .0008, -.0045, .0045, .0032, .0037, M['dark'], bevel=0), c + .128, 1.6875, .108)
    say('BLUE  STREET\nRED  HALL', c + .050, 1.6875, .1081, .080, .0170, M['print'])

    # receiver gauges on a small plate, their copper lines go into the cabinet
    B('gauge plate', .142, .366, 1.878, 2.030, .014, .018, M['cab'], .001, 1)
    for u in (.152, .356):
        for y in (1.888, 2.020): disc('stand-off', u, y, 0, [(0, 0), (.006, 0), (.006, .0142), (0, .0142)], M['pipe'], 8, smooth=False); bolt(u, y, .018, .0050)
    for u, tag, top, n, needle, red in ((.199, 'PSI', 'MAIN AIR', 40, -.55, .9), (.309, '°F', 'HALL AIR', 120, .35, 1.3)):
        y, r = 1.964, .0480
        disc('gauge', u, y, .018, [(0, 0), (r, 0), (r, .020), (r + .0025, .021), (r + .0025, .027), (r - .0010, .0285), (r - .0030, .0270), (r - .0030, .0225), (0, .0225)], M['black'], 26)
        disc('dial', u, y, .0405, [(r - .0035, 0), (r - .0035, .0004)], M['white'], 32, smooth=False); h = .0409
        for j in range(21): t = -2.2 + 4.4 * j / 20; big = j % 5 == 0; put(box('g', -.0006 if big else -.0003, .0006 if big else .0003, -(r - .0065), -(r - (.0145 if big else .0110)), 0, .0003, M['ink'], bevel=0), u, y, h, Matrix.Rotation(-t, 4, 'Z'))
        for j in (0, 2, 4): t = -2.2 + 1.1 * j; say(str(n * j // 4), u + (r - .0205) * math.sin(t), y + (r - .0205) * math.cos(t), h, .013, .0062, M['ink'])
        say(tag, u, y - .0165, h, .016, .0068, M['ink']); say(top, u, y - .0300, h, .030, .0050, M['ink']); t = Matrix.Rotation(-red, 4, 'Z'); put(box('set hand', -.0008, .0008, -(r - .010), -.018, .0008, .0012, M['redink'], bevel=0), u, y, h, t)
        put(box('needle', -.0011, .0011, -(r - .0125), .0100, .0022, .0030, M['ink'], bevel=0), u, y, h, Matrix.Rotation(-needle, 4, 'Z')); disc('needle hub', u, y, h, [(0, 0), (.0040, 0), (.0040, .0040), (0, .0044)], M['alu'], 14)
        say({'PSI': 'SUPPLY', '°F': 'RETURN'}[tag], u, 1.8945, .0181, .05, .0070, M['ink'])
    for i, u in enumerate((.336, .350)): cable('air line', [(u, 1.882, .008), (u, 1.720, .008), (u, 1.640, .012 + i * .001), (u, 1.602, .040)], .0032, M['copper'], 3, 2); bar('air nut', (u, 1.6025, .040), (u, 1.612, .037), .0062, M['bronze'], 6)
    # thermostat: a beige cover, nothing to turn on it
    u, y = .277, 1.745; B('thermostat plate', u - .043, u + .043, y - .062, y + .062, 0, .005, M['alu'], .0010, 1); B('thermostat', u - .039, u + .039, y - .058, y + .058, .004, .038, M['cover'], .006, 3)
    for j in range(5):
        for s in (1, -1): B('vent', u - .026, u + .026, y + s * (.050 - j * .0050) - .0011, y + s * (.050 - j * .0050) + .0011, .0372, .0384, M['dark'], 0)
    B('thermometer', u - .029, u + .029, y - .0125, y + .0170, .0374, .0386, M['white'], .0004, 1); B('mercury', u - .025, u + .006, y - .0010, y + .0010, .0385, .0391, M['redink'], 0)
    for j in range(13): B('t', u - .0243 + j * .004, u - .0237 + j * .004, y + .0028, y + (.0068 if j % 3 == 0 else .0050), .0385, .0389, M['ink'], 0)
    for j, s in enumerate(('60', '70', '80')): say(s, u - .0180 + j * .0180, y + .0112, .0387, .010, .0050, M['ink'])
    say('HALL', u, y - .0072, .0387, .02, .0046, M['ink'])
    # a note, taped up
    u, y = .184, 1.742; t = Matrix.Rotation(.035, 4, 'Z'); put(box('note', -.038, .038, -.050, .050, .0008, .0014, M['paper'], bevel=0), u, y, 0, t); put(box('tape', -.022, .022, -.060, -.041, .0013, .0019, M['masking'], bevel=0), u, y, 0, Matrix.Rotation(-.06, 4, 'Z'))
    put(label('text note', ['68 °F', 'or Yee', 'complains'], .064, .056, M['ink'], .0003, HAND, 1), u, y - .008, .0016, t)


DU, DH = -.435, .168                                                            # the duct's middle


def duct(M, k, W, B, put, disc, bar, cable, say, bolt):
    r = .088; Z = M['zinc']
    prof = [(r, 1.600)]
    for y in (1.690, 2.120, 2.560): prof += [(r, y - .005), (r + .0035, y - .002), (r + .0035, y + .002), (r, y + .005)]          # beads
    prof += [(r, 2.7495)]; put(lathe('duct', 0, 0, prof, Z, 26), DU, 0, DH, UP).data.set_sharp_from_angle(angle=.6)
    disc('duct flange', DU, 2.288, DH, [(r - .001, 0), (r + .014, 0), (r + .014, .0105), (r + .012, .0118), (r + .014, .0131), (r + .014, .024), (r - .001, .024)], M['pipe'], 30, UP, smooth=False)
    B('ceiling collar', DU - .124, DU + .124, 2.7400, 2.7495, DH - .124, DH + .124, Z, .0012, 1)
    B('duct seam', DU + .030, DU + .044, 1.615, 2.285, DH + r * .88, DH + r * .955, Z, .0006, 1)
    disc('duct strap', DU, 2.185, DH, [(r + .0025, 0), (r + .0025, .026)], M['pipe'], 30, UP, smooth=False)
    for s in (-1, 1): B('strap leg', DU + s * (r + .0015) - .0015, DU + s * (r + .0015) + .0015, 2.185, 2.211, .003, DH, M['pipe'], .0005, 1); B('strap foot', *sorted((DU + s * r, DU + s * (r + .026))), 2.185, 2.211, 0, .0032, M['pipe'], .0005, 1); bolt(DU + s * (r + .015), 2.198, .0032, .0058)
    # damper: a shaft through the duct, a quadrant and an arm on it, a rod down to the motor's crank
    y, f = 2.035, DH + r; disc('shaft boss', DU, y, f - .008, [(0, 0), (.026, 0), (.026, .010), (.013, .013), (.013, .021), (0, .021)], M['pipe'], 22); bar('damper shaft', (DU, y, f), (DU, y, f + .060), .0062, M['steel'], 12)
    bm = bmesh.new(); q = [(0, -.012)] + [(.058 * math.cos(a), .058 * math.sin(a)) for a in [(-.25 + 1.45 * i / 9) for i in range(10)]] + [(-.010, .008)]; A = [[bm.verts.new((a, b, h)) for a, b in q] for h in (0, .0022)]; bm.faces.new(A[0]); bm.faces.new(A[1])
    for i in range(len(q)): j = (i + 1) % len(q); bm.faces.new((A[0][i], A[0][j], A[1][j], A[1][i]))
    put(from_bm('quadrant', bm, M['alu'], bevel=.0004, seg=1), DU, y, f + .0135)
    say('OPEN', DU + .0235, y + .0425, f + .0159, .018, .0052, M['ink'], turn=-.5); say('SHUT', DU + .042, y - .002, f + .0159, .018, .0052, M['ink'])
    h = f + .040; a1 = .50; e1 = (DU + .070 * math.cos(a1), y + .070 * math.sin(a1)); put(box('damper arm', -.012, .078, -.0065, .0065, 0, .0040, M['pipe'], bevel=.0010, seg=1), DU, y, h, Matrix.Rotation(a1, 4, 'Z')); bolt(DU, y, h + .004, .0098)
    cy = 1.812; a2 = .22; e2 = (DU + .052 * math.cos(a2), cy + .052 * math.sin(a2))
    B('motor bracket', DU - .058, DU + .058, 1.708, 1.876, f + .002, f + .0055, M['pipe'], .0010, 1)
    for s in (1.722, 1.862): disc('bracket band', DU, s - .009, DH, [(r + .0030, 0), (r + .0030, .018)], M['pipe'], 30, UP, smooth=False)
    for a in (-.050, .050):
        for s in (1.720, 1.864): bolt(DU + a, s, f + .0055, .0050)
    B('damper motor', DU - .046, DU + .046, 1.735, 1.850, f + .0055, h + .008, M['cover'], .006, 3); B('motor lid', DU - .043, DU + .043, 1.738, 1.774, h + .0075, h + .0100, M['alu'], .0006, 1)
    say('DAMPER MOTOR', DU, 1.7625, h + .0102, .072, .0066, M['ink']); say('24 V  90 SEC', DU, 1.7495, h + .0102, .072, .0050, M['ink'])
    z = h + .013; disc('crank shaft', DU, cy, h + .006, [(0, 0), (.015, 0), (.015, .003), (.0070, .004), (.0070, .014), (0, .014)], M['steel'], 18); put(box('crank', -.012, .060, -.0065, .0065, 0, .0040, M['pipe'], bevel=.0010, seg=1), DU, cy, z, Matrix.Rotation(a2, 4, 'Z')); bolt(DU, cy, z + .004, .0085)
    p = z + .0105; bar('linkage', (e2[0], e2[1], p), (e1[0], e1[1], p), .0032, M['chrome'], 10)
    for (a, b), z0 in ((e1, h + .004), (e2, z + .004)): disc('ball joint', a, b, z0 - .001, [(0, 0), (.0050, 0), (.0050, p - z0 - .005), (.0085, p - z0 - .004), (.0085, p - z0 + .007), (.0060, p - z0 + .010), (0, p - z0 + .010)], M['steel'], 14)
    # flexible conduit from the motor into the cabinet's side
    m = f + .028; disc('elbow', DU + .046, 1.752, m, [(0, 0), (.0125, 0), (.0125, .010), (.0100, .012), (.0100, .020), (0, .020)], M['pipe'], 12, SIDE)
    q = [Vector(x) for x in ((DU + .062, 1.752, m), (DU + .110, 1.748, m), (-.290, 1.690, .245), (-.290, 1.600, .190), (-.292, 1.500, .110), (-.288, 1.445, .087), (-.262, 1.430, .085))]
    snake(M, put, 'flex conduit', q, .0080, .0016, .0170, M['pipe'], 6); disc('conduit nut', -.267, 1.430, .085, [(0, 0), (.0110, 0), (.0110, .006), (.0145, .007), (.0145, .018), (0, .018)], M['pipe'], 8, SIDE, smooth=False)

    # white flexible hose down to the fan box
    q = [Vector(x) for x in ((DU, .585, DH), (DU, .700, DH), (DU - .010, .900, DH + .010), (DU - .012, 1.110, DH + .016), (DU - .002, 1.330, DH + .008), (DU, 1.500, DH), (DU, 1.632, DH))]
    snake(M, put, 'exhaust hose', q, .0935, .0092, .0385, M['hose'], 18, 35)
    for y in (.596, 1.606): disc('hose clamp', DU, y, DH, [(.1000, 0), (.1000, .013)], M['steel'], 36, UP, smooth=False); B('clamp screw', DU + .018, DU + .046, y + .0005, y + .0125, DH + .0920, DH + .1070, M['steel'], .0015, 1); bar('clamp screw', (DU + .040, y + .0065, DH + .101), (DU + .057, y + .0065, DH + .101), .0050, M['chrome'], 8)

    # the fan box on the floor: collar on top, guard in front, cone on the side
    a, b, y0, y1, h0, h1 = DU - .112, DU + .112, .045, .505, DH - .125, DH + .125
    B('fan box', a, b, y0, y1, h0, h1, Z, .0020, 2); B('box lid', a - .003, b + .003, y1 - .002, y1 + .012, h0 - .003, h1 + .003, Z, .0015, 1)
    for s, u in ((1, a), (-1, b)):
        for q, h in ((1, h0), (-1, h1)): B('corner angle', *sorted((u - s * .0025, u + s * .018)), 0, y1 - .004, *sorted((h - q * .0030, h + q * .018)), M['pipe'], .0010, 1)
    disc('hose collar', DU, y1 + .010, DH, [(.112, 0), (.112, .003), (.0925, .010), (.0880, .014), (.0880, .090), (.080, .090)], Z, 26, UP).data.set_sharp_from_angle(angle=.6)
    y = .340; f = h1; hoop(put, 'fan mouth', DU, y, f, [(.078, 0), (.0900, 0), (.0900, .004), (.0840, .008), (.0780, .006)], M['black'], 32); disc('fan dark', DU, y, f, [(.0785, 0), (.0785, .0008)], M['dark'], 32, smooth=False)
    for i in range(7):
        t = Matrix.Rotation(math.tau * i / 7, 4, 'Z'); bm = bmesh.new(); v = [bm.verts.new(x) for x in ((.018, -.008, .0015), (.070, -.028, .0015), (.074, .012, .0060), (.020, .010, .0050))]; bm.faces.new(v); put(from_bm('blade', bm, M['alu']), DU, y, f, t)
    disc('fan hub', DU, y, f, [(0, 0), (.021, 0), (.021, .0070), (.017, .0090), (0, .0090)], M['black'], 24)
    for q in (.034, .057, .080): wire(M, put, 'guard ring', [(DU + q * math.cos(math.tau * i / 20), y + q * math.sin(math.tau * i / 20), f + .0125) for i in range(20)], .0013, M['chrome'], 4)
    for i in range(4): t = math.tau * (i + .5) / 4; c, s = math.cos(t), math.sin(t); bar('guard wire', (DU + .020 * c, y + .020 * s, f + .0145), (DU + .090 * c, y + .090 * s, f + .0145), .0016, M['chrome'], 6); disc('guard foot', DU + .0920 * c, y + .0920 * s, f, [(0, 0), (.0065, 0), (.0065, .0130), (.0045, .0165), (0, .0165)], M['steel'], 10)
    W.top = f; W.tape('MIST', DU, -.205, w=.082); t = Matrix.Rotation(.02, 4, 'Z'); put(box('tape', -.076, .076, -.0165, .0165, 0, .0006, M['masking'], bevel=0), DU, .150, f, t); put(label('text hand', ['TO THE HALL'], .128, .0200, M['ink'], .0003, HAND, 1), DU, .150, f + .0008, t)
    disc('cone', b, .185, .190, [(.034, -.001), (.034, .012), (.060, .058), (.0635, .060), (.0615, .0565), (.030, .008), (.030, .003), (0, .003)], Z, 22, SIDE).data.set_sharp_from_angle(angle=.7); disc('cone dark', b, .185, .190, [(0, .003), (.030, .003), (.030, .0040), (0, .0040)], M['dark'], 24, SIDE, smooth=False)


def path(q, step):
    """Even steps along a smooth curve through the points q."""
    d = [q[0] * 2 - q[1]] + q + [q[-1] * 2 - q[-2]]; fine = []
    for i in range(1, len(d) - 2):
        a, b, c, e = d[i - 1:i + 3]
        for j in range(16): t = j / 16; fine.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t ** 3))
    fine.append(q[-1].copy()); L = [0]
    for a, b in zip(fine, fine[1:]): L.append(L[-1] + (b - a).length)
    n = max(2, round(L[-1] / step)); out = []; j = 0
    for i in range(n + 1):
        s = L[-1] * i / n
        while j < len(L) - 2 and L[j + 1] < s: j += 1
        out.append(fine[j].lerp(fine[j + 1], (s - L[j]) / max(1e-9, L[j + 1] - L[j])))
    return out


def snake(M, put, name, q, r, rib, pitch, mat, seg, sharp=75):
    """Corrugated hose: ribs of height `rib` every `pitch` along the points q (u, y, h)."""
    c = path(q, pitch / 2); bm = bmesh.new(); rows = []; x = None
    for i, p in enumerate(c):
        t = (c[min(i + 1, len(c) - 1)] - c[max(i - 1, 0)]).normalized(); x = x or (Vector((1, .01, .02)) if abs(t.x) < .8 else Vector((0, 1, .02))); x = (x - t * x.dot(t)).normalized(); y = t.cross(x)
        k = r + (rib / 2 if i % 2 else -rib / 2); rows.append([bm.verts.new(p + x * k * math.cos(math.tau * j / seg) + y * k * math.sin(math.tau * j / seg)) for j in range(seg)])
    for a, b in zip(rows, rows[1:]):
        for j in range(seg): bm.faces.new((a[j], a[(j + 1) % seg], b[(j + 1) % seg], b[j]))
    bm.faces.new(rows[0]); bm.faces.new(rows[-1]); o = put(from_bm(name, bm, mat, smooth=True), 0, 0, 0); o.data.set_sharp_from_angle(angle=math.radians(sharp)); return o


def hoop(put, name, u, y, h, prof, mat, seg, r=Matrix()):
    """A closed profile turned around the axis: a ring with a real hole."""
    bm = bmesh.new(); rows = [[bm.verts.new((a * math.cos(math.tau * i / seg), a * math.sin(math.tau * i / seg), z)) for a, z in prof] for i in range(seg)]; n = len(prof)
    for i in range(seg):
        for j in range(n): bm.faces.new((rows[i][j], rows[(i + 1) % seg][j], rows[(i + 1) % seg][(j + 1) % n], rows[i][(j + 1) % n]))
    put(from_bm(name, bm, mat, smooth=True), u, y, h, r).data.set_sharp_from_angle(angle=.7)


def wire(M, put, name, c, r, mat, seg=5):
    """A closed ring of wire through the points c."""
    bm = bmesh.new(); rows = []; c = [Vector(p) for p in c]; n = len(c); z = Vector((0, 0, 1))
    for i, p in enumerate(c): t = (c[(i + 1) % n] - c[i - 1]).normalized(); x = t.cross(z); rows.append([bm.verts.new(p + (x * math.cos(math.tau * j / seg) + z * math.sin(math.tau * j / seg)) * r) for j in range(seg)])
    for i in range(n):
        for j in range(seg): bm.faces.new((rows[i][j], rows[(i + 1) % n][j], rows[(i + 1) % n][(j + 1) % seg], rows[i][(j + 1) % seg]))
    put(from_bm(name, bm, mat, smooth=True), 0, 0, 0)


def risers(M, k, W, B, put, disc, bar, cable, say, bolt):
    """Chilled water up and down in canvas jackets, bare where the valve and the gauge sit."""
    h, r, R = .100, .0140, .0310; A, C = .452, .522
    for y in (.500, 1.120, 2.140):                                                # strut and clamps
        B('strut', .404, .572, y - .020, y + .020, 0, .034, M['pipe'], .0015, 1); B('strut slot', .406, .570, y - .008, y + .008, .0335, .0346, M['dark'], 0)
        for u in (A, C): e = r if y < 1 else R; B('clamp post', u - .013, u + .013, y - .015, y + .015, .034, h - e + .002, M['pipe'], .0010, 1); disc('pipe clamp', u, y - .015, h, [(e + .0028, 0), (e + .0028, .030)], M['pipe'], 18, UP, smooth=False)
    for u in (A, C):
        bar('riser', (u, .380, h), (u, 1.060, h), r, M['copper'], 20)
        for lo, hi in ((.0, .400), (1.040, 2.7495)):
            put(lathe('jacket', 0, 0, [(r - .001, lo), (R - .004, lo), (R, lo + .004), (R, hi - .004), (R - .004, hi), (r - .001, hi)], M['jacket'], 16), u, 0, h, UP).data.set_sharp_from_angle(angle=.8)
            for y in ((1.070, 1.380, 1.860, 2.400) if hi > 1 else (.030, .355)): disc('jacket band', u, y, h, [(R + .0012, 0), (R + .0012, .012)], M['alu'], 16, UP, smooth=False)
        disc('floor ring', u, 0, h, [(R - .001, 0), (R + .003, 0), (R + .003, .006), (R - .001, .010)], M['pipe'], 18, UP); disc('ceiling ring', u, 2.739, h, [(R + .003, 0), (R + .003, .010)], M['pipe'], 18, UP)
    for u, s, up in ((A, 'CHILLED WATER SUPPLY', 1), (C, 'CHILLED WATER RETURN', -1)):       # pipe markers with arrows
        y = 1.610; disc('marker', u, y - .125, h, [(R + .0009, 0), (R + .0009, .250)], M['green2'], 24, UP, smooth=False); say(s, u, y, h + R + .0012, .185, .0125, M['ice'], TAPE, HV)
        for q in (-.110, .110): bm = bmesh.new(); A_ = [[bm.verts.new((x, z * up, e)) for x, z in ((-.0075, -.008), (.0075, -.008), (0, .008))] for e in (0, .0005)]; bm.faces.new(A_[0]); bm.faces.new(A_[1]); put(from_bm('arrow', bm, M['ice']), u, y + q, h + R + .0011)
    # gate valve on the supply
    y = .690; V = M['bronze']
    for s in (-1, 1): disc('valve end', A, y + s * .040 - .012, h, [(.013, 0), (.0215, 0), (.0215, .024), (.013, .024)], V, 6, UP, smooth=False)
    disc('valve body', A, y - .030, h, [(.016, 0), (.019, .006), (.0245, .020), (.0255, .030), (.0245, .040), (.019, .054), (.016, .060)], V, 16, UP)
    disc('bonnet', A, y, h, [(0, 0), (.0190, 0), (.0190, .030), (.0240, .031), (.0240, .039), (.0170, .040), (.0140, .058), (.0140, .060), (.0165, .061), (.0165, .070), (.0080, .072), (0, .072)], V, 14); bar('stem', (A, y, h + .070), (A, y, h + .100), .0050, M['steel'], 10)
    w = h + .092; wire(M, put, 'valve wheel', [(A + .0400 * math.cos(math.tau * i / 24), y + .0400 * math.sin(math.tau * i / 24), w) for i in range(24)], .0062, M['wheel'], 6)
    for i in range(5): t = math.tau * i / 5 + .3; bar('spoke', (A + .008 * math.cos(t), y + .008 * math.sin(t), w), (A + .0370 * math.cos(t), y + .0370 * math.sin(t), w), .0038, M['wheel'], 6)
    disc('wheel hub', A, y, w - .008, [(0, 0), (.0120, 0), (.0120, .012), (.0070, .013), (.0070, .018), (0, .018)], M['wheel'], 16)
    # brass tag on a wire
    cable('tag wire', [(A - .006, y - .010, h + .078), (A - .020, y - .040, h + .070), (A - .018, y - .068, h + .062)], .0009, M['steel'], 3, 3); t = Matrix.Rotation(.10, 4, 'Z'); put(lathe('valve tag', 0, 0, [(0, 0), (.0180, 0), (.0180, .0012), (0, .0012)], M['brass'], 24, smooth=False), A - .017, y - .084, h + .061, t); put(label('text tag', ['V-12'], .025, .0080, M['ink'], .0003, LABEL, 1), A - .017, y - .085, h + .0623, t)
    # gauge on the return, a union below it
    y = .905; disc('tee', C, y - .024, h, [(.013, 0), (.0190, 0), (.0190, .012), (.0170, .014), (.0170, .034), (.0190, .036), (.0190, .048), (.013, .048)], V, 14, UP); bar('gauge stem', (C, y, h), (C, y, h + .050), .0070, V, 10)
    g = .0340; disc('gauge', C, y, h + .046, [(0, 0), (g, 0), (g, .018), (g + .002, .019), (g + .002, .024), (g - .0015, .0250), (g - .0025, .0200), (0, .0200)], M['chrome'], 28); disc('dial', C, y, h + .0660, [(g - .003, 0), (g - .003, .0004)], M['white'], 28, smooth=False); z = h + .0664
    for j in range(13): t = -2.2 + 4.4 * j / 12; put(box('g', -.0005, .0005, -(g - .005), -(g - (.012 if j % 3 == 0 else .009)), 0, .0003, M['ink'], bevel=0), C, y, z, Matrix.Rotation(-t, 4, 'Z'))
    put(box('needle', -.0009, .0009, -(g - .010), .007, .0012, .0018, M['ink'], bevel=0), C, y, z, Matrix.Rotation(.75, 4, 'Z')); disc('hub', C, y, z, [(0, 0), (.003, 0), (.003, .003), (0, .003)], M['steel'], 10); say('PSI', C, y - .015, z, .014, .0056, M['ink'])
    y = .700; disc('union', C, y - .022, h, [(.013, 0), (.0200, 0), (.0200, .012), (.0250, .013), (.0250, .031), (.0200, .032), (.0200, .044), (.013, .044)], V, 8, UP, smooth=False)


def machine(M, k, W, B, put, disc, bar, cable, say, bolt):
    # the shelf
    a, b, y, d = -.208, .325, .620, .235
    B('shelf', a, b, y - .003, y, .002, d, M['cab'], .0008, 1); B('shelf lip', a, b, y - .024, y + .004, d - .003, d, M['cab'], .0010, 1); B('shelf back', a, b, y - .003, y + .030, 0, .003, M['cab'], .0010, 1)
    for u in (a + .055, b - .055):
        B('bracket', u - .009, u + .009, y - .175, y - .003, 0, .003, M['pipe'], .0008, 1); bm = bmesh.new(); s = [(-.003, .003), (-.003, d - .012), (-.012, d - .012), (-.165, .010), (-.165, .003)]; A = [[bm.verts.new((x, q, h)) for q, h in s] for x in (-.0015, .0015)]; bm.faces.new(A[0]); bm.faces.new(A[1])
        for i in range(5): bm.faces.new((A[0][i], A[0][(i + 1) % 5], A[1][(i + 1) % 5], A[1][i]))
        put(from_bm('bracket web', bm, M['pipe'], bevel=.0006, seg=1), u, y, 0)
    # the jug of fluid, a hose out of its cap down to the machine
    ju, jh, jy = -.082, .122, y; rows = []; bm = bmesh.new(); n = 20; pr = [(.93, 0), (.99, .004), (1, .012), (1, .060), (.985, .064), (.985, .120), (1, .124), (1, .150), (.96, .164), (.80, .182), (.55, .194), (.34, .200), (.30, .204), (.30, .214)]
    for q_, h in pr:
        e = 5 if q_ > .6 else 2.2; q = []; wu, wh = (.072 * q_, .052 * q_) if q_ > .4 else (.055 * q_, .055 * q_)
        for i in range(n): t = math.tau * i / n; c, s = math.cos(t), math.sin(t); v = (abs(c) ** e + abs(s) ** e) ** (-1 / e); q.append(bm.verts.new((v * c * wu, h, v * s * wh)))
        rows.append(q)
    for p, q in zip(rows, rows[1:]):
        for i in range(n): bm.faces.new((p[i], p[(i + 1) % n], q[(i + 1) % n], q[i]))
    bm.faces.new(rows[0]); bm.faces.new(rows[-1]); o = put(from_bm('jug', bm, jugskin('fog fluid jug', F + jy + .098), smooth=True), ju, jy, jh); o.data.set_sharp_from_angle(angle=.9)
    disc('jug cap', ju, jy + .206, jh, [(0, 0), (.0215, 0), (.0215, .016), (.0195, .019), (0, .019)], M['redcap'], 24, UP); cable('jug handle', [(ju + .024, jy + .186, jh), (ju + .034, jy + .222, jh), (ju + .060, jy + .218, jh), (ju + .064, jy + .165, jh)], .0065, M['jacket'], 8, 4)
    f = jh + .0515; B('jug label', ju - .056, ju + .056, jy + .066, jy + .118, f - .001, f + .0008, M['blue2'], .0003, 1); say('FOG FLUID', ju, jy + .1005, f + .0010, .098, .0145, M['ice'], TAPE); say('WATER BASED\n4 LITERS', ju, jy + .0785, f + .0010, .090, .0130, M['ice'])
    cable('fluid hose', [(ju, jy + .222, jh), (ju - .004, jy + .262, jh), (ju - .070, jy + .268, jh + .004), (-.226, jy + .160, jh + .006), (-.226, jy - .100, jh + .012), (-.218, .400, .150), (-.150, .340, .170), (-.110, .300, .175), (-.110, .262, .175)], .0052, M['pvc'], 3, 3)
    disc('hose nipple', -.110, .248, .175, [(0, 0), (.012, 0), (.012, .008), (.0075, .009), (.0075, .024), (0, .024)], M['bronze'], 12, UP)
    # spare charts and a roll of tape
    c0, c1 = .060, .285; B('chart box', c0, c1, y, y + .042, .012, .222, M['card'], .0015, 1); B('chart box lid', c0 - .002, c1 + .002, y + .016, y + .044, .010, .224, M['card'], .0015, 1); B('box label', c0 + .030, c1 - .030, y + .0190, y + .0405, .2235, .2246, M['paper'], 0); say('CHARTS  24 HR', (c0 + c1) / 2, y + .0335, .2248, .125, .0080, M['ink'], TAPE); say('100 PCS', (c0 + c1) / 2, y + .0240, .2248, .10, .0055, M['ink'])
    hoop(put, 'masking roll', .125, y + .044, .115, [(.030, 0), (.052, 0), (.052, .024), (.030, .024)], M['masking'], 26, UP); hoop(put, 'masking core', .125, y + .0438, .115, [(.0285, 0), (.0312, 0), (.0312, .0246), (.0285, .0246)], M['card'], 22, UP)
    for i, m in enumerate(('blue2', 'redink')): put(lathe('pen cartridge', 0, 0, [(0, 0), (.0055, .001), (.0055, .030), (.0030, .034), (.0020, .044), (0, .045)], M[m], 12), .212 + i * .022, y + .0495, .120 + i * .010, Matrix.Rotation(.35 + i * .25, 4, 'Y'))
    # socket and cord
    u, q = .235, .470; B('socket box', u - .036, u + .036, q - .058, q + .058, 0, .038, M['pipe'], .003); B('socket plate', u - .038, u + .038, q - .060, q + .060, .038, .040, M['steel'], .0012, 1); bar('conduit', (u, q + .058, .020), (u, y - .004, .020), .0110, M['pipe'], 12)
    for s in (-1, 1): B('socket', u - .017, u + .017, q + s * .027 - .017, q + s * .027 + .017, .0395, .0425, M['cover'], .0030, 1)
    for x in (-.0065, .0065): B('blade slot', u + x - .001, u + x + .001, q + .027 - .002, q + .027 + .007, .0423, .0428, M['dark'], 0)
    B('plug', u - .014, u + .014, q - .040, q - .012, .0425, .068, M['cord'], .005, 2); cable('mains cord', [(u, q - .036, .058), (u + .006, .395, .066), (u + .055, .330, .060), (.345, .150, .050), (.372, .014, .090), (.360, .008, .200), (.325, .050, .215), (.292, .105, .215)], .0048, M['cord'], 3, 3)
    # the mist machine: steel case, louvers, carrying handle, its nozzle in the fan box's cone
    a, b, y0, y1, h0, h1 = -.150, .285, .024, .248, .075, .305
    B('fog machine', a, b, y0, y1, h0, h1, M['fog'], .005, 3); B('front frame', a + .008, b - .008, y0 + .010, y1 - .010, h1 - .001, h1 + .0028, M['fog'], .0012, 2)
    for u in (a + .035, b - .035):
        for h in (h0 + .035, h1 - .035): disc('foot', u, 0, h, [(0, 0), (.014, 0), (.017, .004), (.017, .025), (0, .025)], M['cord'], 10, UP)
    f = h1 + .0028
    for s in ((a + .020, y0 + .022), (b - .020, y0 + .022), (a + .020, y1 - .022), (b - .020, y1 - .022)): bolt(s[0], s[1], f, .0055)
    for i in range(12): u = .095 + i * .0135; B('fog slot', u - .0024, u + .0024, .072, .200, f - .0002, f + .0003, M['dark'], 0); B('slot lip', u + .0024, u + .0044, .070, .202, f - .0005, f + .0020, M['fog'], 0)
    B('name plate', a + .040, a + .205, .150, .204, f - .0002, f + .0010, M['alu'], .0004, 1); say('DINK DONK', a + .1225, .1865, f + .0012, .140, .0170, M['ink'], TAPE); say('FOG MACHINE  1500', a + .1225, .1635, f + .0012, .140, .0098, M['ink'])
    B('rating plate', a + .040, a + .130, .072, .114, f - .0002, f + .0007, M['steel'], .0002, 1); say('230 V  1500 W\nNo. 0420', a + .085, .0930, f + .0009, .076, .0190, M['ink']); B('hot sticker', a + .142, a + .205, .076, .110, f - .0002, f + .0005, M['yellow'], 0); say('HOT\nNOZZLE', a + .1735, .0930, f + .0007, .046, .0230, M['ink'], TAPE)
    m = (h0 + h1) / 2; cable('handle', [(-.010, y1 - .004, m), (-.010, y1 + .046, m), (.145, y1 + .046, m), (.145, y1 - .004, m)], .0070, M['chrome'], 8, 4)
    for u in (-.010, .145): disc('handle foot', u, y1 - .001, m, [(0, 0), (.014, 0), (.014, .003), (.009, .006), (0, .006)], M['steel'], 10, UP)
    disc('nozzle plate', a, .185, .190, [(0, 0), (.036, 0), (.036, .004), (.022, .006), (.020, .022), (.0135, .024), (.0135, .068), (.0165, .070), (.0165, .082), (.0095, .082), (.0095, .076), (0, .076)], M['steel'], 16, Matrix.Rotation(-HV, 4, 'Y')).data.set_sharp_from_angle(angle=.7)
    B('machine side', b - .0005, b + .0025, .050, .238, .100, .280, M['black'], .0010, 1)
    disc('cord gland', b + .001, .105, .215, [(0, 0), (.0125, 0), (.0125, .005), (.0080, .008), (.0080, .014), (0, .014)], M['plastic'], 14, SIDE); disc('cable gland', b + .001, .220, .170, [(0, 0), (.0110, 0), (.0110, .005), (.0075, .008), (.0075, .014), (0, .014)], M['plastic'], 14, SIDE)
