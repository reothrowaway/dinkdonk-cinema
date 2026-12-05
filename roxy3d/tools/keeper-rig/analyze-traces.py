import gzip
import hashlib
import json
from pathlib import Path

root=Path(__file__).resolve().parent
results=[]
timelines=[]
for file in sorted(root.glob('*.trace-clock.json')):
    tag=file.name.removesuffix('.trace-clock.json')
    clock=json.loads(file.read_text())
    with gzip.open(root/(tag+'.trace.json.gz'),'rt',encoding='utf8') as stream:
        events=json.load(stream)['traceEvents']
    mark=next(e for e in events if e['name']==clock['marker'] and 'user_timing' in e.get('cat',''))
    times=[clock['t0']]+[x for x in clock['times'] if x>=clock['t0']]
    left,right=max(zip(times,times[1:]),key=lambda v:v[1]-v[0])
    start=mark['ts']+(left-clock['t0'])*1000
    end=mark['ts']+(right-clock['t0'])*1000
    names=('GpuImageDecodeTaskImpl::RunOnWorkerThread','GpuImageDecodeCache::DecodeImage',
           'GpuImageDecodeCache::UploadImage','ImageDecodeTask','Decode Image','RasterTask',
           'Commit','LayerTreeHostImpl::PrepareTiles')
    counts={}
    for scope in ('lobby','all processes'):
        selected=[e for e in events if (scope=='all processes' or e['pid']==mark['pid']) and e.get('ph') in ('X','B','I','i')
                  and e.get('ts',0)<end and e.get('ts',0)+e.get('dur',0)>=start]
        counts[scope]={name:sum(e['name']==name for e in selected) for name in names}
    results.append({'tag':tag,'walkers':clock['walkers'],'gapMs':round(right-left,2),
                    'afterMarkMs':round(left-clock['t0'],2),'leadingGap':left==clock['t0'],'counts':counts})
    # Keep real event timing while stripping scene URLs, chat, absolute clock and Windows PIDs.
    timings=[[e['name'],round(e['ts']-mark['ts'],3),e.get('dur',0),e['pid']==mark['pid']]
             for e in events if e['name'] in names and e.get('ph') in ('X','B','I','i') and 'ts' in e]
    timelines.append({'tag':tag,'sourceGzipSHA256':hashlib.sha256((root/(tag+'.trace.json.gz')).read_bytes()).hexdigest(),
                      'callbackMsFromMark':[round(t-clock['t0'],4) for t in times],
                      'events':timings})
(root/'trace-counts.json').write_text(json.dumps(results,indent=2))
(root/'trace-timelines.json.gz').write_bytes(gzip.compress(json.dumps({
    'eventColumns':['nativeName','startUsFromMark','durationUs','lobbyRenderer'],
    'traces':timelines},separators=(',',':')).encode(),mtime=0))
