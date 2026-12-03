// Job 17 controller for the temporary QA real load collection only.
// Launch and restore the owner applications following the Job 15 Safety section.
// The local output folder holds the watchdog status, exact recording paths and evidence.
// Arguments: output-folder, leg-label, route order (abba or baab), source rate (30, 60 or edge).
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFile,appendFile,writeFile,readdir,access} from 'node:fs/promises';
import {spawn} from 'node:child_process';
import {setTimeout as sleep} from 'node:timers/promises';
import path from 'node:path';
import {cpus} from 'node:os';
const [out,label,variant,mode]=process.argv.slice(2);
const useSlices=label.includes('slices');
const rooms={auditorium:['DinkDonk Cinema','Browser 3'],lobby:['DinkDonk Lobby','Browser']};
const base='http://127.0.0.1:18780';
const obsRoot=path.join(process.env.APPDATA,'obs-studio');
const password=JSON.parse(await readFile(path.join(obsRoot,'plugin_config/obs-websocket/config.json'))).server_password;
const hash=t=>createHash('sha256').update(t).digest('base64');
const result={label,variant,mode,visits:[],exceptions:[],gpu:[]},sockets=[],children=[];
let recording=false,collectingPaths=false,pathWrites=Promise.resolve();
function recordPath(value){
 if(!value)return;
 assert.equal(path.dirname(path.resolve(value)).toLowerCase(),path.join(process.env.USERPROFILE,'Videos').toLowerCase());
 pathWrites=pathWrites.then(()=>appendFile(path.join(out,'recordings.jsonl'),JSON.stringify({label,path:value})+'\n'));
}
async function rpc(url, isObs=false) {
  const ws = new WebSocket(url, isObs ? ['obswebsocket.json'] : []);
  sockets.push(ws);
  const pending = new Map();
  let serial = 0;
  await new Promise((resolve,reject) => {
    const timer=setTimeout(()=>reject(Error('Connection timed out')),10000);
    const ready=()=>{clearTimeout(timer);resolve()};
    ws.onerror=()=>{clearTimeout(timer);reject(Error('Local websocket failed'))};
    ws.onopen=()=>{if(!isObs) ready()};
    ws.onmessage=({data})=>{
      const m=JSON.parse(data);
      if(isObs && m.op===0) {
        const a=m.d.authentication;
        const d={rpcVersion:1,eventSubscriptions:64};
        if(a) d.authentication=hash(hash(password+a.salt)+a.challenge);
        ws.send(JSON.stringify({op:1,d})); return;
      }
      if(isObs && m.op===2) {ready();return}
      if(isObs && collectingPaths && m.op===5 && m.d.eventType==='RecordStateChanged') recordPath(m.d.eventData.outputPath);
      if(!isObs && m.method==='Runtime.exceptionThrown') result.exceptions.push(m.params.exceptionDetails.text);
      const id=isObs?m.d?.requestId:m.id, p=pending.get(id);
      if(!p) return;
      pending.delete(id); clearTimeout(p.timer);
      if(isObs ? !m.d.requestStatus.result : m.error) p.reject(Error(p.method+' failed: '+(m.d?.requestStatus?.comment||m.error?.message)));
      else p.resolve((isObs?m.d.responseData:m.result)??{});
    };
  });
  return (method,params={})=>new Promise((resolve,reject)=>{
    const id=isObs?String(++serial):++serial;
    const timer=setTimeout(()=>{pending.delete(id);reject(Error(method+' timeout'))},12000);
    pending.set(id,{resolve,reject,timer,method});
    ws.send(JSON.stringify(isObs?{op:6,d:{requestType:method,requestData:params,requestId:id}}:{id,method,params}));
  });
}

