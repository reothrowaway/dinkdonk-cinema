"""Allocate one guarded Step A review job and collect only the registered native crops."""
import argparse
import json
import shutil
import sys
from pathlib import Path
import winter_launch26 as cloud

ART=Path(__file__).resolve().parent
OUT=ART/'xmas'/'fixes05'

def run():
    ap=argparse.ArgumentParser()
    ap.add_argument('action',choices=['crops','cleanup','settlement'])
    ap.add_argument('--revision',type=int,default=1)
    ap.add_argument('--tree06',action='store_true',help='Only the replacement fir and its base lighting.')
    ap.add_argument('--fixes07',action='store_true')
    ap.add_argument('--fixes08',action='store_true')
    ap.add_argument('--probe',action='store_true',help='Identify actual scene surfaces at the reported camera pixels.')
    args=ap.parse_args()
    max_revision=5 if args.fixes08 else 4 if args.fixes07 else 3
    if not 1<=args.revision<=max_revision:raise ValueError('Unknown crop revision')
    if args.probe and not args.fixes07:ap.error('--probe is for the revision 07 review')
    folder=(ART/'xmas/fixes08' if args.fixes08 else ART/'xmas/fixes07' if args.fixes07 else ART/'xmas/tree06' if args.tree06 else OUT)/('probe' if args.probe else 'pass'+str(args.revision))
    folder.mkdir(exist_ok=True,parents=True)
    cloud.WORK=folder
    suffix=folder.name if args.fixes07 else str(args.revision)
    cloud.NAME='dinkdonk-christmas26-'+folder.parent.name+'-'+suffix
    cloud.LEDGER=folder/'allocation.json'
    api=cloud.Service()
    if args.action=='cleanup':
        cloud.close(api,json.loads(cloud.LEDGER.read_bytes()))
        return
    if args.action=='settlement':
        account=api.api('user')
        report=dict(balance=account['clientBalance'],hourly=account['currentSpendPerHr'],
                    pods=len(api.api('pod','list')),volumes=len(api.api('network-volume','list')))
        print(json.dumps(report))
        (folder/'settlement.json').write_text(json.dumps(report,indent=2))
        return
    if shutil.disk_usage(ART).free<11*1024**3+245*1024**2:raise RuntimeError('Keep C: above 11 GiB')
    files={n:ART/n for n in ('winter_fix05.py','xmas_geometry26.py','winter_render26.py','winter_worker26.sh')}
    files.update({'winter.blend':ART/'xmas/tree04/winter-full-tree.blend',
                  'production.json':cloud.SOURCE/'production.json'})
    if args.tree06:
        files.update({'winter_tree06.py':ART/'winter_tree06.py','spruce-dye.png':ART/'xmas/tree06/spruce-dye.png'})
    if args.fixes07:
        files.update({'winter_tree06.py':ART/'winter_tree06.py','spruce-dye.png':ART/'xmas/tree06/spruce-dye.png',
                      'contract.json':ART/'xmas/tree06/wiring.json','winter_probe07.py':ART/'winter_probe07.py'})
        if not args.probe:
            files['winter_fixes07.py']=ART/'winter_fixes07.py'
            files['powder07.png']=ART/'xmas/fixes07/powder07.png'
    if args.fixes08:
        from winter_review08 import prepare_inputs
        files.update(prepare_inputs(ART,folder))
    # A full watchdog interval at the maximum selectable price costs less than $1.30.
    # Include every earlier makeover charge and the owner's separate balance reserve.
    canary=json.loads((ART/'xmas/canary/recovery-settlement.json').read_bytes())
    ledger=json.loads((ART/'xmas/tree04/cloud/ledger.json').read_bytes())
    baseline=canary['balance']+ledger['total_makeover']
    floor=max(1.,baseline-8)+1.4
    try:
        cloud.launch(api,files,min_balance=floor,fix_crops=not args.tree06,tree_crops=args.tree06)
        if args.fixes08 and not (folder/'result/measurements.json').exists():
            raise RuntimeError('Native crops recovered; check result/assembly.log before using the review sheet')
    finally:
        if cloud.LEDGER.exists() and json.loads(cloud.LEDGER.read_bytes()).get('returned'):
            for n in ('result.tar','canary-input.tar'):(folder/n).unlink(missing_ok=True)

if __name__=='__main__':run()
