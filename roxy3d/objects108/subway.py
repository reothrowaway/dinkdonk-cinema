"""d.gg SUBWAY entrance, job 108. Built in the lobby's own coordinates on the sidewalk in front of Video Rental."""
import bpy, math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import kit
from kit import *

# Outer footprint. Fixed neighbours: shop wall v 9.15, street lamp foot u -4.28 v 9.75, crates from u -2.58 with their
# front at v 9.36, snowbank from v 10.06.
U0, U1, V0, V1 = -4.16, -2.70, 9.29, 9.97
T = .05                      # wall thickness
IU0, IV0, IV1 = U0 + T, V0 + T, V1 - T
N, RUN = 8, .162
DROP = [0, .070, .160, .265, .375, .485, .595, .700, .800]     # flat at the mouth, or the room camera (39 degrees) sees no steps
DEEP = DROP[-1]
RAIL = .47                   # stays below the shop sign
POST = .50


def build():
    c = kit.begin('108 SUBWAY')
    iron = material('green enamelled iron', (.012, .078, .046), .36, 0, bump=.12, scale=60, vary=.35, coat=.35)
    ironlite = material('green iron worn', (.030, .125, .078), .4, 0, bump=.1, scale=80, vary=.25, coat=.2)
    black = material('sign enamel', (.012, .012, .013), .28, 0, coat=.4)
    white = material('sign letters', (.86, .84, .78), .4, emit=(1, .93, .8), strength=.12)
    granite = material('granite', (.25, .245, .235), .62, bump=.35, scale=150, vary=.35)
    tread = material('stone tread', (.105, .10, .095), .6, bump=.3, scale=120, vary=.3)
    edge = material('step edge', (.80, .66, .36), .5, bump=.05, scale=90)
    skirt = material('stair skirting', (.030, .085, .058), .35, coat=.3)
    brass = material('brass', (.60, .44, .22), .36, 1, bump=.05, scale=90, vary=.25)
    dark = material('underground dark', (.02, .018, .016), .8)
    snow = material('settled snow', (.80, .82, .87), .62, bump=.35, scale=90, detail=6)
    wallu = tiles('cream wall tile', (.60, .52, .38), (.54, .46, .33), (.24, .20, .15), .150, .105, 'u')
    wallv = tiles('cream end tile', (.60, .52, .38), (.54, .46, .33), (.24, .20, .15), .150, .105, 'v')
    bandu = tiles('green band tile', (.035, .20, .12), (.028, .16, .10), (.16, .14, .11), .053, .040, 'u', offset=0)
    bandv = tiles('green end band', (.035, .20, .12), (.028, .16, .10), (.16, .14, .11), .053, .040, 'v', offset=0)
    opal = material('opal glass', (.85, .78, .62), .25, emit=(1, .60, .25), strength=3.2)
    cap = material('globe green cap', (.022, .13, .075), .22, coat=.5)
    lampm = material('stair lamp', (.9, .8, .6), .4, emit=(1, .66, .32), strength=5)

    zb = -DEEP
    # --- stairwell ---------------------------------------------------------------------------------------------
    box('back wall below', U0, U1, V0, IV0, zb - .04, 0, wallu, 0)
    box('street wall below', U0, U1, IV1, V1, zb - .04, 0, wallu, 0)
    # the end wall is open below: the flight runs on into the passage
    head = zb + .50
    box('end wall lintel', U0, IU0, IV0, IV1, head, 0, wallv, 0)
    box('end wall pier back', U0, IU0, IV0, IV0 + .05, zb - .04, head, wallv, 0)
    box('end wall pier street', U0, IU0, IV1 - .05, IV1, zb - .04, head, wallv, 0)
    box('passage back', U0 - .75, U0, IV0 + .02, IV0 + .05, zb - .04, head, wallu, 0)
    box('passage street', U0 - .75, U0, IV1 - .05, IV1 - .02, zb - .04, head, wallu, 0)
    box('passage ceiling', U0 - .75, U0, IV0 + .02, IV1 - .02, head, head + .03, wallu, 0)
    box('passage end', U0 - .78, U0 - .75, IV0, IV1, zb - .04, head + .03, dark, 0)
    box('passage floor', U0 - .75, IU0 + .12, IV0, IV1, zb - .04, zb, tread, 0)
    # treads: a solid block each, the brass nosing let into its front edge
    for i in range(N):
        u1 = U1 - .012 - i * RUN
        z = -DROP[i]
        if i == 0:
            u1 = U1
        box(f'tread {i}', U1 - .012 - (i + 1) * RUN, u1, IV0, IV1, zb - .04, z - (.0 if i else .0), tread, .004)
        e = U1 - .012 - (i + 1) * RUN
        box(f'nosing {i}', e - .004, e + .030, IV0 + .012, IV1 - .012, z - .014, z + .003, edge, .0015)
    for v0, v1 in ((IV0 - .001, IV0 + .007), (IV1 - .007, IV1 + .001)):
        for i in range(N):
            ua, ub = U1 - .012 - i * RUN, U1 - .012 - (i + 1) * RUN
            za, zc = .10 - DROP[i], .10 - DROP[i + 1]
            bm = bmesh.new()
            vs_ = [bm.verts.new(P(u, v, z)) for v in (v0, v1) for u, z in ((ua, za), (ub, zc), (ub, zc - .19), (ua, za - .19))]
            for f in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
                bm.faces.new([vs_[k] for k in f])
            from_bm(f'stair skirting {i}', bm, skirt)
    # lamp over the lower landing, on the end wall
    box('stair lamp body', IU0, IU0 + .022, (IV0 + IV1) / 2 - .10, (IV0 + IV1) / 2 + .10, -.100, -.060, ironlite, .004)
    box('stair lamp lens', IU0 + .006, IU0 + .030, (IV0 + IV1) / 2 - .085, (IV0 + IV1) / 2 + .085, -.108, -.086, lampm, .004)

    # --- handrails, brackets fixed to the tile ------------------------------------------------------------------
    for v, s in ((IV0 + .040, 1), (IV1 - .040, -1)):
        top, low = U1 + .02, U1 - .012 - N * RUN + .02
        zt, um = .300, U1 - .012 - 4 * RUN
        zm, zl = zt - DROP[4], zt - DROP[8] + .04
        tube('brass handrail', [(top, v, zt), (top - .03, v, zt), (U1 - .012 - 1.6 * RUN, v, zt - .118), (um, v, zm), (low, v, zl), (low - .06, v, zl)], .0115, brass)
        for k in range(4):
            t = .10 + .27 * k
            u = top - .06 + (low - top + .06) * t
            q2 = U1 - .012 - 1.6 * RUN
            z = zt - .118 * (top - .03 - u) / (top - .03 - q2) if u > q2 else zt - .118 + (zm - zt + .118) * (q2 - u) / (q2 - um) if u > um else zm + (zl - zm) * (um - u) / (um - low)
            w = v - s * .040
            if z < .35:
                rod('rail bracket', (u, w, z - .03), (u, v, z - .008), .005, brass, 8)
        rod('rail foot', (top - .012, v, 0), (top - .012, v, zt - .004), .009, brass, 10)

    # --- curb, parapet at the shop side, guards ------------------------------------------------------------------
    box('curb street', U0 - .015, U1 - .03, V1 - T - .01, V1 + .015, -.02, .055, granite, .006)
    box('curb end', U0 - .015, U0 + T + .01, V0 - .015, V1 + .015, -.02, .055, granite, .006)
    box('parapet', U0 + .02, U1 - .05, V0, IV0, 0, RAIL - .045, wallu, 0)
    box('parapet outside', U0 + .02, U1 - .05, V0 - .006, V0 + .004, 0, RAIL - .045, granite, .003)
    box('parapet coping', U0 - .01, U1 - .03, V0 - .018, IV0 + .018, RAIL - .045, RAIL, granite, .008)
    # iron guard: street side and closed end
    vs, ue = V1 - T / 2 + .003, U0 + T / 2 - .003

    def guard(a, b, n):
        (ua, va), (ub, vb) = a, b
        for z, r in ((.105, .011), (RAIL - .070, .011)):
            rod('guard bar', (ua, va, z), (ub, vb, z), r, iron, 10)
        if ua == ub:
            box('guard top rail', ua - .024, ua + .024, min(va, vb), max(va, vb), RAIL - .032, RAIL, iron, .007)
        else:
            box('guard top rail', min(ua, ub), max(ua, ub), va - .024, va + .024, RAIL - .032, RAIL, iron, .007)
        for i in range(n):
            t = (i + .5) / n
            u, v = ua + (ub - ua) * t, va + (vb - va) * t
            rod('picket', (u, v, .05), (u, v, RAIL - .02), .0098, iron, 8)
            lathe('picket collar', u, v, [(.0098, .230), (.0160, .238), (.0160, .252), (.0098, .260)], iron, 10)
    guard((U0 + .05, vs), (U1 - .09, vs), 17)
    guard((ue, V0 + .06), (ue, V1 - .06), 7)

    # --- posts ----------------------------------------------------------------------------------------------------
    def post(u, v, h, globe):
        r = .042
        lathe('post', u, v, [(r * 1.42, 0), (r * 1.42, .05), (r * 1.2, .066), (r * 1.2, .125), (r, .14), (r, h - .06),
                             (r * 1.16, h - .048), (r * 1.16, h - .028), (r * 1.34, h - .018), (r * 1.34, h)], iron,
              square=True, bevel=.004)
        # raised panels on the two sides the camera sees and the two it doesn't
        for du, dv in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            hu, hv = (.003, .020) if du else (.020, .003)
            box('post panel', u + du * r - hu, u + du * r + hu, v + dv * r - hv, v + dv * r + hv, .17, h - .085, ironlite, .002)
        if not globe:
            box('post cap', u - .052, u + .052, v - .052, v + .052, h - .002, h + .020, iron, .007)
            return
        lathe('globe neck', u, v, [(.034, h), (.034, h + .012), (.018, h + .026), (.018, h + .055), (.040, h + .072),
                                   (.044, h + .086), (.030, h + .092)], iron, 24)
        R, zc = .102, h + .172
        prof = [(R * math.sin(q), zc - R * math.cos(q)) for q in [math.pi * i / 24 for i in range(2, 15)]]
        lathe('opal globe', u, v, prof, opal, 36)
        prof = [(R * 1.02 * math.sin(q), zc - R * 1.02 * math.cos(q)) for q in [math.pi * i / 24 for i in range(14, 25)]]
        prof = [(R * .94, zc + .018), (R * 1.035, zc + .018), (R * 1.035, zc + .031)] + prof[1:-1] + [(0, zc + R * 1.02)]
        lathe('globe cap', u, v, prof, cap, 36)
        lathe('globe button', u, v, [(.014, zc + R * .99), (.014, zc + R * 1.09), (.006, zc + R * 1.16), (0, zc + R * 1.17)], cap, 14)
    LAMP = .555
    a, b = U1 - .045, U0 + T / 2 - .003
    post(a, vs, LAMP, True)
    post(a, V0 + T / 2, LAMP, True)
    post(b, vs, POST, False)
    post(b, V0 + T / 2, POST, False)

    # --- sign on the street side --------------------------------------------------------------------------------------
    su0, su1, sz0, sz1 = U0 + .20, U1 - .15, .190, .432
    sv = vs + .012
    box('sign plate', su0, su1, sv, sv + .020, sz0, sz1, black, .005)
    for q in ((su0 + .014, su1 - .014, sz0 + .014, sz0 + .020), (su0 + .014, su1 - .014, sz1 - .020, sz1 - .014),
              (su0 + .014, su0 + .020, sz0 + .014, sz1 - .014), (su1 - .020, su1 - .014, sz0 + .014, sz1 - .014)):
        box('sign border', q[0], q[1], sv + .019, sv + .0205, q[2], q[3], black, 0)
    t = text('sign text', 'd.gg SUBWAY', (su0 + su1) / 2, sv + .022, (sz0 + sz1) / 2, .165, white, .004,
             font='C:/Windows/Fonts/arialbd.ttf')
    w = max(p.co.x for p in t.data.vertices) - min(p.co.x for p in t.data.vertices)
    k = (su1 - su0 - .085) / w
    mid = P((su0 + su1) / 2, 0, (sz0 + sz1) / 2)
    for p in t.data.vertices:
        p.co.x = mid.x + (p.co.x - mid.x) * k
        p.co.z = mid.z + (p.co.z - mid.z) * min(1, k * 1.05)
    for u in (su0 + .10, su1 - .10):
        for z in (sz0 + .05, sz1 - .05):
            box('sign clamp', u - .012, u + .012, vs - .014, sv + .001, z - .008, z + .008, ironlite, .002)

    # --- snow ------------------------------------------------------------------------------------------------------------
    snowbar('snow street rail', (U0 + .09, vs, RAIL), (U1 - .10, vs, RAIL), .040, .026, snow, 1)
    snowbar('snow end rail', (ue, V0 + .09, RAIL), (ue, V1 - .09, RAIL), .040, .026, snow, 2)
    snowbar('snow coping', (U0 + .05, V0 + T / 2, RAIL), (U1 - .10, V0 + T / 2, RAIL), .078, .038, snow, 3)
    snowbar('snow curb street', (U0 + .05, V1 + .004, .054), (U1 - .13, V1 + .004, .054), .030, .018, snow, 4)
    snowbar('snow sign top', (su0 + .02, sv + .010, sz1), (su1 - .02, sv + .010, sz1), .020, .013, snow, 5)
    for i, (u, v) in enumerate(((b, vs), (b, V0 + T / 2))):
        heap('snow post cap', u, v, POST + .019, .050, .050, .026, snow, i + 11)
    for u in (su0 + .032, su1 - .032):
        for z in (sz0 + .030, sz1 - .030):
            rod('sign bolt', (u, sv + .018, z), (u, sv + .027, z), .009, ironlite, 12)
    for i, (u, v) in enumerate(((a, vs), (a, V0 + T / 2))):
        zc, R = LAMP + .172, .102
        prof = [(R * 1.045 * math.sin(q), zc + R * 1.045 * math.cos(q) + .003) for q in
                [math.radians(x) for x in (27, 22, 17, 12)]] + [(0, zc + R * 1.10 + .008)]
        lathe('snow globe cap', u, v, prof, snow, 30)
    for i, (u, v, ru, rv, h) in enumerate(((U0 + .16, V1 + .045, .20, .045, .040), (U0 + .62, V1 + .040, .26, .036, .026),
                                           (U1 - .32, V1 + .042, .19, .040, .032), (U0 - .045, V0 + .22, .045, .15, .035),
                                           (U0 - .045, V1 - .14, .050, .16, .045))):
        heap(f'snow foot {i}', u, v, 0, ru, rv, h, snow, i + 3)

    # --- its own light --------------------------------------------------------------------------------------------------
    def point(n, u, v, z, e, r, col):
        l = bpy.data.lights.new(n, 'POINT')
        l.energy, l.shadow_soft_size, l.color = e, r, col
        o = bpy.data.objects.new(n, l)
        o.location = P(u, v, z)
        c.objects.link(o)
    point('stair lamp light', IU0 + .10, (IV0 + IV1) / 2, -.17, 17, .05, (1, .55, .22))
    point('stair upper bounce', U1 - .55, (IV0 + IV1) / 2, -.10, 5.0, .10, (1, .56, .24))
    point('passage light', U0 - .35, (IV0 + IV1) / 2, head - .08, 3.0, .05, (1, .55, .22))
    for u, v in ((a, vs), (a, V0 + T / 2)):       # the two globes light their posts, the snow and the steps
        point('globe light', u + .02, v + .12, .60, 2.4, .06, (1, .56, .24))
    return c


HOLE = (IU0, U1, IV0, IV1)      # cut out of the paving
FLOOR = (U0 - .5, U1 + .9, 9.16, V1 + .13, .0025)
if __name__ == '__main__':
    build()
