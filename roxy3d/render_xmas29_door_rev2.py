"""Screen 1 door, revision 2 (Claude, 10 Dec 2026, owner: Opus does the follow-up instead of Astra/Sol).

The door-leaf wreath (about 11 cm in front of the leaves) and the stretch of the fascia garland that crosses the
doorway on screen (about 25 cm in front) are moved along the camera's own view direction onto the leaf faces, so the
closed picture keeps every pixel where it was, and then turn with their leaf as the door opens. Nothing pops off any
more: the decorations leave with the door. The mounted bulbs and glass on those pieces go with them. The wall garland
outside the doorway stays on the wall and ends at the hinges, where it runs onto the doors.

blender -b production.blend --python render-door-claude.py -- render
"""
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from winter_render26 import Circuits, capture, setup

scene = bpy.context.scene
setup(scene)
meta = json.loads((HERE / "production.json").read_bytes())["brief104"]
Circuits(scene, meta).set(0)
for obj in scene.objects:
    if obj.get("cloud_group") == "xmas_festoon":
        obj.hide_render = True   # as render-door.py: the festoon has its own loop layer

manifest = json.loads((HERE / "manifest-input.json").read_bytes())
entry = next(row for row in manifest["door_anims"] if row["id"] == "screen_1")
rect = tuple(entry[key] for key in ("x", "y", "w", "h"))
leaves = [o for o in scene.objects if o.get("anim_id") == "screen_1"]
LEFT_PIVOT, RIGHT_PIVOT = 4.335, 5.265
FACE_Y = -0.056          # just in front of the leaf's tufted panel (-0.053) and push plates
SX = lambda p: 900 + 60 * (p.x + p.y)   # stage x of a world point (the registered camera)
HINGE_L, SEAM, HINGE_R = SX(Vector((LEFT_PIVOT, -0.028, 0))), SX(Vector((4.80, -0.028, 0))), SX(Vector((RIGHT_PIVOT, -0.028, 0)))
out = HERE / "door-claude"
out.mkdir(exist_ok=True)

cam = scene.camera
VIEW = (cam.matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized()   # orthographic: moving along it keeps the pixel
assert abs(VIEW.x + VIEW.y) < 1e-3, VIEW   # the stage-x formula assumes it
print("view", tuple(round(v, 4) for v in VIEW), "hinges", round(HINGE_L, 1), round(SEAM, 1), round(HINGE_R, 1), flush=True)

wreath = [scene.objects[n] for n in ("door leaf wreath", "door leaf wreath | spruce sprays")]
strand = [scene.objects[n] for n in ("rear fascia holiday mini lights.001", "rear fascia holiday mini lights.001 | spruce sprays")]
depsgraph = bpy.context.evaluated_depsgraph_get()
supports = [(BVHTree.FromObject(o, depsgraph), o.matrix_world.inverted()) for o in (wreath[0], strand[0])]

def split_object(obj, keep_face, name):
    """Copy obj with only the faces keep_face(world centre) accepts; remove them from obj. Returns the copy or None."""
    copy = obj.copy(); copy.data = obj.data.copy(); copy.name = name
    for coll in obj.users_collection: coll.objects.link(copy)
    for target, keep in ((copy, True), (obj, False)):
        bm = bmesh.new(); bm.from_mesh(target.data)
        drop = [f for f in bm.faces if keep_face(obj.matrix_world @ f.calc_center_median()) != keep]
        bmesh.ops.delete(bm, geom=drop, context="FACES")
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
        bm.to_mesh(target.data); bm.free()
    if not copy.data.polygons:
        bpy.data.objects.remove(copy); return None
    return copy

def cut_strand():
    """Bisect the fascia garland at both hinges and the seam (vertical lines on screen), then lift the doorway stretch
    off the wall into a left and a right piece."""
    pieces = {"D": []}
    for obj in strand:
        bm = bmesh.new(); bm.from_mesh(obj.data)
        inv = obj.matrix_world.inverted()
        normal = obj.matrix_world.to_3x3().transposed() @ Vector((1, 1, 0))
        for sx in (HINGE_L, HINGE_R):
            bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], dist=1e-5,
                                   plane_co=inv @ Vector(((sx - 900) / 60, 0, 0)), plane_no=normal)
        bm.to_mesh(obj.data); bm.free()
        piece = split_object(obj, lambda c: HINGE_L < SX(c) < HINGE_R, f"{obj.name} | doorway")
        if piece: pieces["D"].append(piece)
    return pieces

def split_bulbs():
    """The mounted bulb lenses and glass are two big shared meshes: lift out the parts that sit on the wreath or on
    the doorway stretch of the garland (connected parts, as render-door.py finds them)."""
    groups = {"W": [], "S": []}
    for name in ("individual warm miniature bulb lenses", "individually mounted Christmas glass on garlands"):
        obj = scene.objects[name]
        bm = bmesh.new(); bm.from_mesh(obj.data); bm.verts.ensure_lookup_table()
        label = {}
        seen = set()
        for v in bm.verts:
            if v in seen: continue
            part = [v]; seen.add(v)
            for vert in part:
                for e in vert.link_edges:
                    n = e.other_vert(vert)
                    if n not in seen: seen.add(n); part.append(n)
            c = obj.matrix_world @ (sum((p.co for p in part), Vector()) / len(part))
            if not (HINGE_L - 12 < SX(c) < HINGE_R + 12 and abs(c.y) < .6): continue
            on_wreath = supports[0][0].find_nearest(supports[0][1] @ c, .09)[0] is not None
            on_strand = supports[1][0].find_nearest(supports[1][1] @ c, .09)[0] is not None and HINGE_L < SX(c) < HINGE_R
            g = "W" if on_wreath else "S" if on_strand else None
            if g:
                for p in part: label[p.index] = g
        bm.free()
        for g in groups:
            idx = {i for i, k in label.items() if k == g}
            if not idx: continue
            copy = obj.copy(); copy.data = obj.data.copy(); copy.name = f"{name} | door {g}"
            for coll in obj.users_collection: coll.objects.link(copy)
            bmc = bmesh.new(); bmc.from_mesh(copy.data); bmc.verts.ensure_lookup_table()
            bmesh.ops.delete(bmc, geom=[v for v in bmc.verts if v.index not in idx], context="VERTS")
            bmc.to_mesh(copy.data); bmc.free()
            groups[g].append(copy)
        bmo = bmesh.new(); bmo.from_mesh(obj.data); bmo.verts.ensure_lookup_table()
        bmesh.ops.delete(bmo, geom=[v for v in bmo.verts if v.index in label], context="VERTS")
        bmo.to_mesh(obj.data); bmo.free()
        print("bulb parts moved to the door", name, {g: sum(1 for k in label.values() if k == g) for g in groups}, flush=True)
    return groups

