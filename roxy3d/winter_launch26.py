"""Run one guarded allocation for a canary, a review crop or the explicitly selected final worker."""
import hashlib,io,json,os,subprocess,sys,tarfile,time
from pathlib import Path
ART=Path(__file__).resolve().parent
WORK=ART/'xmas'/'canary'
LIVE=ART.parents[1]/'standby'
SOURCE=LIVE/'roxy3d/lobby104/bundle104/bundle/pipe'
sys.dont_write_bytecode=True
sys.path.insert(0,str(LIVE/'roxy3d/cloud'))
import multi
os.environ.update(MULTI_RPC=str(LIVE/'tools/runpodctl/runpodctl.exe'),RUNPOD_NO_UPDATE_CHECK='1')
LEDGER=WORK/'allocation.json'
NAME='dinkdonk-christmas26-canary-20261205'
BASE='/workspace/christmas26'

class Service(multi.Provider):
    def ssh_args(self,pod,scp=False):
        args,host=super().ssh_args(pod,scp)
        args[0]='C:/Program Files/Git/usr/bin/'+args[0]+'.exe'
        args[1:1]=['-F','/dev/null','-o','GlobalKnownHostsFile=/dev/null','-o','UpdateHostKeys=no',
                   '-o','UserKnownHostsFile='+str(WORK/'hosts').replace(chr(92),'/')]
        return args,host

def record(s):
    tmp=LEDGER.with_suffix('.tmp')
    tmp.write_text(json.dumps(s,indent=2));tmp.replace(LEDGER)

def package(inputs=None):
    inputs=inputs or {'winter.blend':WORK/'winter.blend','production.json':SOURCE/'production.json',
            'manifest.json':ART/'out10t/manifest.json','winter_render26.py':ART/'winter_render26.py',
            'street-plan.json':LIVE/'roxy3d/rerender96/bundle96/bundle/pipe/production.json',
            'winter_worker26.sh':ART/'winter_worker26.sh'}
    bundle=WORK/'canary-input.tar'
    with tarfile.open(bundle,'w') as archive:
        hashes=[]
        for name,path in inputs.items():
            hashes.append(hashlib.sha256(path.read_bytes()).hexdigest()+'  '+name)
            archive.add(path,arcname=name,recursive=False)
        data=('\n'.join(hashes)+'\n').encode()
        info=tarfile.TarInfo('INPUTS.sha256');info.size=len(data);archive.addfile(info,io.BytesIO(data))
    return bundle

def close(api,s):
    for obj in api.api('pod','list'):
        if obj['name']==NAME and (not s.get('pod') or obj['id']==s['pod']):
            api.api('pod','delete',obj['id'])
    for _ in range(10):
        left=[o for o in api.api('pod','list') if o['name']==NAME]
        if not left:break
        time.sleep(2)
    if left:raise RuntimeError('Canary pod deletion unconfirmed')
    if any(v['name']==NAME for v in api.api('network-volume','list')):raise RuntimeError('Unexpected named volume')
    acct=api.api('user')
    s.update(closed=time.time(),closing_balance=acct['clientBalance'],account_hourly=acct['currentSpendPerHr'],pods_left=0,volumes_left=0);record(s)
    print('Render pod deleted; closing balance',s['closing_balance'],'account rate',s['account_hourly'],flush=True)

