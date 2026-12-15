// Job 37. Only the isolated headless Edge profile and the A37 portable collection.
// All rehearsal commands go to the local QA room. No named chatters or votes are generated.
import {spawn,execFileSync} from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import http from 'node:http';
import assert from 'node:assert/strict';
import {rpc,sleep,until} from './walker-audit-cdp.mjs';
const [mode,...names]=process.argv.slice(2);
assert(['panel','rain','events','cloud','flight','fallback','package','pictures'].includes(mode));
const obs=['events','cloud','flight'].includes(mode),rain=mode==='rain'||mode==='cloud',zip=mode==='package';
const candidate=process.env.A37_CANDIDATE==='1'&&!zip;
const entry=candidate?'lobby-gl-candidate':zip?'lobby':'lobby-qa';
const gl=candidate?'':'&glroom=1';
const base='http://127.0.0.1:'+(zip?18784:18782),root='cache/a37/',rec=root+'obs/recordings/';
const get=async (port,what='list')=>(await fetch('http://127.0.0.1:'+port+'/json/'+what,{signal:AbortSignal.timeout(2500)})).json();
const json=async url=>(await fetch(base+url)).json();
const command=async c=>assert((await fetch(base+'/ctl/cmd',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({page:'lobby',...c})})).ok);
const cfg=(key,value,page='lobby')=>command({page,cmd:'setting',key,value});
const info=(...args)=>console.log('QA37',...args);
function guard(){
  const lines=fs.readFileSync('../standby/WORKING-ON.md','utf8').split('\n');
  assert(lines.some(s=>s.startsWith('Codex job 37')&&s.includes('TIMING')));
  assert(!lines.some(s=>!s.startsWith('Codex job 37')&&/headless|TIMING/i.test(s)));
  const check=(cmd,args)=>execFileSync(cmd,args,{encoding:'utf8',windowsHide:true});
  assert(!/blender\.exe/i.test(check('nvidia-smi',[])));
  const used=Number(check('bash',['roxy3d/tools/codex-usage.sh']).match(/weekly used: ([\d.]+)%/)?.[1]);
  info('weekly',used);assert(used<75);
}
const url=(room,more='')=>base+'/'+room+'.html?everyone=1&relay=127.0.0.1:18781&bridge=0&flybridge=127.0.0.1:18783&ctl=1&director=0&fit=cover'+(rain?'&xmas=0':'')+more;
const clients=[],errors=[],fallbacks=[];
let browser,child,bridge,room,panel,ev,desk,hub;
async function attach(tab){
  const c=await rpc(tab.webSocketDebuggerUrl,m=>{
    const a=m.params;
    if(m.method==='Fetch.requestPaused')c.call('Fetch.fulfillRequest',{requestId:a.requestId,responseCode:200,
      responseHeaders:[{name:'Content-Type',value:'text/javascript'}],body:Buffer.from(c.limit).toString('base64')});
    if(m.method==='Runtime.exceptionThrown')errors.push(a.exceptionDetails.exception?.description||a.exceptionDetails.text);
    if(m.method==='Runtime.consoleAPICalled'){
      const message=a.args.map(x=>x.value??x.description).join(' ');
      if(a.type==='error')errors.push(message);
      if(message.includes('HTML fallback'))fallbacks.push(message);
    }
  });
  clients.push(c);
  await c.call('Page.enable');
  await c.call('Runtime.enable');
  await c.call('Network.enable');
  await c.call('Network.setBlockedURLs',{urls:['*:18770/*','*:18765/*','*:18790/*']});
  c.eval=async expression=>{
    const r=await c.call('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});
    if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description||r.exceptionDetails.text);
    return r.result.value;
  };
  return c;
}
async function tab(){
  const {targetId}=await browser.call('Target.createTarget',{url:'about:blank',background:true});
  return attach(await until(async()=>(await get(18786)).find(t=>t.id===targetId),'new QA tab',12));
}
const shot=async(name,c=room)=>{
  const {data}=await c.call('Page.captureScreenshot',{format:'png',fromSurface:true});
  fs.writeFileSync(root+name+'.png',Buffer.from(data,'base64'));
};
const watch=async (expr,label,seconds=25,c=room)=>until(()=>c.eval(expr).catch(()=>false),label,seconds);
const view='window.__glLobby2 && __glLobby2.stats()';
const seated='window.DD_AUD?.figures().filter(w=>w.back&&w.alpha>.1).length';
const look='document.getElementById("stage")?.dataset.cinemaFilter';
async function live(c,html=false){
  await watch('window.Cinema?.room?.live && '+(html?'!window.__glLobby2 && document.querySelectorAll(".w").length>9':'window.__glLobby2?.stats().people>9 && __glLobby2.stats().draws>20'),'real chat '+(html?'HTML':'GL'),80,c);
}
async function setup(){
  guard();assert(!await get(18786).catch(()=>false));
  child=spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',[
    '--headless=new','--ignore-gpu-blocklist','--enable-gpu-rasterization','--no-first-run','--disable-extensions',
    '--disable-renderer-backgrounding','--disable-background-timer-throttling','--disable-backgrounding-occluded-windows',
    '--autoplay-policy=no-user-gesture-required','--remote-debugging-port=18786','--window-size=1920,1080',
    '--user-data-dir='+path.resolve(root+mode+'-edge-'+Date.now()),'about:blank'],{stdio:'ignore',windowsHide:true});
  info('Edge PID',child.pid);
  browser=await rpc((await until(()=>get(18786,'version').catch(()=>false),'edge',20)).webSocketDebuggerUrl);
  const first=await attach((await get(18786)).find(x=>x.type==='page'&&x.url==='about:blank'));
  if(!zip){
    for(const c of [{cmd:'director',on:false},{cmd:'wide'},{cmd:'pollscreen',on:false}])await command(c);
    for(const k of ['timedEvents','filterDirector'])await cfg(k,false);
    await cfg('cinemaFilter','off');
    if(!obs&&!zip)await cfg('filterDirector',false,'auditorium');
  }
  if(obs){
    const src=(await get(18789)).find(t=>t.url===base+'/cache/a37/wait.html?everyone=1');
    assert(src,'A37 ready page');room=await attach(src);
    panel=first;
  }else{
    room=first;await room.call('Emulation.setDeviceMetricsOverride',{width:1920,height:1080,deviceScaleFactor:1,mobile:false});
  }
  ev=room.eval;
  if(mode==='fallback')return;
  await room.call('Page.navigate',{url:url(entry,gl)});
  await live(room);
  const s=await ev(view);info('live',mode,s.people,s.ready,s.scenery.posters);
  if(zip||mode==='pictures')return;
  panel??=await tab();desk=panel.eval;
  // Only for the disposable return cut. Block the real bridge on every target.
  const redirect=`
    const nativeFetch37=window.fetch;
    window.fetch=(u,o)=>nativeFetch37(typeof u==='string'?u.replace('http://127.0.0.1:18790/','http://127.0.0.1:18783/'):u,o);
  `;
  await panel.call('Page.navigate',{url:base+'/control-qa.html'});
  await watch('!document.querySelector("[data-event-controls=lobby] [data-run-event]")?.disabled && document.querySelector("[data-filter-room=lobby] select")?.options.length>=14','panel live',28,panel);
  if(mode==='flight')await desk(redirect+'void 0');
  if(!obs)await room.call('Page.bringToFront');
  await watch('window.cinemaEvents && !cinemaEvents.status().enabled','events manual');
}
const click=id=>desk(`(()=>{const b=document.getElementById('${id}');if(!b||b.disabled)throw Error('disabled ${id}');b.click();return true})()`);
async function scene(name){
  await click('pg-'+name);
  await watch("document.getElementById('page').value==='"+name+"'","panel "+name,8,panel);
}

