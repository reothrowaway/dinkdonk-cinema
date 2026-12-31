"""Station "shows" on the right wall: two 19 inch racks of booth automation and playback gear, circa 1998. Left the EVENT PLAYBACK rack:
speaker, show display, 14 lit show keys, transport, the shows' tapes, dead decks, amplifiers. Right the SHOW OPTIONS rack: rack monitor
(crt cast), cast keys, three trim units, a keyboard drawer, power amplifiers.
After: W-sound1 / W-oldsound (Williamsburg 1998-99: plain panels between the units, round grille with one knob, blue supplies with white plates
and masking tape), macarthur10/11 (perforated fillers, stacked amps, conduit), SLSquare21/22/31/35 (square lit keys over name strips, cartridge
deck, taped list, tape shelf in the rack), ccosp11 (two bays side by side, red dome on top), SLSquare32 (screen over a keyboard shelf).
Rack sizes are the real ones: 1 U = 44.45 mm, panels 482.6 mm wide."""
import bpy, bmesh, math
from mathutils import Matrix, Vector
from parts import *
from parts90 import Kit90, LABEL, TAPE, HV
import kit

F, ZM = 4.2, 16.85                                       # floor, middle of the station (the wall is at x 14.4)
XF, DEEP = 13.835, .535                                  # front plane of the panels, how far the racks go back
U, Y0, N = .04445, .100, 44                              # rack unit, height of the lowest one, how many
PW, RW = .2411, .2920                                    # half a panel, half a rack
HAND = 'C:/Windows/Fonts/segoeprb.ttf'
TOP = Y0 + N * U
LAMPS = []                                               # the two rack lights, for lights()
P_ = lambda x, y, z: (x, z, y)                           # page (x, y up, z) -> the kit's (u, v, z up)


# ---------------------------------------------------------------- cheap flat shapes (no hidden faces)
def _up(me):
    if sum(p.normal.z * p.area for p in me.polygons) < 0: me.flip_normals()
    return me


def _letters(s, font, res, fat=0):
    c = bpy.data.curves.new('t', 'FONT'); c.body = s; c.size = 1; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.space_line = .98; c.resolution_u = res; c.offset = fat
    c.font = bpy.data.fonts.load(font, check_existing=True); o = bpy.data.objects.new('t', c); kit.COL.objects.link(o)
    me = bpy.data.meshes.new_from_object(o); bpy.data.objects.remove(o); return me


def _thin(me, angle, near):
    """Fewer points on the curves: nobody sees them on letters of 5 mm. Letter by letter; one that would lose a notch (the N did) keeps more points."""
    src = bmesh.new(); src.from_mesh(me); bmesh.ops.remove_doubles(src, verts=src.verts, dist=1e-5); src.faces.ensure_lookup_table()
    todo, out = set(src.faces), bmesh.new()
    while todo:
        piece, stack = [], [todo.pop()]
        while stack:
            f = stack.pop(); piece.append(f)
            for g in {g for e in f.edges for g in e.link_faces if g in todo}: todo.discard(g); stack.append(g)
        want = sum(f.calc_area() for f in piece)
        for a, n in ((angle, near), (angle / 2, near / 2), (.09, 1e-5), (0, 0)):
            bm = bmesh.new(); mp = {}
            for f in piece: bm.faces.new([mp.setdefault(v, None) or mp.__setitem__(v, bm.verts.new(v.co)) or mp[v] for v in f.verts])
            if a: bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=n); bmesh.ops.dissolve_limit(bm, angle_limit=a, verts=bm.verts, edges=bm.edges)
            bmesh.ops.triangulate(bm, faces=bm.faces); area = sum(f.calc_area() for f in bm.faces)
            if abs(area - want) < .05 * want or not a: break
            bm.free()
        t = bpy.data.meshes.new('t'); bm.to_mesh(t); bm.free(); out.from_mesh(t); bpy.data.meshes.remove(t)
    out.to_mesh(me); out.free(); src.free(); return me


def tape(f, s, u, v, w=None, h=.0205):
    """Blue label tape as on the desk (Face.tape), its letters flat."""
    M = f.k.M; w = w or .0118 * len(s) * h / .0205 + .017; tilt = ((u * 53 + v * 17) % 1 - .5) * .03; f.fix(box('tape', -w / 2, w / 2, -h / 2, h / 2, 0, .0008, M['tape'], bevel=0), u, v, f.top, tilt); say(f, s, u, v, h * .46, M['raised'], w - .012, TAPE, f.top + .0008, tilt, 2)


_CAP = {}
def _span(me, i): q = [v.co[i] for v in me.vertices]; return min(q), max(q)


def say(f, s, u, v, cap, mat, w=None, font=LABEL, h=None, turn=0, res=1, align=0):
    """Flat printed lettering: cap = height of a capital, w = the widest it may get; align -1 starts at u, 0 centres on it."""
    if font not in _CAP: a, b = _span(_letters('H', font, 1), 1); _CAP[font] = b - a
    if not s: return
    me = _thin(_letters(s, font, res), *((.55, .055) if font == HAND else (.50, .050) if cap < .0050 else (.36, .020))); k = cap / _CAP[font]; (a, b), (c, d) = _span(me, 0), _span(me, 1)
    if w and (b - a) * k > w: k = w / (b - a)
    me.transform(Matrix.Diagonal((k, k, 1, 1)) @ Matrix.Translation((-(a + b) / 2 if align == 0 else -a, -(c + d) / 2, 0)))
    return f.fix(add('print ' + s, _up(me), mat), u, v, (f.top if h is None else h) + .0004, turn)


def flats(f, polys, mat, h=None, name='flat', u=0, v=0, turn=0):
    """Many flat faces in one object: each a list of (u, v), or (u0, u1, v0, v1)."""
    bm = bmesh.new()
    for q in polys:
        if not hasattr(q[0], '__len__'): a, b, c, d = q; q = [(a, c), (b, c), (b, d), (a, d)]
        g = bm.faces.new([bm.verts.new(P(x, y, 0)) for x, y in q]); g.normal_update()
        if g.normal.z < 0: g.normal_flip()
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return f.fix(add(name, me, mat), u, v, (f.top if h is None else h) + .0003, turn)


ring = lambda u, v, r, n=12, a0=0: [(u + r * math.cos(a0 + 2 * math.pi * i / n), v + r * math.sin(a0 + 2 * math.pi * i / n)) for i in range(n)]


