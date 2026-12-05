// Freeze one real lobby pose in portable OBS, keeping walkers visible. A-B-A
// reuses the same scene, camera, media times and coordinates for all captures.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {rpc,sleep,until} from './walker-audit-cdp.mjs';
import {connectOBS} from './lobby-walker-rig/session.mjs';
const framing=process.argv[2], run=process.argv[3] || framing;
assert(['wide','close'].includes(framing) && /^[a-z0-9-]+$/.test(run));
const out=path.resolve('roxy3d/qa-night/a23',run);
fs.mkdirSync(out,{recursive:false});
const base='http://127.0.0.1:18780';
const target=(await(await fetch('http://127.0.0.1:18789/json/list')).json()).find(x=>x.url.startsWith(base+'/lobby-qa.html?everyone=1'));
assert(target);
const errors=[];
const c=await rpc(target.webSocketDebuggerUrl,m=>{
  if(m.method==='Runtime.exceptionThrown') errors.push(m.params.exceptionDetails.text);
});
const obs=await connectOBS();
const ev=async expression=>{
  const r=await c.call('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});
  assert(!r.exceptionDetails,r.exceptionDetails?.exception?.description);return r.result.value;
};
async function cmd(cmd,fields={}){
  const r=await fetch(base+'/ctl/cmd',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({page:'lobby',cmd,...fields})});
  assert(r.ok);
}
const shot=async label=>{
  const {data}=await c.call('Page.captureScreenshot',{format:'png'});
  fs.writeFileSync(path.join(out,label+'.png'),Buffer.from(data,'base64'));
  const {imageData}=await obs.req('GetSourceScreenshot',{sourceName:'DinkDonk Lobby',imageFormat:'png',imageWidth:1920,imageHeight:1080});
  fs.writeFileSync(path.join(out,'program-'+label+'.png'),Buffer.from(imageData.split(',')[1],'base64'));
};
const animatedEmotes=()=>ev(`(async()=>{
  const nodes=[...document.querySelectorAll('.w .emote')].filter(e=>e.getBoundingClientRect().width);
  const records=nodes.map(()=>new Set());
  for(let i=0;i<16;i++){
    nodes.forEach((node,j)=>{if(node.isConnected){const s=getComputedStyle(node);records[j].add([s.backgroundPosition,s.transform,s.left].join('/'))}});
    await new Promise(resolve=>setTimeout(resolve,77));
  }
  return {tracked:nodes.length,changed:records.filter(values=>values.size>1).length};
})()`);
try{
  await c.call('Runtime.enable');
  await c.call('Page.reload',{ignoreCache:false});
  await until(()=>ev("!!window.cinemaEvents && document.querySelectorAll('.w .bod').length>=5"),'real walkers');
  await cmd('director',{on:false});
  await cmd('setting',{key:'filterDirector',value:false});
  await cmd('setting',{key:'cinemaFilter',value:'off'});
  await cmd('setting',{key:'janitor',value:'always'});
  await cmd('zoom',{value:2.6});await cmd('wide');await sleep(3300);
  const motionWide=await animatedEmotes();
  const zoom=()=>ev("Number(document.querySelector('#cam').style.transform.match(/scale\\(([^)]+)\\)/)?.[1])");
  if(framing==='close'){
    for(let i=0;i<5;i++){
      const nick=await ev("Array.from(document.querySelectorAll('.w:not(.staff)')).find(e=>Number(getComputedStyle(e).opacity)>.8 && e.querySelector('.nm')?.textContent)?.querySelector('.nm').textContent");
      if(nick)await cmd('follow',{nick});else await cmd('random');
      await sleep(3200);if(await zoom()>2.58)break;
    }
  }
  await until(async()=>Math.abs(await zoom()-(framing==='close'?2.6:1))<.006,'requested camera position',30);
  const motionAtFraming=framing==='close'?await animatedEmotes():motionWide;
  const original=await ev(`(()=>{
    const els=[...document.querySelectorAll('.w')];
    return {frame:[innerWidth,innerHeight],camera:document.querySelector('#cam').style.transform,
      walkers:els.length,outside:els.filter(e=>e.classList.contains('out')).length,
      names:document.querySelectorAll('#names .nm,.w .nm').length,bubbles:document.querySelectorAll('.bub,.bubble').length,
      transforms:els.filter(e=>e.style.transform.startsWith('translate3d')).length,
      style:getComputedStyle(els[0]).willChange,
      failedImages:[...document.images].filter(e=>e.currentSrc&&e.complete&&!e.naturalWidth).map(e=>new URL(e.currentSrc).pathname).slice(0,12)};
  })()`);
  // Stop the simulation at its current real pose. Preserve all descendants,
  // including the event's suffix scale, the shadow and the animated emote.
  await ev(`window.requestAnimationFrame=()=>0;document.querySelectorAll('video').forEach(v=>v.pause());document.getAnimations().forEach(a=>a.pause());true`);
  await sleep(250);
  // An animated image keeps decoding independently of rAF. Reuse its decoded
  // pixels in the same img, with its native size and CSS intact, across A-B-A.
  const imageFreeze=await ev(`(async()=>{
    const result={held:0,unavailable:0};
    for(const im of document.querySelectorAll('.w img')){
      if(!im.complete||!im.naturalWidth)continue;
      try{
        const cv=document.createElement('canvas');cv.width=im.naturalWidth;cv.height=im.naturalHeight;
        cv.getContext('2d').drawImage(im,0,0);
        const decoded=cv.toDataURL();im.removeAttribute('srcset');im.src=decoded;await im.decode();result.held++;
      }catch{result.unavailable++}
    }
    return result;
  })()`);
  await c.call('Emulation.setVirtualTimePolicy',{policy:'pause'});
  await ev(`window.a23Pose=[...document.querySelectorAll('.w')].map(e=>[e,e.style.transform]);true`);
  for(const [label,candidate,settleMs] of [['a',false,270],['b',true,350],['b-repeat',true,210],['a-repeat',false,390]]){
    await ev(`(()=>{
      document.querySelector('#stage').classList.toggle('no-wwc',${candidate});
      for(const [e,t] of a23Pose){
        const flat=t.replace(/^translate3d\\(([^,]+),\\s*([^,]+),\\s*0(?:px)?\\)/,'translate($1, $2)');
        e.style.transform=${candidate}?flat:flat.replace(/^translate\\(([^,]+),\\s*([^)]+)\\)/,'translate3d($1, $2, 0px)');
      }
      return document.querySelector('#world').offsetHeight;
    })()`);
    await sleep(settleMs);
    await shot(label);
  }
  const boxes=await ev(`[...document.querySelectorAll('.w .em,.w .sh,.w .umbs,.w .nm,.bub')].map(e=>{const r=e.getBoundingClientRect();return [e.className,r.x,r.y,r.width,r.height]}).filter(r=>r[3]>0&&r[4]>0&&r[1]+r[3]>0&&r[2]+r[4]>0&&r[1]<innerWidth&&r[2]<innerHeight)`);
  fs.writeFileSync(path.join(out,'pose.json'),JSON.stringify({original,boxes,imageFreeze,motionWide,motionAtFraming,errors},null,2));
  console.log(original,errors);
}finally{
  try{await c.call('Page.navigate',{url:'about:blank'})}finally{c.close();obs.close()}
}
