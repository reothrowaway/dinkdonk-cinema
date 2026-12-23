"""Vehicles 01 snowplow, 03 tree wagon, 07 DEAR LEADER, 09 NOTHING BURGERS, 10 d.gg MAIL, 11 food courier. x = 0 is the middle of the whole length."""
from kit import *


def cab(x0, x1, w, h0, roof, m, wheel, r, slope=.10, nose=.05, belt=.5, glass=True, top=.045):
    """a short truck cab: upright back, sloped windscreen, flat nose. Returns its half width by height."""
    f = lambda x, h: w - top * max(0, (h - belt) / (roof - belt))
    prof = [(x0, h0), (x0, roof - .02), (x0 + .03, roof), (x1 - slope - nose, roof), (x1 - slope - nose + .02, roof - .015), (x1 - nose * .3, belt + .02), (x1, belt - .02)]
    prism(prof + arches(x0, x1, h0, [wheel], r)[0:-1], f, m, bevel=.014)
    if glass:
        g = mat('1b2430', 'glass')
        a, b = (x1 - slope - nose + .02, roof - .035), (x1 - nose * .3, belt + .045)
        k = .006
        poly([(a[0] + k, f(0, a[1]) - .04, a[1]), (a[0] + k, -f(0, a[1]) + .04, a[1]), (b[0] + k * .4, -f(0, b[1]) + .035, b[1]), (b[0] + k * .4, f(0, b[1]) - .035, b[1])], g)
        pane([(x0 + .07, belt + .03), (x0 + .08, roof - .05), (x1 - slope - nose - .02, roof - .05), (x1 - .09, belt + .03)], f, g)
        for s in (-.12, .12):   # wipers
            rod((b[0] + .012, s, b[1] + .005), (b[0] - .02, s - .1, b[1] + .08), .0035, mat('101114'), seg=4)
        dark = mat('111318')     # door seam
        for x in (x0 + .045, ):
            pane([(x, h0 + .1), (x + .005, h0 + .1), (x + .005, belt + .02), (x, belt + .02)], f, dark, off=.0025)
        pane([(x0 + .06, belt - .04), (x0 + .11, belt - .04), (x0 + .11, belt - .028), (x0 + .06, belt - .028)], f, mat('b9bec6', 'chrome'), off=.006)
    return f


def fender(x, r, w, m, t=.012):
    """a mudguard over a wheel, both sides"""
    for k in (1, -1):
        pts = []
        n = 9
        R0, R1 = r * 1.18, r * 1.18 + t
        for i in range(n):
            q = math.pi * (.06 + .88 * i / (n - 1))
            pts.append((q, R1))
        prof = [(x + R * math.cos(q), r + R * math.sin(q)) for q, R in pts] + [(x + R0 * math.cos(q), r + R0 * math.sin(q)) for q, R in reversed(pts)]
        prism(prof, .055, m, bevel=0, shift=k * (w - .05))


