"""The shell of the 1990s multiplex booth (picture: roxy3d/booth168/N3-Cue-Bench.png): painted cinder block, suspended ceiling with a
bare duct, vinyl tiles, the window in its steel frame, the laminate counter under the console, task chair, door, tubes.
build(M, far, near) makes the meshes, lights() the lamps. Units and axes as in kit.py: P(x, z of the page, height)."""
import bpy, bmesh, math, random
from mathutils import Matrix, Vector
import parts as p
from parts import P, box, rod, tube, lathe, from_bm, add, place, label, screw, paint, metal, plain, glow
import kit

F, D = 4.2, 4.76
X0, X1, Z0, Z1, TOP = 4.4, 14.4, 15.1, 20.4, 6.95
GX0, GX1, GY0, GY1 = 8.80, 10.42, 4.98, 6.62
PX0, PX1, PY0, PY1 = 8.20, 8.70, 5.20, 5.72                             # the projector's port
DX0, DX1, DTOP = 8.10, 8.90, F + 2.05                               # the door in the back wall
RAD = math.radians
WELL = (12.75, 14.40, 15.12, 15.98, F + 1.0)                          # the stairs to the auditorium (STAIRS.md): the hole in the floor, the top of the opening in the right wall
SHELF = (11.55, 13.25, F + 2.24)                                    # film cans, above the stations
DUCT = (17.55, 6.745, .15)                                           # z, y, radius


