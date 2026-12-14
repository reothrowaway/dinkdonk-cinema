// Decode frames from the QA recording, then remove only that visit's local MKV.
import fs from 'node:fs';
import path from 'node:path';
import {execFileSync} from 'node:child_process';
import assert from 'node:assert/strict';
import {dir} from './perf32-session.mjs';
const [label,action]=process.argv.slice(2);
assert(/^[a-z0-9-]+$/.test(label));
const file=dir+'/'+label;
const movie=fs.realpathSync(fs.readFileSync(file+'.record','utf8'));
assert.equal(path.dirname(movie),fs.realpathSync(dir+'/recordings'));
assert(/\.mkv$/i.test(movie));
const ff=dir+'/ffmpeg-qa.exe';
if(action==='delete'){
  fs.unlinkSync(movie);assert(!fs.existsSync(movie));
}else{
  const v=JSON.parse(fs.readFileSync(file+(fs.existsSync(file+'.json')?'.json':'.partial.json')));
  const first=v.rows[0];
  const points=v.rows.filter(r=>r.name.startsWith('poll-')||['poll','settled','down','up','fly','t1','t2','t3'].includes(r.name));
  for(const r of points){
    const t=(r.wall-first.wall+2400+r.ms/2)/1000;
    const out=file+'-decode-'+r.n+'-'+r.name+'.jpg';
    execFileSync(ff,['-loglevel','error','-ss',String(t),'-i',movie,'-frames:v','1','-vf',r.name.startsWith('poll-')?'scale=2560:-2':'scale=960:-2','-y',out],{windowsHide:true});
    assert(fs.statSync(out).size>5000);
  }
  // Keep only short, silent stream-size excerpts of the first pair for picture review.
  if(/^(pair|gate)-30-[12]$/.test(label)){
    const clips=[first,v.rows.find(r=>r.name==='in'),v.rows.find(r=>r.name==='poll'),
      v.rows.find(r=>r.n==='auditorium'&&r.name==='settled'),v.rows.find(r=>r.name==='down')];
    if(label.startsWith('gate-'))clips.splice(4,0,v.rows.find(r=>r.n==='auditorium'&&r.name==='in'));
    const args=clips.flatMap(r=>['-ss',String((r.wall-first.wall+2400)/1000),'-t','2.3','-i',movie]);
    const concat=clips.map((_,i)=>'['+i+':v]').join('')+'concat=n='+clips.length+':v=1:a=0,fps=30[v]';
    execFileSync(ff,['-loglevel','error',...args,'-filter_complex',concat,'-map','[v]','-an','-c:v','libx264',
      '-preset','veryfast','-crf','15','-pix_fmt','yuv420p','-y',file+'.mp4'],{windowsHide:true});
  }
  console.log(points.length,'frames decoded, bytes',fs.statSync(movie).size);
}
