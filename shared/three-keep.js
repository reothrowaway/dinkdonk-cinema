// The lobby at rest (perf, 23 Dec 2026). Most of what the wide shot shows never changes: walls, counters, carpet, roofs, the
// buildings behind. Only the sidewalk side, the street, the big sign's bulbs, the poster bulbs and a few tubes flicker, and
// people, cars and snow move. While the camera rests on the wide shot, the triangles nothing can change are drawn once into a
// picture of their own, four samples a pixel and depth included. Every frame starts from a copy of it, and everything else
// is drawn on top as before. Any change of camera, size, storm, visible parts or materials draws it again, and so do five seconds.
// ?keep=0 = everything drawn every frame. About 270 MB more graphics memory at 2560x1440.
import * as T from 'three';
import {candidates} from './three-cut.js';

// Where the light can change (three-lights.js): a triangle that touches one of these boxes is drawn every frame.
// Widen or add a box when a flickering light gets a new place: [x from, to, y from, to, z from, to].
const FAR=1e9;
const LIVE=[
  [-FAR,FAR,-FAR,FAR,7.2,FAR],         // the entrance, the sidewalk, the street and what stands there
  [4.9,6.4,-FAR,FAR,3.1,4.4],          // the glow of the TV
  [3.4,12.9,3.4,6.1,-.75,-.45],        // the bulbs round the cinema's sign
  [5.3,14,-FAR,1.65,.04,.22]           // the bulbs round the posters
];

