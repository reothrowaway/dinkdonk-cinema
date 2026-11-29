"""Astra 03, stage A. Run in background Blender with --python this_file -- <live roxy3d>.
The default writes the editable draft. With --render-dir DIR it also produces the
seven review poses there. The camera, source scene and original packs are read-only.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import sys
import time

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

args = argparse.ArgumentParser()
args.add_argument("art", type=Path)
args.add_argument("--render-dir", type=Path)
args.add_argument("--proof-only", action="store_true", help="Render from the previously saved draft")
args.add_argument("--panel-only", action="store_true", help="Render the comparison crop from the saved draft")
opts = args.parse_args(sys.argv[sys.argv.index("--") + 1:])
root = opts.art.resolve()
out = root / "lobby-items"
source = root / "lobby104/bundle104/bundle/pipe/scene.blend"
dest = out / "lobby_items01.blend"
ZPP = 60 * math.sqrt(1.5)
FIRST, LAST = 1, 16
FRAMES = (1, 4, 6, 9, 11, 13, 16)


def material(name, color, roughness=.65, metal=0, emission=0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    for key, val in {"Base Color": (*color, 1), "Roughness": roughness, "Metallic": metal,
                     "Emission Color": (*color, 1), "Emission Strength": emission}.items():
        shader.inputs[key].default_value = val
    return mat


def group(name, parent):
    result = bpy.data.collections.new(name)
    parent.children.link(result)
    return result


def mesh(name, vertices, faces, mat, collection):
    data = bpy.data.meshes.new(name)
    data.from_pydata(vertices, [], faces)
    data.update()
    obj = bpy.data.objects.new(name, data)
    collection.objects.link(obj)
    data.materials.append(mat)
    return obj


def empty(name, collection):
    obj = bpy.data.objects.new(name, None)
    collection.objects.link(obj)
    obj.empty_display_size = .09
    return obj


def cable(name, points, radius, mat, collection):
    data = bpy.data.curves.new(name, "CURVE")
    data.dimensions = "3D"
    data.bevel_resolution = 3
    data.bevel_depth = radius
    data.use_fill_caps = True
    line = data.splines.new("POLY")
    line.points.add(len(points) - 1)
    for pt, pos in zip(line.points, points):
        pt.co = (*pos, 1)
    obj = bpy.data.objects.new(name, data)
    collection.objects.link(obj)
    data.materials.append(mat)
    return obj


def quad(name, x0, x1, y, z0, z1, mat, collection):
    return mesh(name, [(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)], [(0,1,2,3)], mat, collection)


def disc(name, center, radius, normal, mat, collection):
    center, normal = Vector(center), Vector(normal).normalized()
    side = normal.cross(Vector((0,0,1))).normalized()
    up = normal.cross(side)
    pts = [center + radius*(math.cos(i*math.tau/32)*side + math.sin(i*math.tau/32)*up) for i in range(32)]
    return mesh(name, pts, [tuple(range(32))], mat, collection)


def camera_px(sc, point):
    q = world_to_camera_view(sc, sc.camera, Vector(point))
    return [round(1920*q.x, 3), round(1080*(1-q.y), 3)]


def configure(sc):
    devices = bpy.context.preferences.addons["cycles"].preferences
    devices.compute_device_type = "OPTIX"
    devices.refresh_devices()
    if not any(d.type == "OPTIX" for d in devices.devices):
        raise RuntimeError("RTX OptiX device unavailable")
    for d in devices.devices:
        d.use = d.type == "OPTIX"
    sc.render.engine = "CYCLES"
    sc.cycles.device = "GPU"
    sc.cycles.samples = 256
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_min_samples = 64
    sc.cycles.adaptive_threshold = .01
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPTIX"
    sc.cycles.seed = 1701
    sc.cycles.use_animated_seed = False
    sc.cycles.pixel_filter_type = "BLACKMAN_HARRIS"
    sc.cycles.filter_width = 1.5
    sc.render.use_compositing = True
    sc.render.use_motion_blur = False
    sc.render.film_transparent = False
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    sc.render.resolution_percentage = 100
    sc.render.use_border = False
    sc.render.use_crop_to_border = False
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.render.image_settings.color_depth = "8"
    sc.render.fps = 18
    sc.render.fps_base = 1
    sc.frame_start, sc.frame_end = FIRST, LAST


def room_presentation(sc):
    # The production file normally supplies these objects in separate layer packs.
    for o in sc.objects:
        if o.get("b104_caster") in {"marquee", "leader"}:
            o.visible_camera = True
        if o.get("b104_piece_lamp"):
            o.hide_render = False
    report = json.loads((root / "lobby104/prod_scene104.json").read_text())
    for name, power in report["props"]["piece_emitters_off"].items():
        mat = bpy.data.materials.get(name)
        if mat:
            shader = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            shader.inputs["Emission Strength"].default_value = power
    # Production packs rain separately. Reload the frozen phase-zero weather curves
    # from the approved 104d camera draft; keep their actual scene coordinates.
    weather = group("104d weather | frame 0", sc.collection)
    with bpy.data.libraries.load(str(root / "lobby104/lobby_draft37.blend"), link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n.startswith("Cloud periodic rain")]
    assert len(dst.objects) == 1435
    for o in dst.objects:
        weather.objects.link(o)
        o.hide_render = False
        o.visible_camera = True
        o.is_holdout = False

def screen(sc, collection):
    left, right, y = .132, 3.948, -.455
    top, bottom = 156/ZPP - .096, 12/ZPP + .036
    mask = .044
    cloth = material("A03 | matte warm ivory vinyl", (.73,.63,.51), .93, emission=.48)
    shader = cloth.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Specular IOR Level"].default_value = .12
    noise = cloth.node_tree.nodes.new("ShaderNodeTexNoise")
    tex = cloth.node_tree.nodes.new("ShaderNodeTexCoord")
    cloth.node_tree.links.new(tex.outputs["Object"], noise.inputs["Vector"])
    noise.inputs["Scale"].default_value = 820
    bump = cloth.node_tree.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = .12
    bump.inputs["Distance"].default_value = .0003
    cloth.node_tree.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    cloth.node_tree.links.new(bump.outputs["Normal"], shader.inputs["Normal"])
    edge = material("A03 | charcoal fabric masking", (.018,.016,.019), .88)
    steel = material("A03 | graphite enamel slat", (.052,.048,.051), .36, .48)
    rubber = material("A03 | molded graphite ends", (.016,.014,.016), .52)
    nick = material("A03 | plated pull bail", (.43,.34,.24), .31, .78)
    braid = material("A03 | woven pull cord", (.58,.45,.32), .92)
    web = empty("Screen | released cloth from roller slot", collection)
    web.location.z = top
    # Single watertight web with face, side masks and black backing, all sharing
    # edges. Only its free length changes. The lower hardware stays full-size.
    xs = (left, left+mask, right-mask, right)
    v = [(x, y0, z) for y0 in (y, y+.006) for z in (bottom-top,0) for x in xs]
    faces = [(i,i+1,i+5,i+4) for i in range(3)]
    faces += [(i+12,i+13,i+9,i+8) for i in range(3)]
    faces += [(i,i+8,i+9,i+1) for i in range(3)]
    faces += [(i+4,i+5,i+13,i+12) for i in range(3)]
    faces += [(0,4,12,8),(3,11,15,7)]
    fabric = mesh("Screen | bordered cloth and black backing", v, faces, edge, collection)
    fabric.data.materials.append(cloth)
    fabric.data.polygons[1].material_index = 1
    fabric.parent = web
    slat = empty("Screen | moving slat and pull", collection)
    slat.location.z = bottom
    mid = (left+right)/2
    def part(obj):
        obj.parent = slat
        return obj
    # Side-on parallel rods with rounded profiles; independent end caps catch the rim light.
    part(cable("Slat | pocket and rolled weight", [(left-.013,y,-.013),(right+.013,y,-.013)], .023, steel, collection))
    for x in (left-.015,right+.015):
        part(cable("Slat | rubber cap", [(x-.014,y,-.013),(x+.014,y,-.013)], .026, rubber, collection))
    p = [(mid + .052*math.cos(i*math.pi/20), y-.009, -.031-.047*math.sin(i*math.pi/20)) for i in range(21)]
    part(cable("Pull | nickel wire bail", p, .007, nick, collection))
    for strand in range(2):
        coords = []
        for i in range(33):
            angle = i*math.pi/4 + strand*math.pi
            coords.append((mid+.0032*math.cos(angle), y-.009+.0032*math.sin(angle), -.079-i*.0021))
        part(cable("Pull | braided cord", coords, .004, braid, collection))
    # Lathed acorn pull with a flat shoulder where the cord enters.
    profile = [(-.139,.006),(-.143,.018),(-.153,.026),(-.17,.024),(-.178,.014),(-.181,.003)]
    verts = [(mid+r*math.cos(j*math.tau/24), y-.009+r*math.sin(j*math.tau/24), z)
             for z,r in profile for j in range(24)]
    quads = [(k*24+j,k*24+(j+1)%24,(k+1)*24+(j+1)%24,(k+1)*24+j)
             for k in range(len(profile)-1) for j in range(24)]
    knob = part(mesh("Pull | molded acorn knob", verts, quads+[tuple(range(24)),tuple(reversed(range(120,144)))], rubber, collection))
    for poly in knob.data.polygons:
        poly.use_smooth = True
    for f in range(FIRST,LAST+1):
        t = (f-FIRST)/(LAST-FIRST)
        ease = t*t*(3-2*t)
        web.scale.z = .003 + .997*ease
        slat.location.z = top+(bottom-top)*web.scale.z
        web.keyframe_insert(data_path="scale",index=2,frame=f)
        slat.keyframe_insert(data_path="location",index=2,frame=f)
    corners = [(left+mask,y,top),(right-mask,y,top),(right-mask,y,bottom),(left+mask,y,bottom)]
    return corners


def projector(sc, collection, corners):
    led = material("A03 | red pilot jewel", (.92,.008,.004), .24, emission=3)
    glass = material("A03 | warm illuminated optics", (1,.67,.34), .17, emission=8)
    vent = material("A03 | amber light inside louvers", (.94,.31,.055), .65, emission=1.6)
    lens = (.601,-2.17,149/ZPP)
    disc("Projector | optical exit pupil",lens,.037,(1,0,0),glass,collection)
    disc("Projector | pilot LED",(.17,-2.425,149/ZPP),.017,(0,-1,0),led,collection)
    for i in range(5):
        x=.327+i*.034
        quad("Projector | recessed vent slit",x,x+.011,-2.425,144.2/ZPP,146.9/ZPP,vent,collection)
    # Bounded emissive volume. No surface or extinction: the light-only pass
    # can be added on black. Normalize the transverse coordinates at each depth
    # to feather the expanding frustum rather than filling a solid triangle.
    vol=bpy.data.materials.new("A03 | dust in projected light")
    vol.use_nodes=True
    tree=vol.node_tree
    tree.nodes.clear()
    def node(kind,name,xy):
        n=tree.nodes.new(kind)
        n.label=name
        n.location=xy
        return n
    def connect(sock,value):
        if isinstance(value,bpy.types.NodeSocket):
            tree.links.new(value,sock)
        else:
            sock.default_value=value
    def calc(op,a,b,name,xy):
        n=node("ShaderNodeMath",name,xy)
        n.operation=op
        connect(n.inputs[0],a)
        if b is not None:
            connect(n.inputs[1],b)
        return n.outputs[0]
    pos=node("ShaderNodeNewGeometry","World-space beam coordinates",(-1350,0)).outputs["Position"]
    xyz=node("ShaderNodeSeparateXYZ","",(-1150,0))
    tree.links.new(pos,xyz.inputs[0])
    center=(Vector(corners[0])+Vector(corners[2]))/2
    length=center.y-lens[1]
    progress=calc("ADD",xyz.outputs["Y"],-lens[1],"Distance from lens",(-950,0))
    t=calc("DIVIDE",progress,length,"Axial fraction",(-740,0))
    def feather(axis,k,half,row):
        origin=lens[k]
        move=calc("MULTIPLY_ADD",t,center[k]-origin,"Beam axis",(-530,row))
        move.node.inputs[2].default_value=origin
        diff=calc("SUBTRACT",xyz.outputs[axis],move,"Offset",(-330,row))
        magnitude=calc("ABSOLUTE",diff,None,"",(-150,row))
        width=calc("MULTIPLY_ADD",t,half,"Growing half-width",(-330,row-120))
        width.node.inputs[2].default_value=.018
        return calc("DIVIDE",magnitude,width,"Normalized offset",(40,row))
    nx=feather("X",0,(corners[1][0]-corners[0][0])/2,440)
    nz=feather("Z",2,(corners[0][2]-corners[2][2])/2,120)
    outer=calc("MAXIMUM",nx,nz,"Rectangular aperture",(230,270))
    ramp=node("ShaderNodeValToRGB","Soft penumbra",(440,270))
    tree.links.new(outer,ramp.inputs[0])
    ramp.color_ramp.interpolation="EASE"
    ramp.color_ramp.elements[0].position=.47
    ramp.color_ramp.elements[0].color=(1,1,1,1)
    ramp.color_ramp.elements[1].color=(0,0,0,1)
    decay=calc("MULTIPLY_ADD",t,9,"Light falloff",(0,-200))
    decay.node.inputs[2].default_value=.46
    fall=calc("DIVIDE",1,decay,"Lens end brightest",(230,-200))
    noise=node("ShaderNodeTexNoise","Motes in haze",(0,-430))
    tree.links.new(pos,noise.inputs["Vector"])
    noise.inputs["Scale"].default_value=25
    noise.inputs["Detail"].default_value=2
    haze=calc("MULTIPLY_ADD",noise.outputs["Fac"],.30,"Dust contrast",(230,-430))
    haze.node.inputs[2].default_value=.15
    density=calc("MULTIPLY",haze,fall,"Falloff in haze",(450,-160))
    energy=calc("MULTIPLY",density,ramp.outputs["Color"],"Beam radiance",(670,20))
    medium=node("ShaderNodeVolumePrincipled","Light only",(880,30))
    medium.inputs["Density"].default_value=0
    medium.inputs["Emission Color"].default_value=(1,.73,.44,1)
    tree.links.new(energy,medium.inputs["Emission Strength"])
    output=node("ShaderNodeOutputMaterial","",(1150,30))
    tree.links.new(medium.outputs["Volume"],output.inputs["Volume"])
    near=[(lens[0]+dx,lens[1]+.003,lens[2]+dz) for dx,dz in [(-.018,.018),(.018,.018),(.018,-.018),(-.018,-.018)]]
    # End the beam on the front surface, clear of the screen material.
    far=[(x,y-.002,z) for x,y,z in corners]
    faces=[(0,3,2,1),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)]
    beam=mesh("Projector | feathered shaft in room haze",near+far,faces,vol,collection)
    beam.display_type="WIRE"
    for ob in collection.objects:
        for frame,hidden in ((1,True),(15,True),(16,False)):
            ob.hide_render=hidden
            ob.keyframe_insert(data_path="hide_render",frame=frame)

def build():
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    expected = json.loads((root / "lobby104/prod_scene104.json").read_text())["scene_sha256"]
    if digest != expected:
        raise ValueError("Brief 104e source checksum mismatch")
    bpy.ops.wm.open_mainfile(filepath=str(source))
    sc = bpy.context.scene
    for name in ("B95 poll screen case", "B95 projector lens glass", "B95 projector vent"):
        assert sc.objects[name].visible_camera and not sc.objects[name].hide_render
    configure(sc)
    room_presentation(sc)
    rig = group("A03 | Lobby poll installation", sc.collection)
    cloth = group("A03 | Screen and hardware", rig)
    lights = group("A03 | Projector on - additive pass", rig)
    corners = screen(sc, cloth)
    projector(sc, lights, corners)
    shader = bpy.data.materials["A03 | matte warm ivory vinyl"].node_tree.nodes.get("Principled BSDF")
    emission = shader.inputs["Emission Strength"]
    for f, power in ((1,0),(15,0),(16,.48)):
        emission.default_value=power
        emission.keyframe_insert(data_path="default_value",frame=f)
    sc.frame_set(LAST)
    bpy.context.view_layer.update()
    sc["A03_face_TL_TR_BR_BL_stage_px"] = json.dumps([camera_px(sc,p) for p in corners])
    sc["A03_face_world_xyz"] = json.dumps(corners)
    sc["A03_production_source_sha256"] = digest
    for f, name in ((FIRST,"Rolled up"),(LAST,"Fully lowered / projector on")):
        sc.timeline_markers.new(name,frame=f)
    sc.render.filepath = "//lobby-items-draft01.png"
    # Duplicate the output document only at the requested destination.
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
    return sc


def proof(sc):
    renderdir = opts.render_dir.resolve()
    renderdir.mkdir(exist_ok=True,parents=True)
    durations = {}
    # Separate lower-cost review crops. Their stage dimensions are multiples of
    # three, so the 720p draft grid has exact integer edges.
    for f in (LAST, *FRAMES[:-1]):
        sc.frame_set(f)
        if f == LAST:
            path = renderdir / "lowered.png"
        else:
            r = sc.render
            r.use_border = r.use_crop_to_border = True
            r.border_min_x,r.border_max_x = 855/1920,1134/1920
            r.border_min_y,r.border_max_y = 1-492/1080,1-192/1080
            sc.cycles.samples = 64
            sc.cycles.adaptive_min_samples = 16
            sc.cycles.adaptive_threshold = .025
            path = renderdir / ("pose-%02d.png" % f)
        sc.render.filepath = str(path)
        start = time.perf_counter()
        bpy.ops.render.render(write_still=True)
        durations[str(f)] = round(time.perf_counter()-start,2)
        print("A03 pose",f,durations[str(f)],flush=True)
    data={"camera":sc.camera.name,"face":json.loads(sc["A03_face_TL_TR_BR_BL_stage_px"]),
          "frame_seconds":durations,"poses":FRAMES}
    (renderdir/"review.json").write_text(json.dumps(data,indent=2)+"\n")


def panel(sc):
    # Match the page capture's 420 x 315 stage-pixel crop. Supersample this region
    # alone so the wire bail, cord and grille remain legible in the comparison.
    r = sc.render
    sc.frame_set(LAST)
    r.resolution_x, r.resolution_y = 2880, 1620
    r.use_border = r.use_crop_to_border = True
    r.border_min_x, r.border_max_x = 738/1920, 1158/1920
    r.border_min_y, r.border_max_y = 1-495/1080, 1-180/1080
    r.filepath = str(opts.render_dir.resolve() / "panel.png")
    start = time.perf_counter()
    bpy.ops.render.render(write_still=True)
    print("A03 comparison crop seconds", round(time.perf_counter()-start, 2), flush=True)


if opts.proof_only or opts.panel_only:
    bpy.ops.wm.open_mainfile(filepath=str(dest))
    scene = bpy.context.scene
    configure(scene)
else:
    scene = build()
if opts.render_dir:
    if not opts.panel_only:
        proof(scene)
    panel(scene)
