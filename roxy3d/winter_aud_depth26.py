"""Visible Christmas geometry and the auditorium layout's depth key, on the 4K camera grid."""
import sys
from pathlib import Path
import bpy,numpy as np
ART=Path(__file__).resolve().parent
sys.path.insert(0,str(ART))
from winter_render26 import setup
s=bpy.context.scene
setup(s)
work=ART/'xmas'/'canary'/'aud'
mat=bpy.data.materials.new('Draft 16 physical depth');mat.use_nodes=True
nt=mat.node_tree;output=nt.nodes.get('Material Output')
dot=nt.nodes.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT'
dot.inputs[1].default_value=(1/64,-1/64,73.484692/(90*64))
nt.links.new(nt.nodes.new('ShaderNodeNewGeometry').outputs['Position'],dot.inputs[0])
em=nt.nodes.new('ShaderNodeEmission');nt.links.new(dot.outputs['Value'],em.inputs['Color']);nt.links.new(em.outputs[0],output.inputs[0])
for o in s.objects:
    if o.type=='LIGHT':o.hide_render=True
    if o.type not in ('MESH','CURVE','FONT','SURFACE','VOLUME'):continue
    decorated=any(c.name.startswith('Christmas |') and c.name!='Christmas | painted fabric and branches' for c in o.users_collection)
    if decorated:
        if o.data.users>1:o.data=o.data.copy()
        o.data.materials.clear();o.data.materials.append(mat)
    else:o.is_holdout=True
s.render.film_transparent=True;s.render.use_compositing=False;s.render.resolution_x=3840;s.render.resolution_y=2160
s.render.resolution_percentage=100;s.render.use_border=s.render.use_crop_to_border=False
s.cycles.samples=8;s.cycles.adaptive_min_samples=4;s.cycles.use_denoising=False;s.cycles.max_bounces=0
s.render.image_settings.file_format='OPEN_EXR';s.render.image_settings.color_mode='RGBA';s.render.image_settings.color_depth='32'
file=work/'depth.exr';s.render.filepath=str(file)
bpy.ops.render.render(write_still=True)
image=bpy.data.images.load(str(file));a=np.empty(3840*2160*4,dtype=np.float32)
image.pixels.foreach_get(a);a=a.reshape(2160,3840,4)[::-1]
alpha=a[:,:,3];key=a[:,:,0]*64/np.maximum(alpha,1e-5)
valid=alpha>.01
print('DECOR',int(valid.sum()),float(key[valid].min()),float(key[valid].max()))
if not valid.any() or key[valid].max()>50:raise ValueError('invalid depth')
np.savez_compressed(work/'depth.npz',coverage=np.rint(alpha*255).astype('uint8'),band=np.clip(np.floor(key*4),0,255).astype('uint8'))
file.unlink()
