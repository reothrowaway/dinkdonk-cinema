"""Job 30, draft 02. Run with the archived production.blend open in background Blender.
See NOTES-30.md. Only the draft branch needs the local work/ inputs.
"""
import hashlib
import json
import random
import sys
from math import cos, sin, tanh, tau
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

OUT = Path(__file__).resolve().parent / "xmasdoors30"
WORK = OUT / "work"
sys.path.insert(0, str(WORK))
from winter_render26 import Circuits, capture, pose, setup

SC = bpy.context.scene
DOORS = json.loads((WORK / "manifest-input.json").read_bytes())["door_anims"]
CENTERS = [d["at"] for d in DOORS]
MASTER = "1d25fb0c7c750742530ef974a144465538fd225a90906dd01b4c4f20e8bfc385"
FASCIA = "rear fascia holiday mini lights.001"
FRONT = Vector((0, -1, 0))
UP = Vector((0, 0, 1))
X = Vector((1, 0, 0))
SWAG_Y, SWAG_Z = -.072, 1.58


def return_to_wall(p):
    """Gather the low strand back to solid wall, outside both the physical
    opening and the camera's projected opening (x + y)."""
    dx = p.x - min(CENTERS, key=lambda x: abs(p.x-x))
    gap = abs(dx) - (.58 if dx < 0 else .69)
    t = min(1., max(0., 1-gap/.48))
    t = t*t*(3-2*t)
    return gap < 0, .165*t


def retire_trim():
    for i in range(3):
        name = "door leaf wreath" + (f".{i:03d}" if i else "")
        for suffix in ("", " | spruce sprays"):
            bpy.data.objects.remove(SC.objects[name+suffix], do_unlink=True)

    for name in (FASCIA, FASCIA+" | spruce sprays"):
        obj = SC.objects[name]
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        mw = obj.matrix_world
        inv = mw.inverted()
        for center in CENTERS:
            for x in (center-.58, center+.69):
                bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces],
                                       plane_co=inv @ (X*x), plane_no=mw.to_3x3().transposed() @ X,
                                       dist=1e-6)
        drop = [f for f in bm.faces if return_to_wall(mw @ f.calc_center_median())[0]]
        bmesh.ops.delete(bm, geom=drop, context="FACES")
        for v in bm.verts:
            p = mw @ v.co
            p.y += return_to_wall(p)[1]
            v.co = inv @ p
        bm.to_mesh(obj.data)
        bm.free()

    # Each lens is a connected island. Original projection strokes put their
    # centers on separate Y planes (-.2089 wreath, -.1153 jamb, -.2953 fascia).
    # Ray-mounted glass on the low cord varies in depth. Leave the frames alone.
    rings = 0
    for name in ("individual warm miniature bulb lenses", "individually mounted Christmas glass on garlands"):
        obj = SC.objects[name]
        mw = obj.matrix_world
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        drop = []
        for v in bm.verts:
            if v.tag:
                continue
            part = [v]
            v.tag = True
            for point in part:
                for edge in point.link_edges:
                    near = edge.other_vert(point)
                    if not near.tag:
                        part.append(near)
                        near.tag = True
            c = mw @ (sum((u.co for u in part), Vector()) / len(part))
            dx = min(abs(c.x-x) for x in CENTERS)
            if dx < .40 and abs(c.y+.2089) < .001 and .80 < c.z < 1.55:
                rings += 1
                drop.extend(part)
            elif dx < 1.18 and -.325 < c.y < -.26 and .58 < c.z < .83:
                remove, shift = return_to_wall(c)
                if remove:
                    drop.extend(part)
                else:
                    for u in part:
                        u.co += mw.to_3x3().inverted() @ Vector((0, shift, 0))
        print("Retired lens vertices", name, len(drop))
        bmesh.ops.delete(bm, geom=drop, context="VERTS")
        bm.to_mesh(obj.data)
        bm.free()
    assert rings == 33, rings


