import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {rpc} from '../../tools/walker-audit-cdp.mjs';
import {room,connectOBS,cmd,debug,dir,sleep,until} from './session.mjs';
const [arm,leg,repeat,targetText]=process.argv.slice(2);
assert(['A','B'].includes(arm)&&['real30','realunlimited'].includes(leg));
assert(!repeat||repeat==='matched');
const target=Number(targetText);
if(repeat)assert(target>0);
const run='hitch-'+leg+'-'+arm+(repeat?'-'+repeat:'');
const out=path.join(dir,run);
fs.mkdirSync(out,{recursive:false});
const obs=await connectOBS(),req=obs.req;
assert.equal((await req('GetSceneCollectionList')).currentSceneCollectionName,'A23'+arm);
let tree=[],paintLog=null;
const layerNodes=new Map();
const l=await room('lobby',m=>{
  if(m.method==='LayerTree.layerTreeDidChange'&&m.params.layers)tree=m.params.layers;
  if(m.method==='LayerTree.layerPainted'&&paintLog){
    const {layerId,clip}=m.params;
    const v=paintLog[layerId] ||= {count:0,maxArea:0};
    v.count++;v.maxArea=Math.max(v.maxArea,clip.width*clip.height);
  }
});
const aud=await room('auditorium');
const info=await(await fetch(debug+'/json/version')).json();
let done,recording=false;
const browser=await rpc(info.webSocketDebuggerUrl,m=>{if(m.method==='Tracing.tracingComplete')done?.(m.params)});
const cut=sceneName=>req('SetCurrentProgramScene',{sceneName});
const dial=(name,fields)=>cmd('lobby',name,fields);
const film=[];
let start;
const filmSample=async()=>({recMs:(await req('GetRecordStatus')).outputDuration,
  quad:await aud.ev("(()=>{const b=document.getElementById('world').getBoundingClientRect();return Array.from(document.getElementById('screenpoly').points,p=>[(b.left+p.x*b.width/1920)*.75,(b.top+p.y*b.height/1080)*.75])})()")});
