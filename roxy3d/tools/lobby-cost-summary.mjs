import {readFile} from 'node:fs/promises';
import {join} from 'node:path';

const dir=process.argv[2];
const mean=a=>a.reduce((s,n)=>s+n,0)/a.length;
const round=n=>Number(n.toFixed(3));
for (const phase of ['wide','follow','return']) {
  const load=async mode=>JSON.parse(await readFile(join(dir,mode+'-'+phase+'.json')));
  const {frames,data:cpu}=await load('cpu');
  const nodes=new Map(cpu.nodes.map(n=>[n.id,n]));
  const parent=new Map();
  for (const n of cpu.nodes) for (const child of n.children||[]) parent.set(child,n.id);
  const self={},groups={};
  for (const [i,id] of cpu.samples.entries()) {
    let node=nodes.get(id);
    const leaf=node.callFrame.functionName||'(anonymous)';
    const dt=cpu.timeDeltas[i]/1000/frames;
    self[leaf]=(self[leaf]||0)+dt;
    let group='other page / browser';
    while (node) {
      const {functionName:f,url}=node.callFrame;
      if (url.endsWith('gl-lobby.js')) {
        if (f==='draw') {if (group==='other page / browser') group='room list and bookkeeping';break;}
        if (['paintDirty','worldActor','layerCard','pieceStyle','nameCard','animatedImage','present','texture'].includes(f))
          group=f;
      }
      if (leaf==='(idle)') group='idle';
      node=nodes.get(parent.get(node.id));
    }
    groups[group]=(groups[group]||0)+dt;
  }
  const top=(obj,n)=>Object.fromEntries(Object.entries(obj).sort((a,b)=>b[1]-a[1]).slice(0,n).map(([k,v])=>[k,round(v)]));
  const {data:rows}=await load('gpu');
  const counts={};
  for (const key of ['ms','textures','bitmaps','buffer','vertexBytes','texImage2D','texSubImage2D','videoUploads','checkFramebufferStatus'])
    counts[key]=round(mean(rows.map(r=>r[key])));
  const passes={};
  const fill=rows.filter(r=>r.fill);
  for (const kind of ['viewport','shelf','actor','weather']) {
    const matching=r=>r.passes.filter(p=>p.kind===kind);
    const timed=rows.filter(r=>r.timed && r.passes.every(p=>Number.isFinite(p.ms)));
    passes[kind]={
      passesPerFrame:round(mean(rows.map(r=>matching(r).length))),
      drawsPerFrame:round(mean(rows.map(r=>matching(r).reduce((s,p)=>s+p.draws,0)))),
      projectedMPix:round(mean(fill.map(r=>matching(r).reduce((s,p)=>s+p.coveredPixels,0)))/1e6),
      gpuMsPerFrame:round(mean(timed.map(r=>matching(r).reduce((s,p)=>s+p.ms,0)))),
      timedFrames:timed.length
    };
  }
  console.log(phase,JSON.stringify({frames,self:top(self,14),groups:top(groups,16),gpuFrames:rows.length,counts,passes},null,2));
}
