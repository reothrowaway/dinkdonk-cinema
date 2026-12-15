// Reduce private Edge traces. Keep layer paths, URLs and profiles under cache.
import fs from 'node:fs';
import {createGunzip} from 'node:zlib';
import {createInterface} from 'node:readline';
const base=process.env.A36==='1'?'cache/a36/qa-profile-':'cache/a35/qa-profile-',get=file=>JSON.parse(fs.readFileSync(base+file+'.json'));
const top=(a,n=25)=>Object.entries(a).sort((a,b)=>b[1]-a[1]).slice(0,n).map(([k,v])=>[k,+v.toFixed(2)]);
const hist=(a,k,w=1)=>a[k]=(a[k]||0)+w;
const data=get('cpu'),node=new Map(data.nodes.map(n=>[n.id,n])),cpu={},parents={},paths={};
for(const n of data.nodes)for(const id of n.children||[])parents[id]=n.id;
for(const [i,s] of data.samples.entries()){
  const w=data.timeDeltas[i]/1000;
  const keys=[];
  for(let id=s;id;id=parents[id]){
    const f=node.get(id).callFrame;
    keys.push((f.functionName||'anon')+':'+(f.lineNumber+1));
  }
  hist(cpu,keys[0],w);hist(paths,keys.slice(0,4).reverse().join('>'),w);
}
const rows=get('1-gl'),n=rows.reduce((s,r)=>s+r.n,0);
console.log('frames',n,'gaps',rows.map(r=>[r.name,r.worst,r.mainGap]));
console.log('cpu',top(cpu),'paths',top(paths));
const times={},threads={},processes={},tasks=[],counts={},samples={},heap=[];
for(const suffix of ['1-gl','1-gl-tiles']){
  for await(let line of createInterface({input:fs.createReadStream(base+suffix+'.trace.gz').pipe(createGunzip()),crlfDelay:Infinity})){
    if(!line.includes('"name"'))continue;
    let e;
    try{e=JSON.parse(line.trim().replace(/^.*?"traceEvents":\s*\[/,'').replace(/\],"metadata":.*$/,'').replace(/,$/,''))}catch{continue}
    const {pid,tid,name,args,ts,dur,tdur}=e;
    if(name==='thread_name')threads[tid]=args.name;
    if(name==='process_name')processes[pid]=args.name;
    if(e.ph==='v'&&args?.dumps?.allocators){
      const a=args.dumps.allocators,mem={};
      for(const k in a)if(k.startsWith('cc/tile_memory/provider_')&&k.split('/').length===4)
        mem[k.slice(k.lastIndexOf('/')+1)]=parseInt(a[k].attrs.size.value,16)/1048576;
      if(Object.keys(mem).length)heap.push(mem);
    }
    if(suffix!=='1-gl')continue;
    hist(counts,name);
    if(/(RasterTask|Checkerboard|[mM]issing)/.test(name)&&!samples[name])samples[name]=args;
    if(!dur)continue;
    if(dur>45000)tasks.push([name,ts,dur,tid]);
    const a=times[tid]||={};
    hist(a,name,(tdur??dur)/1000);
  }
}
fs.writeFileSync(base+'summary.json',JSON.stringify({cpu,paths,n,threads,processes,tasks,times,counts,samples,heap}));
console.log('threads',Object.entries(times).filter(([k])=>/CrRendererMain|CrGpuMain|VizCompositor|Compositor$/.test(threads[k])).map(([k,a])=>[k,threads[k],Object.fromEntries(top(a,14))]));
console.log('big tasks',tasks.slice(0,10),'flags',JSON.stringify(samples).slice(0,700),'heaps',heap.map(a=>Object.keys(a).length));
function system(l){
  const k=l.path||'';
  for(const [name,re] of [
    ['Loops',/proploop/],['Marquee',/mqtext/],['Hardware',/poll-render-layer/],['Picture',/poll-render-picture|pscr/],
    ['Traffic',/veh/],['Props',/\.prop|wetsign|tvscr|\.item|glint|ldip/],['Doors and NPC',/\.sheet|door/],
    ['Items',/:haze|:beam|:soda|:nachos|:pigeon|:bridge|:gnome/],['Signs',/\.led|\.poster/],
    ['Weather',/rain|skyfx|lifefx|DIV\.layer/],['Speech',/bubbles|\.fl/],['World',/gl-foreground|gl-walkers|VIDEO#loop/]
  ])if(re.test(k))return name;
  return 'Other';
}
for(const name of ['wide','hold1']){
  const tally={};
  for(const l of get(name+'-layers'))hist(tally,system(l));
  console.log(name,tally);
}
