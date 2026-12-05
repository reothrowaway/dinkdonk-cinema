"""Build the owner's full bench-end fir and render registered room and alpha exposures."""
import json
import math
import random
import sys
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from xmas_geometry26 import Mesh,material,UP,RIGHT,TAU
from winter_render26 import Circuits,capture,setup
import winter_fix05

FOOT=(12.80,6.52)
RECT=(1104,630,360,411)
HEIGHT=3.20
RADIUS=.856
BASE=.015
FRONT=Vector((.707107,-.707107,0))

def guided(angle,r,z,margin=0.):
    """Keep projected lateral spread while training the rear tips to clear the wall and fixtures."""
    u=FOOT[0]+r*math.cos(angle);v=FOOT[1]+r*math.sin(angle)
    across=u-v
    # In the direction of view each tip can bend without shortening the apparent cone.
    lower=min(6.445+margin,12.651+margin-across)
    upper=min(12.80-margin-across,7.41-margin)
    v=min(upper,max(v,lower))
    u=across+v
    # Trained rear tips would otherwise end on a rising diagonal in this camera.
    # Let the lowest branches hang down toward the skirt, leaving their plan spread intact.
    if .16<z<.85:
        z=max(.07,z+min(.025,.40*(u+v-sum(FOOT)))*min(1,(.85-z)/.51))
    return Vector((u,-v,BASE+z))

def radius(z):
    return RADIUS*max(0.,min(1.,(2.94-z)/(2.94-.25)))

def spruce(col,rng,ink):
    body=Mesh();silk=Mesh();sprays=Mesh()
    dark,green,tips,soft=ink
    # Overlapping angular skirts close the core behind individually modeled boughs.
    for j in range(20):
        z=.26+j*.134
        r=radius(z)
        phase=j*2.400
        rows=[]
        for rr,h in [(.72,.12),(1.,0),(.89,.092),(.57,.181)]:
            row=[]
            for k in range(72):
                angle=TAU*k/72+phase
                scallop=.025*math.cos(12*angle+.7*j)+.014*math.sin(23*angle+1.1*j)
                row.append(guided(angle,r*(rr+scallop),z+h+.022*math.cos(12*angle+j)))
            rows.append(row)
        body.rings(rows,dark if j%3==0 else green)
        count=round(13+28*r/RADIUS)
        for k in range(count):
            angle=TAU*k/count+phase+rng.uniform(-.035,.035)
            length=r*rng.uniform(.967,1.015)
            end_z=z+rng.uniform(-.038,.017)
            # Five overlapping branchlets make gently drooping pads rather than exposed straight ribs.
            for branch in range(-2,3):
                a=angle+branch*.050/(.5+r)
                rr=length*(1.-abs(branch)*.07)
                points=[]
                for l in range(8):
                    t=l/7
                    p=guided(a+.025*math.sin(t*math.pi),rr*(.61+.39*t),
                             end_z+.105*(1-t)-.034*math.sin(t*math.pi)+.014*(branch%2))
                    points.append(p)
                tangent=Vector((-math.sin(a),-math.cos(a),0))
                for l,(p,q) in enumerate(zip(points,points[1:])):
                    t=l/7;width=(.027+.027*r)*(1-.68*t)
                    blade=green if (branch+j+l)%4 else soft
                    for sign in (-1,1):
                        # Broad inner leaves close the pad; fine divergent needles draw the ragged tips.
                        tip=q+tangent*(sign*width)-UP*.014
                        silk.add([p,p+tangent*(sign*width*.36)+UP*.008,tip,q+UP*.006],[(0,1,2),(0,2,3)],blade)
                        for m in range(3):
                            stem=p.lerp(q,(m+.2)/3)
                            dest=stem+(q-p)*(.84+.10*m)+tangent*(sign*width*(.77+.11*m))+UP*(.008-.007*m)
                            sprays.add([stem,stem+tangent*(sign*.0045),dest],[(0,1,2)],
                                       tips if (k+l+j+m)%5==0 else green if m%2 else soft)
    return [body.finish('Fir 06 | twenty modeled bough tiers',col),silk.finish('Fir 06 | feathered radial boughs',col),
            sprays.finish('Fir 06 | fine double-ranked needles',col)]

