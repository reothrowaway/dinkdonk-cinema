"""Construct the editable, fixed-camera revision 09 draft from frozen final08.blend."""
import json
import math
import random
import sys
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector

ART=Path(__file__).resolve().parent
OUT=ART/'xmas/rev09'
sys.path.insert(0,str(ART))
import winter09_props as props
from winter_render26 import setup, capture
from xmas_geometry26 import material

RING=(12.45,6.95)
RADIUS=.435
SOLDIERS=[(3.60,.30),(7.18,.29)]
HANG=[(68,207,.29),(106,236,.36),(161,266,.48),(192,286,.32)]
def sill_z(x,y):
    # Do not project into the masonry behind the lintel. Its south face is y=-8.74.
    return (-8.82-screen(x,y,0)[1])/(screen(x,y,1)[1]-screen(x,y,0)[1])

def screen(x,y,z):
    diff=(x*1.5-900)/60
    total=(y*1.5-350+73.484692*z)/30
    return ((total+diff)/2,-(total-diff)/2,z)

def make(coll,p,name,builder,loc,heading=0,group=None,scale=1):
    m=props.Prop(p);builder(m)
    ob=m.finish(name,coll);ob.location=loc;ob.rotation_euler.z=heading
    ob.scale=(scale,)*3
    if group:ob['cloud_group']=group
    return ob

def lamp(coll,name,xyz,energy,color,radius):
    light=bpy.data.lights.new(name,'POINT')
    light.color=color;light.energy=energy;light.shadow_soft_size=radius
    o=bpy.data.objects.new(name,light);coll.objects.link(o);o.location=xyz

def trim_faces(o,predicate):
    bm=bmesh.new();bm.from_mesh(o.data)
    excess=[f for f in bm.faces if predicate(o.matrix_world@f.calc_center_median())]
    bmesh.ops.delete(bm,geom=excess,context='FACES')
    bm.to_mesh(o.data);bm.free()

