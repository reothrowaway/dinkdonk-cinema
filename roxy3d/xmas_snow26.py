"""Settled snow volumes and festival dressing on the exterior and lobby fittings."""
import math
import random

import bpy
from mathutils import Vector

from xmas_geometry26 import Mesh, UP, material
from xmas_projection26 import Paint


def snow_caps(scene,painter,coll):
    powder=painter.shader('packed powder')
    rng=random.Random(3012)
    for name in ['roof','cap']:
        old=scene.objects['snow caught on '+name]
        mound=Mesh()
        ice=Mesh()
        frozen=material('translucent icicle',(.60,.76,.92),.20,.12,.19)
        for f in old.data.polygons:
            pts=[old.matrix_world@old.data.vertices[i].co for i in f.vertices]
            center=sum(pts,Vector())/len(pts)
            # Round the perimeter with four rings; the smaller top ring lofts into the pillow.
            depth=min(.205 if name=='roof' else .115,math.sqrt(f.area)*.28)
            if depth<.022:
                continue
            rim=[]
            for a,b in zip(pts,pts[1:]+pts[:1]):
                n=max(1,min(85,math.ceil((a-b).length/.21)))
                for i in range(n):
                    q=a.lerp(b,i/n)
                    outward=q-center
                    outward.z=0
                    irregular=math.sin(q.x*5.7+q.y*2)+.55*math.sin(q.y*8.9)
                    q+=outward.normalized()*depth*(.18+.13*irregular)
                    rim.append(q)
                    if i%2==0 and rng.random()<.38 and (a-b).length>.25:
                        tip=q-UP*(depth*rng.uniform(.25,1.8))
                        ice.tube(tip,q+UP*depth*.04,.003,depth*rng.uniform(.055,.13),frozen,6)
            rows=[]
            for inset,lift in [(0,-.17),(-.012,.35),(.015,.83),(.07,1.06),(.38,1.16)]:
                rows.append([q.lerp(center,inset)+UP*depth*(lift+.10*math.sin(q.x*4.3+q.y*2.7)) for q in rim])
            mound.rings(rows,powder)
        ob=mound.finish('deep rounded caps | '+name,coll)
        ob.data.polygons.foreach_set('use_smooth',[True]*len(ob.data.polygons))
        painter.coat(ob,'packed powder')
        if ice.faces:
            ice.finish('irregular icicle fringe | '+name,coll)
        painter.coat(old,'packed powder')
    painter.coat(scene.objects['snow caught on road'],'wet slush')
    # The sheltered pavement remains the native physical pavement of the original set.
    # Shape the banks in world space so their depth and occlusion survive a patch recut.
    scene.objects['broken plow ridges at both curbs'].hide_render=True
    for v in [10.33,10.48,11.,12.,12.75,13.55,13.78]:
        bank=Mesh()
        curb=v in (10.33,10.48,13.55,13.78)
        for i in range(250):
            u=-10+i*.122
            if not curb and rng.random()<.48:
                continue
            boarding=v<10.5 and -.18<u<2.9
            rr=rng.uniform(.10,.30) if curb else rng.uniform(.033,.098)
            if boarding:
                rr*=.30
            pos=Vector((u,-v+rng.uniform(-.05,.05),.012))
            bank.oval(pos,(rr*1.35,rr*.83,rr*rng.uniform(.65,1.35)),powder,10,5)
        ob=bank.finish('plowed curb bank' if curb else 'broken salted slush',coll)
        painter.coat(ob,'packed powder')
    # The rounded cap on the protruding marquee has its own editable isolated volume.
    lens=Mesh()
    a,b,c,d=[Vector(q) for q in [(7.20,-10.24,2.95),(11.8,-10.24,2.95),
                                  (11.8,-9.0,2.95),(7.20,-9.0,2.95)]]
    rim=[]
    for q,r in [(a,b),(b,c),(c,d),(d,a)]:
        n=math.ceil((r-q).length/.14)
        rim.extend(q.lerp(r,i/n) for i in range(n))
    mid=(a+b+c+d)/4
    lens.rings([[q.lerp(mid,inset)+UP*(z+.028*math.sin(q.x*5.5+q.y*3))
                 for q in rim] for inset,z in [(0,-.02),(-.018,.12),(.04,.22),(.27,.29)]],powder)
    painter.coat(lens.finish('marquee rounded snow cornice',coll),'packed powder')