def _hang(x, z, y, yaw=0, pitch=0, roll=0):
    return Matrix.Translation(P(x, z, y)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(pitch, 4, 'Y') @ Matrix.Rotation(roll, 4, 'X')


# length, matrix (tubes along local x, shining down local -z), watts of the area light, tubes that burn
FIXTURES = [dict(L=.62, m=_hang(8.905, 15.615, 5.868, RAD(-90), RAD(-13), RAD(9)), watt=15, lit=(1, 1), hang='chain'),   # over the desk, its end in the picture
            dict(L=1.22, m=_hang(10.02, 16.42, 6.77), watt=24, lit=(1, 1), hang='rod'),
            dict(L=1.22, m=_hang(6.25, 16.20, 6.77), watt=36, lit=(1, 0), hang='rod'), dict(L=1.22, m=_hang(6.75, 18.95, 6.77), watt=62, lit=(1, 1), hang='rod'),
            dict(L=1.22, m=_hang(11.85, 18.95, 6.77), watt=66, lit=(1, 1), hang='rod')]


# ---------------------------------------------------------------- materials
def _sep(nt):
    s = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(nt.nodes.new('ShaderNodeNewGeometry').outputs['Position'], s.inputs[0]); return s.outputs


def _map(nt, scale, rot=(0, 0, 0)):
    m = nt.nodes.new('ShaderNodeMapping'); nt.links.new(nt.nodes.new('ShaderNodeNewGeometry').outputs['Position'], m.inputs[0])
    m.inputs['Scale'].default_value = scale; m.inputs['Rotation'].default_value = rot; return m.outputs[0]


def _band(nt, v, a, b, c, d):
    return p._math(nt, 'MULTIPLY', p._range(nt, v, a, b), p._range(nt, v, c, d, 1, 0))


def block_paint(name, color):
    """Gloss paint, rolled on many times over porous block: pits, dirt in the joints, scuffs where hands, chairs and carts touch."""
    m, nt, b = p._nodes(name); z = _sep(nt)[2]
    pits = p._noise(nt, 95, 4, rough=.7); blot = p._noise(nt, 1.5, 4); fine = p._noise(nt, 9, 6)
    col = p._mix(nt, p._range(nt, blot, .32, .70, 0, .55), color, tuple(c * .66 for c in color))
    col = p._mix(nt, p._range(nt, fine, .56, .74, 0, .35), col, tuple(min(1, c * 1.5 + .006) for c in color))
    col = p._mix(nt, p._range(nt, pits, .63, .74, 0, .55), col, tuple(c * .30 for c in color))
    streak = p._range(nt, p._noise(nt, 1, 5, _map(nt, (3.2, 3.2, 46)), .4), .585, .69)
    hand = p._math(nt, 'MULTIPLY', p._math(nt, 'MULTIPLY', streak, _band(nt, z, F + .55, F + .85, F + 1.15, F + 1.45)), p._range(nt, p._noise(nt, 1.1, 2), .42, .60))
    col = p._mix(nt, p._math(nt, 'MULTIPLY', hand, .55), col, (.17, .18, .19))
    low = p._math(nt, 'MULTIPLY', p._range(nt, p._noise(nt, 1, 4, _map(nt, (5, 5, 60))), .60, .68), p._range(nt, z, F + .15, F + .55, 1, 0))
    col = p._mix(nt, p._math(nt, 'MULTIPLY', low, .8), col, (.006, .006, .007))
    col = p._mix(nt, p._range(nt, z, F + .08, F + .42, .5, 0), col, (.022, .021, .020))
    nt.links.new(col, b.inputs['Base Color']); nt.links.new(p._range(nt, fine, .3, .7, .44, .60), b.inputs['Roughness'])
    b.inputs['Specular IOR Level'].default_value = 0                    # (part of a wall is baked for the chair, the rest is not: no shine, no seam)
    p._bump(nt, b, pits, .55, .0022); return m


def ceiling_tile(name, color, stain=0, seed=0):
    m, nt, b = p._nodes(name)
    holes = p._noise(nt, 130, 3, rough=.75); blot = p._noise(nt, 2.2, 4)
    col = p._mix(nt, p._range(nt, blot, .35, .7, 0, .5), color, tuple(c * .72 for c in color))
    col = p._mix(nt, p._range(nt, holes, .60, .68, 0, .75), col, tuple(c * .22 for c in color))
    if stain:                                                         # water rings: brown edge, paler middle
        n = p._noise(nt, 2.2, 2, _map(nt, (1, 1, 1), (0, 0, seed)), .3)
        col = p._mix(nt, p._range(nt, n, .47, .60, 0, .45), col, (.150, .105, .058)); col = p._mix(nt, p._math(nt, 'MULTIPLY', _band(nt, n, .455, .49, .495, .54), .6), col, (.105, .064, .030))
    nt.links.new(col, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .92
    p._bump(nt, b, holes, .5, .003); return m


def vinyl(name, a, chip, wear=1):
    """Vinyl composition tile: chips in the colour, old wax, heel marks, a dull path where people walk."""
    m, nt, b = p._nodes(name); x, y, _ = _sep(nt)
    v = p._noise(nt, 1, 3, _map(nt, (48, 85, 50), (0, 0, .5)), .5)
    col = p._mix(nt, p._range(nt, v, .55, .63, 0, .75), a, chip); col = p._mix(nt, p._range(nt, v, .36, .43, .6, 0), col, tuple(c * .45 for c in a))
    path = p._range(nt, p._noise(nt, .75, 4), .40, .62)
    col = p._mix(nt, p._math(nt, 'MULTIPLY', path, .45), col, tuple(c * .50 for c in a))
    heel = p._range(nt, p._noise(nt, 1, 3, _map(nt, (4, 38, 8), (0, 0, .9)), .6), .675, .71); heel2 = p._range(nt, p._noise(nt, 1, 3, _map(nt, (4, 34, 8), (0, 0, -.6)), .6), .685, .72)
    col = p._mix(nt, p._math(nt, 'MULTIPLY', p._math(nt, 'MAXIMUM', heel, heel2), .8), col, (.010, .010, .011))
    # seams of the 12.3 inch tiles
    def seam(c, o, w):
        q = p._math(nt, 'FRACT', p._math(nt, 'DIVIDE', p._math(nt, 'ADD', c, o), w)); return p._math(nt, 'GREATER_THAN', p._math(nt, 'ABSOLUTE', p._math(nt, 'SUBTRACT', q, .5)), .5 - .0022 / w)
    s = p._math(nt, 'MAXIMUM', seam(x, -X0, TX), seam(y, Z1, TZ)); col = p._mix(nt, p._math(nt, 'MULTIPLY', s, .85), col, (.007, .007, .007))
    nt.links.new(col, b.inputs['Base Color']); nt.links.new(p._range(nt, path, 0, 1, .30, .52), b.inputs['Roughness']); return m


def laminate(name, color, fleck):
    """Speckled laminate; the brown core shows on the worn front edge."""
    m, nt, b = p._nodes(name); n = p._noise(nt, 420, 2, rough=.6); k = p._noise(nt, 250, 2, _map(nt, (1, 1, 1), (.4, .7, .2)))
    col = p._mix(nt, p._range(nt, n, .60, .66, 0, .85), color, fleck); col = p._mix(nt, p._range(nt, k, .64, .69, 0, .6), col, (.050, .070, .105))
    col = p._mix(nt, p._range(nt, p._noise(nt, 5, 5), .55, .75, 0, .4), col, tuple(c * .5 for c in color))
    e = p._math(nt, 'MULTIPLY', p._range(nt, p.edges(nt, .012), .05, .30), p._range(nt, p._noise(nt, 26, 6), .50, .62)); col = p._mix(nt, p._math(nt, 'MULTIPLY', e, .8), col, (.130, .088, .055))
    nt.links.new(col, b.inputs['Base Color']); nt.links.new(p._range(nt, p._noise(nt, 14, 5), .3, .7, .28, .44), b.inputs['Roughness']); p._bump(nt, b, n, .12, .0004); return m


def cloth(name, color, fleck):
    m, nt, b = p._nodes(name); w = p._noise(nt, 520, 2, rough=.8)
    col = p._mix(nt, p._range(nt, w, .42, .60), tuple(c * .55 for c in color), color); col = p._mix(nt, p._range(nt, p._noise(nt, 170, 2), .62, .68, 0, .5), col, fleck)
    col = p._mix(nt, p._range(nt, p._noise(nt, 6, 4), .5, .7, 0, .35), col, tuple(min(1, c * 1.7) for c in color))
    nt.links.new(col, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .95; b.inputs['Sheen Weight'].default_value = .25; p._bump(nt, b, w, .5, .0012); return m


TX, TZ = (X1 - X0) / 32, (Z1 - Z0 + .1) / 17                          # floor tiles


def materials(M):
    blue = (.043, .055, .084)
    return dict(M,
        wall=[block_paint(f'block paint {i}', tuple(c * k for c in blue)) for i, k in enumerate((1, .90, 1.10))],
        cove=plain('vinyl cove base', (.034, .035, .038), .45, vary=.35),
        tile=[ceiling_tile('ceiling tile', (.235, .235, .225)), ceiling_tile('ceiling tile old', (.200, .197, .180)), ceiling_tile('ceiling tile stained', (.225, .215, .190), 1, .4), ceiling_tile('ceiling tile stained 2', (.215, .210, .190), 1, 2.1)],
        grid=paint('ceiling grid', (.30, .30, .29), .45, wear=.15, dirt=.5),
        floor=[vinyl('vinyl tile', (.115, .122, .130), (.23, .24, .25)), vinyl('vinyl tile b', (.100, .107, .116), (.21, .22, .23)), vinyl('vinyl tile blue', (.030, .045, .080), (.085, .11, .155))],
        zinc=metal('galvanized duct', (.50, .52, .54), .38, (.37, .38, .40), 0, .2), conduit=metal('conduit', (.46, .47, .48), .38, (.26, .26, .26)),
        frame=paint('window steel', (.034, .036, .040), .42, crinkle=.12, wear=.55, radius=.005, dirt=.4), stop=paint('window stop', (.021, .023, .027), .46, wear=.35, dirt=.3),
        kick=metal('kick plate', (.42, .43, .44), .36, (.33, .33, .33), 0, .2), rubber=plain('gasket', (.006, .006, .0065), .7), lam=laminate('counter laminate', (.026, .026, .029), (.15, .15, .155)),
        desksteel=paint('gray desk steel', (.120, .126, .132), .40, crinkle=.15, wear=.5, dirt=.45), trunk=plain('gray trunking', (.205, .212, .218), .42, vary=.25), slot=plain('dark slot', (.008, .008, .009), .8),
        door=paint('door paint', (.105, .118, .135), .40, wear=.55, dirt=.15, radius=.006), doorframe=paint('door frame paint', (.052, .060, .072), .42, wear=.6, dirt=.4),
        white=paint('fixture enamel', (.58, .60, .60), .34, wear=.12, dirt=.25), tubeon=glow('fluorescent tube', (.84, .93, 1), 9), tubeoff=plain('dead tube', (.44, .45, .45), .3, coat=.3, vary=.1), tubeend=metal('tube cap', (.62, .62, .62), .3),
        fabric=cloth('chair fabric', (.034, .046, .070), (.15, .15, .18)), shell=plain('chair plastic', (.0135, .0135, .0145), .48, vary=.3),
        face=plain('clock face', (.62, .62, .59), .5, vary=.06), tag=plain('paper label', (.58, .56, .48), .8, vary=.15),
        can=[metal('film can tin', (.50, .50, .49), .42, (.28, .265, .24)), paint('film can gray', (.150, .158, .165), .42, wear=.8, dirt=.5), paint('film can blue', (.035, .070, .150), .40, wear=.8, dirt=.5)],
        case=paint('shipping case', (.060, .066, .070), .48, crinkle=.4, wear=.9, dirt=.6), strap=plain('web strap', (.100, .092, .070), .9, vary=.3))


# ---------------------------------------------------------------- shapes
def sheet(name, quads, mats, inward):
    """Open surface: quads = [(corner points, material index)]; every face looks to `inward`."""
    bm = bmesh.new(); seen = {}; inward = Vector(inward)
    def vert(q):
        k = tuple(round(c, 5) for c in q)
        if k not in seen: seen[k] = bm.verts.new(q)
        return seen[k]
    for pts, i in quads:
        vs = list(dict.fromkeys(vert(q) for q in pts))
        if len(vs) < 3 or bm.faces.get(vs): continue
        f = bm.faces.new(vs); f.material_index = i; f.normal_update()
        if f.normal.dot(inward) < 0: f.normal_flip()
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = add(name, me, None)
    for m in mats: me.materials.append(m)
    return o


def cut(r, h):
    """Rectangle r = (a0, a1, z0, z1) without the hole h."""
    a, b, c, d = r; e, f, g, i = h
    if b <= e or a >= f or d <= g or c >= i: return [r]
    out = []
    if a < e: out.append((a, e, c, d))
    if b > f: out.append((f, b, c, d))
    a, b = max(a, e), min(b, f)
    if c < g: out.append((a, b, c, g))
    if d > i: out.append((a, b, i, d))
    return out


def wall(name, side, a0, a1, mats, hole=None, close=None):
    """Running bond of 0.4 x 0.2 m blocks with tooled joints. Returns (far sheet, near sheet or None); close = the part near the eye."""
    at = {'front': lambda a, d, z: P(a, Z0 + d, z), 'back': lambda a, d, z: P(a, Z1 - d, z), 'left': lambda a, d, z: P(X0 + d, a, z), 'right': lambda a, d, z: P(X1 - d, a, z)}[side]
    inward = at(0, 1, 0) - at(0, 0, 0); far, near = [], []; j, dep = .0065, .0045; z, row = F, 0
    while z < TOP - 1e-4:
        z2 = min(TOP, z + .2); a = a0 - (.2 if row % 2 else 0)
        while a < a1 - 1e-4:
            r = (max(a, a0), min(a + .4, a1), z, z2); i = random.choice((0, 0, 0, 1, 2)); a += .4
            for q in (cut(r, hole) if hole else [r]):
                for q in ([q] if not close or q[1] <= close[0] or q[0] >= close[1] else [(u, v, q[2], q[3]) for u, v in ((q[0], max(q[0], close[0])), (max(q[0], close[0]), min(q[1], close[1])), (min(q[1], close[1]), q[1])) if v - u > .001]):
                    e, f, g, h = q; o = random.uniform(-.0006, .0010)
                    if f - e < .02 or h - g < .02: far.append(([at(e, 0, g), at(f, 0, g), at(f, 0, h), at(e, 0, h)], i)); continue
                    l, rr = (0 if close and abs(e - close[1]) < 1e-6 or close and abs(e - close[0]) < 1e-6 else j), (0 if close and abs(f - close[0]) < 1e-6 or close and abs(f - close[1]) < 1e-6 else j)
                    A = [at(e, -dep, g), at(f, -dep, g), at(f, -dep, h), at(e, -dep, h)]; B = [at(e + l, o, g + j), at(f - rr, o, g + j), at(f - rr, o, h - j), at(e + l, o, h - j)]
                    into = near if close and e >= close[0] - 1e-6 and f <= close[1] + 1e-6 and h > close[2] and g < close[3] else far
                    into.append((B, i)); into.extend(([A[k], A[(k + 1) % 4], B[(k + 1) % 4], B[k]], i) for k in range(4))
        z, row = z2, row + 1
    return sheet(name, far, mats, inward), sheet(name + ' near', near, mats, inward) if near else None


def prism(name, prof, L, mat, n=1, bevel=0, smooth=False, angle=30):
    """Profile [(y, z)] drawn along local x, centred, closed at both ends."""
    bm = bmesh.new(); rows = [[bm.verts.new((-L / 2 + L * i / n, y, z)) for y, z in prof] for i in range(n + 1)]; k = len(prof)
    for r, s in zip(rows, rows[1:]):
        for i in range(k): bm.faces.new((r[i], r[(i + 1) % k], s[(i + 1) % k], s[i]))
    bm.faces.new(rows[0]); bm.faces.new(rows[-1]); o = from_bm(name, bm, mat, smooth=smooth, bevel=bevel, seg=2, angle=angle)
    if smooth and not bevel: o.data.set_sharp_from_angle(angle=RAD(angle))
    return o


def band(name, x0, x1, z, y, r, mat, sides=False, seg=28):
    """A ring around the duct: its outside, and its flanks if asked."""
    bm = bmesh.new(); v = [[bm.verts.new(P(x, z + q * math.sin(2 * math.pi * i / seg), y + q * math.cos(2 * math.pi * i / seg))) for i in range(seg)] for x, q in (((x0, DUCT[2] - .001), (x0, r), (x1, r), (x1, DUCT[2] - .001)) if sides else ((x0, r), (x1, r)))]
    for a, b in zip(v, v[1:]):
        for i in range(seg): f = bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i])); f.smooth = True
    for f in bm.faces:
        f.normal_update(); c = f.calc_center_median(); out = Vector((c.x - (x0 + x1) / 2, 0, 0)) if abs(f.normal.x) > .5 else c - P(c.x, z, y)
        if f.normal.dot(out) < 0: f.normal_flip()
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = add(name, me, mat, smooth=True); me.set_sharp_from_angle(angle=RAD(50)); return o


