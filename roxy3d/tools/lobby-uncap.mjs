// Lobby leg of Claude's stutuncap.mjs. Uses the shared isolated Edge/CDP lifecycle.
// node roxy3d/tools/lobby-glab.mjs cache/a12/uncap-dom --uncapped
// node roxy3d/tools/lobby-glab.mjs cache/a12/uncap-gl --uncapped --gl
import {setTimeout as sleep} from 'node:timers/promises';
import {pairRoom} from './lobby-paired-room.mjs';
import {createHash} from 'node:crypto';

export async function runUncapped({ev,send,url,gl}) {
  const cmd=async command=>{
    const r=await fetch('http://127.0.0.1:18781/ctl/cmd',{method:'POST',
      headers:{'content-type':'application/json'},body:JSON.stringify({...command,page:'lobby'})});
    if (!r.ok) throw Error('Lobby control '+r.status);
  };
  await send('Emulation.setDeviceMetricsOverride',{width:2560,height:1440,deviceScaleFactor:1,mobile:false});
  const finishPair=await pairRoom(send,ev);
  await cmd({cmd:'wide'}); await cmd({cmd:'director',on:false});
  await send('Page.navigate',{url:url+'&director=0&ctl=1&uncap=1&glroom='+Number(gl)});
  if (process.argv.includes('--align-room')) {
    // Both visits receive the identical real stream, with the same warm-up
    // measured from subscription so that load-time differences do not shift it.
    await ev(`new Promise((resolve,reject)=>{
      const start=performance.now();
      function wait(){
        if (window.pairedRoom?.connected) setTimeout(resolve,Math.max(0,pairedRoom.connected+40000-performance.now()));
        else if (performance.now()-start>30000) reject(Error('Room subscription timed out'));
        else setTimeout(wait,50);
      }
      wait();
    })`);
  } else await sleep(40000);
  const digest=names=>createHash('sha256').update(JSON.stringify(names)).digest('hex').slice(0,12);
  const rosterExpr='DD_FLY.figures().filter(w=>!w.staff).map(w=>w.nick).sort()';
  const expected=process.argv.find(arg=>arg.startsWith('--match-roster='))?.split('=')[1];
  const waitStart=performance.now();
  if (expected) {
    while (digest(await ev(rosterExpr))!==expected && performance.now()-waitStart<3000) await sleep(100);
  }
  const census=await ev(`({walkers:document.querySelectorAll('.w:not(.staff)').length,
    gl:document.querySelector('#stage').classList.contains('gl-lobby'),
    plate:document.querySelector('#bgimg').naturalWidth})`);
  if (!census.walkers || census.gl!==gl || census.plate!==3840) throw Error('Unexpected room '+JSON.stringify(census));
  if (process.argv.includes('--align-room')) {
    const roster=await ev(rosterExpr);
    census.rosterCount=roster.length; census.rosterHash=digest(roster);
    if (expected) {census.matchWaitMs=Math.round(performance.now()-waitStart); census.rosterMatched=census.rosterHash===expected;}
  }
  await ev(`(()=>{window.__a12Frames=[]; const cam=document.querySelector('#cam');
    function record(t){const z=Number(/scale\\(([^)]+)\\)/.exec(cam.style.transform)?.[1]) || 1;
      __a12Frames.push([t,z]); requestAnimationFrame(record);}
    requestAnimationFrame(record); return true;})()`);
  const steps=[['settled wide',[],20]];
  // Follow an eligible walker on this screen. A server-side random pick can
  // already be entering or leaving when the screen receives its name.
  for(let i=1;i<=3;i++) steps.push(['zoom follow '+i,[{cmd:'zoom',value:2.6},{cmd:'follow'}],5],
    ['back to wide '+i,[{cmd:'wide'}],4]);
  steps.push(['settled wide again',[],10]);
  const rows=[];
  for(const [name,commands,duration] of steps) {
    let subject;
    if (name.startsWith('zoom') && process.argv.includes('--align-room')) {
      const eligible=await ev("DD_FLY.figures().filter(w=>!w.staff && w.alpha>.99 && !w.ride && w.status!=='going in').map(w=>w.nick).sort()");
      if (!eligible.length) throw Error('No eligible real follow target');
      subject=eligible[Number(name.at(-1))-1]||eligible[0];
    }
    const start=await ev('performance.now()');
    for(const command of commands) await cmd(subject && command.cmd==='follow' ? {...command,nick:subject} : command);
    await sleep(duration*1000);
    const frames=await ev(`__a12Frames.splice(0).filter(f=>f[0]>=${start})`);
    const gaps=frames.slice(1).map(([t],i)=>t-frames[i][0]).sort((a,b)=>a-b);
    if (!gaps.length) throw Error('No frames in '+name);
    const zoom=frames.map(f=>f[1]);
    const row={name,n:frames.length,fps:1000*gaps.length/(frames.at(-1)[0]-frames[0][0]),
      p95:gaps[Math.floor(.95*gaps.length)],worst:gaps.at(-1),minZoom:Math.min(...zoom),maxZoom:Math.max(...zoom)};
    if (subject) row.subject=createHash('sha256').update(subject).digest('hex').slice(0,12);
    if (name.startsWith('zoom') && row.maxZoom<2) throw Error('Camera did not reach close framing in '+name);
    rows.push(row); console.log(row);
  }
  return {census,rows,pairedRoom:finishPair && await finishPair()};
}
