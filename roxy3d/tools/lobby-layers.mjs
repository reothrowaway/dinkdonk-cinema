// node roxy3d/tools/lobby-layers.mjs <baseUrl> [page=lobby-qa.html] [warm=60] [extraQuery=]
// Lobby compositor census (avenue 7, 5 Dec 2026). Headless Edge (GPU on), 2560x1440, real chat (?everyone=1).
// After <warm> s: director off, zoom 2.6; then the layer tree at wide, at a close-up (random real chatter) and wide
// again: layer count, drawing layers, megapixels, grouped by element and compositing reason. Also counts layer-tree
// churn (added/removed/moved/resized drawing layers) over 10 s settled. Prints a summary and writes JSON next to
// itself (res/lobby-layers-<label>.json). PORT (default 18777) = Edge debug port. Claude ports only.
import { spawn, execSync } from 'node:child_process';
import { writeFileSync, mkdirSync, rmSync } from 'node:fs';

const [base, page = 'lobby-qa.html', warm = '60', extra = ''] = process.argv.slice(2);
const label = process.env.LABEL || page.replace(/\W+/g, '_') + (extra ? '_' + extra.replace(/\W+/g, '_') : '');
const port = +(process.env.PORT || 18777);
const W = 2560, H = 1440;
const here = (p) => new URL(p, import.meta.url).pathname.slice(1);
mkdirSync(here('./res'), { recursive: true });
const prof = here(`./edge-ll-${port}`);
const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const killEdge = () => { try { execSync(`powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \\"name='msedge.exe'\\" | Where-Object { $_.CommandLine -like '*--remote-debugging-port=${port}*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }"`, { stdio: 'ignore' }); } catch {} };
process.on('exit', killEdge);
for (const s of ['SIGINT', 'SIGTERM']) process.on(s, () => process.exit(130));
process.on('unhandledRejection', (e) => { console.error(e); process.exit(1); });
spawn(EDGE, ['--headless=new', '--ignore-gpu-blocklist', '--enable-gpu-rasterization', '--hide-scrollbars',
  '--disable-renderer-backgrounding', '--disable-background-timer-throttling', '--disable-backgrounding-occluded-windows',
  '--autoplay-policy=no-user-gesture-required', ...(process.env.UNCAP === '1' ? ['--disable-gpu-vsync', '--disable-frame-rate-limit'] : []),
  `--remote-debugging-port=${port}`, `--user-data-dir=${prof}`, `--window-size=${W},${H}`, 'about:blank'], { stdio: 'ignore' });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let target;
for (let i = 0; i < 80 && !target; i++) { await sleep(250); try { target = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find((t) => t.type === 'page'); } catch {} }
const ws = new WebSocket(target.webSocketDebuggerUrl); await new Promise((r) => ws.addEventListener('open', r));
let id = 0; const pend = new Map(); let onTree = null; let lastTree = null; const errors = [];
ws.addEventListener('message', (e) => { const m = JSON.parse(e.data);
  if (m.id && pend.has(m.id)) { pend.get(m.id)(m.result || { error: m.error }); pend.delete(m.id); }
  else if (m.method === 'LayerTree.layerTreeDidChange' && m.params.layers) { lastTree = m.params.layers; onTree?.(m.params.layers); }
  else if (m.method === 'Runtime.exceptionThrown') errors.push(JSON.stringify(m.params.exceptionDetails).slice(0, 300));
  else if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') errors.push(m.params.args.map((a) => a.value ?? a.description ?? '').join(' ').slice(0, 300)); });
const send = (method, params = {}) => new Promise((r) => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
const evalJs = async (expr) => (await send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true })).result?.value;
const ctl = (cmd, f = {}) => fetch(base + '/ctl/cmd', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ page: 'lobby', cmd, ...f }) }).then((r) => r.json()).catch(() => null);

await send('Runtime.enable');
await send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 1, mobile: false });
const url = `${base}/${page}?everyone=1&fit=cover&relay=127.0.0.1:18772${extra ? '&' + extra : ''}`;
await send('Page.enable'); await send('Page.navigate', { url });
console.log(`${label}: ${url}; warming ${warm} s`);
await sleep(+warm * 1000);
await send('DOM.enable'); await send('DOM.getDocument', { depth: 0 });
await send('LayerTree.enable');
const names = new Map();
const nameOf = async (bid) => { if (!bid) return '(none)'; if (names.has(bid)) return names.get(bid);
  const n = (await send('DOM.describeNode', { backendNodeId: bid })).node; let s = '?';
  if (n) { const a = n.attributes || []; const at = (k) => { const i = a.indexOf(k); return i >= 0 ? a[i + 1] : ''; };
    s = (n.nodeName || '').toLowerCase() + (at('id') ? '#' + at('id') : '') + (at('class') ? '.' + at('class').trim().split(/\s+/).slice(0, 2).join('.') : ''); }
  names.set(bid, s); return s; };
