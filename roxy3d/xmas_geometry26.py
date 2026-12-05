"""Editable component meshes for the Christmas room drafts. Coordinates use Blender world space."""
import math
import random

import bpy
from mathutils import Vector

TAU = math.tau
RNG = random.Random(261225)
UP = Vector((0, 0, 1))
RIGHT = Vector((.707107, .707107, 0))


def material(name, color, rough=.55, metal=0, glow=0, grain=0):
    name = 'Christmas | ' + name
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value = (*color, 1)
    p.inputs['Metallic'].default_value = metal
    p.inputs['Roughness'].default_value = rough
    p.inputs['Emission Color'].default_value = (*color, 1)
    p.inputs['Emission Strength'].default_value = glow
    if grain:
        noise = m.node_tree.nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value = 110
        bump = m.node_tree.nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value = grain
        bump.inputs['Distance'].default_value = .004
        m.node_tree.links.new(noise.outputs['Fac'], bump.inputs['Height'])
        m.node_tree.links.new(bump.outputs['Normal'], p.inputs['Normal'])
    m.diffuse_color = (*color, 1)
    return m


def palette():
    return dict(pine=material('balsam shadow', (.013,.078,.028), glow=.24),
                tips=material('new spruce tips', (.037,.148,.055), glow=.22),
                bark=material('bark', (.12,.05,.018)),
                red=material('cranberry velvet', (.43,.011,.028), glow=.16, grain=.36),
                gold=material('old gold satin', (.75,.41,.075), .29,.56,.20),
                silver=material('silver lametta', (.58,.56,.48), .27,.72,.26),
                glass=material('red glass bauble', (.55,.011,.022), .17,.42,.18),
                ivory=material('ivory sherpa', (.86,.77,.62), .84,0,.18,.72),
                amber=material('steady amber filament', (.98,.48,.12), .28,.08,2),
                cord=material('twisted green cable', (.012,.026,.014)))


class Mesh:
    """Accumulate primitives in one editable mesh per component."""
    def __init__(self):
        self.verts, self.faces, self.indices, self.mats = [], [], [], []

    def add(self, pts, faces, mat):
        start = len(self.verts)
        self.verts.extend(pts)
        if mat not in self.mats:
            self.mats.append(mat)
        idx = self.mats.index(mat)
        for face in faces:
            self.faces.append(tuple(start+i for i in face))
            self.indices.append(idx)

    def rings(self, rows, mat):
        n = len(rows[0])
        faces = [(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)
                 for j in range(len(rows)-1) for i in range(n)]
        faces.extend([tuple(reversed(range(n))),tuple(range((len(rows)-1)*n,len(rows)*n))])
        self.add([p for row in rows for p in row], faces, mat)

    def tube(self, a, b, ra, rb, mat, sides=7):
        a,b = Vector(a),Vector(b)
        axis = (b-a).normalized()
        x = axis.orthogonal().normalized()
        y = axis.cross(x)
        self.rings([[c+r*(x*math.cos(TAU*i/sides)+y*math.sin(TAU*i/sides))
                     for i in range(sides)] for c,r in [(a,ra),(b,rb)]], mat)

    def oval(self, c, radii, mat, n=12, bands=7):
        c = Vector(c)
        self.rings([[c+Vector((radii[0]*math.cos(t)*math.cos(TAU*i/n),
                               radii[1]*math.cos(t)*math.sin(TAU*i/n),radii[2]*math.sin(t)))
                     for i in range(n)] for t in [-1.565+3.13*j/bands for j in range(bands+1)]],mat)

    def line(self, pts, radius, mat, sides=6):
        for a,b in zip(pts,pts[1:]):
            self.tube(a,b,radius,radius,mat,sides)

    def box(self, c, size, mat):
        c = Vector(c)
        self.rings([[c+Vector((i*size[0]/2,j*size[1]/2,k*size[2]/2))
                     for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]] for k in [-1,1]],mat)

    def finish(self, name, coll):
        data = bpy.data.meshes.new(name)
        data.from_pydata(self.verts, [], self.faces)
        for mat in self.mats:
            data.materials.append(mat)
        data.polygons.foreach_set('material_index', self.indices)
        data.update()
        obj = bpy.data.objects.new(name, data)
        coll.objects.link(obj)
        return obj


def bough(mesh, a, b, width, p):
    """A drooping branch with paired leafy sprays and a visibly ragged silhouette."""
    a,b = Vector(a),Vector(b)
    d = b-a
    side = d.cross(UP)
    if side.length < .0001:
        side = RIGHT.copy()
    side.normalize()
    mid = a+d*.55-UP*width*.38
    mesh.tube(a,mid,width*.16,width*.11,p['pine'],5)
    mesh.tube(mid,b,width*.10,.0008,p['tips'],4)
    for i in range(7):
        t = i/8
        pos = a+d*t-UP*(math.sin(t*math.pi)*width*.36)
        spread = width*(1-.63*t)
        for sign in [-1,1]:
            tip = pos+sign*spread*side+d*.29+UP*spread*RNG.uniform(.04,.44)
            mesh.add([pos, pos+sign*.44*spread*side-d*.035, tip,
                      pos+d*.18+UP*spread*.23], [(0,1,2),(0,2,3)],p['tips' if i%3==0 else 'pine'])