def plow():
    begin('snowplow')
    orange, steel, dark = mat('e4600f', 'paint'), mat('8d949d', 'satin'), mat('1b1d21')
    r = .132
    box(-1.0, .84, -.2, .2, .15, .25, dark)                                   # frame
    f = cab(.24, .82, .405, .17, .84, orange, .55, r, belt=.52)
    snow(.27, .62, -.33, .33, .84, .03, 2, n=(12, 8))
    grille(.822, .22, .33, .45, 4, m=mat('3a3d42', 'satin'))
    lamp(.822, .3, .37, .045, .035)
    lamp(.822, .3, .455, .04, .014, 'amber', 'ff9a1c', bezel=False)
    box(.8, .87, -.41, .41, .19, .27, mat('2a2d32', 'satin'), bevel=.01)           # bumper
    mirrors(.72, .4, .62, dark)
    fender(.55, r, .43, dark)
    for x in (.55, -.5):                                                        # springs between frame and axles
        pair(x - .06, x + .06, .14, .19, .115, .17, dark, bevel=.004)
    axle('axle0', .55, r, .43)
    axle('axle1', -.5, r, .43, tw=.12)
    fender(-.5, r, .43, dark)
    pair(-.24, .12, .2, .37, .14, .3, mat('2b2e33', 'satin'), bevel=.012)            # tanks and steps
    pair(.14, .24, .19, .41, .12, .16, steel)
    # hopper: an open V-shaped tub
    rim, foot, x0, x1 = .40, .2, -.95, .19
    b0, b1, h0, h1 = x0 + .12, x1 - .05, .34, .80
    c = [(x0, x1, rim, h1), (b0, b1, foot, h0)]
    T, B = [[(a, -w, h), (b, -w, h), (b, w, h), (a, w, h)] for a, b, w, h in c]
    for i in range(4):
        j = (i + 1) % 4
        poly([T[i], T[j], B[j], B[i]], mat('9aa1ab', 'satin'))
        inn = lambda p, k: (p[0] * .985 + (x0 + x1) / 2 * .015, p[1] * .955, p[2])
        poly([inn(T[i], 0), inn(T[j], 0), inn(B[j], 0), inn(B[i], 0)], mat('5f666f', 'satin'))
    pair(x0 - .012, x1 + .012, rim - .012, rim + .018, h1 - .028, h1 + .012, steel, bevel=.006)
    for x in (x0, x1):
        box(x - .014, x + .014, -rim - .01, rim + .01, h1 - .028, h1 + .012, steel, bevel=.006)
    for i in range(6):                                                          # ribs down the slope
        x = x0 + .13 + i * .17
        for k in (1, -1):
            rod((x, k * (rim + .004), h1 - .02), (x * .93, k * (foot + .012), h0 + .03), .011, steel, seg=4)
    snow(x0 + .05, x1 - .05, -rim + .035, rim - .035, h1 - .1, .1, 5, n=(20, 12), m=mat('d8dce2', 'snow'), lip=.03, ragged=0)
    box(-.98, .2, -.31, .31, .3, .345, dark)
    for k in (1, -1):                                                           # red and white band
        box(-.98, .2, min(k * .33, k * .355), max(k * .33, k * .355), .3, .345, mat('dedede', 'satin'), bevel=0)
        for i in range(5):
            x = -.96 + i * .24
            box(x, x + .12, min(k * .35, k * .359), max(k * .35, k * .359), .302, .343, mat('c3201c', 'satin'), bevel=0)
    box(-1.08, -.95, -.13, .13, .25, .52, orange, bevel=.012)                        # chute
    box(-1.0, -.96, -.35, .35, .27, .335, dark, bevel=.004)
    lamp(-1.0, .3, .3, .035, .028, 'tail', 'c81a14', bezel=False)
    part('spinner')
    lathe((-1.04, 0, .15), [(0, .022), (.03, .02), (.115, .004), (.115, 0), (0, 0)], steel, seg=16)
    for i in range(4):
        q = i * math.pi / 2
        rod((-1.04, 0, .17), (-1.04 + .105 * math.cos(q), .105 * math.sin(q), .165), .007, dark, seg=4)
    part('body')
    for k, kind in ((1, 'beaconA'), (-1, 'beaconB')):
        lathe((.36, k * .22, .84), [(.045, 0), (.045, .02), (.036, .022)], dark, seg=12)
        lathe((.36, k * .22, .86), [(.036, 0), (.036, .04), (.026, .062), (0, .07)], mat('ff8a12', kind), seg=12)
    part('blade')
    yellow = mat('f2ae0a', 'bright')
    arc = [(1.03 - .1 * math.sin(math.pi * (.08 + .8 * t)), .035 + .29 * t) for t in [i / 8 for i in range(9)]]
    arc = [(x + .1, h) for x, h in arc]
    prism(arc + [(x - .02, h) for x, h in reversed(arc)], .475, yellow, bevel=.003, seg=1, angle=60)
    box(arc[0][0] - .022, arc[0][0] + .006, -.475, .475, .008, .05, mat('4a4d53', 'satin'), bevel=.003)
    for s in (-.4, -.2, 0, .2, .4):
        rod((1.02, s, .05), (1.045, s, .3), .012, mat('c98d06', 'bright'), seg=4)
    for s in (-.4, -.2, 0, .2, .4):
        lathe((arc[0][0] + .004, s, .03), [(.009, 0), (0, .004)], steel, seg=6, axis='x')
    for k in (1, -1):
        rod((.84, k * .24, .16), (1.03, k * .05, .15), .018, dark, seg=6)
    rod((.86, 0, .3), (1.04, 0, .2), .016, steel, seg=6)
    box(.84, .9, -.1, .1, .14, .33, dark)
    part('body')


