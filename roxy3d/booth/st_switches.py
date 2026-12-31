"""Station "switches" on the window wall between the desk's PC and the cork board: the booth's own lights, five levels from fully lit to
a dark room for the show. A five-gang ivory plate on a shallow steel surface box, conduit straight up into the ceiling, five square keys
that light up, blue label tape, a note in marker on masking tape. Owner, 31 Dec 2026: "some light switches in the wall that will alternate
between five different levels of lighting in the room from fully lit up like it is right now to fully obscure like when there's a movie playing"."""
import bpy, bmesh, math
from mathutils import Matrix, Vector
import parts as p
from parts import P, box, from_bm, add, metal, plain
from parts90 import Kit90, TAPE
from st_shows import bold_line, flats, hoop, dome, HAND
import kit

F, TOP = 4.2, 6.95
XC, YC, ZW = 11.30, F + 1.355, 15.1                      # middle of the plate (clear of the monitor as seen from the chair, over the rectifier's junction box); the wall's face
W, Hh, D = .340, .206, .044                              # plate, depth of the box behind it
PITCH, KEY = .0635, .0320                                # five gangs, the lit part of a key
VK, VT = -.0150, .0305                                   # middle of the keys and of the tapes under them
NAMES = ('full', 'work', 'half', 'low', 'show')


def ivory(name):
    """Ivory enamel: yellowed, gray from fingers around the keys, chipped to the metal at the edges."""
    m = p.paint(name, (.455, .400, .285), .42, wear=.9, radius=.005, dirt=.22, grime=.55, metal=(.30, .27, .23), coat=.1); nt = m.node_tree; b = nt.nodes['Principled BSDF']; M_ = lambda op, a, c=0: p._math(nt, op, a, c)
    s = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(nt.nodes.new('ShaderNodeNewGeometry').outputs['Position'], s.inputs[0]); near = 0
    for i in range(5):                                   # full and show are pressed most
        dx, dz = M_('SUBTRACT', s.outputs[0], XC + (i - 2) * PITCH + .004), M_('MULTIPLY', M_('SUBTRACT', s.outputs[2], YC - VK - .006), .85)
        near = M_('MAXIMUM', near, p._range(nt, M_('SQRT', M_('ADD', M_('MULTIPLY', dx, dx), M_('MULTIPLY', dz, dz))), .018, .041, (.80, .5, .42, .5, .85)[i], 0))
    old = b.inputs['Base Color'].links[0].from_socket; hand = M_('MULTIPLY', near, p._range(nt, p._noise(nt, 60, 5, None, .6), .30, .62, .25, 1))
    nt.links.new(p._mix(nt, hand, old, (.120, .092, .058)), b.inputs['Base Color']); b.inputs['Specular IOR Level'].default_value = .3; return m


def rounded(w, d, r, n=3):
    q = []
    for su, sv, a0 in ((1, -1, -math.pi / 2), (1, 1, 0), (-1, 1, math.pi / 2), (-1, -1, math.pi)): q += [(su * (w / 2 - r) + r * math.cos(a0 + math.pi / 2 * i / n), sv * (d / 2 - r) + r * math.sin(a0 + math.pi / 2 * i / n)) for i in range(n + 1)]
    return q


def shell(name, rows, mat, close=True, smooth=True):
    """Outlines [(points, h)] joined from the first to the last; `close` fans the last one shut."""
    bm = bmesh.new(); R = [[bm.verts.new(P(x, y, h)) for x, y in q] for q, h in rows]; n = len(R[0])
    for A, B in zip(R, R[1:]):
        for i in range(n): j = (i + 1) % n; bm.faces.new((A[i], A[j], B[j], B[i]))
    if close: bm.faces.new(R[-1])
    me = bpy.data.meshes.new(name); bm.normal_update(); bm.to_mesh(me); bm.free()
    if sum(f.normal.z * f.area for f in me.polygons) < 0: me.flip_normals()
    o = add(name, me, mat, smooth=smooth)
    if smooth: me.set_sharp_from_angle(angle=math.radians(38))
    return o


def key(f, G, name, u, v, s=KEY):
    """The show rack's lit key, thicker: a black collar and a milky cap with a hollow for the finger."""
    M, t, e = G, f.top, s / 2
    f.fix(shell('collar', [(rounded(q, q, r), h) for q, r, h in ((s + .0125, .0040, 0), (s + .0125, .0040, .0062), (s + .0100, .0032, .0078), (s + .0026, .0022, .0078), (s + .0014, .0018, .0066), (s + .0014, .0018, .0002))], M['plastic'], close=False), u, v, t)
    q = f.pivot(name, u, v, t, r=s * .90, top=.0125, kind='lens', travel=.0036, w=s)
    f.mov(shell(name, [(rounded(s * k, s * k, r), h) for k, r, h in ((1, .0020, .0004), (1, .0020, .0108), (.975, .0024, .0120), (.90, .0030, .0125), (.66, .0050, .0119), (.36, .0055, .0115))], M['lens']), name, q)


def tape(f, s, u, v, w, h, cap):
    """Blue label tape, its white capitals heavy and tall enough to read from the middle of the room."""
    M = f.k.M; q = ((u * 53 + v * 17) % 1 - .5) * .035; f.fix(box('tape', -w / 2, w / 2, -h / 2, h / 2, 0, .0008, M['tape'], bevel=0), u, v, f.top, q); bold_line(f, s, u, v, cap, M['raised'], w - .0075, f.top + .0008, q, TAPE, .010, .92)


