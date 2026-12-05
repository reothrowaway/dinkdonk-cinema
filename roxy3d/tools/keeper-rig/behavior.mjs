import assert from 'node:assert/strict';
import fs from 'node:fs';
import {connectOBS,room,cmd,dir,sleep,until} from './session.mjs';
import {pictureState} from './picture-state.mjs';

const s=await connectOBS(), req=s.req;
assert.equal((await req('GetSceneCollectionList')).currentSceneCollectionName,'A24B');
const scenes=['DinkDonk Cinema','Film fullscreen'],home='DinkDonk Lobby';
const select=sceneName=>req('SetCurrentProgramScene',{sceneName});
const counts=async()=>Promise.all(scenes.map(async sceneName=>{
  const {sceneItems}=await req('GetSceneItemList',{sceneName});
  return sceneItems.filter(i=>i.sourceName==='Browser'&&i.sceneItemEnabled&&i.sceneItemTransform.positionY===-16384).length;
}));
const waitCounts=n=>until(async()=>(await counts()).every(v=>v===n),'exactly '+n+' keepers in each scene',20);
let l=await room('lobby'),a=await room('auditorium');
const quiet=()=>l.ev('!!window.DD_QUIET');
const waitQuiet=on=>until(async()=>await quiet()===on,'quiet='+on,22);
const trace={};
const save=()=>fs.writeFileSync(dir+'/behavior.json',JSON.stringify(trace,null,2));
async function windowCost(label){
  const metrics=async p=>Object.fromEntries((await p.call('Performance.getMetrics')).metrics.map(v=>[v.name,v.value]));
  const t=Date.now(),before=await metrics(l),start=await metrics(a);
  await sleep(9000);
  const after=await metrics(l),end=await metrics(a);
  return {label,start:t,end:Date.now(),quiet:await quiet(),people:(await l.ev(pictureState)).walkers.length,
    lobbyThreadMs:1000*(after.ThreadTime-before.ThreadTime),audThreadMs:1000*(end.ThreadTime-start.ThreadTime)};
}
try {
  await waitCounts(1);
  trace.initial=await counts();
  // Reload the diagnostic pages to remove the timing visit's rAF observers.
  await Promise.all([l.call('Page.reload'),a.call('Page.reload')]);
  await sleep(3500);
  const url=(await req('GetInputSettings',{inputName:'Browser'})).inputSettings.url;
  const no=new URL(url);no.searchParams.delete('keep');
  await req('SetInputSettings',{inputName:'Browser',inputSettings:{url:no.href},overlay:true});
  await waitCounts(0);trace.optOut=await counts();
  await req('SetInputSettings',{inputName:'Browser',inputSettings:{url},overlay:true});
  await waitCounts(1);trace.optIn=await counts();save();
  l.close();l=await room('lobby');
  await until(()=>l.ev("document.querySelectorAll('.w').length>5 && document.querySelector('#loop').currentTime>0"),'live lobby after URL edits',90);
  await req('SetCurrentSceneTransition',{transitionName:'Cut'});
  await select(home);await sleep(250);await select(scenes[0]);await waitQuiet(true);
  trace.quietCost=await windowCost('keeper quiet');
  const epoch=await l.ev('performance.timeOrigin');
  await l.call('Page.reload',{ignoreCache:false});
  await until(async()=>await l.ev('performance.timeOrigin').catch(()=>epoch)!==epoch,'fresh lobby document');
  await until(()=>l.ev("document.querySelectorAll('.w').length>5 && document.querySelector('#loop').currentTime>0").catch(()=>false),'reloaded population and video',90);
  await sleep(3500);
  trace.reloadedCost=await windowCost('reloaded in auditorium');assert.equal(trace.reloadedCost.quiet,false);save();
  await select(home);await sleep(1000);await select(scenes[0]);await waitQuiet(true);
  const pip=await req('CreateSceneItem',{sceneName:scenes[0],sourceName:'Browser',sceneItemEnabled:false});
  const ref={sceneName:scenes[0],sceneItemId:pip.sceneItemId};
  try {
    await req('SetSceneItemTransform',{...ref,sceneItemTransform:{positionX:40,positionY:40,scaleX:.25,scaleY:.25}});
    await req('SetSceneItemEnabled',{...ref,sceneItemEnabled:true});
    await waitQuiet(false);
    trace.visibleReference={awake:!(await quiet()),keepers:await counts()};
  } finally {await req('RemoveSceneItem',ref)}
  await waitQuiet(true);
  const prev=await l.ev(pictureState);
  const testLook=prev.look==='2'?3:2;
  await cmd('lobby','setting',{key:'filterDirector',value:false});
  await cmd('lobby','setting',{key:'cinemaFilter',value:testLook});
  await sleep(1700);
  trace.look={before:prev.look,whileQuiet:(await l.ev(pictureState)).look,wanted:testLook};
  await req('SetCurrentSceneTransition',{transitionName:'Fade'});
  trace.usualTransition=await req('GetCurrentSceneTransition');
  await l.ev("window.wakeHistory=[];new MutationObserver(()=>wakeHistory.push({quiet:!!window.DD_QUIET,wall:Date.now()})).observe(document.documentElement,{attributes:true,attributeFilter:['class']})");
  const t=Date.now();await select(home);await waitQuiet(false);
  trace.wakeMs=Date.now()-t;await sleep(3600);
  trace.look.returned=(await l.ev(pictureState)).look;
  trace.wakeHistory=await l.ev('wakeHistory');assert.equal(trace.look.returned,String(testLook));assert.equal(trace.look.whileQuiet,prev.look);
  await cmd('lobby','setting',{key:'filterDirector',value:null});await cmd('lobby','setting',{key:'cinemaFilter',value:null});
  // Execute the QA panel's actual click handler, remapping its fixed live bridge
  // URL to this isolated bridge. The request adapter rejects every other URL.
  const panel=fs.readFileSync('control-qa.html','utf8');
  const begin=panel.indexOf("$('cutlobby').onclick = async () => {");
  const end=panel.indexOf('\n  };',begin);assert(begin>0&&end>begin);
  const body=panel.slice(panel.indexOf('{',begin)+1,end);
  const panelFetch=(url,options)=>{
    assert(/^http:\/\/127\.0\.0\.1:18790\/(?:warm-lobby|cut-to-lobby)$/.test(url));
    return fetch(url.replace(':18790/',':18782/'),options);
  };
  const click=Object.getPrototypeOf(async()=>{}).constructor('$','fetch',body);
  trace.panel=[];
  for(let i=0;i<3;i++){
    await select(scenes[i%2]);await waitQuiet(true);
    const buttons={cutlobby:{},cutwarm:{}};
    await click(id=>buttons[id],panelFetch);
    assert.equal(buttons.cutlobby.textContent,'done.');
    await waitQuiet(false);await sleep(1800);
    const program=(await req('GetCurrentProgramScene')).currentProgramSceneName;
    assert.equal(program,home);
    trace.panel.push({program,keepers:await counts()});
  }
  save();
} finally {l.close();a.close();s.close();save()}
