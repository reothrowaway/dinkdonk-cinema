"""Materials and shapes for the projectionist's booth (queue 157). Units: metres, u = x, v = z of the page, z = up."""
import bpy, bmesh, math, sys
from pathlib import Path
from mathutils import Vector, Matrix
sys.path.insert(0, str(Path(__file__).parent.parent / 'objects108'))
import kit
from kit import P, box, rod, tube, lathe, from_bm, add

C = Matrix.Rotation(math.pi / 2, 4, 'X')            # page axes (x, y up, z to the viewer) -> Blender


def frame(x, y, z, ry=0, lean=0):
    """The page's group matrix (rotation order YXZ) in Blender axes."""
    m = Matrix.Translation((x, y, z)) @ Matrix.Rotation(ry, 4, 'Y') @ Matrix.Rotation(lean, 4, 'X')
    return C @ m @ C.inverted()


# ---- materials ----
def _nodes(name):
    m = bpy.data.materials.new('booth | ' + name)
    m.use_nodes = True
    return m, m.node_tree, m.node_tree.nodes['Principled BSDF']


def _mix(nt, fac, a, b):
    n = nt.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'
    for k, s in ((0, fac), (6, a), (7, b)):
        if isinstance(s, (int, float)): n.inputs[k].default_value = s
        elif isinstance(s, tuple): n.inputs[k].default_value = (*s, 1)
        else: nt.links.new(s, n.inputs[k])
    return n.outputs[2]


def _noise(nt, scale, detail=5, vec=None, dist=0, rough=.55):
    n = nt.nodes.new('ShaderNodeTexNoise')
    n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail
    n.inputs['Distortion'].default_value = dist; n.inputs['Roughness'].default_value = rough
    if vec is None:
        vec = nt.nodes.new('ShaderNodeNewGeometry').outputs['Position']
    nt.links.new(vec, n.inputs['Vector'])
    return n.outputs['Fac']


