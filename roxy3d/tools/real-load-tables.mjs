// Render A15 private captures to shareable Markdown with no room identities, paths or frames.
import {readFile,writeFile} from 'node:fs/promises';
import path from 'node:path';
const [out,...args]=process.argv.slice(2);
const split=args.indexOf('--obs-logs');
const labels=split<0?args:args.slice(0,split), logFiles=split<0?[]:args.slice(split+1);
const read=name=>readFile(path.join(out,name),'utf8').then(JSON.parse);
const wddm=(await readFile(path.join(out,'wddm.jsonl'),'utf8')).trim().split(/\r?\n/).map(x=>JSON.parse(x));
const kmt=(await readFile(path.join(out,'resident-memory.jsonl'),'utf8')).trim().split(/\r?\n/).map(x=>JSON.parse(x));
let hooks=await read('capture-hooks.json').catch(()=>[]);
if(logFiles.length) {
  hooks=[];
  for(const file of logFiles) {
    const day=path.basename(file).slice(0,10);
    for(const line of (await readFile(file,'utf8')).split(/\r?\n/)) {
      if(!line.includes("[game-capture: 'Game Capture']")) continue;
      const on=line.includes('texture capture successful');
      if(!on&&!line.includes('capture stopped')) continue;
      const wall=Date.parse(day+'T'+line.slice(0,12));
      if(Number.isFinite(wall)) hooks.push({wall,on});
    }
  }
  hooks.sort((a,b)=>a.wall-b.wall);
  await writeFile(path.join(out,'capture-hooks.json'),JSON.stringify(hooks));
}
const max=a=>a.length?Math.max(...a):NaN;
const avg=a=>a.reduce((n,x)=>n+x,0)/a.length;
const fmt=(x,d=0)=>Number.isFinite(x)?x.toFixed(d):'—';
const gaps=a=>a.slice(1).map((t,i)=>t-a[i]);
const row=c=>console.log('| '+c.join(' | ')+' |');
function table(head,rows){row(head);row(head.map(()=>'---'));rows.forEach(row);console.log();}
const legs=[];
for(const label of labels) {
  const data=await read(label+'.json');
  data.pixels=await read(label+'-pixels.json').catch(()=>({cuts:{}}));
  legs.push(data);
}
console.log('## Board headroom across each recording\n');
table(['Leg','Peak board MiB','Smallest sampled free MiB','Peak board %','Peak GPU busy %'],
  legs.map(leg=>{
    const peak=max(leg.gpu.map(g=>g[4]));
    return [leg.label,fmt(peak),fmt(6144-peak),fmt(100*peak/6144,1),fmt(max(leg.gpu.map(g=>g[1])))];
  }));
