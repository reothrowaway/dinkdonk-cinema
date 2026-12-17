// Pool the tour visits into A vs B tables per room, fps leg and moment class.
//   node summarize.mjs <prefix-glob-regex> [out-name]     e.g.  node summarize.mjs "^r1-" phase1
import fs from 'node:fs';
const [pattern = '^r', name = 'phase1'] = process.argv.slice(2);
const OUT = import.meta.dirname + '/out/';
const re = new RegExp(pattern);
const files = fs.readdirSync(OUT).filter(f => f.endsWith('.json') && re.test(f));
const klass = (tour, n) => {
  if (tour === 'lobby') {
    if (/^(wide\d?|pollwide|filteroff|after)$/.test(n)) return 'settled';
    if (/^(in\d|out\d|pollin|pollout)$/.test(n)) return 'moves';
    if (/^(close\d|pollhold)$/.test(n)) return 'close';
    if (/^(pollroll|pollup)$/.test(n)) return 'poll roll';
    return n;   // filter, event
  }
  if (tour === 'aud') {
    if (/^(wide\d?|settle|after)$/.test(n)) return 'settled';
    if (/^(in\d|out\d)$/.test(n)) return 'moves';
    if (/^close\d$/.test(n)) return 'close';
    if (/^(down|up|dark)$/.test(n)) return n === 'dark' ? 'dark' : 'fades';
    if (/^(downIn|upOut)$/.test(n)) return 'fades+moves';
    if (/^t[123]$/.test(n)) return 'T1-T3';
    return n;   // film, event
  }
  if (/^(flight|flightBack)$/.test(n)) return 'flight';
  return 'settled';
};
const pct = (s, p) => s.length ? s[Math.min(s.length - 1, Math.ceil(p * s.length) - 1)] : null;
const f1 = n => n == null || !Number.isFinite(n) ? '–' : (Math.abs(n) >= 100 ? n.toFixed(0) : n.toFixed(1));
const groups = new Map(), loads = [], visits = [];
for (const f of files) {
  const {meta, rows, errors} = JSON.parse(fs.readFileSync(OUT + f, 'utf8'));
  if (meta.fail || !rows?.length) { visits.push({f, fail: meta.fail || 'no rows'}); continue; }
  visits.push({f, arm: meta.arm, tour: meta.tour, fps: meta.fps, errors: errors?.length || 0, load: meta.load, people: rows.map(r => r.people), seated: rows.map(r => r.seated)});
  if (meta.load) loads.push({arm: meta.arm, tour: meta.tour, fps: meta.fps, ...meta.load, cold: /cold/.test(f)});
  for (const r of rows) {
    const k = [meta.tour, meta.fps, klass(meta.tour, r.name), meta.arm].join('|');
    const g = groups.get(k) || {giv: [], glFrames: 0, piv: [], utilMs: 0, gMs: 0, iv: [], ms: 0, frames: 0, rend: 0, gpuP: 0, main: 0, board: 0, vram: 0, heap: 0, people: [], seated: [], presented: 0, presMs: 0, presWorst: 0, over50: 0, over100: 0, windows: 0, rendPct: 0, gpuPct: 0};
    g.iv.push(...(r.iv || [])); g.giv.push(...(r.giv || [])); g.glFrames += r.glFrames || 0; g.piv.push(...(r.piv || [])); if (r.gpuUtil != null) { g.utilMs += r.gpuUtil * r.ms; g.gMs += r.ms; } g.ms += r.ms; g.frames += r.frames; g.windows++;
    g.rend += r.rendererMsPerFrame * r.frames; g.gpuP += r.gpuProcMsPerFrame * r.frames; g.main += r.mainMsPerFrame * r.frames;
    g.board += (r.boardMsPerFrame ?? 0) * r.frames; g.rendPct += r.rendererCpuPct * r.ms; g.gpuPct += r.gpuProcCpuPct * r.ms;
    g.vram = Math.max(g.vram, r.vramPeak || 0); g.heap = Math.max(g.heap, r.heapMB || 0);
    g.people.push(r.people); g.seated.push(r.seated); g.over50 += r.over50; g.over100 += r.over100;
    if (r.presented != null) { g.presented += r.presented; g.presMs += r.ms; g.presWorst = Math.max(g.presWorst, r.presentedWorst || 0); }
    groups.set(k, g);
  }
}
const avg = a => { const v = a.filter(Number.isFinite); return v.length ? v.reduce((s, x) => s + x, 0) / v.length : null; };
const stat = g => { const s = [...g.giv].sort((a, b) => a - b); const gl = g.glFrames * 1000 / g.ms;
  const util = g.gMs ? g.utilMs / g.gMs : null, rendPct = g.rendPct / g.ms, gpuPct = g.gpuPct / g.ms;
  return {gl, mean: s.length ? s.reduce((a, b) => a + b, 0) / s.length : null, p95: pct(s, .95), p99: pct(s, .99), worst: s.at(-1), over50: s.filter(x => x > 50).length,
    raf: g.frames * 1000 / g.ms, pres: g.presMs ? g.presented * 1000 / g.presMs : null,
    rendPct, gpuPct, util, gpuMs: util != null && gl ? util / 100 * 1000 / gl : null, cpuMs: gl ? (rendPct + gpuPct) / 100 * 1000 / gl : null,
    vram: g.vram, heap: g.heap, people: avg(g.people), seated: avg(g.seated), windows: g.windows}; };
