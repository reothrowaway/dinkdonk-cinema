"""Today's street cars remade in the same style: two sedans (any color: kind 'coat'), taxi, police car and the 05 bus with its doors"""
import kit
from kit import *

DARK = '1b1d21'


def car(paint, top='sedan', roof=None, lamps='box'):
    """a 1980s-90s car, 1.75 long; top = sedan or hatch. Returns body and cabin half width."""
    chrome, glass, dark = mat('c2c7ce', 'chrome'), mat('1b2430', 'glass'), mat(DARK)
    r, W, wh = .104, .385, (.545, -.535)
    f = lambda x, h: W - .16 * max(0, h - .21) - .035 * max(0, (abs(x) - .6) / .27) ** 2 - .05 * max(0, .15 - h)
    if top == 'sedan':
        back, cabin = [(-.855, .13), (-.87, .19), (-.862, .275), (-.82, .297), (-.48, .306)], [(-.66, .29), (-.45, .445), (-.39, .462), (.08, .465), (.15, .452), (.42, .30)]
        side = [((-.60, .322), (-.455, .432), (-.355, .436), (-.355, .322)), ((-.325, .322), (-.325, .436), (-.10, .438), (-.10, .322)), ((-.07, .322), (-.07, .438), (.10, .436), (.295, .322))]
        rear = ((-.462, .44), (-.648, .312))
    else:
        back, cabin = [(-.80, .13), (-.82, .19), (-.815, .285), (-.79, .305), (-.48, .31)], [(-.79, .29), (-.70, .42), (-.60, .468), (-.54, .474), (.04, .472), (.11, .458), (.40, .30)]
        side = [((-.72, .325), (-.655, .42), (-.56, .444), (-.37, .446), (-.37, .325)), ((-.34, .325), (-.34, .446), (.07, .444), (.28, .325))]
        rear = ((-.695, .432), (-.782, .322))
    prism(back + [(.34, .308), (.80, .282), (.855, .262), (.872, .20), (.862, .125)] + arches(back[0][0], .862, .10, wh, r)[1:-1], f, paint, bevel=.018, seg=2)
    box(-.76, .8, -.28, .28, .085, .17, mat('111216'))
    g = lambda x, h: W - .022 - .36 * max(0, h - .30)
    prism(cabin, g, roof or paint, bevel=.018, seg=2)
    for q in side:
        pane(q, g, glass)
    a, b = cabin[-2], cabin[-1]
    k = .006
    poly([(a[0] + .018, g(0, a[1]) - .035, a[1] - .008), (a[0] + .018, -g(0, a[1]) + .035, a[1] - .008), (b[0] - .012, -g(0, .32) + .03, .314), (b[0] - .012, g(0, .32) - .03, .314)], glass)
    (p, q), (u, v) = rear
    poly([(p - k, g(0, q) - .04, q), (p - k, -g(0, q) + .04, q), (u - k, -g(0, v) + .035, v), (u - k, g(0, v) - .035, v)], glass)
    for s in (-.13, .13):
        rod((b[0] - .008, s, .322), (b[0] - .07, s - .10, .366), .0032, dark, seg=4)
    doors = (-.34, .085, .36) if top == 'sedan' else (-.355, .34)
    for x in doors:
        pane([(x, .13), (x, .305), (x + .0045, .305), (x + .0045, .13)], f, dark, off=.0025)
    for x in ((-.30, .125) if top == 'sedan' else (-.31,)):
        pane([(x, .262), (x + .05, .262), (x + .05, .272), (x, .272)], f, chrome, off=.007)
    x_back = back[1][0]
    for a, b in ((x_back + .02, wh[1] - 1.24 * r), (wh[1] + 1.24 * r, wh[0] - 1.24 * r), (wh[0] + 1.24 * r, .85)):       # rubbing strip
        pane([(a, .188), (a, .202), (b, .202), (b, .188)], f, dark, off=.004)
    for x, d in ((.868, 1), (x_back, -1)):
        box(*sorted((x - d * .012, x + d * .035)), -W + .03, W - .03, .115, .165, mat('2a2d32', 'satin'), bevel=.014, seg=2)
        box(*sorted((x + d * .03, x + d * .038)), -W + .05, W - .05, .138, .146, chrome, bevel=0)
    grille(.868, .17, .182, .24, 3)
    if lamps == 'box':
        lamp(.866, .27, .212, .062, .028)
    else:
        for s in (.225, .30):
            for k in (1, -1):
                lathe((.866, k * s, .212), [(.036, -.01), (.036, .004), (.031, .006)], chrome, seg=14, axis='x')
                lathe((.870, k * s, .212), [(.030, 0), (.025, .008), (0, .012)], mat('fff0cf', 'head'), seg=14, axis='x')
    pair(.845, .872, .335, .35, .19, .235, mat('ff9a1c', 'amber'), bevel=.004)
    lamp(x_back + .004, .27, .225, .07 if top == 'sedan' else .05, .026, 'tail', 'c81a14')
    pair(x_back - .002, x_back + .012, .335, .352, .20, .25, mat('ff9a1c', 'amber'), bevel=.004)
    box(x_back - .008, x_back, -.09, .09, .195, .235, mat('e4e2d8', 'satin'), bevel=.002)
    mirrors(.27, W - .03, .345, paint, size=(.014, .022, .018))
    for s in (-.14, -.08):
        rod((x_back - .03, s, .10), (x_back + .06, s, .105), .012, chrome, seg=7)
    axle('axle0', wh[0], r, .374)
    axle('axle1', wh[1], r, .374)
    return f, g