def relight(sc,c,p):
    burgundy=material('09 woven oxblood carpet',(.14,.017,.024),.9,0,.10,.72)
    nt=burgundy.node_tree
    fibers=nt.nodes.new('ShaderNodeTexNoise')
    nt.links.new(nt.nodes.new('ShaderNodeNewGeometry').outputs['Position'],fibers.inputs['Vector'])
    fibers.inputs['Scale'].default_value=54
    dye=nt.nodes.new('ShaderNodeValToRGB')
    dye.color_ramp.elements[0].color=(.033,.005,.009,1)
    dye.color_ramp.elements[1].color=(.17,.029,.045,1)
    nt.links.new(fibers.outputs['Fac'],dye.inputs[0])
    nt.links.new(dye.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color'])
    warm=(1,.54,.24)
    brick=material('09 exposed cinema masonry',(.19,.076,.045),.92)
    nodes=brick.node_tree.nodes;links=brick.node_tree.links
    xyz=nodes.new('ShaderNodeSeparateXYZ');links.new(nodes.new('ShaderNodeNewGeometry').outputs['Position'],xyz.inputs[0])
    uv=nodes.new('ShaderNodeCombineXYZ');links.new(xyz.outputs['Y'],uv.inputs[0]);links.new(xyz.outputs['Z'],uv.inputs[1])
    bond=nodes.new('ShaderNodeTexBrick');links.new(uv.outputs[0],bond.inputs[0])
    for k,v in [('Color1',(.155,.076,.046,1)),('Color2',(.27,.105,.061,1)),('Mortar',(.12,.092,.075,1)),('Scale',2.1),('Mortar Size',.009),('Brick Width',.62),('Row Height',.24)]:bond.inputs[k].default_value=v
    links.new(bond.outputs['Color'],nodes['Principled BSDF'].inputs['Base Color'])
    old_receivers=bpy.data.collections.new('09 | fir practical receivers')
    for o in sc.objects:
        if o.type in ('MESH','CURVE','FONT'):old_receivers.objects.link(o)
    for o in list(sc.objects):
        n=o.name
        g=o.get('cloud_group','')
        if g=='xmas_tree' and o.type=='MESH':
            o.visible_camera=True
            # Clear toy headroom below the lowest front branches and velvet.
            if 'trunk' not in n:
                for vert in o.data.vertices:
                    u,y,z=vert.co
                    if z<.92:
                        w=max(0,1-z/.92)
                        vert.co.x-=.21*w
                        vert.co.y+=.20*w
                        if 'velvet' not in n:vert.co.z+=.20*w
        if g=='xmas_festoon':
            o.hide_render=False
            o.location+=sc.camera.matrix_world.to_quaternion()@Vector((0,0,3.8))
            o.visible_shadow=False
        if g in ('corridor_standee_1','corridor_standee_2') or n.startswith(('twined pine','door jamb lights','door transom','evergreen concession valance','scalloped fir, glass baubles and fairy lights.003','scalloped fir, glass baubles and fairy lights.005','wet-track reflection | magenta','wet-track reflection | cyan')):
            o.hide_render=True
        if o.hide_render:continue
        if o.type=='LIGHT':
            loc=o.matrix_world.translation; color=o.data.color
            if (n.startswith(('Fir 06 |','07 |')) and 'spill' in n.lower()) or n.startswith('07 | amber light'):
                if not o.light_linking.receiver_collection:o.light_linking.receiver_collection=old_receivers
                o.data.energy*=.64
            if (0<loc.x<14 and -10.6<loc.y<.3 and loc.z<5.4 and
                    (color.b>color.g*1.12 or color.b>color.r*1.12 or color.g>color.r*1.2)):
                o.data=o.data.copy();o.data.color=warm
            continue
        if o.type!='MESH':continue
        if n=='D3 continuous apartment party-wall extension':
            for slot in o.material_slots:slot.material=brick
        if n in ('Main lobby carpet','Left corridor carpet','Right corridor carpet','P10 corridor carpet runner'):
            for slot in o.material_slots:slot.material=burgundy
        if n.startswith(('scalloped fir, glass baubles and fairy lights','folded velvet loop','notched ribbon tail','rear fascia','individual warm miniature bulb lenses','individually mounted Christmas glass')):
            trim_faces(o,lambda q: (q.z>2.65 and ((abs(q.x)<.35 and q.y < -4.55) or (q.y>-.36 and q.x>13.05))) or (1.1<q.z<2.8 and 2.8<q.x<4.7 and -4.85<q.y<-4.3))
        if g=='xmas_festoon' or n in ('four window lamp strings','05 | saturated C9 glass') or 'C9' in n:
            for slot in o.material_slots:
                if slot.material and any(k in slot.material.name.lower() for k in ('c9','lens','glass','filament','bulb')):slot.material=p['lamp']
    for i,(x,y,z,power) in enumerate([(4.3,-5.7,1.8,86),(4.4,-7.4,1.5,83),(6.1,-3.9,2,86),(8.4,-3.9,2,94),(10.7,-3.9,1.9,86),(5.4,-7.9,2.1,84),(8.4,-7.4,2.3,112),(9.75,-9.6,1.55,77),(3.8,-1.4,2.6,77),(8,-1.4,2.5,76),(11.3,-1.2,2.6,82)]):
        lamp(c,'09 | tungsten practical %02d'%i,(x,y,z),power,(1,.46,.17),.54)
    for i,(x,y) in enumerate([(1047,76),(1158,117)]):
        u,v,z=screen(x,y,3.52)
        lamp(c,'09 | billboard spill on roof '+str(i),(u+.62,v-.72,z+1.57),50,(1,.68,.39),.72)

def fixtures(c,p):
    for i,(u,v) in enumerate(SOLDIERS):
        o=make(c,p,'09 | nutcracker '+str(i+1),props.soldier,(u,-v,.014),.34,'corridor_standee_'+str(i+1),1.09)
        if i:o.scale.x*=.88
    def track(m):
        for r in [RADIUS-.060,RADIUS+.060]:
            m.wire([(r*math.cos(i*math.tau/120),r*math.sin(i*math.tau/120),.027) for i in range(121)],.012,'gold')
        for i in range(55):
            a=math.tau*i/55;d=Vector((math.cos(a),math.sin(a),0))
            m.rod(d*(RADIUS-.092)+Vector((0,0,.013)),d*(RADIUS+.092)+Vector((0,0,.013)),.023,'wood',n=5)
    make(c,p,'09 | circular track and ties',track,(RING[0],-RING[1],.008))
    for i,(dx,dy,w,h,col) in enumerate([(-.19,-.17,.20,.21,'red'),(-.04,-.26,.14,.19,'green'),(.13,-.19,.18,.23,'red'),(.24,-.064,.15,.25,'green'),(.25,.10,.15,.18,'red')]):
        make(c,p,'09 | wrapped parcel '+str(i),lambda m:props.present(m,w,h,col),(RING[0]+dx,-RING[1]+dy,.028),i*.38,'xmas_tree')
    make(c,p,'09 | ticket counter snow globe',props.globe,(4.16,-5.32,.603),scale=1.27)
    for i in range(7):
        x=[3.04,4.14,5.90,7.15,8.98,10.18,11.91][i];z=2.63-[.06,.24,.0,.20,.02,.22,.07][i]
        def pendant(m):
            m.rod((0,0,.21),(0,0,3.10-z),.008,'gold')
            if i%2==0:
                pts=[]
                for j in range(11):
                    a=math.pi*.5+j*math.pi/5;r=.205 if j%2==0 else .089
                    pts.append((r*math.cos(a),0,r*math.sin(a)))
                m.wire(pts,.017,'lamp')
            else:
                for j in range(6):
                    a=j*math.tau/6;d=Vector((math.cos(a),0,math.sin(a)));s=Vector((-d.z,0,d.x))
                    m.rod((0,0,0),d*.182,.011,'lamp')
                    for side in (-1,1):m.rod(d*.103,d*.142+s*.041*side,.009,'lamp')
        make(c,p,'09 | suspended '+('star ' if i%2==0 else 'snow crystal ')+str(i),pendant,(x,-.20,z))
    def baubles(m):
        pts=[]
        for i in range(73):
            x=i*.101;drop=.078*abs(math.sin(i*math.pi/16))
            pts.append((x,0,-drop))
            if i%3==0:
                rr=.052 if i%6 else .076
                m.egg((x,-.012,-drop-rr), (rr,rr,rr*1.04),'gold' if i%2 else 'red')
                m.disc(x,-.012,-drop-.017,.018,.02,'gold')
            else:m.egg((x,-.016,-drop),(.023,.021,.022),'lamp')
        m.wire(pts,.013,'green')
    make(c,p,'09 | baubles and fairy lights',baubles,(5.29,-3.87,1.71))
    for i in range(34):
        x=40+i*5.0
        if min(abs(x-h[0]) for h in HANG)<6:continue
        y=193+(x-40)*.65
        make(c,p,'09 | static sill ice %02d'%i,lambda m:props.icicle(m,.11+.095*(1+math.sin(i*4.2))),screen(x,y,sill_z(x,y)))
    for kind,a in [('engine',.14),('coach',-.76),('caboose',-1.66)]:
        make(c,p,'09 | train '+kind,lambda m:props.train(m,kind),(RING[0]+RADIUS*math.cos(a),-RING[1]+RADIUS*math.sin(a),.039),a+math.pi/2,'09_train')
    for i,(x,y) in enumerate([(1036,73),(1073,81)]):
        make(c,p,'09 | reindeer '+str(i),props.deer,screen(x,y,3.52),-2.63,'09_deer',.87)
    make(c,p,'09 | rooftop sleigh',props.sleigh,screen(1143,112,3.52),math.pi*.96,scale=1.17)
    def traces(m):
        for x,y in [(1036,73),(1073,81)]:
            a=Vector(screen(x,y,3.52))+Vector((.12,0,.63))
            b=Vector(screen(1143,112,3.52))+Vector((-.20,-.06,.28))
            m.wire([a.lerp(b,k/22)-Vector((0,0,.11*math.sin(math.pi*k/22))) for k in range(23)],.011,'wood')
    make(c,p,'09 | leather sleigh traces',traces,(0,0,0))
    make(c,p,'09 | rooftop toy sack',props.sack,screen(1184,126,3.52),scale=1.24)
    make(c,p,'09 | rooftop Santa',lambda m:props.santa(m,0,'rummage'),screen(1170,120,3.52),1.13,'09_santa',.91)
    make(c,p,'09 | street snowman',props.snowman,(5.40,-11,.035),.31,'09_snowman',.94)
    for i,(x,y,l) in enumerate(HANG):
        make(c,p,'09 | falling icicle '+str(i),lambda m:props.icicle(m,l),screen(x,y,sill_z(x,y)),0,'09_icicle')

def main():
    sc=bpy.context.scene;setup(sc)
    c=bpy.data.collections.new('Revision 09 | viewer Christmas');sc.collection.children.link(c)
    p=props.finishes();relight(sc,c,p);fixtures(c,p)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'lobby09.blend'),compress=True)
    capture(sc,'beauty',OUT,1280,128)

if __name__=='__main__':main()
