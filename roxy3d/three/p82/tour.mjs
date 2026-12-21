// Perf round 82, phase 1: one scripted short tour in off-screen headful Edge at 2560x1440 (like the OBS source),
// real DGG chat through the test relay, for A (live pages from ../standby) or B (cinema-3d.html from this branch).
//   node tour.mjs <A|B> <lobby|aud|fly> <30|60|0> <tag> [cold] [profile]
// Writes out/<tag>.json (per-window rows) and out/<tag>.log. Never touches the owner's ports, OBS or apps.
const {chromium} = await import(process.env.PW || '../p1/node_modules/playwright-core/index.mjs');   // PW=<file URL of playwright-core> when p1 has none
import fs from 'node:fs';
import {spawn, execFileSync} from 'node:child_process';
import {gunzipSync} from 'node:zlib';

const [arm, tour, fpsArg, tag, ...flags] = process.argv.slice(2);
const cold = flags.includes('cold'), profiling = flags.includes('profile'), noTrace = flags.includes('notrace'), shots = flags.includes('shots'), short = flags.includes('short');
if (!['A', 'B'].includes(arm) || !['lobby', 'aud', 'fly', 'diag-lobby', 'diag-aud', 'diag-objects', 'city'].includes(tour) || !['30', '60', '0'].includes(fpsArg)) throw Error('usage');
const fps = +fpsArg, uncapped = fps === 0;
const DIR = import.meta.dirname, OUT = DIR + '/out/';
fs.mkdirSync(OUT, {recursive: true});
const RELAY = process.env.DGG_RELAY || '127.0.0.1:18776';
const PORT = Number(process.env.STANDBY_PORT || (arm === 'A' ? 18777 : 18778));
const BASE = 'http://127.0.0.1:' + PORT, CDP = Number(process.env.CDP_PORT || 18779);
const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const sleep = t => new Promise(r => setTimeout(r, t));
const logf = OUT + tag + '.log';
const log = (...a) => { const s = new Date().toISOString().slice(11, 19) + ' ' + a.map(x => typeof x === 'string' ? x : JSON.stringify(x)).join(' '); fs.appendFileSync(logf, s + '\n'); console.log(s); };
const post = async (path, data) => { const r = await fetch(BASE + path, {method: 'POST', headers: {'Content-Type': 'application/json', 'x-dd-draft': '1', Origin: BASE}, body: JSON.stringify(data), signal: AbortSignal.timeout(5000)}); return r.json().catch(() => ({})); };
const getj = async path => (await fetch(BASE + path, {signal: AbortSignal.timeout(5000)})).json();
const cmd = (page, c, o = {}) => post('/ctl/cmd', {page, cmd: c, ...o});
const q = v => [...v].sort((a, b) => a - b);
const pct = (s, p) => s.length ? s[Math.min(s.length - 1, Math.ceil(p * s.length) - 1)] : null;
const r2 = n => n == null || !Number.isFinite(n) ? null : Math.round(n * 100) / 100;

