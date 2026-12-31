"""Station LENSES (left wall, z 17.15-18.60): the lens bench. A steel cabinet carries a sloped lens and effects console (17 controls and the
display), behind it on the shelf a three-lens turret and a slide projector; on the wall an open steel cabinet with the house's lenses and a
pegboard with aperture plates, a color wheel and gel frames.
Rests on (standby/roxy3d/booth172/research): SLSquare31 (sloped console with end plates), P-091 (gray panels, yellow pointers), W-daters (putty
pigeonholes with blue tape and marker), W-smrewind (dark steel bench), B-000002020003 and W-machines (slide projectors), P-058 (big lens in its
holder, cloth); lens shapes: in70mm.com/dp70/library/lenses (green with gold lines, blue prismatic scope, black with white engraving).
Own axes: u right along the wall as the viewer sees it, w out of the wall, h above the floor; page x = 4.4 + w, z = ZC - u."""
import bpy, bmesh, math, random
from mathutils import Matrix, Vector
from parts import *
from parts import _nodes, _mix, _noise, _range, _math
from parts90 import Kit90, Face, TURN, HV, LABEL, TAPE
import kit

F, ZC = 4.2, 17.875
B = frame(4.4, F, ZC, HV)
LEAN, CW, CH = .90, .452, 1.0205                                           # the console's slope: middle of its face
SHELF = 1.130                                                              # the ledge behind it
CU0, CU1, CB, CT, CD = -.712, .150, 1.478, 2.125, .225                     # lens cabinet: ends, bottom, top, depth
PU0, PU1, PB, PT = .228, .716, 1.478, 2.165                                # pegboard
T1, T2 = 1.668, 1.814                                                      # the cabinet's two shelves (upper faces)
WHEEL = (.358, 2.020)
TO_VIEWER = Matrix.Rotation(HV, 4, 'X')                                    # a thing built along its axis, laid down with its front to the room
MARKER = 'C:/Windows/Fonts/segoeprb.ttf'


def coated(name, a, b, deep=(.010, .006, .020)):
    """Coated glass for a baked picture: the reflections are painted by where the curved front looks, not by the eye."""
    m, nt, p = _nodes(name); s = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(nt.nodes.new('ShaderNodeNewGeometry').outputs['Normal'], s.inputs[0]); y, z = s.outputs['Y'], s.outputs['Z']
    band = lambda v, lo, hi, e: _math(nt, 'MULTIPLY', _range(nt, v, lo, lo + e), _range(nt, v, hi, hi + e, 1, 0))
    k = lambda c, q: tuple(x * q for x in c); d = _math(nt, 'SQRT', _math(nt, 'ADD', _math(nt, 'MULTIPLY', y, y), _math(nt, 'MULTIPLY', z, z)))      # 0 in the middle, .33 at the rim
    col = _mix(nt, _range(nt, z, -.25, .30), deep, k(a, .11)); col = _mix(nt, band(d, .196, .216, .010), col, k(a, .20)); col = _mix(nt, _range(nt, d, .23, .33, 0, .85), col, (.003, .003, .005))
    col = _mix(nt, _math(nt, 'MULTIPLY', band(z, .125, .195, .020), band(y, -.20, .10, .03)), col, k(a, .80))        # the lamp over the bench
    col = _mix(nt, _math(nt, 'MULTIPLY', band(z, -.205, -.145, .025), band(y, -.06, .15, .04)), col, k(b, .42))       # its ghost from the back element
    col = _mix(nt, _math(nt, 'MULTIPLY', band(z, .030, .058, .012), band(y, .085, .125, .012)), col, tuple(min(1, c + .15) for c in a))
    nt.links.new(col, p.inputs['Base Color']); nt.links.new(col, p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = .10
    p.inputs['Roughness'].default_value = .12; p.inputs['Coat Weight'].default_value = .4; return m


def pegged(name, color, s=.0254):
    """Painted hardboard with its holes, one inch apart, drawn by place (468 of them would cost more triangles than the lenses)."""
    m = paint(name, color, .55, wear=.35, dirt=.4, grime=.35); nt = m.node_tree; p = nt.nodes['Principled BSDF']; q = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(nt.nodes.new('ShaderNodeNewGeometry').outputs['Position'], q.inputs[0])
    nu, nh = int((PU1 - PU0 - .05) / s), int((PT - PB - .05) / s); y0, z0 = -ZC + (PU0 + PU1 - nu * s) / 2, F + (PB + PT - nh * s) / 2      # Blender's y = -z of the page = u - ZC
    near = lambda v, o: _math(nt, 'SUBTRACT', _math(nt, 'PINGPONG', _math(nt, 'SUBTRACT', v, o), s / 2), 0)
    a, b = near(q.outputs['Y'], y0), near(q.outputs['Z'], z0); d = _math(nt, 'SQRT', _math(nt, 'ADD', _math(nt, 'MULTIPLY', a, a), _math(nt, 'MULTIPLY', b, b)))
    was = p.inputs['Base Color'].links[0].from_socket; rim = _mix(nt, _range(nt, d, .0032, .0046), tuple(c * .55 for c in color), was)
    nt.links.new(_mix(nt, _range(nt, d, .0028, .0033), (.006, .006, .007), rim), p.inputs['Base Color']); return m


# ---- lean shapes: this station shows a lot of small things, so round ones have no hidden caps and lettering is flat ----
def disc(name, c, r, mat, n=20):                                                # a flat round, facing the room
    bm = bmesh.new(); bm.faces.new([bm.verts.new(P(c[0] + r * math.cos(2 * math.pi * i / n), c[1], c[2] + r * math.sin(2 * math.pi * i / n))) for i in range(n)]); o = from_bm(name, bm, mat); o.data.flip_normals() if o.data.polygons[0].normal.y > 0 else None; return o


def shaded(name, bm, mat, angle=42):
    me = bpy.data.meshes.new(name); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); o = kit.add(name, me, mat, smooth=True); me.set_sharp_from_angle(angle=math.radians(angle)); return o


def lathe(name, u, v, prof, mat, seg=20):
    """prof = [(radius, z)], from the bottom outward and up; open where it starts and ends."""
    bm = bmesh.new(); rows = []
    for r, z in prof: rows.append([bm.verts.new(P(u, v, z))] if r < 1e-6 else [bm.verts.new(P(u + r * math.cos(2 * math.pi * i / seg), v + r * math.sin(2 * math.pi * i / seg), z)) for i in range(seg)])
    for a, b in zip(rows, rows[1:]):
        for i in range(seg):
            j = (i + 1) % seg; q = list(dict.fromkeys((a[i % len(a)], a[j % len(a)], b[j % len(b)], b[i % len(b)])))
            if len(q) > 2: bm.faces.new(q)
    o = shaded(name, bm, mat); me = o.data                                    # (an open shape: faces must look outward)
    c = sum((q.normal.dot(Vector((q.center.x - u, q.center.y + v, 0))) * q.area for q in me.polygons if abs(q.normal.z) < .5), 0)
    if c < 0: me.flip_normals()
    return o


def rod(name, a, b, r, mat, seg=10, r2=None):
    """A round bar from a to b with a cap on b only."""
    a, b = P(*a), P(*b); q = (b - a).to_track_quat('Z', 'Y'); r2 = r if r2 is None else r2; bm = bmesh.new()
    A, B_ = ([bm.verts.new(c + q @ Vector((k * math.cos(2 * math.pi * i / seg), k * math.sin(2 * math.pi * i / seg), 0))) for i in range(seg)] for c, k in ((a, r), (b, r2)))
    for i in range(seg): bm.faces.new((A[i], A[(i + 1) % seg], B_[(i + 1) % seg], B_[i]))
    bm.faces.new(B_); me = bpy.data.meshes.new(name); bm.normal_update(); bm.to_mesh(me); bm.free(); o = kit.add(name, me, mat, smooth=True); me.set_sharp_from_angle(angle=.75); return o


GLYPH = {}
def glyph(c, font):
    if (c, font) not in GLYPH:
        t = bpy.data.curves.new('g', 'FONT'); t.body = c; t.size = 1; t.resolution_u = 2; t.align_x = 'CENTER'; t.font = bpy.data.fonts.load(font, check_existing=True)
        o = bpy.data.objects.new('g', t); kit.COL.objects.link(o); me = bpy.data.meshes.new_from_object(o); bpy.data.objects.remove(o)
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.004)
        bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(1), use_dissolve_boundaries=False, verts=bm.verts, edges=bm.edges)
        for lim in (.012, .016, .020) if font == MARKER else (.026, .036, .042):                                        # corner points that hardly stick out go
            for v in list(bm.verts):
                if len(v.link_edges) == 2 and all(len(f.verts) > 3 for f in v.link_faces):
                    a, b = (e.other_vert(v).co for e in v.link_edges); d = b - a
                    if d.length and abs((v.co - a).cross(d).z) / d.length < lim and d.length < .55: bmesh.ops.dissolve_verts(bm, verts=[v])
        bm.to_mesh(me); bm.free()
        x = [v.co.x for v in me.vertices] or [-.12, .12]; GLYPH[c, font] = (me, max(x) - min(x) if c != ' ' else .26, (max(x) + min(x)) / 2)
    return GLYPH[c, font]