async function panelTests(){
  await scene('auditorium');await scene('lobby');
  const status=async()=> (await json('/ctl/state')).screens.find(s=>s.page==='lobby'&&s.obs===false);
  const poll=on=>watch('__glLobby2.stats().pollOpen==='+on,'cloth '+on);
  const auto=async(on)=>{
    const then=await status();
    if(then.director.on!==on){
      await watch("document.getElementById('auto').classList.contains('on')==="+!on,'director button',10,panel);
      await click('auto');
      await until(async()=>(await status())?.director.on===on,'director '+on,12);
    }
  };
  const filter=async(name,value,c)=>{
    const field='[data-filter-room='+name+']';
    await watch('!document.querySelector("'+field+' fieldset").disabled','look ready',8,panel);
    await desk(`(()=>{const e=document.querySelector('${field} [data-filter-choice]');e.value='${value}';e.dispatchEvent(new Event('change'));return true})()`);
    await watch(look+"==='"+value+"' && !!document.querySelector('#stage').style.filter==="+(value!=='off'),name+' look '+value,8,c);
  };
  const setting=async(key,value)=>{
    const schema=(await json('/ctl/settings')).schema.lobby;
    const def=schema.find(d=>d.key===key);assert(def);
    const find=`[...document.querySelectorAll('#sets .lab')].find(x=>x.textContent===${JSON.stringify(def.label)})?.nextElementSibling?.firstElementChild`;
    await watch('!!('+find+')','setting '+key,12,panel);
    await desk(`(()=>{const e=${find};if(e.disabled)throw Error('disabled '+e.tagName);if(e.tagName==='BUTTON')e.click();else{e.value=${JSON.stringify(String(value))};e.dispatchEvent(new Event('change'))}return true})()`);
    await until(async()=>String((await status())?.settings[key]).toUpperCase()===String(value).toUpperCase(),key+'='+value,9);
  };
  await auto(false);
  await click('wide');
  for(const on of [true,false]){
    await desk(`(()=>{const e=document.querySelector('[data-timed-events=lobby]');if(e.checked!==${on})e.click();return true})()`);
    await watch('cinemaEvents.status().enabled==='+on,'auto events '+on);
    await watch("!document.querySelector('[data-timed-events=lobby]').disabled",'auto saved',8,panel);
  }
  info('scene + auto events');
  const hall=await tab();
  await hall.call('Page.navigate',{url:url('auditorium')});
  await watch('!!window.DD_AUD&&!!document.getElementById("stage")','hall page',55,hall);
  await filter('auditorium','4',hall);
  for(const option of rain?['3','off']:[...Array.from({length:13},(_,i)=>String(i)),'off']){
    await filter('lobby',option,room);
    assert(await hall.eval(look)==='4');
    assert(await ev("document.getElementById('stage').contains(document.getElementById('gl-walkers'))"));
  }
  if(!rain){
    const sel='[data-filter-room=lobby]';
    assert.equal(+await desk(`document.querySelector('${sel} [data-filter-seconds]').value`),30);
    await desk(`document.querySelector('${sel} [data-filter-auto]').click()`);
    await watch(look+"!=='off'",'first look');
    const before=await ev(look);
    await watch(look+"!=='"+before+"'",'30s filter change',38);
    assert.equal(await hall.eval(look),'4');
    await filter('lobby','off',room);
  }
  await filter('auditorium','off',hall);
  info('looks, independent rooms');
  guard();
  const old=(await status()).settings;
  for(const [key,values] of Object.entries({
    bubmode:rain?['leash']:['leash','stack','static'],bubstyle:rain?[2]:[0,1,2,3,4,5],
    ...rain?{morerain:[2],mist:[2]}:{
      bubbles:[9],widezoom:[1.1],seethru:[0.6],pollscreen:[!old.pollscreen],pollzoomx:[1.05],
      crowd:[16],quit:[.07],janitor:['3d','always','none'],janidle:[540],morerain:[2],moreraingain:[1.2],
      rainspeed:[1],rainfps:[30],weather:[2],mist:[2],mistgain:[1.2]
    },
    names:['recent','off','always'],marquee1:['NOW SHOWING'],marquee2:['SCREEN TWO']
  })){
    info('setting',key);for(const value of values)await setting(key,value);
    if(key==='marquee2')await shot(mode+'-marquee');
    if(!key.startsWith('marquee'))await cfg(key,null);
  }
  for(const k of ['marquee1','marquee2'])await cfg(k,null);
  info('bubble and name settings + marquee');
  const draft=JSON.parse(fs.readFileSync(process.env.A33_DRAFT_FILE||'../standby-perf14/cache/poll-draft-18782.json')).drafts.local;
  const post=async d=>assert((await fetch(base+'/dd/draft',{method:'POST',headers:{'content-type':'application/json','x-dd-draft':'1'},body:JSON.stringify(d)})).ok);
  await post(draft);
  await click('pollopen');await poll(true);
  await watch('document.querySelectorAll(".poll-render-picture:not(.gl-duplicate) .pscr-card").length>=14','draft cards');
  await click('pollzoom');await watch('DD_FLY.camera().spot?.poll','poll zoom');await sleep(3500);
  await shot(mode+'-poll');
  // Local draft state only. No vote or submission to dinkdonk.mov.
  await post({...draft,pollId:null,state:'open'});
  await watch('[...document.querySelectorAll(".poll-render-picture")].some(e=>e.textContent.includes("VOTE NOW"))','voting display',22);
  await shot(mode+'-vote');
  await click('wide');await click('pollclose');await poll(false);
  await post(draft);
  await auto(true);await auto(false);await click('wide');
  await click('random');await sleep(2500);
  await watch("Number(document.getElementById('cam').style.transform.split('scale(')[1]?.split(')')[0])>1.1",'follow',15);
  await click('wide');await sleep(3800);
  await shot(mode+'-wide');
  info('poll, voting display, camera',await ev('__glLobby2.stats().scenery.posters'));
}

