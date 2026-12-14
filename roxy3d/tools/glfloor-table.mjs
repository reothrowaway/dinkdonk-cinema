// Reduce saved A33 windows. Input names are the tags printed by glfloor-tour.
import { readFileSync } from 'node:fs';
import assert from 'node:assert/strict';
const tags=process.argv.slice(2);
assert(tags.length && tags.every(s=>/^[a-z0-9-]+-(gl|dom)$/.test(s)));
const read=tag=>JSON.parse(readFileSync('cache/a33/'+tag+'.json'));
const med=list=>{
  const a=list.toSorted((a,b)=>a-b);
  return (a[Math.floor((a.length-1)/2)]+a[Math.floor(a.length/2)])/2;
};
const parts=['wide','in','hold','out','wide again'];
const group=name=>/^wide[123]$/.test(name)?'wide again':name.replace(/\d+$/,'');
const range=list=>Math.min(...list)+'–'+Math.max(...list);
const fmt=x=>x.toFixed(2);
function stats(rows){
  const sum=f=>rows.reduce((s,r)=>s+f(r),0),frames=sum(r=>r.n);
  assert(rows.every(r=>r.live&&r.panes===4&&r.cards>=56&&r.reports>0&&!r.loss&&r.video[0]===3840&&!r.video[2]));
  return {fps:1000*frames/sum(r=>r.ms),p95:med(rows.map(r=>r.p95)),worst:Math.max(...rows.map(r=>r.worst)),
    main:sum(r=>r.main*r.n)/frames,gpu:sum(r=>r.gpu*r.n)/frames,
    missing:sum(r=>r.missing),raster:sum(r=>r.rasterMiss),reports:sum(r=>r.reports)};
}
const runs=tags.map(tag=>{
  const rows=read(tag);
  assert.equal(rows.length,13);
  return {tag,rows,parts:parts.map(k=>stats(rows.filter(r=>group(r.name)===k)))};
});
console.log('| Visit | Crowd | Layers | Wide | In | Hold | Out | Wide again | Missing / raster | Reports |');
console.log('|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|');
for(const {tag,rows,parts} of runs){
  const x=stats(rows);
  console.log('| '+[tag,range(rows.map(r=>r.walkers)),range(rows.map(r=>r.layers)),...parts.map(r=>fmt(r.fps)),x.missing+' / '+(rows.every(r=>Number.isFinite(r.rasterMiss))?x.raster:'—'),x.reports].join(' | ')+' |');
}
console.log('\n| View | HTML fps | Floor fps | Ratio | p95 | Worst | Main | GPU process | Missing |');
console.log('|---|---:|---:|---:|---:|---:|---:|---:|---:|');
for(const [i,name] of parts.entries()){
  const byArm=['dom','gl'].map(k=>runs.filter(r=>r.tag.endsWith('-'+k)).map(r=>r.parts[i]));
  assert(byArm.every(a=>a.length));
  const pair=(field,reduce=med)=>byArm.map(a=>reduce(a.map(x=>x[field])));
  const [a,b]=pair('fps');
  const metrics=['p95','worst','main','gpu'].map(k=>pair(k,k==='worst'?v=>Math.max(...v):med).map(fmt).join(' / '));
  console.log('| '+[name,fmt(a),fmt(b),fmt(b/a)+'×',...metrics,pair('missing',a=>a.reduce((s,x)=>s+x,0)).join(' / ')].join(' | ')+' |');
}