def cushion(name, w, d, h, mat, crown=.012, e=4.5, seg=28):
    """Upholstered pad lying flat: a rounded rectangle, soft edge, slightly domed. Centre of its underside at the origin."""
    c = lambda a, k=1: (math.copysign(abs(math.cos(a)) ** (2 / e), math.cos(a)) * w / 2 * k, math.copysign(abs(math.sin(a)) ** (2 / e), math.sin(a)) * d / 2 * k)
    bm = bmesh.new(); rows = []
    for inset, z in ((.030, 0), (.006, .008), (0, h * .45), (.005, h * .78), (.022, h * .96), (.055, h + crown * .35), (w * .3, h + crown)):
        k = 1 - 2 * inset / min(w, d); rows.append([bm.verts.new((*c(2 * math.pi * i / seg, k), z)) for i in range(seg)])
    for r, s in zip(rows, rows[1:]):
        for i in range(seg): bm.faces.new((r[i], r[(i + 1) % seg], s[(i + 1) % seg], s[i]))
    bm.faces.new(rows[0]); bm.faces.new(rows[-1]); return from_bm(name, bm, mat, smooth=True)


# ---------------------------------------------------------------- the room
def build(M, far, near):
    random.seed(1994); G = materials(M)
    shell(G, far, near); window(G, near); port(G, near); desk(G, far, near); ceiling(G, far)
    for f in FIXTURES: fixture(G, near if f['hang'] == 'chain' else far, **f)
    chair(G, near); door(G, far); clock(G, far); cans(G, far); cabling(G, far)


