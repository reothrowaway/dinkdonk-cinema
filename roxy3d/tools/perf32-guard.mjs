import fs from 'node:fs';
import {execFileSync} from 'node:child_process';
import assert from 'node:assert/strict';
const claim='../standby/WORKING-ON.md';
const mine='Astra (Codex job 32';
export function guard(state){
  const before=fs.readFileSync(claim,'utf8'), lines=before.split('\n');
  const i=lines.findIndex(s=>s.startsWith(mine));
  assert(i>=0,'missing reservation');
  if(state==='TIMING'){
    assert(!lines.some((s,j)=>j!==i&&/headless/i.test(s)));
    assert(!/blender\.exe/i.test(execFileSync('nvidia-smi',{encoding:'utf8',windowsHide:true})));
    const u=execFileSync('bash',['roxy3d/tools/codex-usage.sh'],{encoding:'utf8',windowsHide:true});
    console.log(u.match(/weekly used: [\d.]+%/)?.[0]);
    assert(Number(u.match(/weekly used: ([\d.]+)%/)?.[1])<90,'weekly stop');
  }
  lines[i]=lines[i].replace(/(setup|TIMING)(\r?)$/,state+'$2');
  assert(lines[i].trimEnd().endsWith(state));
  assert.equal(fs.readFileSync(claim,'utf8'),before);
  fs.writeFileSync(claim,lines.join('\n'));
}
