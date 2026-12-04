import {tab,cmd,url,save,sleep,until} from './walker-audit-cdp.mjs';
import {observe} from './walker-audit-probe.mjs';
const port=18783;
const pages=await Promise.all([tab(true),tab(true)]);
const result={ref:[],fast:[]},arms=['ref','fast'];
const act=(c,d)=>cmd(port,c,d);
const wait=s=>sleep(1000*s);
const both=f=>Promise.all(pages.map(f));
async function step(name,action){
  await both(p=>p.ev('a21.begin('+JSON.stringify(name)+')'));
  let detail,failure;
  try{detail=await action();}catch(e){failure=e.message;}
  await both(async(p,i)=>{
    const s=await p.ev('a21.end()');
    result[arms[i]].push({name,detail,failure,...s,checks:s.end.checked-s.start.checked,bad:s.end.bad-s.start.bad});
    save('paired-'+arms[i]+'.json',{rows:result[arms[i]],routes:await p.ev('a21.routes'),weak:await p.ev('a21.weak()'),errors:p.errors});
  });
  console.log(name,failure||'');
}
try{
  await act('phase',{value:'seating'});await act('director',{on:false});await act('wide');
  await both(async(p,i)=>{await p.nav(url(port,'doze=20&littermin=40'+(i?'':'&walk=ref')));await observe(p);});
  await act('setting',{key:'timedEvents',value:false});
  for(const event of ['aisle-vendor','popcorn-pass']){
    await step(event,async()=>{
      await act('wide');const id='pair-'+Date.now();await act('runEvent',{event,requestId:id});
      return await both(async(p)=>{
        const get=()=>p.ev('auditoriumEvents.status()');
        const playing=await until(async()=>{const s=await get();return s.cue?.id===id && s.event===event && !s.enabled && s;},'manual '+event,95);
        const end=await until(async()=>{const s=await get();return !s.event && s;},'complete '+event,170);
        return {playing,end};
      });
    });
  }
  await step('reset arrivals',async()=>{await act('reset');await wait(140);});
  await step('seat, follow, zoom and lit floor',async()=>{await act('yeefront');await act('litter',{on:true});await act('zoom',{value:2.6});await act('random');await wait(9);await act('wide');});
  await step('everyone leaves',async()=>{await act('houseOut',{on:true});await wait(165);});
  await step('sweep and collect lost glasses',async()=>{
    // Housekeeping hook starts the normal two-person sweep when the queue stays busy.
    await both(p=>p.ev('window.__hall.startCleanup()'));await wait(100);
  });
  await step('return',async()=>{await act('houseOut',{on:false});await wait(140);});
  await both(p=>p.call('HeapProfiler.collectGarbage'));await step('released memos',()=>wait(1));
}finally{await both(async p=>{await p.call('Page.close').catch(()=>{});p.close();});}
