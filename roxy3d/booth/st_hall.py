"""The auditorium's missing side (owner, 31 Dec 2026: "so on free standing mode the user can walk in to the auditorium too"; plan in STAIRS.md).
The hall was modelled for one camera, so its right wall, back wall and ceiling were never built. They follow the hall's own left wall
(roxy3d build_cinema_draft8, build_cinema_moody02): cloth slats of 71 mm, oxblood dado with the stepped line, bars of warm light, wreaths,
garland, black surrounds. Atlas 'hall', nothing moves. Booth coordinates, P(x, z of the page, y); a wall's own ones are (s along it, h up, d into the hall)."""
import bpy, bmesh, math, random
from mathutils import Matrix, Vector
import kit
from parts import P, add, from_bm, box, rod, lathe, label, place, plain, glow, _nodes, _mix, _noise, _range, _math

RX, BZ, TOP, LX = 17.66, 14.93, 6.80, .16                  # right wall, back wall, ceiling, the hall's left wall
CLOTH = 6.71                                               # top of the slats, as on the left wall
SLAT = dict(pitch=.071, front=.0454, groove=.0256, bottom=.004, depth=.024, x0=14.86)
DOOR = (14.86, 15.76, 2.177, 4.10)                         # the secret door: open, its leaf is in st_stairs.py
WINDOW, PORT = (8.80, 10.42, 4.98, 6.62), (8.20, 8.70, 5.20, 5.72)
BACKLINE, FLOOR = 3.701, 2.177                             # the dado's line on the back wall, the platform
STEPS = [(0, 5.2, 1.851, .327), (5.2, 6.6, 2.395, .871), (6.6, 8.0, 2.613, 1.089), (8.0, 9.4, 2.830, 1.306), (9.4, 10.8, 3.048, 1.524), (10.8, 12.2, 3.266, 1.742), (12.2, 13.6, 3.484, 1.960), (13.6, BZ, 3.701, 2.177)]   # z from, to, line, floor
BARS = [(1.2, 5.307), (5.65, 5.402), (10.1, 5.797), (13.7, 5.988)]                       # the light bars, as on the left wall: z, y of the middle
BACKBARS = [(4.00, 5.95), (15.22, 5.95)]
CURTAINS = [(4.92, 6.68), (12.54, 14.30)]
AMBER = (1, .505, .125)
right = lambda s, h, d: P(RX - d, s, h)
back = lambda s, h, d: P(s, BZ - d, h)
R, B = (right, Vector((-1, 0, 0))), (back, Vector((0, 1, 0)))                             # (y of Blender = minus the page's z)
UP = Vector((0, 0, 1))
_M = {}


