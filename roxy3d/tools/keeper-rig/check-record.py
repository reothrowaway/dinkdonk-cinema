import argparse
import json
import os
import re
from pathlib import Path
from runpy import run_path
import statistics

parser=argparse.ArgumentParser()
parser.add_argument('label')
parser.add_argument('arm', choices=['32','33'])
parser.add_argument('--memory-pilot',action='store_true')
args=parser.parse_args()
out=Path(__file__).resolve().parent
records=[json.loads(line) for line in (out/'recordings.jsonl').read_text().splitlines()]
match=[r for r in records if r['label']==args.label]
assert len(match)==1
file=Path(match[0]['path']).resolve()
assert file.parent==(out/'recordings').resolve() and file.is_file()
assert file.suffix.lower() in ('.mp4','.mkv','.mov')
size=file.stat().st_size
assert size>0
logroot=Path('../standby/roxy3d/qa-night')/('obs-portable' if args.arm=='32' else 'obs33-portable')/'config/obs-studio/logs'
visit_path=out/(args.label+'.json')
log_name=json.loads(visit_path.read_text()).get('qaLog') if visit_path.is_file() else None
if log_name:assert re.fullmatch(r'[0-9 -]+\.txt',log_name)
log_path=logroot/log_name if log_name else max(logroot.glob('*.txt'),key=lambda p:p.stat().st_mtime)
log=log_path.read_text(encoding='utf-8-sig',errors='replace')
expected='memory capture successful' if args.memory_pilot else 'texture capture successful'
hooks=[l for l in log.splitlines() if "[game-capture: 'Game Capture']" in l and expected in l]
assert hooks, 'No successful VLC Game Capture hook in this launch'
encoder_lines=re.findall(r"\[(?:obs-nvenc|jim-nvenc): '[^']+'\] settings:",log,re.I)
assert encoder_lines and '==== Recording Start' in log, 'NVENC initialization for this recording is unverified'
if args.label.startswith('trace-'):
    windows=json.loads((out/args.label/'windows.json').read_text()).values()
    start=min(w['startWall'] for w in windows)
    end=max(w['endWall'] for w in windows)
    motion=None
else:
    data=json.loads((out/(args.label+'.json')).read_text())
    ff=Path('../standby-obs33/roxy3d/qa-night/a22/ffmpeg-qa.exe').resolve()
    compare=run_path('../standby-load/roxy3d/tools/real-load-film.py')['compare_pair']
    samples=data['film']
    checks=[compare(str(ff),file,samples[i:i+2])[0] for i in range(0,len(samples),2)]
    motion=next((m for m in checks if m['visibleFraction']>.5 and m['meanLumaChange']>0),checks[0])
    assert motion['visibleFraction']>.5 and motion['meanLumaChange']>0, str(motion)
    start,end=data['start'],data['end']
decoder=[]
for line in (out/'telemetry.jsonl').open():
    if not line.endswith('\n'):continue
    r=json.loads(line)
    if start<=r['wall']<=end:
        rows=[p for p in r['processes'].values() if p['role']=='vlc.exe']
        decoder.extend(p['engines'].get('videodecode',0) for p in rows)
assert decoder and statistics.mean(decoder)>0, 'VLC hardware decode unverified'
summary={'recordedBytes':size,'vlcHook':True,'nvenc':encoder_lines[-1],'decodePercent':statistics.mean(decoder),'decodeSamples':len(decoder),'film':motion}
if (out/(args.label+'.picture.json')).exists():
    review=run_path(str(out/'decode-return.py'))['review']
    review(out,file,args.label,ff)
(out/(args.label+'.film.json')).write_text(json.dumps(summary,indent=2))
file.unlink()
print(args.label,summary,'recording deleted')
