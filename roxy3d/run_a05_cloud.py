"""Run one A05 archive through the existing multi-pod helper and its independent watchdog."""
import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument('art_root', type=Path)
parser.add_argument('job', choices=['drafts', 'fly-final', 'shots-final'])
parser.add_argument('--attempt', type=int, default=1)
args = parser.parse_args()
root = args.art_root.resolve()
logs = root / 'qa-night/videos-29nov'
rpc = root.parent / 'tools/runpodctl/runpodctl.exe'
env = dict(os.environ, RUNPOD_NO_UPDATE_CHECK='1', PYTHONDONTWRITEBYTECODE='1')


def api(*arguments):
    reply = subprocess.run([rpc, *arguments, '-o', 'json'], capture_output=True, env=env)
    if reply.returncode:
        raise RuntimeError('RunPod lookup failed: ' + ' '.join(arguments[:2]))
    return json.loads(reply.stdout)


folder, archive, pods, hours, allowance = {
    'drafts': ('fly/v11', 'a05-drafts.tar.gz', 2, .93, 2.00),
    'fly-final': ('fly/v11', 'roxy-cloud-bundle-a05.tar.gz', 4, 1.15, 4.75),
    'shots-final': ('aud111', 'roxy-cloud-bundle-a05.tar.gz', 3, .94, 3.25),
}[args.job]
tag = args.job if args.attempt == 1 else f'{args.job}-attempt{args.attempt}'
state = logs / (tag + '-state.json')
book = logs / (tag + '-billing.json')
if book.exists() or state.exists():
    raise RuntimeError('This job has an existing billing record or state. Inspect it before any retry.')
balance = float(api('user')['clientBalance'])
if balance < 5:
    raise RuntimeError('RunPod credit guard requires $5 before launch.')
gpu_names = ['NVIDIA GeForce RTX 4090', 'NVIDIA RTX A6000', 'NVIDIA A40', 'NVIDIA GeForce RTX 3090']
offers = {row['gpuId']: row for row in api('gpu', 'list')}
# Reserve enough for storage, teardown and the interval between billing and
# the watchdog. The helper ranks available centers across eligible GPU types.
eligible = [gpu for gpu in gpu_names if gpu in offers and offers[gpu].get('secureCloud')
            and 0 < float(offers[gpu]['securePricePerHr']) <= .90
            and pods * hours * float(offers[gpu]['securePricePerHr']) + .25 <= allowance]
if not eligible:
    raise RuntimeError('No listed secure GPU meets the rate and elapsed-time budget.')
if args.attempt > 1:
    if args.job != 'drafts':
        raise RuntimeError('Review cumulative final spend before retrying a final.')
    old = [json.loads(path.read_bytes()) for path in logs.glob('drafts*-billing.json')]
    if len(old) != args.attempt-1 or any('spend' not in job for job in old):
        raise RuntimeError('Prior draft billing is incomplete.')
    remaining = allowance - sum(max(0, job['spend']) for job in old)
    hours = min(hours, (remaining-.25)/(pods*max(float(offers[gpu]['securePricePerHr']) for gpu in eligible)))
    if hours <= .1:
        raise RuntimeError('Insufficient remaining draft allowance.')
if not (root / folder / archive).is_file():
    raise FileNotFoundError(archive)
env.update(ARCHIVE=str(root / folder / archive), OUTDIR=str(root / folder / ('cloud-' + args.job)),
           MULTI_STATE=str(state), PODS=str(pods), WORKERS='auto', MAX_WORKERS='4',
           GPU_HOURLY_ESTIMATE='.90', GPUS=','.join(eligible), MAX_HOURS=str(hours),
           BOOT_MIN='8', TOPUP_SECONDS='60', ESTIMATE_HOURS='.5', CHUNK='8',
           FLY_MODE='draft' if args.job == 'drafts' else 'final', FRAMES='')
env.pop('PIN_DC', None)
env.pop('MULTI_RESUME', None)
env.pop('DRY_RUN', None)
baseline = {'pod': [p['id'] for p in api('pod', 'list')],
            'volume': [v['id'] for v in api('network-volume', 'list')]}
record = {'opening': balance, 'baseline': baseline, 'job': args.job,
          'rates': {gpu: offers[gpu]['securePricePerHr'] for gpu in eligible}}
book.write_text(json.dumps(record, indent=2))
print('Starting', args.job, 'with', pods, 'pods, up to four workers per GPU', flush=True)
# This helper keeps its download and controller log beside its own scripts.
# Run exact copies inside this job's output area to leave cloud/ read-only.
runner = logs / 'cloud-helper'
runner.mkdir(exist_ok=True)
for name in ['cloud-render.sh', 'cloud-multi.sh', 'multi.py', 'multi_queue.py',
             'multi_boot.sh', 'multi_blender.py', 'multi_launch.sh', 'multi_supervisor.py']:
    shutil.copyfile(root / 'cloud' / name, runner / name)
env['MULTI_RPC'] = str(rpc)
env['MULTI_PYTHON'] = sys.executable
helper = runner / 'cloud-render.sh'
bash = Path(os.environ.get('PROGRAMFILES', 'C:/Program Files')) / 'Git/bin/bash.exe'
try:
    subprocess.run([bash, helper.as_posix(), 'multi'], cwd=root, env=env, check=True)
finally:
    record['closing'] = float(api('user')['clientBalance'])
    record['spend'] = round(balance - record['closing'], 6)
    record['remaining_pods'] = [p['id'] for p in api('pod', 'list') if p['id'] not in baseline['pod']]
    record['remaining_volumes'] = [v['id'] for v in api('network-volume', 'list') if v['id'] not in baseline['volume']]
    book.write_text(json.dumps(record, indent=2))
    print('Balance change USD', record['spend'], 'new pods/volumes still listed:',
          len(record['remaining_pods']), len(record['remaining_volumes']), flush=True)
