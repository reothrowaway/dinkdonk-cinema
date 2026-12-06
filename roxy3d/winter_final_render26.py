"""Native winter pack exposures from the approved, frozen revision 08 scene."""
import json
import sys
import time
from pathlib import Path

import bpy
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from winter_render26 import Circuits, capture, setup
from winter_fix05 import DRAW, apply
from winter_fixes07 import room_fixes
from winter_fixes08 import add_snow, smooth_skirt, tree_asset

OUT = HERE / 'result'
MANIFEST = json.loads((HERE / 'manifest.json').read_bytes())
META = json.loads((HERE / 'production.json').read_bytes())['brief104']
ORIGINAL_GROUPS = {r['name'] for r in MANIFEST['occluders']}


def group(o):
    g = o.get('cloud_group', '')
    if o.name in META['marquee']['meshes'] or g == 'marquee' or o.get('b104_caster') == 'marquee':
        return 'marquee'
    if o.get('b104_caster') == 'leader' or any(c.name == 'Christmas | portrait' for c in o.users_collection):
        return 'leader'
    if g in ORIGINAL_GROUPS or g == 'wc_dynamic':
        return g
    if o.name.startswith(('SODA |', 'NACHOS |')):
        return 'menu'
    # Raised holiday dressing has its own first-hit depth. Ground, wall paint and
    # exterior landscape form the background. The independent fir and cable are separate.
    for c in o.users_collection:
        if c.name.startswith('Christmas |') and any(w in c.name.lower() for w in
                ('wreath', 'garland', 'swag', 'festive', 'swags', 'transom', 'greenery')):
            return 'winter_trim'
    return ''


def prepare(sc):
    apply(sc, META)
    room_fixes(sc, add_snow)
    smooth_skirt(tree_asset(sc))
    for ob in sc.objects:
        if ob.get('cloud_group') == 'xmas_tree' and ob.type == 'MESH':
            ob.visible_camera = False
        if ob.get('cloud_group') == 'xmas_festoon':
            ob.hide_render = True
    Circuits(sc, META).set(0)
    # Generated, edited pixel buffers must be packed before opening the frozen scene in another worker.
    for image in bpy.data.images:
        if image.is_dirty and image.has_data and image.source in ('FILE','GENERATED'):
            image.pack()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'final08.blend'),compress=True)


def labels(sc, names,name='depth-ids',area=None):
    # The first-hit surface supplies the walker sorting distance at each native pixel.
    # This is data, independent of the display transform, scene lighting and denoising.
    mat = bpy.data.materials.new('Native object and depth IDs')
    mat.use_nodes = True
    nt = mat.node_tree
    def node(t): return nt.nodes.new(t)
    def math(op, a, b=None):
        n=node('ShaderNodeMath');n.operation=op
        for i,v in enumerate((a,) if b is None else (a,b)):
            if isinstance(v,(float,int)):n.inputs[i].default_value=v
            else:nt.links.new(v,n.inputs[i])
        return n.outputs[0]
    pos=node('ShaderNodeSeparateXYZ')
    nt.links.new(node('ShaderNodeNewGeometry').outputs['Position'],pos.inputs[0])
    band=math('DIVIDE',math('ADD',math('FLOOR',math('MULTIPLY',math('SUBTRACT',pos.outputs[0],pos.outputs[1]),4)),48),255)
    rgb=node('ShaderNodeCombineXYZ')
    nt.links.new(math('DIVIDE',node('ShaderNodeObjectInfo').outputs['Object Index'],255),rgb.inputs[0])
    nt.links.new(band,rgb.inputs[1])
    nt.links.new(math('DIVIDE',math('MAXIMUM',pos.outputs[2],0),12),rgb.inputs[2])
    emit=node('ShaderNodeEmission');nt.links.new(rgb.outputs[0],emit.inputs[0])
    nt.links.new(emit.outputs[0],nt.nodes.get('Material Output').inputs[0])
    for ob in sc.objects:
        if ob.type in DRAW:ob.pass_index=names.index(group(ob))
    sc.view_layers[0].material_override=mat
    sc.render.use_compositing=False;sc.render.use_sequencer=False
    sc.view_settings.view_transform='Raw';sc.view_settings.look='None';sc.view_settings.exposure=0
    sc.render.dither_intensity=0;sc.world=bpy.data.worlds.new('Black for IDs')
    sc.world.color=(0,0,0);sc.cycles.max_bounces=0
    capture(sc,name,OUT,3840,1,rect=area,denoise=False)


