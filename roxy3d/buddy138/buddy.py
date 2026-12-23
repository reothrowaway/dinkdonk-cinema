"""blender -b --factory-startup -P buddy.py -- <out folder> [samples] : the DGG Buddy plushie, modeled from the store's front, side and back photos
(links in concepts/buddy-claw/README.md), rendered as the picture a winner carries. Units: the plush is about 2.2 high. Front = -Y."""
import bpy, bmesh, math, random, sys, os
from mathutils import Vector, Matrix, noise
args = sys.argv[sys.argv.index('--') + 1:]
out, samples = args[0], int(args[1]) if len(args) > 1 else 96
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in c]


def plush(name, color, sheen=.35, rough=.85, bump=.25, scale=70, emit=0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt, b = m.node_tree, m.node_tree.nodes['Principled BSDF']
    c = lin(color)
    b.inputs['Base Color'].default_value = (*c, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Sheen Weight'].default_value = sheen
    b.inputs['Sheen Roughness'].default_value = .4
    if emit:
        b.inputs['Emission Color'].default_value = (*c, 1)
        b.inputs['Emission Strength'].default_value = emit
    if bump:
        t = nt.nodes.new('ShaderNodeTexNoise')
        t.inputs['Scale'].default_value = scale
        t.inputs['Detail'].default_value = 5
        k = nt.nodes.new('ShaderNodeBump')
        k.inputs['Strength'].default_value = bump
        k.inputs['Distance'].default_value = .02
        nt.links.new(t.outputs['Fac'], k.inputs['Height'])
        nt.links.new(k.outputs['Normal'], b.inputs['Normal'])
    return m


BLUE, HAIR = plush('body', '2a56b4'), plush('hair', '4d86d8', sheen=.6)
FACE, RED = plush('face', 'c3dcf6', sheen=.2, bump=.1), plush('heart', 'cf242b', sheen=.5, bump=.3, scale=45)
INK, PINK, EDGE = plush('ink', '10131c', sheen=0, bump=0, rough=.5), plush('cheek', 'f49aa6', sheen=.1, bump=.1), plush('cheek edge', 'e0707f', sheen=0, bump=0)


def obj(name, me, m, sub=0):
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = True
    if sub:
        s = o.modifiers.new('sub', 'SUBSURF')
        s.levels = s.render_levels = sub
    return o


def blob(name, c, r, m, rot=(0, 0, 0), f=None, n=48):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=n, v_segments=n // 2, radius=1)
    R = Matrix.Rotation(rot[2], 3, 'Z') @ Matrix.Rotation(rot[1], 3, 'Y') @ Matrix.Rotation(rot[0], 3, 'X')
    for v in bm.verts:
        p = Vector(v.co)
        if f:
            p = f(p)
        v.co = R @ Vector((p.x * r[0], p.y * r[1], p.z * r[2])) + Vector(c)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return obj(name, me, m)


def limb(name, pts, rad, m, n=20):
    """a stuffed arm or leg along a curve, round at the ends"""
    c = bpy.data.curves.new(name, 'CURVE')
    c.dimensions, c.bevel_depth, c.bevel_resolution, c.use_fill_caps = '3D', 1, 8, True
    s = c.splines.new('BEZIER')
    s.bezier_points.add(len(pts) - 1)
    for q, p, r in zip(s.bezier_points, pts, rad):
        q.co, q.radius, q.handle_left_type, q.handle_right_type = p, r, 'AUTO', 'AUTO'
    s.resolution_u = n
    o = bpy.data.objects.new(name, c)
    sc.collection.objects.link(o)
    c.materials.append(m)
    for p, r in ((pts[0], rad[0]), (pts[-1], rad[-1])):
        blob(name + ' end', p, (r, r, r), m, n=24)
    return o


# --- body, sitting: a pear, legs forward, arms round the heart ---
blob('body', (0, .10, .46), (.52, .50, .56), BLUE, f=lambda p: Vector((p.x * (1 - .16 * p.z), p.y * (1 - .14 * p.z), p.z)))
for k in (1, -1):
    limb('leg', [(k * .27, -.02, .20), (k * .36, -.30, .17), (k * .39, -.52, .19)], [.20, .195, .20], BLUE)
    blob('foot', (k * .395, -.57, .235), (.195, .15, .225), BLUE)
    limb('arm', [(k * .42, .10, .78), (k * .62, -.14, .70), (k * .60, -.42, .62), (k * .47, -.56, .60)], [.145, .15, .15, .145], BLUE)

# --- the head: wide, a little flat, light blue; the hair is a cap with a parting ---
HC, HR = Vector((0, .02, 1.46)), (.76, .66, .65)


def headshape(p):
    w = 1 + .05 * math.cos(p.z * 2.2 + .5) - .05 * max(0, -p.z) ** 2             # wide cheeks, a soft chin
    return Vector((p.x * w, p.y, p.z * (1 if p.z > 0 else .93)))


blob('head', HC, HR, FACE, f=headshape, n=72)


def on_head(x, z, lift=0.0, scale=1.0):
    """the point of the head's front surface at x, z (in head radii, -1..1)"""
    q = max(0.0, 1 - x * x - z * z)
    p = headshape(Vector((x, -math.sqrt(q), z)) * (scale + lift))
    return HC + Vector((p.x * HR[0], p.y * HR[1], p.z * HR[2]))


def patch(name, cx, cz, rx, rz, tilt, m, lift, thick=.012, n=40):
    """an embroidered oval lying on the face"""
    bm = bmesh.new()
    rings = []
    for k in range(6):
        t = k / 5
        ring = []
        for i in range(n):
            a = 2 * math.pi * i / n
            x, z = rx * (1 - t) * math.cos(a), rz * (1 - t) * math.sin(a)
            x, z = x * math.cos(tilt) - z * math.sin(tilt), x * math.sin(tilt) + z * math.cos(tilt)
            ring.append(bm.verts.new(on_head(cx + x, cz + z, lift + thick * math.sqrt(1 - (1 - t) ** 2 + .0001))))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    me = bpy.data.meshes.new(name)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(me)
    bm.free()
    return obj(name, me, m)


for k in (1, -1):
    patch('eye', k * .41, -.17, .074, .102, 0, INK, .004, .022)
    patch('cheek edge', k * .60, -.43, .128, .165, k * .32, EDGE, .002, .006)
    patch('cheek', k * .60, -.43, .112, .148, k * .32, PINK, .006, .012)
c = bpy.data.curves.new('smile', 'CURVE')
c.dimensions, c.bevel_depth, c.bevel_resolution, c.use_fill_caps = '3D', .026, 5, True
s = c.splines.new('POLY')
pts = [on_head(.215 * math.cos(a), -.27 + .125 * math.sin(a), .012) for a in [math.pi * (1.04 + .92 * i / 26) for i in range(27)]]
s.points.add(len(pts) - 1)
for q, p in zip(s.points, pts):
    q.co = (*p, 1)
o = bpy.data.objects.new('smile', c)
sc.collection.objects.link(o)
c.materials.append(INK)
for p in (pts[0], pts[-1]):
    blob('smile end', p, (.028, .028, .028), INK, n=12)


# hairline: how far down the hair comes at an angle round the head (0 = front, + to his left as seen from the front right)
def hairline(a):
    a = (a + math.pi) % (2 * math.pi) - math.pi
    d = math.degrees(a)                                                        # d > 0: the picture's right
    pts = [(-180, -.36), (-110, -.36), (-92, -.34), (-76, -.24), (-62, -.10), (-46, .10), (-30, .28), (-16, .42),    # the left lock sweeps up to the parting
           (-15.5, .42), (-14.5, .10), (-13, .07), (-4, .10), (8, .12), (22, .22), (36, .34), (47, .45),              # the fringe hangs to a point beside it, then sweeps up
           (48, .45), (56, .26), (66, .02), (78, -.22), (92, -.34), (110, -.36), (180, -.36)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= d <= x1:
            return y0 + (y1 - y0) * (d - x0) / max(1e-6, x1 - x0)
    return -.30


bm = bmesh.new()
N, M = 288, 40
grid = []
for i in range(N):
    a = 2 * math.pi * i / N
    lo = hairline(a)
    col = []
    for j in range(M + 1):
        t = j / M
        z = lo + (1 - lo) * (1 - (1 - t) ** 1.7)
        r = math.sqrt(max(0, 1 - z * z))
        p = Vector((r * math.sin(a), -r * math.cos(a), z))
        # fullness: a soft roll at the hairline, puffs on top and at the temples, a shallow parting line
        puff = .075 + .055 * noise.noise(p * 2.3 + Vector((3, 1, 7))) + .03 * noise.noise(p * 5.1)
        puff += .075 * math.exp(-((abs(p.x) - .72) ** 2 + (z - .42) ** 2) / .055)
        puff += .02 * math.exp(-((p.x + .05) ** 2 * 3 + (z - .95) ** 2) / .08)
        edge = min(1, t / .07)
        q = headshape(p * (1.008 + puff * edge ** .5))
        col.append(bm.verts.new(HC + Vector((q.x * HR[0], q.y * HR[1], q.z * HR[2]))))
    grid.append(col)
for i in range(N):
    for j in range(M):
        a, b = grid[i], grid[(i + 1) % N]
        bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=.0004)
bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
if sum((f.calc_center_median() - HC).dot(f.normal) for f in bm.faces) < 0:       # an open cap: make sure it faces out, or the fur grows inwards
    bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
me = bpy.data.meshes.new('hair')
bm.to_mesh(me)
bm.free()
hair = obj('hair', me, HAIR)
sol = hair.modifiers.new('solid', 'SOLIDIFY')
sol.thickness, sol.offset = .03, -1
# the fur: strands of our own, combed from the crown down and forward, in clumps of three blues (Blender's particle fur left the top bare)
TONES = [plush('fur dark', '3568c4', sheen=.5, bump=0), plush('fur', '4a83d8', sheen=.6, bump=0), plush('fur light', '669be6', sheen=.7, bump=0)]
rnd = random.Random(11)
hm = hair.data
faces, areas = list(hm.polygons), []
total = 0
for f in faces:
    total += f.area
    areas.append(total)
strands = [[], [], []]
import bisect
CROWN = HC + Vector((-.10, .10, HR.z * 1.08 if hasattr(HR, 'z') else HR[2] * 1.08))
for n in range(26000):
    f = faces[bisect.bisect_left(areas, rnd.random() * total)]
    vs = [hm.vertices[v].co for v in f.vertices]
    a, b = rnd.random(), rnd.random()
    if len(vs) == 4:
        p = vs[0].lerp(vs[1], a).lerp(vs[3].lerp(vs[2], a), b)
    else:
        p = vs[0].lerp(vs[1], a).lerp(vs[2], b * .5)
    out_ = Vector(((p.x - HC.x) / HR[0] ** 2, (p.y - HC.y) / HR[1] ** 2, (p.z - HC.z) / HR[2] ** 2)).normalized()
    comb = p - CROWN
    comb = (comb - out_ * comb.dot(out_))
    comb = comb.normalized() if comb.length > .02 else Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0)).normalized()
    side = out_.cross(comb)
    clump = noise.noise(p * 6.5 + Vector((4, 9, 2)))
    comb = (comb + side * (.9 * noise.noise(p * 3.4) + rnd.uniform(-.25, .25))).normalized()
    # shorter towards the hairline, so nothing hangs over the face
    ang, h_ = math.atan2(p.x - HC.x, -(p.y - HC.y)), (p.z - HC.z) / HR[2]
    room = max(0, min(1, (h_ - hairline(ang)) / .22))
    L = (.045 + .075 * room) * rnd.uniform(.75, 1.2)
    lift = .22 + .35 * room * (.5 + clump)
    tone = 1 + (clump + rnd.uniform(-.16, .16) > .12) - (clump + rnd.uniform(-.16, .16) < -.10)
    strands[tone].append([p - out_ * .006, p + comb * L * .5 + out_ * L * lift * .55, p + comb * L + out_ * L * lift * .55 - Vector((0, 0, L * .12))])
