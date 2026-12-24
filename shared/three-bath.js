// The restroom in the cataclysm (queue 141, owner 24 Dec 2026: "it could be destoyed, it could be flooded, some of the pipes
// burst, whatever, be inventive"): a pipe bursts out of the tiled wall, the toilets go off like geysers, the floor floods and the
// water runs out under the door, with a duck and toilet paper on it. Every aftershock sets the geysers off again. Clean water only.
import * as T from 'three';
import {quakeShader,quakeUniforms,veil,nearby} from './three-cataclysm.js';
import {eventLight} from './three-rift.js';
import {kitTools as K,settle,topple,ease,chunkMesh} from './three-ruins.js';

const {box,hole,rubble,quad,span,rnd}=K;
const TILE=[.62,.56,.47],GROUT=[.30,.27,.23],PLASTER=[.40,.36,.30],COPPER=[.40,.17,.07],STEEL=[.27,.29,.31],STUD=[.24,.15,.08],PAPER=[.80,.80,.78],DUCK=[.86,.52,.02],BILL=[.70,.16,.01];
const PIPE=[.02,2.18,7.2],BOWLS=[4.42,5.42,6.42,7.42].map(z=>[.42,.46,z]),BURST=37.3,GEYSER=[41.4,42.3,43.5,47.1];
const G=7.2;   // (falls like everything else in the event)

function tube(a,b,r,color,o={}){
  const p=new T.Vector3(...a),d=new T.Vector3(...b).sub(p),q=new T.Quaternion().setFromUnitVectors(new T.Vector3(0,1,0),d.clone().normalize()),n=10,at=(i,k)=>new T.Vector3(Math.cos(i/n*6.283)*r,0,Math.sin(i/n*6.283)*r).applyQuaternion(q).add(p).addScaledVector(d,k).toArray();
  for(let i=0;i<n;i++)quad(at(i,0),at(i+1,0),at(i+1,1),at(i,1),color.map(k=>k*(.55+.75*Math.max(0,Math.cos(i/n*6.283-.8)))),.6,o.at||0,o.base||0);
}
// A round body of rings: used for what floats.
function lathe(rows,n,color,out){
  for(let j=0;j<rows.length-1;j++)for(let i=0;i<n;i++){
    const at=(k,l)=>{const [r,y,z=0]=rows[l],a=k/n*6.283;return [Math.cos(a)*r,y,Math.sin(a)*r+z];},A=at(i,j),B=at(i+1,j),C=at(i+1,j+1),D=at(i,j+1);
    const a=(i+.5)/n*6.283,s=rows[j+1][1]-rows[j][1],c=rows[j][0]-rows[j+1][0],l=Math.hypot(s,c)||1,N=[Math.cos(a)*s/l,c/l,Math.sin(a)*s/l];
    for(const p of [A,B,C,A,C,D]){out.pos.push(...p);out.nor.push(...N);out.col.push(...color);}
  }
}