def static(sc, circuits):
    names=['']+sorted(ORIGINAL_GROUPS|{'marquee','leader','menu','winter_trim','wc_dynamic'})
    (OUT/'depth-names.json').write_text(json.dumps(names))
    objects=[o for o in sc.objects if o.type in DRAW and not o.hide_render and o.visible_camera]
    exposed=[o for o in objects if group(o)]
    for o in exposed:o.visible_camera=False
    capture(sc,'background',OUT,3840,256)
    for o in exposed:o.visible_camera=True
    # The bridge replacement needs the winter street underneath the old board and its legs.
    board=[o for o in objects if group(o)=='bridge_board' or 'bridge out' in o.name.lower()]
    for o in board:o.visible_camera=False
    capture(sc,'bridge-clear',OUT,3840,256,(264,754,204,216))
    for o in board:o.visible_camera=True
    # The separate marquee must retain true antialiased edge coverage.
    sc.render.film_transparent=True;sc.render.image_settings.color_mode='RGBA'
    for o in objects:o.is_holdout=group(o)!='marquee'
    capture(sc,'marquee-alpha',OUT,3840,128,(683,560,426,342))
    for o in objects:o.is_holdout=False
    sc.render.film_transparent=False;sc.render.image_settings.color_mode='RGB'
    labels(sc,names)


def services(sc):
    labels=[o for o in sc.objects if o.type=='FONT' and o.get('cloud_group')=='wc_dynamic']
    shader=bpy.data.materials['Cloud independent WC state'].node_tree.nodes.get('Principled BSDF')
    for state,text,color,size in [('vacant','VACANT',(.1,1,.25),.058),('occupied','OCCUPIED',(1,.035,.025),.0435)]:
        row=MANIFEST['wc_indicator'][state]
        for o in labels:o.data.body=text;o.data.size=size
        for key in ('Base Color','Emission Color'):shader.inputs[key].default_value=(*color,1)
        shader.inputs['Emission Strength'].default_value=2
        capture(sc,'wc-'+state,OUT,3840,256,tuple(row[k] for k in ('x','y','w','h')))


def main():
    args=sys.argv[sys.argv.index('--')+1:];mode=args[0]
    sc=bpy.context.scene;setup(sc)
    if mode=='prepare':
        prepare(sc);return
    circuits=Circuits(sc,META);circuits.set(0)
    if mode=='phases':
        import fcntl
        order=list(range(int(args[1]),int(args[2])))
        if 48 in order:order.remove(48);order.insert(0,48)
        for frame in order:
            path=OUT/('phase-%02d.png'%frame)
            with (HERE/('phase-%02d.lock'%frame)).open('a') as lock:
                try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
                except BlockingIOError:continue
                if path.exists():continue
                circuits.set(frame)
                capture(sc,path.stem,OUT,3840,256)
    elif mode=='off':
        circuits.set(0,True)
        circuits.dark_room_controls(json.loads((HERE/'street-plan.json').read_bytes())['brief96']['items'])
        capture(sc,'lights-off',OUT,3840,256)
    elif mode=='through':
        area=(525,545,630,480)
        for ob in sc.objects:
            if ob.type in DRAW and group(ob) in ('glass_left','glass_right','marquee'):ob.visible_camera=False
        capture(sc,'through-glass',OUT,3840,256,area)
        labels(sc,json.loads((OUT/'depth-names.json').read_bytes()),'through-ids',area)
    elif mode=='ids':labels(sc,json.loads((OUT/'depth-names.json').read_bytes()))
    elif mode=='static':static(sc,circuits)
    elif mode=='wc':services(sc)
    else:raise ValueError(mode)

if __name__=='__main__':main()
