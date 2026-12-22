// The same exterior volume for the weather cycle and panel presets.
// The second half of the draw range only runs during a storm.
import * as T from 'three';
import {nightShader} from './three-lights.js';

// Keep deposits and air dim together. Only airborne flakes get full light.
const LIT='.25',AIR='.5',FALL='1.';

// Shared by the linked roof, sign snow and the separate winter rolls.
export const snowRelief=`
  float snowHash(vec2 p){
   vec3 a=fract(p.xyx*vec3(.1031,.103,.0973));
   a+=dot(a,a.yzx+33.33);
   return fract((a.x+a.y)*a.z);
  }
  float snowNoise(vec2 p){
   vec2 cell=floor(p),f=fract(p);
   f=f*f*(3.-2.*f);
   return mix(mix(snowHash(cell),snowHash(cell+vec2(1.,0.)),f.x),
              mix(snowHash(cell+vec2(0.,1.)),snowHash(cell+1.),f.x),f.y);
  }
  // Along and across the prevailing (+X, -Z) wind. This is the same
  // bed in the vertex and fragment shaders, including at atlas seams.
  vec2 combSpace(vec2 q){
    float u=.75*q.x-.66*q.y, v=.82*q.x+.57*q.y;
    float bend=snowNoise(vec2(.31*u,.94*v))-.5;
    float path=v+.49*bend+.116*sin(.84*u+1.94*v)+.052*sin(2.06*u-.8*v);
    return vec2(u,path);
  }
  // Noise at two lengths breaks and rejoins the drifts. Use a
  // continuous height field so the snow does not repeat in rows.
  float channels(vec2 uv){
    float slope=snowNoise(uv*vec2(.34,2.1));
    float bed=snowNoise(uv*vec2(.53,4.7)+vec2(4.6,3.8));
    return .57*slope+.43*bed;
  }
  float relief(vec2 q){
    vec2 uv=combSpace(q);
    return .011+.061*(channels(uv)-.45);
  }
`;
// The carving asks for ten to fifteen noise values a pixel. Pixel shaders read the same lattice of hashes from a texture
// woven once (weave below), a quarter of the noise cost (perf, 22 Dec 2026). Exact for cells within 1024 of the origin, which holds
// every drift and groove; the finest dust repeats beyond that.
export const snowLattice={value:null};
const LATTICE=2048;
const woven=snowRelief.replace(/float snowNoise\(vec2 p\)\{[^]*?f\.y\);\n  \}/,`float snowNoise(vec2 p){
   vec2 cell=floor(p),f=p-cell;
   f=f*f*(3.-2.*f);
   return textureLod(snowLattice,(cell+f+.5)/${LATTICE}.,0.).r;
  }`);
