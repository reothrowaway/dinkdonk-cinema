// Rainy and Christmas packs. State comes from the QA lobby's existing simulation.
// Decoding and layer preparation happen outside the drawing loop.
import { createLobbyAtlas } from './gl-lobby-emotes.js';

export async function createLobbyWorld({art,world,camEl,lights,attach,held,grip,fail,scene}){
  const front=new Image(),canvas=document.createElement('canvas'),images=new Map();
  canvas.id='gl-walkers';
  canvas.addEventListener('webglcontextlost',()=>fail('context lost'),{once:true});
  front.id='gl-foreground';
  front.alt='';
  const dir='roxy3d/'+scene.pack+'depth/';
  front.src=dir+'foreground@2x.png';
  await front.decode();
  const gl=canvas.getContext('webgl2',{alpha:true,antialias:false,premultipliedAlpha:true,depth:false,powerPreference:'high-performance'});
  if(!gl)throw Error('WebGL2 unavailable');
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
    layout(location=5) in vec4 doorA;
    layout(location=6) in vec4 doorB;
    flat out vec3 gain, offsetRGB;
    flat out vec4 ab, cd;
    uniform vec3 camera;
    uniform vec2 halfView;
    out vec2 world, sampleAt;
    flat out vec4 item;
    void main(){
      world=point; sampleAt=uv; item=layer;
      gain=tint; offsetRGB=add; ab=doorA; cd=doorB;
      gl_Position=vec4((point-camera.xy)*camera.z/halfView*vec2(1.,-1.),0.,1.);
    }`);
  // WebGL2 guarantees 16 fragment units. Leave the fixed maps and poll cloth
  // on 0..4 and 6. Scenery uploads still use 5 between draws.
  const units=[5,7,8,9,10,11,12,13];
  shader(gl.FRAGMENT_SHADER,`#version 300 es
    precision highp float;
    precision highp usampler2D;
    uniform usampler2D nearMap, farMap;
    uniform sampler2D faces, props, cloth, moving[${units.length}];
    // GLSL ES requires constant sampler indices. The slot is flat per quad.
    vec4 scenery(int slot,vec2 uv){
      ${units.map((_,i)=>'if(slot=='+i+')return texture(moving['+i+'],uv);').join('\n      ')}
      return vec4(0.);
    }
    uniform bool pollOpen;
    in vec2 world, sampleAt;
    flat in vec4 item, ab, cd;
    flat in vec3 gain, offsetRGB;
    uniform sampler2D foreground;
    float side(vec2 a,vec2 b){
      vec2 p=world-a,d=b-a;
      return d.x*p.y-d.y*p.x;
    }
    out vec4 color;
    float transmission(uvec4 d){
      return float(d.r*256u+d.g)>item.x ? 1.-float(d.b)/255. : 1.;
    }
    void main(){
      if(ab.xy!=ab.zw){
        vec4 s=vec4(side(ab.xy,ab.zw),side(ab.zw,cd.xy),side(cd.xy,cd.zw),side(cd.zw,ab.xy));
        if(any(lessThan(s,vec4(0.))) && any(greaterThan(s,vec4(0.))))discard;
      }
      ivec2 t=clamp(ivec2(world*2.),ivec2(0),ivec2(3839,2159));
      float a=transmission(texelFetch(nearMap,t,0))*transmission(texelFetch(farMap,t,0));
      float through=1.;
      if(pollOpen && world.x>=870. && world.x<1122. && world.y>=200. && world.y<488.){
        vec4 m=texelFetch(cloth,t-ivec2(1740,400),0);
        if(item.x<1107.)through*=1.-m.r;
        if(item.x<1202.)through*=1.-m.g;
        if(item.x<1297.)through*=1.-m.b;
        if(item.x<1392.)through*=1.-m.a;
      }
      if(a*through<=0.)discard;
      vec2 p=sampleAt*2.-1.;
      vec4 c=item.y<.5 ? texture(faces,sampleAt) : item.y<1.5 ?
        vec4(0.,0.,0.,.55*max(0.,1.-length(p))) : item.y<2.5 ? texture(props,sampleAt) : scenery((int(item.y)-3)%${units.length},sampleAt);
      c.rgb=clamp(c.rgb*gain+offsetRGB*c.a,vec3(0.),vec3(c.a));
      // The DOM already contains the color of the fixed scenery. Replace
      // the sprite's occluded fraction with that color at soft edges.
      if(item.y>${units.length+2.5}){c=vec4(c.rgb*a,0.);}
      else if(a<1.){
        vec4 f=texelFetch(foreground,t,0);
        c.rgb=mix(f.rgb*c.a/max(f.a,.0039),c.rgb,a);
      }
      float alpha=item.z;
      if(item.w>0.){
        float d=world.y-item.w;
        alpha*=d<24.?mix(.44,.20,clamp(d/24.,0.,1.)):.20*max(0.,(54.-d)/30.);
      }
      color=c*(alpha*through);
    }`);
  gl.linkProgram(program);
  if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program));
  gl.useProgram(program);
  const loc=n=>gl.getUniformLocation(program,n);
  const camera=loc('camera'),halfView=loc('halfView'),pollOpen=loc('pollOpen');
  ['faces','nearMap','farMap','props','foreground'].forEach((n,i)=>gl.uniform1i(loc(n),i));
  gl.uniform1i(loc('cloth'),6);
  gl.uniform1iv(loc('moving[0]'),units);
  gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);
  const stride=22, buffer=gl.createBuffer(), vertices=new Float32Array(4096*4*stride);
  const indices=new Uint16Array(4096*6);
  for(let i=0;i<4096;i++){
    const v=i*4;
    indices.set([v,v+1,v+2,v+2,v+1,v+3],i*6);
  }
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,gl.createBuffer());
  gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,indices,gl.STATIC_DRAW);
  gl.bindBuffer(gl.ARRAY_BUFFER,buffer);
  for(const [i,n,offset] of [[0,2,0],[1,2,8],[2,4,16],[3,3,32],[4,3,44],[5,4,56],[6,4,72]]){
    gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,n,gl.FLOAT,false,stride*4,offset);
  }
  // The lobby atlas has no evict operation. Rebuild only the current cast before
  // the sheet fills. Never reuse UVs across textures or drop a pending upload.
  function bank(){
    return {atlas:createLobbyAtlas(gl,{cellH:128,tag:'lobby2'}),movies:new Map(),keys:new Set(),decodes:0};
  }
  let active=bank(),atlas=active.atlas,warming=null,retired=null,cycles=0;
  let nextRepack=3000;
  function busy(b){
    if(b.decodes)return true;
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
  function bind(unit,filter){
    gl.activeTexture(gl.TEXTURE0+unit);
    gl.bindTexture(gl.TEXTURE_2D,gl.createTexture());
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,filter);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,filter);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
  }
  let fixtureBytes=0;
  async function loadRoom(){
    for(const [i,file] of [[1,'_depth'],[2,'_depth2']]){
      const b=await bitmap(dir+file+'@2x.png');
      const ctx=new OffscreenCanvas(b.width,b.height).getContext('2d',{willReadFrequently:true});
      ctx.drawImage(b,0,0);
      const px=new Uint8Array(ctx.getImageData(0,0,b.width,b.height).data.buffer);
      bind(i,gl.NEAREST);
      gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8UI,b.width,b.height,0,gl.RGBA_INTEGER,gl.UNSIGNED_BYTE,px);
      b.close();
    }
    const {pieces}=await (await fetch(dir+'pieces.json')).json();
    const sprites=pieces.filter(s=>['fade','poll-up','poll-trim','festoon'].includes(s.role));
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
    bind(3,gl.LINEAR);
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,true);
    gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,trimmed);
    bind(4,gl.NEAREST);
    gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,front);
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);
    gl.activeTexture(gl.TEXTURE0);
    if(gl.getError()!==gl.NO_ERROR)throw Error('room texture upload');
    return pieces.filter(s=>s.uv);
  }
  const fixtures=await loadRoom();
  const {createScenery}=await import('./gl-lobby-scenery.js');
  const scenery=await createScenery(gl,scene,fail);
  gl.uniform2f(halfView,960,540);
  const none=[0,0,0,0,0,0,0,0],white=[1,1,1],unit={u0:0,v0:0,u1:1,v1:1},corners=[0,1,2,3];
  let n=0,ready=0,waiting=0,people=0,clip=none,frameScale=0,view,stamp;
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
      vertices[n++]=z;vertices[n++]=type;vertices[n++]=alpha;vertices[n++]=mirror;
      for(let j=0;j<3;j++)vertices[n++]=light[j]*shade;
      for(let j=3;j<6;j++)vertices[n++]=(light[j]||0)*shade;
      for(let j=0;j<8;j++)vertices[n++]=clip[j];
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
  function label(w,x,y,z,alpha,scale){
    const width=w.nmW||nameWidth(w);
    const ink=w.rare==='gold'?'#ffd75a':w.rare==='purple'?'#d9a8ff':w.glInk;
    const inf=atlas.custom('nm:'+ink+':'+w.nick+':'+width,width+8,23,2,ctx=>{
      ctx.fillStyle='rgba(8,6,18,.5)';
      ctx.beginPath();ctx.roundRect(4,4,width,15,2);ctx.fill();
      ctx.font=font;ctx.textAlign='center';ctx.textBaseline='middle';
      ctx.fillStyle=ink;
      if(w.glRainbow&&!w.rare){
        const gradient=ctx.createLinearGradient(4,0,width+4,0);
        for(let i=0;i<=8;i++)gradient.addColorStop(i/8,'hsl('+i*45+',100%,65%)');
        ctx.fillStyle=gradient;
      }
      ctx.shadowColor=w.rare?ink:'#000';ctx.shadowBlur=w.rare?10:4;
      ctx.fillText(w.nick,4+width/2,12);
    });
    if(inf)quad(x-inf.w*scale/2,y+3*scale,inf.w*scale,inf.h*scale,inf.frames[0],z,0,alpha);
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

  // Local animated WebP, GIF and CSS sheets use the lobby atlas directly. For a
  // standalone CDN WebP the shared loader normally returns a single still.
  // Decode its extra frames once, then put them in the same mipmapped atlas.
  async function webp(key,url,{atlas,movies}){
    if(!window.ImageDecoder)return;
    const res=await fetch('/dgg/emote-img?u='+encodeURIComponent(url));
    if(!res.ok)return;
    const decoder=new ImageDecoder({data:await res.arrayBuffer(),type:'image/webp'});
    try{
      await decoder.tracks.ready;
      const count=decoder.tracks.selectedTrack.frameCount;
      if(count<=1)return;
      const frames=[];
      for(let i=0;i<Math.min(16,count);i++){
        const {image}=await decoder.decode({frameIndex:i});
        try{
          const width=Math.round(128*image.displayWidth/image.displayHeight);
          const inf=atlas.custom('webp:'+key+':'+i,width,128,1,ctx=>ctx.drawImage(image,0,0,width,128));
          if(!inf)return;
          frames.push({...inf.frames[0],ms:Math.max(10,(image.duration||100000)/1000)});
        }finally{image.close()}
        if(i%3===2)await new Promise(resolve=>requestAnimationFrame(resolve));
      }
      movies.set(key,{mx:0,mt:0,frames,total:frames.reduce((n,f)=>n+f.ms,0)});
    }finally{decoder.close()}
  }
  function faceFor(w,b=active){
    const {atlas,movies}=b;
    const key=w.glFace||w.emName;
    b.keys.add(key);
    if(!movies.has(key)){
      const url=SB.emotes.imageUrls.get(key);
      if(url){
        movies.set(key,null);
        if(/\.webp(?:\?|$)/i.test(url)&&!['cpMOP','MOPPING'].includes(key)){
          b.decodes++;
          webp(key,url,b).catch(()=>{}).finally(()=>b.decodes--); // shared still if decoding is unavailable
        }
      }
    }
    return movies.get(key)||atlas.info(key);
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
    if(alpha<=0||x<view.left-220||x>view.right+220||y<view.top-100||y>view.bottom+200)return;
    const pose=w.glPose;
    if(!pose)return;
    const ew=w.glWidth,eh=w.glHeight;
    const uv=atlas.frameOf(inf,w.glPhase,stamp);
    const sx=pose.scale,rot=pose.tilt*Math.PI/180;
    const shadow=Number(w.shS)*sx,sw=(w.jan?40:Math.max(24,Math.min(52,ew*.8)))*shadow;
    const darkness=w.glDoorLight??1;
    clip=w.glClip||none;
    if(darkness>=.5)quad(x-sw/2,y-7*shadow,sw,14*shadow,unit,z,1,alpha*Number(w.shS));
    if(w.rare)aura(w,x,y,z,alpha);
    const body={x,y:y-w.lift*sx+(w.wet?w.glInset||0:0),sx:pose.sx*sx,sy:pose.sy*sx,c:Math.cos(rot),s:Math.sin(rot)};
    const light=w.rare?white:lights[w.lt]||(w.out?[.84,.84,.84]:white);
    const shiver=w.gait?.shiver?Math.sign(Math.sin(stamp*Math.PI/80)):0;
    // The crossing's impact scales the emote around its center. It stays
    // between vehicle slices, with the original shadow and name unchanged.
    const impact=w.glImpact?Math.max(0,Math.min(1,(stamp-w.glImpact)/140)):0;
    const iw=ew*(1+.18*impact),ih=eh*(1-.66*impact);
    function drawBody(mirror){
      quad(-iw*(.5+inf.mx)+shiver,-ih*(1+inf.mt)+(ih-eh)/2,iw*(1+2*inf.mx),ih*(1+inf.mt),uv,z,0,alpha,body,light,w.glFlip,mirror,darkness);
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
    if(w.wet)drawBody(y);
    drawBody(0);
    if(!w.staff&&w.glLabel>0)label(w,x,y,z,alpha*w.glLabel,sx);
    clip=none;
  }
  // Keep the shared driver as the source for clocks, poster animation,
  // roll poses, density changes and data. Observe installation and hold
  // visibility only. No layout/style reads while building a frame.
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
    const k=Math.ceil(Math.max(density,4*frameScale));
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
  camEl.append(front,canvas);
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
  function draw({actors,cam,scale,t,standee}){
    if(gl.isContextLost())return;
    stamp=t;
    repack(actors,cam);
    const ratio=scale*devicePixelRatio;
    if(ratio!==frameScale){
      frameScale=ratio;
      canvas.width=Math.round(1920*ratio);canvas.height=Math.round(1080*ratio);
      gl.viewport(0,0,canvas.width,canvas.height);
    }
    const z=+cam.z.toFixed(4),dx=+(960-cam.x*cam.z).toFixed(2),dy=+(540-cam.y*cam.z).toFixed(2);
    // Keep the canvas in the world's stacking order while rendering directly
    // into the device viewport. Cancel the parent camera exactly once.
    const inverse='matrix('+[1/z,0,0,1/z,-dx/z,-dy/z].join(',')+')';
    if(inverse!==draw.last){canvas.style.transform=inverse;draw.last=inverse}
    gl.uniform3f(camera,(960-dx)/z,(540-dy)/z,z);gl.uniform1i(pollOpen,pollOpenNow);
    view={left:-dx/z,right:(1920-dx)/z,top:-dy/z,bottom:(1080-dy)/z};
    reactions(z,dx,dy,ratio,inverse);
    n=ready=waiting=0;
    items.length=0;
    for(const f of fixtures){
      if(f.role==='poll-up'&&!standee)continue;
      items.push(f.role==='poll-trim'&&(scene.hold||scene.roll>0)?{...f,z:1295}:f);
    }
    for(const w of actors)if(!w.gone&&w.emName&&w.glPose&&!w.glPerformer)items.push(w);
    scenery.collect(items,t,cam);
    items.sort((a,b)=>a.z-b.z);
    runs.length=0;
    for(const f of items){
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
        if(!f.pose&&(f.x+f.w<view.left||f.x>view.right||f.y+f.h<view.top||f.y>view.bottom))continue;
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
      if(!f.uv){actor(f);continue}
      if(f.x+f.w<view.left||f.x>view.right||f.y+f.h<view.top||f.y>view.bottom)continue;
      quad(f.x,f.y,f.w,f.h,f.uv,f.z,2,f.role==='fade'?cam.mqa??1:1);
    }
    people=actors.filter(w=>!w.staff&&!w.gone).length;
    if(n>vertices.length||atlas.stats().full)throw Error('sprite capacity');
    atlas.flushMips();gl.bindTexture(gl.TEXTURE_2D,atlas.tex);
    gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);
    if(n){
      gl.bufferData(gl.ARRAY_BUFFER,vertices.subarray(0,n),gl.DYNAMIC_DRAW);
      // Keep painter order, including interleaved walkers. Start another
      // draw only when the next sheet won't fit in this sampler bank.
      if(!runs.length)runs.push({tex:[],start:0});
      for(let i=0;i<runs.length;i++){
        const start=i?runs[i].start:0,end=runs[i+1]?.start??n/stride;
        const textures=runs[i].tex;
        for(let j=0;j<units.length;j++){
          gl.activeTexture(gl.TEXTURE0+units[j]);
          gl.bindTexture(gl.TEXTURE_2D,textures[j]||scenery.blank);
        }
        gl.drawElements(gl.TRIANGLES,(end-start)*1.5,gl.UNSIGNED_SHORT,start*3);
      }
      gl.activeTexture(gl.TEXTURE0);
    }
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
  return {gpuBusy,draw,nameWidth,stats:()=>({people,ready,waiting,fixtureBytes,scenery:scenery.stats(),quads:n/(4*stride),pollOpen:pollOpenNow,
    atlas:{...atlas.stats(),cycles,warming:!!warming},size:[canvas.width,canvas.height]})};
}