const GLMARK = `(()=>{ if (window.__p82d) return; window.__p82d = []; let open = false;
  const mark = () => { if (open) return; open = true; window.__p82d.push(performance.now()); queueMicrotask(() => { open = false; }); };
  for (const P of [self.WebGL2RenderingContext && WebGL2RenderingContext.prototype, self.WebGLRenderingContext && WebGLRenderingContext.prototype]) if (P)
    for (const n of ['drawArrays', 'drawElements', 'drawArraysInstanced', 'drawElementsInstanced', 'drawRangeElements']) { const f = P[n]; if (f) P[n] = function () { mark(); return f.apply(this, arguments); }; }
})()`;
// GPU timer: one TIME_ELAPSED query per frame per WebGL2 context, opened at the frame's first GL command, closed after the task.
const GPUTIME = `(()=>{ if (window.__p82g) return; window.__p82g = []; window.__p82gInfo = {ext: null};
  const st = new WeakMap(); const pend = []; const mc = new MessageChannel(); let sched = false; const open = new Set();
  const closeAll = () => { sched = false; for (const gl of open) { const s = st.get(gl); if (s && s.q) { gl.endQuery(s.ext.TIME_ELAPSED_EXT); pend.push({gl, q: s.q, t: s.t, id: s.id}); s.q = null; } } open.clear(); poll(); };
  mc.port1.onmessage = closeAll;
  const poll = () => { for (let i = pend.length - 1; i >= 0; i--) { const p = pend[i]; const s = st.get(p.gl);
      if (!p.gl.getQueryParameter(p.q, p.gl.QUERY_RESULT_AVAILABLE)) { if (performance.now() - p.t > 3000) { p.gl.deleteQuery(p.q); pend.splice(i, 1); } continue; }
      const dis = p.gl.getParameter(s.ext.GPU_DISJOINT_EXT); const ns = p.gl.getQueryParameter(p.q, p.gl.QUERY_RESULT);
      p.gl.deleteQuery(p.q); pend.splice(i, 1); if (!dis) window.__p82g.push([p.t, ns / 1e6, p.id]); } if (window.__p82g.length > 20000) window.__p82g.splice(0, 10000); };
  let nid = 0;
  const begin = gl => { let s = st.get(gl); if (!s) { const ext = gl.getExtension('EXT_disjoint_timer_query_webgl2'); s = {ext, q: null, id: nid++, w: gl.canvas.width + 'x' + gl.canvas.height}; st.set(gl, s); window.__p82gInfo.ext = !!ext; (window.__p82gInfo.ctx ||= []).push(s.w); }
    if (!s.ext || s.q) return; s.q = gl.createQuery(); s.t = performance.now(); gl.beginQuery(s.ext.TIME_ELAPSED_EXT, s.q); open.add(gl); if (!sched) { sched = true; mc.port2.postMessage(0); } };
  const P = self.WebGL2RenderingContext && WebGL2RenderingContext.prototype; if (!P) return;
  for (const n of ['clear', 'drawArrays', 'drawElements', 'drawArraysInstanced', 'drawElementsInstanced', 'drawRangeElements', 'texImage2D', 'texSubImage2D', 'compressedTexImage2D', 'compressedTexSubImage2D', 'blitFramebuffer', 'generateMipmap', 'texImage3D', 'texSubImage3D'])
    { const f = P[n]; if (f) P[n] = function () { try { begin(this); if (n === 'texSubImage2D' || n === 'texImage2D') { const a = arguments[arguments.length - 1]; if (a && a.byteLength) { window.__p82upB += a.byteLength; window.__p82upN++; } else if (a && a.width) { window.__p82upB += a.width * a.height * 4; window.__p82upN++; } } } catch (e) {} return f.apply(this, arguments); }; }
  window.__p82upB = 0; window.__p82upN = 0;
})()`;
// Per-pass GPU timer (flag 'passes'): splits each frame's GPU time at every three.js setRenderTarget call.
const PASSTIME = `(()=>{ if (window.__p82p) return; window.__p82p = []; const pend = []; let cur = null, gl0 = null, ext = null, sched = false, idx = 0;
  const mc = new MessageChannel();
  const seg = (gl, label) => { if (!ext) return; if (cur) { gl.endQuery(ext.TIME_ELAPSED_EXT); pend.push(cur); cur = null; }
    if (label) { const q = gl.createQuery(); gl.beginQuery(ext.TIME_ELAPSED_EXT, q); cur = {q, label: (idx++) + ':' + label, t: performance.now()}; if (!sched) { sched = true; mc.port2.postMessage(0); } } };
  const poll = () => { for (let i = pend.length - 1; i >= 0; i--) { const p = pend[i]; if (!gl0.getQueryParameter(p.q, gl0.QUERY_RESULT_AVAILABLE)) { if (performance.now() - p.t > 3000) { gl0.deleteQuery(p.q); pend.splice(i, 1); } continue; }
    const dis = gl0.getParameter(ext.GPU_DISJOINT_EXT); const ns = gl0.getQueryParameter(p.q, gl0.QUERY_RESULT); gl0.deleteQuery(p.q); pend.splice(i, 1); if (!dis) window.__p82p.push([p.t, p.label.replace(/^\\d+:/, ''), ns / 1e6, +p.label.split(':')[0]]); }
    if (window.__p82p.length > 60000) window.__p82p.splice(0, 30000); };
  mc.port1.onmessage = () => { sched = false; if (gl0) seg(gl0, null); idx = 0; if (gl0) poll(); };
  window.__p82pAttach = (renderer) => { const gl = renderer.getContext(); gl0 = gl; ext = gl.getExtension('EXT_disjoint_timer_query_webgl2'); if (!ext) return false;
    const P = WebGL2RenderingContext.prototype;
    for (const n of ['clear', 'drawArrays', 'drawElements', 'drawArraysInstanced', 'drawElementsInstanced', 'texSubImage2D', 'texImage2D', 'blitFramebuffer', 'generateMipmap'])
      { const f = P[n]; P[n] = function () { if (this === gl0 && !cur) { try { seg(this, 'pre'); } catch (e) {} } return f.apply(this, arguments); }; }
    const orig = renderer.setRenderTarget.bind(renderer);
    renderer.setRenderTarget = (rt, ...a) => { const label = !rt ? 'screen' : rt.samples > 0 ? 'scene' : rt.isWebGLCubeRenderTarget ? 'cube' : 'rt' + rt.width + 'x' + rt.height; try { seg(gl, label); } catch (e) {} return orig(rt, ...a); };
    return true; };
})()`;
// ---- guards: GPU free, our ports only
const smi = execFileSync('nvidia-smi', [], {encoding: 'utf8'});
if (/blender\.exe/i.test(smi) || (!process.env.IDLE_OBS_OK && /obs64\.exe/i.test(smi))) throw Error('GPU busy (blender/obs on the GPU)');   // IDLE_OBS_OK=1: an idle OBS someone else left open
if (execFileSync('netstat', ['-ano', '-p', 'tcp'], {encoding: 'utf8'}).split('\n').some(l => /LISTENING/.test(l) && l.trim().split(/\s+/)[1]?.endsWith(':' + CDP))) throw Error('CDP port busy');

// ---- URL
const common = 'everyone=1&relay=' + RELAY + '&fps=' + fps + '&bridge=0&ctl=1' + (process.env.EXTRA ? '&' + process.env.EXTRA : '');
let url;
const audTour = tour === 'aud' || tour === 'diag-aud';
if (arm === 'A') url = BASE + '/' + (audTour ? 'auditorium' : 'lobby') + '.html?' + common + (audTour ? '' : '&fit=cover');
else url = BASE + '/cinema-3d.html?' + common + (audTour ? '&room=aud' : '');
log('visit', {arm, tour, fps, tag, url, cold, profiling});