def sedan_a():
    begin('sedan_a')
    car(mat('b9bec4', 'coat'))
    snow(-.84, -.60, -.27, .27, .300, .022, 71, n=(9, 12), ragged=.03)                    # on the trunk and one side of the roof only
    snow(-.38, .07, -.255, -.02, .463, .020, 72, n=(14, 6), ragged=.05)


def sedan_b():
    begin('sedan_b')
    car(mat('b9bec4', 'coat'), 'hatch', lamps='round')
    snow(-.60, -.16, -.25, .25, .471, .026, 73, n=(12, 10), ragged=.05)
    snow(.46, .80, -.27, .27, lambda x: .307 - .058 * max(0, x - .34), .018, 74, n=(12, 12), ragged=.05)
    for k in (1, -1):                                                          # roof rails
        rod((-.56, k * .27, .482), (.0, k * .27, .482), .008, mat('2a2d32', 'satin'), seg=6)


def taxi():
    begin('taxi')
    yel, dark = mat('ff9c12', 'paint'), mat('15161a', 'satin')
    f, g = car(yel)
    n = 0
    for a, b in ((-.40, .405), ):                                                # checker band along the doors
        x = a
        while x < b - .01:
            for j in range(2):
                if (n + j) % 2:
                    pane([(x, .212 + j * .018), (x, .230 + j * .018), (x + .0235, .230 + j * .018), (x + .0235, .212 + j * .018)], f, dark, off=.0045)
            n += 1
            x += .0235
    box(-.24, -.08, -.17, .17, .463, .478, dark, bevel=.004)
    prism([(-.235, .476), (-.205, .555), (-.115, .555), (-.085, .476)], .155, mat('ffc23d', 'cabin'), bevel=.010, seg=2)
    sign('TAXI', -.10, .516, .062, mat('17181c'), 1)
    sign('TAXI', -.22, .516, .062, mat('17181c'), -1)
    text('TAXI', -.16, .516, .155, .052, mat('17181c'), off=.003, stretch=1.0)
    snow(-.02, .06, -.22, .22, .464, .012, 75, n=(5, 8), ragged=.02)


def sign(s, x, h, size, m, d, stretch=1.0, tilt=.36, font=None):
    """lettering across the vehicle, read from the front (d = 1) or the back (d = -1)"""
    c = bpy.data.curves.new('t', 'FONT')
    c.body, c.size, c.align_x, c.resolution_u = s, size, 'CENTER', 3
    c.font = bpy.data.fonts.load(font or kit.ARIAL, check_existing=True)
    c.space_character = 1.14 if font else 1
    o = bpy.data.objects.new('t', c)
    kit.COL.objects.link(o)
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o)
    xs, ys = [v.co.x for v in me.vertices], [v.co.y for v in me.vertices]
    me.transform(Matrix.Translation((-(min(xs) + max(xs)) / 2, -(min(ys) + max(ys)) / 2, 0)))
    me.transform(Matrix.Diagonal((stretch, 1, 1, 1)))
    me.transform(Matrix.Rotation(math.pi / 2 - tilt, 4, 'X'))
    me.transform(Matrix.Rotation(math.pi / 2 * d, 4, 'Z'))
    me.transform(Matrix.Translation(V(x + d * .006, 0, h)))
    me.materials.clear()
    kit.add(me, m)


