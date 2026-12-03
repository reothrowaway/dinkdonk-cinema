// Run one portable leg after setting the job board to TIMING. All endpoints are isolated.
import assert from 'node:assert/strict';
import { writeFileSync, existsSync, mkdtempSync, openSync, closeSync } from 'node:fs';
import { spawn } from 'node:child_process';
import { createInterface } from 'node:readline';
import { setTimeout as sleep } from 'node:timers/promises';
import path from 'node:path';
import os from 'node:os';
import { out, guard, until, socket, endpoint, page, url, cmd, state, trace, follow } from './lobby-bake-rig.mjs';

const mode=process.argv[2], unlimited=['edge','stress'].includes(mode);
assert(['30','60','edge','stress'].includes(mode));
const python=path.join(process.env.USERPROFILE,'.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe');
const children=[], sockets=[];
let edge, messages=0, relay;
const clock=spawn(python,['-u','roxy3d/tools/lobby-bake-clock.py'],{windowsHide:true,stdio:['pipe','pipe','inherit']});
children.push(clock);
const clockLines=createInterface({input:clock.stdout})[Symbol.asyncIterator]();
const use=c=>{sockets.push(c);return c;};
const scene=(obs,room)=>obs('SetCurrentProgramScene',{sceneName:room==='lobby'?'QA':'DinkDonk Cinema'});
const tracking=`window.a19=[];cancelAnimationFrame(window.a19frame);window.a19frame=requestAnimationFrame(function tick(){a19.push(performance.now());window.a19frame=requestAnimationFrame(tick)})`;
async function ready(p,arm) {
  return until(async()=>{const s=await p.ev(state);return s.w===2560&&s.h===1440&&s.base===3840&&s.walkers>0&&s.items&&s.baked===(arm?33:0)&&s;},'full-density lobby bake='+arm);
}
async function inspectThreads(browser,p) {
  const events=await trace(browser,'blink.user_timing,toplevel,cc',async()=>{
    await p.ev("performance.mark('a19-thread')");await sleep(150);
  });
  const pid=events.find(e=>e.name==='a19-thread')?.pid;
  const tid=events.find(e=>e.pid===pid&&e.name==='thread_name'&&e.args.name==='Compositor')?.tid;
  assert(pid&&tid,'Missing compositor thread ID');
  return {pid,tid};
}
async function snapshot(browser,p,ids,obs) {
  const procs=(await browser('SystemInfo.getProcessInfo')).processInfo;
  const gpu=procs.find(x=>x.type==='GPU');
  assert(gpu,'No GPU process');
  clock.stdin.write(JSON.stringify([ids.tid,[ids.pid,gpu.id]])+'\n');
  const item=await clockLines.next();
  assert(!item.done,'Windows clock sampler exited');
  const [comp,ram]=JSON.parse(item.value);
  const metrics=(await p.c('Performance.getMetrics')).metrics;
  const main=metrics.find(m=>m.name==='ThreadTime').value*1000;
  const stats=await obs('GetStats');
  return {comp,ram,main,gpu:gpu.cpuTime*1000,skip:stats.renderSkippedFrames,total:stats.renderTotalFrames};
}
try {
  guard();
  const obs=use(await socket('ws://127.0.0.1:18786',true));
  assert.equal((await obs('GetSceneCollectionList')).currentSceneCollectionName,'A19');
  assert.equal((await obs('GetProfileList')).currentProfileName,'A19');
  assert(!(await obs('GetStreamStatus')).outputActive && !(await obs('GetRecordStatus')).outputActive);
  const v=await obs('GetVideoSettings');assert(v.baseWidth===2560&&v.baseHeight===1440&&v.fpsNumerator/v.fpsDenominator===60);
  const obsBrowser=use(await socket((await endpoint(18783,'/json/version')).webSocketDebuggerUrl));
  const options={fps_custom:mode==='30',fps:mode==='30'?30:60,width:2560,height:1440};
  const audUrl=url('auditorium')+'&leg='+mode+'-'+Date.now();
  await obs('SetInputSettings',{inputName:'aud',inputSettings:{...options,url:audUrl}});
  await scene(obs,'auditorium');
  const aud=await page(18783,audUrl);use(aud.c);
  await cmd('auditorium','phaseAuto',{on:false});await cmd('auditorium','phase',{value:'seating'});
  await until(async()=>{const a=await aud.ev(state);return a.gl&&a.seated>=100;},'seated auditorium');
  let edgeAud;
  if(unlimited){
    const exe=path.join(process.env['ProgramFiles(x86)'],'Microsoft/Edge/Application/msedge.exe');
    const profile=mkdtempSync(path.join(os.tmpdir(),'cinema-a19-edge-'));
    writeFileSync(out+'/edge-profile-'+path.basename(profile)+'.txt',profile);
    const log=openSync(out+'/edge-startup.log','a');
    const child=spawn(exe,['--headless=new','--enable-gpu-rasterization','--disable-gpu-vsync','--disable-frame-rate-limit','--disable-renderer-backgrounding','--autoplay-policy=no-user-gesture-required','--no-first-run','--remote-debugging-port=18785','--user-data-dir='+profile,'about:blank'],{stdio:['ignore',log,log],windowsHide:true});
    closeSync(log);
    children.push(child);writeFileSync(out+'/'+mode+'-edge.pid',String(child.pid));
    const version=await until(()=>{assert(child.exitCode===null,'Edge exited during startup: '+child.exitCode);return endpoint(18785,'/json/version').catch(()=>null);},'uncapped browser');
    edge=use(await socket(version.webSocketDebuggerUrl));
    assert(!/swiftshader|basic render/i.test((await edge('SystemInfo.getInfo')).gpu.auxAttributes.glRenderer));
    await edge('Target.createTarget',{url:url('auditorium')});
    edgeAud=await page(18785,'/auditorium.html');use(edgeAud.c);
    await edgeAud.c('Emulation.setDeviceMetricsOverride',{width:2560,height:1440,deviceScaleFactor:1,mobile:false});
    await until(async()=>{const a=await edgeAud.ev(state);return a.gl&&a.seated>=100;},'uncapped auditorium');
  }
  if(mode==='stress'){
    const child=spawn(process.execPath,['../standby-cpu/roxy3d/tools/cpu-stress.mjs'],{windowsHide:true,stdio:'ignore'});
    children.push(child);writeFileSync(out+'/stress.pid',String(child.pid));await sleep(600);
    assert(child.exitCode===null);
  }
  relay=new WebSocket('ws://127.0.0.1:18781/__dgg_chat_ws');
  relay.onmessage=e=>{if(String(e.data).startsWith('MSG '))messages++;};
  for(const [index,letter] of [...'ABBA'.repeat(4)].entries()){
    const arm=Number(letter==='B'), dest=out+'/'+mode+'-'+String(index+1).padStart(2,'0')+'-'+letter+'.json';
    if(existsSync(dest))continue;
    guard();
    const before=messages, errors=[];
    const targetUrl=url('lobby',arm)+'&visit='+mode+index+'-'+Date.now();
    await scene(obs,'lobby');
    await obs('SetInputSettings',{inputName:'page',inputSettings:{...options,url:targetUrl}});
    const onAir=await page(18783,targetUrl);
    let p=onAir, target;
    try {
      if(edge) {
        ({targetId:target}=await edge('Target.createTarget',{url:targetUrl}));
        p=await page(18785,targetUrl);
        await p.c('Emulation.setDeviceMetricsOverride',{width:2560,height:1440,deviceScaleFactor:1,mobile:false});
        await p.c('Page.bringToFront');
      }
      for(const q of new Set([p,onAir])){
        q.c.on(m=>{if(m.method==='Runtime.exceptionThrown')errors.push(m.params.exceptionDetails.text);});
        await q.c('Runtime.enable');await ready(q,arm);
      }
      await cmd('lobby','director',{on:false});await cmd('lobby','zoom',{value:2.6});await cmd('lobby','wide');
      await p.c('Performance.enable',{timeDomain:'timeTicks'});await p.ev(tracking);
      const browser=edge||obsBrowser, ids=await inspectThreads(browser,p);
      const rows=[];
      async function take(moment,ms,action){
        const a=await snapshot(browser,p,ids,obs);
        const start=await p.ev('performance.now()');
        if(action)await action();
        await sleep(Math.max(0,ms-(await p.ev('performance.now()')-start)));
        const end=await p.ev('performance.now()');
        const b=await snapshot(browser,p,ids,obs);
        const ticks=await p.ev('a19.filter(t=>t>='+start+'&&t<='+end+')');
        const gaps=ticks.slice(1).map((t,i)=>t-ticks[i]);
        if(!unlimited)assert(gaps.filter(g=>g<1).length<ticks.length*.05,'Duplicate frame callbacks');
        if(moment==='return cut'&&ticks.length)gaps.unshift(ticks[0]-start);
        assert(ticks.length>3,'Insufficient frames for '+moment);
        const s=await p.ev(state);
        rows.push({moment,ms:end-start,n:ticks.length,gaps,main:b.main-a.main,comp:b.comp-a.comp,gpu:b.gpu-a.gpu,ram:b.ram,skip:b.skip-a.skip,total:b.total-a.total,k:s.k,walkers:s.walkers});
        return s;
      }
      await scene(obs,'auditorium');if(edge)await edgeAud.c('Page.bringToFront');await sleep(1600);
      await take('return cut',1500,async()=>{await scene(obs,'lobby');if(edge)await p.c('Page.bringToFront');});
      await cmd('lobby','wide');await sleep(900);
      await take('settled wide',1800);
      for(let j=0;j<2;j++){
        const s=await take('zoom in',5000,()=>follow(p));
        assert(s.k>2.42,'Follow did not reach close framing: '+s.k);
        if(!j)await take('follow',1700);
        const wide=await take('zoom out',5000,()=>cmd('lobby','wide'));
        assert(wide.k<1.12,'Wide did not settle: '+wide.k);
      }
      const seated=(await aud.ev(state)).seated;
      assert(seated>=100 && !errors.length);
      await until(()=>messages>before,'real chat message',15000);
      writeFileSync(dest,JSON.stringify({mode,index,arm,rows,seated,messages:messages-before,errors}));
      console.log(path.basename(dest),rows.reduce((n,r)=>n+r.n,0),'frames');
    } finally {onAir.c.close();if(target){p.c.close();await edge('Target.closeTarget',{targetId:target});}}
  }
} finally {
  if(edge)await edge('Browser.close').catch(()=>{});
  if(relay)relay.close();
  clock.stdin.end();
  for(const c of sockets)c.close();
  for(const child of children)if(child.exitCode===null)child.kill();
}
