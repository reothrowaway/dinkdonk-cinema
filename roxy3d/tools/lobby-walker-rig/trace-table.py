"""Write the selected callback gap and overlapped CEF work for every diagnostic window."""
import json
import sys
from pathlib import Path

root = Path(sys.argv[1])
traces = json.loads((root/'hitch-summary.json').read_text())
table = ['| Trace | Window | Walkers | Drawing layers at start | CEF callbacks | Longest gap (ms) | Lobby raster tasks in gap | Lobby image-cache decodes in gap |',
         '|---|---|---:|---:|---:|---:|---:|---:|']
for key, value in traces.items():
    name, window = key.split('/')
    worst = value['worst'][0]
    decoded = sum(work['count'] for role, work in worst['imageWork'].items()
                  if role.startswith('lobby/') and role.endswith('::DecodeImage'))
    table.append(f"| {name.removeprefix('hitch-')} | {window} | {value['walkers']} | {value['initialContentLayers']} | "
                 f"{value['frames']} | {worst['gapMs']:.1f} | {worst['events'].get('RasterTask',0)} | {decoded} |")
(root/'trace-table.md').write_text('\n'.join(table)+'\n',encoding='utf-8')
