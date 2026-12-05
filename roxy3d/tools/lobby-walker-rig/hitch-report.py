"""Join source callback intervals to CEF trace time using the page's own mark."""
from collections import Counter, defaultdict
import gzip
import json
from pathlib import Path
import sys

root=Path(sys.argv[1])
all_windows={}
for metadata in sorted(root.glob('hitch-*/*-frames.json')):
    meta=json.loads(metadata.read_text())
    moment=metadata.name.removesuffix('-frames.json')
    with gzip.open(metadata.parent/(moment+'.json.gz'),'rt',encoding='utf-8') as f:
        trace=json.load(f)['traceEvents']
    begin=next(e for e in trace if e.get('name')==meta['marker']+'-begin')
    end_mark=next(e for e in trace if e.get('name')==meta['marker']+'-end')
    assert not meta.get('dataLossOccurred') and len(meta['frames'])>=2, (metadata,'incomplete')
    assert end_mark['pid']==begin['pid'] and abs((end_mark['ts']-begin['ts'])/1000-(meta['end']-meta['t0']))<3, (metadata,'clock alignment')
    renderer=begin['pid']
    processes={e['pid']:e['args']['name'] for e in trace if e.get('name')=='process_name'}
    threads={(e['pid'],e['tid']):e['args']['name'] for e in trace if e.get('name')=='thread_name'}
    names=Counter((pid,name) for (pid,tid),name in threads.items())
    seq=[meta['t0'],*meta['frames']]
    ranks=sorted(((b-a,i,a,b) for i,(a,b) in enumerate(zip(seq,seq[1:]))),reverse=True)
    findings=[]
    draws={str(x['id']):x for x in meta['initialLayers']+meta['finalLayers']}
    for gap,i,a,b in ranks[:3]:
        lo=begin['ts']+(a-meta['t0'])*1000
        hi=begin['ts']+(b-meta['t0'])*1000
        timed=defaultdict(list)
        details=Counter()
        raster_ms=Counter()
        raster_count=Counter()
        memory=Counter()
        image_work={}
        for e in trace:
            if e.get('ph')!='X' or e.get('dur',0)<=0:continue
            start=max(lo,e['ts']);end=min(hi,e['ts']+e['dur'])
            if end<=start:continue
            pid,tid=e['pid'],e['tid']
            thread=threads.get((pid,tid),'?')
            role=processes.get(pid,'?')
            if pid==renderer: role='lobby'
            elif 'GPU' not in role.upper() and 'BROWSER' not in role.upper():continue
            name=e['name'];key=role+'/'+thread
            if names[pid,thread]>1:key+=' #'+str(tid)
            timed[key].append((start,end,name))
            if pid==renderer and (name in ('RasterTask','Paint','UpdateLayoutTree','Layout','ImageDecodeTask','Decode Image') or 'checkerboard' in name.lower()):
                details[name]+=1
            lower=name.lower()
            if 'image' in lower and 'decode' in lower and 'cache::gettaskforimageandref' not in lower:
                details['Image decode scope: '+name]+=1
                if name in ('ImageFrameGenerator::decode','GpuImageDecodeCache::DecodeImage','GpuImageDecodeCache::UploadImage'):
                    entry=image_work.setdefault(role+'/'+name,{'count':0,'summedThreadMs':0,'longestScopeMs':0})
                    elapsed=(end-start)/1000
                    entry['count']+=1
                    entry['summedThreadMs']+=elapsed
                    entry['longestScopeMs']=max(entry['longestScopeMs'],elapsed)
            if pid==renderer and name=='RasterTask':
                layer=str(e.get('args',{}).get('tileData',{}).get('layerId','unknown'))
                raster_ms[layer]+=(end-start)/1000
                raster_count[layer]+=1
            if pid==renderer and name=='TileManager::AssignGpuMemoryToTiles':
                for k,v in e.get('args',{}).items():
                    if isinstance(v,bool):memory[k+'='+str(v)]+=1
        totals={}
        for key,spans in timed.items():
            # Sweep boundaries so nested parent and child scopes are never added twice.
            events=[]
            for idx,(s,e,name) in enumerate(spans):
                events.append((s,1,idx));events.append((e,0,idx))
            active=set(); costs=Counter();last=lo
            for ts,enter,idx in sorted(events):
                if active and ts>last:
                    inner=min(active,key=lambda n:spans[n][1]-spans[n][0])
                    costs[spans[inner][2]]+=(ts-last)/1000
                if enter:active.add(idx)
                else:active.discard(idx)
                last=ts
            if costs:totals[key]={'scopeWallMs':round(sum(costs.values()),2),'topSelfMs':{k:round(v,2) for k,v in costs.most_common(6)}}
        raster=[{'layer':key,'owner':draws.get(key,{}).get('owner'),'pixels':[draws.get(key,{}).get('w'),draws.get(key,{}).get('h')],
                 'summedThreadMs':round(value,2),'tiles':raster_count[key]} for key,value in raster_ms.most_common(6)]
        findings.append({'gapMs':round(gap,2),'firstPartialInterval':i==0,'frameIndex':i,
            'offsetMs':round(a-meta['t0'],2),'events':dict(details),'threads':totals,'mostRasterWork':raster,'tileBudget':dict(memory),
            'imageWork':{key:{k:round(v,2) for k,v in values.items()} for key,values in image_work.items()}})
    layer_paints=sorted(({'count':v['count'],'maxPaintPixels':v['maxArea'],
                          'layerWidth':draws.get(i,{}).get('w'),'layerHeight':draws.get(i,{}).get('h')}
                         for i,v in meta['paints'].items()),key=lambda x:x['maxPaintPixels'],reverse=True)
    all_windows[metadata.parent.name+'/'+moment]={'walkers':meta['walkers'],'frames':len(meta['frames']),
        'windowMs':round(meta['end']-meta['t0'],1),'initialContentLayers':len(meta['initialLayers']),
        'finalContentLayers':len(meta['finalLayers']),'paintedLayers':len(meta['paints']),
        'largestPaints':layer_paints[:4],'worst':findings}
(root/'hitch-summary.json').write_text(json.dumps(all_windows,indent=2))
