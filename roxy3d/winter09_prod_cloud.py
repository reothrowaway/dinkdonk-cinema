"""Run, supervise and settle the single approved revision 09c allocation."""
import hashlib
import json
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path
import winter_launch26 as cloud

ART=Path(__file__).resolve().parent
WORK=ART/'xmas/prod09'
cloud.WORK=WORK;cloud.LEDGER=WORK/'allocation.json';cloud.NAME='dinkdonk-winter-09c-production'
BUDGET=8.;SPENT=2.41
BALANCE_GATE=5.;DISK=11*1024**3
def read(p):return json.loads(p.read_bytes())
def save(p,obj):p.write_text(json.dumps(obj,indent=2))
def usage():
    text=subprocess.check_output(['C:/Program Files/Git/bin/bash.exe',str(ART/'tools/codex-usage.sh')],text=True)
    return float(re.search(r'weekly used:\s*([\d.]+)',text)[1])

class Remote(cloud.Service):
    # Polling the same live machine occasionally encounters a transient SSH transport error.
    def ssh(self,pod,command,timeout=45,data=None):
        for attempt in range(3):
            try:return super().ssh(pod,command,timeout,data)
            except (RuntimeError,subprocess.TimeoutExpired):
                if attempt==2 or 'nohup' in command:raise
                time.sleep(2)

def settlement(api):
    user=api.api('user')
    state=dict(balance=user['clientBalance'],hourly=user['currentSpendPerHr'],pods=len(api.api('pod','list')),volumes=len(api.api('network-volume','list')))
    save(WORK/'settlement.json',state);print(state,flush=True)
    return state

class Monitor:
    def __init__(self):self.last=0;self.released=False
    def __call__(self,api,ident):
        if time.monotonic()-self.last<22:return
        self.last=time.monotonic()
        if usage()>=95:raise RuntimeError('Weekly usage reached its pause point')
        if shutil.disk_usage(WORK).free<DISK+155*1024**2:raise RuntimeError('Disk floor')
        state=read(cloud.LEDGER);elapsed=time.time()-state['start']
        if elapsed*state['rate']/3600>BUDGET-SPENT-.16:raise RuntimeError('Charge limit')
        cmd='cd '+cloud.BASE+' && { test ! -f CANARY || echo CANARY; ls issue-* 2>/dev/null || true; ls ok-* 2>/dev/null | wc -l; ls result/phase-*.png 2>/dev/null | wc -l; }'
        msg=api.ssh(ident,cmd);print(msg.strip().replace('\n',' '),flush=True)
        if 'issue-' in msg:
            print(api.ssh(ident,'cd '+cloud.BASE+' && tail -c 1000 statics.log phase-a.log phase-b.log depth-progress.log',timeout=30),flush=True)
        if 'CANARY' in msg and not (WORK/'canary.json').exists():
            for n in ('canary-east.png','canary-base.png','canary.json'):
                dst=WORK/n;api.copy(ident,dst,cloud.BASE+'/result/'+n)
                assert hashlib.sha256(dst.read_bytes()).hexdigest()==api.ssh(ident,'sha256sum '+cloud.BASE+'/result/'+n).split()[0]
            m=read(WORK/'canary.json')
            # Conservative single-worker exposure equivalents, including foreground/state passes.
            estimate=(85*m['native_phase_seconds']+elapsed+600)*state['rate']/3600
            save(WORK/'forecast.json',dict(native_seconds=m['native_phase_seconds'],rate=state['rate'],projected_charge=estimate,remaining_allowance=BUDGET-SPENT))
            print('Canary available; estimated charge',round(estimate,3),flush=True)
        if 'CANARY' in msg and not self.released and (WORK/'canary-approved.json').is_file():
            assert read(WORK/'canary-approved.json')['passed'] and read(WORK/'forecast.json')['projected_charge']<=BUDGET-SPENT
            api.ssh(ident,'touch '+cloud.BASE+'/RELEASE')
            self.released=True

def launch(api):
    assert usage()<95 and shutil.disk_usage(WORK).free>DISK+int(2.05*1024**3)
    draft=read(WORK/'preflight.json');assert draft['phases']==48 and draft['frames']>=480 and draft['dry_interior_max']==0
    assert (WORK/'cheap-full-length.mp4').is_file()
    before=settlement(api)
    if before['balance']<=BALANCE_GATE or before['pods'] or before['volumes'] or before['hourly']:raise RuntimeError('Allocation preconditions')
    names=('winter_final_archive26.py','winter_final_depth26.py','winter_final_light26.py','winter_worker26.sh',
           'winter_final_render26.py','winter_render26.py','winter_fix05.py','xmas_geometry26.py','winter_tree06.py',
           'winter_fixes07.py','winter_fixes08.py','winter_probe07.py','winter_mist26.py','winter09_prod_passes.py',
           'winter09_prod_slots.py','winter09_prod_nativecheck.py','winter09_prod_poll.py','render_pollscreen_prod01.py','winter09_sprites.py','winter09_scene.py','winter09_props.py')
    files={n:ART/n for n in names}
    files.update({'winter_final_worker26.sh':ART/'winter09_prod_worker.sh','final08.blend':WORK/'production.blend',
                  'poll-source.blend':cloud.LIVE/'roxy3d/lobby-items/lobby_items03.blend','poll.json':ART/'out10tpoll/manifest.json','festoon.json':WORK/'festoon.json',
                  'production.json':cloud.SOURCE/'production.json','manifest.json':ART/'out10t/manifest.json',
                  'render_mist.py':cloud.SOURCE.parent/'cache/brief50/render_mist.py',
                  'street-plan.json':cloud.LIVE/'roxy3d/rerender96/bundle96/bundle/pipe/production.json'})
    def limit(rate):return int(min(6*3600,(min(BUDGET-SPENT,before['balance']-1)-.28)*3600/(rate+.018)))
    cloud.launch(api,files,min_balance=BALANCE_GATE+.000001,final_seconds=limit,monitor=Monitor())
    for name in ('result.tar','canary-input.tar'):(WORK/name).unlink(missing_ok=True)
    root=WORK/'result'
    hashes={}
    for line in (root/'SHA256SUMS').read_text().splitlines():
        h,name=line.split('  ',1);p=(root/name).resolve()
        assert p.is_relative_to(root) and hashlib.sha256(p.read_bytes()).hexdigest()==h,name
        hashes[p.relative_to(root).as_posix()]=h
    assert set(hashes)=={f.relative_to(root).as_posix() for f in root.rglob('*') if f.is_file() and f.name!='SHA256SUMS'}
    after=settlement(api)
    assert not (after['hourly'] or after['pods'] or after['volumes'])
    save(WORK/'native-return.json',dict(files=len(hashes),list_sha256=hashlib.sha256((root/'SHA256SUMS').read_bytes()).hexdigest()))
if __name__=='__main__':
    api=Remote()
    if sys.argv[1:] == ['launch']:launch(api)
    elif sys.argv[1:]==['settlement']:settlement(api)
    else:raise SystemExit('Specify launch or settlement.')