def wagon():
    begin('treewagon')
    green, wood, blond, chrome, glass = mat('1f4a37', 'paint'), mat('8a4f22', 'satin'), mat('d3a566', 'satin'), mat('c2c7ce', 'chrome'), mat('1b2430', 'glass')
    r, W, wh = .104, .37, (.57, -.55)
    top = [(-.92, .14), (-.93, .25), (-.90, .275), (.30, .285), (.86, .262), (.92, .24), (.925, .13)]
    f = lambda x, h: W - .10 * max(0, h - .2) - .035 * max(0, (x - .5) / .42) ** 2
    prism(top + arches(-.92, .925, .088, wh, r), f, green, bevel=.012)
    box(-.86, .86, -.28, .28, .08, .16, mat('111216'))
    g = lambda x, h: W - .012 - .28 * max(0, h - .28)
    prism([(-.90, .27), (-.84, .43), (-.80, .445), (.06, .45), (.12, .44), (.36, .28)], g, green, bevel=.012)
    # windows
    for a, b, c, d in ((-.83, -.78, -.52, -.52), (-.48, -.48, -.16, -.16), (-.12, -.12, .09, .25)):
        pane([(a, .295), (b, .42), (c, .42), (d, .295)], g, glass)
    poly([(.143, g(0, .425) - .035, .431), (.143, -g(0, .425) + .035, .431), (.352, -g(0, .3) + .03, .293), (.352, g(0, .3) - .03, .293)], glass)
    poly([(-.849, .27, .42), (-.849, -.27, .42), (-.897, -.31, .30), (-.897, .31, .30)], glass)
    # wooden sides
    for a, b in ((-.915, -.675), (-.425, .06), (.075, .445), (.70, .84)):
        pane([(a, .125), (a, .235), (b, .235), (b, .125)], f, wood, off=.002)
        for q in (.6, ):
            pane([(a, .177), (a, .183), (b, .183), (b, .177)], f, mat('6d3b17', 'satin'), off=.003)
        for k in (1, -1):
            for h in (.12, .232):
                s = k * f(0, h)
                box(a, b, min(s, s + k * .008), max(s, s + k * .008), h, h + .013, blond, bevel=0)
            for x in (a, b - .012):
                s = k * f(0, .15)
                box(x, x + .012, min(s, s + k * .008), max(s, s + k * .008), .12, .245, blond, bevel=0)
    for x in (-.02, .40):
        pane([(x, .25), (x + .05, .25), (x + .05, .259), (x, .259)], f, chrome, off=.006)
    for x, d in ((.925, 1), (-.92, -1)):
        box(*sorted((x, x + d * .035)), -W, W, .115, .16, chrome, bevel=.01)
        pair(*sorted((x + d * .03, x + d * .045)), .12, .15, .105, .175, mat('17181b'), bevel=.004)
    grille(.924, .2, .172, .238, 4)
    lamp(.924, .275, .205, .045, .028)
    lamp(-.93, .315, .2, .03, .045, 'tail', 'c81a14')
    mirrors(.24, .355, .325, chrome, size=(.012, .02, .018))
    axle('axle0', wh[0], r, .36, white=True)
    axle('axle1', wh[1], r, .36, white=True)
    part('body')
    snow(.42, .86, -.3, .3, lambda x: .284 - .05 * max(0, x - .35), .014, 7, n=(16, 12), ragged=.06)
    # rack, tree, straps
    for x in (-.62, -.06):
        rod((x, -.3, .478), (x, .3, .478), .011, chrome, seg=6)
        for k in (1, -1):
            rod((x, k * .28, .44), (x, k * .28, .478), .011, chrome, seg=5)
    for k in (1, -1):
        rod((-.72, k * .28, .478), (.02, k * .28, .478), .009, chrome, seg=6)
    rnd = random.Random(4)
    fir, light = mat('17402a', 'tree'), mat('2c6540', 'tree')
    lathe((.30, 0, .60), [(.028, -.2), (.03, .1), (.026, .1), (0, .1)], mat('6b4526', 'tree'), seg=10, axis='x')
    lathe((.401, 0, .60), [(.022, 0), (0, .001)], mat('d9b07a', 'tree'), seg=10, axis='x')
    n = 19
    for i in range(n):
        t = i / (n - 1)
        x, R = .25 - 1.30 * t, .19 * (1 - t) ** .85 + .018
        L = .13 * (1 - .3 * t)
        j = [(1.16 if a % 2 else .66) * rnd.uniform(.86, 1.12) for a in range(22)]
        lathe((x, 0, .60 - .06 * t), [(R * .25, .04), (R * .7, -L * .1), (R, -L * .75), (R * .5, -L * .55), (R * .2, -L * .8)], light if i % 2 else fir, seg=22, axis='x', smooth=False,
              wob=lambda a, k, j=j: j[a] if k == 2 else 1, keep=lambda x, s, h: (x, s * 1.12, max(h, .492)))
    for i in range(44):                                                       # snow caught in the branches
        t = rnd.random() ** 1.2
        x, R = .16 - 1.1 * t, .185 * (1 - t) ** .8 + .01
        q = rnd.uniform(.25, 2.9)
        ball((x, R * 1.02 * math.cos(q), .60 - .06 * t + R * .92 * math.sin(q)), rnd.uniform(.012, .026), mat('dfe6f2', 'tree'), seg=6, rows=4, squash=(1.5, 1, .5))
    red = mat('d8231d', 'bright')
    for x in (-.62, -.06):
        R = .185 * (1 - (.24 - x) / 1.3) ** .8 + .034
        pts = [(x, .285, .47)] + [(x, 1.12 * R * math.cos(q), .60 - .06 * (.24 - x) / 1.3 + R * math.sin(q)) for q in [math.pi * i / 10 for i in range(11)]] + [(x, -.285, .47)]
        for d in (-.012, 0, .012):
            tube([(p[0] + d, p[1], p[2]) for p in pts], .0085, red, seg=5)


