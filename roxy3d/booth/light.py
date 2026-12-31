"""The booth's light: room90.lights() places the lamps; here the render settings."""
import bpy


def build():
    try: import room90; room90.lights()
    except ImportError:                                                  # until the room is there: one cool tube over the desk
        import math; from kit import P; import kit
        for at, to, size, e, c in (((9.3, 16.2, 6.85), (9.5, 15.5, 4.8), (1.4, .2), 30, (.80, .90, 1)), ((9.4, 14.7, 5.9), (9.4, 16.6, 4.9), (2, 1.6), 9, (.5, .62, 1))):
            l = bpy.data.lights.new('tube', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = size; l.energy = e; l.color = c
            o = bpy.data.objects.new('tube', l); kit.COL.objects.link(o); o.location = P(*at); o.rotation_euler = (P(*to) - P(*at)).to_track_quat('-Z', 'Y').to_euler()
    import importlib, importlib.util
    import booth
    for n in booth.STATIONS:
        if importlib.util.find_spec('st_' + n): getattr(importlib.import_module('st_' + n), 'lights', lambda: None)()
    w = bpy.data.worlds.new('dark'); bpy.context.scene.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (.010, .011, .016, 1)


def settings(s):
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'None'; s.view_settings.exposure = 0
    s.cycles.max_bounces = 7; s.cycles.diffuse_bounces = 4; s.cycles.glossy_bounces = 4; s.cycles.sample_clamp_indirect = 6; s.cycles.caustics_reflective = False; s.cycles.caustics_refractive = False
