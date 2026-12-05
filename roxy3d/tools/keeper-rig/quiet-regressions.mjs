import assert from 'node:assert/strict';
import fs from 'node:fs';
import {connectOBS, dir, room, sleep, until} from './session.mjs';

const obs = await connectOBS();
const lobby = await room('lobby');
const result = {};
try {
  const home = 'DinkDonk Lobby', cinema = 'DinkDonk Cinema';
  const select = sceneName => obs.req('SetCurrentProgramScene', {sceneName});
  await obs.req('SetCurrentSceneTransition', {transitionName:'Cut'});
  await select(home);
  // Delay delivery of the actual bridge messages in this disposable page so both
  // possible orderings between native browser events and SSE can be tested.
  await lobby.call('Page.enable');
  await lobby.call('Page.addScriptToEvaluateOnNewDocument', {source:`
    window.a24Order = [];
    addEventListener('obsSceneChanged', e => a24Order.push({kind:'cef',scene:e.detail?.name,t:performance.now()}));
    const NativeSource = window.EventSource;
    window.EventSource = class extends NativeSource {
      set onmessage(handler) {
        if (!this.url.endsWith('/lobby-keeper')) { super.onmessage = handler; return; }
        super.onmessage = e => setTimeout(() => {
          const m=JSON.parse(e.data);
          a24Order.push({kind:m.wake?'wake':m.program?'settled':'rooms',scene:m.program,t:performance.now()});
          handler.call(this,e);
        },350);
      }
    };`});
  await lobby.call('Page.reload',{ignoreCache:true});
  await until(() => lobby.ev('Array.isArray(window.a24Order)').catch(()=>false),'regression observation installed in the new CEF document',12);
  await until(() => lobby.ev("['loop','rainfg'].every(id => document.getElementById(id).currentTime>0) && a24Order.some(x=>x.kind==='rooms')").catch(()=>false),'active videos and keeper subscription',90);
  await lobby.ev('a24Order.length=0');
  await select(cinema);
  await until(() => lobby.ev('window.DD_QUIET===true'),'quiet after late native wake',18);
  result.order = await lobby.ev('a24Order');
  const index = kind => result.order.findIndex(x=>x.kind===kind);
  assert(index('cef')>=0 && index('cef')<index('wake') && index('wake')<index('settled'));
  result.before = await lobby.ev("['loop','rainfg'].map(id=>{const v=document.getElementById(id);return {id,paused:v.paused,autoplay:v.autoplay}})");
  assert(result.before.every(v=>v.paused && !v.autoplay));
  await lobby.ev("['loop','rainfg'].forEach(id=>{const v=document.getElementById(id);v.src=v.currentSrc})");
  await sleep(2200);
  result.afterSourceChange = await lobby.ev("['loop','rainfg'].map(id=>{const v=document.getElementById(id);return {id,time:v.currentTime,paused:v.paused}})");
  assert(result.afterSourceChange.every(v=>v.paused && v.time===0));
  await select(home);
  await until(() => lobby.ev("!window.DD_QUIET && ['loop','rainfg'].every(id=>document.getElementById(id).currentTime>.25)"),'both reloaded videos moving on return',20);
  result.resumed = true;
} finally {
  fs.writeFileSync(dir+'/quiet-regressions.json', JSON.stringify(result,null,2));
  obs.close();
  lobby.close();
}
