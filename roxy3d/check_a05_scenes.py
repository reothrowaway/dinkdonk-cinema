"""CPU-only inspection of route, rain, and renderer construction. No render call."""
import json
import sys
from pathlib import Path

import bpy
import numpy as np

sys.dont_write_bytecode = True
root, scene_name = sys.argv[sys.argv.index('--') + 1:]
root = Path(root)
fly = scene_name != 'film'
p = root / ('fly/v11' if fly else 'aud111')
sys.path.insert(0, str(p))
import render67

render67.gpu = lambda scene: ['CPU inspection only']
render67.Renderer.probe = lambda self: None
render67.signature = lambda *args: 'cpu-scene-inspection'
part = scene_name if fly else 'A'
r = render67.Renderer(part, root / 'qa-night/videos-29nov', mode='draft')
doc = json.loads((p / 'camera_path.json').read_bytes())
tests = {'A': [1, 87, 88, 187, 517, 1099, 1100], 'B': [1, 79, 160, 470, 500],
         'film': [1, 241, 242, 542, 543, 873]}[scene_name]
report = {'scene': scene_name, 'light_link_sets': r.combinations, 'camera_checks': []}
for f in tests:
    r.camera(f)
    if fly:
        r.phase(f)
    row = (doc['parts'][0 if part == 'A' else 1]['frames'][f-1] if fly
           else next(row for shot in doc['parts'] for row in shot['frames'] if row['global_frame'] == f))
    matrix_error = float(np.max(np.abs(np.array(r.cam.matrix_world) - np.array(row['matrix_world']))))
    assert matrix_error < .003 and r.cam.data.type == row['camera_type'], (f, matrix_error)
    report['camera_checks'].append([f, matrix_error])
    if scene_name == 'A':
        r.state('depth')
        assert r.sc.objects['P8 enclosing indigo cloud sky'].visible_camera == (f > 87)
        r.state('color')
if scene_name == 'A':
    assert r.sc.objects.get('B104 fountain Rockery')
    assert len(r.chase) > 0
    groups = ['66o rain', '67 continuous micro impacts']
    for name in groups:
        assert 'F97 dry under the marquee canopy' in bpy.data.node_groups[name].nodes
    rain = next(o for o in r.sc.objects if o.name.startswith('66o GN falling rain'))
    positions = []
    for f in [1, 2, 9]:
        r.camera(f)
        obj = rain.evaluated_get(bpy.context.evaluated_depsgraph_get())
        mesh = obj.to_mesh()
        coords = np.empty(len(mesh.vertices)*3, np.float32)
        mesh.vertices.foreach_get('co', coords)
        positions.append(coords.reshape(-1, 3).copy())
        obj.to_mesh_clear()
    assert positions[0].shape == positions[1].shape and len(positions[0]) > 0
    report['rain_vertices'] = len(positions[0])
    report['rain_displacement'] = [float(np.max(np.abs(positions[0] - q))) for q in positions[1:]]
    assert min(report['rain_displacement']) > .001
    for name in ('M80 street cream letterboard', 'B104 fountain Rockery'):
        assert not r.sc.objects[name].hide_render and r.sc.objects[name].visible_camera
path = root / 'qa-night/videos-29nov' / f'preflight-{scene_name}.json'
path.write_text(json.dumps(report, indent=2))
print(json.dumps(report), flush=True)
