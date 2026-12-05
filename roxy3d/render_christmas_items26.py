"""One transparent multi-item draft exposure in the winter lobby's actual camera and lighting."""
import json
import math
import time
import sys
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_christmas26 import OUT, collection, configure
from xmas_geometry26 import Mesh, palette, gift
from xmas_items26 import hat, cup


def counter_point(x,y,z):
    diff=(x-900)/60
    total=(y-350+z*math.sqrt(5400))/30
    return Vector(((total+diff)/2,-(total-diff)/2,z))


def render():
    bpy.ops.wm.open_mainfile(filepath=str(OUT/'styled_xmas_lobby03.blend'),load_ui=False)
    sc=bpy.context.scene
    p=palette()
    props=collection('Christmas | sprite exposures')
    groups={}
    for key,x in [('cashier',935),('usher',980),('janny',1025),('cocoa',1064),('gift',1103),('gift_floor',1145)]:
        mesh=Mesh()
        pos=counter_point(x,672,.76)
        if key=='gift':
            pos=Vector((12.45,-7.35,.76))
        if key=='gift_floor':
            pos=Vector((12.84,-6.92,.014))
        if key in ['cashier','usher','janny']:
            hat(mesh,p,pos,{'cashier':.125,'usher':.13,'janny':.098}[key],key)
        elif key=='cocoa':
            cup(mesh,p,pos)
        else:
            gift(mesh,p,pos,.20 if key=='gift_floor' else .18)
        ob=mesh.finish(key,props)
        if key in ['cashier','usher','janny']:
            ob.data.polygons.foreach_set('use_smooth',[True]*len(ob.data.polygons))
        for coll in sc.objects['Main lobby carpet'].users_collection:
            if coll.name.startswith(('B104 interior','D11 cinema','D12 unchanged')):
                coll.objects.link(ob)
        groups[key]=[ob]
    groups['leader']=[o for o in sc.objects if o.get('b104_caster')=='leader' and o.type!='LIGHT']
    groups['leader']+=list(bpy.data.collections['Christmas | portrait'].objects)
    groups['yule']=list(bpy.data.collections['Christmas | CRT screen insert'].objects)
    menu=bpy.data.collections['Christmas | concession readerboards']
    for key in ['soda','nachos']:
        case=next(o for o in menu.objects if o.name.startswith(key.upper()+' | case'))
        words=sorted([o for o in menu.objects if o.name.startswith(key.upper()) and 'menu_state' in o],
                     key=lambda o:o['menu_state'])
        groups[key]=[case,words[0]]
        duplicate=case.copy()
        props.objects.link(duplicate)
        for ob in [duplicate,words[1]]:
            ob.location.z+=1.38
            ob.hide_render=ob.hide_viewport=False
        groups[key+'-alt']=[duplicate,words[1]]
    visible={o for objects in groups.values() for o in objects}
    for o in sc.objects:
        if o.type in {'MESH','CURVE','FONT','SURFACE','VOLUME'}:
            o.visible_camera=o in visible
    sc.world.cycles_visibility.camera=False
    scale=5
    configure(sc,(1920*scale,1080*scale))
    sc.render.film_transparent=True
    sc.render.use_compositing=False
    sc.render.image_settings.color_mode='RGBA'
    sc.cycles.samples=96
    sc.cycles.adaptive_min_samples=16
    sc.render.filepath=str(OUT/'a26/items-camera.png')
    bpy.context.view_layer.update()
    boxes={}
    for key,objects in groups.items():
        pts=[world_to_camera_view(sc,sc.camera,o.matrix_world@Vector(pt)) for o in objects for pt in o.bound_box]
        xs,ys=[1920*q.x for q in pts],[1080*(1-q.y) for q in pts]
        boxes[key]=[math.floor(min(xs))-2, math.floor(min(ys))-2, math.ceil(max(xs))+2, math.ceil(max(ys))+2]
    # Retain the editable lineup and frame the one item reopened by the reviewer.
    for o in visible:
        o.visible_camera=o in groups['janny']
    boxes={'janny':boxes['janny']}
    x0=min(b[0] for b in boxes.values())-3
    y0=min(b[1] for b in boxes.values())-3
    x1=max(b[2] for b in boxes.values())+3
    y1=max(b[3] for b in boxes.values())+3
    sc.render.use_border=sc.render.use_crop_to_border=True
    sc.render.border_min_x,sc.render.border_max_x=x0/1920,x1/1920
    sc.render.border_min_y,sc.render.border_max_y=1-y1/1080,1-y0/1080
    (OUT/'a26/items-camera.json').write_text(json.dumps({'rect':[x0,y0,x1,y1],'boxes':boxes,'scale':scale},indent=2))
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'styled_xmas_items03.blend'),compress=True,relative_remap=True)
    started=time.perf_counter()
    bpy.ops.render.render(write_still=True)
    (OUT/'a26/time-items.json').write_text(json.dumps({'seconds':time.perf_counter()-started,'samples':sc.cycles.samples}))


if __name__=='__main__':
    render()
