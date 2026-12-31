"""Station "stairs": the way down from the booth to the auditorium (STAIRS.md has the coordinates; owner, 31 Dec 2026: "a small secret door
or something ... some stairs that go down inside the room"). A well in the floor under the poster, steel pan stairs between two channels, a
hole somebody once cut through the side wall under a steel beam, a concrete landing behind it with a caged lamp, and the door: a plain gray
leaf from here, the hall's own slatted panelling from there. Modelled in page metres, P(x, z, y). Atlas 'stairs', the leaf 'stairsc'."""
import bpy, bmesh, math, random
from mathutils import Matrix, Vector
import parts as p
from parts import P, C, box, rod, tube, lathe, from_bm, add, place, paint, metal, plain, glow
from parts90 import Kit90
import st_cues, st_dressing
from st_cues import moved, T, S_, RX, RY, RZ, UP, H, circle, plate, quads, rect, torn, cord, sheet, typed, HAND, TYPE
from st_dressing import letters, poly, rects, rr, put, BLACK
from room90 import sheet as skin, prism
import kit

F, LOW = 4.2, 2.177                                                      # the booth's floor, the landing and the hall's back platform
X0, XW, XP, XE, Z0, Z1 = 12.75, 14.40, 14.75, 15.85, 15.12, 15.98        # well, wall, passage, its end; sides
RUN, RISE, N = .222, (F - LOW) / 10, 9
CEIL = 4.75
DX0, DX1, DTOP = 14.86, 15.76, 4.10                                      # the door
HINGE = (15.76, LOW, 14.96)
LAMP = (XE - .092, 15.55, 4.335)
SLOPE = math.atan2(RISE, RUN)
tread = lambda i: F - RISE * (i + 1)
nose = lambda x: F - RISE * (x - X0) / RUN                               # height of the line over the nosings
FACES = {'n': lambda x, y, h: P(x, Z0 + h, y), 's': lambda x, y, h: P(x, Z1 - h, y), 'e': lambda z, y, h: P(XE - h, z, y)}      # walls: along, up, out of the wall


def on(side, a, y, h=0):
    """A frame on a wall: x to the right as the viewer sees it, y up, z out of the wall."""
    if side == 'n': return Matrix.Translation(P(a, Z0 + h, y)) @ UP
    if side == 's': return Matrix.Translation(P(a, Z1 - h, y)) @ RZ(math.pi) @ UP
    if side == 'e': return Matrix.Translation(P(XE - h, a, y)) @ RZ(-H) @ UP
    return Matrix.Translation(P(h, a, y)) @ RZ(-H) @ UP                  # 'w': the booth's right wall, h = page x


# ---------------------------------------------------------------- materials
def _pos(nt):
    s = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(nt.nodes.new('ShaderNodeNewGeometry').outputs['Position'], s.inputs[0]); return s.outputs


