import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {connectOBS,room,cmd,dir,sleep,until} from '../../tools/obs33-session.mjs';
const arm=process.argv[2];assert(['32','33'].includes(arm));
const out=path.join(dir,'pictures-'+arm);fs.mkdirSync(out,{recursive:true});
const s=await connectOBS(),req=s.req;
assert((await req('GetVersion')).obsVersion.startsWith(arm+'.'));
const errors=[],meta={};
const makeRoom=r=>room(r,m=>{
  if(m.method==='Runtime.exceptionThrown')errors.push({room:r,error:m.params.exceptionDetails.exception?.description||m.params.exceptionDetails.text});
  if(m.method==='Runtime.consoleAPICalled'&&m.params.type==='error')errors.push({room:r,error:m.params.args.map(a=>a.description||a.value).join(' ')});
});
const pages={lobby:await makeRoom('lobby'),auditorium:await makeRoom('auditorium')};
const sceneName=r=>r==='lobby'?'DinkDonk Lobby':'DinkDonk Cinema';
const look=(r,v)=>cmd(r,'setting',{key:'cinemaFilter',value:v});
async function motion(r,p){
  if(r==='auditorium'){
    const line=fs.readFileSync('auditorium.html','utf8').split(/\r?\n/).findIndex(l=>l.includes('const walkT0 = walkNow'));
    assert(line>=0);
    await p.ev("window.a22Restore?.();delete window.a22Atlas");
    await p.call('Debugger.enable');
    const {breakpointId}=await p.call('Debugger.setBreakpointByUrl',{url:await p.ev('location.href'),lineNumber:line,condition:
      "(!window.a22Atlas&&(()=>{const E=glRoom.emotes,original=E.frameOf,observed=new Map();E.frameOf=function(info,phase,now){const f=original.call(this,info,phase,now);if(info.frames?.length>1)observed.set(phase,f.u0+','+f.v0);return f};window.a22Atlas=()=>Array.from(walkers.values()).filter(w=>w.sitting&&w.alpha>0.002&&observed.has(glPhase.get(w.key))).map(w=>[w.key,observed.get(glPhase.get(w.key))]);window.a22Restore=()=>{E.frameOf=original;delete window.a22Atlas;delete window.a22Restore}})(),false)"});
    await until(()=>p.ev("typeof window.a22Atlas==='function'"),'atlas observer',10);
    await p.call('Debugger.removeBreakpoint',{breakpointId});await p.call('Debugger.disable');
  }
  const result=await p.ev(`(async()=>{
    const seen=new Map();
    const candidates=[...document.querySelectorAll('.w .emote,.w .emote *')].filter(e=>e.getAnimations().length);
    for(let i=0;i<16;i++){
      const rows=${r==='auditorium'?'a22Atlas()':"candidates.map((el,k)=>[k,getComputedStyle(el).backgroundPosition])"};
      for(const [k,v] of rows){if(!seen.has(k))seen.set(k,new Set);seen.get(k).add(v)}
      await new Promise(resolve=>setTimeout(resolve,83));
    }
    return {tracked:seen.size,advanced:[...seen.values()].filter(s=>s.size>1).length};
  })()`);
  if(r==='auditorium')await p.ev('window.a22Restore()');
  meta[r+'-emote-motion']=result;
}
if(process.argv[3]==='--motion'){
  try{
    await motion('auditorium',pages.auditorium);
    fs.writeFileSync(path.join(out,'motion.json'),JSON.stringify(meta));
  }finally{for(const p of Object.values(pages))p.close();s.close()}
  process.exit(0);
}
async function take(r,label,program){
  const p=pages[r],k=r+'-'+label;
  const {imageData}=await req('GetSourceScreenshot',{sourceName:program||sceneName(r),imageWidth:1920,imageFormat:'jpg',imageCompressionQuality:93});
  fs.writeFileSync(path.join(out,k+'.jpg'),Buffer.from(imageData.split(',')[1],'base64'));
  meta[k]=await p.ev(`({look:document.querySelector('#stage')?.dataset.cinemaFilter,cam:document.querySelector('#cam')?.style.transform,
    keyed:document.documentElement.classList.contains('film-aperture'),people:document.querySelectorAll('.w').length,
    names:document.querySelectorAll('#names .nm,.w .tag').length,bubbles:document.querySelectorAll('.bubble,.bub').length, shot:window.DD_SHOTS?.state(),flyFrame:window.DD_FLY_VIDEO?.currentTime})`);
}
try{
  for(const [r,p] of Object.entries(pages)){
    await req('SetCurrentProgramScene',{sceneName:sceneName(r)});
    await cmd(r,'director',{on:false});await cmd(r,'zoom',{value:2.6});
    if(r==='auditorium'){await cmd(r,'phaseAuto',{on:false});await cmd(r,'phase',{value:'seating'})}
    await look(r,'off');await cmd(r,'wide');await sleep(6500);
    await take(r,'wide');
    await motion(r,p);
    await cmd(r,'random');
    await until(()=>p.ev("Number(document.querySelector('#cam').style.transform.match(/scale\\(([^)]+)\\)/)?.[1])>=2.595"),'close shot',25);
    await take(r,'close-a');await sleep(425);await take(r,'close-b');
    await cmd(r,'wide');await sleep(6500);
    if(r==='auditorium'){await cmd(r,'phase',{value:'dim'});await sleep(3100);await take(r,'mid-fade');await cmd(r,'phase',{value:'film'});await sleep(6500)}
    for(let i=0;i<13;i++){
      await look(r,String(i));
      await until(()=>p.ev("document.querySelector('#stage').dataset.cinemaFilter==='"+i+"'"),'look '+i,5);
      await sleep(350);await take(r,'look-'+String(i).padStart(2,'0'));
    }
    await look(r,'off');
    if(r==='auditorium'){
      await take(r,'film-a');await sleep(850);await take(r,'film-b');
      await p.ev('DD_SHOTS.prepare()');
      for(const [shot,target] of [['t1','film'],['t2','hold'],['t3','idle']]){
        await cmd(r,'shot',{value:shot});
        await until(()=>p.ev("DD_SHOTS.state().state==='"+shot+"'"),'active '+shot,45);
        await sleep(950);await take(r,shot,(await req('GetCurrentProgramScene')).currentProgramSceneName);
        await until(()=>p.ev("DD_SHOTS.state().state==='"+target+"'"),target,50);
      }
    }
  }
  await req('SetCurrentProgramScene',{sceneName:sceneName('lobby')});await sleep(2200);
  await cmd('lobby','fly');
  await until(()=>pages.lobby.ev('window.DD_FLY_VIDEO?.currentTime>2 && !DD_FLY_VIDEO.paused'),'active fly-through',25);
  await take('lobby','fly');
  await until(async()=>(await req('GetCurrentProgramScene')).currentProgramSceneName===sceneName('auditorium'),'fly-through cut',70);
}finally{
  for(const r of Object.keys(pages)){await cmd(r,'setting',{key:'filterDirector',value:true});pages[r].close()}
  fs.writeFileSync(path.join(out,'observations.json'),JSON.stringify({meta,errors},null,2));s.close();
}
