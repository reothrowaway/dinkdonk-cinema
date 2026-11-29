"""Revise stage A in a new file. Open lobby_items01.blend in background Blender,
then run this script with -- <scratch-directory> [--probe]. Full mode writes
lobby_items02.blend next to draft 01 and renders the review images into scratch.
"""
import argparse
import math
from pathlib import Path
import random
import shutil
import sys
import time

import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view


def graph_node(tree, kind, name, position):
    obj = tree.nodes.new(kind)
    obj.label = name
    obj.location = position
    return obj


def set_input(tree, socket, value):
    if isinstance(value, bpy.types.NodeSocket):
        tree.links.new(value, socket)
    else:
        socket.default_value = value


def maths(tree, operation, name, position, a, b):
    obj = graph_node(tree, "ShaderNodeMath", name, position)
    obj.operation = operation
    set_input(tree, obj.inputs[0], a)
    set_input(tree, obj.inputs[1], b)
    return obj.outputs[0]


def color_mix(tree, mode, name, position, factor, a, b):
    mix = graph_node(tree, "ShaderNodeMixRGB", name, position)
    mix.blend_type = mode
    for socket, value in zip(mix.inputs, (factor, a, b)):
        set_input(tree, socket, value)
    return mix.outputs[0]


def revise_face():
    cloth = bpy.data.materials["A03 | matte warm ivory vinyl"]
    tree = cloth.node_tree
    tree.animation_data_clear()
    shader = tree.nodes.get("Principled BSDF")
    shader.location = (950, 250)
    shader.inputs["Base Color"].default_value = (.23, .24, .26, 1)
    shader.inputs["Emission Strength"].default_value = 1
    tex = next(n for n in tree.nodes if n.type == "TEX_COORD")
    xyz = graph_node(tree, "ShaderNodeSeparateXYZ", "Cloth coordinates", (-990, 200))
    tree.links.new(tex.outputs["Generated"], xyz.inputs[0])
    # Smooth top-edge neon bounce in world space. As the hem travels it samples
    # the same room-space wash; its size does not stretch with the cloth.
    geo = graph_node(tree, "ShaderNodeNewGeometry", "Room position", (-1240, -230))
    height = graph_node(tree, "ShaderNodeSeparateXYZ", "Height below the case", (-990, -230))
    tree.links.new(geo.outputs["Position"], height.inputs[0])
    band = graph_node(tree, "ShaderNodeMapRange", "Magenta reflected from wall top", (-750, -230))
    band.interpolation_type = "SMOOTHERSTEP"
    band.inputs["From Min"].default_value = 1.62
    band.inputs["From Max"].default_value = 2.027
    tree.links.new(height.outputs["Z"], band.inputs["Value"])
    ambient = color_mix(tree, "ADD", "Room bounce on matte vinyl", (-440,-220), band.outputs[0],
                        (.049, .034, .055, 1), (.014, .001, .010, 1))
    # Elliptical falloff in the film plane. One material supplies the cloth in
    # every pose. Only the projected illumination switches at the final pose.
    cx = maths(tree, "SUBTRACT", "Horizontal offset", (-770,490), xyz.outputs["X"], .5)
    cz = maths(tree, "SUBTRACT", "Vertical offset", (-770,300), xyz.outputs["Z"], .5)
    xx = maths(tree, "MULTIPLY", "Horizontal falloff", (-550,490), cx, cx)
    zz = maths(tree, "MULTIPLY", "Vertical falloff", (-550,300), cz, cz)
    rr = maths(tree, "ADD", "Squared radius", (-360,390), xx, zz)
    fall = maths(tree, "MULTIPLY", "Falloff depth", (-160,390), rr, 1.63)
    hotspot = maths(tree, "SUBTRACT", "Soft projection field", (40,390), 1, fall)
    hotspot.node.use_clamp = True
    power = graph_node(tree, "ShaderNodeValue", "Projector shutter", (30, 170))
    shutter = power.outputs[0]
    for frame, value in ((1,0),(15,0),(16,1)):
        shutter.default_value = value
        shutter.keyframe_insert(data_path="default_value",frame=frame)
    amount = maths(tree,"MULTIPLY","Projected illumination",(250,360),hotspot,shutter)
    result = color_mix(tree,"ADD","Bare illuminated cloth",(510,290),amount,ambient,
                       (.100, .096, .090, 1))
    tree.links.new(result, shader.inputs["Emission Color"])
    return power


