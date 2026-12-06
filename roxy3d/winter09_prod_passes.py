"""Registered cloud canary and independently switched TV and jukebox response."""
import json,sys
from pathlib import Path
import bpy
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from winter_render26 import setup,capture,Circuits
s=bpy.context.scene
local_cpu=sys.argv[-1]=='props-local'
if local_cpu:
    # Corrective independent switch captures can use the editable production master on CPU.
    source=HERE.parents[1]/'standby/roxy3d/lobby104/bundle104/bundle/pipe/production.json'
    s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.seed=26
    s.cycles.denoising_use_gpu=False;s.render.use_persistent_data=True
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
else:
    setup(s)
    source=HERE/'production.json'
meta=json.loads(source.read_bytes())['brief104']
Circuits(s,meta).set(0)
out=HERE/'result'
if sys.argv[-1]=='canary':
    clock=capture(s,'canary-base',out,1280,96)
    native=capture(s,'canary-east',out,3840,256,(1680,490,240,255))
    phase=capture(s,'phase-00',out,3840,256)
    (out/'canary.json').write_text(json.dumps({'base_seconds':clock,'east_seconds':native,'native_phase_seconds':phase}))
elif sys.argv[-1]=='cutouts':
    import winter09_sprites as sprites
    sprites.OUT=out/'registered';sprites.OUT.mkdir(exist_ok=True)
    for o in s.objects:
        if o.get('cloud_group') in ('xmas_tree','corridor_standee_1','corridor_standee_2') and o.type!='LIGHT':o.visible_camera=True
    rects=sprites.cutouts(s,(974,571,266,344),(14.,19.5))
    (sprites.OUT/'cutouts.json').write_text(json.dumps(rects))
elif sys.argv[-1]=='festoon':
    s.render.film_transparent=True;s.render.image_settings.color_mode='RGBA'
    for o in s.objects:
        if o.type in ('MESH','CURVE','FONT','SURFACE','VOLUME'):o.visible_camera=o.get('cloud_group')=='xmas_festoon'
    r=json.loads((HERE/'festoon.json').read_bytes())
    capture(s,'festoon',out,3840,128,tuple(r[k] for k in ('x','y','w','h')))
else:
    dest=HERE/'xmas/prod09/props-switched' if local_cpu else out/'props'
    dest.mkdir(exist_ok=True)
    for k in ('tv','tubes'):
        pieces=meta[k]['pieces']
        mats={n:bpy.data.materials[n].node_tree.nodes.get('Principled BSDF').inputs['Emission Strength']
              for spec in pieces.values() for n in spec['materials']}
        lights={n:s.objects[n].data for spec in pieces.values() for n in spec['lamps']}
        original={n:p.default_value for n,p in mats.items()}
        watts={n:v.energy for n,v in lights.items()}
        print('Camera baseline',k,original,watts,flush=True)
        for n in lights:s.objects[n].hide_render=False
        for p in mats.values():p.default_value=0
        for lamp in lights.values():lamp.energy=0
        r=tuple(meta[k]['rect'])
        capture(s,k+'-off',dest,3840,256,r)
        for key,spec in pieces.items():
            for n,value in spec['materials'].items():mats[n].default_value=value
            for n,value in spec['lamps'].items():lights[n].energy=value
            capture(s,key,dest,3840,256,r)