const allEvents=[...fs.readFileSync('concepts/cinema-mods/events.html','utf8').matchAll(/lobby\.html\?everyone=1&amp;event=([a-z-]+)/g)].map(m=>m[1]);
async function record(key,fn){
  const flag=rec+'record.flag';
  assert(fs.existsSync(flag));
  const prior=new Set(fs.readdirSync(rec));
  const created=()=>fs.readdirSync(rec).find(f=>!prior.has(f)&&f.endsWith('.mkv'));
  const entry={key};
  fs.writeFileSync(flag,'on');
  try{
    await until(created,'recording file',15);
    const start=Date.now();
    const seconds=()=>+((Date.now()-start)/1000).toFixed(2);
    await sleep(2200);
    await fn(entry,seconds);
    await sleep(2400);
    assert(!errors.length,errors[0]);
    entry.ok=true;
  }finally{
    fs.writeFileSync(flag,'off');
    await sleep(3500);
    entry.file=created();
    fs.appendFileSync(root+'recordings.jsonl',JSON.stringify(entry)+'\n');
    info('clip',JSON.stringify(entry));
  }
}
async function events(){
  const controls='[data-event-controls=lobby]';
  const choices=await desk(`[...document.querySelectorAll('${controls} select option')].map(e=>e.value).filter(Boolean)`);
  assert.deepEqual([...choices].sort(),[...allEvents].sort());
  const failures=[];
  for(const key of names.length?names:rain?['cloud']:allEvents.concat('reeducate')){
    guard();
    const event=key==='cloud'?'yee-vs-pepe':key;
    assert(choices.includes(event)||key==='reeducate');
    await click('wide');await sleep(2500);
    try{
      const eligible="[...document.querySelectorAll('button')].find(x=>x.textContent==='Reeducate'&&!x.hidden&&!x.disabled)";
      if(key==='reeducate')await watch('!!'+eligible,'eligible Yee',190,panel);
      await record(key,async(out,seconds)=>{
        if(key==='reeducate'){
          await desk(eligible+'.click()');
          await watch("!!document.querySelector('.reedu-decay')",'reeducation',8);
          out.start=seconds();
          await watch("!!document.querySelector('.reedu-arrive')",'change',12);
          out.change=seconds();
          await watch("!document.querySelector('.reedu-arrive')",'return',16);
        }else{
          await desk(`(()=>{const g=document.querySelector('${controls}'),s=g.querySelector('select'),b=g.querySelector('[data-run-event]');
            s.value='${event}';s.dispatchEvent(new Event('change'));
            if(b.disabled||s.value!=='${event}')throw Error('cue unavailable');
            b.click();return true})()`);
          let peak=0,actors=0;
          await until(async()=>{
            const st=await ev(`(()=>{const s=cinemaEvents.status();return {cue:s.cue?.state,event:s.event,staging:s.staging,n:s.participants,actors:document.querySelectorAll('.gl-performer').length,why:s.lastEventStop?.cause}})()`);
            if(st.event===event){
              out.castAt??=seconds();
              if(!st.staging)out.start??=seconds();
              peak=Math.max(peak,st.n);actors=Math.max(actors,st.actors);
              return false;
            }
            if(st.cue==='finished'&&out.start)return true;
            if(seconds()>6&&['unavailable','interrupted'].includes(st.cue))throw Error(key+' '+st.cue+' '+st.why);
            return false;
          },key+' performance',key==='aristortle'?200:125);
          out.peakCast=peak;out.overlay=actors;
        }
        out.end=seconds();
        assert(await ev('!!window.__glLobby2 && !__glLobby2.stats().atlas.full'));
      });
    }catch(e){info('failed',key,e.message);failures.push(key);if(errors.length)throw e}
  }
  assert(!failures.length,'retry '+failures.join(' '));
}
async function fly(){
  const calls=[];
  bridge=http.createServer((req,res)=>{
    const what=req.url.slice(1);
    if(req.headers.origin!==base||!['warm-cinema','cut-to-cinema','warm-lobby','cut-to-lobby'].includes(what)){
      res.writeHead(403);res.end();return;
    }
    res.setHeader('Access-Control-Allow-Origin',base);
    res.setHeader('Access-Control-Allow-Methods','POST, OPTIONS');
    res.setHeader('Access-Control-Allow-Headers','Content-Type');
    if(req.method==='POST'){
      calls.push(what);
      if(what.startsWith('cut-to-'))fs.writeFileSync(rec+'cut.flag',what==='cut-to-cinema'?'A37 Auditorium':'DinkDonk Lobby');
    }
    res.end('{}');
  });
  await new Promise((ok,fail)=>bridge.once('error',fail).listen(18783,'127.0.0.1',ok));
  const src=await until(async()=>(await get(18789)).find(t=>t.url.startsWith(base+'/auditorium.html?')),'warm hall');
  const hall=await attach(src);
  await watch(seated+'>0','audience',90,hall);
  await record(candidate?'candidate-flight':'flight',async(out,seconds)=>{
    await click('fly');
    await watch('__glLobby2.stats().flying','flight start',60);
    out.start=seconds();
    const n=await ev('__glLobby2.stats().draws');
    assert(await ev("getComputedStyle(document.getElementById('gl-walkers')).display==='none'"));
    await sleep(1800);
    assert.equal(await ev('__glLobby2.stats().draws'),n);
    await until(()=>calls.includes('cut-to-cinema'),'outbound cut',82);
    out.cut=seconds();await sleep(4800);
    await scene('auditorium');await sleep(1000);await click('cutlobby');
    await sleep(1000);
    info('cut request',calls,await desk("document.getElementById('cutlobby').textContent"));
    await until(()=>calls.includes('cut-to-lobby'),'return cut',12);
    out.back=seconds();await sleep(3000);
    await watch('!__glLobby2.stats().flying && __glLobby2.stats().draws>'+n+' && __glLobby2.stats().ready>9','populated return',16);
    out.end=seconds();out.calls=calls;
  });
}