SEAM_X = 4.80   # the two leaves meet here (left leaf 4.335-4.786, right leaf 4.814-5.265)

def at_seam(objs, cut, X=SEAM_X):
    """Split each object at the plane x = X into a left and a right object (cut: bisect meshes first)."""
    halves = {"L": [], "R": []}
    for obj in objs:
        if cut:
            bm = bmesh.new(); bm.from_mesh(obj.data)
            inv = obj.matrix_world.inverted()
            bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], dist=1e-5,
                                   plane_co=inv @ Vector((X, 0, 0)), plane_no=obj.matrix_world.to_3x3().transposed() @ Vector((1, 0, 0)))
            bm.to_mesh(obj.data); bm.free()
        right = split_object(obj, lambda c: c.x > X, obj.name + " | R")
        if right: halves["R"].append(right)
        if obj.data.polygons: halves["L"].append(obj)
    return halves

def onto_face(objs):
    """Slide a group along the view direction until its back (largest y) lies on the leaf face: same pixels when shut."""
    # (vertices, not bound_box: the lifted bulb copies still carry the whole shared mesh's box until a depsgraph update)
    back = max((o.matrix_world @ v.co).y for o in objs for v in o.data.vertices)
    k = (FACE_Y - back) / VIEW.y
    shift = Matrix.Translation(VIEW * k)
    for o in objs: o.matrix_world = shift @ o.matrix_world
    return round(k, 4)

if sys.argv[-1] == "render":
    pieces = cut_strand()
    bulbs = split_bulbs()
    print("slide wreath", onto_face(wreath + bulbs["W"]), "strand", onto_face(pieces["D"] + bulbs["S"]), flush=True)
    meshes = at_seam(wreath + pieces["D"], cut=True)
    lenses = at_seam(bulbs["W"] + bulbs["S"], cut=False)
    groups = {side: meshes[side] + lenses[side] for side in ("L", "R")}
    # only what lies on a leaf turns with it: anything past a hinge (the garland reaches a little beyond the right leaf
    # on screen) stays on the wall, as the end of the wall garland (review, 10 Dec 2026: a stray tuft in the opening)
    m = 0.015
    left = at_seam([o for o in groups["L"] if o.type == "MESH" and "lenses" not in o.name], True, LEFT_PIVOT + m)
    left_l = at_seam([o for o in groups["L"] if "lenses" in o.name], False, LEFT_PIVOT + m)
    right = at_seam([o for o in groups["R"] if o.type == "MESH" and "lenses" not in o.name], True, RIGHT_PIVOT - m)
    right_l = at_seam([o for o in groups["R"] if "lenses" in o.name], False, RIGHT_PIVOT - m)
    groups = {"L": left["R"] + left_l["R"], "R": right["L"] + right_l["L"]}
    print("static at the hinges", [o.name for o in left["L"] + left_l["L"] + right["R"] + right_l["R"]], flush=True)
    print("halves", {k: [o.name for o in v] for k, v in groups.items()}, flush=True)
    rest = {o.name: o.matrix_world.copy() for o in leaves + groups["L"] + groups["R"]}
    def pose(t):
        for o in leaves:
            p = Vector(o["anim_pivot"]); a = list(o["closed_matrix"])
            closed = Matrix([a[i:i + 4] for i in range(0, 16, 4)])
            o.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(math.radians(o["anim_angle"]) * t, 4, "Z") @ Matrix.Translation(-p) @ closed
        for side, pivot, angle in (("L", LEFT_PIVOT, 79), ("R", RIGHT_PIVOT, -79)):
            p = Vector((pivot, -0.028, 0))
            turn = Matrix.Translation(p) @ Matrix.Rotation(math.radians(angle) * t, 4, "Z") @ Matrix.Translation(-p)
            for o in groups[side]: o.matrix_world = turn @ rest[o.name]
        bpy.context.view_layer.update()
    # the leaves' own data says which way each turns: check it matches the groups' sides
    for o in leaves:
        side = "L" if abs(o["anim_pivot"][0] - LEFT_PIVOT) < 1e-3 else "R"
        assert (o["anim_angle"] > 0) == (side == "L"), (o.name, o["anim_angle"])
    for frame in range(1, 6):
        if (HERE / "stop-render").exists(): raise RuntimeError("Paused at render checkpoint")
        pose(.5 - .5 * math.cos(math.pi * frame / 5))
        capture(scene, f"updated-{frame:02}", out, 3840, 256, rect)
    pose(0)
    capture(scene, "closed-check", out, 3840, 256, rect)   # must match original-00 apart from shading