# ---------------------------------------------------------------- materials
def hall(name, color, rough=.92, vary=.22, streak=0, amb=(.17, .115, .09), k=1.0, red=0, sheen=0, deep=1.5, speck=0, scuff=0):
    """Matt hall surface: its colour, and the hall's faint general light (the same term as in the page's own hall shader), darker in the corners."""
    m, nt, b = _nodes(name)
    c = _mix(nt, _range(nt, _noise(nt, 5, 6), .35, .7), color, tuple(x * (1 - vary) for x in color))
    pos = nt.nodes.new('ShaderNodeNewGeometry').outputs['Position']
    if streak:                                             # from slat to slat, and dust that ran down
        mp = nt.nodes.new('ShaderNodeMapping'); nt.links.new(pos, mp.inputs[0]); mp.inputs['Scale'].default_value = (15, 15, .45)
        c = _mix(nt, _range(nt, _noise(nt, 1, 3, mp.outputs[0]), .36, .66, 0, streak), c, tuple(x * .42 for x in color))
    if scuff:                                              # shoulders, bags and brooms along the wall
        mp = nt.nodes.new('ShaderNodeMapping'); nt.links.new(pos, mp.inputs[0]); mp.inputs['Scale'].default_value = (1.3, 1.3, 17)
        q = _math(nt, 'MULTIPLY', _range(nt, _noise(nt, 1.6, 6, mp.outputs[0], .4), .60, .70), _range(nt, _noise(nt, 1.1, 3), .45, .62, 0, scuff)); c = _mix(nt, q, c, tuple(x * 1.9 + .012 for x in color))
        c = _mix(nt, _range(nt, _noise(nt, 1.7, 5), .55, .72, 0, scuff), c, tuple(x * .45 for x in color))
    if speck:                                              # needles: light and dark strokes
        n = _noise(nt, 75, 2, None, 2.2); c = _mix(nt, _range(nt, n, .50, .60, 0, speck), c, tuple(x * .16 for x in color)); c = _mix(nt, _range(nt, _noise(nt, 90, 2, None, 2.5), .60, .68, 0, speck * .8), c, tuple(min(1, x * 2.1) for x in color))
    nt.links.new(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = .15 if not sheen else sheen
    ao = nt.nodes.new('ShaderNodeAmbientOcclusion'); ao.samples = 8; ao.inputs['Distance'].default_value = .30
    mul = lambda a, q: (lambda n: ([nt.links.new(x, n.inputs[i]) if not isinstance(x, tuple) else setattr(n.inputs[i], 'default_value', x) for i, x in enumerate((a, q))], n.outputs[0])[1])(_vec(nt, 'MULTIPLY'))
    e = mul(c, tuple(x * k for x in amb))
    if red:                                                # the red of 150 seats on the lower wall
        s = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(pos, s.inputs[0]); f = _math(nt, 'MULTIPLY', _range(nt, s.outputs[2], 3.3, 4.25, 1, 0), red)
        g = _math(nt, 'ADD', s.outputs[1], 7.85); g = _math(nt, 'EXPONENT', _math(nt, 'MULTIPLY', _math(nt, 'MULTIPLY', g, g), -.075)); f = _math(nt, 'MULTIPLY', f, _math(nt, 'ADD', .20, _math(nt, 'MULTIPLY', g, .67)))
        q = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(_math(nt, 'MULTIPLY', f, .037), q.inputs[0]); [nt.links.new(_math(nt, 'MULTIPLY', f, .0038), q.inputs[i]) for i in (1, 2)]
        n = _vec(nt, 'ADD'); nt.links.new(e, n.inputs[0]); nt.links.new(q.outputs[0], n.inputs[1]); e = n.outputs[0]
    n = _vec(nt, 'SCALE'); nt.links.new(e, n.inputs[0]); nt.links.new(_math(nt, 'POWER', ao.outputs['AO'], deep), n.inputs['Scale'])
    nt.links.new(n.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1
    return m


def _vec(nt, op): n = nt.nodes.new('ShaderNodeVectorMath'); n.operation = op; return n


def mats():
    """The same materials however often it is called in one run (st_stairs.py dresses the secret door with slat, groove, dado, line)."""
    try: ok = bool(_M) and all(m.name for m in _M.values())
    except ReferenceError: ok = False
    if ok: return _M
    _M.clear()
    _M.update(
        slat=hall('hall slat', (.150, .078, .070), streak=.75, k=.75, red=1.6), groove=hall('hall slat groove', (.012, .006, .005), .95, k=.3),
        dado=hall('hall dado', (.165, .0400, .0400), .9, vary=.20, k=1.25, scuff=.5), seam=hall('hall dado seam', (.03, .004, .004), .9, k=.5), base=hall('hall base', (.012, .009, .009), .6, sheen=.4),
        line=hall('hall line', (.46, .20, .185), .5, vary=.2, k=4.6), black=hall('hall black', (.013, .011, .011), .7, sheen=.3), grille=hall('hall speaker cloth', (.020, .018, .018), 1),
        housing=hall('hall bar housing', (.0100, .0028, .0030), .6, sheen=.35), core=glow('hall bar glass', (1, .565, .235), 6.6), cap=hall('hall bar cap', (.20, .12, .055), .4, sheen=.5, k=1.5),
        velvet=hall('hall velvet', (.185, .0240, .0370), .95, vary=.25, k=1.0, deep=3.2), steel=hall('hall frame steel', (.048, .046, .047), .45, vary=.35, sheen=.5, k=1.7), bolt=hall('hall bolt', (.16, .15, .14), .4, sheen=.5, k=1.6),
        pine=hall('hall fir', (.080, .060, .0105), .85, vary=.62, k=2.0, speck=1), sprig=hall('hall fir tips', (.112, .090, .018), .85, vary=.62, k=2.1, speck=.6),
        ball=hall('hall red ball', (.42, .012, .008), .25, sheen=.6, k=2.2), gold=hall('hall gold ball', (.42, .160, .030), .28, sheen=.6, k=2.0), bulb=glow('hall garland bulb', (1, .56, .17), 8.5), bow=hall('hall bow', (.46, .0085, .0105), .6, vary=.25, k=1.9, sheen=.3),
        exit=glow('hall exit letters', (1, .20, .045), 2.3), paper=hall('hall poster paper', (.34, .29, .22), .7), field=hall('hall poster field', (.11, .012, .022), .7), stripe=hall('hall poster stripe', (.03, .075, .085), .7),
        void=hall('hall ceiling void', (.0035, .0030, .0030), 1, k=.6), baffle=hall('hall ceiling baffle', (.026, .019, .017), .9, k=.85), plate=hall('hall ceiling plate', (.020, .015, .014), .8, k=.9), ring=hall('hall lamp ring', (.10, .085, .07), .5, sheen=.4, k=1.8), lens=glow('hall downlight', (1, .74, .46), 3.2),
        vent=hall('hall vent', (.045, .040, .038), .55, sheen=.4, k=1.3))
    return _M


# ---------------------------------------------------------------- shapes
def sheet(name, polys, mat, to, smooth=False):
    """Loose faces that look toward `to` (a direction, or a function of the face's middle); to = (direction,): a strip turned over as a whole."""
    bm = bmesh.new(); mats_ = mat if isinstance(mat, (list, tuple)) else [mat]; seen = {}
    def v(p): k = tuple(round(x, 5) for x in p); seen.setdefault(k, None); seen[k] = seen[k] or bm.verts.new(p); return seen[k]
    for q in polys:
        i = 0
        if isinstance(q, tuple) and isinstance(q[1], int): q, i = q
        w = list(dict.fromkeys(v(p) for p in q))
        if len(w) < 3 or bm.faces.get(w): continue
        f = bm.faces.new(w); f.normal_update(); f.material_index = i; f.smooth = smooth
        if isinstance(to, tuple): continue
        if f.normal.dot(to(f.calc_center_median()) if callable(to) else to) < 0: f.normal_flip()
    if isinstance(to, tuple) and sum(f.normal.dot(to[0]) * f.calc_area() for f in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = add(name, me, None, smooth=smooth)
    for m in mats_: me.materials.append(m)
    o['atlas'] = 'hall'; return o


def fix(o): o['atlas'] = 'hall'; return o


def ribs(name, wall, rects, mat, groove, pitch=SLAT['pitch'], s0=0, w=SLAT['groove'], bottom=SLAT['bottom'], depth=SLAT['depth'], out=SLAT['depth']):
    """A slatted surface: fronts at `out`, V-shaped grooves `depth` deep at s0 + n * pitch. rects = (s from, s to, h from, h to)."""
    at, n = wall; q = []
    for a, b, lo, hi in rects:
        for i in range(math.floor((a - s0) / pitch) - 1, math.ceil((b - s0) / pitch) + 1):
            g = s0 + i * pitch; prof = [(g - bottom / 2, out - depth), (g + bottom / 2, out - depth), (g + w / 2, out), (g + pitch - w / 2, out), (g + pitch - bottom / 2, out - depth)]
            for k, ((u, d), (v, e)) in enumerate(zip(prof, prof[1:])):
                u2, v2 = max(u, a), min(v, b)
                if v2 - u2 < 1e-5: continue
                f = lambda x: d + (e - d) * (x - u) / (v - u); q.append(([at(u2, lo, f(u2)), at(v2, lo, f(v2)), at(v2, hi, f(v2)), at(u2, hi, f(u2))], 1 if k == 0 else 0))
    return sheet(name, q, [mat, groove], n)


def block(name, wall, s, h, d, mat, top=True, bottom=True, ends=True):
    """A box on the wall without its hidden back: s, h, d = (from, to)."""
    at, n = wall; e = [at(a, b, c) for c in d for b in h for a in s]; mid = sum(e, Vector()) / 8                       # index: s + 2 h + 4 d
    f = [(4, 5, 7, 6)] + ([(2, 3, 7, 6)] if top else []) + ([(0, 1, 5, 4)] if bottom else []) + ([(0, 2, 6, 4), (1, 3, 7, 5)] if ends else [])
    return sheet(name, [[e[i] for i in q] for q in f], mat, lambda c: c - mid)


def round_box(name, wall, s, h, d, mat, bevel=.006, seg=1): return fix(place(box(name, *s, -d[1], -d[0], *h, mat, bevel=bevel, seg=seg), Matrix.Translation(P(0, BZ, 0)) if wall is B else Matrix.Translation(P(RX, 0, 0)) @ Matrix.Rotation(-math.pi / 2, 4, 'Z')))   # (box: s along x, d toward -v)


# ---------------------------------------------------------------- walls
def right_wall(G):
    line = .024; j = SLAT['depth']; r, d = [], []
    for a, b, h, f in STEPS:
        r.append((a, b, h, CLOTH)); d.append((a, b, f - .05, h))
        block('hall rail', R, (a, b), (h - line / 2, h + line / 2), (j, j + .014), G['line'], ends=False)
        block('hall base', R, (a, b), (f - .05, f + .095), (j, j + .012), G['base'], bottom=False)
    ribs('hall slats, right', R, r, G['slat'], G['groove'])
    ribs('hall dado, right', R, d, G['dado'], G['seam'], pitch=1.4, s0=-.4, w=.014, bottom=.003, depth=.006)
    for (a, b, h, f), (a2, b2, h2, f2) in zip(STEPS, STEPS[1:]):
        block('hall rail', R, (a2 - line / 2, a2 + line / 2), (h - line / 2, h2 + line / 2), (j, j + .0145), G['line'])
    sheet('hall wall top', [[right(0, CLOTH, 0), right(BZ, CLOTH, 0), right(BZ, 6.96, 0), right(0, 6.96, 0)]], G['void'], R[1])


def back_wall(G):
    j = SLAT['depth']; x0, x1, w0, w1 = LX, RX, 8.10, 10.50; d0, d1, dlo, dhi = DOOR; c = CLOTH
    ribs('hall slats, back', B, [(x0, w0, BACKLINE, c), (w0, w1, BACKLINE, 4.90), (w0, w1, 6.70, c), (w1, d0, BACKLINE, c), (d0, d1, dhi, c), (d1, x1, BACKLINE, c)], G['slat'], G['groove'], s0=SLAT['x0'])
    ribs('hall dado, back', B, [(x0, d0, FLOOR - .05, BACKLINE), (d1, x1, FLOOR - .05, BACKLINE)], G['dado'], G['seam'], pitch=1.42, s0=d0, w=.014, bottom=.003, depth=.006)
    # behind the guests' portal, under the platform
    sheet('hall portal wall', [[back(a, l, .010), back(b, l, .010), back(b, h, .010), back(a, h, .010)] for a, b, l, h in ((LX, .46, 0, 1.95), (2.81, 3.20, 0, 1.95), (LX, 3.20, 1.95, FLOOR))], G['dado'], B[1])
    for a, b in ((x0, d0), (d1, x1)):
        block('hall rail', B, (a, b), (BACKLINE - .012, BACKLINE + .012), (j, j + .014), G['line']); block('hall base', B, (a, b), (FLOOR - .05, FLOOR + .095), (j, j + .012), G['base'], bottom=False)
    sheet('hall wall top', [[back(x0, c, 0), back(x1, c, 0), back(x1, 6.96, 0), back(x0, 6.96, 0)]], G['void'], B[1])


def window(G):
    """Dark steel round the desk window and the port: one welded frame, its plate carries the port, with a fire shutter in its guides."""
    a, b, c, d = WINDOW; p, q, r, s = PORT; X0, X1, Y0, Y1 = 8.07, 10.53, 4.87, 6.735; j = SLAT['depth']; F = (0, .046); S = G['steel']
    for u, v, lo, hi in ((b, X1, Y0, Y1), (X0, b, Y0, c), (X0, b, d, Y1), (a - .055, a, c, d)): round_box('hall window frame', B, (u, v), (lo, hi), F, S, .005)
    for u, v, lo, hi in ((X0, p, c, d), (q, a - .055, c, d), (p, q, c, r), (p, q, s, d)): sheet('hall port plate', [[back(u, lo, .034), back(v, lo, .034), back(v, hi, .034), back(u, hi, .034)]], S, B[1])
    for u, v, lo, hi in ((p - .030, p, r - .030, s + .030), (q, q + .030, r - .030, s + .030), (p, q, r - .030, r), (p, q, s, s + .030)): round_box('hall port ring', B, (u, v), (lo, hi), (.0, .054), S, .004)
    # linings: from the frame's face back to the booth's own frame
    for u, v, lo, hi in ((a, b, c, d), (p, q, r, s)):
        sheet('hall reveal', [[back(u, lo, .04), back(u, hi, .04), back(u, hi, -.05), back(u, lo, -.05)], [back(v, lo, .04), back(v, hi, .04), back(v, hi, -.05), back(v, lo, -.05)], [back(u, hi, .04), back(v, hi, .04), back(v, hi, -.05), back(u, hi, -.05)], [back(u, lo, .04), back(v, lo, .04), back(v, lo, -.05), back(u, lo, -.05)]], G['black'], lambda f, m=back((u + v) / 2, (lo + hi) / 2, 0): m - f)
    round_box('hall window sill', B, (a - .10, b + .10), (c - .050, c - .012), (.03, .105), S, .006)
    for x in (p - .044, q + .044): round_box('hall shutter guide', B, (x - .010, x + .010), (r - .03, d - .02), (.034, .056), G['bolt'], .003)
    round_box('hall shutter', B, (p - .040, q + .040), (s + .075, s + .62), (.036, .046), G['black'], .002); round_box('hall shutter lip', B, (p - .02, q + .02), (s + .075, s + .092), (.046, .064), S, .003)
    for y in (s + .24, s + .43): round_box('hall shutter rib', B, (p - .02, q + .02), (y - .011, y + .011), (.046, .054), S, .003)
    n = 11; bolts = []
    for i in range(n):
        x = X0 + .05 + i * (X1 - X0 - .10) / (n - 1)
        for y in (Y0 + .032, Y1 - .034): bolts += ball(back(x, y, .046), .011, None, B[1], 6, 2)
    for y in (5.30, 5.68, 6.06, 6.44):
        for x in (X1 - .050, a - .028): bolts += ball(back(x, y, .046), .011, None, B[1], 6, 2)
    sheet('hall bolts', bolts, G['bolt'], B[1], True)


def curtain(G, a, b, seed):
    rnd = random.Random(seed); folds = 11; k = folds * 6; hs = [2.25, 2.42, 3.3, 4.3, 5.3, 6.1, 6.50]; ph = [rnd.uniform(-.5, .5) for _ in range(folds + 1)]; de = [rnd.uniform(.75, 1.15) for _ in range(folds + 1)]
    rows = []
    for i, h in enumerate(hs):
        t = (h - hs[0]) / (hs[-1] - hs[0]); row = []
        for j in range(k + 1):
            u = j / k; f = u * folds; n = int(min(f, folds - 1)); g = f - n; amp = (de[n] * (1 - g) + de[n + 1] * g) * (.062 - .020 * t)
            d = .098 + amp * math.cos(2 * math.pi * f) * (1 - .25 * abs(math.sin(math.pi * f * .5))) + .012 * (1 - t) * math.sin(7 * u + seed)
            s = a + (b - a) * u + (1 - t) * .016 * (ph[n] * (1 - g) + ph[n + 1] * g) + (.014 * math.sin(4 * math.pi * f))
            row.append(back(s, h + (.010 * math.cos(2 * math.pi * f) if i == 0 else 0), d))
        rows.append(row)
    sheet('hall curtain', [[p, q, r, s] for u, v in zip(rows, rows[1:]) for p, q, r, s in zip(u, u[1:], v[1:], v)], G['velvet'], B[1], smooth=True)
    sheet('hall curtain edge', [[rows[i][e], rows[i + 1][e], back(x, hs[i + 1], .02), back(x, hs[i], .02)] for e, x in ((0, a), (k, b)) for i in range(len(hs) - 1)], G['velvet'], lambda c, m=(a + b) / 2: Vector((1 if c.x > m else -1, 0, 0)))
    round_box('hall curtain track', B, (a - .06, b + .06), (6.485, 6.575), (.02, .175), G['black'], .006)


def fittings(G):
    j = SLAT['depth']
    for w, rows in ((R, BARS), (B, BACKBARS)):
        for s, h in rows:
            round_box('hall bar housing', w, (s - .090, s + .090), (h - .53, h + .53), (j - .01, .105), G['housing'], .012, 1); block('hall bar glass', w, (s - .034, s + .034), (h - .45, h + .45), (.100, .148), G['core'])
            for e in (-1, 1): round_box('hall bar cap', w, (s - .042, s + .042), tuple(sorted((h + e * .45, h + e * .478))), (.10, .154), G['cap'], .004)
    for w, rows in ((R, [(3.0, 5.51), (7.05, 5.76), (11.25, 6.12)]), (B, [(2.45, 5.90), (16.77, 5.90)])):         # surrounds, hanging a little forward on their brackets
        for s, h in rows:
            block('hall speaker bracket', w, (s - .05, s + .05), (h - .06, h + .06), (j, .075), G['black']); block('hall speaker arm', w, (s - .018, s + .018), (h + .13, h + .17), (j, .15), G['bolt'])
            at, n = w; tilt = lambda x, y, z: at(s + x, h + y - .10 * (z - .06), z + .055 + (y + .205) * .16)
            B8 = [tilt(x, y, z) for z in (0, .20) for y in (-.205, .205) for x in (-.165, .165)]; mid = sum(B8, Vector()) / 8
            sheet('hall speaker', [[B8[i] for i in q] for q in ((2, 3, 7, 6), (0, 1, 5, 4), (0, 2, 6, 4), (1, 3, 7, 5))], G['black'], lambda c, m=mid: c - m)
            rim, inn = [tilt(x, y, .20) for x, y in ((-.165, -.205), (.165, -.205), (.165, .205), (-.165, .205))], [tilt(x, y, .20) for x, y in ((-.143, -.183), (.143, -.183), (.143, .183), (-.143, .183))]; low = [tilt(x, y, .188) for x, y in ((-.143, -.183), (.143, -.183), (.143, .183), (-.143, .183))]
            sheet('hall speaker rim', [[rim[i], rim[(i + 1) % 4], inn[(i + 1) % 4], inn[i]] for i in range(4)], G['black'], n); sheet('hall speaker rim', [[inn[i], inn[(i + 1) % 4], low[(i + 1) % 4], low[i]] for i in range(4)], G['black'], lambda c, m=mid: m - c); sheet('hall speaker cloth', [low], G['grille'], n)
            sheet('hall speaker badge', [[tilt(x, y, .1895) for x, y in ((-.035, -.172), (.035, -.172), (.035, -.158), (-.035, -.158))]], G['cap'], n)
    for s, h in ((2.05, 4.55), (6.75, 4.72), (9.55, 4.95)):                                 # small framed pictures, as on the left wall
        block('hall picture frame', R, (s - .22, s + .22), (h - .27, h + .27), (j, .060), G['black']); block('hall picture paper', R, (s - .19, s + .19), (h - .24, h + .24), (.050, .0615), G['paper']); block('hall picture field', R, (s - .155, s + .155), (h - .135, h + .20), (.055, .0625), G['field'])
        at, n = R; sheet('hall picture stripe', [[at(s - .14, h - .10, .0632), at(s - .08, h - .125, .0632), at(s + .14, h + .15, .0632), at(s + .09, h + .185, .0632)]], G['stripe'], n)
        sheet('hall picture lines', [[at(s - q, h - y, .0625), at(s + q, h - y, .0625), at(s + q, h - y - .012, .0625), at(s - q, h - y - .012, .0625)] for q, y in ((.12, .160), (.08, .185), (.10, .208))], G['field'], n)
    x, y = 1.63, 5.02                                                                       # EXIT over the guests' way out (no arrow: it lies hidden below the platform; Astra 175)
    round_box('hall exit sign', B, (x - .27, x + .27), (y - .125, y + .125), (j, .135), G['black'], .008)
    turn = Matrix.Translation(P(x, BZ - .1355, y)) @ Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X')
    fix(place(label('hall exit letters', ['EXIT'], .43, .165, G['exit'], .003, 'C:/Windows/Fonts/arialbd.ttf', 1), turn @ Matrix.Translation(P(0, 0, 0))))


# ---------------------------------------------------------------- Christmas
def bow(G, wall, s, h, d, k=1.0, tails=(.42, .36)):
    at, n = wall; q = []
    for e in (-1, 1):                                                                       # a loop: a band that goes out, turns and comes back
        c = [(0, 0, 0), (.10, .055, .035), (.21, .115, .030), (.275, .105, 0), (.215, .045, -.035), (.10, .005, -.030), (0, 0, -.01)]
        for (x, y, z), (x2, y2, z2) in zip(c, c[1:]):
            w, w2 = (.030 + .065 * min(1, x / .21)), (.030 + .065 * min(1, x2 / .21)); q.append([at(s + e * x * k, h + (y + a * b) * k, d + z * k) for x, y, z, a, b in ((x, y, z, -1, w), (x2, y2, z2, -1, w2), (x2, y2, z2, 1, w2), (x, y, z, 1, w))])
        L = tails[0 if e < 0 else 1]; t = [(.01, 0, .02, .030), (.055, -L * .35, .045, .045), (.10, -L * .72, .020, .052), (.135, -L, .030, .058)]
        for (x, y, z, w), (x2, y2, z2, w2) in zip(t, t[1:]): q.append([at(s + e * (x - w) * k, h + y * k, d + z * k), at(s + e * (x + w) * k, h + y * k, d + z * k), at(s + e * (x2 + w2) * k, h + (y2 + (.02 if y2 == -L else 0)) * k, d + z2 * k), at(s + e * (x2 - w2) * k, h + (y2 - (.03 if y2 == -L else 0)) * k, d + z2 * k)])
    sheet('hall bow', q, G['bow'], n); round_box('hall bow knot', wall, (s - .040 * k, s + .040 * k), (h - .045 * k, h + .045 * k), (d - .02, d + .062 * k), G['bow'], .012, 1)


def ball(p, r, mat, n, seg=9, rings=2):
    """Half a sphere, open toward the wall."""
    a = Vector((0, 0, 1)); b = n.cross(a); q = []
    pt = lambda i, j: p + n * r * math.sin(math.pi / 2 * i / rings) + (a * math.sin(2 * math.pi * j / seg) + b * math.cos(2 * math.pi * j / seg)) * r * math.cos(math.pi / 2 * i / rings)
    for i in range(rings):
        for j in range(seg): q.append([pt(i, j), pt(i, j + 1)] + ([pt(i + 1, j + 1), pt(i + 1, j)] if i < rings - 1 else [p + n * r]))
    return q


def fir(G, name, wall, path, r, seed, closed=False, d0=.135, per=3.0, lamps=5.5):
    """A thick garland along path [(s, h)]: a bristly coat, tips that stick out, balls and warm lamps."""
    at, n = wall; rnd = random.Random(seed); pts = [Vector((*p, 0)) for p in path]; L = [0]
    if closed: pts.append(pts[0])
    for a, b in zip(pts, pts[1:]): L.append(L[-1] + (b - a).length)
    def on(t):
        t = t % L[-1] if closed else max(0, min(L[-1], t)); i = next((i for i in range(len(L) - 1) if t <= L[i + 1] + 1e-9), len(L) - 2); k = (t - L[i]) / max(1e-9, L[i + 1] - L[i]); a, b = pts[i], pts[i + 1]; return a.lerp(b, k), (b - a).normalized()
    m = max(6, round(L[-1] / .062)); m += m % 2; ang = [math.radians(-28 + 236 * i / 7) for i in range(8)]; rows = []
    for i in range(m if closed else m + 1):
        c, t = on(L[-1] * i / m); w = Vector((-t.y, t.x, 0)); e = 1 if closed else min(1, .35 + min(i, m - i) / 3); out = i % 2; row = []
        for q, a in enumerate(ang):
            k = r * e * ((1.17 if out else .80) + rnd.uniform(-.13, .13)) * (1.05 if (q + i // 2) % 2 else .92); z = d0 + .78 * k * math.sin(a); o = c + w * k * math.cos(a) + t * (rnd.uniform(-.02, .02) + (.022 if out else 0)); row.append(at(o.x, o.y, max(.027, z)))
        rows.append(row)
    if closed: rows.append(rows[0])
    sheet(name, [[a, b, c, d] for u, v in zip(rows, rows[1:]) for a, b, c, d in zip(u, u[1:], v[1:], v)], G['pine'], (n,))
    q = []
    for i in range(round(L[-1] * 44)):                                                      # tips
        c, t = on(rnd.random() * L[-1]); a = math.radians(rnd.uniform(-8, 188)); w = Vector((-t.y, t.x, 0)); sd = rnd.choice((-1, 1)); o = c + w * r * .92 * math.cos(a); z = d0 + .80 * r * math.sin(a); g = (w * math.cos(a) + t * sd * rnd.uniform(.5, 1.1)).normalized(); ln = rnd.uniform(.06, .135); wd = Vector((-g.y, g.x, 0)) * rnd.uniform(.007, .013)
        tip = o + g * ln; q.append([at(o.x - wd.x, o.y - wd.y, z), at(o.x + wd.x, o.y + wd.y, z), at(tip.x, tip.y, z + rnd.uniform(.01, .05))])
    sheet('hall fir tips', q, G['sprig'], n)
    red, gold, lamp = [], [], []
    for i in range(round(L[-1] * per)):
        c, t = on((i + rnd.uniform(.2, .8)) / per); a = math.radians(rnd.choice((rnd.uniform(35, 145), rnd.uniform(5, 175)))); w = Vector((-t.y, t.x, 0)); o = c + w * r * .92 * math.cos(a); (red if rnd.random() < .6 else gold).extend(ball(at(o.x, o.y, d0 + .74 * r * math.sin(a) + .004), rnd.uniform(.040, .056), None, n))
    for i in range(round(L[-1] * lamps)):
        c, t = on((i + rnd.uniform(.1, .9)) / lamps); a = math.radians(rnd.uniform(8, 172)); w = Vector((-t.y, t.x, 0)); o = c + w * r * 1.02 * math.cos(a); lamp += ball(at(o.x, o.y, d0 + .84 * r * math.sin(a) + .012), .0165, None, n, 5, 1)
    f = lambda c: n
    if red: sheet('hall red ball', red, G['ball'], n, True)
    if gold: sheet('hall gold ball', gold, G['gold'], n, True)
    sheet('hall garland bulb', lamp, G['bulb'], n)


def swags(*q):
    """Points hung between nails: (s, h) and, between two of them, how deep it sags."""
    out = []
    for (a, h, sag), (b, h2, _) in zip(q, q[1:]):
        for i in range(12): t = i / 12; out.append((a + (b - a) * t, h + (h2 - h) * t - sag * (1 - abs(2 * t - 1) ** 2.2)))
    return out + [(q[-1][0], q[-1][1])]


def christmas(G):
    # the right wall: the left wall's garland, mirrored: its nails at z 2.4, 5.9, 10.3 and 14.1
    fir(G, 'hall garland', R, swags((.24, 4.02, .46), (2.40, 4.02, 1.16), (5.90, 4.62, 1.36), (10.30, 4.80, 1.34), (14.10, 5.08, .30), (14.86, 4.60, 0)), .200, 1)
    for s, h in ((2.40, 4.10), (5.90, 4.70), (10.30, 4.88), (14.10, 5.16)): bow(G, R, s, h, .235)
    for s, h, k in ((3.95, 4.98, 1), (8.05, 5.17, 2), (12.10, 5.36, 3)):
        fir(G, 'hall wreath', R, [(s + .56 * math.cos(2 * math.pi * i / 40), h + .56 * math.sin(2 * math.pi * i / 40)) for i in range(40)], .150, 10 + k, True, .115, 4.2, 7.5); bow(G, R, s, h - .55, .225, 1.12, (.50, .43))
    # the back wall: from the left wall's garland, which ends in this corner, to the curtains; under the window; and round to the right wall
    fir(G, 'hall garland', B, swags((.40, 4.42, .62), (4.66, 5.02, .02), (4.72, 4.22, 0)), .180, 4); fir(G, 'hall garland', B, swags((17.42, 4.56, .30), (14.58, 5.02, .02), (14.52, 4.22, 0)), .180, 5)
    fir(G, 'hall garland', B, swags((6.92, 3.98, 0), (6.96, 4.56, .46), (9.61, 4.56, .46), (12.26, 4.56, 0), (12.30, 3.98, 0)), .165, 6)
    for s, h in ((4.66, 5.10), (14.56, 5.10), (6.96, 4.62), (9.61, 4.62), (12.26, 4.62)): bow(G, B, s, h, .22, .92)


# ---------------------------------------------------------------- ceiling
def ceiling(G):
    dn = Vector((0, 0, -1)); hi = 6.93; w = .035; q, v = [], [[P(LX, 0, hi), P(RX, 0, hi), P(RX, BZ, hi), P(LX, BZ, hi)]]
    n = 50; lamps = [(2.05 + 2.62 * i + .16, 2.4 + 2.7 * k) for i in range(6) for k in range(5)]; vents = [(5.98, 6.45), (11.22, 11.85)]
    step = BZ / n
    for i in range(1, n):                                                                   # black boards across the hall, hung on edge
        z = i * step; q += [[P(LX, z - w, TOP), P(RX, z - w, TOP), P(RX, z + w, TOP), P(LX, z + w, TOP)]] + [[P(LX, z + e * w, TOP), P(RX, z + e * w, TOP), P(RX, z + e * w, hi), P(LX, z + e * w, hi)] for e in (-1, 1)]
    mids = [i * step for i in range(1, n)]
    def side(c):
        if abs(c.z - TOP) < 1e-4: return dn
        z = -c.y; m = min(mids, key=lambda x: abs(x - z)); return Vector((0, -(z - m), 0))
    sheet('hall ceiling boards', q, G['baffle'], side); sheet('hall ceiling void', v, G['void'], dn)
    sheet('hall wall top', [[P(LX, 0, 6.72), P(LX, BZ, 6.72), P(LX, BZ, hi), P(LX, 0, hi)]], G['void'], Vector((1, 0, 0))); sheet('hall wall top', [[P(LX, 0, 6.72), P(RX, 0, 6.72), P(RX, 0, hi), P(LX, 0, hi)]], G['void'], Vector((0, -1, 0)))      # over the left and the front wall
    for x in [LX + 2.5 * i for i in range(1, 7)]: block_down('hall ceiling runner', x - .03, x + .03, .0, BZ, TOP - .012, TOP + .02, G['plate'])
    def ringpts(x, z, r, y, k=14): return [P(x + r * math.cos(2 * math.pi * i / k), z + r * math.sin(2 * math.pi * i / k), y) for i in range(k)]
    for x, z in lamps:                                                                      # downlights in square plates
        block_down('hall lamp plate', x - .15, x + .15, z - .15, z + .15, TOP - .016, TOP + .01, G['plate'])
        a, b, c = ringpts(x, z, .088, TOP - .040), ringpts(x, z, .064, TOP - .040), ringpts(x, z, .050, TOP - .020); e = ringpts(x, z, .090, TOP - .015); m = P(x, z, TOP - .05)
        sheet('hall lamp ring', [[a[i - 1], a[i], b[i], b[i - 1]] for i in range(14)], G['ring'], dn); sheet('hall lamp rim', [[e[i - 1], e[i], a[i], a[i - 1]] for i in range(14)], G['ring'], lambda f, m=m: f - m); sheet('hall lamp cone', [[b[i - 1], b[i], c[i], c[i - 1]] for i in range(14)], G['ring'], lambda f, m=m: m - f); sheet('hall lamp lens', [c], G['lens'], dn)
    for x, z in vents:                                                                      # supply air: a frame with seven blades
        X, Z = .62, .31; y = TOP - .02
        for a, b, c, d in ((x - X, x + X, z - Z, z - Z + .05), (x - X, x + X, z + Z - .05, z + Z), (x - X, x - X + .05, z - Z + .05, z + Z - .05), (x + X - .05, x + X, z - Z + .05, z + Z - .05)): block_down('hall vent frame', a, b, c, d, y, TOP + .02, G['vent'])
        sheet('hall vent dark', [[P(x - X, z - Z, TOP + .03), P(x + X, z - Z, TOP + .03), P(x + X, z + Z, TOP + .03), P(x - X, z + Z, TOP + .03)]], G['void'], dn)
        sheet('hall vent blades', [[P(x - X + .05, zz, y + .004), P(x + X - .05, zz, y + .004), P(x + X - .05, zz + .042, y + .034), P(x - X + .05, zz + .042, y + .034)] for zz in [z - Z + .062 + .062 * i for i in range(8)]], G['vent'], dn)
    for x, z in ((3.6, 3.9), (14.1, 3.9), (3.6, 9.3), (14.1, 9.3)):               # sprinklers
        fix(place(lathe('hall sprinkler', 0, 0, [(.034, 0), (.034, .006), (.012, .012), (.010, .034), (.022, .036), (.022, .040), (0, .040)], G['ring'], 8), Matrix.Translation(P(x, z, TOP - .0)) @ Matrix.Rotation(math.pi, 4, 'X')))
    # the cornice over the right wall, as over the left one, with its three small lamps
    block_down('hall cornice', RX - .25, RX - .025, .25, BZ - .02, 6.70, 6.79, G['plate'], (-1, 0));
    for z in (5.4, 10.7, 14.3): c = ringpts(RX - .14, z, .040, 6.692); sheet('hall lamp lens', [c], G['lens'], dn); a, b = ringpts(RX - .14, z, .062, 6.690), ringpts(RX - .14, z, .040, 6.688); sheet('hall lamp ring', [[a[i - 1], a[i], b[i], b[i - 1]] for i in range(14)], G['ring'], dn)


def block_down(name, x0, x1, z0, z1, y0, y1, mat, sides=None):
    """A board under the ceiling: its underside and its edges."""
    e = [P(x, z, y) for y in (y0, y1) for z in (z0, z1) for x in (x0, x1)]; m = sum(e, Vector()) / 8
    f = [(0, 1, 3, 2), (0, 2, 6, 4), (1, 3, 7, 5), (0, 1, 5, 4), (2, 3, 7, 6)]
    if sides: f = f[:2]
    return sheet(name, [[e[i] for i in q] for q in f], mat, lambda c: c - m)


def build(M):
    G = mats(); right_wall(G); back_wall(G); window(G); fittings(G); christmas(G); ceiling(G)
    for i, (a, b) in enumerate(CURTAINS): curtain(G, a, b, 3 + i)
    return {}


# ---------------------------------------------------------------- light
def lights():
    """The bars' light on the slats, two soft pools on the curtains. All of it looks at these walls, away from the booth's window."""
    def area(name, at, to, size, watt, color, spread=150):
        l = bpy.data.lights.new(name, 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = size; l.energy = watt; l.color = color; l.spread = math.radians(spread)
        o = bpy.data.objects.new(name, l); kit.COL.objects.link(o); o.location = at; o.rotation_euler = (to - at).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; o.visible_glossy = False
    for w, rows in ((right, BARS), (back, BACKBARS)):
        for s, h in rows: area('hall bar', w(s, h + .04, .62), w(s, h + .04, 0), (.22, .95), BAR_WATT * (1 if w is right else .72), AMBER)
    for a, b in CURTAINS: area('hall curtain pool', P((a + b) / 2 + .5, BZ - .50, 6.62), P((a + b) / 2 - .1, BZ - .05, 4.9), (.5, .12), 7, (1, .66, .42), 130)


BAR_WATT = 84