def shell(G, far, near):
    W = G['wall']; w = .012
    for o in (*wall('front wall', 'front', X0, X1, W, (PX0 - .060, GX1 + w, GY0 - w, GY1 + w), (8.0, 11.6, 4.8, 6.3)), ):
        if o: (near if o.name.endswith('near') else far)(o)
    far(wall('back wall', 'back', X0, X1, W, (DX0 - .04, DX1 + .04, F - 1, DTOP + .04))[0]); far(wall('left wall', 'left', Z0, Z1, W)[0]); far(wall('right wall', 'right', Z0, Z1, W, (Z0 - .1, WELL[3], F - 1, WELL[4]))[0])
    for a, b in ((X0, Z0), (X1, Z0), (X0, Z1), (X1, Z1)): far(box('corner bead', a - .010, a + .010, b - .010, b + .010, F, TOP, W[1], bevel=.004, seg=1))
    for q in ((X0, X1, Z0 - .008, Z0 + .014), (X0, X1, Z1 - .014, Z1 + .008), (X0 - .008, X0 + .014, Z0, Z1), (X1 - .014, X1 + .008, Z0, Z1)): far(box('wall angle', *q, TOP - .018, TOP + .002, G['grid'], bevel=0))
    q = []                                                            # floor tiles, a border and a few odd replacements in blue
    for i in range(32):
        for k in range(17):
            a, b = X0 + i * TX, Z1 - (k + 1) * TZ; edge = i in (0, 31) or k in (0, 16)
            m = 2 if edge or (i % 6 == 3 and k % 4 == 2) else random.choice((0, 0, 1))
            for c, d, e, f in cut((a, a + TX, b, b + TZ), (WELL[0], WELL[1] + .1, WELL[2], WELL[3])): q.append(([P(c, e, F), P(d, e, F), P(d, f, F), P(c, f, F)], m))
    far(sheet('floor', q, G['floor'], (0, 0, 1)))
    prof = [(0, 0), (.016, 0), (.012, .003), (.0065, .012), (.004, .022), (.004, .098), (.002, .102), (0, .102)]     # cove base, in lengths
    for side, a, b in (('f', X0, WELL[0] - .05), ('b', X0, DX0 - .05), ('b', DX1 + .05, X1), ('l', Z0, Z1), ('r', WELL[3] + .045, Z1)):   # (none along the stairs)
        n = max(1, round((b - a) / 1.2)); L = (b - a) / n
        for i in range(n):
            c = a + (i + .5) * L; o = far(prism('cove base', prof, L - .0015, G['cove']))
            place(o, {'f': Matrix.Translation(P(c, Z0, F)) @ Matrix.Rotation(math.pi, 4, 'Z'), 'b': Matrix.Translation(P(c, Z1, F)), 'l': Matrix.Translation(P(X0, c, F)) @ Matrix.Rotation(-math.pi / 2, 4, 'Z'), 'r': Matrix.Translation(P(X1, c, F)) @ Matrix.Rotation(math.pi / 2, 4, 'Z')}[side])


def window(G, near):
    """Welded steel frame: face, deep return, inner stop with a gasket. Nothing in the opening."""
    f, s = G['frame'], G['stop']; w = .062; zb, zf = Z0 - .13, Z0 + .026
    for a, b, c, d in ((GX0 - w, GX0, GY0 - w, GY1 + w), (GX1, GX1 + w, GY0 - w, GY1 + w), (GX0 - .001, GX1 + .001, GY1, GY1 + w), (GX0 - .001, GX1 + .001, GY0 - w, GY0)): near(box('window frame', a, b, zb, zf, c, d, f, bevel=.0045, seg=2))
    q = .020                                                          # (the frame's own edge stays outside the opening; the stop is the shadow line inside it)
    for a, b, c, d in ((GX0 - .001, GX0 + q, GY0, GY1), (GX1 - q, GX1 + .001, GY0, GY1), (GX0 + q, GX1 - q, GY1 - q, GY1 + .001), (GX0 + q, GX1 - q, GY0 - .001, GY0 + q)):
        near(box('window stop', a, b, Z0 - .090, Z0 - .052, c, d, s, bevel=.002)); m = .0035
        near(box('gasket', a + (m if b - a < 1 else 0), b - (m if b - a < 1 else 0), Z0 - .053, Z0 - .0495, c + (m if d - c < 1 else 0), d - (m if d - c < 1 else 0), G['rubber'], bevel=0))
    for x in (GX0 - w / 2, GX1 + w / 2):
        for y in (GY0 + .12, (GY0 + GY1) / 2, GY1 - .12): near(screw(x, zf, y, G['steel'], .0058, 'v'))
    for i in range(5): near(screw(GX0 + .2 + i * (GX1 - GX0 - .4) / 4, zf, GY1 + w / 2, G['steel'], .0058, 'v'))


def port(G, near):
    """The projector's port: a steel plate beside the window with its opening, a deep collar, and the fire shutter above it, held up by a chain with a fusible link."""
    f, s = G['frame'], G['stop']; a, b, c, d = PX0 - .062, GX0 - .061, GY0 - .062, GY1 + .062; zf = Z0 + .016
    for q in ((a, PX0, c, d), (PX1, b, c, d), (PX0, PX1, c, PY0), (PX0, PX1, PY1, d)): near(box('port plate', q[0], q[1], Z0 - .010, zf, q[2], q[3], f, bevel=.0012, seg=1))
    for q in ((PX0, PX0 + .012, PY0, PY1), (PX1 - .012, PX1, PY0, PY1), (PX0, PX1, PY0, PY0 + .012), (PX0, PX1, PY1 - .012, PY1)): near(box('port collar', q[0], q[1], Z0 - .130, zf + .010, q[2], q[3], s, bevel=.002))
    for x in (a + .020, b - .018):
        for i in range(9): near(screw(x, zf, c + .05 + i * (d - c - .10) / 8, G['steel'], .0048, 'v'))
    for x in (PX0 - .012, PX1 + .012):                                    # guides, and the shutter waiting above
        near(box('shutter guide', x - .009, x + .009, zf, zf + .022, PY0 - .03, GY1 + .02, G['steel'], bevel=.0015)); near(box('shutter lip', x - .009 if x > 8.45 else x, x if x > 8.45 else x + .009, zf + .014, zf + .022, PY0 - .03, GY1 + .02, G['steel'], bevel=.001))
    near(box('shutter', PX0 - .006, PX1 + .006, zf + .004, zf + .010, PY1 + .060, PY1 + .640, G['steel'], bevel=.0012, seg=1)); near(box('shutter fold', PX0 + .01, PX1 - .01, zf + .010, zf + .026, PY1 + .060, PY1 + .074, G['steel'], bevel=.002))
    for x in (PX0 + .14, PX1 - .14): near(box('shutter rib', x - .012, x + .012, zf + .010, zf + .017, PY1 + .09, PY1 + .61, G['steel'], bevel=.002))
    m = (PX0 + PX1) / 2; top = GY1 + .18; near(rod('pulley pin', (m, Z0, top), (m, Z0 + .050, top), .006, G['steel'], 14)); near(rod('pulley', (m, Z0 + .022, top), (m, Z0 + .038, top), .026, G['steel'], 28))
    y = PY1 + .640
    while y < top + .02: near(tube('chain', [(m + .0045 * math.cos(t) * (1 if int(y * 200) % 2 else .25), Z0 + .030 + .0045 * math.cos(t) * (.25 if int(y * 200) % 2 else 1), y + .0085 * math.sin(t)) for t in [2 * math.pi * i / 10 for i in range(11)]], .0013, G['steel'], seg=6, bez=False)); y += .0125
    near(box('fusible link', m - .011, m + .011, Z0 + .027, Z0 + .033, PY1 + .69, PY1 + .745, G['stop'], bevel=.002))
    o = label('port sign', ['FIRE SHUTTER', 'KEEP CLEAR'], .16, .045, plain('red sign letters', (.42, .02, .015), .5), .0004, fill=.95); near(place(o, Matrix.Translation(P(m, zf + .0110, PY1 + .36)) @ Matrix.Rotation(math.pi / 2, 4, 'X')))


