"""Station "dressing": what makes the window wall right of the desk lived in. Nothing here works. After the Williamsburg Theatre
(W-lgreels.jpg: powder-blue rectifier with combs of slots, big dark reels leaning beside it; W-ibooth2.jpg: film poster, tapered bin
with a popcorn box), Lincoln Square (SLSquare14.JPG: cork board in an aluminium frame, lamp over it) and UA MacArthur (macarthur8/9.jpg:
headphones on a hook, papers). Four groups: reels and rectifier under the board; poster and jacket over the stairs to the auditorium
(31 Dec 2026: the fridge moved to the back wall between box office link and house manager, the bin next to the door, the ladder to the foot of the stairs). Own metres: u to the right as the viewer sees it (0 = page x 12.60), v out of the wall, z up from the floor."""
import bpy, bmesh, math, random
from mathutils import Matrix, Vector, noise
import parts as p
from parts import P, box, rod, lathe, from_bm, add, place, frame, paint, metal, plain, glow
from parts90 import Kit90
import st_cues
from st_cues import moved, T, S_, RX, RY, RZ, UP, H, circle, slot, sharp, plate, extrude, quads, rect, torn, cord, ring_, reel, lathe_u, lathe_v, sheet, typed, HAND, TYPE
import kit

F, XM, ZW = 4.2, 12.60, 15.1
IMPACT, BLACK, SERIF = 'C:/Windows/Fonts/impact.ttf', 'C:/Windows/Fonts/ariblk.ttf', 'C:/Windows/Fonts/georgiab.ttf'
STAIRS = [(-.2, .45, 1.66), (.30, .45, 1.55), (.75, .45, 1.10), (1.15, .45, .75), (1.50, .45, .45), (.75, .68, 1.10), (1.15, .30, .75)]   # eyes on the way down
LAMP = (-.215, .262, 2.045)                                              # the clip lamp's bulb
sin, cos, pi = math.sin, math.cos, math.pi


# ---------------------------------------------------------------- materials
def fade(name, stops, z0, z1, cloud=.0, rough=.42, scale=9):
    """A printed picture's colour running upward from z0 to z1 (metres over the floor), like an airbrush; cloud = how much it billows."""
    m, nt, b = p._nodes(name); s = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(nt.nodes.new('ShaderNodeNewGeometry').outputs['Position'], s.inputs[0])
    t = p._math(nt, 'DIVIDE', p._math(nt, 'SUBTRACT', s.outputs[2], F + z0), z1 - z0)
    if cloud: t = p._math(nt, 'ADD', t, p._math(nt, 'MULTIPLY', p._math(nt, 'SUBTRACT', p._noise(nt, scale, 6, None, .9), .5), cloud))
    r = nt.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    while len(e) < len(stops): e.new(.5)
    for q, (at, c) in zip(e, stops): q.position = at; q.color = (*c, 1)
    nt.links.new(t, r.inputs[0]); nt.links.new(r.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = .3; return m


def cork(name):
    m, nt, b = p._nodes(name); a, k = p._noise(nt, 190, 3, rough=.7), p._noise(nt, 420, 2)
    col = p._mix(nt, p._range(nt, a, .36, .62), (.250, .135, .058), (.420, .260, .125)); col = p._mix(nt, p._range(nt, k, .60, .68, 0, .8), col, (.105, .050, .022)); col = p._mix(nt, p._range(nt, p._noise(nt, 4, 4), .45, .75, 0, .35), col, (.30, .20, .11))
    nt.links.new(col, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .95; b.inputs['Specular IOR Level'].default_value = .1; p._bump(nt, b, a, .5, .0012); return m


def fabric(name, color, rough=.95, weave=.5, scale=620, coat=0):
    m, nt, b = p._nodes(name); w = p._noise(nt, scale, 2, rough=.8); col = p._mix(nt, p._range(nt, w, .38, .62), tuple(c * .62 for c in color), color)
    col = p._mix(nt, p._range(nt, p._noise(nt, 7, 5), .45, .75, 0, .35), col, tuple(min(1, c * 1.45 + .004) for c in color))
    nt.links.new(col, b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = .2; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .4; p._bump(nt, b, w, weave, .0009); return m


def leather(name, color):
    m, nt, b = p._nodes(name); c = p._noise(nt, 16, 5, None, .5, .5); f = p._noise(nt, 300, 2)
    col = p._mix(nt, p._range(nt, c, .40, .66, 0, .45), color, tuple(k * .72 for k in color)); col = p._mix(nt, p._range(nt, p._noise(nt, 5, 4), .45, .72, 0, .5), col, tuple(min(1, k * 1.22) for k in color))
    nt.links.new(col, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .60; b.inputs['Specular IOR Level'].default_value = .35; h = p._math(nt, 'ADD', p._math(nt, 'MULTIPLY', c, 1.6), p._math(nt, 'MULTIPLY', f, .25)); p._bump(nt, b, h, .22, .0030); return m


def painted(name, base, hot, sun=(12.60 + .490, F + 1.555), r0=.10, r1=.60, k=.9, scales=0, streak=0):
    """Part of the poster's painting: a colour that warms toward the low sun, with brush texture."""
    m, nt, b = p._nodes(name); s = nt.nodes.new('ShaderNodeSeparateXYZ'); g = nt.nodes.new('ShaderNodeNewGeometry').outputs['Position']; nt.links.new(g, s.inputs[0]); M_ = lambda op, a, b=0: p._math(nt, op, a, b)
    dx, dz = M_('SUBTRACT', s.outputs[0], sun[0]), M_('SUBTRACT', s.outputs[2], sun[1]); d = M_('SQRT', M_('ADD', M_('MULTIPLY', dx, dx), M_('MULTIPLY', M_('MULTIPLY', dz, dz), 1.5)))
    mp = nt.nodes.new('ShaderNodeMapping'); nt.links.new(g, mp.inputs[0]); mp.inputs['Scale'].default_value = (5, 5, 17); cl = p._noise(nt, 1, 7, mp.outputs[0], 1.1, .62)
    w = M_('MULTIPLY', p._range(nt, d, r0, r1, 1, 0), p._range(nt, cl, .30, .66, 1 - streak, 1)); col = base
    if scales:
        v = nt.nodes.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = scales; nt.links.new(g, v.inputs['Vector']); q = M_('MULTIPLY', p._range(nt, v.outputs['Distance'], .15, .62, 1, 0), p._range(nt, p._noise(nt, 13, 5), .36, .66, .12, 1)); col = p._mix(nt, q, tuple(c * .22 for c in base), tuple(min(1, c * 2.6 + .006) for c in base))
    col = p._mix(nt, M_('MULTIPLY', w, k), col, hot); nt.links.new(col, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .42; b.inputs['Specular IOR Level'].default_value = .3; return m


def materials(M):
    G = dict(M)
    G['powder'] = paint('powder blue enamel', (.120, .235, .280), .46, crinkle=.12, wear=.9, radius=.006, dirt=.35, grime=.8, metal=(.36, .34, .31), chip=.06)
    G['fins'] = paint('powder blue fins', (.150, .280, .325), .46, wear=.3, dirt=.3, grime=.4)
    G['case'] = metal('conduit gray', (.40, .41, .42), .46, (.34, .34, .34), 0, .06); G['flex'] = plain('flexible conduit', (.150, .155, .160), .5, vary=.3)
    G['reeldark'] = metal('large reel steel', (.215, .215, .232), .44, (.180, .180, .195), .06, .05); G['reelworn'] = metal('large reel worn', (.36, .355, .36), .44, (.30, .295, .30), .06, .06)
    G['hub'] = metal('large reel hub', (.46, .46, .45), .42, (.40, .40, .39), .06, .06)
    G['frame'] = metal('board aluminium', (.60, .60, .59), .36, (.50, .50, .49), .08, .10); G['pframe'] = paint('poster frame', (.012, .012, .013), .36, wear=.35, dirt=.3, metal=(.30, .30, .29)); G['cork'] = cork('cork')
    for n, c, v in (('paper', (.70, .69, .65), .05), ('old', (.63, .57, .43), .10), ('orangepaper', (.70, .235, .035), .08), ('sticky', (.74, .60, .115), .05), ('pinkpaper', (.66, .36, .36), .06)): G[n] = plain('sheet ' + n, c, .85, vary=v)
    G['gray'] = plain('typed gray', (.16, .16, .165), .9); G['pen'] = plain('blue pen', (.020, .035, .22), .7); G['penbold'] = plain('blue felt pen', (.018, .030, .20), .7); G['marker'] = plain('marker', (.010, .010, .011), .6); G['redpen'] = plain('red pen', (.48, .018, .014), .7)
    for n, c in dict(pinred=(.50, .014, .012), pinblue=(.014, .075, .36), pinyellow=(.66, .42, .02), pinwhite=(.62, .62, .58), frog=(.090, .270, .055), frogdark=(.030, .110, .022), lips=(.30, .070, .035)).items(): G[n] = plain('small ' + n, c, .4, coat=.2)
    G['shade'] = paint('lamp shade', (.020, .045, .036), .34, wear=.5, coat=.3); G['shadein'] = plain('shade inside', (.62, .60, .54), .5); G['bulb'] = glow('dressing bulb', (1, .80, .50), 7)
    G['fridge'] = paint('fridge enamel', (.50, .485, .43), .30, wear=.35, radius=.005, dirt=.12, grime=.55, metal=(.20, .12, .07), coat=.25); G['gasket'] = plain('fridge gasket', (.11, .11, .105), .7)
    G['boom'] = plain('stereo plastic', (.030, .031, .035), .36, coat=.15, vary=.25); G['boomgray'] = plain('stereo silver', (.200, .205, .215), .36, coat=.2, vary=.15); G['grille'] = metal('stereo grille', (.110, .110, .118), .42, (.07, .07, .075), 0, .1)
    G['coffee'] = plain('coffee in glass', (.014, .0055, .0025), .06, coat=1); G['potglass'] = plain('empty glass', (.115, .108, .095), .06, coat=1, vary=.3); G['foam'] = plain('foam cup', (.66, .65, .61), .6)
    G['bin'] = plain('gray bin plastic', (.075, .080, .086), .55, vary=.25); G['popred'] = plain('popcorn red', (.50, .020, .014), .55); G['popwhite'] = plain('popcorn white', (.66, .64, .58), .6); G['corn'] = plain('popcorn', (.72, .60, .32), .8, vary=.3); G['bag'] = plain('bin bag', (.012, .012, .013), .28, coat=.4)
    G['wool'] = fabric('jacket wool', (.112, .0095, .0145)); G['sleeve'] = leather('jacket sleeve', (.390, .325, .215)); G['rib'] = fabric('jacket rib', (.080, .0075, .0110), scale=900); G['ribpale'] = fabric('jacket stripe', (.54, .46, .32), scale=900); G['lining'] = plain('jacket lining', (.040, .0085, .0120), .85, vary=.3)
    G['rail'] = paint('hook rail', (.130, .138, .142), .42, wear=.8, dirt=.3, grime=.4); G['ribbon'] = plain('lanyard', (.020, .060, .30), .7, vary=.2); G['foamear'] = plain('ear cushion', (.0125, .0125, .0135), .7)
    G['ladder'] = metal('ladder aluminium', (.56, .56, .55), .46, (.49, .49, .48), .08, .06); G['ladderred'] = plain('ladder cap', (.36, .030, .016), .5, vary=.25); G['cable'] = plain('dressing cable', (.022, .022, .024), .5); G['palecable'] = plain('fridge cable', (.34, .33, .30), .5); G['cream'] = plain('cream plate', (.50, .46, .36), .42, vary=.12)
    # the poster (z 1.055 to 1.945) and the calendar's picture
    G['sky'] = painted('poster sky', (.014, .009, .040), (.66, .120, .012), r0=.16, r1=.47, k=1, streak=.72)
    G['sun'] = fade('poster sun', ((0, (.62, .10, .008)), (.55, (.80, .36, .035)), (1, (.86, .66, .23))), 1.36, 1.76, .10); G['beam'] = fade('poster beam', ((0, (.62, .24, .10)), (.45, (.22, .075, .075)), (1, (.030, .018, .055))), 1.36, 1.90, .10); G['credit'] = plain('poster credits', (.24, .13, .14), .42); G['beast'] = painted('poster beast', (.016, .048, .024), (.115, .075, .012), r0=.08, r1=.24, k=.55, scales=150); G['beastlit'] = painted('poster beast lit', (.060, .120, .042), (.46, .25, .035), r0=.10, r1=.26, k=.75, scales=190); G['mouth'] = painted('poster mouth', (.050, .004, .004), (.30, .035, .010), r0=.05, r1=.16, k=.7)
    G['rim'] = plain('poster rim light', (.88, .42, .06), .42); G['city'] = plain('poster city', (.010, .006, .014), .42); G['citylit'] = plain('poster windows', (.85, .48, .09), .42); G['city2'] = plain('poster far city', (.105, .020, .022), .42); G['tooth'] = plain('poster tooth', (.72, .64, .42), .42)
    G['gold'] = fade('poster title', ((0, (.60, .10, .008)), (.45, (.84, .40, .03)), (.52, (.92, .84, .52)), (1, (.86, .52, .06))), 1.165, 1.300); G['titleedge'] = plain('poster title edge', (.10, .006, .006), .42); G['pale'] = plain('poster small print', (.62, .56, .48), .42); G['posterwhite'] = plain('poster white rim', (.66, .65, .61), .42)
    G['calsky'] = fade('calendar sky', ((0, (.30, .16, .20)), (.4, (.085, .080, .20)), (1, (.012, .020, .085))), 1.73, 1.92, .12); G['snow'] = plain('calendar snow', (.44, .52, .66), .5); G['calred'] = plain('calendar red', (.42, .016, .014), .5); G['calgreen'] = plain('calendar green', (.014, .085, .035), .5)
    return G


# ---------------------------------------------------------------- shapes
def letters(s, w, h, mat, font=HAND, res=1, left=False):
    """st_cues' flat lettering; small type gets simpler outlines."""
    if 'Y' in s and len(s) < 10:                                          # (the simplifier eats the foot of a Y)
        o = p.label(s, s.split('\n'), w, h, mat, .0002, font, 1); me = o.data; bm = bmesh.new(); bm.from_mesh(me); bm.normal_update(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < .5], context='FACES'); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=h * .012); bmesh.ops.dissolve_limit(bm, angle_limit=.34, use_dissolve_boundaries=False, verts=bm.verts, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        if left: me.transform(Matrix.Translation((-min(v.co.x for v in me.vertices), 0, 0)))
        return o
    o = st_cues.letters(s, w, h, mat, font, res, left); lines = s.count('\n') + 1
    if h / lines < .0135:
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.dissolve_limit(bm, angle_limit=.54, use_dissolve_boundaries=False, verts=bm.verts, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces); bm.normal_update()
        for f in bm.faces:
            if f.normal.z < 0: f.normal_flip()
        bm.to_mesh(o.data); bm.free()
    return o


def poly(name, pts, mat, h):
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new((x, y, h)) for x, y in pts]); f.normal_update()
    if f.normal.z < 0: f.normal_flip()
    bmesh.ops.triangulate(bm, faces=bm.faces); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return add(name, me, mat)


def rects(name, qs, mat, h): return quads(name, [rect(x, y, w, k, h) for x, y, w, k in qs], mat)                 # middles and sizes
def rr(w, h, r, n=6): return [(cx + r * cos(a + H * i / n), cy + r * sin(a + H * i / n)) for cx, cy, a in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, H), (-w / 2 + r, -h / 2 + r, pi), (w / 2 - r, -h / 2 + r, -H)) for i in range(n + 1)]
def put(o, x=0, y=0, h=0, a=0): return place(o, S_(x, y, h) @ RZ(a))


