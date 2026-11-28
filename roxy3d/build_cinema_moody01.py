"""Build A02 from the approved lit corridor scene. Run with Blender -b -P this_file.

Pass -- --render for one full-quality still. The art checkout is a sibling named
standby. All mesh surfaces and the camera come from the input scene.
"""
import json
import math
import sys
import time
from pathlib import Path

import bpy
from mathutils import Vector


ART = Path(__file__).resolve().parents[2] / "standby" / "roxy3d"
OUT = ART / "aud-moody"
ZPP = 73.48469228349535
AMBER = (1.0, 0.38, 0.085)
ROSE = (1.0, 0.29, 0.145)
TEAL = (0.025, 0.61, 0.50)


def surface(mat):
    return next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')


def fabric(name, rgb, floor=0):
    """Keep the surface weave, wear and bump while setting its dye and low bounce."""
    mat = bpy.data.materials[name]
    p = surface(mat)
    tree = mat.node_tree
    old_base = p.inputs["Base Color"]
    if old_base.is_linked:
        # The original light/dark variation also carries the old hue. Remap
        # its luminance through a two-stop dye ramp instead of multiplying it.
        source = old_base.links[0].from_socket
        ramp = tree.nodes.new("ShaderNodeValToRGB")
        ramp.label = "A02 dyed weave"
        for elem, level, scale in zip(ramp.color_ramp.elements, (0, 0.22), (0.77, 1.30)):
            elem.position = level
            elem.color = (*[x * scale for x in rgb], 1)
        tree.links.new(source, ramp.inputs[0])
        tree.links.new(ramp.outputs[0], old_base)
    else:
        old_base.default_value = (*rgb, 1)
    if floor:
        p.inputs["Emission Color"].default_value = (0.88, 0.70, 0.82, 1)
        p.inputs["Emission Strength"].default_value = floor


def luminous(mat, rgb, strength):
    p = surface(mat)
    p.inputs['Emission Color'].default_value = (*rgb, 1)
    p.inputs['Emission Strength'].default_value = strength


def lamp(name, position, color, watts, size, receivers, target=None, length=None):
    data = bpy.data.lights.new("A02 " + name, "AREA" if target else "POINT")
    obj = bpy.data.objects.new(data.name, data)
    bpy.data.collections["A02 practical spill"].objects.link(obj)
    obj.location = position
    data.energy = watts
    data.color = color
    if target:
        data.shape = 'RECTANGLE'
        data.size = size
        data.size_y = length or size
        obj.rotation_euler = (Vector(target) - obj.location).to_track_quat('-Z', 'Y').to_euler()
    else:
        data.shadow_soft_size = size
    obj.light_linking.receiver_collection = bpy.data.collections[receivers]
    return obj


def emission_copy(base, name, color, strength):
    mat = bpy.data.materials[base].copy()
    mat.name = "A02 " + name
    luminous(mat, color, strength)
    return mat


def center(obj):
    return sum((obj.matrix_world @ Vector(v) for v in obj.bound_box), Vector()) / 8


def set_slot(obj, material):
    # An object slot can change independently of any linked mesh.
    slot = obj.material_slots[0]
    slot.link = 'OBJECT'
    slot.material = material


def stage_cove():
    # An illuminated insert across the front 32 mm of the existing carpet top.
    obj = bpy.data.objects["Stage carpet top"]
    mat = obj.active_material.copy()
    mat.name = "A02 stage carpet with recessed teal cove"
    set_slot(obj, mat)
    tree = mat.node_tree
    separate = tree.nodes.new('ShaderNodeSeparateXYZ')
    geo = tree.nodes.new('ShaderNodeNewGeometry')
    tree.links.new(geo.outputs['Position'], separate.inputs[0])
    edge = tree.nodes.new('ShaderNodeMath')
    edge.operation = 'LESS_THAN'
    tree.links.new(separate.outputs['Y'], edge.inputs[0])
    edge.inputs[1].default_value = -0.538
    emit = surface(mat)
    emit.inputs['Emission Color'].default_value = (*TEAL, 1)
    tree.links.new(edge.outputs[0], emit.inputs['Emission Strength'])


