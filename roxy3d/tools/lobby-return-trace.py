"""Summarize Chromium tasks inside the longest measured lobby frame gap.

Input is the trace-* output of lobby-return.mjs. Keep raw CDP data local.
Durations for different threads run concurrently. Nested spans do not add.
"""
import collections
import gzip
import json
import pathlib
import sys


def clipped_union(spans, start, end):
    total = 0
    last = start
    for lo, hi in sorted(spans):
        hi = min(end, hi)
        total += max(0, hi - max(lo, last))
        last = max(last, hi)
    return round(total / 1000, 2)


def analyze(data_file, visit, stage, windows_names, samples):
    with gzip.open(data_file, 'rt', encoding='utf-8') as stream:
        events = json.load(stream)
    burst = visit[stage]
    marks = [e for e in events if e['name'] == 'TimeStamp']
    start = next(e for e in marks if e.get('args', {}).get('data', {}).get('message') == 'A17-start')
    stop = next(e for e in marks if e.get('args', {}).get('data', {}).get('message') == 'A17-end')
    frames = sorted(e['ts'] for e in marks if e.get('args', {}).get('data', {}).get('message') == 'A17-frame' and start['ts'] < e['ts'] < stop['ts'])
    assert len(frames) == len(burst['ticks']), (data_file, len(frames), len(burst['ticks']))
    index = burst['from']
    lo = start['ts'] if index == -1 else frames[index]
    hi = frames[index + 1]
    assert abs((hi - lo) / 1000 - burst['longest']) < 2
    process = {e['pid']:e['args']['name'] for e in events if e['name'] == 'process_name'}
    names = {(e['pid'], e['tid']):e['args']['name'] for e in events if e['name'] == 'thread_name'}
    spans = collections.defaultdict(list)
    thread_spans = collections.defaultdict(list)
    counts = collections.Counter()
    raster_cpu = 0
    for e in events:
        if e['ph'] != 'X' or e['ts'] >= hi or e['ts'] + e.get('dur', 0) <= lo:
            continue
        pid, tid = e['pid'], e['tid']
        role = 'lobby' if pid == start['pid'] else process.get(pid, str(pid))
        thread = names.get((pid, tid),str(tid))
        key = (role, thread, tid)
        span = (e['ts'], e['ts'] + e['dur'])
        thread_spans[key].append(span)
        spans[key + (e['name'],)].append(span)
        counts[role, e['name']] += 1
        if role == 'lobby' and e['name'] == 'RasterTask' and e.get('dur'):
            overlap = min(hi,span[1])-max(lo,span[0])
            raster_cpu += e.get('tdur',0)*overlap/e['dur']/1000
    def top(groups, n):
        ranked = sorted(((clipped_union(v,lo,hi), list(k)) for k,v in groups.items()),reverse=True)
        return [(key, ms) for ms,key in ranked[:n]]
    previous = {p['id']:p for p in burst['pre']}
    scheduled = collections.Counter()
    for p in burst['post']:
        if p['id'] not in previous:
            continue
        old = previous[p['id']]
        role = 'lobby' if p['id'] == start['pid'] else process.get(p['id'],p['name'])
        scheduled[role] += p['cpu'] - old['cpu']
        for tid, cpu in p['threads'].items():
            desc = windows_names.get(f"{p['id']}/{tid}", names.get((p['id'],int(tid)), ''))
            if desc and tid in old['threads']:
                scheduled[role + '/' + desc] += cpu - old['threads'][tid]
    boundaries = [burst['wall']+(t-start['ts'])/1000 for t in (lo,hi)]
    near = [min(samples,key=lambda s:abs(s[0]-t)) for t in boundaries]
    gap_cpu = {}
    for key, before in near[0][1].items():
        after = near[1][1].get(key)
        if before is None or after is None:
            continue
        pid = int(key.split('/')[0])
        role = 'lobby' if pid==start['pid'] else process.get(pid,str(pid))
        desc = windows_names.get(key,'entire process')
        gap_cpu[f'{role}/{desc}/{key}'] = round(after-before,2)
    return dict(arm=visit['arm'],stage=stage,index=visit['index'],gapMs=burst['longest'],
                offsetMs=(lo-start['ts'])/1000, firstMs=burst['first'],
                threads=top(thread_spans,15),tasks=top(spans,100),
                gapCpuMs=gap_cpu, rasterCpuMs=round(raster_cpu,2),
                sampleSkewMs=[round(s[0]-t,2) for s,t in zip(near,boundaries)],
                lobbyCounts={k:n for (role,k),n in counts.items() if role=='lobby'},
                cpuWindowMs=burst['end']-burst['start'],cpuMs=scheduled)


if __name__ == '__main__':
    source = pathlib.Path(sys.argv[1])
    data = json.loads(source.read_text())
    names = json.loads((source.parent/'thread-names.json').read_text(encoding='utf-8-sig'))
    samples = [json.loads(row) for row in source.with_name(source.stem+'-cpu.jsonl').read_text().splitlines()]
    summaries = []
    for visit in data['visits']:
        for stage in ['warm','cut']:
            if stage in visit:
                trace = source.with_name(f"{source.stem}-{visit['index']}-{stage}.json.gz")
                summaries.append(analyze(trace,visit,stage,names,samples))
    print(json.dumps(summaries))
