"""Build the lights-down twin of Moody draft 02. Blender -b -P this_file -- --render."""
import math
import sys
import time
from pathlib import Path

import bpy
from mathutils import Vector

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_cinema_moody01 import OUT, center, lamp, surface


MAGENTA = (1.0, .042, .13)
CYAN = (.012, .82, .89)
HALL = 'Receivers - room excluding matte screen'


def remove_house_emission():
    # Draft 02 gives several non-luminous surfaces a low house-light term.
    # The wainscot's term is masked, so its strength is on a multiplier.
    for name in (
        'D8 woven navy carpet', 'D8 flattened entrance carpet nap', 'D8 woven purple',
        'D8 deep purple upholstered rear shells', 'D8 woven faded purple',
        'D8 woven rib navy', 'C88 lobby carpet inset', 'C88 darker blue plum runner',
        'A02 petrol stage carpet', 'A02 oxblood fire door enamel', 'A02 warm rake trim',
    ):
        strength = surface(bpy.data.materials[name]).inputs['Emission Strength']
        assert not strength.is_linked, name
        strength.default_value = 0
    strength = surface(bpy.data.materials['A02 oxblood wainscot']).inputs['Emission Strength']
    multiplier = strength.links[0].from_node
    assert multiplier.operation == 'MULTIPLY' and not multiplier.inputs[1].is_linked
    multiplier.inputs[1].default_value = 0


def spot(name, source, target, color, power, degrees, receivers):
    data = bpy.data.lights.new(name, 'SPOT')
    data.energy, data.color = power, color
    data.spot_size, data.spot_blend = math.radians(degrees), .82
    data.shadow_soft_size = .065
    obj = bpy.data.objects.new(name, data)
    bpy.data.collections['A02 practical spill'].objects.link(obj)
    obj.location = source
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat('-Z', 'Y').to_euler()
    obj.light_linking.receiver_collection = bpy.data.collections[receivers]


