"""Revision 07. Eight overlapping fir whorls, amber practicals and registered exterior repairs."""
import json,math,random,sys
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import winter_tree06 as tree
import winter_fix05 as old
from xmas_geometry26 import Mesh,material,RIGHT,UP,TAU
from winter_render26 import Circuits,capture,setup

def spruce(col,rng,ink):
    core=Mesh();pads=Mesh();tips=Mesh()
    for tier in range(8):
        z=.18+.358*tier
        radius=.867*(1-tier/8.35)
        count=round(13+radius*19)
        phase=2.4*tier
        rows=[]
        for scale,rise in [(.42,.12),(.82,.05),(.95,.004),(.87,.13),(.65,.27),(.40,.44)]:
            row=[]
            for k in range(144):
                a=k*TAU/144+phase
                scallop=(.5+.5*math.cos(count*(a-phase)))
                row.append(tree.guided(a,radius*scale*(.90+.10*scallop),z+rise-.079*scallop))
            rows.append(row)
        core.rings(rows,ink[0 if tier%2 else 1])
        for k in range(count):
            a=phase+TAU*k/count
            length=radius*rng.uniform(.96,1.035)
            for s in (-1,0,1):
                angle=a+s*.64*math.pi/count
                axis=Vector((-math.sin(angle),-math.cos(angle),0))
                rings=[]
                width=(.048+.073*radius)*(1-.18*abs(s))
                for j in range(10):
                    t=j/9
                    at=tree.guided(angle,length*(.53+.47*t)*(1-.04*abs(s)),z+.247*(1-t)-.083*t*t)
                    wide=width*(.72+.31*math.sin(math.pi*t))*(1-.98*t**3)
                    rings.append([at+axis*(math.cos(TAU*l/8)*wide)+UP*(math.sin(TAU*l/8)*(.012+.030*(1-t))) for l in range(8)])
                    for l in range(5):
                        v=t+(l/5-.5)/12
                        for sign in (-1,1):
                            start=at+axis*sign*wide*(.13+.14*l)
                            end=tree.guided(angle,length*(.53+.47*min(1.05,v+.13)),z+.247*(1-t)-.09*t*t-.030)
                            end+=axis*(sign*wide*(.48+.19*l))
                            tips.add([start,start+axis*sign*.009+UP*.006,end],[(0,1,2)],ink[(1+(l+k)%3)])
                pads.rings(rings,ink[1+(k+tier)%3])
    return [core.finish('07 | eight closed spruce whorls',col),pads.finish('07 | hanging scalloped branch fans',col),tips.finish('07 | feathery branch ends',col)]

def extra_lamps(mesh,hit,toward,rng):
    # The brighter beads follow individual tips. Most lie on the shadow-facing half or the silhouette.
    amber=material('07 two-thousand-five-hundred-K amber glass',(1,.285,.038),.22,.025,1.36)
    gold=material('07 pale honey glass',(1,.425,.078),.22,.02,1.53)
    wick=material('07 orange tungsten filament',(1,.485,.13),.24,.02,1.95)
    n=0
    for _ in range(1150):
        if n>=204:break
        q=rng.uniform(.53,.97) if n%4<2 else rng.uniform(.018,.13) if n%4==2 else rng.uniform(.85,.985)
        t=.10+.85*math.sqrt(rng.random());at=hit(q,t)
        if at is None:continue
        r=rng.uniform(.0075,.0155);p=at+toward*(r+.018)
        mesh.oval(p,(r,r,r*1.17),gold if n%6==0 else amber,10,6)
        mesh.oval(p+toward*r*.8,(r*.34,r*.34,r*.39),wick,8,4)
        n+=1
    return n

def extra_ornaments(mesh,hit,toward,brass,rng):
    colors=[(.012,.245,.21),(.063,.26,.073),(.64,.008,.018),(.88,.52,.11)]
    mats=[material('07 jewel glass '+str(i),c,.15,.57) for i,c in enumerate(colors)]
    n=0
    for _ in range(180):
        if n==20:break
        q=rng.uniform(.065,.955);t=.10+.83*math.sqrt(rng.random());at=hit(q,t)
        if at is None:continue
        r=rng.uniform(.030,.064);p=at+toward*(r*.86+.016)
        mesh.oval(p,(r,r,r*1.06),mats[(0,2,3,2,1,3,2)[n%7]],20,12)
        mesh.tube(p+UP*(r*.96),p+UP*(r+.019),r*.25,r*.22,brass,8)
        n+=1
    return n