const why = async (lid) => { const r = await send('LayerTree.compositingReasons', { layerId: lid }); return (r.compositingReasonIds || r.compositingReasons || []).join(','); };
const fresh = async () => { lastTree = null; for (let i = 0; i < 40 && !lastTree; i++) await sleep(100); return lastTree || []; };
async function census(tag) {
  const ls = await fresh(); const draw = ls.filter((l) => l.drawsContent);
  const groups = new Map(), reasons = new Map(); let mp = 0;
  for (const L of draw) { const nm = (await nameOf(L.backendNodeId)).replace(/#[\w-]*\d[\w-]*/, '#*'); const r = await why(L.layerId);
    for (const x of r.split(',').filter(Boolean)) reasons.set(x, (reasons.get(x) || 0) + 1);
    const k = `${nm}  [${r}]`; const g = groups.get(k) || { n: 0, mp: 0 }; g.n++; g.mp += L.width * L.height / 1e6; mp += L.width * L.height / 1e6; groups.set(k, g); }
  const out = { tag, layers: ls.length, drawing: draw.length, mp: +mp.toFixed(1), reasons: Object.fromEntries([...reasons].sort((a, b) => b[1] - a[1])),
    groups: [...groups].sort((a, b) => b[1].n - a[1].n || b[1].mp - a[1].mp).map(([k, g]) => ({ k, n: g.n, mp: +g.mp.toFixed(2) })) };
  console.log(`\n[${tag}] ${out.layers} layers, ${out.drawing} drawing, ${out.mp} MP`);
  console.log('  reasons: ' + Object.entries(out.reasons).slice(0, 8).map(([k, v]) => `${k} ${v}`).join(', '));
  for (const g of out.groups.slice(0, +(process.env.TOP || 25))) console.log(`  x${String(g.n).padStart(3)} ${g.mp.toFixed(2).padStart(7)} MP  ${g.k}`);
  return out;
}
async function churn(secs) {
  let prev = null; const S = { updates: 0, add: 0, rem: 0, moved: 0, resized: 0, movedMP: 0, resizedMP: 0 };
  const tally = { add: new Map(), rem: new Map(), moved: new Map(), resized: new Map() };
  const bump = (m, b) => m.set(b ?? 0, (m.get(b ?? 0) || 0) + 1);
  onTree = (ls) => { const cur = new Map(ls.filter((l) => l.drawsContent).map((l) => [l.layerId, l]));
    if (prev) { S.updates++;
      for (const [k, l] of cur) { const p = prev.get(k); if (!p) { S.add++; bump(tally.add, l.backendNodeId); continue; }
        if (p.offsetX !== l.offsetX || p.offsetY !== l.offsetY) { S.moved++; S.movedMP += l.width * l.height / 1e6; bump(tally.moved, l.backendNodeId); }
        else if (p.width !== l.width || p.height !== l.height) { S.resized++; S.resizedMP += l.width * l.height / 1e6; bump(tally.resized, l.backendNodeId); } }
      for (const [k, p] of prev) if (!cur.has(k)) { S.rem++; bump(tally.rem, p.backendNodeId); } }
    prev = cur; };
  await sleep(secs * 1000); onTree = null;
  const named = {};
  for (const [kind, m] of Object.entries(tally)) { const agg = new Map();
    for (const [b, n] of m) { const nm = (await nameOf(b)).replace(/#[\w-]*\d[\w-]*/, '#*'); agg.set(nm, (agg.get(nm) || 0) + n); }
    named[kind] = [...agg].sort((a, b) => b[1] - a[1]).slice(0, 8).map(([k, n]) => `${k} x${n}`); }
  const out = { secs, ...S, movedMP: +S.movedMP.toFixed(1), resizedMP: +S.resizedMP.toFixed(1), named };
  console.log(`
[churn ${secs} s] updates ${S.updates}, +${S.add} -${S.rem}, moved ${S.moved} (${out.movedMP} MP), resized ${S.resized} (${out.resizedMP} MP)`);
  for (const [k, v] of Object.entries(named)) console.log(`  ${k}: ${v.join(', ')}`);
  return out;
}
const info = await evalJs(`({walkers: document.querySelectorAll('.w').length, els: document.getElementsByTagName('*').length, canvases: document.querySelectorAll('canvas').length, videos: document.querySelectorAll('video').length})`);
console.log('page:', JSON.stringify(info));
if (process.env.JS) { console.log('JS:', JSON.stringify(await evalJs(process.env.JS), null, 1)); if (process.env.ONLYJS) { ws.close(); killEdge(); await sleep(1500); try { rmSync(prof, { recursive: true, force: true }); } catch {} process.exit(0); } }
await ctl('director', { on: false }); await ctl('zoom', { value: 2.6 }); await ctl('wide'); await sleep(4000);
const res = { label, url, info, errors };
res.wide = await census('wide');
res.churn = await churn(10);
await ctl('random'); await sleep(5000);
res.close = await census('close');
await ctl('wide'); await sleep(5000);
res.wide2 = await census('wide-again');
await ctl('director', { on: true });
writeFileSync(here(`./res/lobby-layers-${label}.json`), JSON.stringify(res, null, 1));
console.log(`\nerrors: ${errors.length}${errors.length ? '\n  ' + [...new Set(errors)].slice(0, 5).join('\n  ') : ''}`);
ws.close(); killEdge(); await sleep(1500); try { rmSync(prof, { recursive: true, force: true }); } catch {}
process.exit(0);
