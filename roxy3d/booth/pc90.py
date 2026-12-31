"""The beige 1990s PC with the green monitor after N3 "The Cue Bench" (owner's pick, 30 Dec 2026): a 14 inch tube on a swivel foot, a
desktop case with ribbed air slots and a 3.5 inch drive, a blue floppy, on a worn laminate shelf right of the window.
Each group is modelled in its own axes: u right, v toward the viewer, z up. The page draws the green picture itself, on the surface
v = -bulge * ((2u/w)^2 + (2z/h)^2) / 2 around the pivot (the group matrix: rotate ry, then lean; +z of the page out of the glass)."""
import bpy, bmesh, math
from mathutils import Matrix, Vector
from parts import *
from parts import _nodes, _mix, _noise, _range, _math, _bump
import kit

HP = math.pi / 2
SHELF = 5.095                                                             # the board's top
CASE = dict(x=10.628, y=SHELF, z=15.410, ry=-.26, lean=0)                 # middle of the case's front, on the shelf
GLASS = dict(x=10.582, y=5.482, z=15.408, ry=-.36, lean=-.05)             # middle of the glass
W, H, BULGE = .248, .200, .018                                            # the visible picture
CW, CD, CH, FT = .200, .245, .160, .011                                   # case: half width, depth, height, feet


# ---- materials ----
def aged(name, color, yellow, rough=.44, grain=.10):
    """ABS that went yellow in patches: dirt sits in the corners, the edges are rubbed, a few scratches and specks."""
    m, nt, b = _nodes(name); pos = nt.nodes.new('ShaderNodeNewGeometry').outputs['Position']
    col = _mix(nt, _range(nt, _noise(nt, 4.2, 4), .36, .66), color, yellow)
    col = _mix(nt, _range(nt, _noise(nt, 17, 6), .46, .72, 0, .55), col, tuple(c * .70 for c in yellow))
    col = _mix(nt, _range(nt, _noise(nt, 420, 2), .40, .62, 0, .16), col, tuple(c * .62 for c in color))
    e = _math(nt, 'MULTIPLY', _range(nt, edges(nt, .0028), .03, .26), _range(nt, _noise(nt, 60, 5), .40, .64))
    col = _mix(nt, _math(nt, 'MULTIPLY', e, .55), col, tuple(min(1, c * 1.32) for c in color))
    ao = nt.nodes.new('ShaderNodeAmbientOcclusion'); ao.samples = 12; ao.inputs['Distance'].default_value = .011
    d = _math(nt, 'MULTIPLY', _range(nt, ao.outputs['AO'], .80, .30), _range(nt, _noise(nt, 38, 5), .30, .62, .40, 1))
    col = _mix(nt, _math(nt, 'MULTIPLY', d, .78), col, (.070, .046, .024))
    mp = nt.nodes.new('ShaderNodeMapping'); nt.links.new(pos, mp.inputs[0]); mp.inputs['Rotation'].default_value = (.5, .9, .3); mp.inputs['Scale'].default_value = (12, 210, 210)
    s = _math(nt, 'MULTIPLY', _range(nt, _noise(nt, 1, 2, mp.outputs[0]), .735, .765), _range(nt, _noise(nt, 11, 3), .50, .62))
    col = _mix(nt, _math(nt, 'MULTIPLY', s, .75), col, (.13, .092, .055))
    speck = _math(nt, 'MULTIPLY', _range(nt, _noise(nt, 170, 2), .690, .725), _range(nt, _noise(nt, 12, 3), .53, .62))
    col = _mix(nt, _math(nt, 'MULTIPLY', speck, .8), col, (.10, .065, .035))
    grey = _math(nt, 'MULTIPLY', _range(nt, _noise(nt, 7.5, 7, rough=.68), .56, .70), _range(nt, _noise(nt, 90, 4), .35, .65, .35, 1))       # hands and dust
    col = _mix(nt, _math(nt, 'MULTIPLY', grey, .42), col, (.115, .085, .055))
    nt.links.new(col, b.inputs['Base Color'])
    nt.links.new(_range(nt, _noise(nt, 24, 5), .3, .7, rough - .07, rough + .13), b.inputs['Roughness'])
    _bump(nt, b, _noise(nt, 900, 2), grain, .0005)
    return m


