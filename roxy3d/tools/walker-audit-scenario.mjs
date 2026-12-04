import {tab,cmd,url,save,sleep,until,base} from './walker-audit-cdp.mjs';
import {observe} from './walker-audit-probe.mjs';
import assert from 'node:assert/strict';
const mode=process.argv[2]||'webgl', port=Number(process.argv[3]||18783);
const page=await tab(true),{ev}=page,rows=[];
const act=(c,d)=>cmd(port,c,d);
const wait=s=>sleep(s*1000);
const roster=async()=>(await(await fetch(base(port)+'/ctl/room-roster?page=auditorium')).json()).roster;
const report=async()=>save('steps-'+mode+'.json',{rows,errors:page.errors,routes:await ev('a21.routes'),frames:await ev('a21.frames'),weak:await ev('a21.weak()')});
async function step(name,action){
  await ev('a21.begin('+JSON.stringify(name)+')');
  let detail,failure;
  try {detail=await action();}catch(e){failure=e.message;}
  const s=await ev('a21.end()');
  rows.push({name,detail,failure,...s,checks:s.end.checked-s.start.checked,bad:s.end.bad-s.start.bad});
  await report();
  console.log(mode,name,rows.at(-1).checks,rows.at(-1).bad,failure||'');
}
try{
  const flags=mode==='html'?'glroom=0':mode==='dom'||mode==='atlas-ref'||mode==='atlas-fast'?'glab=1':'';
  const atlas=mode.startsWith('atlas');
  await page.nav(url(port,flags+'&littermin=40&doze='+(atlas?'35':'20')+(mode.endsWith('ref')?'&walk=ref':'')));
  await observe(page);
  if(mode==='dom'){await until(()=>ev('window.DD_GLAB?.stats().ready'),'GL lab');await ev("DD_GLAB.view('dom')");}
  await act('director',{on:false});await act('phaseAuto',{on:false});await act('setting',{key:'timedEvents',value:false});
  await act('phase',{value:'seating'});await act('wide');
  if(mode==='loss'){
    await until(()=>ev("!!document.querySelector('#stage.glroom #glroom')"),'normal WebGL room');
    const original=await ev('location.href');
    await ev("document.querySelector('#glroom').getContext('webgl2').getExtension('WEBGL_lose_context').loseContext()");
    await until(()=>ev("location.search.includes('glroom=0') && window.DD_WALK?.stats().checked>0").catch(()=>false),'HTML context-loss recovery');
    await observe(page);
    await step('context loss, recovered HTML animation',()=>wait(15));
    save('fallback.json',{original,url:await ev('location.href'),stats:await ev('DD_WALK.stats()'),errors:page.errors});
  }else if(atlas){
    await until(()=>ev('window.DD_GLAB?.stats().ready && DD_GLAB.stats().atlas && a21room().walkers.size>=8'),'GL crowd');
    await wait(6);await step('atlas awake',()=>wait(11));await wait(48);await step('atlas sleeping',()=>wait(11));
  }else if(mode==='path-ref'||mode==='path-fast'){
    await step('reset arrivals',async()=>{await act('reset');await wait(100);});
    await step('exit',async()=>{await act('houseOut',{on:true});await wait(135);});
    await step('return',async()=>{await act('houseOut',{on:false});await wait(110);});
  }else{
    await step('settled, doze, phone, chatter reactions',()=>wait(35));
    await step('zoom, seat and follow',async()=>{
      const p=(await roster()).find(w=>w.seat);
      await act('zoom',{value:2.6});await act('follow',{nick:p.nick});await wait(8);await act('wide');return p.key;
    });
    await step('seat pass out and back',async()=>{
      const p=(await roster()).find(w=>w.seat && !w.steppedOut);
      const pass=away=>act('reentryPass',{nick:p.nick,seat:p.seat,away});
      await pass(true);await wait(32);await pass(false);await wait(40);return p.key;
    });
    await step('reeducate',async()=>{
      const p=(await roster()).find(w=>w.seat && /^(YEE|YeeSmug|YeeLaugh|ComfYEE)$/.test(w.emote));
      if(!p)return 'no seated Yee wearer';
      await act('reeducate',{nick:p.nick});await wait(23);await act('wide');return p.emote;
    });
    for(const event of ['aisle-vendor','popcorn-pass','beach-ball','interval-ices','popcorn-run']){
      await step(event,async()=>{
        await act('phase',{value:event==='popcorn-run'?'dim':'seating'});await act('wide');
        if(event==='interval-ices')await act('intermission',{minutes:5});
        await wait(2);const id='a21-'+Date.now();
        await act('runEvent',{event,requestId:id});
        const status=()=>ev('auditoriumEvents.status()');
        const playing=await until(async()=>{const s=await status();return s.event===event && s.cue?.id===id && s;},'start '+event,95);
        assert(!playing.enabled);
        const end=await until(async()=>{const s=await status();return !s.event && s;},'finish '+event,160);
        if(event==='interval-ices')await act('intermission',{minutes:0});
        return {playing,end};
      });
    }
    await step('film, lights up and outro',async()=>{await act('phase',{value:'film'});await wait(9);await act('lights',{on:true});await wait(8);await act('outro');await wait(10);});
    await step('litter clock',async()=>{await act('phase',{value:'seating'});await act('litter',{on:true});await wait(9);});
    await step('everyone leaves and sweep',async()=>{await act('houseOut',{on:true});await wait(95);});
    await step('house open, returns',async()=>{await act('houseOut',{on:false});await wait(65);});
    await step('reset and late arrivals',async()=>{await act('reset');await act('phase',{value:'dim'});await wait(100);});
    await page.call('HeapProfiler.collectGarbage');await report();
  }
}finally{await page.call('Page.close').catch(()=>{});page.close();}
