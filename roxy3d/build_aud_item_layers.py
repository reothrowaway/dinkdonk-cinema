"""Render only the approved D02 props and A3 overlays in the live 15 lighting rig.

Blender -b -P this_file -- lit|dark. No auditorium plate is rendered.
"""
import json
import math
import sys
import time
from pathlib import Path

import bpy
from mathutils import Vector

sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import build_items_d01 as library

ROOT = library.ROOT
ROOM = ROOT / 'aud-moody/roxy_cinema_moody04.blend'
PROPS = ROOT / 'items-d/items_d02.blend'
SCRATCH = ROOT / 'qa-night/items-d-production'
LAYOUT = json.loads((ROOT/'qa11/cinema_layout_15.json').read_text())
ZPP = 73.4846922835
PORT = Vector((7.1,-14.9,580/ZPP))
PORT_RECT = (535,402,50,49)
BEAM_RECT = (535,138,958,477)


def site(name):
    if name in ('phone','glasses'):
        row_name,u = ('F',6.1) if name=='phone' else ('D',11.7)
        row=next(r for r in LAYOUT['rows'] if r['row']==row_name)
        return (u,row['v']+.2,row['floor_zpx_world']+64,.0085,row_name)
    if name in library.VENDOR:
        return (6.15,4.14,46,.009,'aisle')
    if name in library.ICES:
        return (3.475,8.7,96+54,.016,'aisle')
    kind=name.split('-')[0]
    u,v={'napkin':(4.1,4.38),'kernels':(9.5,4.27),'box':(13.75,4.16),
         'cup':(6.23,1.82),'wrapper':(12.45,1.9)}[kind]
    return (u,v,24.8,.010,'floor')


def prepare_props(scene):
    names=library.NAMES[:-1]
    with bpy.data.libraries.load(str(PROPS)) as (src,dst):
        dst.collections=[f'{library.NAMES.index(n):02}  {n}' for n in names]
    parts={}
    for name,collection in zip(names,dst.collections):
        assert collection is not None,name
        scene.collection.children.link(collection)
        objects=list(collection.objects)
        pivot=next(o for o in objects if o.type=='EMPTY' and o.parent not in objects)
        u,v,z,scale,zone=site(name)
        pivot.parent=None
        pivot.location=(u,-v,z/ZPP)
        pivot.rotation_euler=(0,0,math.pi/4)
        pivot.scale=(scale,)*3
        receivers=['Receivers - room excluding matte screen']
        if zone in ('floor','aisle'):
            receivers.append('Fill receivers floor and cut structure')
            if v<5:receivers.append('A03 front row screen reflection')
        else:
            receivers.extend(['Fill receivers row '+zone,'A03 seat receivers'])
        for o in objects:
            if o.type=='LIGHT':
                o.data.energy*=scale**2
                o.data.shadow_soft_size*=scale
            elif o.type in ('MESH','FONT','CURVE'):
                for receiver in receivers:
                    bpy.data.collections[receiver].objects.link(o)
            o.hide_render=True
        parts[name]=(objects,Vector(pivot.location),scale)
    return parts


def material(label,color,metal=0,rough=.5,emission=0):
    mat=bpy.data.materials.new(label)
    mat.use_nodes=True
    p=mat.node_tree.nodes.get('Principled BSDF')
    for key,value in [('Base Color',(*color,1)),('Metallic',metal),('Roughness',rough),
                      ('Emission Color',(*color,1)),('Emission Strength',emission)]:
        p.inputs[key].default_value=value
    return mat


