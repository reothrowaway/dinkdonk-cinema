// A32. One complete visit with two rooms, NVENC and the local film bridge.
import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import {connectOBS,cmd,room,until,sleep,dir,pageBase,debug} from './perf32-session.mjs';
import {rpc} from './walker-audit-cdp.mjs';
import {guard} from './perf32-guard.mjs';
const [rate,label,arm]=process.argv.slice(2);
assert(['30','60','unlimited'].includes(rate)&&/^[a-z0-9-]+$/.test(label));
const file=dir+'/'+label, baseline=!arm;
assert(baseline||['refresh','gate','cull'].includes(arm));
assert(!fs.existsSync(file+'.json'));
const A='auditorium',L='lobby',scenes={[A]:'DinkDonk Cinema',[L]:'DinkDonk Lobby'};
const aud=(c,f)=>cmd(A,c,f),lob=(c,f)=>cmd(L,c,f);
const s=await connectOBS(),req=s.req;
const goto=n=>req('SetCurrentProgramScene',{sceneName:scenes[n]});
const version=await(await fetch(debug+'/json/version')).json();
const b=await rpc(version.webSocketDebuggerUrl);
const p={},errors=[],rows=[],data={rate,label,arm,errors,rows};
const json=async route=>(await fetch(pageBase+route)).json();
const snapshot=async()=>{
  const state=await json('/ctl/room-state'), r=await json('/ctl/room-roster');
  const places={};for(const e of r.roster)places[e.place]=(places[e.place]||0)+1;
  return {places,roster:r.roster.length,seated:state.auditorium.seated,waiting:state.auditorium.waiting,phase:state.auditorium.show.phase};
};
const processes=async()=>(await b.call('SystemInfo.getProcessInfo')).processInfo;
async function memory(){
  const procs=await processes();
  const ids=procs.map(x=>+x.id).join(',');
  const ws=JSON.parse(execFileSync('powershell.exe',['-NoProfile','-Command','Get-Process -Id '+ids+' | Select-Object Id,WorkingSet64,PrivateMemorySize64 | ConvertTo-Json -Compress'],{windowsHide:true,encoding:'utf8'}));
  return procs.map(x=>({...x,...ws.find(w=>w.Id===x.id)}));
}
const pose=n=>p[n].ev(`({age:performance.now(),cam:document.querySelector('#cam').style.transform,
 look:document.querySelector('#stage').dataset.cinemaFilter,walkers:document.querySelectorAll('.w').length,
 seated:document.querySelectorAll('.w.sit').length,bubbles:document.querySelectorAll('#bubbles>*').length,
 keyed:document.documentElement.classList.contains('film-aperture'),shot:window.DD_SHOTS?.state()?.state,
 cards:document.querySelectorAll('.pscr-card').length,gl:!!document.querySelector('#stage.glroom')})`);
