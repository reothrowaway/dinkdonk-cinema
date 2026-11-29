"""Relight the saved A02 draft 01. Run Blender -b -P this_file -- --render."""
import math
import sys
import time
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True
from build_cinema_moody01 import OUT, center, lamp, luminous, set_slot, surface


def receivers(name, objects):
    collection = bpy.data.collections.new(name)
    for obj in objects:
        collection.objects.link(obj)
    return collection


def dye(mat, rgb):
    ramp = next(n for n in mat.node_tree.nodes if n.label == 'A02 dyed weave')
    for stop, gain in zip(ramp.color_ramp.elements, (.77, 1.30)):
        stop.color = (*[value * gain for value in rgb], 1)


def aim(obj, point):
    obj.rotation_euler = (Vector(point) - obj.location).to_track_quat('-Z', 'Y').to_euler()


def wall_finishes(scene):
    mats = bpy.data.materials
    panel = mats["D8 woven dado"].copy()
    panel.name = "A02 oxblood wainscot"
    dye(panel, (.094, .007, .039))
    luminous(panel, (1, .075, .19), .014)
    # Both source walls are full-height meshes. Blend the finish back into
    # the original dado above the panel, behind the screen and on cut edges.
    tree = panel.node_tree
    geo = tree.nodes.new('ShaderNodeNewGeometry')
    coord = tree.nodes.new('ShaderNodeSeparateXYZ')
    tree.links.new(geo.outputs['Position'], coord.inputs[0])

    def test(channel, operation, value):
        node = tree.nodes.new('ShaderNodeMath')
        node.operation = operation
        tree.links.new(coord.outputs[channel], node.inputs[0])
        node.inputs[1].default_value = value
        return node.outputs[0]

    def combine(a, operation, b):
        node = tree.nodes.new('ShaderNodeMath')
        node.operation = operation
        tree.links.new(a, node.inputs[0])
        tree.links.new(b, node.inputs[1])
        return node.outputs[0]

    side = combine(test('X', 'LESS_THAN', .08), 'MULTIPLY', test('Z', 'LESS_THAN', 4.00))
    flank = combine(test('X', 'GREATER_THAN', 15.9), 'MULTIPLY', test('Z', 'LESS_THAN', 1.25))
    finish = combine(side, 'MAXIMUM', flank)
    p = surface(panel)
    old_mat = surface(mats["D8 woven dado"])
    oxblood = p.inputs['Base Color'].links[0].from_node
    original_ramp = tree.nodes.new('ShaderNodeValToRGB')
    tree.links.new(oxblood.inputs[0].links[0].from_socket, original_ramp.inputs[0])
    for a, b in zip(original_ramp.color_ramp.elements,
                    old_mat.inputs['Base Color'].links[0].from_node.color_ramp.elements):
        a.position, a.color = b.position, b.color
    mix = tree.nodes.new('ShaderNodeMixRGB')
    tree.links.new(finish, mix.inputs[0])
    tree.links.new(original_ramp.outputs[0], mix.inputs[1])
    tree.links.new(oxblood.outputs[0], mix.inputs[2])
    tree.links.new(mix.outputs[0], p.inputs['Base Color'])
    bounce = tree.nodes.new('ShaderNodeMath')
    bounce.operation = 'MULTIPLY'
    tree.links.new(finish, bounce.inputs[0])
    bounce.inputs[1].default_value = p.inputs['Emission Strength'].default_value
    tree.links.new(bounce.outputs[0], p.inputs['Emission Strength'])
    # The same source dado also covers risers, chairs and cut faces.
    for obj in scene.objects:
        if obj.name.startswith(("D10 emergency wall shell", "D10 wall above closed",
                                "D10 wall under closed", "Screen wall exact shell")):
            set_slot(obj, panel)
    door = bpy.data.objects["D10 plain closed emergency fire door"]
    leaf = door.active_material.copy()
    leaf.name = "A02 oxblood fire door enamel"
    surface(leaf).inputs['Base Color'].default_value = (.20, .008, .045, 1)
    luminous(leaf, (1, .06, .17), .037)
    set_slot(door, leaf)
    bead = mats["D8 pink trim #7A5A5E"].copy()
    bead.name = "A02 warm rake trim"
    luminous(bead, (1, .19, .085), .28)
    for obj in scene.objects:
        if obj.name.startswith(("Stepped muted dusty pink", "Dusty pink vertical", "D10 continuous pink")):
            set_slot(obj, bead)
    wall = mats["D8 woven rib navy"]
    # A tint on the existing weave keeps the acoustic ribs legible in shadow.
    luminous(wall, (.038, .12, .47), .026)
    ribs = receivers("A02 ribbed acoustic walls", [o for o in scene.objects if o.name.startswith(
        ("Vertical acoustic fabric pleat", "D10 restored acoustic pleat", "Screen flank fabric pleat"))])
    amber = (1.0, .34, .125)
    for obj in list(scene.objects):
        if obj.name.startswith("Warm isolated sconce pool"):
            obj.data.energy, obj.data.color = 17, amber
        elif obj.name.startswith("Soft narrow pleat wash"):
            _, y, z = obj.location
            obj.location = (.60, y, z - .30)
            obj.data.energy, obj.data.color = 69, amber
            obj.data.size, obj.data.size_y = .38, .25
            obj.data.spread = math.radians(89)
            obj.light_linking.receiver_collection = ribs
            aim(obj, (.01, y, z - 1.95))
            lamp("upper wall fan " + obj.name, (.54, y, z - .05), amber,
                 32, .48, ribs.name, (.01, y, z + .80), .24)
    lamp("right acoustic panel reflected blue", (16.7, -1.1, 3.2), (.12, .33, .9),
         15, 1.1, ribs.name, (16.8, 0, 3.0), 3.8)


