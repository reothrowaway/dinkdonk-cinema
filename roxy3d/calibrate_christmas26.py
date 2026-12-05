"""Meter incident house light on the painted cloth before deriving its diffuse reflectance."""
import sys
from pathlib import Path
import bpy
from mathutils import Vector

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_christmas26 import OUT,configure

state=sys.argv[-1]
assert state in ('up','down')
bpy.ops.wm.open_mainfile(filepath=str(OUT/'styled_xmas_aud03.blend'),load_ui=False)
s=bpy.context.scene
s.frame_set(1 if state=='up' else 2)
configure(s,(960,540))
s.cycles.samples=48
s.cycles.adaptive_min_samples=12
s.render.use_compositing=False
for mat in bpy.data.materials:
    if not mat.name.startswith('Christmas | camera paint'):
        continue
    nt=mat.node_tree
    out=nt.nodes.get('Material Output').inputs['Surface']
    old=out.links[0].from_socket
    white=nt.nodes.new('ShaderNodeBsdfDiffuse')
    white.inputs['Color'].default_value=(1,1,1,1)
    white.inputs['Normal'].default_value=s.camera.matrix_world.to_quaternion()@Vector((0,0,1))
    switch=nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(nt.nodes.new('ShaderNodeLightPath').outputs['Is Camera Ray'],switch.inputs[0])
    nt.links.new(old,switch.inputs[1])
    nt.links.new(white.outputs[0],switch.inputs[2])
    nt.links.new(switch.outputs[0],out)
s.render.image_settings.file_format='OPEN_EXR'
s.render.image_settings.color_depth='16'
s.render.image_settings.exr_codec='ZIP'
s.render.filepath=str(OUT/'a26'/f'irradiance-{state}03.exr')
bpy.ops.render.render(write_still=True)
