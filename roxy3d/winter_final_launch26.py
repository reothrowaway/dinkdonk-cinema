"""Supervise the single approved step B pod, preserve early outputs, and enforce the spend/disk gates."""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import time
from pathlib import Path

import winter_launch26 as cloud

ART=Path(__file__).resolve().parent
WORK=ART/'xmas/final26'
DISK_FLOOR=11*1024**3


class Monitor:
    def __init__(self):
        self.last=0

    def __call__(self,api,ident):
        if time.monotonic()-self.last<85:return
        self.last=time.monotonic()
        usage=subprocess.check_output(['C:/Program Files/Git/bin/bash.exe',str(ART/'tools/codex-usage.sh')],text=True)
        match=re.search(r'weekly used:\s*([\d.]+)',usage)
        if not match:raise RuntimeError('Could not measure weekly usage')
        used=float(match.group(1))
        listing=api.ssh(ident,'cd '+cloud.BASE+' && find result -type f -mmin +0.3 -printf "%s %p\\n" 2>/dev/null || true',timeout=25)
        entries=[line.split(' ',1) for line in listing.splitlines() if re.fullmatch(r'\d+ result/[\w./@-]+',line)]
        print('Completed files:',len(entries),'weekly used:',used,flush=True)
        for size,name in entries:
            if '..' in Path(name).parts:raise ValueError(name)
            dest=WORK/name
            if dest.is_file() and dest.stat().st_size==int(size):continue
            if shutil.disk_usage(WORK).free<DISK_FLOOR+int(size)+120*1024**2:raise RuntimeError('Local disk floor')
            dest.parent.mkdir(exist_ok=True,parents=True)
            partial=dest.with_suffix(dest.suffix+'.partial')
            api.copy(ident,partial,cloud.BASE+'/'+name)
            if partial.stat().st_size!=int(size):continue
            partial.replace(dest)
        # The worker compares these local digests to its independently signed results.
        # An absent or older acknowledgement simply makes the return archive larger.
        known={}
        for size,name in entries:
            dest=WORK/name
            if dest.is_file() and dest.stat().st_size==int(size) and dest.name!='SHA256SUMS':
                key=dest.relative_to(WORK/'result').as_posix()
                known[key]=hashlib.sha256(dest.read_bytes()).hexdigest()
        receipt=WORK/'mirror-hashes.json'
        receipt.write_text(json.dumps(known),encoding='ascii')
        try:
            api.copy(ident,receipt,cloud.BASE+'/mirror-hashes.tmp',True)
            api.ssh(ident,'cd '+cloud.BASE+' && mv mirror-hashes.tmp mirror-hashes.json',timeout=25)
        except (RuntimeError,subprocess.TimeoutExpired):
            print('Mirror acknowledgement deferred; completed native files remain on the pod.',flush=True)
        if used>=95:raise RuntimeError('Weekly usage pause; completed native captures downloaded')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['launch','settlement'])
    args=parser.parse_args()
    WORK.mkdir(exist_ok=True,parents=True)
    cloud.WORK=WORK;cloud.LEDGER=WORK/'allocation.json';cloud.NAME='dinkdonk-winter26-final08'
    api=cloud.Service()
    account=api.api('user')
    if args.action=='settlement':
        result=dict(balance=account['clientBalance'],hourly=account['currentSpendPerHr'],
                    pods=len(api.api('pod','list')),volumes=len(api.api('network-volume','list')))
        (WORK/'settlement.json').write_text(json.dumps(result,indent=2));print(result);return
    if shutil.disk_usage(WORK).free<DISK_FLOOR+2*1024**3:raise RuntimeError('Insufficient download space')
    baseline=json.loads((ART/'xmas/canary/recovery-settlement.json').read_bytes())['balance']
    baseline+=json.loads((ART/'xmas/tree04/cloud/ledger.json').read_bytes())['total_makeover']
    minimum=max(1.,baseline-8)
    room=account['clientBalance']-minimum
    hard_seconds=int((room-.14)*3600/1.4)
    if hard_seconds<3600:raise ValueError('Insufficient final allocation headroom')
    files={n:ART/n for n in ('winter_final_worker26.sh','winter_final_archive26.py','winter_final_depth26.py','winter_final_light26.py','winter_worker26.sh','winter_final_render26.py','winter_render26.py',
                             'winter_fix05.py','xmas_geometry26.py','winter_tree06.py','winter_fixes07.py','winter_fixes08.py',
                             'winter_probe07.py','winter_mist26.py')}
    files.update({'winter.blend':ART/'xmas/tree04/winter-full-tree.blend','fir07.blend':ART/'xmas/fixes07/pass4/result/fir06.blend',
                  'shelter-uv.npz':ART/'xmas/fixes08/shelter-uv.npz','manifest.json':ART/'out10t/manifest.json',
                  'render_mist.py':cloud.SOURCE.parent/'cache/brief50/render_mist.py','production.json':cloud.SOURCE/'production.json',
                  'street-plan.json':cloud.LIVE/'roxy3d/rerender96/bundle96/bundle/pipe/production.json'})
    print('Opening balance',account['clientBalance'],'makeover allowance',room,'watchdog seconds',hard_seconds,flush=True)
    cloud.launch(api,files,min_balance=minimum+.14,final_seconds=hard_seconds,monitor=Monitor())
    for name in ('result.tar','canary-input.tar'):(WORK/name).unlink(missing_ok=True)
    root=WORK/'result'
    for row in (root/'SHA256SUMS').read_text().splitlines():
        digest,name=row.split('  ',1)
        if hashlib.sha256((root/name).read_bytes()).hexdigest()!=digest:raise ValueError(name)
    if (root/'INCOMPLETE').exists():raise RuntimeError('Some workers reported incomplete results')
    print('Native result digests verified',flush=True)

if __name__=='__main__':main()
