// Validate both directions using the QA page's actual visibility graph and continuous foot padding.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const art=path.dirname(fileURLToPath(import.meta.url)),out=path.join(art,'xmas/tree06');
const src=fs.readFileSync(path.resolve(art,'../concepts/cinema-mods/guest-routes.js'),'utf8');
const {guestRoute}=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64'));
const data=JSON.parse(fs.readFileSync(path.join(out,'clearance.json')));
const previous=JSON.parse(fs.readFileSync(path.join(art,'xmas/fixes05/manifest-fields.json'))).xmas.tree;
const mask=fs.readFileSync(path.join(out,'card-mask.bin'));
const depth=fs.readFileSync(path.join(out,'foreground-depth.bin'));
const giftPixels=JSON.parse(fs.readFileSync(path.join(out,'gift-coverage.json')));
const anchors={layout:3,obstacles:data.obstacles},home=[9.5,9.45],hub=[8.6,6.6];
const claw=[12.32,8.5],foot=data.foot;
const close=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
function crosses(a,b,r){
  let low=0,high=1;
  for(let i=0;i<2;i++){
    const d=b[i]-a[i],s=r[i]-.14,t=r[i+2]+.14;
    if(d===0){if(a[i]<s||a[i]>t)return false;continue;}
    const p=(s-a[i])/d,q=(t-a[i])/d;low=Math.max(low,Math.min(p,q));high=Math.min(high,Math.max(p,q));
    if(low>high)return false;
  }
  return true;
}
function leg(a,b){
  const route=guestRoute(a,b,anchors);
  if(!route)return null;
  if(close(route[0],a)>1e-8||close(route.at(-1),b)>1e-8)throw Error('Snapped endpoint');
  for(let i=1;i<route.length;i++)if(data.obstacles.some(r=>crosses(route[i-1],route[i],r)))throw Error('Route enters crown');
  return route;
}
const pair=(a,b)=>[leg(a,b),leg(b,a)];
const safePair=(a,b)=>pair(a,b).every(Boolean);
const project=([u,v])=>[900+60*(u-v),350+30*(u+v)];
function card(uv,w=28,h=50){
  const [x,y]=project(uv).map(Math.round),[l,t,width,height]=data.mask_rect;
  let n=0;
  for(let row=y-h;row<y;row++)for(let col=x-w/2;col<x+w/2;col++)
    if(col>=l&&row>=t&&col<l+width&&row<t+height)n+=mask[(row-t)*width+col-l];
  const front=uv[0]+uv[1]>=foot[0]+foot[1];
  return {front,overlap:n/(w*h),loss:front?0:n/(w*h)};
}
function available(p){
  return safePair(home,p);
}
function propCoverage(p,gift){
  const [x,y]=project(p).map(Math.round),[l,t,w,h]=data.mask_rect,z=1000+Math.round(100*(p[0]+p[1]));
  const pixels=gift?giftPixels:[[-9,-44],[0,-44],[9,-44],[-9,-29],[0,-29],[9,-29],[-9,-8],[0,-8],[9,-8]];
  let blocked=0;
  for(const [a,b] of pixels){
    const u=x+a-l,v=y+b-t;if(u<0||v<0||u>=w||v>=h)continue;
    const k=v*w+u;
    if(depth.readInt32LE(k*4)>z||(gift&&p[0]+p[1]<foot[0]+foot[1]&&mask[k]))blocked++;
  }
  return blocked/pixels.length;
}
const grid=[];
for(let i=206;i<=259;i++)for(let j=87;j<=176;j++){
  const p=[i/20,j/20];
  if(available(p))grid.push(p);
}
function pick(target,accept=()=>true){
  const valid=grid.filter(accept);
  if(!valid.length)throw Error('No reachable mark for '+target);
  return valid.sort((a,b)=>close(a,target)-close(b,target))[0];
}
function lookSafe(p){
  // The actual tree-visit behavior jitters a rectangle. Its entire extent must stay outside the padded crown.
  const rect=[p[0]-.2,p[1]-.15,p[0]+.2,p[1]+.15];
  if(data.obstacles.some(r=>rect[0]<=r[2]+.14&&rect[2]>=r[0]-.14&&rect[1]<=r[3]+.14&&rect[3]>=r[1]-.14))return false;
  return [-.2,-.1,0,.1,.2].every(du=>[-.15,-.075,0,.075,.15].every(dv=>{
    const v=[p[0]+du,p[1]+dv];return card(v).loss<=.15&&propCoverage(v,false)<=.22&&available(v);
  }));
}
const marks={};
marks.look=pick(foot,p=>card(p).loss<.08&&propCoverage(p,false)<.12&&lookSafe(p));
marks.janny=pick(previous.moves.find(m=>m.kind==='janny').to,p=>card(p).loss<.08&&propCoverage(p,false)<.12&&safePair(p,hub));
const gifts=[];
const baseXY=project(foot);
for(const [dx,dy] of [[-25,12],[23,11],[-45,17]]){
  const pts=grid.filter(p=>propCoverage(p,true)<.04&&p[1]>5.30&&close(p,marks.look)>.19&&
    gifts.every(q=>{const a=project(p),b=project(q);return Math.abs(a[0]-b[0])>=20||Math.abs(a[1]-b[1])>=14;}));
  const score=p=>{const [x,y]=project(p);return Math.hypot(x-baseXY[0]-dx,y-baseXY[1]-dy)+
    16*Math.max(0,card(p,24,18).overlap-.32)+(card(p,24,18).front?0:5);};
  pts.sort((a,b)=>score(a)-score(b));if(!pts.length)throw Error('No gift mark');gifts.push(pts[0]);
}
marks.santa=pick([12.83,7.46],p=>propCoverage(p,false)<.12&&card(p).loss<.07&&gifts.every(q=>close(p,q)>.22)&&close(p,marks.look)>.32);
marks.cat=pick([12.55,6.85],p=>card(p).loss<.05&&propCoverage(p,false)<.12&&safePair(p,hub)&&close(p,marks.look)>.31&&close(p,marks.janny)>.30&&close(p,marks.santa)>.28&&gifts.every(q=>close(p,q)>.20));
const origWay=[[12.95,7],[12.95,8.5]];
const newWay=[[11.68,7.30],[11.68,8.52]];
function clawCheck(way){
  const legs=[pair([8.2,6.6],way[0]),...way.slice(1).map((p,i)=>pair(way[i],p)),pair(way.at(-1),claw),pair(way[0],[8,6.6])];
  return {way_in_uv:way,play:claw,legs,valid:legs.every(rs=>rs.every(Boolean))};
}
const oldClaw=clawCheck(origWay),newClaw=clawCheck(newWay);
if(!newClaw.valid)throw Error('Replacement claw route failed');
const moves=[];
for(const [kind,from] of [['cat',[12.55,6.85]],['janny',[11.9,5.6]]]){
  const to=marks[kind],route=leg(to,hub).slice(1,-1);
  if(!route.length)route.push(to.map((v,i)=>+(v/2+hub[i]/2).toFixed(4)));
  moves.push({kind,from,to,route});
}
moves.push({kind:'gnome',from:[12.2,6.1]});
const gnomeDance=[12.6,4.35];if(card(gnomeDance).loss>.15||!available(gnomeDance))moves.push({kind:'gnome',from:gnomeDance});
const occupied=[...Object.values(marks),...gifts];
const standing=data.cards.map((c,index)=>{
  const present=available(c.uv);
  const baseline=!!guestRoute(home,c.uv,{layout:3});
  const rec={...c,index:index+1,reachable:present,reachableWithoutTree:baseline};
  if(index!==4&&(c.covered_fraction>.15||(baseline&&!present))){
    rec.to=pick(c.uv,p=>card(p).loss<.10&&occupied.every(q=>close(p,q)>.25));
    occupied.push(rec.to);rec.replacementRoutes=pair(home,rec.to);
  }
  return rec;
});
// The affected four-card talk ring is stored as one center in the page. Find the
// nearest whole-ring relocation so Claude can retain the choreography and offsets.
const offsets=[[-1,1],[1,-1],[-.95,-.95],[1,1]];
let ring=null;
for(let i=147;i<=226;i++)for(let j=87;j<=155;j++){
  const center=[i/20,j/20],cost=close(center,[11,5.35]);
  if(ring&&cost>=ring.distance)continue;
  const slots=offsets.map(delta=>center.map((value,k)=>+(value+.42*delta[k]).toFixed(3)));
  if(slots.some(p=>card(p).loss>.10||propCoverage(p,false)>.22||!available(p)||occupied.slice(0,7).some(q=>close(q,p)<.32)))continue;
  ring={from:[11,5.35],to:center,distance:cost,slots,coverage:slots.map(p=>card(p).loss),roundTrips:slots.map(p=>pair(home,p))};
}
if(standing.slice(28,32).some(s=>s.covered_fraction>.15)){
  if(!ring)throw Error('No safe full-ring relocation');
  for(let i=0;i<4;i++){standing[28+i].to=ring.slots[i];standing[28+i].replacementRoutes=ring.roundTrips[i];}
}else ring=null;
const seats=data.seats.map(s=>({...s,reachable:available(s.uv),recommendation:
  s.covered_fraction>.25?'drop for coverage':available(s.uv)?'keep':'drop for access'}));
