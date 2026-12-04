import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {rpc, sleep, until} from './walker-audit-cdp.mjs';
export {sleep,until};
export const dir='roxy3d/qa-night/a22';
export const pageBase='http://127.0.0.1:18780';
export const debug='http://127.0.0.1:18789';
export async function connectOBS() {
  const config=JSON.parse(readFileSync('../standby/roxy3d/qa-night/obs33-portable/config/obs-studio/plugin_config/obs-websocket/config.json'));
  const hash=s=>createHash('sha256').update(s).digest('base64');
  const ws=new WebSocket('ws://127.0.0.1:18787','obswebsocket.json');
  const pending=new Map();let sequence=0;
  await new Promise((ok,fail)=>{
    const timer=setTimeout(()=>fail(Error('OBS identification timeout')),10000);
    ws.onerror=()=>{clearTimeout(timer);fail(Error('QA websocket unavailable'))};
    ws.onmessage=({data})=>{
      const m=JSON.parse(data);
      if(m.op===0) {
        const a=m.d.authentication;
        const d={rpcVersion:1,eventSubscriptions:0};
        if(a)d.authentication=hash(hash(config.server_password+a.salt)+a.challenge);
        ws.send(JSON.stringify({op:1,d}));
      }
      if(m.op===2){clearTimeout(timer);ok()}
      if(m.op===7){
        const p=pending.get(m.d.requestId);if(!p)return;
        pending.delete(m.d.requestId);clearTimeout(p.timer);
        m.d.requestStatus.result?p.ok(m.d.responseData||{}):p.fail(Error(m.d.requestType+' '+m.d.requestStatus.comment));
      }
    };
  });
  const req=(requestType,requestData={})=>new Promise((ok,fail)=>{
    const requestId=String(++sequence);
    const timer=setTimeout(()=>{pending.delete(requestId);fail(Error('Timeout '+requestType))},10000);
    pending.set(requestId,{ok,fail,timer});
    ws.send(JSON.stringify({op:6,d:{requestType,requestId,requestData}}));
  });
  assert.equal((await req('GetSceneCollectionList')).currentSceneCollectionName,'A22');
  assert.equal((await req('GetProfileList')).currentProfileName,'A22');
  assert.equal((await req('GetStreamStatus')).outputActive,false);
  return {req,close:()=>ws.close()};
}
export async function room(roomName,events=()=>{}){
  const prefix=pageBase+'/'+roomName+'.html?';
  const t=await until(async()=>(await(await fetch(debug+'/json/list')).json()).find(x=>x.url.startsWith(prefix)),roomName+' in QA CEF',30);
  const client=await rpc(t.webSocketDebuggerUrl,events);
  const ev=async expression=>{
    const r=await client.call('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});
    if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description||r.exceptionDetails.text);
    return r.result.value;
  };
  await client.call('Runtime.enable');
  await client.call('Performance.enable',{timeDomain:'timeTicks'});
  return {...client,ev};
}
export async function cmd(page,cmd,fields={}){
  const r=await fetch(pageBase+'/ctl/cmd',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({page,cmd,...fields})});
  assert(r.ok,'Room control '+cmd);
}