async function capture(n,name){

  const {imageData}=await req('GetSourceScreenshot',{sourceName:scenes[n],imageFormat:'jpg',imageWidth:1280,imageCompressionQuality:92});
  fs.writeFileSync(file+'-'+name+'.jpg',Buffer.from(imageData.split(',')[1],'base64'));
}
async function counters(n){
  const [m,procs,obs]=await Promise.all([p[n].call('Performance.getMetrics'),processes(),req('GetStats')]);
  const gpu=procs.find(x=>x.type==='GPU');
  return {obs,gpu:gpu.cpuTime,id:gpu.id,main:m.metrics.find(x=>x.name==='ThreadTime').value};
}
async function measure(n,name,action,duration){
  const a=await counters(n),start=await p[n].ev('performance.now()'),wall=Date.now();
  if(action)await action();
  if(typeof duration==='function')await duration();
  else await sleep(Math.max(0,duration-(Date.now()-wall)));
  const end=await p[n].ev('performance.now()'),z=await counters(n);
  const ts=await p[n].ev('window.perf32.filter(t=>t>='+start+'&&t<='+end+')');
  assert.equal(z.id,a.id);
  const row={n,name,wall,ms:end-start,first:ts[0]-start,tail:end-ts.at(-1),frames:ts.length,
    gaps:ts.slice(1).map((t,i)=>t-ts[i]),cpu:1000*(z.main-a.main),gpu:1000*(z.gpu-a.gpu),
    render:z.obs.renderTotalFrames-a.obs.renderTotalFrames,lag:z.obs.renderSkippedFrames-a.obs.renderSkippedFrames,
    skip:z.obs.outputSkippedFrames-a.obs.outputSkippedFrames,output:z.obs.outputTotalFrames-a.obs.outputTotalFrames,
    renderMs:z.obs.averageFrameRenderTime,pose:await pose(n)};
  rows.push(row);
  fs.writeFileSync(file+'.partial.json',JSON.stringify(data));
  console.log(n,name,ts.length,Math.round(row.ms),Math.round(Math.max(row.first,...row.gaps)),row.pose.cam,row.lag,row.skip);
  return row;
}
const scale=async n=>Number((await pose(n)).cam.match(/scale\(([^)]+)\)/)?.[1]);
async function moves(n){
  for(let i=0;i<2;i++){
    for(let k=0;k<4;k++){
      await measure(n,'in',()=>cmd(n,'random'),2400);
      if(await scale(n)>=2.59)break;
      try{await until(async()=>await scale(n)>=2.59,'close',4);break}catch{
        (data.incomplete??=[]).push(rows.pop());assert(k<3,'missing close-up');await cmd(n,'wide');await sleep(2500);
      }
    }
    if(!i)await capture(n,n+'-close');
    await measure(n,'out',()=>cmd(n,'wide'),2400);
    await until(async()=>await scale(n)<=1.005,'wide',8);
  }
}
async function bridge(what){
  const r=await fetch('http://127.0.0.1:18783/'+what,{method:'POST',body:'{}',signal:AbortSignal.timeout(5000)});
  assert(r.ok,what+' '+r.status);
}
let recording=false,timing=false,messages=0;
const chat=new WebSocket('ws://127.0.0.1:18781/__dgg_chat_ws');
chat.onmessage=e=>{if(typeof e.data==='string'&&e.data.startsWith('MSG '))messages++};
try{
  assert(!(await req('GetRecordStatus')).outputActive);
  assert.equal(path.resolve((await req('GetRecordDirectory')).recordDirectory),path.resolve(dir,'recordings'));
  for(const {inputName,inputKind} of (await req('GetInputList')).inputs){
    if(inputKind.startsWith('wasapi')||inputKind==='ffmpeg_source'){
      await req('SetInputMute',{inputName,inputMuted:true});assert((await req('GetInputMute',{inputName})).inputMuted);
    }
  }
  for(const [n,inputName] of [[L,'Browser'],[A,'Browser 3']]){
    const x=(await req('GetInputSettings',{inputName})).inputSettings;
    assert(x.url.startsWith(pageBase+'/'+n+(baseline?'':'-qa')+'.html?everyone=1')&&x.width===2560&&x.height===1440);
    assert(Boolean(x.fps_custom)===(rate!=='60')&&(rate==='60'||x.fps===(rate==='30'?30:1000)));
    p[n]=await room(n,m=>{
      if(m.method==='Runtime.exceptionThrown')errors.push([n,m.params.exceptionDetails.exception?.description]);
      if(m.method==='Runtime.consoleAPICalled'&&m.params.type==='error')errors.push([n,m.params.args.map(a=>a.value||a.description).join(' ')]);
    });
    await cmd(n,'director',{on:false});await cmd(n,'zoom',{value:2.6});await cmd(n,'wide');
  }
  await goto(L);await aud('phaseAuto',{on:false});await aud('phase',{value:'seating'});await aud('screen',{value:'film'});
  const options=JSON.parse(fs.readFileSync('../standby/cache/movie-suggest.json')).items.filter(x=>x.status==='added').slice(0,8).map(({film:{title,year,poster}})=>({title,year,poster}));
  assert.equal(options.length,8);
  const r=await fetch(pageBase+'/dd/draft',{method:'POST',headers:{'content-type':'application/json','x-dd-draft':'1',Origin:pageBase},body:JSON.stringify({title:'DinkDonk',type:'Single Choice',state:'building',options})});
  assert(r.ok);assert.equal((await json('/dd/draft.json')).draft.options.length,8);
  await lob('pollscreen',{on:false});
  await sleep(3500);
  console.log('setup',await snapshot(),await pose(L),await pose(A));
  await until(async()=>{let a=await pose(A);return a.gl&&a.keyed&&a.seated>=110},'full keyed auditorium',90);
  while((await pose(L)).age<(baseline?600000:25000))await sleep(2500);
  if(!baseline){
    assert(await p[L].ev("new URLSearchParams(location.search).get('tour32')")===(arm==='gate'?null:arm));
    assert(await p[A].ev("new URLSearchParams(location.search).get('entrygate')")===(arm==='gate'?'1':null));
    await p[L].ev("window.loss32=[];for(const type of ['contextlost','webglcontextlost','webglcontextrestored','contextrestored'])document.addEventListener(type,e=>loss32.push([type,e.target.id]),true);void 0");
  }
  data.start=await snapshot();data.memory=await memory();
  guard('TIMING');timing=true;
  for(const n of [L,A])await p[n].ev('window.perf32=[];if(!window.track32){window.track32=true;requestAnimationFrame(function tick(){perf32.push(performance.now());requestAnimationFrame(tick)})}');
  await req('StartRecord');recording=true;
  await sleep(2400);assert((await req('GetRecordStatus')).outputActive);
  data.media=await req('GetMediaInputStatus',{inputName:'Game Capture'});assert.equal(data.media.mediaState,'OBS_MEDIA_STATE_PLAYING');
  await capture(L,'wide');
  if(!baseline){
    await measure(L,'settled',null,3500);
    await lob('pollscreen',{on:true});await sleep(7000);
    await until(async()=>(await pose(L)).cards>=56,'8 films',20);
    await measure(L,'poll',null,3000);
    for(let i=1;i<=3;i++){
      await measure(L,'poll-in-'+i,()=>lob('pollzoom'),5200);
      assert(await scale(L)>3);
      if(i===3)await capture(L,'poll-close');
      await measure(L,'poll-out-'+i,()=>lob('wide'),5200);
      assert(await scale(L)<1.02);
    }
    await capture(L,'returned');
    data.loss=await p[L].ev('loss32');
    await lob('pollscreen',{on:false});
    if(arm==='gate'){
      await goto(A);await sleep(5000);
      await measure(A,'settled',null,4000);
      await measure(A,'down',async()=>{await aud('phase',{value:'dim'});await aud('random')},6300);
      await measure(A,'up',async()=>{await aud('phase',{value:'seating'});await aud('wide')},6300);
    }
  }else{
    await measure(L,'settled',null,12000);
    await moves(L);
    await lob('pollscreen',{on:true});await sleep(7500);
    await until(async()=>(await pose(L)).cards>=56,'8 films in 4 strips',20);
    await capture(L,'poll');
    await measure(L,'poll',null,14000);
    await lob('pollscreen',{on:false});await sleep(4200);
    for(const [n,what] of [[A,'cinema'],[L,'lobby']]){
      await measure(n,'warm',()=>bridge('warm-'+what),5100);
      await measure(n,'panel',()=>bridge('cut-to-'+what),2400);
      assert.equal((await req('GetCurrentProgramScene')).currentProgramSceneName,scenes[n]);
    }
    await sleep(3600);
    await measure(A,'raw',()=>goto(A),2600);
    await sleep(2300);await capture(A,'seated');
    await measure(A,'settled',null,12000);
    await moves(A);
    await measure(A,'down',async()=>{await aud('phase',{value:'dim'});await aud('random')},6300);
    await measure(A,'up',async()=>{await aud('phase',{value:'seating'});await aud('wide')},6300);
    await measure(L,'raw',()=>goto(L),2600);
    await sleep(2000);
    await measure(L,'fly',()=>lob('fly'),()=>until(async()=>(await req('GetCurrentProgramScene')).currentProgramSceneName===scenes[A],'fly',115));
    await aud('phase',{value:'film'});await p[A].ev('DD_SHOTS.prepare()');await aud('wide');await sleep(5500);
    for(const [name,target] of [['t1','film'],['t2','hold'],['t3','idle']]){
      await measure(A,name,()=>aud('shot',{value:name}),()=>until(()=>p[A].ev('DD_SHOTS.state().state==='+JSON.stringify(target)),name,80));
      assert.equal((await req('GetCurrentProgramScene')).currentProgramSceneName,name==='t1'?'Film fullscreen':scenes[A]);
    }
  }
  data.messages=messages;assert(messages>0);
  data.record=await req('GetRecordStatus');assert(data.record.outputActive);
  data.end=await snapshot();data.endMemory=await memory();
  fs.writeFileSync(file+'.json',JSON.stringify(data));
}finally{
  try{
    if(recording){
      const result=await req('StopRecord');console.log('Stopped',result.outputPath);
      fs.writeFileSync(file+'.record',result.outputPath);
    }
  }finally{
    if(timing)guard('setup');
    for(const c of Object.values(p))c.close();s.close();chat.close();b.close();
  }
}
