// Recheck the approved routes and the open space beside the VOYAGER standee against the page router.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const art=path.dirname(fileURLToPath(import.meta.url));
const read=file=>JSON.parse(fs.readFileSync(path.join(art,file)));
const code=fs.readFileSync(path.join(art,'../concepts/cinema-mods/guest-routes.js'),'utf8');
const {guestRoute}=await import('data:text/javascript;base64,'+Buffer.from(code).toString('base64'));
const audit=read('xmas/tree06/page-audit.json');
const fields=read('xmas/tree06/wiring.json');
const anchors={layout:3,obstacles:fields.xmas.tree.obstacles};
let checked=0;
function route(paths){
  for(const p of paths){
    if(!p?.length)throw Error('Missing reviewed route');
    const walk=guestRoute(p[0],p.at(-1),anchors);
    if(!walk?.length||JSON.stringify(walk[0])!==JSON.stringify(p[0])||JSON.stringify(walk.at(-1))!==JSON.stringify(p.at(-1)))throw Error('Lost route '+JSON.stringify(p));
    checked++;
  }
}
for(const mark of Object.values(audit.marks))route(mark.paths);
for(const paths of [...audit.claw.replacement.legs,...audit.hangout.roundTrips,...Object.values(audit.npcHub),audit.gnomeDance.paths])route(paths);
const home=[9.5,9.45],look=fields.xmas.tree.look;
for(const du of [-.2,-.1,0,.1,.2])for(const dv of [-.15,-.075,0,.075,.15]){
  const p=[look[0]+du,look[1]+dv];route([[home,p],[p,home]]);
}
// Moving the whole board east or north enters the existing approved pedestrian corridor.
// A diagonal shift large enough to recover the clipped letters reaches at least one of these two feet.
const clearancePoints=[[12.82,5.03],[12.60,4.775]];
for(const p of clearancePoints)route([[home,p],[p,home]]);
let candidates=0,unsafe=0;
for(let du=0;du<=.32;du+=.01)for(let dv=0;dv>=-.32;dv-=.01){
  if(120*(du-dv)<18)continue;
  const r=[12.15+du-.14,4.92+dv-.14,12.67+du+.14,5.14+dv+.14];
  candidates++;
  if(clearancePoints.some(([u,v])=>r[0]<=u&&u<=r[2]&&r[1]<=v&&v<=r[3])||r[2]-.14>13)unsafe++;
}
if(unsafe!==candidates)throw Error('Re-examine diagonal standee candidates '+unsafe+'/'+candidates);
const result={routeDirections:checked,standeeStatic:true,standeeClearancePoints:clearancePoints,blockedStandeeCandidates:unsafe,consideredStandeeCandidates:candidates};
fs.writeFileSync(path.join(art,'xmas/fixes07/route-check.json'),JSON.stringify(result,null,2));
console.log(JSON.stringify(result));
