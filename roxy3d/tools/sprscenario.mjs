// node roxy3d/tools/sprscenario.mjs <base url, e.g. http://127.0.0.1:18771> [fillSecs=60]   (3 Dec 2026, Claude)
// Sprite-list parity under real chat: headless Edge loads auditorium-qa.html?everyone=1&sprcheck=1 (the page builds the
// WebGL sprite list both ways every frame and counts frames whose lists differ), then this script drives the room through
// the moments that change what is drawn (lights down/up with zooms, follows, the litter clock and its sweep, the house
// events, intermission, outro) via the server's /ctl/cmd, and prints the page's counts after each step.
// --props observes consecutive checked frames with each requested prop. SPR_PROP isolates one event on a fresh page.
// --pictures saves both WebGL draws from the same simulation frame into SPR_PICTURES.
// These optional debugger probes are for visual checks only. Never use them in a timed leg.
import { spawn } from 'node:child_process';
import { mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';
import assert from 'node:assert/strict';
const [base, fill = '60'] = process.argv.slice(2);
if (/:18770\b/.test(base)) { console.error('refusing the live server'); process.exit(1); }
const local = new URL(base);
const targeted = process.argv.includes('--props') || process.argv.includes('--pictures');
assert(local.hostname === '127.0.0.1' && /^187[78][0-9]$/.test(local.port));
const W = 2560, H = 1440, port = Number(process.env.SPR_DEBUG_PORT || 9740);
const prof = mkdtempSync(path.join(tmpdir(), 'edge-sprscen-'));
const child = spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', ['--headless=new', '--ignore-gpu-blocklist', '--enable-gpu-rasterization',
  '--hide-scrollbars', '--disable-renderer-backgrounding', '--disable-background-timer-throttling', `--remote-debugging-port=${port}`,
  `--user-data-dir=${prof}`, `--window-size=${W},${H}`, 'about:blank'], { stdio: 'ignore' });
try {
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let t; for (let i = 0; i < 80 && !t; i++) { await sleep(250); try { t = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find((x) => x.type === 'page'); } catch {} }
assert(t && child.exitCode === null, 'QA browser did not start');
const ws = new WebSocket(t.webSocketDebuggerUrl); await new Promise((r) => ws.addEventListener('open', r));
let id = 0; const pend = new Map(); const errs = [];
ws.addEventListener('message', (e) => {
  const m = JSON.parse(e.data);
  if (m.id && pend.has(m.id)) { pend.get(m.id)(m.result ?? { error: m.error }); pend.delete(m.id); }
  if (m.method === 'Runtime.exceptionThrown') errs.push('exception: ' + (m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text).slice(0, 300));
  if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') errs.push('error: ' + m.params.args.map((a) => a.value ?? a.description).join(' ').slice(0, 300));
});
const send = (method, params = {}) => new Promise((r) => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
const ev = async (x) => (await send('Runtime.evaluate', { expression: x, returnByValue: true, awaitPromise: true })).result?.value;
await send('Runtime.enable'); await send('Page.enable');
await send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 1, mobile: false });
if (targeted) {
  await send('Debugger.enable');
  const source = await (await fetch(base+'/auditorium-qa.html')).text();
  const lineNumber = source.split('\n').findIndex(line => line.includes('if (d) { sprT.diff++'));
  assert(lineNumber >= 0);
  await send('Debugger.setBreakpointByUrl', {urlRegex:'auditorium-qa[.]html', lineNumber,
    condition:`d && !window.sprEvidence && (() => {
      const key = t => JSON.stringify(t);
      const ref = new Set(other.sprites.map(key)), fast = new Set(sprites.map(key));
      window.sprEvidence = {checked:sprT.checked, ref:other.sprites.length, fast:sprites.length,
        missing:other.sprites.filter(t=>!fast.has(key(t))).slice(0,2),
        extra:sprites.filter(t=>!ref.has(key(t))).slice(0,2),
        held:[...walkers.values()].flatMap(w=>[w.item,w.cap].filter(im=>im && sprVals.has(im)
          && (sprVals.get(im).off !== (im.style.display==='none' || im.style.visibility==='hidden')))
          .map(im=>({type:im.dataset.item, z:w.g?.zi, cachedOff:sprVals.get(im).off,
            display:im.style.display,visibility:im.style.visibility}))).slice(0,12)};
      return false;
    })()`});
  if(process.argv.includes('--pictures')) {
    const drawLine = source.split('\n').findIndex(line => line.includes('glRoom.draw({ cam: { x:'));
    assert(drawLine >= 0);
    const result = await send('Debugger.setBreakpointByUrl',{urlRegex:'auditorium-qa[.]html',lineNumber:drawLine,
      condition:`window.sprCapture && (() => {
        const name = window.sprCapture; window.sprCapture = null;
        const opts = {cam:{x:(960-tx)/z,y:(540-ty)/z,z},fade:layers?.dim ? +dimFade.bgText : 0,
          hole:document.documentElement.classList.contains('film-aperture') ? screenPoly : null};
        const draw = (build) => {glRoom.draw({...opts,...build(now)});return glRoom.canvas.toDataURL('image/png');};
        window.sprPicture = {name,z,fade:opts.fade,ref:draw(glBuildRef),fast:draw(glBuildFast)};
        return false;
      })()`});
    assert(result.breakpointId,'Screenshot probe unavailable');
  }
}
await send('Page.navigate', { url: `${base}/auditorium-qa.html?everyone=1&spr=fast&sprcheck=1${targeted ? '&events=0&director=0&littermin=180' : ''}&ctl=1&relay=127.0.0.1%3A${Number(local.port) + 1}&bridge=0` });
await sleep(+fill * 1000);
const cmd = (c) => fetch(`${base}/ctl/cmd`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ ...c, page: 'auditorium' }) });
const look = () => ev(`(() => { const s = DD_SPR.stats(), st = document.getElementById('stage'); return { frames: s.checked, diff: s.diff, first: s.firstDiff,
  ms: +(s.fast.ms / Math.max(1, s.fast.n)).toFixed(3), walkers: document.querySelectorAll('#world .w').length,
  litter: document.querySelectorAll('#world .aud-litter').length, props: document.querySelectorAll('#world > .passing-popcorn, #world > .seat-pass, #world > .lost-glasses').length,
  carried: [...document.querySelectorAll('#world .w svg')].filter((t) => !t.closest('.aud-glasses, .phone, [data-3d-glasses]')).length,
  arms: document.querySelectorAll('#world .beach-volley-hand').length, down: st.classList.contains('lights-down'), dark: st.classList.contains('crowd-dark') }; })()`);
