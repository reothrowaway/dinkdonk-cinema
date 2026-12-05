"""Adapt the approved Christmas scene for native resolution, movable lights and depth cuts."""
import json,math,sys
from pathlib import Path
import bpy,bmesh,numpy as np
from mathutils import Vector
ART=Path(__file__).resolve().parent
sys.path.insert(0,str(ART))
from xmas_geometry26 import Mesh,tree,palette,material,UP,bough
from xmas_projection26 import Paint
from winter_festoon26 import GLASS
from build_blockout_xmas01 import SOURCES,INPUT
WORK=ART/'xmas'/'canary'
GAPS=[(.2,1.8),(7.4,7.9),(9.,10.)]
STREET=INPUT/'rerender96/bundle96/bundle/pipe/production.json'

def restore_fixtures(scene):
    # Load original slot identities, including polygon assignments on multi-material leaves.
    # A full camera coat flattened them during concept matching.
    prefixes=('P8 lit recessed window','D3 window uneven','P8 lit office','M80 ','D6 ','D7 tufted',
              'D3 cafe','P91 ','D3 window interior','P8 deep window reveal','P8 window sill')
    states=json.loads(STREET.read_bytes())['brief96']['items']
    native={n for r in states.values() if isinstance(r,dict) for key in ('objects','emission_off','goes_dark_with_it')
            for n in r.get(key,[])}
    native.update(r['object'] for r in states.values() if isinstance(r,dict) and isinstance(r.get('object'),str))
    names=[o.name for o in scene.objects if o.type=='MESH' and
           (o.name in native or o.name.startswith(prefixes) or o.get('anim_id') or 'window' in o.name.lower()) and
           any(m and ('camera paint' in m.name or any(n.type=='GROUP' and n.node_tree and
               'painted window' in n.node_tree.name for n in m.node_tree.nodes)) for m in o.data.materials if m and m.node_tree)]
    originals={m.name:m for m in bpy.data.materials}
    slot_names=json.loads((WORK/'source-slots.json').read_bytes())
    with bpy.data.libraries.load(str(INPUT/SOURCES['lobby']),link=False) as (available,parts):
        ids=[n for n in names if n in available.objects]
        parts.objects=ids.copy()
    for name,src in zip(ids,parts.objects):
        dst=scene.objects[name]
        if len(src.data.polygons)!=len(dst.data.polygons):raise RuntimeError(name)
        dst.data.materials.clear()
        for key,mat in zip(slot_names[name],src.data.materials):dst.data.materials.append(originals.get(key,mat))
        idx=np.empty(len(src.data.polygons),np.int32)
        src.data.polygons.foreach_get('material_index',idx);dst.data.polygons.foreach_set('material_index',idx)
    for o in parts.objects:
        bpy.data.objects.remove(o,do_unlink=True)
    return len(ids)

def register_mask(mat,material_source):
    # World-space gates cover the complete plowed openings and the four reflective ruts.
    nt=mat.node_tree
    out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output)
    old=out.inputs['Surface'].links[0].from_socket
    xyz=nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(nt.nodes.new('ShaderNodeNewGeometry').outputs['Position'],xyz.inputs[0])
    def op(method,a,b):
        n=nt.nodes.new('ShaderNodeMath');n.operation=method
        for i,k in enumerate([a,b]):
            if isinstance(k,(float,int)):n.inputs[i].default_value=k
            else:nt.links.new(k,n.inputs[i])
        return n.outputs[0]
    x,y=xyz.outputs[:2]
    v=op('MULTIPLY',y,-1)
    def interval(x,lo,hi):return op('MULTIPLY',op('GREATER_THAN',x,lo),op('LESS_THAN',x,hi))
    holes=interval(x,*GAPS[0])
    for limits in GAPS[1:]:holes=op('MAXIMUM',holes,interval(x,*limits))
    holes=op('MULTIPLY',holes,interval(v,10.05,10.85))
    # The approved surface already has four wet tracks. Substituting uniform wet
    # asphalt across them erased the broken reflections at native resolution.
    ground=nt.nodes.new('ShaderNodeBsdfPrincipled')
    ground.inputs['Base Color'].default_value=(.105,.13,.16,1)
    ground.inputs['Roughness'].default_value=.21 if material_source=='road' else .58
    noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=70
    nt.links.new(nt.nodes.get('Geometry').outputs['Position'],noise.inputs['Vector'])
    bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.007;bump.inputs['Strength'].default_value=.21
    nt.links.new(noise.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs[0],ground.inputs['Normal'])
    mix=nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(holes,mix.inputs[0]);nt.links.new(old,mix.inputs[1]);nt.links.new(ground.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],out.inputs[0])

