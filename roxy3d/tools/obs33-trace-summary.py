"""Attribute timed Chromium slices inside one marked CEF trace window."""
import argparse
from collections import Counter, defaultdict
import gzip
import json
from pathlib import Path

parser=argparse.ArgumentParser()
parser.add_argument('directory',type=Path)
args=parser.parse_args()
directory=args.directory
windows=json.loads((directory/'windows.json').read_text())

def task_class(name):
    if name in ('MinorGC','MajorGC') or name.startswith(('V8.GC','V8.Garbage','BlinkGC.')):return 'GC'
    if name in ('UpdateLayoutTree','RecalculateStyles','Document::updateStyle','UpdateStyle'):return 'style'
    if name in ('Layout','LocalFrameView::performLayout'):return 'layout'
    if name in ('PrePaint','Paint','PaintImage','Layerize','PaintArtifactCompositor::Update'):return 'paint'
    if name in ('FunctionCall','EvaluateScript','RunMicrotasks','EventDispatch','FireAnimationFrame','TimerFire','v8.run') or name.startswith('V8.Execute'):return 'script'
    return 'other'

def summarize(marker,info):
    with gzip.open(directory/(marker+'.json.gz'),'rt',encoding='utf-8') as f:trace=json.load(f)
    events=trace['traceEvents']
    marks={e['name']:e for e in events if e['name'] in (marker+'-begin',marker+'-end') and 'ts' in e}
    begin,end=(marks[marker+s] for s in ('-begin','-end'))
    lo,hi=begin['ts'],end['ts']
    pid,tid=begin['pid'],begin['tid']
    processes={e['pid']:e.get('args',{}).get('name','') for e in events if e['name']=='process_name'}
    threads={(e['pid'],e['tid']):e.get('args',{}).get('name','') for e in events if e['name']=='thread_name'}
    gpu={p for p,n in processes.items() if 'GPU' in n.upper()}
    relevant=[e for e in events if lo<=e.get('ts',-1)<=hi]
    spans=[e for e in events if e.get('ph')=='X' and e.get('dur',0)>0 and e['ts']<hi and e['ts']+e['dur']>lo]
    def exclusive(selected):
        # Charge a nested interval to its innermost category. Prefer thread ticks
        # where recorded, prorating partial slices at the marker boundaries.
        points=[]
        for i,e in enumerate(selected):
            st,stop=e['ts'],e['ts']+e['dur']
            points.extend([(max(lo,st),1,i),(min(hi,stop),0,i)])
        active=set();prev=lo;wall=Counter();cpu=Counter();names=Counter()
        for t,opening,i in sorted(points):
            if t>prev and active:
                nested=sorted(active,key=lambda k:(selected[k]['dur'],-selected[k]['ts']))
                e=selected[nested[0]]
                kind=next((k for j in nested if (k:=task_class(selected[j]['name']))!='other'),'other')
                wall[kind]+=t-prev
                names[e['name']]+=t-prev
                if 'tdur' in e:cpu[kind]+=(t-prev)*e['tdur']/e['dur']
            if opening:active.add(i)
            else:active.discard(i)
            prev=t
        return wall,cpu,names
    main=[e for e in spans if e['pid']==pid and e['tid']==tid]
    wall,cpu,main_names=exclusive(main)
    gpu_time={}
    for pair,n in threads.items():
        if pair[0] in gpu:
            w,c,detail=exclusive([e for e in spans if (e['pid'],e['tid'])==pair])
            if w:gpu_time[str(pair[1])+'/'+n]={'wallUs':sum(w.values()),'threadUs':sum(c.values()),'topSelfUs':dict(detail.most_common(10))}
    names=Counter(e['name'] for e in relevant)
    # Keep counters per origin. Viz display feedback in an off-screen target
    # needs separate interpretation from renderer submissions and OBS output.
    frames=Counter((processes.get(e['pid'],str(e['pid'])),e['name']) for e in relevant
        if any(s in e['name'] for s in ('SubmitCompositorFrame','FramePresented','FrameDisplayed','FrameDropped','PresentationFeedback','Display::DrawAndSwap','PipelineReporter','DrawFrame')))
    pipeline=defaultdict(list)
    for event in relevant:
        if (event['name'] in ('Graphics.Pipeline','PipelineReporter','FramePresented','DrawFrame','SubmitCompositorFrame','FrameSequenceTracker')
                or 'FramePresented' in event['name']):
            key=processes.get(event['pid'],str(event['pid']))+'/'+event['name']+'/'+event['ph']
            value=event.get('args',{})
            if len(pipeline[key])<4 and value not in pipeline[key]:pipeline[key].append(value)
    reports=defaultdict(set)
    missing_content=set()
    for event in relevant:
        if event['pid']!=pid or event['name']!='PipelineReporter' or event['ph']!='b':continue
        fields=event.get('args',{})
        report=fields.get('chrome_frame_reporter',fields.get('frame_reporter',{}))
        if 'frame_sequence' in report:
            identity=tuple(report.get(k) for k in ('layer_tree_host_id','frame_source','frame_sequence'))
            reports[identity].add(report.get('state','unknown'))
            if any(report.get(k) for k in ('has_missing_content','checkerboarded_needs_raster','checkerboarded_needs_record')):
                missing_content.add(identity)
    presented=sum(any('PRESENTED' in s for s in states) for states in reports.values())
    dropped=sum(any('DROPPED' in s for s in states) and not any('PRESENTED' in s for s in states) for states in reports.values())
    produced=sum(e['pid']==pid and e['name']=='Graphics.Pipeline' and e['ph']=='X' and
                 e.get('args',{}).get('chrome_graphics_pipeline',{}).get('step')=='STEP_SUBMIT_COMPOSITOR_FRAME' for e in relevant)
    frame_counts=dict(submitted=produced,reportSequences=len(reports),presented=presented,dropped=dropped,
                      missingContentSequences=len(missing_content),otherReports=len(reports)-presented-dropped,
                      rawStates=dict(Counter(s for states in reports.values() for s in states)))
    allocators={}
    tile_dump={}
    for e in events:
        assigns=e.get('args',{}).get('dumps',{}).get('allocators',{})
        for key,node in assigns.items():
            if e['pid']==pid and (key=='cc/tile_memory' or key.startswith('cc/tile_manager_') and '/' not in key[3:]):
                tile_dump[key]={k:int(v['value'],16) if v.get('type')=='scalar' else v.get('value') for k,v in node.get('attrs',{}).items()}
            if e['pid']==pid and '/tile_' in key and key.rsplit('/',1)[1].startswith('tile_') and 'gpu_memory' in node.get('attrs',{}):
                memory=int(node['attrs']['gpu_memory']['value'],16)
                tile_dump['tiles']=tile_dump.get('tiles',0)+1
                tile_dump['allocatedTiles']=tile_dump.get('allocatedTiles',0)+int(memory>0)
                tile_dump['perTileBytes']=tile_dump.get('perTileBytes',0)+memory
            if any(s in key.lower() for s in ('tile_memory','tile_manager','tile_resource','tile_cache','tiles/','cc/','gpu/gl/textures')):
                size=node.get('attrs',{}).get('size',{}).get('value')
                if size is not None:allocators[str(e['pid'])+'/'+key]=int(size,16)
    # Include scalar usage and OOM decisions present in this exact revision.
    tile_counters=defaultdict(list)
    def scalar(obj,prefix=''):
        if isinstance(obj,dict):
            for k,v in obj.items():
                yield from scalar(v,(prefix+'.'+k).strip('.'))
        elif isinstance(obj,(int,float,bool)):yield prefix,obj
    for e in relevant:
        n=e['name']
        if 'tile' in n.lower() or 'memory' in n.lower():
            for k,v in scalar(e.get('args',{})):
                if any(x in k.lower() for x in ('memory','bytes','oom','out_of_memory','evict','budget','tile_count','rasterize')):
                    tile_counters[n+':'+k].append(v)
    raster=[e for e in spans if e['pid']==pid and e['name']=='RasterTask']
    comp_threads={}
    for pair,n in threads.items():
        if pair[0]==pid and n in ('Compositor','CompositorThread'):
            w,c,detail=exclusive([e for e in spans if (e['pid'],e['tid'])==pair])
            comp_threads[n]={'wallUs':sum(w.values()),'threadUs':sum(c.values()),'topSelfUs':dict(detail.most_common(10))}
    raster_keys=Counter()
    raster_examples=[]
    for event in raster:
        detail=event.get('args',{}).get('tileData',event.get('args',{}))
        if len(raster_examples)<3 and detail not in raster_examples:raster_examples.append(detail)
        if not isinstance(detail,dict):continue
        tile=detail.get('tileId',detail.get('tile_id'))
        if tile is not None:raster_keys[(event['pid'],str(tile))]+=1
    return {'pid':pid,'mainTid':tid,'processNames':processes,'durationUs':hi-lo,'frames':info['frames'],'loss':info.get('dataLossOccurred'),
            'mainWallUs':wall,'mainThreadUsWithTicks':cpu,'mainTopSelfUs':dict(main_names.most_common(20)),'gpuThreads':gpu_time,
            'frameEvents':{'/'.join(k):v for k,v in frames.items()},'frameEventSamples':pipeline,'sourceFrames':frame_counts,
            'sourceTileDump':tile_dump,'rendererCompositor':comp_threads,'processCpuMs':info.get('processCpuMs',[]),
            'rasterTaskCount':len(raster),'rasterWorkerUs':sum(min(hi,e['ts']+e['dur'])-max(lo,e['ts']) for e in raster),
            'rasterExamples':raster_examples,'identifiedRasterTasks':sum(raster_keys.values()),
            'distinctRasterTileIds':len(raster_keys),'repeatRasterTasksSameTile':sum(n-1 for n in raster_keys.values()),
            'tileEvents':{k:v for k,v in names.items() if any(s in k.lower() for s in ('tile','rastertask','checkerboard','outofmemory'))},
            'tileCounterRanges':{k:[min(v),max(v)] for k,v in tile_counters.items()},'memoryAllocators':allocators}
result={}
for marker,info in windows.items():
    result[marker]=summarize(marker,info)
    print(marker,info['frames'],'callbacks',result[marker]['rasterTaskCount'],'raster tasks',flush=True)
(directory/'summary.json').write_text(json.dumps(result,indent=2))