def loft(name, rows, mat, caps=False, closed=True):
    """Skin over rows of points (Blender axes)."""
    bm = bmesh.new(); R = [[bm.verts.new(c) for c in r] for r in rows]; n = len(rows[0])
    for a, b in zip(R, R[1:]):
        for i in range(n if closed else n - 1): j = (i + 1) % n; bm.faces.new((a[i], a[j], b[j], b[i]))
    if caps: bm.faces.new(R[0]); bm.faces.new(R[-1])
    return from_bm(name, bm, mat, smooth=True)


def flex(name, pts, r, mat, pitch=.0076, sides=7):
    """Ribbed flexible conduit along a smooth line."""
    from st_cues import smooth
    line = smooth(pts, 14); L = [0]
    for a, b in zip(line, line[1:]): L.append(L[-1] + (b - a).length)
    def at(s):
        i = 0
        while i < len(line) - 2 and L[i + 1] < s: i += 1
        return line[i].lerp(line[i + 1], (s - L[i]) / max(1e-9, L[i + 1] - L[i])), (line[i + 1] - line[i]).normalized()
    rows = []; side = Vector((.31, .87, .39)); n = int(L[-1] / pitch)
    for i in range(n + 1): c, d = at(L[-1] * i / n); side = (side - d * side.dot(d)).normalized(); up = d.cross(side); k = r * (1 if i % 2 else .86); rows.append([c + (side * cos(a) + up * sin(a)) * k for a in (2 * pi * j / sides for j in range(sides))])
    return loft(name, rows, mat)


def pushpin(x, y, m, h=.0015, a=0): put(lathe('push pin', 0, 0, [(.0050, 0), (.0046, .0014), (.0026, .0030), (.0026, .0072), (.0045, .0092), (.0038, .0110), (0, .0114)], m, 6), x, y, h)


# ---------------------------------------------------------------- reels leaning on the wall, the rectifier, the stereo
def reels(G):
    """Two-foot steel reels, leaning back against the wall like records."""
    r, w, a = .292, .046, math.radians(12.5); v = .150; rd = random.Random(15)
    for i, (m, du, film, fill) in enumerate((('reeldark', .020, None, 0), ('reelworn', -.012, 'film', .72), ('reeldark', .016, None, 0), ('reeldark', -.014, 'film', .55), ('reelworn', .004, None, 0))):
        R = r - (.012 if i == 2 else 0); vv = v + (i + .5) * (w + .0085) / cos(a); last = i == 4
        with moved(T(-1.225 + du, vv - (R + .0032) * sin(a), (R + .0032) * cos(a) + w / 2 * sin(a)) @ RX(-a) @ UP @ RZ(rd.uniform(0, 6))):
            reel(R, w, G[m], G[film] if film else None, fill, 6, .150, .400, 56 if last else 30, G['hub'], win=14 if last else 7, n=5 if last else 3, small=last, rim=.0036)
            if last:
                for k in range(6): q = 2 * pi * (k + .5) / 6 + .3; put(lathe('reel rivet', 0, 0, [(.0060, 0), (.0054, .0018), (0, .0026)], G['hub'], 10), .21 * R * cos(q), .21 * R * sin(q), w / 2 + .0006)
        if last:
            with moved(T(-1.225 + du, vv - (R + .0032) * sin(a), (R + .0032) * cos(a) + w / 2 * sin(a)) @ RX(-a) @ UP @ S_(.035, .205, w / 2 + .0008) @ RZ(-.10)):
                put(torn(.150, .030, G['masking'], 5)); put(letters('BENT!  keep off', .126, .0135, G['marker']), 0, 0, .0010)


