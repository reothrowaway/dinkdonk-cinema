// Same-page crossover. All unchanged elements, including the crowd and camera, stay in position.
import assert from 'node:assert/strict';
import {writeFileSync,readFileSync} from 'node:fs';
import {setTimeout as sleep} from 'node:timers/promises';
import {out,guard,page,socket,state,cmd,until,url,follow} from './lobby-bake-rig.mjs';

guard();
const obs=await socket('ws://127.0.0.1:18786',true);
assert.equal((await obs('GetSceneCollectionList')).currentSceneCollectionName,'A19');
const pairs=JSON.parse(readFileSync('roxy3d/out10tbake/manifest.json')).pairs;
await obs('SetCurrentProgramScene',{sceneName:'QA'});
let closeSignature;
async function setup(arm,label){
  const u=url('lobby',arm)+'&picture='+label+(label==='jukebox'?'&dancetest=1':'');
  await obs('SetInputSettings',{inputName:'page',inputSettings:{url:u}});
  const p=await page(18783,u);
  await p.c('Page.enable');
  // Virtual time alone leaves compositor rAF and live canvases running on this CEF build.
  // Install gates before any page script schedules its first callback.
  await p.c('Page.addScriptToEvaluateOnNewDocument',{source:`
    for (const name of ['requestAnimationFrame','setTimeout','setInterval']){
      const original=window[name].bind(window);
      window[name]=(cb,...args)=>typeof cb!=='function'?original(cb,...args):
        original(function(...values){if(!window.a19Frozen)return cb.apply(this,values);},...args);
    }
    for (const Base of [window.WebSocket,window.EventSource]) {
      const cls=class extends Base {
        constructor(...args){super(...args);
          for(const kind of ['message','ctl','room','snapshot','settings','room-state'])
            this.addEventListener(kind,e=>{if(window.a19Frozen)e.stopImmediatePropagation()});
        }
      };
      if(Base===window.WebSocket)window.WebSocket=cls;else window.EventSource=cls;
    }
  `});
  await p.c('Page.reload',{ignoreCache:false});
  await until(()=>p.ev("typeof DD_FLY==='object' && requestAnimationFrame.toString().includes('a19Frozen')").catch(()=>false),'instrumented page');
  await until(async()=>{const s=await p.ev(state);return s.items&&s.base===3840&&s.walkers>15&&s.baked===33*arm;},'populated full-density picture');
  return p;
}
const signature=`im=>[im.currentSrc.split('/').pop(),im.style.left,im.style.top,im.style.width,im.style.height,im.style.zIndex]`;
try{
  const candidate=await setup(1,'actual');
  closeSignature=await candidate.ev(`[...document.querySelectorAll('img.prop')].filter(i=>i.currentSrc.includes('/out10tbake/')).map(${signature}).sort()`);
  candidate.c.close();
  const labels=process.argv.length>2?process.argv.slice(2):['wide','follow','wide-loop','jukebox'];
  for(const [index,label] of labels.entries()){
    assert(['wide','follow','wide-loop','jukebox'].includes(label));
    const p=await setup(0,label);
    try{
      await cmd('lobby','director',{on:false});await cmd('lobby','zoom',{value:2.6});await cmd('lobby','wide');
      await until(async()=>(await p.ev(state)).k<1.005,'wide baseline');
      if(label==='follow'){
        for(let attempt=0;attempt<5;attempt++){
          await follow(p);await sleep(6000);if((await p.ev(state)).k>2.58)break;
        }
        assert((await p.ev(state)).k>2.58,'Could not keep a real guest in follow');
      }
      await sleep(350+index*475);
      // Decode off-DOM. The replacement uses the QA branch's exact URL, CSS, depth and insertion slot.
      const sig=await p.ev(`(async()=>{
        const all=[...document.querySelectorAll('#world>img.prop')],book=${JSON.stringify(pairs)},entries=[];
        const local=(im)=>im.currentSrc.split('/out10t/')[1]?.replace('@2x.png','.png');
        for(const [base,first] of Object.entries(book)){
          const a=all.find(i=>local(i)===base),b=all.find(i=>local(i)===first);
          if(!a||!b||a.nextElementSibling!==b||a.style.zIndex!==b.style.zIndex)throw Error('Nonadjacent pair '+base);
          const baked=a.cloneNode(false);baked.src=a.currentSrc.replace('/out10t/','/out10tbake/');await baked.decode();
          entries.push({a,b,baked});
        }
        window.a19pairs=entries;
        return entries.map(x=>(${signature})(x.baked)).sort();
      })()`);
      assert.deepEqual(sig,closeSignature);
      if(label==='jukebox'){
        await until(()=>p.ev(`[...document.querySelectorAll('img.prop')].some(i=>i.src.includes('jukebox_tube_')&&i._add?.style.opacity==='0.4')`),'active jukebox beat',120000);
      }
      await p.ev(`window.a19Frozen=true;document.querySelectorAll('video').forEach(v=>v.pause());document.getAnimations().forEach(a=>a.pause());true`);
      await p.c('Animation.enable');await p.c('Animation.setPlaybackRate',{playbackRate:0});
      const info=await p.ev(`({state:(${state}),regions:a19pairs.map(({a,b})=>({file:a.currentSrc.split('/').pop(),z:a.style.zIndex,whole:a.getBoundingClientRect().toJSON(),slice:b.getBoundingClientRect().toJSON()})),video:[...document.querySelectorAll('video')].map(v=>[v.id,v.currentTime]),phases:[...document.querySelectorAll('.proploop')].map(n=>n.firstChild?.style.transform||n.style.backgroundPosition),lights:[...document.querySelectorAll('img.prop')].filter(i=>/tube_|tv_glow/.test(i.src)).map(i=>[i.src.split('/').pop(),i.style.opacity,i._add?.style.opacity])})`);
      let tree=[];
      p.c.on(m=>{if(m.method==='LayerTree.layerTreeDidChange'&&m.params.layers)tree=m.params.layers;});
      await p.c('LayerTree.enable');info.trees={};
      const shot=async tag=>{
        await sleep(100);
        const {data}=await p.c('Page.captureScreenshot',{format:'png',fromSurface:true});
        writeFileSync(out+'/'+label+'-'+tag+'.png',Buffer.from(data,'base64'));
        info.trees[tag]=[tree.length,tree.filter(l=>l.drawsContent).length];
      };
      const swap=useBake=>p.ev(useBake
        ? `for(const {a,b,baked} of a19pairs){a.before(baked);a.remove();b.remove()} document.body.offsetWidth`
        : `for(const {a,b,baked} of a19pairs){baked.before(a,b);baked.remove()} document.body.offsetWidth`);
      await shot('A0');await shot('A1');
      await swap(true);
      await shot('B0');await shot('B1');
      await swap(false);
      await shot('A2');
      // Separate sampling of the affected images from independently animated emotes or video.
      await p.ev(`for (const {a,b,baked} of a19pairs)for(const e of [a,b,baked])e.classList.add('a19-proof');
        const only=document.createElement('style');only.textContent=
          'body *{visibility:hidden!important}body .a19-proof{visibility:visible!important}';
        document.head.append(only);document.body.offsetWidth`);
      await shot('only-A');await swap(true);await shot('only-B');await swap(false);await shot('only-A2');
      writeFileSync(out+'/picture-'+label+'.json',JSON.stringify(info));
      console.log(label,info.state.k,info.regions.length);
    } finally {p.c.close();}
  }
} finally {obs.close();}
