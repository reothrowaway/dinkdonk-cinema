import {readFileSync,renameSync,existsSync} from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import {base,checkGpuClaim,cmd,rpc,save,sleep,until,dir} from './walker-audit-cdp.mjs';
import {visiblePairs} from './walker-audit-visible.mjs';
const port=18788,host=base(port),connections=[];
checkGpuClaim();
const obs=new WebSocket('ws://127.0.0.1:18787','obswebsocket.json');
const pending=new Map();let seq=0,recording=false;
await new Promise((ok,fail)=>{
  obs.onerror=fail;
  obs.onmessage=({data})=>{
    const m=JSON.parse(data);
    if(m.op===0){assert(!m.d.authentication);obs.send(JSON.stringify({op:1,d:{rpcVersion:1}}));}
    if(m.op===2)ok();
    if(m.op===7){const p=pending.get(m.d.requestId);if(p){pending.delete(m.d.requestId);
      m.d.requestStatus.result?p.ok(m.d.responseData||{}):p.fail(Error(m.d.requestStatus.comment));}}
  };
});
function req(requestType,requestData={}){
  return new Promise((ok,fail)=>{const requestId=String(++seq);pending.set(requestId,{ok,fail});
    obs.send(JSON.stringify({op:6,d:{requestType,requestId,requestData}}));});
}
async function source(room,arm){
  const url=host+'/'+room+'.html?everyone=1&fit=cover&relay=127.0.0.1%3A18781&bridge=127.0.0.1%3A18782&flybridge=127.0.0.1%3A18782&doze=7200&followhold=50'+(arm==='ref'?'&walk=ref':'');
  await req('SetInputSettings',{inputName:room==='lobby'?'Browser':'Browser 3',inputSettings:{url},overlay:true});
  const t=await until(async()=>(await(await fetch('http://127.0.0.1:18789/json/list')).json()).find(x=>x.url===url),'OBS '+room);
  const cl=await rpc(t.webSocketDebuggerUrl);connections.push(cl);
  const ev=async expression=>{const r=await cl.call('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});
    if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description||r.exceptionDetails.text);return r.result.value;};
  return {...cl,ev};
}
async function tracker(cl,fly){
  const script=fly?'transition':'aud-shots';
  const text=readFileSync('shared/'+script+'.js','utf8').split(/\r?\n/);
  const lineNumber=text.findIndex(l=>l.includes(fly?'quads.push({ zc, corners, uv, alpha, label':'quads.push({ zc: zc -'));
  assert(lineNumber>0);
  await cl.ev(`window.a21cards=[];window.a21last={};window.a21take=(name,key,shot,frame,corners,fr,idx,alpha)=>{
    const t=performance.now();if(t-(a21last[key]||0)<75 || alpha<.65)return;
    const x=corners.map(v=>960*(1+v.clip[0]/v.clip[3])),y=corners.map(v=>540*(1-v.clip[1]/v.clip[3]));
    const rect=document.querySelector('#flyqa,#audshots')?.getBoundingClientRect();
    const dx=rect?rect.left/innerWidth*1920:0,dy=rect?rect.top/innerHeight*1080:0;
    const box=[Math.min(...x)+dx,Math.min(...y)+dy,Math.max(...x)+dx,Math.max(...y)+dy].map(Math.round);
    if(box[0]<0 || box[1]<0 || box[2]>1920 || box[3]>1080 || box[2]-box[0]<8)return;
    a21last[key]=t;a21cards.push([Date.now(),shot,frame,name,key,idx,...box]);
  }`);
  await cl.call('Debugger.enable');
  const condition=fly?"(info.frames.length>1 && a21take(cd.em,cd.part+'/'+cd.nick,'fly'+cam.part,g,corners,fr,info.frames.indexOf(fr),alpha),false)":
    "(p.emote && info.frames.length>1 && a21take(f.em,f.key,window.a21View||cur,curFrame,corners4,fr,info.frames.indexOf(fr),alpha),false)";
  const bp=await cl.call('Debugger.setBreakpointByUrl',{url:host+'/shared/'+script+'.js',lineNumber,condition});
  // Version query strings are used in some releases.
  if(!bp.locations.length){
    await cl.call('Debugger.removeBreakpoint',{breakpointId:bp.breakpointId});
    await cl.call('Debugger.setBreakpointByUrl',{urlRegex:'/shared/'+script+'\\.js(?:\\?.*)?$',lineNumber,condition});
  }
}
async function start(){
  assert(!(await req('GetRecordStatus')).outputActive);
  await req('StartRecord');recording=true;
  const s=await req('GetRecordStatus');return Date.now()-s.outputDuration;
}
async function stop(name){
  const result=await req('StopRecord');recording=false;
  const target=path.resolve(dir,name+'.mp4');
  assert.equal(path.dirname(path.resolve(result.outputPath)).toLowerCase(),path.dirname(target).toLowerCase());
  assert(!existsSync(target));
  await until(()=>{try{renameSync(result.outputPath,target);return true;}catch(e){if(!['EBUSY','EPERM'].includes(e.code))throw e;return false;}},'OBS releases recording',30);
}
const scene=name=>req('SetCurrentProgramScene',{sceneName:name});
const act=(c,d)=>cmd(port,c,d);
async function shots(arm){
  await scene('DinkDonk Cinema');
  const aud=await source('auditorium',arm),lobby=await source('lobby',arm);
  await until(()=>aud.ev("window.DD_AUD?.figures().length>=8 && document.querySelector('#stage.glroom')!==null"),'OBS GL crowd');
  await tracker(aud,false);await tracker(lobby,true);
  await act('director',{on:false});await act('phaseAuto',{on:false});await act('phase',{value:'dim'});await sleep(7000);
  await act('phase',{value:'film'});await aud.ev('DD_SHOTS.prepare()');await sleep(11000);
  const extra=process.argv[2]==='extra',label=(extra?'extra-shots-':'shots-')+arm;
  if(extra)await sleep(45000);
  const times={},startMs=await start();
  for(const [command,end] of [['t1','film'],['t2','hold'],['t3','idle']]){
    times[command]=Date.now();
    await act('shot',{value:command});
    await until(()=>aud.ev('DD_SHOTS.state().state==='+JSON.stringify(end)),command+' reaches '+end,60);
    await sleep(2200);
  }
  await stop(label);
  save(label+'.json',{startMs,times,rows:await aud.ev('a21cards')});
  if(extra){await aud.call('Debugger.disable');await lobby.call('Debugger.disable');return;}
  await scene('DinkDonk Lobby');await sleep(9000);
  const flyStart=await start();
  await fetch(host+'/ctl/cmd',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({page:'lobby',cmd:'fly'})});
  await until(async()=>(await req('GetCurrentProgramScene')).currentProgramSceneName==='DinkDonk Cinema','fly-through cuts to auditorium',90);
  await sleep(1500);await stop('fly-'+arm);
  save('fly-'+arm+'.json',{startMs:flyStart,rows:await lobby.ev('a21cards')});
  await aud.call('Debugger.disable');await lobby.call('Debugger.disable');
}
async function arrivals(arm){
  await scene('DinkDonk Cinema');
  const aud=await source('auditorium',arm);
  await until(()=>aud.ev('!!window.DD_AUD'),'OBS auditorium');
  await act('phase',{value:'seating'});await act('director',{on:false});await act('wide');await act('reset');
  await until(()=>aud.ev('DD_AUD.figures().some(f=>f.seen && !f.back && !f.key.startsWith("#"))'),'visible real arrival',180);
  const wave=await start();await sleep(7500);await stop('arrival-'+arm);
  const pick=await until(()=>aud.ev(`(() => {
    const fs=DD_AUD.figures();for(const f of fs){if(!f.back||f.asleep||!f.seen)continue;
      const el=[...document.querySelectorAll('#world .w.sit .emote')].find(e=>e.classList.contains('emote-'+f.em) || e.classList.contains(f.em));
      if(el?.getAnimations({subtree:true}).length)return {nick:f.nick,em:f.em};
    }return null;
  })()`),'seated animated emote',300);
  await act('wide');await sleep(2000);const zoom=await start();
  await act('zoom',{value:2.6});await act('follow',{nick:pick.nick});
  await until(()=>aud.ev('DD_AUD.jan().cam[2]>=2.55'),'2.6x follow',20);await sleep(4200);
  await stop('zoom-'+arm);save('clip-'+arm+'.json',{wave,zoom,pick,camera:await aud.ev('DD_AUD.jan().cam')});
}
async function visibility(arm){
  await scene('DinkDonk Cinema');
  const aud=await source('auditorium',arm),lobby=await source('lobby',arm);
  await until(()=>aud.ev("window.DD_AUD?.figures().length>=12 && !!document.querySelector('#stage.glroom')"),'OBS GL crowd');
  await act('phase',{value:'film'});await aud.ev('DD_SHOTS.prepare()');await sleep(45000);
  let startMs=await start();
  const shots=await visiblePairs(aud,false);
  const label=process.argv[2]==='screenproof'?'native-extra-':'native-shots-';
  await stop(label+arm);save(label+arm+'.json',{startMs,shots});
  await aud.ev('DD_SHOTS.hide()');
  if(process.argv[2]==='screenproof')return;
  await scene('DinkDonk Lobby');await sleep(7000);
  await fetch(host+'/ctl/cmd',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({page:'lobby',cmd:'fly'})});
  await until(()=>lobby.ev('!!window.DD_FLY_VIDEO && !DD_FLY_VIDEO.paused'),'fly movie');
  startMs=await start();const flight=await visiblePairs(lobby,true);
  const flyLabel='native-fly-';
  await stop(flyLabel+arm);save(flyLabel+arm+'.json',{startMs,shots:flight});
  await lobby.ev('DD_FLY_VIDEO.play()');await sleep(6000);
}
try{
  assert.equal((await req('GetSceneCollectionList')).currentSceneCollectionName,'A21');
  assert.equal((await req('GetProfileList')).currentProfileName,'A21');
  for(const arm of process.argv.slice(3).length?process.argv.slice(3):['ref','fast']){
    console.log(process.argv[2],arm);await ({shots,extra:shots,clips:arrivals,native:visibility,screenproof:visibility}[process.argv[2]])(arm);
  }
}finally{
  if(recording)await req('StopRecord');
  connections.forEach(c=>c.close());obs.close();
}
