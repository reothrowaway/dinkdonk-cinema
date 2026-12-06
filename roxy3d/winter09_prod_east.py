"""Finish the service-strip masonry in the same scene as the half-power practical."""
import json,sys,math
from pathlib import Path
import bpy
from mathutils import Vector
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from winter_render26 import Circuits,capture,setup
def finish(sc):
    if sc.get('winter09_east_complete'):return
    for name in ('P10 multiplex continuous front masonry','D3 cinema alley masonry return'):
        ob=sc.objects[name]
        for slot in ob.material_slots:
            if not slot.material:continue
            mat=slot.material.copy();slot.material=mat;nt=mat.node_tree
            out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output)
            prior=out.inputs['Surface'].links[0].from_socket
            geo=nt.nodes.new('ShaderNodeNewGeometry');xyz=nt.nodes.new('ShaderNodeSeparateXYZ')
            nt.links.new(geo.outputs['Position'],xyz.inputs[0])
            axis=nt.nodes.new('ShaderNodeCombineXYZ');nt.links.new(xyz.outputs['X'],axis.inputs[0]);nt.links.new(xyz.outputs['Z'],axis.inputs[1])
            stone=nt.nodes.new('ShaderNodeBsdfPrincipled');stone.inputs['Roughness'].default_value=.82
            if 'return' in name:
                brick=nt.nodes.new('ShaderNodeTexBrick');nt.links.new(axis.outputs[0],brick.inputs[0])
                for k,v in [('Color1',(.11,.145,.20,1)),('Color2',(.064,.087,.13,1)),('Mortar',(.062,.069,.081,1)),('Scale',2.4),('Mortar Size',.009),('Brick Width',.60),('Row Height',.20)]:brick.inputs[k].default_value=v
                nt.links.new(brick.outputs['Color'],stone.inputs['Base Color'])
                bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.013;nt.links.new(brick.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs[0],stone.inputs['Normal'])
            else:stone.inputs['Base Color'].default_value=(.105,.145,.23,1)
            boundary=nt.nodes.new('ShaderNodeMapRange');nt.links.new(xyz.outputs['X'],boundary.inputs['Value'])
            boundary.inputs['From Min'].default_value=13.0;boundary.inputs['From Max'].default_value=13.10
            mix=nt.nodes.new('ShaderNodeMixShader');nt.links.new(boundary.outputs[0],mix.inputs[0]);nt.links.new(prior,mix.inputs[1]);nt.links.new(stone.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],out.inputs['Surface'])
    sky=bpy.data.lights.new('Cold night on east service wall','AREA');sky.shape='RECTANGLE';sky.size=3.0;sky.size_y=1.5
    sky.energy=68;sky.color=(.21,.40,1.0);sky.spread=math.radians(70)
    lamp=bpy.data.objects.new('Production | cold east wall bounce',sky);sc.collection.objects.link(lamp);lamp.location=(15.4,-1.7,3.8)
    lamp.rotation_euler=(Vector((15.05,.14,1.40))-lamp.location).to_track_quat('-Z','Y').to_euler()
    sc['winter09_east_complete']=True
    assert abs(sc.objects['D3 alley service pool'].data.energy-37.5)<.001
def main():
    sc=bpy.context.scene;setup(sc);finish(sc)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
    if '--east-draft' in sys.argv:
        circuits=Circuits(sc,json.loads((HERE/'production.json').read_bytes())['brief104'])
        dest=HERE/'east-draft';dest.mkdir(exist_ok=True)
        for i in range(49):
            circuits.set(i);capture(sc,'phase-%02d'%i,dest,384,12)
if __name__=='__main__':main()
