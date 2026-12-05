"""Rebuild the approved winter fir in the corner, retaining revision 03's editable boughs and UVs."""
import math,sys
from pathlib import Path
import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ART=Path(__file__).resolve().parent
sys.path.insert(0,str(ART))
from xmas_geometry26 import Mesh,material,palette,bough,UP,RIGHT,TAU
from winter_render26 import setup,capture
WORK=ART/'xmas'/'canary'
OUT=ART/'xmas'/'tree04'
FOOT=(12.775,5.475)
RECT=(1230,680,200,260)
HEIGHT=2.50
ROOT=np.array([12.72,-6.65,.015])

def transform(points):
    """Preserve the visible spread while training the rear tips around the standee and wall."""
    a=(points-ROOT).copy()
    level=np.clip((a[:,2]/3.12-.10)/.82,0,.98)
    reach=(1-level)**.90
    across=(a[:,0]+a[:,1])*.815*reach
    back=(a[:,0]-a[:,1])*.76*reach
    # Lower boughs spread diagonally in the available corner. The tip remains over the trunk.
    t=np.clip(a[:,2]/.38,0,1)
    h=FOOT[0]-FOOT[1]-.12*t+across
    v=FOOT[1]+.065*t+(back-across)/2
    # These two limits retain a continuous plan contour along the front and right of the standee.
    low=np.minimum(5.195,12.74-h)
    high=np.minimum(5.95,12.96-h)
    # Reserve clearance before the limit and ease the last twig into it.
    def lower(x,b):return b+np.logaddexp(0,(x-b)/.024)*.024
    v=-lower(-lower(v,low),-high)
    return np.column_stack((h+v,-v,.015+a[:,2]*HEIGHT/3.12))

def points(ob):
    a=np.empty(len(ob.data.vertices)*3,np.float32)
    ob.data.vertices.foreach_get('co',a)
    return a.reshape(-1,3)

def write_points(ob,xyz):
    ob.data.vertices.foreach_set('co',np.asarray(xyz,dtype=np.float32).ravel());ob.data.update()

def register_needles(body):
    # Register small-scale needle pigment to the front of the edited boughs. UVs
    # which were stamped on the old room camera would double ornaments on folds.
    xyz=points(body);u,v,z=xyz[:,0],-xyz[:,1],xyz[:,2]
    x=900+60*(u-v);y=350+30*(u+v)-73.484692*z
    rows=np.linspace(y.min(),y.max(),31)
    lo=[];hi=[]
    for row in rows:
        visible=x[np.abs(y-row)<4.0]
        lo.append(float(visible.min()) if visible.size else float(np.median(x)))
        hi.append(float(visible.max()) if visible.size else float(np.median(x)))
    left=np.interp(y,rows,lo);right=np.interp(y,rows,hi)
    tx=np.clip((x-left)/np.maximum(1,right-left),.035,.965)
    ty=np.clip((y-rows[0])/(rows[-1]-rows[0]),0,1)
    ref_y=711+222*ty
    ref_rows=[711,732,757,790,820,850,878,900,918,933]
    ref_left=[1284,1277,1266,1252,1242,1228,1219,1215,1226,1265]
    ref_right=[1291,1300,1310,1323,1335,1344,1350,1350,1336,1302]
    ref_x=np.interp(ref_y,ref_rows,ref_left)*(1-tx)+np.interp(ref_y,ref_rows,ref_right)*tx
    uv=body.data.uv_layers.get('Christmas paint') or body.data.uv_layers.new(name='Christmas paint')
    loops=np.empty(len(body.data.loops),dtype=np.int32);body.data.loops.foreach_get('vertex_index',loops)
    coords=np.stack((ref_x/1920,1-ref_y/1080),axis=1)
    uv.data.foreach_set('uv',coords[loops].astype('float32').ravel())

