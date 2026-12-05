"""Job 26 step A. Apply the review fixes to the full-tree master, in fixed-camera world space."""
import json
import math
import sys
import time
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from xmas_geometry26 import Mesh,material,UP
from winter_render26 import Circuits,capture,setup

RECT={'marquee':(690,572,406,307),'west':(0,205,363,378),
      'street':(0,488,692,592),'tree':(1180,665,260,329)}
ZPP=73.484692
DRAW=('MESH','CURVE','FONT','SURFACE','VOLUME')
PALETTE=[(.92,.006,.008),(.004,.34,.92),(.96,.27,.005),(.004,.67,.04),(.81,.005,.16)]

def bounds(o):
    q=np.array([list(o.matrix_world@Vector(v)) for v in o.bound_box])
    return q.min(0),q.max(0)

def smooth(ob):
    ob.data.polygons.foreach_set('use_smooth',np.ones(len(ob.data.polygons),bool))
    return ob

def world_box(name,center,size,mat,col,bevel=.012):
    m=Mesh();m.box(center,size,mat);ob=m.finish(name,col)
    if bevel:
        mod=ob.modifiers.new('Round the formed edges','BEVEL');mod.width=bevel;mod.segments=3
        ob.modifiers.new('Weighted corner normals','WEIGHTED_NORMAL')
    return ob

def lamp(name,xyz,rgb,watts,radius,col):
    light=bpy.data.lights.new(name,'POINT');light.color=rgb;light.energy=watts;light.shadow_soft_size=radius
    o=bpy.data.objects.new(name,light);col.objects.link(o);o.location=xyz
    return o

