"""Build compact owner-facing tables from accepted visits; keep raw profiles and recordings private."""
from pathlib import Path
from statistics import median
import gzip
import json

root = Path(__file__).resolve().parent
data = json.loads(gzip.decompress((root / 'counters.json.gz').read_bytes()))

def fmt(value):
    return '—' if value is None else f'{value:,.1f}'

def pair(values):
    return ' / '.join(fmt(x) for x in values)

def read(name):
    return json.loads((root / name).read_text(encoding='utf-8-sig'))

def table(header, rows):
    return '\n'.join(['| ' + ' | '.join(header) + ' |',
                      '| ' + ' | '.join('---' for _ in header) + ' |',
                      *['| ' + ' | '.join(str(v) for v in row) + ' |' for row in rows]])

labels = {'30':'Quiet 30', '60':'Quiet synced 60', 'unlimited':'Quiet uncapped',
          'real30':'Recording 30', 'realunlimited':'Recording uncapped'}
returns, memory, crowds, coverage = [], [], [], []
for leg, d in data.items():
    arms = [[v for v in d['visits'] if v['label'].endswith('-'+a)] for a in 'AB']
    matched = {tag for p in d['pairs'] for tag in p}
    for arm, visits in zip('AB', arms):
        counts = ', '.join(f"{v['label'].split('-')[1]}={v['crowd']:g}" for v in visits)
        crowds.append([labels[leg], arm, counts])
    for occasion in ('lobby return-cut', 'lobby long-return-cut'):
        values = [d['returns'].get(occasion+' '+a) for a in 'AB']
        if not all(values):
            continue
        for sample in ['All', 'Matched']:
            use = [v['matched'] if sample=='Matched' else v for v in values]
            returns.append([labels[leg], '≥605 s' if 'long' in occasion else '20 s', sample,
                            ' / '.join(str(v['n']) for v in use),
                            *[pair(v[k] for v in use) for k in ('median','p95','worst')]])
    settled = d['moments']['auditorium settled']
    board = [max((v['boardPeakMiB'] for v in arm if v['boardPeakMiB'] is not None),default=None) for arm in arms]
    memory.append([labels[leg], *[pair(v.get(k) for v in settled) for k in ('dedicated','local','nonlocal')],pair(board),
                   pair(6144-v if v is not None else None for v in board)])
    for a, arm in zip('AB', arms):
        accepted = [v for v in arm if v['label'] in matched]
        coverage.append([labels[leg], a, len(arm), len(accepted), sum(v['messages'] for v in arm),
                         sum(v['errors'] for v in arm), sum(v.get('gpuErrors') or 0 for v in arm)])

traces = []
for t in read('trace-counts.json'):
    c = t['counts']['lobby']
    traces.append([t['tag'], t['walkers'], fmt(t['gapMs']), fmt(t['afterMarkMs']),
                   c['GpuImageDecodeTaskImpl::RunOnWorkerThread'],c['GpuImageDecodeCache::DecodeImage'],
                   c['GpuImageDecodeCache::UploadImage'],c['RasterTask']])

photos = []
for leg in ('real30','realunlimited'):
    if leg not in data:
        continue
    for v in data[leg]['visits']:
        tag = v['label']
        pic = read(tag + '.picture.json')
        decoded = read(tag + '.decoded.json')
        first = {w['i']:w for w in pic['after']['walkers'] if w['visible']}
        later = {w['i']:w for w in pic['later']['walkers'] if w['visible']}
        joined = first.keys() & later.keys()
        walkers = sum(first[i]['pose'] != later[i]['pose'] for i in joined)
        animated = sum(first[i].get('anim') is not None and later[i].get('anim') is not None
                       and first[i]['anim'] != later[i]['anim'] for i in joined)
        frames = [b['frames']-a['frames'] for a,b in zip(pic['after']['videos'],pic['later']['videos'])]
        # Early runs located the final filter look. A leading interval is reliable only
        # when this edge also directly follows the last outgoing-room frame.
        initial = decoded['initialNearStaticMs']
        if not decoded.get('boundaryMethod') and decoded['betweenRooms']:
            initial = None
        photos.append([tag,fmt(initial),fmt(decoded['longestNearStaticMs']),
                       decoded['blackBetweenRooms'],len(first),walkers,animated,
                       ' / '.join(str(n) for n in frames),len(pic['after']['bubbles'])])

sections = [
    ('returns', ['Load and source rate','Off program','Selection','Visits A / B','Median A / B, ms','p95 A / B, ms','Worst A / B, ms'],returns),
    ('memory',['Load and source rate','Settled CEF dedicated A / B, MiB','Settled CEF local A / B, MiB','Settled CEF nonlocal A / B, MiB','Peak board A / B, MiB','Board headroom A / B, MiB'],memory),
    ('traces',['Probe','Walkers','Longest gap, ms','Gap start after mark, ms','Decode workers','Image decodes','Image uploads','Raster tasks'],traces),
    ('coverage',['Load and source rate','Arm','Visits','Matched visits','Incoming messages','Page errors','OBS GPU errors'],coverage),
    ('crowds',['Load and source rate','Arm','Visit number = median DOM walkers'],crowds),
    ('pictures',['Visit','Initial near-static, ms','Longest near-static, ms','Black frames at cut','Visible heads after return','Walkers moving','CSS emotes advancing','Loop / rain new frames','Visible bubbles'],photos),
]
for name, header, rows in sections:
    (root / ('summary-'+name+'.md')).write_text(table(header,rows)+'\n', encoding='utf-8')
