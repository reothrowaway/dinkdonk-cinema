// node roxy3d/tools/lobby-quiet.mjs <baseUrl> [warm s] [extraQuery]
// Checks the lobby's ?keep=1 quiet mode (5 Dec 2026, the return-cut stall) in headless Edge with real chat
// (?everyone=1), 2560x1440, normal frame rate. OBS isn't there, so the test sends the page the same event OBS sends
// every browser source on a program change (obsSceneChanged { name }). Phases: awake 8 s (lobby on program), quiet
// 12 s ("DinkDonk Cinema" on program; the first second is left out), awake again 6 s ("DinkDonk Lobby"). For each
// phase: Chromium trace counts per second (main frames, paints, raster tasks, image decodes, compositor frames drawn)
// and main-thread time; plus checks: walkers frozen while quiet and moving after, CSS animations paused/running, videos
// paused/playing, the frame loop back, no page errors. Writes res/lobby-quiet-<stamp>.json. PORT (default 18777).
import { spawn, execSync } from 'node:child_process';
import { writeFileSync, mkdirSync, rmSync } from 'node:fs';

const [base, warm = '45', extra = ''] = process.argv.slice(2);
const port = +(process.env.PORT || 18777);
const W = 2560, H = 1440;
const here = (p) => new URL(p, import.meta.url).pathname.slice(1);
mkdirSync(here('./res'), { recursive: true });
const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const killEdge = () => { try { execSync(`powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \\"name='msedge.exe'\\" | Where-Object { $_.CommandLine -like '*--remote-debugging-port=${port}*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }"`, { stdio: 'ignore' }); } catch {} };
process.on('exit', killEdge);
for (const s of ['SIGINT', 'SIGTERM']) process.on(s, () => process.exit(130));
process.on('unhandledRejection', (e) => { console.error(e); process.exit(1); });

const prof = here(`./edge-lq-${port}`);
try { rmSync(prof, { recursive: true, force: true }); } catch {}
spawn(EDGE, ['--headless=new', '--ignore-gpu-blocklist', '--enable-gpu-rasterization', '--hide-scrollbars',
  '--disable-renderer-backgrounding', '--disable-background-timer-throttling', '--disable-backgrounding-occluded-windows',
  '--autoplay-policy=no-user-gesture-required',
  `--remote-debugging-port=${port}`, `--user-data-dir=${prof}`, `--window-size=${W},${H}`, 'about:blank'], { stdio: 'ignore' });
let target;
for (let i = 0; i < 80 && !target; i++) { await sleep(250); try { target = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find((t) => t.type === 'page'); } catch {} }
const ws = new WebSocket(target.webSocketDebuggerUrl); await new Promise((r) => ws.addEventListener('open', r));
let id = 0; const pend = new Map(); const errors = []; const trace = []; let traceDone;
ws.addEventListener('message', (e) => { const m = JSON.parse(e.data);
  if (m.id && pend.has(m.id)) { pend.get(m.id)(m.result || { error: m.error }); pend.delete(m.id); }
  else if (m.method === 'Runtime.exceptionThrown') errors.push(JSON.stringify(m.params.exceptionDetails).slice(0, 300));
  else if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') errors.push(m.params.args.map((a) => a.value ?? a.description).join(' ').slice(0, 300));
  else if (m.method === 'Tracing.dataCollected') trace.push(...m.params.value);
  else if (m.method === 'Tracing.tracingComplete') traceDone?.(); });
const send = (method, params = {}) => new Promise((r) => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
const evalJs = async (expr) => (await send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true })).result?.value;
await send('Runtime.enable'); await send('Performance.enable');
await send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 1, mobile: false });
const url = `${base}/lobby-qa.html?everyone=1&fit=cover&relay=127.0.0.1:18772&keep=1&quietdelay=0&flybridge=127.0.0.1:18782${extra ? '&' + extra : ''}`;
await send('Page.enable');
// This renderer-only test supplies the bridge's eligibility message. Native
// transition timing, graph ownership and program output require portable OBS.
await send('Page.addScriptToEvaluateOnNewDocument', { source: `
  const RealEventSource = window.EventSource;
  window.EventSource = class {
    constructor(url, options) {
      if (new URL(url, location.href).pathname !== '/lobby-keeper') return new RealEventSource(url, options);
      queueMicrotask(() => this.onmessage?.({data:JSON.stringify({rooms:['DinkDonk Cinema','Film fullscreen']})}));
    }
  };` });
await send('Page.navigate', { url });
await sleep(+warm * 1000);