def constrain(col):
    # The contract describes the union of vertical strips. Restrict both ends of a
    # triangle to the common depth interval of every strip it spans; its edges then fit too.
    boxes=np.array(json.loads((HERE/'contract.json').read_bytes())['xmas']['tree']['obstacles'])
    for o in col.objects:
        if o.type!='MESH' or 'topper' in o.name:continue
        m=o.data;m.calc_loop_triangles()
        a=np.empty((len(m.vertices),3),np.float32);m.vertices.foreach_get('co',a.ravel())
        ids=np.empty((len(m.loop_triangles),3),np.int32);m.loop_triangles.foreach_get('vertices',ids.ravel())
        if not len(ids):continue
        u=np.clip(a[:,0],boxes[0,0]+.0002,boxes[-1,2]-.0002)
        lo=u[ids].min(1);hi=u[ids].max(1);lower=np.full(len(u),-100.);upper=-lower
        for x,y,xx,yy in boxes:
            touched=ids[(lo<=xx)&(hi>=x)].ravel()
            np.maximum.at(lower,touched,y+.00015);np.minimum.at(upper,touched,yy-.00015)
        a[:,0]=u;a[:,1]=-np.clip(-a[:,1],lower,upper)
        a[:,2]=np.maximum(a[:,2],.021)
        m.vertices.foreach_set('co',a.ravel());m.update()

def bench_boughs(col):
    # Work in the narrow camera-facing part of the measured crown in front of the bench back.
    # Each fan extends inward into an existing whorl. The descending outer tips scallop its edge.
    rng=random.Random(703);fans=Mesh()
    boxes=json.loads((HERE/'contract.json').read_bytes())['xmas']['tree']['obstacles']
    mats=[material('07 outer hanging spruce '+str(i),c,.79,.015,.11) for i,c in enumerate(
        [(.019,.059,.022),(.047,.118,.053),(.067,.153,.068),(.099,.186,.073)])]
    def point(px,py):
        x=tree.RECT[0]+px/2;y=tree.RECT[1]+py/2;d=(x-900)/60
        hi=[min(r[2]-.004,d+r[3]-.004) for r in boxes if max(r[0]+.004,d+r[1]+.004)<min(r[2]-.004,d+r[3]-.004)]
        u=max(hi)-.010 if hi else 12.63;v=u-d
        return Vector((u,-v,(350+30*(u+v)-y)/73.484692))
    for x,y,w,h in [(229,462,77,32),(248,410,58,27),(218,488,83,27)]:
        for offset in range(-4,5):
            root=(x+w*.74,y-h*.78+offset*.9)
            tx=x-14+abs(offset)*2.8+rng.uniform(-4,4);ty=y+offset*2.7+6+rng.uniform(-2,2)
            for j in range(18):
                t=j/18;t1=(j+1)/18
                cx=root[0]*(1-t)+tx*t;cy=root[1]*(1-t)+ty*t-5*math.sin(math.pi*t)
                nx=root[0]*(1-t1)+tx*t1;ny=root[1]*(1-t1)+ty*t1-5*math.sin(math.pi*t1)
                width=(4+2*math.sin(t*math.pi))*(1-.83*t)
                for sign in (-1,1):
                    fans.add([point(cx,cy),point(cx+2,cy+sign*width),point(nx-3,ny+sign*width*.85),point(nx,ny)],
                             [(0,1,2),(0,2,3)],mats[(2*j+offset)%3])
                    for k in range(4):
                        dx=rng.uniform(-7,-2);dy=rng.uniform(1,4)+sign*k
                        fans.add([point(cx,cy+sign*k),point(cx+1,cy+sign*k+.8),point(cx+dx,cy+dy)],[(0,1,2)],mats[rng.choice((1,1,2,3))])
    fans.finish('07 | trimmed front boughs overlapping bench back',col)

