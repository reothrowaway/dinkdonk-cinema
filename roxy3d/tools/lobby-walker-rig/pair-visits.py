import json
import math
import re
import sys
from functools import lru_cache
from pathlib import Path
from statistics import median

root=Path(sys.argv[1])
def summary(rows):
    gaps=sorted(x for r in rows for x in r['gaps'])
    return {'fps':1000*sum(r['frames'] for r in rows)/sum(r['ms'] for r in rows),
            'p95':gaps[math.ceil(.95*len(gaps))-1],'max':gaps[-1]}

def visit(file):
    b=json.loads(file.read_text())
    lobby=[r for r in b['rows'] if r['room']=='lobby']
    return {'label':b['label'],'n':int(b['label'].split('-')[1]),'arm':b['arm'],
            'medianDom':median(r['pose']['walkers'] for r in lobby),
            'start':b['counts'],'end':b['endCounts'],'range':[min(r['pose']['walkers'] for r in lobby),max(r['pose']['walkers'] for r in lobby)],
            'messages':b['messages'],'errors':len(b['errors']),'moments':{
                k:summary([r for r in lobby if re.sub('-[1-4]$','',r['moment'])==k])
                for k in sorted({re.sub('-[1-4]$','',r['moment']) for r in lobby})}}

def match(aa,bb):
    # First maximize the number of comparable crowds, then minimize the summed
    # relative count difference. Break ties with distance in the run order.
    @lru_cache(None)
    def choose(i,used):
        if i==len(aa):return (0,0,0),()
        best=choose(i+1,used)
        for j,b in enumerate(bb):
            ratio=abs(aa[i]['medianDom']-b['medianDom'])/aa[i]['medianDom']
            if used&(1<<j) or ratio>.15:continue
            tail,edges=choose(i+1,used|(1<<j))
            score=tail[0]+1,tail[1]-ratio,tail[2]-abs(aa[i]['n']-b['n'])
            if score>best[0]:best=score,((aa[i]['label'],b['label']),)+edges
        return best
    return choose(0,0)[1]

result={}
for leg in ['30','60','unlimited','real30','realunlimited']:
    rows=[visit(f) for f in sorted(root.glob(leg+'-??-[AB].json'))]
    aa=[r for r in rows if r['arm']=='A'];bb=[r for r in rows if r['arm']=='B']
    if not aa or not bb:continue
    result[leg]={'visits':rows,'matched':match(aa,bb),'adjacent':[(rows[i]['label'],rows[i+1]['label']) for i in range(0,len(rows)-1,2)]}
(root/'pairs.json').write_text(json.dumps(result,indent=2))
