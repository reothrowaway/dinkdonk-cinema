"""Vehicles 02 gift delivery, 04 snowman pickup, 05 pocket car, 06 last cone, 08 snow tow, 12 garbage truck"""
import kit
from kit import *
from batch1 import cab, fender, van_box

DARK = '1b1d21'


def present(x, s, h, a, b, c, paper, ribbon):
    """a wrapped box, a x b x c, standing on h"""
    p, q = mat(paper, 'lit'), mat(ribbon, 'lit')
    box(x - a / 2, x + a / 2, s - b / 2, s + b / 2, h, h + c, p, bevel=.004)
    e = .003
    box(x - a / 2 - e, x + a / 2 + e, s - .011, s + .011, h, h + c + e, q, bevel=0)
    box(x - .011, x + .011, s - b / 2 - e, s + b / 2 + e, h, h + c + e, q, bevel=0)
    for k in (1, -1):
        ball((x, s + k * .018, h + c + .012), .016, q, seg=6, rows=4, squash=(.7, 1.2, .8))


def gifts():
    begin('gifttruck')
    red, ivory, trim, dark = mat('8f1a20', 'paint'), mat('d9cbb0', 'satin'), mat('6d1218', 'paint'), mat(DARK)
    r = .124
    f = cab(.60, 1.08, .42, .18, .80, red, .80, r, belt=.50, nose=.05)
    snow(.64, .88, -.35, .35, .80, .035, 21, n=(10, 10))
    grille(1.081, .24, .30, .41, 4, m=mat('3a3d42', 'satin'))
    lamp(1.081, .32, .34, .045, .035)
    box(1.06, 1.115, -.42, .42, .17, .25, trim, bevel=.012)
    mirrors(.98, .41, .60, dark)
    box(-1.05, .95, -.2, .2, .14, .22, dark)
    x0, x1, w, h0, h1 = -1.08, .56, .465, .24, .95
    # the cargo box, open at the back
    box(x0, x1, -w, w, h0 - .03, h0, trim, bevel=.006)
    box(x0, x1, -w, w, h1 - .02, h1, ivory, bevel=.008)
    pair(x0, x1, w - .02, w, h0, h1 - .02, ivory, bevel=.004)
    box(x1 - .02, x1, -w, w, h0, h1, ivory, bevel=.006)
    for x in (x0, x1 - .03):
        pair(x, x + .03, w - .012, w + .008, h0 - .03, h1 + .006, trim, bevel=.005)
    pair(x0, x1, w - .02, w + .008, h1 - .03, h1 + .008, trim, bevel=.005)
    pair(x0, x1, w - .02, w + .008, h0 - .035, h0 + .012, trim, bevel=.005)
    box(x0 - .004, x0 + .028, -w, w, h1 - .085, h1 + .006, trim, bevel=.005)
    box(x0 + .006, x0 + .03, -w + .03, w - .03, h1 - .17, h1 - .085, mat('9aa1ab', 'chrome'), bevel=.004)      # rolled-up door
    y = w - .021                                                              # warm inside
    warm = mat('c98a45', 'lit')
    poly([(x0 + .03, -y, h0 + .002), (x0 + .75, -y, h0 + .002), (x0 + .75, y, h0 + .002), (x0 + .03, y, h0 + .002)], mat('8a5a2c', 'lit'))
    poly([(x0 + .75, -y, h0), (x0 + .75, y, h0), (x0 + .75, y, h1 - .02), (x0 + .75, -y, h1 - .02)], warm)
    for k in (1, -1):
        poly([(x0 + .03, k * y, h0), (x0 + .75, k * y, h0), (x0 + .75, k * y, h1 - .02), (x0 + .03, k * y, h1 - .02)], warm)
    box(x0 + .08, x0 + .5, -.02, .02, h1 - .035, h1 - .021, mat('ffd89a', 'warm'), bevel=0)
    R, G, Y, W_ = 'c62a26', '1f7a46', 'e3b23c', 'f0e6d2'
    for g in ((.17, -.30, .24, .24, .22, R, Y), (.16, -.04, .22, .24, .17, G, Y), (.15, .20, .22, .20, .25, Y, R), (.17, .36, .2, .13, .16, W_, G),
              (.38, -.31, .2, .24, .36, G, R), (.38, -.05, .2, .26, .33, W_, R), (.38, .24, .2, .3, .40, R, W_)):
        present(x0 + g[0], g[1], h0 + .003, *g[2:])
    for g in ((.17, -.28, .225, .17, .17, .15, Y, G), (.16, -.05, .175, .18, .19, .17, R, W_), (.15, .20, .255, .16, .15, .12, G, R), (.38, -.08, .335, .18, .2, .15, Y, R), (.38, .3, .4, .16, .18, .13, W_, R)):
        present(x0 + g[0], g[1], h0 + .003 + g[2], *g[3:])
    chrome = mat('b9bec6', 'chrome')
    for h in (h0 + .05, h0 + .11):                                               # low bar
        rod((x0 + .012, -w + .02, h), (x0 + .012, w - .02, h), .008, chrome, seg=6)
    for s in (-.3, -.1, .1, .3):
        rod((x0 + .012, s, h0), (x0 + .012, s, h0 + .11), .006, chrome, seg=5)
    box(x0 - .03, x0 + .03, -.44, .44, .15, .20, mat('3a3d42', 'satin'), bevel=.01)
    lamp(x0 - .004, .39, .222, .05, .022, 'tail', 'c81a14')
    snow(x0 + .01, x1 - .01, -w + .005, w - .005, h1, .035, 23, n=(26, 14))
    pair(-.28, .42, .28, .40, .13, .21, mat('2a2d32', 'satin'), bevel=.01)
    # the whole box is a present: a red ribbon round it both ways, and a bow on the roof
    rib, edge = mat('d21f24', 'bright'), mat('f0c65a', 'bright')
    c = -.26
    for a, b, m, e in ((c - .062, c + .062, edge, .004), (c - .050, c + .050, rib, .008)):
        for k in (1, -1):
            s = k * (w + .001)
            box(a, b, min(s, s + k * e), max(s, s + k * e), h0 + .012, h1 - .03, m, bevel=0)
        box(a, b, -w - .012, w + .012, h1 + .008, h1 + .046 + e, m, bevel=.004)
    m0 = (h0 + h1) / 2 - .02
    for d, m, e in ((.062, edge, .0035), (.050, rib, .0075)):
        for k in (1, -1):
            s = k * (w + .001)
            box(x0 + .03, x1 - .03, min(s, s + k * e), max(s, s + k * e), m0 - d, m0 + d, m, bevel=0)
    top = h1 + .05
    for q in (.55, 2.6, 3.7, 5.75):                                              # four loops, two tails, a knot
        dx, ds = math.cos(q), math.sin(q)
        loop = [(c + dx * R + 0, ds * R, top + z) for R, z in ((.02, .012), (.09, .075), (.165, .105), (.205, .07), (.165, .025), (.09, .012), (.02, .006))]
        for o in (-.030, -.015, 0, .015, .030):
            tube([(p[0] - ds * o, p[1] + dx * o, p[2]) for p in loop], .0125, rib, seg=5)
    ball((c, 0, top + .025), .046, rib, seg=10, rows=7, squash=(1, 1, .85))
    axle('axle0', .80, r, .42)
    axle('axle1', -.62, r, .43, tw=.11)
    fender(-.62, r, .44, dark, t=.01)