def build(M):
    PIV = {}; k = Kit90(M, 'wall1', PIV); f = k.face(XC, YC, ZW, 'front')
    G = dict(M, ivory=ivory('switch plate ivory'), can=metal('surface box', (.36, .365, .37), .48, (.24, .235, .23), 0, .12), emt=metal('switch conduit', (.46, .47, .48), .38, (.26, .26, .26)),
             note=plain('switch note tape', (.66, .53, .29), .85, vary=.16), marker=plain('switch marker', (.010, .010, .014), .6))
    M = G; f.k.M = G
    # the box, a knock-out in each side, the conduit
    bw, bh = W / 2 - .008, Hh / 2 - .008; f.box('surface box', -bw, bw, -bh, bh, -.001, D, G['can'], bevel=.0030, seg=2)
    for s in (-1, 1):
        for v in (-.045, .045):
            q = f.mat(s * (bw + .0002), v, D * .52) @ Matrix.Rotation(s * math.pi / 2, 4, 'Y')
            for prof in ([(.0125, 0), (.0118, .0007), (.0106, .0007), (.0100, 0)],):
                o = hoop(f, prof, G['can'], 0, 0, 0, 16, 'knock-out'); o.matrix_world = q
    c, r = .0265, .0108; y0, y1 = -bh, -(TOP + .001 - YC)                 # v runs down: the ceiling is at y1
    up = lambda v: f.mat(0, v, c) @ Matrix.Rotation(-math.pi / 2, 4, 'X') # local z up the wall
    def turned(name, v, prof, seg, mat='emt', flat=False):
        o = hoop(f, prof, G[mat], 0, 0, 0, seg, name); o.matrix_world = up(v); g = max(o.data.polygons, key=lambda g: g.area)
        if name == 'conduit' and g.normal.xy.dot(g.center.xy) < 0: o.data.flip_normals()
        if flat: o.data.shade_flat()
    turned('conduit', y0, [(r, 0), (r, y0 - y1)], 14)
    turned('connector nut', y0, [(.0195, 0), (.0195, .0070), (.0135, .0082)], 6, flat=True); turned('connector', y0, [(.0140, .0075), (.0140, .0290), (.0108, .0305)], 14)
    turned('coupling', y0 - .800, [(r, -.001), (.0136, 0), (.0136, .046), (r, .047)], 14); turned('ceiling ring', y1, [(r, -.0085), (.0150, -.0080), (.0260, -.0035), (.0265, .001)], 18)
    for v in (y0 - .018, y0 - .790, y0 - .768): f.box('set screw', -.0030, .0030, v - .0030, v + .0030, c + .0125, c + .0165, G['steel'], bevel=.0008, seg=1)
    for v in (y0 - .240, y0 - 1.180):                                     # one-hole straps
        turned('strap', v, [(r, -.0085), (.0128, -.0085), (.0128, .0085), (r, .0085)], 14); f.box('strap foot', .0110, .0400, v - .0085, v + .0085, 0, .0030, G['emt'], bevel=.0007, seg=1); f.box('strap web', .0100, .0128, v - .0085, v + .0085, 0, c, G['emt'], bevel=0)
        dome(f, [(.0055, 0), (.0050, .0022), (0, .0034)], G['steel'], .0275, v, .0030, 9, 'strap screw')
    # the plate: pressed steel with a rolled edge
    f.fix(shell('plate', [(rounded(W - q, Hh - q, a), h) for q, a, h in ((.0006, .0060, D - .0040), (0, .0060, D + .0008), (.0022, .0052, D + .0030), (.0060, .0040, D + .0040))], G['ivory']), 0, 0, 0); f.top = D + .0040
    for i, n in enumerate(NAMES):
        u = (i - 2) * PITCH; key(f, G, 'Booth lights: ' + n, u, VK); tape(f, n.upper(), u, VT, .0590, .0255, .0148)
        for v in (-.0495, .0535):                                         # each gang has its two screws
            a = (u * 37 + v * 91 + i * 1.9) % 3.1; dome(f, [(.0046, .0001), (.0036, .0014), (0, .0019)], G['steel'], u, v, f.top, 10, 'screw'); flats(f, [(-.0036, .0036, -.0006, .0006)], G['dark'], f.top + .0017, 'slot', u, v, a)
    tape(f, 'BOOTH LIGHTS', -.004, -.0770, .1900, .0270, .0160)
    jag = (.0014, -.0008, .0010, -.0012, .0006, -.0003); e, d, q, v, u = .1290, .0133, -.016, .0795, .008; m = len(jag) - 1          # the note, torn by hand
    flats(f, [[(e + jag[j], -d + 2 * d * j / m) for j in range(m + 1)] + [(-e + jag[-1 - j], d - 2 * d * j / m) for j in range(m + 1)]], G['note'], f.top + .0002, 'note', u, v, q); bold_line(f, 'SHOW ON = LIGHTS OFF', u, v, .0145, G['marker'], .238, f.top + .0004, q, HAND, .012, 1)
    return PIV