def tree(coll, p, foot, radius, height):
    foot = Vector(foot)
    trunk, foliage, trim = Mesh(), Mesh(), Mesh()
    trunk.box(foot+UP*.044,(radius*1.04,radius*1.04,.086),p['gold'])
    trunk.tube(foot,foot+UP*(height*.91),.046,.009,p['bark'],12)
    for layer in range(19):
        t = layer/19
        length = radius*(1-t)**.70
        h = height*(.13+.79*t)
        for j in range(12):
            angle = TAU*(j/12+layer*.063+RNG.uniform(-.015,.015))
            outward = Vector((math.cos(angle),math.sin(angle),0))
            a = foot+UP*h
            tip = a+outward*length*RNG.uniform(.89,1.02)-UP*(height*(.055-.033*t))
            bough(foliage,a,tip,length*.39,p)
    pts = []
    for i in range(160):
        t = i/159
        angle = TAU*3.35*t
        rr = radius*(1-t)**.71*1.01
        points = foot+Vector((rr*math.cos(angle),rr*math.sin(angle),height*(.13+.77*t)))
        pts.append(points)
        if i%4==0:
            trim.oval(points,(.011,.011,.014),p['amber'],8,4)
        if i%7==0:
            rad = .019+.011*(1-t)
            trim.oval(points-UP*.027,(rad,rad,rad),p['glass' if i%2 else 'gold'])
    trim.line(pts,.0075,p['silver'])
    center = foot+UP*(height-.047)
    size = .064
    outline = [center+(RIGHT*math.sin(i*TAU/10)+UP*math.cos(i*TAU/10))*size*(.40 if i%2 else 1)
               for i in range(10)]
    trim.add(outline+[center+Vector((.008,-.008,.001))], [(10,i,(i+1)%10) for i in range(10)],p['gold'])
    for mesh,name in [(trunk,'tree stand and trunk'),(foliage,'fir branch tiers'),(trim,'star, tinsel and glass ornaments')]:
        mesh.finish(name,coll)


def foliage_run(mesh, pts, width, p, bulbs=True):
    mesh.line(pts,width*.35,p['pine'])
    for a,b in zip(pts,pts[1:]):
        d = b-a
        axis = d.normalized()
        side = axis.orthogonal().normalized()
        for i in range(4):
            an = RNG.random()*TAU
            normal = side*math.cos(an)+axis.cross(side)*math.sin(an)
            start = a+d*(i/4)
            bough(mesh,start,start+normal*width+d*.85,width*.44,p)
    if bulbs:
        for k,pos in enumerate(pts[::5]):
            mesh.oval(pos+Vector((.018,-.021,.001)),(.016,.016,.024),
                      p['amber' if k%4 else 'glass'],8,4)


def garland(coll,p,a,b,sag,width,name,bulbs=True):
    a,b = Vector(a),Vector(b)
    n = max(10,round((b-a).length/.055))
    pts = [a.lerp(b,i/n)-UP*(sag*math.sin(math.pi*i/n)) for i in range(n+1)]
    mesh = Mesh()
    foliage_run(mesh,pts,width,p,bulbs)
    return mesh.finish(name,coll)


def wreath(coll,p,c,r,horizontal):
    c,x = Vector(c),Vector(horizontal)
    mesh = Mesh()
    pts = [c+(math.cos(TAU*i/48)*x+math.sin(TAU*i/48)*UP)*r for i in range(49)]
    foliage_run(mesh,pts,r*.255,p,False)
    front = x.cross(UP)*r*.14
    center = c+UP*(r*.83)+front
    for sign in [-1,1]:
        sx = x*sign*r
        mesh.add([center,center+sx*.62+UP*r*.24,center+sx*.56-UP*r*.19,
                  center+sx*.29-UP*r*.70,center+sx*.07-UP*r*.57],
                 [(0,1,2),(0,3,4)],p['red'])
    mesh.oval(center,(r*.16,r*.16,r*.15),p['red'])
    for i in [3,9,24,32,39]:
        mesh.oval(pts[i]+front,(r*.12,)*3,p['glass'])
    return mesh.finish('pine wreath and crimson ribbon',coll)


def gift(mesh,p,c,s=.18):
    c=Vector(c)
    h=s*.8
    wrap=material('matte oxblood gift wrap',(.25,.008,.018),.84,0,.12,.3)
    mesh.box(c+UP*h/2,(s,s*.89,h),wrap)
    mesh.box(c+UP*h*.90,(s*1.015,s*.91,h*.22),wrap)
    mesh.box(c+UP*h/2,(s*.13,s*.914,h+.004),p['gold'])
    mesh.box(c+UP*h/2,(s*1.020,s*.13,h+.005),p['gold'])
    for side in [-1,1]:
        pts=[c+UP*(h+.006)+Vector((side*s*.17*(1-math.cos(TAU*i/24)),
                                   s*.055*math.sin(TAU*i/24),s*(.16*(1-math.cos(TAU*i/24))/2+.076*math.sin(TAU*i/24))))
             for i in range(25)]
        for a,b in zip(pts,pts[1:]):
            edge=Vector((0,s*.049,0))
            mesh.add([a-edge,b-edge,b+edge,a+edge],[(0,1,2,3)],p['gold'])
        mesh.add([c+UP*(h+.008)+Vector((0,0,0)),c+UP*(h+.008)+Vector((side*s*.22,-s*.30,0)),
                  c+UP*(h+.008)+Vector((side*s*.16,-s*.205,0)),c+UP*(h+.008)+Vector((side*s*.075,-s*.275,0))],
                 [(0,1,2,3)],p['gold'])
    mesh.oval(c+UP*(h+.012),(s*.08,s*.07,s*.055),p['gold'])