def pickup():
    begin('pickup')
    red, chrome, glass, dark = mat('8c1b22', 'paint'), mat('c2c7ce', 'chrome'), mat('1b2430', 'glass'), mat(DARK)
    r, W, wh = .115, .40, (.60, -.58)
    f = lambda x, h: W - .10 * max(0, h - .22) - .02 * max(0, (x - .7) / .25) ** 2
    prism([(-.16, .14), (-.16, .325), (.40, .33), (.86, .315), (.935, .29), (.94, .14)] + arches(-.16, .94, .14, (.60,), r)[1:-1], f, red, bevel=.014)
    x0, x1 = -.96, -.17                                                       # bed: two sides, tailgate, front wall
    for k in (1, -1):
        prism([(x0, .15), (x0, .325), (x1, .325), (x1, .15)] + arches(x0, x1, .15, (-.58,), r)[1:-1], .026, red, bevel=.008, shift=k * (W - .034))
    box(x0, x0 + .035, -W + .02, W - .02, .15, .325, red, bevel=.008)
    box(x1 - .03, x1 + .01, -W + .02, W - .02, .15, .325, red, bevel=.008)
    box(x0 + .03, x1, -W + .06, W - .06, .15, .20, dark)
    box(-.9, .85, -.24, .24, .09, .16, mat('111216'))
    g = lambda x, h: W - .014 - .32 * max(0, h - .32)
    prism([(-.14, .32), (-.12, .505), (-.08, .52), (.17, .52), (.22, .505), (.42, .325)], g, red, bevel=.014)
    pane([(-.08, .345), (-.075, .485), (.15, .485), (.30, .345)], g, glass)
    poly([(.248, g(0, .49) - .035, .492), (.248, -g(0, .49) + .035, .492), (.415, -g(0, .34) + .03, .343), (.415, g(0, .34) - .03, .343)], glass)
    poly([(-.128, .27, .49), (-.128, -.27, .49), (-.141, -.31, .355), (-.141, .31, .355)], glass)
    pane([(-.06, .29), (0, .29), (0, .30), (-.06, .30)], f, chrome, off=.006)
    pane([(.36, .15), (.36, .32), (.365, .32), (.365, .15)], f, dark, off=.0025)
    pane([(-.12, .245), (-.12, .252), (.44, .252), (.44, .245)], f, chrome, off=.004)
    for x, d in ((.94, 1), (-.96, -1)):
        box(*sorted((x, x + d * .035)), -W + .01, W - .01, .13, .18, chrome, bevel=.012)
    grille(.94, .22, .205, .285, 4)
    for k in (1, -1):
        lathe((.945, k * .30, .245), [(.05, -.01), (.05, .006), (.043, .008)], chrome, seg=16, axis='x')
        lathe((.951, k * .30, .245), [(.042, 0), (.036, .01), (0, .016)], mat('fff0cf', 'head'), seg=16, axis='x')
    lamp(-.962, .365, .25, .018, .045, 'tail', 'c81a14')
    mirrors(.28, W - .02, .385, chrome, size=(.012, .022, .026))
    snow(-.10, .19, -.31, .31, .52, .035, 31, n=(12, 10))
    snow(.48, .88, -.32, .32, lambda x: .33 - .05 * max(0, x - .48), .018, 33, n=(16, 12), ragged=.06)
    snow(x0 + .04, x1 - .035, -W + .065, W - .065, .245, .055, 35, n=(18, 12), ragged=0, lip=.04)
    for a, b, s0, s1 in ((x0, x1, W - .058, W - .012), (x0, x1, -W + .012, -W + .058), (x0 - .002, x0 + .036, -W + .05, W - .05)):
        snow(a, b, s0, s1, .325, .018, 37, n=(16, 3), ragged=.004, lip=.004)
    axle('axle0', .60, r, .385)
    axle('axle1', -.58, r, .385)
    part('turn')                                                              # he always looks at the camera
    kit.COL['turnat'] = (-.52, 0, 0)
    c = -.52
    sn = mat('eef2f8', 'snow')
    ball((c, 0, .385), .145, sn, seg=18, rows=11, squash=(1, 1, .92), noise_=.05)
    ball((c, 0, .565), .108, sn, seg=16, rows=10, noise_=.05, seed=2)
    ball((c, 0, .705), .083, sn, seg=16, rows=10, noise_=.04, seed=3)
    q = math.sqrt(.5)
    at = lambda a, b, h, R: (c + R * (q * b - q * a), R * (q * b + q * a), h)      # a = to his left as seen, b = towards the camera
    coal = mat('141518')
    for a in (-.032, .032):
        ball(at(a / .083, .93, .728, .083), .0115, coal, seg=7, rows=5)
    for i in range(5):
        a = -.036 + .018 * i
        ball(at(a / .083, .95, .672 + .25 * abs(a) - .002, .083), .0062, coal, seg=5, rows=4)
    a, b = at(0, .9, .702, .083), at(0, 1.75, .694, .083)
    rod(a, b, .015, mat('e8751a', 'satin'), seg=8, r2=.002)
    for h in (.53, .57, .61):
        ball(at(0, .99, h, .107), .0115, coal, seg=6, rows=4)
    lathe((c, 0, .632), [(.075, -.022), (.092, -.008), (.092, .012), (.075, .024)], mat('2f9a3c', 'bright'), seg=16)
    lathe((c, 0, .770), [(.105, 0), (.105, .010), (.066, .012), (.064, .10), (.068, .112), (0, .114)], mat('17181c', 'satin'), seg=18)
    lathe((c, 0, .784), [(.0675, 0), (.0668, .024)], mat('b3201f', 'satin'), seg=18)
    for k in (1, -1):
        a = at(k * .95, .1, .575, .107)
        b = at(k * 2.15, .25, .665, .107)
        rod(a, b, .009, mat('4a3222'), seg=5, r2=.006)
        m = tuple(a[i] + (b[i] - a[i]) * .72 for i in range(3))
        rod(m, at(k * 2.1, .5, .73, .107), .005, mat('4a3222'), seg=4)
        rod(m, at(k * 2.3, .1, .62, .107), .005, mat('4a3222'), seg=4)
    e = at(-.35, 1.0, .615, .107)                                                 # scarf end, blows to the back: the pivot is its top
    kit.COL['flagat'] = (e[0], e[2])
    bm = bmesh.new()
    rows = [[bm.verts.new(V(e[0] - .012 * i + d * .02, e[1] + d * .02 + .004, e[2] - .026 * i)) for d in (-1, 1)] for i in range(6)]
    for u, v in zip(rows, rows[1:]):
        bm.faces.new((u[0], v[0], v[1], u[1]))
    bmo(bm, mat('2f9a3c', 'flag'), smooth=True)