def revise_projector(sc):
    glass = bpy.data.materials["A03 | warm illuminated optics"].node_tree
    surface = glass.nodes.get("Principled BSDF")
    temp = graph_node(glass, "ShaderNodeBlackbody", "Tungsten optical exit, 3000 K", (-250,200))
    temp.inputs["Temperature"].default_value = 3000
    glass.links.new(temp.outputs[0], surface.inputs["Emission Color"])
    surface.inputs["Emission Strength"].default_value = 1.4
    surface.inputs["Base Color"].default_value = (.32,.11,.026,1)
    lens = sc.objects["Projector | optical exit pupil"]
    for v in lens.data.vertices:
        v.co.y = -2.17 + (v.co.y+2.17)*1.04
    led = sc.objects["Projector | pilot LED"]
    center = Vector((.17,-2.425,149/(60*math.sqrt(1.5))))
    for vert in led.data.vertices:
        vert.co = center + 1.50*(vert.co-center)
    for o in bpy.data.collections["A03 | Projector on - additive pass"].objects:
        if o.name.startswith("Projector | recessed vent slit"):
            center = sum((v.co for v in o.data.vertices),Vector()) / len(o.data.vertices)
            for v in o.data.vertices:
                v.co.x = center.x + 1.45*(v.co.x-center.x)
                v.co.z = center.z + 1.15*(v.co.z-center.z)
    vol = bpy.data.materials["A03 | dust in projected light"].node_tree
    medium = next(n for n in vol.nodes if n.type=="PRINCIPLED_VOLUME")
    # Spread the haze toward the aperture edges so the shaft remains visible
    # across the dark wall. Keep the poster visible through its central region.
    feather = next(n for n in vol.nodes if n.label == "Soft penumbra")
    feather.color_ramp.elements[0].position = .72
    socket = medium.inputs["Emission Strength"]
    feed = socket.links[0].from_socket
    # The short bright region nearest the exit pupil establishes the beam's
    # direction at stream size. The long path over the poster stays translucent.
    axial = next(n for n in vol.nodes if n.label == "Axial fraction").outputs[0]
    distance = maths(vol,"MULTIPLY","Near-lens length",(200,730),axial,21)
    near = maths(vol,"SUBTRACT","Light at lens",(400,730),1,distance)
    near.node.use_clamp = True
    core = maths(vol,"MULTIPLY","Near-lens concentration",(585,730),near,near)
    boost = maths(vol,"MULTIPLY","Warm exit haze",(780,730),core,2.6)
    level = maths(vol,"ADD","Ambient dust scatter",(980,720),boost,.146)
    shaped = maths(vol,"MULTIPLY","Lens and poster exposure",(1160,620),feed,level)
    medium.inputs["Emission Color"].default_value = (1,.84,.64,1)
    gain = maths(vol,"MULTIPLY","Projector haze gain",(1350,590),shaped,1)
    vol.links.new(gain,socket)
    return gain.node


def slat_highlight(sc):
    # A fine continuous enamel edge follows the existing slat and its keyframes.
    slat = sc.objects["Slat | pocket and rolled weight"]
    line = slat.copy()
    line.data = slat.data.copy()
    line.name = "Slat | worn upper enamel edge"
    slat.users_collection[0].objects.link(line)
    line.data.bevel_depth = .0045
    line.location.y -= .014
    line.location.z += .018
    mat = bpy.data.materials.new("A03 | satin edge on graphite enamel")
    mat.use_nodes = True
    p = mat.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (.14,.13,.15,1)
    p.inputs["Metallic"].default_value = .43
    p.inputs["Roughness"].default_value = .34
    p.inputs["Emission Color"].default_value = (.036,.029,.041,1)
    p.inputs["Emission Strength"].default_value = 1
    line.data.materials[0] = mat