function build(){
  K.start();
  const wall=(z,y)=>[.034,y,z];
  // --- the wall where the pipe runs: tiles, plaster and studs gone ---
  K.stage=BURST+.2;
  hole([[6.35,1.75],[7.0,1.62],[7.75,1.72],[8.05,2.15],[7.9,2.62],[7.2,2.80],[6.55,2.66],[6.25,2.2]],wall,[-1,0,0],.075,PLASTER,BURST,.13,{skin:TILE,fling:1.5,spread:.45,step:.15});
  quad([-.17,1.5,6.1],[-.17,1.5,8.2],[-.17,2.95,8.2],[-.17,2.95,6.1],[.13,.075,.05],.4);
  for(let y=1.55;y<2.9;y+=.12)for(let z=6.1-(Math.round(y/.12)%2)*.12;z<8.2;z+=.25)quad([-.165,y,z],[-.165,y,z+.235],[-.165,y+.108,z+.235],[-.165,y+.108,z],[.19,.08,.05].map(k=>k*span(.6,1.2)),.45);
  for(const z of [6.55,7.72])box([-.09,2.2,z],[.055,.75,.035],STUD.map(k=>k*span(.8,1.2)),.55);
  // the pipe: up from the floor to where it has torn, its other end bent out of the wall
  tube([-.08,1.5,7.2],[-.08,2.02,7.2],.052,COPPER);tube([-.08,2.02,7.2],[.03,2.15,7.21],.052,COPPER);box([-.08,1.86,7.2],[.066,.035,.066],COPPER.map(k=>k*1.25),.7);
  tube([-.08,2.95,7.24],[-.08,2.58,7.24],.052,COPPER);tube([-.08,2.58,7.24],[.10,2.44,7.30],.052,COPPER);
  tube([-.10,1.5,6.86],[-.10,2.9,6.86],.034,STEEL);
  K.stage=0;
  // --- tiles that came off elsewhere: the bare bed shows ---
  const off=[];
  for(const [z,y,n,at] of [[5.0,2.12,7,37.1],[4.1,1.72,5,41.5],[8.35,2.05,4,41.9],[5.75,1.5,4,47.0],[6.1,1.98,3,37.5]])for(let i=0;i<n;i++){
    const u=Math.round((z+(i%3)*.185+(i>4?.09:0))/.185)*.185,v=Math.round((y-Math.floor(i/3)*.245)/.245)*.245,t=at+i*.13;off.push([u,v,t]);
    quad([.037,v-.118,u-.088],[.037,v-.118,u+.088],[.037,v+.118,u+.088],[.037,v+.118,u-.088],GROUT.map(k=>k*span(.65,1.05)),.6,t,100);
  }
  // --- on the floor: tiles, whole and broken, plaster ---
  for(let i=0;i<74;i++){const near=i<44,x=near?.25+rnd()**1.6*1.9:span(.2,2.7),z=near?7.2+span(-1.,1.):span(3.6,8.6),s=rnd()<.35?1:span(.35,.7);
    box([x,.035+span(0,.03),z],[.085*s,.011,.115*s],TILE.map(k=>k*span(.75,1.15)),.8,{yaw:rnd()*6.3,tip:span(-.28,.28),lean:span(-.28,.28),at:(near?BURST+.45:[37.7,42.1,47.5][i%3])+rnd()*.5,base:99});}
  rubble([.62,.0,7.95],[.42,.55],.20,34,BURST+.3,[PLASTER,TILE,PLASTER,STUD]);
  // --- toilet paper everywhere ---
  for(let i=0;i<9;i++){const x=span(.6,2.6),z=span(3.7,8.3);let a=[x,.055,z],d=rnd()*6.3;for(let k=0;k<7;k++){d+=span(-.7,.7);const b=[a[0]+Math.cos(d)*.13,.05+.02*Math.sin(k*1.9),a[2]+Math.sin(d)*.13],w=[-Math.sin(d)*.05,0,Math.cos(d)*.05];
    quad([a[0]-w[0],a[1],a[2]-w[2]],[a[0]+w[0],a[1],a[2]+w[2]],[b[0]+w[0],b[1],b[2]+w[2]],[b[0]-w[0],b[1],b[2]-w[2]],PAPER.map(c=>c*span(.8,1.)),.9,44+i*.4,100);a=b;}}

}

