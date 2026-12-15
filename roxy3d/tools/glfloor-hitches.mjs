// Match rAF gaps to the renderer clock, CPU stacks and concurrent GPU work.
// Run on private traces only. Keep URLs, thread IDs and stacks out of public evidence.
import {readFileSync as read,createReadStream} from 'node:fs';
import {createGunzip} from 'node:zlib';
import {createInterface} from 'node:readline';
import assert from 'node:assert/strict';
const root='cache/a37/'+process.argv[2];
const rows=JSON.parse(read(root+'-'+(process.argv[3]||1)+'-gl.json'));
const cpu=process.argv.includes('--tasks')?{nodes:[],samples:[]}:JSON.parse(read(root+'-cpu.json'));
const gaps=[],threads=new Map(),marks=new Map();
async function scan(cb){
  for await(const line of createInterface({input:createReadStream(root+'-'+(process.argv[3]||1)+'-gl.trace.gz').pipe(createGunzip()),crlfDelay:Infinity})){
    if(!/"(?:dur|thread_name|begin(?:wide|in|out|hold)\d?|gl37-[^"]+)"/.test(line))continue;
    const e=JSON.parse(line.trim().replace(/^.*?"traceEvents":\s*\[/,'').replace(/\],"metadata":.*$/,'').replace(/,$/,''));
    cb(e);
  }
}
const tasks=[];
await scan(e=>{
  if(e.name==='thread_name')threads.set(e.tid,e.args.name);
  if(/^begin(wide|in|out|hold)/.test(e.name))marks.set(e.name,e);
  if(e.dur>=500||/^gl37-/.test(e.name))tasks.push(e);
});
for(const r of rows){
  const m=marks.get('begin'+r.name);assert(m);
  for(const [offset,gap] of r.long)gaps.push({view:r.name,offset,gap,tid:m.tid,start:m.ts+offset*1000});
}
const parent=new Map(),names=new Map();
for(const n of cpu.nodes){
  names.set(n.id,(n.callFrame.functionName||'anon')+':'+(n.callFrame.lineNumber+1));
  for(const child of n.children||[])parent.set(child,n.id);
}
const samples=[];let t=cpu.startTime;
for(const [i,id] of cpu.samples.entries()){
  const dt=cpu.timeDeltas[i];t+=dt;samples.push([t,dt,id]);
}
for(const e of tasks)if(/discardable_memory/.test(e.args?.src_file)&&e.dur>2000)console.log(e.args.src_func,e.dur/1000,(e.ts-marks.get('beginwide').ts)/1000);
console.log('windows',rows.length,'gaps >34',gaps.length,'tasks',tasks.length);
for(const {view,offset,gap,tid,start} of gaps){
  const end=start+gap*1000,stacks={};
  for(let [ts,dt,id] of samples)if(ts>=start&&ts<end){
    const stack=[];
    while(id&&stack.length<5){stack.push(names.get(id));id=parent.get(id)}
    const key=stack.reverse().join('>');stacks[key]=(stacks[key]||0)+dt;
  }
  const overlap=tasks.filter(e=>e.ts<end&&e.ts+(e.dur||0)>start).sort((a,b)=>b.dur-a.dur);
  const fmt=e=>[threads.get(e.tid),e.name,Math.round((e.ts-start)/100)/10,Math.round((e.dur||0)/100)/10].join('/');
  console.log(view,offset,gap);
  console.log('stacks',Object.entries(stacks).sort((a,b)=>b[1]-a[1]).slice(0,6));
  console.log('main',overlap.filter(e=>e.tid===tid).slice(0,14).map(fmt));
  for(const e of overlap.filter(e=>e.tid===tid&&e.name==='ThreadControllerImpl::RunTask'&&e.dur>5000))console.log('source',e.args,e.tdur);
  console.log('other',overlap.filter(e=>e.tid!==tid&&/Gpu|Viz|Raster|Compositor|Decoder/.test(threads.get(e.tid))).slice(0,10).map(fmt));
  console.log('special',overlap.filter(e=>/gl37-|[dD]ecode|[uU]pload|GC|[sS]hader|[lL]ink/.test(e.name)).slice(0,10).map(fmt));
}