def launch(api,inputs=None,min_balance=5,fix_crops=False,tree_crops=False,final_seconds=0,monitor=None):
    if LEDGER.exists():raise RuntimeError('Launch 1 already has a receipt. Use cleanup or inspect it.')
    if any(o['name']==NAME for o in api.api('pod','list')):raise RuntimeError('Named job already exists')
    bundle=package(inputs)
    acct=api.api('user')
    if acct['clientBalance']<min_balance or acct['currentSpendPerHr']:raise RuntimeError('Balance or simultaneous billing changed')
    rates={v['gpuId']:float(v['securePricePerHr']) for v in api.api('gpu','list') if v.get('securePricePerHr')}
    gpus=[g for g in ['NVIDIA GeForce RTX 4090','NVIDIA L40S','NVIDIA GeForce RTX 5090','NVIDIA A40','NVIDIA RTX A6000'] if 0<rates.get(g,0)<=1.4]
    stock=api.api('datacenter','list')
    grades={(d['id'],a['gpuId']):{'high':3,'medium':2,'low':1}.get(str(a.get('stockStatus')).lower(),0) for d in stock for a in d.get('gpuAvailability',[])}
    pairs=[(dc,g) for dc,gs in multi.rank_centers(stock,gpus,1) for g in gs]
    pairs.sort(key=lambda pair:-grades[pair])
    s={'opening_balance':acct['clientBalance'],'attempt':time.time()};record(s)
    try:
        for dc,g in pairs:
            s.update(dc=dc,gpu=g,rate=rates[g]);record(s)
            deadline=final_seconds(rates[g]) if callable(final_seconds) else final_seconds
            try:
                reply=api.api('pod','create','--name',NAME,'--image','runpod/base:0.7.0-ubuntu2004','--gpu-id',g,
                        '--cloud-type','SECURE','--gpu-count','1','--ports','22/tcp','--data-center-ids',dc,
                        '--volume-in-gb','0','--container-disk-in-gb','20','--env',json.dumps({
                        'NVIDIA_DRIVER_CAPABILITIES':'all','MULTI_ROOT':BASE,'HARD_SECONDS':str(deadline or 3300),'STARTUP_SECONDS':str(deadline or 3300)}),
                        '--docker-args',multi.bootstrap_command())
            except multi.CapacityUnavailable:continue
            pod=reply.get('pod',reply);s.update(pod=pod['id'],start=time.time(),rate=pod.get('costPerHr') or rates[g]);record(s);break
        if not s.get('pod'):raise RuntimeError('Advertised stock unavailable')
        ident=s['pod']
        for _ in range(45):
            try:api.ssh(ident,'test -s /workspace/multi75/GUARD && mkdir -p '+BASE,timeout=12);break
            except (RuntimeError,subprocess.TimeoutExpired):time.sleep(3)
        else:raise RuntimeError('SSH watchdog startup timed out')
        api.copy(ident,bundle,BASE+'/inputs.tar',True)
        worker='bash winter_worker26.sh'+(' final' if final_seconds else ' tree-crops' if tree_crops else ' fix-crops' if fix_crops else '')
        api.ssh(ident,'cd '+BASE+' && tar xf inputs.tar && sha256sum --quiet -c INPUTS.sha256 && (nohup '+worker+' >worker.log 2>&1 </dev/null &)',timeout=45)
        while time.time()-s['start']<(deadline-180 if final_seconds else 3000):
            if monitor:monitor(api,ident)
            progress=api.ssh(ident,'cd '+BASE+'; if test -f DONE; then echo DONE; elif test -f FAILED; then tail -c 1200 worker.log; echo FAILED; else tail -c 350 worker.log; fi',timeout=40)
            print(progress.strip(),flush=True)
            if progress.strip().endswith('FAILED'):raise RuntimeError('Render worker failed')
            if progress.strip()=='DONE':break
            time.sleep(15)
        else:raise RuntimeError('Render allocation reached its deadline')
        if final_seconds:
            size=int(api.ssh(ident,'stat -c %s '+BASE+'/result.tar').strip())
            import shutil
            if shutil.disk_usage(WORK).free < 11*1024**3+2*size+100*1024**2:raise RuntimeError('Archive would cross the local disk floor')
        dest=WORK/'result.tar';api.copy(ident,dest,BASE+'/result.tar')
        if hashlib.sha256(dest.read_bytes()).hexdigest()!=api.ssh(ident,'sha256sum '+BASE+'/result.tar').split()[0]:raise RuntimeError('Download checksum mismatch')
        with tarfile.open(dest) as bundle_result:bundle_result.extractall(WORK,filter='data')
        s['returned']=True;record(s)
    finally:close(api,s)

if __name__=='__main__':
    service=Service()
    if sys.argv[1:] == ['--cleanup']:close(service,json.loads(LEDGER.read_bytes()))
    elif sys.argv[1:]==['--launch-one']:launch(service)
    elif sys.argv[1:] in (['--replace-failed-canary'],['--cleanup-replacement']):
        previous=json.loads(LEDGER.read_bytes())
        if not previous.get('closed') or previous.get('returned') or previous.get('pods_left')!=0:
            raise RuntimeError('Previous canary is open or already delivered')
        NAME+='-r1';LEDGER=WORK/'allocation-recovery.json'
        if sys.argv[1]=='--cleanup-replacement':close(service,json.loads(LEDGER.read_bytes()))
        else:launch(service)
    else:raise SystemExit('Specify --launch-one, --cleanup or an authorized --replace-failed-canary.')
