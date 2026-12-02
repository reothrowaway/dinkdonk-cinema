// One recording per leg. Only a preconfigured QA copy and private local output may be used.
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { spawn } from 'node:child_process';
import { readFile, writeFile, appendFile, access, readdir } from 'node:fs/promises';
import { cpus } from 'node:os';
import path from 'node:path';
import { setTimeout as sleep } from 'node:timers/promises';
import { scenario } from './real-load-scenario.mjs';

const [out, label, variant, mode] = process.argv.slice(2);
assert(path.isAbsolute(out) && /^[a-z0-9-]+$/.test(label));
assert(['current','webgl','resident','shaders-off'].includes(variant));
assert(['30','60','edge','shader-proof'].includes(mode));
const file = path.join(out, label + '.json');
assert(!await access(file).then(()=>true,()=>false), 'Leg already saved');
const obsRoot = path.join(process.env.APPDATA,'obs-studio');
const password = JSON.parse(await readFile(path.join(obsRoot,'plugin_config/obs-websocket/config.json'))).server_password;
const hash = text => createHash('sha256').update(text).digest('base64');
const rooms = {auditorium:['DinkDonk Cinema','Browser 3'], lobby:['DinkDonk Lobby','Browser']};
const base = 'http://127.0.0.1:18780';
const sockets = [], children = [];
const result = {label,variant,mode, rooms:{},gpu:[], shaders:{}, exceptions:[]};
let recording = false, collectingPaths = false;
let pathWrites = Promise.resolve();
function recordPath(value) {
  if (!value) return;
  assert.equal(path.dirname(path.resolve(value)).toLowerCase(),path.join(process.env.USERPROFILE,'Videos').toLowerCase());
  pathWrites = pathWrites.then(()=>appendFile(path.join(out,'recordings.jsonl'),JSON.stringify({label,path:value})+'\n'));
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
function roomUrl(room) {
  const u=new URL('/'+room+(room==='auditorium'&&variant==='webgl'?'-qa':'')+'.html',base);
  const params={everyone:1,ctl:1,director:0,relay:'127.0.0.1:18781',bridge:'127.0.0.1:18782',flybridge:'127.0.0.1:18782'};
  if(room==='lobby') params.fit='cover';
  if(room==='auditorium'&&variant==='webgl') params.glroom=1;
  u.search=new URLSearchParams(params);
  return u.href;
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
const filmSteps = new Set(['settled wide', 'zoom 2.6 follow #1', 'zoom 2.6 follow #2',
  'zoom 2.6 follow #3', 'lights down', 'lights up']);
// Project the page's screen into the recorded 1920x1080 frame from the 2560x1440 source.
const recordedScreen = `(() => {
  const b = document.getElementById('world').getBoundingClientRect();
  return Array.from(document.getElementById('screenpoly').points, p => [
    (b.left + p.x * b.width / 1920) * .75, (b.top + p.y * b.height / 1080) * .75]);
})()`;
async function configure() {
  assert.equal((await obs('GetSceneCollectionList')).currentSceneCollectionName,'QA real load');
  assert.equal((await obs('GetProfileList')).currentProfileName,'Angelthump h264 1440p');
  assert.equal((await obs('GetRecordStatus')).outputActive,false);
  assert.equal((await obs('GetStreamStatus')).outputActive,false);
  result.video=await obs('GetVideoSettings');
  assert.equal(result.video.fpsNumerator/result.video.fpsDenominator,60);
  assert.equal(result.video.outputWidth,1920);
  assert.equal(result.video.outputHeight,1080);
  const capture=(await obs('GetInputSettings',{inputName:'Game Capture'}));
  assert(capture.inputKind==='game_capture' && capture.inputSettings.capture_mode==='window' && /vlc\.exe/i.test(capture.inputSettings.window));
  await obs('SetCurrentSceneTransition',{transitionName:'Cut'});
  for(const [room,[sceneName,inputName]] of Object.entries(rooms)) {
    const other=rooms[room==='auditorium'?'lobby':'auditorium'][1];
    const items=(await obs('GetSceneItemList',{sceneName})).sceneItems;
    const extra=items.find(i=>i.sourceName===other);
    if(variant==='resident') {
      const item=extra||await obs('CreateSceneItem',{sceneName,sourceName:other,sceneItemEnabled:true});
      await obs('SetSceneItemIndex',{sceneName,sceneItemId:item.sceneItemId,sceneItemIndex:0});
    } else if(extra) await obs('RemoveSceneItem',{sceneName,sceneItemId:extra.sceneItemId});
    const {inputSettings:s}=await obs('GetInputSettings',{inputName});
    assert(new URL(s.url).origin===base && s.width===2560 && s.height===1440 && s.shutdown===false);
    const custom=mode==='30', url=roomUrl(room);
    if(s.url!==url || s.fps_custom!==custom || (custom&&(s.fps??30)!==30))
      await obs('SetInputSettings',{inputName,inputSettings:{url,fps_custom:custom,fps:custom?30:60},overlay:true});
    const {filters}=await obs('GetSourceFilterList',{sourceName:inputName});
    result.shaders[room]=filters.filter(f=>f.filterKind==='shader_filter').map(f=>({name:f.filterName,on:f.filterEnabled}));
    if(variant==='shaders-off') for(const f of result.shaders[room]) {
      await obs('SetSourceFilterEnabled',{sourceName:inputName,filterName:f.name,filterEnabled:false});
    }
    await scene(room);
    await sleep(2000);
  }
  for(const room of Object.keys(rooms)) {
    await cmd(room,{cmd:'director',on:false});
    await cmd(room,{cmd:'wide'});
  }
  await cmd('auditorium',{cmd:'phase',value:'seating'});
  await cmd('auditorium',{cmd:'screen',value:'film'});
}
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
async function measure(room) {
  const other=room==='lobby'?'auditorium':'lobby';
  await scene(other);
  await cmd(room,{cmd:'wide'});
  await sleep(30000);
  const {ev}=await cdpPage(9333,u=>u===roomUrl(room));
  const r=result.rooms[room]={before:await ev(census)};
  await ev('window.__cut=[];window.__cutDone=false;requestAnimationFrame(function tick(){__cut.push(performance.now());if(!__cutDone)requestAnimationFrame(tick)});true');
  r.cut0=await snap();r.cutAt=await ev('performance.now()');
  await scene(room);
  await sleep(12000);
  r.cutTimes=await ev('window.__cutDone=true;__cut');
  r.cut1=await snap();
  let measured=ev, edgeBrowser;
  try {
    if(mode==='edge') {
      const exe=path.join(process.env['ProgramFiles(x86)'],'Microsoft/Edge/Application/msedge.exe');
      const edge=spawn(exe,['--headless=new','--ignore-gpu-blocklist','--enable-gpu-rasterization','--disable-gpu-vsync','--disable-frame-rate-limit','--disable-renderer-backgrounding','--disable-background-timer-throttling','--disable-backgrounding-occluded-windows','--autoplay-policy=no-user-gesture-required','--remote-debugging-port=18783','--user-data-dir='+path.join(out,'edge-'+label+'-'+room),'--window-size=2560,1440','about:blank'],{windowsHide:true,stdio:'ignore'});
      children.push(edge);
      const page=await cdpPage(18783,u=>u==='about:blank');
      edgeBrowser=await rpc((await (await fetch('http://127.0.0.1:18783/json/version')).json()).webSocketDebuggerUrl);
      const {gpu}=await edgeBrowser('SystemInfo.getInfo');
      r.edgeGpu={renderer:gpu.auxAttributes.glRenderer,raster:gpu.featureStatus.rasterization};
      assert(!/swiftshader|llvmpipe|basic render/i.test(r.edgeGpu.renderer),'Edge selected a software renderer');
      await page.cdp('Emulation.setDeviceMetricsOverride',{width:2560,height:1440,deviceScaleFactor:1,mobile:false});
      await page.cdp('Page.navigate',{url:roomUrl(room)});
      measured=page.ev;
    }
    await sleep(28000);
    if(room==='auditorium') {
      const start=Date.now();
      let clock=-1,advancedAt=start;
      while(!await captureIsHooked()) {
        assert(Date.now()-start<180000,'VLC game capture did not acquire the movie');
        const status=await obs('GetRecordStatus');
        assert(status.outputActive&&!status.outputPaused,'Recording inactive during game-capture acquisition');
        if(status.outputDuration!==clock) {clock=status.outputDuration;advancedAt=Date.now();}
        assert(Date.now()-advancedAt<15000,'Recording clock stalled during game-capture acquisition');
        await sleep(2000);
      }
      r.extraCaptureWaitMs=Date.now()-start;
    }
    r.obsPage=await ev(census);r.visible=await measured(census);
    const off=await cdpPage(9333,u=>u===roomUrl(other));
    r.offPage=await off.ev(census);
    assert.equal(r.offPage.hidden,variant!=='resident','Unexpected visibility of the other room');
    assert(!r.visible.hidden && r.visible.walkers>0 && (room!=='auditorium'||r.visible.seated>=100),'House not ready: '+JSON.stringify(r.visible));
    assert.equal(r.obsPage.gl,room==='auditorium'&&variant==='webgl');
    assert.equal(r.visible.gl,r.obsPage.gl);
    if(room==='auditorium') {
      assert(r.obsPage.keyed,'OBS film aperture is closed');
      const film=(await obs('GetSceneItemList',{sceneName:rooms.auditorium[0]})).sceneItems.find(i=>i.sourceName==='Film screen (src)');
      assert(film?.sceneItemEnabled,'OBS film layer is hidden');
      r.screen=await ev("(()=>{const b=document.getElementById('world').getBoundingClientRect();const p=Array.from(document.getElementById('screenpoly').points);const x=p.map(v=>b.left+v.x*b.width/1920),y=p.map(v=>b.top+v.y*b.height/1080);return [Math.min(...x),Math.min(...y),Math.max(...x)-Math.min(...x),Math.max(...y)-Math.min(...y)]})()");
      assert(r.screen[2]>0 && r.screen[3]>0,'Missing film geometry');
    }
    const startClock='window.__times=[];window.__done=false;requestAnimationFrame(function tick(t){__times.push(t);if(!__done)requestAnimationFrame(tick)});true';
    await measured(startClock);
    if(mode==='edge') {await ev(startClock);r.obsSteps=[];}
    r.steps=[];
    for(const [name,commands,seconds] of scenario(room)) {
      r.steps.push({name,stats:await snap(),at:await measured('performance.now()')});
      if(mode==='edge') r.obsSteps.push({name,at:await ev('performance.now()')});
      for(const c of commands) await cmd(room,c);
      if (process.argv.includes('--film-samples') && room === 'auditorium' && filmSteps.has(name)) {
        const start = Date.now();
        r.filmSamples ??= [];
        for (const offset of [2000, 3250]) {
          await sleep(Math.max(0, start + offset - Date.now()));
          const [quad, status] = await Promise.all([ev(recordedScreen), obs('GetRecordStatus')]);
          r.filmSamples.push({name, recMs: status.outputDuration, quad});
        }
        await sleep(Math.max(0, start + seconds * 1000 - Date.now()));
      } else {
        await sleep(seconds * 1000);
      }
    }
    r.steps.push({name:'end',stats:await snap(),at:await measured('performance.now()')});
    r.times=await measured('window.__done=true;__times');assert(r.times.length>100);
    if(mode==='edge') {
      r.obsSteps.push({name:'end',at:await ev('performance.now()')});
      r.obsTimes=await ev('window.__done=true;__times');
    }
    if(room==='auditorium') {
      for(const [suffix,sourceName] of [['capture','Game Capture'],['scene',rooms.auditorium[0]]]) {
        const shot=await obs('GetSourceScreenshot',{sourceName,imageFormat:'jpg',imageWidth:960,imageCompressionQuality:88});
        await writeFile(path.join(out,label+'-'+suffix+'.jpg'),Buffer.from(shot.imageData.split(',')[1],'base64'));
      }
    }
    console.log(label,room,r.visible.walkers,'walkers;',r.times.length,'frames');
  } finally { if(edgeBrowser) await edgeBrowser('Browser.close').catch(()=>{}); }
}
async function shaderProof() {
  assert.equal((await obs('GetSceneCollectionList')).currentSceneCollectionName,'QA real load');
  assert.equal((await obs('GetProfileList')).currentProfileName,'Angelthump h264 1440p');
  assert.equal((await obs('GetRecordStatus')).outputActive,false);
  assert.equal((await obs('GetStreamStatus')).outputActive,false);
  const saved=(await obs('GetCurrentProgramScene')).currentProgramSceneName;
  const sceneName='A15 still comparison';
  await obs('CreateScene',{sceneName});
  const shot=async(sourceName,dest)=>{
    const data=await obs('GetSourceScreenshot',{sourceName,imageFormat:'png',imageWidth:1280});
    await writeFile(dest,Buffer.from(data.imageData.split(',')[1],'base64'),{flag:'wx'});
  };
  try {
    for(const [room,[liveScene,sourceName]] of Object.entries(rooms)) {
      await obs('SetCurrentProgramScene',{sceneName:liveScene});await sleep(2500);
      const {filters}=await obs('GetSourceFilterList',{sourceName});
      const looks=filters.filter(f=>f.filterKind==='shader_filter');
      assert.equal(looks.length,1);const [f]=looks;
      assert.equal(f.filterEnabled,false);
      const prefix=path.join(out,label+'-'+room+'-'),inputName='A15 held '+room;
      await shot(sourceName,prefix+'source.png');
      await obs('CreateInput',{sceneName,inputName,inputKind:'image_source',inputSettings:{file:prefix+'source.png'}});
      try {
        await obs('SetCurrentProgramScene',{sceneName});await sleep(1200);
        await shot(inputName,prefix+'bare.png');
        const filter={sourceName:inputName,filterName:f.filterName};
        await obs('CreateSourceFilter',{...filter,filterKind:f.filterKind,filterSettings:f.filterSettings});
        for(const [name,on] of [['on',true],['off',false]]) {
          await obs('SetSourceFilterEnabled',{...filter,filterEnabled:on});await sleep(1100);
          await shot(inputName,prefix+name+'.png');
        }
      } finally {await obs('RemoveInput',{inputName});}
    }
  } finally {
    await obs('SetCurrentProgramScene',{sceneName:saved});
    await obs('RemoveScene',{sceneName});
  }
}
try {
  if(mode==='shader-proof') {
    await shaderProof();
  } else {
    await configure();
    collectingPaths=true;
    await obs('StartRecord');recording=true;
    for(let i=0;i<40 && !(await obs('GetRecordStatus')).outputActive;i++) await sleep(250);
    assert((await obs('GetRecordStatus')).outputActive);
    sampleGpu();
    for(const room of Object.keys(rooms)) {
      await measure(room);
      await writeFile(path.join(out,label+'.partial.json'),JSON.stringify(result));
    }
    assert(result.gpu.length>100);
    await writeFile(file,JSON.stringify(result),{flag:'wx'});
  }
} finally {
  try {
    if(recording && (await obs('GetRecordStatus')).outputActive) {
      const stop=await obs('StopRecord');recordPath(stop.outputPath);await sleep(600);
    }
    await pathWrites;
  } finally { for(const child of children) if(child.exitCode===null) child.kill(); for(const ws of sockets) ws.close(); }
}