def carpet_and_seats():
    lights = bpy.data.objects
    lights["Broad soft carpet and fascia readability"].data.energy *= .55
    for obj in bpy.context.scene.objects:
        if obj.name.startswith("Low warm seating pool"):
            obj.data.energy *= .75
    for name in ("D8 woven navy carpet", "D8 flattened entrance carpet nap"):
        surface(bpy.data.materials[name]).inputs["Emission Strength"].default_value = .010
    for name, rgb in (("D8 deep purple upholstered rear shells", (.131, .005, .016)),
                      ("D8 woven purple", (.185, .008, .024)),
                      ("D8 woven faded purple", (.23, .014, .031))):
        mat = bpy.data.materials[name]
        dye(mat, rgb)
        surface(mat).inputs["Emission Strength"].default_value = .0046


def aisle_lights(scene):
    amber = (1, .43, .095)
    mat = bpy.data.materials["A02 amber tread insert"]
    inputs = surface(mat).inputs
    inputs['Emission Color'].default_value = (*amber, 1)
    # The present insert spans the tread. Keep just the aisle-side third luminous.
    tree = mat.node_tree
    separate = tree.nodes.new('ShaderNodeSeparateXYZ')
    tree.links.new(tree.nodes.new('ShaderNodeTexCoord').outputs['Generated'], separate.inputs[0])
    mask = tree.nodes.new('ShaderNodeMath')
    mask.operation = 'GREATER_THAN'
    tree.links.new(separate.outputs['X'], mask.inputs[0])
    mask.inputs[1].default_value = .67
    power = tree.nodes.new('ShaderNodeMath')
    power.operation = 'MULTIPLY'
    tree.links.new(mask.outputs[0], power.inputs[0])
    power.inputs[1].default_value = .36
    tree.links.new(power.outputs[0], inputs['Emission Strength'])
    luminous(bpy.data.materials["A02 shielded row marker"], amber, 4.8)
    # Each aisle-facing hinge has an armrest above it. Put a small recessed lens
    # on its existing end cap, where the seat back cannot mask the whole lamp.
    cap = bpy.data.materials["D8 armrest #151419"].copy()
    cap.name = "A02 seat arm amber lens"
    tree = cap.node_tree
    sep = tree.nodes.new('ShaderNodeSeparateXYZ')
    tree.links.new(tree.nodes.new('ShaderNodeTexCoord').outputs['Generated'], sep.inputs[0])
    # Top of arm, nearer its forward end. A 6 cm lens on a 41 cm long arm.
    width = tree.nodes.new('ShaderNodeMapRange')
    width.interpolation_type = 'SMOOTHERSTEP'
    for key, val in (('From Min', .74), ('From Max', .85), ('To Min', 0), ('To Max', 4.5)):
        width.inputs[key].default_value = val
    tree.links.new(sep.outputs['Y'], width.inputs['Value'])
    top = tree.nodes.new('ShaderNodeMath')
    top.operation = 'GREATER_THAN'
    tree.links.new(sep.outputs['Z'], top.inputs[0])
    top.inputs[1].default_value = .49
    glow = tree.nodes.new('ShaderNodeMath')
    glow.operation = 'MULTIPLY'
    tree.links.new(width.outputs[0], glow.inputs[0])
    tree.links.new(top.outputs[0], glow.inputs[1])
    surface(cap).inputs['Emission Color'].default_value = (*amber, 1)
    tree.links.new(glow.outputs[0], surface(cap).inputs['Emission Strength'])
    lights = [o for o in scene.objects if o.name.endswith(' aisle glow')]
    assert len(lights) == 25
    for light in lights:
        hinge = bpy.data.objects[light.name.removeprefix("A02 ").removesuffix(" aisle glow")]
        arms = [o for o in scene.objects if o.name.startswith(hinge.name.split(" subdued")[0] + " padded dark armrest")]
        arm = min(arms, key=lambda o: abs(center(o).x - center(hinge).x))
        set_slot(arm, cap)
        light.location.y = center(arm).y + .15
        light.location.z = center(arm).z + .02
        light.location.x += math.copysign(.05, light.location.x - center(hinge).x)
        light.data.energy, light.data.color = 3.8, amber
        light.data.shadow_soft_size = .095


