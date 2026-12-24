// The cataclysm in the auditorium (queue 140): the room stands, but the wall is open, the curtain down, the garland and the tree
// lie across the picture's corners. In the hall's own coordinates (x along the screen wall, z away from it).
import * as T from 'three';
import {hallQuake,hallAfter,hallShader,toScreen,veil,nearby,FIRES} from './three-cataclysm.js';
import {kitTools as K,lift,ease,settle,topple,chunkMesh} from './three-ruins.js';
import {more,duct,volume,outside} from './three-hall-more.js';
import {falls} from './three-falls.js';
import {panels} from './three-dust.js';

const {box,beam,hole,rubble,split,span,rnd,quad,tri}=K;
const BRICK=[.20,.085,.055],PLASTER=[.46,.41,.35],WOOD=[.25,.155,.085],STEEL=[.25,.27,.30],WOOL=[.50,.33,.065],VELVET=[.34,.012,.018],GREEN=[.055,.17,.048];
const noise=`
 float qh(vec3 p){p=fract(p*vec3(.1031,.1030,.0973));p+=dot(p,p.yxz+33.33);return fract((p.x+p.y)*p.z);}
 float qn(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
   return mix(mix(mix(qh(i),qh(i+vec3(1,0,0)),f.x),mix(qh(i+vec3(0,1,0)),qh(i+vec3(1,1,0)),f.x),f.y),mix(mix(qh(i+vec3(0,0,1)),qh(i+vec3(1,0,1)),f.x),mix(qh(i+vec3(0,1,1)),qh(i+vec3(1,1,1)),f.x),f.y),f.z);}`;
const A=36.4,B=41.3,C=46.8;
// Times from 1000 on belong to the hallway, which has a clock of its own.
const since='uniform float quakeHallway;float since(float at){return at>=1000.?(quakeHallway<0.?-1.:quakeHallway-(at-1000.)):quakeTime-at;}';

function tube(a,b,r,color,sky){   // a round pipe
  const p=new T.Vector3(...a),d=new T.Vector3(...b).sub(p),q=new T.Quaternion().setFromUnitVectors(new T.Vector3(0,1,0),d.clone().normalize()),n=12,at=(i,k)=>new T.Vector3(Math.cos(i/n*6.283)*r,0,Math.sin(i/n*6.283)*r).applyQuaternion(q).add(p).addScaledVector(d,k).toArray();
  for(let i=0;i<n;i++){const s=.55+.45*Math.cos(i/n*6.283-.8);quad(at(i,0),at(i+1,0),at(i+1,1),at(i,1),color.map(k=>k*(.4+.9*s)),sky);}
}
function garland(points,r,at,balls=true,run=.75){   // (it comes down from one end to the other)
  const first=at;
  const curve=new T.CatmullRomCurve3(points.map(p=>new T.Vector3(...p))),n=Math.round(curve.getLength()*62);
  for(let i=0;i<n;i++){
    const p=curve.getPoint(i/n);at=first+run*i/n;
    for(let k=0;k<3;k++){
      const d=new T.Vector3(span(-1,1),span(-1,1),span(-.7,1)).normalize(),e=p.clone().addScaledVector(d,r*span(.8,1.35)),s=new T.Vector3(span(-1,1),span(-1,1),span(-1,1)).normalize().multiplyScalar(r*.28);
      tri(p.clone().add(s).toArray(),p.clone().sub(s).toArray(),e.toArray(),GREEN.map(c=>c*span(.5,1.6)),.6,at,99);
    }
    if(balls&&rnd()<.16)box([p.x+span(-r,r)*.7,p.y+span(-r,r)*.7,p.z+r*.7],[.028,.028,.028],rnd()<.6?[.42,.02,.02]:[.40,.25,.05],.8,{yaw:rnd()*3,tip:rnd(),at,base:99});
  }
}
function bow(x,y,z,at,s=1){for(const [a,b,l] of [[-.11,.05,.5],[.11,.05,-.5],[-.05,-.13,.25],[.05,-.13,-.25]])box([x+a*s,y+b*s,z],[.085*s,.05*s,.02],[.46,.018,.02],.8,{lean:l,at,base:99});}

