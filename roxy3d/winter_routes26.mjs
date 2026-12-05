// Exercise the live page's route finder, including both directions of the claw approach.
import fs from 'node:fs';
import {fileURLToPath} from 'node:url';
import path from 'node:path';
const art=path.dirname(fileURLToPath(import.meta.url));
const file=path.resolve(art,'../concepts/cinema-mods/guest-routes.js');
const {guestRoute}=await import('data:text/javascript;base64,'+fs.readFileSync(file).toString('base64'));
const work=path.join(art,'xmas/canary');
const clearance=JSON.parse(fs.readFileSync(path.join(work,'clearance.json')));
const entrance=[9.5,9.45], r=clearance.radius;
const routes={oldSanta:[12.19,6.95],look:[11.68,7.18],bench:[11.9,6.66],claw:[11.76,8.5],
  queue:[9.3,7.4],ticketOne:[4.85,7.4],ticketTwo:[4.85,6],dance1:[11.97,4.14],dance2:[12.36,4.26],
  dance3:[12.76,4.5],dance4:[12.93,4.18],screen1:[4.8,.55],screen2:[8.2,.55],screen3:[11.2,.55]};
const extra={clawEntrance:[12.95,7],clawTurn:[12.95,8.5],clawPlayer:[12.32,8.5],cat:[12.85,7.12],
  janny:[12.2,5.4],santa:[12.45,7.35],gift1:[12.62,6.98],gift2:[12.84,6.92],gift3:[12.48,7.06]};
function test([u,v],marks=extra) {
  const anchors={layout:3,obstacles:[[u-r,v-r,u+r,v+r]]};
  function pair(a,b) { return [guestRoute(a,b,anchors),guestRoute(b,a,anchors)].map(p=>p?.length??0); }
  return {foot:[u,v],footprint:anchors.obstacles[0],job25:Object.fromEntries(Object.entries(routes).map(([k,p])=>[k,pair(entrance,p)])),
    extra:Object.fromEntries(Object.entries(marks).map(([k,p])=>[k,pair(entrance,p)])),
    clawFirstLeg:pair(extra.clawEntrance,extra.clawTurn),clawSecondLeg:pair(extra.clawTurn,extra.clawPlayer)};
}
const result=[test(clearance.foot),...clearance.alternatives.slice(0,1).map(a=>test(a[1]))];
if(clearance.alternatives.length) {
  const proposal={...extra,gift1:[12.58,5.84],gift2:[12.86,5.84],gift3:[12.35,5.84],santa:[12.33,5.76],look:[11.85,5.65]};
  result.push({...test(clearance.alternatives[0][1],proposal),proposedMarks:proposal});
}
fs.writeFileSync(path.join(work,'routes.json'),JSON.stringify(result,null,2)); console.log(JSON.stringify(result));