def rectifier(G):
    """The lamp's power supply: powder-blue steel, combs of slots, louvres, two meters behind a pane."""
    b, s = G['powder'], G['steel']; u0, u1, v0, v1, z0, z1 = -.800, -.240, .070, .560, .052, .880; um = (u0 + u1) / 2; w = u1 - u0
    box('rectifier', u0, u1, v0, v1, z0, z1, b, bevel=.007, seg=3)
    box('plinth', u0 + .020, u1 - .020, v0 + .02, v1 - .022, .022, z0, G['dark'], bevel=0)
    for u in (u0 + .055, u1 - .055):
        for v in (v0 + .06, v1 - .06): lathe('foot', u, v, [(0, 0), (.021, 0), (.023, .004), (.020, .022), (0, .022)], G['foamear'], 14)
    def comb(m, W, n, d):                                                 # a row of slots with their turned-up fins, d long
        with moved(m):
            x0 = -W / 2; q = W / n; rects('slots', [(x0 + (i + .5) * q, 0, q * .52, d) for i in range(n)], G['dark'], .0006)
            quads('fins', [f for i in range(n) for x in [x0 + (i + .5) * q - q * .27] for f in ([Vector((x, -d / 2, .0008)), Vector((x + q * .30, -d / 2, .0042)), Vector((x + q * .30, d / 2, .0042)), Vector((x, d / 2, .0008))], [Vector((x + q * .30, -d / 2, .0042)), Vector((x + q * .30, -d / 2, .0008)), Vector((x + q * .30, d / 2, .0008)), Vector((x + q * .30, d / 2, .0042))])], G['fins'])
    for i in range(4): comb(T(um, v0 + .075 + i * .115, z1), w - .070, 25, .085)
    side = T(u1, (v0 + v1) / 2, 0) @ RZ(H) @ UP; other = T(u0, (v0 + v1) / 2, 0) @ RZ(-H) @ UP
    for m in (side, other):
        for z in (.70, .585): comb(m @ S_(0, z, 0), .38, 18, .080)
        with moved(m @ S_(0, .34, 0)): plate('side panel', [rr(.42, .30, .008, 2)], .0022, b, .0005); [put(lathe('panel screw', 0, 0, [(.0062, 0), (.0056, .0022), (0, .0030)], s, 8), x, y, .0022) for x in (-.195, .195) for y in (-.135, .135)]
    # the front: an upper plate with the meters, a lower one with louvres
    with moved(T(um, v1, 0) @ UP):
        put(plate('front plate', [rr(w - .030, .288, .010, 3)], .0030, b, .0008), 0, .718)
        put(plate('front plate', [rr(w - .030, .468, .010, 3)], .0030, b, .0008), 0, .328)
        for y in (.842, .594, .546, .110):
            for x in (-1, 1): put(lathe('front screw', 0, 0, [(.0072, 0), (.0066, .0026), (0, .0036)], s, 7), x * (w / 2 - .030), y, .0030, .4 * x * y); put(box('screw slot', -.0050, .0050, -.0007, .0007, 0, .0004, G['dark'], bevel=0), x * (w / 2 - .030), y, .0066, x * y * 9)
        put(poly('meter back', rr(.292, .120, .006, 1), G['dark'], .0034), 0, .718)
        for x, name, hi, at in ((-.072, 'VOLTS  D.C.', 40, .64), (.072, 'AMPERES  D.C.', 150, .60)):   # the needles stand still
            with moved(S_(x, .722, .0036)):
                box('meter', -.060, .060, -.048, .046, 0, .0030, G['foamear'], bevel=.001, seg=1); poly('meter face', rr(.106, .072, .004, 2), G['paper'], .0034).matrix_world = S_(0, .005, 0); c, R = (0, -.026), .047
                rects('meter base', [(0, -.0385, .110, .0125)], G['foamear'], .0036)
                q = [math.radians(140 - 100 * i / 20) for i in range(21)]; quads('meter scale', [rect(0, 0, .0009 if i % 5 else .0015, .0052 if i % 5 else .0095) for i in range(21)], G['ink']); o = kit.COL.objects[-1]
                for i, a in enumerate(q):
                    m = S_(c[0] + (R + .003) * cos(a), c[1] + (R + .003) * sin(a), .0040) @ RZ(a - H)
                    for k in range(4): o.data.vertices[i * 4 + k].co = m @ o.data.vertices[i * 4 + k].co
                for i in (0, 2, 4): a = math.radians(140 - 25 * i); put(letters(str(hi * i // 4), .012, .0065, G['ink'], TYPE), c[0] + (R + .0145) * cos(a) * .97, c[1] + (R + .0125) * sin(a), .0040)
                put(letters(name, .050, .0052, G['ink'], TYPE), 0, -.012, .0040); a = math.radians(140 - 100 * at); put(box('needle', 0, .052, -.0006, .0006, 0, .0004, G['redpen'], bevel=0), c[0], c[1] - .002, .0044, a)
        rim = plate('pane rim', [rr(.312, .140, .010, 4), rr(.286, .114, .005, 2)], .0065, s, .0010, .0030); put(rim, 0, .718)
        for x in (-1, 1):
            for y in (-1, 1): put(lathe('rim screw', 0, 0, [(.0036, 0), (.0030, .0012), (0, .0016)], s, 8), x * .149, .718 + y * .063, .0095)
        with moved(S_(0, .817, .0030)): plate('name plate', [rr(.250, .034, .003, 2)], .0010, G['ink'], .0002); put(letters('XENON  RECTIFIER', .150, .0110, G['raised'], TYPE), -.036, .0015, .0014); put(letters('DINKSOUND\nMODEL X-45', .050, .0130, G['raised'], TYPE), .085, 0, .0014)
        with moved(S_(-.155, .622, .0030) @ RZ(.02)): plate('caution', [rr(.128, .040, .003, 2)], .0006, G['pinyellow']); poly('bolt', [(-.050, .013), (-.043, .013), (-.046, .003), (-.040, .003), (-.050, -.014), (-.047, -.002), (-.054, -.002)], G['ink'], .0011); put(letters('CAUTION\nHOT AFTER USE', .084, .021, G['ink'], TYPE), .010, 0, .0011)
        with moved(S_(.150, .620, .0032) @ RZ(-.03)): put(torn(.124, .030, G['masking'], 3)); put(letters('new bulb  11/22', .104, .0120, G['marker']), 0, 0, .0009)
        for x in (-.125, .125):                                            # pressed louvres
            for j in range(11):
                y = .172 + j * .0310; put(extrude('louvre', [(-.0002, -.0010), (-.0110, -.0010), (-.0100, .0060), (-.0002, .0170)], -.098, .098, b, .0012, 1), x, y, .0030).matrix_world = S_(x, y, .0030) @ RX(-H)
                rects('louvre gap', [(x, y - .0022, .188, .0030)], G['dark'], .0036)
    # its supply: out of the top at the back, an elbow, a box on the wall, a pipe down to the trunking
    uc, vc = u0 + .052, v0 + .040
    lathe('conduit nut', uc, vc, [(0, z1), (.0290, z1), (.0290, z1 + .009), (.0225, z1 + .011), (.0225, z1 + .030), (.0250, z1 + .031), (.0250, z1 + .040), (0, z1 + .041)], G['case'], 8)
    zb = 1.120; flex('supply', [(uc, vc, z1 + .040), (uc, vc + .001, z1 + .090), (uc - .012, vc + .002, z1 + .160), (uc - .050, vc - .022, zb - .0015), (uc - .088, .040, zb - .001)], .0175, G['flex'])
    lathe_u('conduit nut', uc - .108, .040, zb, [(0, 0), (.0220, 0), (.0250, .002), (.0250, .012), (.0200, .014), (.0200, .024), (0, .024)], G['case'], 8)
    ub = uc - .160; box('supply box', ub - .052, ub + .052, .0015, .0640, zb - .064, zb + .064, G['case'], bevel=.005, seg=2); box('supply lid', ub - .046, ub + .046, .0642, .0662, zb - .058, zb + .058, G['case'], bevel=.0008, seg=1)
    for x in (-.037, .037):
        for y in (-.049, .049): lathe_v('lid screw', ub + x, zb + y, [(.0045, .0662), (.0040, .0680), (0, .0686)], s, 8)
    rod('supply pipe', (ub, .024, .1855), (ub, .024, zb - .0645), .0125, G['case'], 12); lathe('pipe nut', ub, .024, [(0, zb - .078), (.0190, zb - .078), (.0190, zb - .0645), (0, zb - .0645)], G['case'], 6)
    for z in (.44, .80): box('pipe strap', ub - .028, ub + .028, .0015, .0036, z - .008, z + .008, s, bevel=0); box('pipe strap', ub - .0145, ub + .0145, .0365, .0380, z - .008, z + .008, s, bevel=0)


def stereo(G):
    """A mid-nineties portable stereo: round shoulders, two grilles, tape door, a disc lid, its aerial up."""
    k, g = G['boom'], G['boomgray']; W, Hh, D = .430, .158, .170
    with moved(T(-.475, .325, .8845) @ RZ(.13)):
        with moved(T(0, 0, Hh / 2 + .004) @ UP):
            for z0, z1, dw, m in ((-D / 2, D / 2 - .034, 0, k), (D / 2 - .0338, D / 2 - .008, .004, g)): sharp(plate('stereo body', [rr(W + dw, Hh + dw, .056, 5)], z1 - z0, m, .008, z0), 40)
            f = D / 2 - .008; plate('stereo front', [rr(W - .016, Hh - .016, .050, 5)], .0065, k, .0025, f); f += .0065
            for x in (-.140, .140):
                R = .058; put(lathe('speaker', 0, 0, [(R + .006, 0), (R + .006, .0042), (R + .003, .0062), (R, .0055), (R - .003, .0015)] + [q for i in range(4) for q in ((R - .006 - i * .0120, .0040 + i * .0006), (R - .0135 - i * .0120, .0014 + i * .0006))] + [(.0040, .0062), (0, .0066)], G['grille'], 24), x, .002, f); put(ring_('speaker rim', R + .0010, R + .0075, .0002, .0072, g, 24, .0018), x, .002, f)
            plate('tape door', [rr(.112, .066, .009, 4)], .0046, g, .0012, f).matrix_world = S_(0, -.022, 0); poly('tape window', rr(.074, .030, .005, 2), G['glass'], f + .0050).matrix_world = S_(0, -.018, 0)
            for x in (-.0205, .0205): put(ring_('tape hub', .0036, .0062, 0, .0003, G['pcdark'], 10, .0001), x, -.018, f + .0052)
            put(letters('DINKSOUND', .052, .0058, G['ink'], BLACK), 0, -.0455, f + .0049); poly('stereo readout', rr(.100, .020, .004, 2), G['glass'], f + .0004).matrix_world = S_(0, .034, 0); put(letters('RADIO  CD  TAPE', .070, .0044, G['raised'], TYPE), 0, .0505, f + .0004)
        z = Hh + .004
        for i in range(6): box('stereo key', -.0585 + i * .0200, -.0415 + i * .0200, .050, .066, z - .0022, z + .0036, g, bevel=.0012, seg=1)
        lathe('disc lid', 0, -.018, [(.066, z - .001), (.066, z + .0040), (.062, z + .0070), (.030, z + .0100), (0, z + .0106)], k, 22)
        for x in (-1, 1): rod('handle joint', (x * .197, -.030, z - .026), (x * .213, -.030, z - .026), .0140, g, 16)
        loft('handle', [[P(cx + a * (1 if abs(cx) < .19 else .8), -.030 + b, cz + a * 0 + c * .0085) for a, b, c in ((0, -.0130, -1), (0, .0130, -1), (0, .0145, 0), (0, .0130, 1), (0, -.0130, 1), (0, -.0145, 0))] if abs(cx) < .19 else [P(cx + c * .0050 * (1 if cx > 0 else -1), -.030 + b, cz) for a, b, c in ((0, -.0130, -1), (0, .0130, -1), (0, .0145, 0), (0, .0130, 1), (0, -.0130, 1), (0, -.0145, 0))] for cx, cz in ((-.206, z - .030), (-.206, z + .030), (-.1995, z + .044), (-.184, z + .052), (-.090, z + .055), (.090, z + .055), (.184, z + .052), (.1995, z + .044), (.206, z + .030), (.206, z - .030))], k, True)
        a = Vector((.120, -.074, z)); d = Vector((.42, 0, 1)).normalized(); q = lambda s: tuple(a + d * s)
        for s0, s1, r in ((0, .11, .0030), (.11, .21, .0023), (.21, .30, .0016)): rod('aerial', q(s0), q(s1), r, G['chrome'], 8)
        rod('aerial tip', q(.298), q(.306), .0030, G['chrome'], 8)
        with moved(T(-.1225, D / 2 + .0002, .148) @ UP): pass


# ---------------------------------------------------------------- the cork board and its lamp
def month(G):
    """December 1996 on a wall calendar: 1 December was a Sunday."""
    W, Hh = .262, .400
    rects('calendar', [(0, 0, W, Hh)], G['paper'], .0016); rects('calendar back', [(.002, -.0025, W, Hh)], G['old'], .0008)
    with moved(S_(0, .100, .0022)):                                       # picture: a small-town cinema in the snow
        w, h = .240, .176; rects('calendar picture', [(0, 0, w, h)], G['calsky'], 0); poly('snow', [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, -.052), (.07, -.046), (0, -.050), (-.07, -.045), (-w / 2, -.055)], G['snow'], .0004)
        poly('house', [(-.052, -.050), (.060, -.050), (.060, .026), (.040, .026), (.040, .040), (.020, .040), (.020, .052), (-.012, .052), (-.012, .040), (-.032, .040), (-.032, .026), (-.052, .026)], G['calred'], .0008); poly('roof snow', [(-.014, .052), (.022, .052), (.020, .057), (-.011, .058)], G['popwhite'], .0010)
        rects('marquee', [(.004, -.008, .096, .020)], G['popwhite'], .0012); put(letters('DINK DONK', .080, .0110, G['calred'], BLACK), .004, -.008, .0016); rects('lit doors', [(-.026, -.036, .016, .026), (-.006, -.036, .016, .026), (.014, -.036, .016, .026), (.034, -.036, .016, .026), (-.018, .026, .010, .013), (.004, .026, .010, .013), (.026, .026, .010, .013)], G['citylit'], .0012)
        for x, y, k in ((-.088, -.052, 1.05), (.092, -.056, .85)):
            for i in range(3): poly('tree', [(x - (.024 - i * .006) * k, y + (.006 + i * .018) * k), (x + (.024 - i * .006) * k, y + (.006 + i * .018) * k), (x, y + (.036 + i * .018) * k)], G['calgreen'], .0010 + i * .0003)
        r = random.Random(4); rects('flakes', [(r.uniform(-.115, .115), r.uniform(-.06, .082), .0022, .0022) for _ in range(34)], G['popwhite'], .0024)
    put(letters('DECEMBER  1996', .150, .0135, G['redpen'], TYPE), 0, -.007, .0021)
    cw, ch, y0 = .0342, .0300, -.0315; x0 = -3 * cw
    for i, d in enumerate('SMTWTFS'): put(letters(d, .010, .0062, G['ink'], TYPE), x0 + i * cw, -.0235, .0021)
    rects('calendar lines', [(0, y0 - j * ch, 7 * cw, .0006) for j in range(6)] + [(x0 + (i - .5) * cw, y0 - 2.5 * ch, .0006, 5 * ch) for i in range(8)], G['gray'], .0020)
    for d in range(1, 32):
        c, rw = (d - 1) % 7, (d - 1) // 7; x, y = x0 + c * cw, y0 - rw * ch
        put(letters(str(d), .0095, .0078, G['redpen' if c == 0 or d == 25 else 'ink'], TYPE), x - .0095, y - .0075, .0021)
        if d < 27: a = .72 + .1 * sin(d * 3.1); [put(rects('crossed out', [(0, 0, .0300, .0013)], G['pen'], 0), x + .002, y - .0165, .0024 + .0002 * (s > 0), s * a) for s in (-1, 1)]
    put(letters('NYE\nmarathon', .0290, .0150, G['redpen']), x0 + 2 * cw + .001, y0 - 4 * ch - .0195, .0024)


def board(G):
    f = G['frame']; W, Hh = .920, .660; u, z = -.560, 1.660
    with moved(T(u, .0010, z) @ UP):
        rects('cork', [(0, 0, W - .020, Hh - .020)], G['cork'], .0100)
        for q in ((-W / 2, W / 2, Hh / 2 - .020, Hh / 2), (-W / 2, W / 2, -Hh / 2, -Hh / 2 + .020), (-W / 2, -W / 2 + .020, -Hh / 2 + .0202, Hh / 2 - .0202), (W / 2 - .020, W / 2, -Hh / 2 + .0202, Hh / 2 - .0202)): box('board frame', q[0], q[1], -q[3], -q[2], 0, .0180, f, bevel=.0022, seg=1)
        for x in (-1, 1):
            for y in (-1, 1): put(box('frame corner', -.017, .017, -.017, .017, 0, .0195, G['foamear'], bevel=.003, seg=1), x * (W / 2 - .0155), y * (Hh / 2 - .0155))
        with moved(S_(0, 0, .0100)):
            with moved(S_(-.292, .070, 0) @ RZ(.006)): month(G); pushpin(-.110, .188, G['pinred'], .002); pushpin(.110, .188, G['pinred'], .002)
            with moved(S_(.002, .125, 0) @ RZ(-.012)):                     # the week's schedule
                sheet(G, .250, .315, curl=0); put(letters('SCREEN 1   DEC 20 - 26', .205, .0140, G['ink'], BLACK), 0, .132, .0015); rects('table', [(0, .112, .226, .0010), (0, -.148, .226, .0010)] + [(0, .112 - .0372 * i, .226, .0005) for i in range(1, 7)] + [(-.066, -.018, .0005, .260)], G['gray'], .0014)
                for i, (d, a) in enumerate((('FRI', 'YEE 2       7.15   9.40'), ('SAT', 'YEE 2       7.15   9.40'), ('SUN', 'matinee     2.00'), ('MON', 'late show   9.40'), ('TUE', 'xmas eve    2.00'), ('WED', 'closed'), ('THU', 'YEE 2       7.15   9.40'))):
                    y = .0934 - .0372 * i; put(letters(d, .034, .0110, G['ink'], TYPE), -.090, y, .0015); m = 'redpen' if i in (4, 5) else 'penbold'
                    for x, t in zip((-.058, .022, .070), a.split('   ') if '7.15' not in a and '2.00' not in a and '9.40' not in a else a.split()[0:0] + [q.strip() for q in a.replace('       ', '|').replace('     ', '|').replace('    ', '|').replace('   ', '|').split('|')]): put(letters(t, .076, .0125, G[m], left=True), x, y, .0015)
                pushpin(0, .150, G['pinblue'])
            with moved(S_(.265, .185, 0) @ RZ(.035)):                      # memo from the manager
                sheet(G, .176, .228, 'old', curl=.004, seed=3); put(letters('MEMO', .050, .0130, G['ink'], BLACK), -.052, .090, .0015); put(typed(.146, .022, 3, G, 4), 0, .064, .0014); put(typed(.146, .070, 9, G, 6), 0, .006, .0014); pushpin(0, .104, G['pinwhite'])
            with moved(S_(.375, .108, .0062) @ RZ(-.06)):                  # orange notice
                sheet(G, .128, .165, 'orangepaper', curl=.010, seed=5); put(letters('NO FOOD\nNEAR THE\nPLATTERS', .104, .060, G['marker'], TYPE), 0, .026, .0015); pushpin(0, .072, G['pinred'])
            with moved(S_(.216, -.055, .0008) @ RZ(-.05)):                 # somebody's frog
                sheet(G, .130, .130, curl=.006, seed=8); e = lambda x, y, a, b, n=20: [(x + a * cos(t), y + b * sin(t)) for t in (2 * pi * i / n for i in range(n))]
                poly('frog', e(0, -.006, .043, .031, 24), G['frog'], .0015); poly('frog eye', e(-.017, .020, .0195, .0175), G['frog'], .0017); poly('frog eye', e(.021, .020, .0195, .0175), G['frog'], .0019)
                for x in (-.013, .026): poly('white', e(x, .017, .0140, .0088, 14), G['popwhite'], .0022); poly('pupil', e(x + .0035, .0165, .0055, .0062, 10), G['marker'], .0025); poly('lid', [(x - .0165, .0215), (x - .008, .0285), (x + .008, .0285), (x + .0165, .0215), (x + .0135, .0188), (x - .0135, .0188)], G['frogdark'], .0028)
                poly('lips', [(-.030, -.0095), (-.012, -.0120), (.012, -.0120), (.033, -.0080), (.036, -.0110), (.030, -.0170), (.010, -.0205), (-.014, -.0200), (-.031, -.0150)], G['lips'], .0020); rects('lip line', [(.002, -.0160, .056, .0010)], G['marker'], .0023)
                pushpin(0, .057, G['pinblue'])
            with moved(S_(.355, -.085, 0) @ RZ(.05)): sheet(G, .090, .090, 'sticky', curl=.012, seed=2); put(letters('CALL\nTHE\nDEPOT', .066, .050, G['marker']), 0, .010, .0015)
            with moved(S_(.030, -.182, 0) @ RZ(.03)):                      # phone numbers
                sheet(G, .152, .180, 'old', curl=0, seed=9); put(letters('WHO TO CALL', .110, .0100, G['redpen']), 0, .070, .0015); rects('lines', [(0, .046 - .021 * i, .132, .0004) for i in range(6)], G['gray'], .0013)
                for i, t in enumerate(('film depot   14', 'sound  Glorp', 'heating  never', 'popcorn   22', 'boss   DONT')): put(letters(t, .122, .0100, G['penbold'], left=True), -.060, .0555 - .021 * i, .0015)
                pushpin(0, .084, G['pinyellow'])
            for x, y, a, m in ((.190, -.205, .25, 'popred'), (.206, -.212, -.08, 'pinkpaper'), (.224, -.206, -.30, 'sticky')):      # ticket stubs on one pin
                with moved(S_(x, y, .0010 + .0008 * (x > .2) + .0008 * (x > .21)) @ RZ(a)): rects('stub', [(0, 0, .030, .058)], G[m], 0); put(letters('ADMIT\nONE', .024, .0150, G['ink'], TYPE), 0, .004, .0005)
            pushpin(.206, -.184, G['pinwhite'], .003)
            with moved(S_(.345, -.225, 0) @ RZ(-.03)):                     # a photograph of the crew
                rects('photograph', [(0, 0, .104, .086)], G['popwhite'], .0012); rects('photograph', [(0, .005, .090, .064)], G['calsky'], .0016)
                for x, h, c in ((-.026, .040, 'calred'), (0, .046, 'pen'), (.026, .038, 'calgreen')): poly('crew', [(x - .011, -.027), (x + .011, -.027), (x + .010, -.027 + h * .55), (x - .010, -.027 + h * .55)], G[c], .0019); poly('head', circle(.0062, 10, x, -.020 + h * .72), G['pinkpaper'], .0021)
                pushpin(0, .036, G['pinred'])
            for x, y, m in ((-.420, -.225, 'pinblue'), (-.396, -.240, 'pinred'), (-.405, -.205, 'pinyellow')): pushpin(x, y, G[m], 0)
            with moved(S_(-.270, -.232, 0) @ RZ(.02)):                     # a strip of film frames
                rects('film strip', [(0, 0, .190, .035)], G['film'], .0010); rects('film holes', [(-.092 + .00475 * i, y, .0021, .0029) for i in range(39) for y in (-.0146, .0146)], G['old'], .0014); rects('film pictures', [(-.0835 + .019 * i, 0, .0165, .0215) for i in range(10)], G['credit'], .0014)
                pushpin(-.092, 0, G['pinwhite']); pushpin(.092, 0, G['pinwhite'])
    lamp(G, u + W / 2, z + Hh / 2)


def lamp(G, ue, zt):
    """The clamp lamp on the board's upper right corner, its flex down to the outlet."""
    u = ue - .080; s = G['steel']; bu, bv, bz = LAMP
    box('clamp jaw', u - .016, u + .016, .0200, .0245, zt - .034, zt + .014, s, bevel=.001, seg=1); box('clamp jaw', u - .016, u + .016, .0015, .0245, zt + .0005, zt + .0050, s, bevel=.001, seg=1); rod('clamp screw', (u, .0245, zt - .020), (u, .0440, zt - .020), .0040, s, 8); rod('clamp wing', (u - .011, .0440, zt - .020), (u + .011, .0440, zt - .020), .0045, s, 8)
    aim = (P(-.560, .010, 1.60) - P(bu, bv, bz)).normalized(); back = P(bu, bv, bz) - aim * .070
    cord('gooseneck', [(u, .0225, zt + .012), (u + .004, .030, zt + .060), (u + .003, .070, zt + .115), (u - .010, .150, zt + .152), ((back.x + u) / 2, (-back.y + .16) / 2 + .02, zt + .150), (back.x - aim.x * .012, -back.y + aim.y * .012, back.z - aim.z * .012)], .0052, s, 7, 5)
    with moved(Matrix.Translation(P(bu, bv, bz)) @ aim.to_track_quat('Z', 'Y').to_matrix().to_4x4()):
        lathe('shade', 0, 0, [(.006, -.074), (.016, -.074), (.020, -.070), (.022, -.036), (.034, -.022), (.060, .020), (.063, .034), (.0645, .034), (.0645, .0370), (.0610, .0370)], G['shade'], 20); lathe('shade inside', 0, 0, [(.0608, .0360), (.0580, .0205), (.0320, -.0200), (.012, -.026), (0, -.026)], G['shadein'], 18)
        lathe('bulb', 0, 0, [(.010, -.024), (.012, -.012), (.0225, .004), (.0235, .014), (.0165, .026), (0, .031)], G['bulb'], 16)
    uo, zo = OUTLET; k = G['cable']
    cord('lamp flex', [(u + .012, .0105, zt + .020), (ue + .010, .0095, zt - .005), (ue + .016, .0060, zt - .120), (ue + .014, .0055, 1.50), (ue + .020, .0055, 1.10), (ue + .034, .0060, .80), (uo - .006, .0120, .60), (uo - .0225, .040, .52), (uo - .0195, .062, .470), (uo - .0190, .0640, zo + .055)], .0034, k, 5, 3)
    for z in (1.86, 1.40, .98): box('flex clip', ue + .004, ue + .034, .0015, .0110, z - .0045, z + .0045, G['cream'], bevel=.001, seg=1)


OUTLET = (.055, .385)
def outlet(G):
    """A surface box over the low trunking, with the plug of the lamp."""
    u, z = OUTLET; c = G['cream']; box('outlet box', u - .060, u + .060, .0015, .0400, z - .040, z + .040, c, bevel=.004, seg=2); box('outlet riser', u - .012, u + .012, .0015, .0160, .1865, z - .0405, c, bevel=.0015, seg=1)
    for x in (-.027, .027): lathe_v('outlet face', u + x, z, [(0, .0400), (.0200, .0400), (.0200, .0415), (0, .0418)], G['popwhite'], 20)
    for x, m, zz in ((-.027, 'cable', 1),): lathe_v('plug', u + x, z, [(0, .0420), (.0165, .0420), (.0172, .046), (.0150, .0660), (.0100, .0720), (0, .0725)], G[m], 16); rod('plug neck', (u + x * .8, .056, z + zz * .012), (u + x * .72, .062, z + zz * .056), .0058, G[m], 8, r2=.0040)


# ---------------------------------------------------------------- the poster, the fridge, the coffee
def title(m, x, y, h):
    """YEE 2 in heavy condensed capitals, drawn as plain outlines."""
    k = .130; w = .070; Y = [(-.5, .5), (-.20, .5), (0, .10), (.20, .5), (.5, .5), (.15, -.10), (.15, -.5), (-.15, -.5), (-.15, -.10)]; E = [(-.38, .5), (.38, .5), (.38, .30), (-.10, .30), (-.10, .11), (.28, .11), (.28, -.09), (-.10, -.09), (-.10, -.30), (.38, -.30), (.38, -.5), (-.38, -.5)]
    two = [(-.40, .20), (-.40, .30), (-.33, .42), (-.20, .5), (.20, .5), (.33, .42), (.40, .30), (.40, .14), (.34, .02), (.02, -.30), (.40, -.30), (.40, -.5), (-.40, -.5), (-.40, -.32), (.10, .12), (.11, .24), (.05, .31), (-.05, .31), (-.10, .25), (-.10, .20)]
    for g, u, q in ((Y, -.145, 1.18), (E, -.050, 1), (E, .028, 1), (two, .148, 1.05)): poly('title', [(x + u + a * w * 1.25 * q, y + b * k) for a, b in g], m, h)


def poster(G):
    W, Hh = .600, .890
    with moved(T(.500, .0010, 1.500) @ UP):
        for q in ((-W / 2 - .024, W / 2 + .024, Hh / 2 - .004, Hh / 2 + .024), (-W / 2 - .024, W / 2 + .024, -Hh / 2 - .024, -Hh / 2 + .004), (-W / 2 - .024, -W / 2 + .004, -Hh / 2 + .0042, Hh / 2 - .0042), (W / 2 - .004, W / 2 + .024, -Hh / 2 + .0042, Hh / 2 - .0042)): box('poster frame', q[0], q[1], -q[3], -q[2], 0, .0170, G['pframe'], bevel=.0030, seg=1)
        rects('poster paper', [(0, 0, W, Hh)], G['posterwhite'], .0060); w, h = W - .026, Hh - .026; rects('poster sky', [(0, 0, w, h)], G['sky'], .0064)
        with moved(S_(0, 0, .0064)):
            for x0, x1 in ((-.235, -.300), (-.150, -.060), (.215, .245)): hh = .405; x1 = max(-w / 2, min(w / 2, x1)); poly('beam', [(x0 - .004, -.15), (x0 + .004, -.15), (min(w / 2, x1 + .030), hh), (max(-w / 2, x1 - .030), hh)], G['beam'], .0003)
            poly('sun', circle(.196, 48, -.010, .055), G['sun'], .0006)
            r = random.Random(9)
            def skyline(y0, lo, hi, m, h_, step):
                x = -w / 2; q = []
                while x < w / 2 - .001:
                    b = min(w / 2, x + r.uniform(*step)); t = r.uniform(lo, hi) * (1 - .35 * max(0, 1 - abs((x + b) / 2) / .2)); q.append(((x + b) / 2, (t + y0) / 2, b - x + .0004, t - y0))
                    if b - x > .026: tops.append(((x + b) / 2, t))
                    x = b
                rects('skyline', q, m, h_)
            tops = []; skyline(-.30, -.135, -.045, G['city2'], .0009, (.018, .040)); tops.clear()
            X = [(.30, -.30), (.268, -.100), (.236, .020), (.204, .098), (.160, .158), (.108, .190), (.076, .206), (.046, .203), (.020, .186), (-.030, .168), (-.085, .160), (-.120, .164), (-.148, .152), (-.163, .130), (-.160, .112), (-.140, .102), (-.100, .103), (-.052, .094), (-.004, .078), (.032, .058), (.022, .040), (-.024, .022), (-.070, -.002), (-.104, -.022), (-.118, -.040), (-.108, -.055), (-.070, -.052), (-.020, -.036), (.026, -.028), (.052, -.055), (.050, -.130), (.020, -.300)]
            X = [(min(x, w / 2), y) for x, y in X]; poly('beast rim', [(max(-w / 2, x - .0045), y + .0045 * (y > -.02)) for x, y in X], G['rim'], .0012); poly('beast', X, G['beast'], .0015)
            I = lambda i: Vector((*X[i], 0))                              # light along the skull and the jaw, the mouth behind the teeth
            for a, b, k_ in ((6, 15, .016), (23, 28, .010)):
                q = [I(i) for i in range(a, b + 1)]; inn = []
                for j in range(len(q)): d = (q[min(j + 1, len(q) - 1)] - q[max(0, j - 1)]).normalized(); n_ = Vector((-d.y, d.x, 0)); inn.append(q[j] + n_ * k_ * sin(pi * (j + .3) / (len(q) - .4)))
                poly('beast light', [tuple(c.xy) for c in q] + [tuple(c.xy) for c in inn[::-1]], G['beastlit'], .0016)
            poly('mouth', [(-.105, .101), (-.052, .094), (-.004, .078), (.032, .058), (.022, .040), (-.024, .022), (-.052, .008), (-.020, .040), (-.030, .070)], G['mouth'], .00135)
            for i in range(9): t = i / 8; x, y = -.146 + .150 * t, .103 - .022 * t * t; poly('tooth', [(x - .0062, y + .002), (x + .0062, y), (x + .001, y - .019 + .008 * t)], G['tooth'], .0018)
            for i in range(7): t = i / 6; x, y = -.104 + .106 * t, -.022 + .050 * t; poly('tooth', [(x - .0056, y - .003), (x + .0052, y + .001), (x - .003, y + .015 - .005 * t)], G['tooth'], .0018)
            poly('eye', [(.030, .158), (.046, .167), (.064, .165), (.070, .156), (.052, .150)], G['rim'], .0018); poly('pupil', [(.049, .151), (.053, .151), (.054, .166), (.050, .166)], G['ink'], .0021); poly('nostril', [(-.136, .144), (-.128, .149), (-.122, .144), (-.130, .141)], G['ink'], .0018)
            for i in range(7): t = i / 6; x, y = .125 + .125 * t, .192 - .200 * t ** 1.3; poly('crest', [(x - .012, y - .006), (x + .016, y - .034), (x + .020 + .004 * (i % 2), y + .010)], G['beast'], .0014)
            for i in range(9): r1 = r.uniform; x, y = .06 + .17 * r1(0, 1), -.10 + .17 * r1(0, 1); poly('hide', [(x, y), (x + .012, y + .004), (x + .020, y + .001), (x + .010, y + .008)], G['frogdark'], .0017)
            skyline(-.30, -.205, -.105, G['city'], .0022, (.026, .058)); wins = []
            for _ in range(420): x, y = r.uniform(-.27, .27), r.uniform(-.245, -.150); wins.append((round(x / .0075) * .0075, round(y / .0105) * .0105, .0032, .0052))
            rects('lit windows', [q for q in sorted(set(wins)) if any(abs(q[0] - x) < .011 and q[1] < t - .010 for x, t in tops) and hash((round(q[0] * 1e4), round(q[1] * 1e4))) % 5 < 3 and not (abs(q[0]) < .20 and q[1] < -.200)], G['citylit'], .0025); rects('ground', [(0, -.335, w, .197)], G['city'], .0028)
            put(letters('HE NEVER LEFT', .360, .0230, G['pale'], TYPE), 0, .398, .0010)
            for d, m, e in ((.0045, 'titleedge', .0032), (0, 'gold', .0037)): title(G[m], d, -.2670 - d, e)
            put(letters('THE SECOND YEEKEND', .400, .0190, G['pale'], TYPE), 0, -.3500, .0032); rects('credits', [(x, y, l, .0062) for y in (-.3735, -.3845) for x, l in ((-.176, .046), (-.128, .034), (-.082, .044), (-.030, .046), (.022, .042), (.068, .034), (.110, .036), (.158, .044))], G['credit'], .0032)
            put(letters('A DINK DONK PICTURE', .180, .0125, G['pale'], TYPE), -.130, -.4085, .0032); plate('rating', [rr(.076, .026, .002, 1), rr(.071, .021, .001, 1)], .0004, G['pale'], 0, .0032).matrix_world = S_(.226, -.4065, 0); put(letters('RATED YEE', .060, .0100, G['pale'], TYPE), .226, -.4065, .0034)


def fridge(G):
    f, s = G['fridge'], G['steel']; u0, u1, v0, v1, z1 = .265, .735, .060, .500, .520; um = (u0 + u1) / 2
    box('fridge', u0, u1, v0, v1, .016, z1, f, bevel=.008, seg=3); box('fridge gasket', u0 + .010, u1 - .010, v1, v1 + .0080, .052, z1 - .014, G['gasket'], bevel=0); box('fridge toe', u0 + .012, u1 - .012, v1 - .002, v1 + .0030, .020, .044, G['foamear'], bevel=.001, seg=1)
    box('fridge door', u0 + .001, u1 - .001, v1 + .0080, v1 + .0500, .050, z1 - .004, f, bevel=.011, seg=3)
    for u in (u0 + .05, u1 - .05): lathe('fridge foot', u, v1 - .04, [(0, 0), (.016, 0), (.014, .016), (0, .016)], G['foamear'], 12)
    box('hinge cap', u1 - .046, u1 - .012, v1 - .012, v1 + .030, z1 - .0035, z1 + .0050, G['foam'], bevel=.002, seg=2)
    extrude('door grip', [(v1 + .0500, z1 - .060), (v1 + .0590, z1 - .058), (v1 + .0600, z1 - .036), (v1 + .0500, z1 - .030)], u0 + .030, u1 - .030, G['boomgray'], .0018, 2)
    with moved(T(um, v1 + .0502, 0) @ UP):
        with moved(S_(.145, .418, 0)): plate('badge', [rr(.074, .015, .003, 2)], .0014, G['foamear'], .0004); put(letters('COLDDONK', .062, .0080, G['raised'], BLACK), 0, 0, .0017)
        with moved(S_(-.085, .270, 0) @ RZ(-.03)):                         # the note
            sheet(G, .150, .190, curl=.010, seed=6); put(letters('THE MILK\nIS MINE', .124, .052, G['marker']), 0, .046, .0015); put(letters('+ sandwich', .100, .020, G['pen']), -.004, -.010, .0015); put(letters('- the janny', .070, .0100, G['pen']), .028, -.052, .0015)
            for x, m in ((-.050, 'pinred'), (.056, 'pinblue')): put(lathe('magnet', 0, 0, [(0, 0), (.0105, 0), (.0110, .002), (.0095, .0052), (0, .0058)], G[m], 16), x, .084, .0012)
        with moved(S_(.112, .300, 0) @ RZ(.07)):                            # pizza slip
            rects('slip', [(0, 0, .085, .150)], G['pinkpaper'], .0009); put(letters('PIZZA', .068, .0190, G['popred'], BLACK), 0, .050, .0013); put(typed(.066, .062, 9, G, 21), 0, -.012, .0013); put(letters('open late', .060, .0100, G['popred'], TYPE), 0, -.060, .0013); put(lathe('magnet', 0, 0, [(0, 0), (.0105, 0), (.0110, .002), (.0095, .0052), (0, .0058)], G['pinyellow'], 16), .004, .070, .0012)
        with moved(S_(.150, .130, .0002) @ RZ(-.20)): poly('sticker', circle(.034, 26), G['pinyellow'], .0004); put(letters('YEE', .050, .024, G['calred'], IMPACT), 0, 0, .0008)
    # coffee machine, cups
    k, g = G['boom'], G['boomgray']; z = z1 + .0002
    with moved(T(.395, .275, z) @ RZ(.10)):
        plate('coffee base', [rr(.176, .220, .028, 5)], .032, k, .004); rod('hot plate', (0, .026, .0322), (0, .026, .0352), .062, G['steel'], 28)
        box('water tank', -.080, .080, -.104, -.044, .0322, .236, k, bevel=.014, seg=3); put(plate('coffee head', [rr(.176, .196, .028, 5)], .064, k, .006), 0, -.010 + 0, .226).matrix_world = S_(0, .010, .226)
        rects('water window', [(0, 0, .010, .120)], G['potglass'], 0).matrix_world = T(.0802, -.075, .130) @ RZ(H) @ UP
        with moved(T(0, .0882, .258) @ UP): put(letters('DINK BREW', .070, .0100, G['raised'], TYPE), 0, 0, .0004)
        lathe('filter cone', 0, .026, [(0, .2010), (.030, .2010), (.052, .2260), (0, .2260)], k, 24)
        with moved(T(0, .026, .0354)):
            lathe('coffee', 0, 0, [(0, 0), (.050, 0), (.060, .008), (.066, .030), (.064, .058), (.0635, .060)], G['coffee'], 28); lathe('pot', 0, 0, [(.0635, .060), (.056, .086), (.046, .108), (.044, .118), (.049, .126)], G['potglass'], 28)
            ring_('pot band', .0445, .0480, .108, .119, G['steel'], 28); lathe('pot lid', 0, 0, [(.047, .124), (.048, .132), (.030, .138), (.010, .139), (.009, .148), (0, .149)], k, 24)
            loft('pot handle', [[P(.62 * r_ + a * .30, .78 * r_ + a * .0 + b, zz) for a, b in ((-.010, -.006), (.010, -.006), (.010, .006), (-.010, .006))] for r_, zz in ((.048, .116), (.080, .118), (.092, .104), (.092, .050), (.084, .036), (.066, .034))], k, True)
    for i in range(6): r_ = .0385; lathe('foam cup', .575, .235, [(r_ - .0030, z + .070 + i * .0085), (r_, z + .0755 + i * .0085), (r_ + .0012, z + .0770 + i * .0085), (r_, z + .0785 + i * .0085)], G['foam'], 13)
    lathe('foam cup', .575, .235, [(0, z), (.0265, z), (.0370, z + .070)], G['foam'], 13); lathe('cup inside', .575, .235, [(.0384, z + .1215), (.0350, z + .0945), (0, z + .0935)], G['foam'], 13)
    with moved(T(.655, .315, z) @ RZ(-.35)): box('sugar', -.034, .034, -.022, .022, 0, .098, G['popwhite'], bevel=.0015, seg=1); [rects('sugar print', [(0, .068, .060, .030)], G['pinblue'], .0004).__setattr__('matrix_world', T(0, .022, 0) @ UP), put(letters('SUGAR', .050, .0130, G['raised'], BLACK)).__setattr__('matrix_world', T(0, .0228, .068) @ UP)]


# ---------------------------------------------------------------- hooks: jacket, lanyard, headphones; the bin
def hook(G, u, z):
    c = G['chrome']; lathe_v('hook plate', u, z, [(0, .0070), (.0150, .0070), (.0150, .0085), (.0110, .0105), (0, .0110)], c, 10); cord('hook', [(u, .0100, z), (u, .034, z - .012), (u, .052, z - .012), (u, .060, z + .010), (u, .058, z + .026)], .0042, c, 6, 3); lathe('hook ball', u, .058, [(0, z + .021), (.0060, z + .024), (.0066, z + .031), (0, z + .036)], c, 8)


ZR = 1.735
def hooks(G):
    a, b = 1.030, 1.650; box('hook rail', a, b, .0015, .0070, ZR - .030, ZR + .030, G['rail'], bevel=.0015, seg=1)
    for u in (a + .018, b - .018): lathe_v('rail screw', u, ZR, [(.0062, .0070), (.0056, .0090), (0, .0098)], G['steel'], 8)
    for u in (1.080, 1.250, 1.4400, 1.5700): hook(G, u, ZR)
    jacket(G, 1.250); lanyard(G, 1.440); phones(G, 1.570)


def jacket(G, uc):
    """The staff's club jacket: wine-red wool, pale sleeves, ribbed collar, cuffs and hem; it hangs by the loop at its neck."""
    zt = ZR + .002; zb = 1.050; n = 72; nz = noise.noise
    def lerp(tab, t):
        for (a, x), (b, y) in zip(tab, tab[1:]):
            if t <= b: q = (t - a) / (b - a); q = q * q * (3 - 2 * q); return x + (y - x) * q
        return tab[-1][1]
    WT = ((0, .052), (.05, .066), (.12, .112), (.20, .140), (.34, .152), (.6, .160), (1, .168)); DT = ((0, .026), (.06, .034), (.20, .046), (.5, .056), (1, .062))
    def pt(t, a, out=0):
        c, s = cos(a), sin(a); front = max(0, s); w, d = lerp(WT, t), lerp(DT, t); x = w * math.copysign(abs(c) ** .80, c); y = d * math.copysign(abs(s) ** .72, s)
        amp = min(1, max(0, (t - .10) / .35)); fold = .0185 * amp * sin(c * 9.5 + 1.1 + 1.3 * sin(t * 3.2)) + .0085 * amp * sin(c * 17 - t * 4) + .010 * nz(Vector((c * 2.4 + 3, s * 1.5, t * 3.0))) * amp          # hanging folds
        pull = .0110 * math.exp(-((abs(c) - .30 - t * 1.3) / .10) ** 2) * max(0, 1 - t / .55) * min(1, t / .10); y += (fold + pull) * (.35 + .65 * front) if s > 0 else 0; x *= 1 + .5 * fold
        z = zt - (zt - zb) * t - .075 * front ** 1.5 * max(0, 1 - t / .22) + .0020 * sin(c * 7) * t                                       # the front of the neck hangs lower
        y += out * s; return P(uc + x + out * c, .070 + y, z)
    A = [2 * pi * i / n for i in range(n)]; ts = [.055 + (.905 - .055) * i / 19 for i in range(20)]
    loft('jacket body', [[pt(t, a) for a in A] for t in ts], G['wool'])
    # ribbed hem and collar: bands standing a little proud, with two pale stripes
    def rib(rows, name):
        for (t0, o0, t1, o1, m) in rows: loft(name, [[pt(t, a, o + (.0011 if i % 2 else 0)) for i, a in enumerate(A)] for t, o in ((t0, o0), (t1, o1))], G[m])
    rib(((.900, .0005, .912, -.003, 'rib'), (.912, -.003, .930, -.004, 'rib'), (.930, -.004, .941, -.004, 'ribpale'), (.941, -.004, .954, -.004, 'rib'), (.954, -.004, .965, -.004, 'ribpale'), (.965, -.004, .994, -.005, 'rib'), (.994, -.005, 1.0, -.012, 'rib')), 'hem')
    rib(((.058, .001, .045, .004, 'rib'), (.045, .004, .032, .006, 'rib'), (.032, .006, .022, .0068, 'ribpale'), (.022, .0068, .004, .007, 'rib'), (.004, .007, -.002, .003, 'rib')), 'collar'); rib(((-.002, .003, .010, -.004, 'rib'),), 'collar edge'); loft('collar inside', [[pt(t, a, -.004 - .006 * (t > .05)) for a in A[::2]] for t in (.0098, .075)], G['lining'])
    hem = [pt(1.0, a, -.012) for a in A[::2]]; mid = sum(hem, Vector()) / len(hem); loft('collar lining', [hem, [mid.lerp(c, .02) + Vector((0, 0, .05)) for c in hem]], G['lining'])      # (seen from the stairs)
    # sleeves
    for s in (-1, 1):
        C_ = [(.070, .064, zt - .058, .028, .030), (.104, .066, zt - .086, .048, .038), (.132, .070, zt - .134, .057, .037), (.152, .078, zt - .205, .056, .032), (.165, .086, zt - .300, .051, .027), (.171, .092, zt - .400, .049, .027), (.170, .092, zt - .500, .044, .026), (.168, .088, zt - .580, .041, .029), (.167, .087, zt - .604, .036, .028)]
        rows = []; m = 18; k = 5; pts = []
        q = [C_[0]] + C_ + [C_[-1]]
        for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
            for i in range(k): t = i / k; pts.append([.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in range(5)])
        pts.append(list(C_[-1]))
        def ring(i, out=0, wr=1):
            u, v, z, r1, r2 = pts[i]; j, l = max(0, i - 1), min(len(pts) - 1, i + 1); d = (P(s * pts[l][0], pts[l][1], pts[l][2]) - P(s * pts[j][0], pts[j][1], pts[j][2])).normalized(); f = Vector((0, -1, 0)); x = f.cross(d).normalized(); f = d.cross(x).normalized(); o = []
            for e in range(m):
                a = 2 * pi * e / m; t_ = i / (len(pts) - 1); w = min(1, i / 6) * min(1, (len(pts) - 1 - i) / 3) * (.0095 * nz(Vector((cos(a) * 1.7 + s * 5, sin(a) * 1.7 + i * .10, i * .24))) + .0060 * (1 - abs(sin(a * 1.5 + i * .16 * s + 1.0))) * sin(a) - .0085 * math.exp(-((t_ - .52 - .05 * sin(a * 2 + s)) / .028) ** 2) - .0072 * math.exp(-((t_ - .64 + .06 * cos(a)) / .026) ** 2) - .0068 * math.exp(-((t_ - .26 + .07 * cos(a) * s) / .03) ** 2) - .0062 * math.exp(-((t_ - .86) / .03) ** 2)); o.append(P(uc + s * u, v, z) + x * cos(a) * (r1 + w + out) + f * sin(a) * (r2 + w + out))
            return o
        L = len(pts); loft('sleeve', [ring(i) for i in range(L)], G['sleeve'])
        u, v, z, r1, r2 = pts[-1]; c36 = [2 * pi * e / 32 for e in range(32)]
        for z0, z1, mt in ((.004, -.014, 'rib'), (-.014, -.022, 'ribpale'), (-.022, -.030, 'rib'), (-.030, -.038, 'ribpale'), (-.038, -.060, 'rib')): loft('cuff', [[P(uc + s * u + (r1 - .004 - .1 * abs(zz + .02) + .0011 * (i % 2)) * cos(a), v + (r2 - .003 - .1 * abs(zz + .02) + .0011 * (i % 2)) * sin(a), z + zz) for i, a in enumerate(c36)] for zz in (z0, z1)], G[mt])
        poly('cuff inside', [(uc + s * u + (r1 - .008) * cos(a), v + (r2 - .007) * sin(a)) for a in c36], G['lining'], 0).matrix_world = Matrix.Translation((0, 0, z - .058)) @ Matrix.Diagonal((1, -1, 1, 1))
    # the front edge with its snaps, a pocket welt each side, the letter on the chest
    edge = [.075 + (.900 - .075) * i / 22 for i in range(23)]; a0 = H + .10; loft('front edge', [[pt(t, a0 + da, o) for da, o in ((.050, .0004), (.044, .0034), (-.044, .0034), (-.050, .0004))] for t in edge], G['wool'], closed=False)
    def on(t, a, out):                                                    # a frame on the cloth: x right, y up, z off it
        c = pt(t, a, out); r = (pt(t, a - .05, out) - pt(t, a + .05, out)).normalized(); up = (pt(t - .02, a, out) - pt(t + .02, a, out)).normalized(); nn = r.cross(up).normalized(); up = nn.cross(r); m = Matrix((r, up, nn)).transposed().to_4x4(); m.translation = c; return m
    for i in range(7): t = .11 + i * .132; place(lathe('snap', 0, 0, [(.0072, 0), (.0068, .0022), (.0040, .0034), (0, .0028)], G['ribpale'], 8), on(t, a0, .0036))
    for a, tl in ((H + .72, -.30), (H - .66, .30)): place(box('pocket welt', -.0065, .0065, -.052, .052, 0, .0030, G['sleeve'], bevel=.0014, seg=2), on(.66, a, .0030) @ RZ(tl))
    for t0, m, s, d in ((.0036, 'ribpale', .060, 0),):
        o = letters('D', s, s, G[m], BLACK); a_ = H - .50; k_ = (pt(.325, a_ - .05) - pt(.325, a_ + .05)).length / .1; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > .022], cuts=1); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
        for v in o.data.vertices: v.co = pt(.325 - v.co.y / (zt - zb), a_ - v.co.x / k_, t0)                                                     # sewn on: it follows the cloth
    place(box('name tag', -.026, .026, -.0075, .0075, 0, .0018, G['raised'], bevel=.0008, seg=1), on(.345, H + .58, .0050)); place(letters('JANNY', .040, .0085, G['ink'], TYPE), on(.345, H + .58, .0050) @ S_(0, 0, .0021))
    cord('hanging loop', [(uc - .016, .046, zt - .018), (uc - .008, .050, zt - .006), (uc, .052, zt - .001), (uc + .008, .050, zt - .006), (uc + .016, .046, zt - .018)], .0020, G['ribpale'], 5, 4)


