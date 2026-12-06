"""Audit the entire car sweep and extract the measured tree footprint from the editable scene."""
import json
import math
import sys
from pathlib import Path
import numpy as np
ART=Path(__file__).resolve().parent
sys.path.insert(0,str(ART))
OUT=ART/'xmas/rev09/layout09c'


def extract():
    import bpy
    from mathutils import Vector
    from winter09c_scene import CENTER,RADIUS,FOOT,train_objects
    from winter09b_layout import hull
    sc=bpy.context.scene
    cars=[o for o in sc.objects if o.get('cloud_group')=='09_train' and not o.hide_render]
    tree=[o for o in sc.objects if o.get('cloud_group')=='xmas_tree' and not o.hide_render]
    rail=sc.objects['09c | circular track and ties']
    def xyz(ob):
        mesh=ob.data
        a=np.empty(3*len(mesh.vertices),np.float32)
        mesh.vertices.foreach_get('co',a)
        mw=np.array(ob.matrix_world)
        world=a.reshape(-1,3)@mw[:3,:3].T+mw[:3,3]
        world[:,1]*=-1
        return world
    def triangles(ob):
        mesh=ob.data
        mesh.calc_loop_triangles()
        ids=np.empty(3*len(mesh.loop_triangles),np.int32)
        mesh.loop_triangles.foreach_get('vertices',ids)
        return xyz(ob)[ids.reshape(-1,3)]
    def radius(a):return np.linalg.norm(a[...,:2]-CENTER,axis=-1)
    cars_xyz=np.concatenate([xyz(o) for o in cars])
    outer=float(max(radius(cars_xyz).max(),radius(xyz(rail)).max()))
    # Radial support planes bound the inner flank of every car, including face interiors.
    inner=min(RADIUS-max(abs(v.co.y) for v in o.data.vertices) for o in cars)
    # The page selects the nearest sprite heading. Include the radial error of
    # every intermediate angle, even when both adjoining cells round differently.
    samples=96
    delta=math.pi/samples
    arm=max(math.hypot(v.co.x,v.co.y) for o in cars for v in o.data.vertices)
    angular_error=2*arm*math.sin(delta/2)
    inner-=angular_error
    outer=max(outer,float(radius(cars_xyz).max())+angular_error)
    top=float(cars_xyz[:,2].max())
    lo_radius={}
    all_plan=[]
    shapes={}
    for ob in tree:
        tri=triangles(ob)
        all_plan.append(tri[:,:,:2].astype('float32'))
        if 'floor-length' in ob.name or 'wrapped gift' in ob.name:
            shapes[ob.name]=hull(xyz(ob)[:,:2])
        low=tri[tri[:,:,2].min(axis=1)<=top+.002]
        if not len(low):continue
        # Clip at the roof of the tallest car before taking maximum radial support.
        v=low[low[:,:,2]<=top+.002]
        pieces=[v]
        for j in range(3):
            a=low[:,j];b=low[:,(j+1)%3]
            cross=(a[:,2]-top-.002)*(b[:,2]-top-.002)<0
            aa=a[cross];bb=b[cross]
            pieces.append(aa+(bb-aa)*((top+.002-aa[:,2])/(bb[:,2]-aa[:,2]))[:,None])
        lo_radius[ob.name]=float(radius(np.concatenate(pieces)).max())
    # Adjacent cars share a common separating plane perpendicular to the midpoint tangent.
    ordered=train_objects(sc)
    gaps=[]
    for first,second in zip(ordered,ordered[1:]):
        a,b=xyz(first)[:,:2],xyz(second)[:,:2]
        delta=np.array([first.location.x-second.location.x,second.location.y-first.location.y]);d=delta/np.linalg.norm(delta)
        gaps.append(float((a@d).min()-(b@d).max())-2*angular_error)
    dg=bpy.context.evaluated_depsgraph_get()
    front=sc.camera.matrix_world.to_quaternion()@Vector((0,0,1))
    hits={}
    for i in range(360):
        a=math.radians(i);pt=Vector((CENTER[0]+RADIUS*math.cos(a),-CENTER[1]+RADIUS*math.sin(a),.058))
        origin=pt+front*45
        name='clear'
        for _ in range(150):
            length=(origin-pt).dot(front)-.003
            if length<=0:break
            hit,p,_,_,o,_=sc.ray_cast(dg,origin,-front,distance=length)
            if not hit:break
            origin=p-front*.001
            if o.hide_render or not o.visible_camera or o.get('cloud_group')=='09_train' or 'volume' in o.name.lower():continue
            name=o.name
            break
        hits[name]=hits.get(name,0)+1
    data=dict(foot=FOOT,center=CENTER,radius=RADIUS,sweep_radius=outer,inner_car_radius=inner,car_height=top,
              directions=samples,heading_error_bound=angular_error,car_gap_m=gaps,low_mesh_max_radius=lo_radius,hulls=shapes,rail_rays=hits)
    np.savez_compressed(OUT/'tree-plan.npz',plan=np.concatenate(all_plan))
    (OUT/'sweep.json').write_text(json.dumps(data,indent=2))
    print('Sweep',outer,inner,top,'lowest mesh margins',sorted((round(inner-v,4),k) for k,v in lo_radius.items())[:7],'car gaps',gaps,'visible',hits.get('clear',0),flush=True)


def measure():
    from winter_tree_audit26 import bands,intersects,SOLIDS
    d=json.loads((OUT/'sweep.json').read_text())
    u,v=d['center'];r=d['sweep_radius']
    plan=np.load(OUT/'tree-plan.npz')['plan'].astype(float)
    solids=dict(SOLIDS,rope_back=[5.795,6.895,9.305,7.105],rope_front=[5.095,7.695,9.305,7.905],
                lobby_standee=[7.15,8.42,7.67,8.64],wet_sign_relocated=[10.81,8.21,11.11,8.51])
    dist=lambda b:math.hypot(max(b[0]-u,0,u-b[2]),max(b[1]-v,0,v-b[3]))-r
    margins={k:round(dist(b),5) for k,b in solids.items()}
    collisions={k:intersects(plan,b) for k,b in solids.items()}
    obs=bands(plan)
    for i in range(8):
        a=-r+2*r*i/8;b=-r+2*r*(i+1)/8
        near=0 if a*b<=0 else min(abs(a),abs(b))
        dv=math.sqrt(max(0,r*r-near*near))
        obs.append([u+a,v-dv,u+b,v+dv])
    for x,y in [(3.60,.30),(7.18,.29)]:obs.append([x-.314,y-.314,x+.314,y+.314])
    obs.append(solids['wet_sign_relocated'])
    data=dict(obstacles=obs,clearance=margins,tree_plan_intersections=collisions,triangles=len(plan))
    (OUT/'footprint.json').write_text(json.dumps(data,indent=2))
    print('fixture gaps',margins,'tree hits',collisions)
    assert min(margins.values())>0 and min(d['car_gap_m'])>0
    assert max(d['low_mesh_max_radius'].values())<d['inner_car_radius'],d['low_mesh_max_radius']
    assert not any(collisions.values()) and len(obs)<=24

if __name__=='__main__':
    if 'bpy' in sys.modules:extract()
    else:measure()
