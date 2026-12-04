import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {gunzipSync} from 'node:zlib';
import {rpc} from './walker-audit-cdp.mjs';
import {connectOBS, debug, dir, room, sleep} from './obs33-session.mjs';

const label = process.argv[2];
assert(/^budget-\d\d-(default|1024)-(32|33)$/.test(label));
const obs = await connectOBS();
const lobby = await room('lobby');
const info = await (await fetch(debug + '/json/version')).json();
let complete;
const finished = new Promise(resolve => {complete = resolve});
const browser = await rpc(info.webSocketDebuggerUrl, event => {
  if(event.method === 'Tracing.tracingComplete')complete(event.params);
});
let timer;
try {
  await obs.req('SetCurrentProgramScene',{sceneName:'DinkDonk Lobby'});
  await sleep(2000);
  await browser.call('Tracing.start',{traceConfig:{includedCategories:['blink.user_timing','disabled-by-default-memory-infra']},
    transferMode:'ReturnAsStream',streamFormat:'json',streamCompression:'gzip'});
  await sleep(300);
  await lobby.ev("performance.mark('a22-lobby-limit')");
  const dump=await browser.call('Tracing.requestMemoryDump',{levelOfDetail:'detailed'});
  assert(dump.success);
  await browser.call('Tracing.end');
  const deadline=new Promise((_,reject)=>{timer=setTimeout(()=>reject(Error('Memory trace timed out')),60000)});
  const {stream,dataLossOccurred}=await Promise.race([finished,deadline]);
  assert(stream&&!dataLossOccurred);
  const chunks=[];
  try {
    for(;;){
      const {data,base64Encoded,eof}=await browser.call('IO.read',{handle:stream,size:524288});
      if(data)chunks.push(Buffer.from(data,base64Encoded?'base64':'utf8'));
      if(eof)break;
    }
  }finally{await browser.call('IO.close',{handle:stream})}
  const events=JSON.parse(gunzipSync(Buffer.concat(chunks))).traceEvents;
  const pid=events.find(e=>e.name==='a22-lobby-limit')?.pid;
  assert(pid);
  const values=[];
  for(const event of events.filter(e=>e.pid===pid)){
    const nodes=event.args?.dumps?.allocators||{};
    for(const [name,node] of Object.entries(nodes)){
      if(/^cc\/tile_manager_\d+$/.test(name))values.push(parseInt(node.attrs.hard_memory_limit.value,16)/2**20);
    }
  }
  assert(values.length&&values.every(Number.isFinite));
  fs.writeFileSync(path.join(dir,label+'.limit.json'),JSON.stringify({hardLimitMiB:values}));
  console.log(label,'observed Chromium tile hard limit in MiB',values);
}finally{
  clearTimeout(timer);
  browser.close();lobby.close();obs.close();
}