def lanyard(G, u):
    """A crew pass on its ribbon."""
    z = ZR - .010
    for s, sw in ((-1, .019), (1, .024)): loft('lanyard', [[P(u + s * x - .0065, v, zz), P(u + s * x + .0065, v + .0015 * s, zz)] for x, v, zz in ((0, .0500, z + .0060), (.004, .0535, z + .0015), (.011, .046, z - .030), (sw, .032, z - .110), (sw * .9, .024, z - .200), (.010, .020, z - .285), (.0015, .019, z - .325))], G['ribbon'], closed=False)
    with moved(T(u, .0185, z - .392) @ UP @ RZ(.06)):
        plate('swivel', [slot(0, .055, 0, .068, .0042, n=4)], .0028, G['chrome'], .0005); plate('pass', [rr(.066, .098, .005, 3)], .0016, G['popwhite'], .0003); rects('pass top', [(0, .034, .066, .022)], G['popred'], .0020); put(letters('DINK DONK', .054, .0075, G['raised'], BLACK), 0, .035, .0024)
        rects('pass picture', [(-.013, .001, .030, .034)], G['calsky'], .0020); poly('face', circle(.0078, 12, -.013, .003), G['pinkpaper'], .0023); poly('shoulders', [(-.026, -.015), (0, -.015), (-.004, -.008), (-.013, -.005), (-.022, -.008)], G['calred'], .0023); put(letters('CREW', .050, .0140, G['ink'], BLACK), 0, -.032, .0020); put(typed(.022, .022, 4, G, 3), .018, .002, .0020)