def limo():
    begin('limo')
    white, chrome, glass, black = mat('e9e6de', 'paint'), mat('c9ced5', 'chrome'), mat('10151d', 'glass'), mat('0d0e11')
    r, W, wh = .102, .385, (1.02, -.99)
    top = [(-1.42, .14), (-1.43, .25), (-1.40, .276), (.62, .285), (1.33, .268), (1.40, .245), (1.41, .13)]
    f = lambda x, h: W - .12 * max(0, h - .2) - .03 * max(0, (abs(x) - 1.3) / .12)
    prism(top + arches(-1.42, 1.41, .085, wh, r), f, white, bevel=.014)
    box(-1.3, 1.3, -.28, .28, .075, .16, black)
    g = lambda x, h: W - .02 - .42 * max(0, h - .28)
    prism([(-1.17, .27), (-.95, .425), (-.90, .438), (.36, .438), (.42, .428), (.68, .28)], g, white, bevel=.014)
    pane([(-1.06, .295), (-.90, .412), (-.72, .412), (-.72, .295)], g, glass)
    pane([(-.69, .295), (-.69, .412), (.13, .412), (.13, .295)], g, glass)
    pane([(.16, .295), (.16, .412), (.37, .412), (.56, .295)], g, glass)
    for x in (-.42, -.15):
        pane([(x, .295), (x, .412), (x + .012, .412), (x + .012, .295)], g, black, off=.004)
    poly([(.452, .27, .416), (.452, -.27, .416), (.672, -.325, .292), (.672, .325, .292)], glass)
    poly([(-.972, .27, .418), (-.972, -.27, .418), (-1.158, -.325, .287), (-1.158, .325, .287)], glass)
    poly([(-.80, .235, .4405), (-.80, -.235, .4405), (.28, -.235, .4405), (.28, .235, .4405)], glass)       # long dark roof glass
    for h in (.115, .262):
        for a, b in ((-.84, .87), (-1.40, -1.13), (1.16, 1.39)):
            pane([(a, h), (a, h + .008), (b, h + .008), (b, h)], f, chrome, off=.004)
    for x in (-.70, .145, .60):
        pane([(x, .12), (x, .285), (x + .004, .285), (x + .004, .12)], f, black, off=.0025)
    for x in (-.80, .06, .20):
        pane([(x, .243), (x + .055, .243), (x + .055, .252), (x, .252)], f, chrome, off=.007)
    text('DEAR LEADER', -.27, .19, f(0, .19), .112, mat('0c0c0e'), stretch=1.02, off=.005)
    for x, d in ((1.41, 1), (-1.42, -1)):
        box(*sorted((x, x + d * .035)), -W + .01, W - .01, .10, .15, chrome, bevel=.012)
    box(1.40, 1.422, -.115, .115, .155, .285, chrome, bevel=.006)                 # upright grille
    for i in range(9):
        s = -.095 + i * .0238
        box(1.421, 1.425, s - .005, s + .005, .165, .272, black, bevel=0)
    lamp(1.408, .235, .205, .075, .024)
    lamp(-1.428, .27, .205, .075, .026, 'tail', 'c81a14')
    mirrors(.56, .36, .325, white, size=(.014, .02, .02))
    for k in (1, -1):                                                         # flags: the pivot is x = 1.2
        rod((1.2, k * .315, .26), (1.2, k * .315, .47), .0055, chrome, seg=6)
        ball((1.2, k * .315, .475), .011, chrome, seg=6, rows=4)
        nx, bm = 6, bmesh.new()
        rows = [[bm.verts.new(V(1.196 - .17 * i / nx, k * .315, .455 - .012 * i / nx - j * (.105 - .055 * i / nx))) for j in (0, 1)] for i in range(nx + 1)]
        for a, b in zip(rows, rows[1:]):
            bm.faces.new((a[0], b[0], b[1], a[1]))
        bmo(bm, mat('b3141b', 'flag'), smooth=True)
        for h0, h1 in ((0, .012), (.093, .105)):
            poly([(1.196, k * .3155, .455 - h0), (1.05, k * .3155, .447 - h0 * .62), (1.05, k * .3155, .447 - h1 * .62), (1.196, k * .3155, .455 - h1)], mat('d8a03a', 'flag'))
    axle('axle0', wh[0], r, .375)
    axle('axle1', wh[1], r, .375)