def pocket():
    begin('pocketcar')
    yel, ivory, chrome, glass, dark = mat('e6b845', 'paint'), mat('ece3cc', 'paint'), mat('c9ced5', 'chrome'), mat('1b2430', 'glass'), mat(DARK)
    r, W, wh = .092, .305, (.37, -.36)
    f = lambda x, h: W - .45 * max(0, h - .22) ** 1.2 - .09 * max(0, (abs(x) - .34) / .25) ** 2
    nose = [(.575, .13), (.60, .19), (.585, .26), (.53, .305), (.42, .325), (.30, .335)]
    tail = [(-.36, .335), (-.48, .315), (-.555, .27), (-.59, .20), (-.57, .13)]
    prism(tail[::-1] + nose[::-1] + arches(-.57, .575, .115, wh, r)[1:-1], f, yel, bevel=.03, seg=3)
    box(-.5, .5, -.22, .22, .08, .16, mat('111216'))
    g = lambda x, h: W - .018 - .40 * max(0, h - .33) - .02 * max(0, (h - .45) / .08)
    prism([(-.44, .325), (-.38, .46), (-.30, .515), (-.16, .54), (.02, .54), (.13, .515), (.19, .47), (.32, .325)], g, yel, bevel=.02, seg=2)
    prism([(-.365, .486), (-.30, .522), (-.16, .551), (.02, .551), (.13, .524), (.178, .490)], lambda x, h: g(x, h) + .008, ivory, bevel=.018, seg=3)
    pane([(-.36, .35), (-.32, .455), (-.20, .478), (-.20, .35)], g, glass, off=.004)
    pane([(-.165, .35), (-.165, .478), (.07, .478), (.135, .45), (.215, .35)], g, glass, off=.004)
    poly([(.183, .20, .48), (.183, -.20, .48), (.318, -.25, .338), (.318, .25, .338)], glass)
    poly([(-.387, .19, .455), (-.387, -.19, .455), (-.434, -.24, .35), (-.434, .24, .35)], glass)
    for x in (-.185, .235):
        pane([(x, .13), (x, .33), (x + .004, .33), (x + .004, .13)], f, dark, off=.0025)
    pane([(-.15, .285), (-.10, .285), (-.10, .294), (-.15, .294)], f, chrome, off=.008)
    for k in (1, -1):
        lathe((.548, k * .195, .262), [(.062, -.03), (.066, .006), (.056, .018)], chrome, seg=18, axis='x')
        lathe((.563, k * .195, .262), [(.055, 0), (.044, .016), (0, .026)], mat('fff0cf', 'head'), seg=18, axis='x')
        lathe((-.566, k * .20, .225), [(.028, 0), (.022, -.014), (0, -.02)], mat('c81a14', 'tail'), seg=12, axis='x')
        ball((.565, k * .255, .175), .017, mat('ff9a1c', 'amber'), seg=8, rows=5)
    tube([(.52, -.29, .145), (.60, -.22, .145), (.625, 0, .145), (.60, .22, .145), (.52, .29, .145)], .016, chrome, seg=8)
    tube([(-.51, -.29, .145), (-.60, -.21, .145), (-.62, 0, .145), (-.60, .21, .145), (-.51, .29, .145)], .016, chrome, seg=8)
    mirrors(.20, W - .035, .365, chrome, size=(.009, .016, .016))
    snow(-.29, .10, -.17, .17, lambda x: .548 - .25 * max(0, abs(x + .07) - .1), .03, 41, n=(14, 10), ragged=.02)
    axle('axle0', wh[0], r, .29, tw=.062, holes=0)
    axle('axle1', wh[1], r, .29, tw=.062, holes=0)
    for n, x in (('axle0', wh[0]), ('axle1', wh[1])):                                # one valve mark, so the plain hubcaps show they turn
        part(n)
        for k in (1, -1):
            box(x + r * .3, x + r * .5, min(k * .292, k * .297), max(k * .292, k * .297), r - .006, r + .006, dark, bevel=0)
    part('body')


