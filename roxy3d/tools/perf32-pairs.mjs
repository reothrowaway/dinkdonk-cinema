// Adjacent AB, BA pairs. Each visit has equal weight regardless of its delivered frames.
import fs from 'node:fs';
import assert from 'node:assert/strict';
import {dir} from './perf32-session.mjs';
const [test,...rates]=process.argv.slice(2);
assert(['pair','gate'].includes(test));
const lobby=test==='pair';
const median=xs=>{
  const a=xs.toSorted((x,y)=>x-y);
  return (a[Math.floor(a.length/2)]+a[Math.floor((a.length-1)/2)])/2;
};
const f=x=>x.toFixed(2);
const sum=(a,k)=>a.reduce((s,x)=>s+x[k],0);
const range=xs=>Math.min(...xs)+'–'+Math.max(...xs);
const stats=(v,room,names)=>{
  const rows=v.rows.filter(r=>r.n===room&&names.includes(r.name));
  assert(rows.length);
  const frames=sum(rows,'frames'),ms=sum(rows,'ms');
  return {fps:1000*frames/ms,main:sum(rows,'cpu')/frames,gpu:sum(rows,'gpu')/frames,
    gap:Math.max(...rows.map(r=>Math.max(...r.gaps))),time:ms/1000};
};
for(const rate of rates){
  const visits=Array.from('ABBAABBAABBA',(arm,i)=>{
    const label=test+'-'+rate+'-'+(i+1);
    const v=JSON.parse(fs.readFileSync(dir+'/'+label+'.json'));
    assert(v.arm===arm&&v.rate===rate&&v.label===label&&v.messages>0&&v.record.outputActive);
    assert(v.rows.length===23&&v.rows.every(r=>r.frames>1));
    return v;
  });
  const pairs=Array.from({length:6},(_,i)=>visits.slice(i*2,i*2+2).sort((a,b)=>a.arm.localeCompare(b.arm)));
  const row=(name,fn,higher=false)=>{
    const a=pairs.map(p=>fn(p[0])),b=pairs.map(p=>fn(p[1]));
    const diff=b.map((x,i)=>x-a[i]);
    console.log('| '+[rate,name,f(median(a)),f(median(b)),f(median(diff)),diff.filter(x=>higher?x>0:x<0).length].join(' | ')+' |');
  };
  const all=lobby?['settled','in','out','poll']:['settled','in','out','down','up'];
  const room=lobby?'lobby':'auditorium';
  for(const [label,names] of [['ordinary',all],['wide',['settled']],['moves',['in','out']],...(lobby?[['poll',['poll']]]:[['fades',['down','up']]])]){
    for(const k of ['fps','main','gpu'])row(label+' '+k,v=>stats(v,room,names)[k],k==='fps');
  }
  for(const n of ['warm','panel','raw'])row(n+' worst gap',v=>stats(v,room,[n]).gap);
  row('flight seconds',v=>stats(v,'lobby',['fly']).time);
  for(const type of ['renderer','GPU']){
    row(type+' start MiB',v=>sum(v.memory.filter(x=>x.type===type),'WorkingSet64')/1048576);
  }
  row('OBS render lag',v=>sum(v.rows,'lag'));
  row('OBS output skips',v=>sum(v.rows,'skip'));
  row(lobby?'wide walkers':'waiting',v=>lobby?v.rows[0].pose.walkers:v.gate.waiting);
  console.error(rate,'errors',visits.reduce((n,v)=>n+v.errors.length,0),'retries',visits.flatMap(v=>v.incomplete||[]).length,
    'seated',range(visits.map(v=>v.start.seated)),'waiting',range(visits.map(v=>v.start.waiting)),
    'walkers',range(visits.map(v=>v.rows[0].pose.walkers)),'seconds old',range(visits.map(v=>Math.floor(v.rows[0].pose.age/1000))));
}
