"""JANNY cleaning cart, job 108. Built around its own center on the floor, then set down on the auditorium's front floor."""
import bpy, math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import kit
from kit import *

# Fixed neighbours (auditorium coordinates): red EXIT door u 0 v 1.2-2.1, potted plants up to u 2.7 v 0.65, stage lip
# v 0.57 from u 2.8, janny spots u 1.4 and 5.0 at v 1.55 +- .25, aisle down to them at u 3.475, seats from v 2.65.
AT = (3.10, 1.55, .327)
S = 1.20                     # room units per meter for this prop (a 1.17 m cart = 0.96)
FLOOR = (1.95, 4.25, .95, 2.35, .3285)
LINKS = {'Receivers - room excluding matte screen', 'Fill receivers floor and cut structure'}


def build():
    c = kit.begin('108 CART')
    char = material('charcoal plastic', (.062, .064, .070), .48, bump=.15, scale=70, vary=.15)
    chard = material('dark plastic', (.022, .022, .025), .5, bump=.1, scale=90)
    metal = material('grey tube', (.36, .37, .39), .35, .9)
    rubber = material('rubber', (.018, .018, .018), .75)
    hub = material('hub grey', (.30, .30, .31), .45)
    yellow = material('yellow vinyl', (.80, .43, .008), .42, bump=.25, scale=26, vary=.16)
    bucket = material('bucket yellow', (.84, .46, .008), .34, bump=.06, scale=40, vary=.06, coat=.25)
    red = material('red handle', (.52, .022, .018), .34, coat=.3)
    straw = material('straw', (.62, .42, .17), .8, bump=.6, scale=160, vary=.4)
    tan = material('tan grip', (.50, .33, .17), .6)
    paper = material('paper roll', (.80, .78, .73), .85, bump=.2, scale=120)
    core = material('cardboard', (.32, .20, .10), .9)
    white = material('white plastic', (.80, .80, .78), .4)
    blue = material('blue cleaner', (.07, .30, .62), .2, coat=.5)
    cloth = material('folded cloth', (.62, .68, .72), .9, bump=.4, scale=90)
    plate = material('plate black', (.012, .012, .012), .35, coat=.3)
    ivory = material('plate letters', (.88, .85, .74), .5, emit=(1, .93, .78), strength=.22)
    water = material('mop water', (.10, .12, .10), .08, coat=.6)

    # All sizes in meters around the center; u runs along the cart, v towards the seats.
    m0 = len(c.objects)
    # --- chassis ------------------------------------------------------------------------------------------------
    box('deck', -.52, .60, -.235, .235, .135, .175, char, .012, seg=3)
    box('deck rim street', -.52, .60, .215, .240, .150, .205, char, .008)
    box('deck rim back', -.52, .60, -.240, -.215, .150, .205, char, .008)
    box('deck rim right', .578, .605, -.235, .235, .150, .205, char, .008)
    # two big fixed wheels at the bag end, two swivel casters under the bucket
    for v in (-.225, .225):
        s = 1 if v > 0 else -1
        rod('rear wheel', (-.40, v - .022, .100), (-.40, v + .022, .100), .100, rubber, 32)
        rod('rear hub', (-.40, v - .026, .100), (-.40, v + .026, .100), .058, hub, 24)
        rod('rear hub cap', (-.40, v + s * .020, .100), (-.40, v + s * .034, .100), .022, chard, 16)
        box('rear axle arm', -.432, -.368, v - s * .052 - .012, v - s * .052 + .012, .085, .150, chard, .005)
        for u in (.10, .50):
            w = v * .86
            rod('caster wheel', (u, w - .016, .050), (u, w + .016, .050), .050, rubber, 26)
            rod('caster hub', (u, w - .019, .050), (u, w + .019, .050), .026, hub, 18)
            for q in (-.026, .026):
                box('caster fork', u - .018, u + .018, w + q - .004, w + q + .004, .044, .122, metal, .002)
            rod('caster stem', (u, w, .112), (u, w, .140), .020, metal, 14)
            box('caster plate', u - .036, u + .036, w - .036, w + .036, .122, .136, metal, .003)

    # --- shelf tower --------------------------------------------------------------------------------------------------
    for u in (-.150, .215):
        for v in (-.205, .205):
            box('tower post', u - .019, u + .019, v - .019, v + .019, .165, .800, char, .007)
    def tray(n, z, lip, u0=-.175, u1=.240):
        box(n, u0, u1, -.230, .230, z - .020, z, char, .008)
        for q in ((u0, u1, .212, .232), (u0, u1, -.232, -.212), (u0, u0 + .020, -.230, .230), (u1 - .020, u1, -.230, .230)):
            box(n + ' lip', q[0], q[1], q[2], q[3], z - .022, z + lip, char, .007)
    tray('shelf mid', .500, .022)
    tray('top tray', .800, .048)
    box('tower back panel', -.140, .205, -.213, -.205, .20, .79, chard, .002)
    # a grey bin on the lowest level
    box('bin', -.115, .180, -.150, .190, .172, .395, hub, .012, taper=(.012, .012), seg=3)
    box('bin rim', -.125, .190, -.160, .200, .385, .402, hub, .005)

    # paper rolls lying ready: one row in front, one behind
    def roll(u, v, z, r=.056, h=.105):
        rod('paper roll', (u, v, z), (u, v, z + h), r, paper, 32)
        rod('roll core', (u, v, z + h - .004), (u, v, z + h + .0015), r * .38, core, 18)
        for k in (.30, .62):
            rod('roll seam', (u, v, z + h * k), (u, v, z + h * k + .0012), r * 1.006, white, 32)
    for i, u in enumerate((-.085, .045, .172)):
        roll(u, .130, .5008, .062, .125)
        if i != 1:
            roll(u, -.010, .5008, .062, .125)
    box('drawer pull', -.02, .085, .174, .200, .285, .300, chard, .004)

    # trigger bottles
    def bottle(u, v, z, turn, liquid):
        lathe('bottle', u, v, [(.036, z), (.040, z + .010), (.040, z + .110), (.034, z + .138), (.018, z + .160), (.015, z + .176)],
              liquid, 26)
        lathe('bottle label', u, v, [(.0408, z + .030), (.0408, z + .092)], white, 26)
        lathe('bottle collar', u, v, [(.019, z + .172), (.019, z + .190), (.012, z + .194)], blue, 18)
        cu, sv = math.cos(turn), math.sin(turn)
        def q(d, h):
            return (u + cu * d, v + sv * d, z + h)
        rod('trigger head', q(-.030, .212), q(.042, .216), .0135, white, 14)
        rod('trigger neck', q(0, .188), q(0, .212), .011, white, 12)
        rod('nozzle', q(.042, .216), q(.058, .217), .010, blue, 12)
        rod('trigger', q(.026, .204), q(.036, .160), .0055, blue, 8, r2=.004)
    bottle(.055, .040, .800, .55, blue)
    bottle(.165, .095, .800, .75, blue)
    box('cloth 1', -.115, .000, .035, .180, .801, .818, cloth, .007)
    box('cloth 2', -.108, -.006, .042, .172, .818, .834, white, .007)
    box('sponge', -.130, -.050, -.150, -.090, .801, .835, yellow, .006)

    # --- bag end ----------------------------------------------------------------------------------------------------------
    for v in (-.205, .205):
        tube('bag frame', [(-.485, v, .165), (-.485, v, .880), (-.205, v, .880), (-.205, v, .790)], .0125, metal, 10)
    rod('frame cross', (-.485, -.205, .868), (-.485, .205, .868), .0115, metal, 10)
    # vinyl bag: a soft box with folds, hung from a rim
    bm = bmesh.new()
    rows, n = [], 72
    zs = [.200, .215, .26, .33, .42, .52, .62, .70, .76, .805, .835, .845]
    for z in zs:
        t = (z - .2) / .645
        hu, hv = .112 + .020 * t, .166 + .030 * t
        if z < .22:
            k = .80 if z < .21 else .93
            hu, hv = hu * k, hv * k
        ring = []
        for i in range(n):
            q = 2 * math.pi * i / n
            cx, sy = math.cos(q), math.sin(q)
            p = 5.0
            r = (abs(cx) ** p + abs(sy) ** p) ** (-1 / p)
            fold = (.010 * math.sin(q * 9 + 1.2) + .006 * math.sin(q * 17 + z * 6)) * (1 - .75 * abs(2 * t - .9)) * (1 if .22 < z < .80 else .3)
            sag = .012 * math.sin(math.pi * min(1, max(0, t)))
            ring.append(bm.verts.new(P(-.345 + cx * r * (hu + fold + sag), sy * r * (hv + fold + sag), z)))
        rows.append(ring)
    for a, b in zip(rows, rows[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(rows[0])
    bag = from_bm('yellow bag', bm, yellow, smooth=True)
    sol = bag.modifiers.new('Solid', 'SOLIDIFY')
    sol.thickness = .004
    for q in ((-.482, -.208, .190, .212), (-.482, -.208, -.212, -.190), (-.486, -.466, -.21, .21), (-.224, -.204, -.21, .21)):
        box('bag rim', q[0], q[1], q[2], q[3], .836, .862, chard, .008)
    box('bag lid tray', -.470, -.220, -.198, .198, .812, .846, char, .010)
    box('bag lid well', -.448, -.242, -.176, .176, .8455, .848, chard, .002)
    # name plate on the seat side
    pz, pv = .600, .2125
    box('plate back', -.468, -.222, .190, pv, pz - .068, pz + .068, plate, .004)
    t = text('plate text', 'JANNY', -.345, pv + .001, pz, .078, ivory, .003, font='C:/Windows/Fonts/arialbd.ttf')
    w = max(p.co.x for p in t.data.vertices) - min(p.co.x for p in t.data.vertices)
    k = .212 / w
    for p in t.data.vertices:
        p.co.x = -.345 + (p.co.x + .345) * k
        p.co.z = pz + (p.co.z - pz) * min(1.35, k)
    for u in (-.457, -.233):
        rod('plate rivet', (u, pv - .001, pz + .056), (u, pv + .003, pz + .056), .005, metal, 10)
    # push handle at the far left
    for v in (-.150, .150):
        rod('handle arm', (-.485, v, .868), (-.600, v, .905), .0115, metal, 10)
    rod('handle grip', (-.600, -.172, .905), (-.600, .172, .905), .0185, tan, 16)

    # --- lobby dustpan, clipped to the left end on the seat side ---------------------------------------------------------------
    du, dv = -.535, .262
    rod('dustpan pole', (du, dv, .235), (du, dv, .905), .0105, chard, 12)
    rod('dustpan grip', (du, dv, .820), (du, dv, .930), .0155, rubber, 14)
    bm = bmesh.new()      # open scoop: back, two sides, floor, half hood
    a = .115
    pts = {'bl': (du - a, dv - .02, .10), 'br': (du + a, dv - .02, .10), 'fl': (du - a, dv + .135, .085), 'fr': (du + a, dv + .135, .085),
           'tl': (du - a, dv - .02, .245), 'tr': (du + a, dv - .02, .245), 'hl': (du - a, dv + .060, .235), 'hr': (du + a, dv + .060, .235)}
    vs = {k: bm.verts.new(P(*p)) for k, p in pts.items()}
    for f in (('bl', 'br', 'tr', 'tl'), ('bl', 'br', 'fr', 'fl'), ('bl', 'fl', 'hl', 'tl'), ('br', 'fr', 'hr', 'tr'), ('tl', 'tr', 'hr', 'hl')):
        bm.faces.new([vs[k] for k in f])
    pan = from_bm('dustpan scoop', bm, chard)
    sm = pan.modifiers.new('Solid', 'SOLIDIFY')
    sm.thickness = .009
    sm.offset = 0
    bv = pan.modifiers.new('Bevel', 'BEVEL')
    bv.width, bv.segments = .003, 2
    rod('scoop pivot', (du - .05, dv, .245), (du + .05, dv, .245), .012, metal, 12)
    box('scoop yoke', du - .018, du + .018, dv - .014, dv + .014, .235, .285, chard, .004)
    for z in (.46, .80):
        box('dustpan clip', du - .022, du + .022, .205, dv + .016, z - .012, z + .012, metal, .004)
        box('clip arm', -.545, -.475, .196, .214, z - .010, z + .010, metal, .003)

    # --- broom, clipped to the tower between bag and rolls -------------------------------------------------------------------------
    bu, bv_ = -.118, .272
    rod('broom pole', (bu, bv_, .365), (bu, bv_, 1.150), .0115, red, 14)
    rod('broom pole tip', (bu, bv_, 1.150), (bu, bv_, 1.172), .0125, chard, 14)
    rod('broom ferrule', (bu, bv_, .335), (bu, bv_, .400), .021, red, 18, r2=.015)
    bm = bmesh.new()
    prof = [(.345, .026, .020), (.320, .034, .021), (.280, .050, .022), (.220, .073, .023), (.150, .093, .024), (.118, .098, .022)]
    rows, n = [], 60
    for z, hu, hv in prof:
        ring = []
        for i in range(n):
            q = 2 * math.pi * i / n
            r = 1 + .055 * math.sin(i * 5.1) * (1 if z < .33 else .2)
            low = .010 * math.sin(i * 2.7) if z < .13 else 0
            ring.append(bm.verts.new(P(bu + math.cos(q) * hu * r, bv_ + math.sin(q) * hv * r, z + low)))
        rows.append(ring)
    for a_, b_ in zip(rows, rows[1:]):
        for i in range(n):
            bm.faces.new((a_[i], a_[(i + 1) % n], b_[(i + 1) % n], b_[i]))
    bm.faces.new(rows[0])
    bm.faces.new(rows[-1])
    from_bm('broom straw', bm, straw, smooth=True)
    for z, hu in ((.300, .044), (.262, .058)):
        lathe('broom stitching', bu, bv_, [(1, 0)], red) if False else None
        rod('broom binding', (bu - hu, bv_ + .0225, z), (bu + hu, bv_ + .0225, z), .0030, red, 8)
    for z in (.500, .745):
        box('broom clip', bu - .021, bu + .021, .218, bv_ + .017, z - .013, z + .013, chard, .004)

    # --- mop bucket on the front of the deck ------------------------------------------------------------------------------------------
    ku = .425
    k0 = len(c.objects)
    def shell(n, z0, z1, a0, a1, b0, b1, mat, wall=.010, spout=0):
        """rounded tub, open at the top: a = half length along u, b = half width"""
        bm = bmesh.new()
        N_, rows = 48, []
        lv = [(z0, a0, b0), (z0 + (z1 - z0) * .5, (a0 + a1) / 2, (b0 + b1) / 2), (z1, a1, b1), (z1, a1 - wall, b1 - wall),
              (z0 + wall, a0 - wall, b0 - wall)]
        for k_, (z, a_, b_) in enumerate(lv):
            ring = []
            for i in range(N_):
                q = 2 * math.pi * i / N_
                p = 4.2
                r = (abs(math.cos(q)) ** p + abs(math.sin(q)) ** p) ** (-1 / p)
                d = spout * max(0, math.cos(q)) ** 10 * (1 if z == z1 else 0)
                ring.append(bm.verts.new(P(ku + math.cos(q) * r * a_ + d, math.sin(q) * r * b_, z)))
            rows.append(ring)
        for x, y in zip(rows, rows[1:]):
            for i in range(N_):
                bm.faces.new((x[i], x[(i + 1) % N_], y[(i + 1) % N_], y[i]))
        bm.faces.new(rows[0])
        bm.faces.new(rows[-1])
        return from_bm(n, bm, mat, bevel=.004, seg=2, angle=40)
    shell('mop bucket', .172, .425, .125, .150, .150, .180, bucket, spout=.022)
    box('bucket water', ku - .133, ku + .133, -.105, .105, .330, .340, water, 0)
    box('bucket water 2', ku - .085, ku + .085, -.163, .163, .331, .3395, water, 0)
    for q in ((ku - .160, ku + .160, .172, .194), (ku - .160, ku + .160, -.194, -.172)):
        box('bucket rim', q[0], q[1], q[2], q[3], .414, .434, bucket, .007)
    box('bucket rim left', ku - .163, ku - .142, -.19, .19, .414, .434, bucket, .007)
    tube('bucket bail', [(ku - .06, .190, .420), (ku - .05, .199, .270), (ku + .05, .199, .270), (ku + .06, .190, .420)], .0055, metal, 8)
    # wringer: slotted basket hooked over the left rim, lever with a red grip
    wu0, wu1, wz0, wz1 = ku - .135, ku + .035, .395, .585
    box('wringer left', wu0, wu0 + .012, -.120, .120, wz0, wz1, bucket, .004)
    box('wringer right', wu1 - .012, wu1, -.120, .120, wz0, wz1 - .015, bucket, .004)
    box('wringer back', wu0, wu1, -.124, -.112, wz0, wz1, bucket, .004)
    n = 6
    for i in range(n + 1):
        u = wu0 + .006 + (wu1 - wu0 - .012) * i / n
        box('wringer bar', u - .0055, u + .0055, .112, .124, wz0, wz1, bucket, .002)
    for z in (wz0 + .012, (wz0 + wz1) / 2, wz1 - .014):
        box('wringer rail', wu0, wu1, .110, .126, z - .012, z + .012, bucket, .004)
    box('wringer plate', wu0 + .055, wu0 + .069, -.115, .114, wz0 + .01, wz1 - .03, chard, .003)
    for v in (-.135, .135):
        box('wringer hook', wu0 - .020, wu0 + .030, v - .012, v + .012, .412, .470, bucket, .005)
    rod('lever axle', (wu1 - .03, -.140, wz1 - .012), (wu1 - .03, .150, wz1 - .012), .0095, metal, 12)
    rod('wringer lever', (wu1 - .03, .146, wz1 - .012), (wu1 + .085, .146, .755), .0095, metal, 12)
    rod('lever grip', (wu1 + .066, .146, .728), (wu1 + .108, .146, .806), .0165, red, 14)

    # meters to room units, then to its place
    from mathutils import Matrix
    big = Matrix.Translation(P(ku - .02, 0, .172)) @ Matrix.Scale(1.14, 4) @ Matrix.Translation(-P(ku, 0, .172))
    for o in list(c.objects)[k0:]:
        o.data.transform(big)
    M = Matrix.Translation(P(*AT)) @ Matrix.Scale(S, 4)
    for o in list(c.objects)[m0:]:
        o.data.transform(M)
        for md in o.modifiers:
            if md.type == 'BEVEL':
                md.width *= S
            if md.type == 'SOLIDIFY':
                md.thickness *= S
        o.data.update()
    return c


if __name__ == '__main__':
    build()
