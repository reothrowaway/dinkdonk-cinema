"""Identify the moves containing the largest callback intervals in the timed visits."""
import json
import re
import sys
from pathlib import Path

root = Path(sys.argv[1])
columns = ['| Rate and load | Arm | Lobby moment | Longest interval | Visit and move | Intervals over 50 / 100 ms | Intervals sampled |',
           '|---|---|---|---:|---|---:|---:|']
for leg in ('30', '60', 'unlimited', 'real30', 'realunlimited'):
    for arm in 'AB':
        by_moment = {}
        for file in sorted(root.glob(f'{leg}-??-{arm}.json')):
            visit = json.loads(file.read_text())
            for row in visit['rows']:
                if row['room'] != 'lobby':
                    continue
                moment = re.sub(r'-[1-4]$', '', row['moment'])
                values = by_moment.setdefault(moment, {'max': -1, 'over50': 0, 'over100': 0, 'count': 0})
                for interval in row['gaps']:
                    values['count'] += 1
                    values['over50'] += interval > 50
                    values['over100'] += interval > 100
                    if interval > values['max']:
                        values.update(max=interval, visit=file.stem, move=row['moment'])
        for moment, value in by_moment.items():
            columns.append(f"| {leg} | {arm} | {moment} | {value['max']:.1f} ms | "
                           f"{value['visit']} / {value['move']} | {value['over50']} / {value['over100']} | {value['count']:,} |")
(root/'slow-frames.md').write_text('\n'.join(columns)+'\n', encoding='utf-8')
