import assert from 'node:assert/strict';
import {writeFileSync} from 'node:fs';
import {rpc,until} from '../../tools/walker-audit-cdp.mjs';
const t=await until(async()=>{
  try{return (await(await fetch('http://127.0.0.1:18784/json/list')).json()).find(x=>x.type==='page' && /^https:\/\/(www\.)?destiny\.gg\/embed\/chat/.test(x.url))}
  catch{return false}
},'isolated Destiny.gg chat browser',35);
const c=await rpc(t.webSocketDebuggerUrl);
try{
  const result=await until(async()=>{
    const r=await c.call('Runtime.evaluate',{returnByValue:true,expression:`(()=>{
      const state=document.readyState, title=document.title;
      const chat=!!document.querySelector('[id*=chat i],[class*=chat i],iframe[src*=chat]');
      const challenge=/just a moment|verify you are human|access denied|privacy error/i.test(title+' '+document.body?.innerText?.slice(0,120));
      return {state,chat,challenge,site:location.hostname};
    })()`});
    const x=r.result.value;return x?.state==='complete'&&x.chat&&!x.challenge&&x;
  },'loaded DGG chat document',60);
  assert(result.chat);
  writeFileSync('roxy3d/qa-night/a23/chat-check.json',JSON.stringify(result));console.log('DGG chat document ready');
}finally{c.close()}
