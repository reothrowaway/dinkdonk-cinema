import csv
import gzip
import io
import json
from pathlib import Path
import sys

root=Path(sys.argv[1])
dest=Path(sys.argv[2])
dest.mkdir(exist_ok=True,parents=True)
legs=['30','60','unlimited','real30','realunlimited']
tables=[]
out=io.StringIO(newline='')
writer=csv.writer(out)
writer.writerow(['leg','visit','arm','room','moment','role','pid','CPU % of one logical CPU','GPU 3D %','GPU decode %',
                 'GPU encode %','dedicated GPU allocation MiB','local resident GPU MiB','sample coverage ms','moment duration ms'])
for leg in legs:
    summary=json.loads((root/f'summary-{leg}.json').read_text())
    processes=json.loads((root/f'processes-{leg}.json').read_text())
    for label,windows in processes.items():
        for moment,measurements in windows.items():
            for identity,metrics in measurements.items():
                role,pid=identity.rsplit('/',1)
                arm=label.split('-')[2] if label.startswith('hitch-') else label[-1]
                writer.writerow([leg,label,arm,*moment.split('/',1),role,pid,
                    *[round(metrics[k],3) if k in metrics else '' for k in ['cpu','3d','videodecode','videoencode','MiB','residentMiB','coverageMs','windowMs']]])
    title={'30':'Quiet 30 fps','60':'Quiet synced 60 fps','unlimited':'Quiet uncapped','real30':'Recording and 4K playback at 30 fps','realunlimited':'Recording and 4K playback uncapped'}[leg]
    tables.extend(['','### '+title,'','| Moment | CEF frames A / B | fps A / B | A median / p95 / max (ms) | B median / p95 / max (ms) | OBS render total A / B | OBS render skips A / B | Output skips A / B |',
                   '|---|---:|---:|---:|---:|---:|---:|---:|'])
    def gaps(v):return ' / '.join(f'{v[k]:.1f}' for k in ('median','p95','worst'))
    for key,a in summary['A'].items():
        b=summary['B'][key]
        tables.append(f"| {key} | {a['frames']:,} / {b['frames']:,} | {a['fps']:.1f} / {b['fps']:.1f} | {gaps(a)} | {gaps(b)} | {a['total']:,} / {b['total']:,} | {a['render']} / {b['render']} | {a['encode']} / {b['encode']} |")
    tables.extend(['','<details><summary>Process averages by moment</summary>','',
        'Each cell gives CPU percent of one logical processor, GPU 3D percent, and dedicated GPU allocation in MiB. An em dash marks an unavailable counter. Renderer rows sum the CEF renderers. The CSV gives each process separately, including utility processes and the chat browser.','',
        '| Moment | Process | A CPU / 3D / MiB | B CPU / 3D / MiB |','|---|---|---:|---:|'])
    def triplet(s):
        return ' / '.join(f'{s[k]:.1f}' if k in s else '—' for k in ('cpu','3d','MiB'))
    for key,a in summary['A'].items():
        b=summary['B'][key]
        for role in ['obs64.exe','gpu-process','renderer','vlc.exe']:
            if role in a['processes'] or role in b['processes']:
                tables.append(f"| {key} | {role} | {triplet(a['processes'].get(role,{}))} | {triplet(b['processes'].get(role,{}))} |")
    for arm in 'AB':
        for moment, row in summary[arm].items():
            if 'resourceSource' in row:
                tables.extend(['',f"Arm {arm}, {moment} uses a 6.5-second settled resource sample from the separate {row['resourceSource']} recording. The timed visits fell between Windows counter samples here. Frame and OBS counters in the main table come from the original timing visits."])
    tables.extend(['','</details>',''])
with (dest/'processes.csv.gz').open('wb') as f:
    with gzip.GzipFile(fileobj=f,mode='wb',mtime=0) as g:g.write(out.getvalue().encode('utf-8'))
numeric={leg:json.loads((root/f'summary-{leg}.json').read_text()) for leg in legs}
numeric['pairing']=json.loads((root/'pairs.json').read_text())
numeric['traces']=json.loads((root/'hitch-summary.json').read_text())
numeric['recordings']={p.name:json.loads(p.read_text()) for p in root.glob('real*-??-?.film.json')}
numeric['traceRecordings']={p.name:json.loads(p.read_text()) for p in root.glob('hitch-*-validation.film.json')}
numeric['visits']={}
for leg in legs:
    for file in sorted(root.glob(leg+'-??-[AB].json')):
        block=json.loads(file.read_text())
        numeric['visits'][block['label']]=[{
            'room':row['room'],'moment':row['moment'],'frames':row['frames'],'ms':round(row['ms'],3),
            'gapsTenthsOfMs':[round(g*10) for g in row['gaps']],
            'firstCallbackMs':row['firstFrameMs'],'lastCallbackTailMs':row['lastFrameTailMs'],
            'renderTotal':row['renderTotal'],'renderSkipped':row['renderSkips'],
            'outputTotal':row['outputTotal'],'outputSkipped':row['outputSkips'],
            'walkers':row['pose']['walkers']} for row in block['rows']]
with (dest/'measurements.json.gz').open('wb') as f:
    with gzip.GzipFile(fileobj=f,mode='wb',mtime=0) as g:g.write(json.dumps(numeric,separators=(',',':')).encode())
(root/'tables.md').write_text('\n'.join(tables),encoding='utf-8')