// ---- GPU sampler
const gpuSamples = [];
const smiProc = spawn('nvidia-smi', ['--query-gpu=utilization.gpu,memory.used,temperature.gpu,clocks.gr,power.draw,clocks.mem,pstate,clocks_event_reasons.active', '--format=csv,noheader,nounits', '-lms', '250'], {windowsHide: true});
let smiBuf = '';
smiProc.stdout.on('data', d => { smiBuf += d; let i; while ((i = smiBuf.indexOf('\n')) >= 0) { const line = smiBuf.slice(0, i); smiBuf = smiBuf.slice(i + 1); const f = line.split(',').map(x => x.trim()); const [u, m, t, c, w, mc] = f.map(Number); if (Number.isFinite(u)) gpuSamples.push({t: Date.now(), u, m, temp: t, clk: c, w, mclk: mc, ps: f[6], why: f[7]}); } });
await sleep(1500);
const vramIdle = gpuSamples.length ? Math.min(...gpuSamples.map(s => s.m)) : null;

// ---- Edge
const profileDir = DIR + '/edge-profile-' + arm + (cold ? '-cold-' + Date.now() : '');
const args = ['--remote-debugging-port=' + CDP, '--remote-debugging-address=127.0.0.1', '--user-data-dir=' + profileDir,
  '--window-position=-32000,-32000', '--window-size=2560,1440', '--no-first-run', '--no-default-browser-check', '--disable-sync',
  '--disable-background-mode', '--disable-extensions', '--disable-component-update', '--disable-renderer-backgrounding',
  '--disable-background-timer-throttling', '--disable-backgrounding-occluded-windows', '--ignore-gpu-blocklist',
  '--disable-features=CalculateNativeWinOcclusion,MediaRouter,msEdgeSidebarV2,msUndersideButton', '--autoplay-policy=no-user-gesture-required',
  '--mute-audio', '--hide-scrollbars', '--force-device-scale-factor=1'];
