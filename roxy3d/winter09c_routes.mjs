// Validate both directions using the page's router, and serialize its editable mark overrides.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const art=path.dirname(fileURLToPath(import.meta.url));
const work=path.join(art,'xmas/rev09/layout09c');
const read=f=>JSON.parse(fs.readFileSync(path.join(art,f)));
const source=fs.readFileSync(path.resolve(art,'../concepts/cinema-mods/guest-routes.js'));
const {guestRoute}=await import('data:text/javascript;base64,'+source.toString('base64'));
const {obstacles}=read('xmas/rev09/layout09c/footprint.json');
const old=read('out10x/manifest.json').xmas.tree;
const historic=read('xmas/tree06/page-audit.json');
const depth=fs.readFileSync(path.join(work,'tree-z.bin'));
const anchors={layout:3,obstacles},home=[9.5,9.45],hub=[8.6,6.6];
const clean=p=>p.map(x=>Math.round(x*100000)/100000);
const eq=(a,b)=>a&&b&&Math.hypot(a[0]-b[0],a[1]-b[1])<1e-5;
function covered([u,v]) {
  const x=Math.round(900+60*(u-v)),y=Math.round(350+30*(u+v)),z=1000+Math.round(100*(u+v));
  let count=0;
  for(let j=y-50;j<y;j++)for(let i=x-14;i<x+14;i++)if(depth.readUInt16LE(2*(1920*j+i))>z)count++;
  return count;
}
const checks={},moves=[],failed=[];
function pair(a,b) {
  const f=guestRoute(a,b,anchors),r=guestRoute(b,a,anchors);
  return f&&r&&eq(f[0],a)&&eq(r[0],b)&&eq(f.at(-1),b)&&eq(r.at(-1),a)?[f,r]:null;
}
function test(label,a,b) {
  const paths=pair(a,b);
  if(!paths)failed.push(label);
  checks[label]={a,b,paths};
  return paths;
}
function move(kind,from,to,extra={}){moves.push({kind,from:clean(from),to:clean(to),...extra});}
const foot=[10,6.08],look=[11.89,5.55],santa=[11.57,5.83];
const gifts=[[11.03,4.99],[11.52,5.17],[11.40,5.53]];
move('treeFoot',old.tree,foot);move('treeLook',old.look,look);move('santaDelivery',old.santa,santa);
gifts.forEach((p,i)=>move('giftMark',old.gifts[i],p,{index:i}));
move('wetFloorSign',[10.2,6.4],[10.96,8.36]);
const queueEntry=[9.55,7.44];
move('queueEntry',[9.3,7.4],queueEntry);
test('queue mouth',home,queueEntry);
const slots=historic.standing.slice(10,24).map((s,i)=>i<7?clean([5.47+i*.57,7.4]):s.uv);
slots.forEach((s,i)=>{
  const was=historic.standing[10+i].uv;
  if(!eq(s,was))move('queueSlot',was,s,{index:i});
  test('queue entry to '+i,queueEntry,s);
  if(i)test('queue advancement '+i,s,slots[i-1]);
});
for(const [i,p] of [[4.85,7.4],[4.85,6.0]].entries())test('ticket window '+i,slots[0],p);
const snack=[];
for(const [reg,u] of [6.6,8.2,9.8].entries()){
  const line=[];
  for(let i=0;i<3;i++){
    const from=clean([u+(i?(i%2?.18:-.18):0),5.05+.6*i]);
    const to=reg===2?[[10.80,4.78],[11.43,4.80],[11.93,5.06]][i]:from;
    if(!eq(from,to))move('snackSlot',from,to,{register:reg,index:i});
    test('snack '+reg+'/'+i,home,to);
    if(i)test('snack advancement '+reg+'/'+i,to,line[i-1]);
    line.push(to);
  }
  snack.push(line);
}
const seat=[11.9,6.66],benchWay=[11.50,7.01];
move('bench',seat,seat,{route:pair(home,benchWay)[0].slice(1)});
test('bench approach',home,benchWay);test('bench seat',benchWay,seat);
test('public bench end',home,[11.76,8.50]);
move('gnome',[12.2,6.1],[12.2,6.1]);
for(const [from,to] of [[[10.6,5.6],[11.78,5.31]],[[9.2,5.6],[8.46,5.70]]]){
  move('gnome',from,to);test('gnome floor '+from,home,to);
}
test('look',home,look);test('Santa',home,santa);
for(let i=-2;i<=2;i++)for(let j=-2;j<=2;j++)test('look jitter '+i+','+j,home,clean([look[0]+i*.10,look[1]+j*.075]));
gifts.forEach((p,i)=>{test('delivery '+i,santa,p);test('gift access '+i,home,p);});
const wayIn=[[11.47,7.30],[11.68,8.52]],claw=[12.32,8.50];
const lead=[5.59,6.69];
move('clawLead',[8.2,6.6],lead,{return_to:[8.0,6.6]});
test('claw return from lead to lane',lead,[8.0,6.6]);
const trip=[[5.2,6.6],lead,[5.59,7.31],...wayIn,claw];
const way=[];
for(let i=1;i<trip.length;i++){
  const leg=test('claw leg '+i,trip[i-1],trip[i]);
  if(leg&&i>=2)way.push(...leg[0].slice(1,i===trip.length-1?-1:undefined));
}
for(const [i,p] of [[4.8,.55],[8.2,.55],[11.2,.55],[4.5,4.6],[4.9,4.6],[4.64,4.95],[5.6,5.0],[5.9,5.45]].entries())test('doors and usher '+i,home,p);
move('gateSlot',[4.55,4.95],[4.64,4.95],{index:1});
const npcs={
  cat:[[[6.2,8.45],[6.2,8.45]],[[12.55,6.85],[12.54,6.92]],[[10.5,7.9],[10.53,7.89]]],
  janny:[[[7,6.2],[7,6.2]],[[10.2,7.0],[10.13,7.43]],[[6.7,8.35],[6.7,8.35]],[[11.9,5.6],[12.31,5.60]]]
};
for(const [kind,rows] of Object.entries(npcs))for(const [from,to] of rows){
  const leg=test(kind+' via hub '+from,to,hub);
  if(leg){
    // npcRoute walks straight segments. Store every corner in spot-to-hub order.
    move(kind,from,to,{route:leg[0].length>2 ? leg[0].slice(1,-1) : [hub]});
    const chain=leg[0];
    for(let i=1;i<chain.length;i++){
      const seg=pair(chain[i-1],chain[i]);
      if(!seg||seg.some(p=>p.length>2))failed.push(kind+' invalid stored route '+from);
    }
  }
}
const offsets=[[-1,1],[1,-1],[-.95,-.95],[1,1]];
const third=[5.90,8.37];
const members=c=>offsets.map(([x,y])=>{
  const radius=eq(c,third) ? .27 : .42;
  return clean([c[0]+radius*x,c[1]+radius*y]);
});
const occupied=[...slots,...snack.flat(),...Object.values(npcs).flat().map(r=>r[1]),look,santa,...gifts,seat,claw];
function groupNear(prefer){
  let best=null,score=Infinity;
  for(let x=5.1;x<=12.55;x+=.10)for(let y=5.0;y<=8.4;y+=.10){
    const c=clean([x,y]),pts=members(c),cost=Math.hypot(c[0]-prefer[0],c[1]-prefer[1]);
    if(cost>=score||pts.some(p=>occupied.some(q=>Math.hypot(p[0]-q[0],p[1]-q[1])<.31)||covered(p)>110))continue;
    if(pts.every(p=>pair(home,p))){best=c;score=cost;}
  }
  if(!best)throw Error('No clear talk group');
  occupied.push(...members(best));return best;
}
const centers=[groupNear([11.30,7.33]),groupNear([7.18,5.91]),third];
const originals=[[10.8,7.2],[11,5.35],[5.9,8.35]];
centers.forEach((c,i)=>move('hangout',originals[i],c,{index:i,radius:i===2 ? .27 : .42}));
const standing=historic.standing.map(s=>{
  const id=s.index;
  let to=s.uv;
  if(id>=11&&id<=24)to=slots[id-11];
  if(id>=25)to=members(centers[Math.floor((id-25)/4)])[(id-25)%4];
  if(id>=25&&!eq(to,s.uv))move('standing',s.uv,to,{index:id,group:Math.floor((id-25)/4),member:(id-25)%4});
  const paths=pair(home,to);
  if(id>2&&!paths)failed.push('standing '+id);
  if(id<=2&&paths)failed.push('cashier behind desk '+id);
  return {id,from:s.uv,to,path:paths,tree_pixels:covered(to),role:id<=2?'staff behind counter':'public'};
});
for(let i=0;i<centers.length;i++)members(centers[i]).forEach((p,j)=>test('hangout '+i+'/'+j,home,p));
const cardPixels={benchGnome:covered([12.2,6.1]),bench:covered(seat),Santa:covered(santa),look:covered(look)};
for(const [i,p] of [[12.6,4.35],[8.0,1.2]].entries())test('dance and corridor gnome '+i,home,p);
// A gnome can sit on the door-swing footprint as set dressing. It never walks.
cardPixels.doorGnome=covered([10.55,8.45]);
if(standing.some(s=>s.tree_pixels)||Object.values(cardPixels).some(n=>n>0))failed.push('tree covers a reserved card');
const tree={tree:foot,look,santa,gifts,obstacles,moves};
const result={tree,claw:{way_in_uv:way},standing,cardPixels,checks,centers,queue:slots,snack,failed};
fs.writeFileSync(path.join(work,'routes.json'),JSON.stringify(result,null,2));
console.log(JSON.stringify({checks:Object.keys(checks).length,failed,centers,way,covered:standing.filter(s=>s.tree_pixels>100).map(s=>[s.id,s.tree_pixels])}));
if(failed.length)process.exitCode=1;
