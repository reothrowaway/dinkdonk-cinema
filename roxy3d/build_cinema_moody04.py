"""Build one two-state auditorium from the approved 02 and 03 scenes.

Run Blender -b -P this_file to build. To render one state from the saved file,
run the same command with -- --render up or -- --render down. In Blender,
timeline frames 1 and 2 select the two labeled lighting states.
"""
import math
import sys
import time
from pathlib import Path

import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_cinema_moody01 import OUT, center, lamp, surface


MASTER = OUT / 'roxy_cinema_moody04.blend'
UP, DOWN = 1, 2
LIGHT_FIELDS = ('energy', 'color', 'size', 'size_y', 'spread', 'shadow_soft_size',
                'spot_size', 'spot_blend')


def plain(value):
    return tuple(value) if hasattr(value, '__len__') else value


def light_values(obj):
    data = {field: plain(getattr(obj.data, field)) for field in LIGHT_FIELDS
            if hasattr(obj.data, field)}
    return data, tuple(obj.location), tuple(obj.rotation_euler)


def emission_controls():
    """Find precisely the surface controls that distinguish 02 from 03."""
    controls = {}
    for name in ('A02 apricot sconce opal', 'A02 oxblood fire door enamel',
                 'A02 petrol stage carpet', 'A02 warm rake trim', 'C88 darker blue plum runner',
                 'C88 lobby carpet inset', 'D8 deep purple upholstered rear shells',
                 'D8 flattened entrance carpet nap', 'D8 woven faded purple',
                 'D8 woven navy carpet', 'D8 woven purple', 'D8 woven rib navy'):
        controls[name] = surface(bpy.data.materials[name]).inputs['Emission Strength']
    panel = surface(bpy.data.materials['A02 oxblood wainscot'])
    multiplier = panel.inputs['Emission Strength'].links[0].from_node
    assert multiplier.operation == 'MULTIPLY'
    controls['wainscot masked strength'] = multiplier.inputs[1]
    controls['bead color'] = surface(bpy.data.materials['A02 warm rake trim']).inputs['Emission Color']
    return controls


def keyed(owner, prop, up, down):
    if up != down:
        for frame, value in ((UP, up), (DOWN, down)):
            setattr(owner, prop, value)
            owner.keyframe_insert(data_path=prop, frame=frame, group="House lights")


def polish_up(scene):
    panel = scene.objects['A02 right acoustic panel reflected blue'].data
    panel.energy, panel.color = 3.6, (.82, .54, .43)
    bead = surface(bpy.data.materials['A02 warm rake trim']).inputs
    bead['Emission Color'].default_value = (1, .092, .12, 1)
    bead['Emission Strength'].default_value = .203
    # Cool the approach lights as well as reducing their power. Most of the
    # difference from draft 14 is in the landing's red channel.
    for name, power in [('D09 soft warm mouth floor spill', 69),
                        ('D09 soft warm lower approach continuation', 37)]:
        data = scene.objects[name].data
        data.energy, data.color = power, (.53, .84, .78)


def local_receivers(name, objects):
    coll = bpy.data.collections.new(name)
    for obj in objects:
        coll.objects.link(obj)
    assert len(coll.objects) > 0
    return coll.name


def polish_down(scene):
    for obj in list(scene.objects):
        if obj.type != 'LIGHT':
            continue
        data = obj.data
        if obj.name.startswith(('Warm isolated sconce pool', 'Soft narrow pleat wash',
                                'A02 upper wall fan', 'A02 Warm isolated sconce pool')):
            r, g, b = data.color
            data.color = (r, g * .91, b * .52)
        elif obj.name.startswith('A03 poster') and 'runner' in obj.name:
            core = obj.name.endswith('core')
            data.energy = 84 if core else 78
            data.spot_size = math.radians(41 if core else 67)
            data.spot_blend = .96
            data.shadow_soft_size = .15
            data.color = (.16, .79, .78)

    # Graze the cloth from screen-right. It reaches the speaker grille at
    # the edge of the beam. The screen is outside this receiver collection.
    receivers = local_receivers('A04 right curtain and speaker', [
        scene.objects['Open deep plum pleated stage curtain.001'],
        scene.objects['Speaker stack exact approved envelope.001'],
        scene.objects['Plain cloth speaker grille.001']])
    lamp('04 right curtain edge', (15.71, -1.16, 3.53), (1, .23, .21),
         8.5, 1.1, receivers, (15.08, -.13, 3.53), 5.70)

    # Existing indicators on the broad steps now cast amber on the walking
    # side of their risers. The small pools use the original approach mask.
    approach = 'D09 receivers - lower approach only'
    markers = [o for o in scene.objects if o.name.startswith('D09 approach low red-orange tread light')]
    assert len(markers) == 3
    for i, marker in enumerate(markers, 1):
        x, y, z = center(marker)
        lamp(f'04 landing marker {i}', (x, y + .09, z + .09), (.92, .65, .14),
             1.05, .10, approach)
    for name, power in [('D09 soft warm mouth floor spill', 6.0),
                        ('D09 soft warm lower approach continuation', 6.5)]:
        data = scene.objects[name].data
        data.energy, data.color = power, (.80, .90, .22)

    door = local_receivers('A04 corridor door', [
        obj for obj in scene.objects if obj.name.startswith('D12 lobby') and obj.type == 'MESH'])
    lamp('04 corridor door reflected red', (1.70, -15.78, 1.64), (1, .11, .11),
         1.15, .72, door, (1.45, -14.91, .98), 1.0)


