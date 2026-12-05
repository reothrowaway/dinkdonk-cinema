// Validate both directions and each continuous route segment with the page's actual router.
import fs from 'node:fs';
import {fileURLToPath} from 'node:url';
import path from 'node:path';
const art=path.dirname(fileURLToPath(import.meta.url)),out=path.join(art,'xmas/tree04');
const source=fs.readFileSync(path.resolve(art,'../concepts/cinema-mods/guest-routes.js'),'utf8');
const {guestRoute}=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
const clearance=JSON.parse(fs.readFileSync(path.join(out,'clearance.json')));
const anchors={layout:3,obstacles:clearance.obstacles};
const home=[9.5,9.45];
const historic={oldSanta:[12.19,6.95],oldLook:[11.68,7.18],bench:[11.9,6.66],claw:[11.76,8.5],
  queue:[9.3,7.4],ticketOne:[4.85,7.4],ticketTwo:[4.85,6],dance1:[11.97,4.14],dance2:[12.36,4.26],
  dance3:[12.76,4.5],dance4:[12.93,4.18],screen1:[4.8,.55],screen2:[8.2,.55],screen3:[11.2,.55]};
function crosses(a,b,r) {
  let lo=0,hi=1;
  for(let i=0;i<2;++i){
    const d=b[i]-a[i],s=r[i]-.14,t=r[i+2]+.14;
    if(d===0){if(a[i]<s||a[i]>t)return false;continue;}
    const p=(s-a[i])/d,q=(t-a[i])/d;
    lo=Math.max(lo,Math.min(p,q));hi=Math.min(hi,Math.max(p,q));
    if(lo>hi)return false;
  }
  return true;
}
function leg(a,b) {
  const waypoints=guestRoute(a,b,anchors);
  if(!waypoints)return null;
  if(JSON.stringify(waypoints[0])!==JSON.stringify(a)||JSON.stringify(waypoints.at(-1))!==JSON.stringify(b))
    throw Error('Endpoint changed');
  for(let i=1;i<waypoints.length;i++){
    if(anchors.obstacles.some(q=>crosses(waypoints[i-1],waypoints[i],q)))throw Error('Crossing crown');
  }
  return waypoints;
}
const pair=(a,b)=>[leg(a,b),leg(b,a)];
const marks=Object.fromEntries(Object.entries(clearance.marks).filter(([k])=>!k.endsWith('_moved')).map(([k,r])=>[k,r.uv]));
const moves=JSON.parse(fs.readFileSync(path.join(out,'spot-moves.json')));
const check=items=>Object.fromEntries(Object.entries(items).map(([k,p])=>[k,pair(home,p)]));
const results={historic:check(historic),original:check(marks),revised:check({...marks,...moves}),
  clawLeg1:pair(marks.clawEntrance,marks.clawTurn),clawLeg2:pair(marks.clawTurn,marks.clawPlayer)};
const hub=[8.6,6.6];
const npcMoves=[];
results.npcHub={};
for(const [kind,from,to] of [['cat',[12.55,6.85],marks.cat],['janny',[11.9,5.6],moves.janny]]){
  const paths=pair(to,hub);
  if(paths.some(p=>!p))throw Error('Missing NPC hub path: '+kind);
  results.npcHub[kind]=paths;
  const route=paths[0].slice(1,-1);
  // The page keeps the old route if the list is empty. A midpoint encodes a direct leg.
  if(!route.length)route.push(to.map((value,i)=>(value+hub[i])/2));
  npcMoves.push({kind,from,to,route});
}
npcMoves.push({kind:'gnome',from:marks.gnomeBench,to:moves.gnomeBench});
const tree={tree:clearance.foot,look:marks.look,santa:moves.santa,
  gifts:[moves.gift1,moves.gift2,moves.gift3],moves:npcMoves};
for(const group of [results.historic,results.revised,results.npcHub]){
  for(const [name,paths] of Object.entries(group))if(paths.some(p=>!p))throw Error('Missing route: '+name);
}
if([...results.clawLeg1,...results.clawLeg2].some(p=>!p))throw Error('Missing claw leg');
fs.writeFileSync(path.join(out,'wiring.json'),JSON.stringify({xmas:{tree},routeAnchors:anchors},null,2));
fs.writeFileSync(path.join(out,'routes.json'),JSON.stringify(results,null,2));
for(const [group,rows] of Object.entries(results)){
  if(Array.isArray(rows)){console.log(group,rows.map(r=>r?.length??0));continue;}
  console.log(group,Object.entries(rows).map(([k,rs])=>k+'='+rs.map(r=>r?.length??0).join('/')).join(' '));
}
