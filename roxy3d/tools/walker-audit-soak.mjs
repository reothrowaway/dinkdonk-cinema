import assert from 'node:assert/strict';
import {tab,cmd,url,save,sleep,until} from './walker-audit-cdp.mjs';
const page=await tab(true);
try {
  const {ev}=page, address=url(18780,'doze=20');
  await page.nav(address);
  const controls=[];
  for(const [selector,kind] of [['#world .w.sit','figure'],['#names .nm','name']]){
    await until(()=>ev('document.querySelectorAll("#world .w.sit").length>5'),'seated controls');
    const before=await ev(`(() => {
      DD_WALK.reset();
      const el=[...document.querySelectorAll(${JSON.stringify(selector)})].find(e=>e.style.transform);
      if(!el)return false;
      const original=el.style.transform;
      el.style.transform='translate(77777px, 77777px)';
      return {original,corrupted:el.style.transform};
    })()`);
    assert(before);
    const stats=await until(()=>ev('DD_WALK.stats().bad && DD_WALK.stats()'),'checker detects '+kind);
    controls.push({kind,...before,...stats});
    assert.equal(stats.firstBad.dom,before.corrupted);
    save('negative.json',controls);
    await page.nav(address+'&reload='+kind);
  }
  await cmd(18780,'every',{value:30});await cmd(18780,'director',{on:true});
  await ev(`window.realMsgs=0;SB.on('msg',()=>window.realMsgs++);`);
  const rows=[], start=performance.now();
  while(true){
    await page.call('HeapProfiler.collectGarbage');
    const s=await ev(`({stats:DD_WALK.stats(),walkers:document.querySelectorAll('#world .w').length,gl:document.querySelector('#stage').classList.contains('glroom'),zoom:DD_AUD.jan().cam[2],messages:realMsgs})`);
    const heap=await page.call('Runtime.getHeapUsage');
    rows.push({seconds:(performance.now()-start)/1000,...s,heap:heap.usedSize});
    save('soak.json',{rows,errors:page.errors});
    if(rows.at(-1).seconds>=1800)break;
    await sleep(30000);
  }
} finally {await page.call('Page.close').catch(()=>{});page.close();}