def cone():
    begin('lastcone')
    ivory, pink, chrome, dark = mat('ecdcc0', 'paint'), mat('d9708a', 'paint'), mat('b9bec6', 'chrome'), mat(DARK)
    r, x0, x1, w, roof = .122, -.97, .97, .445, .82
    f = van_box(x0, x1, w, .13, roof, (.62, -.58), r, ivory, pink, .37, nose=.32, belt=.47, hood=.42)
    for i in range(22):                                                        # scalloped edge
        x = x0 + .035 + i * .072
        if x > .62:
            break
        pane([(x + .036 * math.cos(q), .374 + .032 * math.sin(q)) for q in [math.pi + math.pi * j / 6 for j in range(7)]], f, ivory, off=.004)
    a, b, c, d = -.70, -.12, .47, .70                                           # closed sales window
    pane([(a, c), (a, d), (b, d), (b, c)], f, mat('b5a78e', 'satin'), off=.004)
    for i in range(7):
        h = c + .016 + i * .031
        for k in (1, -1):
            s = k * (f(0, h) + .004)
            box(a + .012, b - .012, min(s, s + k * .006), max(s, s + k * .006), h, h + .02, mat('d5c8ad', 'satin'), bevel=.002)
    for k in (1, -1):
        s = k * (w - .004)
        for p, q, u, v in ((a - .012, b + .012, d, d + .014), (a - .012, b + .012, c - .014, c), (a - .012, a, c, d), (b, b + .012, c, d)):
            box(p, q, min(s, s + k * .012), max(s, s + k * .012), u, v, chrome, bevel=.002)
        box(a - .02, b + .02, min(s, s + k * .05), max(s, s + k * .05), c - .026, c - .014, chrome, bevel=.003)
    grille(x1 + .001, .23, .26, .38, 5)
    for k in (1, -1):
        lathe((x1 + .002, k * .33, .33), [(.055, -.01), (.055, .004), (.046, .006)], chrome, seg=16, axis='x')
        lathe((x1 + .006, k * .33, .33), [(.045, 0), (.036, .012), (0, .018)], mat('fff0cf', 'head'), seg=16, axis='x')
    pair(x1 - .002, x1 + .01, .30, .36, .245, .265, mat('ff9a1c', 'amber'), bevel=.004)
    lamp(x0, .37, .36, .03, .045, 'tail', 'c81a14')
    snow(x0 + .015, x1 - .35, -w + .01, w - .01, roof, .032, 43, n=(26, 12))
    colors = ('e8392c', 'ffc648', '3fae55', 'f4793a')
    wire = mat('20281f')
    e = w + .008
    P1, P2 = x0 + .02, x1 - .36
    for k in (1, -1):
        n = 12
        pts = [(P1 + (P2 - P1) * i / (2 * n), k * e, roof - .022 - (.02 if i % 2 else 0)) for i in range(2 * n + 1)]
        tube(pts, .003, wire, seg=3)
        for i, p in enumerate(pts[1::2]):
            ball((p[0], p[1] + k * .004, p[2] - .012), .0145, mat(colors[i % 4], 'bulb'), seg=6, rows=5, squash=(.85, .85, 1.15))
    pts = [(x1 - .30, -e + .06 + (2 * e - .12) * i / 12, roof - .03 - (.02 if i % 2 else 0)) for i in range(13)]
    tube(pts, .003, wire, seg=3)
    for i, p in enumerate(pts[1::2]):
        ball((p[0] + .006, p[1], p[2] - .012), .0145, mat(colors[(i + 2) % 4], 'bulb'), seg=6, rows=5, squash=(.85, .85, 1.15))
    axle('axle0', .62, r, .435, cap='d9dbe0')
    axle('axle1', -.58, r, .435, cap='d9dbe0')
    part('turn')                                                              # the cone turns its face to the camera
    X = -.10
    kit.COL['turnat'] = (X, 0, 0)
    box(X - .11, X + .11, -.11, .11, roof + .02, roof + .045, mat('8d949d', 'satin'), bevel=.004)
    for k in (1, -1):
        for j in (1, -1):
            ball((X + k * .09, j * .09, roof + .047), .010, chrome, seg=6, rows=4)
    waf, line = mat('d6923f', 'bright'), mat('a8641f', 'satin')
    z0, z1, ra, rb = roof + .045, roof + .245, .035, .112
    lathe((X, 0, 0), [(ra, z0), (rb, z1), (rb + .010, z1 + .006), (rb + .008, z1 + .028), (0, z1 + .028)], waf, seg=20)
    for d in (1, -1):                                                         # waffle lines
        for i in range(9):
            pts = []
            for j in range(6):
                t = j / 5
                q = 2 * math.pi * i / 9 + d * t * 1.15
                R = ra + (rb - ra) * t + .001
                pts.append((X + R * math.cos(q), R * math.sin(q), z0 + (z1 - z0) * t))
            tube(pts, .0045, line, seg=3)
    van = mat('f6efdf', 'bright')
    zc = z1 + .115
    ball((X, 0, zc), .135, van, seg=22, rows=14)
    for i in range(11):                                                       # soft rim of the scoop
        q = 2 * math.pi * i / 11
        ball((X + .112 * math.cos(q), .112 * math.sin(q), z1 + .035), .038 + .006 * (i % 3), van, seg=9, rows=6, squash=(1, 1, .8))
    ink = mat('2a1c16')
    q = math.pi / 4
    F = lambda a, h, R=.137: (X + R * math.cos(h) * math.cos(q - a), R * math.cos(h) * math.sin(q - a), zc + R * math.sin(h))
    for a in (-.36, .36):
        ball(F(a, .28, .130), .020, ink, seg=9, rows=7, squash=(.8, .8, 1.35))
        tube([F(a * .55, .58), F(a * .95, .60), F(a * 1.35, .50)], .006, ink, seg=5)                                     # worried brows
    tube([F(-.34 + .68 * i / 8, -.30 + .19 * math.sin(math.pi * i / 8)) for i in range(9)], .0095, ink, seg=6)
    ball(F(.47, .02, .135), .014, mat('7cc3e8', 'satin'), seg=8, rows=6, squash=(.8, .8, 1.4))                          # one tear


