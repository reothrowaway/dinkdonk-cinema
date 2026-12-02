import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { createInterface } from 'node:readline';
import { setTimeout as sleep } from 'node:timers/promises';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const [label, mode='60', variant='base', action='bench'] = process.argv.slice(2);
assert(typeof label==='string' && /^[\w-]+$/.test(label) && ['30','60','edge'].includes(mode));
assert(['base','matrix','hidden'].includes(variant));
assert(['bench','profile','pictures','capability','walker-writes','hidden-work','priority-obs','priority-helpers'].includes(action));
const trace = action === 'profile';
const out = fileURLToPath(new URL('../qa-night/a16/', import.meta.url));
mkdirSync(out,{recursive:true});
const obsId = Number(readFileSync(path.join(out,'obs.pid'),'utf8').replace(/\uFEFF/g,'').trim());
assert(Number.isSafeInteger(obsId) && obsId > 0);
const base = 'http://127.0.0.1:18780';
const debug = mode === 'edge' ? 18785 : 18783;
const rooms = ['lobby','auditorium'];
const scene = {lobby:'Lobby', auditorium:'Auditorium'};
const result = {label,mode,variant,action,windows:[],exceptions:[],created:new Date().toISOString()};
const save=()=>writeFileSync(path.join(out,label+'.json'),JSON.stringify(result));
const sockets=[], clients={}, events=[], messages={lobby:0,auditorium:0};
let os, stress, restorePriority;
async function connect(url,obs=false,onEvent=()=>{}) {
  const ws=new WebSocket(url), pending=new Map(); sockets.push(ws);
  let seq=0, ready;
  await new Promise((resolve,reject)=>{
    ready=resolve; ws.onerror=()=>reject(Error('WebSocket '+new URL(url).port));
    ws.onopen=()=>{if(!obs)resolve()};
    ws.onmessage=({data})=>{
      const m=JSON.parse(data);
      if(obs && m.op===0){assert(!m.d.authentication);ws.send(JSON.stringify({op:1,d:{rpcVersion:1,eventSubscriptions:0}}));}
      if(obs && m.op===2)ready();
      const p=pending.get(obs?m.d?.requestId:m.id);
      if(!p){onEvent(m);return;}
      pending.delete(p.id);clearTimeout(p.timer);
      const err=obs ? !m.d.requestStatus.result && m.d.requestStatus.comment : m.error?.message;
      if(err)p.reject(Error(p.method+' '+err));else p.resolve((obs?m.d.responseData:m.result)??{});
    };
  });
  return (method,params={})=>new Promise((resolve,reject)=>{
    const id=obs?String(++seq):++seq;
    const timer=setTimeout(()=>{pending.delete(id);reject(Error('timeout '+method))},30000);
    pending.set(id,{id,method,resolve,reject,timer});
    ws.send(JSON.stringify(obs?{op:6,d:{requestType:method,requestData:params,requestId:id}}:{id,method,params}));
  });
}
async function cmd(room,command){
  assert((await fetch(base+'/ctl/cmd',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({...command,page:room})})).ok);
}
const get=async route=>(await fetch('http://127.0.0.1:'+debug+route)).json();
const evaluate=async (room,expression)=>{
  const v=await clients[room]('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});
  assert(!v.exceptionDetails,JSON.stringify(v.exceptionDetails));return v.result.value;
};
const urlFor=r=>{
  const u=new URL('/'+r+(variant==='base'||r==='lobby'?'.html':'-qa.html'),base);
  const flags={everyone:'1',ctl:'1',relay:'127.0.0.1:18781',bridge:'0',flybridge:'127.0.0.1:18782',director:'0',a16:variant,qaRate:mode};
  if(action==='pictures' && r==='auditorium')flags.glab='1';
  if(r==='lobby') {flags.fit='cover';flags.a16='base';}
  u.search=new URLSearchParams(flags);return u.href;
};
function summarize(t,lo,hi){
  const frames=t.filter(x=>x>=lo&&x<=hi), gaps=frames.slice(1).map((v,i)=>v-frames[i]).sort((a,b)=>a-b);
  return {n:frames.length,fps:frames.length*1000/(hi-lo),first:frames.length?frames[0]-lo:null,p95:gaps[Math.floor(gaps.length*.95)],worst:gaps.at(-1),late:gaps.filter(v=>v>1.5*1000/(Number(mode)||60)).length};
}
let finishTrace;
const browserEvent=m=>{
  if(m.method==='Tracing.dataCollected')for(const e of m.params.value){
    if(e.ph==='M' || e.name==='TimeStamp' || (e.ph==='X' && ['UpdateLayoutTree','Layout','PrePaint','Paint','Layerize','MinorGC','MajorGC','RasterTask','CompositeLayers'].includes(e.name)))events.push(e);
  }
  if(m.method==='Tracing.tracingComplete')finishTrace();
};
async function run(){
  const obs=await connect('ws://127.0.0.1:18784',true);
  assert.equal((await obs('GetSceneCollectionList')).currentSceneCollectionName,'A16');
  assert.equal((await obs('GetProfileList')).currentProfileName,'A16');
  for(const type of ['Stream','Record']) assert.equal((await obs('Get'+type+'Status')).outputActive,false);
  const browser=await connect((await get('/json/version')).webSocketDebuggerUrl,false,browserEvent);
  const program=async r=>{
    if(mode==='edge')await clients[r]('Page.bringToFront');
    else await obs('SetCurrentProgramScene',{sceneName:scene[r]});
  };
  await obs('SetCurrentSceneTransition',{transitionName:'Cut'});
  for(const r of rooms){
    const settings=(await obs('GetInputSettings',{inputName:r})).inputSettings;
    const url=urlFor(r);
    if(mode==='edge'){
      // Blank the two portable browser sources to avoid timing a second rendering pair.
      if(settings.url!=='about:blank')await obs('SetInputSettings',{inputName:r,inputSettings:{url:'about:blank'}});
      const targets=await get('/json/list');
      const old=targets.find(t=>t.type==='page' && new URL(t.url).origin===base && new URL(t.url).pathname.startsWith('/'+r));
      const target=old??await browser('Target.createTarget',{url:'about:blank',background:true});
      const id=target.targetId??target.id;
      const t=(await get('/json/list')).find(v=>v.id===id);
      clients[r]=await connect(t.webSocketDebuggerUrl);
      await clients[r]('Emulation.setDeviceMetricsOverride',{width:2560,height:1440,deviceScaleFactor:1,mobile:false});
      if(!old||old.url!==url)await clients[r]('Page.navigate',{url});
    }else{
      if(settings.url!==url || (settings.fps_custom??false)!==(mode==='30') || settings.fps!==Number(mode)){
        await obs('SetInputSettings',{inputName:r,inputSettings:{url,fps:Number(mode),fps_custom:mode==='30',shutdown:false,restart_when_active:false}});
      }
      await program(r);
      let t;
      for(let i=0;i<80&&!t;i++){
        t=(await get('/json/list')).find(t=>t.url===url ||
          (action==='capability' && t.url.startsWith(url+'&glroom=0')));
        if(!t)await sleep(250);
      }
      assert(t,'missing '+r+' page');
      clients[r]=await connect(t.webSocketDebuggerUrl,false,m=>{
        if(m.method==='Runtime.exceptionThrown')result.exceptions.push([r,m.params.exceptionDetails.text]);
        if(m.method==='Network.webSocketFrameReceived' && m.params.response.payloadData.startsWith('MSG '))messages[r]++;
      });
    }
    await clients[r]('Runtime.enable');
    if(trace)await clients[r]('Network.enable');
    await cmd(r,{cmd:'director',on:false});await cmd(r,{cmd:'wide'});
    if(r==='auditorium')await cmd(r,{cmd:'phase',value:'seating'});
  }
  await program('lobby');
  const censusExpr="({width:innerWidth,height:innerHeight,dpr:devicePixelRatio,hidden:document.hidden,walkers:document.querySelectorAll('.w').length,seated:document.querySelectorAll('.w.sit').length,gl:!!document.querySelector('#stage.glroom'),cam:document.querySelector('#cam')?.style.transform})";
  if(action==='capability'){
    result.capability={};
    for(const r of ['auditorium','lobby']){
      await program(r);await sleep(18000);
      result.capability[r]=await evaluate(r,`(async()=>{
        const gl=document.createElement('canvas').getContext('webgl2');
        const ext=gl?.getExtension('WEBGL_debug_renderer_info');
        const renderer=ext&&gl.getParameter(ext.UNMASKED_RENDERER_WEBGL);
        gl?.getExtension('WEBGL_lose_context')?.loseContext();
        const start=performance.now(), t=[];let running=true;
        function frame(){if(running){t.push(performance.now());requestAnimationFrame(frame)}}
        requestAnimationFrame(frame);await new Promise(r=>setTimeout(r,5000));running=false;
        return {renderer,url:location.pathname+location.search,room:${censusExpr},
          fps:t.length*1000/(performance.now()-start),worst:Math.max(0,...t.slice(1).map((v,i)=>v-t[i]))};
      })()`);
    }
    result.completed=true;console.log(result.capability);return;
  }
  for(let i=0;i<60;i++){
    const a=await evaluate('auditorium',censusExpr),l=await evaluate('lobby',censusExpr);
    if(a.gl&&a.walkers>=125&&l.walkers>=3)break;
    if(i===59)throw Error('Room readiness '+JSON.stringify([a,l]));
    if(i===20){await program('auditorium');await sleep(2500);await program('lobby')}
    await sleep(1000);
  }
  if(action==='pictures'){
    const r='auditorium';
    const ev=s=>evaluate(r,s);
    const png=(name,data)=>writeFileSync(path.join(out,label+'-'+name+'.png'),Buffer.from(data.split(',')[1],'base64'));
    await program(r);await sleep(4000);
    result.pictures=[];
    for(const pose of ['wide','close','fade']){
      if(pose==='close'){
        await cmd(r,{cmd:'zoom',value:2.6});await cmd(r,{cmd:'random'});
      }else if(pose==='fade')await cmd(r,{cmd:'phase',value:'dim'});
      else await cmd(r,{cmd:'wide'});
      for(let i=0;i<100;i++){
        const p=await ev('DD_GLAB.cpuPose()');
        if((pose==='wide'&&p.zoom<1.05)||(pose==='close'&&p.zoom>2.45)||(pose==='fade'&&p.fade>.12&&p.fade<.88))break;
        if(i===99)throw Error('Missing framing '+pose+' '+JSON.stringify(p));
        await sleep(100);
      }
      if(variant==='hidden'){
        await ev('DD_GLAB.captureNextShow()');await program('lobby');
        for(let i=0;i<60&&!await ev('document.hidden');i++)await sleep(50);
        assert(await ev('document.hidden'),'OBS did not hide the source');await sleep(pose==='fade'?450:1100);
        await program(r);
        for(let i=0;i<80&& !await ev('!!DD_GLAB.showPicture()');i++)await sleep(100);
      }else await ev('DD_GLAB.freeze(true)');
      const meta=await ev('DD_GLAB.cpuPose()');
      const candidate=await ev(variant==='hidden'?'DD_GLAB.showPicture()':'DD_GLAB.cpuPicture(true)');
      assert(candidate,'first visible draw did not run');
      const baseline=await ev('DD_GLAB.cpuPicture(false)');
      png(pose+'-reference',baseline);png(pose+'-candidate',candidate);
      const shot=await obs('GetSourceScreenshot',{sourceName:r,imageFormat:'png',imageWidth:1280,imageHeight:720});
      png(pose+'-room',shot.imageData);
      const pair=variant==='matrix'?await ev('DD_GLAB.cpuDrawPair()'):null;
      result.pictures.push({pose,...meta,identical:candidate===baseline,pair});
      await ev('DD_GLAB.freeze(false)');
    }
    await cmd(r,{cmd:'phase',value:'seating'});result.completed=true;console.log(result.pictures);return;
  }
  await sleep(trace || ['walker-writes','hidden-work'].includes(action) ? 4500 : 30000);
  if(label.includes('stress')){
    const helper=fileURLToPath(new URL('./cpu-stress.mjs',import.meta.url));
    stress=spawn(process.execPath,[helper],{stdio:'ignore',windowsHide:true});await sleep(3500);
    assert(stress.exitCode===null,'stress stopped');
  }
  if(action==='walker-writes'){
    await program('lobby');
    result.writes=[];
    for(const phase of ['settled','zoom']){
      if(phase==='zoom'){await cmd('lobby',{cmd:'zoom',value:2.6});await cmd('lobby',{cmd:'random'});}
      const sample=await evaluate('lobby',`(async()=>{
        let all=0,walker=0,body=0,figure=0;const changed=new Set();
        const observer=new MutationObserver(records=>{for(const rec of records){
          all++;const el=rec.target,host=el.closest('.w');if(!host)continue;
          walker++;changed.add(host);if(host===el)figure++;if(el.classList.contains('bod'))body++;
        }});
        observer.observe(document.querySelector('#world'),{subtree:true,attributes:true,attributeFilter:['style']});
        const start=performance.now();await new Promise(r=>setTimeout(r,5000));
        observer.disconnect();return {seconds:(performance.now()-start)/1000,all,walker,body,figure,
          changed:changed.size,walkers:document.querySelectorAll('.w').length};
      })()`);
      result.writes.push({phase,...sample});
    }
    result.completed=true;console.log(result.writes);return;
  }
  if(action==='hidden-work'){
    result.offscreen={};
    for(const r of rooms){
      await program(rooms.find(x=>x!==r));await sleep(2500);
      assert(await evaluate(r,'document.hidden'));
      result.offscreen[r]=await evaluate(r,`(async()=>{
        let writes=0,plateDraws=0,frames=0;
        const gl=document.querySelector('#glroom')?.getContext('webgl2');
        const draw=gl?.drawArrays;
        if(gl)gl.drawArrays=function(type,...args){if(type===gl.TRIANGLE_STRIP)plateDraws++;return draw.call(this,type,...args)};
        const obs=new MutationObserver(records=>{writes+=records.length});
        obs.observe(document.querySelector('#world'),{subtree:true,attributes:true,attributeFilter:['style']});
        let handle;function raf(){frames++;handle=requestAnimationFrame(raf)}handle=requestAnimationFrame(raf);
        const start=performance.now();try{
          await new Promise(r=>setTimeout(r,6000));return {seconds:(performance.now()-start)/1000,writes,plateDraws,frames};
        }finally{obs.disconnect();cancelAnimationFrame(handle);if(gl)gl.drawArrays=draw}
      })()`);
    }
    result.completed=true;console.log(result.offscreen);return;
  }
  os=spawn('powershell',['-NoProfile','-ExecutionPolicy','Bypass','-File',fileURLToPath(new URL('./cpu-snapshot.ps1',import.meta.url)),String(obsId)],{windowsHide:true,stdio:['pipe','pipe','inherit']});
  const lines=createInterface({input:os.stdout})[Symbol.asyncIterator]();
  const snap=async(command='s')=>{os.stdin.write(command+'\n');const v=await lines.next();assert(!v.done);return JSON.parse(v.value)};
  await snap();
  const priorityCommand={'priority-obs':'raise-obs','priority-helpers':'raise-helpers'}[action];
  if(priorityCommand)restorePriority=()=>snap('restore');
  result.obsStart=await obs('GetStats');
  for(const r of rooms) {
    await evaluate(r,"(()=>{if(!window.cpu16){const b=window.cpu16={t:[]};function f(){b.t.push(performance.now());if(b.t.length>20000)b.t.splice(0,10000);requestAnimationFrame(f)}requestAnimationFrame(f)}return true})()");
    if(trace){
      await clients[r]('Profiler.enable');
      await clients[r]('Profiler.setSamplingInterval',{interval:500});
      await evaluate(r,'window.cpuChat16={MSG:[],room:[]}');
      for(const type of ['WebSocket','EventSource']){
        const c=clients[r];
        const proto=(await c('Runtime.evaluate',{expression:type+'.prototype',objectGroup:'cpu-chat'})).result.objectId;
        const instances=(await c('Runtime.queryObjects',{prototypeObjectId:proto,objectGroup:'cpu-chat'})).objects.objectId;
        await c('Runtime.callFunctionOn',{objectId:instances,functionDeclaration:`function(){
          for(const s of this){
            const url=new URL(s.url);
            if(!(url.port==='18781' && url.pathname==='/__dgg_chat_ws') &&
               !(url.port==='18780' && url.pathname==='/ctl/room'))continue;
            const original=s.onmessage;
            if(!original || original.a16Timed)continue;
            function timed(e){
              const key=url.port==='18780'?'room':typeof e.data==='string' && e.data.startsWith('MSG ')?'MSG':null;
              if(!key)return original.call(this,e);
              const start=performance.now();
              try{return original.call(this,e)}finally{window.cpuChat16[key].push(performance.now()-start)}
            }
            timed.a16Timed=true;s.onmessage=timed;
          }
        }`});
        await c('Runtime.releaseObjectGroup',{objectGroup:'cpu-chat'});
      }
    }
  }
  async function window(r,phase,seconds,commands=[],cut=false){
    const other=rooms.find(x=>x!==r);
    const rec={r,phase,seconds,messages:{...messages}};
    if(mode==='edge')rec.edgeBefore=(await browser('SystemInfo.getProcessInfo')).processInfo;
    if(trace){
      events.length=0;
      await browser('Tracing.start',{categories:'devtools.timeline,blink.user_timing,cc,gpu,viz,toplevel,disabled-by-default-devtools.timeline',transferMode:'ReportEvents'});
      for(const x of rooms){await clients[x]('Profiler.start');await evaluate(x,"console.timeStamp('A16-"+x+"')")}
    }
    rec.startCpu=await snap(priorityCommand);
    const t0=await evaluate(r,trace?"(console.timeStamp('A16-window-start'),performance.now())":'performance.now()');const start=performance.now();
    if(cut)await program(r);
    for(const c of commands)await cmd(r,c);
    await sleep(Math.max(0,seconds*1000-(performance.now()-start)));
    const [t1,frames]=await evaluate(r,trace?"[performance.now(),cpu16.t.splice(0),console.timeStamp('A16-window-end')]":'[performance.now(),cpu16.t.splice(0)]');
    rec.wall=(performance.now()-start)/1000;rec.endCpu=await snap();
    rec.frames=summarize(frames,t0,t1);
    rec.hidden=await evaluate(other,censusExpr);rec.census=await evaluate(r,censusExpr);
    if(mode==='edge')rec.edgeAfter=(await browser('SystemInfo.getProcessInfo')).processInfo;
    assert(!rec.census.hidden && rec.hidden.hidden,'Unexpected foreground/background state');
    rec.msgCount=messages[r]-rec.messages[r];rec.hiddenMsg=messages[other]-rec.messages[other];
    if(trace){
      rec.profiles={};
      const finished=new Promise(resolve=>{finishTrace=resolve});
      await browser('Tracing.end');await finished;
      for(const x of rooms)rec.profiles[x]=(await clients[x]('Profiler.stop')).profile;
      rec.handlers={};
      for(const x of rooms)rec.handlers[x]=await evaluate(x,'({MSG:cpuChat16.MSG.splice(0),room:cpuChat16.room.splice(0)})');
      const startMark=events.find(e=>e.name==='TimeStamp' && e.args.data.message==='A16-window-start');
      const endMark=events.find(e=>e.name==='TimeStamp' && e.args.data.message==='A16-window-end');
      assert(startMark && endMark,'missing trace window markers');
      rec.events=events.filter(e=>e.ph==='M'||e.name==='TimeStamp'||(e.ts>=startMark.ts && e.ts<endMark.ts))
        .map(e=>e.ph==='M'||e.name==='TimeStamp'?e:{name:e.name,ph:e.ph,pid:e.pid,tid:e.tid,ts:e.ts,dur:e.dur,tdur:e.tdur});
    }
    result.windows.push(rec);save();
    console.log(r,phase,rec.frames.fps.toFixed(1),Math.round(rec.frames.worst??0),rec.census.walkers,'hidden',rec.hidden.hidden);
  }
  const zoom=[{cmd:'zoom',value:2.6},{cmd:'random'}], wide=[{cmd:'wide'}];
  for(const r of ['auditorium','lobby']){
    await window(r,'cut',2,[],true);
    await window(r,'settled',trace?4:6);
    await window(r,'zoom',4,zoom);
    await window(r,'wide',4,wide);
    if(!trace){await window(r,'zoom2',4,zoom);await window(r,'wide2',4,wide)}
    if(r==='auditorium'){
      await window(r,'fadeDownZoom',7,[{cmd:'phase',value:'dim'},...zoom]);
      await window(r,'fadeUpWide',7,[{cmd:'phase',value:'seating'},...wide]);
    }
  }
  result.obsEnd=await obs('GetStats');result.completed=true;
}
try{await run()}catch(e){result.error=e.message;console.error(e);process.exitCode=1}
finally{
  try { if(restorePriority)await restorePriority(); }
  finally {save();for(const ws of sockets)ws.close();os?.stdin.end();stress?.kill();}
}