let drape;
function build(){
  K.start();drape={pos:[],from:[],look:[]};
  const wall=(z,y)=>[.05,y,z];
  // --- the hole in the side wall, between the second and the third lamp, up to the ceiling ---
  K.stage=A+.3;
  hole([[6.35,4.3],[7.4,3.75],[8.6,3.55],[9.5,3.95],[9.75,5.0],[9.55,6.0],[9.35,6.74],[7.9,6.74],[6.75,6.74],[6.25,5.6]],wall,[-1,0,0],.13,PLASTER,A,.15,{ground:1.5,skin:[.17,.018,.022],fling:.75});
  const far=p=>.35+.5*(p[1]-3)/3.8;
  for(let y=3.1;y<6.28;y+=.155)for(let z=5.7-(Math.round(y/.155)%2)*.16;z<10.4;z+=.325){const c=span(.6,1.15);quad([-.62,y,z],[-.62,y,z+.31],[-.62,y+.142,z+.31],[-.62,y+.142,z],BRICK.map(k=>k*c),far);}
  quad([-.63,3.,5.5],[-.63,3.,10.6],[-.63,6.42,10.6],[-.63,6.42,5.5],[.07,.06,.055],.4);
  for(const z of [6.25,6.95,7.65,9.55]){const cut=z===6.95?4.9:6.6;box([-.18,(3.1+cut)/2,z],[.07,(cut-3.1)/2,.035],WOOD.map(k=>k*span(.8,1.2)),.55);}
  beam([-.2,4.9,6.95],[.35,3.9,7.25],.04,WOOD,.6);beam([-.14,5.75,5.9],[-.1,5.6,9.9],.035,WOOD,.55);
  tube([-.24,3.0,8.12],[-.24,6.58,8.12],.115,STEEL,.6);tube([-.24,3.0,8.48],[-.24,6.58,8.48],.115,STEEL,.6);tube([-.24,3.0,8.86],[-.24,4.7,8.86],.10,STEEL,.6);tube([-.24,4.7,8.86],[.42,4.25,9.02],.10,STEEL,.7);
  for(let i=0;i<120;i++){const k=i%4,c=k===0?[-.35,4.35,7.3]:k===1?[.05,3.75,8.9]:k===2?[-.4,5.7,6.6]:[-.35,4.0,9.4];box([c[0]+span(-.16,.2),c[1]+span(-.26,.26),c[2]+span(-.3,.3)],[span(.05,.13),span(.04,.1),span(.05,.13)],WOOL.map(v=>v*span(.65,1.25)),.7,{yaw:rnd()*6,tip:rnd()*6});}
  K.stage=0;
  // --- what came down: wall panels on the seats of the left block, struts, wool, a heap ---
  const D=A+.55;
  for(const [x,y,z,a,c,yaw,tip,lean] of [[1.25,1.85,7.15,.86,.62,.3,.30,-.16],[1.75,1.98,8.75,.74,.50,-.4,-.26,-.20],[.85,1.60,6.05,.55,.42,.9,.35,-.12],[1.0,2.18,9.75,.60,.40,.1,.18,.24],[2.35,1.42,6.35,.42,.30,1.3,-.2,.3]]){
    box([x,y,z],[a,.035,c],PLASTER.map(k=>k*span(.85,1.1)),.9,{yaw,tip,lean,at:D,base:99});box([x+.05,y-.055,z+.03],[a*.93,.018,c*.9],WOOD.map(k=>k*.7),.5,{yaw,tip,lean,at:D,base:99});
  }
  beam([.12,4.5,7.9],[2.45,1.55,6.75],.045,STEEL,.8,{at:D,base:99});beam([.12,4.1,8.8],[2.25,1.75,9.35],.045,STEEL,.8,{at:D,base:99});beam([.14,3.9,7.2],[1.4,1.6,8.1],.04,WOOD,.8,{at:D,base:99});
  for(const [x,y,z,r] of [[.75,1.72,7.9,.34],[2.15,1.62,7.7,.30],[1.35,1.45,5.75,.33],[.55,2.0,9.2,.30],[2.3,1.9,9.4,.24],[1.0,.95,5.0,.26]])
    for(let i=0;i<46;i++)box([x+span(-r,r),y+span(-.12,.16),z+span(-r,r)],[span(.05,.12),span(.035,.09),span(.05,.12)],WOOL.map(v=>v*span(.6,1.25)),.8,{yaw:rnd()*6,tip:rnd()*6,at:D+.3,base:99});
  const colors=[PLASTER,PLASTER,BRICK,WOOD];
  rubble([1.4,1.0,6.9],[1.5,1.2],.42,90,D,colors);rubble([1.5,1.35,9.0],[1.35,1.0],.36,70,D,colors);rubble([.95,.34,4.55],[.95,.75],.26,60,D+.1,colors);rubble([.55,.34,3.2],[.5,.5],.12,24,D+.2,colors);
  // crumbs on the front floor and in the aisle, more with every aftershock
  for(let i=0;i<150;i++){const t=[36.8,41.5,47.2][i%3]+rnd()*.7,aisle=i%5===0,x=aisle?span(3.1,3.8):span(1.2,16.5),z=aisle?span(5.9,13.5):span(.5,2.5),y=aisle?(z<5.9?.6:.98+.1089*Math.floor((z-5.9)/.7)):.336;box([x,y+.02,z],[span(.02,.06),span(.012,.03),span(.02,.05)],PLASTER.map(k=>k*span(.5,1.)),.8,{yaw:rnd()*6,at:t,base:99});}
  // --- cracks: the side wall, the stage wall beside the screen ---
  const N=[1,0,0],skin=(z,y)=>[.085,y,z];
  split(skin,N,[9.9,4.4],.35,1.0,0.074,8.8,0,[.15,10.7,.9,6.66]);split(skin,N,[6.2,4.6],2.75,5.4,0.074,18.7,0,[.15,14.85,.9,6.66]);split(skin,N,[8.6,3.5],-1.9,2.6,0.061,A,0,[.15,14.85,.9,6.66]);split(skin,N,[13.9,6.5],-1.9,3.2,0.057,B,0,[.15,14.85,.9,6.66]);
  split(skin,N,[3.2,6.6],-1.2,2.6,0.049,B+.2,0,[.15,14.85,.9,6.66]);split(skin,N,[13.3,3.4],-1.5,2.0,0.046,C,0,[.15,14.85,.9,6.66]);split(skin,N,[5.2,4.2],-2.4,2.2,0.049,C+.2,0,[.15,14.85,.9,6.66]);
  split((u,v)=>[u,v,.09],[0,0,1],[1.5,3.4],-1.4,2.4,.05,C,0,[.2,4.7,.6,6.6]);split((u,v)=>[u,v,.09],[0,0,1],[16.3,3.8],-1.9,2.4,.05,B,0,[14.1,17.3,.6,6.6]);
  // --- the garland across the upper left corner of the picture, its other end on the floor under the wall ---
  garland([[4.25,6.55,.16],[4.75,5.78,.2],[5.55,5.28,.22],[6.45,5.42,.2],[7.15,6.02,.18],[7.45,6.6,.14]],.15,A+.5);garland([[4.75,5.78,.2],[4.68,5.1,.2],[4.78,4.45,.2]],.12,A+.5);
  bow(5.55,5.22,.40,A+.5+.28,1.5);
  garland([[.45,.95,5.7],[.55,.62,4.9],[.42,.48,4.2],[.72,.44,3.5],[.5,.44,2.9]],.17,A+.6);garland([[.6,.5,3.6],[1.2,.46,3.2],[1.7,.44,3.35]],.15,A+.6);bow(.75,.62,3.9,A+.6+.45,1.3);
  // --- the left curtain has let go of its rail: one corner still holds ---
  const R=26,W=20,P=(i,j)=>{const s=i/R,w=j/W-.5,wide=.22+.95*Math.sin(Math.min(1,s*1.15)*1.9)*.62+.30*s,cx=4.42-1.02*s-.32*Math.sin(s*3.1),y=6.42-5.98*s-.42*Math.abs(w)*(1-s)*(w<0?1.6:.3);
    return [cx+w*wide*1.55,Math.max(.36+.05*Math.sin(j*2.1),y),.16+.10*Math.sin(j*1.55+s*2.4)*(.5+.6*s)+.36*s*s];};
  // (straight on its rail first: the hooks go one after the other from the left, then it swings to where it stays)
  const hang=(i,j)=>[2.94+1.61*j/W,6.44-5.85*i/R,.15+.045*Math.cos(j/W*Math.PI*14)];
  for(let i=0;i<R;i++)for(let j=0;j<W;j++)for(const [a,b] of [[i,j],[i,j+1],[i+1,j+1],[i,j],[i+1,j+1],[i+1,j]]){
    drape.pos.push(...P(a,b));drape.from.push(...hang(a,b));drape.look.push(.42+.58*(.5+.5*Math.cos(b*1.55+a/R*2.4)),.42+.58*(.5+.5*Math.cos(b/W*Math.PI*14)),b/W,a/R);}
  // --- torn-off seat backs and cushions, thrown to the front ---
  for(const [x,z,yaw,tip,lean,back,at] of [[5.6,1.9,.5,1.35,.1,1,A],[7.2,2.35,-.7,.12,.2,0,A],[8.6,1.55,1.2,1.25,-.2,1,B],[10.4,2.2,.2,-.15,.12,0,B],[11.7,1.35,-.4,1.45,.15,1,B],[13.3,2.3,.9,.2,-.25,0,C],[14.2,1.6,-.9,1.3,.2,1,C],[4.6,1.25,.3,.1,.1,0,C]]){
    const red=[.20,.009,.014].map(k=>k*span(.85,1.15));
    if(back){box([x,.42,z],[.22,.27,.05],red,.9,{yaw,tip,lean,at:at+.2,base:98});box([x+.015,.39,z+.025],[.225,.275,.025],[.03,.028,.03],.8,{yaw,tip,lean,at:at+.2,base:98});}
    else{box([x,.41,z],[.21,.055,.20],red,.9,{yaw,tip,lean,at:at+.2,base:98});box([x,.365,z],[.195,.015,.185],[.03,.028,.03],.8,{yaw,tip,lean,at:at+.2,base:98});}
  }
  for(let i=0;i<40;i++){const a=rnd()*6.283,r=Math.sqrt(rnd());box([3.25+Math.cos(a)*r*.85,.40+.20*(1-r),.72+Math.sin(a)*r*.32],[span(.10,.24),span(.03,.09),span(.05,.12)],VELVET.map(k=>k*span(.5,1.5)),.8,{yaw:rnd()*6,tip:span(-.4,.4),lean:span(-.4,.4),at:B+.7,base:99});}
  // --- the emergency exit stands open: red light and a passage behind it ---
  const E=20.6;
  hole([[1.25,.35],[2.06,.35],[2.06,2.02],[1.25,2.02]],wall,[-1,0,0],.10,[.20,.02,.03],E,0);
  const red=1.6;   // (over 1: lit by itself)
  quad([-1.5,.34,1.1],[-1.5,.34,2.3],[-1.5,2.3,2.3],[-1.5,2.3,1.1],[.55,.045,.035],red);quad([-1.5,.34,1.1],[.03,.34,1.1],[.03,2.3,1.1],[-1.5,2.3,1.1],[.34,.026,.022],red);quad([-1.5,.342,1.1],[.03,.342,1.1],[.03,.342,2.3],[-1.5,.342,2.3],[.22,.018,.016],red);
  // --- a fallen speaker ---
  box([2.35,.58,1.0],[.24,.30,.20],[.035,.035,.04],.7,{yaw:.5,lean:1.35,at:C+.2,base:99});
}