def tow():
    begin('snowtow')
    blue, steel, dark, chrome = mat('1d459c', 'paint'), mat('6f767f', 'satin'), mat(DARK), mat('b9bec6', 'chrome')
    r = .126
    f = cab(.72, 1.28, .425, .17, .82, blue, .98, r, belt=.50, nose=.05)
    grille(1.281, .24, .30, .40, 4, m=mat('3a3d42', 'satin'))
    lamp(1.281, .32, .34, .05, .035)
    pair(1.279, 1.291, .28, .37, .272, .290, mat('ff9a1c', 'amber'), bevel=.004)
    box(1.26, 1.32, -.43, .43, .16, .245, mat('2a2d32', 'satin'), bevel=.012)
    mirrors(1.18, .415, .60, dark)
    box(.80, .90, -.27, .27, .82, .845, dark, bevel=.004)                          # light bar
    for i, (a, b) in enumerate(((-.27, -.10), (-.085, .085), (.10, .27))):
        box(.80, .90, a, b, .845, .895, mat('ff9a1c', 'beaconA' if i % 2 else 'beaconB'), bevel=.012, seg=2)
    snow(.93, 1.07, -.33, .33, .82, .018, 51, n=(8, 10))
    box(-1.2, 1.15, -.2, .2, .14, .24, dark)
    x0, x1, w, z = -1.30, .62, .46, .30                                          # flatbed
    pair(-1.24, .60, .13, .19, .235, .275, dark, bevel=.004)                       # its rails on the frame
    box(x0, x1, -w, w, z - .03, z, steel, bevel=.004)
    for i in range(12):
        x = x0 + .09 + i * .15
        box(x, x + .012, -w + .03, w - .03, z, z + .004, mat('555b63', 'satin'), bevel=0)
    pair(x0, x1, w - .012, w + .012, z - .055, z + .018, blue, bevel=.006)
    box(x1 - .04, x1, -w, w, z - .03, z + .20, blue, bevel=.01)
    for s in (-.3, -.1, .1, .3):
        rod((x1 - .02, s, z + .19), (x1 - .02, s, z + .30), .011, blue, seg=6)
    rod((x1 - .02, -.32, z + .30), (x1 - .02, .32, z + .30), .013, blue, seg=6)
    for x in (-1.1, -.78, -.2, .12, .44):
        pair(x, x + .05, w + .008, w + .017, z - .034, z - .014, mat('ff9a1c', 'amber'), bevel=.002)
    box(x0 - .012, x0 + .01, -w, w, z - .06, z + .01, mat('2a2d32', 'satin'), bevel=.004)
    lamp(x0 - .01, .37, .235, .05, .024, 'tail', 'c81a14')
    pair(-.22, .55, .19, .42, .13, .255, mat('23262b', 'satin'), bevel=.012)
    pair(-.10, .10, .415, .426, .15, .235, steel, bevel=.003)
    axle('axle0', .98, r, .43)
    axle('axle1', -.72, r, .43, tw=.12)
    fender(-.72, r, .45, dark, t=.01)
    # the snowed-in car on the bed, its wheels standing still
    red, glass = mat('7d1c22', 'paint'), mat('1b2430', 'glass')
    c, W, R, b = -.42, .325, .085, z + .004
    ff = lambda x, h: W - .1 * max(0, h - b - .2)
    wh = (c + .42, c - .42)
    prism([(x, h + b) for x, h in [(c - .66, .11), (c - .67, .21), (c - .64, .245), (c + .30, .25), (c + .62, .225), (c + .665, .19), (c + .67, .10)]] + [(x, h + b) for x, h in arches(c - .66, c + .67, .07, wh, R)[1:-1]], ff, red, bevel=.02)
    gg = lambda x, h: W - .02 - .3 * max(0, h - b - .24)
    prism([(c - .60, b + .24), (c - .52, b + .39), (c - .46, b + .405), (c + .04, b + .405), (c + .10, b + .395), (c + .30, b + .25)], gg, red, bevel=.014)
    pane([(c - .50, b + .262), (c - .45, b + .37), (c - .22, b + .37), (c - .22, b + .262)], gg, glass)
    pane([(c - .18, b + .262), (c - .18, b + .37), (c + .04, b + .37), (c + .17, b + .262)], gg, glass)
    poly([(c + .118, .24, b + .385), (c + .118, -.24, b + .385), (c + .298, -.28, b + .262), (c + .298, .28, b + .262)], glass)
    box(c - .6, c + .6, -.24, .24, b + .05, b + .14, mat('111216'))
    for k in (1, -1):
        box(c + .655, c + .675, min(k * .19, k * .28), max(k * .19, k * .28), b + .15, b + .19, mat('8f8a7c', 'satin'), bevel=.005)
        for x in wh:
            lathe((x, k * .30, b + R), [(R * .6, -k * .055), (R * .95, -k * .055), (R, -k * .03), (R * .95, 0), (R * .64, 0), (R * .6, -k * .01), (0, -k * .004)], mat('17181b'), seg=16, axis='s')
            lathe((x, k * .302, b + R), [(R * .5, 0), (0, k * .006)], chrome, seg=10, axis='s')
            for d in (.10, -.10):                                                # wheel straps to the deck
                tube([(x + d * 1.25, k * .345, b), (x + d * .55, k * .318, b + R * 1.75)], .010, mat('f07818', 'bright'), seg=4)
            tube([(x + .055, k * .318, b + R * 1.75), (x - .055, k * .318, b + R * 1.75)], .010, mat('f07818', 'bright'), seg=4)
    top = lambda x: b + (.40 if c - .50 < x < c + .07 else .245 if x > c + .27 else .40 - (x - c - .07) / .2 * .155 if x > c else .40 - (c - .50 - x) * 1.2)
    snow(c - .62, c + .60, -.285, .285, top, .075, 53, n=(32, 14), lip=.03, ragged=.03)


