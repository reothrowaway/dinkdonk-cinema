// Isolated Edge or portable OBS. CDP process IDs are scoped to this QA browser.
import fs from 'node:fs';
import {execFileSync} from 'node:child_process';
import assert from 'node:assert/strict';
import {gunzipSync} from 'node:zlib';
import {sleep,until} from './walker-audit-cdp.mjs';

export async function monitor({p,browser,ev,state,sample,guard,label,gl,dir,errors,layers,traceEnd}){
  async function trace(){
    const end=traceEnd();
    await browser.call('Tracing.start',{categories:'-*,blink.user_timing,disabled-by-default-devtools.timeline.frame',transferMode:'ReturnAsStream',streamCompression:'gzip'});
    return async()=>{
      await browser.call('Tracing.end');
      const result=await end;
      assert(!result.dataLossOccurred&&result.stream);
      const parts=[];
      for(;;){
        const x=await browser.call('IO.read',{handle:result.stream,size:4*1024*1024});
        parts.push(Buffer.from(x.data,x.base64Encoded?'base64':'utf8'));
        if(x.eof)break;
      }
      await browser.call('IO.close',{handle:result.stream});
      return JSON.parse(gunzipSync(Buffer.concat(parts))).traceEvents;
    };
  }
  const ram=async pid=>{
    const processes=(await browser.call('SystemInfo.getProcessInfo')).processInfo;
    const gpu=processes.find(x=>x.type==='GPU').id;
    const render=processes.filter(x=>x.type.toLowerCase()==='renderer'&&x.id===pid).map(x=>x.id);
    assert(render.length===1&&[gpu,...render].every(Number.isSafeInteger));
    const ps=`$ErrorActionPreference='Stop'
    $ids=@(${render.join(',')})
    $renderers=Get-Process -Id $ids
    $vram=Get-CimInstance Win32_PerfFormattedData_GPUPerformanceCounters_GPUProcessMemory | Where-Object {$_.Name -like 'pid_${gpu}_*'}
    [PSCustomObject]@{dedicated=($vram|Measure-Object -Property DedicatedUsage -Sum).Sum;ram=($renderers|Measure-Object -Property WorkingSet64 -Sum).Sum;privateBytes=($renderers|Measure-Object -Property PrivateMemorySize64 -Sum).Sum;renderers=$ids.Count}|ConvertTo-Json -Compress`;
    const r=JSON.parse(execFileSync('powershell.exe',['-NoProfile','-Command',ps],{encoding:'utf8',windowsHide:true,timeout:30000}));
    for(const k of ['dedicated','ram','privateBytes']){assert(r[k]>0,k);r[k]=+(r[k]/1048576).toFixed(2)}
    return r;
  };
  const rows=[],save=(row)=>{
    rows.push(row);
    fs.writeFileSync(dir+label+'-'+(gl?'gl':'dom')+'.csv',[Object.keys(row),...rows.map(Object.values)].map(r=>r.join(',')).join('\n')+'\n');
    console.log(JSON.stringify(row));
  };
  if(label==='qa-memory'){
    const finish=await trace();
    await ev("performance.mark('renderer36').startTime");
    const pid=(await finish()).find(e=>e.name==='renderer36').pid;
    for(const name of ['wide','close','return']){
      if(name!=='wide')await ev("void control33({page:'lobby',cmd:'"+(name==='close'?'pollzoom':'wide')+"'})");
      await sleep(6000);
      const s=await state();
      assert(s.live&&!s.loss&&!errors.length&&(name==='close'?s.zoom>3.9:s.zoom<1.04));
      save({name,walkers:s.walkers,layers:layers(),...await ram(pid)});
    }
    return;
  }
  const soak=label==='qa-soak';
  assert(soak||label==='qa-busy');
  // In a shared room the server decides which new arrivals to follow.
  const command=async cmd=>assert((await fetch('http://127.0.0.1:18782/ctl/cmd',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({page:'lobby',...cmd})})).ok);
  await command({cmd:'pollscreen',on:false});
  if(soak)await command({cmd:'director',on:true});
  await ev(`for(const c of [{cmd:'pollscreen',on:false},{cmd:'settings',values:{timedEvents:true,filterDirector:false,cinemaFilter:'off'}},{cmd:'director',on:true}])control33({...c,page:'lobby'});void 0`);
  await sleep(3200);
  assert(await ev('cinemaEvents.status().enabled'));
  if(soak)await ev("void control33({page:'lobby',cmd:'follow'})");
  await ev(`window.count36=0;window.peak36=1;window.shows36=new Set();requestAnimationFrame(function tick(){count36++;if(count36%15===0){peak36=Math.max(peak36,zoom36());const e=cinemaEvents.status().event;if(e)shows36.add(e);}requestAnimationFrame(tick)});void 0`);
  const start=Date.now();
  const long=soak&&process.env.A37==='1';
  // Don't continuously stream compositor trees or retain inspected nodes
  // during a memory test. Sample the live layer count once per minute.
  if(long){
    await p.call('LayerTree.disable');
    await p.call('DOM.disable');
  }
  // In slow real chat leave the page up longer, without injecting arrivals.
  for(let i=1;i<=(long?90:soak?30:1);i++){
    // A fixed 15-second trace once per minute leaves time to drain CDP
    // and sample Windows counters outside the measured window.
    if(soak)await sleep(Math.max(0,start+i*60000-15000-Date.now()));
    if(i>1&&i%4===0)await guard();
    if(!soak){
      // An arrival can steal the camera before the cue. Start the server's
      // automatic follows after both the event and local director are on.
      await ev("void control33({page:'lobby',cmd:'wide'})");
      await ev("void control33({page:'lobby',cmd:'runEvent',event:'mirrorball',requestId:'busy36"+(gl?'gl':'dom')+"'})");
      await until(()=>ev("cinemaEvents.status().event==='mirrorball'"),'Mirrorball cast',20);
      await command({cmd:'director',on:true});
    }
    const finish=await trace();
    const a=await sample();
    const t0=await ev("count36=0;performance.mark('start36').startTime");
    await sleep(soak?15000:55000);
    const snap=await ev("({n:count36,peak:peak36,events:[...shows36].join('|'),t:performance.mark('end36').startTime})");
    const b=await sample();
    await ev("peak36=1;shows36.clear();void 0");
    if(long){
      await p.call('LayerTree.enable');
      await sleep(100);
      await p.call('LayerTree.disable');
    }
    const lc=layers(),s=await state();
    const events=await finish();
    const lo=events.find(e=>e.name==='start36').ts,hi=events.find(e=>e.name==='end36').ts;
    const ids=new Set(),holes=new Set();
    for(const e of events)if(e.name==='PipelineReporter'&&e.ts>=lo&&e.ts<hi){
      const f=e.args.frame_reporter??e.args.chrome_frame_reporter;
      if(f?.state!=='STATE_PRESENTED_ALL')continue;
      const key=[f.frame_source,f.layer_tree_host_id,f.frame_sequence].join('/');
      ids.add(key);if(f.has_missing_content)holes.add(key);
    }
    const sec=(snap.t-t0)/1000,round=x=>+x.toFixed(3);
    const retained={};
    if(long){
      const perf=(await p.call('Performance.getMetrics')).metrics;
      for(const field of ['JSHeapUsedSize','Nodes','Documents'])retained[field]=perf.find(x=>x.name===field).value;
      retained.scratch=s.floor.atlas.scratch;
      retained.warming=+s.floor.atlas.warming;
    }
    save({minute:i,elapsed:round((Date.now()-start)/1000),sample:round(sec),callbacks:snap.n,presented:ids.size,missing:holes.size,
      fps:round(snap.n/sec),shown:round(ids.size/sec),main:round((b.main-a.main)*1000/snap.n),gpu:round((b.gpu-a.gpu)*1000/snap.n),
      layers:lc,walkers:s.walkers,peak:round(snap.peak),events:snap.events,atlas:s.floor?.atlas.used??0,entries:s.floor?.atlas.entries??0,cycles:s.floor?.atlas.cycles??0,
      losses:s.loss,errors:errors.length,...retained,...(soak?await ram(events.find(e=>e.name==='start36').pid):{})});
    if(!soak)assert(snap.events.includes('mirrorball'));
    assert(await ev('autofollow36()&&cinemaEvents.status().enabled'));
    assert(ids.size&&a.id===b.id&&s.live&&!s.loss&&!errors.length&&!s.floor?.atlas.full);
    if(long&&process.env.A37_HEAP==='1'&&[1,15,30,45,59].includes(i)){
      // Outside callback windows, after reading the Windows counters.
      const end=traceEnd();
      await browser.call('Tracing.start',{categories:'-*,disabled-by-default-memory-infra',transferMode:'ReturnAsStream',streamCompression:'gzip'});
      await browser.call('Tracing.requestMemoryDump',{levelOfDetail:'detailed',deterministic:false});
      await browser.call('Tracing.end');
      const {stream}=await end,buf=[];
      for(;;){
        const x=await browser.call('IO.read',{handle:stream});
        buf.push(Buffer.from(x.data,'base64'));
        if(x.eof)break;
      }
      await browser.call('IO.close',{handle:stream});
      const pid=events.find(e=>e.name==='start36').pid;
      const dumps=JSON.parse(gunzipSync(Buffer.concat(buf))).traceEvents.find(e=>e.pid===pid&&e.args?.dumps?.allocators)?.args.dumps;
      if(!dumps)continue;
      const keep=['blink_gc/main/heap','v8/main/heap','web_cache','malloc','partition_alloc','media','cc','gpu','canvas'];
      const bytes=Object.fromEntries(keep.filter(k=>dumps.allocators[k]).map(k=>{
        const values=dumps.allocators[k].attrs;
        return [k,Object.fromEntries(Object.entries(values).filter(([,v])=>v.type==='scalar').map(([n,v])=>[n,parseInt(v.value,16)]))];
      }));
      fs.writeFileSync(dir+label+'-heap-'+i+'.json',JSON.stringify(bytes,null,2));
    }
    if(long&&i>=60&&s.floor.atlas.cycles>=6)break;
  }
}