def groom(scene,paint,p):
    """Twigs, needle tips and lens highlights have camera-independent silhouettes at 4K."""
    rng=np.random.default_rng(26)
    for ob in list(scene.objects):
        if ob.type!='MESH' or not ob.data.materials:continue
        mat=ob.data.materials[0]
        if not mat or not mat.name.endswith('camera paint | woven pine'):continue
        vertices=list(ob.data.vertices)
        if len(vertices)%12:continue
        mesh=Mesh()
        for i in range(0,len(vertices),12):
            ring=[v.co.copy() for v in vertices[i:i+12]]
            center=sum(ring,Vector())/12
            for j in [0,2,4,6,8,10]:
                edge=ring[(j+i//12)%12]
                ray=edge-center
                width=min(.069,max(.015,ray.length*.52))
                v=Vector(tuple(rng.uniform(-.6,.6,3)))
                bough(mesh,center+ray*.68,edge+ray*.18+v*width,width,p)
        detail=mesh.finish(ob.name+' | spruce sprays',ob.users_collection[0])
        detail['cloud_group']=ob.get('cloud_group','background')
    # Give the snow roll a diffuse ice-grain surface. The separate metal bulb rail owns its lamps.
    cap=scene.objects['marquee rounded snow cornice']
    cap.data.materials.clear()
    snow=material('marquee powder crystals',(.68,.76,.87),.86,0,.69,.26)
    nt=snow.node_tree
    grain=nt.nodes.new('ShaderNodeTexNoise');grain.inputs['Scale'].default_value=9.0
    nt.links.new(nt.nodes.new('ShaderNodeNewGeometry').outputs['Position'],grain.inputs['Vector'])
    color=nt.nodes.new('ShaderNodeValToRGB')
    color.color_ramp.elements[0].color=(.27,.31,.48,1)
    color.color_ramp.elements[1].color=(.82,.81,.94,1)
    nt.links.new(grain.outputs['Fac'],color.inputs[0])
    shader=nt.nodes.get('Principled BSDF')
    for inp in ('Base Color','Emission Color'):nt.links.new(color.outputs[0],shader.inputs[inp])
    cap.data.materials.append(snow)
    bulbs=Mesh()
    deps=bpy.context.evaluated_depsgraph_get()
    for x,y,r in json.loads((WORK/'lenses.json').read_bytes()):
        origin=paint.cam.matrix_world@Vector((paint.origin.x+x/960*paint.span.x,paint.origin.y-y/540*paint.span.y,0))
        hit,pos,_,_,ob,_=scene.ray_cast(deps,origin,-paint.front)
        if not hit or not ob or ob.type!='MESH':continue
        if not any(m and 'camera paint | woven pine' in m.name for m in ob.data.materials):continue
        radius=min(.028,max(.009,r*paint.span.x/960))
        bulbs.oval(pos+paint.front*radius,(radius,radius,radius*1.1),p['amber'],8,4)
    if bulbs.faces:bulbs.finish('individually mounted Christmas glass on garlands',cap.users_collection[0])

def compact_fir_finish(scene,col,neutral):
    """Re-register the approved full tree's needle color on the smaller editable branch mesh."""
    paint=Paint(scene,'lobby')
    root=np.array([12.72,-6.65,.015])
    for ob in col.objects:
        if ob.name not in ('fir branch tiers','outer needle sprays on compact fir'):continue
        data=ob.data
        if ob.name=='fir branch tiers':
            for v in list(data.vertices)[:13*3*36]:
                v.co.x=12.72+(v.co.x-12.72)*.66
                v.co.y=-6.65+(v.co.y+6.65)*.66
        raw=np.empty(len(data.vertices)*3,np.float32);data.vertices.foreach_get('co',raw)
        old=(raw.reshape(-1,3)-root)*np.array([.78/.185,.78/.185,3.12/2.2])+root
        old[:,:2]+=(.23*.707*np.clip((old[:,2]-.14)/.65,0,1))[:,None]
        cam=np.array(scene.camera.matrix_world.inverted()@ob.matrix_world)
        xy=old@cam[:2,:3].T+cam[:2,3]
        xy[:,0]=(xy[:,0]-paint.origin.x)/paint.span.x;xy[:,1]=(xy[:,1]-paint.origin.y)/paint.span.y+1
        loops=np.empty(len(data.loops),np.int32);data.loops.foreach_get('vertex_index',loops)
        uv=data.uv_layers.new(name='Fir needle color');uv.data.foreach_set('uv',xy[loops].astype('float32').ravel())
        for i,source in enumerate(list(data.materials)):
            m=source.copy();nt=m.node_tree
            tex=nt.nodes.new('ShaderNodeTexImage');tex.image=neutral
            coord=nt.nodes.new('ShaderNodeUVMap');coord.uv_map=uv.name
            nt.links.new(coord.outputs[0],tex.inputs[0])
            bsdf=nt.nodes.get('Principled BSDF')
            nt.links.new(tex.outputs['Color'],bsdf.inputs['Base Color'])
            bsdf.inputs['Emission Strength'].default_value=0
            data.materials[i]=m

def main():
    s=bpy.context.scene
    neutral=bpy.data.images.load(str(WORK/'neutral-paint.png'))
    neutral.colorspace_settings.name='AgX Base sRGB';neutral.pack()
    restored=restore_fixtures(s)
    for nt in [m.node_tree for m in bpy.data.materials if m.node_tree]+list(bpy.data.node_groups):
        for n in nt.nodes:
            if n.type=='TEX_IMAGE' and n.image and 'concept-lobby03' in n.image.name:n.image=neutral
    dynamic=bpy.data.images.load(str(WORK/'live-receiver-mask.png'));dynamic.colorspace_settings.name='Non-Color';dynamic.pack()
    def gate(nt,uv):
        tex=nt.nodes.new('ShaderNodeTexImage');tex.image=dynamic
        nt.links.new(uv,tex.inputs['Vector']);return tex.outputs['Color']
    recess=bpy.data.node_groups['Christmas | painted window and doorway finish']
    node=next(n for n in recess.nodes if n.type=='GROUP_OUTPUT')
    original=next(n for n in recess.nodes if n.type=='GROUP_INPUT')
    uv=next(n for n in recess.nodes if n.type=='UVMAP')
    mix=recess.nodes.new('ShaderNodeMixShader')
    recess.links.new(node.inputs[0].links[0].from_socket,mix.inputs[1]);recess.links.new(original.outputs[0],mix.inputs[2])
    recess.links.new(gate(recess,uv.outputs[0]),mix.inputs[0]);recess.links.new(mix.outputs[0],node.inputs[0])
    for mat in list(bpy.data.materials):
        if not mat.name.startswith('Christmas | camera paint |'):continue
        nt=mat.node_tree;uv=next(n for n in nt.nodes if n.type=='UVMAP')
        dest=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
        mix=nt.nodes.new('ShaderNodeMixShader')
        nt.links.new(dest.inputs[0].links[0].from_socket,mix.inputs[1])
        bsdf=nt.nodes.new('ShaderNodeBsdfPrincipled')
        if any(s in mat.name for s in ('snow','powder','walk','slush')):
            bsdf.inputs['Base Color'].default_value=(.50,.54,.66,1)
            bsdf.inputs['Roughness'].default_value=.23 if 'slush' in mat.name else .72
        elif 'pine' in mat.name:bsdf.inputs['Base Color'].default_value=(.028,.105,.043,1)
        else:bsdf.inputs['Base Color'].default_value=(.095,.071,.064,1)
        nt.links.new(bsdf.outputs[0],mix.inputs[2]);nt.links.new(gate(nt,uv.outputs[0]),mix.inputs[0])
        nt.links.new(mix.outputs[0],dest.inputs[0])
    for kind,source in [('walk and plowed edge','walk'),('wet slush','road')]:
        register_mask(bpy.data.materials['Christmas | camera paint | '+kind],source)
    gone=0
    removed={'stops':0,'arrival_lane':0,'snowball_area':0}
    for o in s.objects:
        if not o.name.startswith('plowed curb bank'):continue
        bm=bmesh.new();bm.from_mesh(o.data);vs=list(bm.verts)
        assert len(vs)%60==0
        drop=[]
        for i in range(0,len(vs),60):
            group=vs[i:i+60]
            lo=min(v.co.x for v in group);hi=max(v.co.x for v in group)
            edge=min(-v.co.y for v in group)
            region=('stops' if edge<10.85 and any(lo<=r and hi>=l for l,r in GAPS) else
                    'arrival_lane' if edge<=10.05 else 'snowball_area' if edge<=10.14 and lo<=6.20 and hi>=3.42 else None)
            if region:drop.extend(group);gone+=1;removed[region]+=1
        bmesh.ops.delete(bm,geom=drop,context='VERTS');bm.to_mesh(o.data);bm.free()
    col=bpy.data.collections['Christmas | bench-end fir']
    for o in list(col.objects):bpy.data.objects.remove(o,do_unlink=True)
    p=palette()
    tree(col,p,(12.72,-6.65,.015),.185,2.2)
    # Fine sprays break the smooth tier silhouettes. Keep tip radius inside the measured existing outline.
    needles=Mesh();rng=np.random.default_rng(42)
    for i in range(650):
        t=rng.uniform(.09,.9);a=i*2.399963
        rr=.180*(1-t)**.70
        radial=Vector((math.cos(a),math.sin(a),0))
        tip=Vector((12.72,-6.65,.015+2.2*t))+radial*(rr+rng.uniform(.005,.021))
        bough(needles,tip-radial*.039+UP*.049,tip,.019,p)
    needles.finish('outer needle sprays on compact fir',col)
    compact_fir_finish(s,col,neutral)
    coords=[];tri=[];radius=0
    for o in col.objects:
        data=o.data
        off=len(coords);data.calc_loop_triangles()
        for v in data.vertices:
            x,y,z=v.co
            coords.append((900+60*(x+y),350+30*(x-y)-73.484692*z))
            radius=max(radius,abs(x-12.72),abs(y+6.65))
        tri.extend([[off+i for i in t.vertices] for t in data.loop_triangles])
        o['cloud_group']='xmas_tree'
    np.savez_compressed(WORK/'tree.npz',xy=np.array(coords,np.float32),faces=np.array(tri,np.int32),radius=radius,height=2.2)
    (WORK/'curb-clearance.json').write_text(json.dumps({'openings':GAPS,'clumps_removed':removed,'arrival_end_v':10.05,'snowball_end_v':10.14},indent=2))
    # The return-wall mounting points come from the approved traced bows in the actual set.
    bow=[o for o in s.objects if o.name.startswith(('folded velvet loop','notched ribbon tail'))]
    paint=Paint(s,'lobby')
    groom(s,paint,p)
    for x,y in [(463,65),(548,110),(653,161),(750,211),(852,256)]:
        anchor=paint.at(x,y,(1,-.055))
        for obj in bow:
            pts=[v.co for v in obj.data.vertices]
            if (sum(pts,Vector())/len(pts)-anchor).length<.42:
                for v in obj.data.vertices:v.co=anchor+(v.co-anchor)*1.5
                obj.data.materials.clear();obj.data.materials.append(p['red'])
    metal=Mesh(); start=paint.at(453,58,(1,-.055));end=paint.at(958,314,(1,-.055))
    count=round((end-start).length/.60)
    for i in range(count):
        q=start.lerp(end,(i+.5)/count)+paint.front*.13
        metal.tube(q-UP*.12,q,.006,.006,p['cord']);metal.oval(q-UP*.16,(.06,.06,.06),p['gold'],16,8)
    metal.finish('rear fascia gold glass, 120 mm',bow[0].users_collection[0])
    old=[o for o in s.objects if o.name.startswith('cross-street festoon')]
    hanger=old[0].users_collection[0]
    for o in old:bpy.data.objects.remove(o,do_unlink=True)
    wire=material('foreground braided cable',(.014,.019,.016))
    colors=[(1,.16,.09),(1,.57,.11),(.17,.61,1),(1,.64,.14),(.82,.07,.29),(.12,.74,.21)]
    glass=[material('foreground glass '+str(i),color,.22,.05,4) for i,color in enumerate(colors)]
    cable=Mesh();last=None
    for i,(x,y) in enumerate(GLASS):
        top=paint.at(x,y-6,(1,-13.80));center=paint.at(x,y,(1,-13.80))
        if last is not None:cable.tube(last,top,.013,.013,wire)
        last=top;cable.tube(top,center,.010,.008,wire)
        cable.oval(center,(.032,.032,.064),glass[(i-1)%len(glass)],12,6)
    fixture=cable.finish('cross-street festoon, intact front cable and glass',hanger)
    fixture['cloud_group']='xmas_festoon';fixture['page_z_index']=69000
    # Assign garland, snow cap and lamps belonging to the marquee to its own production cut.
    for o in s.objects:
        if 'marquee front and east return' in str([c.name for c in o.users_collection]) or o.name=='marquee rounded snow cornice':
            o['cloud_group']='marquee'
    circuit_names={'D6 unlit neon glass'}|{o['d6_on_material'] for o in s.objects if o.get('d6_tube_state')}
    plan=json.loads(STREET.read_bytes())['brief96']['items']
    missing=sorted({n for key in ('door_cabge','door_noodles','dog','snarkers') for k in ('show','glints')
                    for n in plan[key].get(k,[]) if n not in s.objects})
    with bpy.data.libraries.load(str(STREET.with_name('scene.blend')),link=False) as (available,parts):
        assert set(missing)<=set(available.objects),set(missing)-set(available.objects)
        parts.objects=missing.copy()
    occupants=bpy.data.collections.new('Winter street | alternate states')
    s.collection.children.link(occupants)
    for ob in parts.objects:
        occupants.objects.link(ob);ob.hide_render=True
    street_mats={r[key] for r in plan.values() if isinstance(r,dict) for key in ('material_other_state','material_off') if key in r}
    with bpy.data.libraries.load(str(INPUT/SOURCES['lobby']),link=False) as (available,parts):
        desired=[next((n for n in available.materials if n.startswith('D10 wet ') and n.endswith(' | '+k)),k) for k in circuit_names]
        desired+=sorted(street_mats)
        parts.materials=[n for n in desired if not bpy.data.materials.get(n)]
    for n in desired:bpy.data.materials[n].use_fake_user=True
    bpy.data.orphans_purge(do_recursive=True)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(WORK/'winter.blend'),compress=True)
    print('WINTER',restored,'source fixtures restored;',gone,'bank clumps removed;',count,'glass baubles; actual radius',radius)

if __name__=='__main__':
    if '--source-slots' in sys.argv:
        (WORK/'source-slots.json').write_text(json.dumps({o.name:[m.name if m else None for m in o.data.materials]
            for o in bpy.context.scene.objects if o.type=='MESH'}))
    else:main()