if (uncapped) args.push('--disable-gpu-vsync', '--disable-frame-rate-limit');
args.push('about:blank');
const edge = spawn(EDGE, args, {stdio: 'ignore', windowsHide: false});
log('edge pid', edge.pid);
fs.writeFileSync(OUT + tag + '.pid', String(edge.pid));
let browser, page, cdp, bcdp, rows = [], errors = [], meta = {arm, tour, fps, tag, url, vramIdle, startedAt: new Date().toISOString()};
const traceDone = {resolve: null};
try {
  let v;
  for (let i = 0; i < 60 && !v; i++) { try { v = await (await fetch('http://127.0.0.1:' + CDP + '/json/version')).json(); } catch { await sleep(300); } }
  if (!v) throw Error('no CDP');
  browser = await chromium.connectOverCDP('http://127.0.0.1:' + CDP);
  const ctx = browser.contexts()[0];
  page = ctx.pages().find(p => p.url() === 'about:blank') || await ctx.newPage();
  for (const p of ctx.pages()) if (p !== page) await p.close().catch(() => {});
  cdp = await ctx.newCDPSession(page);
  bcdp = await browser.newBrowserCDPSession();
  await page.addInitScript(GLMARK);
  if (flags.includes('passes')) await page.addInitScript(PASSTIME);
  else if (!flags.includes('nogputimer')) await page.addInitScript(GPUTIME);
  await cdp.send('Emulation.setDeviceMetricsOverride', {width: 2560, height: 1440, deviceScaleFactor: 1, mobile: false});
  await cdp.send('Performance.enable', {timeDomain: 'timeTicks'});
  page.on('pageerror', e => { errors.push('exception ' + e.message.slice(0, 200)); log('exception', e.message.slice(0, 200)); });
  page.on('console', m => { if (m.type() === 'error') { const t = m.text(); if (!/f_decodeMap|favicon/.test(t)) { errors.push(t.slice(0, 200)); log('console.error', t.slice(0, 200)); } } });
  page.on('requestfailed', r => { const u = r.url(); if (!/18765|18770|18790|tmdb|ctl\/cmd/.test(u)) log('requestfailed', u.slice(0, 120), r.failure()?.errorText); });
  bcdp.on('Tracing.tracingComplete', p => traceDone.resolve?.(p));
  const VARIANT = process.env.VARIANT || 'base';
  meta.variant = VARIANT;
  if (VARIANT !== 'base') {
    const edits = {
      noblur: [['if(lobby||house)blur();', '']],
      nossao: [['gl_FragColor=vec4(pixel.rgb*(lobby?1.:contact())+glow*strength,1.);', 'gl_FragColor=vec4(pixel.rgb+glow*strength,1.);']],
      nomsaa: [['samples:4', 'samples:0']],
      lobbynomip: [['renderer.setRenderTarget(hdr);', 'hdr.texture.generateMipmaps=!lobby;renderer.setRenderTarget(hdr);']],
    }[VARIANT];
    if (!edits) throw Error('unknown variant ' + VARIANT);
    await page.route(/\/shared\/three-post\.js/, async route => {
      const res = await route.fetch(); let body = await res.text();
      for (const [a, b] of edits) { if (!body.includes(a)) throw Error('variant string missing ' + a); body = body.replace(a, b); }
      log('variant applied', VARIANT); await route.fulfill({response: res, body});
    });
  }

  // room settings: no auto events, no director, no filter (the tour triggers them itself)
  for (const room of ['lobby', 'auditorium']) {
    await cmd(room, 'setting', {key: 'cinemaFilter', value: 'off'});
    await cmd(room, 'setting', {key: 'filterDirector', value: false});
    await cmd(room, 'setting', {key: 'timedEvents', value: false});
    await cmd(room, 'director', {on: false});
  }
  await cmd('lobby', 'pollscreen', {on: false});

  const procSample = async () => {
    const [m, pi] = await Promise.all([cdp.send('Performance.getMetrics'), bcdp.send('SystemInfo.getProcessInfo')]);
    const g = k => m.metrics.find(x => x.name === k)?.value;
    const sum = t => pi.processInfo.filter(x => x.type === t).reduce((s, x) => s + x.cpuTime, 0);
    return {wall: Date.now(), task: g('TaskDuration'), script: g('ScriptDuration'), thread: g('ThreadTime'), heap: g('JSHeapUsedSize'),
      renderer: sum('renderer'), gpu: sum('GPU'), browserP: sum('browser'), utility: sum('utility'), all: pi.processInfo.reduce((s, x) => s + x.cpuTime, 0)};
  };
  const ev = (fn, arg) => page.evaluate(fn, arg);
  const roomState = async () => { try { const s = await getj('/ctl/room-state'); return {people: s.lobby?.people, seated: s.auditorium?.seated, phase: s.auditorium?.show?.phase, house: s.auditorium?.show?.house}; } catch { return {}; } };
  const pageState = () => ev(() => {
    const card = document.getElementById('room-loading');
    const lob = window.__glLobby2?.stats?.();
    const info = window.__threeRoom?.renderer?.info;
    return {card: !!card && getComputedStyle(card).display !== 'none' && getComputedStyle(card).opacity !== '0',
      hall: document.documentElement.classList.contains('hall-on'), path: location.pathname,
      lobbyPeople: lob?.people, flying: lob?.flying, draws: lob?.draws,
      three: info ? {calls: info.render.calls, tris: info.render.triangles, tex: info.memory.textures, geo: info.memory.geometries, progs: info.programs?.length} : null,
      walkers: document.querySelectorAll('.w:not(.staff)').length};
  }).catch(e => ({err: String(e).slice(0, 80)}));

  // ---- trace (lean: frame reports + our marks) or profile (CPU sampling + toplevel)
  const cats = profiling && !flags.includes('lean')
    ? ['blink.user_timing', 'disabled-by-default-devtools.timeline.frame', 'devtools.timeline', 'toplevel', 'gpu', 'viz', 'disabled-by-default-devtools.timeline']
    : ['blink.user_timing', 'disabled-by-default-devtools.timeline.frame'];
  if (!noTrace) await bcdp.send('Tracing.start', {traceConfig: {recordMode: 'recordUntilFull', traceBufferSizeInKb: profiling ? 1500000 : 800000, includedCategories: cats, excludedCategories: ['*']}, transferMode: 'ReturnAsStream', streamCompression: 'gzip'});
  if (profiling) { await cdp.send('Profiler.enable'); await cdp.send('Profiler.setSamplingInterval', {interval: 250}); }

  // ---- load
  const navWall = Date.now();
  await page.goto(url, {waitUntil: 'load', timeout: 120000});
  const loadEvent = Date.now() - navWall;
  await ev(() => { window.__p82 = []; const f = t => { window.__p82.push(t); requestAnimationFrame(f); }; requestAnimationFrame(f); performance.mark('p82nav'); });
  let revealMs = null, firstFrameMs = null;
  for (let i = 0; i < 600; i++) {
    const s = await pageState();
    if (firstFrameMs == null) { const n = await ev(() => window.__p82.length).catch(() => 0); if (n > 2) firstFrameMs = Date.now() - navWall; }
    if (s && s.card === false) { revealMs = Date.now() - navWall; break; }
    await sleep(250);
  }
  meta.load = {loadEvent, firstFrameMs, revealMs};
  log('load', meta.load);
  if (profiling) await cdp.send('Profiler.start');
  await sleep(short ? 6000 : 12000);   // the room fills from the server snapshot and real chat
  meta.size = await ev(() => [innerWidth, innerHeight, devicePixelRatio]);
  if (meta.size.join() !== '2560,1440,1') throw Error('wrong page size ' + meta.size.join());
  meta.renderer = await ev(() => { const g = document.createElement('canvas').getContext('webgl'); return g.getParameter(g.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL); });
  if (flags.includes('passes')) meta.passAttach = await ev(() => window.__threeRoom?.renderer ? window.__p82pAttach(window.__threeRoom.renderer) : 'no renderer').catch(e => String(e));
  meta.gpuTimer = await ev(() => window.__p82gInfo).catch(() => null);
  log('gputimer', meta.gpuTimer);
  log('renderer', meta.renderer, await roomState(), await pageState());

  // ---- windows
  const take = async (name, ms, action) => {
    const a = await procSample();
    const t0 = await ev(n => { performance.mark('b:' + n); return performance.now(); }, name);
    const up0 = await ev(() => [window.__p82upB || 0, window.__p82upN || 0]);
    if (action) await action();
    const until = a.wall + ms;
    if (typeof ms === 'function') { await ms(); } else await sleep(Math.max(0, until - Date.now()));
    const t1 = await ev(n => { performance.mark('e:' + n); return performance.now(); }, name);
    const b = await procSample();
    const ts = await ev(([t0, t1]) => { const all = window.__p82; const out = []; for (let i = 1; i < all.length; i++) if (all[i] >= t0 && all[i] < t1) out.push(all[i] - all[i - 1]); if (all.length > 4000) window.__p82 = all.slice(-2); return out; }, [t0, t1]);
    const gts = await ev(([t0, t1]) => { const all = window.__p82d || []; const out = []; for (let i = 1; i < all.length; i++) if (all[i] >= t0 && all[i] < t1) out.push(all[i] - all[i - 1]); if (all.length > 6000) window.__p82d = all.slice(-2); return out; }, [t0, t1]);
    const up1 = await ev(() => [window.__p82upB || 0, window.__p82upN || 0]);
    const passRows = flags.includes('passes') ? await ev(([t0, t1]) => (window.__p82p || []).filter(x => x[0] >= t0 && x[0] < t1), [t0, t1]) : [];
    const gst = q(gts);
    const gt = await ev(([t0, t1]) => (window.__p82g || []).filter(x => x[0] >= t0 && x[0] < t1), [t0, t1]);
    const byCtx = {}; for (const [, ms, id] of gt) (byCtx[id] ||= []).push(ms);
    const mainId = Object.keys(byCtx).sort((x, y) => byCtx[y].reduce((s, v) => s + v, 0) - byCtx[x].reduce((s, v) => s + v, 0))[0];
    const gpuF = mainId != null ? byCtx[mainId] : []; const gpuS = q(gpuF);
    const gpuAll = gt.reduce((s, x) => s + x[1], 0);
    const st = q(ts), frames = ts.length, dur = t1 - t0;
    const g = gpuSamples.filter(s => s.t >= a.wall && s.t <= b.wall);
    const util = g.length ? g.reduce((s, x) => s + x.u, 0) / g.length : null;
    const row = {name, ms: r2(dur), glFrames: gts.length, glFps: r2(gts.length * 1000 / dur), glMean: r2(gts.length ? gts.reduce((s, x) => s + x, 0) / gts.length : null),
      glP95: r2(pct(gst, .95)), glP99: r2(pct(gst, .99)), glWorst: r2(gst.at(-1)), glOver50: gts.filter(x => x > 50).length, glOver100: gts.filter(x => x > 100).length,
      giv: gts.map(x => Math.round(x * 10) / 10), frames, fps: r2(frames * 1000 / dur),
      mean: r2(frames ? ts.reduce((s, x) => s + x, 0) / frames : null), p50: r2(pct(st, .5)), p95: r2(pct(st, .95)), p99: r2(pct(st, .99)), worst: r2(st.at(-1)),
      over50: ts.filter(x => x > 50).length, over100: ts.filter(x => x > 100).length,
      mainMsPerFrame: r2((b.task - a.task) * 1000 / Math.max(1, frames)), scriptMsPerFrame: r2((b.script - a.script) * 1000 / Math.max(1, frames)),
      rendererMsPerFrame: r2((b.renderer - a.renderer) * 1000 / Math.max(1, frames)), gpuProcMsPerFrame: r2((b.gpu - a.gpu) * 1000 / Math.max(1, frames)),
      rendererCpuPct: r2((b.renderer - a.renderer) * 1000 / (b.wall - a.wall) * 100), gpuProcCpuPct: r2((b.gpu - a.gpu) * 1000 / (b.wall - a.wall) * 100),
      allCpuPct: r2((b.all - a.all) * 1000 / (b.wall - a.wall) * 100),
      gpuUtil: r2(util), boardMsPerFrame: r2(util != null ? util / 100 * (b.wall - a.wall) / Math.max(1, frames) : null),
      gpuTimerFrames: gpuF.length, gpuFrameMean: r2(gpuF.length ? gpuF.reduce((s, x) => s + x, 0) / gpuF.length : null), gpuFrameP95: r2(pct(gpuS, .95)), gpuFrameP99: r2(pct(gpuS, .99)), gpuFrameMax: r2(gpuS.at(-1)),
      gpuTimedPct: r2(gpuAll / dur * 100), gpuCtx: Object.fromEntries(Object.entries(byCtx).map(([k, v]) => [k, {n: v.length, mean: r2(v.reduce((s, x) => s + x, 0) / v.length), max: r2(Math.max(...v))}])),
      powerW: g.length ? r2(g.reduce((s, x) => s + (x.w || 0), 0) / g.length) : null, powerMax: g.length ? r2(Math.max(...g.map(s => s.w || 0))) : null,
      clkMean: g.length ? Math.round(g.reduce((s, x) => s + x.clk, 0) / g.length) : null, clkMin: g.length ? Math.min(...g.map(s => s.clk)) : null,
      memClk: g.length ? Math.round(g.reduce((s, x) => s + (x.mclk || 0), 0) / g.length) : null, pstates: [...new Set(g.map(s => s.ps))].join(' '), limitReasons: [...new Set(g.map(s => s.why))].join(' '),
      uploadMBps: r2((up1[0] - up0[0]) / 1048576 / ((t1 - t0) / 1000)), uploadsPerFrame: r2((up1[1] - up0[1]) / Math.max(1, gts.length)),
      passes: (() => { if (!passRows.length) return null; const fr = Math.max(1, passRows.filter(x => x[3] === 0).length); const by = {}; for (const [, l, ms] of passRows) { by[l] ||= {ms: 0, n: 0}; by[l].ms += ms; by[l].n++; }
        return {frames: fr, perFrame: Object.fromEntries(Object.entries(by).sort((a, b) => b[1].ms - a[1].ms).map(([l, v]) => [l, {ms: r2(v.ms / fr), perFrameCount: r2(v.n / fr)}])), total: r2(passRows.reduce((s, x) => s + x[2], 0) / fr)}; })(),
      gfr: gpuF.map(x => Math.round(x * 100) / 100),
      vramPeak: g.length ? Math.max(...g.map(s => s.m)) : null, heapMB: r2(b.heap / 1048576),
      ...(await roomState()), page: await pageState(), iv: ts.map(x => Math.round(x * 10) / 10)};
    rows.push(row);
    if (row.passes) log(name, 'passes', JSON.stringify(row.passes));
    if (shots && /^(wide|close1|pollhold|filter|event|dark|film|t1|t2|t3|flight|arrive|downIn)$/.test(name)) await page.screenshot(process.env.SHOTPNG ? {path: OUT + tag + '-' + name + '.png'} : {path: OUT + tag + '-' + name + '.jpg', type: 'jpeg', quality: 70}).catch(() => {});
    log(name, `GL ${row.glFps}/s mean ${row.glMean} p99 ${row.glP99} worst ${row.glWorst} | rAF ${row.fps}/s mean ${row.mean} p95 ${row.p95} p99 ${row.p99} worst ${row.worst} GPUtimer mean ${row.gpuFrameMean} p99 ${row.gpuFrameP99} max ${row.gpuFrameMax} busy ${row.gpuTimedPct}% up ${row.uploadMBps}MB/s ${row.uploadsPerFrame}/f ${row.powerW}W ${row.clkMean}MHz | rend ${row.rendererMsPerFrame} gpuP ${row.gpuProcMsPerFrame} board ${row.boardMsPerFrame} vram ${row.vramPeak} people ${row.people} seated ${row.seated}`);
    fs.writeFileSync(OUT + tag + '.json', JSON.stringify({meta, rows, errors}, null, 1));
    return row;
  };
  const rosterNick = async (pageName, place) => {
    const r = await getj('/ctl/room-roster' + (pageName === 'auditorium' ? '?page=auditorium' : ''));
    const list = (r.roster || []).filter(x => !place || x.place === place);
    return list.length ? list[Math.floor(list.length / 2)].nick : null;
  };

  if (flags.includes('wideonly')) {
    await cmd('lobby', 'wide');
    await sleep(3000);
    await take('wide', 30000);
  }
  else if (flags.includes('loadonly')) { await take('settled', 10000); }
  else if (tour === 'diag-objects') {
    // Lobby wide shot; hide one big object group at a time and time the GPU passes with it gone.
    await cmd('lobby', 'zoom', {value: 3}); await cmd('lobby', 'wide'); await sleep(3000);
    meta.groups = await ev((drill) => { const w = window.__threeRoom; const seen = new Set(); const out = [];
      const tris = o => { let t = 0; o.traverse(m => { if (m.isMesh && m.geometry) { const g = m.geometry; const n = g.index ? g.index.count / 3 : (g.attributes.position?.count || 0) / 3; t += n * (m.isInstancedMesh ? m.count : 1); } }); return Math.round(t); };
      const meshes = o => { let n = 0; o.traverse(m => { if (m.isMesh || m.isPoints || m.isLine) n++; }); return n; };
      const add = (o, path) => { if (seen.has(o) || o === w.lobbyRoot || o === w.audRoot) return; seen.add(o); out.push({path, name: o.name || o.type, tris: tris(o), meshes: meshes(o), visible: o.visible}); };
      if (drill) { let root = null; w.scene.traverse(o => { if (!root && o.name === drill) root = o; });
        const kids = o => o.children.filter(c => tris(c) > 0);
        const walk = (o, path, depth) => { for (const [i, c] of kids(o).entries()) { const t = tris(c); if (depth < 3 && kids(c).length > 1 && t > tris(root) * .25) walk(c, path + '/' + i, depth + 1); else add(c, path + '/' + i); } };
        walk(root, drill, 0);
      } else { w.scene.children.forEach((o, i) => add(o, 's' + i)); (w.lobbyRoot?.children || []).forEach((o, i) => add(o, 'l' + i)); }
      window.__p82groups = [...seen]; return out.map((g, i) => ({...g, i})); }, process.env.DRILL || null);
    log('groups', JSON.stringify(meta.groups.filter(g => g.visible).map(g => [g.i, g.name, g.tris, g.meshes])));
    await take('base', 5000);
    const cand = meta.groups.filter(g => g.visible && g.meshes > 0).sort((a, b) => b.tris - a.tris).slice(0, +(process.env.TOP || 16));
    for (const g of cand) {
      await ev(i => { window.__p82groups[i].visible = false; }, g.i); await sleep(600);
      await take('hide:' + g.i + ':' + g.name.slice(0, 24), 2500);
      await ev(i => { window.__p82groups[i].visible = true; }, g.i); await sleep(400);
    }
    await take('base2', 5000);
  }
  else if (tour.startsWith('diag')) {
    const room = tour === 'diag-aud' ? 'auditorium' : 'lobby';
    await cmd(room, 'zoom', {value: 3}); await cmd(room, 'wide'); if (room === 'auditorium') await cmd(room, 'house', {value: 'up'});
    await sleep(3000);
    await take('wide', 10000);
    const nick = await rosterNick(room, room === 'lobby' ? 'lobby' : null) || await rosterNick(room);
    await take('in1', 3000, () => cmd(room, 'follow', {nick}));
    await take('close1', 8000);
    await take('out1', 3000, () => cmd(room, 'wide'));
    await take('wide1', 6000);
    if (room === 'auditorium') { await take('down', 6000, () => cmd(room, 'house', {value: 'down'})); await take('dark', 6000); await take('up', 6000, () => cmd(room, 'house', {value: 'up'})); }
    if (shots) { await cmd(room, 'wide'); await sleep(2500); await page.screenshot({path: OUT + tag + '-still.png'}); }
  }
  else if (tour === 'lobby') {
    await cmd('lobby', 'zoom', {value: 3});
    await cmd('lobby', 'wide');
    await take('wide', short ? 8000 : 10000);
    for (let i = 1; i <= (short ? 1 : 3); i++) {
      const nick = await rosterNick('lobby', 'lobby') || await rosterNick('lobby');
      await take('in' + i, 3000, () => cmd('lobby', 'follow', {nick}));
      await take('close' + i, 4000);
      await take('out' + i, 3000, () => cmd('lobby', 'wide'));
      await take('wide' + i, 3000);
    }
    await take('pollroll', 6000, () => cmd('lobby', 'pollscreen', {on: true}));
    await take('pollin', 3000, () => cmd('lobby', 'pollzoom'));
    await take('pollhold', short ? 3000 : 4000);
    await take('pollout', 3000, () => cmd('lobby', 'wide'));
    if (!short) await take('pollwide', 4000);
    await cmd('lobby', 'pollscreen', {on: false});
    await take('pollup', 5000);
    await take('filter', short ? 6000 : 10000, () => cmd('lobby', 'setting', {key: 'cinemaFilter', value: '1'}));
    await cmd('lobby', 'setting', {key: 'cinemaFilter', value: 'off'});
    await take('filteroff', 4000);
    await take('event', short ? 15000 : 25000, () => cmd('lobby', 'runEvent', {event: 'yee-vs-pepe', requestId: 'p82-' + Date.now()}));
    await take('after', 6000, () => cmd('lobby', 'wide'));
  } else if (tour === 'city') {
    // City view (queue 109): wide shot, the pull-out, held at the City view zoom, and back.
    await cmd('lobby', 'zoom', {value: 3}); await cmd('lobby', 'wide'); await sleep(3000);
    await take('wide', 20000);
    await take('pull', 8000, () => cmd('lobby', 'setting', {key: 'cityview', value: true}));
    await take('city', short ? 60000 : 120000);
    if (shots) await page.screenshot({path: OUT + tag + '-city.jpg', type: 'jpeg', quality: 70}).catch(() => {});
    await take('back', 8000, () => cmd('lobby', 'setting', {key: 'cityview', value: false}));
  } else if (tour === 'aud') {
    await cmd('auditorium', 'zoom', {value: 3});
    await cmd('auditorium', 'house', {value: 'up'});
    await cmd('auditorium', 'screen', {value: 'auto'});
    await cmd('auditorium', 'wide');
    await sleep(3000);
    await take('wide', short ? 8000 : 10000);
    for (let i = 1; i <= (short ? 1 : 2); i++) {
      const nick = await rosterNick('auditorium', null);
      await take('in' + i, 3000, () => cmd('auditorium', 'follow', {nick}));
      await take('close' + i, 4000);
      await take('out' + i, 3000, () => cmd('auditorium', 'wide'));
      await take('wide' + i, 3000);
    }
    await take('down', short ? 5000 : 6000, () => cmd('auditorium', 'house', {value: 'down'}));
    await take('dark', short ? 3000 : 5000);
    await take('up', short ? 5000 : 6000, () => cmd('auditorium', 'house', {value: 'up'}));
    if (!short) await take('settle', 3000);
    const nick = await rosterNick('auditorium', null);
    await take('downIn', 6000, async () => { await cmd('auditorium', 'house', {value: 'down'}); await cmd('auditorium', 'follow', {nick}); });
    await take('upOut', 6000, async () => { await cmd('auditorium', 'house', {value: 'up'}); await cmd('auditorium', 'wide'); });
    await take('film', short ? 6000 : 10000, () => cmd('auditorium', 'screen', {value: 'film'}));
    await cmd('auditorium', 'screen', {value: 'auto'});
    for (const t of (short ? ['t1', 't3'] : ['t1', 't2', 't3'])) {
      await take(t, short ? 9000 : 14000, () => cmd('auditorium', 'shot', {value: t}));
      await cmd('auditorium', 'shot', {value: 'stop'});
      await sleep(2500);
    }
    await cmd('auditorium', 'wide');
    await take('event', short ? 15000 : 25000, () => cmd('auditorium', 'runEvent', {event: 'beach-ball', requestId: 'p82-' + Date.now()}));
    await take('after', 5000, () => cmd('auditorium', 'wide'));
  } else {
    // fly: A = the lobby page's pre-rendered transition video (OBS would cut to the auditorium source at its end);
    //      B = the live flight inside the one 3D source, there and back
    await cmd('lobby', 'wide');
    await take('wide', 8000);
    const world = (await getj('/ctl/state')).screens.filter(s => s.page === 'lobby').sort((a, b) => b.ts - a.ts)[0];
    meta.worldId = world?.id;
    const flightDone = async (toHall) => {
      const t = Date.now();
      await sleep(1500);
      if (arm === 'A') for (let i = 0; i < 75; i++) { if (await ev(() => [...document.querySelectorAll('video')].some(v => /transition/.test(v.currentSrc || v.src) && !v.paused && v.currentTime > 0))) break; await sleep(200); }
      while (Date.now() - t < 100000) {
        const done = arm === 'B'
          ? await ev(dest => { const f = window.__threeRoom?.flight; return !!f && !f.direction && !f.destination && f.part === dest; }, toHall ? 'aud' : 'lobby')
          : await ev(() => { const v = [...document.querySelectorAll('video')].find(v => /transition/.test(v.currentSrc || v.src)); return !v || v.ended || (v.duration > 0 && v.currentTime >= v.duration - 0.1) || v.style.display === 'none'; });
        if (done) break;
        await sleep(200);
      }
      meta['flightMs' + (toHall ? 'In' : 'Back')] = Date.now() - t;
    };
    await take('flight', () => flightDone(true), () => cmd('lobby', 'fly', {id: world?.id}));
    await take('arrive', 6000);
    if (arm === 'B') {
      await take('flightBack', () => flightDone(false), () => cmd('lobby', 'flyback', {id: world?.id}));
      await take('back', 6000);
    }
  }
  meta.endState = await pageState();
  if (profiling) { const prof = (await cdp.send('Profiler.stop')).profile; fs.mkdirSync(DIR + '/profiles', {recursive: true}); fs.writeFileSync(DIR + '/profiles/' + tag + '.cpuprofile', JSON.stringify(prof)); }

  // ---- trace: presented frames per window (renderer that emitted our marks)
  if (!noTrace) {
    const done = new Promise(r => { traceDone.resolve = r; });
    await bcdp.send('Tracing.end');
    const res = await Promise.race([done, sleep(120000).then(() => null)]);
    if (res?.stream) {
      const parts = [];
      for (;;) { const x = await bcdp.send('IO.read', {handle: res.stream, size: 8 * 1024 * 1024}); parts.push(Buffer.from(x.data, x.base64Encoded ? 'base64' : 'utf8')); if (x.eof) break; }
      await bcdp.send('IO.close', {handle: res.stream});
      const gz = Buffer.concat(parts);
      if (profiling || flags.includes('keeptrace')) { fs.mkdirSync(DIR + '/profiles', {recursive: true}); fs.writeFileSync(DIR + '/profiles/' + tag + '.trace.json.gz', gz); }
      const raw = gunzipSync(gz);
      meta.traceMB = r2(raw.length / 1048576); meta.traceLoss = res.dataLossOccurred;
      const events = [];
      const want = /"name":"(PipelineReporter|b:[^"]*|e:[^"]*|p82nav)"/;
      let off = 0;
      while (off < raw.length) {
        let end = raw.indexOf(10, off + (1 << 20)); if (end < 0) end = raw.length;
        for (const line of raw.toString('utf8', off, end).split('\n')) {
          if (!want.test(line)) continue;
          const s = line.trim().replace(/^\{"traceEvents":\[/, '').replace(/^\[/, '').replace(/,$/, '').replace(/\]\s*,\s*"metadata".*$/, '').replace(/\]\}$/, '');
          try { events.push(JSON.parse(s)); } catch {}
        }
        off = end + 1;
      }
      const marks = events.filter(e => /^(b|e):/.test(e.name));
      const rpid = marks[0]?.pid;
      const rep = e => e.args?.frame_reporter ?? e.args?.chrome_frame_reporter;
      const reports = events.filter(e => e.name === 'PipelineReporter' && e.pid === rpid && rep(e));
      for (const row of rows) {
        const b = marks.find(e => e.name === 'b:' + row.name), e2 = marks.find(e => e.name === 'e:' + row.name);
        if (!b || !e2) continue;
        const inside = reports.filter(e => e.ts >= b.ts && e.ts < e2.ts);
        const seen = new Map();
        for (const e of inside) { const f = rep(e); if (f.state === 'STATE_PRESENTED_ALL') { const k = [f.frame_source, f.layer_tree_host_id, f.frame_sequence].join('/'); if (!seen.has(k)) seen.set(k, e.ts + (e.dur || 0)); } }
        const ends = [...seen.values()].sort((x, y) => x - y);
        const gaps = ends.slice(1).map((t, i) => (t - ends[i]) / 1000);
        row.presented = ends.length; row.presentedFps = r2(ends.length * 1e6 / (e2.ts - b.ts));
        row.presentedWorst = r2(gaps.length ? Math.max(...gaps) : null); row.presentedP99 = r2(pct(q(gaps), .99)); row.piv = gaps.map(x => Math.round(x * 10) / 10);
        row.dropped = inside.filter(e => rep(e).state === 'STATE_DROPPED').length;
        row.missingContent = inside.filter(e => rep(e).has_missing_content).length;
      }
      log('trace', meta.traceMB, 'MB, reports', reports.length, 'loss', res.dataLossOccurred);
    } else log('trace export failed');
  }
  meta.errors = errors.length;
  fs.writeFileSync(OUT + tag + '.json', JSON.stringify({meta, rows, errors}, null, 1));
  log('done', tag, 'errors', errors.length);
} catch (e) {
  log('FAIL', String(e.stack || e).slice(0, 600));
  meta.fail = String(e).slice(0, 300);
  fs.writeFileSync(OUT + tag + '.json', JSON.stringify({meta, rows, errors}, null, 1));
} finally {
  try { await bcdp?.send('Browser.close'); } catch {}
  await sleep(2500);
  try { process.kill(edge.pid, 0); log('edge still up, killing', edge.pid); execFileSync('taskkill', ['/PID', String(edge.pid), '/F']); } catch {}
  smiProc.kill();
  if (cold) fs.rmSync(profileDir, {recursive: true, force: true});
  await sleep(800);
  process.exit(0);
}