def needle_dye(meshes,image):
    for ob in meshes:
        me=ob.data
        uv=me.uv_layers.new(name='Fir 06 needle dye')
        xyz=np.empty((len(me.vertices),3),np.float32);me.vertices.foreach_get('co',xyz.ravel())
        side=(xyz[:,0]+xyz[:,1]-(FOOT[0]-FOOT[1]))/math.sqrt(2)
        height=xyz[:,2]-BASE
        rel=np.clip((height-.20)/2.75,0,1)
        coords=np.stack((np.clip(.5+side/(2*RADIUS*np.maximum(1-rel,.08)),.015,.985),rel),axis=1)
        ids=np.empty(len(me.loops),dtype=np.int32);me.loops.foreach_get('vertex_index',ids)
        uv.data.foreach_set('uv',np.asarray(coords[ids],dtype=np.float32).ravel())
    for mat in {m for ob in meshes for m in ob.data.materials}:
        nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF')
        coord=nt.nodes.new('ShaderNodeUVMap');coord.uv_map='Fir 06 needle dye'
        tex=nt.nodes.new('ShaderNodeTexImage');tex.image=image;nt.links.new(coord.outputs['UV'],tex.inputs[0])
        mix=nt.nodes.new('ShaderNodeMixRGB');mix.inputs[0].default_value=.60
        mix.inputs[1].default_value=bs.inputs['Base Color'].default_value[:]
        nt.links.new(tex.outputs['Color'],mix.inputs[2])
        for name in ('Base Color','Emission Color'):nt.links.new(mix.outputs[0],bs.inputs[name])
        bs.inputs['Emission Strength'].default_value=.29

def light(col,name,pos,watts,color,size):
    data=bpy.data.lights.new(name,'POINT');data.energy=watts;data.color=color;data.shadow_soft_size=size
    obj=bpy.data.objects.new(name,data);col.objects.link(obj);obj.location=pos;obj['cloud_group']='tree06_practical'
    return obj

def front_surface(meshes):
    deps=bpy.context.evaluated_depsgraph_get()
    trees=[BVHTree.FromObject(ob,deps) for ob in meshes]
    coords=[]
    for ob in meshes:
        p=np.empty((len(ob.data.vertices),3),np.float32);ob.data.vertices.foreach_get('co',p.ravel());coords.append(p)
    x,y,z=np.vstack(coords).T
    sx=900+60*(x+y);sy=350+30*(x-y)-73.484692*z
    lo=float(sy.min());height=float(np.ptp(sy))
    bounds=[]
    for row in np.linspace(lo,lo+height,128):
        hits=sx[np.abs(sy-row)<2.2]
        bounds.append(np.quantile(hits,[.012,.988]) if len(hits) else [1277,1277])
    direction=Vector((-73.484692/60,73.484692/60,-1)).normalized()
    def hit(q,t):
        y=lo+t*height;left,right=bounds[min(127,max(0,round(t*127)))]
        x=left+(right-left)*q
        s=(y-350+73.484692*6)/30;d=(x-900)/60
        start=Vector(((s+d)/2,(d-s)/2,6))
        hits=[tree.ray_cast(start,direction) for tree in trees]
        hits=[h for h in hits if h[0] is not None]
        return min(hits,key=lambda h:h[3])[0] if hits else None
    return hit,-direction