def desk(G, far, near):
    a, b, zb, zf, t = 8.57, 10.86, Z0 + .030, 15.99, .040; r = t / 2; s = G['desksteel']
    arc = [(-(zf - r + r * math.cos(q)), D - r + r * math.sin(q)) for q in [math.pi / 2 - math.pi * i / 10 for i in range(11)]]
    o = near(prism('counter', [(-zb, D - t), (-zb, D)] + arc, b - a, G['lam'], 6, smooth=True)); o.location.x += (a + b) / 2
    tubes = lambda *q: far(box('desk frame', *q, s, bevel=.003, seg=1))
    h = .036; L0, R0 = a + .185, b - .03                              # the left legs stand clear of the projector's foot
    for x in (L0, R0 - h):
        for z in (zb + .03, zf - .09): tubes(x, x + h, z, z + h, F + .012, D - t); far(rod('desk foot', (x + h / 2, z + h / 2, F), (x + h / 2, z + h / 2, F + .014), .021, G['shell'], 14))
        tubes(x, x + h, zb + .066, zf - .09, F + .09, F + .09 + h)
    for z in (zb + .03, zf - .09): tubes(a + .04, R0, z, z + h, D - t - h, D - t)
    n = 4                                                             # modesty panel, in sheets
    for i in range(n): x = L0 + h + i * (R0 - L0 - 2 * h) / n; far(box('desk back panel', x + .001, x + (R0 - L0 - 2 * h) / n - .001, zb + .034, zb + .046, F + .22, D - t - h, s, bevel=.002, seg=1))
    # drawers under the right end
    c0, c1, z0, z1 = 10.30, R0 - h - .004, zb + .07, zf - .060
    far(box('drawer cabinet', c0, c1, z0, z1 - .018, F + .10, D - t - h - .002, s, bevel=.004)); y = F + .108; rows = (.120, .120, .150)
    for k, hh in enumerate(reversed(rows)):
        far(box('drawer', c0 + .006, c1 - .006, z1 - .019, z1, y, y + hh - .005, s, bevel=.003)); u = (c0 + c1) / 2
        far(box('drawer pull', u - .062, u + .062, z1 - .001, z1 + .013, y + hh - .040, y + hh - .030, G['conduit'], bevel=.003)); far(box('drawer card', u - .038, u + .038, z1, z1 + .0014, y + hh - .070, y + hh - .049, G['tag'], bevel=0)); y += hh
    far(rod('drawer lock', (c1 - .035, z1 - .002, y - .035), (c1 - .035, z1 + .004, y - .035), .009, G['conduit'], 14))
    # cable tray and power strip hanging at the back
    far(box('power strip', 9.05, 9.62, zb + .048, zb + .090, D - .19, D - .135, G['trunk'], bevel=.006))
    for i in range(6): far(rod('socket', (9.11 + i * .085, zb + .089, D - .162), (9.11 + i * .085, zb + .0915, D - .162), .019, G['slot'], 12))
    far(tube('strip cord', [(9.62, zb + .07, D - .165), (9.80, zb + .08, D - .20), (9.95, zb + .07, F + .30), (10.10, zb + .06, F + .06), (10.2, zb + .02, F + .05)], .0045, G['shell'], seg=6, res=4))