const obs=await rpc('ws://127.0.0.1:4455',true);
assert.equal((await obs('GetSceneCollectionList')).currentSceneCollectionName,'QA real load');
assert.equal((await obs('GetProfileList')).currentProfileName,'Angelthump h264 1440p');
assert.equal((await obs('GetStreamStatus')).outputActive,false);
assert.equal((await obs('GetRecordStatus')).outputActive,false);
const video=await obs('GetVideoSettings');
assert(video.outputWidth===1920&&video.outputHeight===1080&&video.baseWidth===2560&&video.baseHeight===1440&&video.fpsNumerator/video.fpsDenominator===60);
const cap=(await obs('GetInputSettings',{inputName:'Game Capture'}));
assert(cap.inputSettings.capture_mode==='window'&&/vlc.exe/i.test(cap.inputSettings.window));
const scene=room=>obs('SetCurrentProgramScene',{sceneName:rooms[room][0]});
async function captureIsHooked() {
  const dir=path.join(obsRoot,'logs');
  const log=(await readdir(dir)).filter(n=>/^\d{4}-\d{2}-\d{2} .*\.txt$/i.test(n)).sort().at(-1);
  assert(log,'Missing OBS session log');
  const lines=(await readFile(path.join(dir,log),'utf8')).split(/\r?\n/);
  const state=lines.findLast(s=>s.includes("[game-capture: 'Game Capture']") &&
    (s.includes('texture capture successful')||s.includes('capture stopped')));
  return !!state?.includes('texture capture successful');
}
async function cmd(room, command) {
  const res=await fetch(base+'/ctl/cmd',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({page:room,...command})});
  assert(res.ok);
}
async function cdpPage(port,match) {
  for(let i=0;i<60;i++) {
    const targets=await fetch('http://127.0.0.1:'+port+'/json').then(r=>r.json()).catch(()=>[]);
    const t=targets.find(t=>t.type==='page' && match(t.url));
    if(t) {
      const cdp=await rpc(t.webSocketDebuggerUrl);
      await cdp('Runtime.enable');
      const ev=async expression=>{
        const v=await cdp('Runtime.evaluate',{expression,returnByValue:true});
        assert(!v.exceptionDetails,'Page evaluation failed');
        return v.result.value;
      };
      return {cdp,ev};
    }
    await sleep(500);
  }
  throw Error('Page target unavailable on '+port);
}
const census="({walkers:document.querySelectorAll('.w').length,seated:document.querySelectorAll('.w.sit').length,hidden:document.hidden,keyed:document.documentElement.classList.contains('film-aperture'),gl:!!document.querySelector('#stage.glroom'),width:innerWidth,height:innerHeight,dpr:devicePixelRatio})";
// Project the page's screen into the recorded 1920x1080 frame from the 2560x1440 source.
const recordedScreen = `(() => {
  const b = document.getElementById('world').getBoundingClientRect();
  return Array.from(document.getElementById('screenpoly').points, p => [
    (b.left + p.x * b.width / 1920) * .75, (b.top + p.y * b.height / 1080) * .75]);
})()`;
function ticks() {
  return cpus().reduce(([idle,total],c)=>[idle+c.times.idle,total+Object.values(c.times).reduce((a,b)=>a+b,0)],[0,0]);
}
async function snap() {
  const s=await obs('GetStats'), rec=await obs('GetRecordStatus');
  const output=await obs('GetOutputStatus',{outputName:'adv_file_output'});
  assert(rec.outputActive && output.outputActive,'Recording stopped');
  s.fileSkipped=output.outputSkippedFrames;
  s.fileTotal=output.outputTotalFrames;
  return {wall:Date.now(),ticks:ticks(),s,recMs:rec.outputDuration};
}
function sampleGpu() {
  const gpu=spawn('nvidia-smi',['--query-gpu=utilization.gpu,utilization.encoder,utilization.decoder,memory.used','--format=csv,noheader,nounits','-lms','500'],{windowsHide:true});
  children.push(gpu);
  let pending='';
  gpu.stdout.on('data',bytes=>{
    const lines=(pending+bytes).split(/\r?\n/);pending=lines.pop();
    for(const line of lines) if(line.trim()) result.gpu.push([Date.now(),...line.split(',').map(Number)]);
  });
}
const urlFor=(room,edge=false)=>{
  const u=new URL('/'+room+(room==='lobby'&&useSlices?'-qa.html':'.html'),base);
  u.search=new URLSearchParams({everyone:1,ctl:1,director:0,relay:'127.0.0.1:18781',
    bridge:edge?'0':'127.0.0.1:18782',flybridge:'127.0.0.1:18782'});
  if(room==='lobby'){u.searchParams.set('fit','cover');if(useSlices)u.searchParams.set('a17','slices');}

  return u.href;
};
const pages={},extra={},br={};
const privateDir=(await readFile(path.join(out,'backup-dir.txt'),'utf8')).trim();
const ownerPid=Number(await readFile(path.join(privateDir,'obs.pid'),'utf8'));
const captureTimes= `(()=>{window.__a16b?.stop();let active=true;
  const b={times:[],since:performance.now(),stop(){active=false;document.removeEventListener('visibilitychange',onVis)}};
  function onVis(){b.since=performance.now()}document.addEventListener('visibilitychange',onVis);
  function tick(){if(active){b.times.push(performance.now());requestAnimationFrame(tick)}}requestAnimationFrame(tick);
  window.__a16b=b;return true})()`;
