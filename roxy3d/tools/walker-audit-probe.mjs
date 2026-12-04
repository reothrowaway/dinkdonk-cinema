import {readFileSync} from 'node:fs';
import {until} from './walker-audit-cdp.mjs';
// Attach to the original inline script. The breakpoint condition installs a read-only
// view into the room closure, then evaluates to false so the animation never stops.
export async function observe(page){
  const index=readFileSync('auditorium.html','utf8').split(/\r?\n/).findIndex(l=>l.includes('const walkT0 = walkNow'));
  await page.call('Debugger.enable');
  const address=await page.ev('location.href');
  const result=await page.call('Debugger.setBreakpointByUrl',{url:address,lineNumber:index,condition:
    '(window.a21room=()=>({walkers,L,doorShot,lostProperty,hall,show,director,houseOut,glRoom,litterEls,KZ}),false)'});
  await until(()=>page.ev('typeof window.a21room==="function"'),'room audit observer');
  await page.call('Debugger.removeBreakpoint',{breakpointId:result.breakpointId});
  await page.call('Debugger.disable');
  await page.ev('('+sample.toString()+')()');
}
function sample(){
  const prev=new Map(),routes=[],frames={}, weak=[],messages=new Map();
  SB.on('msg',m=>{if(m?.nick)messages.set(m.nick.toLowerCase(),performance.now());});
  Cinema.onRoom(e=>{if(e.t && step.hits)step.hits['room '+e.t]=(step.hits['room '+e.t]||0)+1;});
  let step={},tag='',lastTime=0;
  const uniq=(o,k,v)=>{const a=o[k]??=[];if(a.length<100 && !a.includes(v))a.push(v);};
  function visible(el){
    if(!el.checkVisibility({opacityProperty:true,visibilityProperty:true}))return false;
    const r=el.getBoundingClientRect();return r.width>0&&r.height>0&&r.right>0&&r.bottom>0&&r.left<innerWidth&&r.top<innerHeight;
  }
  const dist=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1],(a[2]-b[2])/60);
  function sampleRoom(){
    const {walkers,doorShot,lostProperty,hall,show,director,houseOut,glRoom,litterEls}=a21room();
    const now=performance.now();
    step.samples++;step.maxGap=Math.max(step.maxGap,lastTime?now-lastTime:0);lastTime=now;
    const hit=k=>{step.hits[k]=(step.hits[k]||0)+1;};
    const stage=document.querySelector('#stage');
    if(stage.classList.contains('glroom'))hit('WebGL');
    const event=window.auditoriumEvents?.status();
    if(event?.event)hit(event.event);
    if(event?.enabled)hit('eventsAuto');
    if(doorShot)uniq(step.values,'door',doorShot.el.style.backgroundPosition || doorShot.el.style.transform);
    if(lostProperty)hit(lostProperty.collected?'glasses collected':'glasses on floor');
    if(hall.cleaning)hit('sweeping');
    if(litterEls.length)uniq(step.values,'litter',litterEls.length);
    uniq(step.values,'phase',show.phase);
    if(director.follow)hit('follow');
    const remember=(sel,css,field)=>{
      const el=document.querySelector(sel);
      if(el && visible(el))uniq(step.values,field,getComputedStyle(el)[css]);
    };
    remember('#names .zz span','opacity','Zzz');remember('#bubbles .bub','opacity','bubble');
    remember('#names .reedu-spark','transform','reeducate');remember('.ps-slide.on','opacity','slide');
    remember('#ps-credits','transform','credits');
    const slides=[...document.querySelectorAll('.ps-slide')];
    uniq(step.values,'slides',slides.findIndex(e=>Number(getComputedStyle(e).opacity)>.6));
    for(const a of document.getAnimations()){
      const el=a.effect?.target;
      if(!el || !a.animationName || !visible(el))continue;
      if(el.closest('#names,#bubbles,#preshow') && a.playState==='running')hit('running '+a.animationName);
    }
    for(const w of walkers.values()){
      if(!w.pos||!w.em)continue;
      step.walkerSamples++;
      for(const el of w.em.querySelectorAll('.emote,.emote *')){
        step.elements++;
        if(getComputedStyle(el).animationPlayState.includes('paused') && visible(el)){
          hit('visible paused CSS');
          if(el.getAnimations().some(a=>a.playState==='paused')){
            step.visiblePaused++;
            if(!step.firstPaused)step.firstPaused={key:w.key,cls:el.className,gl:stage.classList.contains('glroom'),sleep:w.dozing};
          }
        }
        if(el.getAnimations().some(a=>a.playState==='running') && visible(el))hit('visible animation running');
      }
      if(w.usher)hit('usher');if(w.jan)hit('janny');if(w.late&&!w.sitting&&w.sq<.99)hit('duck');
      if(w.lift>0)hit('hop');if(w.dozing)hit('doze');if(w.bub)hit('bubble');if(w.phone?.classList.contains('on'))hit('phone');
      if(w.passStage)hit('pass '+w.passStage);
      if(w.rainbow && visible(w.nm))uniq(step.values,'rainbowColor',getComputedStyle(w.nm).color);
      if(w.reeducating)hit('reeducating');
      if(w.bounce>0)hit('seated reaction');
      if(w.el.classList.contains('sit') && w.phone?.classList.contains('on'))hit('phone on');
      if(w.seen && w.nameWant && w.nm.style.opacity>0)hit('name visible');
      if(w.bod.querySelector('.ice-tray,.vendor-tray,.serve-cup,.ices-tray,.beach-volley-hand') || w.key==='#vendor')hit('event prop carrier');
      if(w.usher || w.jan || w.key==='#vendor')uniq(step.values,w.usher?'usher position':w.jan?'janny position':'vendor position',w.el.style.transform);
      const p=prev.get(w.key);
      if(p?.em && p.em!==w.emName)hit(w.sitting?'seated emote change':'walking emote change');
      if(p?.asleep && !w.dozing)hit('wake');
      if(p?.asleep && !w.dozing && now-(messages.get(w.key)??-Infinity)<1500)hit('wake on chat');
      let trip=p?.trip;
      const guest=!w.usher&&!w.jan&&!w.crew&&!w.passStage;
      if(guest && !w.sitting && (!trip || trip.ended)){
        trip={key:w.key,tag,type:w.leaving?'exit':'arrival',start:now,length:0,idle:0,offRoute:0,wrongDepth:0,door:null};
        routes.push(trip);
      }
      if(trip && !trip.ended){
        if(p?.pos)trip.length+=dist(w.pos,p.pos);
        const moved=p?.pos && dist(w.pos,p.pos)>.0001;
        trip.lastMove=moved?now:(trip.lastMove??now);
        trip.idle=Math.max(trip.idle,now-trip.lastMove);
        if(trip.door===null && w.pos[1]<=15.12)trip.door=now;
        if(!w.sitting && w.path[w.seg+1]){
          const a=w.path[w.seg],b=w.path[w.seg+1];
          const projected=a.map((v,i)=>v+(b[i]-v)*w.t);
          if(dist(w.pos,projected)>.02)trip.offRoute++;
        }
        const [u,v,z]=w.pos;
        const ext=a21room().L.page_layers.spawn;
        const corridor=a21room().L.walk_route.rear_portal_to_cross_aisle[0];
        if(v>14.9 && (Math.abs(u-corridor[0])>1 || v>ext.point[1]+.05) ||
          u<0 || u>17.5 || v<0 || z<0 || z>220)trip.outside=(trip.outside||0)+1;
        if(w.g && Number(w.el.style.zIndex)!==w.g.zi)trip.wrongDepth++;
        const depth=1000+Math.round((u+v+z/a21room().KZ)*100);
        if(Math.abs(depth-Number(w.el.style.zIndex))>0)trip.depthOff=(trip.depthOff||0)+1;
        if(w.sitting){trip.ended=now;trip.end='seat';}
      }
      if(tag.startsWith('atlas') && glRoom){
        const sprite=w.glOut?.find(s=>s.local && !s.kind && s.uv);
        const info=glRoom.emotes.info((w.dozing?'sleep:':'')+w.emName);
        if(info?.frames && (info.frames.length>1 || w.dozing)){
          const id=JSON.stringify([tag,w.key,w.emName,!!w.dozing]);
          const row=frames[id]??={n:info.frames.length,uv:[],samples:0,missing:0};
          if(sprite){uniq(row,'uv',[Math.min(sprite.uv.u0,sprite.uv.u1),sprite.uv.v0].join(','));row.samples++;}
          else row.missing++;
        }
      }
      if(!p && w.wm)weak.push({key:w.key,ref:new WeakRef(w.wm)});
      prev.set(w.key,{pos:[...w.pos],em:w.emName,asleep:w.dozing,trip});
    }
    for(const [key,p] of prev)if(!walkers.has(key)){
      if(p.trip && !p.trip.ended){p.trip.ended=now;p.trip.end=houseOut?'removed during exit':'removed';}
      prev.delete(key);
    }
  }
  function begin(label){tag=label;lastTime=0;step={start:DD_WALK.stats(),samples:0,walkerSamples:0,elements:0,maxGap:0,visiblePaused:0,hits:{},values:{}};}
  begin('warm');
  setInterval(sampleRoom,100);
  window.a21={begin,end:()=>({...step,end:DD_WALK.stats()}),routes,frames,
    weak:()=>({observed:weak.length,cleared:weak.filter(r=>!r.ref.deref()).length})};
}
