// Writes the props108 pack (subway entrance, cleaning cart) into package/three-v1.sha256. Run from the checkout root after
// roxy3d/three/props108 changed: node roxy3d/tools/list-props108.cjs
const fs=require('node:fs'),dir='roxy3d/three/props108/',list='package/three-v1.sha256';
const sha=f=>require('node:crypto').createHash('sha256').update(fs.readFileSync(f)).digest('hex');
const spec=JSON.parse(fs.readFileSync(dir+'props.json','utf8'));
const files=new Set(['props.json',...Object.values(spec).flatMap(p=>[p.model,p.floor,...Object.values(p.maps).flatMap(m=>typeof m==='string'?m:Object.values(m))])]);
const lines=fs.readFileSync(list,'utf8').trimEnd().split('\n').filter(l=>!l.includes('  '+dir));
for(const f of files)lines.push(sha(dir+f)+'  '+dir+f);
lines.sort((a,b)=>a.slice(66)<b.slice(66)?-1:1);
fs.writeFileSync(list,lines.join('\n')+'\n');
console.log(files.size,'props108 files listed,',lines.length,'in all');
