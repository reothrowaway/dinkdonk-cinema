// Split a .cpuprofile into frames (runs of samples under fps-cap pump) and rank long frames by what they contain.
import fs from 'node:fs';
const [file, minMs = 30] = process.argv.slice(2);
const p = JSON.parse(fs.readFileSync(file, 'utf8'));
const byId = new Map(p.nodes.map(n => [n.id, n]));
const parent = new Map(); for (const n of p.nodes) for (const c of n.children || []) parent.set(c, n.id);
const key = n => { const cf = n.callFrame; return (cf.functionName || '(anon)') + ' ' + (cf.url || '').split('/').slice(-1)[0].replace(/\?.*$/, '') + ':' + (cf.lineNumber + 1); };
const chainCache = new Map();
const chain = id => { if (chainCache.has(id)) return chainCache.get(id); const out = []; let x = id; while (x != null) { out.push(key(byId.get(x))); x = parent.get(x); } chainCache.set(id, out); return out; };
let t = p.startTime; const frames = []; let cur = null;
for (let i = 0; i < p.samples.length; i++) {
  t += p.timeDeltas[i]; const c = chain(p.samples[i]);
  const inPump = c.some(k => k.startsWith('pump fps-cap.js'));
  if (inPump) { if (!cur) cur = {start: t, ids: []}; cur.ids.push(p.samples[i]); cur.end = t; }
  else if (cur) { frames.push(cur); cur = null; }
}
const d = frames.map(f => (f.end - f.start) / 1000).sort((a, b) => a - b);
const pc = q => d[Math.min(d.length - 1, Math.floor(q * d.length))];
console.log('frames', frames.length, 'median', pc(.5).toFixed(1), 'p95', pc(.95).toFixed(1), 'p99', pc(.99).toFixed(1), 'max', d.at(-1).toFixed(1));
const long = frames.filter(f => (f.end - f.start) / 1000 >= minMs);
console.log('frames >=', minMs, 'ms:', long.length);
const agg = new Map();
for (const f of long) {
  const incl = new Map(); const n = f.ids.length; const dur = (f.end - f.start) / 1000;
  for (const id of f.ids) for (const k of new Set(chain(id))) incl.set(k, (incl.get(k) || 0) + 1);
  for (const [k, v] of incl) agg.set(k, (agg.get(k) || 0) + v / n * dur);
  const leaf = new Map(); for (const id of f.ids) { const k = key(byId.get(id)); leaf.set(k, (leaf.get(k) || 0) + 1); }
  if (dur >= 80) console.log(`@${((f.start - p.startTime) / 1e6).toFixed(1)}s ${dur.toFixed(0)}ms  ` + [...leaf].sort((a, b) => b[1] - a[1]).slice(0, 4).map(([k, v]) => k + ' ' + Math.round(v / n * 100) + '%').join(' | '));
}
const tot = long.reduce((s, f) => s + (f.end - f.start) / 1000, 0);
console.log('\nINCLUSIVE share of long-frame time (' + Math.round(tot) + ' ms):');
for (const [k, v] of [...agg].sort((a, b) => b[1] - a[1]).slice(0, 28)) console.log(String(Math.round(v / tot * 100)).padStart(3) + '%', k);