def ceiling(G, far):
    nx, nz = 16, 9; w, d = (X1 - X0) / nx, (Z1 - Z0) / nz; g, up = .012, .009; q, bars = [], []
    odd = {(3, 5): 2, (4, 5): 3, (11, 2): 2, (13, 7): 3, (8, 7): 2, (6, 3): 3}; gone = (2, 6)
    for i in range(nx):
        for k in range(nz):
            a, b = X0 + i * w, Z0 + k * d; A = [(a, b), (a + w, b), (a + w, b + d), (a, b + d)]; B = [(a + g, b + g), (a + w - g, b + g), (a + w - g, b + d - g), (a + g, b + d - g)]
            for j in range(4): e = (j + 1) % 4; bars.append(([P(*A[j], TOP), P(*A[e], TOP), P(*B[e], TOP), P(*B[j], TOP)], 0)); bars.append(([P(*B[j], TOP), P(*B[e], TOP), P(*B[e], TOP + up), P(*B[j], TOP + up)], 0))
            if (i, k) != gone: q.append(([P(*c, TOP + up) for c in B], odd.get((i, k), random.choice((0, 0, 1)))))
    far(sheet('ceiling tiles', q, G['tile'], (0, 0, -1))); far(sheet('ceiling grid', bars, [G['grid']], (0, 0, -1)))
    a, b = X0 + gone[0] * w, Z0 + gone[1] * d                          # one tile is out: a dark hole, cables come down through it
    far(box('void', a - .02, a + w + .02, b - .02, b + d + .02, TOP + .30, TOP + .32, G['slot'], bevel=0))
    for o in ((a - .02, a, b - .02, b + d + .02), (a + w, a + w + .02, b - .02, b + d + .02), (a, a + w, b - .02, b), (a, a + w, b + d, b + d + .02)): far(box('void', *o, TOP + .012, TOP + .30, G['slot'], bevel=0))
    for i in range(3):
        x, z = a + .20 + i * .035, b + .30 + (i % 2) * .03; e = Z0 + 3.1 + i * .02
        far(tube('loose cable', [(x, z, TOP + .28), (x - .02, z, TOP - .10 - i * .02), (a - .35, z + .02, TOP - .26 - i * .035), (X0 + .22, e, TOP - .22 - i * .01), (X0 + .055, e, F + 2.36)], .0065 if i else .010, G['shell'], seg=4, res=5))
    # the air duct: round, in lengths, with raised seams and hangers
    z, y, r = DUCT; n = 7; L = (X1 - X0) / n
    for i in range(n):
        x = X0 + i * L; far(band('air duct', x, x + L, z, y, r, G['zinc']))
        for k in range(1, 8): far(band('duct seam', x + L * k / 8 - .0035, x + L * k / 8 + .0035, z, y, r + .003, G['zinc']))
        if i:
            far(band('duct flange', x - .016, x + .016, z, y, r + .011, G['zinc'], True)); far(band('duct strap', x + .30, x + .33, z, y, r + .004, G['conduit']))
            for s in (-1, 1): far(box('duct hanger', x + .302, x + .328, z + s * (r + .005) - .001, z + s * (r + .005) + .001, y, TOP, G['conduit'], bevel=0))
    for x in (6.3, 9.4, 12.6):                                          # air outlets on its side
        o = far(box('grille', -.16, .16, -.008, .008, -.055, .055, G['zinc'], bevel=.003)); place(o, Matrix.Translation(P(x, z + (r + .002) * math.cos(.55), y - (r + .002) * math.sin(.55))) @ Matrix.Rotation(.55, 4, 'X')); mw = o.matrix_world.copy()
        for k in range(5): far(place(box('grille slot', -.145, .145, .0078, .0092, -.042 + k * .021 - .006, -.042 + k * .021 + .006, G['slot'], bevel=0), mw))
    # conduit: two runs to the lamps, down to the trunking on the left wall
    for i, (z, xe) in enumerate(((16.62, 10.9), (16.68, 6.8))):
        y = TOP - .035; far(tube('conduit', [(xe, z, y), (X0 + .035, z, y), (X0 + .035, z, F + 2.34)], .0125, G['conduit'], seg=8, res=4))
        for x in [5.2 + 1.35 * k for k in range(6) if 5.2 + 1.35 * k < xe - .1]: far(box('conduit clip', x, x + .02, z - .022, z + .022, y - .015, TOP, G['conduit'], bevel=.002, seg=1))
        far(box('junction box', xe, xe + .10, z - .05, z + .05, TOP - .062, TOP, G['conduit'], bevel=.004))


def fixture(G, put, L, m, watt, lit, hang):
    """Two-tube strip with a white reflector; local x along the tubes, light goes to -z."""
    t = lambda o: put(place(o, m))
    bare = hang == 'rod'                                              # the ceiling strips have no reflector: they light the tiles too
    t(prism('fixture', [(-.032, .054), (.032, .054), (.042, .014)] + ([(.036, .002), (-.036, .002)] if bare else [(.076, -.026), (.0745, -.0285), (.039, .006), (-.039, .006), (-.0745, -.0285), (-.076, -.026)]) + [(-.042, .014)], L, G['white'], max(1, round(L / .4))))
    for s in (-1, 1):
        t(prism('fixture end', [(-.034, .056), (.034, .056), (.044, .014)] + ([(.038, 0), (-.038, 0)] if bare else [(.079, -.030), (-.079, -.030)]) + [(-.044, .014)], .004, G['white'])).matrix_world = m @ Matrix.Translation((s * (L / 2 + .002), 0, 0))
        for y in (-.034, .034): t(box('tube socket', s * (L / 2 - .010) - .008, s * (L / 2 - .010) + .008, y - .014, y + .014, -.034, .006, G['white'], bevel=.003, seg=1)); t(rod('tube cap', (s * (L / 2 - .036), y, -.0165), (s * (L / 2 - .018), y, -.0165), .0134, G['tubeend'], 10, caps=False))
    for y, on in zip((.034, -.034), lit): t(rod('tube', (-L / 2 + .036, y, -.0165), (L / 2 - .036, y, -.0165), .0130, G['tubeon' if on else 'tubeoff'], 20, caps=False))
    for s in (-1, 1):
        a = m @ Vector((s * L * .36, 0, .055)); q = (a.x, -a.y, a.z)
        put(rod('hook', (q[0], q[1], q[2] - .004), (q[0], q[1], q[2] + .010), .010, G['conduit'], 6))
        if hang == 'chain':                                           # twisted jack chain: flat links turned by turns
            n = int((TOP - q[2]) / .034)
            for i in range(n):
                k = Matrix.Translation(P(q[0], q[1], q[2] + (i + .5) * (TOP - q[2]) / n)) @ Matrix.Rotation((i % 2) * math.pi / 2, 4, 'Z')
                put(place(box('chain link', -.0058, .0058, -.0014, .0014, -.0205, .0205, G['conduit'], bevel=0), k))
        else: put(rod('hanger', q, (q[0], q[1], TOP), .005, G['conduit'], 8))
        put(rod('ceiling plate', (q[0], q[1], TOP - .010), (q[0], q[1], TOP + .001), .030, G['white'], 12))
    if hang == 'chain':
        a = m @ Vector((-L * .22, 0, .05)); x, z, y = a.x, -a.y, a.z
        put(tube('lamp cord', [(x, z, y - .01), (x + .01, z, y + .08), (x - .02, z - .01, y + .45), (x + .015, z, y + .75), (x, z, TOP)], .0042, G['shell'], seg=6, res=5))


