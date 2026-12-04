import {tab,cmd,url,save,sleep,until} from './walker-audit-cdp.mjs';
import {observe} from './walker-audit-probe.mjs';
const port=18785,pages=await Promise.all([tab(true),tab(true)]);
function monitor(){
  const rows={};
  const gl=a21room().glRoom,draw=gl.draw;let last=0;
  function inspect(state){
    const stage=document.querySelector('#stage').getBoundingClientRect(),k=stage.width/1920;
    const {x:cx,y:cy,z}=state.cam,world={left:stage.left+k*(960-cx*z),top:stage.top+k*(540-cy*z)};
    const service=document.querySelector('[data-ice-serving]');
    if(service && service.checkVisibility({opacityProperty:true,visibilityProperty:true})){
      const r=rows.serviceOverlay??={visible:0,positions:[]};r.visible++;
      const b=service.getBoundingClientRect(),pos=Math.round(b.left)+','+Math.round(b.top)+','+getComputedStyle(service.querySelector('g')).transform;
      if(r.positions.length<100 && !r.positions.includes(pos))r.positions.push(pos);
    }
    for(const w of a21room().walkers.values()){
      if(!(w.alpha>.02)||w.passStage==='outside')continue;
      const tiles=w.bod.querySelectorAll('svg > use.aud-up');
      for(const use of tiles){
        const key=use.getAttribute('href')?.replace('#aud-sheet-','');
        if(!['vendor','ices','serving'].includes(key))continue;
        const t=use.parentNode,m=t.getScreenCTM(),width=+t.getAttribute('width'),height=+t.getAttribute('height');
        if(!m || !width || !height)continue;
        const pts=[[0,0],[width,0],[0,height],[width,height]].map(([x,y])=>new DOMPoint(x,y).matrixTransform(m));
        if(!pts.some(pt=>pt.x>=0&&pt.y>=0&&pt.x<innerWidth&&pt.y<innerHeight))continue;
        const candidates=state.sprites.filter(s=>s.kind===2 && s.alpha>.02 && s.z===w.g.zi);
        const err=Math.min(...candidates.map(s=>Math.max(...s.quad.map(([x,y],i)=>Math.hypot(world.left+k*z*x-pts[i].x,world.top+k*z*y-pts[i].y)))));
        const r=rows[key]??={matched:0,missing:0,max:0,overOne:0,positions:[]};
        if(Number.isFinite(err)){
          r.matched++;r.max=Math.max(r.max,err);if(err>1){r.overOne++;r.first??={key:w.key,alpha:w.alpha,err,cam:state.cam};}
          const pos=Math.round(pts[0].x)+','+Math.round(pts[0].y);
          if(r.positions.length<100 && !r.positions.includes(pos))r.positions.push(pos);
        }else r.missing++;
      }
    }
  }
  gl.draw=function(state){if(performance.now()-last>=95){last=performance.now();inspect(state);}return draw(state);};
  window.a21props=rows;
}
try{
  await Promise.all(pages.map(async(p,i)=>{await p.nav(url(port,'glab=1&sprcheck=1'+(i?'':'&walk=ref')));
    await until(()=>p.ev('window.DD_GLAB?.stats().ready'),'GL lab');await observe(p);await p.ev('('+monitor.toString()+')()');}));
  await cmd(port,'intermission',{minutes:0});
  await cmd(port,'director',{on:false});await cmd(port,'setting',{key:'timedEvents',value:false});await cmd(port,'phase',{value:'seating'});await cmd(port,'wide');
  for(const event of ['aisle-vendor','interval-ices']){
    if(event==='interval-ices')await cmd(port,'intermission',{minutes:5});
    await cmd(port,'runEvent',{event,requestId:'props-'+Date.now()});
    await Promise.all(pages.map(async(p,i)=>{
      await until(()=>p.ev('auditoriumEvents.status().event==='+JSON.stringify(event)),'start '+event,95);
      await until(()=>p.ev('!auditoriumEvents.status().event'),'finish '+event,150);
      save('props-'+(i?'fast':'ref')+'.json',{tiles:await p.ev('a21props'),walk:await p.ev('DD_WALK.stats()'),sprites:await p.ev('DD_SPR.stats()'),errors:p.errors});
    }));
  }
}finally{await Promise.all(pages.map(async p=>{await p.call('Page.close').catch(()=>{});p.close();}));}
