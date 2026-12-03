import {execFileSync} from 'node:child_process';
import {readFileSync, writeFileSync} from 'node:fs';
import {setTimeout as sleep} from 'node:timers/promises';
import {out,guard,page,socket,endpoint,cmd,state,until,url,follow} from './lobby-bake-rig.mjs';
import assert from 'node:assert/strict';
guard();
const obs=await socket('ws://127.0.0.1:18786',true);
assert.equal((await obs('GetSceneCollectionList')).currentSceneCollectionName,'A19');
const browser=await socket((await endpoint(18783,'/json/version')).webSocketDebuggerUrl);
const result=[];
try{
  await obs('SetCurrentProgramScene',{sceneName:'QA'});
  for(const [i,letter] of [...'ABBA'].entries()){
    const arm=Number(letter==='B'),u=url('lobby',arm)+'&residency='+i;
    await obs('SetInputSettings',{inputName:'page',inputSettings:{url:u,fps_custom:false,fps:60}});
    const p=await page(18783,u);
    try{
      await until(async()=>{const s=await p.ev(state);return s.items&&s.walkers>12&&s.base===3840&&s.baked===33*arm;},'valid residency sample');
      await cmd('lobby','director',{on:false});await cmd('lobby','zoom',{value:2.6});await cmd('lobby','wide');
      await sleep(5000);
      for(const moment of ['wide','follow']){
        if(moment==='follow'){
          for(let attempt=0;attempt<5;attempt++){await follow(p);await sleep(6000);if((await p.ev(state)).k>2.58)break;}
          assert((await p.ev(state)).k>2.58);
        }
        const procs=(await browser('SystemInfo.getProcessInfo')).processInfo;
        const obsPid=Number(readFileSync(out+'/portable.pid','utf8')),gpuPid=procs.find(p=>p.type==='GPU').id;
        const raw=out+'/residency-samples.jsonl';
        execFileSync(process.env.QA_PYTHON,['../standby-load/roxy3d/tools/real-load-residency.py',process.env.QA_LUID,raw,'--once'],{windowsHide:true});
        const entry=JSON.parse(readFileSync(raw,'utf8').trim().split('\n').at(-1)).MiB;
        const gpu=entry['obs-browser-page/'+gpuPid],total=Object.entries(entry).filter(([k])=>k==='obs64/'+obsPid || procs.some(p=>k==='obs-browser-page/'+p.id)).reduce((n,[k,v])=>n+v,0);
        result.push({i,arm,moment,state:await p.ev(state),gpu,total,obs:entry['obs64/'+obsPid]});
      }
    }finally{p.c.close();}
  }
  writeFileSync(out+'/residency.json',JSON.stringify(result,null,2));
}finally{browser.close();obs.close();}
