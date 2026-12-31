import * as T from 'three';

// Depth of field for the projectionist's booth (owner 30 Dec 2026: "when things are out of focus"). Drawn over the finished
// picture from the room's own depth. A lens: what is `focus` metres away is sharp, the rest spreads over a disc that grows
// with |1/focus - 1/depth|. All four channels are blurred: the cinema screen is a hole in the canvas (the film lies behind).
const VERT='varying vec2 at;void main(){at=uv;gl_Position=vec4(position.xy,0.,1.);}';
const LENS=`uniform sampler2D depth;uniform float near,far,focus,near1,far1;uniform vec2 px;varying vec2 at;
  float metres(vec2 p){float d=texture2D(depth,p).r;return near*far/(far-d*(far-near));}
  // the disc's radius in pixels; below 0 = closer than the focus
  float disc(vec2 p){float k=1./focus-1./metres(p);return k>0.?min(k*far1,far1):max(k*near1,-near1);}`;
export const SPREAD=.0135;   // radius of the disc, as a part of the picture's height, for 1/m

export function makeFocus(renderer,depth){
  const quad=new T.Mesh(new T.PlaneGeometry(2,2)),scene=new T.Scene(),cam=new T.Camera(),size=new T.Vector2();quad.frustumCulled=false;scene.add(quad);
  const half=()=>new T.WebGLRenderTarget(4,4,{type:T.HalfFloatType,depthBuffer:false}),small=half(),soft=half();
  const U={pic:{value:null},depth:{value:depth},soft:{value:soft.texture},small:{value:small.texture},near:{value:.06},far:{value:140},focus:{value:1},near1:{value:0},far1:{value:0},px:{value:new T.Vector2()}};
  const pass=body=>new T.ShaderMaterial({uniforms:U,vertexShader:VERT,fragmentShader:body,depthTest:false,depthWrite:false,toneMapped:false,blending:T.NoBlending});
  const shrink=pass(LENS+`uniform sampler2D pic;void main(){vec4 c=vec4(0.);
    for(int i=0;i<4;i++){vec2 o=vec2(i<2?-.5:.5,i==0||i==2?-.5:.5)*px*2.;c+=texture2D(pic,at+o);}gl_FragColor=c/4.;}`);
  // 40 looks on a spiral. A pixel spreads here if its own disc reaches here; what lies behind can't spread over what is sharp.
  const gather=pass(LENS+`uniform sampler2D small;void main(){
    float me=disc(at),wide=max(near1,far1),mine=abs(me);vec4 sum=vec4(texture2D(small,at).rgb,1.);float a=texture2D(small,at).a,cover=0.;
    for(int i=1;i<=40;i++){
      float t=float(i)*2.39996,r=sqrt(float(i)/40.)*wide;vec2 p=at+vec2(cos(t),sin(t))*r*px;
      float d=disc(p),reach=d>me&&d>0.?min(d,mine):abs(d),w=smoothstep(r-1.5,r+1.5,reach);
      vec4 c=texture2D(small,p);w*=1.+5.*pow(max(c.r,max(c.g,c.b)),6.);
      sum+=vec4(c.rgb,1.)*w;a+=c.a*w;if(d<0.)cover+=smoothstep(r-1.5,r+1.5,-d);
    }
    gl_FragColor=vec4(sum.rgb/sum.a,min(a/sum.a,1.));gl_FragColor.rgb=min(gl_FragColor.rgb,vec3(1.));
    // (whole numbers: how much of a closer, unsharp thing lies over this pixel)
    gl_FragColor.a+=2.*floor(clamp(cover/16.,0.,1.)*64.);}`);
  const mix_=pass(LENS+`uniform sampler2D pic,soft;void main(){
    vec4 s=vec4(0.);float over=0.;
    for(int i=0;i<4;i++){vec2 o=vec2(i<2?-1.:1.,i==0||i==2?-1.:1.)*px;ivec2 q=ivec2((at+o)*vec2(textureSize(soft,0)));vec4 c=texelFetch(soft,clamp(q,ivec2(0),textureSize(soft,0)-1),0);
      float n=floor(c.a/2.+.0001);over+=n/64.;s+=vec4(c.rgb,c.a-2.*n);}
    s/=4.;over/=4.;
    float k=max(smoothstep(.6,2.2,abs(disc(at))),smoothstep(.02,.5,over));
    gl_FragColor=mix(texture2D(pic,at),s,k);}`);
  // how far away the thing under one point is: the nearest of a few looks around it, read back without waiting for the GPU
  const spot=new T.WebGLRenderTarget(1,1,{type:T.FloatType,depthBuffer:false}),got=new Float32Array(4);U.look={value:new T.Vector2()};U.wide={value:new T.Vector2()};let asking=false;
  const probe=pass(LENS+`uniform vec2 look,wide;void main(){float z=metres(look);
    for(int i=0;i<8;i++){float t=float(i)*.7854;z=min(z,metres(look+vec2(cos(t),sin(t))*wide));}gl_FragColor=vec4(z,0.,0.,1.);}`);
  Object.assign(U,{was:{value:null},row:{value:new T.Vector3()},from:{value:0}});
  const keep=pass(LENS+`uniform sampler2D was;uniform vec3 row;uniform float from;void main(){
    if(from+metres(at)*dot(row,vec3(at*2.-1.,1.))<0.)discard;gl_FragColor=texture2D(was,at);}`);
  let pic=null;
  const draw=(m,to)=>{quad.material=m;renderer.setRenderTarget(to);renderer.render(scene,cam);};
  return {
    /** focus in metres; blur: how strong for what lies behind and in front (1 = the lens at full zoom) */
    draw(lens,focus,behind,before){
      renderer.getDrawingBufferSize(size);
      const w=size.x,h=size.y;
      if(!pic||pic.image.width!==w||pic.image.height!==h){pic?.dispose();pic=new T.FramebufferTexture(w,h);pic.minFilter=pic.magFilter=T.LinearFilter;pic.generateMipmaps=false;
        for(const t of [small,soft])t.setSize(Math.ceil(w/2),Math.ceil(h/2));}
      renderer.copyFramebufferToTexture(pic);
      U.pic.value=pic;U.near.value=lens.near;U.far.value=lens.far;U.focus.value=focus;U.px.value.set(1/w,1/h);U.far1.value=SPREAD*h*behind;U.near1.value=SPREAD*h*before;
      const auto=renderer.autoClear;renderer.autoClear=false;
      try{draw(shrink,small);draw(gather,soft);draw(mix_,null);}finally{renderer.setRenderTarget(null);renderer.autoClear=auto;}
    },
    /** metres in front of the lens at a point (-1..1), as a promise; null while one is under way */
    measure(lens,x,y){
      if(asking)return null;asking=true;
      U.near.value=lens.near;U.far.value=lens.far;U.look.value.set(x/2+.5,y/2+.5);U.wide.value.set(.0035,.006);
      const auto=renderer.autoClear;renderer.autoClear=false;
      try{draw(probe,spot);}finally{renderer.setRenderTarget(null);renderer.autoClear=auto;}
      return renderer.readRenderTargetPixelsAsync(spot,0,0,1,1,got).then(()=>got[0],()=>null).finally(()=>{asking=false;});
    },
    /** puts back `picture` where the room is nearer than the plane z = `plane` (the booth itself, under a filter drawn over the hall) */
    keep(lens,picture,plane){
      const e=lens.matrix.elements,t=Math.tan(lens.fov*Math.PI/360);
      U.was.value=picture;U.near.value=lens.near;U.far.value=lens.far;U.row.value.set(e[2]*t*lens.aspect,e[6]*t,-e[10]);U.from.value=e[14]-plane;
      const auto=renderer.autoClear;renderer.autoClear=false;
      try{draw(keep,null);}finally{renderer.autoClear=auto;}
    },
    warm(){for(const m of [shrink,gather,mix_,probe,keep]){quad.material=m;renderer.compile(scene,cam);}},
  };
}
