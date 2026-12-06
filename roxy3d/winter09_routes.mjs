// Run the actual layout-3 walker visibility graph against the complete proposed footprint.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const art=path.dirname(fileURLToPath(import.meta.url));
const out=process.argv[2] ? path.resolve(process.argv[2]) : path.join(art,'xmas/rev09');
const read=f=>JSON.parse(fs.readFileSync(path.join(art,f)));
const old=read('out10x/manifest.json'),tree=structuredClone(old.xmas.tree);
tree.obstacles=JSON.parse(fs.readFileSync(path.join(out,'footprint.json'))).obstacles;
const source=fs.readFileSync(path.resolve(art,'../concepts/cinema-mods/guest-routes.js'));
const {guestRoute}=await import('data:text/javascript;base64,'+source.toString('base64'));
const candidateFile=path.join(out,'candidate.json');
const candidate=fs.existsSync(candidateFile) ? JSON.parse(fs.readFileSync(candidateFile)) : null;
const ring=candidate?.center ?? [12.45,6.95],r=candidate?.sweepU ?? .545;
if(candidate?.obstacles){
  tree.obstacles.push(...candidate.obstacles);
}else{
  for(let i=0;i<8;i++){
    const a=-r+2*r*i/8,b=-r+2*r*(i+1)/8;
    const near=a*b<=0?0:Math.min(Math.abs(a),Math.abs(b));
    const dv=(candidate?.sweepV ?? r)*Math.sqrt(Math.max(0,1-(near/r)**2));
    tree.obstacles.push([ring[0]+a,ring[1]-dv,ring[0]+b,ring[1]+dv]);
  }
}
for(const [u,v] of [[3.60,.30],[7.18,.29]])tree.obstacles.push([u-.314,v-.314,u+.314,v+.314]);
if(tree.obstacles.length>24)throw Error('obstacle budget');
const home=[9.5,9.45],anchors={layout:3,obstacles:tree.obstacles};
function pair(a,b){
  const paths=[guestRoute(a,b,anchors),guestRoute(b,a,anchors)];
  for(const [i,p] of paths.entries()){
    if(!p) return null;
    const eq=(x,y)=>Math.hypot(x[0]-y[0],x[1]-y[1])<1e-8;
    if(!eq(p[0],i?b:a)||!eq(p.at(-1),i?a:b))throw Error('Endpoint changed');
  }
  return paths;
}
const checks={};
function check(k,a,b){const paths=pair(a,b);checks[k]={a,b,paths};return !!paths;}
const historic=read('xmas/tree06/page-audit.json');
for(const [k,p] of Object.entries({look:tree.look,santa:tree.santa,benchEnd:[11.76,8.5],screen1:[4.8,.55],screen2:[8.2,.55],screen3:[11.2,.55],queue:[9.3,7.4],ticketOne:[4.85,7.4],ticketTwo:[4.85,6]}))check(k,home,p);
tree.gifts.forEach((p,i)=>check('delivery '+(i+1),home,p));
for(let i=-2;i<=2;i++)for(let j=-2;j<=2;j++)check('look jitter '+i+','+j,home,[tree.look[0]+i*.1,tree.look[1]+j*.075]);
for(const [i,p] of historic.hangout.slots.entries())check('hangout '+i,home,p);
for(const m of tree.moves.filter(m=>['cat','janny'].includes(m.kind)))check(m.kind,m.to,[8.6,6.6]);
const way=[[11.47,7.30],[11.68,8.52]],claw=[12.32,8.50];
for(const [i,[a,b]] of [[[8.2,6.6],way[0]],[way[0],way[1]],[way[1],claw],[way[0],[8,6.6]]].entries())check('claw '+i,a,b);
const oldBench=pair(home,[11.9,6.66]);
const standing=historic.standing.map(s=>{
  const to=s.to??s.uv;
  const previous=!!guestRoute(home,to,{layout:3,obstacles:old.xmas.tree.obstacles});
  const paths=pair(home,to);
  return {index:s.index,uv:to,previous,paths};
});
const result={tree,claw:{way_in_uv:way},checks,standing,removedBenchAccessible:!!oldBench};
fs.writeFileSync(path.join(out,'routes.json'),JSON.stringify(result,null,2));
const failed=Object.entries(checks).filter(([,v])=>!v.paths).map(([k])=>k);
console.log(JSON.stringify({checks:Object.keys(checks).length,failed,removedBenchAccessible:!!oldBench,obstacles:tree.obstacles.length}));
const lost=standing.filter(s=>s.previous&&!s.paths).map(s=>s.index);
if(lost.length)console.log('New standing obstructions',lost);
if(failed.length||lost.length)process.exitCode=1;
