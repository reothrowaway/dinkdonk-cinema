"""Use the approved moving screen geometry with the winter room's actual irradiance."""
import sys,json,shutil
from pathlib import Path
import bpy
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
scene=bpy.context.scene
names=['A03 | Projector on - additive pass','A03 | Screen and hardware']
with bpy.data.libraries.load(str(HERE/'poll-source.blend'),link=False) as (available,parts):
    parts.collections=names.copy()
for coll in parts.collections:
    scene.collection.children.link(coll)
    coll.hide_render=False
scene['A03_face_TL_TR_BR_BL_stage_px']=json.dumps(json.loads((HERE/'poll.json').read_bytes())['picture']['quad_px'])
import render_pollscreen_prod01 as poll
from winter_render26 import setup
setup(scene)
scene.cycles.samples=256
scene.render.resolution_x=3840;scene.render.resolution_y=2160
scene.render.resolution_percentage=100
scene.render.use_border=scene.render.use_crop_to_border=True
scene.render.use_motion_blur=scene.render.use_sequencer=False
scene.render.dither_intensity=0
poll.TMP.mkdir(exist_ok=True,parents=True)
(poll.TMP/'uv').mkdir(exist_ok=True)
def cloud_preflight():
    if shutil.disk_usage(poll.TMP).free < 2*1024**3:
        raise RuntimeError('Insufficient render scratch space')
    if scene.cycles.device!='GPU':
        raise RuntimeError('Cloud poll capture needs the assigned GPU')
poll.preflight=cloud_preflight
mode=sys.argv[-1]
{'surfaces':poll.surfaces,'lights':poll.lights}[mode]()
