// The incident API supplies SVG roots in local pixels relative to the stage
// position of a prop or guest. Decode only changed drawings. Swap the image
// with its own viewBox, never the bounds of the next animation frame.
export function eventArt(world,gl,upload){
  const entries=new Map(),serializer=new XMLSerializer();
  const actorLists=new WeakMap(),portraits=new Map();
  function drawings(el){
    let list=actorLists.get(el);
    if(!list){
      list=el.querySelectorAll(':scope > svg');
      actorLists.set(el,list);
    }
    return list;
  }
  // Body SVGs can be installed and removed in the middle of an incident.
  new MutationObserver(changes=>{
    for(const change of changes){
      const el=change.target;
      actorLists.delete(el);
    }
  }).observe(world,{childList:true,subtree:true});
  function record(svg){
    const e={dirty:true,next:0,texture:{},onFloor:!!svg.querySelector('#ev-hole-halo'),
      doorway:svg.querySelector('[data-infinity-doorway]'),observer:new MutationObserver(()=>{
      e.dirty=true;
    })};
    e.observer.observe(svg,{attributes:true,childList:true,subtree:true,characterData:true});
    entries.set(svg,e);
    return e;
  }
  function update(svg,e){
    if(e.image?.complete){
      if(e.image.naturalWidth){
        upload(e.texture,e.image);
        e.box=e.pending;
        e.portraits=e.nextPortraits;
      }
      e.image=null;
    }
    const now=performance.now();
    if(!e.dirty||e.image||now<e.next)return;
    e.next=now+100;
    // The shutter can replace portraits in the same tick, before the
    // mutation callback. Pair this frame's nodes with this frame's clone.
    const nodes=svg.querySelectorAll('foreignObject');
    const next=[];
    for(const node of nodes){
      const m=node.getCTM();
      if(m)next.push({node,m,opacity:Number(node.closest('[opacity]')?.getAttribute('opacity')??1)});
    }
    e.dirty=false;
    const rect=svg.getBBox();
    if(!(rect.width&&rect.height)){e.box=null;return;}
    const x=Math.floor(rect.x)-5,y=Math.floor(rect.y)-5;
    const w=Math.ceil(rect.width)+10,h=Math.ceil(rect.height)+10;
    const k=Math.min(3,3072/Math.max(w,h));
    const copy=svg.cloneNode(true);
    copy.removeAttribute('style');
    copy.setAttribute('viewBox',[x,y,w,h].join(' '));
    copy.setAttribute('width',Math.ceil(k*w));
    copy.setAttribute('height',Math.ceil(k*h));
    // HTML emote clones cannot go through an SVG canvas. Keep their local
    // transforms and draw the original animated atlas frame at that spot.
    for(const node of copy.querySelectorAll('foreignObject'))node.remove();
    // The print clip is defined on a different SVG. The bulbs and both
    // captured poses already fit inside the dark area of the paper.
    for(const g of copy.querySelectorAll('g[clip-path*="marquee-portrait"]'))g.removeAttribute('clip-path');
    e.nextPortraits=next;
    e.pending={x,y,w,h};
    e.image=new Image();
    e.image.src='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(serializer.serializeToString(copy));
  }
  return (queue,actors,whole)=>{
    for(const [svg,e] of entries)if(!svg.isConnected){
      e.observer.disconnect();entries.delete(svg);
      if(e.texture.handle)gl.deleteTexture(e.texture.handle);
    }
    const root=world.querySelector(':scope > svg[data-cinema-incident]');
    portraits.clear();
    if(!root)return;
    for(const a of actors)if(a.em&&!a.gone){
      const key=a.em.className+'|'+a.em.dataset.w;
      if(!portraits.has(key))portraits.set(key,a);
    }
    function put(svg,guest){
      if(svg.style.visibility==='hidden'||svg.style.display==='none')return;
      const e=entries.get(svg)||record(svg);
      update(svg,e);
      const left=parseFloat(svg.style.left)||0,top=parseFloat(svg.style.top)||0;
      const x=guest?.x??left,y=guest?.y??top,anchor=[x,y];
      const z=guest?guest.z+1:Number(svg.style.zIndex)||0;
      const glyph=svg.hasAttribute('data-glyph-carrier');
      const print=guest?.glRole==='marquee-photo';
      const tx=guest?x+left-(print?20:0):x;
      const ty=guest?y+top-guest.lift-(glyph?16:print?12:0):y;
      const stand=guest?.stand||0;
      // Screen 3 is on v=0. Its echo art follows the wall rather than
      // crossing the middle of the doorway as a camera-facing card.
      const wall=e.doorway?.dataset.infinityDoorway==='screen_3' ? .025 : 0;
      if(e.box)queue.push({texture:e.texture.handle,uv:whole,x:e.box.x+tx,y:e.box.y+ty,w:e.box.w,h:e.box.h,
        anchor,stand,z,wall,glFeatured:guest?.glFeatured,onFloor:e.onFloor,alpha:svg.style.opacity===''?1:Number(svg.style.opacity)});
      let tile=0;
      for(const {node,m,opacity} of e.portraits||[]){
        const child=node.firstElementChild;
        const still=child instanceof HTMLCanvasElement;
        const actor=still ? guest?.glPrint?.[tile++] : child&&portraits.get(child.className+'|'+child.dataset.w);
        if(!actor||!m)continue;
        if(!opacity)continue;
        queue.push({portrait:actor,x:node.x.baseVal.value,y:node.y.baseVal.value,w:node.width.baseVal.value,h:node.height.baseVal.value,
          anchor,stand,z:z+1,glFeatured:guest?.glFeatured,alpha:opacity,wall:wall?wall+.001:0,pose:{x:tx+m.e,y:ty+m.f,
            c:m.a/Math.hypot(m.a,m.b)||1,s:m.b/Math.hypot(m.a,m.b)||0,sx:Math.hypot(m.a,m.b),sy:Math.hypot(m.c,m.d)}});
      }
    }
    for(const svg of world.querySelectorAll(':scope > svg'))if(svg===root||svg.style.overflow==='visible'&&svg.style.zIndex)put(svg);
    for(const w of actors)if(w.el&&!w.gone){
      for(const svg of drawings(w.el))put(svg,w);
      if(w.bod)for(const svg of drawings(w.bod))put(svg,w);
    }
  };
}
