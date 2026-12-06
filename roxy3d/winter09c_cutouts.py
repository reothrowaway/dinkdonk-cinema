"""Sample the relocated tree, two soldiers and visible plan depth from the 09c scene."""
import json
import sys
from pathlib import Path
import bpy
ART=Path(__file__).resolve().parent
sys.path.insert(0,str(ART))
from winter09c_scene import WORK
import winter09_sprites as sprites
from winter_render26 import setup

scene=bpy.context.scene
setup(scene)
sprites.OUT=WORK
rects=sprites.cutouts(scene,(974,571,266,344),(14.,19.5))
(WORK/'cutouts.json').write_text(json.dumps(rects,indent=2))
