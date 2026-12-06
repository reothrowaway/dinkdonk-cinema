"""Run Brief 50's native catch, height and irradiance passes against the Christmas set."""
import json,sys
from pathlib import Path
import bpy
ART=Path(__file__).resolve().parent
WORK=ART/'xmas'/'canary'/'mist-work'
OUT=ART/'xmas'/'canary'/'mist'
SOURCE=ART.parents[1]/'standby/roxy3d/lobby104/bundle104/bundle/cache/brief50/render_mist.py'
MASTER=ART/'xmas'/'canary'/'winter.blend'
if '--final' in sys.argv:
    WORK=ART/'mist-work';OUT=ART/'result/mist';SOURCE=ART/'render_mist.py';MASTER=ART/'final08.blend'
for p in (WORK,OUT,WORK/'temp'):p.mkdir(parents=True,exist_ok=True)
code=SOURCE.read_text(encoding='utf-8')
code=code[:code.index("MODE=sys.argv[")]
code=code.replace("OUT.mkdir(exist_ok=True)","")
code=code.replace("ROOT/'cloud/bundle/scene.blend'","Path("+repr(str(MASTER))+")")
ns={'__file__':str(SOURCE),'__name__':'winter_mist'}
exec(compile(code,str(SOURCE),'exec'),ns)
ns.update(WORK=WORK,OUT=OUT,MODE='catch')
original_load=ns['load']
original_eligible=ns['eligible']
def eligible(o):
    if o.name.startswith('08 | five drifts of shelter powder'):return True
    if any('Christmas' in c.name for c in o.users_collection):
        return o.name.startswith(('snow caught on ','deep rounded caps','marquee rounded snow','plowed curb bank','broken salted slush','irregular icicle'))
    return original_eligible(o)
ns['eligible']=eligible
def load(static=True):
    s=original_load(static)
    rows=[]
    for o in s.objects:
        if o.get('cloud_group') in ('xmas_tree','xmas_festoon') or o.get('b96_item'):o.hide_render=True
        if o.type=='MESH' and ('roof' in o.name.lower() or o.name=='Wet street'):
            from mathutils import Vector
            z=max((o.matrix_world@Vector(p)).z for p in o.bound_box)*ns['ZPP']
            rows.append({'name':o.name,'hide':o.hide_render,'bounds':[0,0,0,0,0,z]})
    (WORK/'scene-inventory.json').write_text(json.dumps(rows))
    return s
ns['load']=load
mode=sys.argv[sys.argv.index('--')+1]
if mode=='catch':ns['catch_pass']();ns['process']()
elif mode=='light':ns['MODE']='light';ns['light_pass']()
else:raise ValueError(mode)
