// Job 47. Reuse the live atlas, pose, attachment and timing conventions.
// The actual quads share Three's framebuffer and depth attachment.
import * as T from 'three';
import {floor} from './three-model.js';
import {createLobbyAtlas} from './gl-lobby-emotes.js';
import {createScenery} from './three-scenery.js';

export async function createLobbyWorld({room,art,world,camEl,lights,attach,held,grip,fail,scene}){
  const {renderer,camera,controls}=room;
  const gl=renderer.getContext(),canvas=renderer.domElement,images=new Map();
  renderer.resetState();
  const vao=gl.createVertexArray();
  gl.bindVertexArray(vao);
  const program=gl.createProgram();
  function shader(kind,src){
    const s=gl.createShader(kind);
    gl.shaderSource(s,src);gl.compileShader(s);
    if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));
    gl.attachShader(program,s);
  }
  shader(gl.VERTEX_SHADER,`#version 300 es
    layout(location=0) in vec2 point;
    layout(location=1) in vec2 uv;
    layout(location=2) in vec4 layer;
    layout(location=3) in vec3 tint;
    layout(location=4) in vec3 add;
    layout(location=5) in vec3 anchor;
    layout(location=6) in vec2 origin;
    uniform mat4 viewProjection;
    uniform vec3 right;
    uniform vec3 crop;
    uniform float lens;
    flat out vec3 gain, offsetRGB;
    out vec2 sampleAt;
    flat out vec4 item;
    void main(){
      sampleAt=uv; item=layer;
      gain=tint; offsetRGB=add;
      vec2 d=point-origin;
      vec3 pos=anchor+right*(d.x/84.852814)+vec3(0.,-d.y/73.484692,0.);
      if(layer.w==1.)pos=anchor+vec3(d.x/120.+d.y/60.,0.,d.y/60.-d.x/120.);
      if(layer.w==3.){
        // Undo the half-pixel slope of the isometric lane. Under a
        // perspective lens rotate the long side towards the camera.
        vec3 axis=mix(vec3(1.,0.,0.),right,lens);
        pos=anchor+axis*(d.x/60.)+vec3(0.,(.5*d.x-d.y)/73.484692,0.);
      }
      gl_Position=viewProjection*vec4(pos,1.);
      // Job 48 surfaces still painted in room coordinates only.
      if(layer.w==2.)gl_Position=vec4((point-crop.xy)*crop.z/vec2(960.,-540.),-1.,1.);
    }`);
  const units=[2,3,4,5,6,7,8,9];
  shader(gl.FRAGMENT_SHADER,`#version 300 es
    precision highp float;
    uniform sampler2D faces, props, moving[${units.length}];
    in vec2 sampleAt;
    flat in vec4 item;
    flat in vec3 gain, offsetRGB;
    out vec4 color;
    vec4 scenery(int slot,vec2 uv){
      ${units.map((_,i)=>'if(slot=='+i+')return texture(moving['+i+'],uv);').join('\n      ')}
      return vec4(0.);
    }
    void main(){
      vec2 p=sampleAt*2.-1.;
      vec4 c=item.y<.5 ? texture(faces,sampleAt) : item.y<1.5 ?
        vec4(0.,0.,0.,.55*max(0.,1.-length(p))) : item.y<2.5 ? texture(props,sampleAt) : scenery((int(item.y)-3)%${units.length},sampleAt);
      c.rgb=clamp(c.rgb*gain+offsetRGB*c.a,vec3(0.),vec3(c.a));
      if(c.a*item.z<.002)discard;
      if(item.y>${units.length+2.5})c.a=0.;
      color=c*item.z;
    }`);
  gl.linkProgram(program);
  if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program));
  gl.useProgram(program);
  const loc=n=>gl.getUniformLocation(program,n);
  const lens=loc('lens'),vp=loc('viewProjection'),right=loc('right'),crop=loc('crop');
  gl.uniform1i(loc('faces'),0);gl.uniform1i(loc('props'),1);
  gl.uniform1iv(loc('moving[0]'),units);
  const stride=19, buffer=gl.createBuffer(), vertices=new Float32Array(4096*4*stride);
  const indices=new Uint16Array(4096*6);
  for(let i=0;i<4096;i++){
    const v=i*4;
    indices.set([v,v+1,v+2,v+2,v+1,v+3],i*6);
  }
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,gl.createBuffer());
  gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,indices,gl.STATIC_DRAW);
  gl.bindBuffer(gl.ARRAY_BUFFER,buffer);
  for(const [i,n,offset] of [[0,2,0],[1,2,8],[2,4,16],[3,3,32],[4,3,44],[5,3,56],[6,2,68]]){
    gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,n,gl.FLOAT,false,stride*4,offset);
  }
  // The lobby atlas has no evict operation. Rebuild only the current cast before
  // the sheet fills. Never reuse UVs across textures or drop a pending upload.
  function bank(){
    return {atlas:createLobbyAtlas(gl,{cellH:128,tag:'lobby2'}),keys:new Set()};
  }
  let active=bank(),atlas=active.atlas,warming=null,retired=null,cycles=0;
  let nextRepack=3000;
  function busy(b){
    for(const key of b.keys)if(b.atlas.info(key)==='pending')return true;
    return false;
  }
  function repack(actors,cam){
    // Avoid allocating or switching a 4096² texture during camera travel.
    // Keep headroom for incoming chat during a long tracking shot.
    const moving=Math.abs(cam.vz)>.01||Math.abs(cam.vx)+Math.abs(cam.vy)>3;
    if(retired&&!busy(retired)){
      gl.deleteTexture(retired.atlas.tex);
      retired=null;
    }
    if(moving&&atlas.stats().used<3600)return;
    if(!warming){
      if(retired||atlas.stats().used<nextRepack)return;
      warming=bank();
      warming.keys.add('NiceMeMe');
      warming.atlas.ensure('NiceMeMe');
    }
    for(const w of actors)if(!w.gone&&w.emName)faceFor(w,warming);
    if(busy(warming))return;
    warming.atlas.flushMips();
    if(warming.atlas.stats().full)throw Error('active cast exceeds atlas');
    retired=active;
    active=warming;warming=null;atlas=active.atlas;cycles++;
    nextRepack=Math.max(3000,Math.min(3800,atlas.stats().used+512));
    for(const w of actors)w.glPrevious=null;
  }

  async function bitmap(url){
    const r=await fetch(url);
    if(!r.ok)throw Error(url);
    return createImageBitmap(await r.blob(),{premultiplyAlpha:'none',colorSpaceConversion:'none'});
  }
  let fixtureBytes=0;
  async function loadProps(){
    const sprites=[];
    const extra=[...Object.values(art.items),...['open','wet','fold','inside_out'].flatMap(k=>Object.values(art.umbrella?.[k]||{}))];
    for(const spec of extra){
      const s={pack:scene.pack,file:spec.file_2x,w:spec.w||spec.frame_width,h:spec.h||spec.frame_height,spec};
      sprites.push(s);
      images.set(spec,s);
    }
    sprites.sort((a,b)=>b.h*(b.spec?.rows||1)-a.h*(a.spec?.rows||1));
    const size=4096, sheet=new OffscreenCanvas(size,size), ctx=sheet.getContext('2d');
    let x=2,y=2,row=0;
    for(const s of sprites){
      const b=await bitmap('roxy3d/'+s.pack+'/'+s.file);
      if(x+b.width+2>size){y+=row+4;row=0;x=2}
      if(y+b.height+2>size)throw Error('fixture atlas overflow');
      ctx.drawImage(b,x,y);
      s.uv={u0:x/size,v0:y/size,u1:(x+b.width)/size,v1:(y+b.height)/size};
      x+=b.width+4;row=Math.max(row,b.height);b.close();
    }
    // Retain full native pixels but don't allocate the empty bottom rows.
    const height=y+row+2,trimmed=new OffscreenCanvas(size,height);
    trimmed.getContext('2d').drawImage(sheet,0,0);
    for(const s of sprites){s.uv.v0*=size/height;s.uv.v1*=size/height}
    fixtureBytes=4*size*height;
    sheet.width=sheet.height=1;
    const props=gl.createTexture();
    gl.activeTexture(gl.TEXTURE1);
    gl.bindTexture(gl.TEXTURE_2D,props);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,true);
    gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,trimmed);
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);
    gl.activeTexture(gl.TEXTURE0);
    return props;
  }
  const props=await loadProps();
  const scenery=await createScenery(gl,scene,fail);
  const white=[1,1,1],unit={u0:0,v0:0,u1:1,v1:1},corners=[0,1,2,3];
  let n=0,ready=0,waiting=0,people=0,view,stamp,base,ground,overlay,vehicle;
  function quad(x,y,w,h,uv,z,type,alpha,pose=null,light=white,flip=false,mirror=0,shade=1){
    if(alpha<=0)return;
    const c=pose?.c??1,s=pose?.s??0,sx=pose?.sx??1,sy=pose?.sy??1;
    const ox=pose?.x??0,oy=pose?.y??0;
    for(const i of corners){
      const u=i&1,v=i>>1,X=(x+w*u)*sx,Y=(y+h*v)*sy;
      const py=oy+X*s+Y*c+(pose?.skewY||0)*X;
      vertices[n++]=ox+X*c-Y*s+(pose?.skewX||0)*Y;
      vertices[n++]=mirror?2*mirror-py:py;
      vertices[n++]=(u!==Number(flip))?uv.u1:uv.u0;
      vertices[n++]=v?uv.v1:uv.v0;
      vertices[n++]=z;vertices[n++]=type;vertices[n++]=alpha;vertices[n++]=overlay?2:vehicle?3:ground||type===1?1:0;
      for(let j=0;j<3;j++)vertices[n++]=light[j]*shade;
      for(let j=3;j<6;j++)vertices[n++]=(light[j]||0)*shade;
      vertices[n++]=base.at.x;
      vertices[n++]=base.at.y;
      vertices[n++]=base.at.z;
      vertices[n++]=base.x;vertices[n++]=base.y;
    }
  }
  function frameUV(spec,k=0){
    const {uv}=images.get(spec);
    if(!spec.columns)return uv;
    const col=k%spec.columns,row=Math.floor(k/spec.columns);
    const du=(uv.u1-uv.u0)/spec.columns,dv=(uv.v1-uv.v0)/spec.rows;
    const u0=uv.u0+col*du,v0=uv.v0+row*dv;
    return {u0,v0,u1:u0+du,v1:v0+dv};
  }
  const metrics=new OffscreenCanvas(1,1).getContext('2d');
  const font='500 14px Roboto, Helvetica, sans-serif';
  function nameWidth(w){
    metrics.font=font;
    return Math.ceil(metrics.measureText(w.nick).width)+8;
  }
  function aura(w,x,y,z,alpha){
    const ink=w.rare==='purple'?'200,140,255':'255,205,70';
    const inf=atlas.custom('aura:'+ink,124,124,2,ctx=>{
      const g=ctx.createRadialGradient(62,62,0,62,62,62);
      for(const [p,a] of [[0,.5],[.5,.34],[1,0]])g.addColorStop(p,'rgba('+ink+','+a+')');
      ctx.fillStyle=g;ctx.fillRect(0,0,124,124);
    });
    const k=.5-.5*Math.cos(stamp*Math.PI/1500),r=62*(.84+.28*k);
    if(inf)quad(x-r,y-26-r,2*r,2*r,inf.frames[0],z,0,alpha*(.68+.32*k));
    const star=atlas.custom('spark:'+ink,16,16,2,ctx=>{
      ctx.shadowColor='rgb('+ink+')';ctx.shadowBlur=8;ctx.fillStyle='#fff';
      ctx.fillRect(6,6,4,4);
    });
    if(star)for(const [dx,dy,p] of [[-48,-58,0],[34,-66,1],[42,-10,2],[-40,4,3]]){
      const t=(stamp/1600+p*.25)%1;
      quad(x+dx-8,y+dy-8-10*t,16,16,star.frames[0],z,0,alpha*Math.sin(t*Math.PI));
    }
  }

  function faceFor(w,b=active){
    const key=w.glFace||w.emName;
    b.keys.add(key);
    return b.atlas.info(key);
  }
  function actor(w){
    let inf=faceFor(w);
    if(inf?.frames){
      ready++;
      w.glPrevious=inf;w.glGeneration=cycles;
    }else{
      waiting++;
      // Keep the previous pose visible during a sheet change.
      inf=w.glGeneration===cycles?w.glPrevious:null;
      if(!inf)return;
    }
    const {x,y,z}=w,alpha=w.vis>=0?w.vis:w.alpha;
    if(alpha<=0)return;
    const pose=w.glPose;
    if(!pose)return;
    const ew=w.glWidth,eh=w.glHeight;
    const uv=atlas.frameOf(inf,w.glPhase,stamp);
    const sx=pose.scale,rot=pose.tilt*Math.PI/180;
    const shadow=Number(w.shS)*sx,sw=(w.jan?40:Math.max(24,Math.min(52,ew*.8)))*shadow;
    const darkness=w.glDoorLight??1;

    if(darkness>=.5)quad(x-sw/2,y-7*shadow,sw,14*shadow,unit,z,1,alpha*Number(w.shS));
    if(w.rare)aura(w,x,y,z,alpha);
    const body={x,y:y-w.lift*sx+(w.wet?w.glInset||0:0),sx:pose.sx*sx,sy:pose.sy*sx,c:Math.cos(rot),s:Math.sin(rot)};
    const light=w.rare?white:lights[w.lt]||(w.out?[.84,.84,.84]:white);
    const shiver=w.gait?.shiver?Math.sign(Math.sin(stamp*Math.PI/80)):0;
    // The crossing impact scales the emote around its center.
    const impact=w.glImpact?Math.max(0,Math.min(1,(stamp-w.glImpact)/140)):0;
    const iw=ew*(1+.18*impact),ih=eh*(1-.66*impact);
    function drawBody(mirror){
      const start=n/stride;
      quad(-iw*(.5+inf.mx)+shiver,-ih*(1+inf.mt)+(ih-eh)/2,iw*(1+2*inf.mx),ih*(1+inf.mt),uv,z,0,alpha,body,light,w.glFlip,mirror,darkness);
      if(n/stride>start&&!queries.has(w)&&(w.nm||w.bub))bodies.push({walker:w,start,end:n/stride});
      for(const slot of ['cap','carry','stub']){
        const spec=(w.glSanta&&slot!=='stub'?w.glSanta[slot]:w[slot])?.glItem;
        if(!spec||!images.has(spec))continue;
        const k=held[slot]||1,[px,py]=attach[slot](ew,eh);
        quad(px-spec.anchor[0]*k,py-spec.anchor[1]*k,spec.w*k,spec.h*k,frameUV(spec),z,2,alpha,body,white,false,mirror,darkness);
      }
      if(w.glHat){const {it,x,y,hw,hh}=w.glHat;quad(x,y,hw,hh,frameUV(it),z,2,alpha,body,white,false,mirror,darkness)}
      const u=w.fold||(!w.eventIndoors&&w.out&&w.umb&&!w.glStowed&&w.umbSpec);
      if(!u)return;
      const sheet=w.fold?.spec||(w.umbIo?art.umbrella.inside_out[w.umbColor]:w.umbLoop?.spec||w.umbSpec);
      if(!images.has(sheet))return;
      const frame=w.fold?Math.floor(w.fold.t*(sheet.fps||12)):Math.max(0,w.umbLoop?.k||0);
      const um=images.get(sheet);
      const dx=grip[0]+(w.glOffer?14:0),dy=grip[1]+(w.glOffer?-4:0);
      const a=rot+(w.glOffer?5:w.glGust&&!w.fold?-12:0)*Math.PI/180;
      const gripPose={x:x+dx*body.sx*body.c-dy*body.sy*body.s,y:body.y+dx*body.sx*body.s+dy*body.sy*body.c,
        c:Math.cos(a),s:Math.sin(a),sx:body.sx*(w.glOffer?1.14:1),sy:body.sy};
      quad(-sheet.anchor[0],-sheet.anchor[1],um.w,um.h,frameUV(sheet,frame),z,2,alpha,gripPose,white,false,mirror,darkness);
    }

    drawBody(0);


  }
  // Tickets and short reactions live above rain but below speech. A
  // camera-sized surface keeps offscreen flights out of the compositor.
  const fx=document.createElement('canvas'),ink=fx.getContext('2d');
  if(!ink)throw Error('floating text canvas');
  fx.id='gl-reactions';
  camEl.append(fx);
  const tickets=await Promise.all(['ticket','stub'].map(async name=>{
    const im=new Image();
    im.src=scene.dir+art.items[name].file_2x;await im.decode();
    return {im,...art.items[name]};
  }));
  function curve(t,first,second){
    // Solve the time coordinate of the original CSS easing curve.
    let a=0,b=1;
    for(let i=0;i<12;i++){
      const u=(a+b)*.5,v=1-u;
      if(u*(3*v*(v*first+u*second)+u*u)<t)a=u;else b=u;
    }
    return a*a*(3-2*a);
  }
  function caption(e,density){
    if(e.image&&e.density>=density)return;
    // Start at the native density of the standard poll close-up. Avoid
    // rebuilding a reaction at each intermediate zoom step.
    const k=Math.ceil(Math.max(density,4*canvas.width/1920));
    const font=e.loud?'700 23px Oswald, sans-serif':'600 16px Oswald, sans-serif',spacing=e.loud?'.92px':'.64px';
    metrics.font=font;metrics.letterSpacing=spacing;
    const w=Math.ceil(metrics.measureText(e.text).width)+48,h=64;
    metrics.letterSpacing='0px';
    const image=new OffscreenCanvas(w*k,h*k),g=image.getContext('2d');
    g.scale(k,k);g.translate(w/2,h/2);
    g.font=font;g.letterSpacing=spacing;
    g.textAlign='center';g.textBaseline='middle';
    g.fillStyle=e.color||'#ffe08a';
    g.shadowColor='rgba(255,140,200,.8)';g.shadowBlur=6*k;
    if(e.loud){
      g.strokeStyle='#14243d';g.lineWidth=1.2;g.fillStyle='#f4fbff';
      g.shadowColor='rgba(0,0,0,.95)';g.strokeText(e.text,0,10);
      g.shadowBlur=3*k;g.shadowOffsetY=2*k;g.shadowColor='#000';
    }
    g.fillText(e.text,0,e.loud?10:6);
    e.image=image;e.density=k;e.width=w;
  }
  function reactions(z,dx,dy,ratio,inverse){
    if(reactions.dirty){
      ink.resetTransform();ink.clearRect(0,0,fx.width,fx.height);
      reactions.dirty=false;
    }
    if(!scene.effects.length)return;
    for(let i=scene.effects.length-1;i>=0;i--){
      const e=scene.effects[i];
      if(e.done||stamp-e.at>=e.ms){
        if(e.image)e.image.width=e.image.height=1;
        scene.effects.splice(i,1);
      }
    }
    for(const e of scene.effects){
      const t=Math.max(0,(stamp-e.at)/e.ms),ticket=e.ms===650;
      const p=curve(t,ticket ? .42 : 0,.58),k=Math.min(1,p*2),j=Math.max(0,p*2-1);
      const x=ticket?e.x+(e.toX-e.x)*p:e.x;
      const y=ticket?e.y+(e.mid-e.y)*k+(e.toY-e.mid)*j:
        e.y-10*Math.min(1,p/.15)-28*Math.max(0,(p-.15)/.85);
      const margin=ticket?40:32;
      if(x<view.left-220||x>view.right+220||y<view.top-margin||y>view.bottom+margin)continue;
      if(!reactions.dirty){
        if(fx.width!==canvas.width||fx.height!==canvas.height){fx.width=canvas.width;fx.height=canvas.height}
        if(reactions.last!==inverse){fx.style.transform=inverse;reactions.last=inverse}
        ink.setTransform(ratio*z,0,0,ratio*z,ratio*dx,ratio*dy);
        reactions.dirty=true;
      }
      ink.save();
      ink.translate(x,y);
      if(ticket){
        const {im,w,h,anchor}=tickets[+e.torn];
        ink.translate(w/2-anchor[0],h/2-anchor[1]);
        ink.rotate((200*k+180*j)*Math.PI/180);
        ink.globalAlpha=1-.8*p;
        ink.drawImage(im,-w/2,-h/2,w,h);
      }else{
        ink.globalAlpha=Math.min(p/.15,(1-p)/.85);
        caption(e,z*ratio);
        ink.drawImage(e.image,-e.width/2,-32,e.width,64);
      }
      ink.restore();
    }
  }
  let pollOpenNow=false;
  function installPoll(){
    const panes=[...world.querySelectorAll('.poll-render-picture')];
    if(panes.length!==4)return false;
    const [pane,...others]=panes;
    for(const other of others)other.classList.add('gl-duplicate');
    const face=pane.firstElementChild;
    const matrix=new DOMMatrix(face.style.transform);
    matrix.e=matrix.f=0;face.style.transform=matrix.toString();
    const density=8;
    Object.assign(pane.style,{
      left:883.26/density+'px',top:219.985/density+'px',zoom:String(density),
      width:'223.68px',height:'246.14px',zIndex:'1392',
      clipPath:'polygon(0 0,100% 111.84px,100% 100%,0 134.3px)',
      transformOrigin:'0 0',transform:'scale('+(1/density)+')',willChange:'transform'
    });
    // The existing poll driver owns the timeline. Observe changes on its
    // first band only, outside the render loop, including a mid-roll reversal.
    const roll=world.querySelector('[data-layer="unroll_00"]');
    const sync=()=>{
      pollOpenNow=scene.hold=!pane.hidden;
      scene.cloth.hidden=!scene.hold;
      const col=-parseFloat(roll.style.backgroundPositionX)||0;
      const row=-parseFloat(roll.style.backgroundPositionY)||0;
      scene.roll=roll.hidden?-1:Math.round(col/252)+4*Math.round(row/288);
    };
    const observer=new MutationObserver(sync);
    observer.observe(pane,{attributes:true,attributeFilter:['hidden']});
    observer.observe(roll,{attributes:true,attributeFilter:['hidden','style']});
    sync();
    return true;
  }
  if(!installPoll()){
    const observer=new MutationObserver(()=>{if(installPoll())observer.disconnect()});
    observer.observe(world,{childList:true});
  }
  const items=[],runs=[];
  // Uncapped CEF can enqueue many wide frames before the GPU consumes one.
  // Poll the oldest fence without waiting. The flight overlay has its own loop.
  const pending=[],maxPending=5;
  function gpuBusy(){
    if(pending.length<maxPending||gl.isContextLost())return false;
    const state=gl.clientWaitSync(pending[0],0,0);
    if(state===gl.TIMEOUT_EXPIRED)return true;
    gl.deleteSync(pending.shift());
    if(state===gl.WAIT_FAILED)fail('room fence failed');
    return state===gl.WAIT_FAILED;
  }

  const side=new T.Vector3(),temp=new T.Vector3();
  // The actual body draw doubles as the visibility test for its HTML.
  // Never wait on a query. Use the last completed result as the camera moves.
  const seen=new WeakMap(),queries=new Map(),bodies=[];
  const visible=w=>w.glPerformer||seen.get(w)!==false;
  function collectVisibility(){
    for(const [w,q] of queries){
      if(!gl.getQueryParameter(q,gl.QUERY_RESULT_AVAILABLE))continue;
      seen.set(w,!!gl.getQueryParameter(q,gl.QUERY_RESULT));
      gl.deleteQuery(q);
      queries.delete(w);
    }
  }
  function drawRange(start,end){
    if(end>start)gl.drawElements(gl.TRIANGLES,(end-start)*1.5,gl.UNSIGNED_SHORT,start*3);
  }
  function drawBatch(start,end){
    while(bodies.length&&bodies.at(-1).start<end){
      const body=bodies.pop();
      drawRange(start,body.start);
      const q=gl.createQuery();
      gl.beginQuery(gl.ANY_SAMPLES_PASSED,q);
      drawRange(body.start,body.end);
      gl.endQuery(gl.ANY_SAMPLES_PASSED);
      queries.set(body.walker,q);
      start=body.end;
    }
    drawRange(start,end);
  }
  const labels=new Map();
  const names=document.createElement('div');
  names.id='three-names';
  camEl.after(names);
  function project(w,rise=0){
    const v=floor(w.x,w.y,w.stand||0);
    v.y+=.018+rise/Math.sqrt(5400);
    const point=new T.Vector4(v.x,v.y,v.z,1).applyMatrix4(controls.viewProjection);
    if(point.w<=0||Math.abs(point.z)>point.w)return [-10000,-10000,0];
    const scale=1080*camera.projectionMatrix.elements[5]/(2*Math.sqrt(7200)*point.w);
    return [960+960*point.x/point.w,540-540*point.y/point.w,scale];
  }
  function showName(w){
    if(w.staff||!w.nm||!w.glLabel)return;
    const [x,y,k]=project(w);
    if(x<-100||x>2020||y<0||y>1080)return;
    let label=labels.get(w);
    if(!label){
      label=document.createElement('div');
      label.className='w card-label '+(w.rare||'');
      const nm=w.nm.cloneNode(true);
      nm.style.opacity='1';
      label.append(nm);names.append(label);labels.set(w,label);
    }
    label.seen=stamp;
    label.style.opacity=String(w.glLabel*w.alpha);
    label.style.transform='translate('+x+'px,'+y+'px) scale('+Math.min(k,4)+')';
  }
  function draw({actors,cam,scale,t}){
    if(gl.isContextLost())return;
    stamp=t;
    renderer.resetState();
    gl.bindVertexArray(vao);
    gl.useProgram(program);
    gl.activeTexture(gl.TEXTURE0);
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,false);
    collectVisibility();
    bodies.length=0;
    repack(actors,cam);
    const ratio=scale*devicePixelRatio;
    const z=cam.z,dx=960-cam.x*z,dy=540-cam.y*z;
    const inverse='matrix('+[1/z,0,0,1/z,-dx/z,-dy/z].join(',')+')';
    view={left:-dx/z,right:(1920-dx)/z,top:-dy/z,bottom:(1080-dy)/z};
    reactions(z,dx,dy,ratio,inverse);
    n=ready=waiting=0;
    items.length=0;
    for(const w of actors)if(!w.gone&&w.emName&&w.glPose&&!w.glPerformer)items.push(w);
    scenery.collect(items,t,cam,controls.manual);
    side.setFromMatrixColumn(camera.matrixWorld,0);side.y=0;side.normalize();
    for(const f of items){
      const x=f.anchor?.[0]??f.pose?.x??(f.texture?f.x+f.w/2:f.x);
      const y=f.anchor?.[1]??f.pose?.y??(f.texture?f.y+f.h:f.y);
      const at=floor(x,y,f.stand||0);
      at.y+=.018;
      f.card={x,y,at,distance:-temp.copy(at).applyMatrix4(camera.matrixWorldInverse).z};
    }
    // Premultiplied translucent cards draw far to near with room depth
    // testing on. Sort entire actors, keeping face, hat and items together.
    items.sort((a,b)=>a.overlay&&b.overlay?a.z-b.z:a.overlay?1:b.overlay?-1:b.card.distance-a.card.distance);
    runs.length=0;
    for(const f of items){
      base=f.card;ground=f.onFloor;vehicle=f.vehicle;overlay=f.overlay===true;
      if(f.gnome){
        active.keys.add('NiceMeMe');
        const head=atlas.info('NiceMeMe');
        if(head?.frames){
          const width=scene.gnome.width;
          quad(f.x-width*(.5+head.mx),f.y-37-24*head.mt,width*(1+2*head.mx),24*(1+head.mt),atlas.frameOf(head,0,stamp),f.z,0,1);
        }
        continue;
      }
      if(f.texture){

        let batch=runs.at(-1),slot=batch?batch.tex.indexOf(f.texture):-1;
        if(slot<0){
          if(!batch||batch.tex.length===units.length){
            batch={tex:[],start:n/stride};
            runs.push(batch);
          }
          slot=batch.tex.push(f.texture)-1;
        }
        quad(f.x,f.y,f.w,f.h,f.uv,f.z,3+slot+(f.plus?units.length:0),f.alpha,f.pose);
        continue;
      }
      actor(f);
      if(visible(f))showName(f);
    }
    for(const [w,label] of labels)if(label.seen!==stamp){label.remove();labels.delete(w);}
    people=actors.filter(w=>!w.staff&&!w.gone).length;
    if(n>vertices.length||atlas.stats().full)throw Error('sprite capacity');
    gl.activeTexture(gl.TEXTURE1);gl.bindTexture(gl.TEXTURE_2D,props);
    gl.activeTexture(gl.TEXTURE0);atlas.flushMips();gl.bindTexture(gl.TEXTURE_2D,atlas.tex);
    gl.uniformMatrix4fv(vp,false,controls.viewProjection.elements);
    gl.uniform3f(right,side.x,side.y,side.z);
    gl.uniform3f(crop,cam.x,cam.y,cam.z);
    gl.uniform1f(lens,controls.perspective);
    gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL);gl.depthMask(false);
    gl.disable(gl.CULL_FACE);
    gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);
    gl.bindBuffer(gl.ARRAY_BUFFER,buffer);
    if(n){
      gl.bufferData(gl.ARRAY_BUFFER,vertices.subarray(0,n),gl.DYNAMIC_DRAW);
      bodies.reverse();
      if(!runs.length)runs.push({tex:[],start:0});
      for(let i=0;i<runs.length;i++){
        const start=i?runs[i].start:0,end=runs[i+1]?.start??n/stride;
        const textures=runs[i].tex;
        for(let j=0;j<units.length;j++){
          gl.activeTexture(gl.TEXTURE0+units[j]);
          gl.bindTexture(gl.TEXTURE_2D,textures[j]||scenery.blank);
        }
        drawBatch(start,end);
      }
      gl.activeTexture(gl.TEXTURE0);
    }
    gl.bindVertexArray(null);
    renderer.resetState();
    const fence=gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE,0);
    if(!fence)throw Error('creating room fence');
    // A forced repaint on return from a flight can bypass the frame loop.
    if(pending.length===maxPending)gl.deleteSync(pending.shift());
    pending.push(fence);
    gl.flush();
    if(!draw.checked){
      if(gl.getError()!==gl.NO_ERROR)throw Error('drawing room');
      draw.checked=true;
    }
  }
  return {gpuBusy,draw,nameWidth,project,visible,stats:()=>({people,ready,waiting,cards:items.length,occluded:items.filter(f=>f.glPose&&!visible(f)).length,fixtureBytes,scenery:scenery.stats(),quads:n/(4*stride),pollOpen:pollOpenNow,
    atlas:{...atlas.stats(),cycles,warming:!!warming},size:[canvas.width,canvas.height]})};
}
