"""Render one native 4K plate or door pose in background Blender.

Pass -- up|down 0..5. Zero renders the closed room. Poses 1..5 use the
approved door crop and hinge positions from the draft 14 layout.
"""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector


def main(state, pose):
    frame = {'up': 1, 'down': 2}[state]
    assert 0 <= pose <= 5
    art = Path(__file__).resolve().parents[2] / 'standby' / 'roxy3d'
    qa = art / 'qa11'
    temp = art / 'qa-night' / 'moody-aud-28nov'
    bpy.ops.wm.open_mainfile(filepath=str(art / 'aud-moody/roxy_cinema_moody04.blend'))
    scene = bpy.context.scene
    scene.frame_set(frame)
    if state == 'up':
        for name in ('D09 soft warm mouth floor spill', 'D09 soft warm lower approach continuation'):
            light = scene.objects[name].data
            light.color = (.61, .77, .59)
            light.keyframe_insert(data_path='color', frame=frame)
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'OPTIX'
    prefs.refresh_devices()
    for dev in prefs.devices:
        dev.use = dev.type == 'OPTIX' and 'RTX 3050' in dev.name
    assert any(dev.use for dev in prefs.devices)
    assert scene.cycles.samples == 384 and scene.cycles.device == 'GPU'
    scene.render.resolution_x, scene.render.resolution_y = 3840, 2160
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = False
    scene.render.image_settings.color_mode = 'RGB'
    scene.render.use_border = bool(pose)
    scene.render.use_crop_to_border = bool(pose)
    if pose:
        layout = json.loads((qa / 'cinema_layout_14.json').read_bytes())
        door = layout['page_layers']['entrance_door']
        geo = door['geometry']
        leaves = [obj for obj in scene.objects if obj.get('d12_leaf')]
        assert leaves
        amount = .5 - .5 * math.cos(math.pi * pose / 5)
        for obj in leaves:
            side = int(obj['door_side'])
            hinge = Vector((geo['hinges_u'][int(side > 0)], -geo['plane_v'], 0))
            turn = Matrix.Rotation(math.radians(-geo['open_degrees'] * side) * amount, 4, 'Z')
            obj.matrix_world = Matrix.Translation(hinge) @ turn @ Matrix.Translation(-hinge) @ obj.matrix_world
        x, y, w, h = [door[k] for k in ('x', 'y', 'frame_width', 'frame_height')]
        scene.render.border_min_x, scene.render.border_max_x = x / 1920, (x+w) / 1920
        scene.render.border_min_y, scene.render.border_max_y = 1-(y+h)/1080, 1-y/1080
        output = temp / f'draft15-{state}-pose{pose}.png'
    else:
        suffix = '_dim' if state == 'down' else ''
        output = qa / f'cinema_draft_15{suffix}@2x.png'
    scene.render.filepath = str(output)
    bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    state, pose = sys.argv[sys.argv.index('--') + 1:]
    main(state, int(pose))