def decorate(col,rng,foliage,style=None):
    branches=Mesh();rings=Mesh();wire=Mesh();glass=Mesh();ornaments=Mesh();star=Mesh()
    dark=material('fir 06 braided spruce wire',(.012,.026,.014),.61)
    wire_brass=material('fir 06 ornament brass',(.69,.35,.055),.21,.66)
    velvet=material('fir 06 claret velvet',(.46,.005,.015),.85,.02,.08,.14)
    bark=material('fir 06 bark',(.089,.035,.01),.81)
    root=Vector((FOOT[0],-FOOT[1],BASE))
    branches.tube(root,root+UP*2.88,.059,.009,bark,14);branches.finish('Fir 06 | trunk',col)
    rows=[]
    for rr,z in [(.025,.121),(.19,.084),(.36,.040),(.42,.017),(.425,.012)]:
        row=[]
        for i in range(96):
            a=TAU*i/96
            row.append(guided(a,rr*(1+.030*math.sin(12*a)),z+.009*(1+math.cos(12*a))))
        rows.append(row)
    rings.rings(rows,velvet);rings.finish('Fir 06 | pleated red velvet skirt',col)
    # A long tapered string with approximately equal spacing per meter, including the back.
    colors=[(1,.55,.18),(1,.72,.40),(1,.37,.09),(1,.75,.45),(1,.61,.27),
            (1,.47,.12),(1,.76,.43),(1,.69,.34),(.91,.028,.009),(1,.65,.29),(.014,.34,.095),(1,.73,.41)]
    lenses=[material('fir 06 lit glass '+str(i),c,.21,.08,2.1 if i not in (8,10) else 1.7) for i,c in enumerate(colors)]
    filament=material('fir 06 hot tungsten',(1,.74,.38),.16,.06,4.6)
    pts=[];bulbs=115
    for i in range(2*bulbs-1):
        frac=i/(2*bulbs-2)
        t=(1.03-math.sqrt(1.03**2-frac*(1.03**2-.18**2)))/.85
        a=TAU*(7.35*t+.07)
        z=.31+t*2.45+.063*math.sin(3*a+.3)*(1.-.7*t)
        r=radius(z)+.017+.013*math.cos(2*a+.5)
        p=guided(a,r,z,.032)
        pts.append(p)
        if i%2:continue
        n=i//2;idx=(7*n+n//12)%12
        s=(.018+.006*(1-t))*rng.uniform(.89,1.06)
        glass.oval(p,(s,s,s*1.14),lenses[idx],10,6)
        glass.oval(p+FRONT*s*.62+UP*.003,(s*.42,s*.42,s*.44),filament,8,4)
        if n%31==1 and z<1.6:
            light(col,'Fir 06 | low tungsten bounce',p+FRONT*.046,4.6,(1,.46,.15),.12)
    wire.line(pts,.004,dark,5)
    hit,toward=front_surface(foliage)
    needles=Mesh()
    shades=[material('fir 06 face needle '+str(i),c,.75,.03,.20) for i,c in enumerate(
        [(.025,.079,.031),(.043,.112,.036),(.074,.15,.051),(.081,.138,.074)])]
    for i in range(2250):
        q=rng.uniform(.023,.977);t=rng.uniform(.026,.973);at=hit(q,t)
        if at is None:continue
        axis=(RIGHT*(q-.5)*1.5-UP*rng.uniform(.31,.82)+toward*.26).normalized()
        side=toward.cross(axis).normalized();length=rng.uniform(.032,.086)
        for j in range(7):
            twig=at+toward*.017+axis*length*j/8
            for sign in (-1,1):
                end=twig+axis*length*.46+side*(sign*length*(.31-.025*j))
                needles.add([twig,twig+side*sign*.0049,end],[(0,1,2)],shades[(i+j)%4])
    needles.finish('Fir 06 | foreground needle tips',col)
    def surface_point(q,t):
        for shift in (0,-.013,.013,-.025,.025):
            p=hit(min(.985,max(.015,q+shift)),t)
            if p is not None:return p
        return None
    nfront=0
    for j,count in enumerate((5,8,11,14,18,21,25,30,34,39)):
        previous=None
        for i in range(count):
            q=.035+.93*(i+rng.uniform(-.24,.24))/(count-1)
            t=.055+.094*j+.050*math.sin(math.pi*q+.43*j)+.045*(q-.5)*(-1)**j+rng.uniform(-.016,.016)
            at=surface_point(q,t)
            if at is None:previous=None;continue
            s=rng.uniform(.016,.029)*(.83+t*.19)
            p=at+toward*(s+.014)
            if previous is not None:wire.tube(previous,p,.0029,.0029,dark,5)
            previous=p
            glass.oval(p,(s,s,s*1.22),lenses[(7*i+3*j)%12],12,7)
            glass.oval(p+toward*s*.76,(s*.36,s*.36,s*.40),filament,8,4)
            nfront+=1
    if style:nfront+=style.extra_lamps(glass,surface_point,toward,rng)
    wire.finish('Fir 06 | spiral cable',col)
    lens_object=glass.finish('Fir 06 | blown and filament lamps',col)
    lens_object['bulbs']=bulbs+nfront
    red=material('fir 06 red lacquer',(.63,.004,.012),.19,.58)
    gold=material('fir 06 mirrored champagne gold',(.83,.38,.045),.20,.67)
    for m in (red,gold):
        bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Coat Weight'].default_value=.55;bs.inputs['Coat Roughness'].default_value=.09
    # A staggered front and back layout keeps the larger baubles individually legible.
    n=0
    for j,(z0,count) in enumerate([(.44,3),(.79,2),(1.16,2),(1.52,1),(1.91,1),(2.28,1)]):
        for i in range(count):
            angle=TAU*(i/count+.129*j+.064)
            z=z0+.065*math.sin(1.7*i+.8*j);r=.100-.013*j+.010*(i%2)
            center=guided(angle,radius(z)+.018,z,r+.003)
            ornaments.oval(center,(r,r,r*1.035),gold if n%3==1 else red,24,14)
            ornaments.tube(center+UP*r*.91,center+UP*(r+.025),r*.23,r*.25,wire_brass,10)
            ornaments.tube(center+UP*(r+.022),center+UP*(r+.062),.004,.003,wire_brass,8)
            n+=1
    for j,(t0,qs) in enumerate([(.17,[.59]),(.31,[.28,.75]),(.44,[.13,.53,.85]),
           (.57,[.28,.67,.91]),(.69,[.14,.46,.78]),(.81,[.12,.34,.62,.86]),(.91,[.08,.27,.54,.75,.90])]):
        for i,q in enumerate(qs):
            t=t0+.026*math.sin(i*2.7+j);p=surface_point(q,t)
            if p is None:continue
            rr=(.060+.041*t)*rng.uniform(.89,1.10)
            center=p+toward*(rr*.78+.015)
            ornaments.oval(center,(rr,rr,rr*1.04),gold if n%3==1 else red,28,16)
            ornaments.tube(center+UP*(rr*.92),center+UP*(rr+.017),rr*.23,rr*.24,wire_brass,10)
            ornaments.tube(center+UP*(rr+.017),center+UP*(rr+.052),.0035,.0035,wire_brass,8)
            n+=1
    if style:n+=style.extra_ornaments(ornaments,surface_point,toward,wire_brass,rng)
    baubles=ornaments.finish('Fir 06 | blown ornaments on branch tips',col)
    baubles.data.polygons.foreach_set('use_smooth',np.ones(len(baubles.data.polygons),bool));baubles['baubles']=n
    bright=material('fir 06 star gold light',(1,.54,.085),.19,.34,1.7)
    facet=material('fir 06 star folded gold',(.91,.26,.022),.24,.55,.47)
    center=root+UP*(HEIGHT-.221)
    contour=[center+(RIGHT*math.sin(i*TAU/10)+UP*math.cos(i*TAU/10))*(.221 if i%2==0 else .094) for i in range(10)]
    for i,p in enumerate(contour):
        star.add([center+FRONT*.067,p,contour[(i+1)%10]],[(0,1,2)],bright if i%2==0 else facet)
        star.add([center-FRONT*.045,contour[(i+1)%10],p],[(0,1,2)],facet)
    topper=star.finish('Fir 06 | luminous folded five-point topper',col)
    assert abs(max(v.co.z for v in topper.data.vertices)-BASE-HEIGHT)<1e-5
    # These real practicals illuminate the nearby floor and the bench even in the mesh-free camera exposure.
    for a in (.37,1.45,2.65,4.1,5.25):
        point=guided(a,.49,.30,.045)
        light(col,'Fir 06 | lower skirt warm spill',point,10.,(1,.43,.115),.20)
    light(col,'Fir 06 | topper reflection',center+FRONT*.08,3.8,(1,.62,.22),.15)
    key=light(col,'Fir 06 | soft room bounce on needles',root+toward*2.65+UP*1.64,125,(1,.84,.63),1.2)
    key.light_linking.receiver_collection=col