def concrete(name, k=1.0, tint=(1, 1, 1)):
    """Board-formed concrete, never painted: cloudy, pinholes, rust and water runs, black shoulders where people brush along."""
    m, nt, b = p._nodes(name); x, y, z = _pos(nt); c = tuple(v * k * t for v, t in zip((.150, .145, .135), tint)); M_ = lambda *q: p._math(nt, *q)
    cloud, fine, pin = p._noise(nt, 2.3, 6), p._noise(nt, 26, 6), p._noise(nt, 120, 3, rough=.7)
    col = p._mix(nt, p._range(nt, cloud, .34, .68), tuple(v * .62 for v in c), tuple(min(1, v * 1.25) for v in c)); col = p._mix(nt, p._range(nt, fine, .52, .74, 0, .45), col, tuple(v * .52 for v in c))
    mp = nt.nodes.new('ShaderNodeMapping'); nt.links.new(nt.nodes.new('ShaderNodeNewGeometry').outputs['Position'], mp.inputs[0]); mp.inputs['Scale'].default_value = (4, 4, 75); grain = p._noise(nt, 1, 4, mp.outputs[0])
    col = p._mix(nt, p._range(nt, grain, .56, .68, 0, .35), col, tuple(v * .5 for v in c))
    m2 = nt.nodes.new('ShaderNodeMapping'); nt.links.new(nt.nodes.new('ShaderNodeNewGeometry').outputs['Position'], m2.inputs[0]); m2.inputs['Scale'].default_value = (13, 13, .8); run = p._noise(nt, 1, 4, m2.outputs[0])
    col = p._mix(nt, M_('MULTIPLY', p._range(nt, run, .60, .72), p._range(nt, cloud, .40, .60, .1, .6)), col, (.050, .040, .030))
    col = p._mix(nt, p._range(nt, pin, .665, .70, 0, .85), col, (.020, .019, .017))
    # where shoulders and hands go: a dull dark band along the stairs
    h = M_('SUBTRACT', z, M_('MAXIMUM', LOW, M_('SUBTRACT', F, M_('MULTIPLY', M_('SUBTRACT', x, X0), RISE / RUN))))
    hand = M_('MULTIPLY', M_('MULTIPLY', p._range(nt, h, .70, .95), p._range(nt, h, 1.15, 1.45, 1, 0)), p._range(nt, fine, .40, .62)); col = p._mix(nt, M_('MULTIPLY', hand, .40), col, (.045, .038, .030))
    foot = M_('MULTIPLY', p._range(nt, h, .05, .32, 1, 0), p._range(nt, fine, .34, .60, .35, 1)); col = p._mix(nt, M_('MULTIPLY', foot, .75), col, (.018, .017, .016))
    nt.links.new(col, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .9; b.inputs['Specular IOR Level'].default_value = .12; p._bump(nt, b, M_('ADD', grain, M_('MULTIPLY', pin, .7)), .45, .0024); return m


def wellpaint(name, color):
    """The room's block paint, going down into the well; it stops where the painter's arm did: ragged, with runs."""
    m, nt, b = p._nodes(name); x, y, z = _pos(nt); M_ = lambda *q: p._math(nt, *q); pits, blot, fine = p._noise(nt, 95, 4, rough=.7), p._noise(nt, 1.5, 4), p._noise(nt, 9, 6)
    col = p._mix(nt, p._range(nt, blot, .32, .70, 0, .55), color, tuple(c * .66 for c in color)); col = p._mix(nt, p._range(nt, fine, .56, .74, 0, .35), col, tuple(min(1, c * 1.5 + .006) for c in color)); col = p._mix(nt, p._range(nt, pits, .63, .74, 0, .55), col, tuple(c * .3 for c in color))
    mp = nt.nodes.new('ShaderNodeMapping'); nt.links.new(nt.nodes.new('ShaderNodeNewGeometry').outputs['Position'], mp.inputs[0]); mp.inputs['Scale'].default_value = (22, 22, 2.2); runs = p._noise(nt, 1, 3, mp.outputs[0])
    raw = p._mix(nt, p._range(nt, p._noise(nt, 5, 6), .35, .68), (.085, .083, .078), (.165, .160, .148)); raw = p._mix(nt, p._range(nt, pits, .55, .72, 0, .8), raw, (.040, .038, .035))
    edge = M_('ADD', z, M_('ADD', M_('MULTIPLY', M_('SUBTRACT', runs, .5), .34), M_('MULTIPLY', M_('SUBTRACT', p._noise(nt, 34, 5), .5), .07))); on_ = p._range(nt, edge, F - .418, F - .408)
    chip = p._range(nt, p._noise(nt, 15, 7, None, .6), .655, .675); on_ = M_('MULTIPLY', on_, M_('SUBTRACT', 1, chip))
    col = p._mix(nt, on_, raw, col); h = M_('SUBTRACT', z, M_('SUBTRACT', F, M_('MULTIPLY', M_('SUBTRACT', x, X0), RISE / RUN))); col = p._mix(nt, M_('MULTIPLY', p._range(nt, h, .04, .30, .8, 0), p._range(nt, fine, .34, .6, .4, 1)), col, (.014, .014, .014))
    scuff = nt.nodes.new('ShaderNodeMapping'); nt.links.new(nt.nodes.new('ShaderNodeNewGeometry').outputs['Position'], scuff.inputs[0]); scuff.inputs['Rotation'].default_value = (0, SLOPE, 0); scuff.inputs['Scale'].default_value = (3, 3, 50); col = p._mix(nt, M_('MULTIPLY', p._range(nt, p._noise(nt, 1, 4, scuff.outputs[0]), .60, .68), .6), col, (.010, .010, .011))
    nt.links.new(col, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .55; b.inputs['Specular IOR Level'].default_value = .05; p._bump(nt, b, M_('ADD', pits, M_('MULTIPLY', on_, .3)), .55, .0022); return m


def checker(name, base, worn):
    """Steel checker plate: little lozenges in two directions, bright where feet go."""
    m, nt, b = p._nodes(name); x, y, z = _pos(nt); M_ = lambda *q: p._math(nt, *q); s = .0245
    u, v = M_('DIVIDE', M_('ADD', x, y), s * 1.41421), M_('DIVIDE', M_('SUBTRACT', x, y), s * 1.41421)
    fu, fv = (M_('SUBTRACT', M_('FRACT', q), .5) for q in (u, v)); odd = M_('GREATER_THAN', M_('FRACT', M_('MULTIPLY', M_('ADD', M_('FLOOR', u), M_('FLOOR', v)), .5)), .25)
    a = M_('ADD', M_('MULTIPLY', fu, odd), M_('MULTIPLY', fv, M_('SUBTRACT', 1, odd))); c = M_('ADD', M_('MULTIPLY', fv, odd), M_('MULTIPLY', fu, M_('SUBTRACT', 1, odd)))
    d = M_('ADD', M_('MULTIPLY', M_('MULTIPLY', a, a), 5.2), M_('MULTIPLY', M_('MULTIPLY', c, c), 62)); lug = p._range(nt, d, .55, 1.05, 1, 0)
    n = p._noise(nt, 7, 6); path = M_('MULTIPLY', p._range(nt, M_('ABSOLUTE', M_('ADD', y, (Z0 + Z1) / 2)), .12, .36, 1, 0), p._range(nt, n, .30, .62, .45, 1))
    col = p._mix(nt, p._range(nt, p._noise(nt, 14, 6), .40, .72, 0, .6), base, tuple(k * .45 for k in base)); col = p._mix(nt, M_('MULTIPLY', path, .35), col, tuple(k * 1.8 for k in base))
    shine = M_('MULTIPLY', lug, M_('MAXIMUM', path, p._range(nt, p._noise(nt, 22, 4), .56, .66, 0, .7))); col = p._mix(nt, shine, col, worn)
    ring = p._range(nt, M_('ABSOLUTE', M_('SUBTRACT', d, 1.35)), .10, .45, .7, 0); col = p._mix(nt, ring, col, (.010, .009, .008)); col = p._mix(nt, p._range(nt, p._noise(nt, 60, 5), .62, .70, 0, .55), col, (.045, .022, .011))
    nt.links.new(col, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .5; nt.links.new(M_('MULTIPLY', shine, .6), b.inputs['Metallic']); p._bump(nt, b, lug, .9, .0022); return m


def nosing(name, color, bare):
    """Yellow paint on ribbed aluminium, walked off in the middle."""
    m, nt, b = p._nodes(name); x, y, z = _pos(nt); M_ = lambda *q: p._math(nt, *q); n, f = p._noise(nt, 9, 6), p._noise(nt, 60, 5)
    path = p._range(nt, M_('ADD', M_('ABSOLUTE', M_('ADD', y, (Z0 + Z1) / 2)), M_('MULTIPLY', M_('SUBTRACT', n, .5), .30)), .17, .27, 1, 0); gone = M_('MAXIMUM', M_('MULTIPLY', path, p._range(nt, f, .30, .46, .5, 1)), p._range(nt, f, .60, .66))
    col = p._mix(nt, p._range(nt, n, .4, .7, 0, .5), color, tuple(k * .55 for k in color)); col = p._mix(nt, gone, col, bare); col = p._mix(nt, p._range(nt, p._noise(nt, 30, 5), .54, .70, 0, .6), col, (.020, .018, .015))
    nt.links.new(col, b.inputs['Base Color']); nt.links.new(M_('MULTIPLY', gone, .7), b.inputs['Metallic']); b.inputs['Roughness'].default_value = .45; return m


def fingers(m, at=(DX0 + .060, 3.36), r=(.085, .21)):
    """A copy of one of the hall's materials with the spot where fingers find the secret door: paler, a little greasy."""
    m = m.copy(); m.name += ' (door)'; nt = m.node_tree; b = nt.nodes['Principled BSDF']; x, y, z = _pos(nt); M_ = lambda *q: p._math(nt, *q)
    dx, dz = M_('DIVIDE', M_('SUBTRACT', x, at[0]), r[0]), M_('DIVIDE', M_('SUBTRACT', z, at[1]), r[1]); c = b.inputs['Base Color'].links[0].from_socket; goal = [l.to_socket for l in c.links]
    d = M_('ADD', M_('SQRT', M_('ADD', M_('MULTIPLY', dx, dx), M_('MULTIPLY', dz, dz))), M_('MULTIPLY', M_('SUBTRACT', p._noise(nt, 19, 5), .5), .9)); o = p._mix(nt, p._range(nt, d, .25, 1.0, .50, 0), c, (.30, .155, .115))
    for s in goal: nt.links.new(o, s)
    return m


def materials(M):
    G = st_dressing.materials(M); blue = (.043, .055, .084)
    G['raw'] = [concrete('raw concrete'), concrete('raw concrete dark', .84, (1, .99, .96)), concrete('raw concrete pale', 1.16, (1, 1, 1.02))]; G['slab'] = concrete('slab concrete', .40)
    G['wellpaint'] = [wellpaint(f'well paint {i}', tuple(c * k for c in blue)) for i, k in enumerate((1, .88, 1.12))]
    G['brick'] = [plain('packing brick', (.105, .040, .026), .85, vary=.4), plain('packing brick burnt', (.060, .030, .024), .85, vary=.4)]; G['mortar'] = plain('mortar', (.150, .142, .125), .95, vary=.35)
    G['plate'] = checker('checker plate', (.062, .065, .067), (.40, .39, .36)); G['nose'] = nosing('stair nosing', (.50, .285, .012), (.36, .35, .33))
    G['channel'] = paint('stair channel', (.060, .066, .070), .48, crinkle=.2, wear=.8, radius=.006, dirt=.55, grime=1, metal=(.30, .25, .20)); G['riser'] = paint('stair riser', (.070, .075, .078), .52, wear=.7, dirt=.6, grime=1, metal=(.26, .22, .18))
    G['railing'] = paint('railing enamel', (.225, .235, .230), .40, wear=.8, radius=.004, dirt=.35, grime=.6, metal=(.09, .08, .07), chip=.04)
    G['grip'] = paint('handrail paint', (.44, .255, .014), .38, wear=1, radius=.02, dirt=.45, grime=.5, metal=(.30, .28, .25), chip=.05)
    G['beam'] = paint('beam red lead', (.115, .030, .018), .55, crinkle=.25, wear=.7, radius=.006, dirt=.6, grime=1, metal=(.16, .10, .07)); G['hazy'] = paint('hazard yellow', (.56, .33, .012), .45, wear=.7, radius=.003, dirt=.4, grime=.6, metal=(.10, .06, .04)); G['hazk'] = plain('hazard black', (.012, .012, .012), .5, vary=.3)
    G['cond'] = metal('stair conduit', (.46, .47, .48), .40, (.24, .24, .24)); G['lampcast'] = paint('bulkhead casting', (.120, .128, .130), .45, crinkle=.3, wear=.8, dirt=.4, grime=.5); G['lampglass'] = glow('bulkhead glass', (1, .70, .36), 5.2)
    G['ext'] = paint('extinguisher red', (.42, .014, .010), .28, wear=.4, radius=.004, dirt=.2, coat=.4); G['mat'] = plain('rubber mat', (.017, .017, .018), .75, vary=.35); G['chalk'] = plain('chalk', (.40, .40, .38), .9, vary=.3); G['stencil'] = plain('stencil white', (.36, .36, .34), .8, vary=.45); G['felt'] = plain('felt marker on wall', (.012, .012, .014), .8, vary=.3); G['felt2'] = plain('red marker on wall', (.24, .016, .012), .8, vary=.3)
    G['leaf'] = paint('door leaf gray', (.150, .160, .165), .46, wear=.6, radius=.005, dirt=.35, grime=.7, metal=(.075, .070, .060)); G['jamb'] = paint('door frame gray', (.085, .092, .096), .46, wear=.8, radius=.006, dirt=.45, grime=.8); G['push'] = metal('push plate', (.60, .57, .50), .30, (.42, .40, .35), .06, .12)
    G['board'] = plain('clip board brown', (.120, .062, .028), .6, vary=.25); G['enamel'] = plain('enamel sign', (.60, .59, .53), .22, coat=.6, vary=.08); G['enamelblue'] = plain('enamel sign blue', (.014, .035, .130), .24, coat=.5, vary=.1)
    import st_hall; h = st_hall.mats(); G['slat'], G['groove'], G['hdado'], G['hline'], G['hbase'] = h['slat'], h['groove'], fingers(h['dado']), h['line'], h['base']      # the secret door wears the hall's own cloth
    return G


# ---------------------------------------------------------------- walls of the well and the passage
def slabs(name, at, look, rng, mats, hole=None, rise=.148, seed=1):
    """Concrete as the boards left it: rows of planks a hair in and out, along a0..a1, y0..y1 (without the hole)."""
    from room90 import cut
    r = random.Random(seed); a0, a1, y0, y1 = rng; far = []; y = y0
    while y < y1 - 1e-4:
        t = min(y1, y + rise); t = y1 if y1 - t < .04 else t; a = a0
        while a < a1 - 1e-4:
            e = min(a1, a + r.uniform(.75, 1.7)); e = a1 if a1 - e < .3 else e; o = r.uniform(0, .0042); i = r.choice((0, 0, 1, 2)); q_ = cut((a, e, y, t), hole) if hole else [(a, e, y, t)]
            for u, v, g, h in q_:
                j = .0016; A = [at(u, g, -.004), at(v, g, -.004), at(v, h, -.004), at(u, h, -.004)]; B = [at(u + j, g + j, o), at(v - j, g + j, o), at(v - j, h - j, o), at(u + j, h - j, o)]
                far.append((B, i)); far.extend(([A[k], A[(k + 1) % 4], B[(k + 1) % 4], B[k]], i) for k in range(4))
            a = e
        y = t
    return skin(name, far, mats, look)


def blocks(at, look, a0, a1, mats, seed):
    """The room's block bond carried on below the floor, three courses."""
    r = random.Random(seed); q = []; j, dep = .0065, .0045
    for row in range(3):
        g, h = F - .2 * (row + 1), F - .2 * row; a = 12.4 - (.2 if row % 2 == 0 else 0)
        while a < a1:
            u, v = max(a, a0), min(a + .4, a1); a += .4
            if v - u < .02: continue
            i = r.choice((0, 0, 0, 1, 2)); o = r.uniform(-.0006, .001); A = [at(u, g, -dep), at(v, g, -dep), at(v, h, -dep), at(u, h, -dep)]; B = [at(u + j, g + j, o), at(v - j, g + j, o), at(v - j, h - j, o), at(u + j, h - j, o)]
            q.append((B, i)); q.extend(([A[k], A[(k + 1) % 4], B[(k + 1) % 4], B[k]], i) for k in range(4))
    return skin('well blocks', q, mats, look)


def walls(G):
    y = F - .6
    for s, look, seed in (('n', (0, -1, 0), 3), ('s', (0, 1, 0), 8)):
        at = FACES[s]; blocks(at, look, X0, XW, G['wellpaint'], seed); slabs('well concrete', at, look, (X0, XW, LOW, y), G['raw'], seed=seed)
        slabs('passage wall', at, look, (XW, XE, LOW, CEIL), G['raw'], (DX0 - .03, DX1 + .03, LOW - 1, DTOP + .03) if s == 'n' else None, seed=seed + 1)
    slabs('passage end', FACES['e'], (-1, 0, 0), (Z0, Z1, LOW, CEIL), G['raw'], seed=21); slabs('passage ceiling', lambda a, z, h: P(a, z, CEIL - h), (0, 0, -1), (XW, XE, Z0, Z1), G['raw'], rise=.172, seed=4)
    # tie holes of the formwork, with a rust run under some
    for s, a, h in (('n', 13.95, 3.36), ('n', 14.62, 4.42), ('s', 14.62, 4.42), ('s', 15.22, 4.42), ('s', 15.70, 4.42), ('s', 13.90, 3.36), ('n', 14.62, 3.42), ('e', 15.34, 2.72), ('e', 15.34, 3.52)):
        m = on(s, a, h, .0044); place(lathe('tie hole', 0, 0, [(.0165, 0), (.0135, .0006), (.0125, .0003), (0, .0003)], G['hazk'], 14), m); place(st_cues.ring_('tie hole rim', .0145, .0185, 0, .0012, G['raw'][1], 14), m)
    # landing: painted slab, a coir-and-rubber mat, the step's shadow line
    skin('landing', [([P(a, b, LOW), P(c, b, LOW), P(c, d, LOW), P(a, d, LOW)], 0) for a, c in ((XP - .02, 15.30), (15.30, XE)) for b, d in ((Z0, 15.55), (15.55, Z1))], [G['slab']], (0, 0, 1))
    with moved(Matrix.Translation(P(15.31, 15.445, LOW)) @ RZ(.02)):
        plate('mat', [rr(.78, .46, .012, 2)], .009, G['mat'], .002)
        for i in range(17): box('mat rib', -.375, .375, -.212 + i * .0265 - .0052, -.212 + i * .0265 + .0052, .0088, .0125, G['mat'], bevel=0)


def opening(G):
    """What holds the wall up: a red-lead beam packed with brick, its lower edge in hazard stripes, an angle on the raw corner."""
    x, z0, z1 = XW, Z0 - .018, Z1; b, y0, y1 = G['beam'], CEIL + .006, 5.072
    box('beam web', x + .030, x + .040, z0, z1, y0 + .012, y1 - .012, b, bevel=0)
    for a, c in ((y0, y0 + .014), (y1 - .014, y1)): box('beam flange', x - .016, x + .090, z0, z1, a, c, b, bevel=.0025, seg=1)
    for z in (15.36, 15.76): box('beam stiffener', x - .010, x + .031, z - .005, z + .005, y0 + .013, y1 - .013, b, bevel=.001, seg=1)
    for z in (15.18, 15.30, 15.82, 15.93):
        for y in (4.90, 5.00): place(rod('beam bolt', (0, 0, 0), (0, 0, .011), .0125, b, 6), on('w', z, y, x + .0302))
    q = []; m = []; h = (y1, F + 1.002); a = z0                           # packing: mortar, then odd bricks on edge
    skin('packing mortar', [([P(x + .012, z0, h[0]), P(x + .012, z1, h[0]), P(x + .012, z1, h[1]), P(x + .012, z0, h[1])], 0)], [G['mortar']], (-1, 0, 0)); r = random.Random(12)
    while a < z1 - .03:
        w = r.choice((.105, .108, .215)); w = min(w, z1 - a - .004); o = r.uniform(-.004, .006); box('packing brick', x + o, x + .03, a + .006, a + w - .006, h[0] + .010 + r.uniform(0, .005), h[1] - .012 - r.uniform(0, .008), G['brick'][r.random() < .35], bevel=.003, seg=1); a += w
    # stripes: a painted board screwed to the beam's lower half
    bz0, bz1, by0, by1 = Z0 + .004, Z1 - .004, CEIL - .004, CEIL + .088; box('hazard board', x - .024, x - .016, bz0, bz1, by0, by1, G['hazy'], bevel=.0015, seg=1); hh = by1 - by0 - .003; w = .056; n = int((bz1 - bz0) / (2 * w)) + 2
    with moved(on('w', bz0, by0 + .0015, x - .0244)):
        L = bz1 - bz0
        for i in range(-1, n):
            pts = [(i * 2 * w, 0), (i * 2 * w + w, 0), (i * 2 * w + w + hh, hh), (i * 2 * w + hh, hh)]; bm = bmesh.new(); f = bm.faces.new([bm.verts.new((a_, b_, 0)) for a_, b_ in pts])
            for co, no in (((.002, 0, 0), (-1, 0, 0)), ((L - .002, 0, 0), (1, 0, 0))): bmesh.ops.bisect_plane(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces), plane_co=co, plane_no=no, clear_outer=True)
            if bm.faces: me = bpy.data.meshes.new('stripe'); bm.to_mesh(me); add('hazard stripe', me, G['hazk'])
            bm.free()
    for z in (Z0 + .05, 15.55, Z1 - .05): place(lathe('board screw', 0, 0, [(.0062, 0), (.0056, .0020), (0, .0030)], G['steel'], 8), on('w', z, CEIL + .068, x - .0246))
    with moved(on('w', 15.55, 4.945, x + .0296)): put(letters('MIND YOUR HEAD', .30, .040, G['stencil'], TYPE), 0, 0, .0004)
    # the raw corner of the wall on the rack's side; the slot in the other corner is the room's front wall
    box('corner angle', XW - .006, XW + .001, Z1 - .001, Z1 + .044, F + .001, F + 1.0, G['railing'], bevel=.001, seg=1); box('corner angle', XW - .006, XW + .044, Z1 - .0065, Z1 + .0005, F + .001, CEIL, G['railing'], bevel=.001, seg=1)
    for y in (4.30, 4.62, 5.05): place(lathe('angle bolt', 0, 0, [(.0090, 0), (.0082, .0032), (0, .0046)], G['steel'], 8), on('w', Z1 + .024, y, XW - .0061))
    # the front wall's end, 2 cm deep, from the floor to the beam; the beam's bearing
    box('beam bearing', XW - .001, XW + .10, Z0 - .060, Z0 - .0165, F - .02, F + 1.002, G['raw'][1], bevel=0)
    box('corner angle', XW - .006, XW + .030, Z0 - .021, Z0 + .0055, F + .001, CEIL, G['railing'], bevel=.001, seg=1); box('floor edge', X0, XW, Z0 - .021, Z0 + .002, F - .006, F + .004, G['railing'], bevel=.0008, seg=1); box('floor edge', X0, XW, Z0 - .002, Z0 + .005, F - .052, F + .004, G['railing'], bevel=.0008, seg=1)
    box('floor edge', X0 - .05, XW - .006, Z1 - .001, Z1 + .042, F - .004, F + .0045, G['railing'], bevel=.0012, seg=1); box('floor edge', X0, XW, Z1 - .0065, Z1 + .001, F - .056, F + .0045, G['railing'], bevel=.0008, seg=1)
    for x_ in (13.72, 14.02, 14.32): lathe('edge screw', x_, Z1 + .022, [(.0065, F + .0044), (.0058, F + .0062), (0, F + .0068)], G['steel'], 8)


# ---------------------------------------------------------------- the stairs
def steps(G):
    a, b = Z0 + .016, Z1 - .016
    lip = [(-.056, .0), (-.056, .0034)] + [q for i in range(5) for q in ((-.050 + i * .0092, .0034), (-.0485 + i * .0092, .0056), (-.0440 + i * .0092, .0056), (-.0425 + i * .0092, .0034))] + [(-.0025, .0040), (.0, .0020), (.0, -.030), (-.0040, -.030), (-.0040, .0)]
    def bar(x, y, z0=a, z1=b):                                            # ribbed nosing, its outer face at x, lying on y
        bm = bmesh.new(); R = [[bm.verts.new(P(x + u, z, y + v)) for u, v in lip] for z in (z0, z1)]; bm.faces.new(R[0]); bm.faces.new(R[1]); n = len(lip)
        for i in range(n): j = (i + 1) % n; bm.faces.new((R[0][i], R[0][j], R[1][j], R[1][i]))
        from_bm('nosing', bm, G['nose'], bevel=0)
        for z in (z0 + .06, (z0 + z1) / 2, z1 - .06): lathe('nosing screw', x - .0465, z, [(.0044, y + .0052), (.0040, y + .0064), (0, y + .0066)], G['steel'], 7)
    bar(X0 + .012, F, Z0 + .004, Z1 - .006); box('floor plate', X0 - .062, X0 - .040, Z0, Z1 + .04, F - .003, F + .0030, G['railing'], bevel=.001, seg=1)
    for i in range(N + 1):                                                # risers, and treads all but the landing
        x = X0 + RUN * i; y, up = F - RISE * (i + 1), F - RISE * i; box('riser', x - .006, x - .002, a, b, y - .001, up - .001, G['riser'], bevel=0)
        if i == N: break
        e = x + RUN; skin('tread', [([P(x - .003, a, y), P(e - .040, a, y), P(e - .040, b, y), P(x - .003, b, y)], 0)], [G['plate']], (0, 0, 1)); bar(e + .012, y)
        for z, s in ((a, 1), (b, -1)): box('tread angle', x + .03, e - .05, min(z, z + s * .004), max(z, z + s * .004), y + .001, y + .026, G['channel'], bevel=0)      # weld angles against the channels
    # channels: a web, an upper and a lower flange, closed at the floor
    top = .072; xa, xb = X0 + .002, XP + .045
    for s, z in ((1, Z0), (-1, Z1)):
        q = [(xa, F - .060), (xa, F - .008), (X0 + (top + .008) * RUN / RISE, F - .008), (xb, nose(xb) + top), (xb, LOW + .001), (XP - .20, LOW + .001), (xa, F - .5)]
        bm = bmesh.new(); A, B = ([bm.verts.new(P(u, z + s * d, v)) for u, v in q] for d in (.0004, .0065)); bm.faces.new(A); bm.faces.new(B); n = len(q)
        for i in range(n): j = (i + 1) % n; bm.faces.new((A[i], A[j], B[j], B[i]))
        from_bm('channel', bm, G['channel'], bevel=.0008, seg=1)
        u0, u1 = q[2][0], xb; bm = bmesh.new(); f = [(u0, F - .008), (u1, nose(u1) + top), (u1, nose(u1) + top - .010), (u0 - .012, F - .008)]                                  # the upper flange, worn by shoes
        A, B = ([bm.verts.new(P(u, z + s * d, v)) for u, v in f] for d in (.001, .0155)); bm.faces.new(A); bm.faces.new(B)
        for i in range(4): j = (i + 1) % 4; bm.faces.new((A[i], A[j], B[j], B[i]))
        from_bm('channel flange', bm, G['channel'], bevel=.0015, seg=1)
        for i in range(5): u = X0 + .27 + i * .40; place(rod('channel bolt', (0, 0, 0), (0, 0, .009), .0105, G['steel'], 6), on('n' if s > 0 else 's', u, nose(u) + .046, .0066))


def railing(G):
    """Guard along the open side, closed toward the racks; a handrail down the wall, both of welded pipe."""
    r, g = G['railing'], G['grip']; z = Z1 + .020; xa, xb, yt = 12.785, 13.585, F + .985; R = .0165
    tube('guard', [(xa, z, F + .004), (xa, z, yt), (xb, z, yt), (xb, z, F + .004)], R, r, seg=10, res=6)
    for y in (F + .360, F + .680): rod('guard bar', (xa, z, y), (xb, z, y), .0125, r, 12)
    for x in (xa, xb):
        box('post foot', x - .040, x + .040, z - .026, z + .036, F + .0044, F + .0110, r, bevel=.0015, seg=1); lathe('weld', x, z, [(R + .007, F + .0108), (R + .002, F + .016), (R - .001, F + .018)], r, 14)
        for u in (-.029, .029): lathe('foot bolt', x + u, z + .026, [(.0075, F + .0109), (.0075, F + .0165), (.0040, F + .0185), (0, F + .0185)], G['steel'], 6)
    box('kick board', xa + .02, xb - .02, z - .0025, z + .0025, F + .016, F + .116, r, bevel=.001, seg=1)
    # tape somebody wound around the post's top, and the inspection tag
    with moved(Matrix.Translation(P(xa, z, F + .80))): [lathe('tape wrap', 0, 0, [(R + .0004, h), (R + .0014, h + .001), (R + .0014, h + .044), (R + .0004, h + .045)], G['hazy' if i % 2 == 0 else 'hazk'], 16) for i, h in enumerate((0, .046, .092))]
    zr, yr = Z1 - .064, .885; line = lambda x: nose(x) + yr; x1 = XP + .030
    tube('handrail', [(xa, z, F + .885), (xa + .012, zr, F + .885), (X0 + .115, zr, line(X0 + .085)), (x1, zr, line(x1)), (x1 + .150, zr, line(x1)), (x1 + .150, Z1 - .002, line(x1))], .0190, g, seg=12, res=6)
    place(lathe('rail rose', 0, 0, [(.040, 0), (.040, .003), (.034, .006), (.019, .007)], r, 18), on('s', x1 + .150, line(x1), .0045))
    rod('rail strut', (xb, z, line(xb) - .034), (xb, zr, line(xb) - .034), .0075, r, 8); rod('rail strut', (xb, zr, line(xb) - .036), (xb, zr, line(xb) - .012), .0075, r, 8)
    for x in (14.02, 14.56):
        y = line(x); place(lathe('rail rose', 0, 0, [(.032, 0), (.032, .003), (.026, .006), (.008, .007)], r, 16), on('s', x, y - .075, .0040)); tube('rail bracket', [(x, Z1 - .008, y - .075), (x, zr, y - .075), (x, zr, y - .014)], .0075, r, seg=8, res=4)


# ---------------------------------------------------------------- lamp, card, things on the walls
def lamp(G):
    """A caged bulkhead lamp on the end wall, its conduit out of the booth's trunking."""
    x, z, y = LAMP; c = G['lampcast']; m = on('e', z, y, .0042)
    with moved(m):
        lathe('bulkhead', 0, 0, [(0, 0), (.098, 0), (.100, .006), (.100, .026), (.094, .034), (.080, .036), (.078, .030), (0, .030)], c, 30); lathe('bulkhead glass', 0, 0, [(.076, .031), (.076, .040), (.070, .060), (.052, .078), (.026, .087), (0, .089)], G['lampglass'], 24)
        st_cues.ring_('cage ring', .0800, .0900, .036, .044, c, 28)
        for a in (0, H * 2 / 3, H * 4 / 3):
            pts = [(.085 * math.cos(q) * 1.0, .042 + .058 * math.sin(q)) for q in (math.pi * i / 10 for i in range(11))]; bm = bmesh.new(); rows = []
            for i, (u, h) in enumerate(pts):
                q = math.pi * i / 10; n_ = Vector((math.cos(q) * .058, 0, math.sin(q) * .085)).normalized(); rows.append([bm.verts.new(Vector((u, 0, h)) + n_ * .0032 * math.cos(k) + Vector((0, 1, 0)) * .0032 * math.sin(k)) for k in (2 * math.pi * j / 6 for j in range(6))])
            for s, t in zip(rows, rows[1:]):
                for j in range(6): bm.faces.new((s[j], s[(j + 1) % 6], t[(j + 1) % 6], t[j]))
            place(from_bm('cage bar', bm, c, smooth=True), RZ(a + .35))
        for a in range(3): q = a * 2 * math.pi / 3 + .9; put(lathe('cage screw', 0, 0, [(.0060, 0), (.0054, .004), (0, .005)], G['steel'], 8), .092 * math.cos(q), .092 * math.sin(q), .033)
    k = G['cond']; yc, r = 4.356, .0105; zn = Z0 + .0165; ze = XE - .0185
    tube('conduit', [(XW - .004, zn, yc), (ze, zn, yc), (ze, z - .118, yc), (ze, z - .100, yc)], r, k, seg=8, res=5); rod('conduit nut', (ze, z - .126, yc), (ze, z - .100, yc), .0160, k, 6); rod('conduit nut', (XW - .004, zn, yc), (XW + .020, zn, yc), .0155, k, 6)
    for x_ in (14.55, 14.98, 15.40):
        box('conduit strap', x_ - .009, x_ + .009, Z0 + .003, zn + r + .0012, yc - r - .0012, yc + r + .0012, k, bevel=.003, seg=1); box('conduit strap', x_ - .009, x_ + .009, Z0 + .003, Z0 + .0062, yc - .034, yc + .034, k, bevel=.0008, seg=1)
        for s in (-1, 1): place(lathe('strap screw', 0, 0, [(.0044, 0), (.0040, .0016), (0, .0022)], G['steel'], 7), on('n', x_, yc + s * .026, .0062))


def things(G):
    ink, red = G['felt'], G['felt2']
    with moved(on('e', 15.55, 3.905, .0060) @ RZ(.022)):                   # the card, right at the eyes of whoever comes down
        sheet(G, .400, .265, 'old', curl=.012, seed=4); put(letters('QUIET!', .345, .112, G['redpen']), 0, .052, .0016); put(letters('SHOW ON', .315, .072, G['marker']), .004, -.052, .0016)
        poly('underline', [(-.168, -.0095), (.150, -.0040), (.170, -.0060), (.150, -.0085), (-.160, -.0150)], G['redpen'], .0016)
        for x, y, a in ((-.190, .122, .75), (.190, .122, -.72), (-.188, -.105, -.7), (.186, -.112, .8)): put(torn(.075, .024, G['masking'], int(x * 99) + 7), x, y, .0026, a)
    # an extinguisher in the corner: the first thing that is red down there
    zx, xx = 15.862, XE - .080; r = .062
    with moved(Matrix.Translation(P(xx, zx, 2.560))):
        lathe('extinguisher', 0, 0, [(0, .006), (.050, .006), (.058, 0), (r, .006), (r, .330), (.056, .362), (.040, .385), (.024, .394), (.022, .410), (0, .410)], G['ext'], 26); lathe('valve', 0, 0, [(.017, .408), (.017, .440), (.013, .446), (0, .446)], G['push'], 14)
        with moved(RZ(2.55)):
            box('lever', -.012, .012, -.012, .100, .462, .467, G['hazk'], bevel=.001, seg=1); box('lever', -.010, .010, -.010, .085, .436, .441, G['hazk'], bevel=.001, seg=1); rod('pin', (-.026, .020, .452), (.026, .020, .452), .0022, G['chrome'], 6); cord('hose', [(0, -.010, .428), (0, -.052, .430), (.012, -.080, .370), (.020, -.074, .260), (.016, -.071, .140)], .0085, G['hazk'], 8, 6); lathe('nozzle', .016, -.071, [(.009, .150), (.012, .140), (.017, .060), (.014, .060)], G['hazk'], 12)
        n = 9; w = 1.7                                                    # its label, bent around
        for y0, y1, mt in ((.130, .270, 'popwhite'), (.236, .262, 'pinblue')):
            bm = bmesh.new(); d = .0007 if mt == 'popwhite' else .0012; a0 = math.pi * .75 + .15; R = [[bm.verts.new(Vector(((r + d) * math.cos(a0 - w / 2 + w * i / n), (r + d) * math.sin(a0 - w / 2 + w * i / n), h)) @ Matrix()) for i in range(n + 1)] for h in (y0, y1)]
            for i in range(n): bm.faces.new((R[0][i], R[0][i + 1], R[1][i + 1], R[1][i]))
            from_bm('extinguisher label', bm, G[mt], smooth=True)
    box('extinguisher hook', XE - .020, XE - .002, zx - .020, zx + .020, 2.900, 2.975, G['steel'], bevel=.002, seg=1); st = Matrix.Translation(P(xx, zx, 2.800)); place(st_cues.ring_('strap', r + .0004, r + .0022, 0, .022, G['steel'], 26), st)
    # opposite the door: the ushers' round, a torch on its hook, the booth's ladder
    with moved(on('s', 15.40, 3.700, .0045) @ RZ(-.012)):
        plate('clip board', [rr(.235, .325, .008, 2)], .0040, G['board'], .0008); put(rects('form', [(0, -.012, .212, .280)], G['paper'], .0048)); put(letters('AISLE CHECK', .150, .020, G['marker'], TYPE), 0, .108, .0052)
        for i, (t, who) in enumerate((('8:15 ok', 'J.'), ('9:00 ok', 'J.'), ('9:45 popcorn!!', 'J.'), ('10:30 row 3 asleep', 'K.'), ('11:15', ''))): y = .074 - i * .034; rects('form line', [(0, y - .013, .196, .0010)], G['gray'], .0052); put(letters(t, .125, .0230, G['pen'], HAND, 1, True), -.094, y, .0054); who and put(letters(who, .024, .0150, G['pen']), .080, y, .0054)
        plate('clip', [rr(.110, .034, .006, 2)], .0060, G['steel'], .001, .0045).matrix_world = S_(0, .148, 0); put(rod('clip roll', (-.050, 0, .0135), (.050, 0, .0135), .0060, G['steel'], 10), 0, .140); cord('pencil string', [(.030, -.146, .016), (.092, -.120, .008), (.121, -.02, .008), (.112, .085, .008)], .0009, G['old'], 4, 5); put(rod('pencil', (0, .062, 0), (0, -.058, 0), .0036, G['pinyellow'], 6), .112, -.143, .0085, .05); put(rod('pencil end', (0, .076, 0), (0, .062, 0), .0006, G['paper'], 6, r2=.0036), .112, -.143, .0085, .05)
    with moved(on('s', 15.13, 3.760, .0045)):
        put(lathe('hook plate', 0, 0, [(.016, 0), (.016, .003), (.010, .005), (0, .005)], G['chrome'], 14)); cord('hook', [(0, -.002, .004), (0, -.002, .030), (0, .012, .044), (0, -.004, .054)], .0032, G['chrome'], 6, 4)
        cord('torch loop', [(0, .008, .042), (-.012, .040, .039), (-.005, .092, .0375), (.005, .092, .0375), (.012, .040, .039), (.001, .008, .042)], .0016, G['hazk'], 5, 5)
    with moved(Matrix.Translation(P(15.129, Z1 - .042, 3.400))): lathe('usher torch', 0, 0, [(0, .270), (.014, .270), (.019, .262), (.0195, .105), (.0215, .098), (.0215, .078), (.0205, .072), (.0300, .036), (.0315, .032), (.0315, .006), (.0290, .002), (0, .0035)], G['hazk'], 18); box('torch switch', -.006, .006, .017, .0225, .150, .182, G['calred'], bevel=.002, seg=1)
    st_dressing.ladder(G, Matrix.Translation(P(15.375, Z1 - .150, LOW + .002)) @ RZ(math.pi) @ RX(math.radians(2.0)))
    # the wall everybody signs on the way: marker on paint and concrete
    for s, a, y, w, h, t, m, tl in (('n', 13.20, 3.905, .26, .036, "CHANGEOVER CREW '91", ink, .03), ('n', 13.62, 3.700, .235, .062, 'YEE\nWAS HERE', red, -.05), ('n', 14.03, 3.395, .25, .034, 'reel 4 is cursed', ink, -.12), ('n', 14.64, 3.870, .20, .070, 'nights without\na film break', ink, .02), ('n', 14.63, 4.035, .16, .034, 'HI MOM', red, -.03), ('s', 14.32, 2.985, .23, .032, 'who took my stool?', ink, .06), ('s', 14.70, 3.560, .25, .036, 'SHHH... they can hear you', red, -.04)):
        put(letters(t, w, h, m), 0, 0, 0).matrix_world = on(s, a, y, .0058) @ RZ(tl)
    r = random.Random(4); q = []                                          # tally marks under it
    for i in range(17): x = -.092 + i * .0098 + (i // 5) * .012; q.append([Vector((x + (y > 0) * .003 - .0011 + d, y, .0002)) for y, d in ((-.017 + r.uniform(-.002, .002), 0), (-.017, .0022), (.017, .0022), (.017 + r.uniform(-.002, .002), 0))] if i % 5 != 4 else [Vector((x - .043, -.010, .0004)), Vector((x - .042, -.013, .0004)), Vector((x - .003, .010, .0004)), Vector((x - .004, .013, .0004))])
    quads('tally', q, ink).matrix_world = on('n', 14.64, 3.795, .0050)
    with moved(on('n', 14.635, 3.10, .0050)): put(letters('HALL', .150, .052, G['stencil'], TYPE), 0, .040); poly('arrow', [(-.070, -.032), (.030, -.032), (.030, -.012), (.078, -.042), (.030, -.072), (.030, -.052), (-.070, -.052)], G['stencil'], 0)
    # popcorn on the landing, a cup on the sill of the step
    for x, z, s in ((15.70, 15.66, .5), (15.655, 15.705, 1.4), (15.735, 15.715, 2.2), (14.84, 15.90, 3.0), (14.885, 15.865, .9), (15.62, 15.60, 4.0)):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=.0088)
        for v in bm.verts: v.co *= 1 + .5 * st_dressing.noise.noise(v.co * 130 + Vector((s, 0, 0)))
        place(from_bm('popcorn', bm, G['corn'], smooth=True), Matrix.Translation(P(x, z, LOW + .0065)))


# ---------------------------------------------------------------- the door
def door(G, k, PIV):
    j = G['jamb']; zb = 14.932                                            # lining: from the hall's panelling to the landing, a stop, a face frame
    for a, b in ((DX0 - .030, DX0), (DX1, DX1 + .030)): box('door lining', a, b, zb, Z0 + .002, LOW, DTOP + .030, j, bevel=0)
    box('door lining', DX0 - .030, DX1 + .030, zb, Z0 + .002, DTOP, DTOP + .030, j, bevel=0)
    for q in ((DX0, DX0 + .015, LOW, DTOP), (DX1 - .015, DX1, LOW, DTOP), (DX0 + .015, DX1 - .015, DTOP - .015, DTOP)): box('door stop', q[0], q[1], 14.990, 15.016, q[2], q[3], j, bevel=.001, seg=1)
    for q in ((DX0 - .046, DX0 + .001, LOW, DTOP + .046), (DX1 - .001, DX1 + .046, LOW, DTOP + .046), (DX0 + .001, DX1 - .001, DTOP - .001, DTOP + .046)): box('door frame', q[0], q[1], Z0 - .010, Z0 + .016, q[2], q[3], j, bevel=.0025, seg=1)
    box('threshold', DX0, DX1, zb, Z0 + .030, LOW - .004, LOW + .0045, G['cond'], bevel=.0015, seg=1)
    for i in range(4): box('threshold rib', DX0, DX1, 15.030 + i * .024, 15.038 + i * .024, LOW + .004, LOW + .0062, G['cond'], bevel=0)
    # the leaf: gray steel from here
    n = 'Hall door'; x0, x1, y0, y1 = DX0 + .003, DX1 - .003, LOW + .009, DTOP - .003; mov = []; zf = 14.986; keep = set(kit.COL.objects)
    box('leaf', x0, x1, 14.931, zf, y0, y1, G['leaf'], bevel=.0015, seg=1); f = Matrix.Translation(P(0, zf, 0)) @ UP; cx = (x0 + x1) / 2
    with moved(f):
        put(plate('push plate', [rr(.095, .300, .006, 3)], .0022, G['push'], .0006), x0 + .085, 3.300)
        for a in (-.036, .036):
            for b in (-.138, .138): put(lathe('plate screw', 0, 0, [(.0045, 0), (.0040, .0014), (0, .0020)], G['steel'], 8), x0 + .085 + a, 3.300 + b, .0022)
        put(plate('kick plate', [rr(x1 - x0 - .050, .230, .004, 1)], .0018, G['push'], .0005), cx, LOW + .145)
        for a in (-.40, -.13, .13, .40): [put(lathe('plate screw', 0, 0, [(.0045, 0), (.0040, .0014), (0, .0020)], G['steel'], 7), cx + a, LOW + .145 + b, .0018) for b in (-.102, .102)]
        with moved(S_(cx, 3.735, 0)):                                     # the enamel sign
            plate('enamel sign', [rr(.150, .062, .008, 4)], .0030, G['enamelblue'], .0008); put(plate('enamel sign face', [rr(.138, .050, .005, 4)], .0006, G['enamel']), 0, 0, .0029); put(letters('HALL', .092, .0290, G['enamelblue'], BLACK), 0, 0, .0038)
            for a in (-.0665, .0665): put(lathe('sign screw', 0, 0, [(.0032, 0), (.0028, .0012), (0, .0016)], G['steel'], 7), a, 0, .0036)
        with moved(S_(cx + .02, 3.560, 0) @ RZ(-.025)): put(torn(.265, .040, G['masking'], 9)); put(letters('push SLOWLY - it squeaks', .235, .0200, G['marker']), 0, 0, .0009)
        for y in (LOW + .22, 3.14, DTOP - .22): put(box('hinge leaf', -.030, 0, -.050, .050, 0, .0020, G['steel'], bevel=.0005, seg=1), x1 - .001, y, 0)
    # ... and the hall's own panelling from there, by st_hall.py's own hands: dado, the line, slats on the wall's grid
    import st_hall as hl; W, j_ = hl.B, hl.SLAT['depth']; ln = hl.BACKLINE
    hl.block('door dado', W, (x0, x1), (y0, ln), (-.002, j_), G['hdado'], top=False); hl.block('door rail', W, (x0, x1), (ln - .012, ln + .012), (-.002, j_ + .014), G['hline']); hl.block('door base', W, (x0, x1), (y0, hl.FLOOR + .095), (j_, j_ + .012), G['hbase'])
    hl.ribs('door slats', W, [(x0, x1, ln, y1)], G['slat'], G['groove'], s0=hl.SLAT['x0'])
    prof = []; g0, pt = hl.SLAT['x0'], hl.SLAT['pitch']                    # the slats' cut ends, seen from the stairs when the door is open
    for i in range(14):
        c = g0 + i * pt
        for d, e in ((-.0128, j_), (-.0020, 0), (.0020, 0), (.0128, j_)): prof.append((c + d, e))
    prof = [q for q in prof if x0 < q[0] < x1]; prof = [(x0, 0)] + prof + [(x1, j_)]
    skin('slat ends', [([hl.back(a, y1, d), hl.back(b, y1, e), hl.back(b, y1, -.002), hl.back(a, y1, -.002)], 0) for (a, d), (b, e) in zip(prof, prof[1:])], [G['slat']], (0, 0, 1))
    skin('slat side', [([hl.back(x1, ln, j_), hl.back(x1, ln, -.002), hl.back(x1, y1, -.002), hl.back(x1, y1, j_)], 0)], [G['slat']], (1, 0, 0))
    PIV[n] = dict(x=HINGE[0], y=HINGE[1], z=HINGE[2], ry=0, lean=0, r=.5, top=.03, kind='door', atlas='stairsc', part=n)
    for o in [o for o in kit.COL.objects if o not in keep]: k.mov(o, n)


def lights():
    """The bulkhead lamp's bulb, just in front of its glass."""
    l = bpy.data.lights.new('bulkhead lamp', 'POINT'); l.energy = 20; l.color = (1, .70, .38); l.shadow_soft_size = .05; o = bpy.data.objects.new('bulkhead lamp', l); kit.COL.objects.link(o); o.location = P(XE - .200, LAMP[1], LAMP[2] - .02); o.visible_camera = False


EYES = [(x, 1.66 + (F if x < X0 else max(LOW, nose(x))), z) for x, z in ((12.45, 15.4), (12.45, 15.7), (12.95, 15.36), (12.95, 15.74), (13.4, 15.55), (13.8, 15.36), (13.8, 15.74), (14.2, 15.55), (14.6, 15.36), (14.6, 15.74), (14.95, 15.34), (14.95, 15.76), (15.3, 15.55), (15.62, 15.34), (15.62, 15.76), (15.3, 15.2), (15.05, 15.05), (15.58, 15.05))]
EYES += [(x, y, z) for x, y, z in ((12.4, 5.86, 16.3), (12.2, 5.86, 17.2), (11.6, 5.86, 17.4), (13.1, 5.86, 16.3), (13.35, 5.86, 16.6), (13.3, 5.86, 17.8), (12.2, 5.86, 19.4), (11.0, 5.86, 16.3), (9.55, 5.75, 16.52), (7.0, 5.86, 18.0), (12.4, 5.0, 16.4), (13.1, 4.9, 16.4))]
EYES += [(15.3, 3.84, 14.4), (15.05, 3.84, 13.6), (15.55, 3.5, 13.9)]       # through the open door


def build(M):
    k = Kit90(M, 'stairs', PIV := {}); G = materials(M); had = set(kit.COL.objects); door(G, k, PIV)
    walls(G); opening(G); steps(G); railing(G); lamp(G); things(G)
    fixed = [o for o in kit.COL.objects if o not in had and not o.get('part')]
    st_dressing.settle(fixed, Matrix(), k, [(x, z, y) for x, y, z in EYES], 'stairs ')
    return PIV