const watch='({t:performance.now(),hidden:document.hidden,since:__a16b.since})';
const cam='({matrix:getComputedStyle(document.getElementById("cam")).transform,phase:document.body.className})';
async function browser(port) {return rpc((await (await fetch('http://127.0.0.1:'+port+'/json/version')).json()).webSocketDebuggerUrl)}
async function helperCpu(b,exclude){return (await b('SystemInfo.getProcessInfo')).processInfo.filter(p=>p.id!==exclude).map(p=>({id:p.id,t:p.cpuTime,type:p.type}));}
async function haltCheck(){
  const log=await readFile(path.join(out,'usage-watch.log'),'utf8');
  const reading=[...log.matchAll(/weekly used:\s*([\d.]+)%/g)].at(-1);
  assert(reading&&Number(reading[1])<95,'Weekly usage stop');
  const guard=await readFile(path.join(privateDir,'guard.stdout'),'utf8');
  assert(guard.includes('connected to OBS')&&!guard.includes('STOPPED RECORDING'),'Recording watchdog unavailable or tripped');
  process.kill(Number(await readFile(path.join(privateDir,'guard.pid'),'utf8')),0);
}
async function leg(){
  assert(['raw','warm','abba','baab'].includes(variant)&&['30','60','edge'].includes(mode));
  assert(!await access(path.join(out,label+'.json')).then(()=>true,()=>false));
  await haltCheck();
  await obs('SetCurrentSceneTransition',{transitionName:'Cut'});
  await scene('lobby');
  for(const [room,[,inputName]] of Object.entries(rooms)){
    const {inputSettings:s}=await obs('GetInputSettings',{inputName});
    assert(s.width===2560&&s.height===1440&&s.shutdown===false&&new URL(s.url).origin===base);
    const custom=mode==='30',url=urlFor(room);
    if(room==='auditorium') {
      await obs('SetInputSettings',{inputName,inputSettings:{url:'about:blank'},overlay:true});
      await sleep(600);
    }
    if(room==='auditorium'||s.fps_custom!==custom||s.url!==url){
      await obs('SetInputSettings',{inputName,inputSettings:{url,fps_custom:custom,fps:custom?30:60},overlay:true});
    }
  }
  // Changing the other source's frame rate can retire a CDP target with the same URL.
  await sleep(1000);
  for(const room of Object.keys(rooms)){
    pages[room]=await cdpPage(9333,u=>u===urlFor(room));
  }
  br.obs=await browser(9333);
  if(mode==='edge'){
    const exe=path.join(process.env['ProgramFiles(x86)'],'Microsoft/Edge/Application/msedge.exe');
    const edge=spawn(exe,['--headless=new','--ignore-gpu-blocklist','--enable-gpu-rasterization','--disable-gpu-vsync','--disable-frame-rate-limit','--disable-renderer-backgrounding','--autoplay-policy=no-user-gesture-required','--no-first-run','--remote-debugging-port=18785','--user-data-dir='+path.join(privateDir,'uncapped-'+label),'--window-size=2560,1440','about:blank'],{windowsHide:true,stdio:'ignore'});children.push(edge);
    await cdpPage(18785,u=>u==='about:blank');br.edge=await browser(18785);
    const {gpu}=await br.edge('SystemInfo.getInfo');result.edgeGpu=gpu.auxAttributes.glRenderer;assert(!/swiftshader|basic render/i.test(result.edgeGpu));
    for(const room of Object.keys(rooms)){
      await br.edge('Target.createTarget',{url:urlFor(room,true)});
      extra[room]=await cdpPage(18785,u=>u===urlFor(room,true));
      await extra[room].cdp('Emulation.setDeviceMetricsOverride',{width:2560,height:1440,deviceScaleFactor:1,mobile:false});
    }
  }
  async function show(room){await scene(room);if(br.edge)await extra[room].cdp('Page.bringToFront');}
  await show('auditorium');
  for(let n=0;;n++){
    const c=await pages.auditorium.ev(census).catch(()=>null);
    if(c?.seated>=100&&c.gl)break;
    assert(n<90,'Full house unavailable');
    if(!c)pages.auditorium=await cdpPage(9333,u=>u===urlFor('auditorium'));
    await sleep(1000);
  }
  for(const r of Object.keys(rooms)){await cmd(r,{cmd:'director',on:false});await cmd(r,{cmd:'wide'});}
  await cmd('auditorium',{cmd:'phase',value:'seating'});await cmd('auditorium',{cmd:'screen',value:'film'});
  for(let n=0;;n++){if(await captureIsHooked()&&(await pages.auditorium.ev(census)).keyed)break;assert(n<90,'Film hook or aperture unavailable');await sleep(1000);}
  for(const p of [...Object.values(pages),...Object.values(extra)])await p.ev(captureTimes);
  if(label.includes('stress')){
    const child=spawn(process.execPath,['../standby-cpu/roxy3d/tools/cpu-stress.mjs'],{stdio:'ignore',windowsHide:true});children.push(child);
  }
  if(useSlices)assert(await pages.lobby.ev("document.querySelectorAll('canvas[data-retained-slice]').length>20"),'Missing retained art');
  let realMessages=0;
  const relay=new WebSocket('ws://127.0.0.1:18781/__dgg_chat_ws');sockets.push(relay);
  relay.onmessage=({data})=>{if(typeof data==='string'&&data.startsWith('MSG '))realMessages++};
  await show('lobby');await sleep(22000);
  collectingPaths=true;await obs('StartRecord');recording=true;
  for(let n=0;n<40&&!(await obs('GetRecordStatus')).outputActive;n++)await sleep(250);
  result.start=await snap();sampleGpu();
  for(let cycle=0;cycle<6;cycle++){
    for(const room of ['auditorium','lobby']){
      const p=pages[room], e=extra[room];
      const warm=room==='lobby' && (variant==='warm'||(variant==='abba'&&'ABBAAB'[cycle]==='B')||(variant==='baab'&&'BAABBA'[cycle]==='B'));
      await haltCheck();
      const v={room,cycle:cycle+1,marks:[],route:room==='lobby'?(warm?'panel':'raw'):'raw'};
      const pre=await p.ev(watch);v.offMs=pre.t-pre.since;
      assert(pre.hidden&&v.offMs>=20000,'Off-program dwell too short: '+JSON.stringify(pre));
      if(room==='lobby'){
        v.lead={recMs:(await obs('GetRecordStatus')).outputDuration,start:await pages.auditorium.ev('performance.now()'),cpu:await helperCpu(br.obs,ownerPid)};
      }
      if(warm){
        const res=await fetch('http://127.0.0.1:18782/warm-lobby',{method:'POST',body:'{}'});
        assert(res.ok && (await res.json()).warmed==='Browser','Lobby warm-up failed');
        if(e) await e.cdp('Page.bringToFront');
        await sleep(5000);
        assert(!(await p.ev(watch)).hidden,'Lobby still hidden at warm cut');
      }else if(room==='lobby')await sleep(5000);
      if(v.lead){
        v.lead.end=await pages.auditorium.ev('performance.now()');
        v.lead.ticks=await pages.auditorium.ev('__a16b.times.filter(t=>t>='+v.lead.start+' && t<='+v.lead.end+')');
        v.lead.endCpu=await helperCpu(br.obs,ownerPid);
      }
      v.recMs=(await obs('GetRecordStatus')).outputDuration;
      v.at=await p.ev('performance.now()');
      if(warm){
        const res=await fetch('http://127.0.0.1:18782/cut-to-lobby',{method:'POST',body:'{}'});assert(res.ok);
      }else await scene(room);
      if(e){v.edgeAt=await e.ev('performance.now()');await e.cdp('Page.bringToFront');}
      const start=Date.now();
      const waitTo=async ms=>sleep(Math.max(0,start+ms-Date.now()));
      await waitTo(2200);
      if(!(await p.ev('!document.hidden')))throw Error('Cut did not show '+room);
      async function mark(name){const [t,os,et,es]=await Promise.all([p.ev('performance.now()'),helperCpu(br.obs,ownerPid),e?.ev('performance.now()'),br.edge&&helperCpu(br.edge,0)]);v.marks.push({name,t,os,et,es});}
      const zoom=async()=>{await cmd(room,{cmd:'zoom',value:2.6});await cmd(room,{cmd:'random'});};
      const phase=async value=>{await cmd(room,{cmd:'phase',value});await cmd(room,{cmd:'screen',value:'film'});};
      const move=cycle===1||cycle===2, fade=room==='auditorium'&&(cycle===3||cycle===4);
      const name=fade?(cycle===3?'fade down + zoom':'fade up + zoom'):move?'zoom follow':'settled wide';
      await mark(name);
      if(fade)await phase(cycle===3?'dim':'seating');
      if(move||fade)await zoom();
      await waitTo(6500);
      v.pose=await p.ev(cam);
      if(room==='auditorium'){
        v.film=[];
        for(const ms of [6500,7700]){await waitTo(ms);v.film.push({recMs:(await obs('GetRecordStatus')).outputDuration,quad:await p.ev(recordedScreen)});}
      }
      await waitTo(10800);await mark(move||fade?'back to wide':'settled wide');if(move||fade)await cmd(room,{cmd:'wide'});
      await waitTo(16500);
      v.census=await p.ev(census);
      assert(!v.census.hidden&&v.census.walkers>0);
      if(room==='auditorium'){
        v.hooked=await captureIsHooked();v.layer=(await obs('GetSceneItemList',{sceneName:rooms.auditorium[0]})).sceneItems.some(i=>i.sourceName==='Film screen (src)'&&i.sceneItemEnabled);
        assert(v.census.keyed&&v.census.gl&&v.census.seated>=100&&v.layer,'Missing keyed auditorium, film layer, or crowd');
      }
      await waitTo(21400);
      if(room==='auditorium'&&!v.hooked)v.hooked=await captureIsHooked();
      await mark('end');
      v.times=await p.ev('__a16b.times.filter(t=>t>='+v.at+'&&t<='+v.marks.at(-1).t+')');
      if(e){
        v.edgeTimes=await e.ev('__a16b.times.filter(t=>t>='+v.edgeAt+'&&t<='+v.marks.at(-1).et+')');
        v.edgeCensus=await e.ev(census);
        assert(!v.edgeCensus.hidden&&v.edgeCensus.walkers>0&&(room!=='auditorium'||(v.edgeCensus.gl&&v.edgeCensus.seated>=100)),'Uncapped foreground room unavailable');
      }
      assert(v.times.length>100&&(!e||v.edgeTimes.length>100),'Too few measured frames');
      v.stats=await snap();result.visits.push(v);
      await writeFile(path.join(out,label+'.partial.json'),JSON.stringify(result));
      console.log(label,cycle+1,room,v.census.walkers,'walkers;',v.times.length,'frames; hook',v.hooked??'--');
    }
  }
  result.end=await snap();result.realMessages=realMessages;
  assert(realMessages>0,'No real chat messages during recording');
  assert(result.gpu.length>100);
  assert.equal((await obs('GetStreamStatus')).outputActive,false);
}
try{
 await leg();
 await writeFile(path.join(out,label+'.json'),JSON.stringify(result),{flag:'wx'});
}finally{
 try{if(recording&&(await obs('GetRecordStatus')).outputActive){const stop=await obs('StopRecord');recordPath(stop.outputPath);await sleep(600);}await pathWrites;}
 finally{
  if(br.edge){await br.edge('Browser.close').catch(()=>{});await sleep(500);}
  for(const child of children)if(child.exitCode===null)child.kill();
  for(const ws of sockets)ws.close();
 }
}