for m, group in zip(TONES, strands):
    c = bpy.data.curves.new('fur', 'CURVE')
    c.dimensions, c.bevel_depth, c.bevel_resolution = '3D', .0062, 0
    for q in group:
        sp = c.splines.new('POLY')
        sp.points.add(2)
        for pt, co, rad in zip(sp.points, q, (1, .8, .15)):
            pt.co, pt.radius = (*co, 1), rad
    o = bpy.data.objects.new('fur', c)
    sc.collection.objects.link(o)
    c.materials.append(m)
# one lock over each ear, turned up: a clear one on the left of the picture, a small one on the right
limb('tuft', [(-.72, -.04, 1.42), (-.90, -.05, 1.41), (-.985, -.05, 1.51), (-.98, -.05, 1.63)], [.10, .10, .075, .035], TONES[1])
limb('tuft', [(.72, .0, 1.40), (.86, .0, 1.38), (.915, .0, 1.44), (.915, .0, 1.51)], [.09, .08, .055, .028], TONES[1])

# the stitched edge along the face
c = bpy.data.curves.new('seam', 'CURVE')
c.dimensions, c.bevel_depth, c.bevel_resolution = '3D', .013, 3
sp = c.splines.new('POLY')
line = []
for i in range(281):
    a = math.radians(-74 + 148 * i / 280)
    z = hairline(a) - .012
    rr = math.sqrt(max(0, 1 - z * z))
    q = headshape(Vector((rr * math.sin(a), -rr * math.cos(a), z)) * 1.022)
    line.append(HC + Vector((q.x * HR[0], q.y * HR[1], q.z * HR[2])))