if(hooks.length) {
  const rows=legs.map(leg=>{
    const r=leg.rooms.auditorium,cut=r.cut0.wall,start=r.steps[0].stats.wall,end=r.steps.at(-1).stats.wall;
    // At a fresh OBS startup the first logged capture event can be the requested cut's hook.
    const firstHookAtCut=hooks[0].on && hooks[0].wall>=cut && hooks[0].wall<=cut+2000;
    if((cut<hooks[0].wall&&!firstHookAtCut)||end>hooks.at(-1).wall) return [leg.label,'—','—'];
    let active=hooks.findLast(h=>h.wall<=start)?.on??false,prior=start,total=0;
    for(const h of hooks.filter(h=>h.wall>start&&h.wall<end)) {
      if(active) total+=h.wall-prior;
      active=h.on;prior=h.wall;
    }
    if(active) total+=end-prior;
    const first=hooks.findLast(h=>h.wall<=cut)?.on?cut:hooks.find(h=>h.wall>cut&&h.wall<=end&&h.on)?.wall;
    return [leg.label,fmt(first-cut),fmt(total/1000,1)+' / '+fmt((end-start)/1000,1)];
  });
  table(['Leg','First successful VLC hook after cinema cut, ms','Seconds hooked / auditorium scenario seconds'],rows);
}
for(const room of ['auditorium','lobby']) {
  console.log('## '+room[0].toUpperCase()+room.slice(1)+'\n');
  const resources=[],steps=[],memory=[],local=[],cuts=[];
  for(const leg of legs) {
    const r=leg.rooms[room], snapshots=r.steps.map(s=>s.stats);
    const first=snapshots[0],last=snapshots.at(-1),delta=k=>last.s[k]-first.s[k];
    const gpu=leg.gpu.filter(g=>g[0]>=first.wall&&g[0]<=last.wall);
    const samples=wddm.filter(s=>s.wall>=first.wall&&s.wall<=last.wall);
    const kernel=kmt.filter(s=>s.wall>=first.wall&&s.wall<=last.wall);
    const localPeak=name=>max(kernel.map(s=>Object.entries(s.MiB).filter(([pid])=>pid.startsWith(name+'/')).reduce((a,[,v])=>a+v,0)));
    const proc=(name,prop)=>samples.map(s=>s.groups[name]?.[prop]).filter(Number.isFinite);
    const host=100*(1-(last.ticks[0]-first.ticks[0])/(last.ticks[1]-first.ticks[1]));
    const budget=1500/(leg.mode==='30'?30:60);
    let late=0,total=0,totalMs=0,worst=0;
    const allGaps=[];
    for(let i=0;i<r.steps.length-1;i++) {
      const {at,name}=r.steps[i],end=r.steps[i+1].at;
      const g=gaps(r.times.filter(t=>t>=at&&t<end)).sort((a,b)=>a-b);
      const n=g.filter(x=>x>budget).length;
      allGaps.push(...g);
      late+=n;total+=g.length;totalMs+=g.reduce((a,b)=>a+b,0);worst=Math.max(worst,max(g));
      steps[i]??=[name];
      steps[i].push([fmt(1000/avg(g)),fmt(g[Math.ceil(.95*g.length)-1],1),fmt(max(g)),n].join(' / '));
    }
    const wt=snapshots.slice(1).map((s,i)=>s.wall-snapshots[i].wall);
    const weighted=k=>snapshots.slice(1).reduce((a,s,i)=>a+s.s[k]*wt[i],0)/(last.wall-first.wall);
    allGaps.sort((a,b)=>a-b);
    resources.push([leg.label,r.visible.walkers,fmt(1000*total/totalMs),late,fmt(allGaps[Math.ceil(.95*allGaps.length)-1],1),fmt(worst),delta('renderSkippedFrames')+'/'+delta('renderTotalFrames'),
      delta('outputSkippedFrames')+'/'+delta('outputTotalFrames'),fmt(weighted('averageFrameRenderTime'),2),fmt(host,1)+' / '+fmt(weighted('cpuUsage'),2),
      [1,2,3].map(col=>fmt(avg(gpu.map(g=>g[col])),1)).join(' / ')]);
    memory.push([leg.label,fmt(max(gpu.map(g=>g[4]))),...['obs64','obs-browser-page','vlc','msedge'].map(n=>fmt(max(proc(n,'MiB')))),
      fmt(max(samples.flatMap(s=>Object.entries(s.dedicatedMiB||{}).filter(([k])=>k.startsWith('obs-browser-page/')).map(([,v])=>v)))),
      ['obs64','obs-browser-page','vlc'].map(n=>fmt(avg(proc(n,'3d')),1)).join(' / '),fmt(avg(proc('vlc','videodecode')),1)]);
    local.push([leg.label,kernel.length,...['obs64','obs-browser-page','vlc','msedge'].map(n=>fmt(localPeak(n)))]);
    const destination=r.cutTimes.filter(t=>t>=r.cutAt&&t<=r.cutAt+2000);
    const freeze=max(gaps([r.cutAt,...destination]));
    const p=leg.pixels.cuts[room]||{};
    cuts.push([leg.label,r.before.hidden?'hidden':'drawing',fmt(destination[0]-r.cutAt),fmt(freeze),
      r.cut1.s.renderSkippedFrames-r.cut0.s.renderSkippedFrames,r.cut1.s.outputSkippedFrames-r.cut0.s.outputSkippedFrames,
      p.detected?fmt(p.switchMs):'—',p.detected?fmt(p.longestNearDuplicateMs):'—']);
  }
  table(['Leg','Walkers','Page fps','Late','p95 ms','Worst ms','OBS render skips/frames','Output skips/frames','OBS render ms','Host / OBS CPU %','GPU / encode / decode %'],resources);
  table(['Leg','Board peak MiB','PDH OBS*','PDH CEF*','PDH VLC*','PDH Edge*','PDH largest CEF PID*','3D % OBS / CEF / VLC','VLC decode %'],memory);
  table(['Leg','Kernel samples','Local peak OBS MiB','Local peak CEF MiB','Local peak VLC MiB','Local peak Edge MiB'],local);
  table(['Leg','Before cut','First callback ms','Longest gap in first 2 s, ms','Cut render skips','Cut output skips','Scene change in MP4, ms','Longest near-static output, ms'],cuts);
  // Keep the tables readable in a standard Markdown viewer.
  for(let i=0;i<legs.length;i+=4) table(['Step',...legs.slice(i,i+4).map(l=>l.label)],steps.map(s=>[s[0],...s.slice(i+1,i+5)]));
  const simultaneous=[];
  for(const leg of legs) {
    const r=leg.rooms[room];
    if(!r.obsTimes) continue;
    const intervals=r.obsSteps.slice(0,-1).flatMap((step,i)=>
      gaps(r.obsTimes.filter(t=>t>=step.at&&t<r.obsSteps[i+1].at)));
    intervals.sort((a,b)=>a-b);
    simultaneous.push([leg.label,fmt(1000/avg(intervals)),fmt(intervals[Math.ceil(.95*intervals.length)-1],1),
      fmt(max(intervals)),intervals.filter(ms=>ms>25).length]);
  }
  if(simultaneous.length) table(['Paired run','OBS source fps with Edge open','OBS source p95 ms','Worst ms','Late at 60'],simultaneous);
}