def finish(col):
    for o in list(col.objects):
        if 'pleated red velvet skirt' in o.name:bpy.data.objects.remove(o,do_unlink=True)
        elif o.type=='LIGHT':
            if 'lower skirt warm spill' in o.name:o.data.energy=44;o.data.color=(1,.37,.075)
            if 'soft room bounce' in o.name:o.data.color=(1,.56,.24);o.data.energy=220
            if 'low tungsten bounce' in o.name:o.data.energy=12
        elif 'trunk' in o.name:
            # The central wood can stop inside the opaque bottom branch pad.
            for v in o.data.vertices:
                if v.co.z<.15:v.co.z=.29
    for m in bpy.data.materials:
        if 'fir 06 lit glass' in m.name:
            idx=int(m.name.split('lit glass ')[1].split('.')[0])
            if idx in (8,10):continue
            p=m.node_tree.nodes.get('Principled BSDF')
            for n in ('Base Color','Emission Color'):p.inputs[n].default_value=(1,.31+(idx%4)*.036,.051+.012*(idx%3),1)
            p.inputs['Emission Strength'].default_value=1.53
        if 'fir 06 hot tungsten' in m.name:
            p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Emission Color'].default_value=(1,.51,.145,1);p.inputs['Emission Strength'].default_value=1.85
    cloth=Mesh();red=material('07 round velvet cranberry',(.53,.009,.021),.77,.04,.075,.18)
    root=Vector((12.69,-6.59,.015));rows=[]
    for i in range(17):
        t=i/16;row=[]
        for k in range(144):
            a=TAU*k/144;wave=math.cos(13*a+.55*t+math.sin(3*a))
            rr=(.025+.51*t)*(1+.036*t*wave)
            row.append(root+Vector((rr*math.cos(a),-rr*math.sin(a),.018+.25*(1-t)**1.85+.044*(1+wave)*math.sin(t*math.pi*.92))))
        rows.append(row)
    cloth.rings(rows,red);old.smooth(cloth.finish('07 | floor-length circular velvet with radial folds',col))
    for pos,power in [((12.03,-6.80,.39),42),((12.61,-7.21,.35),55),((12.56,-6.03,.43),36)]:
        tree.light(col,'07 | amber light spreading across lobby tile',pos,power,(1,.375,.095),.29)
    tree.light(col,'07 | open pool beyond skirt',(11.46,-6.38,.68),172,(1,.46,.115),.48)
    for pos,power in [((12.82,-6.84,1.46),26),((12.84,-6.58,2.1),20),((12.71,-6.28,1.04),18)]:
        o=tree.light(col,'07 | 2500K needle bounce',pos,power,(1,.395,.126),.22)
        o.light_linking.receiver_collection=col
    bench_boughs(col)
    constrain(col)
    # Keep the approved camera width exactly. The change pulls both extremes
    # inward by less than a centimeter and stays inside the same crown strips.
    meshes=[o.data for o in col.objects if o.type=='MESH' and 'topper' not in o.name]
    lateral=[]
    for m in meshes:
        coords=np.empty((len(m.vertices),3),np.float32);m.vertices.foreach_get('co',coords.ravel())
        lateral.append(coords[:,0]+coords[:,1])
    low=min(a.min() for a in lateral);high=max(a.max() for a in lateral)
    center=(low+high)/2;scale=1.798*math.sqrt(2)/(high-low)
    for m,a in zip(meshes,lateral):
        coords=np.empty((len(m.vertices),3),np.float32);m.vertices.foreach_get('co',coords.ravel())
        coords[:,1]+=(a-center)*(scale-1)
        m.vertices.foreach_set('co',coords.ravel());m.update()
    constrain(col)

def link_floor(sc,col):
    receivers=bpy.data.collections.new('07 | illuminated lobby floor surfaces')
    receivers.objects.link(sc.objects['Main lobby carpet'])
    for o in col.objects:
        if o.name.startswith('07 | open pool beyond skirt'):o.light_linking.receiver_collection=receivers