def chipped(name):
    """The shelf's dark edge: lacquer knocked off down to the orange board, most along its upper and lower rims."""
    m, nt, b = _nodes(name)
    col = _mix(nt, _range(nt, _noise(nt, 30, 6), .35, .70), (.022, .0145, .0115), (.050, .031, .023))
    rim = _range(nt, edges(nt, .0060), .02, .24); n = _noise(nt, 85, 6, dist=.4); patch = _range(nt, _noise(nt, 13, 4), .28, .50)
    chips = _math(nt, 'MAXIMUM', _math(nt, 'MULTIPLY', _math(nt, 'MULTIPLY', rim, _range(nt, n, .36, .50)), patch), _math(nt, 'MULTIPLY', _range(nt, _noise(nt, 140, 3), .665, .70), patch))
    col = _mix(nt, chips, col, _mix(nt, _range(nt, _noise(nt, 60, 3), .4, .6), (.30, .115, .038), (.43, .24, .11)))
    nt.links.new(col, b.inputs['Base Color']); nt.links.new(_range(nt, n, .3, .7, .42, .62), b.inputs['Roughness']); _bump(nt, b, chips, -.5, .0008)
    return m


# ---- shapes ----
def outline(hw, zb, zt, r, top=(), side=(), n=5):
    """A rounded rectangle in u/z, counted from the bottom right corner upward; extra points on the sides and the top at fractions -1..1."""
    c = [(hw - r, zb + r, -HP), (hw - r, zt - r, 0), (-hw + r, zt - r, HP), (-hw + r, zb + r, math.pi)]
    arc = lambda k: [(c[k][0] + r * math.cos(c[k][2] + HP * i / n), c[k][1] + r * math.sin(c[k][2] + HP * i / n)) for i in range(n + 1)]
    f = lambda a, b, t: a + (b - a) * (t + 1) / 2
    return (arc(0) + [(hw, f(zb + r, zt - r, t)) for t in side] + arc(1) + [(f(hw - r, -hw + r, t), zt) for t in top] + arc(2)
            + [(-hw, f(zt - r, zb + r, t)) for t in side] + arc(3) + [(f(-hw + r, hw - r, t), zb) for t in top])


def skin(name, rows, mats, caps=(True, True), slots=(), deep=.006, sharp=38):
    """Outlines (u, v, z) joined to a skin. slots = (row, point): faces pressed in as openings with a dark bottom."""
    bm = bmesh.new(); vs = [[bm.verts.new(P(*p)) for p in r] for r in rows]; n = len(rows[0]); grid = {}
    for k, (a, b) in enumerate(zip(vs, vs[1:])):
        for i in range(n): grid[k, i] = bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    if caps[0]: bm.faces.new(vs[0])
    if caps[1]: bm.faces.new(vs[-1])
    if caps[0] and caps[1]: bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    else:                                                                  # an open skin: away from its own axis
        bm.normal_update(); k = sum(f.normal.dot(f.calc_center_median() - Vector(P(0, f.calc_center_median().y * -1, 0))) for f in bm.faces)
        if k < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.normal_update()
    for s in slots:
        f = grid[s]; q = f.normal * deep; new = bmesh.ops.extrude_discrete_faces(bm, faces=[f])['faces']
        for g in new:
            g.material_index = 1; bmesh.ops.translate(bm, verts=g.verts, vec=-q)
    return finish(name, bm, mats, sharp)


def finish(name, bm, mats, sharp=38):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = add(name, me, None, smooth=True)
    for m in mats: me.materials.append(m)
    me.set_sharp_from_angle(angle=math.radians(sharp)); return o


def plate(name, us, zs, holes, v0, v1, mat, bevel=.0012, seg=2):
    """A flat panel standing in u/z between v0 and v1 (its front), cut along the lines us and zs; holes = the cells left open."""
    bm = bmesh.new(); nu, nz = len(us) - 1, len(zs) - 1; full = {(i, j) for i in range(nu) for j in range(nz)} - set(holes)
    V = {}
    def v(i, j, k):
        if (i, j, k) not in V: V[i, j, k] = bm.verts.new(P(us[i], (v0, v1)[k], zs[j]))
        return V[i, j, k]
    for i, j in full:
        for k in (0, 1): bm.faces.new((v(i, j, k), v(i + 1, j, k), v(i + 1, j + 1, k), v(i, j + 1, k)))
        for a, b, q in (((i, j), (i + 1, j), (i, j - 1)), ((i + 1, j), (i + 1, j + 1), (i + 1, j)), ((i + 1, j + 1), (i, j + 1), (i, j + 1)), ((i, j + 1), (i, j), (i - 1, j))):
            if q not in full: bm.faces.new((v(*a, 0), v(*b, 0), v(*b, 1), v(*a, 1)))
    return from_bm(name, bm, mat, bevel=bevel, seg=seg)


