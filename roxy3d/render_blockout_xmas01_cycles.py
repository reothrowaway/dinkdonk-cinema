"""Job 25's EGL-free fallback. Open a saved blockout with background Blender.

blender -b <blockout.blend> --python-exit-code 1 --python <this script> -- <output.png>
The render uses the Workbench object colors and leaves the editable file on disk intact.
"""
import sys

import bpy


def render(path):
    scene = bpy.context.scene
    if not scene.get('christmas_label_anchors_1x'):
        raise ValueError('Expected the editable Christmas blockout')
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 6
    scene.cycles.use_denoising = True
    devices = bpy.context.preferences.addons['cycles'].preferences
    devices.compute_device_type = 'OPTIX'
    devices.refresh_devices()
    for device in devices.devices:
        device.use = device.type == 'OPTIX'
    scene.cycles.device = 'GPU' if any(device.use for device in devices.devices) else 'CPU'

    material = bpy.data.materials.new('Christmas blockout flat object colors')
    material.use_nodes = True
    nodes = material.node_tree.nodes
    nodes.clear()
    link = material.node_tree.links.new
    obj = nodes.new('ShaderNodeObjectInfo')
    occlusion = nodes.new('ShaderNodeAmbientOcclusion')
    occlusion.inputs['Distance'].default_value = .45
    link(obj.outputs['Color'], occlusion.inputs['Color'])
    color = nodes.new('ShaderNodeEmission')
    link(occlusion.outputs['Color'], color.inputs['Color'])
    opacity = nodes.new('ShaderNodeMixShader')
    link(obj.outputs['Alpha'], opacity.inputs[0])
    link(nodes.new('ShaderNodeBsdfTransparent').outputs[0], opacity.inputs[1])
    link(color.outputs[0], opacity.inputs[2])
    link(opacity.outputs[0], nodes.new('ShaderNodeOutputMaterial').inputs['Surface'])
    for layer in scene.view_layers:
        layer.material_override = material
    for ob in scene.objects:
        if not ob.hide_render:
            ob.visible_camera = True
    scene.world.use_nodes = True
    world = scene.world.node_tree
    world.nodes.clear()
    background = world.nodes.new('ShaderNodeBackground')
    background.inputs[0].default_value = (.022,.031,.042,1)
    world.links.new(background.outputs[0], world.nodes.new('ShaderNodeOutputWorld').inputs['Surface'])
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    output, = sys.argv[sys.argv.index('--')+1:]
    render(output)
