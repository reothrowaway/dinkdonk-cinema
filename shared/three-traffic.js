// The street's vehicles (Brief 125, 23 Dec 2026: twelve new ones, and the sedans, taxi, police car and bus remade), modeled by
// roxy3d/vehicles125/*.py. Local coordinates: +X forward, +Z the vehicle's right. One material draws a whole vehicle: every
// vertex carries its color and a kind (paint, chrome, lamp, bulb...), so a vehicle is one draw for the body and one for each
// part that moves (axles, blade, doors).
import * as T from 'three';
import {quakeShader,quakeUniforms} from './three-cataclysm.js';

// kinds, in the order of kit.py: 0 matte 1 paint 2 chrome 3 glass 4 snow 5 headlamp 6 tail 7 indicator 8 9 beacons 10 warm sign
// 11 fairy bulb 12 satin 13 flag 14 fir 15 lit goods 16 the car's own color 17 lit cabin window 18 bright color
const vertexShader=`
  attribute vec4 _facing,_tint;
  varying vec3 site,facing,offset,shade3,glow;
  varying float coat,mirrored;
  flat varying float kind;
  uniform float time,brake,blink,tall,quake,quakeTime;
  uniform vec2 beacon;
  uniform vec3 livery;
  void main(){
    kind=_tint.w;
    vec3 c=pow(_tint.rgb/255.,vec3(2.2)),p=position;
    float w=max(0.,_facing.w);   // how loose this point is, 0 to 1 (the attribute is already normalized)
    if(kind==13.){p.z+=sin(time*9.-w*4.5)*.06*w;p.y+=(sin(time*6.7-w*3.)*.022+.008)*w;}
    if(kind==14.){p.z+=sin(time*8.)*.045*w;p.y+=(sin(time*10.+1.)*.03+.006)*w;}
    if(kind==16.)c=livery;
    // (the cataclysm: the people in the bus windows have got off before it goes in. Theirs is the only dark color of this kind.)
    if(kind==17.&&c.r<.15&&quake>0.&&quakeTime>9.)c=vec3(.887,.474,.138);
    coat=kind==1.||kind==16.?.52:kind==2.?.95:kind==3.?.68:kind==12.?.26:.035;
    glow=vec3(0.);
    if(kind==5.)glow=vec3(10.,7.4,4.2);
    else if(kind==6.)glow=mix(vec3(3.3,.027,.012),vec3(10.,.13,.012),brake);
    else if(kind==7.)glow=c*mix(.5,8.,blink);
    else if(kind==8.)glow=c*mix(.3,11.,beacon.x);
    else if(kind==9.)glow=c*mix(.3,11.,beacon.y);
    else if(kind==10.)glow=c*2.1;
    else if(kind==11.)glow=c*(.5+6.5*smoothstep(-.1,.5,sin(time*3.4+position.x*61.+position.z*47.)));
    else if(kind==15.)glow=c*.62;
    else if(kind==17.)glow=c*.95;
    else if(kind==18.)glow=c*.16;
    if(brake<0.)glow=kind==6.?vec3(.09,.003,.002):kind==5.?vec3(.05,.045,.04):glow*.1;   // (the cataclysm: the battery is dead)
    else if(kind==1.||kind==16.)glow=c*.035;   // paint keeps its hue under the blue night light
    shade3=c;
    vec4 at=modelMatrix*vec4(p,1.);
    site=at.xyz;
    vec3 here=modelMatrix[3].xyz;
    mirrored=(site.x-here.x)+.9*(site.z-here.z)+.12*here.x;   // (pinned to the street it jumped half a bulb a frame)

    facing=mat3(modelMatrix)*_facing.xyz;
    offset=mat3(modelMatrix)*(position*(tall>.6?vec3(.1,0.,.46):vec3(.37,0.,.86)));
    gl_Position=projectionMatrix*viewMatrix*at;
  }`;
