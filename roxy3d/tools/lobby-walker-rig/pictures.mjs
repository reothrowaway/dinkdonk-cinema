import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {connectOBS,room,cmd,dir,sleep,until} from './session.mjs';
const arm=process.argv[2];assert(['A','B'].includes(arm));
const out=path.join(dir,'pictures-'+arm);fs.mkdirSync(out,{recursive:false});
const obs=await connectOBS(),req=obs.req;
assert.equal((await req('GetSceneCollectionList')).currentSceneCollectionName,'A23'+arm);
const errors=[],meta={};
const l=await room('lobby',m=>{if(m.method==='Runtime.exceptionThrown')errors.push(m.params.exceptionDetails.text)});
const ctl=(name,fields)=>cmd('lobby',name,fields);
const set=(key,value)=>ctl('setting',{key,value});
const state=`(()=>{
  const vis=e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);return !!r.width&&!!r.height&&r.right>0&&r.left<innerWidth&&r.bottom>0&&r.top<innerHeight&&s.visibility==='visible'&&s.display!=='none'&&Number(s.opacity)>.01};
  const count=sel=>[...document.querySelectorAll(sel)].filter(vis).length;
  return {walkers:document.querySelectorAll('.w').length,seen:count('.w .em'),names:count('.nm'),bubbles:count('.bub'),
    shadows:count('.w .sh'),umbrellas:count('.w.out .umbs,.w.out .umb'),staff:count('.w.staff .em'),
    janitor:[...document.querySelectorAll('.w img.em')].some(im=>/cpmop/i.test(im.currentSrc)&&vis(im)),
    cam:document.querySelector('#cam').style.transform,look:document.querySelector('#stage').dataset.cinemaFilter,
    scaled:[...document.querySelectorAll('.w')].filter(e=>e.style.transform.includes('scale(')).map(e=>e.style.transform).slice(0,8),
    event:window.cinemaEvents?.status()?.event,video:window.DD_FLY_VIDEO?.currentTime};
})()`;
async function take(label){
  const before=await l.ev(state);
  const {imageData}=await req('GetSourceScreenshot',{sourceName:'DinkDonk Lobby',imageFormat:'png',imageWidth:1920,imageHeight:1080});
  fs.writeFileSync(path.join(out,label+'.png'),Buffer.from(imageData.split(',')[1],'base64'));meta[label]=before;
}
async function animation(){
  return l.ev(`(async()=>{
    const els=[...document.querySelectorAll('.w .emote,.w .emote *')].filter(e=>e.getAnimations().length);
    const records=els.map(()=>new Set());
    for(let i=0;i<18;i++){
      els.forEach((e,j)=>{if(e.isConnected){const s=getComputedStyle(e);records[j].add([s.backgroundPosition,s.left,s.transform].join('/'))}});
      await new Promise(r=>setTimeout(r,73));
    }
    return {tracked:records.length,changed:records.filter(r=>r.size>1).length};
  })()`);
}
async function overlaps(frame){
  const found={};
  for(let i=0;i<30;i++){
    const samples=await l.ev(`(()=>{
      const hits={}, cache=window.a23Alpha ||= new Map();
      const props=[...document.querySelectorAll('img.prop')].filter(e=>e.complete&&e.naturalWidth&&getComputedStyle(e).display!=='none');
      for(const w of document.querySelectorAll('.w:not(.staff)')){
        const em=w.querySelector('.em');if(!em||Number(getComputedStyle(w).opacity)<.65)continue;
        const a=em.getBoundingClientRect();
        for(const img of props){
          const b=img.getBoundingClientRect(), left=Math.max(0,a.left,b.left),right=Math.min(innerWidth,a.right,b.right),
            top=Math.max(0,a.top,b.top),bottom=Math.min(innerHeight,a.bottom,b.bottom);
          if(right-left<3||bottom-top<3)continue;
          let mask=cache.get(img.currentSrc);
          if(mask===undefined){
            try{const cv=document.createElement('canvas');cv.width=img.naturalWidth;cv.height=img.naturalHeight;
              const ctx=cv.getContext('2d',{willReadFrequently:true});ctx.drawImage(img,0,0);mask=ctx.getImageData(0,0,cv.width,cv.height)}
            catch{mask=null}cache.set(img.currentSrc,mask);
          }
          if(!mask)continue;
          const file=new URL(img.currentSrc).pathname.split('/').pop(),
            item=/glass_(left|right)/.test(file)?'glass':img.currentSrc.includes('out10tm/')&&img.classList.contains('mqfade')?'canopy':'prop',
            wz=Number(getComputedStyle(w).zIndex),pz=Number(getComputedStyle(img).zIndex),
            above=wz===pz?!!(img.compareDocumentPosition(w)&Node.DOCUMENT_POSITION_FOLLOWING):wz>pz,
            side=above?'front':'behind';
          for(const fx of [.25,.5,.75])for(const fy of [.25,.5,.75]){
            const x=left+(right-left)*fx,y=top+(bottom-top)*fy,
              px=Math.floor((x-b.left)*mask.width/b.width),py=Math.floor((y-b.top)*mask.height/b.height);
            if(mask.data[4*(py*mask.width+px)+3]>48)hits[item+'-'+side]={file,x,y,walkerZ:w.style.zIndex,propZ:img.style.zIndex};
          }
        }
      }
      return hits;
    })()`);
    const fresh=Object.keys(samples).filter(k=>!found[k]);
    if(fresh.length){await take(frame+'-depth-'+i);for(const k of fresh)found[k]={...samples[k],shot:frame+'-depth-'+i}}
    if(Object.keys(found).length===6)break;
    await sleep(600);
  }
  return found;
}
async function framing(close){
  await ctl('wide');await sleep(6200);
  if(!close)return;
  for(let i=0;i<4;i++){
    const nick=await l.ev("Array.from(document.querySelectorAll('.w:not(.staff)')).find(e=>Number(getComputedStyle(e).opacity)>.8 && e.querySelector('.nm')?.textContent)?.querySelector('.nm').textContent");
    if(nick)await ctl('follow',{nick});else await ctl('random');
    await sleep(6400);
    if(await l.ev("Number(document.querySelector('#cam').style.transform.match(/scale\\(([^)]+)\\)/)?.[1])>=2.595"))return;
  }
  throw Error('Could not follow a real chatter');
}
try{
  await req('SetCurrentProgramScene',{sceneName:'DinkDonk Lobby'});await ctl('director',{on:false});
  await cmd('auditorium','phaseAuto',{on:false});await cmd('auditorium','phase',{value:'seating'});
  await set('filterDirector',false);await set('cinemaFilter','off');await set('janitor','always');await set('timedEvents',false);await ctl('zoom',{value:2.6});
  await until(()=>l.ev("document.querySelectorAll('.w:not(.staff) .bod').length>=10 && !!window.cinemaEvents"),'real crowd');
  for(const frame of ['wide','close']){
    await framing(frame==='close');
    await take(frame);meta[frame+'-animated-emotes']=await animation();await take(frame+'-motion');
    meta[frame+'-depth']=await overlaps(frame);
    for(let n=0;n<13;n++){
      await set('cinemaFilter',String(n));await until(()=>l.ev("document.querySelector('#stage').dataset.cinemaFilter==='"+n+"'"),'look '+n,8);
      await sleep(300);await take(frame+'-look-'+n);
    }
    await set('cinemaFilter','off');
    try{
      await until(()=>l.ev("!!document.querySelector('#bubbles .bub')"),'live speech bubble',24);await take(frame+'-bubble');
    }catch{meta[frame+'-bubble']='No bubble in the 24-second window'}
  }
  await framing(false);
  await until(async()=>(await(await fetch('http://127.0.0.1:18780/ctl/room-state')).json()).auditorium?.show?.phase==='seating','seating phase for Black Hole Matinee',40);
  await ctl('runEvent',{event:'black-hole',requestId:'a23-picture-'+arm+'-'+Date.now()});
  await until(()=>l.ev("[...document.querySelectorAll('.w')].some(e=>/scale\\(0\\.[1-9]/.test(e.style.transform))"),'scaled Black Hole walker',100);
  await take('black-hole');await sleep(700);await take('black-hole-next');
  await until(()=>l.ev("!window.cinemaEvents.status().event"),'end of the show',40);
  await ctl('fly');await until(()=>l.ev("window.DD_FLY_VIDEO?.currentTime>2&&!DD_FLY_VIDEO.paused"),'fly-through');
  await take('fly');await sleep(2700);await take('fly-next');
  await until(async()=>(await req('GetCurrentProgramScene')).currentProgramSceneName==='DinkDonk Cinema','native cut',90);
  const aud=await room('auditorium',m=>{if(m.method==='Runtime.exceptionThrown')errors.push(m.params.exceptionDetails.text)});
  try{
    const cue=(name,fields)=>cmd('auditorium',name,fields);
    async function takeAudience(label){
      meta[label]=await aud.ev("({camera:document.querySelector('#cam').style.transform,seated:document.querySelectorAll('.w.sit').length,walkers:document.querySelectorAll('.w').length})");
      const {imageData}=await req('GetSourceScreenshot',{sourceName:'DinkDonk Cinema',imageFormat:'png',imageWidth:1920,imageHeight:1080});
      fs.writeFileSync(path.join(out,label+'.png'),Buffer.from(imageData.split(',')[1],'base64'));
    }
    await cue('director',{on:false});await cue('phaseAuto',{on:false});
    await cue('phase',{value:'seating'});await cue('zoom',{value:2.6});await cue('wide');await sleep(6500);
    await takeAudience('auditorium-wide');
    await cue('phase',{value:'dim'});await cue('random');await sleep(2400);await takeAudience('auditorium-fade-down');
    await until(()=>aud.ev("Number(document.querySelector('#cam').style.transform.match(/scale\\(([^)]+)\\)/)?.[1])>=2.595"),'auditorium close',24);
    await takeAudience('auditorium-close');
    await cue('phase',{value:'seating'});await cue('wide');await sleep(2400);await takeAudience('auditorium-fade-up');
  }finally{aud.close()}
}finally{
  fs.writeFileSync(path.join(out,'observations.json'),JSON.stringify({meta,errors},null,2));
  for(const k of ['janitor','cinemaFilter','filterDirector','timedEvents'])await set(k,null);
  l.close();obs.close();
}