export function keepStill({renderer,scene,root,lost,prime}){
  const LAYER=1;
  const base=new T.WebGLRenderTarget(1,1,{type:T.HalfFloatType,samples:4,resolveDepthBuffer:false,generateMipmaps:false});
  const splits=new Map();   // geometry -> {still, live}, either may be null
  const was=[];
  let list=null,same=0,drawn=false,drawnAt=0,busy=false,off=false,checked=false,length=0;

  function split(o,g){
    const p=g.attributes.position,ix=g.index.array,n=ix.length,at=new Float32Array(p.count*3),v=new T.Vector3();
    for(let i=0;i<p.count;i++){v.fromBufferAttribute(p,i).applyMatrix4(o.matrixWorld);at[3*i]=v.x;at[3*i+1]=v.y;at[3*i+2]=v.z;}
    const live=new Uint8Array(n/3);
    let count=0;
    for(let t=0;t<n;t+=3){
      const a=3*ix[t],b=3*ix[t+1],c=3*ix[t+2];
      const x0=Math.min(at[a],at[b],at[c]),x1=Math.max(at[a],at[b],at[c]),y0=Math.min(at[a+1],at[b+1],at[c+1]),
        y1=Math.max(at[a+1],at[b+1],at[c+1]),z0=Math.min(at[a+2],at[b+2],at[c+2]),z1=Math.max(at[a+2],at[b+2],at[c+2]);
      for(const k of LIVE)if(x1>k[0]&&x0<k[1]&&y1>k[2]&&y0<k[3]&&z1>k[4]&&z0<k[5]){live[t/3]=1;count++;break;}
    }
    const pick=want=>{
      const size=want?count:n/3-count;
      if(!size)return null;
      const out=new ix.constructor(size*3);
      let k=0;
      for(let t=0;t<n;t+=3)if(live[t/3]===want){out[k++]=ix[t];out[k++]=ix[t+1];out[k++]=ix[t+2];}
      const part=new T.BufferGeometry();
      for(const [name,a] of Object.entries(g.attributes))part.setAttribute(name,a);
      part.setIndex(new T.BufferAttribute(out,1));
      part.boundingBox=g.boundingBox;part.boundingSphere=g.boundingSphere;
      return part;
    };
    return {still:pick(0),live:pick(1)};
  }
  // One mesh a frame, in the background. The resting room has its geometry from three-cut.js by then.
  async function prepare(){
    busy=true;
    try{
      for(const o of list){
        const g=o.geometry;
        if(splits.has(g))continue;
        const parts=split(o,g);
        await prime([parts.still,parts.live].filter(Boolean).map(x=>[o,x]));
        if(lost())return;
        splits.set(g,parts);
      }
    }catch(error){off=true;console.warn('[three-keep] lobby drawn in full:',error.message);}
    finally{busy=false;}
  }
  const shown=o=>{for(;o;o=o.parent)if(!o.visible)return false;return true;};
  // The room as it is now, compared with the frame before. False too while a part has no split yet.
  function settled(camera,values){
    let n=0,equal=true,ready=true;
    const put=v=>{if(was[n]!==v){was[n]=v;equal=false;}n++;};
    put(renderer.domElement.width);put(renderer.domElement.height);
    for(const v of values)put(v);
    for(const m of [camera.projectionMatrix,camera.matrixWorld])for(const v of m.elements)put(v);
    for(const o of list){
      const m=o.material,e=o.matrixWorld.elements;
      put(o.geometry.id);put(shown(o));put(m.id);put(m.version);put(m.visible);put(m.opacity);put(m.transparent);
      put(m.uniforms.alpha?.value);put(e[0]);put(e[12]);put(e[13]);put(e[14]);
      if(!splits.has(o.geometry))ready=false;
    }
    if(n!==length){length=n;equal=false;}
    same=equal?same+1:0;
    if(!equal)drawn=false;
    if(!ready&&!busy&&same>10)prepare();
    return ready&&same>3;
  }
  function copy(target){
    const from=renderer.properties.get(base).__webglMultisampledFramebuffer,to=renderer.properties.get(target).__webglMultisampledFramebuffer;
    if(!from||!to)return false;
    const gl=renderer.getContext(),{width:w,height:h}=target;
    renderer.setRenderTarget(null);
    gl.bindFramebuffer(gl.READ_FRAMEBUFFER,from);gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER,to);
    gl.blitFramebuffer(0,0,w,h,0,0,w,h,gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT,gl.NEAREST);
    gl.bindFramebuffer(gl.FRAMEBUFFER,null);
    if(!checked){checked=true;if(gl.getError()!==gl.NO_ERROR)return false;}
    return true;
  }
  // Draws the scene into the pass's target, or answers false: then the caller draws it as always.
  function render(camera,target){
    const mine=[];
    const now=performance.now(),mask=camera.layers.mask,clear=renderer.autoClear;
    for(const o of list){
      const parts=splits.get(o.geometry);
      mine.push([o,o.geometry,parts]);
    }
    try{
      if(!drawn||now-drawnAt>5000||base.width!==target.width||base.height!==target.height){
        base.setSize(target.width,target.height);
        for(const [o,,parts] of mine)if(parts.still){o.geometry=parts.still;o.layers.enable(LAYER);}
        const lights=[];
        scene.traverse(o=>{if(o.isLight){lights.push([o,o.layers.mask]);o.layers.enable(LAYER);}});   // (the same programs as always)
        camera.layers.set(LAYER);
        renderer.setRenderTarget(base);renderer.render(scene,camera);
        camera.layers.mask=mask;
        for(const [o,m] of lights)o.layers.mask=m;
        for(const [o] of mine)o.layers.disable(LAYER);
        drawn=true;drawnAt=now;
      }
      if(!copy(target)){off=true;console.warn('[three-keep] no copy of the still room, drawn in full');return false;}
      for(const [o,,parts] of mine){if(parts.live)o.geometry=parts.live;else o.layers.disable(0);}
      renderer.autoClear=false;
      renderer.setRenderTarget(target);renderer.render(scene,camera);
      return true;
    }finally{
      renderer.autoClear=clear;camera.layers.mask=mask;
      for(const [o,g] of mine){o.geometry=g;o.layers.enable(0);o.layers.disable(LAYER);}
      if(off)renderer.setRenderTarget(target);
    }
  }
  return {
    // resting: the camera is on the wide shot and nothing special is going on. The answer goes to the pass as draw.under.
    under(resting,camera,values){
      if(off||!resting){same=0;drawn=false;return null;}
      list??=candidates(root,'lobby').filter(o=>!o.material.uniforms.fixture?.value);
      return settled(camera,values())?render:null;
    },
    get state(){return off?'off':drawn?'on':busy?'preparing':'waiting';},
    get parts(){return splits.size;}
  };
}