sp.points.add(len(line) - 1)
for q, p in zip(sp.points, line):
    q.co = (*p, 1)
o = bpy.data.objects.new('seam', c)
sc.collection.objects.link(o)
c.materials.append(plush('seam', '2a56b4', sheen=.1, bump=0))

# --- the heart, wide and plump, held in front ---
bm = bmesh.new()
bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=48, radius=1)
for v in bm.verts:
    x, y, z = v.co                                                             # a ball whose outline is a heart
    a = math.atan2(z, x)
    r = math.hypot(x, z)
    q = a - math.pi / 2
    X, Z = -math.sin(q) ** 3, (13 * math.cos(q) - 5 * math.cos(2 * q) - 2 * math.cos(3 * q) - math.cos(4 * q)) / 16
    EX, EZ = -math.sin(q), math.cos(q)                                          # half heart, half oval: wide, soft, with a shallow dip
    X, Z = X * .55 + EX * .45, Z * .55 + EZ * .45
    v.co = Vector((X * r * .56, y * .21, Z * r * .36))
me = bpy.data.meshes.new('heart')
bm.to_mesh(me)
bm.free()
h = obj('heart', me, RED)
h.location, h.rotation_euler = (0, -.62, .60), (math.radians(-10), 0, 0)
sm = h.modifiers.new('smooth', 'SMOOTH')
sm.factor, sm.iterations = .5, 14

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'buddy.blend'), compress=True)

