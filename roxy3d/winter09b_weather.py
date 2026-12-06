"""Sample actual diffuse illumination for flakes in the single review exposure."""
import sys
from pathlib import Path
import bpy

ART=Path(__file__).resolve().parent
sys.path.insert(0,str(ART))
from winter_render26 import setup,capture

sc=bpy.context.scene
setup(sc)
sc.view_layers[0].use_pass_diffuse_direct=True
sc.view_layers[0].use_pass_diffuse_indirect=True
nt=bpy.data.node_groups.new('09b | incident light for falling snow','CompositorNodeTree')
nt.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
sc.compositing_node_group=nt
layers=nt.nodes.new('CompositorNodeRLayers')
layers.scene=sc
layers.layer=sc.view_layers[0].name
add=nt.nodes.new('ShaderNodeMixRGB')
add.blend_type='ADD'
add.inputs[0].default_value=1
nt.links.new(layers.outputs['Diffuse Direct'],add.inputs[1])
nt.links.new(layers.outputs['Diffuse Indirect'],add.inputs[2])
nt.links.new(add.outputs[0],nt.nodes.new('NodeGroupOutput').inputs['Image'])
sc.render.use_compositing=True
name='snow-light09c' if '--09c' in sys.argv else 'snow-light09b'
capture(sc,name,ART/'xmas/rev09',512,24)