def gear(name, r, w, mat, teeth=26, cut=.0006):
    """A ribbed thumb wheel around z, its middle at the origin."""
    n = teeth * 4; ro = lambda k, z: [((k - cut * (i % 4 > 1)) * math.cos(2 * math.pi * i / n), (k - cut * (i % 4 > 1)) * math.sin(2 * math.pi * i / n), z) for i in range(n)]
    return skin(name, [ro(r - .0007, -w / 2), ro(r, -w / 2 + .0006), ro(r, w / 2 - .0006), ro(r - .0007, w / 2)], [mat], sharp=30)


def stand(o, u, v, z):                                                    # lettering that lies flat -> upright, facing the viewer
    o.matrix_world = Matrix.Translation(P(u, v, z)) @ Matrix.Rotation(HP, 4, 'X') @ o.matrix_world; return o


def build(M, near):
    beige = aged('yellowed beige case', (.395, .302, .185), (.370, .246, .115)); shade = aged('yellowed beige monitor', (.415, .322, .200), (.390, .264, .126), .42)
    cream = aged('yellowed beige drive', (.440, .348, .222), (.410, .292, .150), .40)
    dark, slot = M['dark'], plain('beige slot depth', (.020, .015, .010), .75); steel, print_ = M['steel'], plain('matt black', (.011, .0105, .010), .62, vary=.25)
    tube_ = plain('crt glass', (.0062, .0082, .0070), .085, coat=.6, vary=.1)
    led = glow('pc led green', (.10, 1, .16), 1.6); silver = plain('badge silver', (.46, .45, .42), .45, vary=.2); rubber = plain('pc rubber', (.016, .015, .015), .7, vary=.3)
    blue = plain('floppy blue', (.0042, .0195, .092), .42, vary=.25); paper = plain('floppy label', (.43, .395, .33), .78, vary=.10); shutter = metal('floppy shutter', (.27, .262, .247), .46, (.17, .158, .142), .10, .16)
    cable = plain('grey cable', (.17, .155, .125), .55, vary=.25); laminate = wood('shelf laminate', (.135, .052, .024), (.048, .017, .009), 'u', .38, (.40, .20, .085), grain=1.3, coat=.12, used=.55)
    band = chipped('shelf edge band')

    # ================================================ the monitor ================================================
    m = frame(**GLASS); t = lambda o: near(place(o, m))
    surf = lambda u, z: -BULGE * ((2 * u / W) ** 2 + (2 * z / H) ** 2) / 2                    # the page's picture surface
    HB, HT, HW = .1595, .1430, .1670                                       # housing: below, above and beside the middle of the glass
    tops = [x for i in range(13) for x in (-.84 + i * .135, -.84 + i * .135 + .060)]; sides = [x for i in range(7) for x in (-.62 + i * .19, -.62 + i * .19 + .085)]
    ol = lambda d, r, v: [(u, v, z) for u, z in outline(HW - d, -HB + d, HT - d, max(.003, r - d * .6), tops, sides)]
    k = .0070; front = .0230                                               # the front frame: soft outer edge, flat face, funnel into the glass
    rows = [ol(.0060, .013, -.0520), ol(.0016, .013, -.0520), ol(.0004, .013, -.0512), ol(0, .013, -.0496), ol(0, .013, -.020), ol(0, .013, front - k)]
    rows += [ol(k * (1 - math.cos(a)), .013, front - k + k * math.sin(a)) for a in (HP * i / 5 for i in range(1, 5))] + [ol(k, .013, front), ol(k + .0016, .013, front)]
    def mouth(gw, gz0, gz1, r, v, bow=0):                                   # the opening: bowed like the tube, its rim may follow the glass
        out = []
        for u, z in outline(gw, gz0, gz1, r, tops, sides):
            c = (gz0 + gz1) / 2; h = (gz1 - gz0) / 2; q = u * (1 + bow * (1 - ((z - c) / h) ** 2)); z = c + (z - c) * (1 + bow * (1 - (u / gw) ** 2)); out.append((q, v if v is not None else 0, z))
        return out
    OW, O0, O1 = .1475, -.1205, .1235                                      # where the face breaks into the funnel
    rows += [mouth(OW + .0016, O0 - .0016, O1 + .0016, .015, front)]
    rows += [mouth(OW - .0042 * math.sin(a), O0 + .0042 * math.sin(a), O1 - .0042 * math.sin(a), .0145, front - .0042 * (1 - math.cos(a))) for a in (.0, HP * .33, HP * .66, HP * .95)]
    gw, gh = W / 2 + .0012, H / 2 + .0012
    deep = [mouth(gw + d, -gh - d, gh + d, .021, None, .014) for d in (.0026, .0010, 0, -.0002)]
    rows += [[(u, surf(u, z) + a, z) for u, _, z in r] for r, a in zip(deep, (.0040, .0030, .0014, -.0040))]
    t(skin('monitor frame', rows, [shade], (False, False), sharp=50))
    # the tube: a domed glass a hair behind the page's picture
    ring_ = [(u, z) for u, _, z in mouth(gw + .003, -gh - .003, gh + .003, .024, None, .014)]; bm = bmesh.new(); mid = bm.verts.new(P(0, -.0015, 0)); last = None
    for j in range(1, 13):
        q = j / 12; r = [bm.verts.new(P(u * q, surf(u * q, z * q) - .0015, z * q)) for u, z in ring_]; n = len(r)
        for i in range(n): bm.faces.new((mid, r[i], r[(i + 1) % n]) if last is None else (last[i], r[i], r[(i + 1) % n], last[(i + 1) % n]))
        last = r
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.normal_update()
    if sum(f.normal.y for f in bm.faces) > 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    t(finish('monitor glass', bm, [tube_], 60))
    # the back half: a groove, then the taper with its air slots
    back = lambda v, w, b, h, r: [(u, v, z) for u, z in outline(w, -b, h, r, tops, sides)]
    rows = [back(-.0520, .1600, .1525, .1360, .016), back(-.0536, .1600, .1525, .1360, .016), back(-.0540, .1636, .1562, .1396, .017), back(-.0556, .1645, .1571, .1405, .017), back(-.076, .1640, .1560, .1400, .018), back(-.080, .1636, .1553, .1398, .018),
            back(-.120, .1540, .1410, .1350, .022), back(-.128, .1515, .1380, .1338, .023), back(-.168, .1395, .1235, .1278, .027), back(-.176, .1370, .1205, .1266, .028),
            back(-.232, .1190, .1010, .1150, .030), back(-.246, .1140, .0965, .1115, .030), back(-.2525, .1105, .0930, .1080, .029), back(-.2560, .1050, .0880, .1030, .027), back(-.2570, .0980, .0810, .0960, .024)]
    n0 = 6; tp = n0 + len(sides) + n0; lf = tp + len(tops) + n0             # first extra point of the top and of the left side
    slots = [(r, tp + 2 * i) for r in (5, 7, 9) for i in range(13)] + [(r, a + 2 * i) for r in (5, 7) for i in range(7) for a in (n0, lf)]
    t(skin('monitor back', rows, [shade, slot], slots=slots))
    for u in (-.128, .128): t(rod('monitor screw', (u, -.0570, -.1535), (u, -.0570, -.1590), .0036, steel, 14))
    # controls under the glass: two thumb wheels, the button and its light, a plain badge
    zc = -.1390
    def escutcheon(u, w, h):
        t(plate('escutcheon', (u - w / 2 - .0030, u - w / 2, u + w / 2, u + w / 2 + .0030), (zc - h / 2 - .0030, zc - h / 2, zc + h / 2, zc + h / 2 + .0030), [(1, 1)], front - .001, front + .0012, shade, .0006))
        t(box('escutcheon floor', u - w / 2 - .001, u + w / 2 + .001, front - .001, front + .0003, zc - h / 2 - .001, zc + h / 2 + .001, slot, bevel=0))
    for u in (.024, .058):
        escutcheon(u, .0200, .0072); t(place(gear('wheel', .0115, .0056, cream), Matrix.Translation(P(u, front - .0072, zc))))
    sun = lathe('sun', 0, 0, [(0, 0), (.0015, 0), (.0015, .0003), (0, .0003)], print_, 16); t(stand(sun, .024, front, zc + .0098))
    for i in range(8): t(place(box('ray', -.0003, .0003, .0022, .0033, 0, .0002, print_, bevel=0), Matrix.Translation(P(.024, front, zc + .0098)) @ Matrix.Rotation(HP, 4, 'X') @ Matrix.Rotation(i * math.pi / 4, 4, 'Z')))
    t(stand(lathe('half', 0, 0, [(.0017, 0), (.0025, 0), (.0025, .0003), (.0017, .0003)], print_, 20), .058, front, zc + .0098)); t(box('half', .058, .0600, front, front + .0002, zc + .0080, zc + .0116, print_, bevel=0))
    escutcheon(.1165, .0150, .0105); t(box('power button', .1165 - .0068, .1165 + .0068, front - .002, front + .0040, zc - .0046, zc + .0046, cream, bevel=.0013, seg=3))
    t(rod('led rim', (.0965, front - .001, zc), (.0965, front + .0010, zc), .0031, shade, 20)); t(lathe_v('power led', .0965, front + .0004, zc, .0021, .0014, led))
    t(box('badge', -.1370, -.0850, front - .001, front + .0011, zc - .0052, zc + .0052, M['alu'], bevel=.0006)); t(box('badge in', -.1360, -.0860, front, front + .0014, zc - .0042, zc + .0042, print_, bevel=.0003))
    t(stand(label('badge name', ['DINK DONK'], .046, .0056, silver, .0003), -.1110, front + .0015, zc))

    # ================================================ the swivel foot ================================================
    c = frame(CASE['x'], CASE['y'], CASE['z'], CASE['ry'], 0); f0 = FT + CH                 # the foot turns: lower tray with the case, upper with the monitor
    ax = Matrix.Rotation(GLASS['ry'], 4, 'Z')
    q = Vector((GLASS['x'], -GLASS['z'], 0)) + ax @ Vector((0, .118, 0)); base = Matrix.Translation((q.x, q.y, CASE['y'] + f0))
    def slab(name, hw, hd, prof, r, mt, mm):                                # lying slab: prof = (inset, z)
        o = skin(name, [[(u, v, z) for u, v in outline(hw - d, -hd + d, hd - d, max(.002, r - d))] for d, z in prof], [mt]); return near(place(o, mm))
    low = base @ Matrix.Rotation(-.29, 4, 'Z'); up = base @ ax
    slab('foot tray', .126, .104, ((.0015, 0), (0, .0012), (0, .0200), (.0007, .0217), (.0022, .0225), (.012, .0232), (.030, .0238)), .008, shade, low)
    near(place(rod('foot turntable', (0, 0, .020), (0, 0, .032), .088, slot, 48), base))
    top_ = GLASS['y'] - .1595 - CASE['y'] - f0                             # underside of the housing over the case
    slab('foot cradle', .136, .104, ((.034, .0265), (.0145, .0270), (.0120, .0280), (.0108, .0302), (.0010, top_ - .008), (0, top_ - .005), (0, top_ + .010)), .010, shade, up)
    near(place(box('foot latch', .072, .092, .1030, .1050, .0075, .0145, cream, bevel=.0010), low)); near(place(box('foot latch', .076, .088, .1040, .1056, .0098, .0120, slot, bevel=.0004), low))

    # ================================================ the case ================================================
    t = lambda o: near(place(o, c)); z0 = FT; zt = FT + CH
    for u in (-.165, .165):
        for v in (-.022, -CD + .03): t(lathe('foot', u, v, [(0, 0), (.0125, 0), (.0140, .0012), (.0128, FT + .002), (0, FT + .002)], rubber, 24))
    SK = .017                                                              # the plinth under the front, set back
    o = skin('plinth', [[(u, v, z) for u, v in outline(CW - .006 - d, -CD + .004, -.0075 - d, .004)] for d, z in ((.0012, z0), (0, z0 + .0012), (0, z0 + SK + .001))], [beige]); t(o)
    # the cover: folded sheet with a seam to the front
    cov = lambda d, v: [(u, v, z) for u, z in outline(CW - .0012 - d, z0 + SK, zt - .0010 - d, .0060)]
    rows = [cov(.004, -.0170), cov(.004, -.0185), cov(.0007, -.0185), cov(0, -.0193), cov(0, -.0800), cov(0, -CD + .001), cov(.001, -CD)]
    t(skin('cover', rows, [beige]))
    # the front, cut open for the air slots and the drive bay
    zA = [z0 + SK, z0 + .040, z0 + .1420, zt]; us = [-CW, -CW + .0195, -.0290, .0060, CW - .0110, CW]
    B0, B1 = z0 + SK + .0085, zt - .0105; zs = sorted({zA[0], B0, z0 + .0405, z0 + .1420, B1, zt}); hole = lambda a, b, i: [(i, j) for j in range(len(zs) - 1) if a - 1e-6 <= zs[j] and zs[j + 1] <= b + 1e-6]
    t(plate('case front', us, zs, hole(z0 + .0405, z0 + .1420, 1) + hole(B0, B1, 3), -.0170, 0, beige, .0026, 3))
    t(box('slots back', us[1] - .002, us[2] + .002, -.0168, -.0130, z0 + .038, z0 + .1445, slot, bevel=0))
    n = 11; pitch = (.1420 - .0405) / n                                    # ribs with a round nose, dark gaps between
    for i in range(n):
        a = z0 + .0405 + pitch * i; t(box('rib', us[1] - .001, us[2] + .001, -.0145, -.0004, a + (.0016 if i else -.001), a + pitch - (.0016 if i < n - 1 else -.001), beige, bevel=.0014, seg=2))
    # drive bay: the 3.5 inch drive in its wide cover above, a blank cover below
    b0, b1, G = us[3] + .0008, us[4] - .0008, .0008; ZM = z0 + .0850
    t(box('bay depth', us[3] - .001, us[4] + .001, -.0168, -.0125, B0 - .001, B1 + .001, slot, bevel=0))
    DU0, DU1, DZ0, DZ1 = b0 + .0400, b0 + .1420, ZM + .0135, ZM + .0420       # the drive
    t(plate('drive cover', (b0, DU0 - .0007, DU1 + .0007, b1), (ZM + G / 2, DZ0 - .0007, DZ1 + .0007, B1 - G), [(1, 1)], -.0120, .0008, beige, .0010))
    um = (DU0 + DU1) / 2; ZS = DZ0 + .0172                                   # the slot's height
    t(plate('drive face', (DU0, DU0 + .0050, um - .0240, um + .0240, DU1 - .0050, DU1), (DZ0, DZ0 + .0042, ZS - .0019, ZS + .0019, ZS + .0070, DZ1), [(1, 2), (2, 2), (3, 2), (2, 3), (2, 1)], -.0110, .0022, cream, .0007))
    t(box('drive throat', DU0 + .003, DU1 - .003, -.0110, -.0085, ZS - .0040, ZS + .0040, dark, bevel=0))
    for a, b, s0, s1 in ((ZS + .0006, ZS + .0080, .0010, -.0062), (DZ0 + .0036, ZS - .0010, -.0040, -.0062)):   # the finger notch: sloping floors above and below the slot
        bm = bmesh.new(); vs = [bm.verts.new(P(*p)) for p in ((um - .0245, s1 if a > ZS else s0, a), (um + .0245, s1 if a > ZS else s0, a), (um + .0245, s0 if a > ZS else s1, b), (um - .0245, s0 if a > ZS else s1, b))]; bm.faces.new(vs)
        bm.normal_update(); fc = list(bm.faces)[0]
        if fc.normal.y > 0: bmesh.ops.reverse_faces(bm, faces=[fc])
        t(finish('notch', bm, [cream]))
    t(plate('eject frame', (DU1 - .0200, DU1 - .0188, DU1 - .0072, DU1 - .0060), (DZ0 + .0030, DZ0 + .0042, DZ0 + .0100, DZ0 + .0112), [(1, 1)], .0010, .0027, cream, .0003)); t(box('eject', DU1 - .0183, DU1 - .0077, 0, .0046, DZ0 + .0047, DZ0 + .0095, cream, bevel=.0009, seg=3))
    t(box('drive led', DU0 + .0080, DU0 + .0125, .0010, .0028, DZ0 + .0060, DZ0 + .0082, plain('led off', (.030, .085, .022), .3, coat=.4), bevel=.0004))
    t(plate('blank cover', (b0, b1), (B0 + G, ZM - G / 2), [], -.0120, .0008, beige, .0010))
    for u in (b0 + .0045, b1 - .0045): t(box('blank grip', u - .0010, u + .0010, .0002, .0011, B0 + .018, ZM - .018, slot, bevel=.0002, seg=1))
    # lower left: badge, lights, power switch
    zl = z0 + .0292
    t(box('maker badge', -.1800, -.1215, -.001, .0012, zl - .0062, zl + .0062, M['alu'], bevel=.0007)); t(box('maker badge in', -.1790, -.1225, 0, .0015, zl - .0052, zl + .0052, print_, bevel=.0003)); t(stand(label('maker name', ['DINK DONK 486'], .0535, .0066, silver, .0003), -.15075, .0016, zl))
    t(lathe_v('case led', -.0900, -.0003, zl, .0021, .0016, led)); t(lathe_v('disk led', -.0800, -.0003, zl, .0021, .0016, plain('led amber off', (.16, .070, .012), .3, coat=.4)))
    for u in (-.0900, -.0800): t(stand(lathe('led ring', 0, 0, [(.0022, -.001), (.0033, -.001), (.0031, .0006), (.0022, .0006)], slot, 20), u, 0, zl))
    t(plate('switch frame', (-.0600, -.0580, -.0370, -.0350), (zl - .0072, zl - .0052, zl + .0052, zl + .0072), [(1, 1)], -.001, .0018, cream, .0006)); t(box('switch floor', -.0585, -.0365, -.001, .0003, zl - .0056, zl + .0056, slot, bevel=0))
    s = skin('switch', [[(u, v, z) for v, z in ((-.001, -.0048), (.0058, -.0048), (.0024, .0002), (.0020, .0048), (-.001, .0048))] for u in (-.0101, .0101)], [print_]); t(place(s, Matrix.Translation(P(-.0475, 0, zl))))
    t(box('switch mark', -.0520, -.0514, .0040, .0044, zl - .0030, zl - .0010, M['print'], bevel=0))

    # ================================================ the floppy ================================================
    A = .0900; Bf = .0940; T = .0033; m = c @ Matrix.Translation(P(.0930, .0375, .0004)) @ Matrix.Rotation(.05, 4, 'Z') @ Matrix.Rotation(-.330, 4, 'X')
    t = lambda o: near(place(o, m)); ha = A / 2                              # its front is v = 0, its foot z = 0
    pts = [(-ha + .0012, 0), (ha - .0012, 0), (ha, .0012), (ha, Bf - .0060), (ha - .0050, Bf), (-ha + .0012, Bf), (-ha, Bf - .0012), (-ha, .0012)]
    bm = bmesh.new(); rows = [[bm.verts.new(P(u, v, z)) for u, z in pts] for v in (-T, 0)]; bm.faces.new(rows[0]); bm.faces.new(rows[1])
    for i in range(len(pts)): j = (i + 1) % len(pts); bm.faces.new((rows[0][i], rows[0][j], rows[1][j], rows[1][i]))
    t(from_bm('floppy', bm, blue, bevel=.0005, seg=2))
    t(box('floppy label', -.0350, .0350, -.0005, .00025, .0060, .0555, paper, bevel=.0002, seg=1))
    for i in range(3): t(box('label line', -.0310, .0310, .0002, .00032, .0440 - i * .0115, .0443 - i * .0115, plain('label rule', (.33, .36, .46), .8), bevel=0))
    t(plate('floppy shutter', (-.0290, .0070, .0180, .0275), (Bf - .0320, Bf - .0275, Bf - .0060, Bf + .0004), [(1, 1)], -.0036, .0004, shutter, .0002, 1)); t(box('floppy window', .0065, .0185, -.0002, .0001, Bf - .0280, Bf - .0055, plain('floppy disk', (.030, .022, .017), .35), bevel=0))
    t(box('shutter fold', -.0290, .0275, -.0036, .0004, Bf - .0002, Bf + .0004, shutter, bevel=.0002, seg=1))
    for u in (-.0302, .0340): t(box('shutter rail', u - .0004, u + .0004, 0, .0002, Bf - .0320, Bf - .0010, dark, bevel=0))
    for u in (-ha + .0055, ha - .0055): t(box('write hole', u - .0021, u + .0021, 0, .00015, .0050, .0096, dark, bevel=0))
    for u in (-ha + .0052, ha - .0080): t(box('corner mark', u - .0010, u + .0010, 0, .00015, Bf - .0120, Bf - .0085, dark, bevel=0))

    # ================================================ the shelf ================================================
    th = .0225; kx = math.tan(-CASE['ry']); fz = lambda x: CASE['z'] + (x - CASE['x']) * kx + .0560    # its front runs along the case
    x0, x1 = 10.408, 10.935; pts = [(10.505, 15.101), (10.505, 15.243), (x0, 15.243)]
    def corner(p, a, b, r, n=6):
        p, a, b = Vector(p), Vector(a), Vector(b); s, e = p + (a - p).normalized() * r, p + (b - p).normalized() * r
        return [tuple(s * (1 - i / n) ** 2 + p * 2 * (i / n) * (1 - i / n) + e * (i / n) ** 2) for i in range(n + 1)]
    pts += corner((x0, fz(x0)), (x0, 15.243), (x1, fz(x1)), .055) + corner((x1, fz(x1)), (x0, fz(x0)), (x1, 15.101), .050) + [(x1, 15.101)]
    def board(name, y0, y1, d, mt, bevel):
        cx, cz = 10.70, 15.30; bm = bmesh.new(); s = lambda a, k: a + (d if a < k else -d) if d else a
        rows = [[bm.verts.new(P(s(x, cx), z if z < 15.2 else z - d, y)) for x, z in pts] for y in (y0, y1)]; bm.faces.new(rows[0]); bm.faces.new(rows[1]); n = len(pts)
        for i in range(n): bm.faces.new((rows[0][i], rows[0][(i + 1) % n], rows[1][(i + 1) % n], rows[1][i]))
        near(from_bm(name, bm, mt, bevel=bevel, seg=2, angle=30))
    board('shelf edge', SHELF - th, SHELF - .0016, 0, band, .0024); board('shelf top', SHELF - .0030, SHELF, .0010, laminate, .0008)
    for x in (10.690, 10.880):
        near(box('bracket', x - .011, x + .011, 15.1015, 15.1055, 4.880, SHELF - th, steel, bevel=.0010)); near(box('bracket', x - .011, x + .011, 15.1015, fz(x) - .050, SHELF - th - .0040, SHELF - th - .0002, steel, bevel=.0010))
        near(rod('bracket brace', (x, 15.106, 4.925), (x, fz(x) - .120, SHELF - th - .003), .0052, steel, 14))
        for y in (4.900, 5.030): near(screw(x, 15.1055, y, steel, .0048, 'v'))

    # ================================================ cables ================================================
    w = lambda name, pts, r, mt: near(tube(name, pts, r, mt, seg=8, res=7))
    w('monitor cable', [(10.700, 15.175, 5.470), (10.735, 15.135, 5.440), (10.800, 15.130, 5.300), (10.830, 15.135, 5.180), (10.800, 15.160, 5.150)], .0042, cable)
    near(rod('strain relief', (10.690, 15.186, 5.476), (10.712, 15.160, 5.460), .0070, cable, 16, r2=.0050))
    w('mains cable', [(10.840, 15.200, 5.150), (10.880, 15.155, 5.140), (10.915, 15.140, 5.1000), (10.946, 15.135, 5.0980), (10.950, 15.128, 5.020), (10.975, 15.112, 4.800), (11.010, 15.110, 4.560), (11.015, 15.118, 4.480)], .0040, print_)
    w('data cable', [(10.840, 15.230, 5.125), (10.880, 15.205, 5.1005), (10.915, 15.180, 5.1005), (10.944, 15.165, 5.0980), (10.946, 15.140, 5.000), (10.930, 15.112, 4.780), (10.940, 15.110, 4.300), (10.940, 15.112, 4.215)], .0033, cable)
    near(box('wall socket', 10.975, 11.055, 15.1015, 15.1300, 4.390, 4.500, cream, bevel=.0040, seg=3)); near(rod('plug', (11.015, 15.128, 4.445), (11.015, 15.152, 4.445), .0165, print_, 24)); near(rod('plug neck', (11.015, 15.140, 4.445), (11.015, 15.120, 4.490), .0065, print_, 14))
    return {'PC screen': dict(**GLASS, kind='crt', w=W, h=H, bulge=BULGE)}


def lathe_v(name, u, v, z, r, h, mat):
    """A small dome facing the viewer (a light)."""
    o = lathe(name, 0, 0, [(0, 0), (r, 0), (r, h * .45), (r * .72, h * .88), (0, h)], mat, 18); return stand(o, u, v, z)
