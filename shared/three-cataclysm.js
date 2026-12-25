// The cataclysm in 3D (queue 140; plan: roxy3d/BRIEF-140-cataclysm-build.md). shared/cataclysm.js is the clock.
// While no event runs nothing here is drawn, and every surface keeps its own light (quake = 0).
import * as T from 'three';

// ---------- dust ----------
// Plaster dust on whatever faces up (three-dust.js makes the picture it reads: layer 0 from above, layer 1 its grain).
const clean=new T.DataArrayTexture(new Uint8Array(8),1,1,2);clean.needsUpdate=true;
export const GROUND={lobby:[-1.2,-.4,15.4,12.],hall:[-.4,-.4,18.4,24.8]};   // x, z, width, depth of that picture
const powder=([x,z,w,d],glow,slope)=>`
 uniform highp sampler2DArray quakeDust;
 uniform float quakePowder,quakeRed;
 float quakeDusty=0.;   // who can be dusty says so: up to 1 = as thick as the map has it; over 1 = everywhere, map or not
 // How much of this spot is covered. The color and the surface's tilt become the dust's.
 float powdered(vec3 p,inout vec3 n,inout vec3 dye){
   vec2 at=(p.xz-vec2(${x.toFixed(2)},${z.toFixed(2)}))/vec2(${w.toFixed(2)},${d.toFixed(2)}),q=p.xz*.42,r=mat2(.8,-.6,.6,.8)*p.xz*.19+.37;
   vec2 ax=dFdx(at),ay=dFdy(at),qx=dFdx(q),qy=dFdy(q),rx=dFdx(r),ry=dFdy(r);
   float up=smoothstep(${slope},n.y);
   if(up*quakeDusty*quakePowder<=.01)return 0.;
   vec4 m=quakeDusty>1.?vec4(quakeDusty-1.,1.,0.,1.):textureGrad(quakeDust,vec3(at,0.),ax,ay);
   vec4 a=textureGrad(quakeDust,vec3(q,1.),qx,qy),b=textureGrad(quakeDust,vec3(r,1.),rx,ry);
   float thick=m.r*up*quakePowder*min(1.,quakeDusty),k=smoothstep(-.10,.20,thick-.74*(1.-mix(a.b,b.b,.45)));
   k*=1.-m.b*(.58+.30*b.b);   // where people walk half of it is gone: a pale lane, never bare (dark red spots looked like blood)
   dye=mix(dye,vec3(.555,.495,.415)*(.34+1.02*a.a)*(.78+.44*b.a)*mix(1.,m.g,quakePowder),k);
   n=normalize(n+vec3(a.r-.5,0.,a.g-.5)*1.7*k);
   return k;
 }
 // Pale dust shows the last of the light: a little of the sky that comes in from above, so that it doesn't turn red like the walls.
 vec3 dustGlow(vec3 n){return vec3(${glow})*quakeRed*(.35+.65*max(0.,n.y));}
`;
// How much has come down by second t: a little with the first jolts, most of it when the house breaks.
const settled=t=>{const s=(a,b)=>T.MathUtils.smoothstep(t,a,b);return .16*s(8.8,12)+.14*s(18.6,22)+.30*s(36.5,41)+.20*s(41.5,46)+.20*s(47,52);};

// ---------- light ----------
// One set of values shared by every surface of the lobby (three-lights.js), the vehicles and the event's own models.
export const quakeUniforms=()=>({
  quake:{value:0},                              // 0 = off, 1 = the event owns the light
  quakePower:{value:new T.Vector4(1,1,1,1)},    // mains: roof sign, house, front (glass, marquee, garlands), neighbors and street
  quakeRed:{value:0},quakeHeat:{value:new T.Vector2()},   // red lamps; the rift's glow, and how high the lava stands (world y)
  quakeTime:{value:0},
  quakeBoard:{value:1},                         // the marquee's own supply
  quakeSpot:{value:new T.Vector4(0,0,1,0)},     // the helicopter's searchlight on the ground: x, z, how wide, how strong
  quakeDust:{value:clean},quakePowder:{value:0},// dust: its picture, and how much of it has come down
  quakeAfter:{value:new T.Vector4(-1,-1,-1,-1)} // the last aftershock and the last trickle from above: number, seconds since
});
export const LAMPS=[[2.35,2.02,.16],[6.62,1.98,.16],[10.02,1.98,.16],[12.72,2.02,.16],[.16,2.02,1.3],[.16,1.62,5.5],[3.02,1.7,6.2]];
const TEAR=`// Snow that has come loose: patches tear open from their middles and grow, most along the eaves.
 float qsH(vec2 p){vec3 a=fract(p.xyx*vec3(.1031,.103,.0973));a+=dot(a,a.yzx+33.33);return fract((a.x+a.y)*a.z);}
 float qsN(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(qsH(i),qsH(i+vec2(1.,0.)),f.x),mix(qsH(i+vec2(0.,1.)),qsH(i+1.),f.x),f.y);}
 float quakeTear(vec3 p){   // over 0: gone here
   float m=.60*qsN(p.xz*.95+3.7)+.28*qsN(p.xz*2.7)+.12*qsN(p.xz*7.);
   float eave=min(min(abs(p.x+.1),abs(p.z+.1)),min(abs(p.z-9.05),abs(p.z-10.3)));
   float limit=mix(.40,.665,smoothstep(.10,.95,eave));
   if(p.x>6.9&&p.x<12.2&&p.z>8.8&&p.z<10.6)limit=.575;
   float at=8.25+7.2*qsN(p.xz*.55+17.);
   return m-mix(.95,limit,smoothstep(at,at+1.3,quakeTime));
 }`;
