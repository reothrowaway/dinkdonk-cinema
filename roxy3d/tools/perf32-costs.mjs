import fs from 'node:fs';
import {dir} from './perf32-session.mjs';
console.log('| Edge window | Script | Style | Layout | Prepaint | Paint | Layerize | Raster | Tiles | Passes | GPU main | Decode | V8 self samples, ms/frame |');
console.log('|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|');
for(const tag of process.argv.slice(2)){
  const {name,reports}=JSON.parse(fs.readFileSync(dir+'/trace-'+tag+'.json'));
  for(const r of reports){
    const t=k=>r.stat[k][1].toFixed(2);
    const count=k=>(r.stat[k][0]/r.frames).toFixed(2);
    const fields=['FunctionCall','UpdateLayoutTree','Layout','PrePaint','Paint','Layerize','RasterTask'].map(t);
    const top=r.functions.slice(0,3).map(([key,v])=>key.split('@')[0]+' '+v.toFixed(2)).join(', ');
    console.log('| '+[name+' '+r.label,...fields,count('RasterTask'),count('DirectRenderer::DrawRenderPass'),
      r.threads.find(([k])=>k==='CrGpuMain')?.[1].toFixed(2),t('ImageFrameGenerator::decode'),top].join(' | ')+' |');
  }
}
