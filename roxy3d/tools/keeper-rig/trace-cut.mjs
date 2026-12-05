import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import {rpc} from '../../tools/walker-audit-cdp.mjs';
import {dir,debug,sleep} from './session.mjs';

export async function traceCut(label,lobby,cut) {
  const endpoint=await (await fetch(debug+'/json/version')).json();
  let finish;
  const completion=new Promise(resolve=>{finish=resolve});
  const browser=await rpc(endpoint.webSocketDebuggerUrl,msg=>{
    if(msg.method==='Tracing.tracingComplete')finish(msg.params);
  });
  try {
    await browser.call('Tracing.start',{traceConfig:{recordMode:'recordAsMuchAsPossible',
      includedCategories:['devtools.timeline','disabled-by-default-devtools.timeline.frame','blink.user_timing','cc','viz','gpu']},
      transferMode:'ReturnAsStream',streamFormat:'json',streamCompression:'gzip'});
    const marker='keeper-return';
    const t0=await lobby.ev(`(()=>{window.cutTrace=[];window.cutTracing=true;requestAnimationFrame(function tick(){
      if(cutTracing){cutTrace.push(performance.now());requestAnimationFrame(tick)}});return performance.mark('${marker}').startTime})()`);
    const start=Date.now();
    await cut();
    await sleep(1450);
    const data=await lobby.ev('({times:cutTrace,walkers:document.querySelectorAll(".w").length,quiet:!!window.DD_QUIET})');
    await lobby.ev('cutTracing=false');
    await browser.call('Tracing.end');
    let timer;
    const {stream,dataLossOccurred}=await Promise.race([completion,new Promise((_,reject)=>{
      timer=setTimeout(()=>reject(Error('CEF trace did not end')),30000);
    })]).finally(()=>clearTimeout(timer));
    assert(stream&&!dataLossOccurred);
    const dest=path.join(dir,label+'.trace.json.gz');
    const fd=fs.openSync(dest,'wx');
    try {
      for(;;){
        const r=await browser.call('IO.read',{handle:stream,size:524288});
        fs.writeSync(fd,Buffer.from(r.data,r.base64Encoded?'base64':'utf8'));
        if(r.eof)break;
      }
    } finally {fs.closeSync(fd);await browser.call('IO.close',{handle:stream})}
    fs.writeFileSync(path.join(dir,label+'.trace-clock.json'),JSON.stringify({start,t0,marker,...data}));
  } finally {browser.close()}
}