export const quakeShader=`${powder(GROUND.lobby,'.118,.106,.090','.45,.80')}
 uniform float quake,quakeTime;
 uniform vec2 quakeHeat;
 uniform vec4 quakePower;
 uniform float quakeBoard;
 uniform vec4 quakeSpot;
 vec3 quakeDye=vec3(.3);
 // How much of the mains reaches this spot, by section.
 float quakeMains(vec3 p){
   if(p.z>9.09&&p.z<10.62&&p.x>6.9&&p.x<12.42&&p.y>1.5-(p.x-7.2)*.1&&p.y<3.15){   // the marquee with its garland; its roof stays dark
     float top=2.93-(p.x-7.2)*.1;
     return p.y>top&&p.z<10.08&&p.x<11.62?.12*quakeBoard:quakeBoard;
   }
   if(p.y>3.42&&p.z<.4&&p.x>3.2)return quakePower.x;
   if(p.z>8.72&&p.z<11.1&&p.x>-.25&&p.x<13.4)return quakePower.z;
   if(p.x>-.2&&p.x<13.2&&p.z>-.25&&p.z<9.1)return quakePower.y;
   return quakePower.w;
 }
 ${TEAR}
 bool quakeShed(vec3 p){return quakeTime>=8.2&&quakeTear(p)>0.;}
 // Distance on the ground to the middle line of the rift.
 float quakeRift(vec2 p){
   vec2 a=vec2(-12.,11.75),b=vec2(13.4,12.2),d=b-a;
   return length(p-a-d*clamp(dot(p-a,d)/dot(d,d),0.,1.));
 }
 vec3 quakeAmbient(vec3 p,vec3 n,vec3 dye){
   bool inside=p.x>0.&&p.x<13.05&&p.z>.0&&p.z<9.&&p.y<3.2;
   float up=max(0.,n.y);
   // moonlit snow clouds; inside only what falls in from above
   float moon=max(0.,dot(n,vec3(-.46,.72,.52)));
   vec3 light=inside?vec3(.088,.078,.092)*(.45+.55*max(up,moon)):vec3(.040,.064,.130)*(.26+.42*up+.62*moon);
   // red emergency lamps: a hot pool on the wall under each, a thin red everywhere else in the house
   if(quakeRed>0.&&p.x>-.3&&p.x<13.6&&p.z>-.3&&p.z<11.4&&p.y<3.4){
     vec3 sum=vec3(0.);
     for(int i=0;i<${LAMPS.length};i++){
       vec3 at=i==0?vec3(${LAMPS[0].map(v=>v.toFixed(2))}):${LAMPS.slice(1).map((l,i)=>`i==${i+1}?vec3(${l.map(v=>v.toFixed(2))})`).join(':')}:vec3(0.);
       vec3 d=at+vec3(i>3?.22:0.,-.02,i>3?0.:.22)-p;
       float r=dot(d,d),face=.34+.66*max(0.,dot(n,normalize(d)));
       sum+=face*(1.75/(1.+2.9*r)+.11/(1.+.20*r))*(i==5||i==6?.6:1.);
     }
     float room=inside?1.:(1.-smoothstep(8.9,11.4,p.z))*.55;
     light+=quakeRed*room*(sum*vec3(1.60,.135,.085)+vec3(.052,.012,.011));
   }
   // the marquee still shines on the snow and the people under it, while the front around it is dead
   if(p.z>8.6&&p.y<2.2&&quakeBoard>quakePower.z){vec2 d=vec2(max(0.,abs(p.x-9.5)-2.),p.z-10.1);light+=vec3(.62,.36,.15)*(quakeBoard-quakePower.z)*(.3+.7*max(0.,n.y))*exp(-1.1*dot(d,d))*(inside?.4:1.);}
   if(quakeSpot.w>0.){vec2 d=(p.xz-quakeSpot.xy)/quakeSpot.z;light+=vec3(1.5,1.7,2.0)*quakeSpot.w*exp(-1.7*dot(d,d)*dot(d,d))*(.25+.75*max(0.,n.y));}
   // the rift: from below and from the side, stronger the higher the lava stands
   if(quakeHeat.x>0.){
     float d=quakeRift(p.xz),rise=clamp((quakeHeat.y+2.)*.5,0.,1.);
     float side=.30+.70*max(0.,dot(n,normalize(vec3(0.,.25-min(p.y,.6),12.-p.z))));
     float reach=exp(-max(0.,d-1.25)*mix(1.15,.52,rise))*exp(-max(0.,p.y)*mix(.75,.42,rise));
     float flick=.86+.09*sin(quakeTime*5.1+p.x*1.7)+.05*sin(quakeTime*11.3+p.x*.6+p.z);
     float blocked=inside?.42:1.;
     light+=vec3(1.15,.235,.022)*quakeHeat.x*reach*side*flick*blocked*mix(.5,1.15,rise);
   }
   return dye*light;
 }
 vec3 quakeLight(vec3 lit,vec3 dye,vec3 p,float ortho){
   vec3 n=cross(dFdx(p),dFdy(p));
   n=dot(n,n)>1.e-16?normalize(n):vec3(0.,1.,0.);
   float mains=quakeMains(p);
   // Snow and pale surfaces must not turn gray-black: use at least a little of the baked picture's own color.
   bool house=p.x>0.&&p.x<13.05&&p.z>0.&&p.z<9.&&p.y<3.3;
   vec3 own=max(max(dye,lit*.22),house?vec3(.022,.017,.016):vec3(.050,.052,.058));
   // The roof sign and the billboards stand against the sky: their dead tubes and boards must still be read.
   if(p.y>3.42&&(p.z<-.3||p.x<-.45)){own=own*1.5+vec3(.020,.023,.030);if(max(lit.r,max(lit.g,lit.b))>.55)own=max(own,vec3(.62,.64,.68));}
   float k=0.;
   if(quakeDusty>0.&&p.y<2.5){float was=max(max(own.r,own.g),own.b);k=powdered(p,n,own);lit=mix(lit,own*min(1.4,max(max(lit.r,lit.g),lit.b)/max(was,.04)),k);}
   return lit*mains+quakeAmbient(p,n,min(own,vec3(.9)))*(1.-mix(1.,.72,smoothstep(0.,4.,quakeTime))*mains)   /* (from the first tremor on, not in one step) */+own*k*dustGlow(n);
 }
`;