function weave(renderer){
  const target=new T.WebGLRenderTarget(LATTICE,LATTICE,{type:T.HalfFloatType,format:T.RedFormat,depthBuffer:false,
    generateMipmaps:false,minFilter:T.LinearFilter,magFilter:T.LinearFilter,wrapS:T.RepeatWrapping,wrapT:T.RepeatWrapping});
  const quad=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({depthTest:false,depthWrite:false,toneMapped:false,blending:T.NoBlending,
    vertexShader:'void main(){gl_Position=vec4(position.xy,0.,1.);}',
    fragmentShader:snowRelief+`void main(){vec2 cell=floor(gl_FragCoord.xy);cell-=${LATTICE}.*step(${LATTICE/2}.,cell);gl_FragColor=vec4(snowHash(cell));}`}));
  quad.frustumCulled=false;
  const was=renderer.getRenderTarget();
  try{renderer.setRenderTarget(target);renderer.render(quad,new T.Camera());}finally{renderer.setRenderTarget(was);}
  quad.geometry.dispose();quad.material.dispose();
  snowLattice.value=target.texture;
}
export const wovenRelief=`uniform highp sampler2D snowLattice;
${woven}
`;
export const windCarving=`${wovenRelief}
  uniform float blizzard;
  const float snowLit=${LIT};
  // Bare oval at the footing. The split wind deposits a tapering
  // tongue of snow on the lee side of each existing stack.
  vec3 wake(vec2 q){
   vec2 d=vec2(.75*q.x-.66*q.y,.66*q.x+.75*q.y);
   // Even at minimum scour, the bare patch ends at |d.x+.105|=1.28/2.12.
   // The snow tongue and its shadow both end at 2.36.
   if(d.x<-.71||d.x>2.36)return vec3(0.);
   float scour=snowNoise(d*vec2(4.,15.))-.5;
   vec2 pit=(d+vec2(.105,0.))*vec2(2.12,2.93);
   float bare=1.-smoothstep(.43,1.1,length(pit)+.36*scour);
   float run=max(.0,d.x);
   float w=mix(.275,.037,smoothstep(.23,2.5,run));
   float tail=smoothstep(.12,.52,run)*(1.-smoothstep(1.03,2.36,run));
   float crosswind=(d.y+.04*sin(4.*run)+.018*scour)/w;
   float secondary=crosswind-.9;
   float ridge=exp(-3.7*crosswind*crosswind)+.41*exp(-15.*secondary*secondary);
   ridge*=.44+.91*snowNoise(d*vec2(2.5,35.));
   float lee=crosswind-.55;
   float shadow=tail*exp(-3.4*lee*lee);
   return vec3(bare,tail*ridge,shadow);
  }
  vec3 carved(vec3 rgb,vec3 p,float roll){
    vec2 q=p.xz;
    vec2 uv=combSpace(q);
    float chips=snowNoise(uv*vec2(4.,22.))-.5;
    float dust=snowNoise(uv*vec2(18.,76.))-.5;
    float grain=snowNoise(q*119.)-.5;
    uv.y+=.067*chips+.017*dust;
    float bed=channels(uv);
    float flutes=snowNoise(uv*vec2(.67,9.));
    float lines=snowNoise(uv*vec2(1.47,28.));
    // A lip catches the light on the windward slope and casts a
    // short blue shadow below. Small grooves split off on that slope.
    float slope=bed-channels(uv-vec2(0.,.111));
    float ridge=.59*bed+.225*flutes+.105*lines+.08*chips+.03*dust;
    float height=ridge+.46*slope;
    float crest=smoothstep(.48,.71,height);
    float cut=1.-smoothstep(.31,.625,height);
    float lit=.225+.46*ridge+.21*flutes+.27*chips+.18*dust;
    vec3 powder=vec3(.82,1.,1.47)*(lit+1.66*crest);
    vec3 blue=vec3(.031,.075,.174)*(.83+.57*lines+.29*chips);
    vec3 snow=mix(powder,blue,cut);
    snow*=1.+.38*grain+.36*dust;
    vec3 vent=vec3(0.);
    if(q.x<0.&&q.y<9.&&p.y<3.56){
      vent=max(wake(q-vec2(-4.38,4.65)),wake(q-vec2(-3.91,7.65)));
      vent=max(vent,max(wake(q-vec2(-.66,3.75)),wake(q-vec2(-.60,7.9))));
      vent=max(vent,wake(q-vec2(-3.,0.)));
    }else if(q.x>19.&&q.y<4.&&p.y<3.){
      vent=wake(q-vec2(20.75,3.35));
    }else if(q.y>17.&&p.y<1.78){
      vent=wake(q-vec2(6.4,19.35));
    }
    // A little scooped shadow below the windrows makes the lee tail
    // readable even where it crosses a light patch of the roof.
    snow=mix(snow,blue,.96*smoothstep(.0,.68,vent.z));
    snow+=vec3(3.2,3.8,4.52)*vent.y*(.74+.86*chips);
    // Soften the carving around its display midtone, before exposing
    // the bare vent footings. Leave the actual relief and rim intact.
    snow=mix(vec3(.26,.34,.54),snow,.41);
    snow=mix(snow,vec3(.015,.031,.064)*(.9+.49*grain),vent.x);
    vec3 rim=vec3(.81,1.,1.38)*(.68+.33*lines+.27*chips+.17*grain);
    // On the rolled edge the horizontal map would stretch vertically.
    // Fade into a finer, side-facing dusting as the slope turns down.
    vec3 n=normalize(cross(dFdx(p),dFdy(p)));
    float top=smoothstep(.22,.91,n.y);
    if(top<1.){
      vec2 side=vec2(q.x-q.y,p.y);
      float frost=snowNoise(side*vec2(23.,12.));
      float speck=snowNoise(side*79.);
      vec3 face=mix(vec3(.091,.161,.31),vec3(.68,.89,1.34),.41+.34*n.y);
      snow=mix(face*(.37+.65*frost+.57*speck),snow,top);
    }
    return mix(rgb,mix(snow,rim,.61*roll)*snowLit,blizzard);
  }
  // The original cap consists of overlapping round shells. Shade across
  // their joins by height, independent of each shell's reflective rim.
  vec3 matteCap(vec3 rgb,vec3 p){
    bool neon=p.y>5.6;
    float base=neon?5.89:(p.z>3.32?4.92:4.42);
    float arc=neon?p.x:p.z;
    float h=p.y-base;
    float sweep=arc+.66*h+.043*sin(6.7*arc)+.009*snowNoise(vec2(arc*11.,h*29.));
    float flutes=snowNoise(vec2(sweep*12.,h*3.1));
    float fine=snowNoise(vec2(sweep*43.,h*12.));
    float dust=snowNoise(vec2(arc*117.,h*143.));
    float up=smoothstep(-.023,.278,h+.091*flutes+.036*fine);
    vec3 gray=mix(vec3(.07,.119,.23),vec3(1.08,1.24,1.68),up);
    return mix(rgb,gray*(.49+.44*flutes+.32*fine+.23*dust)*snowLit,blizzard);
  }
`;


