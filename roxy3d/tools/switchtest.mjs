// node switchtest.mjs <host url (rooms-qa.html?...)> <label> [warm=40] [cycles=4]   (2 Dec 2026, Claude)
// Both rooms in one page (standby-webgl/rooms-qa.html): headless Edge (GPU, vsync 60, 2560x1440) records every frame
// inside each room's iframe (same origin), then switches the shown room every 12 s. Prints per switch the newly shown
// room's worst frame gap and late frames in its first 3 s, and the settled frame rate of each room while shown and
// while off (is the off room still running, and what does it cost the shown one). Never the live server (18770).
import { spawn, execSync } from 'node:child_process';
import { rmSync } from 'node:fs';
const [url, label = 'run', warm = '40', cycles = '4'] = process.argv.slice(2);
if (/:18770\b/.test(url)) { console.error('refusing the live server'); process.exit(1); }
const port = 9640 + Math.floor(Math.random() * 40);
const prof = new URL(`./edge-switch-${port}`, import.meta.url).pathname.slice(1);
spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', ['--headless=new', '--ignore-gpu-blocklist', '--enable-gpu-rasterization',
  '--hide-scrollbars', '--disable-renderer-backgrounding', '--disable-background-timer-throttling', '--autoplay-policy=no-user-gesture-required',
  `--remote-debugging-port=${port}`, `--user-data-dir=${prof}`, '--window-size=2560,1440', 'about:blank'], { stdio: 'ignore' });
const kill = () => { try { execSync(`powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \\"Name='msedge.exe'\\" | Where-Object { $_.CommandLine -like '*edge-switch-${port}*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }"`); } catch {} try { rmSync(prof, { recursive: true, force: true }); } catch {} };
process.on('exit', kill);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let t; for (let i = 0; i < 80 && !t; i++) { await sleep(250); try { t = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find((x) => x.type === 'page'); } catch {} }
const ws = new WebSocket(t.webSocketDebuggerUrl); await new Promise((r) => ws.addEventListener('open', r));
let id = 0; const pend = new Map(); const errs = []; const sessions = {}; const iframeSessions = [];
ws.addEventListener('message', (e) => { const m = JSON.parse(e.data); if (m.id && pend.has(m.id)) { pend.get(m.id)(m.result); pend.delete(m.id); }
  if (m.method === 'Target.attachedToTarget' && m.params.targetInfo.type === 'iframe') iframeSessions.push(m.params.sessionId);
  if (m.method === 'Runtime.exceptionThrown') errs.push((m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text).slice(0, 160)); });
const send = (method, params = {}, sessionId) => new Promise((r) => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method, params, ...(sessionId ? { sessionId } : {}) })); });
const ev = async (x, sessionId) => (await send('Runtime.evaluate', { expression: x, returnByValue: true, awaitPromise: true }, sessionId))?.result?.value;
await send('Runtime.enable');
await send('Target.setAutoAttach', { autoAttach: true, waitForDebuggerOnStart: false, flatten: true });
await send('Emulation.setDeviceMetricsOverride', { width: 2560, height: 1440, deviceScaleFactor: 1, mobile: false });
await send('Page.navigate', { url });
await sleep(+warm * 1000);
// rooms in their own process: which room each attached iframe session holds (its url is empty when it attaches)
for (const sid of iframeSessions) { const path = await ev('location.pathname', sid); for (const r of ['lobby', 'auditorium']) if (path?.endsWith(`/${r}.html`)) sessions[r] = sid; }
// a frame recorder inside each room (wall-clock ms, so rooms in other processes compare); a room in its own process
// (?split=1) is reached through its own DevTools session, a same-origin one through the host
const rooms = await ev(`Object.keys(DD_ROOMS.shown ? { lobby: 1, auditorium: 1 } : {}).filter((n) => document.getElementById(n))`);
const inRoom = (room, expr) => sessions[room] ? ev(expr, sessions[room]) : ev(`(() => { const w = document.getElementById('${room}').contentWindow; return ((window, document) => (${expr}))(w, w.document); })()`);
const REC = `(() => { if (!window.__sw) { window.__sw = []; const o = window.performance.timeOrigin; (function f(ts) { window.__sw.push(o + ts); if (window.__sw.length > 30000) window.__sw.splice(0, 15000); window.requestAnimationFrame(f); })(window.performance.now()); } return document.querySelectorAll('.w').length; })()`;
const counts = {};
for (const r of rooms) counts[r] = await inRoom(r, REC);
const mode = await ev('DD_ROOMS.mode');
const stats = (ts) => { const g = []; for (let i = 1; i < ts.length; i++) g.push(ts[i] - ts[i - 1]); return { n: ts.length, worst: g.length ? Math.max(...g) : null, late: g.filter((x) => x > 25).length, fps: ts.length > 1 ? (ts.length - 1) / ((ts.at(-1) - ts[0]) / 1000) : 0 }; };
const now = () => ev('performance.timeOrigin + performance.now()');
const read = (room, from, to) => inRoom(room, `window.__sw.filter((x) => x >= ${from} && x < ${to})`);
console.log(`${label}: mode ${mode}, rooms ${rooms.join('+')}, walkers ${JSON.stringify(counts)}, separate processes: ${Object.keys(sessions).join(',') || 'none'}`);
let room = await ev('DD_ROOMS.shown()');
if (rooms.length > 1) for (let c = 0; c < +cycles; c++) {
  const other = room === 'lobby' ? 'auditorium' : 'lobby';
  await sleep(9000);
  const a = await now();
  await ev(`DD_ROOMS.show('${other}')`);
  await sleep(3000);
  const b = await now();
  const shownNew = stats(await read(other, a, b)), offNow = stats(await read(room, a, b));
  console.log(`  switch ${c + 1}: ${room} -> ${other}  new room first 3 s: worst ${shownNew.worst?.toFixed(0)} ms, late ${shownNew.late}, ${shownNew.fps.toFixed(1)} fps | room now off: ${offNow.fps.toFixed(1)} fps`);
  room = other;
}
// settled: 10 s with the auditorium shown (if loaded)
const main = rooms.includes('auditorium') ? 'auditorium' : rooms[0];
await ev(`DD_ROOMS.show('${main}')`); await sleep(4000);
const a = await now(); await sleep(10000); const b = await now();
for (const r of rooms) { const st = stats(await read(r, a, b)); console.log(`  settled, ${main} shown: ${r} ${st.fps.toFixed(1)} fps, late ${st.late}, worst ${st.worst?.toFixed(0)} ms${r === main ? '' : ' (off)'}`); }
console.log(errs.length ? `page errors: ${errs.slice(0, 4).join(' | ')}` : 'page errors: none');
process.exit(0);
