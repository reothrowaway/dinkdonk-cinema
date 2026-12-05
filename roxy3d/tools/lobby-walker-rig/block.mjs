import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {execFileSync} from 'node:child_process';
import {connectOBS,room,cmd,dir,sleep,until} from './session.mjs';
const [arm,mode,label]=process.argv.slice(2);
assert(['A','B'].includes(arm)&&['30','60','unlimited','stress','real30','realunlimited'].includes(mode));
assert(/^[A-Za-z0-9-]+$/.test(label));
const real=mode.startsWith('real');
const output=path.join(dir,label+'.json');
assert(!fs.existsSync(output));
const claims=fs.readFileSync('../standby/WORKING-ON.md','utf8').split(/\r?\n/);
assert(claims.some(s=>s.startsWith('Astra job 23 | TIMING')));
assert(!claims.some(s=>!s.startsWith('Astra job 23')&&/headless|TIMING/i.test(s)));
assert(!/blender\.exe/i.test(execFileSync('nvidia-smi',{encoding:'utf8',windowsHide:true})));
const usage=[...fs.readFileSync(dir+'/usage-watch.log','utf8').matchAll(/weekly used:\s*([\d.]+)%/g)].at(-1);
assert(usage&&Number(usage[1])<95);
const disk=()=>{const x=fs.statfsSync('C:/');assert(x.bavail*x.bsize>=10e9,'Disk stop')};
disk();
const s=await connectOBS(), req=s.req;
const v=await req('GetVersion');assert.equal(v.obsVersion,'32.2.2');assert.equal((await req('GetSceneCollectionList')).currentSceneCollectionName,'A23'+arm);
const scene=name=>req('SetCurrentProgramScene',{sceneName:name});
const sceneName={auditorium:'DinkDonk Cinema',lobby:'DinkDonk Lobby'};
const rows=[],errors=[],pictures=[],incompleteMoves=[],rooms={};
const chat=new WebSocket('ws://127.0.0.1:18781/__dgg_chat_ws');
let messages=0,recording=false;
chat.onmessage=({data})=>{if(typeof data==='string'&&data.startsWith('MSG '))messages++};
const journal=(name,data)=>fs.appendFileSync(dir+'/'+name+'.jsonl',JSON.stringify(data)+'\n');
const aud=(c,f)=>cmd('auditorium',c,f),lob=(c,f)=>cmd('lobby',c,f);
const probe=`(()=>{
  const gl=document.createElement('canvas').getContext('webgl'), ext=gl?.getExtension('WEBGL_debug_renderer_info');
  const result=ext&&gl.getParameter(ext.UNMASKED_RENDERER_WEBGL);gl?.getExtension('WEBGL_lose_context')?.loseContext();return result;
})()`;
const pose=`({transform:document.querySelector('#cam')?.style.transform,look:document.querySelector('#stage')?.dataset.cinemaFilter,walkers:document.querySelectorAll('.w').length,
  keyed:document.documentElement.classList.contains('film-aperture'),shot:window.DD_SHOTS?.state()?.state})`;
async function clocks(page){
  const {metrics}=await page.call('Performance.getMetrics');
  return Object.fromEntries(metrics.map(m=>[m.name,m.value]));
}
async function shot(roomName,moment){
  if(!/pilot|picture/.test(label))return;
  const file=label+'-'+roomName+'-'+moment+'.jpg';
  const {imageData}=await req('GetSourceScreenshot',{sourceName:sceneName[roomName],imageFormat:'jpg',imageWidth:1920,imageCompressionQuality:90});
  fs.writeFileSync(dir+'/'+file,Buffer.from(imageData.split(',')[1],'base64'));pictures.push(file);
}
async function measure(roomName,moment,action,msOrWait){
  disk();
  const p=rooms[roomName], a=await clocks(p),before=await req('GetStats');
  const start=await p.ev('performance.now()'),wall=Date.now();
  if(action)await action();
  if(typeof msOrWait==='function')await msOrWait();
  else await sleep(Math.max(0,msOrWait-(Date.now()-wall)));
  const end=await p.ev('performance.now()'),endWall=Date.now(),after=await req('GetStats'),b=await clocks(p);
  const t=await p.ev('a23Frames.filter(t=>t>='+start+'&&t<='+end+')');
  const row={room:roomName,moment,start:wall,end:endWall,ms:end-start,frames:t.length,firstFrameMs:t.length?t[0]-start:null,lastFrameTailMs:t.length?end-t.at(-1):null,gaps:t.slice(1).map((v,i)=>v-t[i]),
    renderSkips:after.renderSkippedFrames-before.renderSkippedFrames,renderTotal:after.renderTotalFrames-before.renderTotalFrames,
    outputSkips:after.outputSkippedFrames-before.outputSkippedFrames,outputTotal:after.outputTotalFrames-before.outputTotalFrames,
    obsAverageFrameRenderMs:after.averageFrameRenderTime,rendererMs:1000*(b.ThreadTime-a.ThreadTime),pose:await p.ev(pose)};
  rows.push(row);
  fs.writeFileSync(dir+'/'+label+'.partial.json',JSON.stringify({arm,mode,rows,errors,pictures}));
  console.log(roomName,moment,t.length,Math.round(row.ms));
}
const filmSample=async()=>({recMs:(await req('GetRecordStatus')).outputDuration,
  quad:await rooms.auditorium.ev("(()=>{const b=document.getElementById('world').getBoundingClientRect();return Array.from(document.getElementById('screenpoly').points,p=>[(b.left+p.x*b.width/1920)*.75,(b.top+p.y*b.height/1080)*.75])})()")});
