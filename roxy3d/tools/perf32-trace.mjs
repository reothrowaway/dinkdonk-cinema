// UNCAP=1 headless Edge for attribution, or A32 CEF for native return cuts.
// Follows the qa-night trace, tracestate, obsprof and tilewho recipes.
import {spawn} from 'node:child_process';
import fs from 'node:fs';
import {gunzipSync} from 'node:zlib';
import path from 'node:path';
import assert from 'node:assert/strict';
import {guard} from './perf32-guard.mjs';
import {cmd,connectOBS,dir,debug,pageBase,room,sleep,until} from './perf32-session.mjs';
import {rpc} from './walker-audit-cdp.mjs';
const [name,tag,mode]=process.argv.slice(2);
assert(['lobby','auditorium','cuts'].includes(name)&&/^[a-z0-9-]+$/.test(tag));
const quick=mode==='short',tour=mode==='tour'||quick, flag=process.argv[5]||'off';
let lastLayers=[];
const obs=name==='cuts', endpoint=obs?debug:'http://127.0.0.1:18786';
const out=dir+'/trace-'+tag;
const profile=path.resolve(out+'-edge');
const errors=[],layers=new Map(),reports=[];
let browser,p,edge,session,done,events=[];
const get=async what=>(await fetch(endpoint+'/json/'+what,{signal:AbortSignal.timeout(2000)})).json();
const collect=m=>{
  if(m.method==='Fetch.requestPaused'){
    const {requestId,request}=m.params;
    const url=new URL(request.url);
    assert(url.origin===pageBase&&/^\/(lobby|auditorium)(-qa)?\.html$/.test(url.pathname));
    let html=fs.readFileSync('.'+url.pathname,'utf8');
    if(tour||mode==='picture'||name==='auditorium')html=html.replace('function control(c) {','window.control32=control; if(typeof startPeek==="function")window.startPeek32=startPeek; function control(c) {');
    if(tour)html=html.replace('<head>',`<head><script>
      window.loss32=[];window.hidden32=0;document.addEventListener('visibilitychange',()=>{if(document.hidden)hidden32++});
      for(const type of ['webglcontextlost','webglcontextrestored','contextlost','contextrestored'])
        document.addEventListener(type,e=>loss32.push([type,e.target.id,performance.now()]),true);
    </script>`);
    if(mode==='picture')html=html.replace('<head>',`<head><script>
      window.q32=[];const raf32=window.requestAnimationFrame.bind(window);
      window.requestAnimationFrame=cb=>raf32(t=>window.hold32?q32.push(cb):cb(t));
      // Both rooms have interval fallbacks that step the camera even when rAF is paused.
      const interval32=window.setInterval.bind(window);
      window.setInterval=(cb,ms,...args)=>interval32(()=>{if(!window.hold32)cb(...args)},ms);
    </script>`);
    p.call('Fetch.fulfillRequest',{requestId,responseCode:200,responseHeaders:[{name:'Content-Type',value:'text/html; charset=utf-8'}],body:Buffer.from(html).toString('base64')});
  }
  if(m.method==='Tracing.dataCollected')for(const e of m.params.value){
    if(tour||e.ph==='M'||e.ph==='X'||e.name==='a32start')events.push(e);
  }
  if(m.method==='Tracing.tracingComplete')done(m.params);
  if(m.method==='LayerTree.layerTreeDidChange'&&m.params.layers)lastLayers=m.params.layers;
  if(m.method==='LayerTree.layerTreeDidChange')for(const l of m.params.layers||[])layers.set(l.layerId,l);
  if(m.method==='Runtime.exceptionThrown')errors.push(m.params.exceptionDetails.text);
  if(m.method==='Runtime.consoleAPICalled'&&m.params.type==='error')errors.push(m.params.args.map(a=>a.value||a.description).join(' '));
};
const state=()=>p.ev(`({culled:document.querySelectorAll('.qa-outside-camera').length,loss:window.loss32,hiddenCount:window.hidden32,visibility:document.visibilityState,bubbles:document.querySelectorAll('#bubbles>*').length,
  event:window.cinemaEvents?.status()?.event,queue:window.DD_ENTRY_GATE?.(),shot:window.DD_SHOTS?.state()?.state,
  canvas:[...document.querySelectorAll('canvas')].filter(c=>c.isConnected).map(c=>[c.id||c.className,c.width,c.height]).sort((a,b)=>b[1]*b[2]-a[1]*a[2]).slice(0,8),
  cam:document.querySelector('#cam')?.style.transform,stage:document.querySelector('#stage')?.className,
  walkers:document.querySelectorAll('.w').length, seated:document.querySelectorAll('.w.sit').length,
  cards:document.querySelectorAll('.pscr-card').length, poll:[...document.querySelectorAll('.poll-render-picture')].filter(e=>!e.hidden&&e.getClientRects().length).length,
  look:document.querySelector('#stage')?.dataset.cinemaFilter})`);