def letters(name, s, size, mat, at, font=LABEL, gap=.10, most=None):
    """Flat lettering: at(distance from the middle) gives each letter's matrix. most = the widest it may be."""
    q = [glyph(c, font) for c in s]; full = sum((g[1] + gap) * size for g in q)
    if most and full > most: size *= most / full; full = most
    x = -full / 2; bm = bmesh.new()
    for me, w, mid in q:
        x += (w + gap) * size / 2; m = at(x) @ Matrix.Scale(size, 4) @ Matrix.Translation((-mid, -.36, 0)); n = len(bm.verts); bm.from_mesh(me); bm.verts.ensure_lookup_table()
        for v in bm.verts[n:]: v.co = m @ v.co
        x += (w + gap) * size / 2
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return kit.add(name, me, mat)


class Lean(Face):
    """The ready-made face with flat lettering, flat scale marks, plain screws and a lighter front plate."""
    def tape(self, s, u, v, w=None, h=.0205, t=None):
        w = w or .0118 * len(s) * h / .0205 + .017; e = self.top if t is None else t; tilt = ((u * 53 + v * 17) % 1 - .5) * .03
        bm = bmesh.new(); bm.faces.new([bm.verts.new(P(x * w / 2, y * h / 2, .0006)) for x, y in ((-1, 1), (1, 1), (1, -1), (-1, -1))]); self.fix(from_bm('tape', bm, self.k.M['tape']), u, v, e, tilt); self.fix(letters('tape ' + s, s, h * .74, self.k.M['raised'], flat, TAPE, most=w - .010), u, v, e + .0008, tilt)
    def word(self, s, u, v, h=.0072, w=.060, m=None, t=None): self.fix(letters('print ' + s, s, h * 1.18, m or self.k.M['print'], flat, LABEL, most=w), u, v, (self.top if t is None else t) + .0001)
    def ticks(self, u, v, r0, r1, n, a0, a1, w=.0010, big=1, m=None):
        bm = bmesh.new()
        for i in range(n):
            q = a0 + (a1 - a0) * i / (n - 1); r = r1 if i % big == 0 else r1 - (r1 - r0) * .42; bm.faces.new([bm.verts.new((x * math.cos(q) + y * math.sin(q), y * math.cos(q) - x * math.sin(q), .0003)) for x, y in ((-w / 2, r0), (w / 2, r0), (w / 2, r), (-w / 2, r))])
        self.fix(from_bm('ticks', bm, m or self.k.M['print']), u, v, self.top)
    def screw(self, u, v, r=.0052, h=0):
        t = (u * 37 + v * 91) % 3.1; self.fix(rod('screw', (0, 0, -.0002), (0, 0, .0013), r, self.k.M['steel'], 8, r2=r * .8), u, v, h)
        bm = bmesh.new()
        for q in (0, HV): bm.faces.new([bm.verts.new((r * (x * math.cos(q) - y * math.sin(q)), r * (x * math.sin(q) + y * math.cos(q)), .0015 + q * .0001)) for x, y in ((-.56, -.13), (.56, -.13), (.56, .13), (-.56, .13))])
        self.fix(from_bm('cross', bm, self.k.M['dark']), u, v, h, t)
    def panel(self, u0, u1, v0, v1, mat, t=.0030, r=.004, h=0, screws=True, inset=.0110):
        q = [(u0 + r, v0), (u1 - r, v0), (u1, v0 + r), (u1, v1 - r), (u1 - r, v1), (u0 + r, v1), (u0, v1 - r), (u0, v0 + r)]; c = .0011; bm = bmesh.new(); mu, mv = (u0 + u1) / 2, (v0 + v1) / 2
        rows = [[bm.verts.new(P(mu + (u - mu) * (1 - c / (u1 - mu) * e), mv + (v - mv) * (1 - c / (v1 - mv) * e), z)) for u, v in q] for z, e in ((h, 0), (h + t - c, 0), (h + t, 1))]
        for a, b in zip(rows, rows[1:]):
            for i in range(8): bm.faces.new((a[i], a[(i + 1) % 8], b[(i + 1) % 8], b[i]))
        bm.faces.new(rows[-1]); self.fix(from_bm('panel', bm, mat)); self.top = h + t
        if screws: [self.screw(u, v, h=h + t) for u in (u0 + inset, u1 - inset) for v in (v0 + inset, v1 - inset)]
        return h + t


flat = lambda x: Matrix.Translation((x, 0, .0002))
ring = lambda r, z: lambda x: Matrix.Rotation(-x / r, 4, 'Z') @ Matrix.Translation((0, r, z + .0002))      # round a front ring, top in the middle
belt = lambda r, z, a=0: lambda x: Matrix.Rotation(a + x / r, 4, 'Z') @ Matrix.Translation((0, -r - .0002, z)) @ TO_VIEWER   # round a barrel


