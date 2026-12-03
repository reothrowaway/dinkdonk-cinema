// Capture the original page's actual paint order, dimensions and compositor/raster evidence.
import assert from 'node:assert/strict';
import {writeFileSync} from 'node:fs';
import {gzipSync} from 'node:zlib';
import {setTimeout as sleep} from 'node:timers/promises';
import {out,guard,page,socket,endpoint,trace,state,cmd,until,url,follow} from './lobby-bake-rig.mjs';

guard();
const arm=Number(process.argv[2]||0);
assert(arm===0||arm===1);
const obs=await socket('ws://127.0.0.1:18786',true);
assert.equal((await obs('GetSceneCollectionList')).currentSceneCollectionName,'A19');
await obs('SetInputSettings',{inputName:'page',inputSettings:{url:url('lobby',arm)+'&inventory=1',fps_custom:false,fps:60}});
await obs('SetCurrentProgramScene',{sceneName:'QA'});
const p=await page(18783,url('lobby',arm)+'&inventory=1');
const browser=await socket((await endpoint(18783,'/json/version')).webSocketDebuggerUrl);
let layers=[];
p.c.on(m=>{if(m.method==='LayerTree.layerTreeDidChange'&&m.params.layers)layers=m.params.layers;});
const styles=['display','visibility','opacity','z-index','mix-blend-mode','background-image','background-size','clip-path','filter','animation-name','transform','width','height'];
try{
  await p.c('DOM.enable');await p.c('LayerTree.enable');
  await until(async()=>{const s=await p.ev(state);return s.items&&s.walkers>15&&s.base===3840&&s.baked===33*arm;},'populated lobby');
  await sleep(5000);
  await cmd('lobby','director',{on:false});await cmd('lobby','zoom',{value:2.6});await cmd('lobby','wide');
  for(const moment of ['wide','follow']){
    if(moment==='follow'){
      await follow(p);
    }
    await until(async()=>{const s=await p.ev(state);return moment==='wide'?s.k<1.005:s.k>2.58;},moment);
    const s=await p.ev(state);
    const scene=await p.c('DOMSnapshot.captureSnapshot',{computedStyles:styles,includePaintOrder:true,includeDOMRects:true});
    const {strings,documents}=scene, {nodes,layout}=documents[0];
    const dict=new Map();
    for(let i=0;i<nodes.nodeName.length;i++){
      const a=nodes.attributes[i]||[],attrs={};
      for(let j=0;j<a.length;j+=2)attrs[strings[a[j]]]=strings[a[j+1]];
      const name=strings[nodes.nodeName[i]];
      dict.set(nodes.backendNodeId[i],{name,id:attrs.id||'',cls:attrs.class||'',src:attrs.src||attrs['data-src']||'',item:attrs['data-item']||'',width:attrs.width,height:attrs.height,parent:nodes.backendNodeId[nodes.parentIndex[i]]});
    }
    const rows=layout.nodeIndex.map((n,i)=>{
      const bid=nodes.backendNodeId[n],node=dict.get(bid);
      return {bid,...node,order:layout.paintOrders[i],bounds:layout.bounds[i],css:Object.fromEntries(styles.map((name,j)=>[name,strings[layout.styles[i][j]]]))};
    }).sort((a,b)=>a.order-b.order);
    const tree=layers.slice();
    const descriptions=await Promise.all(tree.map(async l=>{
      const reason=await p.c('LayerTree.compositingReasons',{layerId:l.layerId}).catch(()=>({}));
      return {...l,node:dict.get(l.backendNodeId),reasons:reason.compositingReasonIds||[]};
    }));
    const prefix=out+'/inventory-'+arm+'-'+moment;
    writeFileSync(prefix+'.json.gz',gzipSync(JSON.stringify({s,rows,layers:descriptions})));
    const blended=rows.filter(r=>r.css['mix-blend-mode']&&r.css['mix-blend-mode']!=='normal'&&r.css.visibility!=='hidden'&&r.name!=='#text');
    const events=await trace(browser,'toplevel,viz,gpu,blink.user_timing,devtools.timeline,disabled-by-default-devtools.timeline',async()=>{
      await p.ev("performance.mark('a19-start')");await sleep(1500);await p.ev("performance.mark('a19-end')");await sleep(150);
    });
    writeFileSync(prefix+'-trace.json.gz',gzipSync(JSON.stringify(events)));
    const mark=name=>events.find(e=>e.name===name);
    const start=mark('a19-start'),end=mark('a19-end');
    const included=events.filter(e=>e.ph==='X'&&e.ts>=start.ts&&e.ts+e.dur<=end.ts);
    const sums={},raster={},paint={};
    const names=Object.fromEntries(events.filter(e=>e.name==='thread_name').map(e=>[e.pid+'/'+e.tid,e.args.name]));
    for(const e of included){
      const key=names[e.pid+'/'+e.tid]+' / '+e.name;
      sums[key]=(sums[key]||0)+(e.tdur??e.dur)/1000;
      if(e.name==='RasterTask'&&e.pid===start.pid){
        const id=e.args?.tileData?.layerId??e.args?.tileData?.tileId?.id_ref??'unmapped';
        raster[id]=(raster[id]||0)+(e.tdur??e.dur)/1000;
      }
      if(e.name==='Paint'&&e.pid===start.pid){
        const id=e.args?.data?.nodeId??'unmapped';
        paint[id]=(paint[id]||0)+(e.tdur??e.dur)/1000;
      }
    }
    const rank=o=>Object.entries(o).sort((a,b)=>b[1]-a[1]);
    const summary={s,layers:tree.length,drawing:tree.filter(l=>l.drawsContent).length,blendBoxes:blended.length,byBlend:blended.reduce((o,r)=>(o[r.css['mix-blend-mode']]=(o[r.css['mix-blend-mode']]||0)+1,o),{}),layoutBoxes:rows.length,seconds:(end.ts-start.ts)/1e6,events:rank(sums).slice(0,200),raster:rank(raster),paint:rank(paint)};
    writeFileSync(prefix+'-summary.json',JSON.stringify(summary,null,2));console.log(moment,s.k,tree.length,blended.length);
  }
} finally {p.c.close();browser.close();obs.close();}
