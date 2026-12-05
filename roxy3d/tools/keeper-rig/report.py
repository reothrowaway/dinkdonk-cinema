"""Rebuild Job 24's tables from accepted visits and time-aligned Windows counters."""
import bisect
import gzip
import json
import math
import re
import statistics as stats
from functools import lru_cache
from pathlib import Path

root = Path(__file__).resolve().parent
def load(name):
    return json.loads((root/name).read_text(encoding="utf-8-sig"))

def stream(name):
    path = root / name
    with path.open(encoding='utf-8-sig') as file:
        rows = [json.loads(line) for line in file if line.endswith('\n') and line.strip()]
    rows.sort(key=lambda r:r['wall'])
    times = [r['wall'] for r in rows]
    return lambda a,b: rows[bisect.bisect_left(times,a):bisect.bisect_right(times,b)]

process = stream("telemetry.jsonl")
residency = stream("residency.jsonl")
board = stream("board.jsonl")
def median(x):
    return stats.median(x) if x else None
def percentile(x,p):
    return sorted(x)[max(0,math.ceil(p*len(x))-1)] if x else None
def fmt(value,places=1):
    return '—' if value is None else f'{value:,.{places}f}'
def pair(aa,bb,key):
    return ' / '.join(fmt(v.get(key)) for v in (aa,bb))

def resources(start,end):
    t = process(start-1800,end+1800)
    cpu={k:[0,0] for k in ('gpu-process','renderer')}
    for r,s in zip(t,t[1:]):
        dt=s['wall']-r['wall']
        overlap=min(end,s['wall'])-max(start,r['wall'])
        if not (0<dt<3500 and overlap>0):continue
        for role,(used,covered) in cpu.items():
            deltas=[s['processes'][pid]['cpu']-p['cpu'] for pid,p in r['processes'].items()
                    if p.get('role')==role and pid in s['processes'] and isinstance(p.get('cpu'),(int,float))
                    and isinstance(s['processes'][pid].get('cpu'),(int,float))]
            if deltas and min(deltas)>=0:cpu[role]=[used+sum(deltas)*overlap/dt,covered+overlap]
    gpu=[];dedicated=[];adapter=[]
    for r in t:
        if not start<=r['wall']<=end: continue
        if 'rtx3d' in r:adapter.append(r['rtx3d'])
        c=[p for p in r['processes'].values() if p.get('role') in ('renderer','gpu-process','utility','obs-browser-page.exe')]
        v=[p['engines']['3d'] for p in c if p['role']=='gpu-process' and '3d' in p.get('engines',{})]
        if v:gpu.append(sum(v))
        if any('MiB' in p for p in c):dedicated.append(sum(p.get('MiB',0) for p in c))
    local=[];nonlocal_mb=[]
    for r in residency(start,end):
        for key,dst in [('MiB',local),('nonlocalMiB',nonlocal_mb)]:
            numbers=[v for k,v in r.get(key,{}).items() if k.startswith('obs-browser-page/')]
            if numbers: dst.append(sum(numbers))
    boards=[r['usedMiB'] for r in board(start,end)]
    return {'gpuCpu':100000*cpu['gpu-process'][0]/cpu['gpu-process'][1] if cpu['gpu-process'][1] else None,
            'rendererCpu':100000*cpu['renderer'][0]/cpu['renderer'][1] if cpu['renderer'][1] else None,
            'gpu3d':median(gpu),'adapter3d':median(adapter),'dedicated':median(dedicated),'local':median(local),'nonlocal':median(nonlocal_mb),
            'board':max(boards,default=None)}

def matched(arms):
    aa,bb=arms
    @lru_cache(None)
    def pick(i,used):
        if i==len(aa):return (0,0,0),()
        best=pick(i+1,used)
        for j,b in enumerate(bb):
            ratio=abs(aa[i]['crowd']-b['crowd'])/max(1,aa[i]['crowd'])
            if used&(1<<j) or ratio>.15:continue
            score,edges=pick(i+1,used|(1<<j))
            score=score[0]+1,score[1]-ratio,score[2]-abs(aa[i]['index']-b['index'])
            if score>best[0]:best=score,((aa[i]['label'],b['label']),)+edges
        return best
    return pick(0,0)[1]

def longest(row):
    return max([row.get('firstFrameMs') or 0,*row['gaps']])

groups={}
review_file = root / 'matching-review.json'
review = json.loads(review_file.read_bytes()) if review_file.is_file() else {}
for path in sorted(root.glob('*-??-[AB].json')):
    v=load(path.name);leg=v['mode']
    if leg.startswith('real') and not (root/(v['label']+'.film.json')).exists():continue
    v['index']=int(v['label'].split('-')[1])
    v['crowd']=median([r['pose']['walkers'] for r in v['rows'] if r['room']=='lobby'])
    v['matchExclusion'] = review.get(v['label'])
    if leg.startswith('real'):
        for r in v['rows']:
            pose=r['pose']
            if r['room']=='auditorium' and r['moment']=='settled' and pose.get('textHeads',0)>pose.get('imageHeads',0):
                v['matchExclusion']='Text fallback heads outnumber image heads in the settled auditorium.'
    for r in v['rows']:
        r['resources']=resources(r['start'],r['end'])
        r['key']=r['room']+' '+re.sub(r'-\d+$','',r['moment'])
    groups.setdefault(leg,[]).append(v)