def change_lights(scene):
    hall = "Receivers - room excluding matte screen"
    corridor = "CORRIDOR_GEOMETRY"
    coll = bpy.data.collections.new("A02 practical spill")
    scene.collection.children.link(coll)
    for o in list(scene.objects):
        if o.type != 'LIGHT':
            continue
        d = o.data
        if o.name.startswith("Warm isolated sconce pool"):
            d.energy, d.color = 34, ROSE
        elif o.name.startswith("Soft narrow pleat wash"):
            d.energy, d.color = 48, ROSE
            x, y, z = o.location
            o.rotation_euler = (Vector((0.01, y, z - 1.3)) - o.location).to_track_quat('-Z', 'Y').to_euler()
        elif o.name.startswith("Low warm seating pool"):
            d.energy *= 0.76
            d.color = (1.0, 0.53, 0.40)
        elif o.name.startswith("Broad row "):
            d.energy *= 0.82
            d.color = (1.0, 0.64, 0.66)
        elif o.name.startswith("Broad soft carpet"):
            d.energy *= 0.51
            d.color = (0.90, 0.54, 0.57)
        elif o.name.startswith("Subtle cool velvet"):
            d.energy, d.color = 76, (1.0, 0.37, 0.42)
        elif o.name.startswith("C88 Warm sconce"):
            d.energy, d.color = 9, (1.0, 0.55, 0.26)
        elif o.name.startswith("C88 Low corridor"):
            d.energy, d.color = 132, (0.29, 0.71, 0.67)
        elif o.name.startswith("C88 Lower wall"):
            d.energy, d.color = 100, (0.25, 0.62, 0.57)
    for i, v in enumerate((16.15, 18.25, 20.35), 1):
        lamp(f"poster {i} picture light", (.70, -v, 2.21), (1, .70, .43), 7, .36,
             corridor, (.37, -v, 1.52), .07)
    for i, u in enumerate((4.25, 6.85, 9.45, 12.05, 14.65), 1):
        lamp(f"cove wash {i}", (u, -.69, .71), TEAL, 4, 2.55, hall, (u, -.19, .63), .08)
    for i, u in enumerate((3.78, 15.08), 1):
        lamp(f"curtain wash {i}", (u, -.64, .79), (.95, .15, .12), 24, .73,
             hall, (u, -.16, 3.4), .16)
    lamp("red exit spill", (.29, -1.65, 2.43), (1, .045, .014), 2.6, .24, hall)
    lamp("green exit spill", (3.08, -8.69, 2.02), (.14, 1, .26), 1.3, .18, hall)


