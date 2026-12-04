// node roxy3d/tools/walkscenario.mjs <base url, e.g. http://127.0.0.1:18771> [fillSecs=60]   (4 Dec 2026, Claude)
// Walker-step parity under real chat: headless Edge loads auditorium-qa.html?everyone=1&walkcheck=1 (after every
// chatter's step the page compares each cached style value with what the old step writes and counts mismatches), then
// this script drives the room through the moments that move chatters (arrivals, follows and zooms, lights down/up and
// the film, the house events, Everyone leaves and the return, the litter clock) via the server's /ctl/cmd and prints
// the page's counts after each step. WALK=ref checks the old step against itself (the check's own control); DOZE=<s> lets chatters doze after that many seconds (Zzz, breathing); STEPS=<n> runs only the first n steps; PAGE=auditorium.html checks the live page.
// (sprscenario.mjs's frame; in this Git Bash the msedge launcher exits at once, so the browser is found by its port.)
import { spawn, execSync } from 'node:child_process';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';
import assert from 'node:assert/strict';
const [base, fill = '60'] = process.argv.slice(2);
if (/:18770\b/.test(base)) { console.error('refusing the live server'); process.exit(1); }
const local = new URL(base);
assert(local.hostname === '127.0.0.1' && /^187[78][0-9]$/.test(local.port));
const W = 2560, H = 1440, port = Number(process.env.WALK_DEBUG_PORT || 9741);
const prof = mkdtempSync(path.join(tmpdir(), 'edge-walkscen-'));
spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', ['--headless=new', '--ignore-gpu-blocklist', '--enable-gpu-rasterization',
  '--hide-scrollbars', '--disable-renderer-backgrounding', '--disable-background-timer-throttling', `--remote-debugging-port=${port}`,
  `--user-data-dir=${prof}`, `--window-size=${W},${H}`, 'about:blank'], { stdio: 'ignore' });
const kill = () => {
  try { execSync(`powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \\"Name='msedge.exe'\\" | Where-Object { $_.CommandLine -like '*${path.basename(prof)}*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }"`); } catch {}
  try { rmSync(prof, { recursive: true, force: true, maxRetries: 10, retryDelay: 250 }); } catch {}
};
try {
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let t; for (let i = 0; i < 80 && !t; i++) { await sleep(250); try { t = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find((x) => x.type === 'page'); } catch {} }
assert(t, 'QA browser did not start');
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
await send('Page.navigate', { url: `${base}/${process.env.PAGE || 'auditorium-qa.html'}?everyone=1&walkcheck=1${process.env.WALK === 'ref' ? '&walk=ref' : ''}${process.env.DOZE ? '&doze=' + process.env.DOZE : ''}&ctl=1&relay=127.0.0.1%3A${Number(local.port) + 1}&bridge=0&flybridge=0` });
await sleep(+fill * 1000);
const cmd = (c) => fetch(`${base}/ctl/cmd`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ ...c, page: 'auditorium' }) });
const look = () => ev(`(() => { const s = DD_WALK.stats(), w = [...document.querySelectorAll('#world .w')]; return { mode: DD_WALK.mode, checks: s.checked, bad: s.bad, first: s.firstBad,
  walkers: w.length, walking: w.filter((e) => !e.classList.contains('sit')).length, dozing: document.querySelectorAll('#names .zz').length,
  down: document.getElementById('stage').classList.contains('lights-down') }; })()`);
const steps = [
  ['settled', null, 15],
  ['director off, wide', [{ cmd: 'director', on: false }, { cmd: 'wide' }], 5],
  ['zoom 2.6 + follow', [{ cmd: 'zoom', value: 2.6 }, { cmd: 'random' }], 10],
  ['wide', [{ cmd: 'wide' }], 5],
  ['lights down (dim) + follow', [{ cmd: 'phase', value: 'dim' }, { cmd: 'random' }], 12],
  ['film', [{ cmd: 'phase', value: 'film' }], 15],
  ['house up during film', [{ cmd: 'lights', on: true }], 10],
  ['outro', [{ cmd: 'outro' }], 12],
  ['seating, lights up', [{ cmd: 'phase', value: 'seating' }, { cmd: 'wide' }], 10],
  ['litter on', [{ cmd: 'litter', on: true }], 15],
  ...['popcorn-pass', 'beach-ball', 'aisle-vendor', 'popcorn-run'].map((e, i) =>
    [`event ${e}`, [{ cmd: 'runEvent', event: e, requestId: `walkcheck-${Date.now()}-${i}` }], 30]),
  ['everyone leaves', [{ cmd: 'houseOut', on: true }], 40],
  ['house open again', [{ cmd: 'houseOut', on: false }], 60],
  ['litter off (sweep)', [{ cmd: 'litter', on: false }], 30],
  ['zoom + follow', [{ cmd: 'zoom', value: 2.6 }, { cmd: 'random' }], 12],
  ['director on', [{ cmd: 'director', on: true }, { cmd: 'wide' }], 10],
];
console.log('start:', JSON.stringify(await look()));
for (const [name, cmds, secs] of steps.slice(0, Number(process.env.STEPS) || steps.length)) {
  for (const c of cmds || []) await cmd(c);
  await sleep(secs * 1000);
  console.log(name.padEnd(28), JSON.stringify(await look()));
}
console.log(errs.length ? errs.slice(0, 10).join('\n') : 'no page errors');
ws.close();
} finally { kill(); }
