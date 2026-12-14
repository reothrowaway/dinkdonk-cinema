// Run after the complete series. Export numbers only. Keep the CDP traces private.
import fs from 'node:fs';
import {gunzipSync} from 'node:zlib';
import assert from 'node:assert/strict';
const root='cache/a33/';
const edge=['dom','gl','gl','dom','dom','gl'].map((arm,i)=>'final-'+(i+1)+'-'+arm);
const tags=[...edge,...['30','60','unlimited'].flatMap(rate=>['obs-'+rate+'-1-dom','obs-'+rate+'-2-gl'])];
const get=tag=>JSON.parse(fs.readFileSync(root+tag+'.json'));
function csv(file,keys,rows){
  const cells=rows.map(r=>keys.map(k=>r[k]??''));
  for(const row of cells)for(const v of row){
    assert(Number.isFinite(v)||typeof v==='string'&&/^[a-z0-9-]*$/.test(v));
  }
  fs.writeFileSync(root+file,[keys,...cells].map(row=>row.join(',')).join('\n')+'\n');
}
function timing(visit){
  const {traceEvents:events}=JSON.parse(gunzipSync(fs.readFileSync(root+visit+'.trace.gz')));
  const report=e=>e.args?.frame_reporter??e.args?.chrome_frame_reporter;
  const reports=events.filter(e=>e.name==='PipelineReporter'&&report(e));
  const rows=get(visit);
  assert.equal(rows.length,13);
  return rows.map(r=>{
    assert(r.live&&r.panes===4&&r.cards>=56&&!r.loss&&!r.video[2]&&r.video[0]===3840&&!r.floor?.atlas.full);
    const begin=events.find(e=>e.name==='begin'+r.name).ts;
    const end=events.find(e=>e.name==='end'+r.name).ts;
    const frames=reports.filter(e=>e.ts>=begin&&e.ts<end).map(report);
    assert(r.reports>0&&r.reports===frames.length);
    assert.equal(r.missing,frames.filter(f=>f.has_missing_content).length);
    return {visit,...r,atlasWaiting:r.floor?.missing,faces:r.floor?.atlas.entries,quads:r.floor?.quads,
      presentedAll:frames.filter(f=>f.state==='STATE_PRESENTED_ALL').length,
      dropped:frames.filter(f=>f.state==='STATE_DROPPED').length};
  });
}
const windows=tags.flatMap(timing);
csv('windows.csv','visit name n ms fps p95 worst main gpu layers zoom walkers atlasWaiting faces quads reports missing rasterMiss presentedAll dropped'.split(' '),windows);
// Keep only the known numeric tile labels from each floor visit.
// A layer label can cover several descendants and many retained scales.
function tiles(visit){
  const rows=get(visit+'-tiles').filter(r=>r.name!=='in1').map(r=>({visit,...r}));
  if(!visit.endsWith('-gl'))return rows;
  const {traceEvents:events}=JSON.parse(gunzipSync(fs.readFileSync(root+visit+'-tiles.trace.gz')));
  for(const r of rows){
    const begin=events.find(e=>e.name==='begin'+r.name),end=events.find(e=>e.name==='end'+r.name);
    const dumps=events.filter(e=>e.ph==='v'&&e.pid===begin.pid&&e.ts>=begin.ts&&e.ts<end.ts&&e.args?.dumps?.allocators?.['cc/tile_memory']);
    assert.equal(dumps.length,1);
    const a=dumps[0].args.dumps.allocators;
    const keys=Object.keys(a).filter(k=>k.startsWith('cc/tile_memory/')&&k.split('/').length===4&&k.includes('poll-render-layer'));
    assert(keys.length);
    r.pollLabel=+keys.reduce((s,k)=>s+parseInt(a[k].attrs.size.value,16)/1048576,0).toFixed(3);
  }
  return rows;
}
const dumps=edge.flatMap(tiles);
assert.equal(dumps.length,24);
assert(dumps.every(r=>r.pool>0));
csv('tiles.csv','visit name pool plate foreground otherImg pollLabel'.split(' '),dumps);
console.log('| Edge replay | Wide | Close | During return | Wide again |');
console.log('|---|---:|---:|---:|---:|');
for(const visit of edge){
  const samples=dumps.filter(r=>r.visit===visit);
  assert.deepEqual(samples.map(r=>r.name),['wide','hold1','out1','wide1']);
  console.log('| '+[visit,...samples.map(r=>r.pool.toFixed(1))].join(' | ')+' |');
}