def lit_dust(sc):
    """A few illuminated dust grains give the free-air path a readable direction."""
    dust = bpy.data.collections.new("A03 | Dust in the free-air shaft")
    bpy.data.collections["A03 | Projector on - additive pass"].children.link(dust)
    eye = Vector((.601,-2.17,149/(60*math.sqrt(1.5))))
    rng = random.Random(2903)
    right, up = [sc.camera.matrix_world.to_quaternion() @ Vector(axis)
                 for axis in ((1,0,0),(0,1,0))]
    vertices, faces = [], []
    while len(faces)<26:
        frac = rng.uniform(.07,.65)
        endpoint = Vector((rng.uniform(.21,2.75),-.457,rng.uniform(.40,1.94)))
        center = eye.lerp(endpoint,frac)
        stage_x = 1920*world_to_camera_view(sc,sc.camera,center).x
        if not 811 < stage_x < 874:
            continue
        radius = rng.uniform(.0028,.0068)
        start = len(vertices)
        for k in range(6):
            a = k*math.tau/6
            vertices.append(center + radius*(math.cos(a)*right + .78*math.sin(a)*up))
        faces.append(tuple(range(start,start+6)))
    data = bpy.data.meshes.new("Suspended dust in projected light")
    data.from_pydata(vertices,[],faces)
    data.update()
    obj = bpy.data.objects.new("Projector | sparse illuminated dust",data)
    dust.objects.link(obj)
    obj.visible_shadow = False
    mat = bpy.data.materials.new("A03 | fine dust scattering")
    mat.use_nodes = True
    tree = mat.node_tree
    em = tree.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1,.80,.58,1)
    em.inputs["Strength"].default_value = .36
    tree.links.new(em.outputs[0],tree.nodes.get("Material Output").inputs["Surface"])
    data.materials.append(mat)
    for f, hidden in ((1,True),(15,True),(16,False)):
        obj.hide_render=hidden
        obj.keyframe_insert(data_path="hide_render",frame=f)
    return dust


def guard_disk(path):
    if shutil.disk_usage(path).free < 2*1024**3:
        raise RuntimeError("disk under 2 GB")


