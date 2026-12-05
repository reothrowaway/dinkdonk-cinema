"""Job 26 fixed-camera master drafts. Run in background Blender with -- aud-up, aud-down or lobby."""
import json
import sys
import time
from pathlib import Path

import bpy
from mathutils import Vector

sys.dont_write_bytecode = True
ART = Path(__file__).resolve().parent
sys.path.insert(0,str(ART))
from xmas_geometry26 import Mesh, garland, material, palette, tree, wreath
from build_blockout_xmas01 import INPUT, OUT, SOURCES, Z


def collection(name):
    coll=bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(coll)
    return coll


def configure(scene, size):
    prefs=bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type='OPTIX'
    prefs.refresh_devices()
    for dev in prefs.devices:
        dev.use=dev.type=='OPTIX' and '3050' in dev.name
    assert any(d.use for d in prefs.devices)
    scene.render.engine='CYCLES'
    scene.cycles.device='GPU'
    scene.cycles.use_denoising=True
    scene.cycles.denoiser='OPTIX'
    scene.cycles.samples=256
    scene.cycles.use_adaptive_sampling=True
    scene.cycles.adaptive_threshold=.012
    scene.cycles.adaptive_min_samples=32
    scene.render.resolution_x,scene.render.resolution_y=size
    scene.render.resolution_percentage=100
    scene.render.use_border=scene.render.use_crop_to_border=False
    scene.render.use_sequencer=False
    scene.render.film_transparent=False
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB'
    scene.render.image_settings.color_depth='8'
    bpy.context.preferences.filepaths.save_version=0


def auditorium():
    p=palette()
    coll=collection('Christmas | stage-right tree')
    tree(coll,p,(16.83,-.48,24/Z),.67,3.15)
    coll=collection('Christmas | wall decorations and stage practicals')
    for key in ['pine','tips','ribbon','red','gold','silver','glass','ivory']:
        p[key].node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=0
    garland(coll,p,(16.35,-.17,4.25),(17.36,-.17,4.25),.115,.115,'right return swag',bows=True)
    wreath(coll,p,(16.84,-.19,3.60),.30,(1,0,0))
    row=Mesh()
    lamp=material('low stage pilot',(.95,.30,.045),.32,0,1.08)
    row.line([Vector((2.82,-.585,39/Z)),Vector((16.08,-.585,39/Z))],.009,p['cord'])
    for i in range(25):
        x=2.82+13.26*i/24
        row.oval((x,-.60,39/Z),(.022,.022,.023),lamp)
    row.finish('steady shaded amber stage lamps',coll)
    light=bpy.data.lights.new('Warm lights at tree stand','POINT')
    light.energy,light.color,light.shadow_soft_size=6.0,(1,.46,.13),.26
    ob=bpy.data.objects.new(light.name,light)
    coll.objects.link(ob)
    ob.location=(16.88,-.73,24/Z+.42)
    from xmas_auditorium26 import decorate
    decorate(bpy.context.scene,collection('Christmas | full wall and stage installation'))


def run(state):
    room='lobby' if state=='lobby' else 'aud'
    master=OUT/f'styled_xmas_{room}03.blend'
    load=master if state=='aud-down' else INPUT/SOURCES[room]
    bpy.ops.wm.open_mainfile(filepath=str(load),load_ui=False)
    scene=bpy.context.scene
    scene.frame_set(2 if state=='aud-down' else 1)
    configure(scene,(1280,720) if room=='lobby' else (1920,1080))
    if state=='aud-up':
        auditorium()
    elif state=='lobby':
        from xmas_lobby26 import decorate
        decorate(scene)
    scene.render.filepath=str(OUT/('draft-lobby03.png' if state=='lobby' else f'styled-{state}03.png'))
    if state!='aud-down':
        bpy.ops.file.pack_all()
        bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True,relative_remap=True)
    if '--prepare-only' in sys.argv:
        return
    t=time.perf_counter()
    bpy.ops.render.render(write_still=True)
    elapsed=time.perf_counter()-t
    (OUT/'a26'/f'time-{state}.json').write_text(json.dumps({'seconds':elapsed,'samples':scene.cycles.samples}))
    print('Christmas draft',state,round(elapsed,2),'seconds',flush=True)


if __name__=='__main__':
    run(sys.argv[sys.argv.index('--')+1])
