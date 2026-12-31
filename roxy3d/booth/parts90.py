"""Ready-made 1990s controls for the booth's walls, the same ones as on the desk (console90.py).

    k = Kit90(M, 'wall1', PIV)                       # static things go to atlas 'wall1', moving ones to 'wall1c'
    f = k.face(x, y, z, side)                        # a front panel: its middle in page metres; side: 'right', 'back', 'left', 'front' = the wall it hangs on
    f.panel(u0, u1, v0, v1, M['gun']); f.toggle('Fast fill', u, v); f.word('FAST FILL', u, v + .03)

Coordinates on a face: u to the right as the viewer sees it, v DOWN, h out of the face toward the viewer, metres. `lean` tips a face back (0 = upright,
.3 = a desk panel). Names of controls are the names in shared/three-booth-walls.js: the page finds what they do by name."""
import bpy, bmesh, math
from mathutils import Matrix, Vector
from parts import *
import kit

HV = math.pi / 2
LABEL, TAPE = 'C:/Windows/Fonts/framd.ttf', 'C:/Windows/Fonts/bahnschrift.ttf'
TURN = {'front': 0, 'left': HV, 'back': math.pi, 'right': -HV}


class Kit90:
    def __init__(self, M, atlas, PIV): self.M, self.atlas, self.PIV = M, atlas, PIV
    def face(self, x, y, z, side, lean=0): return Face(self, x, y, z, TURN[side] if isinstance(side, str) else side, HV - lean)
    def fix(self, o): o['atlas'] = self.atlas; return o                     # for your own static geometry in page metres
    def mov(self, o, name): o['atlas'] = self.atlas + 'c'; o['part'] = name; return o