def garbage():
    begin('garbage')
    mint, green, deep, dark, steel = mat('a9cdb0', 'paint'), mat('1f5236', 'paint'), mat('163d28', 'paint'), mat(DARK), mat('8d949d', 'satin')
    r = .128
    f = cab(.86, 1.39, .44, .17, .84, mint, 1.10, r, belt=.50, nose=.03, slope=.05)
    snow(.90, 1.28, -.36, .36, .84, .028, 61, n=(12, 12))
    for i in range(4):
        box(1.29, 1.31, -.20 + i * .12, -.16 + i * .12, .845, .865, mat('ff9a1c', 'amber'), bevel=.004)
    grille(1.391, .26, .34, .45, 4, m=mat('6f7a72', 'satin'))
    lamp(1.391, .35, .30, .045, .04)
    box(1.37, 1.43, -.45, .45, .15, .245, mat('2a2d32', 'satin'), bevel=.012)
    mirrors(1.30, .43, .62, dark, size=(.016, .026, .06))
    box(-1.0, 1.25, -.2, .2, .14, .25, dark)
    x0, x1, w, h0, h1 = -.86, .80, .47, .27, .94                                    # ribbed body
    ff = lambda x, h: w - .03 * max(0, (h - .78) / .16)
    prism([(x0, h0), (x0, h1 - .02), (x0 + .02, h1), (x1 - .02, h1), (x1, h1 - .02), (x1, h0)], ff, green, bevel=.02, seg=2)
    for i in range(9):
        x = x0 + .07 + i * .187
        pair(x, x + .036, w - .01, w + .022, h0 + .03, h1 - .05, deep if i % 9 == 0 else green, bevel=.008)
        box(x, x + .036, -w + .06, w - .06, h1 - .004, h1 + .018, green, bevel=.006)
    pair(x0, x1, w - .01, w + .026, h0, h0 + .035, green, bevel=.006)
    pair(x0, x1, w - .02, w + .024, h1 - .06, h1 - .028, green, bevel=.006)
    for i in range(5):
        pair(x0 + .12 + i * .33, x0 + .20 + i * .33, w + .024, w + .031, h0 + .008, h0 + .027, mat('d8322a' if i % 2 else 'e8e8e4', 'satin'), bevel=0)
    snow(x0 + .03, x0 + .62, -w + .06, w - .06, h1 + .008, .02, 63, n=(14, 10), ragged=.05)
    snow(x0 + .86, x1 - .04, -w + .06, w - .06, h1 + .008, .022, 65, n=(16, 10), ragged=.05)
    # rear hopper, hinged at the crown
    prism([(x0 - .01, .20), (x0 - .01, h1 + .02), (x0 - .10, h1 + .03), (x0 - .30, .74), (x0 - .52, .50), (x0 - .52, .26), (x0 - .44, .20)], w - .02, green, bevel=.02, seg=2)
    prism([(x0 - .20, .30), (x0 - .20, .66), (x0 - .315, .69), (x0 - .535, .47), (x0 - .535, .35)], w - .12, mat('0f1512'), bevel=.004)
    pair(x0 - .54, x0 + .02, w - .03, w + .01, .19, .27, deep, bevel=.01)
    for k in (1, -1):                                                          # hydraulic rams
        rod((x0 + .10, k * (w + .03), h1 - .04), (x0 - .10, k * (w + .02), .72), .026, deep, seg=8)
        rod((x0 - .10, k * (w + .02), .72), (x0 - .34, k * (w + .01), .43), .014, mat('c9ced5', 'chrome'), seg=8)
        ball((x0 - .34, k * (w + .01), .43), .03, dark, seg=8, rows=6)
    lamp(x0 - .54, .39, .225, .05, .024, 'tail', 'c81a14')
    for k, kind in ((1, 'beaconA'), (-1, 'beaconB')):
        lathe((x0 - .08, k * .33, h1 + .03), [(.034, 0), (.034, .012), (.027, .014), (.025, .04), (0, .055)], mat('ff8a12', kind), seg=10)
    pair(.10, .72, .19, .44, .14, .255, mat('2b2e33', 'satin'), bevel=.012)
    axle('axle0', 1.10, r, .445)
    axle('axle1', -.44, r, .455, tw=.12)
    axle('axle2', -.74, r, .455, tw=.12)
    # evergreen swag with lights and a red bow across the front
    rnd = random.Random(8)
    X = 1.425
    sw = lambda t: (X + .012 * math.cos(math.pi * (t - .5)), -.43 + .86 * t, .505 - .115 * math.sin(math.pi * t) ** .8)
    fir = [mat('1c4a2c', 'satin'), mat('2b6a3c', 'satin')]
    n = 30
    for i in range(n):
        p = sw(i / (n - 1))
        lathe(p, [(0, -.016), (.034, -.004), (0, .018)], fir[i % 2], seg=9, axis='x' if i % 2 else 's', smooth=False, wob=lambda a, k: 1.25 if a % 2 else .7)
    col = ('ffd27a', 'ff5a3c', 'ffd27a', '6fd86a')
    for i in range(15):
        p = sw((i + .5) / 15)
        ball((p[0] + .030, p[1], p[2] + rnd.uniform(-.018, .018)), .0105, mat(col[i % 4], 'bulb'), seg=6, rows=4)
    red = mat('d3201f', 'bright')
    c = sw(.5)
    B = (c[0] + .034, 0, c[2] + .012)
    for k in (1, -1):
        ball((B[0], k * .046, B[2] + .012), .04, red, seg=10, rows=7, squash=(.42, 1.1, .75))
        poly([(B[0] + .006, k * .008, B[2]), (B[0] + .008, k * .032, B[2] - .005), (B[0] + .008, k * .062, B[2] - .085), (B[0] + .008, k * .040, B[2] - .078), (B[0] + .008, k * .024, B[2] - .088)], red)
    ball((B[0] + .010, 0, B[2] + .008), .018, red, seg=8, rows=6)


BUILD = {'gifttruck': gifts, 'pickup': pickup, 'pocketcar': pocket, 'lastcone': cone, 'snowtow': tow, 'garbage': garbage}