const key=k=>p.ev("dispatchEvent(new KeyboardEvent('keydown',{key:'"+k+"'}))");
const phase=value=>p.ev("control32({cmd:'phase',page:'auditorium',value:'"+value+"'})");
const inc=(m,k,n=1)=>m.set(k,(m.get(k)||0)+n);
const rank=(m,n=10)=>[...m].sort((a,b)=>b[1]-a[1]).slice(0,n);
const round=x=>+x.toFixed(3);
async function describe(id){
  const l=layers.get(id);
  if(!l?.backendNodeId)return l?'anonymous '+l.width+'x'+l.height:'unmapped';
  const n=await p.call('DOM.describeNode',{backendNodeId:l.backendNodeId}).then(r=>r.node).catch(()=>null);
  if(!n)return 'detached';
  const a=n.attributes||[],attr=k=>a.includes(k)?a[a.indexOf(k)+1]:'';
  return n.nodeName+(attr('id')?'#'+attr('id'):'')+(attr('class')?'.'+attr('class').split(/\s+/).slice(0,2).join('.'):'');
}
function functions(pr,frames){
  const self=new Map(),byId=new Map(pr.nodes.map(n=>[n.id,n.callFrame]));
  for(let i=0;i<pr.samples.length;i++){
    const c=byId.get(pr.samples[i]);if(!c.url.startsWith(pageBase))continue;
    const label=(c.functionName||'(anonymous)')+'@'+c.url.split('?')[0].split('/').pop()+':'+(c.lineNumber+1);
    inc(self,label,(pr.timeDeltas[i+1]??pr.timeDeltas[i])/1e3/frames);
  }
  return rank(self,15).map(([k,v])=>[k,round(v)]);
}
async function reduce(frames){
  const threads=new Map(),names=new Map(),times=new Map(),counts=new Map(),tiles=new Map(),cpu=new Map();
  for(const e of events){
    const id=e.pid+':'+e.tid;
    if(e.name==='thread_name')names.set(id,e.args.name);
    if(e.ph!=='X')continue;
    if(!threads.has(id))threads.set(id,[]);
    threads.get(id).push(e);
    inc(counts,e.name);inc(times,e.name,(e.tdur??e.dur)/1000);
    if(e.name==='RasterTask')inc(tiles,String(e.args?.tileData?.layerId??e.args?.layer_id??'?'));
  }
  for(const [id,list] of threads){
    list.sort((a,b)=>a.ts-b.ts||b.dur-a.dur);
    let end=-1;
    for(const e of list)if(e.ts>=end){inc(cpu,names.get(id)||'other',(e.tdur??e.dur)/1000);end=e.ts+e.dur}
  }
  const stat={};
  for(const k of ['FunctionCall','EvaluateScript','UpdateLayoutTree','Layout','PrePaint','Paint','Layerize','RasterTask','ImageDecodeTask','Decode Image','DirectRenderer::DrawRenderPass','ProxyImpl::ScheduledActionDraw','Display::DrawAndSwap','VideoFrameCompositor::UpdateCurrentFrame','GpuImageDecodeCache::DecodeImage','ImageFrameGenerator::decode','GpuImageDecodeCache::UploadImage','RasterDecoderImpl::DoEndRasterCHROMIUM::Flush']){
    stat[k]=[counts.get(k)||0,round((times.get(k)||0)/frames)];
  }
  const groups=new Map();
  await Promise.all(rank(tiles,60).map(async ([id,num])=>inc(groups,await describe(id),num)));
  return {stat,threads:rank(cpu,16).map(([k,t])=>[k,round(t/frames)]),tileOwners:rank(groups),rasteredLayers:tiles.size,
    decode:rank(new Map([...counts].filter(([k])=>/decode/i.test(k))))};
}
async function trace(label,action,duration){
  const t0=Date.now();
  const before=await state();
  const cpu=async()=>Object.fromEntries((await browser.call('SystemInfo.getProcessInfo')).processInfo.map(x=>[x.id,[x.type,x.cpuTime]]));
  if(tour){
    await action();
    await sleep(label==='return'?0:quick&&/^out[123]$/.test(label)?1050:550);
  }
  const main=async()=>(await p.call('Performance.getMetrics')).metrics.find(x=>x.name==='ThreadTime').value;
  const sample=await state();
  await p.call('Profiler.enable');await p.call('Profiler.setSamplingInterval',{interval:500});await p.call('Profiler.start');
  events=[];
  const complete=new Promise(resolve=>{done=resolve});
  await browser.call('Tracing.start',{categories:'cc,viz,gpu,devtools.timeline,blink.user_timing'+(tour?',benchmark,disabled-by-default-devtools.timeline.frame,disabled-by-default-memory-infra':',toplevel,blink,media'),...(tour?{transferMode:'ReturnAsStream',streamCompression:'gzip'}:{transferMode:'ReportEvents'})});
  const process0=await cpu(),main0=await main();
  const start=await p.ev("window.f32=[];if(!window.t32){window.t32=true;requestAnimationFrame(function tick(){f32.push(performance.now());requestAnimationFrame(tick)})};performance.mark('a32start').startTime");
  if(tour)await sleep(800);else {await action();await sleep(duration)}
  const ts=await p.ev('f32.slice()'),ms=await p.ev("performance.mark('a32end').startTime")-start,main1=await main(),process1=await cpu();
  const {profile:pr}=await p.call('Profiler.stop');
  const sampled=Date.now();
  if(tour&&(!quick||/^(wide|poll1|out[123]|down)$/.test(label)))
    await browser.call('Tracing.requestMemoryDump',{levelOfDetail:quick?'light':'detailed',deterministic:false});
  const dumped=Date.now();

  await browser.call('Tracing.end');
  const result=await complete,exported=Date.now();
  if(result.stream){
    const handle=result.stream,parts=[];
    for(;;){
      const x=await browser.call('IO.read',{handle,size:4*1024*1024});
      parts.push(Buffer.from(x.data,x.base64Encoded?'base64':'utf8'));
      if(x.eof)break;
    }
    await browser.call('IO.close',{handle});
    const all=JSON.parse(gunzipSync(Buffer.concat(parts))).traceEvents;
    const begin=all.find(e=>e.name==='a32start'),end=all.find(e=>e.name==='a32end');
    assert(begin&&end);
    events=all.filter(e=>e.ph==='M'||e.ph==='v'||(e.ts>=begin.ts&&e.ts<end.ts));
  }
  if(tour)await sleep(Math.max(0,duration-(Date.now()-t0)));
  const after=await state();
  console.log('trace ms',sampled-t0,dumped-sampled,exported-dumped,Date.now()-exported,events.length);
  assert(!result.dataLossOccurred&&events.length&&ts.length);
  const info={label,before,after,frames:ts.length,worst:Math.max(...ts.slice(1).map((t,i)=>t-ts[i])),functions:functions(pr,ts.length),...await reduce(ts.length)};
  if(tour){
    const costs={};
    for(const [id,[type,t]] of Object.entries(process1))if(process0[id])costs[type]=(costs[type]||0)+(t-process0[id][1])*1000;
    const gaps=ts.slice(1).map((t,i)=>t-ts[i]).sort((a,b)=>a-b);
    Object.assign(info,{sample,ms,costs,main:1000*(main1-main0)/ts.length,p95:gaps[Math.floor(.95*gaps.length)],layers:lastLayers.length,
      top:await Promise.all(lastLayers.filter(l=>l.drawsContent).sort((a,b)=>b.width*b.height-a.width*a.height).slice(0,12).map(async l=>[await describe(l.layerId),l.width,l.height,l.paintCount]))});
    const {summarize}=await import('./perf32-memory.mjs');
    info.memory=summarize(events,out,label);
  }
  const mark=events.find(e=>e.name==='a32start');
  if(mark&&ts.length>1){
    const i=ts.findIndex((t,j)=>j>0&&t-ts[j-1]===info.worst);
    const t0=mark.ts+(ts[i-1]-start)*1000,t1=mark.ts+(ts[i]-start)*1000;
    const gap=events.filter(e=>e.ph==='X'&&e.ts<t1&&e.ts+e.dur>t0);
    const overlaps=new Map(),num=new Map();
    for(const e of gap){
      inc(num,e.name);
      inc(overlaps,e.name,(Math.min(t1,e.ts+e.dur)-Math.max(e.ts,t0))/1000);
    }
    info.gap={index:i,ms:info.worst,at:ts[i-1]-start,top:rank(overlaps,24).map(([k,t])=>[k,round(t)]),
      costs:Object.keys(info.stat).map(k=>[k,num.get(k)||0,round(overlaps.get(k)||0)])};
  }
  events=[];reports.push(info);
  fs.writeFileSync(out+'.json',JSON.stringify({name,errors,reports}));
  console.log('total ms',Date.now()-t0,label,info.frames,before.cam,after.cam,after.stage,info.stat.RasterTask,info.tileOwners.slice(0,3));
}
async function init(){
  await p.call('Runtime.enable');await p.call('DOM.enable');await p.call('DOM.getDocument',{depth:0});await p.call('LayerTree.enable');
}
async function stills(){
  const lobby=name==='lobby';
  const pair=async label=>{
    const before=await state();
    await p.ev(`(()=>{
      window.hold32=true;window.CinemaPageLook?.hold(true);
      for(const v of document.querySelectorAll('video'))v.pause();
      for(const a of document.getAnimations())a.pause();
      const style=document.createElement('style');style.id='hide32';
      style.textContent='.w,#bubbles,#names,.veh,.heart,.puff{visibility:hidden!important}';
      document.head.append(style);
    })()`);
    await sleep(350);
    if(lobby)await p.ev("window.qaHidden32=[...document.querySelectorAll('.qa-outside-camera')];void 0");
    let cache;
    for(const arm of ['A','B','A2']){
      cache=await p.ev(lobby?`(()=>{for(const im of qaHidden32)im.classList.toggle('qa-outside-camera',${arm==='B'});
        return {on:${arm==='B'},eligible:qaHidden32.length}})()`:'DD_ENTRY_GATE('+(arm==='B')+')');
      assert.equal(cache.on,arm==='B');
      if(lobby&&label==='poll-close')assert(cache.eligible>0);
      await sleep(350);
      const image=await p.call('Page.captureScreenshot',{format:'png',fromSurface:true});
      fs.writeFileSync(out+'-'+label+'-'+arm+'.png',Buffer.from(image.data,'base64'));
      console.log(label,arm,cache,before.cam);
    }
    reports.push({label,before,after:await state()});
    fs.writeFileSync(out+'.json',JSON.stringify({name,errors,reports}));
    await p.ev(`(()=>{
      for(const im of window.qaHidden32||[])im.classList.add('qa-outside-camera');
      document.getElementById('hide32').remove();
      for(const a of document.getAnimations())a.play();
      for(const v of document.querySelectorAll('video'))if(v.loop)v.play().catch(()=>{});
      window.hold32=false;for(const cb of window.q32.splice(0))requestAnimationFrame(cb);
    })()`);
  };
  await pair('wide');
  for(let n=0;n<3;n++){
    await key('r');await sleep(5500);
    if(/scale\(2\.[56]/.test((await state()).cam))break;
  }
  assert(/scale\(2\.[56]/.test((await state()).cam),'missing close-up');
  await pair('close');await key('w');await sleep(6200);
  if(lobby){
    await cmd(name,'pollscreen',{on:true});await sleep(11000);await pair('poll');
    await p.ev("control32({cmd:'pollzoom'})");await sleep(6000);await pair('poll-close');
    await p.ev("control32({cmd:'wide'})");await sleep(6200);await pair('returned');
    await cmd(name,'pollscreen',{on:false});
  }else{
    await phase('dim');await sleep(2700);assert((await state()).stage.includes('lights-down'));await pair('fade');
    await phase('seating');
  }
}
guard('TIMING');
try{
  if(!obs){
    assert(process.env.UNCAP==='1'&&!fs.existsSync(profile));
    assert(!await get('version').catch(()=>false));
    edge=spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',['--headless=new','--ignore-gpu-blocklist',
      '--enable-gpu-rasterization','--disable-gpu-vsync','--disable-frame-rate-limit','--no-first-run','--disable-extensions',
      '--hide-scrollbars','--disable-renderer-backgrounding','--disable-background-timer-throttling','--autoplay-policy=no-user-gesture-required',
      '--remote-debugging-port=18786','--user-data-dir='+profile,'--window-size=2560,1440','about:blank'],{stdio:'ignore',windowsHide:true});
    console.log('Edge PID',edge.pid);fs.writeFileSync(out+'.pid',String(edge.pid));
  }
  const v=await until(()=>get('version').catch(()=>null),'debug',20);
  browser=await rpc(v.webSocketDebuggerUrl,collect);
  if(obs){
    session=await connectOBS();
    const go=sceneName=>session.req('SetCurrentProgramScene',{sceneName});
    await cmd('auditorium','phase',{value:'seating'});
    await go('DinkDonk Cinema');await sleep(15000);
    for(const [roomName,scene] of [['lobby','DinkDonk Lobby'],['auditorium','DinkDonk Cinema']]){
      layers.clear();p=await room(roomName,collect);await init();await sleep(15000);
      await trace(roomName+'-return',()=>go(scene),2400);p.close();
    }
    await go('DinkDonk Lobby');
  }else{
    const tab=(await get('list')).find(t=>t.url==='about:blank'&&t.type==='page');assert(tab);
    p=await rpc(tab.webSocketDebuggerUrl,collect);
    p.ev=async expression=>{
      const r=await p.call('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});
      if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description);
      return r.result.value;
    };
    await p.call('Emulation.setDeviceMetricsOverride',{width:2560,height:1440,deviceScaleFactor:1,mobile:false});
    await cmd(name,'director',{on:false});await cmd(name,'zoom',{value:2.6});
    await cmd('auditorium','phase',{value:'seating'});await cmd('lobby','pollscreen',{on:false});
    await p.call('Page.enable');await p.call('Performance.enable',{timeDomain:'timeTicks'});
    if(tour||mode==='picture'||name==='auditorium')await p.call('Fetch.enable',{patterns:[{urlPattern:pageBase+'/'+name+'*.html*',resourceType:'Document'}]});
    const url=pageBase+'/'+name+(tour||mode==='picture'?'-qa':'')+'.html?everyone=1&ctl=0&bridge=0&flybridge=127.0.0.1:18783&relay=127.0.0.1:18781&zoom=2.6'+(name==='lobby'?'&fit=cover':'')+(tour?'&entrygate=ab&tour32='+flag:'')+(mode==='picture'?(name==='lobby'?'&tour32=cull':'&entrygate=ab'):'');
    await p.call('Page.navigate',{url});await sleep(3000);await init();
    if(mode==='picture')assert(await p.ev('Array.isArray(window.q32)'));
    if(name==='auditorium')assert(await p.ev('typeof window.control32==="function"'));
    await until(async()=>{const x=await state();return name==='lobby'?x.walkers>10:x.seated>105},'real crowd',90);
    await sleep(tour?7000:35000);
    console.log('renderer',await p.ev("(()=>{let g=document.createElement('canvas').getContext('webgl');return g.getParameter(g.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL)})()"));
    await key('w');await sleep(tour?2200:6500);
    if(tour)await runTour();else if(mode==='picture')await stills();
    else {
    await trace('settled',async()=>{},2600);
    await trace('in',()=>key('r'),2800);await sleep(3200);
    if(!(await state()).cam.includes('scale(2.')){await key('r');await sleep(6000)}
    await trace('out',()=>key('w'),2800);await sleep(3200);
    if(name==='lobby'){
      await cmd(name,'pollscreen',{on:true});await sleep(12000);
      await trace('poll',async()=>{},3200);
      await trace('poll-second',async()=>{},3200);
      await cmd(name,'pollscreen',{on:false});await sleep(10000);
      await trace('flight-entry',()=>p.ev('void DD_FLY_PLAY()'),3500);
      await sleep(16500);await trace('flight',async()=>{},2500);
    }else{
      await trace('down',async()=>{await phase('dim');await key('r')},3600);await sleep(3000);
      assert((await state()).stage.includes('lights-down'));
      if(!(await state()).cam.includes('scale(2.')){await key('r');await sleep(6000)}
      await trace('up',async()=>{await phase('seating');await key('w')},3600);
      assert(!(await state()).stage.includes('lights-down'));
    }
    }
  }
}finally{
  p?.close();session?.close();
  if(edge){
    await browser?.call('Browser.close').catch(()=>{});
    await until(()=>edge.exitCode!==null,'Edge exit',12).catch(()=>{if(edge.exitCode===null)edge.kill()});
  }
  browser?.close();guard('setup');
}

