import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { setTimeout as sleep } from 'node:timers/promises';

export const out = 'roxy3d/qa-night/a19';
export const origin = 'http://127.0.0.1:18780';
export function guard() {
  const board = readFileSync('../standby/WORKING-ON.md','utf8').trim().split(/\r?\n/);
  assert(board.some(l=>l.startsWith('Astra A19 TIMING')));
  assert(!board.some(l=>!l.startsWith('Astra A19 ') && /headless/i.test(l)));
  assert(!/blender\.exe/i.test(execFileSync('nvidia-smi',{encoding:'utf8',windowsHide:true})));
  const pct = [...readFileSync(out+'/usage-watch.log','utf8').matchAll(/weekly used: ([\d.]+)%/g)].at(-1);
  assert(pct && +pct[1]<95, 'Weekly usage stop');
}
export async function until(fn, label, timeout=60000) {
  const end = Date.now()+timeout;
  do {const v=await fn(); if(v)return v; await sleep(200);} while(Date.now()<end);
  throw Error('Timed out waiting for '+label);
}
export async function socket(url, obs=false) {
  const ws = new WebSocket(url), pending = new Map(), listeners = new Set();
  let serial=0;
  await new Promise((resolve,reject)=>{
    const timer=setTimeout(()=>reject(Error('WebSocket timed out')),8000);
    const ready=()=>{clearTimeout(timer);resolve();};
    ws.onerror=()=>{clearTimeout(timer);reject(Error('WebSocket unavailable'));};
    ws.onopen=()=>{if(!obs)ready();};
    ws.onmessage=({data})=>{
      const m=JSON.parse(data);
      if(obs && m.op===0){
        assert(!m.d.authentication,'Expected the isolated portable socket');
        ws.send(JSON.stringify({op:1,d:{rpcVersion:1,eventSubscriptions:0}}));return;
      }
      if(obs && m.op===2){ready();return;}
      const id=obs?m.d?.requestId:m.id, req=pending.get(id);
      if(!req){for(const cb of listeners)cb(m);return;}
      clearTimeout(req.timer);pending.delete(id);
      if(m.error || (obs && !m.d.requestStatus.result))req.reject(Error(req.method+' '+(m.error?.message||m.d.requestStatus.comment)));
      else req.resolve((obs?m.d.responseData:m.result)??{});
    };
  });
  const call=(method,params={})=>new Promise((resolve,reject)=>{
    const id=obs?String(++serial):++serial;
    const timer=setTimeout(()=>{pending.delete(id);reject(Error(method+' timed out'));},12000);
    pending.set(id,{method,timer,resolve,reject});
    ws.send(JSON.stringify(obs?{op:6,d:{requestType:method,requestData:params,requestId:id}}:{id,method,params}));
  });
  call.on=cb=>listeners.add(cb);call.off=cb=>listeners.delete(cb);call.close=()=>ws.close();
  return call;
}
export const endpoint = (port,route)=>fetch('http://127.0.0.1:'+port+route,{signal:AbortSignal.timeout(3500)}).then(r=>r.json());
export async function page(port,part){
  const t=await until(async()=>(await endpoint(port,'/json')).find(t=>t.url.includes(part)),part);
  const c=await socket(t.webSocketDebuggerUrl);
  const ev=async expression=>{
    const v=await c('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});
    if(v.exceptionDetails)throw Error(v.exceptionDetails.exception?.description||v.exceptionDetails.text);
    return v.result.value;
  };
  return {c,ev};
}
export function url(room,arm=0) {
  return origin+'/'+(room==='lobby'?'lobby-qa':'auditorium')+'.html?everyone=1&relay=127.0.0.1:18781&bridge=0&flybridge=0&ctl=1&director=0&fit=cover&bake='+arm;
}
export async function cmd(room,cmd,fields={}){
  const r=await fetch(origin+'/ctl/cmd',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({page:room,cmd,...fields})});
  assert(r.ok);
}
export async function follow(p){
  const nick=await p.ev(`(()=>{
    const guests=DD_FLY.figures().filter(f=>!f.staff && f.alpha>.9 && !f.ride && f.nick).reverse();
    for (const status of ['ticket line','chatting','street','jukebox','lobby']){
      const guest=guests.find(f=>f.status===status);
      if(guest)return guest.nick;
    }
  })()`);
  assert(nick,'No eligible real guest for camera');
  await cmd('lobby','follow',{nick});
}
export const state = `(()=>{const cam=document.querySelector('#cam'), base=document.querySelector('#bgimg'), imgs=[...document.querySelectorAll('img.prop')], baked=imgs.filter(i=>i.currentSrc.includes('/out10tbake/'));return {w:innerWidth,h:innerHeight,k:cam?new DOMMatrix(getComputedStyle(cam).transform).a:0,walkers:document.querySelectorAll('.w').length,base:base?.naturalWidth,props:imgs.length,baked:baked.filter(i=>i.complete&&i.naturalWidth).length,items:document.body.classList.contains('lobby-items-ready'),seated:document.querySelectorAll('.w.sit').length,gl:!!document.querySelector('#stage.glroom'),hidden:document.hidden}})()`;
export async function trace(browser, categories, action) {
  const events=[];
  let finish;
  const done=new Promise(r=>finish=r);
  function listen(m){if(m.method==='Tracing.dataCollected')for(const e of m.params.value)events.push(e);if(m.method==='Tracing.tracingComplete')finish();}
  browser.on(listen);
  try {await browser('Tracing.start',{categories,transferMode:'ReportEvents'});await action();await browser('Tracing.end');await done;}
  finally {browser.off(listen);}
  return events;
}