# --- light: the lobby's warm lamps from the front right, cool from behind ---
w = bpy.data.worlds.new('w')
sc.world = w
w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (.62, .68, .85, 1)
w.node_tree.nodes['Background'].inputs[1].default_value = .75


def area(loc, energy, size, color):
    l = bpy.data.objects.new('l', bpy.data.lights.new('l', 'AREA'))
    l.data.energy, l.data.size, l.data.color = energy, size, color
    l.location = loc
    l.rotation_euler = (Vector((0, 0, 1)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.collection.objects.link(l)


area((2.6, -4.2, 4.2), 205, 2.4, (1, .90, .76))
area((-3.6, -2.6, 2.4), 70, 3, (.78, .86, 1))
area((-1.5, 3.2, 4.0), 150, 2, (.70, .82, 1))
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.type = 'ORTHO'
sc.render.engine = 'CYCLES'
sc.cycles.device, sc.cycles.samples, sc.cycles.use_denoising = 'CPU', samples, True
sc.render.film_transparent = True
sc.render.threads_mode, sc.render.threads = 'FIXED', 7
sc.view_settings.view_transform, sc.view_settings.look = 'Standard', 'None'
sc.render.image_settings.file_format, sc.render.image_settings.color_mode = 'PNG', 'RGBA'


def shot(name, yaw, pitch, scale, size, center=(0, 0, 1.03)):
    d = Vector((math.sin(yaw) * math.cos(pitch), -math.cos(yaw) * math.cos(pitch), math.sin(pitch)))
    cam.location = Vector(center) + d * 12
    cam.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    cam.data.ortho_scale = scale
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.render.filepath = os.path.join(out, name + '.png')
    bpy.ops.render.render(write_still=True)


R = math.radians
shot('carry', R(-14), R(10), 2.35, (912, 1008) if samples > 60 else (456, 504), (0, 0, 1.07))
if 'views' in args:
    shot('front', 0, R(3), 2.5, (480, 480), (0, 0, 1.10))
    shot('side', R(-88), R(3), 2.5, (480, 480), (0, 0, 1.10))