def cornice(sc,col,meta,report):
    roof=sc.objects['M80 roof inset']
    old=sc.objects['marquee rounded snow cornice'];old.hide_render=True
    rails=[sc.objects['M80 top '+side+' lip'] for side in ('front','side')]
    boxes=[bounds(o) for o in [roof,*rails]]
    lo=np.stack([q[0] for q in boxes]).min(0);hi=np.stack([q[1] for q in boxes]).max(0)
    x0,y0=lo[:2]-.038;x1,y1=hi[:2]+.038
    deck=hi[2];center=((x0+x1)/2,(y0+y1)/2)
    # Previously projected snow surfaces still occupy the metal and can poke through a new cap.
    for o in list(sc.objects):
        if not o.name.startswith(('snow caught on ','deep rounded caps |','irregular icicle fringe |')):continue
        bm=o.data
        if not any(x0-.25<f.center.x<x1+.25 and y0-.25<f.center.y<y1+.25 and deck-.38<f.center.z<deck+.55 for f in bm.polygons):continue
        import bmesh
        edit=bmesh.new();edit.from_mesh(bm)
        lost=[f for f in edit.faces if (lambda q:x0-.25<q.x<x1+.25 and y0-.25<q.y<y1+.25 and deck-.38<q.z<deck+.55)(o.matrix_world@f.calc_center_median())]
        bmesh.ops.delete(edit,geom=lost,context='FACES');edit.to_mesh(bm);edit.free()
    snow=material('05 shelter powder, soft cap',(.86,.91,.98),.82,0,0,.12)
    bs=snow.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Subsurface Weight'].default_value=.22;bs.inputs['Subsurface Scale'].default_value=.036
    bs.inputs['Subsurface Radius'].default_value=(.51,.74,1.)
    # One continuous rounded pile: dense top quads, a rolled underside and small irregular drip tips.
    edge=[]
    rad=.105
    for cx,cy,a in [(x0+rad,y0+rad,math.pi),(x1-rad,y0+rad,1.5*math.pi),
                     (x1-rad,y1-rad,0),(x0+rad,y1-rad,.5*math.pi)]:
        for i in range(10):
            ang=a+i*math.pi/18;edge.append(np.array([cx+rad*math.cos(ang),cy+rad*math.sin(ang)]))
    perimeter=[]
    for a,b in zip(edge,edge[1:]+edge[:1]):
        n=max(1,math.ceil(np.linalg.norm(b-a)/.048))
        perimeter.extend(a+(b-a)*i/n for i in range(n))
    mid=np.array(center);rows=[]
    for inset,h,roll in [(.028,.001,0),(.007,.012,.008),(-.003,.049,.015),(.003,.101,.012),(.021,.144,.006),
                         (.064,.161,0),(.14,.163,0),(.27,.164,0),(.44,.164,0),(.63,.162,0),(.81,.160,0),(.96,.162,0)]:
        row=[]
        for xy in perimeter:
            x,y=xy
            wave=.5*math.sin(8.4*x+1.5*y)+.28*math.sin(15.6*x-7*y)+.22*math.sin(13*y)
            d=xy-mid;p=mid+d*(1-inset)+roll*wave*d/np.linalg.norm(d)
            top=.010*math.sin(4*p[0]+1.7*p[1])+.007*math.cos(5.3*p[1]-p[0])
            drip=.058*(max(0.,wave)**2)*max(0.,1-h/.145)
            pillow=.024*math.cos(4.5*p[0]+2.5*p[1])+.015*math.cos(9*p[0]-4*p[1])
            row.append(Vector((p[0],p[1],deck+h+top-drip+pillow*(.45+.55*min(1,h/.15)))))
        rows.append(row)
    cap=Mesh();cap.rings(rows,snow);o=smooth(cap.finish('05 | rounded snow pillow and rolled front lip',col));o['cloud_group']='marquee'
    # Use the shelter's registered packed-powder finish. Its baked indirect sky
    # term is sampled strictly inside the approved snow; the upper lamps have separate glass.
    nt=snow.node_tree
    uv=o.data.uv_layers.new(name='05 soft drift')
    for loop in o.data.loops:
        px,py,pz=o.data.vertices[loop.vertex_index].co
        s=float(np.clip((px-x0)/(x1-x0),0,1));t=float(np.clip((py-y0)/(y1-y0),0,1))
        sx=724+269*s+66*t
        sy=644+133*s-37*t
        uv.data[loop.index].uv=(sx/1920,1-sy/1080)
    coord=nt.nodes.new('ShaderNodeUVMap');coord.uv_map=uv.name
    tex=nt.nodes.new('ShaderNodeTexImage');tex.image=next(im for im in bpy.data.images if im.name.startswith('neutral-paint.png'))
    nt.links.new(coord.outputs['UV'],tex.inputs['Vector']);nt.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
    emit=nt.nodes.new('ShaderNodeEmission');emit.inputs['Strength'].default_value=1.19
    nt.links.new(tex.outputs['Color'],emit.inputs['Color'])
    mix=nt.nodes.new('ShaderNodeMixShader');mix.inputs[0].default_value=.79
    nt.links.new(bs.outputs[0],mix.inputs[1]);nt.links.new(emit.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
    ice=material('05 translucent cornice icicles',(.52,.70,.90),.21,0,0)
    ice.node_tree.nodes.get('Principled BSDF').inputs['Transmission Weight'].default_value=.38
    fringe=Mesh()
    for i,t in enumerate((.035,.10,.27,.43,.62,.79,.92,.975)):
        x=x0+(x1-x0)*t
        fringe.tube((x,y0-.004,deck-.025-(.014,.042,.065)[i%3]),(x,y0+.008,deck+.036),.0025,.013+.004*(i%2),ice,10)
    smooth(fringe.finish('05 | melt tips on marquee cornice',col))['cloud_group']='marquee'
    metal=material('05 plum enamel lamp channel',(.064,.021,.033),.34,.42)
    for n,c,s in [('front',(center[0],y0-.004,deck-.060),(x1-x0,.037,.111)),
                  ('return',(x1+.005,center[1],deck-.060),(.038,y1-y0,.111))]:
        world_box('05 | recessed '+n+' bulb channel',c,s,metal,col)['cloud_group']='marquee'
    mh=[bpy.data.materials[meta['marquee']['groups'][str(i)]['material']] for i in range(4)]
    lenses=Mesh();sockets=Mesh()
    for i,p in enumerate([Vector((x,y0-.030,deck-.069)) for x in np.linspace(x0+.073,x1-.068,27)]+
                          [Vector((x1+.034,y,deck-.069)) for y in np.linspace(y0+.075,y1-.076,8)]):
        normal=Vector((0,-1,0) if i<27 else (1,0,0))
        sockets.tube(p-normal*.012,p+normal*.011,.049,.046,metal,12)
        lenses.oval(p+normal*.021,(.033,.033,.039),mh[i%4],16,8)
    sockets.finish('05 | 35 sockets in upper marquee channel',col)['cloud_group']='marquee'
    smooth(lenses.finish('05 | 35 animated exposed opal marquee lenses',col))['cloud_group']='marquee'
    for i,x in enumerate(np.linspace(x0+.18,x1-.18,8)):
        o=lamp('05 | tungsten reflection '+str(i),(x,y0-.14,deck-.061),(1,.54,.24),2.6,.18,col)
        o['winter_bulb_group']=i%4;o['winter_lamp_watts']=2.6;o['cloud_group']='marquee'
    lamp('05 | blue sky on marquee powder',(center[0],center[1],deck+2.55),(.68,.77,1.),118,2.4,col)['cloud_group']='marquee'
    lamp('05 | inner magenta snow bounce',(center[0]+.5,y1+.32,deck+.42),(1.,.11,.40),9,.8,col)['cloud_group']='marquee'
    report['roof']={'lo':lo.tolist(),'hi':hi.tolist(),'snow_m':[.12,.18],'new_top_bulbs':35}

def fit_text(name,body,center,width,height,mat,col):
    font=bpy.data.curves.new(name,'FONT');font.body=body;font.align_x='CENTER';font.align_y='CENTER'
    font.extrude=.002;font.bevel_depth=.0008;font.bevel_resolution=2;font.resolution_u=12
    ob=bpy.data.objects.new(name,font);col.objects.link(ob);ob.location=center;ob.rotation_euler=(math.pi/2,0,0)
    font.materials.append(mat);bpy.context.view_layer.update()
    local=np.array(ob.bound_box);scale=min(width/np.ptp(local[:,0]),height/np.ptp(local[:,1]))
    ob.scale=(scale,scale,scale);return ob

def storefront(sc,col,report):
    names=('VIDEO RENTAL','CABGE','CAFE')
    board=material('05 dark green lacquer',(.018,.056,.042),.45,.17)
    metal=material('05 aged brass window framing',(.32,.17,.052),.36,.42)
    ivory=material('05 gold leaf lettering',(.99,.78,.40),.4,.15,1.05)
    neon=material('05 warm cafe neon tubing',(1,.50,.18),.22,.04,4.1)
    fixtures=Mesh()
    colors=[material('05 west holiday lens '+str(i),c,.23,.09,2.5) for i,c in enumerate(PALETTE)]
    for j,(label,u,v,z,w,h) in enumerate([(names[0],-3.74,8.981,.79,2.25,.285),
        (names[1],-1.965,9.057,.94,1.27,.297),(names[2],-5.01,9.21,2.16,1.51,.44)]):
        world_box('05 | '+label+' signboard',(u,-v,z),(w,.07,h),board,col)
        ink=neon if j==2 else ivory.copy() if j==0 else ivory
        letters=fit_text('05 | '+label+' dimensional letters',label,(u,-v-.044,z),w*.82,h*.63,ink,col)
        if j==0:letters['winter_switch']='neon_video'
        for side in (-1,1):
            fixtures.box((u,-v-.045,z+side*(h*.5-.014)),(w-.015,.018,.016),metal)
        for n in range(round(w/.17)):
            x=u-w/2+.065+n*.17
            fixtures.oval((x,-v-.060,z-h*.5-.033),(.020,.022,.032),colors[(n+j)%5],10,5)
    # Material and trim are real parts of each bay. Leave switchable pane material slots intact.
    verified=[]
    for ob in list(sc.objects):
        if not ob.name.startswith('P8 lit recessed window') or ob.hide_render:continue
        low,high=bounds(ob);u=(low[0]+high[0])/2;v=-low[1];z=(low[2]+high[2])/2
        if not (-5.05<u<-1.35 and 8.67<v<8.95):continue
        w=high[0]-low[0];h=high[2]-low[2];y=low[1]-.072
        verified.append(ob.name)
        # Amber panes retain slot zero for the original six live window switches.
        index=int(ob.name.rpartition('.')[2]) if '.' in ob.name else 0
        if index not in (2,13,23):
            glass=material('05 illuminated west pane '+str(index),(1,.40+.046*(index%4),.088+.021*(index%3)),.34,.04,1.5)
            ob.material_slots[0].material=glass
        for sign in (-1,1):
            fixtures.box((u+sign*(w*.5+.019),y,z),(.028,.037,h+.08),metal)
            fixtures.box((u,y,z+sign*(h*.5+.017)),(w+.066,.034,.028),metal)
        fixtures.box((u,y,z),(.021,.028,h),metal)
        for xx in np.linspace(-w/2,w/2,6):
            fixtures.oval((u+xx,y-.027,z+h/2+.034),(.019,.019,.027),colors[(len(verified)+round(xx*20))%5],10,5)
        for side in (-1,1):
            for dz in [-.11,.08]:
                fixtures.oval((u+side*(w/2+.029),y-.027,z+dz),(.019,.019,.027),colors[(len(verified)+int(side+2+dz*10))%5],10,5)
    for obj in list(sc.objects):
        if obj.name.startswith(('P8 sign VIDEO','D3 cafe sign','D5 art cabge')):obj.hide_render=True
    # Alternating modeled canvas panels remove the painted red smear; rounded edge piping breaks the silhouette.
    canvas=[material('05 evergreen awning',(.026,.12,.074),.81),material('05 pale awning',(.56,.48,.30),.81)]
    for j,(u,v,z,w) in enumerate([(-3.74,8.86,.57,2.21),(-1.965,8.98,.70,1.34)]):
        for i in range(12):
            x=u-w/2+w*i/12;xx=x+w/12
            fixtures.add([(x,-v,z),(xx,-v,z),(xx,-v-.37,z-.105),(x,-v-.37,z-.105)],[(0,1,2,3)],canvas[i%2])
            fixtures.add([(x,-v-.37,z-.105),(xx,-v-.37,z-.105),(xx,-v-.37,z-.161),(x,-v-.37,z-.161)],[(0,1,2,3)],canvas[i%2])
        fixtures.tube((u-w/2,-v-.376,z-.11),(u+w/2,-v-.376,z-.11),.014,.014,metal)
    for u,v,z,p in [(-6.0,7.72,.59,12),(-3.75,8.99,.40,8),(-1.96,9.07,.42,6)]:
        lamp('05 | warm display practical',(u,-v,z),(1,.48,.17),p,.39,col)
    fixtures.finish('05 | shop window frames, canvas seams and holiday bulbs',col)
    report['west']={'dimensional_text':list(names),'windows':verified}

def street_bulbs(sc,report):
    ob=next(o for o in sc.objects if o.get('cloud_group')=='xmas_festoon')
    palette=[(1,.002,.003),(1,.29,.001),(.001,.12,1),(.95,.50,.001),(.78,.001,.12),(.001,.80,.018)]
    for slot in ob.material_slots:
        mat=slot.material
        if not mat or 'foreground glass' not in mat.name:continue
        i=int(mat.name.split('foreground glass ')[1].split('.')[0]);col=palette[i]
        p=mat.node_tree.nodes.get('Principled BSDF')
        p.inputs['Base Color'].default_value=(*col,1);p.inputs['Emission Color'].default_value=(*col,1)
        p.inputs['Emission Strength'].default_value=2.15
    # Enlarge only the molded glass envelopes, leaving the cable and socket spacing in registration.
    ids={}
    for f in ob.data.polygons:
        if 'foreground glass' not in ob.data.materials[f.material_index].name:continue
        for i in f.vertices:ids[i]=f.material_index
    indices=sorted(ids);groups=[]
    for i in indices:
        if not groups or i!=groups[-1][-1]+1:groups.append([])
        groups[-1].append(i)
    for group in groups:
        vs=[ob.data.vertices[i] for i in group];c=sum((v.co.copy() for v in vs),Vector())/len(vs)
        for v in vs:
            delta=v.co-c;v.co=c+Vector((delta.x*1.38,delta.y*1.38,delta.z*1.13))
    report['street_lenses']=len(groups)

def tree_defects(sc,report):
    trunk=next(o for o in sc.objects if 'trunk and dimensional gold star' in o.name)
    # The trunk's top ring was beside the star. Its upper end belongs inside the highest green tier.
    wood=[v for v in list(trunk.data.vertices)[:24] if v.co.z>1.8]
    for v in wood:v.co.z=1.94
    body=next(o for o in sc.objects if o.get('cloud_group')=='xmas_tree' and 'fir branch tiers' in o.name)
    for m in set(body.data.materials):
        if not m or not m.node_tree:continue
        # The old image UV samples caught gold ornament paint in the folded low tips.
        # Apply green needle pigment only on the two discolored flanks, using the existing Christmas UV.
        nt=m.node_tree;uv=nt.nodes.new('ShaderNodeUVMap');uv.uv_map='Christmas paint'
        sep=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(uv.outputs[0],sep.inputs[0])
        def op(kind,a,b):
            n=nt.nodes.new('ShaderNodeMath');n.operation=kind
            for i,k in enumerate([a,b]):
                if isinstance(k,float):n.inputs[i].default_value=k
                else:nt.links.new(k,n.inputs[i])
            return n.outputs[0]
        low=op('LESS_THAN',sep.outputs[1],1.-875/1080)
        flank=op('MAXIMUM',op('LESS_THAN',sep.outputs[0],1248/1920),op('GREATER_THAN',sep.outputs[0],1321/1920))
        mask=op('MULTIPLY',low,flank)
        for n in list(nt.nodes):
            if n.type!='TEX_IMAGE' or not n.image or 'neutral-paint' not in n.image.name:continue
            links=[link.to_socket for link in n.outputs['Color'].links]
            mix=nt.nodes.new('ShaderNodeMixRGB');nt.links.new(mask,mix.inputs[0]);nt.links.new(n.outputs['Color'],mix.inputs[1])
            mix.inputs[2].default_value=(.035,.082,.038,1)
            for sock in links:nt.links.new(mix.outputs[0],sock)
    spruce=material('05 dark spruce on outer bough folds',(.028,.079,.034),.86,0,.07,.17)
    shaded=0
    for ob in sc.objects:
        if ob.type!='MESH' or ob.get('cloud_group')!='xmas_tree':continue
        if any(s in ob.name.lower() for s in ('star','cord','filament','skirt','sprays')):continue
        idx=len(ob.data.materials);ob.data.materials.append(spruce)
        for face in ob.data.polygons:
            p=ob.matrix_world@face.center
            x=900+60*(p.x+p.y);y=350+30*(p.x-p.y)-ZPP*p.z
            if (1360<x<1390 and 837<y<867 and x>1362+.39*(y-837)) or (1274<x<1298 and 840<y<870 and x<1296-.22*(y-840)):
                face.material_index=idx;shaded+=1
    report['tree']={'shortened_trunk_vertices':len(wood),'outer_fold_faces':shaded,'canopy_foot':[12.775,5.475]}

def bench_end(sc,col):
    original=sc.objects['Bench padded back']
    a,b=bounds(sc.objects['Bench seat'])
    mat=original.material_slots[0].material
    # Preserve the measured seat footprint. The padded rail turns the existing back
    # corner toward the camera and gives the end in front of the fir a readable edge.
    x=b[0]-.059;cy=(a[1]+b[1])/2
    arm=world_box('05 | Bench right upholstered arm',(x,cy,b[2]+.090),(.117,b[1]-a[1],.17),mat,col,.047)
    arm['cloud_group']='bench'
    piping=Mesh();piping.tube((x+.036,a[1]+.045,b[2]+.152),(x+.036,b[1]-.045,b[2]+.152),.008,.008,
                                material('05 bench teal welting',(.024,.108,.107),.74),10)
    piping.finish('05 | Bench right arm seam',col)['cloud_group']='bench'

def repair_ground_pigment(sc,report):
    source=next(im for im in bpy.data.images if im.name.startswith('neutral-paint.png'))
    width,height=source.size
    work=np.empty((height,width,4),np.float32);source.pixels.foreach_get(work.ravel())
    # Blender pixels have a bottom-left origin. Work on the same top-left grid as the review.
    rgb=work[::-1].copy();yy,xx=np.indices((height,width));x=xx*(1920/width);y=yy*(1080/height)
    def feather(t):return np.clip(t,0,1)
    def strip(t,a,b,f):return feather((t-a)/f)*feather((b-t)/f)
    def patch(weight,dx,dy):
        cx=np.clip(np.rint(xx+dx*width/1920).astype(int),0,width-1)
        cy=np.clip(np.rint(yy+dy*height/1080).astype(int),0,height-1)
        return rgb*(1-weight[:,:,None])+rgb[cy,cx]*weight[:,:,None]
    ground=patch(feather((86-x)/21)*strip(y-.5*x,497,808,15),136,68)
    edge=strip(x,1254,1390,11)*strip(y+.5*x,1578,1603,4)
    ground=ground*(1-edge[:,:,None])+patch(edge,104,-52)*edge[:,:,None]
    repaired=source.copy();repaired.name='05 clean camera-registered ground pigment'
    repaired.pixels.foreach_set(np.ascontiguousarray(ground[::-1],dtype=np.float32).ravel());repaired.update()
    targets=set()
    for o in sc.objects:
        if o.type=='MESH' and o.name.startswith(('snow caught on road','snow caught on walk','plowed curb bank','broken salted slush')):
            targets.update(m for m in o.data.materials if m)
    for m in targets:
        if not m.node_tree:continue
        for n in m.node_tree.nodes:
            if n.type=='TEX_IMAGE' and n.image==source:n.image=repaired
    report['ground_pigment']=[m.name for m in targets]

def apply(sc,meta):
    col=bpy.data.collections.new('Winter 05 | review corrections');sc.collection.children.link(col)
    report={}
    cornice(sc,col,meta,report);storefront(sc,col,report);street_bulbs(sc,report);tree_defects(sc,report)
    repair_ground_pigment(sc,report)
    bench_end(sc,col)
    bpy.context.view_layer.update()
    return report

def bench_objects(sc):
    result=[]
    for ob in sc.objects:
        if ob.type!='MESH' or ob.hide_render:continue
        if 'bench' not in ob.name.lower() and ob.get('cloud_group')!='bench':continue
        a,b=bounds(ob)
        if 11.1<(a[0]+b[0])/2<12.75 and 5.85<-(a[1]+b[1])/2<6.65:result.append(ob)
    if not result:raise RuntimeError('No front bench matches its measured footprint')
    return result

def render():
    mode=sys.argv[-1];sc=bpy.context.scene
    meta=json.loads((HERE/'production.json').read_bytes())['brief104']
    folder=HERE/'result';gpu=setup(sc);data=apply(sc,meta)
    control=Circuits(sc,meta);control.set(0)
    def frame(name,rect,samples=192):
        capture(sc,name,folder,3840,samples,rect)
    def group(group,visible):
        for ob in sc.objects:
            if ob.get('cloud_group')==group:ob.hide_render=not visible
    if mode=='exterior':
        group('xmas_tree',False);group('xmas_festoon',False)
        for key in ('marquee','west','street','tree'):frame(key+'-base',RECT[key])
        control.set(0,True)
        for key in ('marquee','street','tree'):frame(key+'-off',RECT[key],128)
        control.set(0)
        group('xmas_festoon',True)
        for o in sc.objects:
            if o.type in DRAW and o.get('cloud_group')!='xmas_festoon':o.visible_camera=False;o.is_holdout=False
        sc.render.film_transparent=True;sc.render.image_settings.color_mode='RGBA'
        frame('festoon',RECT['street'])
    elif mode=='tree':
        bench=bench_objects(sc)
        data['bench_holdout']=[o.name for o in bench]
        direction=sc.camera.matrix_world.to_quaternion()@UP
        for ob in sc.objects:
            if ob.type in DRAW and ob.get('cloud_group')!='xmas_tree':ob.is_holdout=True
        # Move exact bench silhouette toward the orthographic camera for the page's foreground order.
        # Tree, bench beauty and world coordinates are untouched in the opaque background worker.
        for ob in bench:
            ob.hide_render=False;ob.visible_camera=True;ob.matrix_world.translation+=direction*2
        sc.render.film_transparent=True;sc.render.image_settings.color_mode='RGBA'
        frame('fir',RECT['tree'])
        for ob in sc.objects:
            if ob.type in DRAW:ob.visible_camera=ob in bench;ob.is_holdout=False
        frame('bench-matte',RECT['tree'],64)
    else:raise ValueError(mode)
    (folder/(mode+'.json')).write_text(json.dumps({'gpu':gpu,**data},indent=2))

if __name__=='__main__':render()
