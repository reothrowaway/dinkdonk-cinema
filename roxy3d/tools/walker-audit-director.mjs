import {rpc,save,sleep} from './walker-audit-cdp.mjs';
const t=(await(await fetch('http://127.0.0.1:18786/json/list')).json()).find(x=>x.url.includes(':18780/auditorium.html'));
if(!t)throw Error('Missing isolated soak target');
const cl=await rpc(t.webSocketDebuggerUrl);
try {
  const rows=[],start=performance.now();
  await cl.call('Emulation.setFocusEmulationEnabled',{enabled:true});
  const ev=async expression=>(await cl.call('Runtime.evaluate',{expression,returnByValue:true})).result.value;
  await ev("window.a21Follows=[];Cinema.onRoom(e=>{if(e.t==='follow')a21Follows.push({t:Date.now(),key:e.nick});})");
  while(performance.now()-start<610000){
    rows.push({s:(performance.now()-start)/1000,cam:await ev('DD_AUD.jan().cam'),checks:await ev('DD_WALK.stats().checked')});
    if(rows.length%10===1)save('director.json',{rows,follows:await ev('a21Follows'),stats:await ev('DD_WALK.stats()')});
    await sleep(500);
  }
  save('director.json',{rows,follows:await ev('a21Follows'),stats:await ev('DD_WALK.stats()')});
}finally{cl.close();}