def relight_surfaces(scene, layout):
    for name, color, bounce in (
        ("D8 woven purple", (.25, .013, .029), .006),
        ("D8 deep purple upholstered rear shells", (.22, .012, .026), .006),
        ("D8 woven faded purple", (.31, .026, .041), .006),
        ("D8 woven curtain", (.19, .012, .023), 0),
        ("D8 woven navy carpet", (.036, .018, .029), .012),
        ("D8 flattened entrance carpet nap", (.04, .022, .031), .012),
        ("D8 woven dado", (.055, .018, .028), 0),
        ("C88 lobby wall plum", (.033, .087, .084), 0),
        ("C88 lobby dark plum", (.014, .037, .036), 0),
        ("C88 darker blue plum runner", (.020, .052, .049), .012),
        ("C88 lobby carpet inset", (.023, .060, .056), .012),
    ):
        fabric(name, color, bounce)
    amber = emission_copy("D8 coping #51434C", "amber tread insert", AMBER, 1.2)
    marker = emission_copy("D8 champagne #655D5C", "shielded row marker", AMBER, 2.0)
    opal = emission_copy("D8 ivory core #F4DDB0", "apricot sconce opal", (1, .51, .25), 3.8)
    for obj in scene.objects:
        if obj.name.startswith("Dark dusty tread nosing"):
            set_slot(obj, amber)
        elif obj.name.startswith("Dim soft ivory sconce core"):
            set_slot(obj, opal)
    luminous(bpy.data.materials["C88 dim warm opal"], (1, .60, .31), 1.5)
    hinges = [o for o in scene.objects if "subdued hinge" in o.name]
    for row in layout['rows'][1:]:
        blocks = row['seat_u_by_block']
        # Outer-facing metal end caps on the seats immediately beside an aisle.
        ends = [(blocks['main'][0], -.23), (blocks['main'][-1], .23)]
        if blocks['left']:
            ends.append((blocks['left'][-1], .23))
        if blocks['right']:
            ends.append((blocks['right'][0], -.23))
        for u, offset in ends:
            near = Vector((u + offset, -row['v'] - .08, row['floor_zpx_world'] / ZPP + .367))
            cap = min(hinges, key=lambda o: (center(o) - near).length)
            assert (center(cap) - near).length < .07, cap.name
            set_slot(cap, marker)
            origin = center(cap)
            origin.x += math.copysign(.07, offset)
            lamp(cap.name + " aisle glow", origin, AMBER, .65, .055,
                 "Receivers - room excluding matte screen")
    stage_cove()
    # Only camera rays see flat neutral stock. Keep the physical diffuse surface
    # for all bounce rays, so the blank plate doesn't act as a room light.
    mat = bpy.data.materials["D8 matte unlit neutral screen ZERO emission"]
    tree = mat.node_tree
    output = next(n for n in tree.nodes if n.type == 'OUTPUT_MATERIAL')
    mix = tree.nodes.new('ShaderNodeMixShader')
    tree.links.new(tree.nodes.new('ShaderNodeLightPath').outputs['Is Camera Ray'], mix.inputs[0])
    tree.links.new(surface(mat).outputs[0], mix.inputs[1])
    neutral = tree.nodes.new('ShaderNodeEmission')
    neutral.inputs[0].default_value = (.063, .063, .063, 1)
    tree.links.new(neutral.outputs[0], mix.inputs[2])
    tree.links.new(mix.outputs[0], output.inputs['Surface'])


def main():
    bpy.ops.wm.open_mainfile(filepath=str(ART / "qa11/corridor/corridor_draft.blend"))
    scene = bpy.context.scene
    layout = json.loads((ART / "qa11/cinema_layout_14.json").read_text(encoding="utf-8"))
    assert sum(len(b) for row in layout['rows'] for b in row['seat_u_by_block'].values()) == 135
    scene.view_layers.remove(scene.view_layers["CORRIDOR_LAYER"])
    scene.view_layers[0].use = True
    scene.render.film_transparent = False
    scene.render.use_border = False
    change_lights(scene)
    relight_surfaces(scene, layout)
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'OPTIX'
    prefs.refresh_devices()
    for d in prefs.devices:
        d.use = d.type == 'OPTIX' and 'RTX 3050' in d.name
    assert any(d.use for d in prefs.devices), "RTX 3050 OptiX device unavailable"
    scene.cycles.device = 'GPU'
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = 'OPTIX'
    assert scene.cycles.samples == 384 and scene.cycles.adaptive_min_samples == 64
    assert scene.cycles.use_adaptive_sampling and abs(scene.cycles.adaptive_threshold - .007) < .00001
    assert scene.view_settings.view_transform == 'AgX'
    scene.render.resolution_x, scene.render.resolution_y = 1920, 1080
    scene.render.resolution_percentage = 100
    scene.render.image_settings.color_mode = 'RGB'
    scene.render.filepath = "//cinema_moody_draft01.png"
    # Retire the corridor-only compositor recipe inherited from Brief 88.
    if 'brief88_composition' in scene:
        del scene['brief88_composition']
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT / "roxy_cinema_moody01.blend"),
                                compress=True, relative_remap=False)
    if '--render' in sys.argv:
        started = time.perf_counter()
        bpy.ops.render.render(write_still=True)
        print(f"A02 render seconds {time.perf_counter() - started:.2f}", flush=True)


if __name__ == '__main__':
    main()
