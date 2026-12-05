import fs from 'node:fs';
import {connectOBS,room,dir,sleep,until} from './session.mjs';
const obs=await connectOBS();
const l=await room('lobby'),a=await room('auditorium');
const scene=sceneName=>obs.req('SetCurrentProgramScene',{sceneName});
async function reload(p) {
  const epoch=await p.ev('performance.timeOrigin');
  await p.call('Page.reload');
  await until(async()=>await p.ev('performance.timeOrigin').catch(()=>epoch)!==epoch,'fresh document');
}
async function capture(label) {
  const thread=async p=>(await p.call('Performance.getMetrics')).metrics.find(m=>m.name==='ThreadTime').value;
  const lab=await thread(l),aud=await thread(a);
  const start=Date.now();
  await a.ev('window.reloadFrames=[];window.reloadMeasure=true;requestAnimationFrame(function tick(){if(reloadMeasure){reloadFrames.push(performance.now());requestAnimationFrame(tick)}})');
  await sleep(10000);
  const frames=await a.ev('reloadMeasure=false;reloadFrames');
  const end=Date.now();
  return {label,start,end,quiet:await l.ev('!!window.DD_QUIET'),people:await l.ev("document.querySelectorAll('.w').length"),
    videos:await l.ev("['loop','rainfg'].map(id=>{const v=document.getElementById(id);return {id,time:v.currentTime,paused:v.paused,ready:v.readyState,attached:!!v.currentSrc}})"),
    fps:1000*frames.length/(end-start),worst:Math.max(...frames.slice(1).map((v,i)=>v-frames[i])),
    lobbyThreadMs:1000*((await thread(l))-lab),audThreadMs:1000*((await thread(a))-aud)};
}
try {
  await obs.req('SetCurrentSceneTransition',{transitionName:'Cut'});
  await scene('DinkDonk Lobby');await Promise.all([reload(l),reload(a)]);
  await until(()=>l.ev("document.querySelectorAll('.w').length>=8 && document.querySelector('#loop').currentTime>1").catch(()=>false),'live lobby');
  await scene('DinkDonk Cinema');await until(()=>l.ev('!!window.DD_QUIET'),'quiet lobby');
  const quiet=await capture('quiet before reload');
  await reload(l);
  // Reload behavior is itself under test, including whether the browser restarts video.
  // Wait for live population and resolved room art; record each video's actual state.
  await until(()=>l.ev("document.querySelectorAll('.w').length>=8 && document.querySelector('#bgimg').complete && document.querySelector('#bgimg').naturalWidth>0").catch(()=>false),'populated reloaded lobby',90);
  await sleep(6500);
  const awake=await capture('off-program reload');
  await scene('DinkDonk Lobby');await sleep(600);await scene('DinkDonk Cinema');
  await until(()=>l.ev('!!window.DD_QUIET'),'quiet restored');
  const restored=await capture('quiet after next scene');
  fs.writeFileSync(dir+'/reload-unlimited.json',JSON.stringify({quiet,awake,restored},null,2));
} finally {obs.close();a.close();l.close()}
