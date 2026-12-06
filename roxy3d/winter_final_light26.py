"""Independently switched marquee-light references and the interior 18% grey-card receiver."""
import sys
from pathlib import Path
import bpy
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from winter_final_render26 import META,OUT
from winter_render26 import capture,setup,Circuits
from winter_fix05 import DRAW

scene=bpy.context.scene
setup(scene);Circuits(scene,META).set(0)
out=OUT/'lights';out.mkdir(exist_ok=True)
rect=tuple(META['marquee']['chase_rect'])
for active in (-1,0,1,2,3):
    for k,item in META['marquee']['groups'].items():
        value=float(int(k)==active)
        nodes=bpy.data.materials[item['material']].node_tree.nodes
        for n in item['level_nodes']:nodes[n].inputs[1].default_value=value
        for n,watts in item['lamps'].items():scene.objects[n].data.energy=watts*value
        for ob in scene.objects:
            if ob.get('winter_bulb_group')==int(k):ob.data.energy=ob['winter_lamp_watts']*value
    capture(scene,'marquee-'+('off' if active<0 else str(active)),out,3840,256,rect)
Circuits(scene,META).set(0)
for ob in scene.objects:
    if ob.type in DRAW:ob.visible_camera=False
rows=META['items']['floorlight']['floors']
for row in rows:
    floor=scene.objects[row['copy']]
    floor.hide_render=False;floor.visible_camera=True;floor.is_holdout=False
    for lamp in scene.objects:
        if lamp.type!='LIGHT':continue
        receivers=lamp.light_linking.receiver_collection
        if receivers and row['of'] in receivers.objects and floor.name not in receivers.objects:
            receivers.objects.link(floor)
scene.render.film_transparent=True;scene.render.image_settings.color_mode='RGBA'
capture(scene,'floorlight',out,3840,128)
