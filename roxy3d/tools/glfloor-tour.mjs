// node roxy3d/tools/glfloor-tour.mjs edge|30|60|unlimited label dom gl ...
// Local QA only. The first HTML load supplies a snapshot of the actual poll DOM.
// Based on Claude's glfloor-tour and A32's trace, memory and portable OBS tools.
import fs from 'node:fs';
import {spawn,execFileSync} from 'node:child_process';
import {gunzipSync} from 'node:zlib';
import path from 'node:path';
import assert from 'node:assert/strict';
import {rpc,sleep,until} from './walker-audit-cdp.mjs';

const [rate,label,...arms]=process.argv.slice(2);
const event=process.env.A36==='1'&&process.env.A36_EVENT==='1';
const show=event||label==='qa-looks'||label==='qa-flight';
const edge=rate==='edge', qa=label.startsWith('qa-'),depth=label==='qa-depth',freeze=event||depth||(label==='qa-freeze'||label==='qa-roll'||label==='qa-life'||label==='qa-reaction'),picture=label==='picture'||freeze;
assert(['edge','30','60','unlimited'].includes(rate)&&/^[a-z0-9-]+$/.test(label));
if(depth)assert.deepEqual(arms,['gl','gl']);
if(label==='qa-freeze')assert.deepEqual(arms,['gl']);
assert(arms.length&&arms.every(x=>['dom','gl'].includes(x)));
const phase5=process.env.A37==='1',stacks=phase5&&process.env.A37_STACKS==='1';
const phase4=phase5||process.env.A36==='1',phase3=phase4||process.env.A35==='1',tasks=phase5&&process.env.A37_TASKS==='1',profile=stacks||phase3&&label==='qa-profile';
const claim=phase5?'Codex job 37':phase4?'Codex job 36':phase3?'Codex job 35':'Codex job 34';
const dir=phase5?'cache/a37/':phase4?'cache/a36/':phase3?'cache/a35/':'cache/a34/',out=dir+label, base='http://127.0.0.1:18782';
const debug='http://127.0.0.1:'+(edge?18786:18789);
const get=async what=>(await fetch(debug+'/json/'+what,{signal:AbortSignal.timeout(1800)})).json();
const save=(name,data)=>fs.writeFileSync(out+name,JSON.stringify(data));
const query='?everyone=1'+(phase4&&process.env.A36_RAIN!=='1'?'':'&xmas=0')+'&fit=cover&relay=127.0.0.1:18781&bridge=0&flybridge=127.0.0.1:18783&ctl='+(event?'1':'0')+'&director=0&flyhud=0&uncap=1';
const candidate=phase5&&process.env.A37_CANDIDATE==='1';
const pageName=candidate?'lobby-gl-candidate.html':'lobby-qa.html';
const domURL=base+'/'+pageName+query+(qa?'&glroom=0':'');
const glURL=candidate?base+'/'+pageName+query:qa?domURL.slice(0,-1)+'1':base+'/concepts/lobby-glfloor.html'+query;
async function guard(){
  const lines=fs.readFileSync('../standby/WORKING-ON.md','utf8').split('\n');
  assert(lines.some(s=>s.startsWith(claim)&&s.includes('TIMING')));
  assert(!lines.some(s=>!s.startsWith(claim)&&/headless|TIMING/i.test(s)));
  const check=(cmd,args)=>execFileSync(cmd,args,{encoding:'utf8',windowsHide:true});
  assert(!/blender\.exe/i.test(check('nvidia-smi',[])));
  let used;
  // A session log can be mid-write. Never proceed on a missing reading.
  for(let i=0;i<4;i++){
    used=Number(check('bash',['roxy3d/tools/codex-usage.sh']).match(/weekly used: ([\d.]+)%/)?.[1]);
    if(Number.isFinite(used))break;
    await sleep(1800);
  }
  console.log('weekly',used);assert(used<75);
}
let p,browser,child,layers=[],complete,poll,errors=[],captures=[];
const ev=async expression=>{
  const r=await p.call('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});
  if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description||r.exceptionDetails.text);
  return r.result.value;
};
const handler=m=>{
  if(m.method==='Tracing.tracingComplete')complete(m.params);
  if(m.method==='LayerTree.layerTreeDidChange'&&m.params.layers)layers=m.params.layers;
  if(m.method==='Runtime.consoleAPICalled'&&m.params.type==='warning'&&m.params.args[0]?.value?.includes?.('fallback'))console.warn('fallback',m.params.args.map(a=>a.value));
  if(m.method==='Runtime.exceptionThrown')errors.push(m.params.exceptionDetails.exception?.description||m.params.exceptionDetails.text);
  if(m.method==='Runtime.consoleAPICalled'&&m.params.type==='error')errors.push(m.params.args.map(a=>a.value||a.description).join(' '));
  if(m.method==='Fetch.requestPaused'){
    const {requestId,request}=m.params;
    if(![domURL,glURL].includes(decodeURIComponent(request.url))){
      errors.push('unexpected QA navigation');
      return p.call('Fetch.failRequest',{requestId,errorReason:'Aborted'});
    }
    let html=fs.readFileSync(pageName,'utf8').replace('function control(c) {',
      'window.zoom36=()=>cam.z; window.autofollow36=()=>director.on; window.control33=control; window.view33=()=>({cam,actors:[...walkers.values()].filter(w=>w.emName&&w.alpha>0&&Number.isFinite(w.x)&&Number.isFinite(w.z)).map(w=>({x:w.x,y:w.y,z:w.z,lift:w.lift,emote:w.emName,alpha:w.alpha}))}); function control(c) {');
    if(qa)html=html.replace('function stepThru(w) {','window.doors34=new Set(); function stepThru(w) {')
      .replace('w.inDoor = behind;', 'w.inDoor = behind; if(behind)doors34.add(d.key);');
    if(freeze)html=html.replace("function worldAssets() { return wantWorld && (ART_DIR === 'out10t' || ART_DIR === 'out10x9'); }","function worldAssets() { return false; }")
      .replace('function bodiesInGL() { return !!glWorld; }','function bodiesInGL() { return false; }').replace('Cinema.onWalkIn(spawn);','Cinema.onWalkIn(w=>!window.stop33&&spawn(w));')
      .replace('Cinema.onRoom((ev) => {','Cinema.onRoom((ev) => { if(window.stop33)return;')
      .replace('window.control33=control;',`window.control33=control;
      window.waitAtDoor34=(stall)=>{
        if(stall&&(!RESTROOM||restroomFull()))return false;
        const nick=stall?__doors.stall():__doors.screen(3);
        if(!nick)return false;
        requestAnimationFrame(function follow(){
          const w=[...figures].find(w=>!w.gone&&w.glClip&&w.alpha>.95&&w.glPrevious&&
            String(w.thru.key).startsWith('stall')===stall&&w.thru.side(w.u,w.v)<=-.1&&w.glDoorLight>.25);
          if(!w)return requestAnimationFrame(follow);
          window.target34={x:w.x,y:w.y,z:w.z,key:w.thru.key,clip:w.glClip,brightness:w.glDoorLight};
          window.stop33=true;
        });
        return true;
      };
      window.turtleHit36=()=>!!lobbyLife.turtle?.em.getAnimations().length;
      window.freezeData35=()=>({effects:glEffects.map(({x,y,ms})=>[x,y,ms]),gnome:gnome&&P(gnome.u,gnome.v),traffic:traffic.filter(v=>!v.gone).map(v=>P(v.u,v.lane)),cat:npcs.map(n=>P(n.u,n.v))});
      window.frame34=(gl,x,y,z,mqa)=>{
        if(!${event})for(const w of [...figures,...pairedDoubles.values()])w.glLabel=0;
        Object.assign(cam,{x,y,z,mqa});
        camEl.style.transform='translate('+(960-x*z)+'px,'+(540-y*z)+'px) scale('+z+')';
        camEl.style.setProperty('--mqa',String(mqa));
        $('stage').classList.toggle('gl-lobby2',gl);
        if(gl)drawWorld(last);
        else {MARQ.key='';showMarquee()}
      };`);
    if(label==='qa-life')html=html
      .replace('n.spot = Math.floor(Math.random() * spots.length);','n.spot = 0;')
      .replace('const want = Math.floor(Date.now() / 45000) % GNOME_SPOTS.length;', 'const want = GNOME_SPOTS.findIndex(([u,v])=>u===8&&v===1.2);');
    if(stacks)html=html.replace('<head>',`<head><script>
      for(const name of ['texSubImage2D','texImage2D','generateMipmap','compileShader','linkProgram','bufferData','getError','getParameter','readPixels']){
        const proto=WebGL2RenderingContext.prototype,fn=proto[name];
        proto[name]=function(...args){
          const t=performance.now(),r=fn.apply(this,args);
          if(performance.now()-t>=.5||name==='linkProgram'||name==='compileShader')performance.measure('gl37-'+name,{start:t});
          return r;
        };
      }
    </script>`);
    if(picture)html=html.replace('<head>',`<head><script>
      const raf33=requestAnimationFrame.bind(window),int33=setInterval.bind(window);
      window.requestAnimationFrame=f=>raf33(t=>{if(!window.stop33)f(t)});
      window.setInterval=(cb,ms,...a)=>int33(()=>{if(!window.stop33)cb(...a)},ms);
    </script>`);
    p.call('Fetch.fulfillRequest',{requestId,responseCode:200,responseHeaders:[{name:'Content-Type',value:'text/html; charset=utf-8'}],body:Buffer.from(html).toString('base64')});
  }
};
const state=()=>ev(`(()=>{
  const v=document.getElementById('loop'),f=window.FLOOR||window.__glLobby2;
  return {size:[innerWidth,innerHeight,devicePixelRatio],live:window.Cinema?.room.live,
    zoom:Number(document.getElementById('cam')?.style.transform.match(/scale\\(([.0-9]+)/)?.[1]),
    walkers:f?(f.stats().people??f.stats().ready):document.querySelectorAll('.w:not(.staff)').length,
    floor:f?.stats(),doors:[...(window.doors34||[])],video:[v?.videoWidth,v?.currentTime,v?.paused],
    panes:document.querySelectorAll('.poll-render-picture:not([hidden]):not(.gl-duplicate)').length,
    cards:document.querySelectorAll('.poll-render-picture:not(.gl-duplicate) .pscr-card').length,loss:window.loss33?.length};
})()`);
async function load(gl){
  const url=gl?glURL:domURL;
  errors=[];layers=[];
  await p.call('Page.navigate',{url});
  await sleep(2200);
  await until(async()=>await ev(gl?(qa?'!!window.__glLobby2':'!!window.FLOOR'):'!!window.control33'),'page init',phase4?50:22);
  await ev(`window.loss33=[];document.addEventListener('webglcontextlost',e=>loss33.push(e.target.id),true);void 0`);
  if(!gl||qa){
    if(event){await until(async()=>{let s=await state();return s.live&&s.walkers>9&&s.video[0]===3840&&!s.video[2]},'real crowd',50);return;}
    await ev(`for(const c of [{cmd:'director',on:false},{cmd:'settings',values:{timedEvents:false}},{cmd:'wide'},{cmd:'pollscreen',on:true}])control33({...c,page:'lobby'});
      window.CinemaPageLook?.update({filterDirector:false,cinemaFilter:'off'});void 0`);
    await sleep(4500);
    await until(async()=>{let s=await state();return s.panes===(gl?1:4)&&s.cards>=14*s.panes},'populated poll',24);
    if(!qa)poll=await ev(`({css:[...document.querySelectorAll('style')].find(x=>x.textContent.includes('.pscr-cloth')).textContent,
      html:[...document.querySelectorAll('.poll-render-layer:not([hidden]),.poll-render-picture:not([hidden])')].map(e=>e.outerHTML).join('')})`);
  }else{
    assert(poll);
    await ev(`(()=>{const data=${JSON.stringify(poll)},s=document.createElement('style');s.textContent=data.css;document.head.append(s);
      document.getElementById('poll').innerHTML=data.html;FLOOR.poll()})()`);
  }
  await until(async()=>{let s=await state();return s.live&&s.walkers>9&&s.video[0]===3840&&!s.video[2]},'real crowd and 4K video',40);
  await sleep(7000);
  const s=await state();console.log('start',gl?'gl':'dom',s,errors.slice(0,2));
  assert.deepEqual(s.size,[2560,1440,1]);assert.equal(s.panes,gl?1:4);assert(s.cards>=14*s.panes);
  await p.call('DOM.getDocument',{depth:0});
  await p.call('LayerTree.enable');
  await sleep(600);
  console.log('renderer',await ev("(()=>{let g=document.createElement('canvas').getContext('webgl');return g.getParameter(g.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL)})()"));
  if(gl)for(const l of layers.filter(l=>l.backendNodeId&&l.width>=1900)){
    const {node}=await p.call('DOM.describeNode',{backendNodeId:l.backendNodeId});
    console.log('layer',node.nodeName,node.attributes?.slice(0,2),l.width,l.height,l.paintCount);
  }
}
const go=(gl,on)=>ev(gl&&!qa?'FLOOR.go('+on+')':"void control33({page:'lobby',cmd:'"+(on?'pollzoom':'wide')+"'})");
async function sample(){
  const [m,pr]=await Promise.all([p.call('Performance.getMetrics'),browser.call('SystemInfo.getProcessInfo')]);
  const gpu=pr.processInfo.find(x=>x.type==='GPU');
  return {gpu:gpu.cpuTime,id:gpu.id,main:m.metrics.find(x=>x.name==='ThreadTime').value};
}
const round=n=>+n.toFixed(3);
async function inventory(name){
  const tree=layers.slice(),{root}=await p.call('DOM.getDocument',{depth:-1,pierce:false}),nodes={};
  function walk(node,path){
    const attrs={};
    for(let i=0;i<node.attributes?.length;i+=2)attrs[node.attributes[i]]=node.attributes[i+1];
    let key=node.nodeName+(attrs.id?'#'+attrs.id:'')+(attrs.class?'.'+attrs.class.replaceAll(' ','.'):'');
    for(const a of ['data-item','data-layer','src'])if(attrs[a])key+=':'+attrs[a].split('/').pop().split('?')[0].slice(0,75);
    if(attrs.style)key+=' '+(attrs.style.match(/url\\([^)]*\\)/)?.[0]||'').split('/').pop().slice(0,65);
    const branch=[...path,key.trim()];
    nodes[node.backendNodeId]=branch.slice(-5).join('>');
    for(const child of [...node.children||[],...node.pseudoElements||[]])walk(child,branch);
  }
  walk(root,[]);
  save('-'+name+'-layers.json',tree.map(l=>({...l,path:nodes[l.backendNodeId]})));
}
async function timed(gl,tag,memory=false){
  const rows=[];
  if(profile&&!memory&&(!stacks||gl)){
    await p.call('Profiler.enable');await p.call('Profiler.setSamplingInterval',{interval:500});
    await p.call('Profiler.start');
  }
  const end=new Promise(r=>{complete=r});
  await browser.call('Tracing.start',{...((profile||tasks)&&!memory&&(!stacks||gl)?{traceConfig:{recordMode:'recordUntilFull',traceBufferSizeInKb:524288,includedCategories:['blink.user_timing','disabled-by-default-devtools.timeline.frame','devtools.timeline',...tasks?['toplevel']:stacks?(rate==='unlimited'?['gpu']:['gpu','v8','disabled-by-default-devtools.timeline','toplevel']):[]],excludedCategories:['*']}}:{categories:memory?'-*,blink.user_timing,disabled-by-default-memory-infra':'-*,blink.user_timing,disabled-by-default-devtools.timeline.frame'}),
    transferMode:'ReturnAsStream',streamCompression:'gzip'});
  await ev(`window.times33=[];if(!window.sampling33){window.sampling33=true;requestAnimationFrame(function tick(){times33.push(performance.now());requestAnimationFrame(tick)})}void 0`);
  const take=async(name,ms,on,dump)=>{
    const a=await sample();
    const t0=await ev("performance.mark('begin"+name+"').startTime");
    if(on!==undefined)await go(gl,on);
    if((profile||label==='qa-speech'&&gl)&&memory&&['wide','hold1'].includes(name))await inventory(name);
    if(dump && memory){
      const offset=name.startsWith('out')?1900:name.startsWith('wide')&&name!=='wide'?500:ms*.65;
      await sleep(offset);
      const r=await browser.call('Tracing.requestMemoryDump',{levelOfDetail:'light',deterministic:false});
      assert(r.success);
    }
    await sleep(Math.max(0,ms-(await ev('performance.now()')-t0)));
    const t1=await ev("performance.mark('end"+name+"').startTime");
    const b=await sample(); assert.equal(b.id,a.id);
    const ts=await ev('times33.splice(0,Math.max(0,times33.length-1)).concat(times33)'),s=await state();
    const gaps=ts.slice(1).map((t,i)=>t>=t0&&t<t1?t-ts[i]:null).filter(t=>t!==null).sort((a,b)=>a-b);
    const n=ts.filter(t=>t>=t0&&t<t1).length;
    assert(n&&gaps.length&&s.live&&s.video[0]===3840&&!s.video[2]&&!s.loss&&s.panes===(gl?1:4)&&s.cards>=14*s.panes);
    const long=phase5?ts.flatMap((t,i)=>i&&t>=t0&&t<t1&&t-ts[i-1]>34?[[round(ts[i-1]-t0),round(t-ts[i-1])]]:[]):[];
    if(long.length&&gl&&!memory&&rate!=='30')console.log('QA37',name,long.length,Math.max(...long.map(a=>a[1])));
    const row={name,n,...phase5?{long}:{},ms:round(t1-t0),fps:round(n*1000/(t1-t0)),p95:round(gaps[Math.ceil(.95*gaps.length)-1]),worst:round(gaps.at(-1)),
      main:round(1000*(b.main-a.main)/n),gpu:round(1000*(b.gpu-a.gpu)/n),layers:layers.length,...s};
    console.log(tag,name,row.fps,s.zoom,row.worst);
    rows.push(row);save(tag+'.json',rows);
    if(name.startsWith('hold'))assert(s.zoom>3.9&&s.zoom<4.02,'wrong close');
    if(name.startsWith('wide'))assert(s.zoom<1.04,'wrong wide');
  };
  await take('wide',memory?2200:6000,undefined,true);
  for(let i=1;i<=(memory?1:process.env.A37_LONG==='1'?7:3);i++){
    await take('in'+i,2500,true);
    await take('hold'+i,3000,undefined,i===1);
    if(memory&&edge&&['-1-dom-tiles','-2-gl-tiles'].includes(tag)){
      const im=await p.call('Page.captureScreenshot',{format:'png',fromSurface:true});
      fs.writeFileSync(out+tag+'.png',Buffer.from(im.data,'base64'));
    }
    await take('out'+i,2500,false,true);
    await take('wide'+i,3000,undefined,memory);
  }
  await browser.call('Tracing.end');
  if(profile&&!memory&&(!stacks||gl))save('-cpu.json',(await p.call('Profiler.stop')).profile);
  const result=await Promise.race([end,new Promise((_,reject)=>setTimeout(()=>reject(Error('trace export timed out')),90000).unref())]);
  assert(!result.dataLossOccurred&&result.stream,'trace incomplete');console.log('exporting',tag);
  const handle=result.stream,parts=[];
  for(;;){
    const x=await browser.call('IO.read',{handle,size:4*1024*1024});
    parts.push(Buffer.from(x.data,x.base64Encoded?'base64':'utf8'));
    if(x.eof)break;
  }
  await browser.call('IO.close',{handle});
  console.log('trace bytes',parts.reduce((s,b)=>s+b.length,0));
  // CEF exports can exceed V8's maximum string size. Chromium emits one event per line.
  // Retain only the markers, frame reports and allocator snapshots.
  const compressed=Buffer.concat(parts);
  fs.writeFileSync(out+tag+'.trace.gz',compressed);
  const raw=gunzipSync(compressed), events=raw.length<256*1024*1024?JSON.parse(raw).traceEvents:[];
  for(let off=0;raw.length>=256*1024*1024&&off<raw.length;){
    const limit=off+2**20;
    const end=limit>=raw.length?raw.length:raw.indexOf(10,limit);
    const next=end<0?raw.length:end+1;
    for(const line of raw.toString('utf8',off,next).split('\n')){
      if(!/"name"\s*:\s*"(?:BeginMainThreadFrame|PipelineReporter|(?:begin|end)(?:wide|in|out|hold)\d?)"|"allocators"\s*:/.test(line))continue;
      events.push(JSON.parse(line.trim().replace(/^.*?"traceEvents":\s*\[/,'').replace(/\],"metadata":.*$/,'').replace(/,$/,'')));
    }
    off=next;
  }
  const report=e=>e.args?.frame_reporter??e.args?.chrome_frame_reporter;
  const reports=events.filter(e=>e.name==='PipelineReporter'&&report(e));
  const dumps=events.filter(e=>e.ph==='v'&&e.args?.dumps?.allocators);
  console.log('reports',reports.length,'dumps',dumps.length,'errors',errors.slice(0,3));
  for(const row of rows){
    const mark=events.find(e=>e.name==='begin'+row.name);
    const lo=mark.ts,hi=events.find(e=>e.name==='end'+row.name).ts;
    const inside=e=>e.ts>=lo&&e.ts<hi;
    const r=reports.filter(inside).map(report);
    row.reports=r.length;row.missing=r.filter(f=>f.has_missing_content).length;row.rasterMiss=r.some(f=>'checkerboarded_needs_raster' in f)?r.filter(f=>f.checkerboarded_needs_raster).length:null;
    // Full presentation only, deduplicated by source, tree and frame sequence.
    // Partial reports can refer to the same sequence. Do not count those twice.
    if(!memory){
      // Some CEF exports attribute the only reporting tree to a service PID.
      const own=r;
      const ids=new Set();
      for(const f of own)if(f.state==='STATE_PRESENTED_ALL'){
        assert(Number.isFinite(f.frame_sequence));
        ids.add([f.frame_source,f.layer_tree_host_id,f.frame_sequence].join('/'));
      }
      row.presented=ids.size;
      row.droppedReports=own.filter(f=>f.state==='STATE_DROPPED').length;
      const starts=events.filter(e=>e.pid===mark.pid&&e.tid===mark.tid&&e.name==='BeginMainThreadFrame'&&inside(e)).map(e=>e.ts).sort((a,b)=>a-b);
      row.mainGap=round(starts.reduce((gap,t,i)=>i?Math.max(gap,t-starts[i-1]):gap,0)/1000);
      assert(row.presented>0&&row.mainGap>0,'missing compositor or page trace');
    }
    for(const e of dumps.filter(inside)){
      if(edge&&e.pid!==mark.pid)continue;
      const a=e.args.dumps.allocators;
      if(!a['cc/tile_memory']||Object.keys(a).some(k=>/DesktopNativeWidgetAura|LocationBarView/.test(k)))continue;
      const size=k=>parseInt(a[k].attrs.size.value,16)/1048576;
      const providers=Object.keys(a).filter(k=>k.startsWith('cc/tile_memory/provider_')&&k.split('/').length===3);
      if(!providers.length&&e.pid!==mark.pid)continue;
      const active=providers.filter(k=>Object.keys(a).some(l=>l.startsWith(k+'/')&&(gl?l.includes(qa?"id='gl-foreground'":"id='plate'"):l.includes("class='prop'"))));
      if(!active.length&&e.pid!==mark.pid)continue;
      row.pool=Math.max(row.pool||0,round(size('cc/tile_memory')));
      if(active.length===1){
        row.activePool=round(size(active[0]));
        const tileKeys=Object.keys(a).filter(k=>k.startsWith(active[0]+'/')&&k.split('/').length===4);
        row.pollTiles=round(tileKeys.filter(k=>/poll-render-|pscr|Synthesized Clip/.test(k)).reduce((n,k)=>n+size(k),0));
      }
      for(const k in a)if(k.startsWith('cc/tile_memory/')&&k.split('/').length===4&&/IMG|#plate|foreground/.test(k)){
        const key=k.includes('foreground')?'foreground':k.includes('plate')?'plate':'otherImg';
        row[key]=round((row[key]||0)+size(k));
      }
    }
    if(row.pool!=null)console.log(row.name,row.pool,row.plate,row.foreground,row.otherImg,row.missing);
  }
  save(tag+'.json',rows);
  assert((memory||rows.every(r=>r.reports>0))&&(!memory||rows.find(r=>r.name==='hold1').pool>0),'missing trace coverage');
  assert(!errors.length,'console errors');
}
async function compareQA(i){
  if(depth){
    await until(async()=>await ev('waitAtDoor34('+!!i+')'),'free walker',12);
    await until(async()=>await ev('!!window.target34'),'real walker through door',70);
  }
  if(label==='qa-reaction'){
    await until(async()=>await ev('freezeData35().effects.some(([x,y,ms])=>ms===1500&&x>100&&x<1820&&y>100&&y<1050)'),'floating reaction',45);
    await sleep(175);
  }
  if(label==='qa-roll'){
    await ev("void control33({page:'lobby',cmd:'pollscreen',on:false})");
    await until(async()=>await ev(`(()=>{const e=document.querySelector('[data-layer="unroll_00"]');return !e.hidden&&e.style.backgroundPositionY==='-576px'})()`),'rolling poll',6);
  }
  if(!depth)await until(async()=>await ev('!__glLobby2.stats().waiting'),'all sprites',16);
  await ev(`window.stop33=true;const stopped=Date.now();Date.now=()=>stopped;for(const a of document.getAnimations())a.pause();for(const v of document.querySelectorAll('video'))v.pause();
    const s=document.createElement('style');s.textContent='#bubbles,.nm,.name{visibility:hidden!important}#world .gl-duplicate{display:none!important}';document.head.append(s);void 0`);
  const a=(await ev('view33().actors')).filter(w=>w.x>600&&w.x<1380&&w.y>480&&w.y<930&&w.alpha>.95);
  const t=depth?await ev('target34'):a.sort((a,b)=>Math.hypot(a.x-890,a.y-645)-Math.hypot(b.x-890,b.y-645))[0];
  assert(t,'no subject');
  if(depth){
    console.log('door',JSON.stringify(t));
    assert.equal(t.clip.length,8);
    assert(i?t.brightness===1:t.brightness>0&&t.brightness<1);
  }
  console.log('subject',await ev('freezeData35()'));
  const views=depth?[[i?'stall':'screen',t.x,t.y-28,2.6,.26]]:[['wide',960,540,1,1],['close',t.x,t.y-28,2.6,.26]];
  for(const [name,x,y,z,fade] of views){
    for(const mode of ['dom','gl']){
      await ev('frame34('+[mode==='gl',x,y,z,fade].join(',')+')');
      await sleep(900);
      const im=await p.call('Page.captureScreenshot',{format:'png',fromSurface:true});
      fs.writeFileSync(out+'-'+name+'-'+mode+'.png',Buffer.from(im.data,'base64'));
    }
  }
  const after=await state();
  console.log('frozen',after);
  if(depth||label==='qa-roll'){
    assert(!errors.length);
    return;
  }
  assert(!after.floor.waiting);
  await ev("document.getElementById('gl-walkers').getContext('webgl2').getExtension('WEBGL_lose_context').loseContext()");
  await sleep(3200);
  await until(async()=>await ev("decodeURIComponent(location.href)==="+JSON.stringify(domURL)+"&&!!window.control33&&!window.__glLobby2&&!!document.querySelector('.w')"),'HTML recovery',20);
  console.log('context loss recovered, errors',errors.slice(0,3));
  assert.equal(errors.length,0);
}
async function stills(gl){
  for(const [i,name] of ['wide','close'].entries()){
    if(!gl){
      if(i){
        await ev(`(()=>{const a=view33().actors.filter(w=>w.x>600&&w.x<1380&&w.y>480&&w.y<930&&w.alpha>.95);
          const t=a.sort((a,b)=>Math.hypot(a.x-890,a.y-645)-Math.hypot(b.x-890,b.y-645))[0];if(!t)throw Error('no subject');
          Object.assign(view33().cam,{x:t.x,y:t.y-28,z:2.6});document.getElementById('cam').style.transform='translate('+(960-t.x*2.6)+'px,'+(540-(t.y-28)*2.6)+'px) scale(2.6)';
          document.getElementById('cam').style.setProperty('--mqa','.26')})()`);
      }else await ev(`window.stop33=true;for(const a of document.getAnimations())a.pause();for(const v of document.querySelectorAll('video'))v.pause();
        const s=document.createElement('style');s.textContent='#bubbles,.nm,.name{visibility:hidden!important}';document.head.append(s);void 0`);
      captures.push(await ev(`({...view33(),time:document.getElementById('loop').currentTime})`));
    }else{
      await ev('FLOOR.freeze('+JSON.stringify(captures[i])+')');
      await sleep(2400);console.log(await state());
    }
    await sleep(700);
    const im=await p.call('Page.captureScreenshot',{format:'png',fromSurface:true});
    fs.writeFileSync(out+'-'+name+(gl?'-gl':'-dom')+'.png',Buffer.from(im.data,'base64'));
  }
}
try{
  await guard();
  fs.mkdirSync(dir,{recursive:true});
  const draftFile=process.env.A33_DRAFT_FILE||'../standby-perf14/cache/poll-draft-18782.json';
  const draft=JSON.parse(fs.readFileSync(draftFile)).drafts.local;
  assert.equal(draft.options.length,8);
  if(edge){
    assert(!await get('version').catch(()=>false));
    const profile=path.resolve(out+'-edge-'+Date.now());
    child=spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',['--headless=new','--ignore-gpu-blocklist',
      '--enable-gpu-rasterization','--disable-gpu-vsync','--disable-frame-rate-limit','--no-first-run','--disable-extensions',
      '--hide-scrollbars','--disable-renderer-backgrounding','--disable-background-timer-throttling','--autoplay-policy=no-user-gesture-required',
      '--remote-debugging-port=18786','--user-data-dir='+profile,'--window-size=2560,1440','about:blank'],{stdio:'ignore',windowsHide:true});
    console.log('Edge PID',child.pid);fs.writeFileSync(out+'.pid',String(child.pid));
  }
  const v=await until(()=>get('version').catch(()=>null),'CDP',22);
  const tab=(await get('list')).find(t=>t.type==='page'&&(edge?t.url==='about:blank':t.url===base+'/cache/a37/wait.html?everyone=1'||t.url===base+'/lobby-qa.html?everyone=1&xmas=0&relay=127.0.0.1:18781&bridge=0&flybridge=127.0.0.1:18783&ctl=0&director=0&fit=cover'));
  assert(tab,'isolated QA tab');
  browser=await rpc(v.webSocketDebuggerUrl,handler);
  p=await rpc(tab.webSocketDebuggerUrl,handler);
  if(edge)await p.call('Emulation.setDeviceMetricsOverride',{width:2560,height:1440,deviceScaleFactor:1,mobile:false});
  for(const domain of ['Runtime','DOM','Page'])await p.call(domain+'.enable');
  await p.call('Performance.enable',{timeDomain:'timeTicks'});
  await p.call('Fetch.enable',{patterns:[{urlPattern:base+'/'+pageName+'*',resourceType:'Document'}]});
  assert((await fetch(base+'/dd/draft',{method:'POST',headers:{'content-type':'application/json','x-dd-draft':'1'},body:JSON.stringify(draft)})).ok);
  if(!qa&&arms[0]==='gl')await load(false);
  for(const [i,arm] of arms.entries()){
    if(i)await guard();
    if(i||!qa&&arms[0]==='gl')await p.call('LayerTree.disable');
    const gl=arm==='gl';
    // The busy visit closes the poll on the QA server. Restore it for each arm.
    if(phase4&&!event)for(const cmd of [{cmd:'director',on:false},{cmd:'wide'},{cmd:'pollscreen',on:true}]){
      assert((await fetch(base+'/ctl/cmd',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({page:'lobby',...cmd})})).ok);
    }
    await load(gl);
    if(phase4&&['qa-busy','qa-soak','qa-memory'].includes(label))await (await import('./glfloor-monitor.mjs')).monitor({
      p,browser,ev,state,sample,guard,label,gl,dir,errors,layers:()=>layers.length,traceEnd:()=>new Promise(r=>{complete=r})
    });
    else if(show)await (await import('./glfloor-show.mjs')).show({label,base,get,browser,p,ev,dir,errors,guard});
    else if(freeze)await compareQA(i);
    else if(picture)await stills(gl);
    else {
      const first=Number(process.env.A34_FIRST||1);
      assert(Number.isSafeInteger(first)&&first>=1);
      const tag='-'+(i+first)+'-'+arm;
      await timed(gl,tag);
      // Dedicated post-tour memory replay. Dumps can stall rendering.
      if((!stacks||!gl)&&process.env.A37_QUICK!=='1')await timed(gl,tag+'-tiles',true);
    }
  }
}catch(e){
  console.error(errors.slice(0,3),await state().catch(()=>null));throw e;
}finally{
  p?.close();
  if(child){
    await browser?.call('Browser.close').catch(()=>{});
    await until(()=>child.exitCode!==null,'Edge exit',12).catch(()=>{if(child.exitCode===null)child.kill()});
  }
  browser?.close();
}