// A shallow displaced sheet above the wet road. Only the Blizzard pass
// draws it. The walking surface, lane positions and parked set stay put.
function packedSnow(lights,wind){
  // 35 x 4.9 on the ground around (5.5, 11.61). Written directly: PlaneGeometry with its turn, normals and uvs, which the
  // shader never reads, took 35 ms in the background of a fresh page (perf 22 Dec 2026).
  const nx=840,nz=148,wide=nx+1,place=new Float32Array(wide*(nz+1)*3),cells=new Uint32Array(nx*nz*6);
  for(let j=0,k=0;j<=nz;j++)for(let i=0;i<=nx;i++,k+=3){
    place[k]=Math.fround(i*(35/nx)-17.5)+5.5;
    place[k+2]=Math.fround(j*(4.9/nz)-2.45)+11.61;
  }
  for(let j=0,k=0;j<nz;j++)for(let i=0;i<nx;i++){
    const a=i+wide*j,b=a+wide;
    cells[k++]=a;cells[k++]=b;cells[k++]=a+1;
    cells[k++]=b;cells[k++]=b+1;cells[k++]=a+1;
  }
  const grid=new T.BufferGeometry();
  grid.setAttribute('position',new T.BufferAttribute(place,3));
  grid.setIndex(new T.BufferAttribute(cells,1));
  grid.boundingBox=new T.Box3(new T.Vector3(-12,0,9.16),new T.Vector3(23,0,14.06));
  grid.boundingSphere=new T.Sphere(new T.Vector3(5.5,0,11.61),Math.hypot(17.5,2.45)+.001);
  const road=new T.Mesh(grid,new T.ShaderMaterial({
    uniforms:{...lights.uniforms,wind,fixture:{value:0}},
    defines:{FINISH_walksnow:1},transparent:true,depthWrite:true,
    vertexShader:`
      uniform float blizzard;
      uniform vec4 motorists[8];
      uniform int motorCount;
      varying vec3 site,slope;
      varying float rut,bank,cover,pushed;
      // The wind meets the left post first and fans out across the walk.
      float wedge(vec2 p){
        float along=.76*(p.x-p.y),crosswind=.71*(p.x+p.y);
        float radius=.16+.39*max(-along,0.);
        return exp(-abs(along)*(along>0.?8.:2.6)-crosswind*crosswind/(radius*radius));
      }
      float drift(vec2 p,out float rut,out float bank){
        float x=p.x,z=p.y;
        float wave=sin(x*4.1+.63*sin(z*6.+x*2.))+sin(x*2.7+z*2.);
        float fold=sin(10.*(z+.83*x)+1.2*wave)+.34*sin(22.*(z+.9*x)+wave);
        float run=z+.014*sin(3.*x)+.008*wave;
        float lane=min(abs(run-11.),abs(run-12.75));
        float wheel=abs(lane-.32);
        float fillAmount=.77+.13*wave+.08*fold;
        rut=(1.-smoothstep(.049,.139,wheel))*clamp(fillAmount,.28,1.);
        float lip=1.-smoothstep(.0,.076,abs(wheel-.134));
        float base=.101+.007*wave+.005*fold-.041*rut+.023*lip;
        float edge=min(z-10.50,13.63-z);
        float border=abs(edge-.03-.053*wave);
        float width=.67+.13*wave;
        bank=(.24+.046*wave+.04*fold)*pow(max(0.,1.-border/width),1.6);
        // Keep a powder apron on the paving, including the boarding bay.
        float walk=.056+.007*wave+.004*fold;
        float stop=max(wedge(p-vec2(-.08,10.1)),wedge(p-vec2(2.8,10.1)));
        stop=max(stop,.76*max(wedge(p-vec2(-.08,9.23)),wedge(p-vec2(2.8,9.23))));
        // Round the peaks right against the supports.
        bank+=stop*(1.68-.79*stop)*(.45+.038*fold);
        float apron=mix(walk,base,smoothstep(-.36,.05,edge));
        return (apron+bank)*smoothstep(9.16,9.34,z)*(1.-smoothstep(13.92,14.06,z));
      }
      void main(){
        vec2 p=position.xz;
        float a,b;
        vec2 dx=vec2(.044,0.);
        float h=drift(p,rut,bank);
        slope=vec3(drift(p-dx,a,b)-drift(p+dx,a,b),.088,drift(p-dx.yx,a,b)-drift(p+dx.yx,a,b));
        pushed=0.;
        for(int i=0;i<8;i++){
          if(i>=motorCount)break;
          vec4 car=motorists[i];
          vec2 q=p-car.xy;
          float span=abs(car.z),side=span>1.?.418:.354;
          if(abs(q.x)>span+1.5||abs(q.y)>1.3)continue;
          // Overlap smooth footprints by maximum, so the two ridges
          // meet in a rounded shoulder without a spike at the corner.
          vec2 corner=vec2(q.x+span+.09,q.y-side-.025);
          vec2 curl=vec2(1.65*(corner.x-corner.y),3.7*(corner.x+corner.y));
          vec2 skirt=vec2(3.*max(0.,abs(q.x)-span),5.*(q.y-side-.035));
          vec2 end=vec2(4.*corner.x,4.*max(0.,abs(q.y)-side));
          pushed=max(pushed,max(exp(-dot(curl,curl)),max(.53*exp(-dot(skirt,skirt)),.65*exp(-dot(end,end)))));
        }
        float lift=.09*pushed;
        bank+=lift;
        // Build from the street up. The depth seen by feet and flakes
        // follows the fade continuously, including interrupted fades.
        cover=smoothstep(.011,.04,h+lift);
        site=vec3(p.x,mix(.01332,h+lift,blizzard),p.y);
        gl_Position=projectionMatrix*modelViewMatrix*vec4(site,1.);
      }`,
    fragmentShader:nightShader+`
      uniform float wind,blizzard;
      uniform vec4 stairwell;
      varying vec3 slope;
      varying float rut,bank,cover,pushed;
      void main(){
        vec2 p=site.xz;
        vec3 n=normalize(slope);
        vec2 comb=vec2(p.x-p.y,.85*p.x+p.y);
        float coarse=aggregate(comb*vec2(2.,11.));
        float fine=aggregate(comb*vec2(16.,62.));
        float grain=aggregate(p*137.);
        float key=smoothstep(.03,1.,dot(n,vec3(-.25,.78,-.57))+.21*coarse+.09*fine);
        float track=clamp(rut+.32*coarse+.24*fine,0.,1.);
        float tread=aggregate(p*vec2(18.,71.))+.16*sin(94.*p.x+33.*p.y);
        float clods=aggregate(p*vec2(29.,34.))+.55*grain;
        float ridge=smoothstep(.03,.24,bank);
        float crust=smoothstep(.025,.15,abs(track-.3));
        float rutEdge=(1.-crust)*max(0.,.39+.99*clods);
        // Keep a broken white lip on each wheel groove, and a deep
        // blue bottom interrupted by clumps of newly deposited snow.
        vec3 ice=mix(vec3(.045,.088,.19),vec3(.31,.53,.98),key*key);
        ice+=vec3(2.96,3.53,4.76)*(ridge*key*key+rutEdge);
        ice*=max(.2,1.+.47*coarse+.42*fine+.42*grain);
        float compact=smoothstep(.18,.65,track-.2*tread);
        ice=mix(ice,vec3(.036,.073,.154)*(1.+.54*tread+.57*fine),compact);
        ice+=vec3(.86,1.,1.31)*smoothstep(.15,.55,clods)*smoothstep(.12,.34,rut);
        // Keep the headlight footprints and contact shadows but scatter
        // light off the powder diffusely, without an amber road reflection.
        vec3 lit=street(site,ice);
        float bounce=dot(lit,vec3(.27,.59,.14));
        vec3 color=mix(lit,vec3(.63,.86,1.39)*bounce,.93);
        // Keep raised curb faces lit above the projected car shadow.
        color=max(color,ice*ridge*.77);
        color+=frontage(p.x,p.y)*(.055+.18*key)*(1.-smoothstep(9.44,10.64,p.y));
        vec3 powder=vec3(.92,1.03,1.25)*(.22+.68*pushed+.18*bounce+.15*fine);
        color=mix(color,powder,.62*smoothstep(.02,.66,pushed)*(1.-.84*ridge));
        // Long, intermittent ribbons of powder skim across the grooves.
        vec2 flow=vec2(p.x-.84*wind,p.y+.065*sin(2.6*p.x+.38*wind));
        float veil=aggregate(flow*vec2(.81,9.))+.39*aggregate(flow*vec2(3.,43.));
        color+=vec3(1.05,1.19,1.56)*smoothstep(.21,.56,veil);
        // (stairwell: the subway entrance's opening, three-props.js; no storm snow lies across the steps)
        if(cover<=0.||site.x>stairwell.x&&site.x<stairwell.y&&site.z>stairwell.z&&site.z<stairwell.w)discard;
        gl_FragColor=vec4(color*${LIT},blizzard*cover);
      }`
  }));
  road.name='BlizzardRoad';
  road.renderOrder=-2;
  road.add(wheelPowder(road.material.uniforms));
  return road;
}