const paths=Object.fromEntries(Object.entries({...marks,...Object.fromEntries(gifts.map((p,i)=>['gift'+(i+1),p]))}).map(([k,p])=>[k,{uv:p,card:card(p,k.startsWith('gift')?24:28,k.startsWith('gift')?18:50),foregroundLoss:propCoverage(p,k.startsWith('gift')),paths:pair(home,p)}]));
const historic={oldSanta:[12.19,6.95],oldLook:[11.68,7.18],bench:[11.9,6.66],claw:[11.76,8.5],queue:[9.3,7.4],ticketOne:[4.85,7.4],ticketTwo:[4.85,6],
 dance1:[11.97,4.14],dance2:[12.36,4.26],dance3:[12.76,4.50],dance4:[12.93,4.18],screen1:[4.8,.55],screen2:[8.2,.55],screen3:[11.2,.55]};
const tree={tree:foot,look:marks.look,santa:marks.santa,gifts,moves,obstacles:data.obstacles};
const wiring={weather:'snow',xmas:{items_pack:'out10xitems',tree},claw:{way_in_uv:newClaw.way_in_uv}};
fs.writeFileSync(path.join(out,'wiring.json'),JSON.stringify(wiring,null,2));
const audit={standing,seats,hangout:ring,marks:paths,claw:{old:oldClaw,replacement:newClaw},npcHub:{cat:pair(marks.cat,hub),janny:pair(marks.janny,hub)},
  gnomeDance:{uv:gnomeDance,card:card(gnomeDance),paths:pair(home,gnomeDance)},historic:Object.fromEntries(Object.entries(historic).map(([k,p])=>[k,pair(home,p)]))};
fs.writeFileSync(path.join(out,'page-audit.json'),JSON.stringify(audit,null,2));
console.log(JSON.stringify({marks,gifts,seats,oldRoute:oldClaw.valid,newRoute:newClaw.valid,moves,standingMoves:standing.filter(x=>x.to)},null,2));
