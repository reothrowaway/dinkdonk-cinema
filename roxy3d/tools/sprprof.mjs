// node roxy3d/tools/sprprof.mjs <auditorium url> [waitSecs=90] [profileSecs=15] [W=2560] [H=1440]   (3 Dec 2026, Claude)
// Headless Edge (GPU) loads the auditorium with real chat, waits, then samples the renderer's JavaScript for profileSecs
// and prints where the time goes: self time per function and, inside glDraw and its helpers, per source line.
// It also prints window.DD_SPR?.stats() (the QA page's sprite-build timing) when the page has it. Never the live server.
import { spawn, execSync } from 'node:child_process';
import { rmSync } from 'node:fs';
const [url, wait = '90', secs = '15', W = '2560', H = '1440'] = process.argv.slice(2);
if (/:18770\b/.test(url)) { console.error('refusing the live server'); process.exit(1); }
const port = 9700 + Math.floor(Math.random() * 80);
const prof = new URL(`./edge-sprprof-${port}`, `file:///${process.env.TEMP.replace(/\\/g, '/')}/`).pathname.slice(1);
spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', ['--headless=new', '--ignore-gpu-blocklist', '--enable-gpu-rasterization',
  '--hide-scrollbars', '--disable-renderer-backgrounding', '--disable-background-timer-throttling', `--remote-debugging-port=${port}`,
  `--user-data-dir=${prof}`, `--window-size=${W},${H}`, 'about:blank'], { stdio: 'ignore' });
const kill = () => { try { execSync(`powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \\"Name='msedge.exe'\\" | Where-Object { $_.CommandLine -like '*edge-sprprof-${port}*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }"`); } catch {} try { rmSync(prof, { recursive: true, force: true }); } catch {} };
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
const ev = async (x) => { const r = await send('Runtime.evaluate', { expression: x, returnByValue: true, awaitPromise: true }); return r.result?.value; };
await send('Runtime.enable'); await send('Page.enable');
await send('Emulation.setDeviceMetricsOverride', { width: +W, height: +H, deviceScaleFactor: 1, mobile: false });
await send('Page.navigate', { url });
await sleep(+wait * 1000);
const room = () => ev(`(() => { const w = [...document.querySelectorAll('#world .w')]; return { walkers: w.length, seated: w.filter((e) => e.classList.contains('sitting') || e.classList.contains('seated')).length, gl: document.getElementById('stage')?.classList.contains('glroom') }; })()`);
console.log('room:', JSON.stringify(await room()));
if (process.env.JS) console.log('JS:', JSON.stringify(await ev(process.env.JS)));
await ev('window.DD_SPR?.reset?.()');
await send('Profiler.enable'); await send('Profiler.setSamplingInterval', { interval: 200 });
await send('Profiler.start');
await sleep(+secs * 1000);
const { profile } = await send('Profiler.stop');
console.log('DD_SPR:', JSON.stringify(await ev('window.DD_SPR?.stats?.()')));
const dt = (profile.endTime - profile.startTime) / 1000;   // ms
const total = profile.samples.length, per = dt / total;   // ms per sample
const byFn = new Map(), byLine = new Map();
const pageFile = new URL(url).pathname.split('/').pop(), onPage = (u) => u.split('?')[0].endsWith(pageFile);
for (const n of profile.nodes) {
  const f = n.callFrame, name = `${f.functionName || '(anon)'} ${f.url.split('/').pop()}:${f.lineNumber + 1}`;
  byFn.set(name, (byFn.get(name) || 0) + n.hitCount);
  if (onPage(f.url)) for (const p of n.positionTicks || []) {
    const k = `${f.functionName || '(anon)'}:${p.line}`;
    byLine.set(k, (byLine.get(k) || 0) + p.ticks);
  }
}
const msps = (hits) => (hits * per / (dt / 1000)).toFixed(1);   // ms of CPU per wall second
console.log(`\nprofile ${(dt / 1000).toFixed(1)} s, ${total} samples; self time ms/s by function (top 30):`);
for (const [k, v] of [...byFn].filter(([k]) => !/^\((idle|program|garbage collector)\)/.test(k)).sort((a, b) => b[1] - a[1]).slice(0, 30)) console.log(msps(v).padStart(7), k);
for (const k of ['(idle)', '(program)', '(garbage collector)']) { const v = [...byFn].filter(([n]) => n.startsWith(k)).reduce((s, [, h]) => s + h, 0); console.log(msps(v).padStart(7), k); }
console.log(`\nself time ms/s by line in ${pageFile} (top 40):`);
for (const [k, v] of [...byLine].sort((a, b) => b[1] - a[1]).slice(0, 40)) console.log(msps(v).padStart(7), k);
// inclusive time of glDraw and of everything it calls, by callee
const nodes = new Map(profile.nodes.map((n) => [n.id, n]));
const incl = (n) => n.hitCount + (n.children || []).reduce((s, c) => s + incl(nodes.get(c)), 0);
const nameOf = (n) => `${n.callFrame.functionName || '(anon)'} ${n.callFrame.url.split('/').pop()}:${n.callFrame.lineNumber + 1}`;
for (const top of (process.env.FNS || 'glBuildRef,glBuildFast,glDraw,step,showNames,stepCamera,cullPieces,capBubbles,frame').split(',')) {
  const hits = profile.nodes.filter((n) => n.callFrame.functionName === top && onPage(n.callFrame.url));
  if (!hits.length) continue;
  const callees = new Map(); let sum = 0;
  for (const n of hits) { sum += incl(n); for (const c of n.children || []) { const cn = nodes.get(c); callees.set(nameOf(cn), (callees.get(nameOf(cn)) || 0) + incl(cn)); } }
  console.log(`\n${top}: ${msps(sum)} ms/s inclusive; callees (top 15):`);
  for (const [k, v] of [...callees].sort((a, b) => b[1] - a[1]).slice(0, 15)) console.log(msps(v).padStart(7), k);
}
console.log('\nroom after:', JSON.stringify(await room()));
console.log(errs.length ? errs.slice(0, 10).join('\n') : 'no page errors');
process.exit(0);
