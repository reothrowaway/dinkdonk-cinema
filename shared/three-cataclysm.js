// The cataclysm in 3D (queue 140; plan: roxy3d/BRIEF-140-cataclysm-build.md). shared/cataclysm.js is the clock.
// While no event runs nothing here is drawn, and every surface keeps its own light (quake = 0).
import * as T from 'three';

// ---------- light ----------
// One set of values shared by every surface of the lobby (three-lights.js), the vehicles and the event's own models.
export const quakeUniforms=()=>({
  quake:{value:0},                              // 0 = off, 1 = the event owns the light
  quakePower:{value:new T.Vector4(1,1,1,1)},    // mains: roof sign, house, front (glass, marquee, garlands), neighbors and street
  quakeRed:{value:0},quakeHeat:{value:new T.Vector2()},   // red lamps; the rift's glow, and how high the lava stands (world y)
  quakeTime:{value:0},
  quakeBoard:{value:1},                         // the marquee's own supply
  quakeSpot:{value:new T.Vector4(0,0,1,0)},     // the helicopter's searchlight on the ground: x, z, how wide, how strong
  quakeAfter:{value:new T.Vector4(0,1e3,0,1e3)} // the last aftershock and the last trickle from above: number, seconds since
});
export const LAMPS=[[2.35,2.02,.16],[6.62,1.98,.16],[10.02,1.98,.16],[12.72,2.02,.16],[.16,2.02,1.3],[.16,1.62,5.5],[3.02,1.7,6.2]];
export const quakeShader=`
 uniform float quake,quakeRed,quakeTime;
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
 // Snow that has come loose: patches tear open from their middles and grow, most along the eaves.
 float qsH(vec2 p){vec3 a=fract(p.xyx*vec3(.1031,.103,.0973));a+=dot(a,a.yzx+33.33);return fract((a.x+a.y)*a.z);}
 float qsN(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(qsH(i),qsH(i+vec2(1.,0.)),f.x),mix(qsH(i+vec2(0.,1.)),qsH(i+1.),f.x),f.y);}
 bool quakeShed(vec3 p){
   if(quakeTime<8.2)return false;
   float m=.60*qsN(p.xz*.95+3.7)+.28*qsN(p.xz*2.7)+.12*qsN(p.xz*7.);
   float eave=min(min(abs(p.x+.1),abs(p.z+.1)),min(abs(p.z-9.05),abs(p.z-10.3)));
   float limit=mix(.40,.665,smoothstep(.10,.95,eave));
   if(p.x>6.9&&p.x<12.2&&p.z>8.8&&p.z<10.6)limit=.575;
   float at=8.25+7.2*qsN(p.xz*.55+17.);
   return m>mix(.95,limit,smoothstep(at,at+1.3,quakeTime));
 }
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
   return lit*mains+quakeAmbient(p,n,min(own,vec3(.9)))*(1.-.72*mains);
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
export const hallQuake=quakeUniforms();
export const HALL_LAMPS=[[.2,5.307,1.2],[.2,5.402,5.65],[.2,5.797,10.1],[.2,5.988,13.7]];
export const hallShader=`
 uniform float quake,quakeRed,quakeTime;
 uniform vec2 quakeHeat;
 uniform vec4 quakePower;
 vec3 quakeDye=vec3(.3);
 vec3 hallAmbient(vec3 p,vec3 n,vec3 dye){
   // dark, but with every material's own color; the red stays close to its lamps
   vec3 light=vec3(.330,.245,.185)*(.46+.34*max(0.,n.y)+.30*max(0.,dot(n,vec3(.55,.35,.75))));
   // the picture on the screen is the only white light left
   vec3 s=vec3(clamp(p.x,5.,13.8),clamp(p.y,1.4,6.2),0.)-p;float r=dot(s,s);
   if(p.z<15.)light+=vec3(.21,.23,.275)*max(.16,dot(n,normalize(s+vec3(0.,0.,-.001))))/(1.+.085*r);
   vec3 sum=vec3(0.);
   for(int i=0;i<4;i++){
     vec3 at=i==0?vec3(.55,5.307,1.2):i==1?vec3(.55,5.402,5.65):i==2?vec3(.55,5.797,10.1):vec3(.55,5.988,13.7),d=at-p;
     d.y=sign(d.y)*max(0.,abs(d.y)-.4);
     float q=dot(d,d);sum+=(.35+.65*max(0.,dot(n,normalize(d+1e-4))))*(1.25/(1.+3.3*q)+.075/(1.+.07*q));
   }
   if(p.z>14.93){float a=min(abs(p.z-17.2),abs(p.z-19.3));sum=vec3(.18+.85*exp(-1.5*a*a-1.2*(p.y-1.8)*(p.y-1.8))+.30*exp(-.9*a*a)*step(p.y,.05));}
   vec2 door=vec2(p.z-1.65,p.y-2.1);sum+=.5*exp(-1.6*dot(door,door))*exp(-1.4*p.x)*step(p.z,14.9);
   light+=quakeRed*(sum*vec3(1.45,.095,.062)+vec3(.022,.003,.003));
   return dye*light;
 }
 vec3 hallLight(vec3 lit,vec3 dye,vec3 p){
   vec3 n=cross(dFdx(p),dFdy(p));n=dot(n,n)>1.e-16?normalize(n):vec3(0.,1.,0.);
   float mains=quakePower.y;
   return lit*mains+hallAmbient(p,n,min(max(dye,lit*.2),vec3(.8)))*(1.-.75*mains);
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
      m.vertexShader=m.vertexShader.replace(/void main\(\)\s*\{/,'varying vec3 quakeAt;\nvoid quakeBody(){')+`
        void main(){
          quakeBody();
          vec4 at=vec4(position,1.);
          #ifdef USE_INSTANCING
            at=instanceMatrix*at;
          #endif
          quakeAt=(modelMatrix*at).xyz;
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
  let on=false,rift=null,wreck=null,house=null,room=null,heli=null,flying=false;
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
          const ix=o.geometry.index.array,keep=[];for(let i=0;i<ix.length;i+=3)if(loose.array[ix[i]]===loose.array[ix[i+1]]&&loose.array[ix[i]]===loose.array[ix[i+2]])keep.push(ix[i],ix[i+1],ix[i+2]);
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
      const h=await hallRuins({root:aud,idle});
      h.group.visible=false;
      aud.traverse(o=>{if(o.isMesh&&!/^Cataclysm/.test(o.name)&&o.name!=='Screen')holed(o,2);});
      await warm(h.group,h.swaps);
      house=h;
    })().catch(e=>{console.error('[cataclysm]',e);});
  }
  return {
    // For each view: the holes are cut out of the picture as seen from the rooms' own cameras. On a flight they would show through
    // the walls in front of them, so there they close where nobody looks at them (row = the flight's row, 0 = no flight).
    view(row,front=1){
      flying=row>0;
      if(!on)return;
      if(wreck){if(row>=450&&row<1150)wreck.mask.visible=false;wreck.fade(front);}
      if(room)room.mask.visible=!(row>=300&&row<1150);
      if(house){if(row>=1001&&row<=1240)house.mask.visible=false;house.under(row>=1100&&row<1400);}
    },
    make,get rift(){return rift;},get hall(){return house;},get wreck(){return wreck;},get heli(){return heli;},
    get active(){return on;},
    // m: the clock's moment, or null
    step(m){
      if(!!m!==on&&!m)for(const [mat,color] of plain)mat.color.copy(color);
      on=!!m;holes.on=on;
      u.quake.value=on?1:0;
      if(rift)rift.group.visible=on;
      hallQuake.quake.value=on?1:0;
      if(!on){dusk.value=1;lobbyRoot.userData.wrecked=false;for(const b of banks)if(b.o.geometry===b.broken)b.o.geometry=b.whole;if(house){house.apart(false);house.group.visible=false;}if(wreck){wreck.apart(false);wreck.group.visible=false;}if(room){room.step({wreck:false,t:0});}heli?.hide();return;}
      make();
      for(const b of banks)b.o.geometry=m.wreck&&m.t>18.2?b.broken:b.whole;
      rift?.step(m);
      wreck?.step(m);
      room?.step(m);
      heli?.step(m,renderer,!flying);
      house?.step(m);
      hallQuake.quakePower.value.fromArray(m.power);hallQuake.quakeRed.value=m.red;
      hallQuake.quakeTime.value=m.mended?0:m.repair<0?Math.min(m.t,150):m.t;   // (once it is quiet the hall may keep its finished picture, three-post.js)
      u.quakePower.value.fromArray(m.power);
      u.quakeRed.value=m.red;
      dusk.value=m.dusk;lobbyRoot.userData.wrecked=m.wreck&&m.t>18.8;
      u.quakeHeat.value.set(m.heat,-1.9+2*m.lava);
      u.quakeTime.value=m.mended?0:m.t;   // (repaired: the snow lies whole again before the lights are back)
      u.quakeBoard.value=m.board;
      u.quakeAfter.value.set(m.after?.n??0,Math.min(m.after?.s??1e3,60),m.trickle?.n??0,Math.min(m.trickle?.s??1e3,60));
      for(const [mat,color] of plain)mat.color.copy(color).multiplyScalar(.05+.95*m.power[3]);
    }
  };
}