async function capture(moment,action,ms){
  const stat=fs.statfsSync('C:/');assert(stat.bavail*stat.bsize>=10e9,'Disk stop');
  ms=Math.min(ms,leg==='realunlimited'?1100:1600);
  const marker='a23-'+moment;
  const completion=new Promise(resolve=>{done=resolve});
  await browser.call('Tracing.start',{traceConfig:{recordMode:'recordAsMuchAsPossible',traceBufferSizeInKb:262144,
    includedCategories:['devtools.timeline','disabled-by-default-devtools.timeline.frame','blink.user_timing','cc','gpu','viz','toplevel','v8','benchmark']},
    transferMode:'ReturnAsStream',streamFormat:'json',streamCompression:'gzip'});
  const startWall=Date.now();
  const layers=()=>tree.filter(x=>x.drawsContent).map(x=>({id:x.layerId,node:x.backendNodeId,w:x.width,h:x.height,paints:x.paintCount}));
  const initialLayers=layers();paintLog={};
  const t0=await l.ev(`(()=>{window.a23TraceTimes=[];window.a23TraceRunning=true;
    requestAnimationFrame(function f(){if(!a23TraceRunning)return;a23TraceTimes.push(performance.now());requestAnimationFrame(f)});
    const m=performance.mark('${marker}-begin');return m.startTime})()`);
  await action();await sleep(Math.max(0,ms-(Date.now()-startWall)));
  const sample=await l.ev(`(()=>{a23TraceRunning=false;const end=performance.mark('${marker}-end').startTime;
    return {end,frames:a23TraceTimes.slice(),walkers:document.querySelectorAll('.w').length,cam:document.querySelector('#cam').style.transform}})()`);
  const paints=paintLog;paintLog=null;
  const finalLayers=layers();
  await browser.call('Tracing.end');
  let timer;
  const deadline=new Promise((_,reject)=>{timer=setTimeout(()=>reject(Error('Trace completion timed out')),30000)});
  const {stream,dataLossOccurred}=await Promise.race([completion,deadline]).finally(()=>clearTimeout(timer));
  assert(stream&&!dataLossOccurred);
  const fd=fs.openSync(path.join(out,moment+'.json.gz'),'wx');
  try{
    for(;;){const r=await browser.call('IO.read',{handle:stream,size:524288});fs.writeSync(fd,Buffer.from(r.data,r.base64Encoded?'base64':'utf8'));if(r.eof)break}
  }finally{fs.closeSync(fd);await browser.call('IO.close',{handle:stream})}
  // Resolve layer owners outside the marked window. Keep only scene structure.
  for(const entry of [...initialLayers,...finalLayers]){
    if(!entry.node||layerNodes.has(entry.node))continue;
    try{
      const {node}=await l.call('DOM.describeNode',{backendNodeId:entry.node});
      const attr=node.attributes||[], get=k=>{const i=attr.findIndex((v,j)=>j%2===0&&v===k);return i<0?'':attr[i+1]};
      const classes=get('class').split(/\s+/).filter(v=>['w','out','staff','em','nm','sh','prop','mqfade','proploop','bod','sb-emote','umbs','bub','figure-ground'].includes(v));
      const id=get('id');
      layerNodes.set(entry.node,node.localName+(['cam','stage','world','bubbles','bg','fx'].includes(id)?'#'+id:'')+classes.map(c=>'.'+c).join(''));
    }catch{layerNodes.set(entry.node,'unavailable')}
  }
  for(const entry of [...initialLayers,...finalLayers])entry.owner=layerNodes.get(entry.node);
  fs.writeFileSync(path.join(out,moment+'-frames.json'),JSON.stringify({marker,t0,startWall,...sample,dataLossOccurred,initialLayers,finalLayers,paints}));
}
try{
  assert.equal((await req('GetStreamStatus')).outputActive,false);
  assert.equal(path.resolve((await req('GetRecordDirectory')).recordDirectory).toLowerCase(),path.resolve(dir,'recordings').toLowerCase());
  process.kill(Number(fs.readFileSync(dir+'/guard.pid')),0);
  assert(!(await req('GetRecordStatus')).outputActive);
  await l.call('DOM.enable');await l.call('LayerTree.enable');await dial('director',{on:false});await dial('zoom',{value:2.6});await dial('wide');
  await cut('DinkDonk Cinema');await cmd('auditorium','screen',{value:'film'});await cmd('auditorium','phase',{value:'film'});await cmd('auditorium','wide');
  await aud.ev('DD_SHOTS.prepare()');
  await until(()=>aud.ev("document.documentElement.classList.contains('film-aperture')"),'keyed trace aperture',45);
  const logs=path.join('../standby/roxy3d/qa-night/obs-portable/config/obs-studio/logs');
  const log=fs.readdirSync(logs).filter(f=>/^\d{4}-.*\.txt$/.test(f)).sort().at(-1);
  await until(()=>fs.readFileSync(path.join(logs,log),'utf8').split(/\r?\n/).findLast(l=>l.includes("[game-capture: 'Game Capture']")&&/texture capture successful|capture stopped/.test(l))?.includes('texture capture successful'),'active VLC shared-texture hook before trace',40);
  await sleep(6000);
  const gameInput=await req('GetInputSettings',{inputName:'Game Capture'});
  assert(gameInput.inputKind==='game_capture'&&gameInput.inputSettings.window.endsWith(':vlc.exe'));
  if(repeat){
    await until(async()=>{
      const count=await l.ev("document.querySelectorAll('.w').length");
      const a=arm==='A'?count:target,b=arm==='B'?count:target;
      return a>0&&Math.abs(b-a)/a<=.13;
    },'natural crowd near reference trace',100);
  }
  start=Date.now();
  await req('StartRecord');recording=true;
  await until(async()=>(await req('GetRecordStatus')).outputActive,'trace recording');
  await sleep(4000);film.push(await filmSample());await sleep(1900);film.push(await filmSample());
  await capture('return-cut',()=>cut('DinkDonk Lobby'),2600);
  await sleep(2200);
  const follow=async()=>{
    const nick=await l.ev("Array.from(document.querySelectorAll('.w:not(.staff)')).find(e=>Number(getComputedStyle(e).opacity)>.8 && e.querySelector('.nm')?.textContent)?.querySelector('.nm').textContent");
    assert(nick);await dial('follow',{nick});
  };
  await capture('first-close',follow,2500);
  await sleep(4500);await capture('wide-return',()=>dial('wide'),2400);await sleep(4200);
  await capture('second-close',follow,2500);
  if(repeat){
    const windows=[];
    for(const [moment,action] of [['lobby settled',()=>dial('wide')],['lobby close-settled',follow]]){
      await action();await sleep(7000);
      const pose=await l.ev("({camera:document.querySelector('#cam').style.transform,walkers:document.querySelectorAll('.w').length})");
      const start=Date.now();await sleep(6500);
      windows.push({moment,start,end:Date.now(),pose});
    }
    fs.writeFileSync(path.join(out,'resource-windows.json'),JSON.stringify(windows));
  }
  await cut('DinkDonk Cinema');await cmd('auditorium','phase',{value:'film'});await aud.ev('DD_SHOTS.prepare()');await cmd('auditorium','wide');
  await sleep(6500);film.push(await filmSample());await sleep(1900);film.push(await filmSample());
}finally{
  if(recording){
    const r=await req('StopRecord');const file=path.resolve(r.outputPath);
    assert.equal(path.dirname(file).toLowerCase(),path.resolve(dir,'recordings').toLowerCase());
    assert(fs.statSync(file).size>0);
    const label=run+'-validation';
    fs.writeFileSync(path.join(dir,label+'.json'),JSON.stringify({start,end:Date.now(),film}));
    fs.appendFileSync(path.join(dir,'recordings.jsonl'),JSON.stringify({label,path:file})+'\n');
  }
  browser.close();l.close();aud.close();obs.close();
}
