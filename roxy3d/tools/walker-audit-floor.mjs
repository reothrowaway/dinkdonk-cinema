import {tab,cmd,url,save,sleep} from './walker-audit-cdp.mjs';
import {observe} from './walker-audit-probe.mjs';
// An independent floor mask from the Blender layout, separate from w.path.
// Both clients receive the same real-room commands and seat assignments.
const port=18783,pages=await Promise.all([tab(true),tab(true)]);
async function install(){
  const l=await(await fetch('roxy3d/qa11/cinema_layout_15.json')).json();
  const lines=[],counts={arrival:{},exit:{}},errors=[];
  const line=(a,b)=>lines.push([a,b]);
  const portal=l.walk_route.rear_portal_to_cross_aisle;
  portal.slice(1).forEach((b,i)=>line(portal[i],b));
  const cross=portal.at(-1),stairs=l.stairs.treads_v0_v1_zpx_world;
  for(const u of l.stairs.u_ranges.map(([a,b])=>(a+b)/2)){
    const first=[u,cross[1],cross[2]];
    line(cross,first);
    for(const row of l.rows){
      const leg=row.v-.45,z=row.floor_zpx_world;
      let a=first;
      for(const [v0,v1,h] of stairs){
        const mid=(v0+v1)/2;if(mid>leg)break;
        const b=[u,mid,h];line(a,b);a=b;
      }
      const b=[u,leg,z];line(a,b);
      line([Math.min(...row.seat_u,u),leg,z],[Math.max(...row.seat_u,u),leg,z]);
    }
  }
  function near(p,[a,b]){
    const d=b.map((v,i)=>(v-a[i])/(i===2?60:1)),q=p.map((v,i)=>(v-a[i])/(i===2?60:1));
    const t=Math.max(0,Math.min(1,d.reduce((s,v,i)=>s+v*q[i],0)/(d.reduce((s,v)=>s+v*v,0)||1)));
    return d.reduce((s,v,i)=>s+(t*v-q[i])**2,0)<.025**2;
  }
  setInterval(()=>{for(const w of a21room().walkers.values()){
    if(w.jan||w.usher||w.crew||w.sitting||w.passStage||!w.seat)continue;
    const phase=w.leaving?'exit':'arrival';
    const record=counts[phase][w.key]??={samples:0,bad:0};record.samples++;
    if(!lines.some(seg=>near(w.pos,seg))){record.bad++;if(errors.length<8)errors.push([phase,w.key,[...w.pos]]);}
  }},100);
  window.floorReport=()=>({counts,errors,lines:lines.length,stairs:l.stairs.u_ranges});
}
try{
  await cmd(port,'phase',{value:'seating'});await cmd(port,'director',{on:false});
  await Promise.all(pages.map(async(p,i)=>{await p.nav(url(port,i?'':'walk=ref'));await observe(p);await p.ev('('+install.toString()+')()');}));
  await cmd(port,'reset');await sleep(85000);await cmd(port,'houseOut',{on:true});await sleep(110000);
  for(const [i,p] of pages.entries())save('floor-'+(i?'fast':'ref')+'.json',{...await p.ev('floorReport()'),errorsPage:p.errors});
}finally{await Promise.all(pages.map(async p=>{await p.call('Page.close').catch(()=>{});p.close();}));}
