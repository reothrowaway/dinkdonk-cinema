"""Build the three editable video scenes. Run with Blender 5.2.3 -b -P, then -- ART_ROOT A|B|shots."""
import json
import runpy
import sys
from pathlib import Path

import bpy

sys.dont_write_bytecode = True
root, job = sys.argv[sys.argv.index('--') + 1:]
root = Path(root).resolve()
v10 = root / 'fly/v10'
v11 = root / 'fly/v11'
shots = root / 'aud111'
hall = root / 'aud-moody/roxy_cinema_moody04.blend'
lobby = root / 'lobby104/bundle104/bundle/pipe/scene.blend'
log = root / 'qa-night/videos-29nov'


def save(path):
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True, copy=True)


def freeze_house(frame):
    bpy.ops.wm.open_mainfile(filepath=str(hall))
    scene = bpy.context.scene
    scene.frame_set(frame)
    # Clearing an action retains its evaluated RNA values. Check each animated
    # component again after advancing the timeline to catch a state reverting.
    owners = [*scene.objects, *bpy.data.lights, scene.world.node_tree]
    owners.extend(m.node_tree for m in bpy.data.materials if m.node_tree)
    checks = []
    for owner in owners:
        anim = owner.animation_data
        if not anim or not anim.action:
            continue
        for layer in anim.action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    if bag.slot_handle != anim.action_slot_handle:
                        continue
                    for curve in bag.fcurves:
                        value = owner.path_resolve(curve.data_path)
                        if hasattr(value, '__len__'):
                            value = value[curve.array_index]
                        checks.append((owner, curve.data_path, curve.array_index, float(value)))
        owner.animation_data_clear()
    scene.frame_set(37)
    for owner, path, index, expected in checks:
        actual = owner.path_resolve(path)
        if hasattr(actual, '__len__'):
            actual = actual[index]
        assert abs(actual - expected) < 1e-5, (owner.name, path, actual, expected)
    assert checks
    scene.timeline_markers.clear()
    scene.frame_set(1)
    return scene


def film_shots():
    scene = freeze_house(2)
    old = runpy.run_path(str(root / 'aud101/build101.py'))
    for layer in scene.view_layers:
        layer.use = layer.name == 'ViewLayer'
    old['screen'](scene)
    path = json.loads((root / 'aud101/camera_path.json').read_bytes())
    old['cameras'](scene, path)
    scene.camera = scene.objects['B101 T1 camera']
    scene.frame_start, scene.frame_end = 1, path['total_frames']
    scene.frame_set(1)
    scene.render.resolution_x, scene.render.resolution_y = 1920, 1080
    scene.render.resolution_percentage = 100
    scene.render.fps, scene.render.fps_base = 30, 1
    scene.render.film_transparent = False
    scene.render.use_motion_blur = True
    scene.render.motion_blur_shutter = 1.25
    scene.render.motion_blur_position = 'CENTER'
    scene.render.use_persistent_data = True
    scene.cycles.samples, scene.cycles.adaptive_min_samples = 64, 16
    scene.cycles.adaptive_threshold = .03
    scene.cycles.use_adaptive_sampling = scene.cycles.use_denoising = True
    scene.cycles.denoiser = 'OPTIX'
    scene['a05_house'] = 'Moody 04 DOWN (frame 2 frozen), all three Film shots'
    save(shots / 'aud111.blend')


