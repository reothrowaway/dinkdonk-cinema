// Isolated Edge or portable OBS target. Never attach to a personal browser.
import assert from 'node:assert/strict';
import {readFileSync,writeFileSync} from 'node:fs';
import {execFileSync} from 'node:child_process';
import {setTimeout as sleep} from 'node:timers/promises';
export {sleep};
export const dir = 'roxy3d/qa-night/a21/';
export function checkGpuClaim(){
  const claims=readFileSync('../standby/WORKING-ON.md','utf8').split(/\r?\n/);
  assert(claims.some(s=>s.startsWith('Astra 21 |')),'Missing A21 reservation');
  assert(!claims.some(s=>!s.startsWith('Astra 21 |') && /headless/i.test(s)),'Another headless batch is reserved');
  assert(!/blender\.exe/i.test(execFileSync('nvidia-smi',{encoding:'utf8',windowsHide:true})),'Blender is using the GPU');
}
export const save = (name, data) => writeFileSync(dir+name, JSON.stringify(data,null,2));
export const base = port => {
  assert([18780,18783,18784,18785,18788].includes(port));
  return 'http://127.0.0.1:'+port;
};
export const url = (port, flags='') => base(port)+'/auditorium.html?everyone=1&walkcheck=1&relay=127.0.0.1%3A18781&bridge=0&flybridge=0&'+flags;
export async function cmd(port, cmd, fields={}) {
  const res = await fetch(base(port)+'/ctl/cmd',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({page:'auditorium',cmd,...fields})});
  assert(res.ok);
}
export async function until(f,label,seconds=65) {
  const end=Date.now()+seconds*1000;
  while(Date.now()<end){const v=await f();if(v)return v;await sleep(250);}
  throw Error('Timed out waiting for '+label);
}
export async function rpc(endpoint,onEvent=()=>{}) {
  const ws=new WebSocket(endpoint);
  await new Promise((ok,fail)=>{ws.onopen=ok;ws.onerror=fail});
  let serial=0;
  const pending=new Map();
  ws.onmessage=({data})=>{
    const m=JSON.parse(data);
    if(!m.id){onEvent(m);return;}
    const p=pending.get(m.id);
    if(p){pending.delete(m.id);clearTimeout(p.timer);m.error?p.fail(Error(m.error.message)):p.ok(m.result);}
  };
  const call=(method,params={})=>new Promise((ok,fail)=>{
    const id=++serial;
    const timer=setTimeout(()=>{pending.delete(id);fail(Error(method+' timeout'));},30000);
    pending.set(id,{ok,fail,timer});ws.send(JSON.stringify({id,method,params}));
  });
  return {call,close:()=>ws.close()};
}
export async function tab(fresh=false,onEvent=()=>{}) {
  checkGpuClaim();
  const endpoint='http://127.0.0.1:18786';
  const t=fresh?await(await fetch(endpoint+'/json/new?about:blank',{method:'PUT'})).json():
    (await(await fetch(endpoint+'/json/list')).json()).find(x=>x.type==='page' && x.url==='about:blank');
  assert(t,'Missing isolated tab');
  const errors=[];
  const client=await rpc(t.webSocketDebuggerUrl,m=>{
    if(m.method==='Runtime.exceptionThrown') errors.push(m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text);
    if(m.method==='Runtime.consoleAPICalled' && m.params.type==='error')errors.push(m.params.args.map(a=>a.value||a.description).join(' '));
    onEvent(m);
  });
  const {call}=client;
  await call('Runtime.enable');await call('Page.enable');
  await call('Emulation.setFocusEmulationEnabled',{enabled:true});
  await call('Emulation.setDeviceMetricsOverride',{width:2560,height:1440,deviceScaleFactor:1,mobile:false});
  const ev=async expression=>{
    const r=await call('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});
    assert(!r.exceptionDetails,r.exceptionDetails?.exception?.description || r.exceptionDetails?.text);return r.result.value;
  };
  return {...client,errors,ev,id:t.id,nav:async url=>{
    await call('Page.navigate',{url});
    await until(()=>ev('window.DD_WALK?.stats().checked>0'),'first chatter step');
  }};
}
