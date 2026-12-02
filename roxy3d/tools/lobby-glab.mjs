// From the experimental worktree: node roxy3d/tools/lobby-glab.mjs <output-directory>
// Uses only the A11 server, relay and an isolated headless Edge on the Astra ports.
import { spawn } from 'node:child_process';
import { mkdir, mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { resolve, join, dirname, basename } from 'node:path';
import { tmpdir } from 'node:os';
import { once } from 'node:events';
import { setTimeout as sleep } from 'node:timers/promises';
import net from 'node:net';

const costs=process.argv.includes('--costs');
const compareSurface=process.argv.includes('--compare-surface');
const uncapped=costs || process.argv.includes('--uncapped');
const smoke=process.argv.includes('--smoke');
const out = resolve(process.argv[2] || 'cache/a11');
await mkdir(out,{recursive:true});
const port = 18782;
const probe = net.createServer();
probe.listen(port,'127.0.0.1');
await once(probe,'listening');
await new Promise(r=>probe.close(r));
const profile = await mkdtemp(join(tmpdir(),'edge-lobby-glab-'));
const edge = spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', [
  '--headless=new','--ignore-gpu-blocklist','--enable-gpu-rasterization','--hide-scrollbars','--no-first-run',
  '--disable-renderer-backgrounding','--disable-background-timer-throttling','--disable-back-forward-cache',
  ...(uncapped ? ['--disable-gpu-vsync','--disable-frame-rate-limit','--autoplay-policy=no-user-gesture-required'] : []),
  ...(costs ? ['--enable-webgl-developer-extensions'] : []),
  '--remote-debugging-port='+port,'--user-data-dir='+profile,'about:blank'
], {stdio:['ignore','ignore','pipe'],windowsHide:true});
let diagnostics='';
edge.stderr.on('data', chunk=>{diagnostics=(diagnostics+chunk).slice(-2000);});
const ended = once(edge,'exit');
const evidence = {errors:[],failedResources:[],captures:{},liveSamples:{}};
let ws, session, closeBrowser, phase = 'startup';
try {
  let version;
  for (let i=0;i<100 && !version;i++) {
    if (edge.exitCode!==null) throw Error('Edge exited '+edge.exitCode+' '+diagnostics);
    await sleep(200);
    try { version=await (await fetch('http://127.0.0.1:'+port+'/json/version')).json(); } catch {}
  }
  if (!version) throw Error('Headless Edge did not expose CDP');
  ws = new WebSocket(version.webSocketDebuggerUrl);
  await new Promise((ok,fail)=>{ws.onopen=ok;ws.onerror=fail;});
  let id=0;
  const pending = new Map();
  let comparisonSource;
  ws.onmessage = ({data})=>{
    const m=JSON.parse(data);
    if (m.method==='Fetch.requestPaused' && comparisonSource) {
      send('Fetch.fulfillRequest',{requestId:m.params.requestId,responseCode:200,
        responseHeaders:[{name:'Content-Type',value:'text/javascript'}],body:comparisonSource},m.sessionId)
        .catch(e=>evidence.errors.push([phase,String(e)]));
    }
    if (m.id) { pending.get(m.id)?.(m); pending.delete(m.id); }
    if (m.method==='Runtime.exceptionThrown') evidence.errors.push([phase,m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text]);
    if (m.method==='Runtime.consoleAPICalled' && ['error','warning'].includes(m.params.type))
      evidence.errors.push([phase,m.params.type,m.params.args.map(a=>a.value ?? a.description).join(' ')]);
    if (m.method==='Log.entryAdded' && m.params.entry.level==='error')
      evidence.failedResources.push([phase,m.params.entry.url,m.params.entry.text]);
  };
  function send(method,params={},sessionId=session) {
    const n=++id;
    return new Promise((ok,fail)=>{
      const timer=setTimeout(()=>{pending.delete(n);fail(Error(method+' timeout'));},100000);
      pending.set(n,m=>{clearTimeout(timer);m.error?fail(Error(JSON.stringify(m.error))):ok(m.result);});
      ws.send(JSON.stringify({id:n,method,params,sessionId:sessionId || undefined}));
    });
  }
  const {targetInfos}=await send('Target.getTargets');
  closeBrowser=async ()=>{
    const {processInfo}=await send('SystemInfo.getProcessInfo',{},null);
    evidence.browserPids=processInfo.map(p=>p.id);
    await send('Browser.close',{},null);
  };
  const page=targetInfos.find(t=>t.type==='page');
  ({sessionId:session}=await send('Target.attachToTarget',{targetId:page.targetId,flatten:true}));
  const ev=async expression=>{
    const r=await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});
    if(r.exceptionDetails) throw Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text);
    return r.result.value;
  };
  const shot=async name=>{
    const {data}=await send('Page.captureScreenshot',{format:'png'});
    await writeFile(join(out,name+'.png'),Buffer.from(data,'base64'));
  };
  await send('Page.enable');
  await send('Runtime.enable');
  await send('Log.enable');
  await send('Emulation.setDeviceMetricsOverride',{width:1920,height:1080,deviceScaleFactor:1,mobile:false});
  const url = 'http://127.0.0.1:18781/lobby-qa.html?everyone=1&relay=127.0.0.1:18784&events=0&flybridge=127.0.0.1:18783';
  if (costs) {
    phase='profile';
    const {profileLobby}=await import('./lobby-costs.mjs');
    evidence.profile=await profileLobby({ev,send,url,out});
  } else if (uncapped) {
    phase='uncapped';
    const {runUncapped}=await import('./lobby-uncap.mjs');
    evidence.uncapped=await runUncapped({ev,send,url,gl:process.argv.includes('--gl')});
  } else if (process.argv.includes('--isolate') || compareSurface) {
    phase='frozen-layers';
    if (compareSurface) {
      // Change only the presenter's selection criterion on the same frozen
      // frame. The normal benchmark always loads the unmodified module.
      const source=await readFile(new URL('../../shared/gl-lobby.js',import.meta.url),'utf8');
      const target='out.coverage*out.activity*(out===primary';
      if (source.split(target).length!==2) throw Error('Cannot locate candidate surface selection');
      comparisonSource=Buffer.from(source.replace(target,
        '(window.referenceSelection ? out.batch.length : out.coverage*out.activity)*(out===primary')).toString('base64');
      await send('Fetch.enable',{patterns:[{urlPattern:'*/shared/gl-lobby.js'}]});
    }
    await send('Page.navigate',{url:url+'&glroom=1&glab=1'});
    for (let i=0;i<60;i++) {
      await sleep(500);
      if (await ev("window.DD_GLAB?.stats().walkers>15 && document.querySelector('#rain2').hasAttribute('data-gl-cover')")) break;
    }
    await sleep(12000);
    await ev('CinemaPageLook.update({filterDirector:false,cinemaFilter:"off"}); DD_GLAB.freeze(true)');
    const roster=await ev('JSON.stringify(DD_FLY.figures().map(w=>w.id))');
    for (const [view,camera] of [['wide',[960,540,1]],['close',[890,575,2.4]]]) {
      for (const [name,hidden] of [['all',[]],['no-rain',['rain2']],['no-video',['loop']],['neither',['rain2','loop']]]) {
        await ev(`for (const id of ['rain2','loop']) {
          const el=document.getElementById(id);
          el.dataset.testDisplay??=el.style.display;
          el.style.display=${JSON.stringify(hidden)}.includes(id) ? 'none' : el.dataset.testDisplay;
        }
        DD_GLAB.camera(${camera.join(',')}); DD_GLAB.view('dom');`);
        await sleep(350); await shot(view+'-'+name+'-dom');
        if (name==='all') { await sleep(400); await shot(view+'-all-aa'); }
        await ev("DD_GLAB.view('gl')"); await sleep(350); await shot(view+'-'+name+'-gl');
        if (compareSurface) {
          await ev(`window.referenceSelection=true; DD_GLAB.camera(${camera.join(',')})`);
          await sleep(350); await shot(view+'-reference-gl');
          await ev(`window.referenceSelection=false; DD_GLAB.camera(${camera.join(',')})`);
          await sleep(350); await shot(view+'-candidate-gl');
          evidence.captures[view]={stats:await ev('DD_GLAB.stats()')};
          if (!evidence.captures[view].stats.direct || !evidence.captures[view].stats.walkers)
            throw Error('Missing GL surface or crowd at '+view);
          break;
        }
      }
      if (await ev('JSON.stringify(DD_FLY.figures().map(w=>w.id))')!==roster) throw Error('Frozen roster changed');
    }
  } else if (smoke) {
    phase='features';
    await send('Page.navigate',{url:url+'&glroom=1&glab=1&mist=2'});
    for (let i=0;i<60;i++) {
      await sleep(500);
      if (await ev('window.DD_GLAB?.stats().direct && DD_GLAB.stats().walkers>0 && document.body.classList.contains("lobby-items-ready") && document.querySelector("#mist").hasAttribute("data-gl-cover")')) break;
    }
    evidence.features=await ev(`({
      mist:document.querySelector('#mist').hasAttribute('data-gl-cover'),
      rain:document.querySelector('#rain2').hasAttribute('data-gl-cover'),
      ready:DD_GLAB.stats().ready, walkers:DD_GLAB.stats().walkers
    })`);
    if (!evidence.features.mist || !evidence.features.rain) throw Error('Shared weather did not start');
    evidence.nativeLayers=await ev(`Object.fromEntries(['skyfx','lifefx','hang','fx'].map(id=>[id,
      [...document.getElementById(id).children].filter(e=>!e.classList.contains('gl-lobby-output') &&
        getComputedStyle(e).display!=='none' && getComputedStyle(e).opacity!=='0')
        .map(e=>[e.className,e.dataset.item,e.hasAttribute('data-gl-cover')])]))`);
    await ev('DD_GLAB.freeze(true)');
    evidence.doorPoses=[];
    for (const amount of [0,.5,1]) {
      await ev('DD_GLAB.frontDoorPose('+amount+')');
      const pose=await ev(`[...document.querySelectorAll('svg.frontdoor')].map(e=>({
        covered:e.hasAttribute('data-gl-cover'),path:e.firstElementChild.getAttribute('d')
      }))`);
      if (pose.length!==2 || pose.some(leaf=>!leaf.covered)) throw Error('Front door missing at '+amount);
      if (evidence.doorPoses.length && pose.some((leaf,i)=>leaf.path===evidence.doorPoses.at(-1)[i].path)) throw Error('Front door pose unchanged');
      evidence.doorPoses.push(pose);
    }
    await ev('DD_GLAB.frontDoorPose(null); DD_GLAB.freeze(false)');
    const draftUrl='http://127.0.0.1:18781/dd/draft.json';
    const originalOpen=!!(await (await fetch(draftUrl)).json()).screen?.open;
    const setPoll=async on=>{
      const response=await fetch('http://127.0.0.1:18781/ctl/cmd',{method:'POST',
        headers:{'content-type':'application/json'},body:JSON.stringify({cmd:'pollscreen',page:'lobby',on})});
      if (!response.ok) throw Error('Poll control '+response.status);
    };
    try {
      await setPoll(true);
      for (let i=0;i<30;i++) {
        await sleep(500);
        evidence.poll=await ev(`({
          panes:document.querySelectorAll('.poll-render-picture:not([hidden])').length,
          sheets:document.querySelectorAll('.poll-render-layer:not([hidden])[data-gl-cover]').length
        })`);
        if (evidence.poll.panes===4 && evidence.poll.sheets) break;
      }
      if (evidence.poll.panes!==4 || !evidence.poll.sheets) throw Error('Open poll failed');
      await shot('open-poll');
    } finally { await setPoll(originalOpen); }
    phase='context-loss';
    if (!await ev("DD_GLAB.stats().ready && document.querySelector('#stage').classList.contains('gl-lobby')")) throw Error('GL lost before intentional loss');
    await ev(`DD_GLAB.loseContext()`);
    await sleep(4000);
    evidence.fallback=await ev(`({
      dom:!document.querySelector('#stage').classList.contains('gl-lobby'),
      outputs:document.querySelectorAll('.gl-lobby-output').length,
      rain:getComputedStyle(document.querySelector('#rain2')).display,
      plate:document.querySelector('#bgimg').naturalWidth,
      walkers:document.querySelectorAll('.w').length
    })`);
    if (!evidence.fallback.dom || evidence.fallback.outputs || !evidence.fallback.plate || evidence.fallback.rain==='none') throw Error('Context fallback failed');
    phase='ordinary-context-loss';
    await send('Page.addScriptToEvaluateOnNewDocument',{source:`
      const getContext=OffscreenCanvas.prototype.getContext;
      OffscreenCanvas.prototype.getContext=function(type,...args) {
        const ctx=getContext.call(this,type,...args);
        if (type==='webgl2' && ctx) window.__testRoomContext=ctx;
        return ctx;
      };`});
    await send('Page.navigate',{url:url+'&glroom=1&mist=2'});
    for (let i=0;i<60;i++) {
      await sleep(500);
      if (await ev("!!window.__testRoomContext && !!document.querySelector('#rain2[data-gl-cover]') && !!document.querySelector('#mist[data-gl-cover]')")) break;
    }
    await ev("if (!document.querySelector('#stage.gl-lobby') || window.DD_GLAB) throw Error('Ordinary GL unavailable'); __testRoomContext.getExtension('WEBGL_lose_context').loseContext()");
    for (let i=0;i<45;i++) {
      await sleep(500);
      evidence.ordinaryFallback=await ev(`({
        dom:!document.querySelector('#stage.gl-lobby'), outputs:document.querySelectorAll('.gl-lobby-output').length,
        activeWeather:['mist','rain2'].filter(id=>{
          const cv=document.getElementById(id);
          if (cv._glWeather || getComputedStyle(cv).display==='none') return false;
          const ctx=cv.getContext('webgl');
          return ctx && ctx.getParameter(ctx.CURRENT_PROGRAM);
        }),
        plate:document.querySelector('#bgimg').naturalWidth,walkers:document.querySelectorAll('.w').length
      })`);
      const state=evidence.ordinaryFallback;
      if (state.dom && !state.outputs && state.activeWeather.length===2 && state.walkers && state.plate===3840) break;
      if (i===44) throw Error('Ordinary native weather failed to recover');
    }
  } else {
  phase='default';
  await send('Page.navigate',{url});
  await sleep(12000);
  evidence.defaultView=await ev('({glab:!!window.DD_GLAB,outputs:document.querySelectorAll(".gl-lobby-output").length,plate:document.querySelector("#bgimg").naturalWidth})');
  if (evidence.defaultView.glab || evidence.defaultView.outputs || !evidence.defaultView.plate) throw Error('Default native lobby failed');
  phase='gl-only';
  await send('Page.navigate',{url:url+'&glroom=1'});
  await sleep(12000);
  evidence.glOnly=await ev('({glab:!!window.DD_GLAB,visible:document.querySelector("#stage").classList.contains("gl-lobby"),outputs:document.querySelectorAll(".gl-lobby-output").length})');
  if (!evidence.glOnly.visible || !evidence.glOnly.outputs || evidence.glOnly.glab) throw Error('GL-only smoke failed');
  phase='gl';
  await send('Page.navigate',{url:url+'&glroom=1&glab=1'});
  for(let i=0;i<45;i++) {
    await sleep(2000);
    if(await ev('window.DD_GLAB?.stats().ready && DD_GLAB.stats().walkers>0 && DD_GLAB.stats().emotes>0')) break;
  }
  console.log('Warm lobby',await ev('window.DD_GLAB?.stats()'));
  for (const [name,cam] of [['close',[890,575,2.4]],['wide',[960,540,1]]]) {
    await ev('DD_GLAB.aim('+cam.join(',')+')');
    await sleep(12000);
    evidence.liveSamples[name]=await ev(`new Promise(resolve=>{
      const start=performance.now(), samples=[];
      let last;
      function sample() {
        const s=DD_GLAB.stats();
        if (last!==s.frame) samples.push([s.frame,s.ms,s.presenters,s.drawCalls,s.textureMiB,s.zoom,s.walkers]);
        last=s.frame;
        if (performance.now()-start>=60000) resolve(samples);
        else requestAnimationFrame(sample);
      }
      sample();
    })`);
  }
  await ev('CinemaPageLook.update({filterDirector:false,cinemaFilter:"off"}); DD_GLAB.freeze(true)');
  await sleep(500);
  const frozenRoster=await ev('JSON.stringify(DD_FLY.figures().map(w=>w.id))');
  for(const [name, camera] of [['wide',[960,540,1]],['close',[890,575,2.4]]]) {
    await ev('DD_GLAB.camera('+camera.join(',')+'); DD_GLAB.view("dom")');
    const stats=await ev('DD_GLAB.stats()');
    if(!stats.ready) throw Error('GL room unavailable: '+JSON.stringify(stats));

    await sleep(350);
    await shot(name+'-dom');
    await sleep(400);
    await shot(name+'-aa');
    await ev('DD_GLAB.view("gl")');
    await sleep(350);
    await shot(name+'-gl');
    if (await ev('JSON.stringify(DD_FLY.figures().map(w=>w.id))')!==frozenRoster) throw Error('Frozen roster changed');
    evidence.captures[name]={stats,room:await ev(`({
      camera:document.querySelector('#cam').style.transform,
      plate:document.querySelector('#bgimg').currentSrc.split('/').pop(),
      filter:document.querySelector('#stage').dataset.cinemaFilter,
      loop:document.querySelector('#loop').readyState,
      sheetPositions:[...document.querySelectorAll('.w [data-gl-cell]')].map(e=>{
        const cs=getComputedStyle(e);
        return [e.className,cs.backgroundPositionX,cs.backgroundPositionY];
      }),
      anchors:[...document.querySelectorAll('.w .em')].map(e=>{
        const r=e.getBoundingClientRect();
        return [e.firstElementChild?.className,r.x,r.y,r.width,r.height];
      }),
      textBodies:document.querySelectorAll('.w .em > .sb-emote-text').length,
      playing:document.querySelector('#stage').classList.contains('gl-lobby')
    })`)};

    console.log(name,JSON.stringify(stats));
  }
  await ev('DD_GLAB.freeze(false); DD_GLAB.view("gl")');
  if (process.argv.includes('--profile')) {
    await send('Profiler.enable'); await send('Profiler.start'); await sleep(6000);
    const {profile}=await send('Profiler.stop');
    await writeFile(join(out,'cpu.json'),JSON.stringify(profile));
  }
  }
} finally {
  if (closeBrowser && ws.readyState===WebSocket.OPEN) await closeBrowser().catch(()=>{});
  ws?.close();
  await Promise.race([ended,sleep(1500)]);
  if(edge.exitCode===null && edge.signalCode===null) edge.kill();
  await ended;
  await writeFile(join(out,'run.json'),JSON.stringify(evidence,null,2));
  if (dirname(profile)===resolve(tmpdir()) && /^edge-lobby-glab-[a-zA-Z0-9]+$/.test(basename(profile))) {
    await rm(profile,{recursive:true,force:true,maxRetries:4,retryDelay:200}).catch(()=>{});
  }
  console.log('Errors',evidence.errors);
}
