// A18. Isolated OBS collection, 18773 room seed, 2560x1440 browser sources.
// node roxy3d/tools/sprite-timing.mjs portable|real 30|60|edge|stress
import assert from 'node:assert/strict';
import { readFileSync, writeFileSync, appendFileSync, existsSync } from 'node:fs';
import { spawn, execFileSync } from 'node:child_process';
import { setTimeout as sleep } from 'node:timers/promises';
import { createHash } from 'node:crypto';
import path from 'node:path';

const [rig,mode,experiment] = process.argv.slice(2);
assert(experiment === undefined || experiment === '--walkers');
const walkers = experiment === '--walkers';
assert(['portable','real'].includes(rig) && ['30','60','edge','stress'].includes(mode));
const real = rig === 'real', unlimited = ['edge','stress'].includes(mode);
const collection = walkers ? 'A20' : 'A18';
const dir = 'roxy3d/qa-night/'+collection.toLowerCase(), privateDir = readFileSync(dir+'/private.txt','utf8').trim();
const root = 'http://127.0.0.1:18780', debug = real ? 9333 : 18783;
const config = real ? JSON.parse(readFileSync(path.join(process.env.APPDATA,'obs-studio/plugin_config/obs-websocket/config.json'))) : {server_port:4466};
const rooms = {lobby:['DinkDonk Lobby','Browser'], auditorium:['DinkDonk Cinema','Browser 3']};
const children = [], sockets = [], errors = [];
let edge, obs, recording = false, recordingLabel, messages = 0;
const hash = s => createHash('sha256').update(s).digest('base64');
const journal = file => {
  if (!file) return;
  assert.equal(path.dirname(path.resolve(file)).toLowerCase(),path.join(process.env.USERPROFILE,'Videos').toLowerCase());
  appendFileSync(dir+'/recordings.jsonl',JSON.stringify({label:recordingLabel,path:file})+'\n');
};
async function rpc(url,isObs=false) {
  const ws = new WebSocket(url), pending = new Map();
  sockets.push(ws);
  let serial = 0;
  await new Promise((resolve,reject) => {
    const timer=setTimeout(()=>reject(Error('Connect timeout')),8000);
    const ready=()=>{clearTimeout(timer);resolve();};
    ws.onerror=()=>{clearTimeout(timer);reject(Error('Socket unavailable'));};
    ws.onopen=()=>{if(!isObs)ready();};
    ws.onmessage=({data})=>{
      const m=JSON.parse(data);
      if(isObs && m.op===0) {
        const d={rpcVersion:1,eventSubscriptions:64}, a=m.d.authentication;
        if(a)d.authentication=hash(hash(config.server_password+a.salt)+a.challenge);
        ws.send(JSON.stringify({op:1,d}));return;
      }
      if(isObs && m.op===2){ready();return;}
      if(isObs && recording && m.op===5 && m.d.eventType==='RecordStateChanged') journal(m.d.eventData.outputPath);
      if(m.method==='Runtime.exceptionThrown') errors.push(m.params.exceptionDetails.text);
      const id=isObs?m.d?.requestId:m.id, p=pending.get(id);
      if(!p)return;
      clearTimeout(p.timer);pending.delete(id);
      if(isObs ? !m.d.requestStatus.result : m.error)p.reject(Error(p.method+' '+(m.d?.requestStatus?.comment||m.error.message)));
      else p.resolve((isObs?m.d.responseData:m.result)??{});
    };
  });
  return (method,params={})=>new Promise((resolve,reject)=>{
    const id=isObs?String(++serial):++serial;
    const timer=setTimeout(()=>{pending.delete(id);reject(Error(method+' timeout'));},10000);
    pending.set(id,{resolve,reject,timer,method});
    ws.send(JSON.stringify(isObs?{op:6,d:{requestType:method,requestData:params,requestId:id}}:{id,method,params}));
  });
}
async function waitFor(fn,label,tries=120) {
  for(let i=0;i<tries;i++){const value=await fn();if(value)return value;await sleep(250);}
  throw Error('Timed out: '+label);
}
const endpoint=(port,route)=>fetch('http://127.0.0.1:'+port+route,{signal:AbortSignal.timeout(3500)}).then(r=>r.json());
async function attach(port,url) {
  const t=await waitFor(async()=>(await endpoint(port,'/json')).find(t=>t.url===url),'room target');
  const call=await rpc(t.webSocketDebuggerUrl);
  await call('Runtime.enable');await call('Performance.enable',{timeDomain:'timeTicks'});
  const ev=async expression=>{
    const v=await call('Runtime.evaluate',{expression,returnByValue:true});
    assert(!v.exceptionDetails,'Page evaluation failed: '+(v.exceptionDetails?.exception?.description || v.exceptionDetails?.text || expression));return v.result.value;
  };
  return {call,ev};
}
const urlFor=(room,arm,companion=false)=>{
  const u=new URL(room==='lobby'?'lobby.html':'auditorium-qa.html',root);
  u.search=new URLSearchParams({everyone:1,ctl:1,director:0,relay:'127.0.0.1:18781',
    bridge:real&&!companion?'127.0.0.1:18782':'0',flybridge:real&&!companion?'127.0.0.1:18782':'0'});
  if(room==='lobby')u.searchParams.set('fit','cover');
  else {
    if(!walkers)u.searchParams.set('spr',arm);
    else if(arm==='ref')u.searchParams.set('walk','ref');
    u.searchParams.set('littermin','180');
  }
  return u.href;
};
const cmd=async(page,cmd,fields={})=>{
  const r=await fetch(root+'/ctl/cmd',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({page,cmd,...fields})});
  assert(r.ok,'Room control failed');
};
const aud=(c,f)=>cmd('auditorium',c,f);
const scene=r=>obs('SetCurrentProgramScene',{sceneName:rooms[r][0]});
const census="({w:innerWidth,h:innerHeight,seated:document.querySelectorAll('.w.sit').length,gl:!!document.querySelector('#stage.glroom'),litter:document.querySelectorAll('.aud-litter').length,pose:document.querySelector('#cam')?.style.transform,down:document.querySelector('#stage')?.classList.contains('lights-down'),keyed:document.documentElement.classList.contains('film-aperture')})";
async function setSource(room,arm,reload) {
  const inputName=rooms[room][1], url=urlFor(room,arm), {inputSettings:s}=await obs('GetInputSettings',{inputName});
  assert(s.width===2560 && s.height===1440 && new URL(s.url).origin===root);
  if(reload || s.url!==url || s.fps_custom!==(mode==='30')){
    if(reload){await obs('SetInputSettings',{inputName,inputSettings:{url:'about:blank'}});await sleep(300);}
    await obs('SetInputSettings',{inputName,inputSettings:{url,fps_custom:mode==='30',fps:mode==='30'?30:60}});
  }
  return url;
}
function guard() {
  const lines=readFileSync('../standby/WORKING-ON.md','utf8').split(/\r?\n/);
  const claim=walkers?'Astra 20 |':'Astra A18';
  assert(lines.some(l=>l.includes(claim) && l.includes('TIMING')));
  const usage=readFileSync(dir+'/usage-watch.log','utf8').match(/weekly used:\s*[\d.]+%/g)?.at(-1);
  assert(usage && Number(usage.match(/[\d.]+/)[0])<95,'Weekly usage stop');
  return !lines.some(l=>!l.includes(claim) && /headless/i.test(l)) &&
    !/blender\.exe/i.test(execFileSync('nvidia-smi',{encoding:'utf8',windowsHide:true}));
}
const sceneStats=async()=>{const s=await obs('GetStats');return [s.renderSkippedFrames,s.renderTotalFrames,s.outputSkippedFrames];};
async function thread(p) {
  const {metrics}=await p.call('Performance.getMetrics');
  const clocks=Object.fromEntries(metrics.map(m=>[m.name,m.value]));
  assert(Number.isFinite(clocks.ThreadTime),'Renderer thread clock unavailable');return clocks;
}
async function measure(p,moment,ms,actions) {
  const s=await sceneStats(), cpu=await thread(p);
  const a=await p.ev(walkers?'(DD_WALK.reset(),performance.now())':'performance.now()');
  if(actions)await actions();
  await sleep(Math.max(0,ms-(await p.ev('performance.now()')-a)));
  const b=await p.ev('performance.now()'), end=await thread(p), e=await sceneStats();
  const times=await p.ev('window.a18frames.filter(t=>t>='+a+'&&t<='+b+')');
  assert(times.length>5,'Insufficient frame callbacks '+moment);
  const walkerMetrics=walkers?await p.ev("({walker:DD_WALK.stats(),walking:document.querySelectorAll('#world .w:not(.sit)').length})"):{};
  if(walkers && Number.isFinite(end.RecalcStyleDuration) && Number.isFinite(cpu.RecalcStyleDuration))
    walkerMetrics.styleMs=1000*(end.RecalcStyleDuration-cpu.RecalcStyleDuration);
  return {moment,duration:b-a,frames:times.length,gaps:times.slice(1).map((t,i)=>t-times[i]),cpuMs:(end.ThreadTime-cpu.ThreadTime)*1000,...walkerMetrics,
    skipped:e[0]-s[0],rendered:e[1]-s[1],encode:e[2]-s[2],state:await p.ev(census)};
}
async function block(index,arm) {
  const name=[rig,mode,String(index+1).padStart(2,'0'),arm].join('-');
  const dest=dir+'/'+name+'.json';
  if(existsSync(dest))return;
  while(!guard())await sleep(5000);
  if(walkers)execFileSync('powershell',['-NoProfile','-ExecutionPolicy','Bypass','-File','roxy3d/tools/walker-reseed.ps1'],{windowsHide:true,stdio:'inherit'});
  const startMessages=messages, startErrors=errors.length;
  await scene('lobby');
  const audUrl=await setSource('auditorium',arm,true);
  await scene('auditorium');
  const onAir=await attach(debug,audUrl);
  let p=onAir, target;
  if(edge){
    const u=urlFor('auditorium',arm,true);
    ({targetId:target}=await edge('Target.createTarget',{url:u}));
    p=await attach(18785,u);
    await p.call('Emulation.setDeviceMetricsOverride',{width:2560,height:1440,deviceScaleFactor:1,mobile:false});
    await p.call('Page.bringToFront');
  }
  let result, recordStart, startWall;
  try {
    await aud('houseOut',{on:false});await aud('phaseAuto',{on:false});
    await aud('director',{on:false});await aud('zoom',{value:2.6});await aud('phase',{value:'seating'});
    await aud('screen',{value:real?'film':'auto'});await aud('wide');
    for(const page of new Set([p,onAir])) await waitFor(async()=>{
      // CEF can expose the new URL before its window globals exist, particularly
      // under CPU stress. This retry is confined to the pre-measurement warmup.
      const c=await page.ev(census).catch(error=>{
        if(/execution context|cannot find context|is not defined|context.*destroyed/i.test(error.message))return null;
        throw error;
      });
      return c?.gl && c.seated>=(walkers?130:100) && c.w===2560 && c.h===1440 && (!real||page!==onAir||c.keyed);
    },'full WebGL auditorium',360);
    if(real) {
      assert.equal((await obs('GetStreamStatus')).outputActive,false);
      assert.equal((await obs('GetRecordStatus')).outputActive,false);
      const guardLog=readFileSync(path.join(privateDir,'guard.stdout'),'utf8');
      assert(guardLog.includes('connected to OBS') && !guardLog.includes('STOPPED RECORDING'),'Recording watchdog unavailable or tripped');
      process.kill(Number(readFileSync(path.join(privateDir,'guard.pid'),'utf8')),0);
      assert((await obs('GetSceneItemList',{sceneName:rooms.auditorium[0]})).sceneItems.some(i=>i.sourceName==='Film screen (src)'&&i.sceneItemEnabled));
      recordingLabel=name;recording=true;await obs('StartRecord');
      await waitFor(async()=>(await obs('GetRecordStatus')).outputActive,'active NVENC recording');
      recordStart=await sceneStats();startWall=Date.now();
      await scene('lobby');await cmd('lobby','random');await sleep(1700);await cmd('lobby','wide');await sleep(1700);await scene('auditorium');
    }
    await p.ev("window.a18frames=[];requestAnimationFrame(function tick(){window.a18frames.push(performance.now());requestAnimationFrame(tick)})");
    const rows=[], film=[];
    const filmSample=async()=>({recMs:(await obs('GetRecordStatus')).outputDuration,
      quad:await onAir.ev("(()=>{const b=document.getElementById('world').getBoundingClientRect();return Array.from(document.getElementById('screenpoly').points,p=>[(b.left+p.x*b.width/1920)*.75,(b.top+p.y*b.height/1080)*.75])})()")});
    for(const litter of [true,false]){
      await aud('litter',{on:litter});
      await waitFor(async()=>((await p.ev(census)).litter === (litter?140:0)),'litter toggle');
      await sleep(2200);
      if(real && litter){film.push(await filmSample());await sleep(850);film.push(await filmSample());}
      const rowsHere=[];
      const take=async(moment,ms,fn)=>{
        const row=await measure(p,moment,ms,fn);
        if(real && p!==onAir)row.program=await onAir.ev(census);
        rowsHere.push(row);
      };
      await take('settled',2300);
      await take('zoom in',2200,()=>aud('random'));
      await take('zoom out',2200,()=>aud('wide'));
      await take('fade down + zoom',6200,async()=>{await aud('phase',{value:'dim'});await aud('random');});
      await take('fade up + wide',6200,async()=>{await aud('phase',{value:'seating'});await aud('wide');});
      for(const row of rowsHere)rows.push({...row,litter});
    }
    if(walkers){
      for(const [moment,open,ms] of [['everyone leaves',false,12000],['house open again',true,3500]]){
        const row=await measure(p,moment,ms,()=>aud('houseOut',{on:!open}));
        if(real && p!==onAir)row.program=await onAir.ev(census);
        rows.push({...row,litter:false});
      }
      assert(rows.at(-2).walking>=6,'Departure did not mobilize the audience');
    }
    const stats=await p.ev(walkers?'DD_WALK.stats()':'DD_SPR.stats()');
    if(walkers)assert((await p.ev('DD_WALK.mode'))===arm && rows.every(r=>r.walker.n && !r.walker.checked));
    else assert(stats[arm].n && stats.checked===0 && stats[arm==='ref'?'fast':'ref'].n===0);
    result={name,rows,stats,film,messages:messages-startMessages,errors:errors.slice(startErrors)};
    assert(result.messages>0 && !result.errors.length,'Chat or page error in '+name);
    if(real){
      const logs=path.join(process.env.APPDATA,'obs-studio/logs');
      const {readdirSync}=await import('node:fs');
      const log=readdirSync(logs).filter(n=>/^\d{4}-\d\d-\d\d .*\.txt$/i.test(n)).sort().at(-1);
      const hook=readFileSync(path.join(logs,log),'utf8').split(/\r?\n/).findLast(l=>l.includes("[game-capture: 'Game Capture']") && /texture capture successful|capture stopped/.test(l));
      assert(hook?.includes('texture capture successful'),'Game Capture lost VLC');
      result.hooked=true;result.wall=[startWall,Date.now()];
      const recordEnd=await sceneStats();result.recordDelta=recordEnd.map((v,i)=>v-recordStart[i]);
      assert(rows.every(r=>(r.program??r.state).keyed),'Film aperture closed during measurement');
      if(unlimited && arm==='fast' && index===2){
        await p.call('Profiler.enable');await p.call('Profiler.start');await sleep(4000);
        const {profile}=await p.call('Profiler.stop');
        writeFileSync(dir+'/real-fast-profile.json',JSON.stringify(profile));
      }
    }
  } finally {
    if(recording){if((await obs('GetRecordStatus')).outputActive)journal((await obs('StopRecord')).outputPath);await sleep(350);recording=false;}
    if(target)await edge('Target.closeTarget',{targetId:target});
  }
  writeFileSync(dest,JSON.stringify(result));console.log(name,result.rows.reduce((n,r)=>n+r.frames,0),'frames',result.messages,'messages');
}
try{
  obs=await rpc('ws://127.0.0.1:'+config.server_port,true);
  assert.equal((await obs('GetSceneCollectionList')).currentSceneCollectionName,real?'QA real load':collection);
  assert.equal((await obs('GetProfileList')).currentProfileName,real?'Angelthump h264 1440p':collection);
  assert(!(await obs('GetRecordStatus')).outputActive && !(await obs('GetStreamStatus')).outputActive);
  const v=await obs('GetVideoSettings');assert(v.baseWidth===2560&&v.baseHeight===1440&&v.fpsNumerator/v.fpsDenominator===60);
  await setSource('lobby','ref',false);
  await scene('lobby');
  const lobby=await attach(debug,urlFor('lobby','ref'));
  await waitFor(()=>lobby.ev("document.querySelectorAll('.w').length>0"),'live lobby',240);
  if(unlimited){
    const exe=path.join(process.env['ProgramFiles(x86)'],'Microsoft/Edge/Application/msedge.exe');
    children.push(spawn(exe,['--headless=new','--ignore-gpu-blocklist','--enable-gpu-rasterization','--disable-gpu-vsync','--disable-frame-rate-limit','--disable-renderer-backgrounding','--no-first-run','--remote-debugging-port=18785','--user-data-dir='+path.join(privateDir,'edge-'+rig+'-'+mode),'about:blank'],{stdio:'ignore',windowsHide:true}));
    const version=await waitFor(()=>endpoint(18785,'/json/version').catch(()=>null),'uncapped browser');
    edge=await rpc(version.webSocketDebuggerUrl);
    const gpu=(await edge('SystemInfo.getInfo')).gpu.auxAttributes.glRenderer;assert(gpu&&!/swiftshader|basic render/i.test(gpu));
    await edge('Target.createTarget',{url:urlFor('lobby','ref',true)});
  }
  if(mode==='stress')children.push(spawn(process.execPath,['../standby-cpu/roxy3d/tools/cpu-stress.mjs'],{windowsHide:true,stdio:'ignore'}));
  const relay=new WebSocket('ws://127.0.0.1:18781/__dgg_chat_ws');sockets.push(relay);
  relay.onmessage=({data})=>{if(typeof data==='string'&&data.startsWith('MSG '))messages++;};
  const order='ABBA'.repeat(real?1:4);
  for(const [i,letter] of Array.from(order).entries())await block(i,letter==='A'?'ref':'fast');
}finally{
  if(edge)await edge('Browser.close').catch(()=>{});
  for(const child of children)if(child.exitCode===null)child.kill();
  for(const socket of sockets)socket.close();
}