def van_box(x0, x1, w, h0, roof, wheels, r, upper, lower, split, nose=.33, belt=.46, hood=.40):
    """a step van: tall box, windscreen, short nose. Two colors with a level line between them."""
    a = x1 - nose
    f = lambda x, h: w - .012 * max(0, (h - .4) / .4) - .03 * max(0, (x - x1 + .16) / .16) ** 2
    prof = [(x0, split), (x0, roof - .03), (x0 + .03, roof), (a, roof), (a + .03, roof - .02), (x1 - .15, belt), (x1 - .02, hood), (x1, hood - .03), (x1, split)]
    prism(prof, f, upper, bevel=.016)
    prism([(x0, h0), (x0, split), (x1, split), (x1 + .002, h0)] + arches(x0, x1, h0, wheels, r)[1:-1], f, lower, bevel=.010)
    g = mat('1b2430', 'glass')
    k = .006
    p, q = (a + .045, roof - .05), (x1 - .165, belt + .03)
    for s0, s1 in ((.012, .9), (-.9, -.012)):
        A, B = f(0, p[1]) - .03, f(0, q[1]) - .02
        poly([(p[0] + k, s0 * A if abs(s0) > .1 else s0, p[1]), (p[0] + k, s1 * A if abs(s1) > .1 else s1, p[1]), (q[0] + k, s1 * B if abs(s1) > .1 else s1, q[1]), (q[0] + k, s0 * B if abs(s0) > .1 else s0, q[1])], g)
    pane([(a - .20, belt + .02), (a - .20, roof - .07), (a - .015, roof - .07), (a - .015, belt + .02)], f, g)          # sliding door glass
    pane([(a + .02, belt + .03), (a + .02, roof - .08), (a + .045, roof - .08), (x1 - .2, belt + .03)], f, g)
    seam = mat('15161a')
    for x in (a - .235, a + .002):
        pane([(x, h0 + .04), (x, roof - .04), (x + .005, roof - .04), (x + .005, h0 + .04)], f, seam, off=.0025)
    for s in (-.2, .2):
        rod((x1 - .15, s, belt + .012), (x1 - .2, s - .09, belt + .1), .0035, mat('101114'), seg=4)
    mirrors(a + .08, w - .005, belt + .1, mat('b9bec6', 'chrome'), size=(.012, .02, .05))
    box(x0 + .05, x1 - .05, -w + .1, w - .1, h0 - .02, .22, mat('111216'))
    for x, d in ((x1, 1), (x0, -1)):
        box(*sorted((x, x + d * .035)), -w + .01, w - .01, h0 - .02, h0 + .04, mat('aeb4bd', 'chrome'), bevel=.01)
    return f


