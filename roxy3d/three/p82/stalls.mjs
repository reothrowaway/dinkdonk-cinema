// Find long busy stretches (main thread JS, no idle sample) in a .cpuprofile and what they spend time on.
import fs from 'node:fs';
const [file, minMs = 40] = process.argv.slice(2);
const p = JSON.parse(fs.readFileSync(file, 'utf8'));
const byId = new Map(p.nodes.map(n => [n.id, n]));
const parent = new Map(); for (const n of p.nodes) for (const c of n.children || []) parent.set(c, n.id);
const key = n => { const cf = n.callFrame; return (cf.functionName || '(anon)') + ' ' + (cf.url || '').split('/').slice(-1)[0] + ':' + (cf.lineNumber + 1); };
let t = p.startTime; const samples = [];
for (let i = 0; i < p.samples.length; i++) { t += p.timeDeltas[i]; samples.push([t, p.samples[i]]); }
const isIdle = id => /^\(idle\)/.test(key(byId.get(id)));
const runs = []; let cur = null;
for (let i = 0; i < samples.length; i++) {
  const [ts, id] = samples[i];
  if (isIdle(id)) { if (cur) { cur.end = ts; runs.push(cur); cur = null; } continue; }
  if (!cur) cur = {start: ts, ids: []}; cur.ids.push(id);
}
const long = runs.filter(r => (r.end - r.start) / 1000 >= minMs);
console.log('busy runs >=', minMs, 'ms:', long.length, 'of', runs.length, ' profile span s', ((t - p.startTime) / 1e6).toFixed(1));
const agg = new Map(), aggIncl = new Map();
for (const r of long) {
  const self = new Map(), incl = new Map();
  for (const id of r.ids) { const k = key(byId.get(id)); self.set(k, (self.get(k) || 0) + 1);
    const seen = new Set(); let x = id; while (x != null) { const kk = key(byId.get(x)); if (!seen.has(kk)) { seen.add(kk); incl.set(kk, (incl.get(kk) || 0) + 1); } x = parent.get(x); } }
  const dur = (r.end - r.start) / 1000; const n = r.ids.length;
  const top = [...self].sort((a, b) => b[1] - a[1]).slice(0, 4).map(([k, v]) => k + ' ' + Math.round(v / n * 100) + '%');
  const topI = [...incl].filter(([k]) => !/^\(root\)|^\(program\)|^\(anon\) :0/.test(k)).sort((a, b) => b[1] - a[1]).slice(0, 6).map(([k, v]) => k + ' ' + Math.round(v / n * 100) + '%');
  console.log(`\n@${((r.start - p.startTime) / 1e6).toFixed(2)}s ${dur.toFixed(0)}ms\n  self: ${top.join(' | ')}\n  incl: ${topI.join(' | ')}`);
  for (const [k, v] of self) agg.set(k, (agg.get(k) || 0) + v * dur / n);
  for (const [k, v] of incl) aggIncl.set(k, (aggIncl.get(k) || 0) + v * dur / n);
}
console.log('\nSELF ms across long runs:'); for (const [k, v] of [...agg].sort((a, b) => b[1] - a[1]).slice(0, 20)) console.log(Math.round(v), k);
console.log('\nINCLUSIVE ms across long runs:'); for (const [k, v] of [...aggIncl].sort((a, b) => b[1] - a[1]).slice(0, 30)) console.log(Math.round(v), k);
