// Untimed A20 picture comparison. Use the isolated 18780 room and its real relay.
// node roxy3d/tools/walker-pictures.mjs [path to ffmpeg]
// With no encoder, the JPEG frames and ffconcat timestamps are left for encoding.
import assert from 'node:assert/strict';
import {execFileSync, spawn} from 'node:child_process';
import {existsSync, readFileSync, writeFileSync} from 'node:fs';
import path from 'node:path';
import {setTimeout as sleep} from 'node:timers/promises';

const out = 'roxy3d/qa-night/a20';
const privateDir = readFileSync(out + '/private.txt', 'utf8').trim();
const ffmpeg = process.argv[2];
if(ffmpeg)assert(existsSync(ffmpeg));
const root = 'http://127.0.0.1:18780';
const debug = 'http://127.0.0.1:18786';
const sockets = [];
const errors = [];
const pictures = [];
let target, browser, child;
let screencast;

async function connect(url) {
  const ws = new WebSocket(url);
  sockets.push(ws);
  await new Promise((ok, fail) => { ws.onopen = ok; ws.onerror = fail; });
  let serial = 0;
  const pending = new Map();
  ws.onmessage = ({data}) => {
    const m = JSON.parse(data);
    if (m.method === 'Page.screencastFrame') {
      ws.send(JSON.stringify({id: ++serial, method: 'Page.screencastFrameAck', params: {sessionId: m.params.sessionId}}));
      screencast?.push({time: m.params.metadata.timestamp, data: m.params.data});
    }
    if (m.method === 'Runtime.exceptionThrown') errors.push(m.params.exceptionDetails.text);
    const waiter = pending.get(m.id);
    if (waiter) { pending.delete(m.id); waiter(m); }
  };
  return (method, params = {}) => new Promise((ok, fail) => {
    const id = ++serial;
    const timer = setTimeout(() => { pending.delete(id); fail(Error(method + ' timeout')); }, 20000);
    pending.set(id, m => { clearTimeout(timer); if (m.error) fail(Error(m.error.message)); else ok(m.result); });
    ws.send(JSON.stringify({id, method, params}));
  });
}
async function ev(expression) {
  const m = await target('Runtime.evaluate', {expression, awaitPromise: true, returnByValue: true});
  assert(!m.exceptionDetails, m.exceptionDetails?.exception?.description);
  return m.result.value;
}
async function until(get, label, seconds = 65) {
  const end = Date.now() + seconds * 1000;
  do { const value = await get(); if (value) return value; await sleep(250); } while (Date.now() < end);
  throw Error('Timed out waiting for ' + label);
}
async function cmd(cmd, fields = {}) {
  const r = await fetch(root+'/ctl/cmd', {method:'POST', headers:{'content-type':'application/json'},
    body:JSON.stringify({page:'auditorium',cmd,...fields})});
  assert(r.ok);
}
const overlays = `(() => {
  function visible(sel) {return [...document.querySelectorAll(sel)].filter(e=>{
    const r=e.getBoundingClientRect();const s=getComputedStyle(e);
    return s.visibility==='visible' && Number(s.opacity)*Number(getComputedStyle(e.parentElement).opacity)>.12 &&
      r.width>0 && r.height>0 && r.right>0 && r.left<innerWidth && r.bottom>0 && r.top<innerHeight;
  }).length;}
  const emotes=[...document.querySelectorAll('#world .w .emote')];
  const animations=emotes.flatMap(e=>e.getAnimations({subtree:true}));
  return {zoom:DD_AUD.jan().cam,fade:Number(document.querySelector('#bg-dim')?.style.opacity || 0),
    seated:document.querySelectorAll('#world .w.sit').length,
    names:visible('#names .nm'),bubbles:visible('#bubbles .bub'),zzz:visible('#names .zz span'),
    exposed:emotes.filter(e=>getComputedStyle(e).visibility!=='hidden').length,
    paused:animations.filter(a=>a.playState==='paused').length,running:animations.filter(a=>a.playState==='running').length,
    mode:DD_WALK.mode,gl:document.querySelector('#stage').classList.contains('glroom')};
})()`;
async function still(arm, moment) {
  const state = await ev(overlays);
  const {data} = await target('Page.captureScreenshot', {format:'png'});
  writeFileSync(out+'/'+arm+'-'+moment+'.png', Buffer.from(data,'base64'));
  pictures.push({arm,moment,...state});
  console.log(arm,moment,JSON.stringify(state));
  assert(state.gl && state.mode===arm && state.seated>=100 && !state.exposed);
  if(moment==='fade')assert(state.fade>.1 && state.fade<.9,'Capture missed the light fade');
  if(moment==='close')assert(state.zoom[2]>=2.55,'Close capture missed the follow');
}
// Select an awake animated emote from the seeded audience. Both arms follow the same seat.
const choices = `(() => {
  const people=DD_AUD.figures();
  const rows=[];
  for(const name of new Set(people.map(p=>p.em))){
    for(const w of DD_GLAB.who(name)){
      const p=people.find(p=>p.key===w.key);
      if(!p?.back || p.asleep || !w.g || w.alpha<.98 || !(w.info?.frames?.length>1))continue;
      rows.push({key:w.key,em:name,frames:w.info.frames.length,x:w.g.x,y:w.g.y,
        width:w.emW,height:w.emH,visibleHeight:w.emH-w.g.hide});
    }
  }
  return rows.sort((a,b)=>b.width*b.visibleHeight-a.width*a.visibleHeight);
})()`;
async function clip(pick) {
  const frames = [];
  screencast = frames;
  await target('Page.startScreencast',{format:'jpeg',quality:92,maxWidth:1920,maxHeight:1080,everyNthFrame:1});
  await sleep(3300);
  await target('Page.stopScreencast');
  screencast = null;
  assert(frames.length>12 && frames.at(-1).time-frames[0].time>2.5);
  // Use captured timestamps to preserve real-time motion even when delivery jitters.
  const lines=['ffconcat version 1.0'];
  frames.forEach((f,i)=>{
    const name='emote-frame-'+String(i).padStart(4,'0')+'.jpg';
    writeFileSync(path.join(out,name),Buffer.from(f.data,'base64'));
    lines.push("file '"+name+"'");
    if(i+1<frames.length)lines.push('duration '+Math.max(.001,frames[i+1].time-f.time).toFixed(6));
  });
  writeFileSync(path.join(out,'emote-frames.ffconcat'),lines.join('\n')+'\n');
  if(ffmpeg)execFileSync(ffmpeg,['-hide_banner','-loglevel','error','-y','-f','concat','-safe','1','-i','emote-frames.ffconcat',
    '-vf','scale=1920:1080:flags=lanczos','-r','30','-c:v','libx264','-preset','veryfast','-crf','15','-pix_fmt','yuv420p','-an','seated-emote.mp4'],
    {cwd:out,windowsHide:true});
  const bounds=await ev(`(() => {const w=DD_GLAB.who(${JSON.stringify(pick.em)}).find(w=>w.key===${JSON.stringify(pick.key)});
    const r=document.querySelector('#world').getBoundingClientRect(),g=w.g;
    const scale=r.width/1920, top=g.y-g.lift-w.emH*g.grow;
    return {asleep:w.dozing,x:(r.left+(g.x-w.emW*g.grow/2)*scale)*.75,y:(r.top+top*scale)*.75,
      width:w.emW*g.grow*scale*.75,height:(w.emH-g.hide)*g.grow*scale*.75};
  })()`);
  assert(!bounds.asleep);
  return {frames:frames.length,seconds:frames.at(-1).time-frames[0].time,bounds,emote:pick.em};
}