def burgers():
    begin('burgers')
    coal, deep, chrome = mat('2b2d33', 'paint'), mat('7c1418', 'paint'), mat('b9bec6', 'chrome')
    r, x0, x1, w, roof = .124, -1.05, 1.05, .46, .88
    # the body is slimmer on the serving side; the outer wall is laid round the hatch
    f = van_box(x0, x1, w, .13, roof, (.68, -.64), r, coal, deep, .36)
    H = (-.78, -.18, .43, .70)
    # hatch: a lit recess built in front of the wall, framed so it reads as an opening
    s = w - .004
    lit = lambda c: mat(c, 'lit')
    poly([(H[0], s + .004, H[2]), (H[1], s + .004, H[2]), (H[1], s + .004, H[3]), (H[0], s + .004, H[3])], lit('ffb65a'))
    poly([(H[0], s + .005, H[2]), (H[1], s + .005, H[2]), (H[1], s + .005, H[2] + .055), (H[0], s + .005, H[2] + .055)], mat('6a6f77', 'chrome'))
    for x, c in ((-.73, 'c22318'), (-.695, 'e8b21f'), (-.66, 'c22318')):                   # bottles
        lathe((x, s + .012, H[2] + .05), [(.012, 0), (.012, .045), (.004, .06), (0, .065)], lit(c), seg=8)
    poly([(H[0] + .3, s + .006, H[2] + .19), (H[1] - .03, s + .006, H[2] + .19), (H[1] - .03, s + .006, H[2] + .2), (H[0] + .3, s + .006, H[2] + .2)], lit('8a4a1c'))
    ball((-.52, s + .008, H[2] + .175), .036, lit('d99a6c'), seg=10, rows=6, squash=(1, .5, 1))                   # cook
    lathe((-.52, s + .008, H[2] + .19), [(.034, 0), (.036, .03), (.046, .045), (.03, .066), (0, .07)], lit('f2f0ea'), seg=10, keep=lambda x, q, h: (x, s + .008 + (q - s - .008) * .5, h))
    lathe((-.52, s + .006, H[2] + .04), [(.062, 0), (.06, .06), (.03, .105), (0, .108)], lit('b01a1c'), seg=10, keep=lambda x, q, h: (x, s + .006 + (q - s - .006) * .4, h))
    for i in range(3):                                                         # burgers on the griddle
        x = -.40 + i * .075
        lathe((x, s + .018, H[2] + .055), [(.026, 0), (.028, .008), (.022, .022), (0, .028)], lit('d98a35'), seg=10)
        lathe((x, s + .018, H[2] + .053), [(.03, 0), (.03, .006), (0, .007)], lit('5a2a12'), seg=10)
    for a, b, c, d in ((H[0] - .014, H[1] + .014, H[3], H[3] + .016), (H[0] - .014, H[0], H[2], H[3]), (H[1], H[1] + .014, H[2], H[3])):
        box(a, b, s, s + .02, c, d, chrome, bevel=.003)
    box(H[0] - .03, H[1] + .03, s - .01, s + .085, H[2] - .018, H[2] + .002, chrome, bevel=.005)                    # sill
    bm = bmesh.new()                                                           # awning, open upwards
    a = [bm.verts.new(V(x, q, h)) for x, q, h in ((H[0] - .02, s, H[3] + .012), (H[1] + .02, s, H[3] + .012), (H[1] + .02, s + .17, H[3] + .055), (H[0] - .02, s + .17, H[3] + .055),
                                                   (H[0] - .02, s, H[3] + .03), (H[1] + .02, s, H[3] + .03), (H[1] + .02, s + .17, H[3] + .073), (H[0] - .02, s + .17, H[3] + .073))]
    for q in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        bm.faces.new([a[i] for i in q])
    bmo(bm, mat('8e1a1e', 'paint'), bevel=.004)
    for x in (H[0], H[1]):
        rod((x, s + .01, H[2] + .12), (x, s + .16, H[3] + .055), .005, chrome, seg=5)
    for k, word, h in ((0, 'NOTHING', .66), (1, 'BURGERS', .51)):
        text(word, .165, h, f(0, .55), .165, mat('efe2c4', 'lit'), font=IMPACT, stretch=1.0)
    # a big burger on the closed side, where the hatch isn't
    k, X, Z = -1, -.50, .585
    bun, dark, leaf, chz, tom, seed = mat('d98a35', 'lit'), mat('5a2a12', 'lit'), mat('5fae3a', 'lit'), mat('f5b52b', 'lit'), mat('cf3323', 'lit'), mat('f6e3b4', 'lit')
    S = lambda h, o: k * (f(0, h) + o)
    disc = lambda pts, m, o: poly([(X + a, S(.55, o), Z + b) for a, b in pts], m)
    wave = lambda n, a, h, y: [(-a + 2 * a * i / n, y + (h if i % 2 else 0)) for i in range(n + 1)]
    disc([(.215 * math.cos(t), .02 + .125 * math.sin(t)) for t in [math.pi * i / 14 for i in range(15)]], bun, .006)
    disc([(-.225, .02), (.225, .02), (.225, .0), (-.225, .0)], tom, .008)
    disc(wave(14, .235, -.022, -.002)[::-1] + [(-.235, .016), (.235, .016)], leaf, .010)
    disc([(-.22, -.022), (.22, -.022), (.22, -.062), (-.22, -.062)], dark, .007)
    disc([(-.21, -.018), (.21, -.018), (.17, -.034), (.12, -.022), (.05, -.052), (-.02, -.022), (-.10, -.044), (-.16, -.022)], chz, .009)
    disc([(-.215, -.062), (.215, -.062), (.20, -.105), (-.20, -.105)], bun, .006)
    for a, b in ((-.11, .075), (-.05, .115), (.015, .085), (.075, .118), (.125, .07), (-.155, .045), (.045, .055)):
        disc([(a + .013 * math.cos(t), b + .007 * math.sin(t)) for t in [math.pi * i / 3 for i in range(6)]], seed, .0075)
    snow(x0 + .02, x1 - .36, -w + .015, w - .015, roof, .026, 3, n=(26, 12))
    snow(x1 - .15, x1 - .02, -w + .05, w - .05, lambda x: .46 - .46 * (x - x1 + .15), .014, 5, n=(6, 12))
    box(-.42, -.22, -.12, .12, roof, roof + .10, mat('8d949d', 'satin'), bevel=.008)                         # cowl
    for i in range(3):
        box(-.424, -.216, -.124, .124, roof + .035 + i * .02, roof + .043 + i * .02, mat('33363b'), bevel=0)
    box(-.46, -.18, -.16, .16, roof + .10, roof + .118, mat('8d949d', 'satin'), bevel=.005)
    snow(-.45, -.19, -.15, .15, roof + .118, .03, 9, n=(8, 8), ragged=.005)
    grille(x1 + .001, .23, .25, .36, 4)
    lamp(x1, .32, .305, .05, .04)
    lamp(x0, .37, .42, .03, .05, 'tail', 'c81a14')
    for i in range(3):
        box(x1 - .32, x1 - .305, -.07 + i * .06, -.05 + i * .06, roof - .01, roof + .012, mat('ffa726', 'amber'), bevel=.003)
    axle('axle0', .68, r, .45)
    axle('axle1', -.64, r, .45)


def for_skirt(spans, f, m, h0=.1, h1=.2):
    for a, b in spans:
        prism([(a, h0), (a, h1), (b, h1), (b, h0)], lambda x, h: f(x, h) + .002, m, bevel=.006)


