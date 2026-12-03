// node roxy3d/tools/sprscenario.mjs <base url, e.g. http://127.0.0.1:18771> [fillSecs=60]   (3 Dec 2026, Claude)
// Sprite-list parity under real chat: headless Edge loads auditorium-qa.html?everyone=1&sprcheck=1 (the page builds the
// WebGL sprite list both ways every frame and counts frames whose lists differ), then this script drives the room through
// the moments that change what is drawn (lights down/up with zooms, follows, the litter clock and its sweep, the house
// events, intermission, outro) via the server's /ctl/cmd, and prints the page's counts after each step.
// Never the live server.
import { spawn, execSync } from 'node:child_process';
import { rmSync } from 'node:fs';
const [base, fill = '60'] = process.argv.slice(2);
if (/:18770\b/.test(base)) { console.error('refusing the live server'); process.exit(1); }
const W = 2560, H = 1440, port = 9700 + Math.floor(Math.random() * 80);
const prof = `${process.env.TEMP.replace(/\\/g, '/')}/edge-sprscen-${port}`;
spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', ['--headless=new', '--ignore-gpu-blocklist', '--enable-gpu-rasterization',
  '--hide-scrollbars', '--disable-renderer-backgrounding', '--disable-background-timer-throttling', `--remote-debugging-port=${port}`,
  `--user-data-dir=${prof}`, `--window-size=${W},${H}`, 'about:blank'], { stdio: 'ignore' });
const kill = () => { try { execSync(`powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \\"Name='msedge.exe'\\" | Where-Object { $_.CommandLine -like '*edge-sprscen-${port}*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }"`); } catch {} try { rmSync(prof, { recursive: true, force: true }); } catch {} };
process.on('exit', kill);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let t; for (let i = 0; i < 80 && !t; i++) { await sleep(250); try { t = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find((x) => x.type === 'page'); } catch {} }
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
await send('Page.navigate', { url: `${base}/auditorium-qa.html?everyone=1&spr=fast&sprcheck=1` });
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
console.log('start:', JSON.stringify(await look()));
for (const [name, cmds, secs] of steps) {
  for (const c of cmds || []) await cmd(c);
  await sleep(secs * 1000);
  console.log(name.padEnd(28), JSON.stringify(await look()));
}
console.log(errs.length ? errs.slice(0, 10).join('\n') : 'no page errors');
process.exit(0);
