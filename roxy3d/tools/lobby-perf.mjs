// node roxy3d/tools/lobby-perf.mjs <baseUrl> <rounds> <warm> <variantA> [variantB ...]
// Uncapped headless-Edge A/B for the lobby (avenue 7, 5 Dec 2026). A variant is an extra query string ("-" = none).
// Each round runs every variant once in a fresh Edge (order alternates ABBA), real chat (?everyone=1), 2560x1440:
// warm <warm> s, director off, zoom 2.6, then wide settled 8 s, close-up (random real chatter) 6 s, wide 6 s, close-up
// 6 s, wide 6 s. Per phase: rAF frames/s, p95 and worst interval; whole run: main-thread task/script/style/layout/paint
// time per frame (Performance.getMetrics). Writes res/lobby-perf-<stamp>.json. PORT (default 18777).
import { spawn, execSync } from 'node:child_process';
import { writeFileSync, mkdirSync, rmSync } from 'node:fs';

const [base, rounds = '2', warm = '45', ...variants] = process.argv.slice(2);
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
const ctl = (cmd, f = {}) => fetch(base + '/ctl/cmd', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ page: 'lobby', cmd, ...f }) }).then((r) => r.json()).catch(() => null);

async function run(variant) {
  const prof = here(`./edge-lp-${port}`);
  try { rmSync(prof, { recursive: true, force: true }); } catch {}
  spawn(EDGE, ['--headless=new', '--ignore-gpu-blocklist', '--enable-gpu-rasterization', '--hide-scrollbars',
    '--disable-renderer-backgrounding', '--disable-background-timer-throttling', '--disable-backgrounding-occluded-windows',
    '--autoplay-policy=no-user-gesture-required', '--disable-gpu-vsync', '--disable-frame-rate-limit',
    ...(process.env.EXTRA ? process.env.EXTRA.split(' ') : []),
    `--remote-debugging-port=${port}`, `--user-data-dir=${prof}`, `--window-size=${W},${H}`, 'about:blank'], { stdio: 'ignore' });
  let target;
  for (let i = 0; i < 80 && !target; i++) { await sleep(250); try { target = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find((t) => t.type === 'page'); } catch {} }
  const ws = new WebSocket(target.webSocketDebuggerUrl); await new Promise((r) => ws.addEventListener('open', r));
  let id = 0; const pend = new Map(); const errors = [];
  ws.addEventListener('message', (e) => { const m = JSON.parse(e.data);
    if (m.id && pend.has(m.id)) { pend.get(m.id)(m.result || { error: m.error }); pend.delete(m.id); }
    else if (m.method === 'Runtime.exceptionThrown') errors.push(JSON.stringify(m.params.exceptionDetails).slice(0, 300)); });
  const send = (method, params = {}) => new Promise((r) => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
  const evalJs = async (expr) => (await send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true })).result?.value;
  await send('Runtime.enable'); await send('Performance.enable');
  await send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 1, mobile: false });
  const url = `${base}/lobby-qa.html?everyone=1&fit=cover&relay=127.0.0.1:18772${variant === '-' ? '' : '&' + variant}`;
  await send('Page.enable'); await send('Page.navigate', { url });
  await sleep(+warm * 1000);
  await evalJs(`window.__lp = { t: [], mark: 'warm' }; (function f(t) { window.__lp.t.push([t, window.__lp.mark]); requestAnimationFrame(f); })(performance.now()); 1`);
  await ctl('director', { on: false }); await ctl('zoom', { value: 2.6 }); await ctl('wide'); await sleep(3000);
  const m0 = Object.fromEntries((await send('Performance.getMetrics')).metrics.map((x) => [x.name, x.value]));
  const phases = [['wide', 'wide', 8], ['close1', 'random', 6], ['wide2', 'wide', 6], ['close2', 'random', 6], ['wide3', 'wide', 6]];
  for (const [mark, cmd, secs] of phases) { await evalJs(`window.__lp.mark = ${JSON.stringify(mark)}`); await ctl(cmd); await sleep(secs * 1000); }
  await evalJs(`window.__lp.mark = 'end'`);
  const m1 = Object.fromEntries((await send('Performance.getMetrics')).metrics.map((x) => [x.name, x.value]));
  const ts = await evalJs('window.__lp.t');
  const info = await evalJs(`({walkers: document.querySelectorAll('.w').length})`);
  ws.close(); killEdge(); await sleep(1500); try { rmSync(prof, { recursive: true, force: true }); } catch {}
  const out = { variant, walkers: info?.walkers, errors: errors.length, phases: {} };
  let frames = 0;
  for (const [mark] of phases) {
    const iv = []; for (let i = 1; i < ts.length; i++) if (ts[i][1] === mark && ts[i - 1][1] === mark) iv.push(ts[i][0] - ts[i - 1][0]);
    iv.sort((a, b) => a - b); const sum = iv.reduce((a, b) => a + b, 0); frames += iv.length;
    out.phases[mark] = { fps: +(iv.length / (sum / 1000)).toFixed(1), p95: +(iv[Math.floor(iv.length * 0.95)] || 0).toFixed(1), worst: +(iv.at(-1) || 0).toFixed(1) };
  }
  const per = (k) => +(((m1[k] - m0[k]) * 1000) / frames).toFixed(2);
  out.perFrameMs = { task: per('TaskDuration'), script: per('ScriptDuration'), style: per('RecalcStyleDuration'), layout: per('LayoutDuration') };
  const all = Object.values(out.phases); out.fpsAll = +(all.reduce((a, p) => a + p.fps, 0) / all.length).toFixed(1);
  out.fpsWide = +((out.phases.wide.fps + out.phases.wide2.fps + out.phases.wide3.fps) / 3).toFixed(1);
  out.fpsClose = +((out.phases.close1.fps + out.phases.close2.fps) / 2).toFixed(1);
  return out;
}

const results = [];
for (let r = 0; r < +rounds; r++) {
  const order = r % 2 ? [...variants].reverse() : variants;
  for (const v of order) { const o = await run(v); o.round = r; results.push(o);
    console.log(`r${r} ${v.padEnd(28)} walkers ${o.walkers} fps wide ${o.fpsWide} close ${o.fpsClose} | worst ${Math.max(...Object.values(o.phases).map((p) => p.worst))} ms | task ${o.perFrameMs.task} script ${o.perFrameMs.script} style ${o.perFrameMs.style} layout ${o.perFrameMs.layout} ms/frame | errors ${o.errors}`); }
}
console.log('\nmeans:');
for (const v of variants) { const rs = results.filter((x) => x.variant === v); const m = (f) => +(rs.reduce((a, x) => a + f(x), 0) / rs.length).toFixed(1);
  console.log(`  ${v.padEnd(28)} wide ${m((x) => x.fpsWide)} close ${m((x) => x.fpsClose)} task ${m((x) => x.perFrameMs.task)} ms/frame (n=${rs.length})`); }
writeFileSync(here(`./res/lobby-perf-${Date.now()}.json`), JSON.stringify(results, null, 1));
process.exit(0);