def phones(G, u):
    """Monitor headphones hanging by the band."""
    k = G['foamear']; z = ZR - .0135; r = .076; v = .046
    q = [(u + r * cos(a), v, z - r * 1.12 + r * 1.12 * sin(a)) for a in (pi * i / 18 for i in range(19))]
    loft('headband', [[P(x, y + b, zz) + (P(x, y, zz) - P(u, v, z - r * 1.12)).normalized() * o for b, o in ((-.0120, 0), (.0120, 0), (.0135, .0035), (.0120, .0075), (-.0120, .0075), (-.0135, .0035))] for x, y, zz in q], k, True)
    for s in (-1, 1):
        cord('yoke', [(u + s * r, v, z - r * 1.10), (u + s * (r + .010), v, z - r * 1.35), (u + s * (r + .014), v, z - r * 1.72)], .0028, G['chrome'], 6, 4)
        with moved(T(u + s * (r - .004), v, z - r * 1.78) @ RZ(s * .25) @ RY(s * .16)): lathe_u('ear cup', 0, 0, 0, [(0, .016), (.020, .016), (.030, .012), (.037, .002), (.037, -.006), (.034, -.008)], G['boom'], 18, s); lathe_u('ear cushion', 0, 0, 0, [(.034, -.007), (.039, -.013), (.037, -.023), (.028, -.027), (.020, -.021), (.018, -.012), (0, -.012)], k, 18, s)
    a = 0; x0, z0 = u - r + .002, z - r * 1.78 - .036; pts = [(x0, v, z0 + .006), (x0 + .002, v, z0 - .020)]
    for i in range(48): a = i * pi / 2.5; pts.append((x0 + .004 + .0060 * cos(a), v - .010 + .0060 * sin(a), z0 - .026 - i * .0021))
    cord('curly cord', pts + [(x0 + .006, .034, z0 - .150), (x0 + .008, .032, z0 - .175)], .0013, k, 4, 1); rod('headphone plug', (x0 + .008, .032, z0 - .173), (x0 + .009, .032, z0 - .200), .0045, k, 8); rod('plug tip', (x0 + .009, .032, z0 - .200), (x0 + .010, .032, z0 - .224), .0028, G['brass'], 8)