// The lit cinema front, the shops and the street lamp reach the bodywork by where the vehicle is, and slide over it as it passes.
const fragmentShader=quakeShader+`
  varying vec3 site,facing,offset,shade3,glow;
  varying float coat,mirrored;
  flat varying float kind;
  uniform float parallelView,tall;
  float shine(vec3 ray,vec3 source){return pow(max(0.,dot(ray,normalize(source))),5.);}
  void main(){
    vec3 axis=vec3(viewMatrix[0][2],viewMatrix[1][2],viewMatrix[2][2]);
    vec3 eye=mix(normalize(cameraPosition-site),axis,parallelView);
    vec3 n=normalize(facing);
    if(dot(n,eye)<0.)n=-n;
    float h=site.y/tall,x=site.x;
    float gate=exp(-.29*(x-9.45)*(x-9.45));
    float shop=exp(-.24*(x+3.72)*(x+3.72));
    float pole=exp(-.92*(x-5.06)*(x-5.06));
    float top=max(0.,n.y);
    float shoulder=1.-smoothstep(0.,.32,abs(h-.59));
    vec3 curve=offset;
    curve.y=(1.-top)*(.34*shoulder-.14);
    n=normalize(n+curve*min(1.,coat*1.5)*.7);
    vec3 ray=reflect(-eye,n);
    float fresnel=pow(1.-clamp(dot(n,eye),0.,1.),4.);
    float key=max(0.,dot(n,normalize(vec3(-.34,.83,.47))));
    vec3 warm=vec3(1.,.51,.21);
    vec3 spill=warm*(.49*gate+.38*shop+.72*pole);
    vec3 light=vec3(.046,.068,.12)+vec3(.18,.26,.45)*key+spill*(.18+.68*max(0.,n.y));
    light*=.27+.73*smoothstep(.03,.86,h);
    if(kind==4.||kind==14.&&shade3.b>.6)light=light*1.35+vec3(.02,.035,.075);
    float skyGloss=pow(max(0.,dot(ray,normalize(vec3(-.74,.61,-.27)))),14.);
    vec3 env=vec3(.032,.042,.071)*(.29+.52*max(0.,ray.y)+3.6*skyGloss);
    float reflection=gate*shine(ray,vec3(9.45,2.1,8.7)-site)
      +shop*shine(ray,vec3(-3.72,1.8,9.1)-site)
      +pole*shine(ray,vec3(5.06,1.72,10.1)-site);
    env+=warm*.56*reflection;
    float gloss=coat*(.42+fresnel)*smoothstep(.04,.44,h);
    vec3 surface=shade3*light+gloss*env;
    if(kind==3.){
      surface=vec3(.009,.013,.024)+env*(.34+.8*fresnel);
      // The bulbs strung along the street, mirrored in the glass: one soft row that glides back slowly as the vehicle drives on.
      float cell=mirrored/.17,near=(fract(cell)-.5)*.17,row=site.y-tall*.85-.010*sin(cell*.9);
      vec2 q=vec2(near/.020,row/.015);
      float bulbs=exp(-dot(q,q))+.16*exp(-.09*dot(q,q));
      surface+=warm*bulbs*(.30+.34*gate+.24*shop+.3*pole)*(1.-top);
    }
    float peak=max(glow.r,max(glow.g,glow.b));
    if(quake>0.)surface=quakeLight(surface,shade3*.85+.02,site,parallelView);
    gl_FragColor=vec4(surface+glow,1.+smoothstep(2.,3.,peak));
  }`;

