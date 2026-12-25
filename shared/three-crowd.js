import {eventArt} from './three-events.js';
// Job 47. Reuse the live atlas, pose, attachment and timing conventions.
// The actual quads share Three's framebuffer and depth attachment.
import * as T from 'three';
import {floor} from './three-model.js';
import {faceBank} from './three-faces.js';
import {createLobbyAtlas} from './gl-lobby-emotes.js';
import {createScenery,prepareScenery} from './three-scenery.js';
import {dusk,quakeRay} from './three-cataclysm.js';
import {torchShader,torchArrays,torchPass,setTorches,TORCHES} from './three-torches.js';

// Fetch and decode while the HDR programs compile. No GL calls or atlas
// writes until createLobbyWorld owns the context again.
export function prepareLobby(scene,lights){
  const {art}=scene;
  async function bitmap(url){
    const r=await fetch(url);
    if(!r.ok)throw Error(url);
    return createImageBitmap(await r.blob(),{premultiplyAlpha:'none',colorSpaceConversion:'none'});
  }
  async function fixtures(){
    const sprites=[];
    const extra=[...Object.values(art.items),...['open','wet','fold','inside_out'].flatMap(k=>Object.values(art.umbrella?.[k]||{}))];
    for(const spec of extra){
      const s={pack:scene.pack,file:spec.file_2x,w:spec.w||spec.frame_width,h:spec.h||spec.frame_height,spec};
      sprites.push(s);
    }
    sprites.sort((a,b)=>b.h*(b.spec?.rows||1)-a.h*(a.spec?.rows||1));
    for(let i=0;i<sprites.length;i+=3){
      await Promise.all(sprites.slice(i,i+3).map(async s=>{
        s.bitmap=await bitmap('roxy3d/'+s.pack+'/'+s.file);
      }));
    }
    return sprites;
  }
  scene.fixtures=fixtures();
  scene.scenery=prepareScenery(scene,lights);
  // Observe early rejections now. The normal startup awaits propagate them.
  scene.fixtures.catch(()=>{});
  scene.scenery.catch(()=>{});
}

