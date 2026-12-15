// Match the CPU sampling clock with user timing marks from the same visit.
import {readFileSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
const root='cache/a36/qa-profile-',cpu=JSON.parse(readFileSync(root+'cpu.json'));
const marks=[];
for(const line of gunzipSync(readFileSync(root+'1-gl.trace.gz')).toString().split('\n')){
  if(!/"name"\s*:\s*"(?:begin|end)wide[123]"/.test(line))continue;
  const e=JSON.parse(line.trim().replace(/,$/,''));marks.push([e.name,e.ts]);
}
const frames=JSON.parse(readFileSync(root+'1-gl.json')).filter(r=>/^wide[123]$/.test(r.name));
if(marks.length!==6||frames.length!==3)throw Error('missing wide recovery windows');
const n=frames.reduce((s,r)=>s+r.n,0);
const names=new Map(cpu.nodes.map(x=>[x.id,(x.callFrame.functionName||'anon')+':'+(x.callFrame.lineNumber+1)]));
let t=cpu.startTime,total=0;
const self={};
for(const [i,id] of cpu.samples.entries()){
  const dt=cpu.timeDeltas[i];t+=dt;
  if(!frames.some(r=>t>=marks.find(([k])=>k==='begin'+r.name)[1]&&t<marks.find(([k])=>k==='end'+r.name)[1]))continue;
  total+=dt;self[names.get(id)]=(self[names.get(id)]||0)+dt;
}
console.log('callbacks, sampled seconds and self us/callback by function and line');
console.log(n,total/1e6,Object.entries(self).sort((a,b)=>b[1]-a[1]).slice(0,20).map(([k,v])=>[k,Math.round(v/n)]));