def port():
    steel=material('A3 charcoal powdercoat',(.043,.036,.039),.68,.32)
    gasket=material('A3 matte rubber gasket',(.012,.014,.016),.08,.8)
    glass=material('A3 inclined optical glass',(.038,.064,.076),.64,.105)
    lens=material('A3 dormant optic',(.031,.037,.04),.73,.12)
    on=material('A3 projection lamp',(1,1,1),0,.25,7)
    body=[]
    def block(name,offset,dims,mat):
        bpy.ops.mesh.primitive_cube_add(size=1,location=PORT+Vector(offset))
        ob=bpy.context.object;ob.name='A3 '+name;ob.dimensions=dims
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        bevel=ob.modifiers.new('Folded edge','BEVEL');bevel.width=.009;bevel.segments=3
        ob.modifiers.new('Flat steel faces','WEIGHTED_NORMAL')
        ob.data.materials.append(mat);body.append(ob)
        return ob
    block('rear booth lining',(0,.04,0),(.64,.12,.40),gasket)
    block('optical pane',(0,-.034,0),(.55,.016,.30),glass).rotation_euler.x=.08
    for side in (-1,1):
        block('side jamb',(side*.303,-.063,0),(.041,.09,.39),steel)
        block('folded flange',(0,-.068,side*.18),(.60,.085,.037),steel)
    def optic(name,r,y,mat):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=16,location=PORT+Vector((0,y,0)))
        ob=bpy.context.object;ob.name=name;ob.scale=(r,r*.21,r);ob.data.materials.append(mat)
        return ob
    body.append(optic('A3 lens barrel',.098,-.056,lens))
    light=optic('A3 lit lens',.071,-.081,on)
    for ob in body:
        bpy.data.collections['Receivers - room excluding matte screen'].objects.link(ob)
    return body,light


def volumetric_throw():
    # A square-ended projection frustum. Normalize the transverse distance by
    # its local width, softening the outside of the shaft through the haze.
    corners=[Vector((u,0,z/ZPP)) for u,z in [(4.9244,90),(13.8756,90),(13.8756,460),(4.9244,460)]]
    mid=sum(corners,Vector())/4
    near=[PORT+(v-mid)*.009 for v in corners]
    mesh=bpy.data.meshes.new('A3 finite throw')
    mesh.from_pydata(near+corners,[],[(0,1,2,3),(7,6,5,4)]+[(i,4+i,4+(i+1)%4,(i+1)%4) for i in range(4)])
    ob=bpy.data.objects.new('A3 volumetric screen throw',mesh);bpy.context.scene.collection.objects.link(ob)
    mat=bpy.data.materials.new('A3 neutral scattering profile');mat.use_nodes=True
    tree=mat.node_tree;tree.nodes.clear()
    vol=tree.nodes.new('ShaderNodeVolumePrincipled');vol.inputs['Density'].default_value=0
    vol.inputs['Emission Color'].default_value=(1,1,1,1)
    tree.links.new(vol.outputs['Volume'],tree.nodes.new('ShaderNodeOutputMaterial').inputs['Volume'])
    pos=tree.nodes.new('ShaderNodeSeparateXYZ');tree.links.new(tree.nodes.new('ShaderNodeNewGeometry').outputs['Position'],pos.inputs[0])
    def op(kind,a,b=0):
        node=tree.nodes.new('ShaderNodeMath');node.operation=kind
        for value,sock in zip([a,b],node.inputs):
            if isinstance(value,(int,float)):sock.default_value=value
            else:tree.links.new(value,sock)
        return node.outputs[0]
    t=op('DIVIDE',op('SUBTRACT',pos.outputs['Y'],PORT.y),-PORT.y)
    width=op('ADD',.009,op('MULTIPLY',.991,t))
    def radial(axis,start,end,half):
        center=op('ADD',start,op('MULTIPLY',t,end-start))
        return op('DIVIDE',op('ABSOLUTE',op('SUBTRACT',pos.outputs[axis],center)),op('MULTIPLY',width,half))
    radius=op('MAXIMUM',radial('X',PORT.x,mid.x,4.476),radial('Z',PORT.z,mid.z,185/ZPP))
    edge=op('POWER',op('MAXIMUM',0,op('SUBTRACT',1,radius)),1.45)
    falloff=op('DIVIDE',.075,op('POWER',op('ADD',t,.08),1.55))
    tree.links.new(op('MULTIPLY',edge,falloff),vol.inputs['Emission Strength'])
    mesh.materials.append(mat)
    return ob