def bin_(G):
    """The gray tapered bin of the Williamsburg booth: a bag over its rim, last night's popcorn on top."""
    u, v, h = 1.215, .285, .440; R0, R1 = .118, .155
    with moved(T(u, v, 0)):
        lathe('bin', 0, 0, [(0, .0005), (R0 - .006, .0005), (R0, .006), (R1 - .002, h - .040), (R1 + .004, h - .038), (R1 + .004, h - .030), (R1, h - .028), (R1 + .0015, h - .012), (R1 + .010, h - .010), (R1 + .011, h - .002), (R1 + .006, h), (R1 - .004, h - .003), (R1 - .010, h * .80), (0, h * .80)], G['bin'], 40)
        r = random.Random(6); n = 36; A = [2 * pi * i / n for i in range(n)]; j = [r.uniform(-1, 1) for _ in A]
        loft('bin bag', [[Vector((k * cos(a) * (1 + .006 * q * (z < h - .02)), k * sin(a) * (1 + .006 * q * (z < h - .02)), z + (.012 * q if z < h - .03 else .0015 * q))) for a, q in zip(A, j)] for k, z in ((R1 - .012, h * .80), (R1 - .007, h - .002), (R1 + .004, h + .0045), (R1 + .0135, h + .001), (R1 + .0165, h - .018), (R1 + .0125, h - .050))], G['bag'])
        def ball(x, y, z, s, m, seed):                                    # crumpled paper
            bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=s)
            for q in bm.verts: q.co *= 1 + .42 * noise.noise(q.co / s * 1.7 + Vector((seed, 0, 0))) + .16 * noise.noise(q.co / s * 5 + Vector((0, seed, 0)))
            place(from_bm('crumpled paper', bm, G[m]), T(x, y, z))
        for x, y, z, s, m, d in ((-.070, -.050, h - .040, .050, 'paper', 1), (.072, -.062, h - .045, .048, 'old', 2), (-.082, .052, h - .050, .043, 'orangepaper', 3), (.020, -.090, h - .035, .040, 'paper', 5), (.000, .092, h - .058, .045, 'paper', 7)): ball(x, y, z, s, m, d)
        with moved(T(.034, .026, h - .078) @ RZ(.5) @ RX(.30) @ RY(-.36)):  # striped box, fallen over a little
            w0, w1, hh = .040, .055, .142
            for i in range(4):
                with moved(RZ(i * H)):
                    for q in range(7): x0, x1 = -1 + 2 * q / 7, -1 + 2 * (q + 1) / 7; quads('popcorn box', [[Vector((x0 * w0, -w0, 0)), Vector((x1 * w0, -w0, 0)), Vector((x1 * w1, -w1, hh)), Vector((x0 * w1, -w1, hh))]], G['popred' if q % 2 == 0 else 'popwhite']); quads('popcorn box in', [[Vector((x1 * w0, -w0 + .0012, 0)), Vector((x0 * w0, -w0 + .0012, 0)), Vector((x0 * w1, -w1 + .0012, hh)), Vector((x1 * w1, -w1 + .0012, hh))]], G['popwhite'])
                    if i % 2 == 0: poly('popcorn sign', circle(.026, 20), G['popwhite'], 0).matrix_world = T(0, .0482, .076) @ RX(-.105) @ UP; place(letters('POP', .036, .017, G['popred'], BLACK), T(0, .0488, .076) @ RX(-.105) @ UP)
            r = random.Random(2)
            for i in range(15):
                x, y = r.uniform(-.040, .040), r.uniform(-.040, .040); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r.uniform(.0085, .0115))
                for q in bm.verts: q.co *= 1 + .5 * noise.noise(q.co * 130 + Vector((i, 0, 0)))
                place(from_bm('popcorn', bm, G['corn'], smooth=True), T(x, y, hh - .020 + r.uniform(0, .010)))
        with moved(T(-.030, .030, h - .060) @ RX(-.5) @ RY(.65)): lathe('cola cup', 0, 0, [(0, 0), (.026, 0), (.036, .088), (.0385, .089), (.0385, .092), (.0340, .092), (.030, .095), (0, .095)], G['pinblue'], 22); rod('straw', (.008, 0, .094), (.020, .004, .150), .0028, G['popwhite'], 8)
    for x, y, a in ((1.385, .470, .4), (1.075, .490, 2.0), (1.030, .430, 1.0)):                                       # missed
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=.0088)
        for q in bm.verts: q.co *= 1 + .5 * noise.noise(q.co * 130 + Vector((a, 0, 0)))
        place(from_bm('popcorn', bm, G['corn'], smooth=True), T(x, y, .0065))