// Loose powder over the compacted base. Two small soft plumes per vehicle,
// anchored to the upwind bumper and the exposed wheels. No depth writes.
function wheelPowder(uniforms){
  const patches=new T.InstancedBufferGeometry().copy(new T.PlaneGeometry(1,1));
  patches.instanceCount=16;
  const plume=new T.Mesh(patches,new T.ShaderMaterial({
    uniforms,transparent:true,depthWrite:false,
    vertexShader:`
      uniform vec4 motorists[8];
      uniform int motorCount;
      varying vec2 st;
      varying float seed;
      void main(){
        int i=gl_InstanceID/2;
        if(i>=motorCount){
          gl_Position=vec4(2.,2.,2.,1.);return;
        }
        vec4 car=motorists[i];
        float span=abs(car.z),side=span>1.?.418:.354;
        bool corner=gl_InstanceID%2==0;
        vec2 center=car.xy+(corner?vec2(-span-.21,side+.06):vec2(-.22,side+.16));
        vec3 p=vec3(center.x,corner?.16:.116,center.y);
        vec4 view=modelViewMatrix*vec4(p,1.);
        st=2.*uv-1.;
        seed=float(gl_InstanceID)*7.13;
        view.xy+=position.xy*(corner?vec2(1.23,.32):vec2(1.32,.22));
        view.y-=st.x*(corner?.035:.167);
        // Tilt the bottom of the spray toward the viewer so its soft
        // falloff clears the snow below the tires.
        view.z+=.12-.25*st.y;
        gl_Position=projectionMatrix*view;
      }`,
    fragmentShader:`
      uniform float wind;
      varying vec2 st;
      varying float seed;
      ${windCarving}
      void main(){
        vec2 p=st;
        p.y-=.14*sin(3.*p.x+seed+.8*wind);
        vec2 q=vec2(p.x-1.6*wind+seed,p.y);
        float fine=snowNoise(q*vec2(6.,19.));
        float mist=snowNoise(q*vec2(2.,5.))+.57*(fine-.5);
        float grain=snowNoise(q*vec2(19.,61.));
        float density=(1.-smoothstep(.0,.88,dot(p,p)))*smoothstep(.22,.91,mist+.20*grain);
        gl_FragColor=vec4(vec3(1.65,1.87,2.1)*(.73+.47*fine)*snowLit,blizzard*.15*density);
      }`
  }));
  plume.name='Wheel powder';
  plume.renderOrder=-1;
  plume.frustumCulled=false;
  return plume;
}


// One eight-second lull per 66 s, offset by up to 12 s either way.
// Vary the phase quadratically to avoid a beat. Use the same clock as
// Snowstorm so joining or interrupting a fade never restarts the wind.
function snowGust(t,blizzard){
  let gust=0;
  if(blizzard){
    const seconds=t*.001,slot=Math.floor(seconds/66);
    const center=slot*66+33+12*Math.sin(1.7*slot*slot);
    // Gust .84 to 1 gives wind 5.224 to 5.8, easing for 4 s each way.
    gust=.84+.16*T.MathUtils.smoothstep(Math.abs(seconds-center),0,4);
    if(blizzard===1)return gust;
  }
  const storm=.5+.32*Math.sin(t*.0017)+.18*Math.sin(t*.0039);
  return blizzard?storm+(gust-storm)*blizzard:storm;
}