const steps = [
  ['settled', null, 20],
  ['director off, wide', [{ cmd: 'director', on: false }, { cmd: 'wide' }], 6],
  ['zoom 2.6 + follow', [{ cmd: 'zoom', value: 2.6 }, { cmd: 'random' }], 10],
  ['wide', [{ cmd: 'wide' }], 6],
  ['lights down (dim) + follow', [{ cmd: 'phase', value: 'dim' }, { cmd: 'random' }], 15],
  ['film', [{ cmd: 'phase', value: 'film' }], 20],
  ['house up during film', [{ cmd: 'lights', on: true }], 12],
  ['house down again + follow', [{ cmd: 'lights', on: false }, { cmd: 'random' }], 12],
  ['outro', [{ cmd: 'outro' }], 12],
  ['seating, lights up', [{ cmd: 'phase', value: 'seating' }, { cmd: 'wide' }], 15],
  ['litter on', [{ cmd: 'litter', on: true }], 25],
  ...['popcorn-pass', 'beach-ball', 'interval-ices', 'aisle-vendor', 'popcorn-run'].map((e, i) =>
    [`event ${e}`, [{ cmd: 'runEvent', event: e, requestId: `sprcheck-${Date.now()}-${i}` }], 35]),
  ['intermission 5', [{ cmd: 'intermission', minutes: 5 }], 20],
  ['intermission off', [{ cmd: 'intermission', minutes: 0 }], 8],
  ['litter off (sweep)', [{ cmd: 'litter', on: false }], 40],
  ['zoom + follow', [{ cmd: 'random' }], 10],
  ['director on', [{ cmd: 'director', on: true }, { cmd: 'wide' }], 10],
];
if (process.argv.includes('--props')) {
  for (let i=0; !(await ev("!!window.auditoriumEvents && document.querySelectorAll('.w.sit').length >= 100")); i++) {
    assert(i < 120, 'Full WebGL auditorium unavailable'); await sleep(1000);
  }
  for (const c of [{cmd:'houseOut',on:false},{cmd:'phaseAuto',on:false},{cmd:'phase',value:'seating'},
        {cmd:'intermission',minutes:0},{cmd:'screen',value:'auto'},{cmd:'director',on:false},{cmd:'wide'}]) await cmd(c);
  await sleep(2500);
  const props = [['popcorn-pass','#world > .passing-popcorn'],['beach-ball','#world .beach-volley-hand'],['lost glasses','#world > .lost-glasses']];
  const only = process.env.SPR_PROP;
  for (const [label, selector] of props.filter(([name])=>!only || name===only)) {
    console.log('before '+label, JSON.stringify(await ev('({stats:DD_SPR.stats(),evidence:window.sprEvidence})')));
    await ev('DD_SPR.reset();window.sprEvidence=null');
    if (label === 'lost glasses') await cmd({cmd:'houseOut',on:true});
    else await cmd({cmd:'runEvent',event:label,requestId:'props-'+Date.now()});
    const seen = await ev(`new Promise(resolve => {
      const start = DD_SPR.stats().checked, deadline = performance.now() + 45000;
      let first = 0;
      function frame() {
        const s = DD_SPR.stats(), nodes = [...document.querySelectorAll(${JSON.stringify(selector)})];
        if (nodes.some(n => {const r=n.getBoundingClientRect();return r.width>0 && r.height>0
          && r.right>0 && r.left<innerWidth && r.bottom>0 && r.top<innerHeight
          && Number(getComputedStyle(n).opacity)>.002;}) && s.checked > start) {
          if (first && s.checked > first) return resolve({first, last:s.checked, diff:s.diff, count:nodes.length});
          first = s.checked;
        } else first = 0;
        if (performance.now() > deadline) return resolve(null);
        requestAnimationFrame(frame);
      }
      requestAnimationFrame(frame);
    })`);
    console.log(label, JSON.stringify({seen,after:await look(),evidence:await ev('window.sprEvidence')}));
    if (!seen || seen.diff) process.exitCode = 1;
    if (only && label==='popcorn-pass') {
      await sleep(5200);
      console.log('during handoff',JSON.stringify({stats:await look(),evidence:await ev('window.sprEvidence')}));
      await sleep(11000);
    }
    await cmd({cmd:'wide'});
    await sleep(1000);
    const end=await look();
    console.log('after '+label,JSON.stringify({stats:end,evidence:await ev('window.sprEvidence')}));
    if(end.diff)process.exitCode=1;
  }
  await cmd({cmd:'houseOut',on:false});
  assert.equal(errs.length,0,errs.join(' / '));
} else if(process.argv.includes('--pictures')) {
  const out=process.env.SPR_PICTURES;
  assert(out,'Set SPR_PICTURES to the QA output directory');
  const capture=async name=>{
    await ev('window.sprPicture=null;window.sprCapture='+JSON.stringify(name));
    let picture;
    for(let i=0;i<80&&!picture;i++){await sleep(100);picture=await ev('window.sprPicture');}
    assert(picture,name+' capture missing');
    for(const arm of ['ref','fast']){
      writeFileSync(path.join(out,name+'-'+arm+'.png'),Buffer.from(picture[arm].split(',')[1],'base64'));
    }
    console.log(name,JSON.stringify({scale:picture.z,fade:picture.fade,stats:await look()}));
  };
  for (const c of [{cmd:'houseOut',on:false},{cmd:'phaseAuto',on:false},{cmd:'phase',value:'seating'},
        {cmd:'screen',value:'auto'},{cmd:'director',on:false},{cmd:'wide'},{cmd:'litter',on:true}]) await cmd(c);
  for(let i=0;;i++){
    const ready=await ev("document.querySelectorAll('.w.sit').length>=100 && document.querySelectorAll('.aud-litter').length===140");
    if(ready)break;assert(i<90,'Picture check needs seated audience and litter');await sleep(1000);
  }
  await sleep(6000);await capture('wide');
  await cmd({cmd:'zoom',value:2.6});await cmd({cmd:'random'});await sleep(6500);await capture('close');
  await cmd({cmd:'wide'});await cmd({cmd:'phase',value:'dim'});await sleep(2800);await capture('fade');
  await cmd({cmd:'phase',value:'seating'});await cmd({cmd:'wide'});await sleep(6500);
  await cmd({cmd:'runEvent',event:'popcorn-pass',requestId:'picture-'+Date.now()});await sleep(1500);
  await capture('popcorn');
  console.log('prior picture difference',JSON.stringify(await ev('window.sprEvidence')));
  await ev('DD_SPR.reset();window.sprEvidence=null');
  await cmd({cmd:'wide'});await sleep(1200);await capture('after-popcorn');
  console.log('first difference',JSON.stringify(await ev('window.sprEvidence')));
} else {
console.log('start:', JSON.stringify(await look()));
for (const [name, cmds, secs] of steps) {
  for (const c of cmds || []) await cmd(c);
  await sleep(secs * 1000);
  console.log(name.padEnd(28), JSON.stringify(await look()));
}
console.log(errs.length ? errs.slice(0, 10).join('\n') : 'no page errors');
}
ws.close();
} finally {
  if (child.exitCode === null && child.signalCode === null) child.kill();
  if (child.exitCode === null && child.signalCode === null) await new Promise(resolve => child.once('exit', resolve));
  rmSync(prof, {recursive:true, force:true, maxRetries:10, retryDelay:250});
}