class Geometry:
    def __init__(self):
        self.vertices, self.faces, self.indices = [], [], []

    def strip(self, rings, mat, wrap=True):
        prev = None
        for row in rings:
            start = len(self.vertices)
            self.vertices.extend(row)
            n = len(row)
            if prev is not None:
                for i in range(n if wrap else n-1):
                    j = (i+1) % n
                    self.faces.append((prev+i, prev+j, start+j, start+i))
                    self.indices.append(mat)
            prev = start

    def bead(self, c, radii, mat):
        x, y, z = radii
        self.strip([[c+Vector((x*cos(a)*cos(b), y*sin(a)*cos(b), z*sin(b)))
                     for a in (i*tau/10 for i in range(10))]
                    for b in ((j/6-.5)*tau/2 for j in range(7))], mat)

    def mesh(self, name):
        data = bpy.data.meshes.new("30 | "+name)
        data.from_pydata(self.vertices, [], self.faces)
        for material in ("fir 06 braided spruce wire", "07 outer hanging spruce 1",
                         "balsam shadow", "new spruce tips", "corded scarlet ribbon",
                         "09b pendant amber filament"):
            slot = bpy.data.materials["Christmas | "+material]
            if material == "corded scarlet ribbon":
                if "30 | claret velvet" not in bpy.data.materials:
                    slot = slot.copy()
                    slot.name = "30 | claret velvet"
                    bsdf = slot.node_tree.nodes["Principled BSDF"]
                    bsdf.inputs["Emission Strength"].default_value = .29
                    bsdf.inputs["Sheen Weight"].default_value = .22
                slot = bpy.data.materials["30 | claret velvet"]
            data.materials.append(slot)
        data.polygons.foreach_set("material_index", self.indices)
        data.polygons.foreach_set("use_smooth", [True]*len(self.faces))
        data.update()
        return data


def pine(path, count, radius, seed):
    """A braided core with overlapping swept sprays, serrated tips and warm lamps."""
    rng = random.Random(seed)
    g = Geometry()
    rows = []
    for i in range(count+1):
        p, tangent = path(i/count)
        side = tangent.cross(FRONT)
        rows.append([p+radius*.67*(cos(a)*FRONT+sin(a)*side) for a in (j*tau/10 for j in range(10))])
        for j in range(9):
            a = tau*(j+rng.random())/9
            normal = cos(a)*FRONT+sin(a)*side
            across = tangent.cross(normal)
            start = p+normal*radius*.32
            length = radius*rng.uniform(1.05, 1.65)
            out = normal*radius*rng.uniform(.54, .91)
            v = tangent*length+out
            tint = rng.choice([1, 2, 2, 3])
            # Folded central fan and paired needle tips.
            for k in (0, -1, 1):
                root = start + v*(.18*abs(k))
                tip = start + v*(1-.23*abs(k)) + across*k*radius*.47
                half = across*radius*(.29 if k == 0 else .15)
                g.strip([[root-half*.3, root, root+half*.3],
                         [root.lerp(tip,.5)-half, root.lerp(tip,.55)+normal*.005, root.lerp(tip,.5)+half],
                         [tip-half*.025, tip, tip+half*.025]], tint, False)
    g.strip(rows, 1)
    return g


def bow(g, c, scale):
    for sign in (-1, 1):
        loop = []
        for i in range(17):
            t = i/16
            u = sin(t*tau/2)
            center = c+scale*Vector((sign*.084*u, -.019*sin(t*tau), .022*u))
            width = scale*(.008+.024*u)
            loop.append([center+UP*(width*h)+FRONT*(.007*scale*(1-h*h)) for h in (-1, 0, 1)])
        g.strip(loop, 4, False)
        tail = []
        for i in range(8):
            t = i/7
            center = c+scale*Vector((sign*.063*t, -.011*sin(t*tau/2), -.12*t))
            tail.append([center+scale*Vector((.018*h, .003*h*h, .016 if i==7 and h==0 else 0))
                         for h in (-1, 0, 1)])
        g.strip(tail, 4, False)
    g.bead(c+FRONT*.013*scale, (.019*scale, .016*scale, .021*scale), 4)