async function fallbacksTest(){
  // Inject faults in this one disposable page. Serve the same module except for its texture limit.
  const limit=fs.readFileSync('shared/gl-lobby-emotes.js','utf8').replace('const ATLAS = 4096','const ATLAS = 256');
  for(const test of ['unsupported','loss','overflow']){
    const count=fallbacks.length;
    let hook;
    if(test==='unsupported')hook=await room.call('Page.addScriptToEvaluateOnNewDocument',{source:`
      const old37=HTMLCanvasElement.prototype.getContext;
      HTMLCanvasElement.prototype.getContext=function(...a){
        return this.id==='gl-walkers'&&a[0]==='webgl2'?null:old37.apply(this,a);
      };`});
    if(test==='overflow'){
      room.limit=limit;
      await room.call('Network.setCacheDisabled',{cacheDisabled:true});
      await room.call('Fetch.enable',{patterns:[{urlPattern:base+'/shared/gl-lobby-emotes.js*'}]});
    }
    await room.call('Page.navigate',{url:url(entry,gl+'&test='+test)});
    if(test==='loss'){
      await live(room);
      info('peak prior to loss',await ev('__glLobby2.stats().people'));
      await ev("document.getElementById('gl-walkers').getContext('webgl2').getExtension('WEBGL_lose_context').loseContext()");
    }
    await watch("location.search.includes('test="+test+"') && location.search.includes('glroom=0')",'redirect '+test,55);
    await live(room,true);
    assert(fallbacks.length>count);
    info(test,fallbacks.at(-1),await ev("document.querySelectorAll('.w').length"));
    if(hook)await room.call('Page.removeScriptToEvaluateOnNewDocument',hook);
  }
  await shot('fallback');
}
async function smoke(){
  const hall=await tab();
  await hall.call('Page.navigate',{url:url('auditorium')});
  await watch(seated+'>0','fresh auditorium seated',150,hall);
  await shot('package-lobby');await shot('package-seats',hall);
  info('package',await ev('__glLobby2.stats().ready'),'lobby ready',await hall.eval(seated),'seated');
}
try{
  await setup();
  if(zip)await smoke();
  else if(mode==='flight')await fly();
  else if(obs)await events();
  else if(mode==='fallback')await fallbacksTest();
  else if(mode==='pictures'){
    for(const preset of ['off','5','11','12']){
      await cfg('cinemaFilter',preset);
      await watch(look+"==='"+preset+"'",'preset '+preset);
      await sleep(1000);
      await shot('look-'+preset);
    }
    await cfg('cinemaFilter','off');
  }
  else await panelTests();
  assert.equal(errors.length,0,errors[0]);
  info(mode,'OK');
}finally{
  if(mode==='panel'&&room)info('panel end',await room.eval("JSON.stringify([window.__glLobby2?.stats().pollOpen,window.DD_FLY?.camera().spot?.poll,document.getElementById('stage')?.dataset.cinemaFilter,document.getElementById('cam')?.style.transform])").catch(()=>null));
  if(errors.length)info('errors',errors.slice(0,3));
  bridge?.close();
  for(const c of clients)c.close();
  if(browser){
    await browser.call('Browser.close').catch(()=>{});
    browser.close();
  }
  if(child)await until(()=>child.exitCode!==null,'Edge shutdown',12).catch(()=>{if(child.exitCode===null)child.kill()});
}
