"""Identify the registered surfaces at a review pixel on the production camera."""
import json,sys
from pathlib import Path
import bpy
from mathutils import Vector
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import winter_fix05 as prev
def trace(sc,x,y):
    # Orthographic rays parallel to the cinema camera, in nominal 1920 coordinates.
    s=(y-350+73.484692*12)/30;d=(x-900)/60
    origin=Vector(((s+d)/2,(d-s)/2,12))
    direction=Vector((-73.484692/60,73.484692/60,-1)).normalized()
    deps=bpy.context.evaluated_depsgraph_get();hits=[]
    for _ in range(48):
        yes,p,n,idx,obj,mat=sc.ray_cast(deps,origin,direction)
        if not yes:break
        origin=p+direction*.004
        if obj.hide_render or obj.get('cloud_group') in ('xmas_tree','xmas_festoon'):continue
        if len(hits)==0 or obj.name!=hits[-1][0]:
            hits.append([obj.name,[round(v,4) for v in p],obj.material_slots[0].name if len(obj.material_slots) else ''])
        if len(hits)>=3:break
    return hits

def report(sc):
    result={}
    for key,(dx,dy,pixels) in {
        'tree':(1104,630,[(225,450),(219,435),(230,469),(250,413),(333,200),(320,215),(208,535),(198,540),(490,420)]),
        'street':(0,488,[(439,780),(443,795),(650,900),(708,912),(860,930)]),
        'west':(0,205,[(113,520),(113,550),(116,585),(114,603),(112,628)]),
        'marquee':(690,572,[(270,205),(260,223),(550,310),(420,240)])}.items():
        result[key]={str(p):trace(sc,dx+p[0]/2,dy+p[1]/2) for p in pixels}
    result['scene']=[o.name for o in sc.objects if any(k in o.name.lower() for k in ('stack','paper drinks','padded back','lamppost','lamp post','voyager'))]
    return result
if __name__=='__main__':
    sc=bpy.context.scene
    prev.apply(sc,json.loads((HERE/'production.json').read_bytes())['brief104'])
    (HERE/'result/probe.json').write_text(json.dumps(report(sc),indent=2))
