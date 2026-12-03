// Job 17. Run against the isolated portable collection and bridge; local output only.
import assert from 'node:assert/strict';
import { execFileSync, spawn } from 'node:child_process';
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
import { createInterface } from 'node:readline';
import { setTimeout as sleep } from 'node:timers/promises';
import { gzipSync } from 'node:zlib';
import path from 'node:path';

const [label, mode, sequence] = process.argv.slice(2);
assert(/^[a-z0-9-]+$/.test(label) && ['30', '60', 'edge'].includes(mode));
assert(/^[AB]+$/.test(sequence));
const out = 'roxy3d/qa-night/a17';
const profile = label.startsWith('trace-');
const sliceTest = label.includes('slices');
const snapshotDir = '../standby-cpu/roxy3d/tools';
const portablePid = Number(readFileSync(path.join(out, 'portable.pid'), 'utf8').trim());
const auditPath = path.join(out, label + '.json');
assert(!existsSync(auditPath), 'Measurement already exists');
const scenes = { lobby: 'DinkDonk Lobby', auditorium: 'DinkDonk Cinema' };
const inputs = { lobby: 'Browser', auditorium: 'Browser 3' };
const root = 'http://127.0.0.1:18780';
const targetList = async () => (await fetch('http://127.0.0.1:18783/json')).json();
const sockets = [], children = [], visits = [], errors = [];
let traceEvents = [], completeTrace, messages = 0;
const traceDone = m => {
  if (m.method === 'Tracing.dataCollected') for (const e of m.params.value) traceEvents.push(e);
  if (m.method === 'Tracing.tracingComplete') completeTrace();
};

async function connect(url, obs = false, onEvent = () => {}) {
  const ws = new WebSocket(url), pending = new Map();
  sockets.push(ws);
  let serial = 0;
  await new Promise((resolve, reject) => {
    const timer = setTimeout(() => reject(Error('Connection timed out')), 8000);
    const ready = () => { clearTimeout(timer); resolve(); };
    ws.onerror = () => { clearTimeout(timer); reject(Error('Connection failed')); };
    ws.onopen = () => { if (!obs) ready(); };
    ws.onmessage = ({ data }) => {
      const m = JSON.parse(data);
      if (obs && m.op === 0) {
        assert(!m.d.authentication, 'Expected the isolated portable QA socket');
        ws.send(JSON.stringify({op: 1, d: {rpcVersion: 1, eventSubscriptions: 0}}));
      }
      if (obs && m.op === 2) ready();
      const id = obs ? m.d?.requestId : m.id;
      const req = pending.get(id);
      if (!req) return onEvent(m);
      clearTimeout(req.timer);
      pending.delete(id);
      if (m.error || (obs && !m.d.requestStatus.result)) req.reject(Error(req.method + ': ' + (m.error?.message || m.d.requestStatus.comment)));
      else req.resolve((obs ? m.d.responseData : m.result) ?? {});
    };
  });
  return (method, params = {}) => new Promise((resolve, reject) => {
    const id = obs ? String(++serial) : ++serial;
    const timer = setTimeout(() => { pending.delete(id); reject(Error(method + ' timeout')); }, 12000);
    pending.set(id, {resolve, reject, timer, method});
    ws.send(JSON.stringify(obs ? {op: 6, d: {requestType: method, requestData: params, requestId: id}} : {id, method, params}));
  });
}

async function post(url, body = {}) {
  const r = await fetch(url, {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(body), signal: AbortSignal.timeout(6000)});
  assert(r.ok, 'HTTP ' + r.status + ' on ' + url);
  return r.json();
}
const command = (page, cmd, options) => post(root + '/ctl/cmd', {page, cmd, ...options});
const bridge = route => post('http://127.0.0.1:18782/' + route);
const census = `({w:innerWidth,h:innerHeight,walkers:document.querySelectorAll('.w').length,
  seated:document.querySelectorAll('.w.sit').length,gl:!!document.querySelector('#stage.glroom'),
  hidden:document.hidden, pose:document.querySelector('#cam')?.style.transform})`;
