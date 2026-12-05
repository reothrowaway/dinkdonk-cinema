import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {connectOBS,room,cmd,dir,sleep,until} from './session.mjs';
const arm=process.argv[2];assert(['A','B'].includes(arm));
const out=path.join(dir,'details-'+arm);fs.mkdirSync(out,{recursive:false});
const obs=await connectOBS(),l=await room('lobby');
const ctl=(name,fields)=>cmd('lobby',name,fields);
const target={
  janitor:"[...document.querySelectorAll('.w img.em')].find(im=>/cpmop/i.test(im.currentSrc))",
  umbrella:"[...document.querySelectorAll('.w.out .umbs,.w.out .umb')].find(e=>e.getBoundingClientRect().width>12)",
  staff:"document.querySelector('.w.staff .em')",
  event:"[...document.querySelectorAll('.w')].filter(e=>/scale\\(0\\.[2-8]/.test(e.style.transform)).map(e=>e.querySelector('.em')).find(Boolean)",
};
const observed={};
async function take(label,expression,zoom){
  const pose=await l.ev(`(()=>{
    document.getElementById('a23-camera-picture')?.remove();
    const e=${expression};if(!e)return null;
    window.a23DetailTarget=e;
    const c=document.querySelector('#cam'), camera=c.getBoundingClientRect(),r=e.getBoundingClientRect(),s=camera.width/1920;
    const x=(r.left+r.width/2-camera.left)/s,y=(r.top+r.height/2-camera.top)/s;
    const tag=document.createElement('style');tag.id='a23-camera-picture';
    const z=${zoom};const tx=z===1?0:960-x*z,ty=z===1?0:540-y*z;
    tag.textContent='#cam{transform:translate('+tx+'px,'+ty+'px) scale('+z+') !important}';
    document.head.append(tag);
    return {sceneScale:new DOMMatrixReadOnly(getComputedStyle(c).transform).a,walker:e.closest('.w').style.transform,
      event:window.cinemaEvents.status().event,walkers:document.querySelectorAll('.w').length};
  })()`);
  assert(pose&&Math.abs(pose.sceneScale-zoom)<.001,label);
  await sleep(600);
  const picture={sourceName:'DinkDonk Lobby',imageFormat:'png',imageWidth:1920,imageHeight:1080};
  await obs.req('GetSourceScreenshot',picture);
  await sleep(350);
  pose.targetBox=await l.ev("(()=>{const r=a23DetailTarget.getBoundingClientRect();return [r.x*.75,r.y*.75,r.width*.75,r.height*.75]})()");
  const {imageData}=await obs.req('GetSourceScreenshot',picture);
  fs.writeFileSync(path.join(out,label+'.png'),Buffer.from(imageData.split(',')[1],'base64'));observed[label]=pose;
  await l.ev("document.getElementById('a23-camera-picture')?.remove();true");
}
try{
  assert.equal((await obs.req('GetSceneCollectionList')).currentSceneCollectionName,'A23'+arm);
  await obs.req('SetCurrentProgramScene',{sceneName:'DinkDonk Lobby'});
  await cmd('auditorium','phaseAuto',{on:false});await cmd('auditorium','phase',{value:'seating'});
  await ctl('director',{on:false});await ctl('wide');
  for(const [key,value] of Object.entries({filterDirector:false,cinemaFilter:'off',timedEvents:false,janitor:'always'}))await ctl('setting',{key,value});
  for(const kind of ['janitor','staff','umbrella']){
    await until(()=>l.ev('!!('+target[kind]+')'),'real '+kind,70);
    await take(kind+'-close',target[kind],2.6);
  }
  await ctl('runEvent',{event:'black-hole',requestId:'a23-detail-'+arm+'-'+Date.now()});
  for(const [frame,zoom] of [['wide',1],['close',2.6]]){
    await until(()=>l.ev('!!('+target.event+')'),'scaled event participant',90);
    await take('event-'+frame,target.event,zoom);
  }
  fs.writeFileSync(path.join(out,'observations.json'),JSON.stringify(observed,null,2));
}finally{
  await l.ev("document.getElementById('a23-camera-picture')?.remove();true");
  for(const key of ['filterDirector','cinemaFilter','timedEvents','janitor'])await ctl('setting',{key,value:null});
  l.close();obs.close();
}