def wreath_finish(material):
    """Shade the flat-backed ring as it turns edge-on. The local front is -Y.

    Copy only the ring's slots. Neither the frame lamps nor the rest of the
    lobby should inherit the gold tint or the dark fabric backing.
    """
    mat = material.copy()
    mat.name = "30b | " + material.name.split(" | ")[-1]
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    face = nodes["Principled BSDF"]
    if material.name.endswith("amber filament"):
        gold = (1, .32, .024, 1)
        face.inputs["Base Color"].default_value = gold
        face.inputs["Emission Color"].default_value = gold
        face.inputs["Emission Strength"].default_value = 3.2

    def node(kind, x, y):
        n = nodes.new("ShaderNode"+kind)
        n.location = (x, y)
        return n

    # Use one smooth falloff in object space for both leaves, at any pose.
    geom = node("NewGeometry", -730, 480)
    local = node("VectorTransform", -520, 480)
    local.vector_type = "VECTOR"
    local.convert_from, local.convert_to = "WORLD", "OBJECT"
    links.new(geom.outputs["Incoming"], local.inputs["Vector"])
    xyz = node("SeparateXYZ", -310, 480)
    links.new(local.outputs["Vector"], xyz.inputs["Vector"])
    slope = node("MapRange", -100, 480)
    slope.interpolation_type = "SMOOTHSTEP"
    slope.inputs["From Min"].default_value = -.53
    slope.inputs["From Max"].default_value = -.07
    links.new(xyz.outputs["Y"], slope.inputs["Value"])
    backing = node("BsdfDiffuse", 130, 260)
    backing.inputs["Color"].default_value = (.009, .012, .006, 1)
    mix = node("MixShader", 360, 480)
    links.new(slope.outputs["Result"], mix.inputs[0])
    links.new(face.outputs[0], mix.inputs[1])
    links.new(backing.outputs[0], mix.inputs[2])
    output = next(n for n in nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output)
    output.location = (610, 480)
    links.new(mix.outputs[0], output.inputs["Surface"])
    return mat


def wreath():
    def path(t):
        a = tau*t
        return (.135*(X*cos(a)+UP*sin(a)), UP*cos(a)-X*sin(a))
    g = pine(path, 68, .035, 30)
    for i in range(1, 10):
        p, _ = path(.25+i/10)
        g.bead(p+FRONT*.033, (.010, .010, .010), 0)
        g.bead(p+FRONT*.043, (.006, .006, .0065), 5)
    bow(g, Vector((0, -.047, .134)), .92)
    # Flat-backed door wreath. Avoid a protruding edge at the far jamb.
    for v in g.vertices:
        v.y *= .51
    # Ribbon wraps over the top of the original upholstered leaf.
    g.strip([[Vector((x, y, z)) for x in (-.016, .016)]
             for y, z in ((-.014,.143),(.018,.19),(.018,.448),(.038,.455),(.087,.455),(.088,.416))], 4, False)
    ring = g.mesh("whole wreath, ribbon and lamps")
    for i, material in enumerate(list(ring.materials)):
        ring.materials[i] = wreath_finish(material)
    return ring


def swag():
    def path(t):
        u = 2*t-1
        return Vector((.505*u, 0, .106*u*u)), Vector((.505, 0, .212*u)).normalized()
    g = pine(path, 91, .029, 31)
    for i in range(9):
        p, _ = path((i+1)/10)
        g.bead(p+FRONT*.033, (.008, .008, .009), 5)
    for t in (0, 1):
        p, _ = path(t)
        bow(g, p+FRONT*.044-UP*.014, .74)
        g.bead(p-FRONT*.042, (.013, .046, .014), 0)
    # Tuck the upper tips under the lowest live LED row (125 - 60*.078
    # = 120.32 stage pixels above the sloping threshold). Retain the full
    # dip and compress just the shoulders around the two fastenings.
    for v in g.vertices:
        excess = 73.485*(SWAG_Z+v.z) + 60*(SWAG_Y+v.y) - 118
        if excess > 0:
            v.z -= (excess - 1.75*tanh(excess/1.75))/73.485
    return g.mesh("tied header swag")


