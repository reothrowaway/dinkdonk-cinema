"""Export the real fir, parcels, and complete rail/rolling-stock sweep from the review scene."""
import math
import sys
import json
from pathlib import Path
import numpy as np
ART=Path(__file__).resolve().parent
OUT=ART/'xmas/rev09'
def export():
    import bpy
    from mathutils.bvhtree import BVHTree
    sys.path.insert(0,str(ART))
    from winter09_scene import RING,RADIUS
    triangles=[];wheel_radius=0
    def tree_for(ob):
        return BVHTree.FromPolygons([ob.matrix_world@v.co for v in ob.data.vertices],
                                   [p.vertices[:] for p in ob.data.polygons])
    fixtures={ob.name:tree_for(ob) for ob in bpy.context.scene.objects if ob.type=='MESH' and not ob.hide_render and ob.get('cloud_group')=='standee_1'}
    clashes={}
    for ob in bpy.context.scene.objects:
        group=ob.get('cloud_group')
        if ob.type!='MESH' or ob.hide_render:continue
        if group not in ('xmas_tree','09_train') and ob.name!='09 | circular track and ties':continue
        mesh=ob.data
        coords=np.empty(len(mesh.vertices)*3,np.float32);mesh.vertices.foreach_get('co',coords)
        coords=coords.reshape(-1,3)
        if group=='09_train':
            # Local X is tangent to the ring. Local Y points inward.
            wheel_radius=max(wheel_radius,float(np.hypot(coords[:,0],RADIUS-coords[:,1]).max()))
            continue
        mw=np.array(ob.matrix_world);xyz=coords@mw[:3,:3].T+mw[:3,3];xyz[:,1]*=-1
        if group=='xmas_tree':
            if xyz[:,1].min()<5.15:
                body=tree_for(ob)
                for name,fixture in fixtures.items():
                    hits=body.overlap(fixture)
                    if hits:clashes[ob.name+' / '+name]=len(hits)
            mesh.calc_loop_triangles()
            indices=np.empty(len(mesh.loop_triangles)*3,np.int32);mesh.loop_triangles.foreach_get('vertices',indices)
            triangles.append(xyz[indices.reshape(-1,3),:2].astype(np.float32))
        else:
            wheel_radius=max(wheel_radius,float(np.linalg.norm(xyz[:,:2]-RING,axis=1).max()))
    np.savez_compressed(OUT/'plan-mesh.npz',plan=np.concatenate(triangles),radius=wheel_radius,center=RING)
    (OUT/'standee-surface.json').write_text(json.dumps(clashes))
def measure():
    from winter_tree_audit26 import bands,intersects,SOLIDS
    src=np.load(OUT/'plan-mesh.npz');plan=src['plan'].astype(float);r=float(src['radius']);u,v=src['center']
    assert r<=.545
    data={'tree_triangles':len(plan),'obstacles':bands(plan),'sweep_radius':r,'clearance_m':{'east_wall':13-u-r,'bench':v-r-6.4,'claw':7.5-v-r},
          'tree_triangle_intersections':{k:intersects(plan,box) for k,box in SOLIDS.items()}}
    assert min(data['clearance_m'].values())>0,data
    (OUT/'footprint.json').write_text(json.dumps(data,indent=2))
    print(len(plan),r,data['clearance_m'])
if __name__=='__main__':
    if 'bpy' in sys.modules:export()
    else:measure()