def fly(part):
    source = lobby
    if part == 'B':
        freeze_house(1)
        source = log / 'hall-up-source.blend'
        save(source)
    transforms = evaluated_lamps(source)
    bpy.ops.wm.open_mainfile(filepath=str(v10 / f'production_{part}.blend'))
    scene = bpy.context.scene
    originals = dict(scene.objects.items())
    old_materials = dict(bpy.data.materials.items())
    with bpy.data.libraries.load(str(source)) as (src, dst):
        names, materials = list(src.objects), list(src.materials)
        dst.objects, dst.materials = names[:], materials[:]
        dst.worlds = list(src.worlds)
    imported = dict(zip(names, dst.objects))
    new_materials = dict(zip(materials, dst.materials))
    added = []
    if part == 'A':
        # Restore additive light pieces that are separated for the page.
        for name, value in json.loads((root / 'lobby104/prod_scene104.json').read_bytes())['props']['piece_emitters_off'].items():
            if name.endswith(' (W)'):
                continue
            mat = new_materials[name]
            shader = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
            shader.inputs['Emission Strength'].default_value = value
    # Remap material users by identity. Fly-only shaders (rain, outside of
    # the sky dome, etc.) keep their own graphs and motion behavior.
    room_mats = set(new_materials.values())
    for name, mat in new_materials.items():
        old = old_materials.get(name)
        if old:
            old.user_remap(mat)
            bpy.data.materials.remove(old)
            mat.name = name
    extras = bpy.data.collections.new('A05 approved room additions')
    scene.collection.children.link(extras)
    duplicates = []
    for name, other in imported.items():
        actor = originals.get(name)
        if actor is None:
            # Both masters contain off-camera build helpers. Only the room
            # additions introduced by the moody passes belong on the route.
            if name.startswith(('B104', 'A02', 'A03', 'A04')):
                extras.objects.link(other)
                added.append(name)
            continue
        if actor.type == 'LIGHT' and other.type == 'LIGHT':
            # The old route has animated door/vehicle lamps. Keep their
            # actions on the light data as well as the object itself.
            old_action = actor.data.animation_data
            if not old_action:
                actor.data = other.data
            if not actor.parent and not actor.animation_data:
                actor.matrix_world = transforms[name]
            if name.startswith(('Pass4', 'B104', 'A02', 'A03', 'A04')) or other.get('b104_piece_lamp'):
                actor.hide_render = other.hide_render and not other.get('b104_piece_lamp')
        if actor.type in ('MESH', 'CURVE', 'FONT') and len(actor.material_slots) == len(other.material_slots):
            for target, sample in zip(actor.material_slots, other.material_slots):
                # A route-only surface can be a transparent override or
                # the cut-to-black panel. Only replace room materials.
                if target.material in room_mats and sample.material:
                    target.material = sample.material
        actor.light_linking.receiver_collection = other.light_linking.receiver_collection
        actor.light_linking.blocker_collection = other.light_linking.blocker_collection
        duplicates.append((other, actor))
    # Each imported receiver collection now points at the actual animated
    # route objects, retaining Blender INCLUDE/EXCLUDE and nested sets.
    for other, actor in duplicates:
        other.user_remap(actor)
    bpy.data.batch_remove([other for other, actor in duplicates])
    if part == 'B':
        assert len(dst.worlds) == 1
        scene.world = dst.worlds[0]
    # Unlinked master-only helpers should not consume light sets.
    unused = [o for o in bpy.data.objects if o.name not in scene.objects]
    bpy.data.batch_remove(unused)
    bpy.data.orphans_purge(do_recursive=True)
    assert added and scene.camera and scene.frame_end == (1100 if part == 'A' else 500)
    scene['a05_look'] = 'Brief 104e' if part == 'A' else 'Moody 04 UP, seating'
    scene.frame_set(1)
    save(v11 / f'production_{part}.blend')
    (log / f'build-{part}.json').write_text(json.dumps({'source': str(source.name),
        'objects': len(scene.objects), 'added': added, 'frames': scene.frame_end}, indent=2))


def evaluated_lamps(source):
    # Appended objects which have no scene yet carry an unevaluated
    # matrix_world. Take transforms in the actual master at its chosen pose.
    bpy.ops.wm.open_mainfile(filepath=str(source))
    sc = bpy.context.scene
    sc.frame_set(1)
    bpy.context.view_layer.update()
    return {o.name: o.matrix_world.copy() for o in sc.objects if o.type == 'LIGHT'}


def align_lamps(part):
    master = lobby if part == 'A' else log / 'hall-up-source.blend'
    poses = evaluated_lamps(master)
    path = v11 / f'production_{part}.blend'
    bpy.ops.wm.open_mainfile(filepath=str(path))
    scene = bpy.context.scene
    scene.frame_set(1)
    changed, stationary = [], []
    for name, matrix in poses.items():
        obj = scene.objects.get(name)
        if not obj or obj.type != 'LIGHT' or obj.parent or obj.animation_data:
            continue
        stationary.append(name)
        if any(abs(x-y) > 1e-5 for a,b in zip(obj.matrix_world,matrix) for x,y in zip(a,b)):
            obj.matrix_world = matrix
            changed.append(name)
    if changed:
        save(path)
    bpy.ops.wm.open_mainfile(filepath=str(path))
    scene = bpy.context.scene
    scene.frame_set(1)
    worst = max(abs(x-y) for n in stationary for a,b in zip(scene.objects[n].matrix_world,poses[n]) for x,y in zip(a,b))
    assert worst < 1e-4, (part, worst)
    print('Verified master-to-saved lamp matrices', part, len(stationary), 'corrected', len(changed), 'error', worst)


if job == 'shots':
    film_shots()
elif job in ('A', 'B'):
    fly(job)
elif job in ('align-A','align-B'):
    align_lamps(job[-1])
else:
    raise ValueError(job)
