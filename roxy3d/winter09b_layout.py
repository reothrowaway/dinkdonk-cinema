"""Measure the draft's real train, gifts and skirt against the bench-end bay."""
import json
import math
import sys
from pathlib import Path

ART=Path(__file__).resolve().parent
sys.path.insert(0,str(ART))
OUT=ART/'xmas/rev09'
AUDIT=OUT/'layout09b'


def hull(points):
    pts=sorted(set((float(x),float(y)) for x,y in points))
    def half(seq):
        chain=[]
        for p in seq:
            while len(chain)>=2:
                a,b=chain[-2:]
                if (b[0]-a[0])*(p[1]-a[1])>(b[1]-a[1])*(p[0]-a[0]):break
                chain.pop()
            chain.append(p)
        return chain
    return half(pts)[:-1]+half(reversed(pts))[:-1]


def wrap_boxes(polygon):
    # Smallest convex wrap around the skirt, bench and parcels. Dilate in plan
    # by the full sleeper width from the obstacle edge to the outer running edge.
    outer=hull([(u+.186*math.cos(j*math.tau/64),v+.186*math.sin(j*math.tau/64))
                for u,v in polygon for j in range(64)])
    import numpy as np
    from winter_tree_audit26 import bands
    triangles=np.array([[outer[0],outer[i],outer[i+1]] for i in range(1,len(outer)-1)])
    # The 12 outer strips cover all tree obstacles at rail height; the crown
    # still needs its separate runner footprint. Merge adjacent outer strips.
    boxes=bands(triangles)
    return [[a[0],min(a[1],b[1]),b[2],max(a[3],b[3])] for a,b in zip(boxes[::2],boxes[1::2])]

def export():
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    import winter09_measure
    from winter09_scene import RING, RADIUS
    AUDIT.mkdir(exist_ok=True)
    winter09_measure.OUT=AUDIT
    winter09_measure.export()
    sc=bpy.context.scene
    skirt=next(o for o in sc.objects if 'floor-length circular velvet' in o.name)
    pts=[skirt.matrix_world@v.co for v in skirt.data.vertices]
    skirt_uv=[(p.x,-p.y) for p in pts]
    rail=next(o for o in sc.objects if 'circular track and ties' in o.name)
    rp=[rail.matrix_world@v.co for v in rail.data.vertices]
    radii=[math.hypot(p.x-RING[0],p.y+RING[1]) for p in rp]
    items={}
    # Orthographic occlusion along the real camera ray. Count the full ring,
    # including the sections hidden by the near cabinet, bench and branches.
    front=sc.camera.matrix_world.to_quaternion()@Vector((0,0,1))
    occ=[]
    for o in sc.objects:
        if o.type!='MESH' or o.hide_render or not o.visible_camera: continue
        if o.get('cloud_group') not in ('xmas_tree','bench','claw') and not any(k in o.name.lower() for k in ('claw','bench','standee')): continue
        xyz=[o.matrix_world@v.co for v in o.data.vertices]
        if not xyz or max(q.x for q in xyz)<8 or min(q.y for q in xyz)>-4:continue
        occ.append((o.name,BVHTree.FromPolygons(xyz,[f.vertices[:] for f in o.data.polygons])))
    def visible(points,exclude=''):
        hits={}
        for u,v in points:
            pos=Vector((u,-v,.049))
            nearest=(100,'clear')
            for n,bvh in occ:
                if exclude and exclude in n:continue
                _,_,idx,dist=bvh.ray_cast(pos+front*12,-front,11.997)
                if idx is not None and dist<nearest[0]:nearest=(dist,n)
            k=nearest[1]
            hits[k]=hits.get(k,0)+1
        return hits
    for name,c,r in [('09 rail',RING,RADIUS),('skirt circle',(12.39,6.40),.84),('skirt and gifts circle',(12.79,6.40),1.05)]:
        path=[(c[0]+r*math.cos(i*math.tau/360),c[1]+r*math.sin(i*math.tau/360)) for i in range(360)]
        items[name]=dict(center=c,radius=r,occlusion=visible(path))
    data=dict(skirt_extents=[min(p[0] for p in skirt_uv),min(p[1] for p in skirt_uv),
                            max(p[0] for p in skirt_uv),max(p[1] for p in skirt_uv)],
              track_total_width=max(radii)-min(radii),rails=items,wall=13,bench=[11.2,6,12.6,6.4],claw=[11.95,7.5,12.7,8.25])
    gifts=[o for o in sc.objects if o.name.startswith('09b | wrapped gift') and not o.hide_render]
    data['gift_hulls']=[hull([(q.x,-q.y) for q in (o.matrix_world@v.co for v in o.data.vertices)]) for o in gifts]
    data['skirt_hull']=hull(skirt_uv)
    envelope=hull(skirt_uv+[(x,y) for x in (11.2,12.6) for y in (6,6.4)]+
                  [p for shape in data['gift_hulls'] for p in shape])
    data['combined_hull']=envelope
    (AUDIT/'fit.json').write_text(json.dumps(data,indent=2))
    print('FIT',data,flush=True)


def results():
    import winter09_measure
    winter09_measure.OUT=AUDIT
    winter09_measure.measure()

    import shutil
    import subprocess
    # Compare the drawn test rail with the actual sweep required by an expanded
    # loop. The rejected candidate leaves the room; do not install its obstacles.
    fit=json.loads((AUDIT/'fit.json').read_text())
    wrap={'obstacles':wrap_boxes(fit['combined_hull'])}
    for directory,candidate in [(AUDIT,None),(AUDIT/'wide',dict(center=[12.79,6.40],sweepU=1.16,sweepV=1.16)),(AUDIT/'wrap',wrap)]:
        directory.mkdir(exist_ok=True)
        if candidate:
            shutil.copyfile(AUDIT/'footprint.json',directory/'footprint.json')
            (directory/'candidate.json').write_text(json.dumps(candidate))
        completed=subprocess.run(['node',str(ART/'winter09_routes.mjs'),str(directory)],check=False)
        if not (directory/'routes.json').is_file():raise RuntimeError('Router produced no traces')
        if not candidate and completed.returncode:raise RuntimeError('The retained layout lost access')

    # Option A preflight translates the measured mesh strips and the complete toy
    # sweep together. The original interaction marks are kept to reveal which need moving.
    option=AUDIT/'option-a'
    option.mkdir(exist_ok=True)
    strips=json.loads((AUDIT/'footprint.json').read_text())['obstacles']
    translated=[[a-2.8,b,c-2.8,d] for a,b,c,d in strips]
    (option/'footprint.json').write_text(json.dumps({'obstacles':translated}))
    (option/'candidate.json').write_text(json.dumps(dict(center=[9.99,6.40],sweepU=1.16,sweepV=1.16)))
    subprocess.run(['node',str(ART/'winter09_routes.mjs'),str(option)],check=False)
    if not (option/'routes.json').is_file():raise RuntimeError('Missing option A route traces')


if __name__=='__main__':
    if 'bpy' in sys.modules:export()
    else:results()
