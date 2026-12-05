// Exercise the bridge's real reconciliation function with controlled OBS batch failures.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
const code=fs.readFileSync('obs-bridge.js','utf8');
const begin=code.indexOf('const KEEP_SCENES ='),end=code.indexOf('// A bridge exit',begin);
assert(begin>0&&end>begin);
const sceneNames=['DinkDonk Cinema','Film fullscreen'];
const scenes=new Map(sceneNames.map(s=>[s,[]]));
let sequence=0,baseWidth=1920,on=true,fail=true;
const source={sourceUuid:'lobby-source',sourceName:'Browser',home:'DinkDonk Lobby'};
const userItem=()=>({...source,sceneItemId:++sequence,sceneItemEnabled:true,sceneItemTransform:{positionX:200,positionY:75}});
async function request(method,args={}){
  const rows=scenes.get(args.sceneUuid||args.sceneName);
  const item=rows?.find(r=>r.sceneItemId===args.sceneItemId);
  switch(method){
    case 'GetInputSettings':return {inputSettings:{url:'http://localhost/lobby-qa.html?keep='+Number(on)}};
    case 'GetVideoSettings':return {baseWidth};
    case 'GetSceneList':return {scenes:sceneNames.map(sceneName=>({sceneName,sceneUuid:sceneName}))};
    case 'GetSceneItemList':return {sceneItems:rows};
    case 'RemoveSceneItem':assert(item);rows.splice(rows.indexOf(item),1);return {};
    case 'SetSceneItemTransform':assert(item);Object.assign(item.sceneItemTransform,args.sceneItemTransform);return {};
    case 'SetSceneItemEnabled':assert(item);item.sceneItemEnabled=args.sceneItemEnabled;return {};
    default:throw Error(method);
  }
}
async function sendRequest(_,batch){
  const [create,transform,enable]=batch.requests;
  const item={...userItem(),sceneItemEnabled:false,sceneItemTransform:{positionX:0,positionY:0}};
  scenes.get(create.requestData.sceneUuid).push(item);
  const results=[{requestStatus:{result:true},responseData:{sceneItemId:item.sceneItemId}}];
  if(fail){fail=false;return [...results,{requestType:'SetSceneItemTransform',requestStatus:{result:false,comment:'QA injected failure'}}]}
  for(const req of [transform,enable]){
    await request(req.requestType,{...req.requestData,sceneItemId:item.sceneItemId});
    results.push({requestStatus:{result:true}});
  }
  return results;
}
const ctx=vm.createContext({process:{env:{}},SCENE:sceneNames[0],FILM_SCENE:sceneNames[1],LOBBY_SCENE:source.home,
  roomBrowser:async()=>source,request,sendRequest,URL,log:()=>{}});
vm.runInContext(code.slice(begin,end),ctx);
const run=()=>vm.runInContext('keepLobby()',ctx);
await assert.rejects(run,/QA injected failure/);
assert.deepEqual([...scenes.values()].map(s=>s.length),[0,1]);
await run();await run();assert.deepEqual([...scenes.values()].map(s=>s.length),[1,1]);
const ids=[...scenes.values()].map(s=>s[0].sceneItemId);
baseWidth=3840;await run();
assert.deepEqual([...scenes.values()].map(s=>s[0].sceneItemId),ids);
assert([...scenes.values()].every(s=>s[0].sceneItemTransform.positionX===4640));
const pip=userItem();scenes.get(sceneNames[0]).push(pip);
await run();assert.deepEqual([...vm.runInContext('quietRooms',ctx)],[sceneNames[1]]);
on=false;await run();
assert.deepEqual([...scenes.values()].map(s=>s.length),[1,0]);
assert.equal(scenes.get(sceneNames[0])[0],pip);
console.log('PASS rollback, remaining-scene recovery, repeated setup, resize, visible reference and opt-out');

const page = fs.readFileSync('lobby-qa.html','utf8');
const gate = page.indexOf('  if (KEEP) {\n    let quietTimer');
const boundary = page.indexOf('  // fallback for throttled/background tabs',gate);
assert(gate > 0 && boundary > gate);
let stream, changed, timer, isQuiet = false;
const pageContext = {KEEP:true, QUIET_DELAY:3000, QUIET_SCENES:new Set(sceneNames),
  q:new URLSearchParams('flybridge=127.0.0.1:18782'),
  goQuiet:value=>{isQuiet=value},
  clearTimeout:()=>{timer=null},
  setTimeout:(f,ms)=>{assert.equal(ms,3000);timer=f;return 1},
  addEventListener:(name,f)=>{assert.equal(name,'obsSceneChanged');changed=f},
  EventSource:class {constructor(){stream=this}}
};
vm.runInNewContext(page.slice(gate,boundary),pageContext);
const signal = value=>stream.onmessage({data:JSON.stringify(value)});
signal({rooms:sceneNames});
changed({detail:{name:sceneNames[0]}});
signal({wake:true}); // separately delivered native wake overtakes the browser scene event
assert.equal(timer,null);
signal({program:sceneNames[0]});
timer();assert(isQuiet);
signal({wake:true});assert(!isQuiet);
signal({program:source.home});assert.equal(timer,null);
stream.onerror();assert(!isQuiet);
console.log('PASS late bridge wake, settled program, lobby return and disconnected stream');