async function runTour(){
  const lobby=name==='lobby';
  const send=(cmd,fields={})=>p.ev('void control32('+JSON.stringify({page:name,cmd,...fields})+')');
  const look=v=>p.ev('void CinemaPageLook.update({filterDirector:false,cinemaFilter:'+JSON.stringify(v)+'})');
  const snap=async label=>{
    const im=await p.call('Page.captureScreenshot',{format:'png',fromSurface:true});
    fs.writeFileSync(out+'-'+label+'.png',Buffer.from(im.data,'base64'));
  };
  const measure=async(label,action=async()=>{},duration=2900)=>{
    await trace(label,action,duration);
    if((quick?['wide','poll3','out3','down','close']:['wide','poll1','poll3','out3','down','close','return','up']).includes(label))await snap(label);
  };
  await send('director',{on:false});
  if(lobby)await send('settings',{values:{timedEvents:false}});
  await look(0);
  if(!lobby)await p.ev('DD_ENTRY_GATE('+(flag==='gate')+')');
  await sleep(1200);
  await measure('wide');
  if(lobby){
    await cmd(name,'pollscreen',{on:true});await send('pollscreen',{on:true});await sleep(5500);
    await until(async()=>(await state()).cards>=56,'8 films',12);
    await measure('poll-wide');
    for(let i=1;i<=3;i++){
      await measure('poll'+i,()=>send('pollzoom'),3700);
      assert(/scale\([3-9]|scale\(10/.test((await state()).cam),'poll close');
      await measure('out'+i,()=>send('wide'),3600);
    }
    await send('pollscreen',{on:false});await cmd(name,'pollscreen',{on:false});await sleep(2500);
    await measure('close',()=>key('r'),3700);
    await send('wide');await sleep(3000);
    for(const spot of ['sign','cashiers','poster1']){
      await measure(spot,()=>p.ev("void startPeek32('"+spot+"')"),3100);
      await send('wide');await sleep(2800);
    }
    await measure('looks',async()=>{for(const v of [3,7,12]){await look(v);await sleep(1350)}},500);
    await measure('off',()=>look('off'));
    await send('wide');await p.ev('cinemaEvents.stop()');
    await send('runEvent',{event:'black-hole',requestId:'tour-'+tag});
    await until(async()=>(await state()).event==='black-hole','event',18);
    await measure('event',async()=>{},4500);
    console.log('event status',await p.ev("JSON.stringify(cinemaEvents.status()).slice(0,100)"));
    await sleep(3500);await p.ev('cinemaEvents.stop()');await send('wide');
    const {targetId}=await browser.call('Target.createTarget',{url:'about:blank'});
    await sleep(3500);
    if(!(await state()).hiddenCount)await p.call('Page.setWebLifecycleState',{state:'frozen'});
    await sleep(1200);
    await p.call('Page.setWebLifecycleState',{state:'active'});
    await p.call('Page.bringToFront');
    await browser.call('Target.closeTarget',{targetId});
    await until(()=>p.ev('!document.hidden'),'visible',6);
    await measure('return');
  }else{
    await measure('close',()=>key('r'),3600);await measure('wide-out',()=>send('wide'),3600);
    await measure('down',async()=>{await phase('dim');await key('r')},4000);
    await sleep(2600);await measure('up',async()=>{await phase('seating');await send('wide')},4000);
    await sleep(2600);await phase('film');await p.ev('DD_SHOTS.prepare()');await sleep(4500);
    for(const [shot,target] of [['t1','film'],['t2','hold'],['t3','idle']]){
      await measure(shot,()=>send('shot',{value:shot}),3400);
      await until(async()=>(await state()).shot===target,shot,35);
    }
  }
  console.log('page errors',errors.length);
}
