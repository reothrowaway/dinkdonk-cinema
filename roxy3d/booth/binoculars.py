"""Binoculars on a hook beside the window (owner, 31 Dec 2026): the page takes them to the eyes. Porro prism, 1990s black rubber armour.
They hang with the eyepieces up; the pivot is the middle of the body, axis upward (the page turns them by 90 degrees to look through)."""
import bpy, bmesh, math
from mathutils import Matrix, Vector
from parts import *
import kit

AT = (10.640, 5.905, 15.158)


def build(M, near):
    x0, y0, z0 = AT; PIV = {'Binoculars': dict(x=x0, y=y0, z=z0, ry=0, lean=0, face='wall', kind='grab', r=.095, top=0)}
    m = frame(x0, y0, z0)
    def mov(o): o['atlas'] = 'controls'; o['part'] = 'Binoculars'; return place(o, m)
    rub = paint('armour rubber', (.0125, .0128, .0135), .62, crinkle=.75, wear=.35, metal=(.05, .05, .052)); blk, chrome = M['black'], M['chrome']
    coat = plain('coated lens', (.030, .012, .055), .06, coat=1, vary=.2); white = M['print']; orange = plain('orange ring', (.62, .17, .012), .4)
    for s in (-1, 1):
        a, b = s * .0530, s * .0335                                        # objective axis, eyepiece axis
        mov(lathe('objective', a, 0, [(0, -.0800), (.0255, -.0800), (.0262, -.0860), (.0290, -.0868), (.0300, -.0850), (.0300, -.0660), (.0292, -.0640), (.0292, -.0600), (.0300, -.0585), (.0296, -.0440), (.0262, -.0180), (.0245, -.0100), (0, -.0100)], rub, 56))
        for h in (-.0800, -.0765, -.0730, -.0695): mov(lathe('grip ring', a, 0, [(.0296, h), (.0309, h + .0008), (.0309, h + .0018), (.0296, h + .0026)], rub, 56))
        mov(lathe('front lens', a, 0, [(0, -.0812), (.012, -.0808), (.0248, -.0798), (.0248, -.0790), (0, -.0790)], coat, 48))
        # prism housing: a rounded block that carries the light from one axis to the other
        bm = bmesh.new(); rows = []; n = 48
        for h, k in ((-.0140, .90), (-.0105, 1), (.0290, 1), (.0325, .90)):
            r = []
            for i in range(n):
                t = 2 * math.pi * i / n; c, q = math.cos(t), math.sin(t); r.append(bm.verts.new(P((a + b) / 2 + .0375 * k * math.copysign(abs(c) ** .62, c), .0265 * k * math.copysign(abs(q) ** .62, q), h)))
            rows.append(r)
        for A, B in zip(rows, rows[1:]):
            for i in range(n): bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
        bm.faces.new(rows[0]); bm.faces.new(rows[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); mov(from_bm('prism housing', bm, rub, smooth=True, angle=50))
        mov(lathe('housing cap', b, 0, [(0, .0325), (.0225, .0325), (.0225, .0352), (.0205, .0365), (0, .0365)], blk, 44))
        mov(lathe('eyepiece', b, 0, [(0, .0360), (.0150, .0360), (.0150, .0540), (.0168, .0548), (.0168, .0600), (.0150, .0608), (.0150, .0640), (0, .0640)], blk, 44))
        for i in range(30): t = i * math.pi / 15; mov(rod('knurl', (b + .0168 * math.cos(t), .0168 * math.sin(t), .0550), (b + .0168 * math.cos(t), .0168 * math.sin(t), .0598), .0009, blk, 6))
        mov(lathe('eyecup', b, 0, [(.0110, .0700), (.0110, .0660), (.0160, .0630), (.0185, .0640), (.0205, .0790), (.0200, .0815), (.0180, .0820), (.0168, .0800), (.0135, .0700)], rub, 48)); mov(lathe('eye lens', b, 0, [(0, .0672), (.0112, .0668), (.0112, .0655), (0, .0655)], coat, 32))
        mov(lathe('ring', b, 0, [(.0151, .0385), (.0158, .0390), (.0158, .0400), (.0151, .0405)], orange, 40))
        for h in (.004, .018): mov(place(screw(0, 0, 0, chrome, .0030), Matrix.Translation(P(a + s * .0040, .0263, h)) @ Matrix.Rotation(-math.pi / 2, 4, 'X')))
        mov(box('strap lug', a + s * .0250 - .0035, a + s * .0250 + .0035, -.0030, .0030, .0200, .0300, blk, bevel=.0015, seg=2)); mov(tube('strap ring', [(a + s * (.0300 + .0055 * math.cos(t)), 0, .0290 + .0055 * math.sin(t)) for t in [2 * math.pi * i / 16 for i in range(17)]], .0010, chrome, seg=8, bez=False))
    # bridge, hinge, focus wheel
    mov(rod('hinge', (0, 0, -.0330), (0, 0, .0400), .0068, blk, 28)); mov(lathe('focus wheel', 0, 0, [(0, .0400), (.0125, .0400), (.0132, .0410), (.0132, .0560), (.0125, .0570), (0, .0570)], blk, 40))
    for i in range(26): t = i * 2 * math.pi / 26; mov(rod('wheel rib', (.0132 * math.cos(t), .0132 * math.sin(t), .0415), (.0132 * math.cos(t), .0132 * math.sin(t), .0555), .0011, blk, 6))
    for h in (-.0260, .0230): mov(box('bridge', -.0360, .0360, -.0055, .0055, h - .0045, h + .0045, blk, bevel=.0025, seg=3))
    t = label('binocular print', ['7 x 50  FIELD 7.1', 'DINK DONK OPTICAL'], .040, .0085, white, .0002); mov(place(t, Matrix.Translation(P(.0440, .0267, .0110)) @ Matrix.Rotation(math.pi / 2, 4, 'X')))
    # the strap, hung over the hook
    hook = .1420
    for s in (-1, 1):
        e = s * .0835; pts = [(e, 0, .0345), (e * .98, -.002, .060), (e * .70, -.008, .100), (e * .30, -.012, .1330), (e * .05, -.010, hook + .0030)]; line = []
        w = [pts[0]] + pts + [pts[-1]]
        for A, B, C_, D_ in zip(w, w[1:], w[2:], w[3:]):
            for i in range(8): q = i / 8; line.append([.5 * (2 * B[k] + (C_[k] - A[k]) * q + (2 * A[k] - 5 * B[k] + 4 * C_[k] - D_[k]) * q * q + (3 * B[k] - A[k] - 3 * C_[k] + D_[k]) * q ** 3) for k in range(3)])
        line.append(pts[-1]); bm = bmesh.new(); rows = [[bm.verts.new(P(u, v - .0065, h)), bm.verts.new(P(u, v + .0065, h))] for u, v, h in line]
        for A, B in zip(rows, rows[1:]): bm.faces.new((A[0], A[1], B[1], B[0]))
        o = from_bm('strap', bm, plain('nylon strap', (.016, .016, .018), .8, vary=.35), smooth=True); k = o.modifiers.new('t', 'SOLIDIFY'); k.thickness = .0014; mov(o)
        mov(box('slider', e * .965 - .0065, e * .965 + .0065, -.0095, .0065, .0660, .0760, blk, bevel=.0012, seg=2))
    # the hook on the wall stays
    near(box('hook plate', x0 - .014, x0 + .014, 15.098, 15.103, y0 + hook - .034, y0 + hook + .022, M['steel'], bevel=.002, seg=2))
    for h in (-.026, .014): near(screw(x0, 15.103, y0 + hook + h, M['chrome'], .0036, 'v'))
    near(tube('hook', [(x0, 15.102, y0 + hook - .010), (x0, 15.128, y0 + hook - .012), (x0, 15.150, y0 + hook - .006), (x0, 15.160, y0 + hook + .012)], .0036, M['steel'], seg=12))
    lab = label('sign', ['PUT THEM BACK'], .070, .016, M['raised'], .0004, 'C:/Windows/Fonts/bahnschrift.ttf', 1); near(box('sign tape', x0 - .047, x0 + .047, 15.1015, 15.1022, y0 + hook + .036, y0 + hook + .057, M['tape'], bevel=.0002, seg=1))
    near(place(lab, Matrix.Translation(P(x0, 15.1026, y0 + hook + .0465)) @ Matrix.Rotation(math.pi / 2, 4, 'X')))
    return PIV