export async function bath({root,u,idle,pieces}){
  const uniforms=Object.fromEntries(Object.keys(quakeUniforms()).map(k=>[k,u[k]])),group=new T.Group();group.name='Cataclysm restroom';
  build();await idle();
  const {kit,mask,bits}=K.built,geo=a=>{const g=new T.BufferGeometry();for(const [k,[v,n]] of Object.entries(a))g.setAttribute(k,new T.Float32BufferAttribute(v,n));return g;};
  const flow={value:[0,0,0,0,0]},level={value:0};   // how hard each source runs (pipe, four toilets), how far the flood has come
  // The room's own light: one red lamp on the wall, what the mains give when they try, the sky from above.
  const light=`${quakeShader}${eventLight}
    vec3 bathLight(vec3 p,vec3 n,vec3 dye){return eventLight(p,n,dye)+dye*vec3(.62,.60,.55)*(.35+.65*max(0.,n.y))*quakePower.y;}`;
  const built=new T.Mesh(geo({position:[kit.pos,3],normal:[kit.nor,3],tint:[kit.col,3],more:[kit.more,3]}),new T.ShaderMaterial({uniforms:{...uniforms,level},side:T.DoubleSide,
    vertexShader:`attribute vec3 tint,more;uniform float quakeTime;varying vec3 site,facing,dye;varying float sky;
      void main(){vec3 p=position;float s=quakeTime-more.y;if(more.y>0.){if(more.z<90.)p.y=mix(more.z,p.y,smoothstep(0.,.45,s));else if(more.z<99.5)p.y+=max(0.,.42-s)*4.6*step(p.y,1.);}
        site=p;facing=normal;dye=tint;sky=more.x;gl_Position=more.y>0.&&s<=0.?vec4(2.,2.,2.,1.):projectionMatrix*modelViewMatrix*vec4(p,1.);}`,
    fragmentShader:`${light}uniform float level;varying vec3 site,facing,dye;varying float sky;
      void main(){float g=qn(site*vec3(31.,37.,31.)),big=qn(site*6.3);vec3 c=dye*(.74+.44*g)*(.84+.28*big);
        c*=mix(1.,.45,(1.-smoothstep(.02,.10,site.y-.1*level))*step(.05,level));   // wet
        gl_FragColor=vec4(bathLight(site,normalize(facing),c)*mix(.5,1.1,sky),1.);}`}));
  built.name='Cataclysm restroom damage';
  const maskMesh=new T.Mesh(geo({position:[mask.pos,3],at:[mask.at,1]}),new T.ShaderMaterial({uniforms,colorWrite:false,depthWrite:false,depthTest:false,side:T.DoubleSide,stencilWrite:true,stencilRef:2,stencilWriteMask:2,stencilFuncMask:255,stencilFunc:T.AlwaysStencilFunc,stencilZPass:T.ReplaceStencilOp,
    vertexShader:'attribute float at;uniform float quakeTime;void main(){gl_Position=quakeTime<at?vec4(2.,2.,2.,1.):projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'void main(){gl_FragColor=vec4(0.);}'}));
  maskMesh.name='Cataclysm restroom mask';maskMesh.renderOrder=-999;
  const chunks=chunkMesh(bits,uniforms,quakeShader+eventLight);

  // ---------- the water ----------
  // One sheet over restroom and corridor. It creeps out from the sources, then under the door, along the grout and the carpet.
  const sheet=new T.Mesh(new T.PlaneGeometry(7.4,8.8,1,1).rotateX(-Math.PI/2).translate(3.72,0,4.5),new T.ShaderMaterial({uniforms:{...uniforms,flow,level},transparent:true,...veil,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-8,
    vertexShader:'uniform float level;varying vec3 site;void main(){vec3 p=position;p.y=.014+.085*level*step(p.z,20.);site=p;gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);}',
    fragmentShader:`${light}uniform float flow[5],level;varying vec3 site;
      float drops(vec2 p,vec2 at,float strong){float d=length(p-at);return strong*sin(d*34.-quakeTime*13.)*exp(-d*2.6);}
      float height(vec2 p){
        float t=quakeTime,h=.55*qn(vec3(p*2.6+vec2(t*.22,-t*.16),t*.35))+.30*qn(vec3(p*6.1-vec2(t*.4,t*.3),t*.6))+.12*qn(vec3(p*13.,t*1.1));
        h+=.22*drops(p,vec2(1.55,7.25),flow[0]);
        for(int i=0;i<4;i++)h+=.20*drops(p,vec2(.62,4.42+float(i)),flow[i+1]);
        return h;
      }
      void main(){
        vec2 p=site.xz;bool room=p.x<2.9&&p.y>3.3&&p.x>.04&&p.y<8.86;
        // how far it is from where the water comes from (outside: from the gap under the door)
        float rough=.55*qn(vec3(p*1.7,3.))+.3*qn(vec3(p*4.3,8.))+.15*qn(vec3(p*10.,2.));
        float reach;
        if(room){float d=distance(p,vec2(1.2,7.2))*.42;reach=level*3.4-d-rough*.8;}
        else if(p.y<3.3&&p.x>.06&&p.y>.08){vec2 q=(p-vec2(1.95,3.25))*vec2(p.x>1.95?.62:.9,1.05);reach=(level-.45)*5.6-length(q)-rough*1.15;}
        else discard;
        if(reach<0.)discard;
        const float e=.03;float h=height(p);
        vec3 n=normalize(vec3((h-height(p+vec2(e,0.)))/e*.16,1.,(h-height(p+vec2(0.,e)))/e*.16));
        const vec3 V=vec3(.6124,.5,.6124);
        vec3 r=reflect(-V,n);
        // what it mirrors: the red lamps, the tiled wall behind the stalls, the night above
        vec3 lamp=(room?vec3(.16,1.62,5.5):vec3(2.35,2.02,.16))-site;lamp=normalize(lamp);
        float gl=pow(max(0.,dot(r,lamp)),room?70.:46.),wide=pow(max(0.,dot(r,lamp)),7.);
        vec3 sky=vec3(.030,.044,.080)*(.4+.6*max(0.,r.y));
        vec3 rgb=sky+quakeRed*(vec3(3.2,.42,.26)*gl+vec3(.36,.040,.028)*wide)+vec3(.50,.47,.42)*quakePower.y*(.25+pow(max(0.,dot(r,normalize(vec3(-.3,1.,-.2)))),12.));
        // foam where it comes down, a pale rim where it creeps
        float foam=0.;for(int i=0;i<4;i++)foam+=flow[i+1]*exp(-3.4*distance(p,vec2(.72,4.42+float(i))));foam+=flow[0]*exp(-2.5*distance(p,vec2(1.6,7.25)));
        foam*=smoothstep(.30,.72,qn(vec3(p*11.+n.xz*2.,quakeTime*1.7)));
        float rim=exp(-reach*26.);
        vec3 white=eventLight(site,vec3(0.,1.,0.),vec3(.62,.66,.70))+vec3(.40)*quakePower.y;
        rgb+=white*(min(1.,foam)*.85+rim*.16);
        float a=clamp(.60+.5*gl+foam*.6+rim*.2,0.,.95)*smoothstep(0.,.05,reach);
        gl_FragColor=vec4(rgb,a);
      }`}));
  sheet.name='Cataclysm flood';sheet.renderOrder=5;

  // ---------- jets: streaks of water thrown up, falling back, and the mist round them ----------
  const jet={a:[],b:[],c:[]};   // a: from + start | b: velocity, life | c: size, source, kind, chance
  const put=(at,v,life,size,source,kind)=>{jet.a.push(...at,rnd()*life);jet.b.push(...v,life);jet.c.push(size,source,kind,rnd());};
  for(let i=0;i<330;i++){const k=rnd();put([PIPE[0]+.06,PIPE[1]+span(-.03,.05),PIPE[2]+span(-.04,.04)],[span(1.5,2.5)*(1-.25*k),span(-.1,1.5),span(-.55,.55)*(.4+k)],span(.62,.95),span(.018,.042),0,0);}
  BOWLS.forEach((b,i)=>{for(let k=0;k<190;k++){const a=rnd()*6.283,w=rnd()**1.5*.62,hi=span(.62,1.)-.25*w;put([b[0]+Math.cos(a)*.08,b[1],b[2]+Math.sin(a)*.08],[Math.cos(a)*w+.06,5.6*hi,Math.sin(a)*w],5.6*hi*2/G+.06,span(.018,.044),i+1,0);}});
  for(let i=0;i<34;i++)put([span(.3,1.5),span(1.2,2.1),7.2+span(-.4,.4)],[span(.1,.5),span(-.4,.1),span(-.2,.2)],span(.9,1.7),span(.16,.34),0,1);
  BOWLS.forEach((b,i)=>{for(let k=0;k<20;k++)put([b[0]+span(-.2,.35),span(.8,2.6),b[2]+span(-.25,.25)],[span(-.05,.25),span(-.5,.2),span(-.15,.15)],span(.9,1.6),span(.15,.32),i+1,1);});
  // drips from the edge of the hole and from the torn pipe above, for good
  for(let i=0;i<26;i++)put([.06,span(1.68,1.8),span(6.5,7.95)],[0,0,0],span(.62,.72),.011,0,2);
  const jg=new T.InstancedBufferGeometry();jg.setAttribute('position',new T.Float32BufferAttribute([-1,-1,0,1,-1,0,1,1,0,-1,1,0],3));jg.setIndex([0,1,2,0,2,3]);
  for(const k of ['a','b','c'])jg.setAttribute(k,new T.InstancedBufferAttribute(new Float32Array(jet[k]),4));jg.instanceCount=jet.a.length/4;
  const jets=new T.Mesh(jg,new T.ShaderMaterial({uniforms:{...uniforms,flow,level},transparent:true,...veil,depthWrite:false,side:T.DoubleSide,
    vertexShader:`attribute vec4 a,b,c;uniform float quakeTime,flow[5],level;varying vec2 st;varying float age,kind,clear_,mine;varying vec3 site;${nearby}
      void main(){
        int s=int(c.y+.5);float on=flow[s],life=b.w,x=quakeTime+a.w,turn=floor(x/life),k=x-turn*life;age=k/life;kind=c.z;mine=fract(sin(a.w*91.7+turn*12.9+c.w*7.)*43758.5);
        // a weak source throws low, and fewer drops
        bool off=on<.02||mine>on*1.15+(kind==2.?1.:0.);
        float push=kind==0.&&s>0?mix(.34,1.,on):1.;
        vec3 v=b.xyz*vec3(1.,push,1.),p=a.xyz+v*k;if(kind!=1.)p.y-=.5*${G.toFixed(1)}*k*k;
        if(kind==0.&&s>0&&k>2.*v.y/${G.toFixed(1)}+.05)off=true;
        p.y=max(p.y,.03+.085*level);
        vec3 w=kind==1.?vec3(0.,1.,0.):v-vec3(0.,${G.toFixed(1)}*k,0.);
        vec4 at=viewMatrix*vec4(p,1.);vec2 along=normalize((viewMatrix*vec4(w,0.)).xy+1e-4),side=vec2(-along.y,along.x);
        float size=kind==1.?c.x*(.6+age):c.x,len=kind==1.?size:size+min(.10,length(w)*.019);
        st=position.xy;site=p;clear_=nearby(at,.7+size,1.8+size);
        at.xy+=side*position.x*size*(kind==1.?1.:.42)+along*position.y*len;
        gl_Position=off||clear_<=0.?vec4(2.,2.,2.,1.):projectionMatrix*at;
      }`,
    fragmentShader:`${light}varying vec2 st;varying float age,kind,clear_,mine;varying vec3 site;
      void main(){float kd=floor(kind+.5);
        float r=length(st),a;vec3 dye=vec3(.62,.68,.74);
        if(kd==1.){a=(1.-smoothstep(.0,1.,r))*smoothstep(0.,.2,age)*(1.-age)*.20;}
        else a=(1.-smoothstep(.45,1.,abs(st.x)))*(1.-smoothstep(.55,1.,abs(st.y)))*.62;
        if(a<.004)discard;
        vec3 rgb=eventLight(site,normalize(vec3(.5,.6,.5)),dye)*(1.15+.8*mine)+dye*vec3(.75,.72,.66)*quakePower.y;
        gl_FragColor=vec4(rgb,a*clear_);
      }`}));
  jets.name='Cataclysm jets';jets.renderOrder=8;

  // ---------- what floats: the duck and rolls of paper ----------
  const solid=(o)=>{const m=new T.Mesh(geo({position:[o.pos,3],normal:[o.nor,3],tint:[o.col,3]}),new T.ShaderMaterial({uniforms,side:T.DoubleSide,
    vertexShader:'attribute vec3 tint;varying vec3 site,facing,dye;void main(){vec4 p=modelMatrix*vec4(position,1.);site=p.xyz;facing=mat3(modelMatrix)*normal;dye=tint;gl_Position=projectionMatrix*viewMatrix*p;}',
    fragmentShader:`${light}varying vec3 site,facing,dye;void main(){vec3 n=normalize(facing);gl_FragColor=vec4(bathLight(site,n,dye)*1.25+dye*.012+pow(max(0.,dot(reflect(-vec3(.6124,.5,.6124),n),normalize(vec3(.16,1.9,5.5)-site))),24.)*vec3(.5,.08,.05)*quakeRed,1.);}`}));m.frustumCulled=false;return m;};
  const ball=(r,y,z,n=9)=>Array.from({length:n+1},(_,i)=>[Math.max(.0005,Math.sin(i/n*Math.PI)*r),y-Math.cos(i/n*Math.PI)*r,z]);
  const d={pos:[],nor:[],col:[]};
  lathe(ball(.115,.075,0).map(([r,y,z],i,a)=>[r,.075+(y-.075)*.78,z]),18,DUCK,d);lathe(ball(.074,.205,.055),14,DUCK,d);
  {const add=(a,b,c,n,k)=>{for(const p of [a,b,c]){d.pos.push(...p);d.nor.push(...n);d.col.push(...k);}};
    add([-.036,.196,.115],[.036,.196,.115],[0,.190,.185],[0,.9,.4],BILL);add([-.036,.196,.115],[0,.214,.112],[0,.190,.185],[-.6,.6,.5],BILL);add([.036,.196,.115],[0,.214,.112],[0,.190,.185],[.6,.6,.5],BILL);   // bill
    add([-.05,.10,-.09],[.05,.10,-.09],[0,.175,-.16],[0,.6,-.7],DUCK);
    for(const s of [-1,1])add([s*.070,.226,.086],[s*.052,.246,.104],[s*.048,.222,.118],[s,.3,.6],[.01,.01,.01]);}
  const duck=solid(d);duck.name='Cataclysm duck';duck.scale.setScalar(1.9);
  const rolls=[0,1,2].map(i=>{const o={pos:[],nor:[],col:[]};lathe([[.026,-.055],[.062,-.055],[.062,.055],[.026,.055]],14,PAPER,o);lathe([[.026,.056],[.026,-.056]],10,[.22,.15,.09],o);const m=solid(o);m.name='Cataclysm paper roll';m.scale.setScalar(1.5);return m;});
  // where they drift: round the room, one after the other out through the door
  const path=new T.CatmullRomCurve3([[1.75,7.7],[1.95,6.6],[1.6,5.6],[1.85,4.6],[1.9,3.8],[1.98,3.0],[2.25,2.6],[2.8,2.35],[3.1,2.0],[2.7,1.6],[2.2,1.85]].map(([x,z])=>new T.Vector3(x,0,z)));

  // ---------- the stall doors and the dryer ----------
  const doors=[1,2,3,4].map(i=>root.getObjectByName('Stall'+i)).map(o=>o&&{o,home:{p:o.position.clone(),q:o.quaternion.clone(),s:o.scale.clone()}});
  const turn=new T.Matrix4(),about=(o,home,at,rot)=>{   // turn a leaf about a point of its own hinge frame
    o.quaternion.copy(home.q);o.position.copy(home.p);o.scale.copy(home.s);o.updateMatrix();const m=o.matrix.clone();
    turn.makeTranslation(at.x,at.y,at.z).multiply(new T.Matrix4().makeRotationFromEuler(rot)).multiply(new T.Matrix4().makeTranslation(-at.x,-at.y,-at.z)).multiply(m);
    turn.decompose(o.position,o.quaternion,o.scale);
  };
  for(const o of [built,maskMesh,sheet,jets,chunks])o.frustumCulled=false;
  group.add(maskMesh,built,chunks,sheet,jets,duck,...rolls);
  const v=new T.Vector3(),rot=new T.Euler(),hinge=new T.Vector3();let touched=false;
  const rest=()=>{if(!touched)return;touched=false;for(const d of doors)if(d){d.o.position.copy(d.home.p);d.o.quaternion.copy(d.home.q);d.o.scale.copy(d.home.s);}};
  return {group,mask:maskMesh,
    step(m){
      const t=m.t;group.visible=m.wreck&&t>BURST-.3;
      if(!m.wreck){rest();return;}
      // strong when it bursts, half later on; the geysers bubble low between the aftershocks
      const again=m.after?m.after.strength*ease(m.after.s,.4,1.1)*(1-ease(m.after.s,5,8.5)):0;
      flow.value[0]=t<BURST?0:Math.max(.42,1-.58*ease(t,BURST+7,BURST+16),.42+.58*again);
      GEYSER.forEach((at,i)=>{const s=t-at,wave=.5+.5*Math.sin(t*(.9+.17*i)+i*2.1);flow.value[i+1]=s<0?0:Math.min(1,Math.max(ease(s,0,.35)*(1-ease(s,4.5,7.5)),.10+.10*wave*wave,again*(1-.12*i)));});
      level.value=ease(t,BURST+.5,BURST+9)*.45+ease(t,GEYSER[0],GEYSER[0]+26)*.55;
      const live=Math.min(1,m.shake);
      if(t>8){
        touched=true;
        // 1 rattles, 2 hangs by its upper hinge, 3 lies on the floor, 4 swings
        const k2=settle(t,37.0,1.4,5.6),f3=topple(t,41.7,.9);
        doors.forEach((d,i)=>{if(!d)return;hinge.set(0,i===1?.98:i===2?.08:0,0);   // (each leaf's parent stands at its hinge)
          if(i===1)rot.set(-.30*k2-.03*live*Math.sin(t*14),0,.16*k2);
          else if(i===2)rot.set(0,.10*f3,-1.46*f3+.02*live*Math.sin(t*17));
          else rot.set(0,(i===3?.75*settle(t,46.9,.9,3.1):0)+.10*live*Math.sin(t*(9+i)),0);
          about(d.o,d.home,hinge,rot);});
      }
      const y=.014+.085*level.value;
      const float=(o,at,i)=>{const s=Math.max(0,t-at),k=i<0?Math.min(1,s/75):Math.min([.22,.45,.86][i],s/90);o.visible=t>at;
        path.getPoint(Math.min(.999,k),v);const out=T.MathUtils.smoothstep(v.z,2.9,3.6),swirl=out>.5?.06:.30*T.MathUtils.smoothstep(2.9-v.z,.2,1.2);
        o.position.set(v.x+swirl*Math.sin(t*.5+i*2),y+(i<0?-.012:.012)+.012*Math.sin(t*2.3+i)+.03*again*Math.sin(t*7+i)+(1-Math.min(1,s/.5))*.6,v.z+swirl*Math.cos(t*.43+i*1.7));
        if(i<0)o.rotation.set(.10*Math.sin(t*1.9),t*.23+.6*Math.sin(t*.31),.13*Math.sin(t*2.3));else o.rotation.set(1.57+.12*Math.sin(t*1.7+i),0,t*.16+i*2);};
      float(duck,47,-1);rolls.forEach((r,i)=>float(r,44+i*4,i));
    }};
}