def snow_cap(sc):
    cap=sc.objects['05 | rounded snow pillow and rolled front lip']
    mat=material('07 packed shelter powder',(.84,.80,.85),.92,0,0,.24)
    nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF')
    # Sample actual three-dimensional position to avoid stretching a top photograph down the lip.
    geom=nt.nodes.new('ShaderNodeNewGeometry')
    tex=nt.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=8.7;tex.inputs['Detail'].default_value=3.0
    nt.links.new(geom.outputs['Position'],tex.inputs['Vector'])
    ramp=nt.nodes.new('ShaderNodeValToRGB');nt.links.new(tex.outputs['Fac'],ramp.inputs[0])
    ramp.color_ramp.elements[0].position=.22;ramp.color_ramp.elements[0].color=(.314,.263,.335,1)
    ramp.color_ramp.elements[1].position=.76;ramp.color_ramp.elements[1].color=(.664,.535,.589,1)
    nt.links.new(ramp.outputs[0],bs.inputs['Base Color'])
    emission=nt.nodes.new('ShaderNodeEmission');nt.links.new(ramp.outputs[0],emission.inputs[0]);emission.inputs[1].default_value=.97
    mix=nt.nodes.new('ShaderNodeMixShader');mix.inputs[0].default_value=.72
    nt.links.new(bs.outputs[0],mix.inputs[1]);nt.links.new(emission.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
    cap.data.materials[0]=mat
    for v in cap.data.vertices:
        x,y,z=v.co
        v.co.z+=.013*math.sin(13*x+5*y)*math.cos(10*y-2*x)+.010*math.sin(21*y+7*x)
        bank=float(np.clip((z-3.085)/.09,0,1))
        v.co.z+=bank*(.027*math.cos(5.5*x+3*y)*math.sin(8*y-2*x)+.016*math.cos(12*x-7*y))
    # Model shaded clumps across the curved cornice. The lowest 30 percent receives the warmer tone.
    dye=cap.data.color_attributes.new(name='Packed powder depth',type='FLOAT_COLOR',domain='POINT')
    for i,v in enumerate(cap.data.vertices):
        x,y,z=v.co
        edge=min(x-7.162,11.838-x,y+10.238,-8.962-y)
        bank=.52+.48*math.sin(5.3*x+2.7*y)*math.cos(3.0*y-1.6*x)
        face=float(np.clip((z-3.056)/.162,0,1))
        sun=float(np.clip(edge/.12,0,1))
        crevice=(1-sun)*(.5+.5*math.sin(x*11+y*7))**3*(1-.55*face)
        toe=float(np.clip((.31-face)/.23,0,1))
        shade=.69+.19*face+.16*sun+.10*bank-.33*crevice
        color=np.array([.639,.423,.671])*shade+np.array([.20,.035,-.14])*toe
        dye.data[i].color=(*color,1)
    att=nt.nodes.new('ShaderNodeVertexColor');att.layer_name=dye.name
    combine=nt.nodes.new('ShaderNodeMixRGB');combine.blend_type='MULTIPLY';combine.inputs[0].default_value=.21
    nt.links.new(att.outputs[0],combine.inputs[1]);nt.links.new(ramp.outputs[0],combine.inputs[2])
    for dest in [bs.inputs['Base Color'],emission.inputs[0]]:nt.links.new(combine.outputs[0],dest)
    emission.inputs[1].default_value=1.30
    mix.inputs[0].default_value=.65
    clumps=Mesh()
    for j in range(43):
        x=7.20+j*.107+.025*math.sin(j*3.1)
        y=-10.206+.025*math.sin(j*1.41)
        z=3.155+.026*math.cos(j*.8)
        clumps.oval((x,y,z),(.080+.025*math.cos(j),.068,.064+.018*math.sin(j*1.3)),mat,16,8)
    cl=old.smooth(clumps.finish('07 | loose clumps pressed into the rolled lip',cap.users_collection[0]))
    cl['cloud_group']='marquee'
    dye2=cl.data.color_attributes.new(name=dye.name,type='FLOAT_COLOR',domain='POINT')
    for i,v in enumerate(cl.data.vertices):
        f=float(np.clip((v.co.z-3.07)/.14,0,1));dye2.data[i].color=(.42+.26*f,.30+.17*f,.47+.22*f,1)
    # Both the main pillow and its folds share the same world-sized shelter powder.
    # Unwrap down the rolled edge as well as over the top, so it cannot produce combed vertical streaks.
    for ob in (cap,cl):
        uv=ob.data.uv_layers.new(name='07 shelter powder')
        for loop in ob.data.loops:
            x,y,z=ob.data.vertices[loop.vertex_index].co
            depth=np.clip((y+10.238)/1.276,0,1)
            roll=max(0,3.21-z)*max(0,1-depth/.17)*1.3
            uv.data[loop.index].uv=((x-7.162)/4.676,np.clip(.14+.82*depth-roll,.008,.995))
    img=bpy.data.images.load(str(HERE/'powder07.png'));img.pack()
    uvnode=nt.nodes.new('ShaderNodeUVMap');uvnode.uv_map=uv.name
    sample=nt.nodes.new('ShaderNodeTexImage');sample.image=img
    nt.links.new(uvnode.outputs[0],sample.inputs[0])
    layer=nt.nodes.new('ShaderNodeMixRGB');layer.blend_type='MULTIPLY';layer.inputs[0].default_value=.31
    nt.links.new(sample.outputs[0],layer.inputs[1]);nt.links.new(att.outputs[0],layer.inputs[2])
    for dest in [bs.inputs['Base Color'],emission.inputs[0]]:nt.links.new(layer.outputs[0],dest)
    emission.inputs[1].default_value=2.14
    mix.inputs[0].default_value=.59
    sc.objects['05 | blue sky on marquee powder'].data.color=(.96,.89,.87)
    for o in sc.objects:
        if o.name.startswith('05 | tungsten reflection'):
            o.location.z-=.036;o.data.shadow_soft_size=.058;o.data.energy=1.1;o['winter_lamp_watts']=1.1
    # Short crystalline teeth interspersed with rolled, lumpy snow. Retain all 35 upper lenses.
    deck=3.05485;fringe=Mesh()
    ice=material('07 compact snow ivory tips',(.68,.66,.72),.46,.05,.22,.07)
    for i,x in enumerate((7.46,7.88,8.52,9.33,10.06,10.98,11.46)):
        fringe.tube((x,-10.23,deck+.057),(x+.006,-10.25,deck-.035-.018*(i%3)),.021,.0018,ice,9)
    fringe.finish('07 | short irregular icicles',cap.users_collection[0])['cloud_group']='marquee'

def room_fixes(sc,cap_builder=snow_cap):
    for o in sc.objects:
        if o.name.startswith(('P10 popcorn tub stack','P10 popcorn tub red band')):
            o.location.x-=.33
    # The gray sphere is the far pavement globe; its own existing cast-iron support stays.
    globe=sc.objects['P8 warm far pavement globe.001']
    globe.data=globe.data.copy()
    globe.data.materials[0]=material('07 working pavement opal globe',(1,.45,.12),.24,.04,4.2)
    col=sc.objects['05 | rounded snow pillow and rolled front lip'].users_collection[0]
    pole=Mesh()
    a=Vector((-4.320,-9.700,.04));b=Vector((-4.350,-9.726,.79))
    pole.tube(a,b,.033,.026,material('07 solid bronze pole',(.093,.069,.049),.40,.56,.11),18)
    pole.tube(a+UP*.04,a+UP*.082,.045,.040,material('07 bronze pole foot',(.16,.12,.08),.46,.50,.08),18)
    old.smooth(pole.finish('07 | continuous west forecourt lamp standard',col))
    cap_builder(sc)

def render():
    mode=sys.argv[-1];sc=bpy.context.scene
    meta=json.loads((HERE/'production.json').read_bytes())['brief104']
    setup(sc);old.apply(sc,meta);room_fixes(sc)
    col=tree.build(sc,HERE/'spruce-dye.png',sys.modules[__name__])
    controls=Circuits(sc,meta);controls.set(0)
    folder=HERE/'result';times={}
    def frame(name,rect=tree.RECT,n=176):times[name]=capture(sc,name,folder,3840,n,rect)
    for o in sc.objects:
        if o.get('cloud_group')=='xmas_festoon':o.hide_render=True
    if mode=='tree':
        tree.export(col,folder)
        link_floor(sc,col)
        frame('beauty')
        for o in sc.objects:
            if o.type in old.DRAW and o.get('cloud_group')!='xmas_tree':o.is_holdout=True
        sc.render.film_transparent=True;sc.render.image_settings.color_mode='RGBA';frame('fir-holdout')
        for o in sc.objects:
            if o.type in old.DRAW and o.get('cloud_group')!='xmas_tree':o.visible_camera=False;o.is_holdout=False
        frame('fir-isolated',n=96)
    else:
        link_floor(sc,col)
        for o in col.objects:
            if o.type=='MESH':o.visible_camera=False
        frame('lit-base')
        for key in ('marquee','west','street'):frame(key+'-base',old.RECT[key])
        controls.set(0,True);frame('marquee-off',old.RECT['marquee'],96);controls.set(0)
        for o in col.objects:
            if o.type=='LIGHT':o.hide_render=True
        for mat in {m for obj in col.objects if obj.type=='MESH' for m in obj.data.materials}:
            for node in mat.node_tree.nodes:
                if node.type=='BSDF_PRINCIPLED':node.inputs['Emission Strength'].default_value=0
        frame('shadow-only')
        # Native primary-ray coverage for developing the real lamp contribution only on carpet
        # and measuring the lit snow lip independently of the marquee board and top bulbs.
        sc.render.film_transparent=True;sc.render.image_settings.color_mode='RGBA'
        for key,rect,show in [('floor-matte',tree.RECT,{'Main lobby carpet'}),
            ('cap-matte',old.RECT['marquee'],{'05 | rounded snow pillow and rolled front lip','07 | loose clumps pressed into the rolled lip'})]:
            for o in sc.objects:
                if o.type in old.DRAW:o.is_holdout=o.name not in show
            frame(key,rect,48)
    (folder/(mode+'.json')).write_text(json.dumps({'times':times,'bulbs':sum(o.get('bulbs',0) for o in col.objects),
        'baubles':sum(o.get('baubles',0) for o in col.objects),'tier_count':8},indent=2))
if __name__=='__main__':render()