def shot(sc, folder, name, frame, scale, bounds=None, samples=64):
    guard_disk(folder)
    sc.frame_set(frame)
    r = sc.render
    r.resolution_x, r.resolution_y = round(1920*scale),round(1080*scale)
    r.resolution_percentage = 100
    r.use_border = r.use_crop_to_border = bounds is not None
    if bounds:
        x0,y0,x1,y1 = bounds
        r.border_min_x,r.border_max_x = x0/1920,x1/1920
        r.border_min_y,r.border_max_y = 1-y1/1080,1-y0/1080
    sc.cycles.samples = samples
    sc.cycles.adaptive_min_samples = min(64,samples//4)
    r.filepath = str(folder / (name+".png"))
    started = time.perf_counter()
    bpy.ops.render.render(write_still=True)
    print(name,round(time.perf_counter()-started,2),"seconds",flush=True)

def mask_legacy_drips(sc):
    # Only the camera rays crossing deployed cloth skip the two legacy water
    # batches. Outside that silhouette their materials and weather stay intact.
    # For the fixed orthographic camera x+y is constant along a viewing ray,
    # as is z + sqrt(2/3)*y. Test those at the screen's y = -.455 plane.
    slat = sc.objects["Screen | moving slat and pull"]
    lower = []
    for f in range(1,17):
        sc.frame_set(f)
        lower.append(slat.location.z-.046)
    y_plane = -.455
    slope = math.sqrt(2/3)
    for name in ("D5 physical surface beads", "D5 hem edge drips and glass runnels"):
        obj = sc.objects[name]
        for slot in obj.material_slots:
            mat = slot.material.copy()
            mat.name = "A03 | screen mask | "+mat.name
            slot.material = mat
            tree = mat.node_tree
            output = next(n for n in tree.nodes if n.type=="OUTPUT_MATERIAL" and n.is_active_output)
            source = output.inputs["Surface"].links[0].from_socket
            geo = graph_node(tree,"ShaderNodeNewGeometry","World position",(-900,-550))
            def projected(label, direction, pos):
                dot = graph_node(tree,"ShaderNodeVectorMath",label,pos)
                dot.operation="DOT_PRODUCT"
                tree.links.new(geo.outputs["Position"],dot.inputs[0])
                dot.inputs[1].default_value=direction
                return dot.outputs["Value"]
            x = projected("Screen axis",(1,1,0),(-660,-490))
            z = projected("Screen height",(0,slope,1),(-660,-700))
            left = maths(tree,"GREATER_THAN","Left",(-440,-400),x,.115+y_plane)
            right = maths(tree,"LESS_THAN","Right",(-440,-520),x,3.965+y_plane)
            top = maths(tree,"LESS_THAN","Slot",(-440,-640),z,2.036+slope*y_plane)
            bottom = maths(tree,"GREATER_THAN","Moving hem",(-440,-760),z,0)
            for f, level in enumerate(lower,1):
                threshold=bottom.node.inputs[1]
                threshold.default_value=level+slope*y_plane
                threshold.keyframe_insert(data_path="default_value",frame=f)
            w = maths(tree,"MULTIPLY","Horizontal span",(-205,-475),left,right)
            h = maths(tree,"MULTIPLY","Paid-out length",(-205,-690),top,bottom)
            area = maths(tree,"MULTIPLY","Deployed silhouette",(0,-550),w,h)
            ray = graph_node(tree,"ShaderNodeLightPath","Camera only",(0,-800))
            visible = maths(tree,"MULTIPLY","Skip camera-facing droplets",(200,-550),area,ray.outputs["Is Camera Ray"])
            transparent = graph_node(tree,"ShaderNodeBsdfTransparent","Clear cloth area",(430,-700))
            mix = graph_node(tree,"ShaderNodeMixShader","Keep all other rain",(670,-460))
            for socket, value in zip(mix.inputs,(visible,source,transparent.outputs[0])):
                tree.links.new(value,socket)
            tree.links.new(mix.outputs[0], output.inputs["Surface"])
    sc.frame_set(16)


def unlit_export(sc, folder, shutter):
    shutter.outputs[0].id_data.animation_data_clear()
    shutter.outputs[0].default_value = 0
    bpy.data.collections["A03 | Projector on - additive pass"].hide_render=True
    keep=set(bpy.data.collections["A03 | Screen and hardware"].all_objects)
    for obj in sc.objects:
        if obj not in keep and obj.type not in {"CAMERA","LIGHT"}:
            obj.visible_camera=False
    bpy.data.collections["104d weather | frame 0"].hide_render=True
    sc.render.film_transparent=True
    sc.render.image_settings.color_mode="RGBA"
    sc.render.use_compositing=False
    shot(sc,folder,"pollscreen-unlit16-02",16,1,(870,200,1122,488),256)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("scratch",type=Path)
    parser.add_argument("--probe",action="store_true")
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    folder=args.scratch.resolve()
    guard_disk(folder)
    source=Path(bpy.data.filepath)
    if source.name!="lobby_items01.blend":
        raise ValueError("Open lobby_items01.blend read-only as the input.")
    sc=bpy.context.scene
    devices=bpy.context.preferences.addons["cycles"].preferences
    devices.compute_device_type="OPTIX"
    devices.refresh_devices()
    if not any(d.type=="OPTIX" for d in devices.devices):
        raise RuntimeError("OptiX device unavailable")
    for dev in devices.devices:
        dev.use=dev.type=="OPTIX"
    sc.cycles.device="GPU"
    shutter=revise_face()
    gain=revise_projector(sc)
    dust=lit_dust(sc)
    slat_highlight(sc)
    mask_legacy_drips(sc)
    bounds=(738,180,1158,495)
    if args.probe:
        shot(sc,folder,"probe",16,1,bounds)
        gain_value=gain.inputs[1].default_value
        gain.inputs[1].default_value=0
        dust.hide_render=True
        shot(sc,folder,"no-shaft",16,1,bounds)
        gain.inputs[1].default_value=gain_value
        dust.hide_render=False
        shot(sc,folder,"probe13",13,1,bounds)
        return
    dest=source.with_name("lobby_items02.blend")
    if dest.exists():
        raise FileExistsError(dest)
    sc.render.filepath="//lobby-items-draft02.png"
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
    shot(sc,folder,"lobby-items-draft02",16,2/3,samples=256)
    shot(sc,folder,"panel",16,1.5,bounds,256)
    gain.inputs[1].default_value=0
    dust.hide_render=True
    shot(sc,folder,"panel-no-shaft",16,1.5,bounds,256)
    for f in (1,4,6,9,11,13):
        shot(sc,folder,f"pose-{f:02}",f,2/3,(855,192,1134,492))
    unlit_export(sc,folder,shutter)


if __name__=="__main__":
    main()