def chair(G, near):
    """Task chair: five-star base on casters, gas lift, waterfall seat, separate back on a steel bar, loop arms."""
    cx, cz, y = 9.55, 17.0, F + .425; k, fab = G['shell'], G['fabric']; turn = Matrix.Translation(P(cx, cz, 0)) @ Matrix.Rotation(RAD(9), 4, 'Z') @ Matrix.Translation(-P(cx, cz, 0))
    n = lambda o: near(place(o, turn))
    for i in range(5):
        a = math.pi / 2 + i * 2 * math.pi / 5; u, v = math.cos(a), math.sin(a); e = .285
        n(rod('chair leg', (cx + u * .03, cz + v * .03, F + .098), (cx + u * e, cz + v * e, F + .072), .024, k, 12, r2=.015)); n(rod('caster stem', (cx + u * (e - .006), cz + v * (e - .006), F + .045), (cx + u * (e - .006), cz + v * (e - .006), F + .078), .010, k, 10))
        q = a + .7 + i; c, s = math.cos(q), math.sin(q)
        for f in (-1, 1): n(rod('caster', (cx + u * e + c * f * .006, cz + v * e + s * f * .006, F + .027), (cx + u * e + c * f * .023, cz + v * e + s * f * .023, F + .027), .027, k, 10))
    n(lathe('chair hub', cx, cz, [(0, F + .060), (.040, F + .060), (.042, F + .110), (.034, F + .130), (.034, F + .250), (.027, F + .252), (.027, F + .330), (.018, F + .332), (.018, y - .025), (0, y - .025)], k, 22))
    n(box('chair plate', cx - .075, cx + .075, cz - .11, cz + .13, y - .034, y - .004, k, bevel=.006)); n(rod('chair lever', (cx + .07, cz - .02, y - .020), (cx + .235, cz - .03, y - .030), .0055, k, 10)); n(rod('lever paddle', (cx + .205, cz - .029, y - .029), (cx + .255, cz - .031, y - .031), .010, k, 8))
    n(place(cushion('seat pan', .470, .450, .020, k, 0), Matrix.Translation(P(cx, cz, y - .008)))); n(place(cushion('seat', .485, .465, .062, fab, .010), Matrix.Translation(P(cx, cz, y + .004))))
    up = Matrix.Translation(P(cx, cz + .262, y + .385)) @ Matrix.Rotation(RAD(8), 4, 'X') @ Matrix.Rotation(RAD(-90), 4, 'X')      # the pad stands, its front to the desk
    n(place(cushion('back pad', .430, .410, .050, fab, .010), up)); n(place(cushion('back shell', .435, .415, .018, k, .004), up @ Matrix.Rotation(math.pi, 4, 'X')))
    n(tube('back bar', [(cx, cz + .08, y - .018), (cx, cz + .285, y - .010), (cx, cz + .325, y + .16), (cx, cz + .300, y + .38)], .013, k, seg=8, res=5))
    for s in (-1, 1):
        x = cx + s * .262; n(tube('arm loop', [(cx + s * .12, cz + .02, y - .010), (x, cz + .02, y + .005), (x, cz + .04, y + .205)], .0125, k, seg=8, res=5)); n(place(cushion('arm pad', .058, .250, .026, k, .003, seg=20), Matrix.Translation(P(x, cz + .015, y + .200))))


def door(G, far):
    d, f, s = G['door'], G['doorframe'], G['steel']
    for q in ((DX0 - .055, DX0, F, DTOP + .055), (DX1, DX1 + .055, F, DTOP + .055), (DX0 - .001, DX1 + .001, DTOP, DTOP + .055)): far(box('door frame', q[0], q[1], Z1 - .020, Z1 + .10, q[2], q[3], f, bevel=.004))
    for q in ((DX0, DX0 + .014, F, DTOP), (DX1 - .014, DX1, F, DTOP), (DX0, DX1, DTOP - .014, DTOP)): far(box('door stop', q[0], q[1], Z1 + .062, Z1 + .075, q[2], q[3], f, bevel=0))
    far(box('door leaf', DX0 + .003, DX1 - .003, Z1 + .018, Z1 + .062, F + .008, DTOP - .003, d, bevel=.0025))
    far(box('kick plate', DX0 + .03, DX1 - .03, Z1 + .0162, Z1 + .0185, F + .025, F + .275, G['kick'], bevel=.0008, seg=1))
    x, y = DX0 + .065, F + 1.02
    far(box('lock plate', x - .024, x + .024, Z1 + .010, Z1 + .0185, y - .095, y + .085, s, bevel=.004)); far(rod('lever hub', (x, Z1 + .012, y + .02), (x, Z1 - .034, y + .02), .0105, s, 16)); far(tube('door lever', [(x, Z1 - .034, y + .02), (x + .03, Z1 - .038, y + .02), (x + .120, Z1 - .036, y + .016)], .0085, s, seg=8, res=4)); far(rod('cylinder', (x, Z1 + .012, y - .055), (x, Z1 + .005, y - .055), .0125, s, 18))
    for q in (F + .22, F + 1.02, DTOP - .22): far(rod('hinge', (DX1 - .002, Z1 + .010, q - .05), (DX1 - .002, Z1 + .010, q + .05), .0075, s, 12))
    far(box('closer', DX1 - .30, DX1 - .06, Z1 - .040, Z1 + .018, DTOP - .095, DTOP - .035, G['conduit'], bevel=.006)); far(rod('closer arm', (DX1 - .13, Z1 - .030, DTOP - .030), (DX1 - .36, Z1 - .115, DTOP - .024), .006, G['conduit'], 8)); far(rod('closer arm', (DX1 - .36, Z1 - .115, DTOP - .024), (DX1 - .46, Z1 - .012, DTOP + .012), .006, G['conduit'], 8))
    far(box('threshold', DX0, DX1, Z1 - .012, Z1 + .10, F, F + .007, G['conduit'], bevel=.002, seg=1))
    x = DX0 - .115; far(box('switch plate', x - .036, x + .036, Z1 - .0065, Z1, F + 1.10, F + 1.22, G['trunk'], bevel=.002)); far(box('switch', x - .006, x + .006, Z1 - .015, Z1 - .005, F + 1.148, F + 1.172, G['tag'], bevel=.002))


def clock(G, far):
    x, y, r = (DX0 + DX1) / 2, F + 2.44, .128; z = Z1; k = G['shell']
    ring = [(r - .012, .006), (r - .004, .006), (r, .012), (r, .038), (r - .006, .044), (r - .015, .042), (r - .017, .030)]
    m = Matrix.Translation(P(x, z, y)) @ Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X')      # local x to the viewer's right, z out of the wall
    far(place(lathe('clock rim', 0, 0, [(0, 0)] + ring + [(0, .030)], k, 32), m)); far(place(lathe('clock face', 0, 0, [(0, .0305), (r - .018, .0305), (r - .018, .0310), (0, .0312)], G['face'], 32), m))
    m = m @ Matrix.Translation((0, 0, .0315)); ink = G['ink']
    for i in range(12):
        a = i * math.pi / 6; far(place(box('clock tick', -.0022, .0022, -.0075, .0075, 0, .0006, ink, bevel=0), m @ Matrix.Rotation(-a, 4, 'Z') @ Matrix.Translation((0, r - .029, 0))))
        o = far(label('clock ' + str(i or 12), [str(i or 12)], .030, .023, ink, .0006, 'C:/Windows/Fonts/arialbd.ttf')); place(o, m @ Matrix.Translation(((r - .049) * math.sin(a), (r - .049) * math.cos(a), .0004)))
    for a, l, w in ((RAD(232), .052, .0042), (RAD(258), .080, .0030)): far(place(box('clock hand', -w, w, -l, .014, .002, .0032, ink, bevel=0), m @ Matrix.Rotation(-a, 4, 'Z')))
    far(place(rod('clock pin', (0, 0, 0), (0, 0, .005), .006, ink, 12), m))


