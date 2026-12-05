"""Summarize measured real visits without publishing source names, nicknames or movie paths."""
from pathlib import Path
from statistics import median
import json
import gzip

root = Path(__file__).resolve().parent
read = lambda file: json.loads(file.read_bytes())
counters = json.loads(gzip.decompress((root/'counters.json.gz').read_bytes()))
with (root/'residency.jsonl').open(encoding='utf-8-sig') as file:
    memory = [json.loads(line) for line in file if line.endswith('\n') and line.strip()]
rows = []
for leg in ('real30','realunlimited'):
    if leg not in counters:
        continue
    matched = {tag for pair in counters[leg]['pairs'] for tag in pair}
    for brief in counters[leg]['visits']:
        tag=brief['label']; visit=read(root/(tag+'.json')); film=read(root/(tag+'.film.json'))
        pic=read(root/(tag+'.picture.json')); decoded=read(root/(tag+'.decoded.json'))
        points=[s for s in memory if visit['start']<=s['wall']<=visit['end']]
        windows={}
        for field in ('MiB','nonlocalMiB'):
            vals=[sum(v for k,v in s.get(field,{}).items() if k.startswith('obs-browser-page/')) for s in points
                  if any(k.startswith('obs-browser-page/') for k in s.get(field,{}))]
            windows[field]={'samples':len(vals),'median':median(vals) if vals else None,'peak':max(vals,default=None)}
        pictures={}
        for state in ('before','after','later'):
            s=pic[state]
            pictures[state]={'quiet':s['quiet'],'look':s['look'],'visibleHeads':sum(w['visible'] for w in s['walkers']),
                             'stillHeads':sum(w['still'] for w in s['walkers']),'visibleBubbles':len(s['bubbles']),'videos':s['videos']}
        frame_rows=visit['rows']
        rows.append({'label':tag,'matched':tag in matched,'crowd':brief['crowd'],'matchExclusion':brief['matchExclusion'],
                     'film':film,'boardPeakMiB':brief['boardPeakMiB'],'cefResidency':windows,'picture':pictures,
                     'directTransitionCheck':pic.get('transition'),'decoded':{k:v for k,v in decoded.items() if k!='lobbyFirstFrameMeanDeltas'},
                     'skipsInMeasuredWindows':{k:sum(r[k] for r in frame_rows) for k in ('renderSkips','renderTotal','outputSkips','outputTotal')}})
(root/'recording-evidence.json.gz').write_bytes(gzip.compress(json.dumps(rows,separators=(',',':'),allow_nan=False).encode(),mtime=0))
