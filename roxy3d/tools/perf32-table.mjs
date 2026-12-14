// Reduce raw visits, pooling intervals, with a separate cut-to-first-frame column.
import fs from 'node:fs';
import {dir} from './perf32-session.mjs';
const labels=process.argv.slice(2);
const visits=labels.map(k=>JSON.parse(fs.readFileSync(dir+'/'+k+'.json')));
const f=x=>Number.isFinite(x)?x.toFixed(2):'—';
const sum=(list,k)=>list.reduce((s,x)=>s+x[k],0);
const names={in:'zoom in',out:'zoom out',down:'down + in',up:'up + out',panel:'panel cut',raw:'raw cut',warm:'warm-up',poll:'poll ×8',fly:'fly-through'};
for(const rate of new Set(visits.map(v=>v.rate))){
  console.log('\n### '+(rate==='unlimited'?'Uncapped':rate+' fps')+'\n');
  const legs=visits.filter(v=>v.rate===rate);
  const arms=[...new Set(legs.map(v=>v.arm))].sort();
  const keys=[...new Set(legs.flatMap(v=>v.rows.map(r=>r.n+' '+r.name)))];
  console.log('| Room and moment | Frames | fps | Median | p95 | Worst | First | Late | Main | GPU proc | OBS ms | Render lag | Output skips |');
  console.log('|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|');
  for(const key of keys){
    const groups=arms.map(arm=>{
      const a=legs.filter(v=>v.arm===arm).flatMap(v=>v.rows.filter(r=>r.n+' '+r.name===key));
      const gaps=a.flatMap(r=>r.gaps).sort((a,b)=>a-b);
      const q=p=>gaps[Math.floor(p*gaps.length)];
      const total=sum(a,'frames');
      return [total,f(1000*total/sum(a,'ms')),f(q(.5)),f(q(.95)),f(gaps.at(-1)),f(Math.max(...a.map(r=>r.first))),
        gaps.filter(x=>x>(rate==='30'?50:25)).length,f(sum(a,'cpu')/total),f(sum(a,'gpu')/total),
        f(sum(a,'renderMs')/a.length),sum(a,'lag'),sum(a,'skip')];
    });
    const [room,name]=key.split(' ');
    console.log('| '+(room==='lobby'?'Lobby':'Aud.')+' '+(names[name]||name)+' | '+groups[0].map((_,i)=>groups.map(g=>g[i]).join(' / ')).join(' | ')+' |');
  }
  for(const arm of arms){
    const list=legs.filter(v=>v.arm===arm);
    const mem=list.flatMap(v=>[v.memory,v.endMemory]).flat().filter(x=>x.WorkingSet64);
    const byType=Object.groupBy(mem,x=>x.type.split('.')[0]);
    const peaks=Object.entries(byType).map(([k,rows])=>k+' '+Math.round(Math.max(...rows.map(r=>r.WorkingSet64))/1048576));
    console.log('\n'+(arm?arm+' · ':'')+list.length+' visit(s), '+sum(list,'messages')+' new messages. Peak sampled working set per process in MiB, largest instance of each type, '+peaks.join(', ')+'.');
  }
}