def build(sc,dye_file,style=None):
    old=bpy.data.collections['Christmas | bench-end fir']
    for ob in list(old.objects):bpy.data.objects.remove(ob,do_unlink=True)
    col=bpy.data.collections.new('Christmas | tree06 bench-end fir');sc.collection.children.link(col)
    rng=random.Random(260612)
    mats=[material('fir 06 '+name,c,.78,.025,0,.14) for name,c in [
        ('shadow needles',(.012,.034,.013)),('spruce',(.021,.071,.025)),('fresh tips',(.052,.126,.041)),('blue green',(.027,.083,.045))]]
    foliage=(style.spruce if style else spruce)(col,rng,mats)
    dye=bpy.data.images.load(str(dye_file));dye.pack();needle_dye(foliage,dye)
    bpy.context.view_layer.update()
    decorate(col,rng,foliage,style)
    if style:style.finish(col)
    for obj in col.objects:
        if obj.type=='MESH':obj['cloud_group']='xmas_tree'
    bpy.context.view_layer.update()
    return col

def export(col,dest):
    xyz=[];tri=[];n=0
    for ob in col.objects:
        if ob.type!='MESH':continue
        me=ob.data;me.calc_loop_triangles()
        a=np.empty((len(me.vertices),3),dtype=np.float32);me.vertices.foreach_get('co',a.ravel())
        t=np.empty((len(me.loop_triangles),3),dtype=np.int32);me.loop_triangles.foreach_get('vertices',t.ravel())
        xyz.append(a);tri.append(t+n);n+=len(a)
    np.savez_compressed(dest/'mesh.npz',xyz=np.vstack(xyz),tri=np.vstack(tri),foot=FOOT)
    bpy.data.libraries.write(str(dest/'fir06.blend'),{col},compress=True,fake_user=True)