const install = `(() => {
  if(window.a17) return;
  const a=window.a17={ticks:[],trace:false};
  function frame() {
    const now=performance.now();
    a.ticks.push(now);
    if(a.trace) console.timeStamp('A17-frame');
    if(a.ticks.length>16000) a.ticks.splice(0,8000);
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
})()`;
function gpuAvailable() {
  const board = readFileSync('../standby/WORKING-ON.md', 'utf8');
  assert(board.split(/\r?\n/).some(s => s.startsWith('Astra A17 TIMING')), 'Claim TIMING before running');
  const active = board.replace(/(?:; short headless checks marked 'headless' when running|no headless; waiting for Astra's timing)/g, '');
  assert(!active.split(/\r?\n/).some(s => !s.startsWith('Astra A17') && /headless/i.test(s)), 'Other headless claim');
  assert(!/blender\.exe/i.test(execFileSync('nvidia-smi', {encoding:'utf8', windowsHide:true})), 'Blender on GPU');
}
try {
  gpuAvailable();
  const obs = await connect('ws://127.0.0.1:18784', true);
  for (const which of ['Stream', 'Record']) assert.equal((await obs('Get' + which + 'Status')).outputActive, false);
  assert.equal((await obs('GetSceneCollectionList')).currentSceneCollectionName, 'A17');
  assert.equal((await obs('GetProfileList')).currentProfileName, 'A17');
  await obs('SetCurrentSceneTransition', {transitionName:'Cut'});
  const scene = room => obs('SetCurrentProgramScene', {sceneName:scenes[room]});
  const browser = await connect((await (await fetch('http://127.0.0.1:18783/json/version')).json()).webSocketDebuggerUrl, false, traceDone);
  const pages = {}, clients = {}, urls = {};
  const obsRate = mode === '30' ? 30 : 60;
  async function attach(room,url) {
    let target;
    for(let i=0;i<60&&!target;i++){
      target=(await targetList()).find(t=>t.url===url);
      if(!target)await sleep(250);
    }
    assert(target,'Missing '+room);
    const call = await connect(target.webSocketDebuggerUrl, false, m => {
      if (m.method === 'Runtime.exceptionThrown') errors.push([room,m.params.exceptionDetails.text]);
      if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') errors.push([room,'console.error',m.params.args[0]?.value]);
    });
    clients[room] = call;
    await call('Runtime.enable');
    pages[room] = async expression => {
      const v = await call('Runtime.evaluate', {expression,returnByValue:true});
      assert(!v.exceptionDetails, JSON.stringify(v.exceptionDetails));
      return v.result.value;
    };
    await pages[room](install);
  }
  for (const [room,inputName] of Object.entries(inputs)) {
    const {inputSettings:s} = await obs('GetInputSettings', {inputName});
    const u=new URL(s.url);
    assert(u.origin===root && [room+'.html',room+'-qa.html'].includes(u.pathname.slice(1)) && u.searchParams.get('everyone')==='1' && s.width===2560 && s.height===1440);
    u.pathname='/'+room+'.html';u.searchParams.delete('a17');u.searchParams.delete('sample');
    urls[room]=u.href;
    if (s.fps_custom !== (mode==='30') || s.fps !== obsRate || u.href!==s.url) {
      await obs('SetInputSettings', {inputName,inputSettings:{url:u.href,fps_custom:mode==='30',fps:obsRate}});
      await sleep(1200);
    }
    await scene(room);
    await attach(room,u.href);
    await command(room,'director',{on:false});
    await command(room,'wide');
  }
  await command('auditorium','phase',{value:'seating'});
  for (let i=0;;i++) {
    const c=await pages.auditorium(census);
    if(c.gl && c.seated>=100) break;
    assert(i<100, 'Full WebGL auditorium unavailable: '+JSON.stringify(c));
    await sleep(1000);
  }
  const relay=new WebSocket('ws://127.0.0.1:18781/__dgg_chat_ws');
  sockets.push(relay);
  relay.onmessage=({data})=>{if(typeof data==='string' && data.startsWith('MSG ')) messages++;};
  const ps = spawn('powershell',['-NoProfile','-ExecutionPolicy','Bypass','-File',snapshotDir+'/cpu-snapshot.ps1',String(portablePid)],{windowsHide:true,stdio:['pipe','pipe','inherit']});
  children.push(ps);
  const lines=createInterface({input:ps.stdout})[Symbol.asyncIterator]();
  const snap=async()=>{ps.stdin.write('s\n');const row=await lines.next();assert(!row.done);return JSON.parse(row.value);};
  await snap();
  if(label.includes('stress')) children.push(spawn(process.execPath,[snapshotDir+'/cpu-stress.mjs'],{windowsHide:true,stdio:'ignore'}));
  const hostCpu = async (b=browser) => (await b('SystemInfo.getProcessInfo')).processInfo.filter(p=>p.id!==portablePid && p.type!=='browser');
  if(profile) {
    const python=process.env.QA_PYTHON || path.join(process.env.USERPROFILE,'.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe');
    const sample=spawn(python,['roxy3d/tools/lobby-return-cpu.py',path.join(out,'thread-names.json'),path.join(out,label+'-cpu.jsonl')],{windowsHide:true,stdio:['pipe','pipe','inherit']});
    children.push(sample);
    const ready=await createInterface({input:sample.stdout})[Symbol.asyncIterator]().next();
    assert.equal(ready.value,'ready','CPU sampler unavailable');
  }
  const cpuPerFrame = (a,b,n) => b.reduce((sum,p)=>sum+Math.max(0,p.cpuTime-(a.find(old=>old.id===p.id)?.cpuTime??p.cpuTime)),0)*1000/n;
  const edge={};
  if(mode==='edge') {
    const edgeExe=path.join(process.env['ProgramFiles(x86)'],'Microsoft/Edge/Application/msedge.exe');
    const userData=path.join(readFileSync(path.join(out,'backup-path.txt'),'utf8').trim(),'edge-'+label);
    children.push(spawn(edgeExe,['--headless=new','--enable-gpu-rasterization','--disable-gpu-vsync','--disable-frame-rate-limit','--disable-renderer-backgrounding','--autoplay-policy=no-user-gesture-required','--no-first-run','--remote-debugging-port=18785','--user-data-dir='+userData,'about:blank'],{windowsHide:true,stdio:'ignore'}));
    const endpoint='http://127.0.0.1:18785';
    const get=async route=>(await fetch(endpoint+route)).json();
    let version;
    for(let i=0;i<60&&!version;i++){version=await get('/json/version').catch(()=>null);if(!version)await sleep(250);}
    assert(version,'Uncapped browser failed to start');
    edge.browser=await connect(version.webSocketDebuggerUrl);
    assert(!/swiftshader|basic render/i.test((await edge.browser('SystemInfo.getInfo')).gpu.auxAttributes.glRenderer));
    for (const room of Object.keys(inputs)) {
      const url=new URL(await pages[room]('location.href'));url.searchParams.set('bridge','0');
      const {targetId}=await edge.browser('Target.createTarget',{url:url.href});
      const t=(await get('/json/list')).find(v=>v.id===targetId);
      const call=await connect(t.webSocketDebuggerUrl);
      await call('Emulation.setDeviceMetricsOverride',{width:2560,height:1440,deviceScaleFactor:1,mobile:false});
      const ev=async expression=>(await call('Runtime.evaluate',{expression,returnByValue:true})).result.value;
      edge[room]={call,ev};
      for(let i=0;;i++){const c=await ev(census);if(c?.walkers && (room==='lobby'||(c.gl&&c.seated>=100)))break;assert(i<90,'Uncapped room unavailable');await sleep(1000);}
      await ev(install);
    }
  }
  await scene('lobby');
  await sleep(1500);
  const L=expression=>pages.lobby(expression);
  async function motion(room,action) {
    const ev=pages[room], e=edge[room];
    const cpu=await hostCpu(), t=await ev('performance.now()');
    const ec=e && await hostCpu(edge.browser), et=e && await e.ev('performance.now()');
    await action();
    await sleep(2500);
    async function read(get,before,at,clock) {
      const end=await get('performance.now()'), after=await hostCpu(clock);
      const ticks=await get('a17.ticks.filter(t=>t>='+at+'&&t<='+end+')');
      assert(ticks.length>3,'Missing movement frames');
      return {fps:ticks.length*1000/(end-at),cpu:cpuPerFrame(before,after,ticks.length),
        worst:Math.max(...ticks.slice(1).map((v,i)=>v-ticks[i]))};
    }
    return {obs:await read(ev,cpu,t,browser),edge:e && await read(e.ev,ec,et,edge.browser)};
  }
  for (const [index,arm] of [...sequence].entries()) {
    gpuAvailable();
    let backing;
    if(sliceTest) {
      const url=new URL(urls.lobby);
      url.pathname='/lobby-qa.html';
      url.searchParams.set('sample',label+'-'+index);
      if(arm==='B') url.searchParams.set('a17','slices');
      await obs('SetInputSettings',{inputName:inputs.lobby,inputSettings:{url:url.href}});
      await scene('lobby');
      await attach('lobby',url.href);
      if(edge.browser) {
        const eu=new URL(url);eu.searchParams.set('bridge','0');
        await edge.lobby.call('Page.bringToFront');
        await edge.lobby.call('Page.navigate',{url:eu.href});
      }
      await sleep(6000);
      const info=`(()=>{const a=[...document.querySelectorAll('canvas[data-retained-slice]')];return {n:a.length,bytes:a.reduce((sum,c)=>sum+c.width*c.height*4,0),ready:!!document.querySelector('#bgimg')?.naturalWidth,walkers:document.querySelectorAll('.w').length}})()`;
      for(let i=0;;i++){backing=await L(info);if(backing?.ready&&backing.walkers>0&&(arm==='A'||backing.n>20))break;assert(i<60,'Slice backing not ready');await sleep(500);}
      assert(arm==='B'||backing.n===0);
      if(edge.browser){
        for(let i=0;;i++){const b=await edge.lobby.ev(info);if(b?.ready && b.walkers && (arm==='A'||b.n>20))break;assert(i<60,'Uncapped slices not ready');await sleep(500);}
        await edge.lobby.ev(install);
      }
      await command('lobby','director',{on:false});await command('lobby','wide');
    }
    await scene('auditorium');
    if(edge.browser) await edge.auditorium.call('Page.bringToFront');
    const visit={arm,index,mode,backing};
    const offAt=performance.now();
    if(sliceTest && !profile) {
      await sleep(2100);
      visit.fadeDown=await motion('auditorium',async()=>{
        await command('auditorium','phase',{value:'dim'});
        await command('auditorium','zoom',{value:2.6});await command('auditorium','random');
      });
      await sleep(4000);
      visit.fadeUp=await motion('auditorium',async()=>{
        await command('auditorium','phase',{value:'seating'});await command('auditorium','wide');
      });
    } else if(!profile) {
      await command('auditorium','phase',{value:index%2?'dim':'seating'});
      await command('auditorium','zoom',{value:2.6});
      await command('auditorium','random');
    }
    await sleep(Math.max(0,20500-(performance.now()-offAt)));
    assert(await L('document.hidden'), 'Lobby already visible before return');
    const warm=arm==='B'&&!sliceTest;
    async function burst(action, mark) {
      if (profile) {
        traceEvents=[];
        await browser('Tracing.start',{categories:'devtools.timeline,blink.user_timing,cc,gpu,viz,toplevel,benchmark,disabled-by-default-devtools.timeline',transferMode:'ReportEvents'});
        await L('a17.trace=true');
      }
      const pre=await snap();
      const [start,wall]=await L("(console.timeStamp('A17-start'),[performance.now(),Date.now()])");
      await action();
      await sleep(2050);
      const end=await L("(console.timeStamp('A17-end'),performance.now())");
      const post=await snap();
      const ticks=await L('a17.ticks.filter(t=>t>='+start+' && t<='+end+')');
      assert(ticks.length>5,'Few lobby frames during '+mark);
      const gaps=ticks.map((v,i)=>v-(i?ticks[i-1]:start));
      const longest=Math.max(...gaps);
      visit[mark]={start,end,wall,first:gaps[0],longest,from:gaps.indexOf(longest)-1,ticks,pre,post};
      if(profile) {
        const done=new Promise(resolve=>{completeTrace=resolve});
        await browser('Tracing.end');await done;
        await L('a17.trace=false');
        writeFileSync(path.join(out,`${label}-${index}-${mark}.json.gz`),gzipSync(JSON.stringify(traceEvents)));
        traceEvents=[];
      }
    }
    const audStart=await pages.auditorium('performance.now()'), audCpu=await hostCpu();
    if (warm) {
      let warmedAt;
      await burst(async()=>{assert.equal((await bridge('warm-lobby')).warmed,inputs.lobby);warmedAt=performance.now();
        if(edge.browser) await edge.lobby.call('Page.bringToFront');
      },'warm');
      assert(!(await L('document.hidden')),'Warm-up did not activate lobby');
      await sleep(Math.max(0,5000-(performance.now()-warmedAt)));
    } else await sleep(5000);
    const audEnd=await pages.auditorium('performance.now()');
    const audFrames=await pages.auditorium('a17.ticks.filter(t=>t>='+audStart+'&&t<='+audEnd+')');
    visit.beforeCutAud={fps:audFrames.length*1000/(audEnd-audStart),cpuMsPerFrame:cpuPerFrame(audCpu,await hostCpu(),audFrames.length),
      longest:Math.max(...audFrames.slice(1).map((t,i)=>t-audFrames[i]))};
    if(edge.browser){visit.edgeAt=await edge.lobby.ev('performance.now()');await edge.lobby.call('Page.bringToFront');}
    await burst(warm?()=>bridge('cut-to-lobby'):()=>scene('lobby'),'cut');
    assert.equal((await obs('GetCurrentProgramScene')).currentProgramSceneName, scenes.lobby);
    if(edge.browser){const at=visit.edgeAt;const ticks=await edge.lobby.ev('a17.ticks.filter(t=>t>='+at+'&&t<='+ (at+2050)+')');assert(ticks.length>5);visit.edgeCut=Math.max(...ticks.map((v,i)=>v-(i?ticks[i-1]:at)));}
    const beginCpu=await hostCpu(), t0=await L('performance.now()');
    const edgeCpu=edge.browser&&await hostCpu(edge.browser), et=edge.browser&&await edge.lobby.ev('performance.now()');
    await sleep(3000);
    const t1=await L('performance.now()'), endCpu=await hostCpu();
    const n=await L('a17.ticks.filter(t=>t>='+t0+' && t<='+t1+').length');
    visit.fps=n*1000/(t1-t0);
    visit.cpuMsPerFrame=cpuPerFrame(beginCpu,endCpu,n);
    if(edge.browser){const stop=await edge.lobby.ev('performance.now()');const frames=await edge.lobby.ev('a17.ticks.filter(t=>t>='+et+'&&t<='+stop+').length');visit.edgeFps=frames*1000/(stop-et);visit.edgeCpu=cpuPerFrame(edgeCpu,await hostCpu(edge.browser),frames);}
    if(sliceTest && !profile) {
      visit.zoomIn=await motion('lobby',async()=>{
        await command('lobby','zoom',{value:2.6});await command('lobby','pollzoom');
      });
      visit.zoomOut=await motion('lobby',()=>command('lobby','wide'));
    }
    if(!profile && index<2) {
      for(const framing of ['wide','close']){
        if(framing==='close'){await command('lobby','zoom',{value:2.6});await command('lobby','pollzoom');await sleep(2300);}
        (visit.picturePoses??={})[framing]=await L("getComputedStyle(document.querySelector('#cam')).transform");
        const picture=await clients.lobby('Page.captureScreenshot',{format:'jpeg',quality:90});
        writeFileSync(path.join(out,label+'-'+arm+'-'+framing+'.jpg'),Buffer.from(picture.data,'base64'));
      }
      await command('lobby','wide');
    }
    visit.lobby=await L(census);
    visit.auditorium=await pages.auditorium(census);
    assert(!visit.lobby.hidden && visit.lobby.walkers && visit.auditorium.gl);
    if(sliceTest && arm==='B' && index===1) {
      for (const pose of ['wide','close']) {
        if(pose==='close'){await command('lobby','zoom',{value:2.6});await command('lobby','pollzoom');await sleep(2500);}
        const c=clients.lobby;
        // These captures happen after the timing window; both presenters use the same live scene.
        await L("window.a17.pausedVideos=[...document.querySelectorAll('video')].filter(v=>!v.paused);a17.pausedVideos.forEach(v=>v.pause());a17.animations=document.getAnimations().filter(a=>a.playState==='running');a17.animations.forEach(a=>a.pause())");
        await L('a17.holdPicture=true');
        try {
          await L("a17.pairs=[...document.querySelectorAll('canvas[data-retained-slice]')].map(c=>[c,c.qaSourceImage]);void document.body.offsetWidth");
          for(const display of ['canvas','image','canvas-repeat']){
            if(display==='image')await L("a17.pairs.forEach(([c,i])=>c.replaceWith(i));void document.body.offsetWidth");
            if(display==='canvas-repeat')await L("a17.pairs.forEach(([c,i])=>i.replaceWith(c));void document.body.offsetWidth");
            const shot=await c('Page.captureScreenshot',{format:'png'});
            writeFileSync(path.join(out,label+'-'+pose+'-'+display+'.png'),Buffer.from(shot.data,'base64'));
          }
        } finally {
          await L("a17.pairs?.forEach(([c,i])=>{if(i.isConnected)i.replaceWith(c)});a17.animations.forEach(a=>a.play());a17.pausedVideos.forEach(v=>v.play().catch(()=>{}))");
          await L('a17.holdPicture=false');
        }
      }
      await command('lobby','wide');
    }
    visits.push(visit);
    writeFileSync(auditPath,JSON.stringify({label,mode,messages,errors,visits}));
    console.log(arm, 'cut', visit.cut.longest.toFixed(1), 'warm',visit.warm?.longest.toFixed(1),'fps',visit.fps.toFixed(1));
  }
  assert(messages>0 && !errors.length,'Check real chat / console');
  if(edge.browser) await edge.browser('Browser.close').catch(()=>{});
} finally {
  for(const s of sockets) s.close();
  for(const p of children) {if(p.stdin)p.stdin.end();if(p.exitCode===null)p.kill();}
}