def run(state):
    library.guard()
    bpy.ops.wm.open_mainfile(filepath=str(ROOM))
    sc=bpy.context.scene;sc.frame_set(1 if state=='lit' else 2)
    camera=sc.camera;original=camera.matrix_world.copy();ortho=camera.data.ortho_scale
    forward=original.to_quaternion()@Vector((0,0,-1))
    for o in sc.objects:
        if o.type in ('MESH','CURVE','SURFACE','FONT','VOLUME'):o.visible_camera=False
    parts=prepare_props(sc)
    body,light=port();beam=volumetric_throw()
    if state == 'model':
        # An appendable collection at the production wall coordinates. The
        # master room stays on disk with its original camera and plates.
        assembly = bpy.data.collections.new('A3 projection port and throw')
        for ob in [*body, light, beam]:
            assembly.objects.link(ob)
        bpy.data.libraries.write(str(PROPS.with_name('projection_port15.blend')),
                                 {assembly}, fake_user=True, compress=True)
        return
    for o in [*body,light,beam]:o.hide_render=True
    sc.frame_set(1 if state=='lit' else 2)
    if state == 'dark':
        # Keep D02's filter transmission legible under the weaker row-D fill.
        for name, strength in [('Cyan filter', .105), ('Red filter', .12)]:
            shader = bpy.data.materials[name].node_tree.nodes['Principled BSDF']
            transmission = shader.inputs['Emission Strength']
            transmission.default_value = strength
            transmission.keyframe_insert(data_path='default_value', frame=2)
    pref=bpy.context.preferences.addons['cycles'].preferences
    pref.compute_device_type='OPTIX';pref.refresh_devices()
    for d in pref.devices:d.use=d.type=='OPTIX'
    assert any(d.use for d in pref.devices)
    sc.render.engine='CYCLES';sc.cycles.device='GPU';sc.cycles.samples=192
    sc.cycles.adaptive_min_samples=48;sc.cycles.adaptive_threshold=.012;sc.cycles.use_denoising=True
    sc.render.use_persistent_data=True;sc.cycles.seed=1701
    sc.render.use_border=False;sc.render.resolution_percentage=100
    sc.render.use_compositing=sc.render.use_sequencer=False;sc.render.film_transparent=True
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA';sc.render.image_settings.color_depth='8'
    sc.render.resolution_x=library.W*library.SS;sc.render.resolution_y=library.H*library.SS
    folder=SCRATCH/state;folder.mkdir(exist_ok=True,parents=True)
    def exposure(name,objects):
        for ob in objects:ob.hide_render=False
        sc.render.filepath=str(folder/(name+'.png'))
        start=time.perf_counter();bpy.ops.render.render(write_still=True)
        with (folder/'times.jsonl').open('a') as f:f.write(json.dumps([name,round(time.perf_counter()-start,2)])+'\n')
        for ob in objects:ob.hide_render=True
    selected=sys.argv[sys.argv.index('--')+2:]
    for name,(objects,position,scale) in parts.items():
        if selected and name not in selected:continue
        camera.location=position-forward*12;camera.data.ortho_scale=library.W*scale
        exposure(name,objects)
    camera.matrix_world=original;camera.data.ortho_scale=ortho
    sc.render.resolution_x=3840;sc.render.resolution_y=2160;sc.render.use_border=sc.render.use_crop_to_border=True
    for name,objects,(x,y,w,h) in [('port-body',body,PORT_RECT),('port-on',[light],PORT_RECT),('beam',[beam],BEAM_RECT)]:
        if selected and name not in selected:continue
        sc.render.border_min_x=(x+.05)/1920;sc.render.border_max_x=(x+w+.05)/1920
        sc.render.border_min_y=(1080-y-h+.05)/1080;sc.render.border_max_y=(1080-y+.05)/1080
        if name=='beam':
            # Emissive air is accumulated against camera-black for a true
            # additive energy mask, independent of film-transparent alpha.
            sc.render.film_transparent=False
            sc.world=bpy.data.worlds.new('A3 black isolation')
            sc.world.use_nodes=True
            sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value=0
        exposure(name,objects)


if __name__=='__main__':
    run(sys.argv[sys.argv.index('--')+1])