const film=[];
try{
  assert(!(await req('GetRecordStatus')).outputActive);
  const unlimited=mode.includes('unlimited')||mode==='stress';
  for(const [name,input] of [['auditorium','Browser 3'],['lobby','Browser']]){
    const fps=unlimited?1000:mode==='60'?60:30, custom=mode!=='60';
    const {inputSettings:x}=await req('GetInputSettings',{inputName:input});
    assert(x.width===2560&&x.height===1440&&x.url.startsWith('http://127.0.0.1:18780/'+name+'-qa.html?everyone=1'));
    if(x.fps!==fps||x.fps_custom!==custom){
      await req('SetInputSettings',{inputName:input,inputSettings:{fps_custom:custom,fps},overlay:true}); await sleep(1200);
    }
    rooms[name]=await room(name,m=>{
      if(m.method==='Runtime.exceptionThrown') errors.push({room:name,error:m.params.exceptionDetails.exception?.description||m.params.exceptionDetails.text});
      if(m.method==='Runtime.consoleAPICalled'&&m.params.type==='error')errors.push({room:name,error:m.params.args.map(a=>a.value||a.description).join(' ')});
    });
    const renderer=await rooms[name].ev(probe);
    assert(/NVIDIA.*RTX 3050/i.test(renderer),'Wrong renderer in '+name+': '+renderer);
    await rooms[name].ev("window.a23Frames=[];if(!window.a23Loop){window.a23Loop=true;requestAnimationFrame(function tick(){a23Frames.push(performance.now());requestAnimationFrame(tick)})}");
  }
  await lob('setting',{key:'janitor',value:null});await lob('setting',{key:'filterDirector',value:null});await lob('setting',{key:'cinemaFilter',value:null});
  await Promise.all([aud('director',{on:false}),lob('director',{on:false})]);
  await aud('phaseAuto',{on:false});await aud('phase',{value:'seating'});await aud('screen',{value:real?'film':'auto'});await aud('zoom',{value:2.6});await lob('zoom',{value:2.6});
  await scene(sceneName.auditorium);await aud('wide');await lob('wide');
  await until(()=>rooms.auditorium.ev("!!document.querySelector('#stage.glroom') && document.querySelectorAll('.w.sit').length>=8"),'seated real audience',100);
  await until(()=>rooms.lobby.ev("document.querySelectorAll('.w').length>=2"),'populated lobby',80);
  await until(async()=>(await(await fetch('http://127.0.0.1:18782/')).text()).includes('OBS ready'),'film bridge',20);
  const roster=async()=>{
    const [dom,registered,state]=await Promise.all([
      rooms.lobby.ev("document.querySelectorAll('.w').length"),
      fetch('http://127.0.0.1:18780/ctl/room-roster?page=lobby').then(r=>r.json()),
      fetch('http://127.0.0.1:18780/ctl/room-state').then(r=>r.json())
    ]);
    return {dom,registered:registered.roster.length,roomPeople:state.lobby.people,seated:state.auditorium.seated};
  };
  const counts=await roster();
  const actual=await rooms.lobby.ev("(()=>{const w=document.querySelector('.w[style*=translate]');return [getComputedStyle(w).willChange,w.style.transform]})()");
  assert(arm==='A'?actual[0].includes('transform')&&actual[1].startsWith('translate3d'):actual[0]==='auto'&&actual[1].startsWith('translate('));
  const start=Date.now();
  if(real){
    const capture=await req('GetInputSettings',{inputName:'Game Capture'});
    assert(capture.inputKind==='game_capture'&&capture.inputSettings.capture_mode==='window'&&capture.inputSettings.window.endsWith(':vlc.exe'));
    await until(()=>rooms.auditorium.ev("document.documentElement.classList.contains('film-aperture')"),'keyed VLC aperture',20);
    const logs=path.join('../standby/roxy3d/qa-night','obs-portable','config/obs-studio/logs');
    const log=fs.readdirSync(logs).filter(f=>/^\d{4}-.*\.txt$/.test(f)).sort().at(-1);
    await until(()=>{
      const last=fs.readFileSync(path.join(logs,log),'utf8').split(/\r?\n/).findLast(l=>l.includes("[game-capture: 'Game Capture']")&&/texture capture successful|capture stopped/.test(l));
      return last?.includes('texture capture successful');
    },'active VLC shared-texture Game Capture',35);
    const guard=fs.readFileSync(dir+'/guard.out','utf8');assert(guard.includes('connected to OBS')&&!guard.includes('STOPPED RECORDING'));
    process.kill(Number(fs.readFileSync(dir+'/guard.pid')),0);
    assert.equal(path.resolve((await req('GetRecordDirectory')).recordDirectory).toLowerCase(),path.resolve(dir,'recordings').toLowerCase());
    await req('StartRecord');recording=true;
    await until(async()=>(await req('GetRecordStatus')).outputActive,'active QA recording',12);
  }
  await sleep(2300);
  for(const roomName of ['auditorium','lobby']){
    const send=roomName==='lobby'?lob:aud;
    if(roomName==='lobby'){
      await measure('lobby','return-cut',()=>scene(sceneName.lobby),1800);
      await send('wide');await sleep(1600);
    }
    await measure(roomName,'settled',null,2300);await shot(roomName,'wide');
    const zoomFactor=()=>rooms[roomName].ev("Number(document.querySelector('#cam').style.transform.match(/scale\\(([^)]+)\\)/)?.[1])");
    for(let i=1;i<=(roomName==='lobby'?4:2);i++){
      for(let attempt=1;;attempt++){
        const nick=roomName==='lobby'?await rooms.lobby.ev("Array.from(document.querySelectorAll('.w:not(.staff)')).filter(e=>Number(getComputedStyle(e).opacity)>.8 && e.querySelector('.nm')?.textContent).sort(()=>Math.random()-.5)[0]?.querySelector('.nm').textContent"):null;
        await measure(roomName,'zoom-in-'+i,()=>nick?send('follow',{nick}):send('random'),()=>until(async()=>await zoomFactor()>=2.595,'camera close',10).catch(()=>{}));
        const deadline=Date.now()+10000;
        while(await zoomFactor()<2.595&&Date.now()<deadline)await sleep(250);
        if(await zoomFactor()>=2.595)break;
        incompleteMoves.push(rows.pop());
        if(attempt===4)throw Error('Could not acquire a real close-up in '+roomName);
        await send('wide');await until(async()=>await zoomFactor()<=1.005,'reset framing',25);
      }
      if(i===1){await shot(roomName,'close');if(roomName==='lobby')await measure(roomName,'close-settled',null,2300)}
      await measure(roomName,'zoom-out-'+i,()=>send('wide'),()=>until(async()=>await zoomFactor()<=1.005,'camera wide',12));
      await until(async()=>await zoomFactor()<=1.005,'wide framing in '+roomName,25);
    }
    if(roomName==='auditorium'){
      if(/pilot|picture/.test(label)){
        await measure(roomName,'fade-down-zoom',async()=>{await aud('phase',{value:'dim'});await aud('random')},3500);
        await shot(roomName,'mid-fade');await sleep(2700);
      }else{
        await measure(roomName,'fade-down-zoom',async()=>{await aud('phase',{value:'dim'});await aud('random')},6200);
      }
      await measure(roomName,'fade-up-wide',async()=>{await aud('phase',{value:'seating'});await aud('wide')},6200);
    }
  }
  const flySamples=[];
  let flyComplete=false;
  await measure('lobby','fly-through',()=>lob('fly'),async()=>{
    const deadline=Date.now()+240000;
    let next=0,lastPosition=-1,lastProgress=Date.now();
    while(Date.now()<deadline){
      if((await req('GetCurrentProgramScene')).currentProgramSceneName===sceneName.auditorium){flyComplete=true;break}
      if(Date.now()>=next){
        const state=await rooms.lobby.ev("(()=>{const v=window.DD_FLY_VIDEO;return v?{time:v.currentTime,paused:v.paused,ended:v.ended,ready:v.readyState,error:v.error?.message,dropped:v.getVideoPlaybackQuality()?.droppedVideoFrames}:null})()");
        flySamples.push(state);next=Date.now()+10000;
        if(state&&state.time>lastPosition+0.01){lastPosition=state.time;lastProgress=Date.now()}
        if(Date.now()-lastProgress>95000)break;
      }
      await sleep(250);
    }
  });
  rows.at(-1).fly={complete:flyComplete,samples:flySamples};
  assert(flyComplete,'Full fly-through failed');if(!flyComplete){
    console.log('Fly-through did not reach its native cut',JSON.stringify(flySamples));
    await scene(sceneName.auditorium);
  }
  if(real){await aud('phase',{value:'film'});await rooms.auditorium.ev('DD_SHOTS.prepare()');await aud('wide');await sleep(5500);}
  if(real){
    assert(await rooms.auditorium.ev("document.documentElement.classList.contains('film-aperture')"));
    film.push(await filmSample());await sleep(850);film.push(await filmSample());
  }
  assert(messages>0,'No new real messages during block');
  if(real)assert((await req('GetRecordStatus')).outputActive);
  fs.writeFileSync(output,JSON.stringify({arm,mode,label,version:v.obsVersion,start,end:Date.now(),rows,errors,pictures,film,messages,incompleteMoves,counts,endCounts:await roster(),actual}));
  // Let the production bridge restore the selected transition after its cut.
  await sleep(1800);
}finally{
  if(recording){const result=await req('StopRecord');journal('recordings',{label,path:result.outputPath})}
  for(const r of Object.values(rooms))r.close();s.close();chat.close();
}
