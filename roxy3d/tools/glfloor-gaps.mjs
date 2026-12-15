// Numeric export only. See NOTES-37 for the initial and repeated series.
import fs from 'node:fs';
import {gunzipSync} from 'node:zlib';
import assert from 'node:assert/strict';
const root='cache/a37/';
const tags=process.argv.slice(2);
const groups=['wide','in','hold','out','recovery'];
const group=r=>/^wide\d/.test(r.name)?'recovery':r.name.replace(/\d+$/,'');
const csv=['visit,view,callbacks,seconds,fps,presented,holes,reported,p95,worst,over34,over50,main,gpu,layers'];
for(const id of tags){
  assert(/^[a-z0-9-]+$/.test(id));
  const path=(id.startsWith('36-')?'cache/a36/'+id.slice(3):root+id);
  const rows=JSON.parse(fs.readFileSync(path+'.json'));
  assert([13,29].includes(rows.length)&&rows.every(r=>r.live&&r.presented&&!r.loss));
  const events=JSON.parse(gunzipSync(fs.readFileSync(path+'.trace.gz'))).traceEvents;
  const marks=new Map(events.filter(e=>/^(begin|end)(wide|in|out|hold)\d?$/.test(e.name)).map(e=>[e.name,e.ts]));
  const reports=events.filter(e=>e.name==='PipelineReporter');
  for(const r of rows){
    const from=marks.get('begin'+r.name),to=marks.get('end'+r.name);
    const shown=new Set(),holes=new Set();
    for(const e of reports)if(e.ts>=from&&e.ts<to){
      const f=e.args?.frame_reporter??e.args?.chrome_frame_reporter;
      if(f?.state!=='STATE_PRESENTED_ALL')continue;
      const key=[f.frame_source,f.layer_tree_host_id,f.frame_sequence].join('/');
      shown.add(key);if(f.has_missing_content)holes.add(key);
    }
    assert.equal(shown.size,r.presented);
    r.holes=holes.size;
  }
  for(const view of groups){
    const part=rows.filter(r=>group(r)===view),sum=fn=>part.reduce((t,r)=>t+fn(r),0);
    const n=sum(r=>r.n),s=sum(r=>r.ms)/1000,mean=k=>(sum(r=>r[k]*r.n)/n).toFixed(3);
    const max=k=>Math.max(...part.map(r=>r[k]));
    const count=x=>part[0].long?sum(r=>r.long.filter(([,d])=>d>x).length):'';
    csv.push([id,view,n,s.toFixed(3),(n/s).toFixed(2),sum(r=>r.presented),sum(r=>r.holes),sum(r=>r.missing),max('p95'),max('worst'),count(34),count(50),mean('main'),mean('gpu'),max('layers')].join(','));
  }
  console.log(id,rows.reduce((s,r)=>s+r.holes,0),rows.reduce((s,r)=>s+r.presented,0),csv.slice(-5).map(x=>x.split(',')[9]).join('/'));
}
fs.writeFileSync(root+'gaps.csv',csv.join('\n')+'\n');