def stage(scene):
    apron = bpy.data.objects['Stage carpet top']
    carpet = bpy.data.materials["D8 woven navy carpet"].copy()
    carpet.name = "A02 petrol stage carpet"
    dye(carpet, (.018, .043, .044))
    luminous(carpet, (.15, .44, .38), .004)
    set_slot(apron, carpet)
    dye(bpy.data.materials["D8 woven curtain"], (.115, .009, .030))
    stage_objects = [bpy.data.objects[name] for name in (
        'Stage carpet top', 'Stage within approved footprint', 'Stage recessed footlight lip',
        'Front and cross aisle carpet', 'Quiet low contrast broken woven carpet texture')]
    cove_receivers = receivers("A02 cove surfaces", stage_objects)
    curtains = receivers("A02 curtain folds", [o for o in scene.objects if o.name.startswith("Open deep plum pleated stage curtain")])
    for obj in list(scene.objects):
        if obj.name.startswith("A02 cove wash"):
            u = obj.location.x
            obj.location = (u, -.84, .91)
            aim(obj, (u, -.49, .44))
            obj.data.size, obj.data.size_y = 3.25, .31
            obj.data.energy, obj.data.color = 24, (.025, .82, .62)
            obj.light_linking.receiver_collection = cove_receivers
        elif obj.name.startswith("A02 curtain wash"):
            u = obj.location.x
            obj.data.energy = 12
            obj.data.size, obj.data.size_y = .95, .48
            obj.light_linking.receiver_collection = curtains
            # A long vertical emitter grazes the full drop from one side.
            lamp("soft curtain batten " + obj.name, (u + .63, -1.16, 3.53),
                 (1, .34, .39), 15, 1.1, curtains.name, (u, -.13, 3.53), 5.70)


def main():
    bpy.ops.wm.open_mainfile(filepath=str(OUT / 'roxy_cinema_moody01.blend'))
    scene = bpy.context.scene
    wall_finishes(scene)
    carpet_and_seats()
    aisle_lights(scene)
    stage(scene)
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'OPTIX'
    prefs.refresh_devices()
    for device in prefs.devices:
        device.use = device.type == 'OPTIX' and 'RTX 3050' in device.name
    assert any(device.use for device in prefs.devices)
    assert scene.cycles.device == 'GPU' and scene.cycles.samples == 384
    scene.render.filepath = '//cinema_moody_draft02.png'
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT / 'roxy_cinema_moody02.blend'), compress=True,
                                relative_remap=False)
    if '--render' in sys.argv:
        started = time.perf_counter()
        bpy.ops.render.render(write_still=True)
        print(f'A02 draft 02 render seconds {time.perf_counter() - started:.2f}', flush=True)


if __name__ == '__main__':
    main()
