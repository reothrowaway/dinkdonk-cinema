// Run after the complete series. Export numbers only. Keep the CDP traces private.
import fs from 'node:fs';
import {gunzipSync} from 'node:zlib';
import assert from 'node:assert/strict';
const root=process.env.A37==='1'?'cache/a37/':process.env.A36==='1'?'cache/a36/':(process.env.A35==='1'?'cache/a35/':'cache/a34/');
const prefix=process.argv[2]==='qa'?'qa-':'';
const edge=['dom','gl','gl','dom','dom','gl'].map((arm,i)=>'final-'+(i+1)+'-'+arm);
const group=process.argv[3];
if(group)assert(/^[a-z]+$/.test(group));
const candidate=process.env.A37_CANDIDATE==='1';
const tags=candidate?['edge','30','60','unlimited'].flatMap(rate=>['1-gl','2-dom'].map(s=>prefix+'candidate-'+rate+'-'+s)):group?[prefix+group+'-1-dom',prefix+group+'-2-gl']:[...edge,...['30','60','unlimited'].flatMap(rate=>['obs-'+rate+'-1-dom','obs-'+rate+'-2-gl'])].map(tag=>prefix+tag);
const get=tag=>JSON.parse(fs.readFileSync(root+tag+'.json'));
function csv(file,keys,rows){
  const cells=rows.map(r=>keys.map(k=>r[k]??''));
  for(const row of cells)for(const v of row){
    assert(Number.isFinite(v)||typeof v==='string'&&/^[a-z0-9-]*$/.test(v));
  }
  fs.writeFileSync(root+prefix+(group?group+'-':'')+file,[keys,...cells].map(row=>row.join(',')).join('\n')+'\n');
}
// Count distinct presented sequences whose own full-presentation
// report had missing content. Other missing reports still count in missing.
function presentation(visit){
  const events=JSON.parse(gunzipSync(fs.readFileSync(root+visit+'.trace.gz'))).traceEvents;
  const marks=new Map(events.filter(e=>/^(begin|end)(wide|in|out|hold)\d?$/.test(e.name)).map(e=>[e.name,e.ts]));
  const reports=events.filter(e=>e.name==='PipelineReporter');
  return r=>{
    const lo=marks.get('begin'+r.name),hi=marks.get('end'+r.name);
    const all=new Set(),holes=new Set();
    let missing=0;
    for(const e of reports){
      if(e.ts<lo||e.ts>=hi)continue;
      const f=e.args?.frame_reporter??e.args?.chrome_frame_reporter;
      if(f?.has_missing_content)missing++;
      if(f?.state!=='STATE_PRESENTED_ALL')continue;
      const id=[f.frame_source,f.layer_tree_host_id,f.frame_sequence].join('/');
      all.add(id);
      if(f.has_missing_content)holes.add(id);
    }
    assert.equal(all.size,r.presented);
    assert.equal(missing,r.missing);
    return holes.size;
  };
}
function timing(visit){
  const rows=get(visit);
  assert.equal(rows.length,13);
  const holes=prefix?presentation(visit):null;
  return rows.map(r=>{
    assert(r.live&&r.panes===(visit.endsWith('-gl')?1:4)&&r.cards>=14*r.panes&&!r.loss&&!r.video[2]&&r.video[0]===3840&&!r.floor?.atlas.full);
    assert(r.presented>0&&r.reports>=r.presented&&r.mainGap>0);
    return {visit,...r,presentedMissing:holes?.(r),atlasWaiting:r.floor?.waiting??r.floor?.missing,faces:r.floor?.atlas.entries,quads:r.floor?.quads};
  });
}
const windows=tags.flatMap(timing);
const columns='visit name n ms fps p95 worst mainGap main gpu layers zoom walkers panes cards atlasWaiting faces quads reports missing rasterMiss presented droppedReports'.split(' ');
if(prefix)columns.push('presentedMissing');
csv('windows.csv',columns,windows);
if(prefix)for(const visit of tags){
  const rows=windows.filter(r=>r.visit===visit);
  const sum=k=>rows.reduce((n,r)=>n+r[k],0);
  console.log(visit,sum('presentedMissing'),sum('presented'),sum('missing'),sum('reports'));
}
const dumps=tags.flatMap(visit=>{
  const rows=get(visit+'-tiles').filter(r=>r.name!=='in1');
  assert.deepEqual(rows.map(r=>r.name),['wide','hold1','out1','wide1']);
  assert(rows.every(r=>r.pool>0));
  return rows.map(r=>({visit,...r}));
});
csv('tiles.csv','visit name pool activePool pollTiles'.split(' '),dumps);
console.log(windows.length,'windows and',dumps.length,'memory samples');
for(const arm of ['dom','gl']){
  const rows=windows.filter(r=>r.visit.startsWith(prefix+(candidate?'candidate':group||'final')+'-')&&r.visit.endsWith('-'+arm)&&r.name.startsWith('out'));
  console.log(arm,'returns (callback / trace main gap, ms)',rows.map(r=>[r.worst,r.mainGap]));
}
