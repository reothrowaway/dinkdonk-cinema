import json
from pathlib import Path
from statistics import median
import sys

root=Path(sys.argv[1])
by_leg=json.loads((root/'pairs.json').read_text())
tables=['## Walker counts and paired results','',
'DOM counts include staff and the janitor. The first count is taken as the pages populate. The comparison uses the median DOM count across the measured lobby windows. The room roster counts registered chatters.','',
'| Leg | Median DOM A / B | Median registered, start A / B | Adjacent pairs over 15% | Matched pairs |','|---|---:|---:|---:|---:|']
rates=[]
for leg,p in by_leg.items():
    v={x['label']:x for x in p['visits']}
    aa=[x for x in v.values() if x['arm']=='A'];bb=[x for x in v.values() if x['arm']=='B']
    over=0
    for l,r in p['adjacent']:
        a,b=sorted([v[l],v[r]],key=lambda x:x['arm'])
        over+=abs(b['medianDom']-a['medianDom'])/a['medianDom']>.15
    tables.append(f"| {leg} | {median(x['medianDom'] for x in aa):g} / {median(x['medianDom'] for x in bb):g} | {median(x['start']['registered'] for x in aa):g} / {median(x['start']['registered'] for x in bb):g} | {over} / {len(p['adjacent'])} | {len(p['matched'])} |")
    for moment in ['settled','zoom-in','zoom-out','close-settled','return-cut','fly-through']:
        edges=p['matched']
        if not edges:continue
        a=[v[l]['moments'][moment] for l,r in edges]
        b=[v[r]['moments'][moment] for l,r in edges]
        delta=[100*(y['fps']/x['fps']-1) for x,y in zip(a,b)]
        worst=[y['max']-x['max'] for x,y in zip(a,b)]
        rates.append(f"| {leg} | {moment} | {len(edges)} | {median(delta):+.1f}% ({min(delta):+.1f} to {max(delta):+.1f}%) | {sum(g>0 for g in delta)} | {median(worst):+.1f} ms |")
tables.extend(['','All visits remain in the main timing tables. The comparison by walker count pairs each visit at most once within its leg, using a maximum 15% DOM count difference relative to A. It maximizes the number of pairs, then favors closer counts and closer run order.','',
'<details><summary>Matched visits and sensitivity by moment</summary>','',
'| Leg | Lobby moment | Pairs | Median B fps change (pair range) | Pairs with higher B fps | Median difference in longest interval (B minus A) |',
'|---|---|---:|---:|---:|---:|',*rates,'','</details>','',
'<details><summary>Counts for every visit</summary>','',
'| Visit | DOM at start / end | Median DOM in lobby windows (range) | Roster at start / end | Fresh messages received |','|---|---:|---:|---:|---:|'])
for p in by_leg.values():
    for x in p['visits']:
        tables.append(f"| {x['label']} | {x['start']['dom']} / {x['end']['dom']} | {x['medianDom']:g} ({x['range'][0]}–{x['range'][1]}) | {x['start']['registered']} / {x['end']['registered']} | {x['messages']} |")
tables+=['','</details>','']
(root/'paired.md').write_text('\n'.join(tables),encoding='utf-8')