# ---------------------------------------------------------------- the ladder in the corner
def ladder(G, at=None):
    """A folded four-step ladder on end against a wall: how one gets to the cans on the shelf. (st_stairs puts it at the foot of the stairs.)"""
    al, s = G['ladder'], G['steel']; L, w0, w1 = 1.300, .205, .145; lean = math.radians(5.2)
    with moved((at or T(1.592, .300, .004) @ RZ(-H)) @ RX(-lean)):                 # here: x along the wall, y (v) toward the room's left, z up
        half = lambda z: w0 + (w1 - w0) * z / L
        def rail(s_, v0, v1, z0, z1, t, m):
            a, b = half(z0), half(z1); lo, hi = [P(s_ * x, v, z0) for x, v in ((a, v0), (a - t, v0), (a - t, v1), (a, v1))], [P(s_ * x, v, z1) for x, v in ((b, v0), (b - t, v0), (b - t, v1), (b, v1))]
            bm = bmesh.new(); A, B = [bm.verts.new(c) for c in lo], [bm.verts.new(c) for c in hi]; bm.faces.new(A); bm.faces.new(B); [bm.faces.new((A[i], A[(i + 1) % 4], B[(i + 1) % 4], B[i])) for i in range(4)]; from_bm('ladder rail', bm, m, bevel=.0015, seg=1)
        for q in (-1, 1):
            rail(q, .003, .009, .010, L - .040, .0250, al); rail(q, -.045, .003, .010, L - .040, .0030, al); rail(q, -.045, -.040, .010, L - .040, .0180, al); rail(q, -.082, -.052, .020, L - .070, .0200, al)
            for v0, v1, z0 in ((-.048, .012, 0), (-.086, -.048, .006)): x = q * (half(0) - .012); box('ladder foot', x - .018, x + .018, v0, v1, z0, z0 + .042, G['foamear'], bevel=.004, seg=1)
        for i in range(4):
            z = .250 + i * .255; h = half(z) - .0035
            extrude('tread', [(-.072, z), (.018, z), (.018, z - .020), (.0145, z - .020), (.0145, z - .003), (-.069, z - .003), (-.069, z - .016), (-.072, z - .016)], -h, h, al, .0008, 1); rects('tread ribs', [(0, .060 - .011 * j, 2 * h - .02, .0030) for j in range(6)], G['case'], 0).matrix_world = T(0, .036, z + .0004)
            for q in (-1, 1): box('tread brace', q * (h - .003) - .0015, q * (h - .003) + .0015, -.040, .0028, z - .060, z - .0205, al, bevel=0); lathe_v('rivet', q * (half(z - .03) - .012), z - .030, [(.0048, .0090), (.0040, .0114), (0, .0122)], s, 8)
        for z in (.30, .72, 1.10): h = half(z) - .002; box('rear brace', -h, h, -.079, -.074, z, z + .026, al, bevel=.001, seg=1)
        box('ladder top', -w1 - .024, w1 + .024, -.090, .030, L - .042, L, G['ladderred'], bevel=.007, seg=3); rects('top grip', [(0, .036 - .012 * j, 2 * w1 - .03, .0040) for j in range(5)], G['foamear'], 0).matrix_world = T(0, 0, L + .0004)
        with moved(T(0, .0302, L - .021) @ UP): put(letters('NOT A STEP', .150, .0135, G['raised'], TYPE), 0, 0, .0004)
        for q in (-1, 1): box('spreader', q * .118 - .006, q * .118 + .006, -.050, -.046, .66, .98, s, bevel=.0008, seg=1)