export function snowfall(weather,root,lights){
  // Composite the outdoor air behind the cards. Physical flakes follow
  // the cards and test their depth. DOM speech is above both passes.
  const scene=new T.Scene(),fogScene=new T.Scene();
  const count=16500,westSeeds=1152,xyz=new Float32Array((count*2+westSeeds)*3);
  // Local seed keeps the distribution stable without changing the room RNG.
  let state=94;
  function sample(){
    state=(Math.imul(state,1664525)+1013904223)>>>0;
    return state/4294967296;
  }
  for(let i=0;i<xyz.length;i+=3){
    xyz[i]=sample()*30-10;
    xyz[i+1]=sample()*7;
    xyz[i+2]=sample()*26-9;
  }
  const geo=new T.BufferGeometry();
  geo.setAttribute('position',new T.BufferAttribute(xyz.subarray(0,count*2*3),3));
  const uniforms={time:{value:0},weights:{value:new T.Vector4()},gain:{value:1},pixels:{value:540},
    wind:{value:0},gust:{value:0},wet:{value:0},blizzard:lights?.uniforms.blizzard??{value:0},snowLattice,
    roomView:{value:1},roomDepth:{value:null},worldFromClip:{value:new T.Matrix4()}};
  // Only the exterior composite needs the resolved room surface. Flakes live in world
  // space, including the air in front of the glass when it fades away.
  const exterior=`
    uniform highp sampler2D roomDepth;
    uniform mat4 worldFromClip;
    vec3 surface(){
      vec2 uv=gl_FragCoord.xy/vec2(textureSize(roomDepth,0));
      float depth=texelFetch(roomDepth,ivec2(gl_FragCoord.xy),0).r;
      vec4 p=worldFromClip*vec4(vec3(uv,depth)*2.-1.,1.);
      return p.xyz/p.w;
    }
    float exposureAt(vec3 p){
      // The solid west wall behind the shelter is outdoors. Keep the
      // threshold, glass and top edges protected until the outer sill.
      float sill=p.x<2.99&&p.y>.04?8.86:9.06;
      float edge=max(max(-p.x-.31,p.x-13.09),max(-p.z-.43,p.z-sill));
      float side=smoothstep(0.,.26,edge);
      float roof=smoothstep(3.35,3.54,p.y);
      return max(max(side,roof),1.-smoothstep(-.4,-.17,p.y));
    }`;
  const flakes=new T.Points(geo,new T.ShaderMaterial({
    uniforms,transparent:true,depthWrite:false,
    vertexShader:`
      uniform float time,pixels,gain,wind,gust,wet,blizzard;
      uniform vec4 weights;
      varying float alpha,light,stretch;
      varying vec2 direction;
      void main(){
        float seed=fract(position.x*73.42+position.z*7.61);
        float size=fract(position.y*9.15);
        float storm=weights.w;
        float drift=fract(position.z*9.31+position.y*31.87);
        float speed=fract(position.x*37.81+position.y*18.23);
        vec3 p=position;
        p.y=mod(p.y-time*(.76+size*.45),7.);
        // Advect along the road. Integrate velocity so a fade never
        // rewinds the snow or displaces the entire field at once.
        p.x=mod(p.x+10.+wind*(.51+.91*drift),30.)-10.;
        p.x+=.18*sin(time+position.z)+.42*weights.z*sin(time*.8+p.y*.4);
        p.z+=.12*cos(position.y+time);
        // Test the center after wind and flutter, never the projected floor.
        bool outside=p.z>9.14||p.z<-.2||p.x<-.2||p.x>13.2;
        float density=size<.72?weights.x:weights.y;
        float amount=smoothstep(seed*.96,seed*.96+.04,density*.5);
        if(gl_VertexID>=${count})amount*=storm;
        alpha=outside?amount*min(.92,gain*(.38+size*.5)):0.;
        alpha*=1.-blizzard;
        if(alpha<.005){gl_Position=vec4(2.,2.,2.,1.);gl_PointSize=1.;return;}
        float lamp=min(abs(p.x+4.35),abs(p.x-5.07));
        vec2 delta=vec2(lamp,p.z-10.11);
        light=storm*max(0.,1.-.24*dot(delta,delta))*max(0.,1.-.22*abs(p.y-1.6));
        float sweep=storm*(.62+.38*gust);
        // A mix of short tumbling flakes and thin windblown streaks.
        // Vary the aspect independently of diameter and screen coverage.
        stretch=1.+sweep*(.24+5.25*speed*speed+.7*light);
        direction=normalize(vec2(.26+1.14*drift+.34*gust,1.17-.52*speed+.17*size));
        gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);
        float d=(.012+.023*size)*(1.+wet*(.38+1.46*size*size));
        d*=mix(1.,.65+.72*size,storm);
        gl_PointSize=clamp(pixels*projectionMatrix[1][1]*d*stretch/gl_Position.w,1.3,64.);
      }`,
    fragmentShader:`
      varying float alpha,light,stretch;
      varying vec2 direction;
      void main(){
        vec2 d=gl_PointCoord-.5;
        float along=dot(d,direction);
        float across=dot(d,vec2(-direction.y,direction.x))*stretch;
        float taper=smoothstep(1.,4.,stretch);
        across*=1.-.83*along*taper;
        float a=alpha*(1.-smoothstep(.15,.5,length(vec2(along,across))))*(1.+taper*.78*along);
        if(a<.01)discard;
        gl_FragColor=vec4(mix(vec3(.88,.93,1.),vec3(1.,.89,.71),light),a);
      }`
  }));
  flakes.name='Snowfall';
  flakes.frustumCulled=false;
  scene.add(flakes);

  // Narrow instanced quads keep the streaks thin even when a zoom
  // would exceed the point-size limit. Share the seeded flake volume.
  const strips=new T.InstancedBufferGeometry().copy(new T.PlaneGeometry(1,1));
  // Three offsets per seed in Blizzard only. Keep the point field and
  // its seed sequence identical for Snow and Snowstorm.
  const copies=3;
  strips.instanceCount=xyz.length/3*copies;
  strips.setAttribute('origin',new T.InstancedBufferAttribute(xyz,3,false,copies));
  const rates={value:new T.Vector2()};
  const streaks=new T.Mesh(strips,new T.ShaderMaterial({
    uniforms:{...uniforms,rates},transparent:true,depthWrite:false,
    vertexShader:`
      attribute vec3 origin;
      uniform float time,wind,gust,blizzard,gain,pixels;
      uniform vec2 rates;
      varying vec2 st;
      varying float strength,warm;
      void main(){
        float size=fract(origin.y*9.15);
        float speed=.78+.64*fract(origin.z*9.31+origin.y*31.87);
        float slope=.89+.11*fract(origin.x*37.81+origin.y*18.23);
        // Extend the shared particle volume to cover both near roofs,
        // including the air above them on the wide camera sightline.
        vec3 p=origin+float(gl_InstanceID%${copies})*vec3(13.71,4.24,8.35);
        // A little more blowing snow over the exposed west roof. The
        // extra seeds travel at the same speed and taper off at its edge.
        bool west=gl_InstanceID>=${count*2*copies};
        vec2 span=west?vec2(20.,22.):vec2(42.,40.);
        p.xz=mod((p.xz+vec2(10.,9.))*span/vec2(30.,26.)+
                 1.48*wind*speed*vec2(1.,-slope),span)-vec2(10.,9.);
        p.y=mod(1.51*p.y-time*(.76+size*.45),10.57);
        // A fast front overtakes the flakes. A shorter rolling wave
        // turns them up and down in pockets at different depths.
        // Differentiate both offsets so the blur follows the actual path.
        float along=p.x-p.z;
        float frontPhase=.10*along-.64*wind+.13*p.y;
        float curlPhase=.69*along+.8*(p.x+p.z)+1.4*p.y-.51*wind;
        vec2 s=sin(vec2(frontPhase,curlPhase)),c=cos(vec2(frontPhase,curlPhase));
        float surge=smoothstep(.32,1.,c.x);
        vec3 flow=vec3(1.,0.,-slope);
        vec3 velocity=1.48*speed*rates.x*flow;
        velocity.y=-rates.y*(.76+size*.45);
        float advance=velocity.x-velocity.z;
        float frontRate=.10*advance-.64*rates.x+.13*velocity.y;
        float curlRate=.69*advance+.8*(velocity.x+velocity.z)+1.4*velocity.y-.51*rates.x;
        p+=flow*(-1.45*s.x+.19*c.y)+vec3(.11,.38,.11)*s.y;
        velocity+=flow*(-1.45*c.x*frontRate-.19*s.y*curlRate)+vec3(.11,.38,.11)*c.y*curlRate;
        float outside=max(max(-p.x-.2,p.x-13.2),max(-p.z-.2,p.z-9.14));
        if(outside<=0.){
          gl_Position=vec4(2.,2.,2.,1.);return;
        }
        vec2 travel=(mat3(modelViewMatrix)*velocity).xy;
        float blur=smoothstep(0.,15.,length(travel));
        // Keep a scattering of compact grains among the longer trails.
        float grain=1.-smoothstep(.08,.26,fract(origin.x*73.42+origin.z*7.61));
        float lengthwise=(.095+.324*size*speed+.055*gust)*(1.12+.74*blur+.18*surge)*(1.-.76*grain);
        vec2 dir=dot(travel,travel)>.0001?normalize(travel):vec2(0.,-1.);
        vec4 v=modelViewMatrix*vec4(p,1.);
        float res=pixels*projectionMatrix[1][1];
        // Cover about one pixel at half strength in the wide shot.
        // At 4x let physical width take over. Length scales with zoom.
        float w=.013+.014*size;
        float width=max(w,2.24/res);
        st=uv*2.-1.;
        v.xy+=dir*position.x*lengthwise+vec2(-dir.y,dir.x)*position.y*width;
        gl_Position=projectionMatrix*v;
        float sheet=sin(2.1*p.y+1.6*(p.x+p.z)+.37*wind+sin(p.z+wind));
        // Thin the foreground above the front walk so the cutaway
        // remains clear. Do not mask flakes by the floor behind them.
        float front=smoothstep(-5.,-.2,p.x)*smoothstep(8.9,9.3,p.z);
        // Keep the high right-hand swath above the missing side wall.
        // On this sightline, height rises .8165 per unit of X or Z.
        // Work from the particle center, never a depth-buffer sample.
        float side=smoothstep(13.,13.2,p.x)*(1.-smoothstep(12.45,13.3,p.x-p.z));
        float below=smoothstep(-.35,.42,p.y-.8165*(p.x-13.2));
        float above=1.-smoothstep(3.12,3.57,p.y-.8165*min(p.x,p.z));
        // Leave the foreground at the walk and glazing as light as
        // before. This band follows the particles, never a face texture.
        vec2 ground=p.xz-1.224745*p.y;
        float walk=ground.y;
        float street=smoothstep(9.1,10.8,walk);
        float nearRoof=max(street,smoothstep(13.1,14.1,ground.x));
        float frontage=front*smoothstep(7.7,8.85,walk)*(1.-smoothstep(10.51,11.44,walk));
        float nearGate=front*(1.-smoothstep(9.14,12.,p.z));
        strength=gain*blizzard*(.37+.448*size)*(.77+.23*sheet)*sqrt(w/width);
        strength*=.76+.18*surge+.22*grain;
        if(west)strength*=smoothstep(4.4,6.6,-ground.x)*smoothstep(-2.,.6,ground.y)
                         *(1.-smoothstep(5.,7.5,ground.y));
        strength*=smoothstep(0.,.26,outside)*(1.-.4*nearGate)*(1.-.58*frontage);
        strength*=1.-above*(1.-nearRoof)*max(front*smoothstep(2.58,3.91,p.y),side*below);
        if(strength<=0.)gl_Position=vec4(2.,2.,2.,1.);
        warm=max(0.,1.-.34*length(vec3(min(abs(p.x+4.35),abs(p.x-5.07)),p.y-1.6,p.z-10.11)));
      }`,
    fragmentShader:`
      varying vec2 st;
      varying float strength,warm;
      void main(){
        float taper=1.-st.x*st.x;
        float line=1.-smoothstep(0.,1.,abs(st.y)*(1.26-.26*taper));
        float head=1.-smoothstep(0.,.37,abs(st.x-.39));
        float a=strength*line*taper*(.74+.4*st.x+.28*head);
        gl_FragColor=vec4(mix(vec3(.92,.958,1.),vec3(1.,.91,.79),warm)*${FALL},a);
      }`
  }));
  streaks.name='BlizzardStreaks';
  streaks.frustumCulled=false;
  scene.add(streaks);


  // A single depth-tested strip over the street. Feather both ends and
  // let the gusts wash out the distant blocks more than the entrance.
  const haze=new T.Mesh(new T.PlaneGeometry(30,7),new T.ShaderMaterial({
    uniforms,transparent:true,depthWrite:false,
    vertexShader:`
      varying vec2 st;
      void main(){
        st=uv;
        gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
      }`,
    fragmentShader:exterior+`
      uniform vec4 weights;
      uniform float blizzard;
      uniform float gust;
      varying vec2 st;
      void main(){
        float cover=exposureAt(surface());
        vec2 edge=smoothstep(vec2(0.),vec2(.12,.34),min(st,1.-st));
        float fog=(.04+.155*(1.-smoothstep(.15,.73,st.x)))*(.76+.41*gust);
        gl_FragColor=vec4(.54,.64,.77,(weights.w-blizzard)*edge.x*edge.y*fog*cover);
      }`
  }));
  haze.name='StreetSnowHaze';
  haze.rotation.x=-Math.PI/2;
  haze.position.set(5,1.65,13.25);
  haze.visible=flakes.visible=false;
  haze.renderOrder=-1;
  scene.add(haze);
  // A light steel-blue falloff and a broken frost line on the exposed
  // frame edges. Rime is in world units, outside the printed panel UVs.
  const air=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({
    uniforms,transparent:true,depthWrite:false,
    vertexShader:`
      void main(){gl_Position=vec4(position.xy,-.999,1.);}`,
    fragmentShader:exterior+`
      uniform float roomView,wind;
      ${windCarving}
      float rime(vec3 p){
        float x=p.x,y=p.y,z=p.z;
        float d=1.,top=1.;
        if(y>3.58&&y<5.91&&abs(z+.81)<.27)d=abs(x-3.59)*.72;
        if(y>3.57&&y<4.96&&abs(x+.99)<.21)d=length(vec2(z-7.535,.52*(x+1.024)));
        if(y>3.47&&y<4.46&&abs(x+.74)<.14)d=min(d,abs(z-3.16));
        if(z>8.59&&z<8.88&&y>0.&&y<3.33)d=min(d,min(abs(x+5.),abs(x+.075))*.68);
        if(y<1.38&&abs(z-10.12)<.074)d=min(d,min(abs(x+.12),abs(x-2.76)));
        // The narrow exposed lips below the overhangs. Stop above
        // the lettering and exclude the rounded top of each cap.
        if(x>3.56&&x<12.69&&abs(z+.64)<.08&&y<5.874)top=1.67*abs(y-5.856);
        if(z>3.56&&z<7.54&&abs(x+.91)<.06&&y>4.8585&&y<4.995)top=1.44*abs(y-4.89);
        if(z>.41&&z<3.19&&abs(x+.733)<.079&&y>4.342&&y<4.491)top=1.44*abs(y-4.383);
        if(z>8.54&&z<8.93&&x<.02&&x>-5.1)top=.46*abs(y-3.18);
        if(abs(x)<.14&&z>4.35&&z<8.8)top=.62*abs(y-3.195);
        if(z>10.1&&z<10.28&&x>-.17&&x<2.9)top=min(top,abs(y-1.336));
        if(min(d,top)>.164)return 0.;
        vec2 st=vec2(x-z,y);
        float frost=snowNoise(st*13.);
        float flake=snowNoise(st*47.);
        float rim=1.-smoothstep(.016,.076+.069*frost+.022*flake,d);
        float fringe=1.-smoothstep(.0,.034+.112*frost,top);
        return max(rim*(.86+.13*flake),fringe*(.51+.48*flake));
      }
      void main(){
        vec3 p=surface();
        // Distance to the cutaway's projected wall, roof and glass edges.
        // On the fixed isometric sightline this is continuous even where
        // depth jumps from a window to the street or from the wall to sky.
        vec2 q=p.xz-1.224745*p.y;
        vec2 rear=-q-1.224745*3.4;
        float back=max(rear.x,rear.y);
        float sides=max(q.x-q.y-13.1,q.y-q.x-9.08);
        float front=max(q.x-13.1,q.y-9.08);
        float border=max(max(back,sides),front);
        float cover=mix(exposureAt(p),smoothstep(-.44,.55,border),roomView);
        float ice=rime(p);
        if(cover<=0.&&ice<=0.)discard;
        float farRoof=1.-smoothstep(-14.,3.,min(q.x,q.y));
        // The blue air is composited before the crowd and behind
        // the airborne ice. Keep the warm room and the signs legible.
        float deposit=max(smoothstep(.7,1.4,p.y),smoothstep(9.2,10.48,p.z));
        // The sign lights and eave are on the near parapet. Give
        // them less intervening air than the roofs behind them.
        float rail=min(abs(p.x),abs(p.z));
        float frame=smoothstep(3.47,3.8,p.y)*(1.-smoothstep(.41,1.52,rail));
        float eave=smoothstep(3.14,3.42,p.y)*(1.-smoothstep(.12,.75,rail));
        float fog=cover*mix(.405+.235*farRoof,.351+.127*farRoof,deposit);
        fog*=1.-.66*max(frame,eave);
        // A little windblown ice scatters sky light in front of the
        // distant walls. Long, soft gusts leave gaps between streaks.
        vec2 stream=vec2(.71*(q.x-q.y)-1.9*wind,.23*q.x+.47*q.y);
        float layer=snowNoise(stream*vec2(.85,17.));
        float mist=snowNoise(stream*vec2(.36,2.7));
        float spray=smoothstep(.46,.93,.62*layer+.38*mist);
        // Dispersed grains break up the spray between the long streaks.
        float salt=snowNoise(stream*vec2(8.,65.));
        float scatter=smoothstep(.71,.95,salt)*smoothstep(.27,.75,layer);
        float airLight=cover*(.027+.063*spray+.135*scatter)*(.71+.53*farRoof);
        // Increase the contribution of the underlying scene by about
        // a tenth, then return cold skylight through the remaining air.
        // Behind the neon truss the distant roofs get less red bounce.
        float north=(1.-smoothstep(-7.6,-3.9,q.y))*smoothstep(-1.6,2.,q.x);
        float openAir=cover*(1.-max(frame,eave));
        // The open east side catches more scattered blue light.
        float east=smoothstep(12.8,14.6,q.x);
        fog-=openAir*mix(.182-.094*east,.006,north)*(1.-fog-airLight);
        vec3 bounce=mix(vec3(.003,.166,.459),vec3(.066,.265,.571),east);
        vec3 blue=mix(bounce,vec3(0.,.113,.313),north);
        vec3 sky=mix(vec3(.68,.84,1.),vec3(.25,.65,.95),north);
        vec3 tint=mix(blue,sky,airLight/(fog+airLight+.001));
        float amount=mix(fog+airLight,1.,ice);
        gl_FragColor=vec4(mix(tint*${AIR},vec3(.94,.97,1.)*${LIT},ice/max(amount,.001)),blizzard*amount);
      }`
  }));
  air.name='Blizzard';
  air.frustumCulled=false;
  fogScene.add(air);
  let last=0,road;
  function update(t,h,approachZ){
    const w=weather.weights,dt=last?Math.min(.1,(t-last)*.001):0;
    last=t;
    // Fade as the fly-through crosses the glass, in either direction.
    const outside=approachZ==null?1:T.MathUtils.smoothstep(approachZ,9.04,9.85);
    flakes.visible=outside>0&&!!w&&(w[0]>0||w[1]>0);
    const blizzard=(w?.[6]||0)*outside;
    uniforms.blizzard.value=blizzard;
    if(blizzard>0)pave();
    if(road)road.visible=blizzard>0;
    air.visible=streaks.visible=blizzard>0;
    haze.visible=flakes.visible&&w[3]*outside>blizzard;
    if(!flakes.visible)return;
    // Blend by weather alone. Crossing the glass fades visibility, not speed.
    const gust=snowGust(t,w[6]);
    flakes.visible=blizzard<1;
    geo.setDrawRange(0,w[3]>0?count*2:count);
    uniforms.weights.value.fromArray(w);
    uniforms.weights.value.w*=outside;
    uniforms.gain.value=weather.gain*outside;
    uniforms.pixels.value=h*.5;
    if(blizzard>0)rates.value.set(w[3]*(2.2+3.6*gust),2*weather.speed);
    uniforms.time.value+=dt*2*weather.speed;
    uniforms.wind.value+=dt*w[3]*(2.2+3.6*gust);
    uniforms.gust.value=gust;
    uniforms.wet.value=w[5];
  }
  function pave(){
    if(!lights||road)return;
    road=packedSnow(lights,uniforms.wind);
    road.visible=false;
    root.add(road);
  }
  function overlay(renderer,camera,layer){
    const clear=renderer.autoClear;
    renderer.autoClear=false;
    try{renderer.render(layer,camera);}
    finally{renderer.autoClear=clear;}
  }
  return {update,get visible(){return flakes.visible||streaks.visible;},
    get blizzard(){return uniforms.blizzard.value;},
    weave,
    // Build the storm in the background, so the first switch to Blizzard compiles and uploads nothing on screen.
    async warm(renderer,camera,warm){
      await Promise.all([renderer.compileAsync(scene,camera),renderer.compileAsync(fogScene,camera)]);
      // building, uploading and the rest each get a page frame of their own
      const frame=()=>new Promise(r=>requestAnimationFrame(r));
      await frame();
      pave();
      if(road)for(const part of [road,...road.children]){await frame();await warm(part);}
    },
    prepare(renderer,camera,depth){
      if(!haze.visible&&!air.visible)return;
      uniforms.roomDepth.value=depth;
      uniforms.worldFromClip.value.multiplyMatrices(camera.matrixWorld,camera.projectionMatrixInverse);
      if(!air.visible)return;
      const m=camera.matrixWorld.elements;
      const aligned=.612372*(m[8]+m[10])+.5*m[9];
      uniforms.roomView.value=camera.projectionMatrix.elements[15]*T.MathUtils.smoothstep(aligned,.995,.9999);
      overlay(renderer,camera,fogScene);
    },
    draw(renderer,camera){overlay(renderer,camera,scene);}
  };
}