def _range(nt, v, a, b, lo=0, hi=1):
    n = nt.nodes.new('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP'
    for i, x in enumerate((a, b, lo, hi)): n.inputs[i + 1].default_value = x
    nt.links.new(v, n.inputs[0])
    return n.outputs[0]


def _math(nt, op, a, b=0):
    n = nt.nodes.new('ShaderNodeMath'); n.operation = op
    for i, x in enumerate((a, b)):
        if isinstance(x, (int, float)): n.inputs[i].default_value = x
        else: nt.links.new(x, n.inputs[i])
    return n.outputs[0]


def _bump(nt, b, h, strength, dist=.002):
    k = nt.nodes.new('ShaderNodeBump'); k.inputs['Strength'].default_value = strength; k.inputs['Distance'].default_value = dist
    nt.links.new(h, k.inputs['Height']); nt.links.new(k.outputs['Normal'], b.inputs['Normal'])


def edges(nt, radius):
    """1 on worn outer edges (Cycles' bevel normal against the true one)."""
    bv = nt.nodes.new('ShaderNodeBevel'); bv.samples = 6; bv.inputs['Radius'].default_value = radius
    g = nt.nodes.new('ShaderNodeNewGeometry')
    d = nt.nodes.new('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'
    nt.links.new(bv.outputs[0], d.inputs[0]); nt.links.new(g.outputs['True Normal'], d.inputs[1])
    return _math(nt, 'SUBTRACT', 1, d.outputs['Value'])


def wood(name, light, dark, axis='u', rough=.42, wear=None, plank=0, grain=1, coat=.15, used=0):
    m, nt, b = _nodes(name)
    pos = nt.nodes.new('ShaderNodeNewGeometry').outputs['Position']
    mp = nt.nodes.new('ShaderNodeMapping'); nt.links.new(pos, mp.inputs[0])
    s = {'u': (1.1, 14, 14), 'v': (14, 1.1, 14), 'z': (14, 14, 1.1)}[axis]
    mp.inputs['Scale'].default_value = tuple(x * grain for x in s)
    fine = _noise(nt, 3.2, 9, mp.outputs[0], 1.1, .62)
    broad = _noise(nt, .9, 3, mp.outputs[0], .5)
    pores = _noise(nt, 14, 3, mp.outputs[0], .1)
    col = _mix(nt, _range(nt, fine, .33, .68), dark, light)
    col = _mix(nt, _range(nt, broad, .35, .7, 0, .45), col, tuple(c * .62 for c in dark))
    col = _mix(nt, _range(nt, pores, .60, .72, 0, .5), col, tuple(c * .35 for c in dark))
    stain = _noise(nt, 2.1, 4)
    col = _mix(nt, _range(nt, stain, .58, .76, 0, .45), col, tuple(c * .4 for c in dark))
    if wear:
        e = _math(nt, 'MULTIPLY', _range(nt, edges(nt, .008), .02, .3), _range(nt, _noise(nt, 22, 5), .35, .62))
        col = _mix(nt, e, col, wear)
    ro = _range(nt, fine, .3, .7, rough + .14, rough - .06)
    if used:                            # varnish rubbed off in patches, dents that went dark, fine scratches across the grain
        rub = _math(nt, 'MULTIPLY', _range(nt, _noise(nt, 3.6, 5), .50, .66), _range(nt, _noise(nt, 30, 4), .30, .62, .35, 1))
        col = _mix(nt, _math(nt, 'MULTIPLY', rub, used), col, tuple(min(1, c * 1.55) for c in light))
        dent = _range(nt, _noise(nt, 34, 2), .70, .755)
        col = _mix(nt, _math(nt, 'MULTIPLY', dent, used), col, tuple(c * .30 for c in dark))
        m2 = nt.nodes.new('ShaderNodeMapping'); nt.links.new(pos, m2.inputs[0]); m2.inputs['Rotation'].default_value = (0, 0, .7); m2.inputs['Scale'].default_value = (9, 170, 40)
        scr = _math(nt, 'MULTIPLY', _range(nt, _noise(nt, 1, 2, m2.outputs[0]), .735, .76), _range(nt, _noise(nt, 4, 3), .5, .62))
        col = _mix(nt, _math(nt, 'MULTIPLY', scr, used), col, tuple(min(1, c * 1.9) for c in light))
        ro = _math(nt, 'ADD', ro, _math(nt, 'MULTIPLY', rub, .22 * used))
    nt.links.new(col, b.inputs['Base Color'])
    nt.links.new(ro, b.inputs['Roughness'])
    b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .28
    _bump(nt, b, fine, .28, .0012)
    return m


def paint(name, color, rough=.45, crinkle=0, metal=(.52, .50, .47), wear=.5, coat=0, radius=.004, dirt=.35, grime=0, chip=0):
    """Paint on metal: worn through on the edges, a little dirt, crinkle finish if asked."""
    m, nt, b = _nodes(name)
    col = _mix(nt, _range(nt, _noise(nt, 7, 6), .4, .75, 0, dirt), color, tuple(c * .4 for c in color))
    if grime:                           # brown dirt gathered along seams and edges, and rust specks all over
        seam = _math(nt, 'MULTIPLY', _range(nt, edges(nt, .030), .004, .09), _range(nt, _noise(nt, 24, 6), .30, .66))
        speck = _math(nt, 'MULTIPLY', _range(nt, _noise(nt, 230, 3), .655, .70), _range(nt, _noise(nt, 9, 4), .40, .62))
        smear = _range(nt, _noise(nt, 11, 7, None, 1.2), .52, .74, 0, .45)
        col = _mix(nt, _math(nt, 'MULTIPLY', smear, grime), col, tuple(c * .55 + .006 for c in color))
        col = _mix(nt, _math(nt, 'MULTIPLY', seam, .72 * grime), col, (.030, .019, .011))
        col = _mix(nt, _math(nt, 'MULTIPLY', speck, .8 * grime), col, (.060, .026, .011))
    if wear:
        chips = _math(nt, 'MULTIPLY', _range(nt, edges(nt, radius), .03, .22 - chip), _range(nt, _noise(nt, 55, 6), .60 - .24 * wear - chip, .68 - .12 * wear - chip))
        col = _mix(nt, chips, col, metal)
        nt.links.new(chips, b.inputs['Metallic'])
    nt.links.new(col, b.inputs['Base Color'])
    nt.links.new(_range(nt, _noise(nt, 18, 5), .3, .7, rough - .08, rough + .12), b.inputs['Roughness'])
    b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .12
    if crinkle:
        v = nt.nodes.new('ShaderNodeTexVoronoi'); v.feature = 'SMOOTH_F1'; v.inputs['Scale'].default_value = 420
        nt.links.new(nt.nodes.new('ShaderNodeNewGeometry').outputs['Position'], v.inputs['Vector'])
        _bump(nt, b, v.outputs['Distance'], crinkle, .0009)
    return m


def metal(name, color, rough=.3, tarnish=None, brushed=0, spread=.27):
    m, nt, b = _nodes(name)
    b.inputs['Metallic'].default_value = 1
    col = _mix(nt, _range(nt, _noise(nt, 16, 7), .42, .72, 0, .7), color, tarnish or tuple(c * .45 for c in color))
    nt.links.new(col, b.inputs['Base Color'])
    nt.links.new(_range(nt, _noise(nt, 40, 6), .3, .75, rough - spread * .26, rough + spread * .74), b.inputs['Roughness'])
    if brushed: _bump(nt, b, _noise(nt, 300, 2), brushed, .0004)
    return m


def plain(name, color, rough=.5, coat=0, vary=.12, sss=0):
    m, nt, b = _nodes(name)
    nt.links.new(_mix(nt, _range(nt, _noise(nt, 26, 5), .35, .7, 0, 1), color, tuple(c * (1 - vary) for c in color)), b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .1
    return m


def glow(name, color, strength):
    m, nt, b = _nodes(name)
    b.inputs['Base Color'].default_value = (*(c * .2 for c in color), 1)
    b.inputs['Emission Color'].default_value = (*color, 1); b.inputs['Emission Strength'].default_value = strength
    return m


# ---- shapes ----
def place(o, m):
    o.matrix_world = m @ o.matrix_world
    return o


def label(name, lines, w, h, mat, depth=.0012, font='C:/Windows/Fonts/framd.ttf', fill=.86, gap=1.12):
    """Raised lettering lying in the u/v plane (reads from +v), centred on the origin, as large as w x h allows."""
    c = bpy.data.curves.new(name, 'FONT')
    c.body = '\n'.join(lines); c.size = 1; c.extrude = depth / 2; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.space_line = gap * .86
    c.font = bpy.data.fonts.load(font, check_existing=True); c.resolution_u = 3
    t = bpy.data.objects.new(name, c); kit.COL.objects.link(t)
    me = bpy.data.meshes.new_from_object(t)
    bpy.data.objects.remove(t)
    lo = [min(p.co[i] for p in me.vertices) for i in range(3)]; hi = [max(p.co[i] for p in me.vertices) for i in range(3)]
    k = min(w * fill / (hi[0] - lo[0]), h * fill / (hi[1] - lo[1]))
    me.transform(Matrix.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, 0)))
    me.transform(Matrix.Diagonal((k, k, 1, 1)))
    return add(name, me, mat)


def ribbon(name, pts, width, mat, along='u', thick=.0006):
    """A film strip through points (v, z) or (u, z), standing `width` wide along the third axis."""
    bm = bmesh.new(); rows = []
    for a, b, c in pts:
        q = (Vector(P(a, b, c)), Vector(P(a + width, b, c)) if along == 'u' else Vector(P(a, b + width, c)))
        rows.append([bm.verts.new(x) for x in q])
    for r, s in zip(rows, rows[1:]): bm.faces.new((r[0], r[1], s[1], s[0]))
    o = from_bm(name, bm, mat, smooth=True)
    k = o.modifiers.new('t', 'SOLIDIFY'); k.thickness = thick
    return o


def reel(name, r, w, mat, film=None, fill=.8, holes=5):
    """Pressed film reel around the u axis, centred on the origin: two flanges with round windows, a hub, wound film."""
    objs = []
    for side in (-1, 1):
        bm = bmesh.new()
        # outline with windows: a grid of rings, faces inside the windows left out, then thickened
        rings, seg = 34, 120
        def inside(rad, a):
            if .21 * r < rad < .24 * r or rad < .06 * r: return False
            for i in range(holes):
                q = 2 * math.pi * i / holes
                if math.hypot(rad * math.cos(a) - .60 * r * math.cos(q), rad * math.sin(a) - .60 * r * math.sin(q)) < .225 * r: return True
            return False
        vs = [[bm.verts.new((side * w / 2, r * k / rings * math.cos(2 * math.pi * j / seg), r * k / rings * math.sin(2 * math.pi * j / seg))) for j in range(seg)] for k in range(2, rings + 1)]
        for k in range(len(vs) - 1):
            for j in range(seg):
                rad, a = r * (k + 2.5) / rings, 2 * math.pi * (j + .5) / seg
                if not inside(rad, a): bm.faces.new((vs[k][j], vs[k + 1][j], vs[k + 1][(j + 1) % seg], vs[k][(j + 1) % seg]))
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
        # pull the stair-stepped window edges onto true circles
        for v in bm.verts:
            if any(len(e.link_faces) == 1 for e in v.link_edges):
                for i in range(holes):
                    q = 2 * math.pi * i / holes; c = Vector((v.co.x, .60 * r * math.cos(q), .60 * r * math.sin(q))); d = v.co - c
                    if d.length < .29 * r and v.co.yz.length < .97 * r: v.co = c + d.normalized() * .235 * r
        o = from_bm(name + str(side), bm, mat, smooth=False)
        k = o.modifiers.new('t', 'SOLIDIFY'); k.thickness = .0022
        k = o.modifiers.new('b', 'BEVEL'); k.width = .0007; k.segments = 1
        objs.append(o)
        rim = bpy.data.meshes.new('rim'); bm = bmesh.new()
        t = 48
        ring = [[bm.verts.new((side * w / 2 + .003 * math.cos(b), (r + .003 * math.sin(b)) * math.cos(a), (r + .003 * math.sin(b)) * math.sin(a)))
                 for b in [2 * math.pi * i / 6 for i in range(6)]] for a in [2 * math.pi * j / t for j in range(t)]]
        for j in range(t):
            for i in range(6): bm.faces.new((ring[j][i], ring[(j + 1) % t][i], ring[(j + 1) % t][(i + 1) % 6], ring[j][(i + 1) % 6]))
        bpy.data.meshes.remove(rim); objs.append(from_bm(name + 'rim', bm, mat, smooth=True))
    def drum(rad, ww, mt, seg=64):
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=rad, radius2=rad, depth=ww, matrix=Matrix.Rotation(math.pi / 2, 4, 'Y'))
        return from_bm(name + 'drum', bm, mt, smooth=True, bevel=.001, seg=1)
    objs += [drum(.21 * r, w * .98, mat), drum(.055 * r, w * 1.5, mat, 24)]
    if film: objs.append(drum(fill * r, w * .8, film, 96))
    return objs


def screw(u, v, z, mat, r=.004, up='z'):
    """A slotted screw head; up = the axis it faces ('z', 'u', '-u', 'v')."""
    d = {'z': (0, 0, 1), 'u': (1, 0, 0), '-u': (-1, 0, 0), 'v': (0, 1, 0), '-v': (0, -1, 0)}[up]
    return rod('screw', (u, v, z), (u + d[0] * r * .55, v + d[1] * r * .55, z + d[2] * r * .55), r, mat, seg=10, r2=r * .8)