def front_detail(body,col,p,rng):
    """Seat individual sprays, lamp filaments and hanging ornaments on the visible bough surface."""
    data=body.data;data.calc_loop_triangles()
    bvh=BVHTree.FromPolygons([v.co.copy() for v in data.vertices],
                            [t.vertices[:] for t in data.loop_triangles],all_triangles=True)
    xyz=points(body);sx=900+60*(xyz[:,0]+xyz[:,1]);sy=350+30*(xyz[:,0]-xyz[:,1])-73.484692*xyz[:,2]
    top=sy.min();length=np.ptp(sy);direction=Vector((-73.484692/60,73.484692/60,-1)).normalized()
    def hit(q,t):
        y=top+t*length;strip=sx[np.abs(sy-y)<2.6]
        if not len(strip):return None
        x=np.quantile(strip,.012)*(1-q)+np.quantile(strip,.988)*q
        s=(y-350+73.484692*4)/30;d=(x-900)/60
        at=bvh.ray_cast(Vector(((s+d)/2,(d-s)/2,4)),direction)[0]
        return at-direction*.016 if at else None
    needles=Mesh();garland=Mesh();berries=Mesh()
    dark=material('fir 04 blue-green needle shadow',(.023,.081,.037),.92)
    pine=material('fir 04 balsam needles',(.044,.144,.056),.83)
    fresh=material('fir 04 fresh needle faces',(.074,.21,.076),.76)
    for i in range(1450):
        q=rng.uniform(.012,.988);t=rng.uniform(.035,.975);at=hit(q,t)
        if at is None:continue
        # Balsam leaves run to either side of short, drooping lateral sprays.
        side=1 if q>.5 else -1
        axis=(RIGHT*(side*rng.uniform(.13,.96))+UP*rng.uniform(-1,-.28)).normalized()
        across=(RIGHT*-axis.z+UP*axis.dot(RIGHT)).normalized()
        run=rng.uniform(.038,.080)*(.68+.48*t)
        for j in range(6):
            root=at+axis*(run*j/7)
            for sign in (-1,1):
                point=root+axis*run*.40+across*(sign*run*(.31-.025*j))
                needles.add([root,root+across*sign*.0065,point,root+axis*.009],
                            [(0,1,2),(0,2,3)],[dark,pine,pine,fresh][(i+j)%4])
    needles.finish('Fir 04 | individual double-ranked front needles',col)
    cord=material('fir 04 copper-wire fairy lights',(.071,.044,.010),.53,.39)
    lamp_colors=[(1,.38,.045),(1,.54,.12),(.85,.035,.012),(1,.64,.20),(.07,.55,.14),(1,.43,.06)]
    lamps=[material('fir 04 front lit lens '+str(i),c,.26,.08,2.1) for i,c in enumerate(lamp_colors)]
    for tier,(t0,num) in enumerate([(.15,7),(.31,10),(.48,13),(.65,17),(.82,20)]):
        prev=None
        for i in range(num):
            q=.04+.92*i/(num-1);t=t0+.055*math.sin(math.pi*q)+.045*(q-.5)*(-1)**tier
            at=hit(q,t)
            if at is None:prev=None;continue
            at-=direction*.018
            if prev is not None:garland.tube(prev,at,.0027,.0027,cord,5)
            prev=at;s=.012+.004*t
            garland.oval(at,(s,s,.020),lamps[(i+2*tier)%len(lamps)],10,6)
            if i%4==2:
                light=bpy.data.lights.new('Fir 04 | local incandescent bounce','POINT')
                light.energy=1.5;light.color=(1,.65,.29);light.shadow_soft_size=.075
                ob=bpy.data.objects.new(light.name,light);col.objects.link(ob)
                ob.location=at-direction*.065;ob.light_linking.receiver_collection=col
                ob['cloud_group']='xmas_tree'
    garland.finish('Fir 04 | front spiral filaments on boughs',col)
    red=material('fir 04 lacquer baubles',(.60,.008,.013),.14,.47)
    brass=material('fir 04 antique gold baubles',(.91,.42,.045),.23,.56)
    for i,(q,t,r) in enumerate([(.37,.25,.033),(.71,.34,.037),(.23,.45,.042),(.50,.49,.052),(.79,.54,.040),
                                (.18,.63,.040),(.64,.64,.050),(.40,.71,.043),(.84,.72,.041),(.21,.84,.065),
                                (.53,.82,.055),(.72,.88,.042),(.38,.93,.039)]):
        at=hit(q,t)
        if at is None:continue
        at-=direction*(r+.018)
        berries.oval(at,(r,r,r*1.03),brass if i%3==1 else red,16,10)
        berries.oval(at+UP*(r+.002),(.012,.012,.008),p['gold'],8,4)
    berries.finish('Fir 04 | clipped red and gold front ornaments',col)

