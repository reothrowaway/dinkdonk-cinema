import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {rpc} from './walker-audit-cdp.mjs';
import {room,connectOBS,cmd,debug,dir,sleep,until} from './obs33-session.mjs';
const [arm,mode='real30']=process.argv.slice(2);
assert(['32','33'].includes(arm)&&['real30','realunlimited'].includes(mode));
const pass=process.env.A22_TRACE_PASS||'';
assert(['','-checked','-short'].includes(pass));
const label='trace-'+arm+'-'+mode+pass;
const out=path.join(dir,label);
fs.mkdirSync(out,{recursive:true});
const interfaceInfo=await(await fetch(debug+'/json/version')).json();
const s=await connectOBS(),req=s.req;
assert((await req('GetVersion')).obsVersion.startsWith(arm+'.'));
const guard=fs.readFileSync(dir+'/guard.out','utf8');
assert(guard.includes('connected to OBS')&&!guard.includes('STOPPED RECORDING'));
assert.equal(path.resolve((await req('GetRecordDirectory')).recordDirectory).toLowerCase(),path.resolve(dir,'recordings').toLowerCase());
const profiles={};let layers=[],layerChanges=0;
const aud=await room('auditorium'),lobby=await room('lobby',m=>{
  if(m.method==='LayerTree.layerTreeDidChange'&&m.params.layers){layers=m.params.layers;layerChanges++}
});
let completed;
const browser=await rpc(interfaceInfo.webSocketDebuggerUrl,m=>{
  if(m.method==='Tracing.tracingComplete'&&completed)completed(m.params);
});
const command=(r,c,f)=>cmd(r,c,f);
const scene=r=>req('SetCurrentProgramScene',{sceneName:r==='lobby'?'DinkDonk Lobby':'DinkDonk Cinema'});
const categories=['devtools.timeline','disabled-by-default-devtools.timeline.frame','blink.user_timing','cc','gpu','viz','toplevel','v8','benchmark','disabled-by-default-memory-infra'];
async function layerSnapshot(label){
  await lobby.call('LayerTree.enable');
  await until(()=>layers.some(l=>l.drawsContent),'lobby compositor tree',10);
  const tree=[...layers],rows=[];
  for(const l of tree){
    let reasons={};
    try{reasons=await lobby.call('LayerTree.compositingReasons',{layerId:l.layerId})}catch{}
    rows.push({id:l.layerId,w:l.width,h:l.height,draws:l.drawsContent,paintCount:l.paintCount,...reasons});
  }
  await lobby.call('LayerTree.disable');
  fs.writeFileSync(path.join(out,'layers-'+label+'.json'),JSON.stringify({layerChanges,rows}));
}
async function capture(roomName,label,actions,ms=2500,memory=false){
  ms=Math.min(ms,pass==='-short'?500:mode==='realunlimited'?1100:1600);
  const stat=fs.statfsSync('C:/');assert(stat.bavail*stat.bsize>=10e9);
  const page=roomName==='lobby'?lobby:aud;
  await page.ev("window.a22TraceFrames=[];if(!window.a22TraceLoop){a22TraceLoop=true;requestAnimationFrame(function tick(){a22TraceFrames.push(performance.now());requestAnimationFrame(tick)})}");
  const endEvent=new Promise(ok=>{completed=ok});
  await browser.call('Tracing.start',{traceConfig:{recordMode:'recordAsMuchAsPossible',traceBufferSizeInKb:262144,enableSampling:false,includedCategories:categories},transferMode:'ReturnAsStream',streamFormat:'json',streamCompression:'gzip'});
  await sleep(250);
  const marker='a22-'+roomName+'-'+label;
  const beforeProcesses=(await browser.call('SystemInfo.getProcessInfo').catch(()=>({processInfo:[]}))).processInfo;
  const start=await page.ev(`(performance.mark('${marker}-begin'),performance.now())`),startWall=Date.now();
  if(actions)await actions();
  await sleep(Math.max(0,ms-(Date.now()-startWall)));
  const end=await page.ev(`(performance.mark('${marker}-end'),performance.now())`),endWall=Date.now();
  const afterProcesses=(await browser.call('SystemInfo.getProcessInfo').catch(()=>({processInfo:[]}))).processInfo;
  const processCpuMs=afterProcesses.flatMap(p=>{
    const previous=beforeProcesses.find(b=>b.id===p.id&&b.type===p.type);
    return previous?[{id:p.id,type:p.type,cpuMs:1000*(p.cpuTime-previous.cpuTime)}]:[];
  });
  let dump=null;
  if(memory)dump=await browser.call('Tracing.requestMemoryDump',{levelOfDetail:'detailed'}).catch(e=>({error:e.message}));
  await browser.call('Tracing.end');
  let timeout;
  const deadline=new Promise((_,reject)=>{
    timeout=setTimeout(()=>reject(Error('Trace stream timed out')),180000);
  });
  const {stream,dataLossOccurred}=await Promise.race([endEvent,deadline]).finally(()=>clearTimeout(timeout));
  assert(stream);
  const destination=path.join(out,marker+'.json.gz'),fd=fs.openSync(destination,'w');
  try{
    for(;;){
      const {data,base64Encoded,eof}=await browser.call('IO.read',{handle:stream,size:524288});
      if(data)fs.writeSync(fd,Buffer.from(data,base64Encoded?'base64':'utf8'));
      if(eof)break;
    }
  }finally{fs.closeSync(fd);await browser.call('IO.close',{handle:stream})}
  const frames=await page.ev('a22TraceFrames.filter(t=>t>='+start+'&&t<='+end+').length');
  const result={startWall,endWall,ms:end-start,frames,dataLossOccurred,dump,processCpuMs};
  profiles[marker]=result;fs.writeFileSync(path.join(out,'windows.json'),JSON.stringify(profiles,null,2));
  console.log(marker,frames,'frames',fs.statSync(destination).size,'compressed bytes');
}
let recording=false;
try{
  assert(!(await req('GetRecordStatus')).outputActive);
  for(const r of ['lobby','auditorium']){await command(r,'director',{on:false});await command(r,'zoom',{value:2.6});await command(r,'wide')}
  await command('auditorium','phaseAuto',{on:false});await command('auditorium','phase',{value:'seating'});
  await command('auditorium','screen',{value:'film'});
  await scene('auditorium');await sleep(6000);
  assert(await aud.ev("document.documentElement.classList.contains('film-aperture')"));
  await req('StartRecord');recording=true;
  await until(async()=>(await req('GetRecordStatus')).outputActive,'NVENC trace recording',12);
  await capture('auditorium','settled',null);
  await capture('auditorium','zoom',()=>command('auditorium','random'));
  await command('auditorium','wide');await sleep(6200);
  await capture('auditorium','fade-down',async()=>{await command('auditorium','phase',{value:'dim'});await command('auditorium','random')},3500);
  await sleep(3500);
  await capture('auditorium','fade-up',async()=>{await command('auditorium','phase',{value:'seating'});await command('auditorium','wide')},3500);
  await capture('lobby','cut',()=>scene('lobby'));
  await command('lobby','wide');await sleep(6000);
  await capture('lobby','settled',null,2500,true);
  await layerSnapshot('wide');
  await capture('lobby','zoom',()=>command('lobby','random'),3000,true);
  await sleep(3500);
  await layerSnapshot('close');
  await capture('lobby','zoom-out',()=>command('lobby','wide'),3000);
  await capture('auditorium','cut',()=>scene('auditorium'));
  assert((await req('GetRecordStatus')).outputActive);
}finally{
  if(recording){
    const r=await req('StopRecord');
    fs.appendFileSync(dir+'/recordings.jsonl',JSON.stringify({label,path:r.outputPath})+'\n');
  }
  aud.close();lobby.close();browser.close();s.close();
}