const linear=hex=>new T.Color(hex);
// half length and height for the road light and the shading; how a vehicle moves
export const FLEET={
  bus:{half:1.34,tall:.91},sedan_a:{half:.86,tall:.46},sedan_b:{half:.84,tall:.47},taxi:{half:.86,tall:.5},patrol:{half:.86,tall:.5},
  snowplow:{half:1.09,tall:.86},gifttruck:{half:1.08,tall:.95},treewagon:{half:.92,tall:.6},pickup:{half:.94,tall:.55},pocketcar:{half:.59,tall:.55},
  lastcone:{half:.97,tall:.86},limo:{half:1.41,tall:.45},snowtow:{half:1.28,tall:.84},burgers:{half:1.05,tall:.9},mailvan:{half:1.2,tall:.8},
  courier:{half:.44,tall:.6},garbage:{half:1.4,tall:.96}
};

export function vehicles(scene,models,traffic,sirens,groundHeight,lights){
  const active=new Map(),idle=new Map(),road=lights?.uniforms;
  function instance(name){
    const root=models.getObjectByName(name).clone(),spec=FLEET[name],car={root,name,spec};
    root.name='Car '+name;   // (three-cut.js leaves parts called Car alone)
    const mat=new T.ShaderMaterial({name:'vehicle',side:T.DoubleSide,vertexShader,fragmentShader,uniforms:{
      time:{value:0},brake:{value:0},blink:{value:0},beacon:{value:new T.Vector2()},livery:{value:linear(0x953644)},tall:{value:spec.tall},
      parallelView:road?.parallelView||{value:1},...(road?Object.fromEntries(Object.keys(quakeUniforms()).map(k=>[k,road[k]])):quakeUniforms())}});
    mat.forceSinglePass=true;
    car.uniforms=mat.uniforms;
    car.axles=[];
    root.traverse(o=>{
      if(!o.isMesh)return;
      o.material=mat;
      const piece=o.name.replace(name,'').replace(/^[:_]+/,'');   // three.js drops the colon from node names
      if(/^axle/.test(piece))car.axles.push(o);else car[piece]=o;
    });
    if(car.blade)car.blade.userData.y=car.blade.position.y;
    return car;
  }
  const take=name=>(idle.get(name)||[]).pop()||instance(name);
  const give=car=>{scene.remove(car.root);if(!idle.has(car.name))idle.set(car.name,[]);idle.get(car.name).push(car);};
  // The live traffic, also while the camera flies in: nobody vanishes from the road (Astra job 126).
  const drive=t=>{
    if(road)road.motorCount.value=0;
    for(const [v,car] of active)if(v.gone||!traffic.includes(v)){give(car);active.delete(v);}
    for(const v of traffic){
      if(v.gone)continue;
      const chase=sirens.some(s=>s.v===v),name=chase?'patrol':FLEET[v.type]?v.type:'sedan_a';
      let car=active.get(v);
      if(car&&car.name!==name){give(car);car=null;}
      if(!car){
        car=take(name);
        active.set(v,car);scene.add(car.root);
        car.uniforms.livery.value.set(v.paint??0x953644);
      }
      const {root,uniforms:u,spec}=car,s=t/1000,roll=v.u;
      root.position.set(v.u,groundHeight(v.u,v.lane)+.008,v.lane);
      root.rotation.set(0,v.sign<0?Math.PI:0,0);
      // The cataclysm: the road goes from under it. nose = stuck in the rift nose down, hang = half over the edge, gone = falls.
      // When the lava comes up both that are left lie in it and sink a little further.
      root.visible=true;
      if(v.fall&&road?.quake.value>0){
        const s=road.quakeTime.value-v.fall.at,melt=T.MathUtils.smoothstep(road.quakeHeat.value.y,-1.1,.06),late=Math.max(0,road.quakeTime.value-74);
        if(s>0){
          const e=1-Math.exp(-s*2.1),wob=Math.exp(-s*.9)*Math.sin(s*7.5);
          let pitch=0,roll=0,y=0,x=0,z=0;
          // (every hard jolt lets it slip a little deeper between the ledge and the wall)
          const slip=[36,41,46.5,55].reduce((n,at)=>n+T.MathUtils.smoothstep(road.quakeTime.value,at,at+.5),0);
          if(v.fall.end==='nose'){pitch=-1.02*e+.05*wob-.035*slip+.010*Math.sin(s*1.3)*e;y=-.70*e-.055*slip;roll=.16*e+.03*slip;x=.18*e+.02*slip;z=.12*e;
            pitch+=(.60)*melt;y+=.40*melt-.10*Math.min(1,late/160);roll+=.12*melt;}
          else if(v.fall.end==='hang'){pitch=-.36*e+.035*wob+.012*Math.sin(s*1.7)-.05*slip;y=-.15*e-.045*slip;roll=-.07*e-.03*slip;x=.10*e+.03*slip;
            pitch-=.05*melt;y-=.12*melt+.10*Math.min(1,late/160);}
          else{const f=Math.max(0,s-.25);y=-.05*Math.min(1,s*3)-2.9*f*f;pitch=-.9*Math.min(1.4,f*1.3);z=(v.sign>0?.95:-.45)*Math.min(1,s*1.4);roll=(.25*Math.min(1,s*2.5)+.5*f)*(v.sign>0?1:-1);   // (sideways into the hole)
            root.visible=y>-2.4;}
          root.position.x+=v.sign*x;root.position.y+=y;root.position.z+=z;
          root.rotation.set(roll*v.sign,v.sign<0?Math.PI:0,pitch);
        }
      }
      for(const axle of car.axles)axle.rotation.z=-v.sign*roll/axle.position.y;
      if(car.doorF){
        car.doorAt=(car.doorAt||0)+((v.open?1:0)-(car.doorAt||0))*.16;
        car.doorF.rotation.y=-1.38*car.doorAt;
        car.doorR.rotation.y=1.38*car.doorAt;
      }
      // the snowman and the sad cone always look at the camera's side of the street
      if(car.turn)car.turn.rotation.y=v.sign<0?Math.PI:0;
      if(car.spinner)car.spinner.rotation.y=s*7;
      if(car.blade)car.blade.rotation.z=.012+.02*Math.max(0,Math.sin(roll*2.7)+Math.sin(roll*7.1)*.6);
      if(name==='courier')root.rotation.x=.045*Math.sin(roll*1.3)+.02*Math.sin(roll*3.1);
      if(name==='pocketcar'&&!v.fall){root.position.y+=.007*Math.abs(Math.sin(roll*5.3));root.rotation.z=.012*Math.sin(roll*5.3);}
      const brake=v.lightMode==='brake',blink=(v.signalling||v.lightMode==='ind')&&Math.floor(t/400)%2===0;
      const fast=Math.floor(t/250)%2,slow=Math.sin(s*7);
      u.time.value=s%1000;u.brake.value=v.lightMode==='off'?-1:brake?1:0;u.blink.value=blink?1:0;
      if(chase)u.beacon.value.set(fast,1-fast);else u.beacon.value.set(Math.max(0,slow)**2,Math.max(0,-slow)**2);
      if(road&&road.motorCount.value<8){
        const i=road.motorCount.value++,motors=road.motorists.value,flash=road.signals.value;
        motors[4*i]=v.u;motors[4*i+1]=v.lane;
        motors[4*i+2]=v.sign*spec.half;motors[4*i+3]=brake?1:0;
        flash[2*i]=blink?1:0;flash[2*i+1]=chase?(fast?1:-1):0;
      }
    }
  };
  // Show one of each to the loading warm-up, so the first one on the street compiles and uploads nothing.
  // Returns the call that parks them.
  drive.showcase=()=>{
    const cars=Object.keys(FLEET).map(take),drawn=[];
    for(const car of cars){
      car.root.traverse(o=>{if(o.isMesh&&o.frustumCulled){o.frustumCulled=false;drawn.push(o);}});
      scene.add(car.root);
    }
    return ()=>{
      for(const o of drawn)o.frustumCulled=true;
      cars.forEach(give);
    };
  };
  return drive;
}