def wall_tie():
    """Gather the clipped wall greenery into a cuff and a knot with two tails."""
    g = Geometry()
    g.bead(Vector(), (.047, .057, .082), 2)
    g.bead(Vector(), (.024, .061, .085), 4)
    bow(g, .074*FRONT+.023*UP+.056*X, 1.04)
    return g.mesh("low cord tie")


def install():
    retire_trim()
    group = bpy.data.collections.new("30 | Screen door Christmas trim")
    SC.collection.children.link(group)
    ring, arch, tie = wreath(), swag(), wall_tie()

    def place(label, mesh, location, parent=None):
        obj = bpy.data.objects.new(label, mesh)
        group.objects.link(obj)
        obj["cloud_group"] = "background"
        obj.location = location
        if parent:
            obj.parent = parent
            obj.matrix_parent_inverse = parent.matrix_world.inverted()
        return obj

    for d in DOORS:
        x = d["at"]
        leaves = [o for o in SC.objects if o.get("anim_id") == d["id"] and o.name.startswith("Upholstered cinema door")]
        assert len(leaves) == 2
        for leaf in leaves:
            side = "L" if leaf["anim_angle"] > 0 else "R"
            cx = sum((leaf.matrix_world @ Vector(v)).x for v in leaf.bound_box)/8
            assert abs(abs(cx-x)-.2395) < .001
            place(f'30 | {d["id"]} whole wreath {side}', ring, (cx, -.074, 1.016), leaf)
        place(f'30 | {d["id"]} tied swag', arch, (x+.117, SWAG_Y, SWAG_Z))
        for side, dx in (("L", -.58), ("R", .69)):
            # Low fascia slopes very slightly along the corridor.
            z = .703 - .0014*(x-CENTERS[0])
            place(f'30 | {d["id"]} low tie {side}', tie, (x+dx, -.081, z))
    bpy.context.view_layer.update()


def set_doors(amounts):
    for d, amount in zip(DOORS, amounts):
        pose([o for o in SC.objects if o.get("anim_id") == d["id"]], amount)


def room_exposure():
    # Restore the original 09c still visibility only for this exposure.
    for o in SC.objects:
        group = o.get("cloud_group")
        if group in ("09_deer", "09_santa", "09_snowman", "09_icicle"):
            o.hide_render = False
        if group == "09_train" and o.name.startswith("09c | train "):
            o.hide_render = False
        if group in ("xmas_tree", "corridor_standee_1", "corridor_standee_2", "xmas_festoon"):
            o.visible_camera = True
    set_doors((1, .5, 1))
    capture(SC, "room02", WORK, 1280, 256)


def main():
    mode = sys.argv[-1]
    if mode == "build":
        assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest() == MASTER
        dest = OUT / "xmas_doors30b.blend"
        if dest.exists():
            raise FileExistsError(dest)
        install()
        bpy.ops.wm.save_as_mainfile(filepath=str(dest), compress=True)
        return
    assert mode in ("compare", "room")
    assert len(bpy.data.collections["30 | Screen door Christmas trim"].objects) == 15
    print(setup(SC))
    Circuits(SC, json.loads((WORK/"production.json").read_bytes())["brief104"]).set(0)
    if mode == "room":
        room_exposure()
    else:
        for obj in SC.objects:
            if obj.get("cloud_group") == "xmas_festoon":
                obj.hide_render = True
        for amount, name in ((0, "closed"), (1, "open")):
            set_doors((amount, 0, 0))
            capture(SC, name+"02", WORK, 3840, 256, (1108, 291, 166, 244))


if __name__ == "__main__":
    main()