let md = `# Perf round 82 tables (${name})\n\nFiles: ${files.length} visits matching \`${pattern}\`. Arrows read A (live) → B (3D world). `
  + 'Frames = frames the page actually drew with WebGL (a hook on the WebGL draw calls marks the first draw of each task), pooled over every window of that class in all visits; frame times are the intervals between drawn frames. '
  + 'CPU % = share of one core (renderer process incl. raster/compositor threads; GPU process). GPU busy % = mean NVIDIA utilization (250 ms samples; includes anything else on the GPU); '
  + 'GPU ms/frame and CPU ms/frame divide those by drawn frames (an estimate, not a GPU timer). '
  + 'VRAM is the peak board total (idle desktop ~0.5-0.6 GB).\n';
const tours = ['lobby', 'aud', 'fly'], legs = [0, 60, 30];
const order = {lobby: ['settled', 'moves', 'close', 'poll roll', 'filter', 'event'], aud: ['settled', 'moves', 'close', 'fades', 'dark', 'fades+moves', 'film', 'T1-T3', 'event'], fly: ['settled', 'flight']};
const json = {};
for (const tour of tours) for (const fps of legs) {
  const rowsOut = [];
  for (const c of order[tour]) {
    const a = groups.get([tour, fps, c, 'A'].join('|')), b = groups.get([tour, fps, c, 'B'].join('|'));
    if (!a && !b) continue;
    const sa = a && stat(a), sb = b && stat(b);
    json[[tour, fps, c].join('|')] = {A: sa, B: sb};
    const ar = (k, d = f1) => `${sa ? d(sa[k]) : '–'} → ${sb ? d(sb[k]) : '–'}`;
    rowsOut.push(`| ${c} | ${ar('gl')} | ${ar('mean')} | ${ar('p95')} | ${ar('p99')} | ${ar('worst')} | ${ar('over50', n => n == null ? '–' : String(n))} | ${ar('rendPct')} | ${ar('gpuPct')} | ${ar('util')} | ${ar('gpuMs')} | ${ar('cpuMs')} | ${ar('vram', n => n ? String(n) : '–')} | ${ar('heap')} | ${ar('people')} / ${ar('seated')} |`);
  }
  if (!rowsOut.length) continue;
  md += `\n## ${tour === 'aud' ? 'Auditorium' : tour === 'fly' ? 'Fly-through' : 'Lobby'} · ${fps === 0 ? 'uncapped (fps=0)' : fps + ' fps cap'}\n\n`
    + '| Moment | Frames/s | Frame mean ms | p95 ms | p99 ms | Worst ms | Gaps >50 ms | Renderer CPU % | GPU-proc CPU % | GPU busy % | GPU ms/frame | CPU ms/frame | VRAM MiB | Heap MiB | Lobby people / seated |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|\n'
    + rowsOut.join('\n') + '\n';
}
md += '\n## Load (navigation → loading card gone, ms)\n\n| Arm | Room | fps | Load event | First frame | Reveal | Cold profile |\n|---|---|---|---|---|---|---|\n'
  + loads.map(l => `| ${l.arm} | ${l.tour} | ${l.fps} | ${l.loadEvent} | ${l.firstFrameMs} | ${l.revealMs} | ${l.cold ? 'yes' : 'no'} |`).join('\n') + '\n';
md += '\n## Visits\n\n' + visits.map(v => v.fail ? `- ${v.f}: FAILED ${v.fail}` : `- ${v.f}: ${v.arm} ${v.tour} ${v.fps}, errors ${v.errors}, people ${Math.min(...v.people.filter(Number.isFinite))}-${Math.max(...v.people.filter(Number.isFinite))}, seated ${Math.min(...v.seated.filter(Number.isFinite))}-${Math.max(...v.seated.filter(Number.isFinite))}`).join('\n') + '\n';
fs.writeFileSync(import.meta.dirname + '/' + name + '.md', md);
fs.writeFileSync(import.meta.dirname + '/' + name + '.json', JSON.stringify({json, loads, visits}, null, 1));
console.log(md);