const scene = (name) => evalJs(`dispatchEvent(new CustomEvent('obsSceneChanged', { detail: { name: ${JSON.stringify(name)}, width: 2560, height: 1440 } })); performance.now()`);
// state probe: walker transforms, animation states, videos, page time; marks go into the trace as console.timeStamp
const probe = (label) => evalJs(`(() => { console.timeStamp(${JSON.stringify('lq:' + label)});
  const ws = [...document.querySelectorAll('.w')];
  const an = document.getAnimations(); const st = {}; for (const a of an) st[a.playState] = (st[a.playState] || 0) + 1;
  return { t: performance.now(), quiet: !!window.DD_QUIET, cls: document.documentElement.classList.contains('dd-quiet'),
    walkers: ws.length, tf: ws.slice(0, 60).map((e) => e.style.transform + '|' + e.style.opacity),
    anims: st, videos: [...document.querySelectorAll('video')].map((v) => (v.paused ? 'paused' : 'playing') + (v.src || v.currentSrc ? '' : ':nosrc')) };
})()`);
const metrics = async () => Object.fromEntries((await send('Performance.getMetrics')).metrics.map((x) => [x.name, x.value]));

await send('Tracing.start', { transferMode: 'ReportEvents', traceConfig: { recordMode: 'recordContinuously',
  includedCategories: ['devtools.timeline', 'disabled-by-default-devtools.timeline', 'disabled-by-default-devtools.timeline.frame', 'cc', 'viz', 'blink'] } });
await sleep(500);
const P = {};
await scene('DinkDonk Lobby');
P.awake0 = await probe('awake'); const m0 = await metrics();
await sleep(8000);
P.awake1 = await probe('quiet-start'); const m1 = await metrics();
await scene('DinkDonk Cinema');
await sleep(1000);
P.quiet0 = await probe('quiet-settled'); const m2 = await metrics();
await sleep(11000);
P.quiet1 = await probe('wake'); const m3 = await metrics();
await scene('DinkDonk Lobby');
await sleep(3000);
P.wake1 = await probe('wake-3s');
await sleep(3000);
P.wake2 = await probe('end'); const m4 = await metrics();
const done = new Promise((r) => { traceDone = r; }); await send('Tracing.end'); await done;
ws.close(); killEdge(); await sleep(1500); try { rmSync(prof, { recursive: true, force: true }); } catch {}

// trace windows from the console.timeStamp marks
const marks = {}; for (const e of trace) if (e.name === 'TimeStamp' && String(e.args?.data?.message).startsWith('lq:')) marks[e.args.data.message.slice(3)] = e.ts;
const win = { awake: [marks.awake, marks['quiet-start']], quiet: [marks['quiet-settled'], marks.wake], wake: [marks['wake-3s'], marks.end] };
const names = { mainFrames: ['BeginMainThreadFrame', 'BeginFrame'], paints: ['Paint'], raster: ['RasterTask'], decodes: ['ImageDecodeTask', 'Decode Image', 'ImageDecode'],
  commits: ['Commit', 'ProxyMain::BeginMainFrame::commit'], drawn: ['DrawFrame', 'Graphics.Pipeline.DrawAndSwap', 'DisplayScheduler::DrawAndSwap'], styles: ['UpdateLayoutTree', 'RecalculateStyles'], rafs: ['FireAnimationFrame'] };
const counts = {};
for (const [w, [a, b]] of Object.entries(win)) {
  const secs = (b - a) / 1e6; counts[w] = { secs: +secs.toFixed(2) };
  for (const [k, list] of Object.entries(names)) {
    const n = trace.filter((e) => list.includes(e.name) && e.ts >= a && e.ts < b && (e.ph === 'X' || e.ph === 'B' || e.ph === 'I' || e.ph === 'i' || e.ph === 'n' || e.ph === 'b')).length;
    counts[w][k] = +(n / secs).toFixed(1);
  }
}
const dTask = (x, y, s) => +(((y.TaskDuration - x.TaskDuration) * 1000) / s).toFixed(1);   // main-thread ms per second
const same = (a, b) => a.tf.filter((t, i) => t === b.tf[i]).length;
const out = { url, errors, counts,
  mainMsPerSec: { awake: dTask(m0, m1, 8), quiet: dTask(m2, m3, 11), wake: dTask(m3, m4, 6) },
  checks: {
    quietFlag: [P.awake1.quiet, P.quiet0.quiet, P.quiet1.quiet, P.wake1.quiet],
    walkersFrozenWhileQuiet: `${same(P.quiet0, P.quiet1)} of ${Math.min(P.quiet0.tf.length, P.quiet1.tf.length)} unchanged over 11 s`,
    walkersMovingAwake: `${same(P.awake0, P.awake1)} of ${Math.min(P.awake0.tf.length, P.awake1.tf.length)} unchanged over 8 s`,
    walkersMovingAfterWake: `${same(P.wake1, P.wake2)} of ${Math.min(P.wake1.tf.length, P.wake2.tf.length)} unchanged over 3 s`,
    anims: { awake: P.awake1.anims, quiet: P.quiet1.anims, wake: P.wake2.anims },
    videos: { awake: P.awake1.videos, quiet: P.quiet1.videos, wake: P.wake2.videos },
    walkers: [P.awake0.walkers, P.quiet1.walkers, P.wake2.walkers] } };
writeFileSync(here(`./res/lobby-quiet-${Date.now()}.json`), JSON.stringify(out, null, 1));
console.log(JSON.stringify(out, null, 1));
process.exit(0);
