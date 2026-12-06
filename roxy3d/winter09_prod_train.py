"""Render the production train with its working headlight and warm cabin windows."""
import json,math,sys
from pathlib import Path
import bpy
ART=Path(__file__).resolve().parent
sys.path.insert(0,str(ART))
from winter09c_scene import CENTER,car_finishes
from winter09_props import train
import winter09_sprites as sprites
folder=ART/'xmas/prod09/train'
folder.mkdir(exist_ok=True)
sprites.OUT=folder
paints=car_finishes()
paints['lamp'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=12
entries=[]
for name in ('engine','coach','caboose'):
    poses=[(lambda mesh,k=name:train(mesh,k),-i*math.tau/96) for i in range(96)]
    entries.append(sprites.atlas(bpy.context.scene,'train-'+name,(46,44),(23,29),poses,
                   (CENTER[0]+1.,-CENTER[1],.16),False,paints=paints))
(folder/'atlases.json').write_text(json.dumps(entries,indent=2))