def render():
    mode=sys.argv[-1];sc=bpy.context.scene
    meta=json.loads((HERE/'production.json').read_bytes())['brief104']
    setup(sc);winter_fix05.apply(sc,meta)
    col=build(sc,HERE/'spruce-dye.png');room=Circuits(sc,meta);room.set(0)
    folder=HERE/'result';times={}
    def frame(name,samples=224):
        times[name]=capture(sc,name,folder,3840,samples,RECT)
    for ob in sc.objects:
        if ob.get('cloud_group')=='xmas_festoon':ob.hide_render=True
    if mode=='exterior':
        for ob in col.objects:
            if ob.type=='MESH':ob.visible_camera=False
        frame('lit-base')
        for ob in col.objects:
            if ob.type=='LIGHT':ob.hide_render=True
        for mat in {m for obj in col.objects if obj.type=='MESH' for m in obj.data.materials}:
            for node in mat.node_tree.nodes:
                if node.type=='BSDF_PRINCIPLED':node.inputs['Emission Strength'].default_value=0
        frame('shadow-only')
        for ob in col.objects:ob.hide_render=True
        frame('empty-base')
    else:
        export(col,folder)
        for ob in sc.objects:
            if ob.type in winter_fix05.DRAW and ob.get('cloud_group')!='xmas_tree':ob.is_holdout=True
        sc.render.film_transparent=True;sc.render.image_settings.color_mode='RGBA'
        frame('fir-holdout')
        for ob in sc.objects:
            if ob.type in winter_fix05.DRAW and ob.get('cloud_group')!='xmas_tree':
                ob.visible_camera=False;ob.is_holdout=False
        frame('fir-isolated',112)
    (folder/(mode+'.json')).write_text(json.dumps({'times':times,'rect':RECT,'foot':FOOT,'height':HEIGHT,
        'bulbs':sum(o.get('bulbs',0) for o in col.objects),'baubles':sum(o.get('baubles',0) for o in col.objects),
        'star_diameter':.442,'practicals':[o.name for o in col.objects if o.type=='LIGHT']},indent=2))
if __name__=='__main__':render()