def patrol():
    begin('patrol')
    black, white, dark = mat('14171d', 'paint'), mat('dfe2e6', 'paint'), mat(DARK)
    f, g = car(black)
    for a, b in ((-.335, .085), (.092, .358)):                                    # white doors
        for h0, h1 in ((.135, .16), (.16, .21), (.21, .25), (.25, .303)):                 # (in strips: the door leans in towards the glass)
            pane([(a, h0), (a, h1), (b, h1), (b, h0)], f, white, off=.0055)
    prism([(-.42, .461), (-.40, .4685), (.07, .4715), (.10, .464)], .235, white, bevel=.003, seg=1)
    text('POLICE', .01, .212, f(0, .2), .125, mat('152a5c'), off=.0085, stretch=1.1)
    box(-.21, -.09, -.20, .20, .472, .484, dark, bevel=.003)
    box(-.205, -.095, -.05, .05, .484, .528, mat('c9ced5', 'chrome'), bevel=.006)
    box(-.21, -.09, .055, .20, .484, .535, mat('2a5cff', 'beaconA'), bevel=.014, seg=2)
    box(-.21, -.09, -.20, -.055, .484, .535, mat('ff2a22', 'beaconB'), bevel=.014, seg=2)
    for k in (1, -1):                                                           # push bar
        box(.90, .925, k * .10 - .012, k * .10 + .012, .10, .255, dark, bevel=.005)
    for h in (.165, .235):
        box(.905, .922, -.16, .16, h, h + .018, dark, bevel=.005)
    rod((.33, .33, .325), (.345, .37, .35), .013, mat('c9ced5', 'chrome'), seg=8)