try {
  const claims=readFileSync('../standby/WORKING-ON.md','utf8').split(/\r?\n/);
  assert(claims.some(l=>l.includes('Astra 20 | setup')) && !claims.some(l=>!l.includes('Astra 20 |') && /headless|TIMING/i.test(l)));
  assert(!/blender\.exe/i.test(execFileSync('nvidia-smi',{encoding:'utf8',windowsHide:true})));
  assert(!await fetch(debug+'/json/version').then(()=>true).catch(()=>false),'Picture browser port occupied');
  const exe=path.join(process.env['ProgramFiles(x86)'],'Microsoft/Edge/Application/msedge.exe');
  child=spawn(exe,['--headless=new','--ignore-gpu-blocklist','--enable-gpu-rasterization','--disable-renderer-backgrounding',
    '--remote-debugging-port=18786','--user-data-dir='+path.join(privateDir,'picture-edge'),'about:blank'],{stdio:'ignore',windowsHide:true});
  const version=await until(()=>fetch(debug+'/json/version').then(r=>r.json()).catch(()=>null),'picture browser');
  browser=await connect(version.webSocketDebuggerUrl);
  const pages=await (await fetch(debug+'/json/list')).json();
  const page=pages.find(t=>t.type==='page' && t.url==='about:blank');
  assert(page,'The isolated blank picture tab is missing');
  target=await connect(page.webSocketDebuggerUrl);
  await target('Runtime.enable');await target('Page.enable');
  await target('Emulation.setDeviceMetricsOverride',{width:2560,height:1440,deviceScaleFactor:1,mobile:false});
  let pick, motion;
  const seats = [];
  for (const arm of ['ref','fast']) {
    execFileSync('powershell',['-NoProfile','-ExecutionPolicy','Bypass','-File','roxy3d/tools/walker-reseed.ps1'],{stdio:'inherit',windowsHide:true});
    const url=root+'/auditorium-qa.html?everyone=1&glab=1&doze=65&followhold=60&ctl=1&director=0&events=0&relay=127.0.0.1%3A18781&bridge=0&flybridge=0'+(arm==='ref'?'&walk=ref':'');
    await target('Page.navigate',{url});
    await until(()=>ev("window.DD_GLAB?.stats().ready && document.querySelectorAll('#world .w.sit').length>=130"),'seated WebGL crowd');
    await cmd('director',{on:false});await cmd('phaseAuto',{on:false});await cmd('phase',{value:'seating'});
    await ev("CinemaPageLook.update({filterDirector:false,cinemaFilter:'off'})");
    await cmd('wide');await sleep(7000);
    await still(arm,'wide');
    const options=await until(async()=>{const v=await ev(choices);return v.length && v;},'animated seated emote');
    if(!pick)pick=options[0];
    const matchedSeat=options.find(w=>w.key===pick.key && w.em===pick.em);
    assert(matchedSeat,'Matched animated seat missing');
    seats.push({arm,emote:matchedSeat.em,x:matchedSeat.x,y:matchedSeat.y,atlasFrames:matchedSeat.frames});
    await cmd('zoom',{value:2.6});await cmd('follow',{nick:pick.key});await sleep(7200);
    await still(arm,'close');
    if(arm==='fast') motion=await clip(pick);
    await cmd('phase',{value:'dim'});await sleep(2700);await still(arm,'fade');
    await cmd('phase',{value:'seating'});await cmd('wide');await sleep(7200);
    await until(async()=>{const s=await ev(overlays);return s.zzz>0 && s.bubbles>0;},'real chat bubble and dozer in the wide room',150);
    await still(arm,'overlays');
  }
  writeFileSync(out+'/pictures.json',JSON.stringify({pictures,seats,motion,errors},null,2));
  assert.equal(errors.length,0);
} finally {
  if(browser) await browser('Browser.close').catch(()=>{});
  for(const socket of sockets)socket.close();
  if(child && child.exitCode===null)child.kill();
}