def build():
    bpy.ops.wm.open_mainfile(filepath=str(OUT / 'roxy_cinema_moody02.blend'))
    scene = bpy.context.scene
    polish_up(scene)
    up_lights = {o.name: light_values(o) for o in scene.objects if o.type == 'LIGHT'}
    up_surfaces = {k: plain(socket.default_value) for k, socket in emission_controls().items()}
    world_strength = scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value

    bpy.ops.wm.open_mainfile(filepath=str(OUT / 'roxy_cinema_moody03.blend'))
    scene = bpy.context.scene
    polish_down(scene)
    assert not bpy.data.actions
    bpy.context.preferences.edit.keyframe_new_interpolation_type = 'CONSTANT'
    lights = [o for o in scene.objects if o.type == 'LIGHT']
    assert up_lights.keys() <= {o.name for o in lights}
    for obj in lights:
        down_data, down_pos, down_rot = light_values(obj)
        if obj.name in up_lights:
            up_data, up_pos, up_rot = up_lights[obj.name]
            for field, value in down_data.items():
                keyed(obj.data, field, up_data[field], value)
            keyed(obj, 'location', up_pos, down_pos)
            keyed(obj, 'rotation_euler', up_rot, down_rot)
        else:
            keyed(obj.data, 'energy', 0, down_data['energy'])
    for k, socket in emission_controls().items():
        keyed(socket, 'default_value', up_surfaces[k], plain(socket.default_value))

    # Up uses 02's world for all rays. Down uses 03's camera-only surround.
    tree = scene.world.node_tree
    strength = tree.nodes['Background'].inputs['Strength']
    down_world = strength.links[0].from_socket
    switch = tree.nodes.new('ShaderNodeMath')
    switch.operation = 'MULTIPLY_ADD'
    switch.label = 'House lights world'
    tree.links.new(down_world, switch.inputs[0])
    keyed(switch.inputs[1], 'default_value', 0, 1)
    keyed(switch.inputs[2], 'default_value', world_strength, 0)
    tree.links.new(switch.outputs[0], strength)

    scene.frame_start, scene.frame_end = UP, DOWN
    scene.timeline_markers.new('House lights UP', frame=UP)
    scene.timeline_markers.new('House lights DOWN', frame=DOWN)
    scene.frame_set(UP)
    scene.render.filepath = '//cinema_moody_04_'
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(MASTER), compress=True, relative_remap=False)


def render(state):
    frame = {'up': UP, 'down': DOWN}[state]
    bpy.ops.wm.open_mainfile(filepath=str(MASTER))
    scene = bpy.context.scene
    scene.frame_set(frame)
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'OPTIX'
    prefs.refresh_devices()
    for device in prefs.devices:
        device.use = device.type == 'OPTIX' and 'RTX 3050' in device.name
    assert any(d.use for d in prefs.devices)
    assert scene.cycles.device == 'GPU' and scene.cycles.samples == 384
    scene.render.filepath = f'//cinema_moody_{state}04.png'
    started = time.perf_counter()
    bpy.ops.render.render(write_still=True)
    print(f'A04 {state} render seconds {time.perf_counter() - started:.2f}', flush=True)


if __name__ == '__main__':
    if '--render' in sys.argv:
        render(sys.argv[sys.argv.index('--render') + 1])
    else:
        build()