export async function createLobbyWorld({room,art,world,lights,attach,held,grip,fail,scene}){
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
    layout(location=7) in vec2 originalPixel;
    out vec2 pixel,corner;
    uniform mat4 viewProjection;
    uniform vec3 right, up;

    uniform float lens;
    uniform bool pin,travelling;
    uniform int words;   // a filter is on (three-looks.js): 1 leaves names and captions out, 2 draws only them
    uniform float blizzard;
    out float fog;
    // the cataclysm (three-cataclysm.js): mains and red light where this card stands, the rift's glow on it
    uniform vec4 quakePower;uniform vec3 quakeMix; // on, red, heat
    uniform vec3 quakeRise; // height of the lava, seconds, the marquee's own supply
    uniform vec4 quakeSpot;   // the helicopter's light on the ground
    out vec2 onPicture;
    flat out vec3 lit;out vec3 near;   // near: the phone lights round about, stronger on the side towards them
    uniform float torches;
    ${torchShader}
    flat out vec3 gain, offsetRGB;
    out vec2 sampleAt;
    flat out vec4 item;
    void main(){
      sampleAt=uv; item=layer;
      pixel=originalPixel;
      corner=vec2(gl_VertexID&1,(gl_VertexID>>1)&1);
      gain=tint; offsetRGB=add;
      vec2 d=point-origin;
      vec3 pos=anchor+right*(d.x/84.852814)+up*(-d.y/73.484692);
      if(layer.w==1.)pos=anchor+vec3(d.x/120.+d.y/60.,0.,d.y/60.-d.x/120.);
      gl_Position=viewProjection*vec4(pos,1.);onPicture=vec2(dot(pos,vec3(.7071,0.,-.7071)),dot(pos,vec3(-.3536,.8660,-.3536)));
      // The torso and foot probes gate the whole name. A per-pixel test
      // below the foot would put the text underneath the sloping floor.
      if(layer.w==2.){
        // Keep the announcement at its projected position through zooms.
        gl_Position.z=-gl_Position.w;
      }else if(layer.y<0.){
        gl_Position=viewProjection*vec4(anchor,1.);
        gl_Position.xy+=d*vec2(1./960.,-1./540.)*gl_Position.w;
        gl_Position.z=-gl_Position.w;
      }else if(layer.w==0.&&(!travelling||pin)){
        vec4 foot=viewProjection*vec4(anchor,1.);
        if(pin)gl_Position=foot+vec4((corner-.5)*vec2(.003,.005)*foot.w,0.,0.);
        gl_Position.z=(foot.z/foot.w-mix(.00016,.000008,lens))*gl_Position.w;
      }
      // Fog the card from its own location, independent of the scene
      // showing behind it. Names and announcements stay clear.
      fog=0.;
      if(blizzard>0.&&layer.y>=0.&&layer.w!=2.){
        float edge=max(max(-anchor.x,anchor.x-13.1),max(-anchor.z,anchor.z-9.));
        float outside=max(smoothstep(-.08,.54,edge),smoothstep(3.35,3.55,anchor.y));
        // Keep the original emote colors and cutout alpha, just as in
        // Snowstorm. The depth-tested streaks can still pass in front.
        if(layer.y>=2.5||layer.w!=0.)fog=blizzard*outside*.24;
      }
      lit=vec3(1.);near=vec3(0.);
      if(quakeMix.x>0.&&layer.y>=0.){
        vec3 p=anchor;
        bool house=p.x>-.2&&p.x<13.2&&p.z>-.25&&p.z<9.1&&p.y<3.4;
        float mains=p.y>3.42&&p.z<.4&&p.x>3.2?quakePower.x:p.z>8.72&&p.z<11.1&&p.x>-.25&&p.x<13.4?quakePower.z:house?quakePower.y:quakePower.w;
        if(p.z>10.1&&p.z<10.27&&p.x>7.02&&p.x<12.05&&p.y>1.5&&p.y<3.2)mains=quakeRise.z;
        if(layer.y>2.5&&distance(p,vec3(5.65,.75,3.53))<.55)lit=vec3(1.);   // the TV has its own battery (or doesn't care)
        else if(layer.y>10.5)lit=vec3(mains);   // glows (3 + the eight moving textures)
        else{
          float front=house?1.:(1.-smoothstep(9.,11.6,p.z))*step(-.3,p.x)*step(p.x,13.6);
          float rise=clamp((quakeRise.x+2.)*.5,0.,1.);vec3 dark=vec3(.26,.265,.30)*(house?.95:.80)+quakeMix.y*front*mix(vec3(.42,.16,.12),vec3(.56,.36,.27),house?1.:.6)*mix(.85,.20,rise);   // (own colors first: a red room, not pink people)
          float d=abs(p.z-12.);
          dark+=quakeMix.z*vec3(1.,.36,.09)*exp(-max(0.,d-1.3)*.62)*mix(.38,1.05,rise)*(.93+.07*sin(quakeRise.y*6.+p.x*2.))*(house?.3:1.);
          if(quakeSpot.w>0.&&p.y<1.8){vec2 s=(p.xz-quakeSpot.xy)/quakeSpot.z;float k=dot(s,s);dark+=vec3(.80,.84,.92)*quakeSpot.w*exp(-1.7*k*k);}
          lit=mix(dark,vec3(1.),mains)*quakeMix.x;
          if(torches>0.&&p.y<1.8)near=min(torchFace(pos)*.62*vec3(.94,.98,1.06),max(vec3(0.),.80-dark))*quakeMix.x*(1.-mains);
        }
      }
      if(words>0&&(layer.y<0.||layer.w==2.||(layer.y>2.5&&layer.x>8.))!=(words==2))gl_Position=vec4(2.,2.,2.,1.);
    }`);
  const units=[2,3,4,5,6,7,8,9];
  shader(gl.FRAGMENT_SHADER,`#version 300 es
    precision highp float;
    uniform sampler2D faces, props, moving[${units.length}];
    in vec2 sampleAt,pixel,corner;
    in float fog;
    uniform bool probe,pin,weatherDepth,cover;
    uniform float exposure;
    // the fading street marquee's own depth and fade level (three-post.js ghost, queue 97): dim what is behind it
    uniform highp sampler2D ghostDepth;
    uniform float ghostAmount;
    flat in vec4 item;
    flat in vec3 gain, offsetRGB, lit;in vec3 near;
    in vec2 onPicture;
    uniform vec4 quakeRay;uniform float quakeRayOn;   // the searchlight's beam on the picture, from where to where (three-heli.js)
    out vec4 color;
    vec3 searchlight(){
      vec2 d=quakeRay.zw-quakeRay.xy,q=onPicture-quakeRay.xy;float x=dot(q,d)/dot(d,d);if(x<0.||x>1.)return vec3(0.);
      float y=(q.x*d.y-q.y*d.x)/length(d)/mix(.10,2.1,x);
      return vec3(.42,.47,.55)*exp(-3.*y*y)*(1.-smoothstep(.7,1.,abs(y)))*mix(.9,.10,x)*(1.-smoothstep(.8,1.,x));
    }
    vec4 scenery(int slot,vec2 uv){
      ${units.map((_,i)=>'if(slot=='+i+')return texture(moving['+i+'],uv);').join('\n      ')}
      return vec4(0.);
    }
    // A picture that is opaque to its slanted edge (posters, the TV card, the open poll). quad() draws it 1.5 px larger:
    // hold its outermost pixels there and fade by the share of each screen pixel the picture covers, as the canvas's
    // multisampling did until 22 Dec 2026.
    vec4 framed(int slot,vec2 dx,vec2 dy){
      vec2 span=max(fwidth(pixel),vec2(1e-6));
      vec2 uv=sampleAt-(pixel-clamp(pixel,0.,1.))*fwidth(sampleAt)/span;
      vec2 cover=clamp(pixel/span+.5,0.,1.)*clamp((1.-pixel)/span+.5,0.,1.);
      ${units.map((_,i)=>'if(slot=='+i+')return textureGrad(moving['+i+'],uv,dx,dy)*cover.x*cover.y;').join('\n      ')}
      return vec4(0.);
    }
    void main(){
      if(pin||item.w==3.){color=vec4(0.);return;}
      vec2 p=sampleAt*2.-1.;
      // Narrow bilinear blending to a screen pixel at magnification.
      // Use the original face grid, keeping the mip gradients continuous.
      vec2 dx=dFdx(sampleAt),dy=dFdy(sampleAt);
      vec2 faceUV=sampleAt;
      if(item.y<.5&&item.x>0.){
        vec2 footprint=clamp(fwidth(pixel),.001,1.);
        vec2 d=.5-fract(pixel);
        vec2 shift=sign(d)*min(abs(d),(.5-abs(d))*(1./footprint-1.));
        faceUV+=shift*item.x/vec2(textureSize(faces,0));
      }
      vec4 c=item.y<.5 ? textureGrad(faces,faceUV,dx,dy) : item.y<1.5 ?
        vec4(0.,0.,0.,.55*max(0.,1.-length(p))) : item.y<2.5 ? texture(props,sampleAt) : item.w==5. ?
        framed((int(item.y)-3)%${units.length},dx,dy) : scenery((int(item.y)-3)%${units.length},sampleAt);
      c.rgb=clamp(c.rgb*gain+offsetRGB*c.a,vec3(0.),vec3(c.a));
      if(c.a*item.z<.002)discard;
      if(weatherDepth&&(item.y>${units.length+2.5}||c.a*item.z<.36))discard;
      if(probe&&(c.a*item.z<.4||abs(corner.x-.5)>.15||abs(corner.y-.68)>.16))discard;
      if(item.y>=0.)c.rgb=min(c.rgb*(lit+near),vec3(c.a));
      if(quakeRayOn>0.&&item.y>=0.&&item.y<${units.length+2.5}){   // (not the glows: their pictures are black squares that only add light)
        vec3 s=searchlight();if(s.b>.002)c.rgb=min(pow(pow(c.rgb/max(c.a,.001),vec3(2.2))+s*.75,vec3(1./2.2)),vec3(1.))*c.a;   // (added as light, as in the room)
      }
      if(item.y>${units.length+2.5})c.a=0.;
      color=c*item.z;
      color.rgb=mix(color.rgb*exposure,vec3(.23,.32,.46)*color.a,fog);
      if(ghostAmount>0.&&gl_FragCoord.z>texelFetch(ghostDepth,ivec2(gl_FragCoord.xy),0).x+1e-5)color*=1.-ghostAmount;
      // The filters' mask of the people: their faces and what they wear or carry. Things in front of them take it away;
      // shadows, glows and names have no part in it.
      if(cover){
        if(item.y<0.||(item.y<.5&&item.x<=0.)||(item.y>.5&&item.y<1.5))discard;
        color=vec4(item.y<2.5?color.a:0.,0.,0.,color.a);
      }
    }`);
  gl.linkProgram(program);
  if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program));
  gl.useProgram(program);
  const loc=n=>gl.getUniformLocation(program,n);
  const up=loc('up'),lens=loc('lens'),vp=loc('viewProjection'),right=loc('right');
  gl.uniform1i(loc('faces'),0);gl.uniform1i(loc('props'),1);
  gl.uniform1iv(loc('moving[0]'),units);
  const travelling=loc('travelling'),exposure=loc('exposure'),quakeSpot=loc('quakeSpot'),quakeRayAt=loc('quakeRay'),quakeRayOn=loc('quakeRayOn'),blizzard=loc('blizzard'),quakePower=loc('quakePower'),quakeMix=loc('quakeMix'),quakeRise=loc('quakeRise');
  const torches=loc('torches'),torchA=loc('torchA[0]'),torchB=loc('torchB[0]'),lamps=[];let shine=null,heldAt=0;
  const ghostAmount=loc('ghostAmount'),GHOST_UNIT=10;
  gl.uniform1i(loc('ghostDepth'),GHOST_UNIT);
  let seatAtlas;
  const probe=loc('probe'),pin=loc('pin'),weatherDepth=loc('weatherDepth'),cover=loc('cover'),words=loc('words');
  const stride=21, buffer=gl.createBuffer(), vertices=new Float32Array(4096*4*stride);
  const indices=new Uint16Array(4096*6);
  for(let i=0;i<4096;i++){
    const v=i*4;
    indices.set([v,v+1,v+2,v+2,v+1,v+3],i*6);
  }
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,gl.createBuffer());
  gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,indices,gl.STATIC_DRAW);
  gl.bindBuffer(gl.ARRAY_BUFFER,buffer);
  gl.bufferData(gl.ARRAY_BUFFER,vertices.byteLength,gl.DYNAMIC_DRAW);
  for(const [i,n,offset] of [[0,2,0],[1,2,8],[2,4,16],[3,3,32],[4,3,44],[5,3,56],[6,2,68],[7,2,76]]){
    gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,n,gl.FLOAT,false,stride*4,offset);
  }
  // The lobby atlas has no evict operation. Rebuild only the current cast before
  // the sheet fills. Never reuse UVs across textures or drop a pending upload.
  function bank(){
    const atlas=createLobbyAtlas(gl,{cellH:192,tag:'lobby2'});
    atlas.ensure('NiceMeMe');
    return {atlas,keys:new Set(['NiceMeMe'])};
  }
  let active=bank(),atlas=active.atlas,warming=null,retired=null,cycles=0;
  let nextRepack=3000, retryAt=0;
  function busy(b){
    for(const key of b.keys)if(b.atlas.info(key)==='pending')return true;
    return false;
  }
  function repack(actors,cam){
    // Avoid allocating or switching a 4096² texture during camera travel.
    // Keep headroom for incoming chat during a long tracking shot.
    const moving=Math.abs(cam.vz)>.01||Math.abs(cam.vx)+Math.abs(cam.vy)>3;
    if(retired&&!busy(retired)){
      retired.atlas.dispose();
      retired=null;
    }
    if((moving&&!atlas.stats().full&&atlas.stats().used<3600)||actors.some(w=>w.glPrint))return;
    if(!warming){
      if(retired||stamp<retryAt||(!atlas.stats().full&&atlas.stats().used<nextRepack))return;
      warming=bank();
    }
    for(const w of actors)if(!w.gone&&w.emName)faceFor(w,warming);
    if(busy(warming))return;
    warming.atlas.flushMips();
    retired=active;
    active=warming;warming=null;atlas=active.atlas;cycles++;
    retryAt=stamp+15000;
    nextRepack=Math.max(3000,Math.min(3800,atlas.stats().used+512));
    for(const w of actors)w.glPrevious=null;
  }

  if(!scene.fixtures)prepareLobby(scene,room.lights);
  let fixtureBytes=0;
  async function loadProps(){
    const sprites=await scene.fixtures;
    for(const s of sprites)images.set(s.spec,s);
    const size=4096, sheet=new OffscreenCanvas(size,size), ctx=sheet.getContext('2d');
    let x=2,y=2,row=0;
    for(const s of sprites){
      const b=s.bitmap;delete s.bitmap;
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
    // two smaller copies, for the Buddy: it is drawn at a quarter of its picture in the wide shot (the gaps are wide enough for these two)
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAX_LEVEL,2);
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,true);
    gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,trimmed);
    gl.generateMipmap(gl.TEXTURE_2D);
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);
    gl.activeTexture(gl.TEXTURE0);
    return props;
  }
  const props=await loadProps();
  const scenery=await createScenery(gl,scene,fail,room);
  const white=[1,1,1],unit={u0:0,v0:0,u1:1,v1:1},corners=[0,1,2,3];
  let n=0,ready=0,waiting=0,people=0,stamp,base,ground,wall,hard,directed;
  function quad(x,y,w,h,uv,z,type,alpha,pose=null,light=white,flip=false,mirror=0,shade=1,face=null){
    if(n+4*stride>vertices.length)return;
    if(alpha<=0)return;
    const c=pose?.c??1,s=pose?.s??0,sx=pose?.sx??1,sy=pose?.sy??1;
    const ox=pose?.x??0,oy=pose?.y??0;
    const ex=hard?1.5/Math.abs(w*sx):0,ey=hard?1.5/Math.abs(h*sy):0;
    for(const i of corners){
      const u=(i&1)*(1+2*ex)-ex,v=(i>>1)*(1+2*ey)-ey,X=(x+w*u)*sx,Y=(y+h*v)*sy;
      const across=u,down=v;   // u and v are wall coordinates further down
      const py=oy+X*s+Y*c+(pose?.skewY||0)*X;
      const px=ox+X*c-Y*s+(pose?.skewX||0)*Y;
      vertices[n++]=px;
      vertices[n++]=mirror?2*mirror-py:py;
      vertices[n++]=hard?uv.u0+(uv.u1-uv.u0)*u:(u!==Number(flip))?uv.u1:uv.u0;
      vertices[n++]=hard?uv.v0+(uv.v1-uv.v0)*v:v?uv.v1:uv.v0;
      vertices[n++]=face?face.boxH/face.h:base.caption?9:0;vertices[n++]=type;vertices[n++]=alpha;vertices[n++]=base.seatProbe?3:base.announcement?2:wall?(hard?5:4):ground||type===1?1:0;
      for(let j=0;j<3;j++)vertices[n++]=light[j]*shade;
      for(let j=3;j<6;j++)vertices[n++]=(light[j]||0)*shade;
      if(wall){
        // Invert the registered isometric projection on a measured u or v plane.
        const d=(px-900)/60;
        const u=wall<0?-wall:wall+d,v=wall<0?-wall-d:wall;
        vertices[n++]=u;
        vertices[n++]=(350+30*(u+v)-py)/73.484692;
        vertices[n++]=v;
        vertices[n++]=px;vertices[n++]=py;
        vertices[n++]=hard?across:0;vertices[n++]=hard?down:0;
        continue;
      }
      vertices[n++]=base.at.x;
      vertices[n++]=base.at.y;
      vertices[n++]=base.at.z;
      vertices[n++]=base.x;vertices[n++]=base.y;
      vertices[n++]=face?((u!==Number(flip)?1:0)*(1+2*face.mx)-face.mx)*face.w:0;
      vertices[n++]=face?(v*(1+face.mt)-face.mt)*face.h:0;
    }
  }
  // The wall pictures with their corners in the room (top left, top right, bottom left, bottom right).
  room.pictures=t=>{
    const list=scenery.onWalls(t);
    for(const s of list){
      const {c=1,s:turn=0,sx=1,sy=1,x:ox=0,y:oy=0,skewX=0,skewY=0}=s.pose||{};
      s.corners=corners.map(i=>{
        const X=(s.x+s.w*(i&1))*sx,Y=(s.y+s.h*(i>>1))*sy;
        const px=ox+X*c-Y*turn+skewX*Y,py=oy+X*turn+Y*c+skewY*X,d=(px-900)/60;
        const u=s.wall<0?-s.wall:s.wall+d,v=s.wall<0?-s.wall-d:s.wall;
        return [u,(350+30*(u+v)-py)/73.484692,v];
      });
    }
    renderer.resetState();
    return list;
  };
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
  // Keep the 2x raster, padding, colors and shadow in sync with gl-lobby2.js.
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
    if(inf)quad(x-inf.w*scale/2,y+3*scale,inf.w*scale,inf.h*scale,inf.frames[0],z,-1,alpha);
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
  let stubScale=1;
  function actor(w,proximity){
    let inf=faceFor(w);
    if(inf?.frames){
      ready++;
      w.glPrevious=inf;w.glGeneration=cycles;
    }else{
      waiting++;
      // Keep the previous pose visible during a sheet change.
      inf=w.glGeneration===cycles?w.glPrevious:null;
      if(!inf&&atlas.stats().full)inf=atlas.info('NiceMeMe');
      if(!inf?.frames)return;
    }
    const {x,y,z}=w;
    // Keep scheduled door concealment and departure fades. A recruited
    // bystander must not inherit proximity fading on the next frame.
    const visibleAlpha=w.vis>=0?w.vis:w.alpha;
    // The return is a stage pose. Door and retirement fades continue
    // on the underlying walker, never on a guest at a return mark.
    const returning=w.glRole==='black-hole' && w.glLanding;
    // Walking in at a screen door goes dark against the board behind it. When a flight shows the lit hall there instead, fade.
    const doorway=hallBehind?w.glDoorLight??1:1;
    const alpha=returning ? 1 : doorway*proximity*(w.glRole && w.alphaT===1 && !w.thru ? 1 : visibleAlpha)*(w.glPose?.opacity??1);
    if(alpha<=0)return;
    const pose=w.glPose;
    if(!pose)return;
    const ew=w.glWidth,eh=w.glHeight;
    const uv=atlas.frameOf(inf,w.glPhase,stamp);
    const sx=pose.scale,rot=pose.tilt*Math.PI/180;
    const shadow=Number(w.shS)*sx,sw=(w.jan?40:Math.max(24,Math.min(52,ew*.8)))*shadow;
    // Shade the overlapping bystander as a single opaque figure. Scaling
    // RGB leaves the original cutout alpha intact, even on photo emotes.
    const darkness=(hallBehind?1:w.glDoorLight??1)*(1-.32*(w.glOverlap||0));

    if(darkness>=.5)quad(x-sw/2,y-7*shadow,sw,14*shadow,unit,z,1,alpha*Number(w.shS));
    if(w.rare)aura(w,x,y,z,alpha);
    const body={x:x+(pose.dx||0),y:y-w.lift*sx+(w.wet?w.glInset||0:0),sx:pose.sx*sx,sy:pose.sy*sx,c:Math.cos(rot),s:Math.sin(rot)};
    const light=w.rare?white:lights[w.lt]||(w.out?[.84,.84,.84]:white);
    const shiver=w.gait?.shiver||w.shivers?Math.sign(Math.sin(stamp*Math.PI/80)):0;
    // The crossing impact scales the emote around its center.
    const impact=w.glImpact?Math.max(0,Math.min(1,(stamp-w.glImpact)/140)):0;
    const iw=ew*(1+.18*impact),ih=eh*(1-.66*impact);
    function drawBody(mirror){
      const start=n/stride;
      quad(-iw*(.5+inf.mx)+shiver,-ih*(1+inf.mt)+(ih-eh)/2,iw*(1+2*inf.mx),ih*(1+inf.mt),uv,z,0,alpha,body,light,w.glFlip&&!inf.fallback,mirror,darkness,inf);
      if(n/stride>start&&!queries.has(w)&&(w.nm||w.bub))bodies.push({walker:w,start,end:n/stride});
      for(const slot of ['cap','carry','stub']){
        const spec=(w.glSanta&&slot!=='stub'?w.glSanta[slot]:w[slot])?.glItem;
        if(!spec||!images.has(spec))continue;
        const k=(held[slot]||1)*(slot==='stub'?stubScale:1),[px,py]=attach[slot](ew,eh);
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
    if(!w.staff && w.glLabel>0 && visible(w,true) && (!directed || w.glRole==='aristortle' || w.glFollowed)){
      // Only a performance needs the smaller cast label. Ordinary
      // follows use the same projected scale as showNames' collision box.
      const k=sx*project(w)[2];
      label(w,x,y,z,alpha*w.glLabel,directed?Math.min(1.48,k):k);
    }
  }
  const events=eventArt(world,gl,scenery.upload);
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
      g.strokeStyle='#14243d';g.lineWidth=1.2;g.fillStyle=e.win?e.color:'#f4fbff';
      g.shadowColor='rgba(0,0,0,.95)';g.strokeText(e.text,0,10);
      g.shadowBlur=3*k;g.shadowOffsetY=2*k;g.shadowColor='#000';
    }
    g.fillText(e.text,0,e.loud?10:6);
    e.image=image;e.density=k;e.width=w;
  }
  const bursts=new Map();
  function burst(e,t) {
    let tex=bursts.get(e.shape);
    const beam=e.shape==='beam', flash=e.shape==='burst', spark=e.shape==='sparks', bell=e.shape==='bell';
    if(!tex){
      const cv=new OffscreenCanvas(512,512),c=cv.getContext('2d');
      c.translate(256,256);
      if(beam||flash){
        const g=c.createRadialGradient(0,0,0,0,0,255);
        g.addColorStop(0,'white');g.addColorStop(.33,'#74ff9e');g.addColorStop(1,'#00fa6900');
        c.fillStyle=g;c.fillRect(-256,-256,512,512);
      }else if(spark){
        c.fillStyle='#ffdc7b';
        for(let i=0;i<32;i++){c.rotate(2.4);c.fillRect(90+(i*73)%135,-2,13,5);}
      }else{
        c.shadowBlur=15;c.shadowColor=c.strokeStyle=bell?'#ffcd72':'#87ffa5';
        c.lineWidth=bell?16:6;c.beginPath();c.arc(0,0,230,0,Math.PI*2);c.stroke();
      }
      tex=scenery.upload({},cv,true);bursts.set(e.shape,tex);
    }
    const p=1-(1-t)**2,k=e.k||1;
    const size=k*(bell?18+138*p:flash?40+320*p:spark?72+440*p:30+e.ms*.31*p);
    const w=beam?60*k:size,h=beam?450*k*p:size;
    items.push({texture:tex.handle,uv:unit,anchor:[e.x,e.feet],stand:e.stand,x:e.x-w/2,y:e.y-h*(beam?1:.5),
      w,h,z:1801,plus:true,alpha:(1-t)*(bell?1:Math.min(1,t*10))});
  }
  // Small things in the air (cinema-3d.html, "small life of the chatters"): breath in the cold, snow shaken off, a thrown
  // snowball or some popcorn. Soft pictures painted once, drawn among the people with the room's depth.
  const AIRBORNE={
    breath:c=>{const g=c.createRadialGradient(0,0,0,0,0,62);g.addColorStop(0,'rgba(240,246,255,.95)');g.addColorStop(.5,'rgba(226,236,255,.5)');g.addColorStop(1,'rgba(214,226,250,0)');c.fillStyle=g;for(const [x,y,r] of [[-14,4,.72],[12,-6,.8],[4,14,.62]]){c.save();c.translate(x,y);c.scale(r,r);c.fillRect(-64,-64,128,128);c.restore();}},
    snowball:c=>{const g=c.createRadialGradient(-14,-16,4,0,0,46);g.addColorStop(0,'#ffffff');g.addColorStop(.6,'#dfe8f8');g.addColorStop(1,'#9fb2d6');c.fillStyle=g;c.beginPath();c.arc(0,0,44,0,7);c.fill();},
    kernels:c=>{for(const [x,y,r] of [[-14,-8,17],[13,-11,16],[0,14,18]]){c.fillStyle='#b98a3e';c.beginPath();c.arc(x,y,r+3,0,7);c.fill();}for(const [x,y,r] of [[-14,-10,16],[13,-13,15],[0,11,17]]){c.fillStyle='#fff4d2';c.beginPath();c.arc(x,y,r,0,7);c.fill();}},
    flakes:c=>{c.fillStyle='#f4f8ff';for(let i=0;i<26;i++){const a=i*2.4,r=8+(i*37)%50;c.beginPath();c.arc(Math.cos(a)*r,Math.sin(a)*r*.8,2.2+(i*7)%4,0,7);c.fill();}}
  };
  AIRBORNE.snowpuff=AIRBORNE.dribble=AIRBORNE.flakes;
  AIRBORNE.steam=AIRBORNE.breath;   // out of the burger truck's hatch
  AIRBORNE.pop=c=>{c.fillStyle='#c79a4c';c.beginPath();c.arc(-12,8,30,0,7);c.arc(18,-6,30,0,7);c.fill();c.fillStyle='#fff6da';c.beginPath();c.arc(-12,4,26,0,7);c.fill();c.beginPath();c.arc(18,-10,26,0,7);c.fill();};
  AIRBORNE.flash=c=>{const g=c.createRadialGradient(0,0,0,0,0,63);g.addColorStop(0,'rgba(255,255,255,1)');g.addColorStop(.16,'rgba(240,247,255,.9)');g.addColorStop(1,'rgba(190,215,255,0)');c.fillStyle=g;c.fillRect(-64,-64,128,128);c.fillStyle='#fff';for(let i=0;i<4;i++){c.rotate(Math.PI/2);c.beginPath();c.moveTo(-4,0);c.lineTo(0,-60);c.lineTo(4,0);c.fill();}};
  AIRBORNE.confetti=c=>{const ink=['#ff5fae','#ffd75a','#62e6ff','#8dff9a','#ff8a5a','#c79bff'];for(let i=0;i<34;i++){const a=i*2.4,r=6+(i*41)%54;c.save();c.translate(Math.cos(a)*r,Math.sin(a)*r);c.rotate(i*1.7);c.fillStyle=ink[i%6];c.fillRect(-4,-2.2,8,4.4);c.restore();}};
  AIRBORNE.clump=c=>{for(const [x,y,r] of [[-20,4,24],[10,-8,28],[26,10,18],[-4,18,20],[-30,-12,13]]){const g=c.createRadialGradient(x-r*.3,y-r*.4,2,x,y,r);g.addColorStop(0,'#fbfdff');g.addColorStop(.7,'#d5e0f2');g.addColorStop(1,'#a3b4d4');c.fillStyle=g;c.beginPath();c.arc(x,y,r,0,7);c.fill();}};
  function airborne(e,t){
    let tex=bursts.get(e.shape);
    if(!tex){
      const cv=new OffscreenCanvas(128,128),c=cv.getContext('2d');
      c.translate(64,64);AIRBORNE[e.shape](c);
      tex=scenery.upload({},cv,true);bursts.set(e.shape,tex);
    }
    const put=(x,y,size,alpha,feet=e.feet,h=size)=>items.push({texture:tex.handle,uv:unit,anchor:[x,feet],stand:e.stand,announcement:e.announcement,x:x-size/2,y:y-h/2,w:size,h,z:(e.z||0)+1,alpha});
    if(e.shape==='breath'){
      const p=1-(1-t)*(1-t);
      put(e.x+e.dx*p,e.y-11*p,e.k*(16+30*p),.8*Math.min(1,t*8)*(1-t)**1.2);
    }else if(e.shape==='steam')put(e.x+e.dx*t+5*Math.sin(t*5+e.k*40),e.y+e.dy*t-e.high*(1-(1-t)*(1-t)),e.k*(17+40*t),.95*Math.min(1,t*7)*(1-t)**1.1,e.feet+e.dy*t);
    else if(e.shape==='flakes')put(e.x,e.y-34+30*t*t,30+16*t,(1-t)*.95,e.feet,40+8*t);
    else if(e.shape==='snowpuff')put(e.x,e.y+9*t*t,(e.k||1)*(14+34*(1-(1-t)*(1-t))),1-t);
    else if(e.shape==='pop'){const y=e.y-4*e.high*t*(1-t),x=e.x+e.dx*t;items.push({texture:tex.handle,uv:unit,anchor:[e.x,e.y],stand:e.stand,x:x-3,y:y-3,w:6,h:6,z:2,alpha:Math.min(1,(1-t)*4)});}
    else if(e.shape==='flash')put(e.x,e.y,e.k*62*(.6+.4*t),1-t*t);
    else if(e.shape==='confetti')put(e.x+6*Math.sin(t*9),e.y+74*t*t+6*t,46+96*Math.sqrt(t),Math.min(1,(1-t)*3));
    else if(e.shape==='clump'||e.shape==='dribble'){
      // at its height above the ground point (x, y): the anchor climbs with it, so roofs and walls hide it correctly
      const drop=e.shape==='clump',h=e.high*(drop?1-t*t:1-.4*t*t),size=e.k*(drop?26:20);
      items.push({texture:tex.handle,uv:unit,anchor:[e.x,e.y-h],stand:h,x:e.x-size/2,y:e.y-h-size/2,w:size,h:size*(drop?1:1.5),z:e.z,alpha:drop?1:.8*Math.min(1,t*5)*(1-t)});
    }
    else{
      for(let n=0;n<(e.shape==='kernels'?3:1);n++){
        const p=t-n*.05;
        if(p<=0)continue;
        const x=e.x+(e.toX-e.x)*p+n*4,feet=e.feet+(e.toFeet-e.feet)*p,y=e.y+(e.toY-e.y)*p-4*e.arc*p*(1-p)+n*3;
        put(x,y,e.shape==='kernels'?12:15,1,feet);
      }
    }
  }
  // Simulation time continues while the hall owns the shared canvas.
  function expire(now){
    for(let i=scene.effects.length-1;i>=0;i--){
      const e=scene.effects[i];
      if(!e.done && now-e.at<e.ms)continue;
      if(e.tex)gl.deleteTexture(e.tex.handle);
      scene.effects.splice(i,1);
    }
    let prints=0;
    for(let i=scene.marks.length-1;i>=0;i--){
      const m=scene.marks[i];
      if(now-m.at>=(m.ring?480:7000)||(!m.ring&&++prints>30))scene.marks.splice(i,1);
    }
    for(let i=scene.spills.length-1;i>=0;i--){
      if(now-scene.spills[i].at>=1400)scene.spills.splice(i,1);
    }
  }
  function reactions(){
    for(let i=scene.effects.length-1;i>=0;i--){
      const e=scene.effects[i];
      if(stamp<e.at)continue;
      const t=(stamp-e.at)/e.ms,ticket=e.ms===650;
      if(AIRBORNE[e.shape]){if(t<1)airborne(e,t);continue;}
      if(e.shape){burst(e,t);continue;}
      const p=curve(t,ticket ? .42 : 0,.58),k=Math.min(1,p*2),j=Math.max(0,p*2-1);
      const x=ticket?e.x+(e.toX-e.x)*p:e.x;
      const y=ticket?e.y+(e.mid-e.y)*k+(e.toY-e.mid)*j:
        e.y-10*Math.min(1,p/.15)-28*Math.max(0,(p-.15)/.85);
      if(ticket){
        const spec=art.items[e.torn?'stub':'ticket'];
        const a=(200*k+180*j)*Math.PI/180;
        items.push({ticket:spec,anchor:[x,e.feet+(e.toFeet-e.feet)*p],z:1800,alpha:1-.8*p,
          pose:{x:x+spec.w/2-spec.anchor[0],y:y+spec.h/2-spec.anchor[1],c:Math.cos(a),s:Math.sin(a)}});
      }else{
        if(!e.tex){
          caption(e,4);
          e.tex=scenery.upload({},e.image);
          e.image.width=e.image.height=1;
        }
        const scale=e.win?1.55:e.heart?1.7:1;
        items.push({texture:e.tex.handle,uv:unit,anchor:[x,e.feet],stand:e.stand,glFeatured:!!e.heart,x:x-e.width*scale/2+(e.drift||0)*p,
          y:(e.rise?e.y-e.rise*p:e.win?e.y-10*p:y)-32*scale,w:e.width*scale,h:64*scale,
          // Callouts stay legible until expiry. The next frame drops both
          // the quad and its texture, without a translucent text tail.
          caption:true,announcement:e.announcement,z:1800,alpha:e.callout?1:e.win?Math.min(1,t*10,(1-t)*8):Math.min(p/.15,(1-p)/.85)});
      }
    }
  }
  let pollOpenNow=false;
  function installPoll(){
    const panes=[...world.querySelectorAll('.poll-render-picture')];
    if(panes.length!==4)return false;
    const pane=panes[0];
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
  const items=[],runs=[],cardPool=[];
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

  let hallBehind=false;   // a flight shows the hall through screen door 1 (set in draw)
  const toward=new T.Vector3(),side=new T.Vector3(),temp=new T.Vector3();
  // A stray hat pixel beyond a wall isn't enough for speech.
  // Probe the opaque center of the face against the resolved scene depth.
  // Discard stale results after a camera cut. Never wait for the GPU.
  const pool=[],seen=new WeakMap(),queries=new Map(),bodies=[];
  function visible(w,needFoot=false){
    if(!!w.seatAt!==!!room.flight?.inHall)return false;
    const hit=seen.get(w);
    if(!hit||(needFoot&&!hit.foot))return false;
    const [x,y,k]=project(w);
    // (queue 104, 20 Dec 2026: results arrive frames late under lag, and a zoom moves everyone on screen; the
    // allowance grows with the zoom so a late result isn't mistaken for a camera cut, which made speech and names blink)
    const near=55*Math.max(1,k||1);
    return Math.abs(x-hit.x)<near&&Math.abs(y-hit.y)<near;
  }
  function collectVisibility(){
    for(const [w,hit] of queries){
      const {query,anchor}=hit;
      if((anchor&&!gl.getQueryParameter(anchor,gl.QUERY_RESULT_AVAILABLE))||!gl.getQueryParameter(query,gl.QUERY_RESULT_AVAILABLE))continue;
      // Speakers behind counters can still be heard when their feet are hidden.
      hit.foot=anchor&&gl.getQueryParameter(anchor,gl.QUERY_RESULT);
      seen.set(w,gl.getQueryParameter(query,gl.QUERY_RESULT)?hit:null);
      pool.push(query);
      if(anchor)pool.push(anchor);
      queries.delete(w);
    }
  }
  function drawRange(start,end){
    if(end>start)gl.drawElements(gl.TRIANGLES,(end-start)*1.5,gl.UNSIGNED_SHORT,start*3);
  }
  function probeLabels(){
    gl.depthMask(false);
    gl.colorMask(false,false,false,false);
    gl.uniform1i(probe,1);
    // (queue 104, 20 Dec 2026: while a walker's last probe is still on the GPU, it isn't replaced. Replacing it every
    // frame meant that under lag (results a few frames behind) no result was ever read, the speaker counted as
    // hidden once they had moved on, and their bubble and name flickered; the dropped queries also leaked.)
    const fresh=[];
    for(const body of bodies){
      if(queries.has(body.walker))continue;
      const q=pool.pop()||gl.createQuery();
      gl.beginQuery(gl.ANY_SAMPLES_PASSED,q);
      drawRange(body.start,body.end);
      gl.endQuery(gl.ANY_SAMPLES_PASSED);
      const [x,y]=project(body.walker);
      queries.set(body.walker,{query:q,x,y});
      fresh.push(body);
    }
    gl.uniform1i(probe,0);
    // The torso can clear a desk or branch while the label would land on
    // top of it. Require a second depth hit at the label's anchor.
    gl.uniform1i(pin,1);
    for(const body of fresh){
      if(body.walker.seatAt)continue;
      const hit=queries.get(body.walker);
      hit.anchor=pool.pop()||gl.createQuery();
      gl.beginQuery(gl.ANY_SAMPLES_PASSED,hit.anchor);
      drawRange(body.start,body.end);
      gl.endQuery(gl.ANY_SAMPLES_PASSED);
    }
    gl.uniform1i(pin,0);
    gl.colorMask(true,true,true,true);
  }
  // Phone lights (three-torches.js): once the red lamps are on, about every second guest looks for the one in their pocket.
  // Always the same ones (their name decides), at most a dozen: whoever has one keeps it until they leave.
  const nameRoll=(k,salt)=>{let h=2166136261^salt;for(let i=0;i<k.length;i++)h=Math.imul(h^k.charCodeAt(i),16777619);h^=h>>>13;h=Math.imul(h,1274126177);return ((h^(h>>>16))>>>0)/4294967296;};
  function phones(actors,q,t){
    const dt=Math.min(.1,Math.max(0,(t-heldAt)/1000)),on=q&&q.quakeRed.value>.5&&q.quakeTime.value>32;heldAt=t;
    let lit=0;for(const w of actors)if(w.torchLit>0)lit++;
    lamps.length=0;
    for(const w of actors){
      if(!w.emName||w.staff||w.jan){w.torchLit=0;continue;}
      const key=w.key||w.nick||w.emName;w.torchRoll??=nameRoll(key,77);
      foot(v,w.x,w.y,w.stand||0);
      // (well apart: a dozen lights in one crowd burn out, and the rest of the place stays dark)
      const want=on&&!w.gone&&w.torchRoll<.65&&(w.torchLit>0||lit<TORCHES&&!actors.some(o=>o!==w&&o.torchLit>0&&Math.hypot(o.torchX-v.x,o.torchZ-v.z)<1.25));
      if(want&&!(w.torchLit>0)){lit++;w.torchX=v.x;w.torchZ=v.z;}
      w.torchLit=Math.min(1,Math.max(0,(w.torchLit||0)+(want?dt/.35:-dt/.4)));
      if(!w.torchLit)continue;
      if(w.glAside)v.addScaledVector(side,w.glAside/Math.sqrt(7200));
      const s=t/1000,seed=w.torchRoll*40,gone=w.torchX===undefined?0:Math.hypot(v.x-w.torchX,v.z-w.torchZ);
      // walking: ahead; standing: it wanders about the room
      if(gone>.004)w.torchTo=Math.atan2(v.z-w.torchZ,v.x-w.torchX);
      w.torchX=v.x;w.torchZ=v.z;w.torchTo??=seed;
      const goal=w.torchTo+.75*Math.sin(s*.43+seed)+.25*Math.sin(s*1.1+seed*2.);w.torchAim??=goal;
      w.torchAim+=Math.atan2(Math.sin(goal-w.torchAim),Math.cos(goal-w.torchAim))*Math.min(1,dt*2.6);
      const far=1.7+.5*Math.sin(seed*3.),a=w.torchAim,y=v.y+.40;
      lamps.push([v.x+.14*Math.cos(a),y,v.z+.14*Math.sin(a),v.x+far*Math.cos(a),y-.22+.30*Math.sin(s*.6+seed*5.),v.z+far*Math.sin(a),w.torchLit*(w.alpha??1),.46,w.torchRoll*2.]);
    }
    if(q&&(lamps.length||q.torchA.value[0].w>0))setTorches(q,lamps);
  }
  const upright=new T.Vector3(),v=new T.Vector3(),point=new T.Vector4();
  function cardUp(){
    const m=camera.matrixWorld.elements;
    const k=T.MathUtils.smoothstep(Math.abs(m[9]),.7,.96);
    return upright.set(k*m[4],1-k+k*m[5],k*m[6]).normalize();
  }
  function foot(out,x,y,stand){
    floor(x,y,stand,out);
    out.y+=room.groundHeight(out.x,out.z)+.018;
    return out;
  }
  function project(w,rise=0){
    if(w.seatAt)v.copy(w.seatAt);
    else foot(v,w.x,w.y,w.stand||0);
    if(w.glAside)v.addScaledVector(side,w.glAside/Math.sqrt(7200));
    v.addScaledVector(cardUp(),rise/Math.sqrt(5400));
    point.set(v.x,v.y,v.z,1).applyMatrix4(controls.viewProjection);
    if(point.w<=0||Math.abs(point.z)>point.w)return [-10000,-10000,0];
    const scale=1080*camera.projectionMatrix.elements[5]/(2*Math.sqrt(7200)*point.w);
    const perspective=room.flight?.row?room.flight.lens:controls.perspective;
    return [960+960*point.x/point.w,540-540*point.y/point.w,perspective?Math.min(scale,1.65):scale];
  }
  // The scene stores keep-outs in the original isometric image. Rebuild
  // each corner on the sign's wall, or on the same upright as an event.
  function projectRect([l,t,r,b],surface,anchor){
    let left=Infinity,top=Infinity,right=-Infinity,bottom=-Infinity;
    if(!surface){
      anchor??=[(l+r)/2,b];
      foot(temp,anchor[0],anchor[1],0);
      side.setFromMatrixColumn(camera.matrixWorld,0);side.y=0;side.normalize();
    }
    for(const x of [l,r])for(const y of [t,b]){
      if(surface){
        const d=(x-900)/60,u=surface<0?-surface:surface+d,z=u-d;
        v.set(u,(350+30*(u+z)-y)/Math.sqrt(5400),z);
      }else{
        v.copy(temp).addScaledVector(side,(x-anchor[0])/Math.sqrt(7200))
          .addScaledVector(cardUp(),(anchor[1]-y)/Math.sqrt(5400));
      }
      point.set(v.x,v.y,v.z,1).applyMatrix4(controls.viewProjection);
      if(point.w<=0||Math.abs(point.z)>point.w)continue;
      const px=960+960*point.x/point.w,py=540-540*point.y/point.w;
      left=Math.min(left,px);right=Math.max(right,px);
      top=Math.min(top,py);bottom=Math.max(bottom,py);
    }
    return left<right&&top<bottom?[left,top,right,bottom]:null;
  }
  let again=null;   // the cards of this frame, for the names after a filter
  // looks: the filter to be drawn over this picture (three-looks.js), or null. The names then wait for words().
  function draw({actors,cam,scale,t,looks=null}){
    if(gl.isContextLost())return;
    again=null;
    stamp=t;
    // In the connected world render the actual hall cast throughout B,
    // including walking poses, hats, held items and seat height. Keep the
    // flight speech layer here, using depth-only tests at occupied seats.
    const live=room.flight?.inHall&&room.hall?.api;
    // The hall already shows through screen door 1 before the camera is in it: draw its people from then on too, so nobody
    // appears or vanishes at the change of room (queue 132, 22 Dec 2026). The lobby's own cast stays as it was until then.
    const ahead=live||room.flight?.row&&room.audRoot?.visible&&room.hall?.api;
    if(ahead){
      const state=ahead.read();
      room.flight.guestDoor=state.door||0;   // a guest pushing the tunnel doors open (three-flight.js)
      renderer.resetState();
      ahead.cards.draw(state,camera,Math.min(1,2**room.flight.stops),{sort:true});
    }
    renderer.resetState();
    gl.bindVertexArray(vao);
    gl.useProgram(program);
    gl.activeTexture(gl.TEXTURE0);
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,false);
    bodies.length=0;
    const route=room.flight,away=!!route?.row,hall=route?.inHall;
    hallBehind=away&&!!room.audRoot?.visible;
    directed=!away && !!cam.show;
    stubScale=away||controls.manual ? 1 : 1-.22*T.MathUtils.smoothstep(cam.z,1.35,2.4);
    gl.uniform1i(travelling,away);
    gl.uniform1f(blizzard,hall?0:room.blizzard);
    {const q=!hall&&room.quake?.active&&room.lights.uniforms;
    phones(hall?[]:actors,q,t);
    gl.uniform1f(torches,q?lamps.length:0);if(q&&lamps.length){const [a,b]=torchArrays(q);gl.uniform4fv(torchA,a);gl.uniform4fv(torchB,b);}
    if(q){gl.uniform4fv(quakePower,q.quakePower.value.toArray());gl.uniform3f(quakeMix,dusk.value,q.quakeRed.value,q.quakeHeat.value.x);gl.uniform3f(quakeRise,q.quakeHeat.value.y,q.quakeTime.value,q.quakeBoard.value);}
    else gl.uniform3f(quakeMix,0,0,0);
    const s=q&&q.quakeSpot.value,shines=!!s&&s.w>0;gl.uniform1f(quakeRayOn,shines?1:0);
    if(shines){gl.uniform4f(quakeSpot,s.x,s.y,s.z,s.w);gl.uniform4f(quakeRayAt,quakeRay.x,quakeRay.y,quakeRay.z,quakeRay.w);}else gl.uniform4f(quakeSpot,0,0,1,0);}
    gl.uniform1f(exposure,away?Math.min(1,2**route.stops):1);
    if(!hall)repack(actors,cam);
    if(away&&!room.hall){
      seatAtlas??=faceBank(gl,()=>createLobbyAtlas(gl,{cellH:128,tag:'hall'}));
      seatAtlas.update(route.seats,s=>s.emName);
      for(const seat of route.seats)seatAtlas.current.ensure(seat.emName);
    }
    const faces=hall&&!live?seatAtlas.current:atlas;
    n=ready=waiting=0;
    items.length=0;
    people=0;
    if(hall){
      for(const seat of route.seats)if(!live||seat.speaker)items.push(seat);
    }
    else for(const w of actors){
      if(w.gone)continue;
      if(!w.staff)people++;
      if(w.emName&&w.glPose)items.push(w);
    }
    // Reserve room for a directed gesture. Only people sharing the same
    // small patch of floor can interfere. Fade their labels first, then
    // darken bystanders where their cards overlap a performer.
    const cast=hall?[]:items.filter(w=>w.glFeatured || (w.glRole && w.glRole!=='black-hole' && w.glRole!=='aristortle'));
    // Make a gap beside a performer without changing any paths, queue
    // positions or occupancy. Offset the entire card along camera right,
    // including accessories, shadow and the projected speech anchor.
    const clearLane=directed && !controls.manual &&
      ['aristortle','quickdraw','yee-vs-pepe','marquee-photo'].includes(cam.show);
    // Reserve one continuous lane, including the space between the
    // duelists. Independent offsets can otherwise put a guest displaced
    // by the first mark directly under the second one.
    const duel=clearLane && cast.length===2 && (cam.show==='quickdraw' || cam.show==='yee-vs-pepe') &&
      Math.abs(cast[0].x-cast[1].x)<220 && Math.abs(cast[0].y-cast[1].y)<80;
    const carpet=directed && !controls.manual && cam.returnArea;
    const mid=duel?(cast[0].x+cast[1].x)/2:0;
    for(const w of items){
      if(hall||(!cast.length&&!w.glOverlap&&!w.glAside))continue;
      let overlap=0;
      if(w.glRole){w.glAside=w.glOverlap=0;w.glOverlapAt=t;continue;}
      let left=0,right=0;
      if(!w.staff)for(const a of cast){
        const dx=w.x-a.x,dy=w.y-a.y;
        if(duel && !w.thru && Math.abs(dy)<106){
          const half=Math.min(62,Math.max(28,(w.glWidth||0)/2));
          const gap=(half+67)*(1-T.MathUtils.smoothstep(Math.abs(dy),64,106));
          left=Math.min(left,-gap-dx); right=Math.max(right,gap-dx);
        }else if(clearLane && !w.thru && Math.abs(dy)<65 && Math.abs(dx)<84){
          const gap=69*(1-T.MathUtils.smoothstep(Math.abs(dy),34,65));
          left=Math.min(left,-gap-dx); right=Math.max(right,gap-dx);
        }
        // Once the shutter fires, reserve the raised print as well as
        // the photographer. The sleeve lifts the print above the lens.
        if(clearLane && a.glPrint && dy<0 && Math.abs(dx-18)<95){
          const gap=84*(1-T.MathUtils.smoothstep(Math.abs(dy+96),60,84));
          left=Math.min(left,18-gap-dx); right=Math.max(right,18+gap-dx);
        }
        const d=Math.hypot(dx/109,dy/76);
        overlap=Math.max(overlap,1-T.MathUtils.smoothstep(d,.38,1.05));
      }
      // Reserve all rows together so an arriving walker can't step
      // between the small returning guests while the camera pushes in.
      if(carpet && !w.staff && !w.thru){
        const half=(w.glWidth||0)/2+8;
        const dy=Math.max(carpet.top-w.y,w.y-(w.glHeight||0)-carpet.bottom);
        const k=1-T.MathUtils.smoothstep(dy,0,26);
        left=Math.min(0,carpet.left-half-w.x)*k;
        right=Math.max(0,carpet.right+half-w.x)*k;
      }
      const aside=w.glAside||0;
      const goLeft=duel ? w.x<mid+Math.sign(-aside)*12 : aside<0 || (!aside && -left<right);
      const goal=left && right ? (goLeft?left:right) : 0;
      const limit=duel || carpet ? 215 : 90;
      w.glAside=aside+(T.MathUtils.clamp(goal,-limit,limit)-aside)*(1-Math.exp(-Math.max(0,t-(w.glOverlapAt??t))/(duel?95:170)));
      if(!goal && Math.abs(w.glAside)<.1)w.glAside=0;
      const prev=w.glOverlap||0;
      w.glOverlap=prev+(overlap-prev)*(1-Math.exp(-Math.max(0,t-(w.glOverlapAt??t))/120));
      if(w.glOverlap<.001&&!overlap)w.glOverlap=0;
      w.glOverlapAt=t;
    }
    if(!hall)scenery.collect(items,t,cam,controls.manual);
    if(!hall){
      events(items,actors,unit);
      reactions();
    }
    side.setFromMatrixColumn(camera.matrixWorld,0);side.y=0;side.normalize();
    toward.setFromMatrixColumn(camera.matrixWorld,2);
    let used=0;
    for(const f of items){
      const x=f.anchor?.[0]??f.pose?.x??(f.texture?f.x+f.w/2:f.x);
      const y=f.anchor?.[1]??f.pose?.y??(f.texture?f.y+f.h:f.y);
      const card=f.card=cardPool[used++]??={at:new T.Vector3()};
      card.x=x;card.y=y;card.seatProbe=!!live;
      // The TV garland and prize cabinet otherwise slice through the
      // letters. Keep normal depth for actors, free views and the flight.
      card.announcement=!!f.announcement&&!away&&!controls.manual;
      card.caption=!!f.caption;
      if(f.seatAt)card.at.copy(f.seatAt);
      else if(f.wall){
        const d=(x-900)/60,u=f.wall<0?-f.wall:f.wall+d,v=u-d;
        card.at.set(u,(350+30*(u+v)-y)/73.484692,v);
      }else foot(card.at,x,y,f.stand||0);
      if(f.glAside)card.at.addScaledVector(side,f.glAside/Math.sqrt(7200));
      // Pull the performance just in front of shallow obstacles in
      // the directed ortho view. Leave the floor, shadows and the
      // physical depth test in free camera views alone.
      // The stall passage can remain active until its door finishes
      // closing. Restore the whole card on the outward step. Include
      // other guests in the same aisle, still hiding shut-door poses.
      // Guests release the stall before walking to the sinks. Their
      // cards still need clearance inside the 3 x 5 tile partition.
      const aisle=cam.show==='restroom-gag' && f.emName &&
        (f.stall || (f.u>=0 && f.u<3 && f.v>=3 && f.v<8)) && (!f.inDoor || f.thruOut);
      if(directed && !controls.manual && !f.onFloor && (aisle || (f.glFeatured && !f.thru))){
        const dz = cam.show==='restroom-gag' ? 2.25 :
          f.glRole==='black-hole' || f.glRole==='aristortle' || f.glRole==='quickdraw' ? 1.05 : .43;
        card.at.x+=toward.x*dz; card.at.y+=toward.y*dz; card.at.z+=toward.z*dz;
      }
      // Solid texels on physical fixtures occlude both the walker and
      // its asynchronous visibility query. Keep glows and fades blended.
      card.solid=!!f.wall&&!f.plus&&f.alpha===1;
      card.distance=-temp.copy(card.at).applyMatrix4(camera.matrixWorldInverse).z;
    }
    // Premultiplied translucent cards draw far to near with room depth
    // testing on. Sort entire actors, keeping face, hat and items together.
    // Keep duelist props and the shrinking guests together over translucent
    // bystanders and the portal. The room still depth-tests every texel.
    items.sort((a,b)=>b.card.solid-a.card.solid||a.card.announcement-b.card.announcement||!!a.glFeatured-!!b.glFeatured||b.card.distance-a.card.distance||a.z-b.z);
    runs.length=0;
    for(const f of items){
      base=f.card;ground=f.onFloor;wall=f.wall;hard=!!f.hard&&!!f.wall;
      if(runs.at(-1)?.solid!==base.solid)runs.push({tex:[],start:n/stride,solid:base.solid});
      // Fade a person out over the last 90 cm before crossing the lens.
      const proximity=away&&!wall?T.MathUtils.smoothstep(base.distance,.35,1.25):1;
      if(!proximity)continue;
      if(f.seatAt){
        if(live){
          if(!queries.has(f.speaker)){
            const start=n/stride;
            quad(-6,-27,12,12,unit,0,0,1);
            bodies.push({walker:f.speaker,start,end:n/stride});
          }
          continue;
        }
        const inf=seatAtlas.face(f.emName);
        if(inf?.frames){
          const h=43,w=Math.min(56,h*inf.w/inf.h);
          const start=n/stride;
          quad(-w*(.5+inf.mx),-h*(1+inf.mt),w*(1+2*inf.mx),h*(1+inf.mt),
            faces.frameOf(inf,0,stamp),0,0,proximity,null,white,false,0,.8,inf);
          if(f.speaker&&!queries.has(f.speaker))bodies.push({walker:f.speaker,start,end:n/stride});
        }
        continue;
      }
      if(f.ticket){
        const it=f.ticket;
        quad(-it.w/2,-it.h/2,it.w,it.h,frameUV(it),f.z,2,f.alpha,f.pose);
        continue;
      }
      if(f.portrait){
        const w=f.portrait,inf=faceFor(w);
        if(inf?.frames){
          const uv=atlas.frameOf(inf,w.glPhase,w.time??stamp);
          // A dynamic cell samples shutter time but belongs to this draw.
          // Protect it from another instance of the same animated emote.
          if(w.time!=null && 'used' in uv)uv.used=stamp;
          quad(f.x-inf.mx*f.w,f.y-inf.mt*f.h,f.w*(1+2*inf.mx),f.h*(1+inf.mt),
            uv,f.z,0,f.alpha,f.pose,white,!!w.glFlip,0,1,inf);
        }
        continue;
      }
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
            batch={tex:[],start:n/stride,solid:base.solid};
            runs.push(batch);
          }
          slot=batch.tex.push(f.texture)-1;
        }
        quad(f.x,f.y,f.w,f.h,f.uv,f.z,3+slot+(f.plus?units.length:0),f.alpha,f.pose);
        continue;
      }
      actor(f,proximity);
    }

    faces.flushMips();
    const ghost=room.ghost,ghostTex=ghost&&renderer.properties.get(ghost.depth).__webglTexture;
    // (again after every pass drawn by three.js in between)
    function bind(){
    gl.bindVertexArray(vao);gl.useProgram(program);
    gl.activeTexture(gl.TEXTURE1);gl.bindTexture(gl.TEXTURE_2D,props);
    gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,faces.tex);
    gl.uniformMatrix4fv(vp,false,controls.viewProjection.elements);
    cardUp();gl.uniform3f(up,upright.x,upright.y,upright.z);
    gl.uniform3f(right,side.x,side.y,side.z);

    gl.uniform1f(lens,away?route.lens:controls.perspective);
    gl.uniform1f(ghostAmount,ghostTex?ghost.opacity:0);
    gl.activeTexture(gl.TEXTURE0+GHOST_UNIT);gl.bindTexture(gl.TEXTURE_2D,ghostTex||null);
    gl.activeTexture(gl.TEXTURE0);
    gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL);gl.depthMask(false);
    gl.disable(gl.CULL_FACE);
    gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);
    gl.bindBuffer(gl.ARRAY_BUFFER,buffer);
    }
    bind();
    gl.uniform1i(words,looks?1:0);
    const snow=room.snowVisible;
    if(n){
      gl.bufferSubData(gl.ARRAY_BUFFER,0,vertices,0,n);
      if(!runs.length)runs.push({tex:[],start:0});
      const cards=depthOnly=>{
        for(let i=0;i<runs.length;i++){
          if(depthOnly&&runs[i].solid)continue;
          const start=i?runs[i].start:0,end=runs[i+1]?.start??n/stride;
          const textures=runs[i].tex;
          for(let j=0;j<units.length;j++){
            gl.activeTexture(gl.TEXTURE0+units[j]);
            gl.bindTexture(gl.TEXTURE_2D,textures[j]||scenery.blank);
          }
          gl.depthMask(depthOnly||!!runs[i].solid);
          if(!live)drawRange(start,end);
        }
      };
      cards(false);
      probeLabels();
      if(looks){
        looks.crowd(()=>{
          if(ahead)ahead.cards.cover();
          bind();gl.uniform1i(cover,1);
          cards(false);
          gl.uniform1i(cover,0);
        });
        bind();
        again=()=>{bind();gl.uniform1i(words,2);cards(false);gl.uniform1i(words,0);};
      }
      // Replay coverage only after the label queries. Writing depth during
      // the sorted alpha pass would let one actor hide the next one's name.
      if(snow){
        gl.colorMask(false,false,false,false);
        gl.uniform1i(weatherDepth,1);
        cards(true);
        gl.uniform1i(weatherDepth,0);
        gl.colorMask(true,true,true,true);
      }
      gl.activeTexture(gl.TEXTURE0);
    }else if(looks)looks.crowd(()=>{if(ahead)ahead.cards.cover();});   // (the hall's half of a flight while nobody speaks)
    if(lamps.length)(shine??=torchPass(gl))(lamps,camera.matrixWorldInverse,camera.projectionMatrix,t/1000,dusk.value*(away?Math.min(1,2**route.stops):1)*(1-.7*room.lights.uniforms.quakePower.value.y));
    gl.bindVertexArray(null);
    renderer.resetState();
    if(snow)room.drawSnow();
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
  // The names and captions, over the filter: sharp and in their own colors.
  function drawWords(){
    if(!again||gl.isContextLost())return;
    renderer.resetState();
    again();
    again=null;
    gl.bindVertexArray(null);
    renderer.resetState();
  }
  return {gpuBusy,expire,draw,drawWords,nameWidth,project,projectRect,visible,collectVisibility,stats:()=>({people,ready,waiting,cards:items.length,occluded:items.filter(f=>f.glPose&&!visible(f)).length,fixtureBytes,scenery:scenery.stats(),quads:n/(4*stride),pollOpen:pollOpenNow,
    routeAtlas:seatAtlas?.stats(),atlas:{...atlas.stats(),cycles,warming:!!warming},size:[canvas.width,canvas.height]})};
}