def build(scene):
    col=bpy.data.collections['Christmas | bench-end fir']
    for ob in list(col.objects):bpy.data.objects.remove(ob,do_unlink=True)
    with bpy.data.libraries.load(str(ART/'xmas/styled_xmas_lobby03.blend'),link=False) as (available,parts):
        parts.objects=['fir branch tiers']
    body=parts.objects[0];col.objects.link(body)
    raw=points(body).astype(float)
    lean=.23*.707*np.clip((raw[:,2]-.14)/.65,0,1)
    raw[:,0]-=lean;raw[:,1]-=lean
    shape=transform(raw)
    tip=shape[:,2]>2.05
    shape[tip,2]=2.05+(shape[tip,2]-2.05)*.47
    write_points(body,shape)
    register_needles(body)
    # Replace the old projected hot cores with the emitter-free pigment of the production master.
    pigment=next(im for im in bpy.data.images if im.name.startswith('neutral-paint.png'))
    for m in body.data.materials:
        if m and m.node_tree:
            for n in m.node_tree.nodes:
                if n.type=='TEX_IMAGE' and n.image and 'concept-lobby03' in n.image.name:n.image=pigment
            tex=next((n for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image==pigment),None)
            if tex:
                links=[link.to_socket for link in tex.outputs['Color'].links]
                dye=m.node_tree.nodes.new('ShaderNodeVectorMath');dye.operation='MULTIPLY'
                dye.inputs[1].default_value=(.51,.85,.58)
                m.node_tree.links.new(tex.outputs['Color'],dye.inputs[0])
                for socket in links:m.node_tree.links.new(dye.outputs[0],socket)
    p=palette()
    needles=Mesh();timber=Mesh();bulbs=Mesh();ornaments=Mesh();skirt=Mesh()
    rng=np.random.default_rng(2604)
    spruces={'pine':material('fir 04 deep spruce',(.023,.078,.032),.86),
             'tips':material('fir 04 silvery fresh tips',(.052,.15,.063),.76)}
    for i in range(940):
        t=rng.uniform(.035,.94);ang=i*2.399963+rng.uniform(-.12,.12)
        length=.78*(1-t)**.70*rng.uniform(.90,1.04)
        ray=Vector((math.cos(ang),math.sin(ang),0))
        tip=Vector(ROOT)+UP*(3.12*(.103+.79*t))+ray*length
        width=.028+.012*(1-t)
        bough(needles,tip-ray*(.095+.025*(1-t))+UP*.055,tip,width,spruces)
    twig=needles.finish('Fir 04 | 940 layered outer spruce sprays',col)
    write_points(twig,transform(points(twig)))
    def pos(t,a,extra=0):
        r=.78*(1-t)**.70+extra
        point=ROOT+np.array((r*math.cos(a),r*math.sin(a),3.12*(.125+.78*t)))
        return Vector(transform(point[None,:])[0])
    cord=material('fir 04 forest green twisted light cord',(.018,.035,.017),.68)
    colors=[(1,.38,.055),(.95,.018,.012),(1,.62,.18),(.025,.40,.09),(1,.24,.025),(.035,.22,.85)]
    lenses=[material('fir 04 colored glass '+str(i),c,.18,.12,1.7) for i,c in enumerate(colors)]
    filament=material('fir 04 incandescent filament',(1,.64,.22),.3,0,4)
    rows=[]
    for i in range(185):
        t=.015+.95*i/184;ang=TAU*(4.15*t+.11)
        at=pos(t,ang,.052);rows.append(at)
        if i%2==0:
            s=.020*(1-.38*t);bulbs.oval(at,(s,s,s*1.36),lenses[(i//2)%len(lenses)],10,6)
            bulbs.oval(at+Vector((.008,-.008,.006)),(.008,.008,.009),filament,8,4)
    bulbs.line(rows,.004,cord)
    bulbs.finish('Fir 04 | spiral cord and 93 steady emissive glass lamps',col)
    cranberry=material('fir 04 blown cranberry glass',(.55,.009,.017),.16,.52)
    gold=material('fir 04 blown gold glass',(.90,.47,.060),.19,.66)
    for i in range(48):
        t=(i+.45)/50;ang=i*2.399963+.9
        at=pos(t,ang,.044);r=.044*(1-.38*t)
        ornaments.oval(at-UP*r,(r,r,r*1.04),cranberry if i%3 else gold,14,8)
        ornaments.oval(at+UP*.002,(r*.34,r*.34,.009),p['gold'],8,4)
    ornaments.finish('Fir 04 | red and gold blown ornaments',col)
    root=Vector((FOOT[0],-FOOT[1],.015))
    timber.tube(root,root+UP*2.32,.046,.009,p['bark'],12)
    starcenter=Vector(transform((ROOT+np.array([0,0,3.12*(2.5-.16)/2.5]))[None,:])[0])
    outline=[starcenter+(RIGHT*math.sin(i*TAU/10)+UP*math.cos(i*TAU/10))*.16*(.43 if i%2 else 1) for i in range(10)]
    timber.add(outline+[starcenter+Vector((.036,-.036,0))],[(10,i,(i+1)%10) for i in range(10)],p['star'])
    star=timber.finish('Fir 04 | trunk and dimensional gold star',col)
    facet=material('fir 04 bevel in old gold',(.83,.30,.022),.32,.42,.45)
    star.data.materials.append(facet)
    for face in list(star.data.polygons)[-10::2]:face.material_index=len(star.data.materials)-1
    velvet=material('fir 04 claret velvet skirt',(.52,.009,.023),.88,0,.07,.19)
    hem=material('fir 04 wine hem',(.22,.003,.008),.85)
    rings=[]
    for rr,z in [(.04,.088),(.20,.052),(.35,.028),(.37,.017)]:
        row=[]
        for i in range(72):
            ang=TAU*i/72;rad=rr*(1+.035*math.cos(9*ang))
            q=root+Vector((rad*math.cos(ang)-.13*rr/.37,rad*.85*math.sin(ang),z+.009*math.cos(9*ang)))
            q.x=min(12.97,q.x);row.append(q)
        rings.append(row)
    skirt.rings(rings[:3],velvet);skirt.rings(rings[2:],hem)
    skirt.finish('Fir 04 | pleated red velvet skirt with bound hem',col)
    front_detail(body,col,p,rng)
    xyz=[];faces=[]
    for ob in col.objects:
        if ob.type!='MESH':continue
        ob['cloud_group']='xmas_tree';o=points(ob)
        # Bound entire glass ornaments and skirt vertices as well as woody tips.
        h=o[:,0]+o[:,1];v=np.clip(-o[:,1],np.minimum(5.185,12.72-h),np.minimum(5.970,12.98-h))
        o[:,0]=h+v;o[:,1]=-v;write_points(ob,o)
        ob.data.calc_loop_triangles()
        f=np.empty(len(ob.data.loop_triangles)*3,np.int32);ob.data.loop_triangles.foreach_get('vertices',f)
        faces.append(f.reshape(-1,3)+sum(len(x) for x in xyz));xyz.append(o.copy())
    np.savez_compressed(OUT/'mesh.npz',xyz=np.vstack(xyz),tri=np.vstack(faces),foot=FOOT)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'winter-full-tree.blend'),compress=True)

def render(sc):
    setup(sc)
    for ob in sc.objects:
        if ob.type in ('MESH','CURVE','FONT','SURFACE','VOLUME') and ob.get('cloud_group')!='xmas_tree':
            ob.is_holdout=True
    sc.render.film_transparent=True;sc.render.image_settings.color_mode='RGBA'
    capture(sc,'native-fir',OUT,3840,192,RECT)

if __name__=='__main__':
    OUT.mkdir(exist_ok=True)
    if '--build' in sys.argv:build(bpy.context.scene)
    render(bpy.context.scene)