def cans(G, far):
    """Steel wall shelf right of the window, over the heads: reels in their cans, two shipping cases."""
    a, b, y = SHELF; d0, d1 = Z0 + .004, Z0 + .425; s = G['desksteel']
    for i in range(3): L = (b - a) / 3; far(box('can shelf', a + i * L, a + (i + 1) * L - .001, d0, d1, y - .004, y, s, bevel=0))
    far(box('shelf lip', a, b, d1 - .004, d1, y - .032, y + .010, s, bevel=.0015, seg=1))
    for x in (a + .10, (a + b) / 2, b - .10):
        far(box('shelf arm', x - .012, x + .012, d0, d1 - .02, y - .026, y - .004, s, bevel=.002, seg=1)); far(box('shelf post', x - .015, x + .015, d0 - .003, d0 + .018, y - .10, TOP - .02, s, bevel=.002, seg=1))
    def can(x, z, h, r, t, i):
        far(lathe('film can', x, z, [(r - .004, h), (r, h + .004), (r, h + t * .55), (r + .003, h + t * .56), (r + .003, h + t - .004), (r - .003, h + t), (0, h + t)], G['can'][i], 24))
        q = random.uniform(-.5, .5); o = far(box('can label', -.045, .045, -.0006, .0006, -.0085, .0085, G['tag'], bevel=0)); place(o, Matrix.Translation(P(x + (r + .0035) * math.sin(q), z + (r + .0035) * math.cos(q), h + t * .30)) @ Matrix.Rotation(q, 4, 'Z'))
    for x, n, k in ((a + .225, 5, 0), (a + .650, 3, 1), (b - .220, 4, 2)):
        h = y
        for i in range(n): can(x + random.uniform(-.008, .008), Z0 + .213 + random.uniform(-.006, .006), h, .178 if i or n < 5 else .186, .043, (k if i % 3 else 0) if n > 3 else 1); h += .0432
    x = a + 1.055; w = .185                                             # two cases with straps
    for i, h in enumerate((y, y + .152)):
        o = [(w - .06, -w), (w, -w + .06), (w, w - .06), (w - .06, w), (-w + .06, w), (-w, w - .06), (-w, -w + .06), (-w + .06, -w)]; bm = bmesh.new(); c = Matrix.Rotation(.06 * (-1) ** i, 2)
        lo, hi = ([bm.verts.new(P(x + (c @ Vector(q)).x, Z0 + .212 + (c @ Vector(q)).y, hh)) for q in o] for hh in (h + .001, h + .148))
        for k in range(8): bm.faces.new((lo[k], lo[(k + 1) % 8], hi[(k + 1) % 8], hi[k]))
        bm.faces.new(lo); bm.faces.new(hi); far(from_bm('shipping case', bm, G['case'], bevel=.006))
        for u in (-.075, .075): far(box('case strap', x + u - .015, x + u + .015, Z0 + .212 - w - .003, Z0 + .212 + w + .003, h - .000, h + .1505, G['strap'], bevel=.002, seg=1))
        far(box('case label', x - .042, x + .042, Z0 + .212 + w - .001, Z0 + .212 + w + .0055, h + .045, h + .105, G['tag'], bevel=0))


def cabling(G, far):
    """Slotted trunking high on the side walls and the left part of the front, a low run from the desk to the right wall."""
    y0, y1, dep = F + 2.27, F + 2.36, .055; T, S = G['trunk'], G['slot']
    def run(side, a, b, lo=y0, hi=y1, slots=True, dd=dep):
        n = max(1, round((b - a) / 1.3)); L = (b - a) / n
        for i in range(n):
            s, e = a + i * L, a + (i + 1) * L - .002
            q = lambda s, e, d0, d1: {'front': (s, e, Z0 + d0, Z0 + d1), 'left': (X0 + d0, X0 + d1, s, e), 'right': (X1 - d1, X1 - d0, s, e)}[side]
            far(box('trunking', *q(s, e, 0, dd), lo, hi, T, bevel=.003, seg=1)); far(box('trunking lid', *q(s, e, dd - .004, dd + .003), lo - .003, lo + .010, T, bevel=0)); far(box('trunking lid', *q(s, e, dd - .004, dd + .003), hi - .010, hi + .003, T, bevel=0))
            if slots:
                m = int(L / .22)
                for k in range(m): u = s + (k + .5) * L / m; far(box('trunking slot', *q(u - .020, u + .020, dd - .001, dd + .0008), (lo + hi) / 2 - .008, (lo + hi) / 2 + .008, S, bevel=0))
    run('left', Z0 + .06, Z1 - .02); run('front', X0 + .002, 7.95); run('right', Z0 + .06, Z1 - .02); run('front', 11.0, X1 - .002, F + .125, F + .185, False, .035)
    far(box('trunking drop', X1 - .10, X1 - .045, Z0, Z0 + .045, F + .185, F + 2.30, T, bevel=.003, seg=1))
    for i in range(3): far(tube('desk cable', [(10.84, Z0 + .055 + i * .012, D - .10), (10.93, Z0 + .045 + i * .012, D - .13 - i * .02), (10.99 + i * .012, Z0 + .03, F + .34), (11.03 + i * .01, Z0 + .022, F + .155)], .0052, G['shell'], seg=4, res=4))


# ---------------------------------------------------------------- light
TUBE = (1, .885, .72)                                    # warm white tubes, as in N3


def lights():
    def area(name, m, size, watt, color):
        l = bpy.data.lights.new(name, 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = size; l.energy = watt; l.color = color
        o = bpy.data.objects.new(name, l); kit.COL.objects.link(o); o.matrix_world = m; o.visible_camera = False; return o
    for f in FIXTURES:
        area('tubes', f['m'] @ Matrix.Translation((0, 0, -.033)), (f['L'] - .08, .10), f['watt'], TUBE)
        if f['hang'] == 'rod':
            for s in (-1, 1): area('tubes, sideways', f['m'] @ Matrix.Translation((0, s * .054, -.016)) @ Matrix.Rotation(s * RAD(100), 4, 'X'), (f['L'] - .08, .03), f['watt'] * .16, TUBE).visible_glossy = False
    aim = (P(9.5, 17.2, 4.7) - P(9.45, 14.96, 5.95)).to_track_quat('-Z', 'Y').to_matrix().to_4x4()
    area('hall', Matrix.Translation(P(9.40, 14.955, 5.85)) @ aim, (1.8, 1.2), 3, (.52, .62, 1)).visible_glossy = False
    l = bpy.data.lights.new('gate spill', 'POINT'); l.energy = 2.2; l.color = (1, .46, .13); l.shadow_soft_size = .02
    o = bpy.data.objects.new('gate spill', l); kit.COL.objects.link(o); o.location = P(8.645, 15.535, 5.45)
