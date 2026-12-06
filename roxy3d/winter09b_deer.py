"""Re-render the twelve roof reindeer poses with the draft's coat and view settings."""
import json
import math
import sys
from pathlib import Path
import bpy

ART=Path(__file__).resolve().parent
sys.path.insert(0,str(ART))
import winter09_sprites as sprites
from winter09_scene import props,screen

out=ART/'xmas/rev09/deer09b'
out.mkdir(exist_ok=True)
sprites.OUT=out
room=bpy.context.scene
poses=[(lambda mesh,i=i:props.deer(mesh,math.tau*i/12),-2.63) for i in range(12)]
entry=sprites.atlas(room,'reindeer',(100,111),(50,98),poses,screen(1036,73,3.52),True,.87)
(out/'cells.json').write_text(json.dumps(entry,indent=2))
