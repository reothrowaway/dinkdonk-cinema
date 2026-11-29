"""Build the beam-only revision from lobby_items02.blend in background Blender.
Pass -- <scratch-directory> [--probe]. The existing art and reference panels are inputs.
"""
import argparse
import math
from pathlib import Path
import random
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_lobby_items02 import guard_disk, shot

PUPIL = Vector((.601, -2.17, 149 / (60 * math.sqrt(1.5))))
CONTACT = Vector((.176, -.457, .54))
EXIT_RADIUS = .030
END_X = .094
END_Z = .185
# Camera-visible emission per unit path length at successive stations.
PROFILE = [(0, .52), (.14, .314), (.50, .122), (.89, .0175), (1, .0145)]
PANEL = (738, 180, 1158, 495)
SMALL_CROP = (774, 249, 909, 354)


def cone_point(t, cos_angle, sin_angle):
    rx = EXIT_RADIUS + t * (END_X - EXIT_RADIUS)
    rz = EXIT_RADIUS + t * (END_Z - EXIT_RADIUS)
    return PUPIL.lerp(CONTACT, t) + Vector((rx*cos_angle, 0, rz*sin_angle))


def replace_geometry(obj, points, faces, material):
    mesh = bpy.data.meshes.new(obj.name + " 03")
    mesh.from_pydata(points, [], faces)
    mesh.update()
    mesh.materials.append(material)
    previous = obj.data
    obj.data = mesh
    if previous.users == 0:
        bpy.data.meshes.remove(previous)


def shape_beam(scene):
    beam = scene.objects["Projector | feathered shaft in room haze"]
    # Native volume. Integration through the elliptical section feathers both
    # edges; increasing the section toward the cloth gives the shaft its taper.
    sides = 64
    points = [cone_point(t, math.cos(i*math.tau/sides), math.sin(i*math.tau/sides))
              for t in (0, 1) for i in range(sides)]
    faces = [tuple(range(sides)), tuple(reversed(range(sides, 2*sides)))]
    faces.extend((i, i+sides, (i+1) % sides+sides, (i+1) % sides) for i in range(sides))
    mat = bpy.data.materials.new("A03 | optical haze to left screen edge")
    mat.use_nodes = True
    tree = mat.node_tree
    tree.nodes.clear()
    def node(kind, label, x, y):
        item = tree.nodes.new(kind)
        item.label = label
        item.location = (x, y)
        return item
    coords = node("ShaderNodeTexCoord", "Cone bounds", -760, 80)
    axes = node("ShaderNodeSeparateXYZ", "Distance from the exit pupil", -540, 80)
    tree.links.new(coords.outputs["Generated"], axes.inputs[0])
    fade = node("ShaderNodeValToRGB", "Longitudinal haze profile", -315, 80)
    tree.links.new(axes.outputs["Y"], fade.inputs["Fac"])
    ramp = fade.color_ramp
    ramp.interpolation = "LINEAR"
    for i, (position, amplitude) in enumerate(PROFILE):
        if i == 0:
            stop = ramp.elements[0]
        elif i == len(PROFILE) - 1:
            stop = ramp.elements[-1]
        else:
            stop = ramp.elements.new(position)
        stop.color = (amplitude, amplitude, amplitude, 1)
    strength = node("ShaderNodeMath", "Shaft exposure", -35, 80)
    strength.operation = "MULTIPLY"
    strength.inputs[1].default_value = 1
    tree.links.new(fade.outputs["Color"], strength.inputs[0])
    medium = node("ShaderNodeVolumePrincipled", "Fine airborne haze", 180, 80)
    medium.inputs["Density"].default_value = 0
    medium.inputs["Emission Color"].default_value = (1, .80, .57, 1)
    tree.links.new(strength.outputs[0], medium.inputs["Emission Strength"])
    output = node("ShaderNodeOutputMaterial", "Additive beam", 460, 80)
    tree.links.new(medium.outputs["Volume"], output.inputs["Volume"])
    replace_geometry(beam, points, faces, mat)
    beam.visible_diffuse = beam.visible_glossy = beam.visible_transmission = False
    beam.visible_shadow = False
    assert beam.matrix_world == Matrix.Identity(4)
    return strength.inputs[1]


def confine_dust(scene):
    dust = scene.objects["Projector | sparse illuminated dust"]
    mat = dust.data.materials[0]
    emission = next(n for n in mat.node_tree.nodes if n.type == "EMISSION")
    emission.inputs["Strength"].default_value *= .5
    rng = random.Random(2903)
    rotation = scene.camera.matrix_world.to_quaternion()
    right = rotation @ Vector((1, 0, 0))
    up = rotation @ Vector((0, 1, 0))
    points, faces = [], []
    for i in range(13):
        t = .08 + .84*(i+rng.random())/13
        angle = rng.uniform(0, math.tau)
        distance = .67*math.sqrt(rng.random())
        center = cone_point(t, distance*math.cos(angle), distance*math.sin(angle))
        radius = rng.uniform(.0028, .0068)
        first = len(points)
        for k in range(6):
            a = k*math.tau/6
            points.append(center + radius*(right*math.cos(a) + up*.78*math.sin(a)))
        faces.append(tuple(range(first, first+6)))
    replace_geometry(dust, points, faces, mat)
    dust.visible_diffuse = dust.visible_glossy = dust.visible_transmission = False
    return bpy.data.collections["A03 | Dust in the free-air shaft"]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("scratch", type=Path)
    p.add_argument("--probe", action="store_true")
    args = p.parse_args(sys.argv[sys.argv.index("--")+1:])
    folder = args.scratch.resolve()
    source = Path(bpy.data.filepath)
    if source.name != "lobby_items02.blend":
        raise ValueError("Open draft 02 as the input")
    guard_disk(folder)
    scene = bpy.context.scene
    devices = bpy.context.preferences.addons["cycles"].preferences
    devices.compute_device_type = "OPTIX"
    devices.refresh_devices()
    if not any(d.type=="OPTIX" for d in devices.devices):
        raise RuntimeError("OptiX device unavailable")
    for dev in devices.devices:
        dev.use = dev.type=="OPTIX"
    scene.cycles.device = "GPU"
    scene.frame_set(16)
    gain = shape_beam(scene)
    dust = confine_dust(scene)
    if args.probe:
        crop, scale, samples = SMALL_CROP, 1, 96
    else:
        dest = source.with_name("lobby_items03.blend")
        if dest.exists():
            raise FileExistsError(dest)
        scene.render.filepath = "//lobby-items-draft03.png"
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=str(dest), compress=True)
        shot(scene, folder, "lobby-items-draft03", 16, 2/3, samples=256)
        crop, scale, samples = PANEL, 1.5, 256
    shot(scene, folder, "shaft", 16, scale, crop, samples)
    gain.default_value = 0
    dust.hide_render = True
    shot(scene, folder, "control", 16, scale, crop, samples)
    if not args.probe:
        # An otherwise identical room-scale pair also captures pixel coverage
        # through the narrow end of the shaft at streaming resolution.
        shot(scene, folder, "room-control", 16, 2/3, SMALL_CROP, 256)
        gain.default_value = 1
        dust.hide_render = False
        shot(scene, folder, "room-shaft", 16, 2/3, SMALL_CROP, 256)


if __name__ == "__main__":
    main()
