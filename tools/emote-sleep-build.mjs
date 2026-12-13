// Sleeping emotes (15 Nov 2026): closed eyes for every DGG emote, kept in shared/emote-sleep.json.
//   node tools/emote-sleep-build.mjs capture <dir>      still frame of every emote: <dir>/native/<name>.png (1x, see-through)
//                                                       and <dir>/zoom/<name>.png (pixel-exact, native-pixel rulers, for labelling)
//   node tools/emote-sleep-build.mjs bake <labels.json>  eye boxes (native px) -> shared/emote-sleep.json
// Explicit lid colors win. Always resample the stroke from the still, even in old labels with line.
// Otherwise sample a ring for the lid. Check the result against
// the cheek, especially under hats and next to white eyes. An optional eye.mask is a native-px SVG
// fill path for non-elliptical eyes. The arc still uses x, y, rx and ry. Both rotate together.
//   node tools/emote-sleep-build.mjs sheets <dir>        review sheets (awake | asleep) -> <dir>/sheet-NN.png
// Set CATALOG=/path/to/snapshot to use local emotes.json + emotes.css and their images for another season.
// Bake merges into the existing map. Use Name@filename.ext for a variant, Name for the default.
// A numeric frame selects a decoded image frame (0 also freezes APNGs). bg selects a CSS sprite.
// Headless Edge against the local server (BASE, default http://127.0.0.1:18770); closed by tools/edgeguard.mjs.
import { spawn } from 'node:child_process';
import { writeFileSync, readFileSync, mkdirSync, existsSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { guard } from './edgeguard.mjs';

const HERE = dirname(fileURLToPath(import.meta.url));
const ROOT = join(HERE, '..');
const BASE = process.env.BASE || 'http://127.0.0.1:18770';
const catalog = encodeURIComponent(process.env.CATALOG || '/dgg');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const [cmd, arg] = process.argv.slice(2);
if (!['capture', 'bake', 'sheets'].includes(cmd) || !arg) { console.error('capture <dir> | bake <labels.json> | sheets <dir>'); process.exit(1); }

const port = 9600 + Math.floor(Math.random() * 100);
const prof = join(tmpdir(), `edge-sleep-${port}`);   // (edgeguard closes every msedge with this name in its command line)
mkdirSync(prof, { recursive: true });
const done = guard(prof, 20);
spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', ['--headless=new', '--hide-scrollbars',
  `--remote-debugging-port=${port}`, `--user-data-dir=${prof}`, '--window-size=1920,1080', 'about:blank'], { stdio: 'ignore' });

let t; for (let i = 0; i < 80 && !t; i++) { await sleep(250); try { t = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find((x) => x.type === 'page'); } catch { /* not up */ } }
const ws = new WebSocket(t.webSocketDebuggerUrl); await new Promise((r) => ws.addEventListener('open', r));
let id = 0; const pend = new Map(); const errs = [];
ws.addEventListener('message', (e) => { const m = JSON.parse(e.data); if (m.id && pend.has(m.id)) { pend.get(m.id)(m); pend.delete(m.id); }
  if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') errs.push(JSON.stringify(m.params.args).slice(0, 300));
  if (m.method === 'Log.entryAdded' && m.params.entry.level === 'error') errs.push(m.params.entry.text + ' ' + m.params.entry.url);
  if (m.method === 'Runtime.exceptionThrown') errs.push(JSON.stringify(m.params.exceptionDetails).slice(0, 300)); });