// The whole picture's light (three-post.js), and the people's: 1 but for the seconds of the repair.
export const dusk={value:1};
// The room's picture has a stencil buffer (three-post.js) while this is on.
export const holes={on:false};
// Smoke, dust, glass and cracks must leave the alpha of the picture alone: it carries the bloom mask, and the flight's sky.
export const veil={blending:T.CustomBlending,blendSrc:T.SrcAlphaFactor,blendDst:T.OneMinusSrcAlphaFactor,blendSrcAlpha:T.ZeroFactor,blendDstAlpha:T.OneFactor};

// On a flight the camera goes right through all of that: it fades out before it could fill the picture and be gone from one
// frame to the next (owner, 24 Dec 2026: "there's this smoke flicker"). The rooms' own cameras are parallel and see it all.
export const nearby='float nearby(vec4 at,float a,float b){return projectionMatrix[3][3]>.5?1.:smoothstep(a,b,-at.z);}';

// ---------- the auditorium ----------
// Its own light (owner, 24 Dec 2026: "the lighting looks homogeneous and fake"): four red lamps, the picture on the screen, moonlight
// through the hole in the side wall and small fires, all of them falling off with distance and stopped by what lies in between. For
// that everything that has come down stands in a coarse map of the room (quakeVol, three-hall-more.js): one channel per round of
// damage, the last one for the hallway.
export const VOLUME={at:[-.8,.0,-.5],size:[18.4,7.0,21.8],n:[92,35,109]};
const nothing=new T.Data3DTexture(new Uint8Array(4),1,1,1);nothing.needsUpdate=true;
export const quakeRay=new T.Vector4();   // the searchlight's beam on the picture (right, up): from, to. For the cards (three-crowd.js)
export const hallQuake={...quakeUniforms(),quakeTube:{value:0},
  quakeVol:{value:nothing},quakeSolid:{value:new T.Vector4()},   // how much of each round has come down
  quakeFire:{value:0},quakeMoon:{value:0},quakeNight:{value:0},  // the fires, the hole to the outside, house lights down
  quakeHallway:{value:-1}};                                      // seconds since the hallway came down, -1 = it stands