// Lit by what is left in the room: red lamps and the picture on the screen.
const light=`${hallShader}${noise}uniform float quakeTube;
 // On a flight the camera goes through the fallen hallway: a way through the rubble stays open along its path (z 13 to 21, straight).
 void tube(vec3 p){if(quakeTube>.5&&p.z>14.2&&length((p.xy-vec2(1.45,1.15))*vec2(.95,1.12))<.50+.16*qn(p*4.3))discard;}
 vec3 eventLight(vec3 p,vec3 n,vec3 dye){tube(p);return dye*vec3(.62,.36,.20)*(.3+.7*max(0.,n.y))*quakePower.y*.5+hallAmbient(p,n,dye);}
 // broken things are rough: the surface tips a little from spot to spot
 vec3 rough(vec3 p,vec3 n,float k){const float e=.035;float a=qn(p*13.);return normalize(n-k*vec3(qn((p+vec3(e,0.,0.))*13.)-a,qn((p+vec3(0.,e,0.))*13.)-a,qn((p+vec3(0.,0.,e))*13.)-a)/e*.09);}`;

const soft=(uniforms,data,fragment,name,order,blending=T.NormalBlending)=>{
  const g=new T.InstancedBufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute([-1,-1,0,1,-1,0,1,1,0,-1,1,0],3));g.setIndex([0,1,2,0,2,3]);
  for(const k of ['a','b','c'])g.setAttribute(k,new T.InstancedBufferAttribute(new Float32Array(data[k]),4));g.instanceCount=data.a.length/4;
  const m=new T.Mesh(g,new T.ShaderMaterial({uniforms,transparent:true,depthWrite:false,...veil,side:T.DoubleSide,
    vertexShader:`attribute vec4 a,b,c;uniform float quakeTime;varying vec2 st;varying float age,kind,mine,clear_;varying vec3 site;${nearby}
      void main(){float s=quakeTime-a.w;age=fract(s/b.w);kind=c.z;mine=fract(sin(a.x*12.9+a.z*78.2+floor(s/b.w)*3.7)*43758.5453);bool off=s<0.||quakeTime-age*b.w>c.w;
        vec3 p=a.xyz;float k=age*b.w;p+=kind==1.?vec3(b.x*k,-min(p.y-.4,b.y*k*k),b.z*k):b.xyz*k;
        float size=mix(c.x,c.y,sqrt(age)),w=mine*6.28+age;vec2 q=kind==1.?position.xy*vec2(.34,1.7):mat2(cos(w),-sin(w),sin(w),cos(w))*position.xy;st=position.xy;
        vec4 at=modelViewMatrix*vec4(p,1.);clear_=nearby(at,1.1+size,2.6+size*1.6);at.xy+=q*size;site=p;gl_Position=off||clear_<=0.?vec4(2.,2.,2.,1.):projectionMatrix*at;}`,
    fragmentShader:`uniform float quakeRed;uniform vec4 quakePower;varying vec2 st;varying float age,kind,mine,clear_;varying vec3 site;${noise}
      void main(){float kd=floor(kind+.5);${fragment}}`}));
  m.name='Cataclysm '+name;m.frustumCulled=false;m.renderOrder=order;return m;
};