def stat_rows(rows):
    if not rows:return {}
    ms=sum(r['ms'] for r in rows)
    nums=lambda key:[r['resources'][key] for r in rows if r['resources'].get(key) is not None]
    return {'fps':sum(r['frames'] for r in rows)*1000/ms,'worst':max(map(longest,rows)),
            'p95':percentile([g for r in rows for g in r['gaps']],.95),
            'thread':sum(r['rendererMs'] for r in rows)*100/ms,
            **{k:median(nums(k)) for k in ['gpuCpu','rendererCpu','gpu3d','adapter3d','dedicated','local','nonlocal']},
            'board':max(nums('board'),default=None)}

tables=[];evidence={}
for leg in ('30','60','unlimited','real30','realunlimited'):
    visits=groups.get(leg,[])
    if not visits:continue
    arms=[[v for v in visits if v['arm']==arm] for arm in 'AB']
    pairs=matched([[v for v in arm if not v['matchExclusion']] for arm in arms]);selected={label for pair_ in pairs for label in pair_}
    tables.extend([f'### {leg}', '', f'{len(arms[0])} A and {len(arms[1])} B visits. {len(pairs)} one-to-one crowd matches within 15%.', '',
      '| Moment | Windows A/B | FPS A/B | p95 interval A/B, ms | Worst A/B, ms | Renderer CPU A/B, % | GPU process CPU A/B, % | CEF 3D A/B, % | RTX 3D A/B, % | CEF dedicated A/B, MiB | CEF local A/B, MiB |',
      '|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|'])
    keys=list(dict.fromkeys(r['key'] for v in visits for r in v['rows']))
    per_leg={'pairs':pairs,'moments':{},'returns':{},'visits':[]}
    for v in visits:
        per_leg['visits'].append({'label':v['label'],'crowd':v['crowd'],'start':v['counts'],'end':v['endCounts'],'matchExclusion':v['matchExclusion'],
          'messages':v['messages'],'errors':len(v['errors']),'gpuErrors':v.get('gpuErrors'),
          'boardPeakMiB':max((b['usedMiB'] for b in board(v['start'],v['end'])),default=None),
          'flyQuiet':next((r.get('fly',{}).get('quietChanges') for r in v['rows'] if r['moment']=='fly-through'),None),
          'rows':[{'room':r['room'],'moment':r['moment'],'walkers':r['pose']['walkers'],'imageHeads':r['pose'].get('imageHeads'),'textHeads':r['pose'].get('textHeads'),'fps':1000*r['frames']/r['ms'],'worst':longest(r),
                   'renderSkips':r['renderSkips'],'outputSkips':r['outputSkips'],'resources':r['resources']} for r in v['rows']]})
    for key in keys:
        subsets=[[r for v in arm if v['label'] in selected for r in v['rows'] if r['key']==key] for arm in arms]
        # A rare diagnostic may have only one arm in the crowd-matched set. Show its actual
        # coverage explicitly instead of presenting it as a crowd-matched comparison.
        vals=[stat_rows(subset) for subset in subsets]
        per_leg['moments'][key]=vals
        columns=[key,' / '.join(str(len(s)) for s in subsets)]+[pair(*vals,k) for k in ('fps','p95','worst','rendererCpu','gpuCpu','gpu3d','adapter3d','dedicated','local')]
        tables.append('| '+' | '.join(columns)+' |')
        if 'return-cut' in key:
            for name,allvisits in zip('AB',arms):
                rr=[r for v in allvisits for r in v['rows'] if r['key']==key]
                gaps=[longest(r) for r in rr]
                per_leg['returns'][key+' '+name]={'n':len(gaps),'median':median(gaps),'p95':percentile(gaps,.95),'worst':max(gaps,default=None)}
                paired=[longest(r) for v in allvisits if v['label'] in selected for r in v['rows'] if r['key']==key]
                per_leg['returns'][key+' '+name]['matched']={'n':len(paired),'median':median(paired),'p95':percentile(paired,.95),'worst':max(paired,default=None)}
    tables.append('')
    evidence[leg]=per_leg
(root/'tables.md').write_text('\n'.join(tables),encoding='utf8')
(root/'counters.json.gz').write_bytes(gzip.compress(json.dumps(evidence,separators=(',',':'),allow_nan=False).encode(),mtime=0))

reloads = {}
for name, keys, rate in [('behavior.json', ('quietCost','reloadedCost'), '30'),
                         ('reload-unlimited.json', ('quiet','awake','restored'), 'uncapped')]:
    if not (root / name).is_file():
        continue
    diag = load(name)
    if not all(key in diag for key in keys):
        continue
    reloads[rate] = []
    for key in keys:
        window = diag[key]
        start, end = window['start'], window['end']
        reloads[rate].append({'window':key,'people':window['people'],'quiet':window['quiet'],
            'seconds':(end-start)/1000,'fps':window.get('fps'),'worst':window.get('worst'),
            'lobbyThreadMsPerSecond':1000*window['lobbyThreadMs']/(end-start),
            'auditoriumThreadMsPerSecond':1000*window['audThreadMs']/(end-start),
            'videos':window.get('videos'),'resources':resources(start,end)})
(root/'reload-resources.json').write_text(json.dumps(reloads,indent=2))
