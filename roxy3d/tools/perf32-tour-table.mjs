// Report sampled feature costs, then compare medians of whole visits with equal visit weights.
import fs from 'node:fs';
import {dir} from './perf32-session.mjs';
import assert from 'node:assert/strict';
const tags=process.argv.slice(2);
const samples=tags[0]==='--samples';
if(samples)tags.shift();
assert(tags.length>0&&tags.every(t=>/^[a-z0-9-]+$/.test(t)));
const runs=tags.map(tag=>JSON.parse(fs.readFileSync(dir+'/trace-'+tag+'.json')));
const mib=v=>v/1048576;
const f=x=>Number.isFinite(x)?+x.toFixed(2):'—';
const med=a=>{const b=a.toSorted((x,y)=>x-y);return (b[Math.floor(b.length/2)]+b[Math.floor((b.length-1)/2)])/2};
const sum=(a,fn)=>a.reduce((s,x)=>s+fn(x),0);
const max=(a,fn)=>Math.max(...a.map(fn));
const stats=rows=>{
  const count=sum(rows,r=>r.frames);
  const per=fn=>sum(rows,r=>fn(r)*r.frames)/count;
  const time=(r,k)=>r.stat[k]?.[1]||0;
  const thread=(r,k)=>r.threads.find(t=>t[0]===k)?.[1]||0;
  const mem=(r,key)=>{
    let v=r.memory.alloc[key];
    // The initial auditorium diagnostic retained only its 65 largest allocations.
    if(v===undefined&&tags[0]==='a1'&&key==='pagePool')v=r.memory.alloc['cc/tile_memory/provider_-#'];
    return v===undefined?-Infinity:mib(v);
  };
  return {
    fps:count*1000/sum(rows,r=>r.ms),p95:med(rows.map(r=>r.p95)),worst:max(rows,r=>r.worst),
    main:per(r=>r.main??thread(r,'CrRendererMain')),script:per(r=>time(r,'FunctionCall')),
    style:per(r=>time(r,'UpdateLayoutTree')+time(r,'Layout')),paint:per(r=>time(r,'Paint')),
    layer:per(r=>time(r,'Layerize')),raster:per(r=>time(r,'RasterTask')),comp:per(r=>thread(r,'Compositor')),
    gpu:sum(rows,r=>r.costs.GPU)/count,layers:max(rows,r=>r.layers),
    pool:max(rows,r=>mem(r,'pagePool')),images:max(rows,r=>mem(r,'cc/image_memory')),
    alloc:max(rows,r=>mem(r,'gpu')),drop:sum(rows,r=>r.memory.states.STATE_DROPPED||0),
    part:sum(rows,r=>r.memory.states.STATE_PRESENTED_PARTIAL||0),miss:sum(rows,r=>r.memory.missing),
    rasterMiss:sum(rows,r=>r.memory.checkRaster),policy:sum(rows,r=>r.memory.names['TileManager::AssignGpuMemory tile violates memory policy']||0),
    scarce:sum(rows,r=>r.memory.scarce||0)
  };
};
if(samples){
  // Numeric evidence only. Keep chat, URLs, images and raw profiles local.
  const cols=Object.keys(stats([runs[0].reports[0]]));
  console.log(['tour','feature','frames','ms','walkers','bubbles','occupied','waiting','losses','hidden','sampleScale','endScale',...cols].join('\t'));
  const zoom=s=>Number(s.cam.match(/scale\(([.0-9]+)\)/)?.[1]);
  runs.forEach((v,i)=>{
    for(const r of v.reports){
      assert(/^[a-z0-9-]+$/.test(r.label));
      const x=r.sample||r.before;
      const row=[r.frames,r.ms,x.walkers,x.bubbles,x.queue?.occupied,x.queue?.waiting,r.after.loss?.length,r.after.hiddenCount,
        zoom(x),zoom(r.after),...Object.values(stats([r]))];
      console.log([tags[i],r.label,...row.map(k=>Number.isFinite(k)?+k.toFixed(4):'')].join('\t'));
    }
  });
}else if(runs.length===1){
  const run=runs[0];
  const cols=Object.keys(stats(run.reports));
  console.log('| Feature | '+cols.join(' | ')+' |');
  console.log('|---|'+'---:|'.repeat(cols.length));
  for(const r of run.reports)console.log('| '+r.label+' | '+Object.values(stats([r])).map(f).join(' | ')+' |');
}else{
  const lobby=runs[0].name==='lobby';
  const groups=lobby?{wide:/^(wide|poll-wide)$/,in:/^poll\d$/,out:/^out\d$/,peeks:/^(close|sign|cashiers|poster1)$/,other:/^(looks|off|event|return)$/}:
    {wide:/^wide$/,moves:/^(close|wide-out)$/,fades:/^(down|up)$/,shots:/^t[123]$/};
  console.log('| Feature | fps | main | GPU proc | raster | tiles MiB | image MiB | worst | drops | partial | missing | policy |');
  console.log('|---|'+'---:|'.repeat(11));
  for(const [label,re] of Object.entries({...groups,all:/.*/})){
    const vals=runs.map(run=>{
      const rows=run.reports.filter(r=>re.test(r.label));assert(rows.length);
      return stats(rows);
    });
    const a=vals.filter((_,i)=>!(i%2)),b=vals.filter((_,i)=>i%2);
    console.log('| '+label+' | '+['fps','main','gpu','raster','pool','images','worst','drop','part','miss','policy'].map(k=>[a,b].map(arm=>f(med(arm.map(x=>x[k])))).join(' / ')).join(' | ')+' |');
    if(label==='all'||label==='out')console.error(label,vals.map(x=>[x.fps,x.main,x.gpu,x.pool,x.miss].map(f)));
  }
}
for(const [i,r] of runs.entries()){
  const a=r.reports;
  console.error(tags[i],a.length,'errors',r.errors.length,'loss',a.at(-1).after.loss?.length,'walkers',a[0].after.walkers,'queue',a[0].after.queue?.waiting,'hidden',a.at(-1).after.hiddenCount,'bubbles',max(a,x=>x.after.bubbles));
}