def mailvan():
    begin('mailvan')
    ivory, navy, dark = mat('e6e3da', 'paint'), mat('16244e', 'paint'), mat('24262b')
    r, x0, x1, w, roof = .116, -1.2, 1.2, .425, .79
    f = lambda x, h: w - .05 * max(0, (h - .5) / .3) ** 2 - .035 * max(0, (x - .95) / .25) ** 2
    prof = [(x0, .2), (x0, roof - .04), (x0 + .04, roof), (.55, roof), (.62, roof - .02), (.92, .47), (1.14, .40), (1.2, .34), (1.2, .2)]
    prism(prof[1:-1] + arches(x0, x1, .2, (.83, -.78), r), f, ivory, bevel=.018)
    for_skirt(((x0, -.78 - 1.2 * r), (-.78 + 1.2 * r, .83 - 1.2 * r), (.83 + 1.2 * r, x1)), f, dark)
    box(x0 + .05, x1 - .05, -w + .1, w - .1, .08, .2, mat('111216'))
    pane([(x0 + .02, .33), (x0 + .02, .60), (.44, .60), (.44, .33)], f, navy)
    pane([(x0 + .02, .30), (x0 + .02, .315), (.44, .315), (.44, .30)], f, mat('d8402a', 'satin'))
    text('d.gg MAIL', -.38, .465, f(0, .46), .225, mat('f6f4ee', 'lit'), stretch=1.0, off=.007)
    g = mat('1b2430', 'glass')
    pane([(.50, .45), (.50, .66), (.655, .66), (.82, .45)], f, g)
    A, B = (.655, roof - .055), (.905, .487)
    poly([(A[0] + .012, .325, A[1]), (A[0] + .012, -.325, A[1]), (B[0] + .012, -.375, B[1]), (B[0] + .012, .375, B[1])], g)
    for s in (-.17, .17):
        rod((.915, s, .478), (.84, s - .1, .55), .0035, mat('101114'), seg=4)
    seam = mat('55575c')
    for x in (.455, .86):
        pane([(x, .2), (x, .45 if x > .8 else .70), (x + .005, .45 if x > .8 else .70), (x + .005, .2)], f, seam, off=.0045)
    pane([(-.52, .635), (-.52, .643), (.40, .643), (.40, .635)], f, seam)                                  # sliding door track
    pane([(.49, .40), (.55, .40), (.55, .412), (.49, .412)], f, dark, off=.006)
    grille(x1 + .001, .2, .235, .335, 3, m=mat('3a3d42', 'satin'))
    lamp(x1 - .002, .29, .30, .06, .035)
    lamp(x0, .37, .42, .025, .075, 'tail', 'c81a14')
    for x, d in ((x1, 1), (x0, -1)):
        box(*sorted((x, x + d * .03)), -w + .02, w - .02, .1, .19, dark, bevel=.012)
    pair(x1 - .03, x1 + .008, .355, .385, .235, .262, mat('ff9a1c', 'amber'), bevel=.004)
    mirrors(.80, w - .01, .52, dark, size=(.014, .024, .05))
    snow(x0 + .02, .56, -w + .06, w - .06, roof, .026, 11, n=(30, 10))
    axle('axle0', .83, r, .415)
    axle('axle1', -.78, r, .415)


