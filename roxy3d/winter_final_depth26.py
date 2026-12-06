"""Native straight-alpha foreground captures for the winter walker-depth stack."""
import json
import sys
from pathlib import Path
import bpy

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from winter_final_render26 import MANIFEST,META,OUT,group
from winter_render26 import Circuits,capture,setup
from winter_fix05 import DRAW

scene=bpy.context.scene
setup(scene);Circuits(scene,META).set(0)
objects=[o for o in scene.objects if o.type in DRAW and not o.hide_render and o.visible_camera]
groups={}
for ob in objects:groups.setdefault(group(ob),[]).append(ob)
directory=OUT/'foreground';directory.mkdir(exist_ok=True)
rects={r['name']:tuple(r[k] for k in ('x','y','w','h')) for r in MANIFEST['occluders']}
rects['marquee']=(683,560,426,342)
rects['leader']=(839,455,59,112)
# The clear plate preserves the scene below the independently switchable canopy and portrait.
for key in ('marquee','leader'):
    for ob in groups.get(key,[]):ob.visible_camera=False
    capture(scene,'under-'+key,directory,3840,256,rects[key])
    for ob in groups.get(key,[]):ob.visible_camera=True
scene.render.film_transparent=True;scene.render.image_settings.color_mode='RGBA'
for ob in objects:ob.visible_camera=False
for key,rect in rects.items():
    selected=groups.get(key,[])
    for ob in selected:ob.visible_camera=True
    if selected:capture(scene,key,directory,3840,256,rect)
    for ob in selected:ob.visible_camera=False
(directory/'inventory.json').write_text(json.dumps({k:len(v) for k,v in groups.items()},indent=2))
