"""Summarize paired A/B lobby visits. Pass the included block indices for each leg."""
import argparse
from bisect import bisect_left
from collections import defaultdict
from itertools import chain
import json
import math
from pathlib import Path
from statistics import median

parser=argparse.ArgumentParser()
parser.add_argument('directory',type=Path)
parser.add_argument('mode')
parser.add_argument('first',type=int)
parser.add_argument('last',type=int)
args=parser.parse_args()
directory=args.directory
blocks=defaultdict(list)
for n in range(args.first,args.last+1):
    arm=('A','B','B','A')[(n-1)%4]
    data=json.loads((directory/f'{args.mode}-{n:02}-{arm}.json').read_text())
    assert data['arm']==arm and data['mode']==args.mode and data['messages']>0
    blocks[arm].append(data)
assert len(blocks['A'])==len(blocks['B'])
telemetry=[]
for line in (directory/'telemetry.jsonl').open(encoding='utf-8-sig'):
    if line.endswith('\n'):
        telemetry.append(json.loads(line))
times=[t['wall'] for t in telemetry]
residency=[]
resident_file=directory/'residency.jsonl'
if resident_file.is_file():
    with resident_file.open(encoding='utf-8-sig') as file:
        residency=[json.loads(line) for line in file if line.endswith('\n')]
resident_times=[r['wall'] for r in residency]
for row in telemetry:
    i=bisect_left(resident_times,row['wall'])
    near=residency[max(0,i-1):i+1]
    if not near:continue
    r=min(near,key=lambda entry:abs(row['wall']-entry['wall']))
    if abs(row['wall']-r['wall'])>1400:continue
    for key,amount in r['MiB'].items():
        pid=key.rpartition('/')[2]
        if pid in row['processes']:row['processes'][pid]['residentMiB']=amount
def resources(rows,by_pid=False):
    sums=defaultdict(lambda:defaultdict(float))
    for row in rows:
        start,end=row['start'],row['end']
        for i in range(max(1,bisect_left(times,start)),min(len(times),bisect_left(times,end)+1)):
            a,b=telemetry[i-1:i+1]
            dt=b['wall']-a['wall']
            if dt<=0 or dt>3000:continue
            span=max(0,min(end,b['wall'])-max(start,a['wall']))
            role_values=defaultdict(lambda:defaultdict(float))
            for pid,p in b['processes'].items():
                prev=a['processes'].get(pid)
                if not prev or prev['role']!=p['role']:continue
                role=p['role']
                if not role:continue
                key=f'{role}/{pid}' if by_pid else role
                r=role_values[key]
                r['cpu']+=max(0,p['cpu']-prev['cpu'])*100000/dt
                for engine in ('3d','copy','videodecode','videoencode'):
                    r[engine]+=p['engines'].get(engine,0)
                if 'MiB' in p:r['MiB']+=p['MiB']
                if 'residentMiB' in p:r['residentMiB']+=p['residentMiB']
            for role,values in role_values.items():
                for key,value in values.items():
                    sums[role][key]+=value*span
                    sums[role][key+'-sample-ms']+=span
    result={}
    duration=sum(row['end']-row['start'] for row in rows)
    for role,totals in sums.items():
        result[role]={k:v/totals[k+'-sample-ms'] for k,v in totals.items() if not k.endswith('-sample-ms') and totals[k+'-sample-ms']}
        result[role]['coverageMs']=totals.get('cpu-sample-ms',0)
        result[role]['windowMs']=duration
    return result
def summarize(rows):
    gaps=sorted(chain.from_iterable(r['gaps'] for r in rows))
    ms=sum(r['ms'] for r in rows)
    frames=sum(r['frames'] for r in rows)
    return dict(frames=frames,fps=frames*1000/ms,median=median(gaps),p95=gaps[math.ceil(.95*len(gaps))-1],worst=max(gaps),
                render=sum(r['renderSkips'] for r in rows),total=sum(r['renderTotal'] for r in rows),encode=sum(r['outputSkips'] for r in rows),outputTotal=sum(r['outputTotal'] for r in rows),firstCallbackWaitMs=max(r['firstFrameMs'] or 0 for r in rows),
                over50=sum(g>50 for g in gaps),over100=sum(g>100 for g in gaps),seconds=ms/1000,
                rendererMs=sum(r['rendererMs'] for r in rows)/frames,processes=resources(rows))
def moment(row):
    return row['room']+' '+__import__('re').sub(r'zoom-(in|out)-[1-4]',r'zoom \1',row['moment'])
result={}
for arm,data in blocks.items():
    rows=[r for b in data for r in b['rows']]
    groups=defaultdict(list)
    groups['All measured windows']=rows
    for r in rows:groups[moment(r)].append(r)
    result[arm]={k:summarize(v) for k,v in groups.items()}
per_process={}
for arm,data in blocks.items():
    for block in data:
        per_process[block['label']]={r['room']+'/'+r['moment']:resources([r],True) for r in block['rows']}
for arm in blocks:
    label='hitch-'+args.mode+'-'+arm+'-matched'
    source=directory/label/'resource-windows.json'
    if not source.exists():continue
    windows=json.loads(source.read_text())
    per_process[label]={}
    for row in windows:
        key=row['moment']
        per_process[label][key.replace(' ','/',1)]=resources([row],True)
        if not result[arm][key]['processes'].get('gpu-process',{}).get('coverageMs'):
            sample=resources([row])
            assert sample['gpu-process']['coverageMs']>0
            result[arm][key]['processes']=sample
            result[arm][key]['resourceSource']=label
dest=directory/('summary-'+args.mode+'.json')
dest.write_text(json.dumps(result,indent=2))
(directory/('processes-'+args.mode+'.json')).write_text(json.dumps(per_process,separators=(',',':')))
print('| Room and moment | Frames A / B | FPS A / B | A median / p95 / max (ms) | B median / p95 / max (ms) | Render skips A / B | Output skips A / B |')
print('|---|---:|---:|---:|---:|---:|---:|')
for k,a in result['A'].items():
    b=result['B'][k]
    gaps=lambda r:' / '.join(f'{r[n]:.1f}' for n in ('median','p95','worst'))
    print(f"| {k} | {a['frames']:,} / {b['frames']:,} | {a['fps']:.1f} / {b['fps']:.1f} | {gaps(a)} | {gaps(b)} | {a['render']} / {b['render']} | {a['encode']} / {b['encode']} |")