def build(M):
    PIV = {}; k = Kit90(M, 'wall4', PIV); k.face = lambda x, y, z, side, lean=0: Lean(k, x, y, z, TURN[side], HV - lean); R = random.Random(172); T = Matrix.Translation
    put = lambda o, m=Matrix(): place(k.fix(o), B @ m)
    at = lambda u, w, h: T(P(u, w, h))
    G = dict(M, steelgray=paint('bench steel', (.105, .116, .122), .42, crinkle=.12, wear=.85, radius=.006, dirt=.55, grime=.8), putty=paint('putty cabinet', (.300, .272, .215), .50, crinkle=.10, wear=.85, radius=.006, dirt=.45, grime=.7, metal=(.24, .17, .11)),
             inner=plain('cabinet inside', (.205, .188, .150), .6, vary=.35), peg=pegged('pegboard', (.262, .272, .270)), toe=plain('toe kick', (.010, .010, .011), .7),
             barrel=paint('lens black', (.0100, .0100, .0112), .30, wear=.75, radius=.0016, dirt=.2, metal=(.42, .33, .20), coat=.2), silver=metal('lens silver', (.66, .66, .64), .26, (.44, .43, .40), .1, .14), gold=metal('lens gold', (.82, .60, .25), .24, (.46, .30, .10)),
             green=paint('lens green', (.035, .150, .072), .34, wear=.8, radius=.002, dirt=.25, metal=(.6, .5, .3), coat=.2), scope=paint('lens blue', (.040, .150, .235), .36, wear=.8, radius=.002, dirt=.3, coat=.2), white=plain('engraving', (.74, .73, .68), .5), orange=plain('orange engraving', (.75, .27, .03), .5),
             violet=coated('violet coating', (.34, .16, .62), (.62, .30, .06)), amberc=coated('amber coating', (.70, .36, .07), (.13, .14, .50)), greenc=coated('green coating', (.12, .52, .28), (.46, .12, .42)), bluec=coated('blue coating', (.14, .30, .78), (.52, .24, .10)),
             paper=plain('paper', (.60, .59, .54), .85, vary=.10), card=plain('buff card', (.46, .37, .22), .8, vary=.15), yellowbox=plain('yellow carton', (.60, .40, .030), .55, vary=.2), cloth=plain('cloth', (.50, .44, .29), .95, vary=.3), rubber=plain('rubber', (.012, .012, .013), .7),
             tin=plain('jar glass', (.42, .50, .50), .10, coat=.8, vary=.2), tissue=plain('lens tissue', (.72, .72, .69), .9, vary=.06), wood=plain('brush handle', (.36, .16, .050), .4, coat=.4, vary=.3), hair=plain('camel hair', (.115, .060, .028), .9, vary=.4),
             pen=plain('marker', (.018, .020, .040), .7), rule=plain('ruled line', (.20, .24, .34), .8), tube=glow('small tube', (1, .90, .74), 5.5))
    gels = [plain('gel ' + n, c, .16, coat=.7, vary=.18) for n, c in (('red', (.58, .018, .012)), ('amber', (.78, .30, .010)), ('yellow', (.80, .62, .030)), ('green', (.018, .36, .070)), ('blue', (.012, .062, .52)), ('magenta', (.50, .020, .32)))]

    # ---------- helpers ----------
    def slab(name, u0, u1, w0, w1, h0, h1, mat, m):                            # an unbeveled box without the side to the wall; paper is one face
        bm = bmesh.new(); A, B_ = ([bm.verts.new(P(u, w, h)) for u, h in ((u0, h0), (u1, h0), (u1, h1), (u0, h1))] for w in (w0, w1)); bm.faces.new(B_)
        if w1 - w0 > .0013: [bm.faces.new((A[i], A[(i + 1) % 4], B_[(i + 1) % 4], B_[i])) for i in range(4)]
        else: bmesh.ops.delete(bm, geom=A, context='VERTS')
        o = from_bm(name, bm, mat); o.data.flip_normals() if o.data.polygons[0].normal.y > 0 else None; return put(o, m)
    def bx(name, u0, u1, w0, w1, h0, h1, mat, bevel=0, seg=1, m=Matrix()):     # bevels only where an edge is long enough to be seen
        big = max(u1 - u0, h1 - h0) > .075 and min(u1 - u0, h1 - h0) > .0065; return put(box(name, u0, u1, w0, w1, h0, h1, mat, bevel=bevel, seg=1), m) if big and bevel and not any(q in name for q in ('carton', 'case', 'sheet', 'bay', 'frame', 'side', 'flat', 'slide box', 'shelf', 'lens ', 'outlet', 'rail', 'handle', 'pull')) else slab(name, u0, u1, w0, w1, h0, h1, mat, m)
    def prism(name, pts, u0, u1, mat, bevel=.002, seg=2, m=Matrix()):        # a (w, h) outline drawn out along u
        bm = bmesh.new(); A = [[bm.verts.new(P(u, w, h)) for w, h in pts] for u in (u0, u1)]; bm.faces.new(A[0]); bm.faces.new(A[1])
        for i in range(len(pts)): j = (i + 1) % len(pts); bm.faces.new((A[0][i], A[0][j], A[1][j], A[1][i]))
        return put(from_bm(name, bm, mat, bevel=bevel, seg=1, angle=25), m)
    def plate(name, outline, holes, t, mat, m):                  # a flat plate (x, y) with holes, thickness t toward the viewer
        c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = t / 2
        for q in [outline] + holes:
            s = c.splines.new('POLY'); s.points.add(len(q) - 1); s.use_cyclic_u = True
            for p, (x, y) in zip(s.points, q): p.co = (x, y, 0, 1)
        o = bpy.data.objects.new(name, c); kit.COL.objects.link(o); me = bpy.data.meshes.new_from_object(o); bpy.data.objects.remove(o); me.transform(T((0, 0, t / 2)))
        return put(kit.add(name, me, mat), m @ TO_VIEWER)
    rect = lambda x0, x1, y0, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    circ = lambda x, y, r, n=24, a=0: [(x + r * math.cos(a + 2 * math.pi * i / n), y + r * math.sin(a + 2 * math.pi * i / n)) for i in range(n)]
    def bolt(u, w, h, r=.0045, m=Matrix()):                                    # cheap screw head on a front
        put(rod('screw', (u, w - .0002, h), (u, w + .0016, h), r, G['steel'], 6, r2=r * .75), m); slab('slot', u - r * .7, u + r * .7, w + .0016, w + .0018, h - .0006, h + .0006, G['dark'], m)
    def write(s, u, w, h, size, mat=None, font=LABEL, tilt=0): put(letters('writing', s, size, mat or G['ink'], flat, font), at(u, w, h) @ Matrix.Rotation(HV, 4, 'X') @ Matrix.Rotation(tilt, 4, 'Z'))
    def front(w, h=0): return k.face(4.4 + w, F + h, ZC, 'left')                # an upright front: tape at (u, -height)

    # ---------- the lenses ----------
    def knurl(r, z0, z1, mat, m, n=26):                                         # a fluted grip: only its outside
        bm = bmesh.new(); A = [[bm.verts.new((q * math.cos(math.pi * i / n), q * math.sin(math.pi * i / n), z)) for i in range(2 * n) for q in (r if i % 2 else r * .974,)] for z in (z0, z1)]
        for i in range(2 * n): j = (i + 1) % (2 * n); bm.faces.new((A[0][i], A[0][j], A[1][j], A[1][i]))
        put(from_bm('knurl', bm, mat), m)
    def glass(r, z, mat, m, bulge=.34, n=22):                                   # the curved front element, rim at z
        cap = [(r * math.sin(bulge * i / 2) / math.sin(bulge), z + r * (math.cos(bulge * i / 2) - math.cos(bulge)) / math.sin(bulge)) for i in range(2, -1, -1)]; cap[-1] = (0, cap[-1][1]); put(lathe('front element', 0, 0, cap, mat, n), m)
    def lens(m, r, L, coat, body='barrel', trim='silver', text='', line='', stage=0, ink='white', n=24, grips=1, up=False, back=0):
        """A projection lens along +z, front up: rear mount, barrel, focus grip, front ring, recessed element. stage = how much wider the front is."""
        f = r * (1 + stage); a = L * (.50 if stage else .58); b, t = G[body], G[trim]
        prof = [(r * .80, 0), (r * .80, L * .06), (r * .97, L * .06), (r * .97, L * .16), (r, L * .19)] if up else [(r * .6, 0), (r, .001)]
        prof += [(r, a), (f, a + (f - r) * .9)] if stage else []
        prof = prof if up or stage else [(r, 0)]; prof += [(f, L - .008), (f - .0015, L), (f * .83, L)]
        put(lathe('barrel', 0, 0, prof, b, n), m)
        for i in range(grips): h = (L * .30 if not stage else a + (f - r) * .9 + .006) + i * .021 + (0 if up or stage else L * .22); knurl((f if stage else r) + .0026, h, h + .014, b if i else t, m, n - 6 if up or stage else 14)
        if up or n > 24: put(lathe('band', 0, 0, [(f + .0007, L - .0165), (f + .0007, L - .0125)], t, n), m)
        put(lathe('retainer', 0, 0, [(f * .83, L), (f * .735, L - .0088)], t, n), m); glass(f * .737, L - .0092, G[coat], m, n=n)
        if text: put(letters('ring text', text, min(.0066, f * .115), G[ink], ring(f * .915, L)), m)
        if line:
            h = L * (.70 if not stage else .34); put(letters('barrel text', line, .0098 if len(line) < 12 else .0074, G[ink], belt(r, h)), m)
    def saddle(u, w0, w1, h, r, half):                                          # a notched rest that the barrel lies in
        a = math.radians(52); pts = [(-half, 0), (half, 0), (half, .010)] + [((r + .0024) * math.sin(q), r + .006 - (r + .0024) * math.cos(q)) for q in [a - 2 * a * i / 4 for i in range(5)]] + [(-half, .010)]
        bm = bmesh.new(); A = [[bm.verts.new(P(u + x, w, h + y)) for x, y in pts] for w in (w0, w1)]; bm.faces.new(A[0]); bm.faces.new(A[1])
        for i in range(len(pts)): j = (i + 1) % len(pts); bm.faces.new((A[0][i], A[0][j], A[1][j], A[1][i]))
        put(from_bm('saddle', bm, G['rubber'], bevel=0))
    def lie(u, w, h, r, yaw=0): return at(u, w, h + r + .006) @ Matrix.Rotation(yaw, 4, 'Z') @ TO_VIEWER      # rear end at w, axis to the room

    # ================================================================ the bench
    L, E = -.705, .705; D0, D1 = .016, .520
    for a, b, c, d, e, f in ((L, L + .016, D0, D1, .075, .900), (E - .016, E, D0, D1, .075, .900), (-.102, -.088, D0, D1, .075, .885), (.206, .220, D0, D1, .075, .885), (L + .016, E - .016, D0, D1, .075, .092), (L + .016, E - .016, D0, D0 + .010, .092, .885)): bx('bench sheet', a, b, c, d, e, f, G['steelgray'], .002)
    bx('bench rail', L + .016, E - .016, D1 - .030, D1 + .002, .868, .900, G['steelgray']); bx('toe kick', L + .02, E - .02, D0, .455, 0, .075, G['toe'], 0)
    for u in (L + .05, E - .05): bx('foot', u - .022, u + .022, .452, .500, 0, .0745, G['steelgray'])
    fd = front(D1 + .0185); lab = lambda s, u, h, w=None, hh=.0185: fd.tape(s, u, -h, w, hh, 0)
    for i in range(2):                                                          # two doors: pressed field, louvres, a turning handle
        a = L + .004 + i * .3005; b = a + .2965; bx('door', a, b, D1 + .001, D1 + .0185, .084, .862, G['steelgray'], .0030, 2)
        for q in ((a + .028, b - .028, .806, .812), (a + .028, b - .028, .306, .312), (a + .028, a + .034, .312, .806), (b - .034, b - .028, .312, .806)): bx('pressed edge', *q[:2], D1 + .018, D1 + .0215, *q[2:], G['steelgray'], .0014)
        for j in range(6): h = .135 + j * .023; prism('louvre', [(D1 + .0180, h), (D1 + .0275, h - .001), (D1 + .0275, h + .001), (D1 + .0180, h + .0115)], a + .055, b - .055, G['steelgray'], 0, 1); bx('louvre gap', a + .057, b - .057, D1 + .0183, D1 + .0190, h - .0050, h - .0005, G['dark'], 0)
        for h in (.200, .740): bx('hinge', (a - .003, b - .005)[i], (a + .005, b + .003)[i], D1 + .012, D1 + .0235, h - .026, h + .026, G['steel'], .0015)
        for q in ((a + .013, .845), (b - .013, .845), (a + .013, .100), (b - .013, .100)): bolt(q[0], D1 + .0185, q[1], .0036)
    u = L + .004 + .2985; put(rod('door lock', (u - .032, D1 + .0185, .600), (u - .032, D1 + .0225, .600), .0165, G['chrome'], 22)); bx('door handle', u - .0375, u - .0265, D1 + .024, D1 + .036, .535, .618, G['chrome'], .0035, 2); put(rod('handle stem', (u - .032, D1 + .022, .600), (u - .032, D1 + .027, .600), .007, G['chrome'], 12))
    bx('pull', u + .024, u + .032, D1 + .032, D1 + .040, .545, .655, G['chrome'], .003, 2); [bx('pull foot', u + .024, u + .032, D1 + .0184, D1 + .034, h, h + .009, G['chrome'], .001) for h in (.547, .644)]
    lab('LENS STORE', L + .152, .765); lab('LAMPS', L + .453, .765)
    for x0, x1 in ((L - .0012, L + .001), (E - .001, E + .0012)):
        for i in range(7): bx('side slot', x0, x1, .150, .390, .640 + i * .022, .647 + i * .022, G['dark'])
        for h in (.115, .860): [put(rod('side screw', ((x0 + x1) / 2, w, h), (x0 - .0012 if x0 < 0 else x1 + .0012, w, h), .0055, G['steel'], 5)) for w in (.050, .480)]
    # open bay: cartons, rolls of gel, a shipping case
    a, b = -.088, .206
    for h in (.350, .618): bx('bay shelf', a, b, D0 + .010, D1 - .012, h - .012, h, G['steelgray']); bx('bay lip', a, b, D1 - .014, D1 - .002, h - .030, h + .004, G['steelgray'])
    fb = front(D1 - .002); fb.tape('GEL ROLLS', .06, -.337, .115, .0170, 0); fb.tape('NEW LENSES', .06, -.605, .125, .0170, 0)
    bx('case', a + .016, b - .016, .150, .470, .092, .300, G['blue'], .004, 2); [bx('case edge', q, q + .012, .148, .4725, .0918, .3015, G['steel'], .001) for q in (a + .040, b - .052)]; put(tube('case handle', [(.022, .470, .205), (.022, .492, .203), (.022, .497, .188), (.096, .497, .188), (.096, .492, .203), (.096, .470, .205)], .0045, G['rubber'], 3, 2)); bx('case card', .010, .108, .4695, .4712, .228, .280, G['paper'], 0); write('70 MM', .059, .4714, .262, .020, G['pen'], MARKER); write('FRAGILE', .059, .4714, .241, .012, gels[0])
    for i, (x, y) in enumerate(((0, 0), (1, 0), (2, 0), (3, 0), (.5, 1), (1.5, 1), (2.5, 1), (1, 2), (2, 2))):
        r = .0325; u, h = a + .040 + x * .0705, .3505 + r + y * .0605; w = D1 - .036 - R.random() * .05; c = gels[(i * 4 + i // 3) % 6]
        put(lathe('gel roll', 0, 0, [(r, .16), (r, .30), (.0175, .3006), (.016, .27)], c, 14), at(u, w - .30, h) @ TO_VIEWER); put(lathe('core', 0, 0, [(.0182, .3018), (.0150, .3022)], G['card'], 12), at(u, w - .30, h) @ TO_VIEWER)
    for i, (u, w, d, h0, h, c) in enumerate(((-.030, .098, .150, .618, .118, 'yellowbox'), (.074, .092, .165, .618, .150, 'card'), (.166, .066, .140, .618, .105, 'yellowbox'), (-.028, .090, .130, .736, .074, 'card'))):
        bx('carton', u - w / 2, u + w / 2, .455 - d, .455 + i % 2 * .012, h0 + .0002, h0 + h, G[c], .0015); f = .455 + i % 2 * .012; bx('carton label', u - w * .38, u + w * .38, f, f + .0006, h0 + h * .30, h0 + h * .78, G['paper'], 0); write(('2/85', '2/50', '2/75', '1:2')[i], u, f + .0008, h0 + h * .54, .022, None)
    # drawers; the gels' one stands open
    a, b = .224, .701; hs = [.084, .262, .440, .584, .724, .862]
    for i, s in enumerate(('MANUALS', 'CLEANING', 'GELS', 'SCOPE MASKS', 'FLAT MASKS')):
        o = .112 if i == 2 else 0; h0, h1 = hs[i], hs[i + 1] - .005; bx('drawer front', a, b, D1 + .001 + o, D1 + .0185 + o, h0, h1, G['steelgray'], .0030, 2); m = (h0 + h1) / 2; f = front(D1 + .0185 + o)
        prism('cup pull', [(D1 + o + .018, m - .030), (D1 + o + .040, m - .034), (D1 + o + .041, m - .030), (D1 + o + .034, m - .012), (D1 + o + .018, m - .006)], .4625 - .046, .4625 + .046, G['steel'], 0, 2); f.tape(s, .4625, -(m + .024), .0118 * len(s) + .024, .0195, 0)
        for u in (a + .014, b - .014): bolt(u, D1 + .0185 + o, m, .0036)
        if o:
            for q in ((a + .010, a + .018), (b - .018, b - .010)): bx('drawer side', *q, .200, D1 + .002 + o, h0 + .010, h1 - .022, G['steelgray'], .001)
            bx('drawer floor', a + .018, b - .018, .200, D1 + .002 + o, h0 + .010, h0 + .014, G['steelgray'], 0)
            for j in range(9): w = D1 + o - .012 - j * .0125; t = R.random() * .008; bx('gel sheet', a + .026 + R.random() * .02, b - .026 - R.random() * .03, w - .0010, w + .0005, h0 + .0142, h1 - .014 + t, gels[(j * 5 + 2) % 6] if j % 3 != 2 else G['card'], 0)
    # ================================================================ the console on top
    sl = lambda v, n=0: (CW + v * math.sin(LEAN) + n * math.cos(LEAN), CH - v * math.cos(LEAN) + n * math.sin(LEAN))
    body = [(D0, .9005), (.585, .9005), (.598, .905)] + [sl(.176), sl(-.166), (sl(-.176)[0] - .008, SHELF), (D0, SHELF)]
    prism('console', body, L + .012, E - .012, G['crinkle'], .004, 2)
    big = [(D0 - .004, .8900), (.592, .8900), (.608, .897)] + [sl(.186, .008), sl(-.170, .008), (sl(-.182)[0] - .010, SHELF + .008), (D0 - .004, SHELF + .008)]
    for a, b in ((L - .002, L + .012), (E - .012, E + .002)): prism('end plate', big, a, b, G['steelgray'], .0025, 2)
    for a, b in ((L - .004, L - .002), (E + .002, E + .004)):
        for w, h in ((.060, .93), (.060, 1.105), (.300, .93), (.555, .925)): put(rod('end screw', (a, w, h), (b, w, h), .0055, G['steel'], 6))
    f = k.face(4.4 + CW, F + CH, ZC, 'left', LEAN); g = M
    # the head strip: name, display, pilot lamps
    f.panel(-.676, .676, -.164, -.104, g['black'], .0030, screws=False); [f.screw(u, -.134, .0045, .0030) for u in (-.664, .664)]
    f.word('DINK DONK', -.562, -.142, .0150, .150); f.word('LENS + EFFECTS CONTROL', -.562, -.121, .0082, .170); f.text('display filters', -.262, -.134, .330, .040, 24, 2)
    f.word('HANDS OFF THE GLASS', .100, -.134, .0095, .22)
    f.box('note', .284, .428, -.160, -.110, .0030, .0034, g['masking'], 0); f.fix(letters('note', 'NEON on fridays', .0165, G['pen'], flat, MARKER), .356, -.142, .0035); f.fix(letters('note', 'clean the 85 !!', .0155, G['pen'], flat, MARKER), .354, -.124, .0035)
    for i in range(16): bm = bmesh.new(); bm.faces.new([bm.verts.new(P(.458 + (i + x) * .0118, y, .0032)) for x, y in ((0, -.115), (.46, -.115), (.46, -.153), (0, -.153))]); f.fix(from_bm('vent', bm, g['dark']))
    top = f.top
    # A  the lobby's filter: the 13-stop wheel, its automatic change
    f.panel(-.676, -.316, -.096, .164, g['sage']); f.tape('LOBBY FILTER', -.575, -.078, .150); u, v = -.575, .042; sw = 2.30
    f.fix(lathe('dial plate', 0, 0, [(0, 0), (.0545, 0), (.0545, .0010), (0, .0010)], g['black'], 48), u, v, f.top); f.ticks(u, v, .0385, .0500, 13, -sw, sw, .0016, 1); f.top += .0010; f.ticks(u, v, .0385, .0500, 13, -sw, sw, .0016, 1); f.pointer('Filter for the lobby', u, v, 13, .0340, .0230, sweep=sw, marks=False); f.top -= .0010
    for i, w in enumerate(('OFF', 'NEON', 'COMIC', 'HEAT', 'POCKET', 'RAVE', 'CCTV', 'CODE', 'STARRY', 'GLASS', 'FLOOD', 'MONEY', 'SILENT')): q = -sw + 2 * sw * i / 12; f.word(w, u + .0775 * math.sin(q) * (1.03 if abs(math.sin(q)) > .5 else 1), v - .0690 * math.cos(q), .0084, .036)
    def auto(u, page, mm):
        f.lens('Filters change by themselves: ' + page, u, -.030, .030); f.word('AUTO', u, .004, .0112, .06, mm)
        f.knob('Filter changes every: ' + page, u, .072, .0200, .0190); f.word('5 S', u - .031, .101, .0076, .034, mm); f.word('10 M', u + .031, .101, .0076, .034, mm); f.word('CHANGE EVERY', u, .124, .0112, .120, mm)
    auto(-.394, 'lobby', None); f.box('divider', -.4570, -.4558, -.052, .140, f.top, f.top + .0004, g['print'], 0)
    # B  the hall's own automatic change (its filter wheel sits on the desk)
    f.panel(-.306, -.128, -.096, .164, g['sage']); f.tape('HALL FILTER', -.217, -.078, .132); auto(-.217, 'auditorium', None)
    # C  zoom
    f.panel(-.118, .118, -.096, .164, g['beige']); f.tape('ZOOM', 0, -.078); i_ = g['ink']
    def value(name, u, v, w, lo, hi, mm, r=.0190): f.ticks(u, v, r * 1.18, r * 1.42, 11, -2.36, 2.36, .0010, 5, mm); f.knob(name, u, v, r, .0185, scale=False); f.word(lo, u - .030, v + .0275, .0076, .032, mm); f.word(hi, u + .030, v + .0275, .0076, .032, mm); f.word(w, u, v + .0455, .0112, .108, mm)
    value('Wide shot zoom: lobby', -.059, -.024, 'LOBBY WIDE', '1X', '1.6X', i_); value('Wide shot zoom: auditorium', .059, -.024, 'HALL WIDE', '1X', '1.6X', i_); value('Poll screen zoom', -.059, .092, 'POLL', '.5X', '2.5X', i_)
    f.box('fader plate', .036, .082, .046, .124, f.top, f.top + .0008, g['black'], .0004, 1); f.top += .0008; f.fader('Front fades when zoomed in', .061, .085, .0290, .0200); f.top -= .0008; f.word('FRONT FADE', .059, .1365, .0112, .105, i_)
    # D  screen
    f.panel(.128, .316, -.096, .164, g['gun']); f.tape('SCREEN', .222, -.078); f.toggle('Screen always green', .222, -.022, 1.1); f.word('ON', .254, -.036, .0082, .02, i_); f.word('OFF', .254, -.010, .0082, .02, i_); f.word('ALWAYS GREEN', .222, .0130, .0112, .110, i_)
    f.ticks(.222, .092, .0260, .0330, 2, -.62, .62, .0016, 1, i_); f.pointer('How the slides change', .222, .092, 2, .0215, .0180, sweep=.62, marks=False); f.word('CROSS', .178, .062, .0084, .040, i_); f.word('OUT / IN', .270, .062, .0084, .046, i_); f.word('SLIDES', .222, .1375, .0112, .100, i_)
    # E  the lobby's camera
    f.panel(.326, .676, -.096, .164, g['blue']); f.tape('LOBBY DIRECTOR', .501, -.078)
    for u, n, w in ((.386, 'Lobby camera: wide shot', 'WIDE'), (.488, 'Lobby camera: follow someone now', 'FOLLOW')): f.button(n, u, -.024, .0155, up=.0125); f.word(w, u, .0120, .0112, .092)
    for u, n, w in ((.386, 'Lobby camera: follow the next arrival', 'NEXT IN'), (.488, 'Lobby camera: automatic director', 'AUTO')): f.toggle(n, u, .095, 1.1); f.word('ON', u + .032, .082, .0082, .02); f.word('OFF', u + .032, .107, .0082, .02); f.word(w, u, .1365, .0112, .092)
    value('Lobby camera: follow zoom', .606, -.024, 'FOLLOW ZOOM', '1.2X', '3X', None); value('Lobby camera: follow someone every', .606, .092, 'FOLLOW EVERY', '30 S', '30 M', None)

    # ================================================================ on the ledge
    # the three-lens turret, taken off a projector
    u, w, h = -.478, .100, SHELF + .1520
    prism('turret foot', [(.030, SHELF), (.232, SHELF), (.232, SHELF + .010), (.140, SHELF + .016), (.030, SHELF + .016)], u - .090, u + .090, G['gun'], .002); prism('turret post', [(.040, SHELF + .015), (.092, SHELF + .015), (.092, h + .030), (.040, h + .030)], u - .032, u + .032, G['gun'], .004, 2)
    for x in (-.075, .075): put(rod('foot bolt', (u + x, .200, SHELF + .008), (u + x, .200, SHELF + .0165), .008, G['steel'], 6))
    spots = [(.0665 * math.cos(q), .0665 * math.sin(q)) for q in (HV, HV + 2.0944, HV - 2.0944)]
    prof = [(.1250, 0), (.1250, .0105), (.1235, .0120), (0, .0120)]; put(lathe('turret disc', 0, 0, prof, G['alu'], 44), at(u, w - .006, h) @ TO_VIEWER)
    for i in range(3): q = -HV + i * 2.0944; put(rod('index pin', (u + .1140 * math.cos(q), w + .004, h + .1140 * math.sin(q)), (u + .1140 * math.cos(q), w + .013, h + .1140 * math.sin(q)), .005, G['steel'], 12))
    put(lathe('hub', 0, 0, [(0, .012), (.0170, .012), (.0170, .022), (.0130, .026), (0, .027)], G['chrome'], 24), at(u, w - .006, h) @ TO_VIEWER)
    for (x, y), r, l, c, bo, tr, tx, st in zip(spots, (.0350, .0335, .0350), (.092, .078, .100), ('violet', 'amberc', 'greenc'), ('barrel', 'silver', 'barrel'), ('silver', 'gold', 'gold'), ('2/85', 'F=75', '2/50'), (0, 0, 0)):
        m = at(u + x, w + .006, h + y) @ TO_VIEWER; put(lathe('lens holder', 0, 0, [(.0455, 0), (.0455, .020), (.0435, .0225), (r + .0004, .0225)], G['gun'], 20), m); lens(m, r, l, c, bo, tr, tx)
        q = math.atan2(y, x) + .9; put(rod('clamp screw', (u + x + .044 * math.cos(q), w + .017, h + y + .044 * math.sin(q)), (u + x + .0535 * math.cos(q), w + .017, h + y + .0535 * math.sin(q)), .0045, G['chrome'], 10))
    [write(n_, u + .1075 * math.cos(q), w + .0064, h + .1075 * math.sin(q), .0200, G['ink']) for n_, q in (('1', HV + .62), ('2', HV + 2.0944 + .62), ('3', HV - 2.0944 - .62))]
    # jar of lens tissue, brushes in a mug, cleaner, a lens on its cloth
    u, w = -.268, .160; put(lathe('jar', u, w, [(.045, SHELF), (.047, SHELF + .004), (.047, SHELF + .092), (.041, SHELF + .102), (.044, SHELF + .112), (.044, SHELF + .119), (.037, SHELF + .119), (.037, SHELF + .100), (0, SHELF + .100)], G['tin'], 18))
    for i in range(6): put(ribbon('tissue', [(u - .026 + i * .010 + .006 * math.sin(j * 1.3 + i), w - .028 + .003 * math.sin(i * 2), SHELF + .100 + j * .012 * (.7 + .1 * (i % 3))) for j in range(5)], .052, G['tissue'], 'v', .0005))
    [o.modifiers.clear() for o in kit.COL.objects if o.name.startswith('tissue')]
    front(w + .0475).tape('LENS TISSUE', u, -(SHELF + .055), .086, .0175, 0)
    u, w = -.150, .120; put(lathe('mug', u, w, [(.031, SHELF), (.033, SHELF + .003), (.034, SHELF + .086), (.0325, SHELF + .088), (.0305, SHELF + .086), (.030, SHELF + .012), ], G['white'], 18)); put(tube('mug ear', [(u + .032, w, SHELF + .070), (u + .054, w, SHELF + .068), (u + .056, w, SHELF + .030), (u + .031, w, SHELF + .022)], .0045, G['white'], 3, 3))
    put(letters('mug text', 'YEE', .026, gels[3], belt(.0340, SHELF + .045)), at(u, w, 0))
    for i, (x, y, tx, ty, l) in enumerate(((-.012, .004, -.13, .02, .140), (.012, -.006, .12, -.07, .150), (.002, .012, .03, .12, .125))):
        d = Vector((tx, ty, 1)).normalized(); p = lambda s: (u + x + d.x * s, w + y + d.y * s, SHELF + .0125 + d.z * s); put(rod('brush handle', p(0), p(l * .62), .0036, G['wood'], 6, r2=.0048)); put(rod('ferrule', p(l * .62), p(l * .74), .0058, G['chrome'], 10, r2=.0070)); put(rod('hair', p(l * .735), p(l), .0070, G['hair'], 10, r2=(.0100, .0030, .0095)[i]))
    u, w = -.055, .190; put(lathe('cleaner', u, w, [(.0222, SHELF), (.0225, SHELF + .076), (.0150, SHELF + .092), (.0095, SHELF + .096), (.0095, SHELF + .104), (.0115, SHELF + .104), (.0115, SHELF + .122), (.0045, SHELF + .126), (.0030, SHELF + .140), (0, SHELF + .141)], G['scope'], 16)); put(lathe('cleaner label', u, w, [(.0228, SHELF + .018), (.0228, SHELF + .064)], G['paper'], 16)); [put(letters('cleaner text', s, z, G['ink'], belt(.0229, SHELF + y)), at(u, w, 0)) for s, z, y in (('LENS', .0135, .050), ('CLEANER', .0085, .033))]
    u, w = .072, .175; bm = bmesh.new(); nx, ny = 11, 8; X = []                # the cloth, thrown down: folds rise between the places where it lies flat
    for j in range(ny + 1):
        for i in range(nx + 1):
            x, y = i / nx * 2 - 1, j / ny * 2 - 1; fold = max(0, math.sin(x * 5.2 + y * 1.7 + .6)) ** 2 * .0085 * min(1, abs(x) * 1.5) + max(0, math.sin(y * 6.1 - x * 2.3)) ** 3 * .006 * min(1, abs(x) + abs(y) * .5); fold *= min(1, max(0, (abs(x * .078 - .020) - .040) / .015))
            q = x * .078 * (1 + .05 * math.sin(y * 3)) + y * .010, y * .056 * (1 + .07 * math.sin(x * 4 + 1)) + x * .012; edge = max(abs(x), abs(y)) > .99
            X.append(bm.verts.new(P(u + q[0], w + q[1], SHELF + (.0006 if edge and (i + j) % 3 else .0024 + fold))))
    for j in range(ny):
        for i in range(nx): a = j * (nx + 1) + i; bm.faces.new((X[a], X[a + 1], X[a + nx + 2], X[a + nx + 1]))
    put(from_bm('cloth', bm, G['cloth'], smooth=True))
    r = .0300; m = at(u + .004, w - .040, SHELF + .0060 + r) @ Matrix.Rotation(.42, 4, 'Z') @ TO_VIEWER; lens(m, r, .082, 'bluec', 'barrel', 'gold', '2/65')
    # the slide projector (after the carousels in B04 and W14)
    u, h = .470, SHELF; black = G['plastic']
    prism('slide body', [(.030, h + .012), (.262, h + .012), (.268, h + .018), (.268, h + .078), (.256, h + .100), (.030, h + .100)], u - .142, u + .142, black, .006, 3); bx('slide base', u - .136, u + .136, .036, .258, h + .006, h + .013, G['rubber'], .001); [put(rod('foot', (u + a, b, h), (u + a, b, h + .007), .010, G['rubber'], 12)) for a in (-.12, .12) for b in (.05, .245)]
    prism('front band', [(.262, h + .020), (.2695, h + .020), (.2695, h + .076), (.262, h + .076)], u - .134, u + .134, G['alu'], .001, 1)
    for i in range(9): bx('grille', u + .040 + i * .0100, u + .0445 + i * .0100, .2690, .2702, h + .028, h + .068, G['dark'], 0)
    m = at(u - .030, .240, h + .049) @ TO_VIEWER; put(lathe('lens socket', 0, 0, [(.036, .020), (.036, .034), (.0318, .0358), (.0318, .020)], black, 28), m); lens(m, .0285, .070, 'violet', 'barrel', 'silver', '2.8/85'); ff = front(.2697); ff.tape('SLIDES', u - .100, -(h + .049), .058, .0150, 0)
    put(lathe('tray foot', u, .146, [(.108, h + .099), (.108, h + .1062)], G['alu'], 32)); put(lathe('slide tray', u, .146, [(.112, h + .106), (.114, h + .108), (.114, h + .114), (.108, h + .115), (.108, h + .150), (.058, h + .150), (.056, h + .128), (.018, h + .128), (.017, h + .144), (0, h + .145)], black, 26))
    def slide(q, mat):
        bm = bmesh.new(); e = [bm.verts.new(P(x, y, z)) for y, z in ((-.0014, h + .146), (-.0014, h + .1535), (.0014, h + .1535), (.0014, h + .146)) for x in (.0615, .1062)]; [bm.faces.new((e[2 * j], e[2 * j + 1], e[2 * j + 3], e[2 * j + 2])) for j in range(3)]
        put(from_bm('slide', bm, mat), at(u, .146, 0) @ Matrix.Rotation(q, 4, 'Z'))
    for i in range(60):
        q = 2 * math.pi * i / 60
        if i % 2 == 0 and i not in (14, 34, 36): slide(q, G['paper'] if i % 7 else gels[1])
    for i, (x, t) in enumerate(((.657, .02), (.660, -.04))): bx('slide box', x - .030, x + .030, .110, .170, h + i * .0405 + .0002, h + i * .0405 + .0400, G['yellowbox'], .0015, 1, at(x, .14, 0) @ Matrix.Rotation(t, 4, 'Z') @ at(-x, -.14, 0)); write(('ADS', 'TRIVIA')[i], x + (.0006, -.0015)[i], .1706, h + i * .0405 + .021, .0135, G['pen'], MARKER)
    # conduit down to an outlet: the projector and the lamp under the cabinet
    x = .190; put(rod('conduit', (x, .026, 1.372), (x, .026, 2.272), .0115, G['steel'], 14)); [(bx('conduit clip', x - .024, x + .024, .0005, .0035, z - .010, z + .010, G['steel'], .0008), bx('conduit clip', x - .0145, x + .0145, .003, .0400, z - .010, z + .010, G['steel'], .003, 2)) for z in (1.60, 2.06)]
    put(rod('conduit nut', (x, .026, 1.358), (x, .026, 1.376), .0165, G['steel'], 8)); bx('outlet box', x - .036, x + .036, .0005, .048, 1.245, 1.360, G['gun'], .004, 2); bx('outlet plate', x - .034, x + .034, .048, .0505, 1.247, 1.358, G['steel'], .001); 
    for z in (1.327, 1.277): bx('outlet', x - .017, x + .017, .0505, .0530, z - .017, z + .017, G['key'], .004, 2); [bx('contact', x + a - .001, x + a + .001, .0530, .0532, z - .002, z + .007, G['dark'], 0) for a in (-.006, .006)]
    put(rod('outlet screw', (x, .0503, 1.302), (x, .0520, 1.302), .0035, G['steel'], 8)); bx('plug', x - .014, x + .014, .0532, .0800, 1.264, 1.290, G['rubber'], .005, 2); put(tube('slide lead', [(x, .078, 1.276), (x + .004, .100, 1.262), (x + .010, .092, 1.180), (x + .040, .060, SHELF + .005), (x + .100, .042, SHELF + .005), (x + .1385, .042, SHELF + .030), (x + .145, .060, SHELF + .032)], .0036, G['rubber'], 3, 2))
    bx('plug', x - .014, x + .014, .0532, .0760, 1.314, 1.340, G['white'], .005, 2); put(tube('lamp lead', [(x, .074, 1.328), (x - .004, .096, 1.334), (x - .016, .090, 1.400), (x - .060, .060, 1.4560), (.060, .100, 1.4660), (.052, .190, 1.4600)], .0030, G['white'], 3, 2))
    # lens chart on the wall
    bx('chart', -.150, .045, .0010, .0018, 1.170, 1.440, G['paper'], 0); write('LENS CHART', -.052, .0020, 1.419, .0145); write('THROW 31 M', -.052, .0020, 1.401, .0100)
    for i, (s, t, q) in enumerate((('FLAT 1.85', '50', 'ok'), ('FLAT 1.66', '55', 'ok'), ('SCOPE', '2X', 'ok'), ('1.37', '42', 'lost?'), ('70 MM', '65', 'ok'), ('SLIDES', '85', 'ok'))): h = 1.374 - i * .033; bx('rule', -.142, .037, .0018, .0019, h - .0135, h - .0130, G['rule'], 0); write(s, -.104, .0020, h, .0135); write(t, -.028, .0020, h, .0165, G['pen'], MARKER); write(q, .018, .0020, h, .0150, gels[0], MARKER) if q != 'ok' else bx('tick', .006, .020, .0019, .0021, h - .003, h + .003, G['pen'])
    for u, t in ((-.146, .7), (.041, -.6)): bx('masking', -.018, .018, .0018, .0023, -.007, .007, G['masking'], 0, 1, at(u, 0, 1.438) @ Matrix.Rotation(-t, 4, 'Y'))

    # ================================================================ the lens cabinet
    t = .010; I0, I1 = CU0 + t, CU1 - t
    for q in ((CU0, CU0 + t, .001, CD, CB, CT), (CU1 - t, CU1, .001, CD, CB, CT), (I0, I1, .001, CD, CB, CB + t), (I0, I1, .001, CD, CT - t, CT)): bx('cabinet sheet', *q, G['putty'], .002, 2)
    bx('cabinet back', I0, I1, .001, .006, CB + t, CT - t, G['inner'], 0); bx('cabinet head', CU0 - .002, CU1 + .002, CD - .002, CD + .010, CT - .032, CT + .002, G['putty'], .002, 2)
    for h in (T1, T2): bx('lens shelf', I0, I1, .006, CD - .006, h - .008, h, G['putty'], .001); 
    for h in (CB + t, T1, T2): bx('shelf lip', CU0 + (.002 if h > CB + .02 else -.002), CU1 - (.002 if h > CB + .02 else -.002), CD - .008, CD + .006, h - .026, h + .002, G['putty'], .002, 2)
    for u in (CU0 + .012, CU1 - .012): [bolt(u, CD + .010, CT - .015, .0042), bolt(u, .0062, CB + .10, .0050), bolt(u, .0062, CT - .06, .0050)]
    fl = front(CD + .0062); fh = front(CD + .0102); fh.tape('LENSES', -.500, -(CT - .015), .100, .0215, 0); fh.tape('BOTH HANDS, PLEASE', -.150, -(CT - .015), .200, .0170, 0)
    # lower row: the big ones
    H = CB + t + .0002; N = Matrix.Rotation
    def big_one(u, r, L_, yaw, *a, **kw): saddle(u + yaw * (L_ - .096), .090, .110, H, r, r * .92); m = lie(u, .196 - L_, H, r, yaw); lens(m, r, L_, *a, **kw)
    m = lie(-.628, .034, H + .020, .040); lens(m, .040, .166, 'greenc', 'silver', 'gold', '', '', .42, 'white', 30, 0); knurl(.0600, .118, .150, G['green'], m, 32); [put(lathe('gold line', 0, 0, [(.0583, z), (.0583, z + .0014)], G['gold'], 34), m) for z in (.115, .1525)]; put(letters('ring text', 'DONKSCOPE  2X', .0060, G['orange'], ring(.0522, .166)), m)
    saddle(-.628, .044, .070, H, .0606, .046) if 0 else [bx('rest', -.628 - .034, -.628 + .034, a, b, H, H + .026, G['rubber'], .002) for a, b in ((.050, .072),)]; bx('rest', -.656, -.600, .130, .150, H, H + .0085, G['rubber'], .001)
    # the blue prismatic one: a box that widens to its window
    u, h = -.452, H; rows = [(.090, .046, .040), (.112, .062, .046), (.206, .078, .056)]; c = h + .0570; bm = bmesh.new(); A = [[bm.verts.new(P(u + x * a, w, c + y * b)) for x, y in ((-1, -.72), (-.72, -1), (.72, -1), (1, -.72), (1, .72), (.72, 1), (-.72, 1), (-1, .72))] for w, a, b in rows]
    bm.faces.new(A[0]); bm.faces.new(A[-1])
    for x, y in zip(A, A[1:]):
        for i in range(8): bm.faces.new((x[i], x[(i + 1) % 8], y[(i + 1) % 8], y[i]))
    put(from_bm('prism lens', bm, G['scope'], bevel=0)); put(lathe('prism mount', 0, 0, [(.034, .034), (.034, .080), (.038, .081), (.038, .0905)], G['gold'], 22), at(u, 0, c) @ TO_VIEWER)
    plate('window frame', rect(-.068, .068, -.046, .046), [rect(-.057, .057, -.033, .033)], .0030, G['barrel'], at(u, .2060, c)); bm = bmesh.new(); X = [[bm.verts.new(P(u - .058 + .116 * i, .2072, c - .034 + .068 * j)) for i in range(2)] for j in range(2)]
    for x, y in zip(X, X[1:]):
        bm.faces.new((x[0], x[1], y[1], y[0]))
    pane = from_bm('prism window', bm, None); pane.data.flip_normals() if pane.data.polygons[0].normal.y > 0 else None
    gm, nt, bp = _nodes('prism glass'); ps = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(nt.nodes.new('ShaderNodeNewGeometry').outputs['Position'], ps.inputs[0]); d = _math(nt, 'ADD', _math(nt, 'MULTIPLY', ps.outputs['Y'], 1), _math(nt, 'MULTIPLY', ps.outputs['Z'], .45)); y0 = -(ZC - u) + .45 * (F + c)
    st = lambda lo, hi: _math(nt, 'MULTIPLY', _range(nt, d, y0 + lo, y0 + lo + .003), _range(nt, d, y0 + hi, y0 + hi + .003, 1, 0)); col = _mix(nt, _range(nt, ps.outputs['Z'], F + c - .034, F + c + .034), (.006, .007, .016), (.030, .040, .090))
    for lo, hi, q in ((-.050, -.030, (.16, .24, .50)), (-.026, -.021, (.42, .20, .50)), (.022, .031, (.50, .30, .10)), (.036, .040, (.14, .40, .26))): col = _mix(nt, st(lo, hi), col, q)
    nt.links.new(col, bp.inputs['Base Color']); nt.links.new(col, bp.inputs['Emission Color']); bp.inputs['Emission Strength'].default_value = .15; bp.inputs['Roughness'].default_value = .12; pane.data.materials.append(gm); put(pane)
    for x in (-.0625, .0625): [bolt(u + x, .2090, c + y, .0032) for y in (-.0395, .0395)]
    write('DINKOPTIK  PRISMASCOPE', u, .2094, c + .0395, .0062, G['white'])
    big_one(-.292, .0500, .150, .05, 'violet', 'barrel', 'gold', 'ULTRA-DONK 70  2/100', '', 0, 'white', 26, 2); big_one(-.172, .0430, .140, -.08, 'amberc', 'silver', 'silver', 'F=120', '', 0, 'ink', 30, 1)
    big_one(-.056, .0470, .158, .03, 'bluec', 'barrel', 'silver', '2/110', '', 0, 'orange', 26, 2); u = .072; put(lathe('lens cap', 0, 0, [(.046, 0), (.046, .020), (.043, .023), (0, .023)], G['barrel'], 20), at(u, .13, H)); put(lathe('lens cap', 0, 0, [(.040, 0), (.040, .018), (.037, .021), (0, .021)], G['barrel'], 18), at(u - .006, .126, H + .0232)); put(letters('cap text', 'YEE', .024, G['white'], flat), at(u - .006, .126, H + .0232 + .0211))
    for u, s in ((-.628, 'SCOPE 2X'), (-.452, 'PRISM'), (-.292, '70 MM'), (-.172, '120'), (-.056, '110'), (.072, 'CAPS')): fl.tape(s, u, -(CB + t - .012), None, .0170, 0)
    # middle row: the set of focal lengths, one is in the projector
    H = T1 + .0002; r = .0353; kinds = (('violet', 'barrel', 'silver', 'white'), ('greenc', 'barrel', 'gold', 'white'), ('amberc', 'silver', 'silver', 'ink'), ('violet', 'barrel', 'gold', 'orange'), ('bluec', 'barrel', 'silver', 'white'))
    for i, s in enumerate((42, 50, 55, 60, 65, 70, 75, 80, 85)):
        u = CU0 + .056 + i * .0938; l = .104 + (i * 7 % 5) * .011; w0, yaw = .192 - l + (i * 5 % 3) * .004, (i * 37 % 7 - 3) * .022 * (s != 85); saddle(u + yaw * (.129 - w0), .118, .140, H, r, .031); fl.tape(str(s), u, -(T1 - .012), .036, .0170, 0)
        if s == 85: bx('tag', -.021, .021, 0, .0008, -.0465, .030, G['card'], 0, 1, at(u + .004, .1415, H + .047) @ N(.05, 4, 'Y')); [write(a, u + .004, .1428, H + z, y, G['pen'], MARKER, -.05) for a, z, y in (('IN', .064, .0130), ('USE', .049, .0130), ('proj 1', .034, .0100))]; continue
        c, b, tr, ink = kinds[(i * 3 + i // 4) % 5]; lens(lie(u, w0, H, r, yaw), r, l, c, b, tr, '2/%d' % s, '', 0, ink, 23, 0)
    # top row: standing on pegs
    H = T2 + .0002
    for i, (u, r, l, c, b, tr, s, st, ink) in enumerate(((-.655, .0353, .150, 'violet', 'barrel', 'silver', 'ULTRA-DONK 2/90', 0, 'white'), (-.560, .0353, .178, 'greenc', 'silver', 'gold', '1:2  F=100', 0, 'ink'), (-.448, .0330, .196, 'amberc', 'barrel', 'gold', 'SCOPE 2X', .50, 'orange'), (-.345, .0353, .128, 'violet', 'barrel', 'gold', '2/95', 0, 'white'), (-.254, .0300, .205, 'bluec', 'silver', 'silver', '16 MM', 0, 'ink'))):
        lens(at(u, .118, H), r, l, c, b, tr, '', s, st, ink, 22, 1 if st else 2, True); [put(rod('peg', (u + (r + .0055) * math.cos(q), .118 + (r + .0055) * math.sin(q), H - .001), (u + (r + .0055) * math.cos(q), .118 + (r + .0055) * math.sin(q), H + .030), .0045, G['steel'], 6)) for q in (.62, math.pi - .62, -HV)]
        fl.tape(('90', '100', 'SCOPE', '95', '16 MM')[i], u, -(T2 - .012), None if i in (2, 4) else .042, .0170, 0)
    for q in ((-.150, .60), (-.150, math.pi - .60), (-.150, -HV)): put(rod('peg', (q[0] + .041 * math.cos(q[1]), .118 + .041 * math.sin(q[1]), H - .001), (q[0] + .041 * math.cos(q[1]), .118 + .041 * math.sin(q[1]), H + .030), .0045, G['steel'], 10))
    fl.tape('LENT TO HALL 2', -.142, -(T2 - .012), .110, .0170, 0)
    for i, (u, w, d, h0, h, c, s) in enumerate(((.006, .100, .150, 0, .098, 'yellowbox', '2/50'), (.004, .092, .140, .0982, .098, 'card', '2/85'), (.098, .070, .130, 0, .142, 'card', '1:2'))): f0 = .184 - .006 * i; bx('lens carton', u - w / 2, u + w / 2, f0 - d, f0, H + h0, H + h0 + h, G[c], .0015); bx('carton label', u - w * .40, u + w * .40, f0, f0 + .0006, H + h0 + h * .26, H + h0 + h * .80, G['paper'], 0); write(s, u, f0 + .0008, H + h0 + h * .53, .024)
    fl.tape('BOXED', .050, -(T2 - .012), None, .0170, 0)
    # on top: a shipping tube and a flat box
    r = .046; put(rod('shipping tube', (-.640, .118, CT + .0004 + r), (-.250, .118, CT + .0004 + r), r, G['card'], 26)); [put(rod('tube cap', (a, .118, CT + .0004 + r), (b, .118, CT + .0004 + r), r + .0008, G['steel'], 26)) for a, b in ((-.650, -.628), (-.262, -.240))]
    bx('flat box', -.180, .110, .020, .210, CT + .0004, CT + .066, G['gun'], .003, 2); bx('flat lid', -.183, .113, .017, .213, CT + .044, CT + .070, G['gun'], .003, 2); front(.2132).tape('SPARE GELS', -.035, -(CT + .057), None, .0170, 0)
    # the little tube under the cabinet
    bx('lamp body', -.330, .110, .178, .218, CB - .016, CB, G['white'], .003, 2); put(rod('lamp tube', (-.305, .198, CB - .0215), (.085, .198, CB - .0215), .0065, G['tube'], 12)); [bx('lamp end', a, a + .016, .188, .208, CB - .0300, CB - .015, G['key'], .002) for a in (-.320, .084)]

    # ================================================================ the pegboard
    W = .0225; bx('pegboard', PU0, PU1, W - .006, W, PB, PT, G['peg'], .001)
    for q in ((PU0 - .006, PU1 + .006, PB - .008, PB + .010), (PU0 - .006, PU1 + .006, PT - .010, PT + .008), (PU0 - .006, PU0 + .010, PB + .010, PT - .010), (PU1 - .010, PU1 + .006, PB + .010, PT - .010)): bx('board frame', *q[:2], .001, W + .008, *q[2:], G['steelgray'], .002, 2)
    s = .0254; nu, nh = int((PU1 - PU0 - .05) / s), int((PT - PB - .05) / s); u0, h0 = (PU0 + PU1 - nu * s) / 2, (PB + PT - nh * s) / 2
    snap = lambda u, h: (u0 + round((u - u0) / s) * s, h0 + round((h - h0) / s) * s)
    def hook(u, h, l=.030): put(tube('hook', [(u, W - .001, h), (u, W + l, h), (u, W + l + .004, h + .012)], .0023, G['steel'], 3, 1)); put(disc('hook foot', (u, W + .0012, h), .0062, G['steel'], 8))
    for u in (PU0 + .002, PU1 - .002): [bolt(u, W + .008, h, .0046) for h in (PB + .001, PT - .001)]
    # the color wheel on its motor
    u, h = snap(*WHEEL); R0 = .1130; m = at(u, W + .038, h); put(rod('wheel motor', (u, W, h), (u, W + .030, h), .028, G['gun'], 22)); put(rod('wheel axle', (u, W + .029, h), (u, W + .050, h), .0060, G['chrome'], 12)); put(lathe('wheel hub', 0, 0, [(0, .003), (.0190, .003), (.0190, .006), (.0150, .0085), (0, .0085)], G['steel'], 22), m @ TO_VIEWER)
    holes = [circ(.0715 * math.cos(q), .0715 * math.sin(q), .0318, 15) for q in [math.pi / 3 * i + .22 for i in range(6)]]; plate('color wheel', circ(0, 0, R0, 40), holes, .0030, G['alu'], m)
    for i in range(6): q = math.pi / 3 * i + .22; x, y = .0715 * math.cos(q), .0715 * math.sin(q); put(disc('wheel gel', (u + x, W + .0376, h + y), .0345, gels[i], 18)); [put(rod('gel clip', (u + x + .0365 * math.cos(q + a), W + .0408, h + y + .0365 * math.sin(q + a)), (u + x + .0365 * math.cos(q + a), W + .0428, h + y + .0365 * math.sin(q + a)), .0040, G['steel'], 6)) for a in (0,)]
    fp = front(W + .0004)
    # gel frames, two deep on their hooks
    for i, (x, y, c) in enumerate(((.560, 2.100, 4), (.660, 2.100, 0), (.560, 1.950, 2), (.660, 1.950, 5))):
        u, h = snap(x, y); hook(u, h, .020); d = W + .006 + .006 * (i % 2); m = at(u, d, h - .002) @ Matrix.Rotation((.05, -.04, -.03, .06)[i], 4, 'Y'); plate('gel frame', [(-.044, -.098), (.044, -.098), (.044, -.012), (.014, -.012), (.010, .008), (-.010, .008), (-.014, -.012), (-.044, -.012)], [rect(-.035, .035, -.089, -.021), circ(0, 0, .0036, 6)], .0024, G['steel'], m); put(box('gel', -.038, .038, .0004, .0009, -.092, -.018, gels[c], bevel=0), m)
    # aperture plates on hooks, blue labels above
    plates = (('FLAT', .0300, .0162), ('SCOPE', .0300, .0250), ('1.66', .0300, .0182), ('1.37', .0300, .0220), ('70 MM', .0385, .0176), ('BLANK', 0, 0))
    for i, (s_, x, y) in enumerate(plates):
        u, h = snap(PU0 + .043 + i * .0806, 1.800); hook(u, h, .022); m = at(u, W + .0060, h - .002) @ Matrix.Rotation((-.02, .035, 0, -.03, .02, -.04)[i], 4, 'Y'); a = .0295 if s_ != '70 MM' else .0330
        plate('aperture plate', [(-a, -.118), (a - .008, -.118), (a, -.110), (a, -.012), (a - .012, .010), (-a + .012, .010), (-a, -.012)], [circ(0, 0, .0042, 8), circ(a - .010, -.107, .0028, 6), circ(-a + .010, -.107, .0028, 6)] + ([rect(-x * .72, x * .72, -.062 - y, -.062 + y)] if x else []), .0026, G['steel'] if i % 2 else G['alu'], m)
        if x: bx('bevelled edge', -x * .72 - .003, x * .72 + .003, -.0009, -.0003, -.062 - y - .003, -.062 + y + .003, G['dark'], 0, 1, m)
        for q in (-1, 1): bx('plate lug', q * (a - .0045) - .0030, q * (a - .0045) + .0030, .0026, .0052, -.090, -.034, G['steel'], .0006, 1, m)
        put(letters('plate stamp', s_ if x else 'CUT ME', .0085, G['ink'], flat), m @ at(0, .0027, -.0245 if s_ != 'SCOPE' else -.0265) @ TO_VIEWER); fp.tape(s_, u, -(h + .029), max(.050, .0118 * len(s_) + .010), .0170, 0)
    # tools below: spanner for the retaining rings, blower, loupe
    u, h = snap(.290, 1.625); hook(u, h); m = at(u, W + .010, h - .004) @ N(.06, 4, 'Y'); plate('ring spanner', [(-.010, .010), (.010, .010), (.011, -.055), (.034, -.078), (.034, -.108), (.026, -.108), (.024, -.084), (0, -.070), (-.024, -.084), (-.026, -.108), (-.034, -.108), (-.034, -.078), (-.011, -.055)], [circ(0, 0, .0045, 10)], .0040, G['steel'], m)
    u, h = snap(.402, 1.625); hook(u, h); put(lathe('blower', 0, 0, [(0, -.118), (.0235, -.106), (.0290, -.090), (.0270, -.072), (.0170, -.056), (.0065, -.042)], gels[0], 16), at(u, W + .0300, h - .004)); put(lathe('blower tip', 0, 0, [(.0066, -.042), (.0060, -.034), (.0028, -.012), (0, -.011)], G['steel'], 12), at(u, W + .0300, h - .004)); put(tube('blower loop', [(u, W + .0300, h - .030), (u - .008, W + .026, h - .010), (u, W + .021, h + .0030), (u + .008, W + .026, h - .010), (u, W + .0300, h - .030)], .0011, G['white'], 3, 2))
    u, h = snap(.500, 1.625); hook(u, h); m = at(u, W + .010, h - .004); plate('loupe', circ(0, -.082, .031, 24), [circ(0, -.082, .0260, 20)], .0070, G['barrel'], m); put(lathe('loupe glass', 0, 0, [(.0262, .001), (.018, .0040), (.009, .0052), (0, .0056)], G['bluec'], 18), m @ at(0, 0, -.082) @ TO_VIEWER); plate('loupe stem', rect(-.0065, .0065, -.0515, .009), [circ(0, 0, .0040, 10)], .0050, G['barrel'], m)
    bx('card', -.068, .068, 0, .0008, -.052, .052, G['paper'], 0, 1, at(.630, W + .0004, 1.565) @ N(-.03, 4, 'Y')); [write(s_, .630, W + .0015, 1.565 + z, y, c, MARKER, .03) for s_, z, y, c in (('check the', .030, .0190, G['pen']), ('PLATE', .002, .0270, gels[0]), ('first!', -.028, .0190, G['pen']))]; put(rod('push pin', (.630, W + .001, 1.6085), (.630, W + .010, 1.6085), .0048, gels[0], 12))
    return PIV


def lights():
    """The small tube under the lens cabinet, and a soft fill for its dark pigeonholes."""
    for at_, to, size, e in (((-.110, .203, 1.444), (-.06, .42, 1.00), (.38, .02), 2.6), ((-.28, .56, 1.86), (-.28, .08, 1.68), (.70, .05), 2.6)):
        l = bpy.data.lights.new('bench tube', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = size; l.energy = e; l.color = (1, .90, .74); o = bpy.data.objects.new('bench tube', l); kit.COL.objects.link(o); o.visible_camera = o.visible_glossy = False
        p, t = (B @ P(*q) for q in (at_, to)); o.location = p; o.rotation_euler = (t - p).to_track_quat('-Z', 'Y').to_euler()