class Face:
    def __init__(self, k, x, y, z, ry, lean): self.k, self.o, self.ry, self.lean, self.m = k, (x, y, z), ry, lean, frame(x, y, z, ry, lean)

    # ---- placing ----
    def mat(self, u=0, v=0, h=0): return self.m @ Matrix.Translation(P(u, v, h))
    def fix(self, o, u=0, v=0, h=0, turn=0): return place(self.k.fix(o), self.mat(u, v, h) @ Matrix.Rotation(-turn, 4, 'Z'))
    def pivot(self, name, u, v, up_=0, **kw):
        q = C.inverted() @ self.mat(u, v, up_) @ C; t = q.translation                       # back into page axes
        assert name not in self.k.PIV, 'two controls called ' + name
        self.k.PIV[name] = dict(x=t.x, y=t.y, z=t.z, ry=self.ry, lean=self.lean, atlas=self.k.atlas, **kw); return self.mat(u, v, up_)
    def mov(self, o, name, m): return place(self.k.mov(o, name), m)

    # ---- static parts ----
    def box(self, name, u0, u1, v0, v1, h0, h1, mat, bevel=.002, seg=2, **kw): return self.fix(box(name, u0, u1, v0, v1, h0, h1, mat, bevel=bevel, seg=seg, **kw))
    def screw(self, u, v, r=.0052, h=0):
        M = self.k.M; t = (u * 37 + v * 91) % 3.1
        self.fix(lathe('screw', 0, 0, [(0, -.0002), (r, -.0002), (r * .96, .0007), (r * .70, .0013), (0, .0015)], M['steel'], 18), u, v, h, t)
        for q in (0, HV): self.fix(box('cross', -r * .56, r * .56, -r * .13, r * .13, .0011, .00165, M['dark'], bevel=0), u, v, h, t + q)
    def panel(self, u0, u1, v0, v1, mat, t=.0030, r=.003, h=0, screws=True, inset=.0110):
        """A front plate `t` thick, standing on h. Controls on it are placed with the default h (the plate's top is remembered)."""
        n = 5; q = []
        for cu, cv, a0 in ((u1 - r, v0 + r, -HV), (u1 - r, v1 - r, 0), (u0 + r, v1 - r, HV), (u0 + r, v0 + r, math.pi)): q += [(cu + r * math.cos(a0 + HV * i / n), cv + r * math.sin(a0 + HV * i / n)) for i in range(n + 1)]
        bm = bmesh.new(); lo, hi = ([bm.verts.new(P(u, v, e)) for u, v in q] for e in (h, h + t)); bm.faces.new(lo); bm.faces.new(hi)
        for i in range(len(q)): j = (i + 1) % len(q); bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); self.fix(from_bm('panel', bm, mat, bevel=min(.0012, t * .35), seg=2, angle=50)); self.top = h + t
        if screws:
            for u in (u0 + inset, u1 - inset):
                for v in ((v0 + inset, v1 - inset) if v1 - v0 > .05 else ((v0 + v1) / 2,)): self.screw(u, v, h=h + t)
        return h + t
    top = 0
    def tape(self, s, u, v, w=None, h=.0205, t=None):                        # blue embossed label tape: names of groups
        M = self.k.M; w = w or .0118 * len(s) * h / .0205 + .017; e = self.top if t is None else t; tilt = ((u * 53 + v * 17) % 1 - .5) * .03
        self.fix(box('tape', -w / 2, w / 2, -h / 2, h / 2, 0, .0007, M['tape'], bevel=.00025, seg=1), u, v, e, tilt); self.fix(label('tape ' + s, [s], w - .011, h * .52 / .86, M['raised'], .0006, TAPE, 1), u, v, e + .0009, tilt)
    def word(self, s, u, v, h=.0072, w=.060, m=None, t=None):                # small printed legend
        self.fix(label('print ' + s, s.split('\n'), w, h * (1 + 1.1 * s.count('\n')), m or self.k.M['print'], .0003, LABEL, 1), u, v, (self.top if t is None else t) + .0001)
    def ticks(self, u, v, r0, r1, n, a0, a1, w=.0010, big=1, m=None):
        for i in range(n):
            q = a0 + (a1 - a0) * i / (n - 1); r = r1 if i % big == 0 else r1 - (r1 - r0) * .42; self.fix(box('tick', -w / 2, w / 2, -r, -r0, 0, .0003, m or self.k.M['print'], bevel=0), u, v, self.top, q)

    # ---- controls (name = what the page looks up) ----
    def toggle(self, name, u, v, k=1.0):                                     # on = lever up
        M, t = self.k.M, self.top; self.fix(lathe('washer', 0, 0, [(0, 0), (.0170 * k, 0), (.0170 * k, .0012), (.0128 * k, .0016), (0, .0016)], M['steel'], 28), u, v, t)
        self.fix(rod('hex', (0, 0, .0014), (0, 0, .0052 * k), .0126 * k, M['chrome'], 6), u, v, t); self.fix(lathe('neck', 0, 0, [(.0092 * k, .004), (.0092 * k, .0098 * k), (.0078 * k, .0112 * k), (.0050 * k, .0100 * k), (0, .0080 * k)], M['chrome'], 24), u, v, t)
        p = self.pivot(name, u, v, t + .0075 * k, r=.019 * k, top=.034 * k, kind='toggle')
        self.mov(lathe(name, 0, 0, [(0, -.002), (.0030 * k, -.002), (.0034 * k, .008 * k), (.0050 * k, .024 * k), (.0064 * k, .0315 * k), (.0064 * k, .0350 * k), (.0048 * k, .0388 * k), (0, .0402 * k)], M['chrome'], 22), name, p)
    def button(self, name, u, v, r=.0128, mat=None, up=.0115):               # round push button
        M, t = self.k.M, self.top; self.fix(lathe('collar', 0, 0, [(0, 0), (r * 1.30, 0), (r * 1.32, .0010), (r * 1.26, .0040), (r * 1.10, .0050), (r * 1.06, .0036), (r * 1.06, .0006), (0, .0006)], M['plastic'], 30), u, v, t)
        p = self.pivot(name, u, v, t, r=r * 1.5, top=up, kind='push', travel=.0050); self.mov(lathe(name, 0, 0, [(0, .001), (r, .001), (r, up - .0028), (r * .95, up - .0010), (r * .84, up), (0, up - .0006)], mat or M['key'], 30), name, p)
    def key(self, name, u, v, w=.018, d=.013, mat=None, up=.0080):           # small rectangular equipment key
        M, t = self.k.M, self.top; self.fix(box('key well', -w / 2 - .0012, w / 2 + .0012, -d / 2 - .0012, d / 2 + .0012, 0, .0006, M['dark'], bevel=0), u, v, t)
        p = self.pivot(name, u, v, t, r=max(w, d) * .75, top=up, kind='push', travel=.0035); self.mov(box(name, -w / 2, w / 2, -d / 2, d / 2, .0004, up, mat or M['key'], bevel=min(w, d) * .13, seg=3), name, p)
    def lens(self, name, u, v, s=.024, mat=None):                            # square button that lights up amber while on
        M, t = self.k.M, self.top; b = s / 2 + .0050; e = s / 2
        for a, c, d, g in ((-b, b, -b, -e), (-b, b, e, b), (-b, -e, -e, e), (e, b, -e, e)): self.fix(box('bezel', a, c, d, g, 0, .0065, M['plastic'], bevel=.0011, seg=2), u, v, t)
        p = self.pivot(name, u, v, t, r=s * .85, top=.0070, kind='lens', travel=.0032, w=s); self.mov(box(name, -e + .0006, e - .0006, -e + .0006, e - .0006, .0006, .0068, mat or M['lens'], bevel=.0014, seg=3), name, p)
    def rocker(self, name, u, v, w=.020, d=.032, mat=None):                  # on = lower half pressed
        M, t = self.k.M, self.top; self.fix(box('rocker frame', -w / 2 - .0030, w / 2 + .0030, -d / 2 - .0030, d / 2 + .0030, 0, .0026, M['plastic'], bevel=.0010, seg=2), u, v, t)
        p = self.pivot(name, u, v, t + .0024, r=max(w, d) * .72, top=.010, kind='rocker'); s = [(-d / 2, .0008), (-d / 2 + .0008, .0028), (-d * .08, .0048), (d / 2 - .0012, .0125), (d / 2, .0108), (d / 2, -.003), (-d / 2, -.003)]
        bm = bmesh.new(); A = [[bm.verts.new((x, -y, z)) for y, z in s] for x in (-w / 2, w / 2)]; bm.faces.new(A[0]); bm.faces.new(A[1])
        for i in range(len(s)): j = (i + 1) % len(s); bm.faces.new((A[0][i], A[0][j], A[1][j], A[1][i]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); self.mov(from_bm(name, bm, mat or M['key'], bevel=.0008, seg=2, angle=25), name, p)
    def knob(self, name, u, v, r=.017, h=.018, sweep=2.36, n=11, line=None, scale=True):     # value: turns -sweep..+sweep
        M, t = self.k.M, self.top
        if scale: self.ticks(u, v, r * 1.18, r * 1.42, n, -sweep, sweep, .0009, 5 if n > 7 else 1)
        p = self.pivot(name, u, v, t + .0003, r=r * 1.25, top=h, kind='turn', sweep=sweep); bm = bmesh.new(); f = 18; c = f * 5; rows = []
        for hh, kr, fl in ((0, 1.0, 0), (h * .10, 1.0, 0), (h * .13, .95, .05), (h * .86, .91, .05), (h * .94, .88, .01), (h, .80, 0)): rows.append([bm.verts.new((r * (kr - fl * (.5 + .5 * math.cos(f * q))) * math.cos(q), r * (kr - fl * (.5 + .5 * math.cos(f * q))) * math.sin(q), hh)) for q in [2 * math.pi * i / c for i in range(c)]])
        for x, y in zip(rows, rows[1:]):
            for i in range(c): bm.faces.new((x[i], x[(i + 1) % c], y[(i + 1) % c], y[i]))
        bm.faces.new(rows[-1]); self.mov(from_bm(name, bm, M['plastic'], smooth=True, bevel=.0002, seg=1), name, p); self.mov(box(name + ' line', -.0009, .0009, -r * .80, -r * .12, h - .0002, h + .0005, line or M['print'], bevel=0), name, p)
    def pointer(self, name, u, v, n, r=.020, h=.017, mat=None, sweep=2.2, marks=True):       # choice of n: a bar-shaped selector
        M, t = self.k.M, self.top
        if marks: self.ticks(u, v, r * 1.2, r * 1.5, n, -sweep, sweep)
        p = self.pivot(name, u, v, t + .0003, r=r * 1.3, top=h, kind='turn', sweep=sweep); self.mov(lathe(name, 0, 0, [(0, 0), (r, 0), (r, h * .22), (r * .93, h * .34), (0, h * .36)], M['plastic'], 34), name, p); bm = bmesh.new()
        bar = [(-.30, .62), (.30, .62), (.36, .1), (.25, -.62), (.10, -1.02), (-.10, -1.02), (-.25, -.62), (-.36, .1)]; lo, hi = ([bm.verts.new(P(r * x * k, r * y * k, z)) for x, y in bar] for z, k in ((h * .30, 1), (h, .86))); bm.faces.new(lo); bm.faces.new(hi)
        for i in range(8): j = (i + 1) % 8; bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); self.mov(from_bm(name + ' bar', bm, mat or M['yellow'], bevel=.0010, seg=2, angle=25), name, p); self.mov(box(name + ' line', -.0007, .0007, -r * .84, -r * .28, h - .0002, h + .0004, M['dark'] if mat is None else M['print'], bevel=0), name, p)
    def fader(self, name, u, v, travel=.030, w=.016, mat=None):              # value: up is more; travel = half the way
        M, t = self.k.M, self.top; self.fix(box('fader slot', -.0018, .0018, -travel - .006, travel + .006, -.0002, .0003, M['dark'], bevel=0), u, v, t)
        for j in range(5): self.fix(box('mark', -w * .62, -.0045, -travel + j * travel / 2 - .0004, -travel + j * travel / 2 + .0004, 0, .0003, M['print'], bevel=0), u, v, t)
        p = self.pivot(name, u, v, t + .0006, r=max(.012, w * .8), top=.012, kind='slide', travel=travel); self.mov(box(name, -.0014, .0014, -.002, .002, -.0006, .006, M['steel'], bevel=0), name, p); d = .0065
        s = [(-d, .0045), (-d * .9, .0118), (-d * .4, .0125), (0, .0100), (d * .4, .0125), (d * .9, .0118), (d, .0045)]; bm = bmesh.new(); A = [[bm.verts.new(P(x, y, z)) for y, z in s] for x in (-w / 2, w / 2)]; bm.faces.new(A[0]); bm.faces.new(A[1])
        for a in range(7): b = (a + 1) % 7; bm.faces.new((A[0][a], A[0][b], A[1][b], A[1][a]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); self.mov(from_bm(name + ' cap', bm, mat or M['key'], bevel=.0006, seg=1, angle=25), name, p); self.mov(box(name + ' line', -w / 2 - .0001, w / 2 + .0001, -.0005, .0005, .0098, .0104, M['dark'], bevel=0), name, p)
    def cover(self, name, u, v, w=.032, d=.040):                             # red flip cover over the control `name` (a small button or toggle placed at the same u, v): the page opens it at the first press
        M, t = self.k.M, self.top; n = name + ' cover'; p = self.pivot(n, u, v - d / 2, t + .010, r=w, top=.022, kind='guard'); W = w / 2; s = [(-.006, -.005), (-.0065, .005), (0, .013), (.008, .017), (d * .82, .017), (d * 1.02, .008), (d * .96, -.004), (d * .85, -.007), (0, -.007)]
        for a in (-1, 1): self.fix(box('cover ear', a * (W + .0016) - .0011, a * (W + .0016) + .0011, -d / 2 - .006, -d / 2 + .007, 0, .0135, M['steel'], bevel=.0008, seg=1), u, v, t)
        def shell(rows, mat, nm):
            bm = bmesh.new(); A = [[bm.verts.new(P(x, y, z)) for y, z in rows[1]] for x in rows[0]]; bm.faces.new(A[0]); bm.faces.new(A[1]); k = len(A[0])
            for i in range(k): j = (i + 1) % k; bm.faces.new((A[0][i], A[0][j], A[1][j], A[1][i]))
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces); self.mov(from_bm(nm, bm, mat, bevel=.0006, seg=1, angle=25), n, p)
        shell(((-W, -W + .0016), s), M['red'], n + ' a'); shell(((W - .0016, W), s), M['red'], n + ' b'); shell(((-W + .0008, W - .0008), s[1:6] + [(d * .99, .0068), (d * .80, .0152), (.009, .0152), (.0012, .0116), (-.0048, .0046)]), M['red'], n + ' c')
        self.mov(rod('cover pin', (-W - .003, 0, 0), (W + .003, 0, 0), .0018, M['chrome'], 10), n, p)

    # ---- things the page draws: leave the glass dark ----
    def bar(self, name, u, v, w=.10, h=.012, n=12):                          # LED bar (0 to 1)
        M, t = self.k.M, self.top; self.fix(box('bar rim', -w / 2 - .005, w / 2 + .005, -h / 2 - .0045, h / 2 + .0045, 0, .0022, M['plastic'], bevel=.0008, seg=1), u, v, t); self.fix(box('bar glass', -w / 2 - .002, w / 2 + .002, -h / 2 - .002, h / 2 + .002, .001, .0026, M['glass'], bevel=0), u, v, t)
        self.pivot(name, u, v, t + .0029, r=w / 2, w=w, h=h, n=n, kind='bar')
    def text(self, name, u, v, w, h, cols, rows=1, style='vfd'):             # a lettered display. style: 'vfd' green, 'lcd' dark on yellow-green, 'led' red dots, 'amber'. The page fills it by name
        M, t = self.k.M, self.top; self.fix(box('display rim', -w / 2 - .005, w / 2 + .005, -h / 2 - .005, h / 2 + .005, 0, .0024, M['plastic'], bevel=.0009, seg=2), u, v, t); self.fix(box('display glass', -w / 2 - .0015, w / 2 + .0015, -h / 2 - .0015, h / 2 + .0015, .001, .0027, M['glass'], bevel=0), u, v, t)
        self.pivot(name, u, v, t + .0030, r=w / 2, w=w, h=h, cols=cols, rows=rows, style=style, kind='text')
    def lamp(self, name, u, v, r=.0032, color='green'):                      # small LED. color: green, red, amber
        M, t = self.k.M, self.top; self.fix(lathe('lamp rim', 0, 0, [(0, 0), (r * 1.5, 0), (r * 1.5, .0012), (r * 1.1, .0016), (0, .0016)], M['plastic'], 18), u, v, t); self.pivot(name, u, v, t + .0014, r=r, color=color, kind='lamp')
    def crt(self, name, u, v, w, h, bulge, up_):                             # the picture of a tube: model the dark curved glass 1.5 mm behind it (z = -bulge * ((2u/w)^2 + (2v/h)^2) / 2), the page draws on it
        self.pivot(name, u, v, up_, r=w / 2, w=w, h=h, bulge=bulge, kind='crt'); self.k.PIV[name]['lean'] = self.lean - HV
