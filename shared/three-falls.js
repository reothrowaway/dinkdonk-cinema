// What still comes down once the cataclysm has settled (queue 141, owner 24 Dec 2026: "some dust and debry falls from the ceiling
// every once in a while"): a trickle of dust with a few crumbs now and then, more of it with every aftershock. The clock says when
// (quakeAfter: number and seconds of the last aftershock, then of the last trickle), dropAt in shared/cataclysm.js says where.
// Crumbs land and stay lying until Repair.
import * as T from 'three';
import {veil,nearby,toScreen} from './three-cataclysm.js';
import {dropAt} from './cataclysm.js';

const KEEP=48;   // so many trickles leave their crumbs; after that only dust comes
export function falls({uniforms,light,hall=false,top,ground}){
  let seed=hall?31:17;const rnd=()=>{seed=(seed*16807)%2147483647;return seed/2147483647;},span=(a,b)=>a+(b-a)*rnd();
  const dust={a:[],b:[]},bits={a:[],b:[]};
  // a: x, z, ground, when it starts within its fall | b: number, 0 = trickle 1 = aftershock, size, a die
  const place=(n,shock,x,z,many,more)=>{
    const g=ground(x,z);
    for(let i=0;i<many;i++){dust.a.push(x+span(-.32,.32)*(shock?1.7:1),z+span(-.28,.28)*(shock?1.7:1),g,rnd()*(shock?2.2:1.5));dust.b.push(n,shock,span(.13,.30),rnd());}
    for(let i=0;i<more;i++){const X=x+span(-.42,.42),Z=z+span(-.38,.38);bits.a.push(X,Z,ground(X,Z),rnd()**1.5*(shock?1.9:.8));bits.b.push(n,shock,rnd()<.16?span(.055,.10):span(.018,.05),rnd());}
  };
  for(let n=0;n<KEEP;n++){const [x,z]=dropAt(n,hall);place(n,0,x,z,16,9);}
  for(let n=0;n<16;n++)for(let i=0;i<6;i++){const [x,z]=dropAt(200+n*6+i,hall);place(n,1,x,z,18,10);}
  const when=`float when(vec4 b){return b.y>.5?(mod(quakeAfter.x,16.)==b.x?quakeAfter.y:quakeAfter.x>b.x?99.:-1.):(mod(quakeAfter.z,${KEEP}.)==b.x?quakeAfter.w:quakeAfter.z>b.x?99.:-1.);}
    bool again(vec4 b){return b.y>.5?quakeAfter.x>=16.:quakeAfter.z>=${KEEP}.;}`;
  const make=(base,data,name,order,extra,vertex,fragment)=>{
    const g=new T.InstancedBufferGeometry();g.setAttribute('position',base.attributes.position);if(base.index)g.setIndex(base.index);
    for(const k of ['a','b'])g.setAttribute(k,new T.InstancedBufferAttribute(new Float32Array(data[k]),4));g.instanceCount=data.a.length/4;
    const m=new T.Mesh(g,new T.ShaderMaterial({uniforms:{...uniforms,screen:{value:0}},side:T.DoubleSide,...extra,vertexShader:`attribute vec4 a,b;uniform vec4 quakeAfter;varying vec3 site;varying vec2 st;varying float age,die,clear_;${nearby}${when}\nvoid main(){${vertex}}`,
      fragmentShader:`${light}${toScreen}varying vec3 site;varying vec2 st;varying float age,die,clear_;void main(){${fragment}}`}));
    m.userData.live=hall;   // (three-post.js draws it over the resting auditorium)
    m.name='Cataclysm '+name;m.frustumCulled=false;m.renderOrder=order;return m;
  };
  const H=top.toFixed(2);
  const powder=make(new T.PlaneGeometry(2,2),dust,'falling dust',8,{transparent:true,...veil,depthWrite:false},`
      float s=when(b)-a.w,life=2.1+.9*b.w;age=s/life;die=b.w;st=position.xy;
      bool off=s<0.||age>1.;
      vec3 p=vec3(a.x,${H},a.y);float fall=1.35*s+.55*s*s;p.y=max(a.z+.10,p.y-fall);p.x+=.10*sin(s*2.+b.w*20.);
      float low=1.-smoothstep(a.z,${H},p.y);site=p;
      vec4 at=viewMatrix*modelMatrix*vec4(p,1.);clear_=nearby(at,1.4,2.8);
      at.xy+=position.xy*b.z*mix(vec2(.45,1.9),vec2(2.0,1.25),low)*(.7+.9*clamp(age,0.,1.));
      gl_Position=off||clear_<=0.?vec4(2.,2.,2.,1.):projectionMatrix*at;`,`
      float r=length(st),f=.6*qn(vec3(st*2.1+die*31.,1.))+.4*qn(vec3(st*4.9+die*7.,age*2.));
      float a=(1.-smoothstep(.05,1.,r+.55*(.5-f)))*smoothstep(0.,.10,age)*(1.-age)*.62;if(a<.004)discard;
      gl_FragColor=vec4(onScreen(eventLight(site,normalize(vec3(.4,.8,.4)),vec3(.56,.50,.43))*(.8+.5*f)+vec3(.010,.009,.010)),a*clear_);`);
  const stone=new T.IcosahedronGeometry(1,0);{const p=stone.attributes.position;for(let i=0;i<p.count;i++){const k=.75+.4*Math.abs(Math.sin(p.getX(i)*5.1+p.getY(i)*3.7+p.getZ(i)*4.3));p.setXYZ(i,p.getX(i)*k*1.25,p.getY(i)*k*.62,p.getZ(i)*k);}}
  const crumbs=make(stone,bits,'falling crumbs',0,{},`
      // (all numbers used up: what lies stays, and only dust comes down)
      float s=again(b)?99.:when(b)-a.w,h=${H}-a.z,air=sqrt(h/3.6),k=clamp(s/air,0.,1.),turn=b.w*6.283+k*9.;die=b.w;age=k;st=vec2(0.);clear_=1.;
      bool off=s<=0.;
      // it bounces once and lies
      float hop=s>air?max(0.,.10-abs(s-air-.13)*.77)*step(s,air+.27):0.;
      vec3 p=position*b.z;float c=cos(turn),d=sin(turn);p.xz=mat2(c,d,-d,c)*p.xz;float e=turn*(1.-step(.999,k));p.xy=mat2(cos(e),-sin(e),sin(e),cos(e))*p.xy;
      site=vec3(a.x,max(${H}-3.6*min(s,air)*min(s,air),a.z)+hop+b.z*.5,a.y)+p;
      gl_Position=off?vec4(2.,2.,2.,1.):projectionMatrix*viewMatrix*modelMatrix*vec4(site,1.);`,`
      vec3 n=normalize(cross(dFdx(site),dFdy(site)));vec3 dye=die<.62?vec3(.46,.41,.35):die<.85?vec3(.36,.27,.21):vec3(.20,.20,.21);
      gl_FragColor=vec4(onScreen(eventLight(site,n,dye*(.75+.5*qn(site*23.)))),1.);`);
  const group=new T.Group();group.name='Cataclysm falls';group.add(powder,crumbs);
  return group;
}