def hoop(f, prof, mat, u, v, h, seg=28, name='hoop'):
    """An open ring: profile [(radius, h)] from the outer foot inward, nothing in the middle."""
    bm = bmesh.new(); R = [[bm.verts.new((r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), z)) for i in range(seg)] for r, z in prof]
    for A, B in zip(R, R[1:]):
        for i in range(seg): bm.faces.new((A[i], A[(i + 1) % seg], B[(i + 1) % seg], B[i]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return f.fix(add(name, _up(me), mat, smooth=True), u, v, h)


def dome(f, prof, mat, u, v, h, seg=10, name='dome'):
    """A closed turned shape without its underside; the last point is on the axis."""
    bm = bmesh.new(); R = [[bm.verts.new((r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), z)) for i in range(seg)] for r, z in prof[:-1]]; c = bm.verts.new((0, 0, prof[-1][1]))
    for A, B in zip(R, R[1:]):
        for i in range(seg): bm.faces.new((A[i], A[(i + 1) % seg], B[(i + 1) % seg], B[i]))
    for i in range(seg): bm.faces.new((R[-1][i], R[-1][(i + 1) % seg], c))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return f.fix(add(name, _up(me), mat, smooth=True), u, v, h)


def key_lamp(R, name, u, v, s):
    """Kit90's square lit key; its four bezel bars are changed for one mitred frame."""
    f = R.f; old = set(kit.COL.objects); f.lens(name, u, v, s); [bpy.data.objects.remove(o) for o in set(kit.COL.objects) - old if o.name.startswith('bezel')]; e = s / 2; b = e + .0050
    bm = bmesh.new(); Q = [[bm.verts.new(P(x * d, y * d, z)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for d, z in ((b, 0), (b, .0050), (b - .0014, .0066), (e + .0012, .0066), (e, .0054), (e, 0))]
    for A, B in zip(Q, Q[1:]):
        for i in range(4): j = (i + 1) % 4; bm.faces.new((A[i], A[j], B[j], B[i]))
    me = bpy.data.meshes.new('bezel'); bm.to_mesh(me); bm.free(); f.fix(add('bezel', _up(me), R.M['plastic']), u, v, f.top)


def switch(R, name, u, v, k=1.0):
    """Kit90's toggle on a lighter washer and neck."""
    f = R.f; old = set(kit.COL.objects); f.toggle(name, u, v, k); [bpy.data.objects.remove(o) for o in set(kit.COL.objects) - old if o.name.split('.')[0] in ('washer', 'hex', 'neck')]
    hoop(f, [(.0170 * k, 0), (.0166 * k, .0013), (.0100 * k, .0013)], R.M['steel'], u, v, f.top, 22, 'washer'); dome(f, [(.0128 * k, .0013), (.0128 * k, .0050 * k), (0, .0050 * k)], R.M['chrome'], u, v, f.top, 6, 'hex').data.shade_flat(); hoop(f, [(.0092 * k, .0050 * k), (.0092 * k, .0098 * k), (.0078 * k, .0112 * k), (.0040 * k, .0086 * k)], R.M['chrome'], u, v, f.top, 16, 'neck')


def prism(f, name, s, u0, u1, mat, bevel=0, u=0, v=0, h=0, turn=0):
    """A profile [(v, h)] drawn out along u."""
    bm = bmesh.new(); A = [[bm.verts.new(P(x, y, z)) for y, z in s] for x in (u0, u1)]; bm.faces.new(A[0]); bm.faces.new(A[1])
    for i in range(len(s)): j = (i + 1) % len(s); bm.faces.new((A[0][i], A[0][j], A[1][j], A[1][i]))
    return f.fix(from_bm(name, bm, mat, bevel=bevel, seg=1, angle=25), u, v, h, turn)


# ---------------------------------------------------------------- rack hardware
class Rack:
    def __init__(self, k, uc): self.k, self.M, self.f, self.uc = k, k.M, k.face(XF, F, ZM + uc, 'right'), uc
    def span(self, n0, n): return -(Y0 + (n0 - 1 + n) * U) + .0004, -(Y0 + (n0 - 1) * U) - .0004           # top and bottom v
    def screw(self, u, v, h, mat='steel', r=.0050):
        f, M = self.f, self.M; t = (u * 37 + v * 91) % 3.1
        dome(f, [(r, .0002), (0, .0022)], M[mat], u, v, h, 9, 'screw')
        flats(f, [(-r * .70, r * .70, -r * .14, r * .14)], M['dark'], h + .0021, 'slot', u, v, t)
    def unit(self, n0, n, mat, t=.0030, screws='steel', skip=(), seg=1):
        """A panel n units high from unit n0 (counted from below). -> v of its top edge."""
        f = self.f; a, b = self.span(n0, n); f.box('panel', -PW, PW, a, b, 0, t, mat, bevel=.0009, seg=seg); f.top = t
        if screws:
            hs = (a + .0085, b - .0085) if n > 1 else ((a + b) / 2,)
            for i, (u, v) in enumerate([(u, v) for u in (-.2322, .2322) for v in hs]):
                if i in skip: flats(f, [ring(u, v, .0034, 10)], self.M['dark'], t, 'hole')
                else: self.screw(u, v, t, screws)
        return a
    def handles(self, a, b, u=.2045, mat='chrome', out=.034):
        for s in (-1, 1): self.f.fix(tube('handle', [(s * u, a, .0010), (s * u, a, out), (s * u, b, out), (s * u, b, .0010)], .0042, self.M[mat], seg=4, res=1)); [hoop(self.f, [(.0080, .0004), (.0042, .0034)], self.M[mat], s * u, q, self.f.top, 10, 'foot') for q in (a, b)]
    def slots(self, u0, u1, v0, v1, cols, rows, gap=.0045, thick=.0050, h=None):
        L = (u1 - u0 + gap) / cols; Q = (v1 - v0) / rows
        flats(self.f, [(u0 + i * L, u0 + (i + 1) * L - gap, v0 + j * Q + (Q - thick) / 2, v0 + j * Q + (Q + thick) / 2) for i in range(cols) for j in range(rows)], self.M['dark'], h, 'vent slots')
    def vent(self, n0, n=1, **kw): a = self.unit(n0, n, self.M['black'], **kw); self.slots(-.205, .205, a + .008, a + n * U - .009, 14, 2 * n, thick=.0062); return a
    def mesh_filler(self, n0):                           # macarthur11: a perforated filler, one unit
        a = self.unit(n0, 1, self.M['black']); s = .0105; flats(self.f, [ring(-.2110 + (i + (j % 2) * .5) * s, a + .0078 + j * .0072, .0033, 4) for j in range(5) for i in range(41)], self.M['dark'], None, 'perforation')
    def led(self, u, v, mat='dark', r=.0026):
        f = self.f; flats(f, [ring(u, v, r * 1.5, 10)], self.M['plastic'], None, 'led rim'); dome(f, [(r, .0003), (0, .0025)], self.M[mat], u, v, f.top, 8, 'led')
    def strip(self, s, u, v, w, d=.0150, tilt=0, mat='masking', cap=.0062, ink='biro', h=None):
        f = self.f; h = f.top if h is None else h; flats(f, [(-w / 2, w / 2, -d / 2, d / 2)], self.M[mat], h + .0002, 'masking tape', u, v, tilt); say(f, s, u, v, cap, self.M[ink], w - .008, HAND, h + .0006, tilt)
    def fan(self, u, v, r):
        f, M = self.f, self.M; t = f.top; hoop(f, [(r + .0060, 0), (r + .0055, .0020), (r, .0020), (r - .0010, .0002)], M['plastic'], u, v, t, 22); flats(f, [ring(0, 0, r, 28)], M['dark'], t, 'fan hole', u, v)
        flats(f, [[(r * a * math.cos(q + d), r * a * math.sin(q + d)) for a, d in ((.34, 0), (.93, .22), (.93, .74), (.34, .60))] for q in [2 * math.pi * i / 7 + u * 9 for i in range(7)]], M['blade'], t + .0005, 'blades', u, v)
        dome(f, [(r * .34, .0008), (r * .32, .0026), (0, .0026)], M['plastic'], u, v, t, 14, 'fan hub')
        for q in (.52, .74, .96): hoop(f, [(r * q + .0010, .0052), (r * q - .0010, .0056)], M['chrome'], u, v, t, 20, 'guard')
        for i in range(4): a = math.pi / 4 + i * HV; flats(f, [(r * .30, r * 1.10, -.0010, .0010)], M['chrome'], t + .0050, 'guard arm', u, v, a); self.screw(u + (r + .0030) * math.cos(a), v + (r + .0030) * math.sin(a), t + .0020, r=.0032)
    def trimmer(self, u, v, a=.4):                       # a screwdriver adjustment, clearly not for fingers
        f = self.f; flats(f, [ring(u, v, .0036, 12)], self.M['dark'], None, 'trim hole'); flats(f, [ring(u, v, .0026, 10)], self.M['steel'], f.top + .0002, 'trimmer'); flats(f, [(-.0022, .0022, -.0004, .0004)], self.M['dark'], f.top + .0004, 'trim slot', u, v, a)
    def jack(self, u, v, r=.0062): hoop(self.f, [(r, 0), (r, .0024), (r * .62, .0026), (r * .55, .0006)], self.M['chrome'], u, v, self.f.top, 10); flats(self.f, [ring(u, v, r * .56, 10)], self.M['dark'], None, 'jack hole')
    def dial(self, u, v, r=.0165, a=.5):                 # a level knob of the equipment itself (small, black, no tape next to it)
        f, M = self.f, self.M; flats(f, [[(g * math.sin(q) + e * math.cos(q), -g * math.cos(q) + e * math.sin(q)) for g, e in ((r * 1.25, -.0004), (r * 1.25, .0004), (r * 1.5, .0004), (r * 1.5, -.0004))] for q in [-2.3 + i * 4.6 / 6 for i in range(7)]], M['print'], None, 'scale', u, v); dome(f, [(r, 0), (r * .98, .0032), (r * .80, .0040), (r * .74, .0160), (0, .0165)], M['plastic'], u, v, f.top, 12, 'level knob'); f.fix(box('level line', -.0007, .0007, -r * .74, -r * .2, .0163, .0168, M['print'], bevel=0), u, v, f.top, a)


def meter(R, u, v, w, d, q):                             # moving-coil meter
    f, M = R.f, R.M; t = f.top; f.box('meter rim', u - w / 2, u + w / 2, v - d / 2, v + d / 2, t, t + .0052, M['plastic'], bevel=.0012, seg=1); e = t + .0052
    flats(f, [(u - w * .42, u + w * .42, v - d * .38, v + d * .26)], M['meter'], e, 'meter face'); c, r = v + d * .30, d * .56
    arc = lambda a, b, r1, n: [[(u + g * math.sin(z), c - g * math.cos(z)) for g, z in ((r, x), (r1, x), (r1, y), (r, y))] for x, y in [(a + (b - a) * i / n, a + (b - a) * (i + 1) / n) for i in range(n)]]
    flats(f, arc(-.75, .30, r * 1.05, 5), M['ink'], e + .0003, 'scale'); flats(f, arc(.30, .75, r * 1.12, 3), M['redcap'], e + .0003, 'red zone'); flats(f, [(-.0004, .0004, -r * .98, -d * .06)], M['ink'], e + .0006, 'needle', u, c, q)


# ---------------------------------------------------------------- rack A: playback
def speaker(R, n0):                                      # W-sound1: a wide black panel with a round punched grille, one knob, one small plate
    f, M = R.f, R.M; a = R.unit(n0, 4, M['black']); c = a + .089; u0, r, s = -.075, .0730, .0092
    hoop(f, [(r + .0050, 0), (r + .0034, .0018), (r + .0002, .0002)], M['black'], u0, c, f.top, 40)
    flats(f, [ring(u0 + (i + (j % 2) * .5) * s, c + j * s * .866, .0034, 6) for j in range(-10, 11) for i in range(-9, 10) if math.hypot((i + (j % 2) * .5) * s, j * s * .866) < r - .003], M['dark'], None, 'punched holes')
    for i in range(4): R.screw(u0 + (r + .012) * math.cos(math.pi / 4 + i * HV), c + (r + .012) * math.sin(math.pi / 4 + i * HV), f.top, 'plastic', .0040)
    R.dial(.115, c - .030, .0190, .9); say(f, 'BOOTH MONITOR', .115, c - .0685, .0046, M['print'])
    f.box('small plate', .092, .138, c + .022, c + .060, .0030, .0042, M['steel'], bevel=.0006, seg=1); f.top = .0042; R.jack(.115, c + .036); say(f, 'PHONES', .115, c + .0520, .0036, M['ink']); f.top = .0030


def display_unit(R, n0):
    f, M = R.f, R.M; a = R.unit(n0, 3, M['gun'], .0040, seg=2); R.handles(a + .018, a + .116)
    f.box('window plate', -.182, .108, a + .034, a + .116, .0040, .0060, M['black'], bevel=.0010, seg=1); f.top = .0060; f.text('display shows', -.037, a + .075, .262, .054, 24, 2, 'vfd'); f.top = .0040
    say(f, 'EVENT PLAYBACK', -.182, a + .019, .0095, M['print'], .160, align=-1); say(f, 'DINK DONK  EP-14', .148, a + .0195, .0052, M['print'], .090)
    f.lamp('lamp shows', .131, a + .046, .0042, 'green'); say(f, 'READY', .143, a + .046, .0056, M['print'], align=-1)
    for i, (s, m) in enumerate((('POWER', 'ledgreen'), ('REMOTE', 'amberoff'))): R.led(.131, a + .066 + i * .016, m, .0030); say(f, s, .143, a + .066 + i * .016, .0042, M['print'], align=-1)
    R.slots(.122, .188, a + .097, a + .117, 3, 3, .0040, .0036)


# control name after "Show: " and the one line on its strip
SHOWS = (('Men in Black', 'MIB'), ('Minecraft', 'MINECRAFT'), ('Kiss Cam', 'KISS CAM'), ('Western Showdown', 'WESTERN'), ('Ratatouille', 'RATATOUILLE'), ('Glorp', 'GLORP'), ('NOPE', 'NOPE'),
         ('Inception', 'INCEPTION'), ('Paranormal Activity', 'PARANORMAL'), ('Truman Show', 'TRUMAN'), ('Dune', 'DUNE'), ('Wizard of Oz', 'OZ'), ('Sorting Hat', 'SORTING HAT'), ('Golden Heist', 'HEIST'))


def bold_line(f, s, u, v, cap, mat, w, h, turn=0, font=LABEL, fat=.016, narrow=.80):
    """One line of heavy capitals `cap` high, set narrow; a long name is squeezed further into w but keeps its height."""
    if font not in _CAP: a, b = _span(_letters('H', font, 1), 1); _CAP[font] = b - a
    me = _thin(_letters(s, font, 2, fat), .36, .020); k = cap / _CAP[font]; (a, b), (c, d) = _span(me, 0), _span(me, 1); x = min(k * narrow, w / (b - a))
    me.transform(Matrix.Diagonal((x, k, 1, 1)) @ Matrix.Translation((-(a + b) / 2, -(c + d) / 2, 0))); return f.fix(add('print ' + s, _up(me), mat), u, v, h + .0004, turn)


def show_keys(R, n0):                                    # the heart of the station: a blue box, 14 square keys over cream name strips
    f, M = R.f, R.M; a = R.unit(n0, 5, M['blue'], .0050, seg=2); t = .0050; H = .0125
    tape(f, 'SHOWS', -.1780, a + .0205, .078, .0190); say(f, 'PRESS ONE, THEN RUN', -.126, a + .0205, .0058, M['print'], .20, align=-1)
    for i, (n, s) in enumerate(SHOWS):
        u, v = -.1935 + (i % 7) * .0645, a + .0615 + (i // 7) * .0860; y = v + .0383; w = .0565 if i % 2 else .0675      # wide and narrow strips in turn: the three longest names get the wide ones
        key_lamp(R, 'Show: ' + n, u, v, .0340); f.box('name strip', u - w / 2, u + w / 2, y - H, y + H, t, t + .0012, M['showcard'], bevel=0)
        if n != 'Minecraft': bold_line(f, s, u, y, .0116, M['ink'], w - .0052, t + .0012); continue
        # a film newer than the rack: its name in marker on masking tape over the old strip, torn by hand, a little longer than the strip
        q, e = -.035, w / 2 + .0011; jag = (.0012, -.0006, .0009, -.0011, .0005, -.0002); m = len(jag) - 1; y -= .0004
        flats(f, [[(e + jag[j], -.0106 + .0212 * j / m) for j in range(m + 1)] + [(-e + jag[-1 - j], .0106 - .0212 * j / m) for j in range(m + 1)]], M['showtape'], t + .0014, 'masking tape', u, y, q)
        bold_line(f, s, u, y, .0112, M['marker'], w - .0030, t + .0019, q, HAND, .010, 1)


def transport(R, n0):
    f, M = R.f, R.M; a = R.unit(n0, 3, M['beige'], .0040, seg=2); flats(f, [(.0570, .0582, a + .012, a + .121)], M['ink'], None, 'divider')
    tape(f, 'RUN', -.1730, a + .1130, .062, .0185); f.button('Run the loaded show', -.1730, a + .057, .0235, M['greencap'], .0165)
    tape(f, 'PRELOAD', -.0960, a + .1130, .078, .0170); key_lamp(R, 'Preload the show', -.0960, a + .057, .0300)
    for u, n, s in ((-.0340, 'Retry the mining assets', 'RETRY\nASSETS'), (.0210, 'Release MovieCritic', 'RELEASE\nCRITIC')): f.key(n, u, a + .057, .0300, .0230, M['key'], .0095); say(f, s, u, a + .0870, .0056, M['ink'], .050, res=2)
    tape(f, 'SOUND', .1370, a + .0205, .080, .0170)
    for u, n, s in ((.0880, 'Show music', 'MUSIC'), (.1370, 'Show sound effects', 'EFFECTS'), (.1860, 'Show dialogue', 'DIALOGUE')): switch(R, n, u, a + .0880, .92); say(f, s, u, a + .0480, .0060, M['ink'], .047, res=2); say(f, 'OFF', u, a + .1200, .0042, M['ink'])


TAPES = ('MIB', 'MINECRAFT', 'KISS CAM', 'WESTERN', 'RATATOUILLE', 'GLORP', 'NOPE', 'INCEPTION', 'PARANORMAL', 'TRUMAN', 'DUNE', 'OZ', 'SORTING HAT', 'HEIST')


def tapes(R, n0):                                        # an open shelf: every show on its own tape (SLSquare35)
    f, M = R.f, R.M; a, b = R.span(n0, 5); W, H, D = .0252, .1880, .1030; f.top = 0; u = -.2170; y = b - .0036
    f.box('shelf', -.2230, .2230, b - .0035, b, -.170, -.0002, M['black'], bevel=0); f.box('shelf lip', -.2225, .2225, b - .0034, b, 0, .0030, M['black'], bevel=0)
    for s in (-1, 1): f.box('shelf ear', *sorted((s * .2230, s * PW)), a, b, 0, .0030, M['black'], bevel=0); [R.screw(s * .2322, q, .0030) for q in (a + .0085, b - .0085)]
    for i, s in enumerate(TAPES):
        h = -.0080 - (i * 37 % 11) * .0009 + (.018 if i == 6 else 0); t = 0; c, v = u + W / 2, y - H / 2; u += W + .0004
        if i == len(TAPES) - 1: q = math.radians(9.5); t = -q; c = u - W - .0004 + W / 2 * math.cos(q) + H / 2 * math.sin(q); v = y - H / 2 * math.cos(q) - W / 2 * math.sin(q)
        f.fix(box('tape', -W / 2 + .0002, W / 2 - .0002, -H / 2, H / 2, -D, 0, M['plastic'], bevel=.0008, seg=1), c, v, h, t)
        flats(f, [(-.0098, .0098, -.0780, .0655)], M['card' if i % 5 else 'yellowcard'], h, 'tape label', c, v, t); flats(f, [(-.0098, .0098, .0660, .0720)], M[('redcap', 'stripe', 'greencap')[i % 3]], h, 'color code', c, v, t)
        say(f, s, c, v - .005, .0090, M['biro' if i % 3 else 'ink'], .128, HAND, h + .0003, t - HV)
    f.box('cleaner', .1880, .2190, y - .078, y, -.075, -.022, M['card'], bevel=.0006, seg=1); say(f, 'HEAD\nCLEANER', .2035, y - .050, .0046, M['redcap'], .027, h=-.022); flats(f, [(.1880, .2190, y - .024, y - .014)], M['stripe'], -.0220, 'band')


def video(R, n0):                                        # a dead tape recorder, two units high
    f, M = R.f, R.M; a = R.unit(n0, 2, M['black']); f.box('deck front', -.2150, .2150, a + .005, a + .082, .0030, .0120, M['plastic'], bevel=.0016, seg=2); f.top = .0120
    f.box('tape door frame', -.200, -.030, a + .013, a + .044, .0120, .0132, M['gun'], bevel=.0004, seg=1); flats(f, [(-.196, -.034, a + .016, a + .041)], M['dark'], .0132, 'tape slot'); prism(f, 'tape door', [(a + .0180, .0137), (a + .0180, .0152), (a + .0385, .0146), (a + .0385, .0137)], -.194, -.036, M['plastic'])
    flats(f, [(-.010, .100, a + .013, a + .044)], M['glass'], None, 'clock window'); say(f, '12:00', .060, a + .0285, .0125, M['amberdim'], font='C:/Windows/Fonts/consolab.ttf', h=.0125); say(f, 'STOP', .010, a + .0285, .0042, M['amberdim'], h=.0125)
    for i in range(6): f.box('deck key', -.196 + i * .0265, -.1735 + i * .0265, a + .058, a + .0665, .0120, .0142, M['pcdark'], bevel=0)
    say(f, 'DINKSOUND', .158, a + .020, .0062, M['print'], .080)
    for i in range(3): R.jack(.130 + i * .024, a + .062, .0048)
    R.strip('spare, dead', .044, a + .0635, .105, .0165, -.02, cap=.0070, h=.0124)


def cart(R, n0):                                         # SLSquare22: a cartridge player from the old fanfare system
    f, M = R.f, R.M; a = R.unit(n0, 3, M['black']); f.box('cart front', -.2150, .2150, a + .006, a + .1275, .0030, .0140, M['pc'], bevel=.0022, seg=2); f.top = .0140
    for i in range(2): meter(R, -.1740, a + .037 + i * .057, .058, .046, -.62)
    flats(f, [(-.1310, -.1300, a + .014, a + .120), (.1170, .1180, a + .014, a + .120)], M['ink'], None, 'seams')
    f.box('cart window', -.118, .104, a + .016, a + .036, .0140, .0156, M['plastic'], bevel=.0006, seg=1); flats(f, [(-.114, .100, a + .019, a + .033)], M['redoff'], .0156, 'red window')
    f.box('cart slot', -.060, .046, a + .046, a + .076, .0140, .0165, M['plastic'], bevel=.0010, seg=1); f.box('cartridge', -.052, .038, a + .050, a + .072, .0165, .0420, M['gun'], bevel=.0014, seg=1); flats(f, [(-.046, .032, a + .053, a + .069)], M['card'], .0420, 'cart label'); say(f, 'FANFARE 2', -.007, a + .061, .0066, M['redcap'], .068, HAND, .0423)
    for u, v, m in ((-.106, .061, 'yellowoff'), (-.082, .061, 'redoff'), (.066, .061, 'yellowoff'), (.090, .061, 'greenoff')): f.box('cart lamp', u - .0085, u + .0085, a + v - .0075, a + v + .0075, .0140, .0168, M[m], bevel=.0008, seg=1)
    say(f, 'CART PLAYER', .1665, a + .024, .0040, M['ink'], .080); say(f, 'DGG AUDIO', .1665, a + .037, .0062, M['ink'], .080); R.slots(.130, .203, a + .052, a + .110, 2, 7, .0040, .0036)
    R.strip('BROKEN  use the keys above', -.007, a + .0995, .205, .0200, .012, cap=.0080, h=.0144)


def cables(R, n0):                                       # a missing panel: rails with their holes, cables behind
    f, M = R.f, R.M; a, b = R.span(n0, 3); f.top = 0
    for s in (-1, 1): f.box('rail', *sorted((s * .2225, s * PW)), a, b, -.0030, 0, M['steel'], bevel=0); flats(f, [(s * .2322 - .0035, s * .2322 + .0035, a + (i + .5) * U / 3 - .0035, a + (i + .5) * U / 3 + .0035) for i in range(9)], M['dark'], 0, 'rail holes')
    f.box('back card', -.150, .190, a, b, -.126, -.122, M['gun'], bevel=0)
    for i in range(4): f.box('terminal', -.100 + i * .062, -.055 + i * .062, a + .035, a + .058, -.122, -.100, M['card'], bevel=.0010, seg=1); flats(f, [ring(-.0925 + i * .062 + j * .010, a + .0465, .0028, 8) for j in range(4)], M['steel'], -.100, 'terminal screws')
    for u0, u1, sag, h, m, r in ((-.205, -.06, .055, -.050, 'cablegrey', .0050), (-.190, .03, .030, -.075, 'plastic', .0055), (-.170, .11, .070, -.060, 'plastic', .0042), (.190, .06, .050, -.045, 'redcap', .0030), (.178, -.03, .062, -.085, 'cablegrey', .0040), (.168, .13, .022, -.110, 'stripe', .0034)):
        f.fix(tube('loose cable', [(u0, a, h * .6), (u0 + (u1 - u0) * .10, a + .040, h * .6 + .010), (u0 + (u1 - u0) * .45, a + .045 + sag, h * .6 + .015), (u1, a + .078 + sag * .4, h * .6 - .010), (u1 + .004, a + .052, -.102)], r, M[m], seg=0, res=1))
    f.fix(tube('loom', [(.206, a, -.040), (.210, a + .06, -.030), (.203, b, -.042)], .0085, M['plastic'], seg=4, res=3))


def amp2(R, n0, name, live=True):                        # low black amplifier: vents, a blue stripe, two level knobs, signal lamps
    f, M = R.f, R.M; a = R.unit(n0, 2, M['black']); R.slots(-.075, .060, a + .012, a + .070, 5, 6, .0038, .0046); f.box('stripe', -.2215, .2215, a + .0755, a + .0785, .0030, .0036, M['stripe'], bevel=0)
    f.box('power well', -.206, -.176, a + .020, a + .064, .0030, .0050, M['plastic'], bevel=.0010, seg=1); f.box('power rocker', -.202, -.180, a + .024, a + .060, .0050, .0082, M['redlit' if live else 'redcap'], bevel=.0012, seg=1)
    say(f, name, -.165, a + .025, .0078, M['print'], .080, align=-1); say(f, 'DINKSOUND', -.165, a + .042, .0046, M['print'], .080, align=-1)
    for i, u in enumerate((.105, .160)): R.dial(u, a + .0370, .0130, -.5 + i * .35); say(f, 'CH ' + str(i + 1), u, a + .0640, .0038, M['print'])
    for i in range(5): R.led(.2020, a + .018 + i * .0100, ('redoff', 'amberoff', 'ledgreen', 'ledgreen', 'ledgreen')[i] if live else 'plastic', .0021)


def amp3(R, n0, name):                                   # tall gray amplifier with two fans, meters and handles
    f, M = R.f, R.M; a = R.unit(n0, 3, M['gun'], .0040, seg=2); R.handles(a + .018, a + .116)
    for u in (-.138, -.050): R.fan(u, a + .066, .0355)
    say(f, name, .013, a + .022, .0090, M['print'], .100, align=-1)
    for i in range(2): meter(R, .0400 + i * .062, a + .0690, .050, .036, .3 - i * .5)
    for i in range(2): R.led(.150, a + .060 + i * .015, 'ledgreen' if i else 'amberlit'); say(f, 'ON' if i else 'TEMP', .1590, a + .060 + i * .015, .0040, M['print'], align=-1)
    R.slots(.013, .186, a + .098, a + .124, 6, 3, .0040, .0044)


def exciter(R, n0):                                      # W-sound1: a blue supply, two white plates, masking tape names
    f, M = R.f, R.M; a = R.unit(n0, 3, M['blue'], .0040); say(f, 'EXCITER', -.150, a + .020, .0058, M['print']); say(f, 'DGG AUDIO', .165, a + .020, .0050, M['print'])
    for u, s in ((-.110, 'main speakers'), (.095, 'surround')):
        f.box('white plate', u - .021, u + .021, a + .032, a + .118, .0040, .0052, M['card'], bevel=.0006, seg=1)
        for y, r, m in ((.050, .0090, 'plastic'), (.076, .0060, 'redcap'), (.101, .0060, 'plastic')): dome(f, [(r, 0), (r * .96, .0110), (r * .7, .0130), (0, .0130)], M[m], u, a + y, .0052, 10, 'fuse or post')
        R.strip(s, u + .074, a + .078, .094, .0170, .015 if u < 0 else -.02, cap=.0072)


# ---------------------------------------------------------------- rack B: the shows' options
def monitor(R, n0):                                      # a twelve inch monitor in a rack frame
    f, M = R.f, R.M; a, b = R.span(n0, 6); w, h, B = .2700, .2060, .0170; uc, vc, h0 = -.0560, (a + b) / 2, .0040; T = .0060
    z = lambda x, y: h0 - B * ((2 * x / w) ** 2 + (2 * y / h) ** 2) / 2; X, Y = w / 2 + .0155, h / 2 + .0140          # glass; the opening in the plate
    for q in ((-PW, uc - X, a, b), (uc + X, PW, a, b), (uc - X, uc + X, a, vc - Y), (uc - X, uc + X, vc + Y, b)): f.box('monitor plate', *q, 0, T, M['gun'], bevel=0)
    f.top = T; [R.screw(u, v, T) for u in (-.2322, .2322) for v in (a + .010, vc, b - .010)]; bm = bmesh.new(); rows = []; n = 7
    for x, y, r, fn in ((X + .004, Y + .004, .010, T), (X + .003, Y + .003, .010, T + .0070), (X - .001, Y - .001, .010, T + .0095), (X - .005, Y - .005, .012, T + .0080), (w / 2 + .0010, h / 2 + .0010, .020, None)):   # a soft lip, then a funnel that follows the glass
        o = [(sx * (x - r) + r * math.cos(q), sy * (y - r) + r * math.sin(q)) for sx, sy, a0 in ((1, 1, 0), (-1, 1, HV), (-1, -1, math.pi), (1, -1, 3 * HV)) for q in [a0 + HV * i / (n - 1) for i in range(n)]]; rows.append([bm.verts.new(P(uc + u, vc + v, z(u, v) + .0006 if fn is None else fn)) for u, v in o])
    for A, C_ in zip(rows, rows[1:]):
        for i in range(len(A)): j = (i + 1) % len(A); bm.faces.new((A[i], A[j], C_[j], C_[i]))
    me = bpy.data.meshes.new('tube frame'); bm.to_mesh(me); bm.free(); f.fix(add('tube frame', _up(me), M['plastic'], smooth=True))
    bm = bmesh.new(); nx, ny = 10, 8; gx, gy = w / 2 + .004, h / 2 + .004; G = [[bm.verts.new(P(uc + x, vc + y, z(x, y) - .0015)) for x in [-gx + 2 * gx * i / nx for i in range(nx + 1)]] for y in [-gy + 2 * gy * j / ny for j in range(ny + 1)]]
    for j in range(ny):
        for i in range(nx): bm.faces.new((G[j][i], G[j + 1][i], G[j + 1][i + 1], G[j][i + 1]))
    me = bpy.data.meshes.new('tube glass'); bm.to_mesh(me); bm.free(); f.fix(add('tube glass', _up(me), M['tubeglass'], smooth=True)); f.crt('crt cast', uc, vc, w, h, B, h0)
    u = .1560; say(f, 'DINK DONK', u, a + .024, .0072, M['print'], .090); say(f, 'CAST MONITOR', u, a + .038, .0046, M['print'], .090); R.slots(.114, .200, a + .056, a + .156, 2, 12, .0050, .0042)
    for i, s in enumerate(('BRIGHT', 'CONTR', 'V HOLD')): R.trimmer(.130 + i * .026, a + .182, i * .7); say(f, s, .130 + i * .026, a + .1925, .0032, M['print'])
    R.led(.130, a + .222, 'ledgreen', .0034); say(f, 'POWER', .1395, a + .222, .0044, M['print'], align=-1)


def cast(R, n0):
    f, M = R.f, R.M; a = R.unit(n0, 2, M['beige'], .0040, seg=2); tape(f, 'CAST', -.1760, a + .0300, .074, .0190); say(f, 'PRESS, TYPE\nA NAME', -.1760, a + .0610, .0046, M['ink'], .082, res=2)
    for i in range(3):
        u = -.0480 + i * .1000; f.box('ticket holder', u - .0420, u - .0035, a + .0160, a + .0470, .0040, .0052, M['plastic'], bevel=.0005, seg=1); q = .05 - i * .045
        flats(f, [(-.0165, .0165, -.0100, .0100)], M['ticket'], .0054, 'ticket', u - .0228, a + .0315, q); say(f, 'ADMIT\nONE', u - .0228, a + .0315, .0046, M['ink'], .025, h=.0057, turn=q)
        f.key('Cast ticket ' + str(i + 1), u + .0215, a + .0315, .0300, .0230, M['key'], .0095); tape(f, 'TICKET ' + str(i + 1), u, a + .0700, .0800, .0165)


def choices(R, name, u, v, words, sweep, r=.0180, cap=.0050, far=.0085, push=.0085):
    f = R.f; f.pointer(name, u, v, len(words), r, .0165, None, sweep)
    for i, s in enumerate(words):
        q = -sweep + 2 * sweep * i / (len(words) - 1); d = r * 1.5 + (far if len(s) > 2 else .0055); say(f, s, u + d * math.sin(q) + (math.copysign(push, q) if len(s) > 2 and abs(q) > .1 else 0), v - d * math.cos(q), cap, R.M['print'], .042, res=2)


def column(R, a, u, head, word): tape(R.f, head, u, a + .0230, .0980, .0165); say(R.f, word, u, a + .1520, .0064, R.M['print'], .098, res=2)


def trims(R, n0):
    f, M = R.f, R.M; a = R.unit(n0, 4, M['sage'], .0040, seg=2); us = [-.1590 + i * .1060 for i in range(4)]
    flats(f, [(u + .0525, u + .0535, a + .040, a + .160) for u in us[:3]], M['print'], None, 'dividers')
    for u, head, n, s in zip(us, ('MEN IN BLACK', 'MINECRAFT', 'PARANORMAL'), ('Men in Black: gentle flash', 'Minecraft: the miner respawns', 'Paranormal Activity: jump scare'), ('GENTLE FLASH', 'RESPAWN', 'JUMP SCARE')):
        column(R, a, u, head, s); switch(R, n, u, a + .0950, 1.1); say(f, 'ON', u, a + .0610, .0052, M['print']); say(f, 'OFF', u, a + .1270, .0052, M['print'])
    column(R, a, us[3], 'KISS CAM', 'NEIGHBOR'); choices(R, 'Kiss Cam: which neighbor', us[3], a + .1020, ('LEFT', 'RIGHT'), .75)


def trims2(R, n0):
    f, M = R.f, R.M; a = R.unit(n0, 4, M['sage'], .0040, seg=2); us = (-.1590, -.0530, .0530); flats(f, [(x - .0005, x + .0005, a + .040, a + .160) for x in (-.1060, 0)], M['print'], None, 'dividers')
    column(R, a, us[0], 'WESTERN', 'WINNER'); choices(R, 'Western Showdown: winner', us[0], a + .1020, ('RANDOM', 'PEPE', 'YEE'), .95)
    column(R, a, us[1], 'INCEPTION', 'SOUNDTRACK'); choices(R, 'Inception: soundtrack', us[1], a + .1020, ('TIME', 'DESTAB.'), .75)
    column(R, a, us[2], 'RATATOUILLE', 'CLIP'); choices(R, 'Ratatouille: flashback clip', us[2], a + .0990, '1234567', 2.05, cap=.0058)
    # what the seven positions are, on a card that somebody taped over the empty end of the panel
    u, v, q, h = .1640, a + .0890, .022, .0040; flats(f, [(-.0440, .0440, -.0700, .0700)], M['paper'], h, 'clip list', u, v, q); c, s_ = math.cos(q), math.sin(q); say(f, 'CLIPS', u, v - .0565, .0068, M['redcap'], font=HAND, h=h + .0003, turn=q)
    for i, s in enumerate(('1 shuffle', '2 new coat', '3 a joke', '4 shrooms', '5 outpaced', '6 cold hands', '7 yelling')): y = -.0400 + i * .0160; say(f, s, u - .0370 * c - y * s_, v + y * c - .0370 * s_, .0070, M['biro'], .072, HAND, h + .0003, q, align=-1)
    flats(f, [(-.0170, .0170, -.0060, .0060)], M['masking'], h + .0006, 'tape', u + .001, v - .0705, -.05)


def sorting(R, n0):
    f, M = R.f, R.M; a = R.unit(n0, 4, M['blue'], .0040, seg=2); us = [-.1780 + i * .0890 for i in range(5)]
    tape(f, 'SORTING HAT', -.1340, a + .0230, .1500, .0180); flats(f, [(-.0450, .2160, a + .0225, a + .0235), (-.0450, -.0440, a + .042, a + .160)], M['print'], None, 'rules')
    choices(R, 'Sorting Hat: guests', us[0], a + .1000, '123', .80, .0170, cap=.0062); say(f, 'GUESTS', us[0], a + .1500, .0064, M['print'], res=2)
    switch(R, 'Sorting Hat: keep the house emotes', us[1], a + .0980); say(f, 'ON', us[1], a + .0660, .0048, M['print']); say(f, 'OFF', us[1], a + .1270, .0048, M['print']); say(f, 'KEEP EMOTES', us[1], a + .1500, .0064, M['print'], .078, res=2)
    for i in range(3): choices(R, 'Sorting Hat: house ' + str(i + 1), us[2 + i], a + .1000, ('ANY', 'PEPE', 'YEE'), .80, .0170, .0050, .0095, .0060); say(f, 'HOUSE ' + str(i + 1), us[2 + i], a + .1500, .0064, M['print'], res=2)


def keyboard(k, R, n0):                                  # a drawer pulled out under the options: names are typed here
    f, M = R.f, R.M; a, b = R.span(n0, 3); f.top = 0; y = b - .0220; out = .1950
    for s in (-1, 1): f.box('drawer side', s * .2215 - .0010, s * .2215 + .0010, y - .012, y + .0140, -.200, out, M['black'], bevel=0); f.box('drawer ear', *sorted((s * .2230, s * PW)), a, b, 0, .0030, M['black'], bevel=.0008, seg=1); [R.screw(s * .2322, q, .0030) for q in (a + .0085, b - .0085)]
    f.box('drawer', -.2203, .2203, y, y + .0030, -.200, out, M['black'], bevel=0); f.box('drawer front', -.2280, .2280, y - .0070, y + .0160, out, out + .0040, M['black'], bevel=.0012, seg=2)
    e = f.mat(-.004, y - .0046, .0980).translation; K = k.face(e.x, e.z, -e.y, 'right', HV - .055); S = .0186; W = 21.2 * S / 2           # lies flat, a little raised at the back
    prism(K, 'keyboard', [(-.0800, 0), (-.0800, .0190), (-.0740, .0225), (.0680, .0150), (.0760, .0105), (.0760, 0)], -W, W, M['pc'], .0016); top = lambda v: .0225 - (v + .0740) * .0075 / .142
    lay = [('`1234567890-=', 0, 0), ('QWERTYUIOP[]', 1, 1.5), ("ASDFGHJKL;'", 2, 1.8), ('ZXCVBNM,./', 3, 2.3)]; keys = [(x, -1.35, 1, 1) for x in (0, 2, 3, 4, 5, 6.5, 7.5, 8.5, 9.5, 11, 12, 13, 14)]
    for s, j, x0 in lay: keys += [(x0 + i, j, 1, 0) for i in range(len(s))]
    keys += [(13, 0, 2, 1), (0, 1, 1.5, 1), (13.5, 1, 1.5, 1), (0, 2, 1.8, 1), (12.8, 2, 2.2, 1), (0, 3, 2.3, 1), (12.3, 3, 2.7, 1), (0, 4, 1.5, 1), (2, 4, 1.5, 1), (3.6, 4, 7, 0), (10.7, 4, 1.5, 1), (13.5, 4, 1.5, 1)]
    keys += [(16.3 + i, j, 1, int(j == 0 or i == 3)) for j in range(4) for i in range(4)] + [(16.3, 4, 2, 0), (18.3, 4, 1, 0), (19.3, 4, 1, 1)]
    for m, dark in (('key', 0), ('pcdark2', 1)):
        bm = bmesh.new()
        for x, j, n, d in keys:
            if d != dark: continue
            u0 = -W + .0070 + x * S; u1 = u0 + n * S - .0018; v0 = -.0400 + j * S; v1 = v0 + S - .0018; h = top((v0 + v1) / 2) - .0005; i = .0022
            lo = [bm.verts.new(P(*q, h)) for q in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]; hi = [bm.verts.new(P(*q, h + .0078)) for q in ((u0 + i, v0 + i * .6), (u1 - i, v0 + i * .6), (u1 - i, v1 - i), (u0 + i, v1 - i))]
            bm.faces.new(hi[::-1]); [bm.faces.new((lo[(q + 1) % 4], lo[q], hi[q], hi[(q + 1) % 4])) for q in range(4)]
        me = bpy.data.meshes.new('keys'); bm.to_mesh(me); bm.free(); K.fix(add('keys', _up(me), M[m]))
    for s, j, x0 in lay:
        for i, c in enumerate(s):
            if c.isalnum(): v = -.0400 + j * S; say(K, c, -W + .0070 + (x0 + i) * S + .0068, v + .0062, .0040, M['ink'], h=top(v + .0084) + .0073)
    say(K, 'DGG', W - .024, -.0600, .0045, M['ink'], h=top(-.06)); [flats(K, [ring(W - .070 + i * .013, -.0600, .0020, 8)], M['ledgreen' if i == 0 else 'dark'], top(-.06), 'lock lamp') for i in range(3)]


# ---------------------------------------------------------------- the racks themselves
def cabinet(k, R, side):
    f, M = R.f, R.M; r = M['rack']; o = RW - .0010; a, b = -(TOP + .040), 0; D = -DEEP
    for s in (-1, 1):                                    # posts: they stand a little proud, so the panels sit in a frame
        f.box('post', *sorted((s * (PW + .0008), s * o)), a, b, -.030, .0110, r, bevel=.0024, seg=2); f.box('side', *sorted((s * (o - .0030), s * (o - .0005))), a + .002, b, D, -.030, r, bevel=0); f.box('inner side', *sorted((s * .2445, s * .2465)), -TOP, -Y0, -.300, -.030, M['black'], bevel=0)
    f.box('top front', -PW - .0008, PW + .0008, a, -TOP - .0006, -.030, .0110, r, bevel=.0024, seg=2); f.box('top', -o + .003, o - .003, a + .001, a + .003, D, -.030, r, bevel=0)
    f.box('plinth', -PW - .0008, PW + .0008, -Y0 + .0006, b, -.030, .0060, r, bevel=.0020, seg=2); R.f.top = .0060; R.slots(-.200, .200, -.072, -.028, 10, 3, .008, .0060)
    f.box('inside', -.2440, .2440, -TOP, -Y0, -.300, -.297, M['dark'], bevel=0)
    f.top = .0110; flats(f, [(-.030, .030, a + .010, a + .030)], M['steel'], None, 'name plate'); say(f, 'EVENT RACK ' + ('A' if side < 0 else 'B'), 0, a + .020, .0052, M['ink'], .054, h=.0114)
    for s in (-1, 1): flats(f, [ring(s * (PW + o) / 2, -(.30 + i * .44), .0036, 8) for i in range(5)], M['steel'], .0110, 'post rivets')


def lamp(R, n0):                                         # a hooded work lamp over each bay
    f, M = R.f, R.M; a = R.unit(n0, 2, M['black']); c = a + .034; R.led(-.198, a + .073, 'ledgreen', .0024)
    n = 9; q = [(.0250 * math.cos(math.pi * (1 + i / (n - 1))), .0250 * math.sin(math.pi * (1 + i / (n - 1)))) for i in range(n)]              # half a pipe, open downward
    for s in (-1, 1): f.box('lamp arm', s * .172 - .006, s * .172 + .006, c - .008, c + .002, .0030, .0385, M['steel'], bevel=.0010, seg=1); prism(f, 'hood end', [(c + .012 + y, .062 + x) for x, y in q], s * .1860 - .0008, s * .1860 + .0008, M['rack']); f.fix(rod('lamp socket', (s * .1700, c + .006, .062), (s * .1850, c + .006, .062), .0110, M['plastic'], 8))
    prism(f, 'hood', [(c + .012 + y, .062 + x) for x, y in q] + [(c + .012 + y * .92, .062 + x * .92) for x, y in q[::-1]], -.1852, .1852, M['rack'])
    f.fix(rod('lamp tube', (-.170, c + .006, .062), (.170, c + .006, .062), .0065, M['warm'], 10, caps=False)); LAMPS.append(f.mat(0, c + .0155, .062) @ Matrix.Rotation(-HV + .42, 4, 'X'))


def surroundings(k, L, R):                               # sides, papers, cables, what lies on top, power
    M = k.M; top = F + TOP + .040; x0, x1 = XF + .030, XF + DEEP; zl, zr = ZM + L.uc - RW, ZM + R.uc + RW; f_ = k.fix; hw = (x1 - x0) / 2
    G = k.face((x0 + x1) / 2, F + 1.05, zl + .0010, 'back'); H = k.face((x0 + x1) / 2, F + 1.05, zr - .0010, 'front')
    for S in (G, H):                                     # the outer sides: louvres below and above, seams, screws
        S.top = 0; S.box('side panel', -hw + .012, hw - .012, -1.035, .930, 0, .0030, M['rack'], bevel=.0010, seg=1); S.top = .0030
        for v0 in (-.990, .640):
            for i in range(12): prism(S, 'louvre', [(0, 0), (.0110, .0085), (.0128, .0075), (.0128, 0)], -.150, .150, M['rack'], 0, 0, v0 + i * .0190, .0030)
            flats(S, [(-.149, .149, .0130 + i * .0190, .0165 + i * .0190) for i in range(12)], M['dark'], .0030, 'louvre gaps', 0, v0)
        for u in (-hw + .024, hw - .024):
            for v in (-1.022, -.55, -.06, .43, .915): dome(S, [(.0060, 0), (0, .0024)], M['steel'], u, v, .0030, 8, 'side screw')
    def sheet(S, u, v, w, h, turn, lines, head):
        c, s = math.cos(turn), math.sin(turn); at = lambda x, y: (u + x * c - y * s, v + x * s + y * c); flats(S, [(-w / 2, w / 2, -h / 2, h / 2)], M['paper'], .0034, 'sheet', u, v, turn); say(S, head, *at(0, -h / 2 + .024), .0085, M['ink'], w - .03, h=.0038, turn=turn)
        for i, t in enumerate(lines): say(S, t, *at(-w / 2 + .016, -h / 2 + .050 + i * .0190), .0072, M['biro'], w - .03, HAND, .0038, turn, align=-1)
        for x in (-1, 1): flats(S, [(-.018, .018, -.0065, .0065)], M['masking'], .0040, 'tape', *at(x * (w / 2 - .012), -h / 2 + .002), turn + x * .5)
    sheet(H, .035, -.470, .205, .280, -.018, ('fri   kiss cam, heist', 'sat   western 21:30', 'sun   dune (long!)', 'mon   nothing', '', 'critic stays seated?', 'RELEASE CRITIC'), 'SHOW ORDER')
    flats(G, [ring(.150, -.500, .024, 18)], M['yellowcard'], .0030, 'tested sticker'); say(G, 'OK\n3 97', .150, -.500, .0080, M['ink'], .040, HAND, .0034, .12); G.box('id plate', -.060, .060, -.520, -.470, .0030, .0042, M['steel'], bevel=.0006, seg=1); say(G, 'RACK A', 0, -.495, .0080, M['ink'], .10, h=.0042)
    # a bundle from both rack tops into the trunking above (its underside is 2.27 over the floor)
    end = F + 2.2695; kinds = ('plastic', 'cablegrey', 'plastic', 'plastic', 'cablegrey', 'stripe')
    for i in range(6): z = zl + .150 + i * .0135; f_(tube('riser', [P_(14.255 + (i % 3) * .012, top + .002, z), P_(14.262 + (i % 3) * .012, top + .070, z + .004), P_(14.372, top + .078 + (i % 2) * .008, z - .010), P_(14.372, end, z - .010)], (.0060, .0048, .0064, .0052, .0062, .0045)[i], M[kinds[i]], seg=0, res=1))
    for i in range(4): z = zr - .200 + i * .0150; f_(tube('riser', [P_(14.270, top + .002, z), P_(14.274, top + .060, z), P_(14.372, top + .074, z + .008), P_(14.372, end, z + .008)], (.0058, .0066, .0050, .0060)[i], M[kinds[i]], seg=0, res=1))
    for a, b in ((zl + .125, zl + .240), (zr - .222, zr - .132)): f_(box('brush frame', 14.225, 14.305, a, b, top - .0005, top + .006, M['plastic'], bevel=.0015, seg=1))
    # what ended up on top: a coil of cable, a carton of fuses, a red dome (ccosp11)
    x, z = 14.020, zl + .150; f_(tube('cable coil', [P_(x + (.100 + .007 * math.sin(i * 1.7)) * math.cos(i * .72), top + .0065 + i * .0012, z + (.100 + .007 * math.sin(i * 1.7)) * math.sin(i * .72)) for i in range(22)], .0060, M['plastic'], seg=0, res=1))
    T = Matrix.Translation(P(14.030, zr - .150, top)) @ Matrix.Rotation(.16, 4, 'Z')
    for q in (box('carton', -.095, .095, -.070, .070, 0, .082, M['carton'], bevel=.0015, seg=1), box('carton tape', -.0955, .0955, -.018, .018, .040, .0826, M['masking'], bevel=0)): f_(place(q, T))
    x, z = 13.930, ZM + .060; f_(lathe('beacon foot', x, z, [(.044, top), (.044, top + .010), (.038, top + .015), (.035, top + .024)], M['plastic'], 24)); f_(lathe('beacon dome', x, z, [(.033, top + .024), (.033, top + .052), (.029, top + .066), (.019, top + .076), (0, top + .080)], M['beacon'], 20))
    # power: conduit down the wall to a box, a gray flex into the side of the rack (macarthur10)
    z = zl - .105; f_(rod('conduit', (14.383, z, F + .520), (14.383, z, end), .0125, M['cablegrey'], 12, caps=False))
    for y in (.95, 1.65, 2.10): f_(box('strap', 14.368, 14.400, z - .034, z + .034, F + y, F + y + .020, M['steel'], bevel=.0010, seg=1))
    f_(box('power box', 14.318, 14.400, z - .062, z + .062, F + .360, F + .520, M['gun'], bevel=.004, seg=2)); W = k.face(14.318, F + .440, z, 'right'); flats(W, [ring(x * .050, y * .068, .0040, 8) for x in (-1, 1) for y in (-1, 1)], M['steel'], 0, 'box screws'); say(W, '20 A', 0, -.030, .0085, M['redcap'], .09)
    y = F + .145; f_(tube('flex', [P_(14.355, F + .362, z), P_(14.355, F + .190, z), P_(14.300, y, z + .020), P_(14.250, y, zl)], .0150, M['cablegrey'], seg=8, res=5)); f_(rod('flex nut', (14.355, z, F + .345), (14.355, z, F + .361), .0205, M['steel'], 8)); f_(rod('flex nut', (14.250, zl - .016, y), (14.250, zl - .002, y), .0205, M['steel'], 8))


def build(M):
    M = dict(M); LAMPS.clear(); PIV = {}
    M.update(rack=paint('rack black', (.0165, .0170, .0185), .50, crinkle=.35, wear=.85, radius=.006, dirt=.45, grime=.5, metal=(.24, .23, .21)), stripe=plain('stripe blue', (.020, .085, .260), .45), blade=plain('fan blade', (.030, .031, .033), .45),
             card=plain('name strip', (.60, .57, .48), .55, vary=.14), showcard=plain('show name strip', (.74, .71, .61), .55, vary=.08), showtape=plain('show tape', (.66, .53, .29), .85, vary=.16), marker=plain('marker', (.010, .010, .014), .6), yellowcard=plain('yellow label', (.62, .47, .12), .6), paper=plain('paper', (.66, .64, .56), .8, vary=.10), ticket=plain('ticket', (.62, .33, .20), .8), biro=plain('biro', (.012, .022, .170), .7), meter=plain('meter face', (.60, .55, .38), .5),
             ledgreen=glow('green led', (.10, 1, .22), 1.5), amberlit=glow('amber led', (1, .42, .04), 1.6), redlit=glow('red neon', (1, .012, .008), .11), amberdim=glow('amber digits', (1, .38, .04), .85), redoff=plain('red window', (.070, .004, .004), .22, coat=.5), amberoff=plain('amber off', (.10, .040, .004), .3, coat=.3),
             yellowoff=plain('yellow lamp off', (.36, .26, .035), .35, coat=.3), greenoff=plain('green lamp off', (.020, .110, .050), .35, coat=.3), cablegrey=plain('gray cable', (.120, .125, .125), .5), pcdark2=plain('gray keys', (.235, .200, .145), .42, coat=.15, vary=.2), tubeglass=plain('tube glass', (.0062, .0082, .0070), .085, coat=.6, vary=.1),
             beacon=plain('red dome', (.150, .008, .006), .20, coat=.6, vary=.2), carton=plain('cardboard', (.270, .165, .085), .85, vary=.25), warm=glow('rack lamp', (1, .80, .50), 3.2))
    M['dark'] = plain('hole', (.0015, .0015, .0016), 1, vary=0); M['dark'].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0      # openings stay black under the grazing rack lamps
    k = Kit90(M, 'wall1', PIV); L, R = Rack(k, -RW), Rack(k, RW)
    for r, s in ((L, -1), (R, 1)): cabinet(k, r, s); r.vent(43, 2); lamp(r, 41)
    speaker(L, 37); display_unit(L, 34); show_keys(L, 29); transport(L, 26); L.mesh_filler(25); tapes(L, 20); video(L, 18); cart(L, 15); L.vent(14, skip=(1,)); amp2(L, 12, 'PA 400'); amp2(L, 10, 'PA 400'); cables(L, 7); amp3(L, 4, 'DA-900')
    a, b = L.span(1, 3); L.unit(1, 3, M['gun']); L.slots(-.19, .19, a + .030, b - .030, 10, 4, .008, .0070)
    monitor(R, 35); cast(R, 33); trims(R, 29); trims2(R, 25); sorting(R, 21); keyboard(k, R, 18); R.vent(17); amp3(R, 14, 'DA-900'); amp2(R, 12, 'PA 400'); amp2(R, 10, 'PA 250', False); R.unit(9, 1, M['black'], skip=(0,)); exciter(R, 6); R.vent(5)
    a = R.unit(1, 4, M['gun'], skip=(3,)); R.strip('fuses are in the box on top', 0, a + .050, .190, .0200, -.015, cap=.0078)
    surroundings(k, L, R)
    for o in kit.COL.objects:                            # what stands still: single bevels, and no face where it sits on its panel
        if o.get('atlas') == 'wall1':
            if len(o.data.polygons) == 6:
                bm = bmesh.new(); bm.from_mesh(o.data); q = o.matrix_world.to_3x3(); bmesh.ops.delete(bm, geom=[g for g in bm.faces if (q @ g.normal).x > .99], context='FACES'); bm.to_mesh(o.data); bm.free()
            for m in o.modifiers:
                if m.type == 'BEVEL': m.segments = 1
    return PIV


def lights():
    for m in LAMPS:
        l = bpy.data.lights.new('rack lamp', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = .33, .018; l.energy = 1.7; l.color = (1, .80, .52)
        o = bpy.data.objects.new('rack lamp', l); kit.COL.objects.link(o); o.matrix_world = m; o.visible_camera = False
