// Job 36. Drive only the isolated panel on the disposable QA server.
import fs from 'node:fs';
import assert from 'node:assert/strict';
import {rpc,sleep,until} from './walker-audit-cdp.mjs';

const moments={'black-hole':7,mirrorball:8,'infinity-foyer':6,'glyph-cascade':8,
  'yee-vs-pepe':6.2,'restroom-gag':2,quickdraw:5.3,aristortle:0,'marquee-photo':7};
export async function show({label,base,get,browser,p,ev,dir,errors,guard}){
  const shot=async name=>{
    const im=await p.call('Page.captureScreenshot',{format:'png',fromSurface:true});
    fs.writeFileSync(dir+name+'.png',Buffer.from(im.data,'base64'));
  };
  assert((await fetch(base+'/ctl/cmd',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({page:'lobby',cmd:'pollscreen',on:false})})).ok);
  await ev("void control33({cmd:'pollscreen',on:false,page:'lobby'})");
  await sleep(2500);
  if(label==='qa-looks'){
    for(const preset of ['off',...Array.from({length:13},(_,i)=>String(i))]){
      await ev('void CinemaPageLook.update({filterDirector:false,cinemaFilter:'+JSON.stringify(preset)+'})');
      await until(()=>ev('document.querySelector("#stage").dataset.cinemaFilter==='+JSON.stringify(preset)),'look '+preset,6);
      await sleep(900);
      assert(await ev('document.querySelector("#stage").contains(document.querySelector("#gl-walkers")) && !!document.querySelector("#stage").style.filter==='+ (preset!=='off')));
      await shot('look-'+preset);
    }
    await ev("control33({page:'lobby',cmd:'director',on:true});control33({page:'lobby',cmd:'follow'});void 0");
    await until(()=>ev('view33().cam.z>1.3'),'director move',70);
    console.log('director',await ev('view33().cam.z'));
    await shot('director');
  }else if(label==='qa-flight'){
    const flag=dir+'obs/recordings/record.flag';
    assert(process.env.A36_RECORD==='1'&&fs.existsSync(flag));
    fs.writeFileSync(flag,'on');
    try{
      await sleep(2200);
      await ev("void DD_FLY_PLAY({cut:false})");
      await until(()=>ev('__glLobby2.stats().flying'),'flight visible',60);
      const start=await ev('__glLobby2.stats().draws');
      assert(await ev("getComputedStyle(document.getElementById('gl-walkers')).display==='none'"));
      await sleep(1600);
      assert.equal(await ev('__glLobby2.stats().draws'),start);
      await until(()=>ev('!__glLobby2.stats().flying'),'return',85);
      await sleep(2400);
      assert(await ev('__glLobby2.stats().draws')>start);
      console.log('flight handover',start,await ev('__glLobby2.stats().draws'));
    }finally{fs.writeFileSync(flag,'off');await sleep(4500)}
  }else{
    const name=label.slice(3),key=name==='cloud'?'yee-vs-pepe':name;
    assert(Object.hasOwn(moments,key)||key==='reeducate');
    const {targetId}=await browser.call('Target.createTarget',{url:'about:blank',background:true});
    const tab=await until(async()=>(await get('list')).find(t=>t.id===targetId),'QA panel',10);
    const panel=await rpc(tab.webSocketDebuggerUrl);
    const desk=async expression=>{
      const r=await panel.call('Runtime.evaluate',{expression,returnByValue:true});
      if(r.exceptionDetails)throw Error(r.exceptionDetails.text);
      return r.result.value;
    };
    try{
      await panel.call('Network.enable');
      await panel.call('Network.setBlockedURLs',{urls:['*:18770/*','*:18765/*','*:18790/*']});
      await panel.call('Page.navigate',{url:base+'/control-qa.html'});
      await p.call('Page.bringToFront');
      const read=`(()=>{const g=document.querySelector('[data-event-controls="lobby"]');
        if(!g)return false;
        const s=g.querySelector('select[data-event-choice]'),b=g.querySelector('[data-run-event]');
        if(b.disabled||![...s.options].some(o=>o.value==='${key}'))return false;
        s.value='${key}';s.dispatchEvent(new Event('change'));b.click();return true})()`;
      const reedu=`(()=>{const b=[...document.querySelectorAll('button')].find(x=>x.textContent==='Reeducate'&&!x.hidden&&!x.disabled);if(!b)return false;b.click();return true})()`;
      await until(()=>desk(key==='reeducate'?reedu:read),'panel ready',key==='reeducate'?65:18);
      console.log('panel clicked',name);
      const on=key==='reeducate'?"document.querySelector('.reedu-decay')!==null":
        "cinemaEvents.status().event==='"+key+"'&&!cinemaEvents.status().staging";
      await until(()=>ev(on),'live cast',105);
      const target=key==='reeducate'?"document.querySelector('.reedu-arrive')!==null":
        key==='aristortle'?'turtleHit36()':name==='cloud'?"!!document.querySelector('.scuffle')":
        key==='restroom-gag'?"!!document.querySelector('.heart')":
        "cinemaEvents.status().seconds>="+moments[key];
      await until(()=>ev(target),'action',key==='aristortle'?172:55);
      if(key==='reeducate'||key==='restroom-gag')await sleep(700);
      if(key==='aristortle')await sleep(200);
      const info=await ev(`(()=>{window.stop33=true;CinemaPageLook.hold(true);for(const a of document.getAnimations())a.pause();
        for(const v of document.querySelectorAll('video'))v.pause();
        const {event,seconds,participants}=cinemaEvents.status();
        return {event,seconds,participants,cam:view33().cam,performers:document.querySelectorAll('.gl-performer').length}})()`);
      assert(key==='reeducate'||info.event===key);
      console.log('captured',name,info.seconds,info.participants,info.performers);
      const {x,y,z,mqa}=info.cam;
      for(const mode of ['dom','gl']){
        await ev('frame34('+[mode==='gl',x,y,z,mqa??1].join(',')+')');
        await sleep(350);await shot(name+'-'+mode);
      }
    }finally{
      panel.close();await browser.call('Target.closeTarget',{targetId});
    }
  }
  assert(!errors.length,errors[0]);
  assert(!await ev('loss33.length'));
  await guard();
}
