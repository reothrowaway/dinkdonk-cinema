// Run after the complete series. Export numbers only. Keep the CDP traces private.
import fs from 'node:fs';
import assert from 'node:assert/strict';
const root='cache/a34/';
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
  const rows=get(visit);
  assert.equal(rows.length,13);
  return rows.map(r=>{
    assert(r.live&&r.panes===(visit.endsWith('-gl')?1:4)&&r.cards>=14*r.panes&&!r.loss&&!r.video[2]&&r.video[0]===3840&&!r.floor?.atlas.full);
    assert(r.presented>0&&r.reports>=r.presented&&r.mainGap>0);
    return {visit,...r,atlasWaiting:r.floor?.missing,faces:r.floor?.atlas.entries,quads:r.floor?.quads};
  });
}
const windows=tags.flatMap(timing);
csv('windows.csv','visit name n ms fps p95 worst mainGap main gpu layers zoom walkers panes cards atlasWaiting faces quads reports missing rasterMiss presented droppedReports'.split(' '),windows);
const dumps=tags.flatMap(visit=>{
  const rows=get(visit+'-tiles').filter(r=>r.name!=='in1');
  assert.deepEqual(rows.map(r=>r.name),['wide','hold1','out1','wide1']);
  assert(rows.every(r=>r.pool>0));
  return rows.map(r=>({visit,...r}));
});
csv('tiles.csv','visit name pool activePool pollTiles'.split(' '),dumps);
console.log(windows.length,'windows and',dumps.length,'memory samples');
for(const arm of ['dom','gl']){
  const rows=windows.filter(r=>r.visit.startsWith('final-')&&r.visit.endsWith('-'+arm)&&r.name.startsWith('out'));
  console.log(arm,'returns (callback / trace main gap, ms)',rows.map(r=>[r.worst,r.mainGap]));
}