const HALLWAY_PANELS=[[.95,.02,19.9,.34],[1.95,.02,20.3,.26],[1.3,.02,21.1,.38],[2.1,.02,21.6,.24],[.8,.02,21.9,.22],[1.6,.02,22.6,.30],[1.0,.02,23.3,.24]].map((p,i)=>[...p,1000.3+i*.13]);
export async function hallRuins({root,lobbyRoot,idle}){
  const u=hallQuake,group=new T.Group();group.name='Cataclysm hall';
  build();await idle();more(K);await idle();
  const {kit,mask,crack,bits}=K.built;
  // the duct has a mesh of its own, and so has the speaker: both hang and swing
  K.start();const hook=duct(K),pipe=K.built.kit;
  K.start();const wire=[16.75,6.62,.42];box([16.75,4.35,.42],[.26,.40,.22],[.040,.040,.046],.9,{lean:.22,yaw:.3});box([16.80,4.50,.655],[.15,.15,.012],[.012,.012,.014],.8,{lean:.22,yaw:.3});box([16.74,4.16,.66],[.10,.10,.012],[.012,.012,.014],.8,{lean:.22,yaw:.3});beam([16.75,6.62,.42],[16.70,4.74,.42],.014,[.03,.03,.034],.7);beam([16.86,6.62,.40],[16.80,5.6,.44],.010,[.03,.03,.034],.7);const box_=K.built.kit;
  K.start();outside(K);const far=K.built.kit;
  await idle();
  hallQuake.quakeVol.value=await volume([{kit},{kit:pipe,when:A}],idle);
  const geo=attrs=>{const g=new T.BufferGeometry();for(const [k,[a,n]] of Object.entries(attrs))g.setAttribute(k,new T.Float32BufferAttribute(a,n));return g;};
  // Repair, in the dark: what stands out against the bright picture (tree, garland, cracks) goes back by itself, it doesn't vanish
  const mend={value:0};
  const built=new T.Mesh(geo({position:[kit.pos,3],normal:[kit.nor,3],tint:[kit.col,3],more:[kit.more,3]}),new T.ShaderMaterial({uniforms:u,side:T.DoubleSide,
    vertexShader:`attribute vec3 tint,more;uniform float quakeTime,mend;varying vec3 site,facing,dye;varying float sky,top;${since}
      void main(){vec3 p=position;float s=since(more.y);top=99.;if(more.y>0.){if(more.z<90.)p.y=mix(more.z,p.y,smoothstep(0.,.45,s));else if(more.z<98.5){float k=clamp(s/.62,0.,1.);p.z+=(1.-k)*(3.05-p.z)*.85;p.y+=(1.-k)*.42+.95*k*(1.-k);}   // (off the seats of the front row, in an arc)
        else if(more.z<99.5){   // it breaks out of the ceiling and falls all the way (it used to turn up halfway down): cut off above the ceiling until it is through
          float high=more.y>=1000.?2.75:6.5,time=more.y>=1000.?.55:.82;s+=time-.30;float k=clamp(s/time,0.,1.);p.y+=high*(1.-k*k);top=k<1.?(more.y>=1000.?2.58:6.62):99.;}}
        if(mend>0.&&position.x>4.2&&position.x<7.8&&position.z<.5&&position.y>4.2)p.y=mix(p.y,6.62,mend);
        site=p;facing=normal;dye=tint;sky=more.x;gl_Position=more.y>0.&&s<=0.?vec4(2.,2.,2.,1.):projectionMatrix*modelViewMatrix*vec4(p,1.);}`,
    fragmentShader:`${light}uniform float below;varying vec3 site,facing,dye;varying float sky,top;
      void main(){if(site.y>top)discard;tube(site);if(below>0.&&site.z<14.2&&(site.x<3.1&&site.z>4.6&&site.y>.62&&site.y<3.||site.y<.45&&site.z>3.1&&site.z<4.4||site.y<.62&&site.x>3.9&&site.z>3.4))discard;   // (from down in the tunnel the crack would show through the steps)
        vec3 n=normalize(facing);float g=qn(site*vec3(23.,27.,23.)),big=qn(site*5.1);vec3 c=dye*(.66+.62*g)*(.8+.35*big);
        if(sky<=1.&&site.y<6.){quakeDusty=1.6;powdered(site,n,c);}
        vec3 rgb;
        if(sky>2.){   // outside: a moonlit roof under its snow, darker the further away
          float drift=.55*qn(site*vec3(1.3,1.,1.3))+.30*qn(site*vec3(3.7,1.,3.7))+.15*g;rgb=c*vec3(.62,.80,1.20)*(.22+.55*max(0.,n.y))*(.55+.75*drift)*exp(-max(0.,-site.x-1.)*.10);
        }else if(quakeTube>.5&&site.z>14.2&&dot(facing,cameraPosition-site-vec3(3.35,0.,-21.747))<0.){   // where the way through cuts a slab one looks into it: closed with raw wood and plaster
          vec3 q=normalize(cameraPosition-site-vec3(3.35,0.,-21.747));rgb=eventLight(site,normalize(q+vec3(0.,.4,0.)),mix(vec3(.10,.065,.040),vec3(.20,.17,.14),step(.55,qn(vec3(site.x*4.,site.y*40.,site.z*4.))))*(.7+.5*g));
        }else rgb=sky>1.?c*(.10+.62*quakeRed)*(.7+.3*n.y):eventLight(site,rough(site,n,.75),c)*mix(.45,1.15,min(1.,sky));
        gl_FragColor=vec4(rgb,1.);}`}));
  built.name='Cataclysm hall damage';
  // the view outside: only where the side wall is open (the masks' stencil bit)
  const beyond=new T.Mesh(geo({position:[far.pos,3],normal:[far.nor,3],tint:[far.col,3],more:[far.more,3]}),built.material.clone());
  Object.assign(beyond.material,{stencilWrite:true,stencilRef:2,stencilFuncMask:2,stencilWriteMask:0,stencilFunc:T.EqualStencilFunc});beyond.name='Cataclysm view outside';beyond.frustumCulled=false;beyond.renderOrder=1;
  const below={value:0},pieces=chunkMesh(bits,{...u,below},light,'since(go.x)',since);
  pieces.material.fragmentShader=pieces.material.fragmentShader.replace('void main(){float g=','uniform float below;void main(){if(below>0.&&site.z<14.2)discard;float g=');
  Object.assign(built.material.uniforms,{below,mend});beyond.material.uniforms={...u,below:{value:0},mend};
  const cloth=new T.Mesh(geo({position:[drape.pos,3],from:[drape.from,3],look:[drape.look,4]}),new T.ShaderMaterial({uniforms:u,side:T.DoubleSide,
    vertexShader:`attribute vec3 from;attribute vec4 look;uniform float quakeTime;varying vec3 site;varying float fold;
      void main(){float s=quakeTime-41.35-.62*look.z,k=clamp(s/.85,0.,1.);k=k*k*(3.-2.*k);
        float swing=s>0.?exp(-s*1.1)*sin(s*5.2)*.34*look.w*look.w:0.,ripple=s>0.?exp(-s*1.6)*sin(s*9.+look.z*7.+look.w*5.)*.07*look.w:0.;
        vec3 p=mix(from,position,k)+vec3(swing,-.25*sin(k*3.1416)*look.w,ripple+.18*sin(k*3.1416)*look.w);p.y=max(p.y,.36);site=p;fold=mix(look.y,look.x,k);
        gl_Position=quakeTime<41.35?vec4(2.,2.,2.,1.):projectionMatrix*modelViewMatrix*vec4(p,1.);}`,
    fragmentShader:`${light}varying vec3 site;varying float fold;void main(){vec3 n=normalize(cross(dFdx(site),dFdy(site)));if(n.z+n.x+n.y<0.)n=-n;gl_FragColor=vec4(eventLight(site,normalize(n+vec3(.3,.2,.9)),vec3(${VELVET.map(v=>(v*.62).toFixed(4)).join()})*fold),1.);}`}));
  cloth.name='Cataclysm torn curtain';cloth.frustumCulled=false;pieces.frustumCulled=false;
  const maskMesh=new T.Mesh(geo({position:[mask.pos,3],at:[mask.at,1]}),new T.ShaderMaterial({uniforms:u,colorWrite:false,depthWrite:false,depthTest:false,side:T.DoubleSide,stencilWrite:true,stencilRef:2,stencilWriteMask:2,stencilFuncMask:255,stencilFunc:T.AlwaysStencilFunc,stencilZPass:T.ReplaceStencilOp,
    vertexShader:`attribute float at;uniform float quakeTime;${since}void main(){gl_Position=since(at)<0.?vec4(2.,2.,2.,1.):projectionMatrix*modelViewMatrix*vec4(position,1.);}`,fragmentShader:'void main(){gl_FragColor=vec4(0.);}'}));
  maskMesh.name='Cataclysm hall masks';maskMesh.renderOrder=-999;
  // A mask knows no depth: from the room's own camera nothing stands before the walls, on a flight the ceiling and the steps do, and
  // were cut open too. So there: the masks leave their depth (1), whatever of the room lies in front closes them again (2),
  // and the depth is wiped (3) before the room is drawn.
  const wipe=new T.Mesh(maskMesh.geometry,maskMesh.material.clone());wipe.material.uniforms=maskMesh.material.uniforms;Object.assign(wipe.material,{stencilWrite:false,depthTest:true,depthWrite:true,depthFunc:T.AlwaysDepth});
  wipe.material.vertexShader=wipe.material.vertexShader.replace(/\}$/,'gl_Position.z=gl_Position.w;}');wipe.name='Cataclysm mask wipe';wipe.frustumCulled=false;wipe.renderOrder=-997;
  const closer=new T.ShaderMaterial({colorWrite:false,depthWrite:false,depthTest:true,side:T.DoubleSide,stencilWrite:true,stencilRef:0,stencilWriteMask:2,stencilFuncMask:255,stencilFunc:T.AlwaysStencilFunc,stencilZPass:T.ReplaceStencilOp,
    vertexShader:'void main(){vec4 p=modelViewMatrix*vec4(position,1.);p.xyz*=1.+.35/max(.35,length(p.xyz));gl_Position=projectionMatrix*p;}',fragmentShader:'void main(){gl_FragColor=vec4(0.);}'});   // (what lies within a hand of the wall belongs to it)
  const guards=new T.Group(),watch=[];guards.name='Cataclysm guards';guards.visible=wipe.visible=false;
  const doorway=new T.Box3(new T.Vector3(2,0,-1),new T.Vector3(8,3,2.5)),bounds=new T.Box3();   // (of the lobby: what stands round the doors)
  for(const from of [root,lobbyRoot])from.traverse(o=>{if(!o.isMesh||o.isInstancedMesh||o.isSkinnedMesh||[o.material].flat().some(m=>m.transparent)||!o.geometry.attributes.position||/^(Cataclysm|Screen$|Prop108|Walk_)/.test(o.name))return;
    if(from===lobbyRoot){if(!o.geometry.boundingBox)o.geometry.computeBoundingBox();if(!bounds.copy(o.geometry.boundingBox).applyMatrix4(o.matrixWorld).intersectsBox(doorway))return;}
    const g=new T.Mesh(o.geometry,closer);g.name='Cataclysm guard';g.frustumCulled=false;g.renderOrder=-998;g.matrixAutoUpdate=g.matrixWorldAutoUpdate=false;guards.add(g);watch.push([g,o,from]);});
  group.add(guards,wipe);
  function guard(on,lobby){
    guards.visible=wipe.visible=on&&maskMesh.visible;Object.assign(maskMesh.material,{depthTest:on,depthWrite:on,depthFunc:T.LessEqualDepth});
    if(guards.visible)for(const [g,o,from] of watch){let v=from===root||lobby;for(let n=o;v&&n&&n!==from;n=n.parent)v=n.visible;g.visible=v;if(v){g.geometry=o.geometry;g.matrixWorld.copy(o.matrixWorld);}}
  }
  const lineMat=write=>new T.ShaderMaterial({uniforms:{...u,mend},transparent:true,...veil,depthWrite:write,side:T.DoubleSide,polygonOffset:true,polygonOffsetFactor:-3,polygonOffsetUnits:-12,
    vertexShader:`attribute vec2 side;uniform float quakeTime;varying float across;${since}void main(){across=side.x;gl_Position=since(side.y)<0.?vec4(2.,2.,2.,1.):projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
    fragmentShader:`uniform float quakeRed,mend;varying float across;void main(){float a=abs(across);${write?'if(a>.8-mend)discard;gl_FragColor=vec4(mix(vec3(.002),vec3(.16,.17,.19),smoothstep(.35,.75,a)),1.);':'gl_FragColor=vec4(mix(vec3(.001),vec3(.045,.03,.026)+vec3(.05,.002,.002)*quakeRed,smoothstep(.4,.8,a)),1.-smoothstep(.62,1.,a));'}}`});
  const lines=new T.Mesh(geo({position:[crack.pos,3],side:[crack.side,2]}),lineMat(false));lines.name='Cataclysm hall cracks';lines.renderOrder=3;
  // the picture itself: cracks from two corners. They write depth, so the film's opening leaves them out.
  K.start();
  const pic=(x,y)=>[x,y,.075];split(pic,[0,0,1],[13.86,1.27],2.35,2.9,.042,41.5,0,[4.95,13.88,1.24,6.28]);split(pic,[0,0,1],[13.86,1.27],1.75,1.7,.032,41.6,0,[4.95,13.88,1.24,6.28]);split(pic,[0,0,1],[4.97,6.23],-.62,2.3,.036,18.8,0,[4.95,13.88,1.24,6.28]);split(pic,[0,0,1],[4.97,1.27],.95,1.5,.032,46.9,0,[4.95,13.88,1.24,6.28]);
  const torn=new T.Mesh(geo({position:[K.built.crack.pos,3],side:[K.built.crack.side,2]}),lineMat(true));torn.name='Cataclysm screen cracks';torn.renderOrder=4;
  // dust: streams from the ceiling with every jolt, the cloud when the wall goes, and a haze that stays
  const d={a:[],b:[],c:[]},put=(x,y,z,t,mx,my,mz,life,s0,s1,kind,end)=>{d.a.push(x,y,z,t);d.b.push(mx,my,mz,life);d.c.push(s0,s1,kind,end);};
  for(const t of [8.2,18.4,30.3,36.3,41.2,46.7,55.2,66.2])for(let i=0;i<30;i++)put(span(.8,16.5),6.7,span(.5,14),t+rnd()*2.4,0,span(1.1,1.9),0,span(1.5,2.1),.10,span(.24,.46),1,t+3.9);
  for(let i=0;i<70;i++)put(span(.2,1.8),span(1.2,4.6),span(5.8,9.8),36.45+rnd()*.9,span(.4,2.3),span(-.42,.16),span(-.6,.5),span(2.4,4.6),span(.3,.5),span(1.1,2.2),0,39.2);
  for(let i=0;i<46;i++)put(span(1,16.4),span(.5,1.5),span(.5,4.6),span(37,42),span(-.10,.16),.03,span(-.05,.05),span(6,11),span(.7,1.),span(1.5,2.4),2,1e9);
  const dust=soft(u,d,`float r=length(st),f=.6*qn(vec3(st*2.2+mine*31.,1.))+.4*qn(vec3(st*5.1+mine*7.,age*2.));float a=(1.-smoothstep(.1,1.,r+.5*(.5-f)))*smoothstep(0.,.18,age)*(1.-age);
      vec3 c=vec3(.085,.078,.080)+vec3(.30,.20,.12)*quakePower.y+vec3(.115,.008,.006)*quakeRed*exp(-site.x*.16);
      gl_FragColor=vec4(c,clear_*a*(kd==1.?.50:kd==0.?.46:.13));`,'hall dust',8);
  // what hangs: the shader turns it, so that the light falls on it where it is
  const hanging=(k,name)=>{const turn={value:new T.Matrix4()},m=new T.Mesh(geo({position:[k.pos,3],normal:[k.nor,3],tint:[k.col,3]}),new T.ShaderMaterial({uniforms:{...u,turn,stir:{value:0}},side:T.DoubleSide,
    vertexShader:'attribute vec3 tint;uniform mat4 turn;varying vec3 site,facing,dye;void main(){vec3 p=(turn*vec4(position,1.)).xyz;site=p;facing=mat3(turn)*normal;dye=tint;gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);}',
    fragmentShader:`${light}varying vec3 site,facing,dye;void main(){if(site.y>7.02)discard;vec3 n=normalize(facing);if(dot(n,vec3(.6124,.5,.6124))<0.)n=-n;float g=qn(site*17.);gl_FragColor=vec4(eventLight(site,rough(site,n,.3),dye*(.8+.4*g)),1.);}`}));m.name='Cataclysm '+name;m.frustumCulled=false;m.userData.turn=turn.value;return m;};
  const air=hanging(pipe,'air duct'),speaker=hanging(box_,'speaker'),spin=new T.Matrix4(),shift=new T.Matrix4(),eu=new T.Euler();
  const swing=(m,[x,y,z],rx,ry,rz,drop=0)=>m.userData.turn.makeTranslation(x,y-drop,z).multiply(spin.makeRotationFromEuler(eu.set(rx,ry,rz))).multiply(shift.makeTranslation(-x,-y,-z));
  // fire, steam from the pipe, snow that drifts in, sparks from the speaker's cable: small cards, each repeats its own life
  const F={a:[],b:[],c:[]},add=(at,life,size,kind)=>{F.a.push(...at,rnd()*life);F.b.push(life,rnd(),rnd(),rnd());F.c.push(size,kind);};
  for(const [x,y,z] of FIRES){for(let i=0;i<26;i++)add([x+span(-.34,.34),y+span(-.06,.06),z+span(-.26,.26)],span(.5,1.05),span(.07,.17),0);for(let i=0;i<12;i++)add([x+span(-.2,.2),y+.4,z+span(-.2,.2)],span(2.6,4.4),span(.30,.60),1);}
  for(let i=0;i<30;i++)add([.10,4.28,9.02],span(1.0,1.7),span(.16,.36),2);
  for(let i=0;i<120;i++)add([span(.1,.6),span(3.6,6.1),span(11.1,12.9)],span(3.8,7.),span(.012,.026),3);
  for(let i=0;i<14;i++)add([16.86,5.6,.44],.5,.018,4);
  for(let i=0;i<90;i++)add([span(.5,2.5),span(.1,2.2),span(15.,20.4)],span(2.6,5.),span(.35,.75),5);   // the hallway's dust, once
  const fg=new T.InstancedBufferGeometry();fg.setAttribute('position',new T.Float32BufferAttribute([-1,-1,0,1,-1,0,1,1,0,-1,1,0],3));fg.setIndex([0,1,2,0,2,3]);
  for(const [k,n] of [['a',4],['b',4],['c',2]])fg.setAttribute(k,new T.InstancedBufferAttribute(new Float32Array(F[k]),n));fg.instanceCount=F.a.length/4;
  const alive={value:0};   // the time these run on: they go on while the room itself may rest (userData.live, three-post.js)

  const wisps=new T.Mesh(fg,new T.ShaderMaterial({uniforms:{...u,alive,screen:{value:0}},transparent:true,depthWrite:false,side:T.DoubleSide,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneMinusSrcAlphaFactor,blendSrcAlpha:T.ZeroFactor,blendDstAlpha:T.OneFactor,
    vertexShader:`attribute vec4 a,b;attribute vec2 c;uniform float alive,quakeTube,quakeFire,quakeMoon,quakeTime,quakeHallway;varying vec2 st;varying float age,kind,die,clear_;varying vec3 site;${nearby}
      void main(){float x=alive+a.w,turn=floor(x/b.x);age=fract(x/b.x);kind=c.y;die=fract(sin(b.y*91.7+turn*12.9)*43758.5);st=position.xy;float k=age*b.x,size=c.x;vec3 p=a.xyz;bool off=false;
        if(kind==0.){off=quakeFire<.05;p.y+=k*(.55+.5*die);p.x+=.05*sin(k*7.+die*9.);size*=(1.15-.8*age)*mix(.5,1.,quakeFire);}
        else if(kind==5.){float s=quakeHallway-b.z*.8;off=s<0.||s>b.x;age=s/b.x;k=s;p+=vec3((b.y-.25)*1.3*(1.-exp(-k*1.6)),.16*k,(b.w-.5)*2.2*(1.-exp(-k*1.4)));size*=.6+1.3*sqrt(max(0.,age));}
        else if(kind==1.){off=quakeFire<.05;p+=vec3(.12*k,.62*k,.08*k)+.10*vec3(sin(k*1.7+die*6.),0.,cos(k*1.3+die*6.));size*=.5+1.5*age;}
        else if(kind==2.){off=quakeTime<38.;p+=vec3(1.5*k-.45*k*k,.34*k*k+(die-.5)*.35*k,(b.z-.5)*.7*k);size*=.4+2.*age;}
        else if(kind==3.){off=quakeMoon<.05;p+=vec3((.28+.35*b.z)*k,-(.42+.30*b.w)*k,-.16*k)+.09*vec3(sin(k*1.9+die*6.),0.,cos(k*1.5+die*6.));off=off||p.y<1.;}
        else{float slot=floor(alive/4.7);off=quakeTime<38.||fract(sin(slot*7.7)*937.)>.55||fract(alive/4.7)>.16;p+=vec3((b.y-.5)*1.7*k,(b.z*.9)*k-3.4*k*k,b.w*.9*k);}
        if(kind<1.5)off=off||a.z>14.9&&quakeHallway<2.||a.z<.5&&a.y>3.5&&quakeTime<47.4;   // (the hallway's and the one in the left wall start later)
        vec4 at=modelViewMatrix*vec4(p,1.);clear_=quakeTube>.5&&kind<1.5&&a.z<14.?nearby(at,11.,15.):nearby(at,.7+size,1.7+size);   // (a flight passes close by the fire on the left: it is only there while the camera is far off)
        vec2 q=position.xy*(kind==0.?vec2(.72,1.7):vec2(1.));if(kind==0.)q.y+=.8;at.xy+=q*size;site=p;
        gl_Position=off||clear_<=0.?vec4(2.,2.,2.,1.):projectionMatrix*at;}`,
    fragmentShader:`${light}${toScreen}varying vec2 st;varying float age,kind,die,clear_;varying vec3 site;void main(){float kd=floor(kind+.5);float r=length(st),a=0.;vec3 rgb=vec3(0.);
      if(kd==0.){float f=qn(vec3(st.x*2.3+die*30.,st.y*1.6-age*3.2+die*11.,3.)),body=1.-smoothstep(.12,.95,abs(st.x)*(1.1+.9*max(0.,st.y))+max(0.,st.y)*.55+.75*(.5-f));a=body*smoothstep(0.,.14,age)*(1.-age)*smoothstep(-1.,-.4,st.y);rgb=mix(vec3(.62,.045,.001),vec3(1.10,.34,.018),smoothstep(.30,.95,body*f*1.7))*a*.85;a*=.10;}
      else if(kd==1.){float f=.6*qn(vec3(st*2.1+die*31.,1.))+.4*qn(vec3(st*4.9,age*2.));a=(1.-smoothstep(.05,1.,r+.6*(.5-f)))*smoothstep(0.,.2,age)*(1.-age)*.34;rgb=(vec3(.030,.026,.026)+vec3(.10,.030,.006)*(1.-age)+vec3(.05,.004,.003)*quakeRed)*a;}
      else if(kd==2.){float f=.6*qn(vec3(st*2.1+die*31.,1.))+.4*qn(vec3(st*4.9,age*3.));a=(1.-smoothstep(.0,1.,r+.6*(.5-f)))*smoothstep(0.,.08,age)*(1.-age)*(1.-age)*.55;rgb=(vec3(.17,.15,.155)+vec3(.20,.035,.028)*quakeRed+vec3(.25,.20,.15)*quakePower.y)*a;}
      else if(kd==5.){float f=.6*qn(vec3(st*2.1+die*31.,1.))+.4*qn(vec3(st*4.9,age*2.));a=(1.-smoothstep(.05,1.,r+.6*(.5-f)))*smoothstep(0.,.07,age)*(1.-age)*.75;rgb=eventLight(site,normalize(vec3(.5,.7,.5)),vec3(.50,.44,.38))*(.8+.5*f)*a;}
      else if(kd==3.){a=(1.-smoothstep(.3,1.,r))*smoothstep(0.,.08,age)*(1.-smoothstep(.8,1.,age));rgb=(vec3(.10,.12,.17)+vec3(1.1,1.4,2.0)*hallMoon(site))*a;}
      else{a=1.-smoothstep(.1,1.,r);rgb=mix(vec3(5.,6.,8.),vec3(6.,2.4,.4),age)*a*(1.-age);a=0.;}
      if(rgb.r+a<.003)discard;// (smoke, steam and snow lie over the picture: their own color goes through the curve, then it is thinned out)
      gl_FragColor=vec4((a>.004&&kd>.5?onScreen(rgb/a)*a:onScreen(rgb))*clear_,a*clear_);}`}));
  wisps.userData.live=true;
  wisps.name='Cataclysm hall wisps';wisps.renderOrder=8;wisps.frustumCulled=false;
  // the moonbeam: what the dust shows of it
  const shaft=new T.Mesh(new T.BufferGeometry(),new T.ShaderMaterial({uniforms:{...u,alive,screen:{value:0}},transparent:true,depthWrite:false,side:T.DoubleSide,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneFactor,blendSrcAlpha:T.ZeroFactor,blendDstAlpha:T.OneFactor,
    vertexShader:'varying vec3 site;varying float far;attribute float k;void main(){site=position;far=k;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader:`${light}${toScreen}uniform float alive;varying vec3 site;varying float far;void main(){float m=hallMoon(site);if(m<.01)discard;float d=.45+.9*qn(site*vec3(1.9,1.9,1.9)+vec3(alive*.07,-alive*.05,alive*.03));gl_FragColor=vec4(onScreen(vec3(.050,.070,.112)*m*d*(1.-far)*(1.-far)*smoothstep(0.,.06,far))*(screen>0.?vec3(.16,.27,.36):vec3(1.)),0.);}`}));
  shaft.userData.live=true;
  {const P=[],k=[],M=[.640,-.670,-.376];for(let i=0;i<9;i++){const z=10.95+i*.265,a=[.02,3.0,z],b=[.02,6.5,z],L=5.6,c=b.map((v,j)=>v+M[j]*L),d=a.map((v,j)=>v+M[j]*L);for(const [p,q] of [[a,0],[b,0],[c,1],[a,0],[c,1],[d,1]]){P.push(...p);k.push(q);}}
   shaft.geometry.setAttribute('position',new T.Float32BufferAttribute(P,3));shaft.geometry.setAttribute('k',new T.Float32BufferAttribute(k,1));}
  shaft.name='Cataclysm moonbeam';shaft.renderOrder=7;shaft.frustumCulled=false;
  const crumbling=falls({uniforms:{...u,quakeAfter:hallAfter},light,hall:true,top:6.7,ground:(x,z)=>z<5.6?.336:x>4&&x<12.7||x<2.8||x>13.6?.62+.1089*Math.max(0,Math.floor((z-5.9)/.7))+.38:.98+.1089*Math.max(0,Math.floor((z-5.9)/.7))});
  // phone and flash lights: cones that the dust makes visible. The page says where (three-aud-life.js).
  const MAX=44,bg=new T.InstancedBufferGeometry();bg.setAttribute('position',new T.Float32BufferAttribute([0,-1,0,1,-1,0,1,1,0,0,1,0],3));bg.setIndex([0,1,2,0,2,3]);
  const from=new T.InstancedBufferAttribute(new Float32Array(MAX*4),4),to=new T.InstancedBufferAttribute(new Float32Array(MAX*4),4);from.setUsage(T.DynamicDrawUsage);to.setUsage(T.DynamicDrawUsage);
  bg.setAttribute('from',from);bg.setAttribute('to',to);bg.instanceCount=0;
  const moved={value:0};   // (tells the resting picture, three-post.js, that a light has moved)
  const beams=new T.Mesh(bg,new T.ShaderMaterial({uniforms:{...u,moved},transparent:true,depthWrite:false,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneFactor,blendSrcAlpha:T.ZeroFactor,blendDstAlpha:T.OneFactor,side:T.DoubleSide,
    vertexShader:`attribute vec4 from,to;varying vec2 st;varying float power;varying vec3 site;${nearby}void main(){st=position.xy;power=from.w;vec3 a=from.xyz,b=to.xyz;power*=nearby(modelViewMatrix*vec4(mix(a,b,.5),1.),.8,2.);vec4 A=modelViewMatrix*vec4(a,1.),B=modelViewMatrix*vec4(b,1.);
      vec2 d=B.xy-A.xy,n=normalize(vec2(-d.y,d.x)+1e-5);vec4 p=mix(A,B,position.x);p.xy+=n*position.y*mix(.035,to.w,position.x);site=mix(a,b,position.x);gl_Position=projectionMatrix*p;}`,
    fragmentShader:`uniform float quakeTime;varying vec2 st;varying float power;varying vec3 site;${noise}void main(){float across=exp(-3.2*st.y*st.y)*(1.-smoothstep(.72,1.,abs(st.y))),along=pow(clamp(1.-st.x,0.,1.),1.35);
      float dusty=.55+.75*qn(site*vec3(2.7,2.7,2.7)+vec3(quakeTime*.10,-quakeTime*.05,0.));float core=exp(-st.x*st.x*420.);
      gl_FragColor=vec4((vec3(.46,.52,.60)*across*along*dusty*1.25+vec3(3.6,3.8,4.)*core*across)*power,0.);}`}));
  beams.name='Cataclysm phone beams';beams.renderOrder=9;
  for(const o of [built,maskMesh,lines,torn,dust,beams])o.frustumCulled=false;
  group.add(maskMesh,built,beyond,pieces,cloth,lines,torn,dust,beams,air,speaker,wisps,shaft,crumbling,panels('hall',{uniforms:u,light,since,extra:HALLWAY_PANELS}));

  // the hall's loose things
  const seat=x=>[x-.40,x+.40,.60,1.75,2.98,3.6],parts=/^Seats|Static\/mesh_0_[16]\//;
  // bows and the string's little sockets, everywhere on the side wall except round the lamps
  const strips=[[.15,.78],[1.62,5.2],[6.1,9.65],[10.55,13.25],[14.15,14.93]],bows={};
  strips.forEach(([z0,z1],i)=>{bows['bow'+i]={box:[.13,.95,2.4,6.5,z0,z1],only:z0>4?/Static\/mesh_0_[16]\//:/Static\/mesh_0_1\//};bows['dot'+i]={box:[.055,.95,1.7,6.68,z0,z1],only:/^HouseLights\/mesh_1_[23]\//};});
  for(const [i,[z0,z1]] of [[0,[.7,1.7]],[1,[5.1,6.2]],[2,[9.6,10.6]],[3,[13.2,14.2]]])bows['low'+i]={box:[.2,.95,2.4,6.5,z0-.1,z1+.1],only:/Static\/mesh_0_1\/|^HouseLights\/mesh_1_[23]\//};
  bows.last={box:[.13,.95,3.2,5.1,3.2,4.75],only:/Static\/mesh_0_6\//};
  const list={lights:{box:[15.9,17.6,.45,4.5,-.3,1.35],only:/^Glass/},trunk:{box:[16.40,17.62,.318,4.5,.065,1.35],only:/^(Static|HouseLights)\//}   /* what stands behind the tree goes with it */,wreath:{box:[16.2,17.75,3.24,4.6,.05,.47],only:/^(Static|HouseLights)\//}   /* hangs behind the tree and falls by itself; after the trunk: the later one takes a triangle */,...bows,endA:{box:[-.05,1.5,1.3,6.4,-.15,1.0],only:/pine|bulbs|ornament/},endB:{box:[.05,.8,1.3,6.4,14.8,15.7],only:/pine|bulbs|ornament/},garland:{box:[.06,.78,1.7,6.68,.15,14.93],only:/pine|ornament|bulbs/},
    ribbon:{box:[.09,.75,2.2,6.2,.2,14.8],only:/Static\/mesh_0_1\/aud-2-solid|Static\/mesh_0_6\/aud-3-solid|HouseLights/,skip:/sconce/},
    seatA:{box:seat(6.1),only:parts},seatB:{box:seat(9.3),only:parts},seatC:{box:seat(12.5),only:parts},seatD:{box:[15.68,17.4,.345,1.75,2.45,3.6],only:parts}};
  delete list.ribbon;   // (bows and wreath rings stay on the wall, bare)
  const {groups,rest}=await lift(root,idle,list),pivots={};
  const pivot=(name,x,y,z)=>{const g=new T.Group();g.name='Cataclysm '+name;g.position.set(x,y,z);groups[name].position.set(-x,-y,-z);g.add(groups[name]);group.add(g);pivots[name]=g;};
  pivot('garland',.1,5.,7.);for(const k of [...Object.keys(bows),'endA','endB'])pivots.garland.add(groups[k]),groups[k].position.set(-.1,-5.,-7.);pivot('seatA',6.1,.64,3.12);pivot('seatB',9.3,.64,3.12);pivot('seatC',12.5,.64,3.12);pivot('seatD',15.7,.34,2.9);
  const leaf=new T.Mesh(new T.BoxGeometry(.05,1.66,.80).translate(0,.83,-.40),new T.ShaderMaterial({uniforms:u,side:T.DoubleSide,vertexShader:'varying vec3 site,facing;uniform float quakeTime;void main(){vec4 a=vec4(position,1.);site=position;facing=normal;gl_Position=quakeTime<20.6?vec4(2.,2.,2.,1.):projectionMatrix*modelViewMatrix*a;}',
    fragmentShader:`${light}varying vec3 site,facing;void main(){float b=(site.y-.78)*16.,bar=exp(-b*b)*step(abs(site.z+.4),.31);gl_FragColor=vec4(vec3(.075,.004,.007)*(.45+.7*quakeRed)+bar*vec3(.035,.033,.035),1.);}`}));
  leaf.name='Cataclysm exit leaf';leaf.position.set(.08,.35,2.05);leaf.frustumCulled=false;group.add(leaf);
  const own=[],tree=root.getObjectByName('Tree'),curtain=root.getObjectByName('CurtainL'),glass=[];
  root.getObjectByName('Glass')?.traverse(o=>{if(o.isMesh)glass.push(o);});
  const crown=new T.Group();crown.name='Cataclysm crown';crown.position.set(16.8,.52,.55);
  groups.lights.position.set(-16.8,-.52,-.55);groups.trunk.position.copy(groups.lights.position);crown.add(groups.lights,groups.trunk);group.add(crown);pivot('wreath',16.95,3.8,.2);
  // seats torn off their feet, thrown about: copies of the four that are lifted out anyway
  const wrecks=[['seatA',[2.35,.72,4.15],[2.6,.5,.3],A+.7],['seatB',[1.75,1.02,4.75],[1.2,-.7,.5],A+.9],['seatC',[14.75,.66,4.55],[-1.5,.9,.1],A+1.],['seatA',[12.1,.60,1.35],[1.5,2.2,.2],B+.5],['seatB',[8.9,.62,4.05],[-1.55,-.5,.12],B+.6],['seatC',[3.05,.80,3.55],[.3,1.9,1.45],C+.3],['seatB',[16.75,.95,4.75],[2.3,.2,-.5],C+.4]].map(([name,at,turn,when])=>{
    const g=new T.Group(),inner=new T.Group();g.name='Cataclysm thrown seat';const c={seatA:6.1,seatB:9.3,seatC:12.5}[name];
    for(const o of groups[name].children){const m=new T.Mesh(o.geometry,o.material);m.name='Cataclysm piece';m.frustumCulled=false;m.matrixAutoUpdate=false;m.matrix.copy(o.matrix);inner.add(m);}
    inner.position.set(-c,-1.15,-3.2);g.add(inner);g.visible=false;group.add(g);return {g,at,turn,when};});
  let out=false,home=null;
  function apart(on){
    if(on===out)return;out=on;
    if(on){for(const r of rest){r.o.userData.fullGeometry??=r.full;if(!r.o.userData.trimmed)r.o.geometry=r.rest;}home=tree.parent;crown.scale.setScalar(1);crown.rotation.set(0,0,0);crown.position.set(16.8,.52,.55);crown.updateMatrixWorld(true);crown.attach(tree);}
    else{for(const r of rest)if(!r.o.userData.trimmed)r.o.geometry=r.full;crown.scale.setScalar(1);crown.rotation.set(0,0,0);crown.position.set(16.8,.52,.55);crown.updateMatrixWorld(true);home.attach(tree);curtain.visible=true;}
  }
  const live_=m=>Math.min(1,m.shake);
  root.add(group);group.updateMatrixWorld(true);
  const live=[];group.traverse(o=>{if(o.userData.live)live.push(o);});
  return {group,apart,live,mask:maskMesh,
    // row: the flight's, 0 = none
    flight(row){u.quakeTube.value=row?1:0;guard(row>1000&&row<1540,row<1150);},
    under(on){below.value=on?1:0;},swaps:rest.map(r=>[r.o,r.rest]),
    beams(list){const n=Math.min(MAX,list.length);for(let i=0;i<n;i++){const [x,y,z,tx,ty,tz,p,w]=list[i];from.setXYZW(i,x,y,z,p);to.setXYZW(i,tx,ty,tz,w);}from.needsUpdate=to.needsUpdate=true;bg.instanceCount=n;moved.value=(moved.value+1)%1e6;},
    step(m){
      const t=m.t,wreck=m.wreck;
      group.visible=wreck;apart(wreck&&t>.5);
      if(!wreck){   // whole again, still dark: nothing of the wreck's light may be left when the picture comes back
        bg.instanceCount=0;hallQuake.quakeSolid.value.set(0,0,0,0);hallQuake.quakeFire.value=hallQuake.quakeMoon.value=0;hallQuake.quakeHallway.value=-1;return;
      }
      const round=(at)=>T.MathUtils.smoothstep(t,at+.5,at+1.3);
      hallQuake.quakeSolid.value.set(round(A),round(B),round(C),m.hall>=0?T.MathUtils.smoothstep(m.hall,.4,1.1):0);
      hallQuake.quakeHallway.value=m.hall>=0?Math.min(m.hall,30):-1;
      hallQuake.quakeMoon.value=T.MathUtils.smoothstep(t,B+.3,B+1.1);hallQuake.quakeFire.value=T.MathUtils.smoothstep(t,A+1.6,A+5);
      alive.value=t%3600;
      // the duct lets go of its last bracket, the speaker of its shelf; both swing on with every shock
      const gone=topple(t,A+.5,.8),loose=settle(t,A+1.0,.9,3.4),push=(Math.max(0,m.sway-(t>150?.125:0))*.05+live_(m)*.06);
      if(t<150||push>.0008)air.material.uniforms.stir.value=speaker.material.uniforms.stir.value=t;   // (a matrix isn't seen by the resting picture)
      air.visible=t>A+.25;swing(air,hook,.10*(1-gone)+push*.5*Math.sin(t*2.2),0,-.30*(1-gone)+push*.6*Math.sin(t*1.8),-2.75*(1-gone));
      speaker.visible=t>A+.6;swing(speaker,wire,-.10*(1-loose)+push*Math.sin(t*2.4+1),push*1.4*Math.sin(t*1.1),.16*(1-loose)+push*1.6*Math.sin(t*2.05),-3.2*(1-Math.min(1,(t-A-.6)/.62)**2));
      shaft.visible=beyond.visible=t>B;wisps.visible=t>36;
      for(const s of wrecks){const k=T.MathUtils.clamp((t-s.when)/.62,0,1);s.g.visible=t>s.when;s.g.position.set(s.at[0],s.at[1]+(1-k*k)*2.2,s.at[2]+(1-k)*-.8);s.g.rotation.set(s.turn[0]*(.35+.65*k),s.turn[1],s.turn[2]*k);}
      for(const r of rest)if(out&&r.o.geometry===r.full)r.o.geometry=r.rest;   // (a flight puts the full ones back: three-flight.js stubTrim)
      const live=Math.min(1,m.shake),tremble=(k,a)=>a*live*Math.sin(t*k);
      maskMesh.visible=built.visible=t>20;pieces.visible=t>36;cloth.visible=t>41.3;
      curtain.visible=t<41.35;
      const g=topple(t,36.6,.9);pivots.garland.position.y=5.-5.2*g+tremble(11,.03);pivots.garland.rotation.x=.06*g+tremble(9,.012);
      const sway=m.sway*(.3+1.2*live)*(1-g);pivots.garland.rotation.z=.010*sway*Math.sin(t*2.9);pivots.garland.position.y+=.035*sway*Math.sin(t*3.7);pivots.garland.position.z=7+.10*sway*Math.sin(t*2.3);   // it swings along the wall long before it falls
      if(t>36.6+.9*1.46)pivots.garland.visible=false;else pivots.garland.visible=true;
      const back=m.repair<0?0:ease(m.repair,.35,1.4);mend.value=back;
      const f=topple(t,46.9,1.5)*(1-back);crown.rotation.set(.02*f+.022*sway*Math.sin(t*3.1),0,.67*f+(tremble(8,.02)+.045*m.sway*(.3+live)*Math.sin(t*2.6))*(1-f));crown.position.set(16.8-.72*f,.52+.20*f,.55+.16*f);crown.scale.setScalar(1+.26*f);   // (it comes toward us)
      {const k=topple(t,47.25,.85)*(1-back),q=pivots.wreath;q.position.set(16.95-.10*k,3.8-2.62*k,.2+.62*k);q.rotation.set(-1.18*k,.12*k,.35*k+(tremble(9,.03)+.05*m.sway*(.3+live)*Math.sin(t*2.8))*(1-k));}   // (down behind the tree, where it lies)
      // seat backs: one hangs backwards, one lies on its seat, one has come off altogether; the pair on the right is off its feet
      const part=(name,at,x,z,dy=0,dz=0)=>{const k=topple(t,at,.55),q=pivots[name],h=q.userData.home??=q.position.clone();q.rotation.set(x*k+tremble(17,.03)*(1-k),0,z*k);q.position.set(h.x,h.y+dy*k,h.z+dz*k);};
      part('seatA',36.9,1.75,.12);part('seatB',41.6,-1.05,-.10,.03);part('seatC',47.1,1.52,-.35,-.26,.42);part('seatD',41.9,.05,.17);
      leaf.rotation.y=-1.9*ease(t,20.6,21.2)+.05*Math.sin(t*2.1)*Math.min(1,m.shake*2);
      dust.visible=t<150;
    }};
}