def lights():
    """The clamp lamp over the cork board."""
    l = bpy.data.lights.new('board lamp', 'SPOT'); l.energy = 17; l.color = (1, .76, .47); l.spot_size = math.radians(118); l.spot_blend = .7; l.shadow_soft_size = .022
    o = bpy.data.objects.new('board lamp', l); kit.COL.objects.link(o); b = P(*LAMP); aim = (P(-.560, .010, 1.60) - b).normalized(); o.matrix_world = frame(XM, F, ZW) @ Matrix.Translation(b + aim * .064) @ aim.to_track_quat('-Z', 'Y').to_matrix().to_4x4(); o.visible_camera = False


def settle(objs, W, k, eyes=None, name='dressing '):
    """One mesh per material, without the faces that neither a visitor nor a lamp can see."""
    from mathutils.bvhtree import BVHTree
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); bm = bmesh.new(); mats, count = [], {}; names = bm.faces.layers.int.new('n'); ids = []
    for o in objs:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg); me.transform(o.matrix_world)
        if o.matrix_world.determinant() < 0: me.flip_normals()
        m = o.data.materials[0]; n = len(bm.faces)
        if m not in mats: mats.append(m)
        if me.polygons and me.polygons[0].use_smooth: me.set_sharp_from_angle(angle=math.radians(44))
        bm.from_mesh(me); bm.faces.ensure_lookup_table(); i = mats.index(m); bpy.data.meshes.remove(me); s = o.name.split('.')[0]; ids.append(s)
        for f in bm.faces[n:]: f.material_index = i; f[names] = len(ids) - 1
    tree = BVHTree.FromBMesh(bm); eyes = [P(*q) for q in eyes or ((0, 1.7, 1.62), (-1.4, 1.1, 1.62), (-.75, .95, 1.62), (0, .95, 1.62), (.70, .95, 1.62), (1.10, .85, 1.62), (-3.05, 1.45, 1.55), (-2.0, 1.6, 1.62), (.6, 2.8, 1.62), (-3.0, 3.6, 1.62), (-.9, 3.4, 1.62), (-1.1, 1.0, 1.10), (0, 1.1, 1.10), (.9, 1.0, 1.10), (.55, .80, 1.45), (-.5, .85, 1.9), (1.25, .80, 1.90), (.95, 1.3, 1.78), (-2.58, 1.32, 2.57), (-.75, 3.85, 2.57), *STAIRS)]; drop = []
    for f in bm.faces:
        n, c, seen = f.normal, f.calc_center_median(), False; pts = [c] + [v.co.lerp(c, .08) for v in f.verts]
        if len(f.verts) == 4 and f.calc_area() > .004: a, b_, c_, d_ = (v.co for v in f.verts); pts += [a.lerp(b_, (i + .5) / 9).lerp(d_.lerp(c_, (i + .5) / 9), (j + .5) / 9) for i in range(9) for j in range(9)]
        for e in eyes:
            if n.dot(e - c) <= 0: continue
            for q in pts:
                d = e - q; L = d.length; d /= L
                if tree.ray_cast(q + n * 2e-4 + d * 1e-4, d, L - .02)[0] is None: seen = True; break
            if seen: break
        if not seen and not ids[f[names]].startswith('collar '): drop.append(f)
    bmesh.ops.delete(bm, geom=drop, context='FACES')
    for f in bm.faces: s = ids[f[names]]; count[s] = count.get(s, 0) + len(f.verts) - 2
    print('TEXT', sum(v for q, v in count.items() if q.startswith('text')), 'PARTS', sum(count.values()), sorted(count.items(), key=lambda q: -q[1])[:45]); lo = [min(v.co[i] for v in bm.verts if v.link_faces) for i in range(3)]; hi = [max(v.co[i] for v in bm.verts if v.link_faces) for i in range(3)]; print('FOOTPRINT x %.3f %.3f  z %.3f %.3f  top %.3f' % (XM + lo[0], XM + hi[0], ZW - hi[1], ZW - lo[1], hi[2]))
    bm.transform(W)
    for o in objs: bpy.data.objects.remove(o)
    for i, m in enumerate(mats):
        q = bm.copy(); bmesh.ops.delete(q, geom=[f for f in q.faces if f.material_index != i], context='FACES')
        if q.faces:
            for f in q.faces: f.material_index = 0
            me = bpy.data.meshes.new(name + m.name); q.to_mesh(me); me.materials.append(m); o = bpy.data.objects.new(me.name, me); kit.COL.objects.link(o); k.fix(o)
        q.free()
    bm.free()


BACK = (10.835, 10.475)                                                  # back wall: page x of u = 0 for the fridge and for the bin


def build(M):
    k = Kit90(M, 'wall1', {}); G = materials(M); done = set(kit.COL.objects)
    def group(m, eyes=None):
        new = [o for o in kit.COL.objects if o not in done]; settle(new, m, k, eyes); done.clear(); done.update(kit.COL.objects)
    with moved(T(-.170)): reels(G)                                        # close to the desk: the way to the stairs stays open
    with moved(T(-.285)): rectifier(G); stereo(G)
    board(G); outlet(G); poster(G); hooks(G); group(frame(XM, F, ZW))
    fridge(G); group(frame(BACK[0], F, 20.4, pi), [(.5, 1.5, 1.62), (.5, .85, 1.62), (-.4, 1.0, 1.62), (1.4, 1.0, 1.62), (1.5, 2.4, 1.62), (-.8, 2.4, 1.62), (.5, 3.2, 1.55), (.5, 1.1, 1.1), (1.3, 3.9, 1.55), (.2, .8, 1.3), (1.2, .7, 1.4)])
    bin_(G); group(frame(BACK[1], F, 20.495, pi), [(1.2, 1.6, 1.62), (1.2, .9, 1.62), (.3, 1.0, 1.62), (2.2, 1.0, 1.62), (2.4, 2.4, 1.62), (0, 2.4, 1.62), (1.2, 3.4, 1.55), (1.2, 1.2, 1.1)])
    return {}