def paint_recesses(scene,paint):
    """Transfer local color to the actual jamb, sill, shop display or paving mesh under each stroke."""
    import numpy as np
    from build_blockout_xmas01 import OUT
    mask=bpy.data.images.load(str(OUT/'a26'/'lobby-finish03.png'))
    mask.colorspace_settings.name='Non-Color'
    mask.pack()
    weights=np.empty(960*540*4,np.float32)
    mask.pixels.foreach_get(weights)
    weights=weights.reshape(540,960,4)[::-1,:,0]
    hidden=[]
    for ob in scene.objects:
        if ('volume' in ob.name.lower() or not ob.visible_camera or ob.hide_render) and not ob.hide_get():
            ob.hide_set(True)
            hidden.append(ob)
    deps=bpy.context.evaluated_depsgraph_get()
    hits=set()
    for y in range(0,540,4):
        for x in range(0,960,4):
            if weights[y,x]<.4:
                continue
            origin=paint.cam.matrix_world@Vector((paint.origin.x+x/960*paint.span.x,
                                                    paint.origin.y-y/540*paint.span.y,0))
            hit,_,_,_,ob,_=scene.ray_cast(deps,origin,-paint.front)
            if hit and ob.type=='MESH' and ob.data.materials and not ob.name.startswith(('M80','D5 art','D7 WCAT','D7 EatFresh')):
                if not any(coll.name.startswith('Christmas |') for coll in ob.users_collection):
                    hits.add(ob.original)
    for ob in hidden:
        ob.hide_set(False)
    # Share the masked paint node group while retaining each object's original shader outside the finish.
    group=bpy.data.node_groups.new('Christmas | painted window and doorway finish','ShaderNodeTree')
    group.interface.new_socket(name='Original finish',in_out='INPUT',socket_type='NodeSocketShader')
    group.interface.new_socket(name='Surface',in_out='OUTPUT',socket_type='NodeSocketShader')
    source=group.nodes.new('NodeGroupInput')
    out=group.nodes.new('NodeGroupOutput')
    uv=group.nodes.new('ShaderNodeUVMap')
    uv.uv_map='Christmas paint'
    art=group.nodes.new('ShaderNodeTexImage')
    art.image=paint.image
    gate=group.nodes.new('ShaderNodeTexImage')
    gate.image=mask
    for tex in (art,gate):
        group.links.new(uv.outputs[0],tex.inputs['Vector'])
    color=group.nodes.new('ShaderNodeEmission')
    group.links.new(art.outputs['Color'],color.inputs[0])
    strength=group.nodes.new('ShaderNodeMath')
    strength.operation='MULTIPLY'
    strength.inputs[1].default_value=.94
    group.links.new(gate.outputs[0],strength.inputs[0])
    mix=group.nodes.new('ShaderNodeMixShader')
    camera=group.nodes.new('ShaderNodeMath')
    camera.operation='MULTIPLY'
    group.links.new(strength.outputs[0],camera.inputs[0])
    group.links.new(group.nodes.new('ShaderNodeLightPath').outputs['Is Camera Ray'],camera.inputs[1])
    group.links.new(camera.outputs[0],mix.inputs[0])
    group.links.new(source.outputs[0],mix.inputs[1])
    group.links.new(color.outputs[0],mix.inputs[2])
    group.links.new(mix.outputs[0],out.inputs[0])
    copies={}
    for ob in sorted(hits,key=lambda o:o.name):
        if ob.data.users>1:
            ob.data=ob.data.copy()
        paint.uv(ob)
        for slot in ob.material_slots:
            mat=slot.material
            if not mat or not mat.use_nodes:
                continue
            if mat not in copies:
                copy=mat.copy()
                nt=copy.node_tree
                dest=next((n for n in nt.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output),None)
                if not dest or not dest.inputs['Surface'].links:
                    continue
                old=dest.inputs['Surface'].links[0].from_socket
                overlay=nt.nodes.new('ShaderNodeGroup')
                overlay.node_tree=group
                nt.links.new(old,overlay.inputs[0])
                nt.links.new(overlay.outputs[0],dest.inputs['Surface'])
                copies[mat]=copy
            slot.material=copies[mat]


