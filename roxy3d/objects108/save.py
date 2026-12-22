"""blender -b room.blend -P save.py -- subway|cart out.blend : the editable scene, the object in its room"""
import bpy,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent)); sys.dont_write_bytecode=True
import place
k,out=sys.argv[sys.argv.index('--')+1:][:2]
if k=='cart': bpy.context.scene.frame_set(1)
place.install(k); bpy.ops.wm.save_as_mainfile(filepath=str(Path(out).resolve()),compress=True); print('SAVED',out)
