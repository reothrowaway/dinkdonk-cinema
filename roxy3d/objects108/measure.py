import bpy,sys,importlib,time
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).parent)); sys.dont_write_bytecode=True
import place
kind=sys.argv[sys.argv.index('--')+1]
if kind=='cart': bpy.context.scene.frame_set(1)
col=place.install(kind); mod=importlib.import_module(kind)
dg=bpy.context.evaluated_depsgraph_get()
def data(o):
    e=o.evaluated_get(dg); m=e.to_mesh(); M=o.matrix_world
    v=[M@x.co for x in m.vertices]; p=[tuple(f.vertices) for f in m.polygons]; e.to_mesh_clear()
    return v,p
parts=[o for o in col.objects if o.type=='MESH']
D={o.name:data(o) for o in parts}; T={n:BVHTree.FromPolygons(v,p,epsilon=0) for n,(v,p) in D.items() if p}
allv=[q for v,_ in D.values() for q in v]
print('SIZE',kind,[(round(min(q[i] for q in allv),3),round(max(q[i] for q in allv),3)) for i in range(3)])
box={n:([min(q[i] for q in v) for i in range(3)],[max(q[i] for q in v) for i in range(3)]) for n,(v,_) in D.items()}
def near(a,b,t): return all(box[a][0][i]<=box[b][1][i]+t and box[b][0][i]<=box[a][1][i]+t for i in range(3))
z0=mod.AT[2] if kind=='cart' else 0
# which parts hang together (touch within 1 mm), starting from what stands on the floor
names=list(T); link={n:set() for n in names}
for i,a in enumerate(names):
    for b in names[i+1:]:
        if near(a,b,.0012) and (T[a].overlap(T[b]) or any((T[b].find_nearest(q,.0012)[0] is not None) for q in D[a][0][::1]) or any((T[a].find_nearest(q,.0012)[0] is not None) for q in D[b][0])): link[a].add(b);link[b].add(a)
seen={n for n in names if box[n][0][2]<=z0+.0015}; todo=list(seen)
while todo:
    for m in link[todo.pop()]:
        if m not in seen: seen.add(m);todo.append(m)
print('FLOATING',[ (n,[round(x,3) for x in box[n][0]]) for n in names if n not in seen])
print('BELOW FLOOR',[(n,round(box[n][0][2]-z0,4)) for n in names if kind=='cart' and box[n][0][2]<z0-.002])
lo=[min(q[i] for q in allv) for i in range(3)];hi=[max(q[i] for q in allv) for i in range(3)]
hits=[]
for o in bpy.context.scene.objects:
    if o.type not in('MESH','CURVE') or o.hide_render or o in parts: continue
    bb=[o.matrix_world@Vector(c) for c in o.bound_box]
    if any(max(p[i] for p in bb)<lo[i] or min(p[i] for p in bb)>hi[i] for i in range(3)):continue
    if any(k in o.name for k in('sky','reflection','D5 metal','D5 hem','D10 stateless')):continue
    v,p=data(o)
    if not p: continue
    t=BVHTree.FromPolygons(v,p)
    n=[a for a in names if box[a][1][2]>z0+.02 and T[a].overlap(t)]
    if n:hits.append((o.name[:50],len(n),n[:4]))
print('ROOM CONTACT',hits)
