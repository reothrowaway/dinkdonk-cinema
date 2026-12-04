// node roxy3d/tools/walktrace.mjs <auditorium url> [waitSecs=75] [traceSecs=8] [W=2560] [H=1440]   (3 Dec 2026, Claude)
// Headless Edge (GPU) loads the auditorium with real chat, waits, then:
// 1. counts inline-style mutations per second under #world for 5 s (which elements, which walkers parts);
// 2. records a Chrome trace and prints ms/s per event name on the renderer main thread, the compositor and the GPU main
//    thread (inclusive time per slice name), plus frames per second.
// Never the live server.
import { spawn, execSync } from 'node:child_process';
import { rmSync } from 'node:fs';
const [url, wait = '75', secs = '8', W = '2560', H = '1440'] = process.argv.slice(2);
if (/:18770\b/.test(url)) { console.error('refusing the live server'); process.exit(1); }
const port = 9700 + Math.floor(Math.random() * 80);
const prof = new URL(`./edge-walktrace-${port}`, `file:///${process.env.TEMP.replace(/\\/g, '/')}/`).pathname.slice(1);
spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', ['--headless=new', '--ignore-gpu-blocklist', '--enable-gpu-rasterization',
  '--hide-scrollbars', '--disable-renderer-backgrounding', '--disable-background-timer-throttling', `--remote-debugging-port=${port}`,
  `--user-data-dir=${prof}`, `--window-size=${W},${H}`, ...(process.env.UNCAP ? ['--disable-gpu-vsync', '--disable-frame-rate-limit'] : []), 'about:blank'], { stdio: 'ignore' });
