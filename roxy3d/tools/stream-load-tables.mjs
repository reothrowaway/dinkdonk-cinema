// Render A14's local raw captures into Markdown tables. The JSON stays in QA.
import { readFile } from 'node:fs/promises';
const dir = new URL('../qa-night/a14/', import.meta.url);
const load = name => readFile(new URL(name + '.json', dir), 'utf8').then(JSON.parse);
const max = xs => xs.reduce((a,b) => Math.max(a,b), 0);
const mean = xs => xs.reduce((a,b) => a+b, 0) / xs.length;
const diff = (xs, fn) => fn(xs.at(-1)) - fn(xs[0]);
const gaps = ts => ts.slice(1).map((t,i) => t-ts[i]);
const row = cells => console.log('| ' + cells.join(' | ') + ' |');
function table(head, rows) {
  row(head);
  row(head.map(() => '---'));
  rows.forEach(row);
  console.log();
}
function steps(r) {
  return r.steps.slice(0,-1).map((s,i) => {
    const end = r.steps[i+1].at;
    const times = r.times.filter(t => t >= s.at && t <= end);
    const intervals = gaps(times);
    return { name: s.name, frames: intervals.length, fps: 1000*intervals.length/(end-s.at), worst: max(intervals),
      late: intervals.filter(g => g > 1500/r.fps).length, dropped: intervals.reduce((n,g) => n + Math.max(0, Math.round(g*r.fps/1000)-1),0) };
  });
}
function loadSummary(r, snapshots) {
  const samples = r.gpu.filter(g => g[0] >= snapshots[0].wall && g[0] <= snapshots.at(-1).wall);
  const gpu = col => samples.map(s => s[col]).filter(Number.isFinite);
  const delta = k => diff(snapshots,s => s.obs[k]);
  const busy = 100 * (1 - diff(snapshots,s => s.cpu[0])/diff(snapshots,s => s.cpu[1]));
  const enc = snapshots[0].output ? delta('outputSkippedFrames') + '/' + delta('outputTotalFrames') : 'off';
  return { render: delta('renderSkippedFrames') + '/' + delta('renderTotalFrames'), enc,
    gpu: mean(gpu(1)).toFixed(1), nvenc: mean(gpu(2)).toFixed(1), nvdec: mean(gpu(3)).toFixed(1),
    vram: max(gpu(4)), cpu: busy.toFixed(1), obsCpu: mean(snapshots.map(s => s.obs.cpuUsage)).toFixed(2) };
}
const legs = [];
for (const room of ['auditorium','lobby']) {
  for (const fps of [30,60]) {
    const group = await Promise.all(['base','record','full'].map(c => load([room,fps,c].join('-'))));
    legs.push(...group);
    console.log('## ' + (room === 'lobby' ? 'Lobby' : 'Auditorium') + ' at ' + fps + ' fps\n');
    const rows = group.map(steps);
    table(['Scenario step', 'Baseline', '+ recording', '+ film and both rooms'],
      rows[0].map((s,i) => [s.name, ...rows.map(rs => rs[i].late + ' / ' + Math.round(rs[i].worst))]));
    table(['Condition','Walkers / seated','Late / gaps','Lost intervals','OBS render skips / total','Encoding skips / total','GPU %','NVENC / NVDEC %','Peak GPU MiB','Host / OBS CPU %'],
      group.map((r,j) => {
        const sum = k => rows[j].reduce((a,s) => a+s[k],0);
        const m = loadSummary(r,r.steps.map(s => s.stats));
        return [r.condition, r.visible.walkers + ' / ' + r.visible.seated, sum('late') + ' / ' + sum('frames'), sum('dropped'),
          m.render, m.enc, m.gpu, m.nvenc + ' / ' + m.nvdec, m.vram, m.cpu + ' / ' + m.obsCpu];
      }));
  }
}
console.log('## First cut to a hidden room\n');
table(['Destination','fps','Condition','First callback, ms','0–2 s','2–6 s','6–12 s','OBS render skips / total','Encoding skips / total','GPU %','Host CPU %'],
  legs.map(r => {
    const times = r.cutTimes.map(t => t-r.cutAt).filter(t => t >= 0);
    const windows = [[0,2000],[2000,6000],[6000,12000]].map(([a,b]) => {
      const g = gaps(times).filter((_,i) => times[i] >= a && times[i] < b);
      return g.filter(ms => ms > 1500/r.fps).length + ' / ' + Math.round(max(g));
    });
    const m = loadSummary(r,[r.cutStats0,r.cutStats1]);
    return [r.room,r.fps,r.condition,Math.round(times[0]),...windows,m.render,m.enc,m.gpu,m.cpu];
  }));
console.log('## Auditorium at 60 fps with both rooms loaded\n');
table(['Condition','Late / measured gaps','Late during four fades','Worst gap, ms','OBS render skips / total','Encoding skips / total','GPU %','Peak GPU MiB','Host CPU %'],
  await Promise.all([['both','Film off'],['full','Film on'],['full-repeat','Film on, repeat']].map(async ([file,label]) => {
    const r = await load('auditorium-60-' + file);
    const rows = steps(r), m = loadSummary(r,r.steps.map(s => s.stats));
    return [label,rows.reduce((n,s) => n+s.late,0) + ' / ' + rows.reduce((n,s) => n+s.frames,0),
      rows.filter(s => s.name.startsWith('lights ')).reduce((n,s) => n+s.late,0),Math.round(max(rows.map(s => s.worst))),
      m.render,m.enc,m.gpu,m.vram,m.cpu];
  })));
console.log('## Uncapped page headroom\n');
for (const room of ['auditorium','lobby']) {
  const r = await load(room + '-uncapped');
  console.log('### ' + (room === 'lobby' ? 'Lobby' : 'Auditorium') + ', ' + r.visible.walkers + ' walkers\n');
  table(['Step','Average fps','Worst gap, ms'], steps(r).map(s => [s.name,Math.round(s.fps),Math.round(s.worst)]));
}