def courier():
    begin('courier')
    red, dark, chrome = mat('c7231b', 'paint'), mat('1c1e22'), mat('b9bec6', 'chrome')
    coat, boot, glove = mat('1f4247', 'satin'), mat('3a2a20', 'satin'), mat('25282d')
    r, xf, xr = .098, .37, -.33
    for n, x in (('axle0', xf), ('axle1', xr)):                                      # single wheels in the middle
        part(n)
        rub = mat('17181b')
        lathe((x, 0, r), [(r * .6, -.028), (r * .9, -.03), (r, -.016), (r, .016), (r * .9, .03), (r * .6, .028)], rub, seg=20, axis='s')
        for k in (1, -1):
            lathe((x, 0, r), [(r * .64, k * .022), (r * .2, k * .026), (0, k * .03)], chrome, seg=14, axis='s')
            for i in range(5):
                q = 2 * math.pi * i / 5
                cx, ch = x + r * .42 * math.cos(q), r + r * .42 * math.sin(q)
                poly([(cx + r * .1 * math.cos(p), k * .0275, ch + r * .1 * math.sin(p)) for p in (0, 1.05, 2.1, 3.14, 4.19, 5.24)], mat('202227'))
    part('body')
    # rear body, floor, leg shield, front mudguard
    prism([(-.50, .20), (-.52, .27), (-.44, .325), (-.10, .315), (-.03, .22), (-.03, .15), (-.18, .13), (-.22, .19), (-.32, .215), (-.43, .18)], lambda x, h: .085, red, bevel=.03, seg=3)
    prism([(-.10, .125), (-.10, .155), (.17, .155), (.20, .125)], .095, dark, bevel=.008)
    prism([(-.10, .105), (-.10, .127), (.19, .127), (.22, .105)], .085, red, bevel=.008)
    prism([(.16, .13), (.235, .46), (.265, .47), (.285, .44), (.235, .13)], lambda x, h: .12 - .16 * max(0, h - .3), red, bevel=.02, seg=2)
    ring = [(xf + R * math.cos(q), r + R * math.sin(q)) for R, qs in ((r * 1.32, range(9)), (r * 1.12, range(8, -1, -1))) for q in [math.pi * (.02 + .84 * i / 8) for i in qs]]
    prism(ring, .042, red, bevel=.006)
    for k in (1, -1):
        rod((xf, k * .036, r), (.265, k * .03, .40), .011, chrome, seg=6)
    rod((.25, 0, .42), (.215, 0, .50), .018, dark, seg=8)
    tube([(.15, -.17, .495), (.19, -.12, .50), (.215, 0, .505), (.19, .12, .50), (.15, .17, .495)], .010, chrome)
    for k in (1, -1):
        rod((.16, k * .13, .497), (.145, k * .19, .494), .015, dark, seg=7)
        rod((.2, k * .10, .50), (.215, k * .15, .60), .0045, dark, seg=5)
        lathe((.217, k * .155, .615), [(0, -.008), (.03, -.006), (.03, .004), (0, .008)], dark, seg=10, axis='x')
    box(.21, .275, -.055, .055, .465, .54, red, bevel=.02, seg=2)
    lathe((.274, 0, .50), [(.04, 0), (.036, .014), (0, .02)], mat('fff0cf', 'head'), seg=14, axis='x')
    lathe((.27, 0, .50), [(.046, -.004), (.046, .008), (.04, .01)], chrome, seg=14, axis='x')
    pair(.245, .262, .075, .10, .40, .425, mat('ff9a1c', 'amber'), bevel=.004)
    prism([(-.44, .322), (-.43, .355), (-.12, .345), (-.09, .312)], .075, dark, bevel=.014)                              # saddle
    box(-.528, -.512, -.05, .05, .245, .285, mat('c81a14', 'tail'), bevel=.004)
    tube([(-.12, .10, .11), (-.30, .105, .10), (-.50, .11, .13)], .022, chrome, seg=8)
    # insulated box on the rack
    yel = mat('f1a90f', 'bright')
    for k in (1, -1):
        rod((-.33, k * .07, .345), (-.60, k * .07, .365), .008, dark, seg=5)
    box(-.62, -.33, -.15, .15, .372, .625, yel, bevel=.014, seg=2)
    box(-.628, -.322, -.158, .158, .585, .60, dark, bevel=.003)
    box(-.626, -.324, -.156, .156, .372, .392, dark, bevel=.003)
    for x in (-.55, -.40):
        box(x - .01, x + .01, -.156, .156, .39, .632, dark, bevel=.002)
    snow(-.60, -.35, -.13, .13, .628, .022, 13, n=(8, 8), ragged=.008)
    # rider
    for k in (1, -1):
        tube([(-.17, k * .055, .375), (-.02, k * .085, .39), (.045, k * .085, .33), (.05, k * .08, .22)], .044, mat('23303a', 'satin'), seg=8)
        box(-.005, .125, k * .08 - .038, k * .08 + .038, .155, .215, boot, bevel=.016, seg=2)
        lathe((.05, k * .08, .205), [(.052, 0), (.055, .014), (.05, .03)], mat('c9b48e'), seg=10)
        tube([(-.13, k * .105, .575), (-.06, k * .165, .52), (.03, k * .175, .505), (.13, k * .155, .505)], .043, coat, seg=8)
        ball((.145, k * .155, .507), .036, glove, seg=8, rows=6)
    lathe((-.17, 0, .36), [(.10, 0), (.125, .03), (.118, .055), (.13, .085), (.122, .11), (.128, .14), (.118, .165), (.115, .195), (.08, .235), (.05, .25)], coat, seg=14, keep=lambda x, s, h: (x + (h - .36) * .22, s, h))
    ball((-.135, 0, .70), .118, coat, seg=14, rows=9, squash=(1, .98, 1.02))                                  # hood
    ball((-.095, 0, .70), .10, mat('ece8df', 'paint'), seg=16, rows=10)                                      # helmet
    ball((-.066, 0, .69), .083, mat('0f1319', 'glass'), seg=14, rows=8, squash=(1, .92, .62))
    box(-.17, .0, -.02, .02, .795, .803, mat('c7231b', 'paint'), bevel=.003)
    tube([(-.0 + .098 * math.cos(q) - .095, 0, .70 + .102 * math.sin(q)) for q in [.55 + 1.3 * i / 7 for i in range(8)]], .014, mat('c7231b', 'paint'), seg=6)


BUILD = {'snowplow': plow, 'treewagon': wagon, 'limo': limo, 'burgers': burgers, 'mailvan': mailvan, 'courier': courier}