// Only the falling dust reads this clock (three-falls.js). In every material of the room it would keep the room from resting.
delete hallQuake.quakeAfter;
export const hallAfter={value:new T.Vector4(-1,-1,-1,-1)};
// What is drawn over the resting picture (userData.live, three-post.js) does the picture's last step itself: exposure and curve.
export const toScreen='uniform float screen;vec3 onScreen(vec3 c){if(screen<=0.)return c;c=max(c*screen*1.25,vec3(0.));return pow(c/(c*.55+vec3(.75)),vec3(1./2.2))*.86;}';
export const HALL_LAMPS=[[.2,5.307,1.2],[.2,5.402,5.65],[.2,5.797,10.1],[.2,5.988,13.7]];
export const FIRES=[[2.30,1.34,7.0],[16.2,.46,4.86],[1.95,3.95,.02],[1.75,.42,17.75]];   // (the last one in the hallway, after its collapse)
const v3=a=>`vec3(${a.map(v=>v.toFixed(3)).join()})`,pick=(list,f)=>list.map((l,i)=>i<list.length-1?`i==${i}?${f(l)}:`:f(l)).join('');
export const hallShader=`${powder(GROUND.hall,'.082,.074,.063','.22,.55')}
 uniform float quake,quakeTime,quakeFire,quakeMoon,quakeNight,quakeHallway;
 uniform vec2 quakeHeat;
 uniform vec4 quakePower,quakeSolid;
 uniform highp sampler3D quakeVol;
 vec3 quakeDye=vec3(.3);
 const vec3 MOON=vec3(-.640,.670,.376);   // towards it
 float hallSolid(vec3 p){
   vec3 q=(p-${v3(VOLUME.at)})/${v3(VOLUME.size)};
   if(any(lessThan(q,vec3(0.)))||any(greaterThan(q,vec3(1.))))return 0.;
   return dot(texture(quakeVol,q),quakeSolid);
 }
 // how much gets through from p towards a light, l = the way there
 float hallThrough(vec3 p,vec3 l){
   float far=min(length(l),3.4),sum=0.;vec3 d=normalize(l);
   for(int i=0;i<6;i++)sum+=hallSolid(p+d*(far*(float(i)+.75)/6.));
   return exp(-sum*far*.95);
 }
 float hallHash(vec2 p){vec3 a=fract(p.xyx*vec3(.1031,.103,.0973));a+=dot(a,a.yzx+33.33);return fract((a.x+a.y)*a.z);}
 float hallNoise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hallHash(i),hallHash(i+vec2(1.,0.)),f.x),mix(hallHash(i+vec2(0.,1.)),hallHash(i+1.),f.x),f.y);}
 // the moon shines through the hole only: follow the ray back to the wall
 float hallMoon(vec3 p){
   if(quakeMoon<=0.||p.x<-.05)return 0.;
   vec3 w=p+MOON*(p.x/.640);
   vec2 q=(vec2(w.z,w.y)-vec2(12.0,4.72))/vec2(1.22,1.52);
   float r=length(q)+.22*(hallNoise(vec2(atan(q.y,q.x)*3.2,1.7))-.5);
   return quakeMoon*(1.-smoothstep(.80-.02*p.x,.93+.05*p.x,r));
 }
 vec3 hallAmbient(vec3 p,vec3 n,vec3 dye){
   vec3 o=p+n*.14;
   float near=hallSolid(p+n*.17),mid=hallSolid(p+n*.42),wide=hallSolid(p+n*.85+vec3(0.,.25,0.));
   float open=mix(1.,.16,clamp(near*.62+mid*.42+wide*.30,0.,1.));   // under and between things it is dark
   float up=max(0.,n.y),lit=1.-.86*quakeNight;
   // what the dust in the air spreads about: little, more from above
   vec3 light=vec3(.165,.112,.098)*(.42+.40*up+.18*max(0.,dot(n,vec3(.55,.35,.75))))*open*mix(1.,.30,quakeNight);
   // the picture on the screen is the largest light there is
   if(p.z<15.){
     vec3 s=vec3(clamp(p.x,5.6,13.2),clamp(p.y,1.6,5.4),0.)-p;float r=dot(s,s),k=max(0.,dot(n,normalize(s+vec3(0.,0.,-.001)))*.86+.14)*1.9/(1.8+.20*r);
     light+=vec3(.40,.44,.53)*k*(k>.02?hallThrough(o,s):1.);
   }
   // red lamps: a hot pool on the wall, and beams that end where something stands in the way
   vec3 red=vec3(0.);
   if(p.z<14.94){
     for(int i=0;i<4;i++){
       vec3 at=${pick([[.55,5.307,1.2],[.55,5.402,5.65],[.55,5.797,10.1],[.55,5.988,13.7]],v3)},d=at-p;
       vec3 dd=d;dd.y=sign(d.y)*max(0.,abs(d.y)-.4);
       float q=dot(dd,dd),face=max(0.,dot(n,normalize(d+1e-4))*.90+.10),k=face*(1.9/(1.+3.0*q)+.55/(1.+.10*q));
       if(k>.035)k*=hallThrough(o,d);
       red+=k;
     }
   }else{float a=min(abs(p.z-17.2),abs(p.z-19.3));float down=smoothstep(0.,.5,quakeHallway);a=mix(a,abs(p.z-19.3),down);   // (one lamp is left of the two)
     red=vec3(mix(.12,.05,down)+.95*exp(-1.5*a*a-1.2*(p.y-1.8)*(p.y-1.8))+.30*exp(-.9*a*a)*step(p.y,.05)+down*.38/(1.+.9*a*a))*mix(1.,.35+.65*open,down);
     if(down>.5&&a<4.)red*=hallThrough(o,vec3(.5,1.8,19.3)-p);}
   vec2 door=vec2(p.z-1.65,p.y-2.1);red+=.55*exp(-1.6*dot(door,door))*exp(-1.4*p.x)*step(p.z,14.9);
   light+=quakeRed*(red*vec3(1.30,.080,.050)*(.35+.65*open)+vec3(.010,.0015,.0015));
   // the moon
   float m=hallMoon(p);
   if(m>0.){float k=max(0.,dot(n,MOON)*.85+.15);if(k>.01)light+=vec3(.52,.74,1.22)*m*k*hallThrough(o,MOON*3.);}
   if(quakeMoon>0.){vec3 d=vec3(1.9,2.0,11.0)-p;light+=vec3(.045,.065,.110)*quakeMoon*(.4+.6*max(0.,dot(n,normalize(d))))/(1.+.30*dot(d,d))*open;}   // and what the lit rubble gives back
   // the fires
   if(quakeFire>0.)for(int i=0;i<${FIRES.length};i++){
     vec3 d=${pick(FIRES.map(([x,y,z])=>[x,y+.46,z]),v3)}-p;float q=dot(d,d);if(q>30.)continue;
     float f=float(i);if(i==3&&quakeHallway<2.||i==2&&quakeTime<47.4)continue;
     float wave=.80+.12*sin(quakeTime*7.3+f*2.)+.08*sin(quakeTime*12.7+f*5.)+.06*sin(quakeTime*3.1+f);
     float k=max(0.,dot(n,normalize(d))*.75+.25)*wave*(i==3?smoothstep(2.,5.,quakeHallway):1.)*(1.95/(1.30+3.1*q)+.10/(1.+.35*q));if(k>.05)k*=hallThrough(o,d);
     light+=quakeFire*vec3(1.75,.62,.13)*k;
   }
   return dye*light;
 }
 vec3 hallLight(vec3 lit,vec3 dye,vec3 p){
   vec3 n=cross(dFdx(p),dFdy(p));n=dot(n,n)>1.e-16?normalize(n):vec3(0.,1.,0.);
   if(n.y<-.1)quakeDusty=0.;   // (seen from below, on a flight: dust lies on top of a ceiling, not under it)
   if(dot(n,vec3(.6124,.5,.6124))<0.)n=-n;
   float mains=quakePower.y;
   dye=min(max(dye,lit*.2),vec3(.8));
   float k=0.;
   if(quakeDusty>0.){if(p.x<2.95&&p.z>5.25&&p.y<.5)quakeDusty=1.+mix(.80,.92,smoothstep(0.,1.5,quakeHallway));   // (the hallway and the passage under the seats: the map shows the seats above)
     float was=max(max(dye.r,dye.g),dye.b);k=powdered(p,n,dye);lit=mix(lit,dye*min(1.2,max(max(lit.r,lit.g),lit.b)/max(was,.04)),k);}
   return lit*mains+hallAmbient(p,n,dye)*(1.-mix(1.,.75,smoothstep(0.,4.,quakeTime))*mains)+dye*k*dustGlow(n);
 }
`;

