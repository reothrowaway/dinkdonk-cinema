// Rank where a profiled visit spends its time: JS self time by function (CPU profile) and thread busy time by
// process/thread (trace toplevel tasks), per profiled window if marks exist.
//   node analyze-profile.mjs <tag>
import fs from 'node:fs';
import {gunzipSync} from 'node:zlib';
const [tag] = process.argv.slice(2);
const OUT = import.meta.dirname + '/out/';
const res = {tag};
// ---- CPU profile: self time per function
if (fs.existsSync(OUT + tag + '.cpuprofile')) {
  const p = JSON.parse(fs.readFileSync(OUT + tag + '.cpuprofile', 'utf8'));
  const byId = new Map(p.nodes.map(n => [n.id, n]));
  const self = new Map();
  for (let i = 0; i < p.samples.length; i++) {
    const n = byId.get(p.samples[i]); const dt = (p.timeDeltas[i + 1] ?? p.timeDeltas[i] ?? 0) / 1000;
    const cf = n.callFrame; const key = (cf.functionName || '(anon)') + ' ' + (cf.url || '').split('/').slice(-1)[0] + ':' + (cf.lineNumber + 1);
    self.set(key, (self.get(key) || 0) + dt);
  }
  const total = [...self.values()].reduce((a, b) => a + b, 0);
  const idle = ['(idle)', '(program)', '(garbage collector)'].map(k => [...self.entries()].filter(([x]) => x.startsWith(k + ' ')).reduce((a, [, v]) => a + v, 0));
  res.jsTotalMs = Math.round(total); res.idleMs = Math.round(idle[0]); res.programMs = Math.round(idle[1]); res.gcMs = Math.round(idle[2]);
  const busy = total - idle[0];
  res.topSelf = [...self.entries()].filter(([k]) => !k.startsWith('(idle)')).sort((a, b) => b[1] - a[1]).slice(0, 30).map(([k, v]) => [k, Math.round(v), +(v / busy * 100).toFixed(1)]);
  // per-file totals
  const files = new Map();
  for (const [k, v] of self) { if (k.startsWith('(')) continue; const f = k.split(' ').slice(-1)[0].split(':')[0]; files.set(f, (files.get(f) || 0) + v); }
  res.byFile = [...files.entries()].sort((a, b) => b[1] - a[1]).slice(0, 15).map(([k, v]) => [k, Math.round(v), +(v / busy * 100).toFixed(1)]);
}
// ---- trace: thread busy time (top-level tasks), GPU-process work by name
if (fs.existsSync(OUT + tag + '.trace.json.gz')) {
  const raw = gunzipSync(fs.readFileSync(OUT + tag + '.trace.json.gz'));
  const names = new Map(), pnames = new Map(), busy = new Map(), gpuTasks = new Map(), rendTasks = new Map();
  let off = 0, n = 0, t0 = Infinity, t1 = 0;
  while (off < raw.length) {
    let end = raw.indexOf(10, off + (1 << 20)); if (end < 0) end = raw.length;
    for (const line of raw.toString('utf8', off, end).split('\n')) {
      if (!line.includes('"ph":"X"') && !line.includes('"ph":"M"')) continue;
      const s = line.trim().replace(/^\{"traceEvents":\[/, '').replace(/,$/, '').replace(/\]\s*,\s*"metadata".*$/, '').replace(/\]\}$/, '');
      let e; try { e = JSON.parse(s); } catch { continue; }
      if (e.ph === 'M') { if (e.name === 'thread_name') names.set(e.pid + ':' + e.tid, e.args.name); if (e.name === 'process_name') pnames.set(e.pid, e.args.name); continue; }
      n++;
      if (e.ts < t0) t0 = e.ts; if (e.ts + (e.dur || 0) > t1) t1 = e.ts + (e.dur || 0);
      if (e.cat === 'toplevel' && (e.name === 'ThreadControllerImpl::RunTask' || e.name === 'RunTask' || e.name === 'ThreadPool_RunTask')) {
        const k = e.pid + ':' + e.tid; busy.set(k, (busy.get(k) || 0) + (e.dur || 0));
      }
      if (/gpu|viz/.test(e.cat || '') && e.dur > 0) { const k = e.pid + '|' + e.name; gpuTasks.set(k, (gpuTasks.get(k) || 0) + e.dur); }
      if ((e.cat || '').includes('devtools.timeline') && e.dur > 0) { const k = e.pid + '|' + e.name; rendTasks.set(k, (rendTasks.get(k) || 0) + e.dur); }
    }
    off = end + 1;
  }
  const span = (t1 - t0) / 1000;
  res.traceSpanMs = Math.round(span); res.events = n;
  res.threads = [...busy.entries()].map(([k, v]) => { const [pid] = k.split(':'); return [(pnames.get(+pid) || pid) + ' / ' + (names.get(k) || k), Math.round(v / 1000), +(v / 10 / span).toFixed(1)]; })
    .sort((a, b) => b[1] - a[1]).slice(0, 20);
  const fmt = m => [...m.entries()].map(([k, v]) => { const [pid, name] = k.split('|'); return [(pnames.get(+pid) || pid) + ' / ' + name, Math.round(v / 1000), +(v / 10 / span).toFixed(1)]; }).sort((a, b) => b[1] - a[1]).slice(0, 20);
  res.gpuTasks = fmt(gpuTasks); res.timelineTasks = fmt(rendTasks);
}
fs.writeFileSync(OUT + tag + '.analysis.json', JSON.stringify(res, null, 1));
console.log(JSON.stringify(res, null, 1));
