"""Directional train cells use the revised position and the native tree display light."""
import math
import sys
import json
from pathlib import Path
import bpy
ART=Path(__file__).resolve().parent
sys.path.insert(0,str(ART))
from winter09c_scene import WORK,CENTER,car_finishes
import winter09_sprites as sprites
from winter09_props import train
sprites.OUT=WORK
paints=car_finishes()
rows=[]
for car in ('engine','coach','caboose'):
    poses=[(lambda mesh,k=car:train(mesh,k),-i*math.tau/96) for i in range(96)]
    rows.append(sprites.atlas(bpy.context.scene,'train-'+car,(46,44),(23,29),poses,
                              (CENTER[0]+1.0,-CENTER[1],.16),False,paints=paints))
(WORK/'train-atlases.json').write_text(json.dumps(rows,indent=2))