const kill = () => { try { execSync(`powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \\"Name='msedge.exe'\\" | Where-Object { $_.CommandLine -like '*edge-walktrace-${port}*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }"`); } catch {} try { rmSync(prof, { recursive: true, force: true }); } catch {} };
process.on('exit', kill);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let t; for (let i = 0; i < 80 && !t; i++) { await sleep(250); try { t = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find((x) => x.type === 'page'); } catch {} }
const ws = new WebSocket(t.webSocketDebuggerUrl); await new Promise((r) => ws.addEventListener('open', r));
let id = 0; const pend = new Map(); const errs = []; const traceEvents = []; let traceDone;
ws.addEventListener('message', (e) => {
  const m = JSON.parse(e.data);
  if (m.id && pend.has(m.id)) { pend.get(m.id)(m.result ?? { error: m.error }); pend.delete(m.id); }
  if (m.method === 'Tracing.dataCollected') traceEvents.push(...m.params.value);
  if (m.method === 'Tracing.tracingComplete') traceDone?.();
  if (m.method === 'Runtime.exceptionThrown') errs.push('exception: ' + (m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text).slice(0, 300));
  if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') errs.push('error: ' + m.params.args.map((a) => a.value ?? a.description).join(' ').slice(0, 300));
});
const send = (method, params = {}) => new Promise((r) => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
const ev = async (x) => { const r = await send('Runtime.evaluate', { expression: x, returnByValue: true, awaitPromise: true }); return r.result?.value; };
await send('Runtime.enable'); await send('Page.enable');
await send('Emulation.setDeviceMetricsOverride', { width: +W, height: +H, deviceScaleFactor: 1, mobile: false });
await send('Page.navigate', { url });
await sleep(+wait * 1000);
if (process.env.JS) console.log('JS:', JSON.stringify(await ev(process.env.JS)));
console.log('room:', JSON.stringify(await ev(`(() => { const w = [...document.querySelectorAll('#world .w')]; return { walkers: w.length, sit: w.filter((e) => e.classList.contains('sit')).length, gl: document.getElementById('stage')?.classList.contains('glroom') }; })()`)));
// 1. style mutations under #world for 5 s, by the class of the changed element
console.log('style writes/s:', JSON.stringify(await ev(`new Promise((done) => {
  const by = {}; let n = 0, frames = 0; const t0 = performance.now();
  const o = new MutationObserver((rs) => { for (const r of rs) { n++; const c = (r.target.className?.baseVal ?? r.target.className ?? '').toString().split(' ')[0] || r.target.tagName; by[c] = (by[c] || 0) + 1; } });
  o.observe(document.getElementById('world'), { attributes: true, attributeFilter: ['style'], subtree: true });
  const nm = document.getElementById('names'); if (nm) o.observe(nm, { attributes: true, attributeFilter: ['style'], subtree: true });
  const f = () => { frames++; if (performance.now() - t0 < 5000) requestAnimationFrame(f); else { o.disconnect(); const s = (performance.now() - t0) / 1000;
    done({ fps: +(frames / s).toFixed(1), total: Math.round(n / s), by: Object.fromEntries(Object.entries(by).sort((a, b) => b[1] - a[1]).slice(0, 12).map(([k, v]) => [k, Math.round(v / s)])) }); } };
  requestAnimationFrame(f);
})`)));
// 2. trace
await send('Tracing.start', { transferMode: 'ReportEvents', traceConfig: { includedCategories: ['devtools.timeline', 'disabled-by-default-devtools.timeline', 'blink', 'cc', 'viz', 'gpu', 'toplevel', 'v8', ...(process.env.INVAL ? ['disabled-by-default-devtools.timeline.invalidationTracking'] : [])] } });
await sleep(+secs * 1000);
await new Promise((r) => { traceDone = r; send('Tracing.end'); });
if (process.env.JS_AFTER) console.log('JS_AFTER:', JSON.stringify(await ev(process.env.JS_AFTER)));
const names = {}; for (const e of traceEvents) if (e.name === 'thread_name') names[`${e.pid}:${e.tid}`] = e.args.name;
const want = { CrRendererMain: 'renderer main', Compositor: 'compositor', CrGpuMain: 'GPU main', VizCompositorThread: 'viz' };
let t0 = Infinity, t1 = -Infinity; for (const e of traceEvents) if (e.ts) { if (e.ts < t0) t0 = e.ts; if (e.ts > t1) t1 = e.ts; } const span = (t1 - t0) / 1e6;
const per = {};   // thread -> name -> us (top-level slices only)
const byThread = {};
for (const e of traceEvents) { const th = names[`${e.pid}:${e.tid}`]; if (!want[th] || e.ph !== 'X' || !e.dur) continue; (byThread[th] ??= []).push(e); }
for (const [th, list] of Object.entries(byThread)) {
  list.sort((a, b) => a.ts - b.ts || b.dur - a.dur);
  const stack = []; const sums = (per[th] = {});
  for (const e of list) {
    while (stack.length && stack.at(-1).end <= e.ts) stack.pop();
    // top-level busy time, plus every slice's inclusive time by name (a name nested inside itself counts once)
    if (!stack.length) sums[' busy'] = (sums[' busy'] || 0) + e.dur;
    if (!stack.some((x) => x.name === e.name)) sums[e.name] = (sums[e.name] || 0) + e.dur;
    stack.push({ end: e.ts + e.dur, name: e.name });
  }
}
const frames = traceEvents.filter((e) => e.name === 'BeginFrame' && names[`${e.pid}:${e.tid}`] === 'Compositor').length;
console.log(`\ntrace ${span.toFixed(1)} s, compositor BeginFrames ${(frames / span).toFixed(1)}/s`);
for (const [th, sums] of Object.entries(per)) {
  console.log(`\n${want[th]}: ${((sums[' busy'] || 0) / 1000 / span).toFixed(1)} ms/s busy; inclusive ms/s by slice name (top ${process.env.TOP || 30}):`);
  for (const [k, v] of Object.entries(sums).filter(([k]) => k !== ' busy').sort((a, b) => b[1] - a[1]).slice(0, +(process.env.TOP || 30))) console.log((v / 1000 / span).toFixed(1).padStart(8), k);
}
if (process.env.INVAL) {   // which nodes and reasons invalidate style, layout and paint (INVAL=1)
  const inv = {};
  for (const e of traceEvents) {
    if (!/Invalidat/.test(e.name)) continue;
    const d = e.args?.data || {};
    const why = d.reason || d.changedAttribute || d.changedClass || d.changedId || d.changedPseudo || d.invalidationList?.[0]?.classes?.join?.(' ') || '';
    const k = `${e.name} | ${why} | ${(d.nodeName || d.paintId || '').toString().slice(0, 70)}`;
    inv[k] = (inv[k] || 0) + 1;
  }
  console.log('\ninvalidations per second (top 40):');
  for (const [k, v] of Object.entries(inv).sort((a, b) => b[1] - a[1]).slice(0, 40)) console.log((v / span).toFixed(1).padStart(8), k);
}
if (errs.length) console.log('\npage errors:', errs.slice(0, 5));
process.exit(0);