// Small parts with a shader of their own (halos, lamps, ice, powder, searchlights): the same light, added around their code.
function follow(root,u){
  const keys=Object.keys(quakeUniforms()),plain=[],done=new Set();
  root.traverse(o=>{
    if(!o.isMesh&&!o.isPoints)return;
    for(const m of [o.material].flat()){
      if(!m||done.has(m)||m.uniforms?.quake)continue;
      done.add(m);
      if(m.isMeshBasicMaterial){plain.push([m,m.color.clone(),o]);continue;}
      if(m.blending===T.CustomBlending)continue;   // (the subway's floor map multiplies what is there, it has no color)
      if(!m.isShaderMaterial||!/void main\(\)\s*\{/.test(m.vertexShader)||!/void main\(\)\s*\{/.test(m.fragmentShader))continue;
      for(const k of keys)m.uniforms[k]=u[k];
      const beam=m.blending===T.AdditiveBlending,loose=/powder|cornice|ice/i.test(o.name);
      m.vertexShader=(o.name==='Marquee powder'?`uniform float quake,quakeTime;
${TEAR}
`:'')+m.vertexShader.replace(/void main\(\)\s*\{/,'varying vec3 quakeAt;\nvoid quakeBody(){')+`
        void main(){
          quakeBody();
          vec4 at=vec4(position,1.);
          #ifdef USE_INSTANCING
            at=instanceMatrix*at;
          #endif
          quakeAt=(modelMatrix*at).xyz;
          ${o.name==='Marquee powder'?`if(quake>0.&&quakeTime>8.2){   // toward a torn edge the snow thins out down to the roof: from close by the edges hung in the air
            at.y=3.06+(at.y-3.06)*mix(1.,.40,smoothstep(8.2,18.,quakeTime))*pow(clamp(-quakeTear(quakeAt)*9.,0.,1.),.5);gl_Position=projectionMatrix*modelViewMatrix*at;}`:''}
        }`;
      m.fragmentShader=quakeShader+m.fragmentShader.replace(/void main\(\)\s*\{/,'varying vec3 quakeAt;\nvoid quakeBody(){')+`
        void main(){
          ${loose?'if(quake>0.&&quakeShed(quakeAt))discard;':''}
          quakeBody();
          if(quake>0.){
            float mains=quakeMains(quakeAt);
            ${beam?'gl_FragColor.rgb*=mains;':`
            bool lamp=${loose?'false':'max(gl_FragColor.r,max(gl_FragColor.g,gl_FragColor.b))>1.6||gl_FragColor.a>1.'};   // (brightly lit snow is not a lamp)
            gl_FragColor.rgb=lamp?gl_FragColor.rgb*mains+vec3(.02):quakeLight(gl_FragColor.rgb,min(gl_FragColor.rgb*1.5,vec3(.85)),quakeAt,1.);`}
            ${m.transparent?(beam?'':'if(max(gl_FragColor.r,gl_FragColor.g)>1.)gl_FragColor.a*=mains;'):'gl_FragColor.a=1.+(gl_FragColor.a-1.)*mains;'}
          }
        }`;
      m.needsUpdate=true;
    }
  });
  return plain;
}

export function cataclysm({lobbyRoot,lights,warm,hall,renderer}){
  const u=lights.uniforms;
  const plain=follow(lobbyRoot,u);
  let on=false,rift=null,wreck=null,house=null,room=null,heli=null,flying=false,lamps=1;
  // The ground leaves out the pixels of the rift's mask (stencil bit 1). Set around each draw: the materials are shared.
  const holed=(o,bit)=>{
    const before=o.onBeforeRender,after=o.onAfterRender;
    o.onBeforeRender=(...a)=>{before.apply(o,a);if(!on)return;const m=o.material;m.stencilWrite=true;m.stencilRef=0;m.stencilFuncMask=bit;m.stencilWriteMask=0;m.stencilFunc=T.EqualStencilFunc;};
    o.onAfterRender=(...a)=>{after.apply(o,a);o.material.stencilWrite=false;};
  };
  const banks=[];
  let making=null;
  // A part that can't be fetched (server restarting, connection lost) is asked for again until it comes.
  const load=async part=>{for(;;)try{return await part();}catch(e){console.warn('[cataclysm] trying again',e);await new Promise(n=>setTimeout(n,3000));}};
  // Built once, the first time an event is due.
  function make(){
    return making??=(async()=>{
      const {rift:create}=await load(()=>import('./three-rift.js'));
      let from=performance.now();
      const idle=async()=>{if(performance.now()-from<5)return;await new Promise(n=>requestAnimationFrame(n));from=performance.now();};
      const r=await create(u,idle),ground=[];
      lobbyRoot.traverse(o=>{if(o.isMesh)ground.push(o);});
      for(const o of ground){
        if(/^Walk_/.test(o.name)||/^Walk_/.test(o.parent?.name||''))holed(o,1);
        const loose=o.geometry.attributes.loose;
        if(loose){const p=o.geometry.attributes.position;for(let i=0;i<p.count;i++){loose.array[i]=r.leaves(p.getX(i),p.getZ(i));if(!(i&1023))await idle();}loose.needsUpdate=true;
          // a second index without the snow that spans two slabs: it breaks there once the road goes
          const ix=o.geometry.index.array,keep=[],slump=[];for(let i=0;i<ix.length;i+=3)if(loose.array[ix[i]]===loose.array[ix[i+1]]&&loose.array[ix[i]]===loose.array[ix[i+2]])keep.push(ix[i],ix[i+1],ix[i+2]);
          else{const at=Math.max(loose.array[ix[i]],loose.array[ix[i+1]],loose.array[ix[i+2]]);for(let k=0;k<3;k++)if(loose.array[ix[i+k]]===0)slump.push([p.getX(ix[i+k]),p.getZ(ix[i+k]),at]);}
          // What stays beside a slab that goes slides after it: flat for half a meter beside the break, then the bank rises again. Its edge hung in
          // the air as a thin lip, across the people behind it. (loose under 0: tenths of a second, then how much of its height stays)
          if(slump.length){
            const W=1.25,bins=new Map(),key=(x,z)=>Math.floor(x/W)*4096+Math.floor(z/W);for(const e of slump){const k=key(e[0],e[1]);if(!bins.has(k))bins.set(k,[]);bins.get(k).push(e);}
            for(let i=0;i<p.count;i++){
              if(!(i&255))await idle();if(loose.array[i]!==0)continue;
              const x=p.getX(i),z=p.getZ(i);let d=W,at=0;
              // (the corner right of the entrance is where everybody steps onto the sidewalk: nothing may stand there, it slides off whole)
              const corner=T.MathUtils.smoothstep(x,10.1,10.8)*(1-T.MathUtils.smoothstep(x,14.6,15.4))*(z<10.9?1:0);for(let a=-1;a<2;a++)for(let b=-1;b<2;b++)for(const e of bins.get(key(x+a*W,z+b*W))||[]){const q=Math.hypot(e[0]-x,e[1]-z);if(q<d){d=q;at=e[2];}}
              if(at||corner>0)loose.array[i]=-(Math.round((at||20.4)*10)+.9*T.MathUtils.smoothstep(d,.5,W)*(1-corner));
            }
          }
          loose.needsUpdate=true;   // (again: the first upload may have happened in between)
          const g=new T.BufferGeometry();for(const [k,a] of Object.entries(o.geometry.attributes))g.setAttribute(k,a);g.setIndex(new T.BufferAttribute(new Uint32Array(keep),1));banks.push({o,whole:o.geometry,broken:g});await idle();}
      }
      r.group.visible=false;
      const {embers}=await load(()=>import('./three-embers.js')),a=embers(u);
      r.group.add(a.group);
      const street=r.step;r.step=m=>{street(m);a.step(m);};
      lobbyRoot.add(r.group);
      await warm(r.group,banks.map(b=>[b.o,b.broken]));
      rift=r;
      // The rest takes longer: thousands of triangles are looked through, a little each frame.
      const {ruins}=await load(()=>import('./three-ruins.js'));
      const {dustMap,PANELS}=await load(()=>import('./three-dust.js'));
      u.quakeDust.value=await dustMap('lobby',PANELS.lobby,idle);
      const w=await ruins({root:lobbyRoot,u,idle});
      w.group.visible=false;
      for(const o of w.lane)holed(o,1);
      lobbyRoot.traverse(o=>{if(o.isMesh&&!/^Cataclysm/.test(o.name)&&!/^Walk_/.test(o.name)&&!/^Walk_/.test(o.parent?.name||''))holed(o,o.name==='BlizzardRoad'||o.parent?.name==='Static'&&o.material.name==='doors-22-solid'?3:2);});
      lobbyRoot.addEventListener('childadded',({child})=>{if(child.name==='BlizzardRoad')holed(child,3);});   // (the storm's road may be laid later)
      lobbyRoot.add(w.group);
      await warm(w.group,w.swaps);
      wreck=w;
      const {bath}=await load(()=>import('./three-bath.js')),b=await bath({root:lobbyRoot,u,idle});
      b.group.visible=false;lobbyRoot.add(b.group);await warm(b.group,[]);room=b;
      const {helicopter}=await load(()=>import('./three-heli.js')),c=helicopter(u);
      lobbyRoot.add(c.group);await warm(c.group,[]);c.warm(renderer);heli=c;
      // The auditorium, once it has its own materials.
      let aud;
      while(!(aud=hall?.()))await new Promise(n=>setTimeout(n,300));
      const {hallRuins}=await load(()=>import('./three-hall-quake.js'));
      hallQuake.quakeDust.value=await dustMap('hall',PANELS.hall,idle);
      const h=await hallRuins({root:aud,lobbyRoot,idle});
      h.group.visible=false;
      aud.traverse(o=>{if(o.isMesh&&!/^Cataclysm/.test(o.name)&&o.name!=='Screen')holed(o,2);});
      await warm(h.group,h.swaps,h.live);
      house=h;
    })().catch(e=>{console.error('[cataclysm]',e);});
  }
  // Every value as it was before: a page that slept through the repair goes from the wreck straight to this.
  function calm(){
    for(const q of [u,hallQuake]){q.quakePower.value.set(1,1,1,1);q.quakeRed.value=q.quakeTime.value=0;q.quakeHeat.value.set(0,0);q.quakeBoard.value=1;q.quakeSpot.value.w=0;}
    u.quakeAfter.value.set(-1,-1,-1,-1);hallAfter.value.set(-1,-1,-1,-1);
    u.quakePowder.value=hallQuake.quakePowder.value=0;hallQuake.quakeSolid.value.set(0,0,0,0);hallQuake.quakeFire.value=hallQuake.quakeMoon.value=hallQuake.quakeNight.value=0;hallQuake.quakeHallway.value=-1;
  }
  return {
    // For each view: the holes are cut out of the picture as seen from the rooms' own cameras. On a flight they would show through
    // the walls in front of them, so there they close where nobody looks at them (row = the flight's row, 0 = no flight).
    view(row,front=1){
      flying=row>0;
      if(!on)return;
      if(wreck){if(row>=450&&row<1150)wreck.mask.visible=false;wreck.fade(front);}
      if(room)room.mask.visible=!(row>=300&&row<1150);
      if(house){house.under(row>=1100&&row<1400);house.flight(row);}
    },

    // The auditorium's emergency lamps: the page lets them flicker out with "house lights down" (three-aud-life.js), 1 = on
    lamps(v){lamps=v;},
    make,get rift(){return rift;},get hall(){return house;},get wreck(){return wreck;},get heli(){return heli;},
    get active(){return on;},
    // m: the clock's moment, or null
    step(m){
      if(!!m!==on&&!m)for(const [mat,color] of plain)mat.color.copy(color);
      on=!!m;holes.on=on;
      u.quake.value=on?1:0;
      if(rift)rift.group.visible=on;
      hallQuake.quake.value=on?1:0;
      if(!on){dusk.value=1;lobbyRoot.userData.wrecked=false;for(const b of banks)if(b.o.geometry===b.broken)b.o.geometry=b.whole;if(house){house.apart(false);house.group.visible=false;}if(wreck){wreck.apart(false);wreck.group.visible=false;}if(room){room.step({wreck:false,t:0});}heli?.hide(true);calm();return;}
      make();
      for(const b of banks)b.o.geometry=m.wreck&&m.t>18.2?b.broken:b.whole;
      rift?.step(m);
      wreck?.step(m);
      room?.step(m);
      heli?.step(m,renderer,!flying&&lobbyRoot.visible);
      house?.step(m);
      hallQuake.quakePower.value.setScalar(m.power[1]);hallQuake.quakeRed.value=m.red;   // (the other sections are the lobby's: they must not wake a resting auditorium)
      if(m.t>31&&!m.mended){hallQuake.quakePower.value.y*=lamps;hallQuake.quakeRed.value*=lamps;hallQuake.quakeNight.value=1-lamps;}else hallQuake.quakeNight.value=0;
      hallQuake.quakeTime.value=m.mended?0:m.repair<0?Math.min(m.t,150):m.t;   // (once it is quiet the hall may keep its finished picture, three-post.js)
      u.quakePowder.value=hallQuake.quakePowder.value=m.mended||!m.wreck?0:settled(m.t);
      u.quakePower.value.fromArray(m.power);
      u.quakeRed.value=m.red;
      dusk.value=m.dusk;lobbyRoot.userData.wrecked=m.wreck&&m.t>18.8;
      u.quakeHeat.value.set(m.heat,-1.9+2*m.lava);
      u.quakeTime.value=m.mended?0:m.t;   // (repaired: the snow lies whole again before the lights are back)
      u.quakeBoard.value=m.board;
      // (nothing falls longer than five seconds; then the numbers stand still, so that the parked auditorium can rest)
      if(m.after||m.trickle)u.quakeAfter.value.set(m.after?.n??-1,Math.min(m.after?.s??-1,5),m.trickle?.n??-1,Math.min(m.trickle?.s??-1,5));else u.quakeAfter.value.set(-1,-1,-1,-1);
      hallAfter.value.copy(u.quakeAfter.value);
      for(const [mat,color] of plain)mat.color.copy(color).multiplyScalar(.05+.95*m.power[3]);
    }
  };
}
