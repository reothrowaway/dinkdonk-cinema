"""blender -b vehicles.blend -P measure.py : parts that touch nothing (floating), wheels off the road, vehicles too wide for the lane"""
import bpy
from mathutils.bvhtree import BVHTree
dep = bpy.context.evaluated_depsgraph_get()
bad = 0
for col in bpy.data.collections:
    P = []
    for o in col.objects:
        if o.type != 'MESH':
            continue
        me = o.evaluated_get(dep).to_mesh()
        vs = [o.matrix_world @ v.co for v in me.vertices]
        P.append((o, vs, BVHTree.FromPolygons(vs, [tuple(p.vertices) for p in me.polygons])))
    off = col.objects[0].location
    seen, todo = set(), []
    # grow from the biggest part: whatever comes within 6 mm (scaled) of the group belongs to it
    big = max(range(len(P)), key=lambda i: len(P[i][1]) * 0 + (max(v.x for v in P[i][1]) - min(v.x for v in P[i][1])) * (max(v.z for v in P[i][1]) - min(v.z for v in P[i][1])))
    seen.add(big)
    todo = [big]
    while todo:
        a = todo.pop()
        for b in range(len(P)):
            if b in seen:
                continue
            near = P[a][2].overlap(P[b][2]) or any((h := P[a][2].find_nearest(v, .012))[0] is not None for v in P[b][1]) or any((h := P[b][2].find_nearest(v, .012))[0] is not None for v in P[a][1])
            if near:
                seen.add(b)
                todo.append(b)
    loose = [i for i in range(len(P)) if i not in seen]
    low = min(v.z for _, vs, _ in P for v in vs)
    wide = max(abs(v.y - off.y) for _, vs, _ in P for v in vs)
    print(col.name, 'parts', len(P), 'loose', len(loose), 'lowest', round(low, 3), 'half width', round(wide, 3))
    for i in loose[:6]:
        vs = P[i][1]
        print('   loose:', P[i][0]['part'], P[i][0].data.materials[0].name, [round(sum(v[k] for v in vs) / len(vs) - off[k], 3) for k in range(3)])