def practical_lighting(scene):
    # Draft 02 has per-row receiver lists. Include the front accessibility
    # plaques, which were fitted after the original hall list was assembled.
    seats = bpy.data.collections.new('A03 seat receivers')
    for obj in scene.objects:
        if obj.name.startswith(('Seat ', 'Row ', 'D10 rowB')):
            seats.objects.link(obj)
    # Start dark. Only the branches below relight objects in the room.
    for obj in list(scene.objects):
        if obj.type != 'LIGHT':
            continue
        data = obj.data
        name = obj.name
        if name.startswith('Warm isolated sconce pool'):
            data.energy, data.color = 47, MAGENTA
            # The two wall-bound fans catch the ribs. The open face of the
            # same sconce also grazes the banks across the room.
            x, y, z = obj.location
            lamp(name + ' outward throw', (x, y, z), MAGENTA, 75, .18,
                 HALL, (7.0, y - .6, 1.5), .85)
            lamp(name + ' seat grazing light', (x, y, z), (1, .082, .23), 175, .24,
                 seats.name, (9.0, y - .6, 1.8), .85)
        elif name.startswith('Soft narrow pleat wash'):
            data.energy, data.color = 39, MAGENTA
            data.spread = math.radians(73)
        elif name.startswith('A02 upper wall fan'):
            data.energy, data.color = 20, MAGENTA
        elif name.startswith('A02 cove wash'):
            x = obj.location.x
            obj.location = (x, -.79, .88)
            obj.rotation_euler = (Vector((x, -.59, .42)) - obj.location).to_track_quat('-Z', 'Y').to_euler()
            data.energy, data.color = 14, CYAN
            data.size, data.size_y = 2.18, .28
            data.spread = math.radians(144)
        elif name.endswith(' aisle glow'):
            data.energy, data.color = 6, (1, .44, .18)
            # Bring the spill outside the arm casting into the adjacent tread.
            hinge = bpy.data.objects[name.removeprefix('A02 ').removesuffix(' aisle glow')]
            side = math.copysign(1, obj.location.x - center(hinge).x)
            obj.location.x += .12 * side
            x, y, z = obj.location
            spot('A03 ' + hinge.name + ' tread pool', (x, y, z),
                 (x + .25 * side, y - .06, z - .48), (1, .52, .27), 19, 72, HALL)
        elif name.startswith('C88 Warm sconce'):
            data.energy = 10
        elif name.startswith('A02 poster'):
            data.energy = 6.5
        elif name == 'A02 red exit spill':
            data.energy = 19
        elif name == 'A02 green exit spill':
            data.energy = 7
        else:
            data.energy = 0

    # Each poster head has a second lobe down onto its own patch of runner.
    for i, v in enumerate((16.15, 18.25, 20.35), 1):
        spot(f'A03 poster {i} runner pool', (.70, -v, 2.21), (1.52, -v, .01),
             CYAN, 112, 62, 'CORRIDOR_GEOMETRY')
        spot(f'A03 poster {i} runner core', (.70, -v, 2.21), (1.52, -v, .01),
             CYAN, 154, 35, 'CORRIDOR_GEOMETRY')

    # The screen has a separate neutral camera shader. Represent its reflected
    # light by a finite area at the screen face, leaving that shader untouched.
    lamp('screen reflection', (9.4, -.08, 3.74), (.58, .82, 1),
         270, 8.95, HALL, (9.4, -5.3, 3.74), 5.03)
    lamp('screen reflection on seats', (9.4, -.08, 3.74), (.53, .87, 1),
         365, 8.95, seats.name, (9.4, -5.3, 3.74), 5.03)
    # Screen light reflected by the cross aisle reaches the backs of the
    # accessible row. Confine this second bounce to those seats and plaques.
    front = bpy.data.collections.new('A03 front row screen reflection')
    for obj in seats.objects:
        if obj.name.startswith(('Seat B', 'Row B ', 'D10 rowB')):
            front.objects.link(obj)
    lamp('cross-aisle screen reflection', (9.4, -4.36, .40), (.47, .72, .90),
         28, 13.8, front.name, (9.4, -3.18, .96), .60)


def main():
    bpy.ops.wm.open_mainfile(filepath=str(OUT / 'roxy_cinema_moody02.blend'))
    scene = bpy.context.scene
    remove_house_emission()
    practical_lighting(scene)
    # The exterior stays a dark display surround. The world cannot light the room.
    tree = scene.world.node_tree
    bg = next(node for node in tree.nodes if node.type == 'BACKGROUND')
    strength = bg.inputs['Strength']
    assert not strength.is_linked
    camera_only = tree.nodes.new('ShaderNodeMath')
    camera_only.operation = 'MULTIPLY'
    camera_only.inputs[1].default_value = strength.default_value * .30
    tree.links.new(tree.nodes.new('ShaderNodeLightPath').outputs['Is Camera Ray'], camera_only.inputs[0])
    tree.links.new(camera_only.outputs[0], strength)
    surface(bpy.data.materials['A02 apricot sconce opal']).inputs['Emission Strength'].default_value = 2.5

    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'OPTIX'
    prefs.refresh_devices()
    for device in prefs.devices:
        device.use = device.type == 'OPTIX' and 'RTX 3050' in device.name
    assert any(device.use for device in prefs.devices)
    assert scene.cycles.device == 'GPU' and scene.cycles.samples == 384
    assert (scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage) == (1920, 1080, 100)
    scene.render.filepath = '//cinema_moody_draft03.png'
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT / 'roxy_cinema_moody03.blend'),
                                compress=True, relative_remap=False)
    if '--render' in sys.argv:
        started = time.perf_counter()
        bpy.ops.render.render(write_still=True)
        print(f'A03 render seconds {time.perf_counter() - started:.2f}', flush=True)


if __name__ == '__main__':
    main()
