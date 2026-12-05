import assert from 'node:assert/strict';
import fs from 'node:fs';
import {execFileSync} from 'node:child_process';
import {connectOBS,dir,sleep,until} from './session.mjs';
let s=await connectOBS();
const roomNames=['DinkDonk Cinema','Film fullscreen'];
const visited=[];
const ready=()=>until(async()=>{
  try{
    const response=await fetch('http://127.0.0.1:18782/',{signal:AbortSignal.timeout(2000)});
    return (await response.text()).includes('OBS ready');
  }catch{return false}
},'ready QA bridge',35);
async function snapshot(stage){
  const {baseWidth}=await s.req('GetVideoSettings');
  const scenes={};
  for(const name of roomNames){
    const list=(await s.req('GetSceneItemList',{sceneName:name})).sceneItems.filter(i=>i.sourceName==='Browser');
    scenes[name]={keep:list.filter(i=>i.sceneItemEnabled&&i.sceneItemTransform.positionX===baseWidth+800&&i.sceneItemTransform.positionY===-16384).map(i=>i.sceneItemId),
      warm:list.filter(i=>i.sceneItemTransform.positionX===baseWidth+400&&i.sceneItemTransform.positionY===0).map(i=>i.sceneItemId)};
  }
  visited.push({stage,scenes});
  fs.writeFileSync(dir+'/lifecycle.json',JSON.stringify(visited,null,2));
  console.log('Lifecycle:',stage);
  return scenes;
}
async function switchCollection(name){
  try {await s.req('SetCurrentSceneCollection',{sceneCollectionName:name})} catch {}
  s.close();await sleep(2500);
  s=await until(async()=>{
    let c;
    try {c=await connectOBS('A24B');
      if((await c.req('GetSceneCollectionList')).currentSceneCollectionName===name)return c;
    }catch{}c?.close();return false;
  },name+' selected in portable OBS',50);
  await ready();
}
try{
  assert.equal((await s.req('GetSceneCollectionList')).currentSceneCollectionName,'A24B');
  await ready();
  await s.req('SetCurrentSceneTransition',{transitionName:'Cut'});
  await s.req('SetCurrentProgramScene',{sceneName:roomNames[0]});
  const before=await snapshot('initial');
  assert(roomNames.every(n=>before[n].keep.length===1));
  const warm=await fetch('http://127.0.0.1:18782/warm-lobby',{method:'POST',body:'{}'});
  assert(warm.ok);assert.equal((await snapshot('warm in progress'))[roomNames[0]].warm.length,1);
  // The replacement bridge survives PowerShell. No pipe from this synchronous call may be inherited.
  execFileSync('powershell',['-NoProfile','-ExecutionPolicy','Bypass','-File',dir+'/restart-bridge.ps1'],{windowsHide:true,stdio:'ignore',timeout:20000});
  await ready();const clean=await snapshot('bridge restarted');
  assert.deepEqual(clean,before);
  await switchCollection('A24A');const a=await snapshot('A reconnected');
  assert(roomNames.every(n=>a[n].keep.length===0));
  await switchCollection('A24B');const b=await snapshot('B reloaded');
  assert.deepEqual(b,before);
  console.log('Verified warm cleanup, exact keeper IDs on restart, reconnect, collection reload and opt-out');
} finally {
  s.close();
  fs.writeFileSync(dir+'/lifecycle.json',JSON.stringify(visited,null,2));
}
