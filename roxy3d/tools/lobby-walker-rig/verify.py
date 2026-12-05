"""Verify the analysis inputs before reporting the A23 measurements."""
from pathlib import Path
import json
import sys

root=Path(sys.argv[1])
for leg,n in {'30':16,'60':8,'unlimited':16,'real30':8,'realunlimited':8}.items():
    actual=len(list(root.glob(leg+'-??-[AB].json')))
    assert actual>=n and actual%4==0,(leg,n,actual)
    n=actual
    for i in range(1,n+1):
        arm='ABBA'[(i-1)%4]
        label=f'{leg}-{i:02}-{arm}'
        d=json.loads((root/(label+'.json')).read_text())
        assert d['version']=='32.2.2' and d['messages']>0 and d['arm']==arm
        assert d['counts']['registered']>0 and d['endCounts']['registered']>0
        assert not d['errors'],(label,'console',d['errors'])
        rows={(r['room'],r['moment']):r for r in d['rows']}
        assert len(rows)==len(d['rows'])
        for room,number in [('lobby',4),('auditorium',2)]:
            for step in range(1,number+1):
                for direction in ['in','out']:
                    r=rows[room,f'zoom-{direction}-{step}']
                    assert r['frames']>0 and r['pose']['walkers']>=2
        assert rows['lobby','fly-through']['fly']['complete']
        assert rows['lobby','settled']['pose']['walkers']>6
        assert rows['auditorium','settled']['pose']['walkers']>=8
        assert ('auditorium','fade-down-zoom') in rows and ('auditorium','fade-up-wide') in rows
        for r in rows.values():
            assert r['frames']==len(r['gaps'])+1 and min(r['gaps'])>=0
            assert r['ms']>0 and r['end']>=r['start']
        if leg.startswith('real'):
            check=json.loads((root/(label+'.film.json')).read_text())
            assert check['vlcHook'] and check['decodePercent']>0 and check['recordedBytes']>0
            assert check['film']['visibleFraction']>.5 and check['film']['meanLumaChange']>0
    print(leg,n,'validated visits')