def bus():
    begin('bus')
    teal, cream, dark, chrome = mat('1c6673', 'paint'), mat('dcd6c4', 'paint'), mat(DARK), mat('b9bec6', 'chrome')
    r, x0, x1, w, roof = .128, -1.357, 1.42, .475, .905
    f = lambda x, h: w - .05 * max(0, (h - .78) / .12) ** 2 - .02 * max(0, (abs(x) - 1.2) / .2) ** 2
    wh = (.80, -.80)
    # lower body, window band, roof
    prism([(x0, .14), (x0, .43), (x1, .43), (x1 + .004, .14)] + arches(x0, x1, .13, wh, r)[1:-1], f, teal, bevel=.014)
    prism([(x0, .42), (x0, .47), (x1 - .002, .47), (x1, .42)], lambda x, h: f(x, h) + .001, cream, bevel=.004)
    prism([(x0 + .004, .46), (x0 + .012, .80), (x1 - .035, .80), (x1 - .004, .46)], lambda x, h: f(x, h) - .004, dark, bevel=.010)
    prism([(x0, .785), (x0 + .01, roof - .03), (x0 + .05, roof), (x1 - .10, roof), (x1 - .035, roof - .03), (x1 - .02, .785)], f, cream, bevel=.02, seg=2)
    prism([(x0 - .001, .80), (x0 + .006, .835), (x1 - .032, .835), (x1 - .022, .80)], lambda x, h: f(x, h) + .002, teal, bevel=.002)
    box(x0 + .1, x1 - .1, -.34, .34, .09, .2, mat('111216'))
    # lit windows with people in them. The doors are on the curb side (s < 0), x .88 to 1.21
    lit, low = mat('f2b768', 'cabin'), mat('c07a38', 'cabin')
    who = mat('3d2c26', 'cabin')
    rnd = random.Random(5)
    S = lambda h: f(0, h) - .004
    spans = [(x0 + .05 + i * .262, x0 + .05 + i * .262 + .238) for i in range(9)]
    for k in (1, -1):
        for a, b in spans:
            if k < 0 and b > .86:
                continue
            poly([(a, k * (S(.5) + .002), .50), (b, k * (S(.5) + .002), .50), (b, k * (S(.77) + .002), .77), (a, k * (S(.77) + .002), .77)], lit)
            poly([(a, k * (S(.5) + .0025), .50), (b, k * (S(.5) + .0025), .50), (b, k * (S(.5) + .0025), .555), (a, k * (S(.5) + .0025), .555)], low)
            pane_s = k * (S(.7) + .003)
            poly([(a, pane_s, .705), (b, pane_s, .705), (b, pane_s, .712), (a, pane_s, .712)], dark)            # sliding vent bar
            for _ in range(rnd.choice((0, 1, 1, 2))):
                c = rnd.uniform(a + .05, b - .05)
                h = rnd.uniform(.60, .64)
                q = k * (S(.6) + .003)
                poly([(c + .034 * math.cos(t), q, h + .042 * math.sin(t)) for t in [2 * math.pi * i / 10 for i in range(10)]], who)
                poly([(c - .062, q, .50), (c + .062, q, .50), (c + .052, q, .56), (c + .02, q, h - .03), (c - .02, q, h - .03), (c - .052, q, .56)], who)
        a, b = 1.03, x1 - .055                                                   # driver's window
        if k > 0:
            poly([(a, S(.5) + .002, .49), (b, S(.5) + .002, .49), (b - .02, S(.77) + .002, .77), (a, S(.77) + .002, .77)], mat('1b2430', 'glass'))
    X = x1 - .004
    for s0, s1 in ((-.40, -.012), (.012, .40)):                                    # windscreen
        poly([(X + .006, s0, .485), (X + .006, s1, .485), (X - .022, s1 * .98, .755), (X - .022, s0 * .98, .755)], mat('1b2430', 'glass'))
    for s in (-.2, .2):
        rod((X + .012, s, .49), (X - .002, s - .13, .60), .0045, dark, seg=4)
    box(X - .03, X + .004, -.40, .40, .762, .872, dark, bevel=.006)                  # destination, front and side
    sign('05 DINK DONK', X - .001, .818, .098, mat('ffab3d', 'warm'), 1, tilt=0, stretch=.80, font=kit.IMPACT)
    box(.30, 1.02, S(.8) - .01, S(.8) + .010, .782, .872, dark, bevel=.004)
    text('05 DINK DONK', .66, .827, S(.8) + .006, .098, mat('ffab3d', 'warm'), font=IMPACT, off=.007, stretch=1.0)
    box(x0 - .004, x0 + .02, -.36, .36, .50, .77, mat('1b2430', 'glass'), bevel=.006)      # back window, number
    sign('05', x0 + .0, .845, .07, mat('ffab3d', 'warm'), -1, tilt=0)
    text('d.gg TRANSIT', -.12, .325, f(0, .3), .135, mat('efe9d6', 'lit'), off=.004, stretch=1.02)
    for h, m in ((.232, cream), (.247, mat('d8402a', 'satin'))):
        for a, b in ((x0 + .02, -.80 - 1.22 * r), (-.80 + 1.22 * r, .80 - 1.22 * r), (.80 + 1.22 * r, x1 - .02)):
            pane([(a, h), (a, h + .011), (b, h + .011), (b, h)], f, m, off=.003)
    grille(x1 + .001, .20, .255, .33, 3)
    lamp(x1, .345, .29, .05, .036)
    pair(x1 - .002, x1 + .012, .415, .445, .27, .31, mat('ff9a1c', 'amber'), bevel=.004)
    lamp(x0, .39, .30, .03, .06, 'tail', 'c81a14')
    pair(x0 - .010, x0 + .004, .30, .345, .27, .33, mat('ff9a1c', 'amber'), bevel=.004)
    for x, d in ((x1, 1), (x0, -1)):
        box(*sorted((x - d * .01, x + d * .035)), -w + .015, w - .015, .13, .20, mat('2a2d32', 'satin'), bevel=.014, seg=2)
    for k in (1, -1):                                                           # arm mirrors
        tube([(x1 - .03, k * .42, .80), (x1 + .05, k * .47, .79), (x1 + .055, k * .485, .73)], .007, dark, seg=5)
        box(x1 + .03, x1 + .06, k * .487 - .024, k * .487 + .024, .60, .73, dark, bevel=.008)
    box(-.95, -.35, -.26, .26, roof - .004, roof + .055, mat('b9b5a8', 'satin'), bevel=.016, seg=2)            # roof unit and hatches
    for i in range(6):
        box(-.90 + i * .085, -.87 + i * .085, -.20, .20, roof + .054, roof + .061, mat('55585c', 'satin'), bevel=0)
    for x in (.05, .72):
        box(x, x + .20, -.13, .13, roof - .004, roof + .022, mat('b9b5a8', 'satin'), bevel=.008)
    snow(x0 + .06, -.99, -.38, .38, roof - .002, .026, 81, n=(12, 12))
    snow(-.31, .02, -.38, .38, roof - .002, .028, 83, n=(12, 12), ragged=.03)
    snow(.28, .69, -.38, .38, roof - .002, .026, 85, n=(12, 12), ragged=.03)
    snow(.95, 1.29, -.37, .37, roof - .002, .024, 87, n=(12, 12), ragged=.03)
    axle('axle0', .80, r, .455, cap='c9ccd2')
    axle('axle1', -.80, r, .455, cap='c9ccd2', tw=.12)
    # doorway: two leaves that fold out, hinged at x 1.21 and x .88
    D = -(f(0, .5) + .003)
    poly([(.88, D, .17), (1.21, D, .17), (1.21, D, .775), (.88, D, .775)], mat('8a5426', 'cabin'))
    for name, a, b in (('doorF', 1.21, 1.045), ('doorR', .88, 1.045)):
        part(name)
        lo, hi = sorted((a, b))
        box(lo + .002, hi - .002, D - .014, D - .004, .165, .78, teal, bevel=.003)
        for h0, h1 in ((.21, .44), (.48, .755)):
            poly([(lo + .025, D - .0155, h0), (hi - .025, D - .0155, h0), (hi - .025, D - .0155, h1), (lo + .025, D - .0155, h1)], mat('1b2430', 'glass'))
    part('body')


BUILD = {'sedan_a': sedan_a, 'sedan_b': sedan_b, 'taxi': taxi, 'patrol': patrol, 'bus': bus}