const send = (method, params = {}) => new Promise((r) => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
const js = async (expression) => {
  const r = (await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true })).result;
  if (r.exceptionDetails) throw new Error(JSON.stringify(r.exceptionDetails).slice(0, 400));
  return r.result?.value;
};
await send('Log.enable'); await send('Page.enable'); await send('Runtime.enable');
const open = async (url, w = 1920, h = 1080) => {
  await send('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: 1, mobile: false });
  await send('Page.navigate', { url });
  for (let i = 0; i < 120; i++) { await sleep(250); if (await js('!!window.READY').catch(() => false)) break; }
  if (!await js('!!window.READY')) throw new Error('Page not ready: ' + url + ' ' + errs.join(' '));
};
const shot = async (clip, transparent = false) => {
  await send('Emulation.setDefaultBackgroundColorOverride', transparent ? { color: { r: 0, g: 0, b: 0, a: 0 } } : {});
  const r = await send('Page.captureScreenshot', { format: 'png', clip: { ...clip, scale: 1 }, captureBeyondViewport: true });
  return Buffer.from(r.result.data, 'base64');
};

// DGG names are case-sensitive, Windows filenames aren't (monkaVirus and monkaVIRUS).
function frameStem(name, names) {
  return names.some(n => n !== name && n.toLowerCase() === name.toLowerCase())
    ? name + '-' + Buffer.from(name).toString('hex') : name;
}

if (cmd === 'capture') {
  mkdirSync(join(arg, 'native'), { recursive: true });
  mkdirSync(join(arg, 'zoom'), { recursive: true });
  await open(`${BASE}/tools/emote-sleep.html?catalog=${catalog}&mode=cap`, 3000, 3000);
  await js("document.body.style.background = 'transparent'; document.documentElement.style.background = 'transparent'");
  const names = await js('NAMES');
  const index = {};
  for (const n of names) {
    const b = await js(`show(${JSON.stringify(n)}, 1, 0)`);
    await sleep(60);
    writeFileSync(join(arg, 'native', `${frameStem(n, names)}.png`), await shot({ x: b.x, y: b.y, width: b.w, height: b.h }, true));
    const s = Math.max(4, Math.min(12, Math.floor(Math.min(360 / b.h, 900 / b.w))));
    await js(`document.body.style.background = '#808080'`);
    const z = await js(`show(${JSON.stringify(n)}, ${s}, 1)`);
    await sleep(60);
    writeFileSync(join(arg, 'zoom', `${frameStem(n, names)}.png`), await shot({ x: z.x - 9 * s, y: z.y - 9 * s, width: (z.w + 18) * s, height: (z.h + 18) * s }));
    await js(`document.body.style.background = 'transparent'`);
    index[n] = { w: b.w, h: b.h, zoom: s, animated: b.animated };
  }
  writeFileSync(join(arg, 'index.json'), JSON.stringify(index, null, 1));
  console.log('captured', names.length, 'animated', Object.values(index).filter((x) => x.animated).length);
}

// Reviewed native stroke pixels in eye order. Some tiny rims blend into the skin,
// or a nearby prop outranks the outline. Pin the sampling location to that drawing
// only. A replacement image and any unmarked eyes use the ordinary search.
const strokePoints = {
  'FeelsStrongMan@674bfb8c767d5.png': [[13, 31], [23, 30]], // dark lower contour, brows are washed out
  'Cucked@6af524fb3534d.gif': [[13, 11], [13, 11]], // upper rim, clear of the propeller
  'ItsFine@66b1b204d51fc.png': [[14, 14]], // neutral outline beside the maroon mark
  'ASLAN@5de1769d04221.png': [null, [2, 15]], // cheek, clear of the red nose
  'ComfyFerret@5fc72756d0d9a.png': [[15, 15]], // upper eye rim
  'ALARMA@6976cd604d448.gif': [[14, 4], [51, 5]], // dark outer edges above the glow
  'PEPE@6157386b7d2fc.png': [[8, 13], [26, 6]],
  'pepeJAM@62bed8c0a191c.png': [[30, 7]],
  'peepoShy@672490abdbdb5.png': [[19, 5], [34, 6]],
  'PepoPunch@6900117b76697.png': [null, [36, 7]],
};

// Run on the native still in the page. Return one real pixel of the outline, brow or
// nearby face contour. A global darkest pixel usually belongs to the pupil or a hat.
function sampleStroke(eye, eyes, lid, at, lum, point) {
  if (point) {
    const pixel = at(...point);
    if (!pixel) throw new Error('Missing reviewed outline pixel at ' + point);
    return pixel;
  }
  const { x, y, rx, ry } = eye;
  const skin = lid.slice(1).match(/../g).map(v => parseInt(v, 16));
  const light = lum(skin);
  const green = skin[1] > Math.max(skin[0], skin[2]) + 8;
  const spread = p => Math.max(...p) - Math.min(...p);
  const radius = (e, dx, dy) => {
    const t = (e.rot || 0) * Math.PI / 180;
    return Math.hypot((dx * Math.cos(t) + dy * Math.sin(t)) / e.rx,
      (dy * Math.cos(t) - dx * Math.sin(t)) / e.ry);
  };
  const neutral = spread(skin) < 20;
  const hi = skin.indexOf(Math.max(...skin)), lo = skin.indexOf(Math.min(...skin));
  let best = null, score = Infinity;
  const r = Math.ceil(Math.max(rx, ry)) + (green ? 12 : 10);
  for (let j = Math.floor(y) - r; j <= y + r; j++) for (let i = Math.floor(x) - r; i <= x + r; i++) {
    const p = at(i, j);
    if (!p) continue;
    const dx = i + .5 - x, dy = j + .5 - y;
    const d = radius(eye, dx, dy);
    if (d < .78 || eyes.some(e => e !== eye && radius(e, i + .5 - e.x, j + .5 - e.y) < .78)) continue;
    const distance = Math.hypot(dx, dy) * Math.abs(1 - 1 / d);
    const l = lum(p);
    // Prefer a dark run beside lighter pixels over an isolated speck or a solid shadow.
    let support = 0, edge = 0;
    for (const [u, v] of [[1,0],[-1,0],[0,1],[0,-1],[1,1],[-1,1],[1,-1],[-1,-1]]) {
      const q = at(i + u, j + v);
      if (!q) continue;
      if (Math.abs(lum(q) - l) < 32 && lum(q) < light * .85) support++;
      edge = Math.max(edge, lum(q) - l);
    }
    const ink = p[1] - Math.max(p[0], p[2]);
    // Dark green strokes are easy to lose to a black pupil, white highlight or red trim.
    // Other colored faces favor ink with a similar hue. Keep neutral ink on monochrome art.
    let color = 0;
    if (green) color = ink < 2 ? 500 : Math.max(0, 20 - ink) * 1.65 + Math.max(0, 7 - ink) * 5;
    else if (!neutral) {
      // Exclude bright trim, red noses and props beside a tiny face.
      color = Math.max(0, 10 - (p[hi] - p[lo])) * 1.4 + Math.max(0, spread(p) - 64) * 1.5;
      if (skin[0] > skin[1] && skin[1] > skin[2]) color += Math.max(0, p[2] - p[1]);
    } else color = Math.max(0, spread(p) - 18) * .65;
    // Rank actual pixels by palette, contrast and distance to this eye. Penalize
    // reaching sideways for a different eye's brow. Never tint or synthesize the winner.
    const tint = Math.hypot(...p.map((v, k) => v - skin[k] * .38));
    const contrast = Math.abs(l - light * (neutral ? .15 : .34)) + 1.2 * Math.max(0, l - light * .54)
      + 6 * Math.max(0, l - light * .62);
    const proximity = distance * 6 + Math.max(0, Math.abs(dx) - rx - 1) * 9;
    const cost = color + contrast + proximity + tint * (neutral ? .1 : .42)
      + Math.max(0, 2 - support) * 5 + Math.max(0, 36 - edge) * .35;
    if (cost < score) { best = p; score = cost; }
  }
  if (!best) throw new Error('No outline pixel near ' + x + ',' + y);
  return best;
}

if (cmd === 'bake') {
  const labels = JSON.parse(readFileSync(arg, 'utf8'));
  const dir = dirname(arg);
  await open(`${BASE}/tools/emote-sleep.html?catalog=${catalog}&mode=cap`);
  const names = await js('NAMES');
  const sources = await js('Object.fromEntries(SB.emotes.imageUrls)');
  const dest = join(ROOT, 'shared', 'emote-sleep.json');
  const out = existsSync(dest) ? JSON.parse(readFileSync(dest, 'utf8')) : {};
  for (const [n, L] of Object.entries(labels).sort(([a], [b]) => a.localeCompare(b))) {
    const still = { ...(L.bg ? { bg: L.bg } : {}), ...(L.frame != null ? { frame: L.frame } : {}) };
    if (!L.eyes?.length) { out[n] = { kind: L.kind || 'none', ...still }; continue; }
    const png = join(dir, 'native', `${frameStem(n.split('@')[0], names)}.png`);
    if (!existsSync(png)) throw new Error('No frame for ' + n);
    const data = readFileSync(png).toString('base64');
    const file = sources[n]?.split(/[?#]/)[0].split('/').pop();
    const points = strokePoints[n.includes('@') ? n : n + '@' + file] || [];
    const eyes = await js(`(async () => {
      const im = new Image(); im.src = 'data:image/png;base64,${data}'; await im.decode();
      const c = document.createElement('canvas'); c.width = im.width; c.height = im.height;
      const g = c.getContext('2d'); g.drawImage(im, 0, 0);
      const px = g.getImageData(0, 0, c.width, c.height).data;
      const at = (x, y) => { x = Math.round(x); y = Math.round(y); if (x < 0 || y < 0 || x >= c.width || y >= c.height) return null;
        const i = (y * c.width + x) * 4; return px[i + 3] < 160 ? null : [px[i], px[i + 1], px[i + 2]]; };
      const lum = (p) => 0.299 * p[0] + 0.587 * p[1] + 0.114 * p[2];
      const hex = (p) => '#' + p.map((v) => Math.round(v).toString(16).padStart(2, '0')).join('');
      const sampleStroke = ${sampleStroke};
      const labels = ${JSON.stringify(L.eyes)};
      const points = ${JSON.stringify(points)};
      return labels.map((e, index) => {
        const [x, y, rx, ry] = [e.x, e.y, e.rx, e.ry];
        let lid = null;
        if (e.lid) lid = e.lid;
        else {
          // a ring all round the eye (above counts double): the colour most of the face around it has, not the hair
          // or hood that may sit on one side; per-channel median of the light-enough pixels
          const ring = [];
          for (const d of [1.3, 2.2, 3.1]) for (let a = 0; a < 360; a += 15) {
            const t = a * Math.PI / 180, up = Math.sin(t) < -0.3;
            const p = at(x + Math.cos(t) * (rx + d), y + Math.sin(t) * (ry + d));
            if (p && lum(p) > 45) { ring.push(p); if (up) ring.push(p); }
          }
          const chan = (i) => { const v = ring.map((p) => p[i]).sort((a, b) => a - b); return v[Math.floor(v.length / 2)]; };
          lid = ring.length >= 4 ? hex([chan(0), chan(1), chan(2)]) : '#c8a080';
        }
        const line = hex(sampleStroke(e, labels, lid, at, lum, points[index]));
        return [Math.round(x * 4) / 4, Math.round(y * 4) / 4, Math.round(rx * 4) / 4, Math.round(ry * 4) / 4, Math.round(e.rot || 0), lid, line, ...(e.mask ? [e.mask] : [])];
      });
    })()`);
    out[n] = { eyes, ...still };
    if (L.curve) out[n].curve = L.curve;   // 'down' (default, sleepy arc) | 'flat'
  }
  writeFileSync(dest, JSON.stringify(Object.fromEntries(Object.entries(out).sort(([a], [b]) => a.localeCompare(b)))).replace(/\},"/g, '},\n"'));
  console.log('baked', Object.keys(out).length, 'with eyes', Object.values(out).filter((v) => v.eyes).length);
}

if (cmd === 'sheets') {
  mkdirSync(arg, { recursive: true });
  const filt = process.env.ONLY || 'all', names = process.env.NAMES || '';
  const base = `${BASE}/tools/emote-sleep.html?catalog=${catalog}&mode=sheet&only=${filt}${names ? `&names=${names}` : ''}`;
  await open(`${base}&page=0`);
  const total = Number(/\((\d+)\)/.exec(await js('document.title'))?.[1] || 0);
  for (let p = 0; p * 16 < total; p++) {
    if (p) await open(`${base}&page=${p}`);
    const r = await send('Page.captureScreenshot', { format: 'png' });
    writeFileSync(join(arg, `sheet-${String(p).padStart(2, '0')}.png`), Buffer.from(r.result.data, 'base64'));
  }
  console.log("sheets", Math.ceil(total / 16));
}
if (errs.length) console.log('PAGE ERRORS', errs.join('\n'));
ws.close(); done(); process.exit(errs.length ? 1 : 0);