def holiday_lobby(scene,coll):
    scene.view_settings.look='None'
    scene.view_settings.exposure=0
    paint=Paint(scene,'lobby')
    snow_caps(scene,paint,coll)
    # Plane numbers denote the wall's fixed world x, y or z coordinate.
    left=(0,.06)
    rear=(1,-.055)
    for points,plane in [
        ([(180,200),(197,188),(214,185),(239,170),(261,164),(291,139),(307,144),(343,124),(370,102),(396,100),(426,77),(453,58)],left),
        ([(453,58),(483,82),(520,102),(551,105),(584,130),(617,148),(649,157),(679,178),(711,198),(752,208),(787,234),(822,248),(850,248),(882,273),(915,284),(959,314)],rear),
        ([(182,235),(212,258),(253,271),(277,282),(310,294)],(0,3.98)),
        ([(297,296),(322,292),(350,278),(376,254),(399,251),(426,231),(450,220)],(1,-4.65)),
        ([(472,305),(497,328),(532,342),(554,354),(587,366),(610,382),(630,381)],(1,-4.64)),
        ([(482,248),(511,258),(536,282),(573,290),(602,311),(642,321),(679,344),(718,354),(748,370)],(1,-3.22)),
        ([(355,362),(372,383),(394,387),(423,392),(444,411),(471,421),(496,424),(516,419),(533,410)],(1,-10.28)),
        ([(0,143),(19,158),(54,174),(84,190),(110,204),(139,219),(167,226)],(1,-8.93))]:
        w=8 if points[0] in [(180,200),(453,58)] else 4
        paint.stroke(coll,'scalloped fir, glass baubles and fairy lights',points,w,plane,bulbs=True)
    for pt,plane in [((197,187),left),((293,137),left),((463,65),rear),((548,110),rear),
                     ((653,161),rear),((750,211),rear),((852,256),rear),((425,393),(1,-10.29))]:
        paint.bow(coll,pt,11,plane)
    for lo,hi in [(0,155),(155,310),(310,468)]:
        mesh=Mesh()
        cord=material('street festoon black cable',(.014,.019,.016))
        inks=[material('festoon '+str(i),c,.22,.05,4) for i,c in enumerate(
              [(1,.23,.09),(.09,.45,1),(1,.58,.12),(.16,.76,.26),(.93,.085,.30)])]
        pts=[]
        for i in range(28):
            x=lo+(hi-lo)*i/27
            y=381+x*.40+11*math.sin(math.pi*i/27)
            pos=paint.at(x,y,(1,-13.80))
            pts.append(pos)
            if i%2==0:
                mesh.tube(pos,pos-UP*.105,.010,.008,cord)
                mesh.oval(pos-UP*.13,(.026,.026,.057),inks[(i//2+lo)%5],10,5)
        mesh.line(pts,.012,cord)
        mesh.finish('cross-street festoon and painted glass lamps',coll)
    # Registered trim around the three active doors, above/beside the moving leaves.
    for x,y in [(590,205),(692,258),(783,306)]:
        paint.stroke(coll,'door jamb lights',[(x-18,y+28),(x-18,y-23),(x+18,y-5),(x+18,y+47)],2.3,rear,bulbs=True)
    for ob in list(bpy.data.collections['Christmas | bench-end fir'].objects):
        if 'branch' in ob.name or 'ornament' in ob.name:
            # Give the crown its natural lean without moving the trunk or the page gift marks.
            for vertex in ob.data.vertices:
                z=vertex.co.z
                offset=.23*min(1,max(0,(z-.14)/.65))
                vertex.co+=Vector((offset*.707,offset*.707,0))
            paint.coat(ob,'tree needles and ornaments')
    # Each window, blind, paving slab and leather door leaf keeps its own UVs and depth.
    # Shared source mesh instances must get independent paint coordinates.
    for ob in list(scene.objects):
        if ob.type!='MESH' or not ob.visible_camera or ob.hide_render:
            continue
        if ob.name.startswith(('P8 left brick apartment building','P8 deep window reveal','P8 lit recessed window',
                               'D3 window uneven venetian blind','P8 left connected forecourt',
                               'D7 tufted diamond leather panel','P8 fire escape landing','P9 one-sheet frame',
                               'P9 one-sheet aperture','P8 window sill','D3 window uneven','P8 lit office',
                               'M80 bottom front lip','M80 upper front bulb rail','M80 lower front bulb rail',
                               'D3 cinema alley masonry return')):
            if ob.data.users>1:
                ob.data=ob.data.copy()
            paint.coat(ob,'storefront and door finish')
    walk=scene.objects['snow caught on walk']
    # Select exposed walk faces only. The two shelter cutouts keep the existing pavement.
    mat=paint.shader('walk and plowed edge')
    walk.data.materials.append(mat)
    index=len(walk.data.materials)-1
    for face in walk.data.polygons:
        x,y,z=face.center
        if -y>10.23 or not (-.17<x<2.9 or 7.2<x<11.8):
            face.material_index=index
    paint.uv(walk)
    # Each frame gets its own fitted pine cord, mounted proud of its existing notice and poster.
    for a,b,c,d in [
        ((360,143),(391,128),(391,178),(360,162)),
        ((393,128),(441,101),(441,157),(393,182)),
        ((447,101),(557,155),(557,213),(447,160)),
        ((612,189),(641,203),(641,267),(612,253)),
        ((718,243),(743,256),(743,319),(718,307)),
        ((809,292),(836,306),(836,371),(809,354))]:
        plane=(0,.26) if a[0]<443 else (1,-.28)
        paint.stroke(coll,'twined pine on poster surround',[a,b,c,d,a],1.85,plane,bulbs=True)
    for x,y in [(588,207),(694,258),(783,306)]:
        path=[(x+6.6*math.cos(i*math.tau/32),y+9.2*math.sin(i*math.tau/32))
              for i in range(33)]
        paint.stroke(coll,'door leaf wreath',path,2.2,(1,-.15),bulbs=True)
    # Swags and lamps across each glass bay follow the pane in depth. The doorway remains open.
    for a,b in [((270,296),(350,333)),((357,367),(425,396)),((426,396),(491,426)),
                ((496,425),(532,409)),((534,416),(569,435))]:
        plane=(1,-9.10) if a[0]<355 or a[0]>533 else (1,-10.29)
        path=[(a[0]+(b[0]-a[0])*i/20,a[1]+(b[1]-a[1])*i/20+8*math.sin(math.pi*i/20)) for i in range(21)]
        paint.stroke(coll,'pendant multicolor lamps in glass bay',path,2.1,plane,bulbs=True)
    for a,b in [((445,97),(839,296)),((451,157),(838,351))]:
        paint.stroke(coll,'rear fascia holiday mini lights',[a,b],2.65,(1,-.23),bulbs=True)
    for x,y in [(308,332),(336,347),(550,459)]:
        plane=(1,-9.075)
        paint.stroke(coll,'glass bay hanging mini lights',[(x-16,y-9),(x,y+4),(x+15,y+6)],1.8,plane,bulbs=True)
    # Scalloped evergreen on the dry concession valance. Its plaque, till and food stay clear.
    for i in range(5):
        a,b=Vector((491+48*i,248+24*i)),Vector((539+48*i,272+24*i))
        path=[tuple(a.lerp(b,k/16)+Vector((0,3.8*math.sin(math.pi*k/16)))) for k in range(17)]
        paint.stroke(coll,'evergreen concession valance',path,3.1,(1,-3.84),bulbs=True)
    for ob in scene.objects:
        if ob.name in ('M80 street cream letterboard','M80 end cream letterboard'):
            lamp=material('blank warm opal marquee face',(.94,.73,.46),.68,0,1.28)
            ob.data=ob.data.copy()
            ob.data.materials.clear()
            ob.data.materials.append(lamp)
    # Practical pools under the canopy and shelter warm the worn path.
    for i,(u,v,z,power) in enumerate([(1,9.9,1.4,32),(5.4,9.1,1.65,46),(8,9.4,1.85,64),
                                      (10.9,9.7,1.9,72),(-3.2,9.2,1.65,32),(9,2,2.55,48),(1.6,4.1,3.8,235),(2.6,7.3,3.5,145)]):
        light=bpy.data.lights.new('Christmas window spill '+str(i+1),'POINT')
        light.energy=power
        light.color=(1,.44,.12)
        light.shadow_soft_size=.52
        ob=bpy.data.objects.new(light.name,light)
        coll.objects.link(ob)
        ob.location=(u,-v,z)
    paint_recesses(scene,paint)
    paint.end(coll)
