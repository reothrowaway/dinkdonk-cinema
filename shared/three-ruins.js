// What breaks around the rift (queue 140): torn-open houses, caved roofs, cracks in the walls, rubble, falling snow, and the
// cinema's own loose things (roof sign, billboards, nutcrackers, tree, bus stop). The baked rooms stay as they are: holes are
// stencil masks lying on their surfaces (bit 2), and what falls is lifted out of the merged model as extra pieces.
import * as T from 'three';
import {quakeShader,quakeUniforms,LAMPS,veil,nearby} from './three-cataclysm.js';
import {eventLight} from './three-rift.js';
import {falls} from './three-falls.js';
import {panels} from './three-dust.js';

let seed=77;
const rnd=()=>{seed=(seed*1664525+1013904223)>>>0;return seed/4294967296;};
const span=(a,b)=>a+(b-a)*rnd();
const shared=u=>Object.fromEntries(Object.keys(quakeUniforms()).map(k=>[k,u[k]]));

// ---------- a little building kit: everything ends in one mesh ----------
let bits={pos:[],nor:[],col:[],mid:[],go:[]};   // pieces that break out of a hole: middle + ground, when + speed
let kit={pos:[],nor:[],col:[],more:[]};   // more: how open to the sky (0-1), when it appears, from which height it grows
let stage=0;   // what has no time of its own (rooms, rafters) shows when its hole opens: some of it reaches through the wall
function tri(a,b,c,color,sky,at=0,base=0){
  if(!at&&stage){at=stage;base=100;}
  const ux=b[0]-a[0],uy=b[1]-a[1],uz=b[2]-a[2],vx=c[0]-a[0],vy=c[1]-a[1],vz=c[2]-a[2];
  let n=[uy*vz-uz*vy,uz*vx-ux*vz,ux*vy-uy*vx];const l=Math.hypot(...n)||1;n=n.map(x=>x/l);
  // seen from the fixed camera: every face looks at it
  if(n[0]*.6124+n[1]*.5+n[2]*.6124<0){n=n.map(x=>-x);}
  for(const p of [a,b,c]){kit.pos.push(...p);kit.nor.push(...n);kit.col.push(...color);kit.more.push(typeof sky==='function'?sky(p):sky,at,base);}
}
const quad=(a,b,c,d,...r)=>{tri(a,b,c,...r);tri(a,c,d,...r);};
// a box: middle, half sizes, turned about y, then tipped about its own x and z
function box([x,y,z],[a,b,c],color,sky=.5,{yaw=0,tip=0,lean=0,at=0,base=0}={}){
  const m=new T.Matrix4().makeRotationFromEuler(new T.Euler(tip,yaw,lean,'YXZ')).setPosition(x,y,z),v=(i,j,k)=>new T.Vector3(i*a,j*b,k*c).applyMatrix4(m).toArray();
  const P=[[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]].map(p=>v(...p));
  for(const f of [[0,1,2,3],[4,5,6,7],[0,4,7,3],[1,5,6,2],[3,2,6,7],[0,1,5,4]])quad(P[f[0]],P[f[1]],P[f[2]],P[f[3]],color.map(k=>k*span(.86,1.14)),sky,at,base);
}
const beam=(a,b,r,color,sky,o={})=>{
  const A=new T.Vector3(...a),B=new T.Vector3(...b),d=B.clone().sub(A),len=d.length(),q=new T.Quaternion().setFromUnitVectors(new T.Vector3(1,0,0),d.normalize()),mid=A.add(B).multiplyScalar(.5);
  const m=new T.Matrix4().compose(mid,q,new T.Vector3(1,1,1)),v=(i,j,k)=>new T.Vector3(i*len/2,j*r,k*r*.8).applyMatrix4(m).toArray();
  const P=[[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]].map(p=>v(...p));
  for(const f of [[0,1,2,3],[4,5,6,7],[0,4,7,3],[1,5,6,2],[3,2,6,7],[0,1,5,4]])quad(P[f[0]],P[f[1]],P[f[2]],P[f[3]],color,sky,o.at||0,o.base||0);
};
const BRICK=[.26,.105,.062],WOOD=[.235,.145,.080],PLASTER=[.42,.375,.31],STONE=[.215,.205,.205],PAPER=[.30,.235,.17],DARK=[.05,.042,.042],PALE=[.50,.47,.42],SNOWY=[.50,.54,.62];

// ---------- holes ----------
let mask={pos:[],at:[]};
// Ragged outline through the given corners; `rough` = how far it wanders.
function ragged(points,rough=.13,step=.3){
  const out=[];
  for(let i=0;i<points.length;i++){
    const [a,b]=points[i],[c,d]=points[(i+1)%points.length],l=Math.hypot(c-a,d-b),n=Math.max(2,Math.round(l/step));
    for(let k=0;k<n;k++){const t=k/n,h=(rnd()-.5)*2*rough*(k?1:.3)*(rnd()<.3?1.5:.75);out.push([a+(c-a)*t-(d-b)/l*h,b+(d-b)*t+(c-a)/l*h]);}
  }
  return out;
}
// plane: (u,v) -> world, inward: the direction into the wall. Returns nothing; adds the mask and the broken edge.
function hole(points,plane,inward,thick,color,at,rough,{ground=0,skin=color,fling=.55,spread=1.05,step=.3}={}){
  const wild=n=>{const x=Math.sin(n*78.233+at*12.9+points[0][0]*3.7)*43758.5453;return x-Math.floor(x);};
  // it gives way in the middle first, then in chunks to the ragged edge
  const rings=rough?[0,.36,.70,1]:[0,1],gone=(i,k)=>rough?at+spread*(k===1?.05+.12*wild(1):k===2?.18+.32*wild(Math.floor(i/2)+9):.42+.58*wild(Math.floor(i/2)+40)):at;
  const line=ragged(points,rough,step),mid=line.reduce((s,p)=>[s[0]+p[0]/line.length,s[1]+p[1]/line.length],[0,0]);
  const push=(p,d)=>{const q=plane(...p);return [q[0]+inward[0]*d,q[1]+inward[1]*d,q[2]+inward[2]*d];};
  // fan from the middle (the outlines are close to convex)
  for(let i=0;i<line.length;i++){
    const a=line[i],b=line[(i+1)%line.length];
    const t0=gone(i,rings.length-1);
    for(let k=1;k<rings.length;k++){
      const f=(p,r)=>[mid[0]+(p[0]-mid[0])*r,mid[1]+(p[1]-mid[1])*r],q=[f(a,rings[k-1]),f(b,rings[k-1]),f(b,rings[k]),f(a,rings[k])],t=gone(i,k),P=q.map(p=>push(p,-.012));
      mask.pos.push(...P[0],...P[1],...P[2],...P[0],...P[2],...P[3]);mask.at.push(t,t,t,t,t,t);
      if(rough&&i%2===0){const c2=line[(i+2)%line.length];q[1]=f(c2,rings[k-1]);q[2]=f(c2,rings[k]);}
      if(rough&&i%2===0)chunk(q.map(p=>push(p,-.02)),q.map(p=>push(p,Math.max(.17,thick*.6))),t,ground,[-inward[0]*fling*(.3+wild(i*7+k)),-inward[1]*fling*.2,-inward[2]*fling*(.3+wild(i*7+k))],skin,color,wild(i*3+k));
    }
    const t=thick*span(.9,1.1),c=span(.75,1.05);
    quad(push(a,-.014),push(b,-.014),push(b,t),push(a,t),color.map(k=>k*c*.62),.45,t0,100);
    // the raw break around it: plaster and split brick, paler than the weathered face
    const wide=i=>{const h=Math.sin(i*2.399+points[0][0]*7.)*.5+.5;return h<.38?.012:.02+.15*(h-.38)*(1.2+.8*Math.sin(i*5.1));},w=wide(i),w2=wide((i+1)%line.length),out=(p,d)=>{const l=Math.hypot(p[0]-mid[0],p[1]-mid[1])||1;return [p[0]+(p[0]-mid[0])/l*d,p[1]+(p[1]-mid[1])/l*d];};
    quad(push(a,-.014),push(b,-.014),push(out(b,w2),-.014),push(out(a,w),-.014),(rnd()<.3?PLASTER.map(k=>k*.62):color.map(k=>k*1.25)).map(k=>k*c),.62,t0,100);
  }
}
// front and back face of a piece, its sides between them
function chunk(front,back,t,ground,speed,skin,core,turn){
  const all=[...front,...back],mid=[0,1,2].map(i=>all.reduce((s,p)=>s+p[i],0)/8),vec=(p,q)=>[q[0]-p[0],q[1]-p[1],q[2]-p[2]];
  const face=(a,b,c,d,color)=>{
    const u=vec(a,b),v=vec(a,c);let n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]];const l=Math.hypot(...n)||1;n=n.map(x=>x/l);
    const o=vec(mid,a);if(n[0]*o[0]+n[1]*o[1]+n[2]*o[2]<0)n=n.map(x=>-x);
    for(const p of [a,b,c,a,c,d]){bits.pos.push(...vec(mid,p));bits.nor.push(...n);bits.col.push(...color);bits.mid.push(...mid,ground);bits.go.push(t,...speed.map((s,i)=>i===1?turn:s));}
  };
  face(...front,skin);face(...back,core.map(k=>k*.7));for(let i=0;i<4;i++){const j=(i+1)%4;face(front[i],front[j],back[j],back[i],core.map(k=>k*1.15));}
}
export function chunkMesh(bits,uniforms,light,clock='quakeTime-go.x',more=''){
  const g=new T.BufferGeometry();for(const [k,a,n] of [['position',bits.pos,3],['normal',bits.nor,3],['tint',bits.col,3],['mid',bits.mid,4],['go',bits.go,4]])g.setAttribute(k,new T.Float32BufferAttribute(a,n));
  const m=new T.Mesh(g,new T.ShaderMaterial({uniforms,side:T.DoubleSide,vertexShader:`attribute vec3 tint;attribute vec4 mid,go;uniform float quakeTime;varying vec3 site,facing,dye;${more}
    void main(){
      float s=${clock},air=sqrt(max(.02,mid.y-mid.w)/3.6),k=clamp(s,0.,air),a=k*(1.6+4.*go.z)*(go.z<.5?-1.:1.);
      vec3 ax=normalize(vec3(go.z-.5,.25,.8-go.z)+1e-3);float c=cos(a),d=sin(a);
      mat3 R=mat3(c)+(1.-c)*mat3(ax*ax.x,ax*ax.y,ax*ax.z)+d*mat3(0.,ax.z,-ax.y,-ax.z,0.,ax.x,ax.y,-ax.x,0.);
      vec3 p=R*position*mix(1.,.62,k/air),at=mid.xyz+vec3(go.y*k,-3.6*k*k,go.w*k);
      site=at+p;site.y=max(site.y,mid.w+.012);facing=R*normal;dye=tint;
      gl_Position=s<=0.?vec4(2.,2.,2.,1.):projectionMatrix*modelViewMatrix*vec4(site,1.);
    }`,fragmentShader:`${light}varying vec3 site,facing,dye;void main(){float g=qn(site*21.);gl_FragColor=vec4(eventLight(site,normalize(facing),dye*(.7+.6*g)),1.);}`}));
  m.name='Cataclysm wall pieces';m.frustumCulled=false;return m;
}
function rubble([x,y,z],[rx,rz],height,n,at,colors=[BRICK,PLASTER,STONE,WOOD]){
  for(let i=0;i<n;i++){
    const r=Math.sqrt(rnd()),a=rnd()*6.283,px=x+Math.cos(a)*r*rx,pz=z+Math.sin(a)*r*rz,h=height*(1-r*r)*span(.5,1.1),s=span(.03,.105)*(1-.35*r);
    box([px,y+h*.8,pz],[s*span(.8,1.9),s*span(.45,.9),s*span(.8,1.5)],colors[Math.floor(rnd()*colors.length)],.75,{yaw:rnd()*6.3,tip:span(-.7,.7),lean:span(-.7,.7),at:at+.25+rnd()*.5,base:y-.1});
  }
  // the loose heap under the pieces
  const N=12;for(let i=0;i<N;i++){const a=i/N*6.283,b=(i+1)/N*6.283,k=1.02+.1*Math.sin(i*5.);tri([x,y+height*.72,z],[x+Math.cos(a)*rx*k,y+.004,z+Math.sin(a)*rz*k],[x+Math.cos(b)*rx*k,y+.004,z+Math.sin(b)*rz*k],[.17,.135,.11],.6,at+.3,y-.1);}
}
function room({x0,x1,y0,y1,z0,z1,wall=PAPER,floor=WOOD,open=.4}){
  const sky=p=>open*(.35+.65*(p[1]-y0)/(y1-y0));
  quad([x0,y0,z0],[x1,y0,z0],[x1,y1,z0],[x0,y1,z0],wall,sky);          // back
  quad([x0,y0,z0],[x0,y0,z1],[x0,y1,z1],[x0,y1,z0],wall.map(k=>k*.82),sky);  // left
  for(let i=0,n=Math.ceil((x1-x0)/.16);i<n;i++){const a=x0+(x1-x0)*i/n,b=x0+(x1-x0)*(i+1)/n-.012,e=z1-span(0,.22);quad([a,y0,z0],[b,y0,z0],[b,y0,e],[a,y0,e],floor.map(k=>k*span(.7,1.2)),open*.8);
    quad([a,y0,e],[b,y0,e],[b,y0-.07,e],[a,y0-.07,e],floor.map(k=>k*.6),open);}
}

function houses(){
  const A=36.4,B=41.2,C=46.7;
  // cables and struts torn off the roof sign
  const cable=(pts,at)=>{const c=new T.CatmullRomCurve3(pts.map(p=>new T.Vector3(...p))),n=14;for(let i=0;i<n;i++)beam(c.getPoint(i/n).toArray(),c.getPoint((i+1)/n).toArray(),.013,[.075,.078,.088],1,{at,base:99});};
  cable([[5.6,4.6,-.45],[5.7,4.0,-.40],[6.1,3.55,-.3],[6.5,3.42,-.1],[6.9,3.0,.10]],A);cable([[12.1,4.7,-.45],[12.25,4.1,-.38],[12.6,3.6,-.2],[12.55,2.9,.12]],B);cable([[9.0,3.8,-.45],[9.05,3.5,-.35],[9.3,3.40,-.1],[9.35,2.7,.1]],C);
  beam([12.9,5.5,-.75],[13.85,3.5,-1.5],.045,[.10,.105,.12],1,{at:A,base:99});beam([12.7,4.6,-.9],[13.5,3.45,-.55],.04,[.10,.105,.12],1,{at:C,base:99});
  // --- a broken slab the taxi's nose has come to rest on ---
  for(const [x,y,z,a,b,c,yaw,lean] of [[-1.42,-1.42,12.15,.62,.10,.62,.35,.24],[-1.05,-1.66,12.35,.75,.16,.70,-.2,-.14],[-1.75,-1.82,11.85,.70,.18,.66,.6,.1]])box([x,y,z],[a,b,c],[.075,.075,.085],.35,{yaw,lean,tip:.12,at:21.9,base:100});
  // --- the café and video store: front torn open over the shop signs, its roof gone behind the billboard ---
  stage=A+.3;
  hole([[-3.05,1.28],[-2.2,1.12],[-1.2,1.22],[-.38,1.75],[-.34,3.42],[-1.5,3.42],[-2.7,3.42],[-3.2,2.3]],(u,v)=>[u,v,8.93],[0,0,-1],.24,BRICK,A,.12,{skin:BRICK.map(k=>k*.55)});
  hole([[-3.5,8.95],[-.32,8.95],[-.30,7.6],[-.62,6.2],[-1.45,4.7],[-1.7,3.3],[-3.0,2.9],[-4.5,3.7],[-4.7,5.4],[-4.1,7.2]],(u,v)=>[u,3.43,v],[0,-1,0],.22,STONE,A+.35,.16,{ground:2.06,skin:SNOWY});
  room({x0:-3.35,x1:-.26,y0:2.22,y1:3.35,z0:6.35,z1:8.86,wall:[.29,.20,.135],open:.75});
  room({x0:-3.35,x1:-.26,y0:1.16,y1:2.14,z0:6.75,z1:8.86,wall:[.17,.20,.17],open:.42});
  room({x0:-4.8,x1:-.3,y0:2.0,y1:3.3,z0:2.7,z1:6.35,wall:[.21,.17,.14],floor:[.13,.10,.085],open:.8});
  // upper flat: bed, shelf, a lamp hanging by its wire
  box([-2.75,2.34,7.05],[.36,.10,.55],[.42,.36,.33],.6);box([-2.75,2.47,6.72],[.33,.05,.13],PALE,.65);
  box([-1.25,2.62,6.5],[.42,.38,.10],WOOD,.5);for(let i=0;i<9;i++)box([-1.58+i*.083,2.40+.25*(i%3),6.62],[.03,span(.06,.10),.04],[span(.1,.5),span(.08,.3),span(.06,.3)],.6,{lean:span(-.2,.2)});
  box([-.72,2.36,7.7],[.20,.02,.20],WOOD,.7,{tip:.5});beam([-1.9,3.3,7.7],[-1.86,2.78,7.72],.008,DARK,.6);box([-1.86,2.74,7.72],[.07,.045,.07],PALE,.6,{lean:.4});
  // the store below: racks of tapes, one fallen over
  for(const [x,l] of [[-2.7,0],[-1.95,0],[-1.05,.62]]){box([x,1.52,7.35],[.30,.34,.07],[.10,.10,.115],.35,{lean:l});if(!l)for(let i=0;i<14;i++)box([x-.24+(i%7)*.08,1.40+.27*Math.floor(i/7),7.44],[.032,.055,.012],[span(.1,.6),span(.05,.35),span(.05,.4)],.42);}
  for(let i=0;i<16;i++)box([span(-2.6,-.7),1.185,span(7.6,8.7)],[.05,.012,.03],[span(.1,.55),span(.05,.3),span(.05,.35)],.5,{yaw:rnd()*6});
  // rafters and boards, broken every which way
  for(let i=0;i<9;i++){const z=3.2+i*.68;beam([-4.75,3.24,z],[-4.75+span(.7,2.1),3.24-span(.05,.55),z+span(-.12,.12)],.045,WOOD,.85);if(i>4)beam([-.34,3.26,z+.2],[-.34-span(.3,1.0),3.2-span(.0,.5),z+.2],.045,WOOD,.85);}
  for(let i=0;i<10;i++){const x=span(-4.2,-1.4),z=span(3.4,6.2);beam([x,2.04,z],[x+span(-1.,1.),span(2.4,3.35),z+span(-.8,.8)],.036,WOOD.map(k=>k*span(.8,1.3)),.8);}
  for(let i=0;i<8;i++)box([span(-4.4,-1.),2.08+span(0,.14),span(3.2,6.2)],[span(.12,.34),.018,span(.1,.3)],[STONE,PLASTER][i%2],.8,{yaw:rnd()*6,tip:span(-.35,.35),lean:span(-.35,.35)});
  rubble([-3.0,2.02,4.7],[1.1,1.0],.34,46,A+.6);rubble([-1.5,2.24,8.1],[.62,.42],.17,20,A+.7);rubble([-1.55,1.17,8.35],[.75,.32],.15,18,A+.8);
  rubble([-1.65,.0,9.38],[1.15,.36],.34,64,A+.9,[BRICK,BRICK,PLASTER,WOOD]);
  // --- roof caved in behind the second billboard ---
  stage=B+.3;
  hole([[-4.2,2.42],[-2.2,2.30],[-1.35,1.75],[-1.15,.4],[-1.2,-1.6],[-1.5,-3.3],[-2.9,-4.0],[-4.5,-3.0],[-5.2,-.9],[-5.3,1.2]],(u,v)=>[u,3.43,v],[0,-1,0],.2,STONE,B,.17,{ground:2.14,skin:SNOWY});
  room({x0:-5.5,x1:-1.05,y0:2.1,y1:3.3,z0:-4.3,z1:2.55,wall:[.19,.155,.135],floor:[.12,.095,.08],open:.75});
  for(let i=0;i<9;i++){const z=-3.6+i*.66;beam([-5.35,3.24,z],[-5.35+span(.7,1.9),3.24-span(.05,.5),z+span(-.12,.12)],.045,WOOD,.85);}
  for(let i=0;i<18;i++){const x=span(-4.5,-1.4),z=span(-3.6,1.7);beam([x,2.12,z],[x+span(-.9,.9),span(2.5,3.42),z+span(-.7,.7)],.036,WOOD.map(k=>k*span(.8,1.3)),.8);}
  rubble([-2.6,2.12,.5],[1.0,.9],.32,38,B+.5);rubble([-3.2,2.12,-2.4],[1.1,1.1],.36,44,B+.7);
  // --- the house behind the alley, right of the cinema ---
  stage=B+.7;
  hole([[14.75,.55],[15.6,.42],[16.7,.7],[16.95,1.6],[16.5,2.45],[15.5,2.62],[14.8,2.2],[14.55,1.3]],(u,v)=>[u,v,-.02],[0,0,-1],.26,[.17,.16,.17],B+.4,.15,{skin:[.09,.09,.10]});
  room({x0:14.3,x1:17.3,y0:.42,y1:1.46,z0:-1.9,z1:-.1,wall:[.17,.19,.21],open:.4});room({x0:14.3,x1:17.3,y0:1.54,y1:2.8,z0:-1.6,z1:-.1,wall:[.23,.18,.16],open:.55});
  for(let i=0;i<9;i++){const x=span(14.7,16.7);beam([x,span(.45,1.5),-.25],[x+span(-.8,.8),span(1.5,2.6),span(-1.2,-.1)],.034,WOOD.map(k=>k*span(.8,1.3)),.6);}
  rubble([15.7,.0,.42],[1.05,.38],.32,48,B+.8,[STONE,BRICK,PLASTER,WOOD]);
  // --- the apartment house in the front right corner: corner and roof ---
  stage=C+.35;
  hole([[18.7,6.62],[20.9,6.62],[21.1,5.4],[20.3,4.35],[19.0,4.2],[18.35,5.2]],(u,v)=>[u,2.93,v],[0,-1,0],.2,STONE,C,.15,{ground:1.94,skin:SNOWY});
  hole([[18.75,1.55],[19.6,1.3],[20.6,1.6],[20.95,2.2],[20.9,2.98],[18.7,2.98],[18.5,2.2]],(u,v)=>[u,v,6.64],[0,0,-1],.22,BRICK,C+.2,.13,{skin:BRICK.map(k=>k*.5)});
  room({x0:18.2,x1:21.2,y0:1.9,y1:2.85,z0:4.1,z1:6.58,wall:[.24,.20,.17],open:.75});room({x0:18.2,x1:21.2,y0:.9,y1:1.82,z0:4.6,z1:6.58,wall:[.18,.17,.19],open:.35});
  for(let i=0;i<11;i++){const x=span(18.6,20.8),z=span(4.5,6.4);beam([x,1.93,z],[x+span(-.8,.8),span(2.3,3.0),z+span(-.7,.7)],.036,WOOD.map(k=>k*span(.8,1.3)),.8);}
  box([19.3,2.05,4.8],[.34,.13,.24],[.20,.24,.28],.7);box([20.4,2.2,4.6],[.2,.28,.12],WOOD,.65,{lean:.3});
  rubble([19.7,1.92,5.5],[.9,.7],.28,34,C+.6);
  stage=0;
}

// ---------- cracks in walls: a branching line on a plane ----------
let crack={pos:[],side:[]};
// The hall (three-hall-quake.js) builds with the same kit: a clean start, and what was built since.
export const kitTools={set stage(v){stage=v;},start(){bits={pos:[],nor:[],col:[],mid:[],go:[]};kit={pos:[],nor:[],col:[],more:[]};mask={pos:[],at:[]};crack={pos:[],side:[]};},get built(){return {kit,mask,crack,bits};},
  tri,quad,box,beam,hole,rubble,room,split,span,rnd,ragged,
  cut([a,b,c,d],at){mask.pos.push(...a,...b,...c,...a,...c,...d);mask.at.push(at,at,at,at,at,at);}};   // an opening without pieces
function split(plane,normal,from,dir,length,wide,at,depth=0,edge=null){
  let [x,y]=from,a=dir;const n=Math.max(3,Math.round(length/.09)),pts=[[x,y]];
  for(let i=0;i<n;i++){a+=span(-.62,.62);a+=(dir-a)*.36;if(edge&&(x<edge[0]||x>edge[1]||y<edge[2]||y>edge[3]))break;x+=Math.cos(a)*.09;y+=Math.sin(a)*.09;pts.push([x,y]);if(depth<2&&rnd()<.12)split(plane,normal,[x,y],a+(rnd()<.5?-1:1)*span(.6,1.1),length*span(.16,.36),wide*.62,at+i*.035,depth+1,edge);}
  for(let i=0;i<pts.length-1;i++){
    const p=pts[i],q=pts[i+1],dx=q[0]-p[0],dy=q[1]-p[1],l=Math.hypot(dx,dy)||1,sx=-dy/l,sy=dx/l,w=k=>wide*(1-.85*k/n)*(.75+.5*rnd()),w0=w(i),w1=w(i+1),t=at+i*.035;
    const P=[[p,-1,w0],[q,-1,w1],[q,1,w1],[p,-1,w0],[q,1,w1],[p,1,w0]];
    for(const [v,s,ww] of P){const c=plane(v[0]+sx*s*ww,v[1]+sy*s*ww);crack.pos.push(c[0]+normal[0]*.012,c[1]+normal[1]*.012,c[2]+normal[2]*.012);crack.side.push(s,t);}
  }
}
function cracksAll(){
  const back=(u,v)=>[u,v,.03],left=(u,v)=>[.03,v,u],brick=(u,v)=>[-.0,v,u],floor=(u,v)=>[u,.012,v],high=(u,v)=>[u,v,.03];
  const N=[0,0,1],L=[1,0,0],U=[0,1,0];
  split(high,N,[1.0,3.0],-1.25,2.3,.026,18.6);split(high,N,[6.35,.25],1.35,2.5,.028,30.3);split(high,N,[10.2,2.95],-1.1,2.2,.028,36.3);split(high,N,[12.75,.3],1.9,2.2,.022,41.4);
  split(left,L,[2.4,2.9],-1.9,2.1,.024,36.7);split(brick,L,[6.4,3.1],-1.3,1.6,.026,30.5);split(brick,L,[7.9,2.2],-1.9,1.2,.022,41.6);
  split(floor,U,[9.4,8.8],-1.8,3.4,.024,19.4);split(floor,U,[6.3,7.4],-.7,2.6,.018,36.8);split(floor,U,[11.2,6.9],-2.4,2.6,.018,41.9);split(floor,U,[4.6,3.0],-.3,3.2,.018,46.9);
  const roof=(u,v)=>[u,3.46,v];split(roof,U,[-1.4,2.4],2.3,1.9,.03,36.6);
  const yard=(u,v)=>[u,.965,v];split((u,v)=>[u,v,-.02],N,[14.2,2.7],-1.1,1.6,.024,41.5);
}

// ---------- things in the air: snow slabs, powder, plaster, popcorn ----------
// Every piece knows where it starts, when it lets go and how high the ground is where it lands. It stays there.
function litter(uniforms){
  const from=[],fall=[],look=[];   // x y z when | dx dz ground spin | size kind tone stretch
  const add=(x,y,z,when,dx,dz,ground,size,kind,stretch=1)=>{from.push(x,y,z,when);fall.push(dx,dz,ground,rnd()*6.283);look.push(size,kind,rnd(),stretch);};
  const line=(x0,z0,x1,z1,y,ground,n,t0,t1,out,scale=1)=>{n=Math.round(n*2.3);for(let i=0;i<n;i++){const k=rnd(),s=(span(.028,.085)+(rnd()<.22?span(.02,.09):0))*scale;add(x0+(x1-x0)*k+span(-.05,.05),y+span(-.05,.12),z0+(z1-z0)*k,span(t0,t1),out[0]*span(.4,1.5)+span(-.1,.1),out[1]*span(.4,1.5)+span(-.1,.1),ground,s,0,span(1,1.5));}};
  // back wall and left wall of the house (inside: it lands on the carpet), the marquee, the shelter, the café, the right-hand roofs
  line(.1,.08,13.,.08,3.45,.0,64,8.2,17,[0,.55],.5);line(.08,.2,.08,8.6,3.42,.0,40,8.4,17,[.5,0],.5);   // (mostly it slides off to the outside)
  line(7.2,10.35,11.9,10.35,3.02,.0,70,8.3,14,[0,.22]);line(7.2,9.1,7.2,10.3,3.02,.0,18,8.3,14,[-.22,0]);line(11.9,9.1,11.9,10.3,3.02,.0,18,8.3,14,[.22,0]);
  line(-.3,10.35,3.1,10.35,1.62,.0,46,8.6,15,[0,.16]);line(-6.4,9.05,-.3,9.05,3.4,.0,80,8.3,18,[0,.5]);
  line(3.4,-.55,12.9,-.55,5.95,3.45,70,8.2,16,[0,.1]);line(-.75,3.5,-.75,7.6,5.05,3.45,36,8.5,15,[.12,0]);line(-.75,.4,-.75,3.1,4.75,3.45,24,8.5,15,[.12,0]);
  line(13.2,-.1,17.5,-.1,2.75,.0,46,8.6,18,[0,.4]);line(16.3,6.7,21.5,6.7,2.9,.0,50,9,20,[0,.3]);
  // a first trickle, before the jolt
  for(let i=0;i<70;i++){const k=i%3;add(k?span(.2,12.9):.06,3.4+span(0,.1),k?.06:span(.3,8.4),span(1.8,8),k?span(-.05,.05):span(.1,.3),k?span(.1,.35):0,0,span(.02,.05),0,1.2);}
  // plaster off the ceiling edge and the walls
  for(let i=0;i<110;i++)add(span(.3,12.8),span(1.8,3.1),span(.05,.25),[8.6,18.7,30.4,36.5,41.4,46.9][i%6]+rnd()*1.8,span(-.1,.1),span(.1,1.3),.0,span(.018,.06),1,span(.7,1.7));
  // popcorn: from the machine and out of people's hands
  for(let i=0;i<460;i++){const spot=[[6.3,3.6],[8.2,3.7],[7.6,5.6],[10.9,5.9],[11.7,2.2],[9.9,1.9],[12.2,1.6],[6.2,6.3]][i%8];add(spot[0]+span(-.3,.3),span(.7,1.15),spot[1]+span(-.3,.3),[8.4,18.5,36.3][i%3]+rnd()*2.5,span(-1.,1.),span(-.8,.8),.012,span(.024,.042),2,1);}
  const chip=new T.IcosahedronGeometry(1,1),p=chip.attributes.position;
  for(let i=0;i<p.count;i++){const v=new T.Vector3().fromBufferAttribute(p,i),k=.72+.42*Math.abs(Math.sin(v.x*7.1+v.y*5.3)*Math.cos(v.z*6.7+v.x*3.1));p.setXYZ(i,v.x*k,v.y*k*.8,v.z*k);}
  const g=new T.InstancedBufferGeometry();g.setAttribute('position',p);if(chip.index)g.setIndex(chip.index);
  for(const [k,a] of [['from',from],['fall',fall],['look',look]])g.setAttribute(k,new T.InstancedBufferAttribute(new Float32Array(a),4));
  g.instanceCount=from.length/4;
  const m=new T.Mesh(g,new T.ShaderMaterial({uniforms,side:T.DoubleSide,vertexShader:`attribute vec4 from,fall,look;uniform float quakeTime;varying vec3 site;varying vec3 tone,round_;varying float soft;
    void main(){
      float s=quakeTime-from.w,h=from.y-fall.z,air=sqrt(max(.01,h)/3.6),k=clamp(s/air,0.,1.);
      float land=smoothstep(0.,.12,s-air);
      vec3 p=position*look.x;p.x*=look.w;
      float a=fall.w+k*(look.y==0.?2.2:9.),c=cos(a),d=sin(a);
      p.xy=mat2(c,-d,d,c)*p.xy;p.xz=mat2(c,d,-d,c)*p.xz;
      if(look.y==0.){p*=1.-.12*land;p.y*=1.-.45*land;}
      vec3 at=from.xyz+vec3(fall.x*k,-3.6*min(s,air)*min(s,air),fall.y*k);
      if(look.y==2.&&s<air)at.y+=.9*s*(1.-k);
      at.y=max(at.y,fall.z)+look.x*(look.y==0.?.25:.5)*step(air,s);
      site=at+p;round_=p/max(1e-4,length(p));soft=look.y==0.?1.:0.;
      tone=look.y==0.?vec3(.70,.74,.82)*(.8+.3*look.z):look.y==1.?mix(vec3(.42,.37,.31),vec3(.36,.27,.21),step(.6,look.z)):vec3(.72,.60,.36)*(.8+.3*look.z);
      gl_Position=s<0.?vec4(2.,2.,2.,1.):projectionMatrix*modelViewMatrix*vec4(site,1.);
    }`,fragmentShader:`${quakeShader}${eventLight}varying vec3 site,tone,round_;varying float soft;
    void main(){vec3 n=normalize(cross(dFdx(site),dFdy(site)));if(soft>.5)n=normalize(mix(n,normalize(round_),.8));bool house=site.x>0.&&site.x<13.&&site.z>0.&&site.z<9.&&site.y<3.4;
      vec3 rgb=eventLight(site,n,tone);if(site.x>-1.&&site.x<13.4&&site.z>-.4&&site.z<10.6)rgb+=tone*vec3(.86,.60,.40)*(.42+.58*max(0.,n.y))*quakePower.y*(site.y<3.6?.95:.35);gl_FragColor=vec4(rgb,1.);}`}));
  m.name='Cataclysm litter';m.frustumCulled=false;
  return m;
}

// ---------- the cinema's loose things ----------
// box: x0 x1 y0 y1 z0 z1 of the triangles that belong to it; skip: parts that must stay. Lifted out in slices, off the frame.
const LOOSE={
  sign:{box:[3.3,13.1,3.44,6.7,-1.7,-.33]},
  lane:{box:[-14,17,-.06,.07,10.62,13.56],only:/^Static\/.*doors-(7|8|15)-solid/},   // lane marks: cut out with the slabs they are painted on
  letterK:{box:[11.42,12.42,4.55,5.80,-.80,-.42],only:/tube|cyan|Neon|chase/},
  letterS:{box:[10.62,11.25,3.80,4.50,-.80,-.42],only:/tube|cyan|Neon/},
  boardA:{box:[-1.75,-.55,3.36,5.5,3.35,7.85],skip:/drift|parapet/},
  boardB:{box:[-1.75,-.5,3.34,5.3,.1,3.25],skip:/drift|parapet/},
  shelterRoof:{box:[-.95,3.14,1.125,1.745,9.035,10.62],skip:/^Marquee\/|front|MiniatureLenses|mesh_1_(2|5|8|9|19)$|mesh_13_4/}   /* up to the wall; the garland and the posters behind it stay */,
  shelter:{box:[-.95,3.14,.045,1.24,9.10,10.55],skip:/^Marquee\/(?!CanopyDetail)|front|CurbBanks|Drifts/},
  sleigh:{box:[6.7,8.6,3.46,4.9,-6.6,-4.8],skip:/drift|parapet|ridge/},
  // the marquee with its bulbs and snow, and the garland along its edge (what stands behind it, up to z 9.07, is the front itself)
  marquee:{box:[6.93,12.13,1.55,3.72,8.8,10.6],only:/^Marquee\/(mesh_34|CanopyLenses|Marquee powder|Fir tips|HaloMarquee)|^CanopySnow\/|^doorsRoot\/Marquee(Bulbs|Board)\//},

  marqueeTrim:{box:[6.93,12.42,1.55,2.9,9.07,10.6],only:/^(Glass|HouseLights)\/|^Static\/mesh_0_[89]\/|CanopyDetail|MiniatureLenses/}
};
// The front windows: cracked by the big jolt, down when the house takes its worst hits. Jagged rims stay in the frames.
LOOSE.panes={box:[2.95,13.05,.04,2.,8.97,9.03],only:/^Marquee\/CanopyDetail.*pane/};
[5.55,8.95,11.95].forEach((x,i)=>{LOOSE['poster'+i]={box:[x-.14,x+.95,.13,1.61,.035,.175],only:/^(Static|Glass|HouseLights|doorsRoot)\//};});
function windows(uniforms){
  const pos=[],from=[],to=[],when=[],edge=[],one=[[1,0,0],[0,1,0],[0,0,1]];
  const panel=(x0,x1,crackAt,breakAt)=>{
    const nx=3,ny=5,y0=.07,y1=1.97,grid=[];
    for(let j=0;j<=ny;j++)for(let i=0;i<=nx;i++)grid.push([x0+(x1-x0)*(i+(i&&i<nx?span(-.36,.36):0))/nx,y0+(y1-y0)*(j+(j&&j<ny?span(-.36,.36):0))/ny]);
    for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){
      const a=grid[j*(nx+1)+i],b=grid[j*(nx+1)+i+1],c=grid[(j+1)*(nx+1)+i+1],d=grid[(j+1)*(nx+1)+i];
      for(const tri of rnd()<.5?[[a,b,c],[a,c,d]]:[[a,b,d],[b,c,d]]){
        const cx=(tri[0][0]+tri[1][0]+tri[2][0])/3,cy=(tri[0][1]+tri[1][1]+tri[2][1])/3,rim=Math.min(cx-x0,x1-cx,(cy-y0)*.8,(y1-cy)*.8);
        const stays=rim<.10+rnd()*.14,t=stays?1e9:breakAt+rnd()**2*.9,dx=span(-.25,.25),dz=rnd()<.6?span(.05,.75):span(-.6,-.05),spin=span(-7,7);
        tri.forEach((q,k)=>{pos.push(q[0]-cx,q[1]-cy,0);from.push(cx,cy,9);to.push(dx,dz,spin);when.push(crackAt,t);edge.push(...one[k]);});
      }
    }
  };
  for(let i=0;i<6;i++)panel(3.02+i*.9,3.02+i*.9+.87,18.3+(i*7%5)*.12,[36.3,41.3,36.5,46.8,36.4,41.5][i]);
  for(let i=0;i<3;i++)panel(10.62+i*.8,10.62+i*.8+.77,18.4+i*.15,[41.4,36.6,46.9][i]);
  const g=new T.BufferGeometry();for(const [k,a,n] of [['position',pos,3],['from',from,3],['to',to,3],['when',when,2],['edge',edge,3]])g.setAttribute(k,new T.Float32BufferAttribute(a,n));
  const alpha={value:1};
  const m=new T.Mesh(g,new T.ShaderMaterial({uniforms:{...uniforms,alpha},transparent:true,...veil,depthWrite:false,side:T.DoubleSide,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-16,vertexShader:`attribute vec3 from,to,edge;attribute vec2 when;uniform float quakeTime;varying vec3 site,bary;varying float down,glint,clear_;${nearby}
    void main(){
      float s=max(0.,quakeTime-when.y),air=sqrt(from.y/3.6),k=clamp(s/air,0.,1.),a=to.z*k;
      vec3 p=position;p.xz=vec2(p.x*cos(a*.35),p.x*sin(a*.35));
      vec3 flat_=vec3(position.x*cos(to.z)-position.y*sin(to.z),.0,position.x*sin(to.z)+position.y*cos(to.z));
      p=mix(p,flat_,smoothstep(.35,1.,k));
      // each shard comes to rest at a height of its own: level with the sidewalk they flickered against it (owner, 24 Dec 2026)
      site=from+vec3(to.x*k,-from.y*k*k+(.024+.030*fract(sin(from.x*91.7+from.y*37.3)*437.5))*k,to.y*k)+p;bary=edge;down=k;
      glint=pow(fract(sin(from.x*12.99+from.y*78.23)*43758.5),3.);   // (one tone for the whole shard)
      clear_=nearby(viewMatrix*modelMatrix*vec4(from+vec3(to.x*k,-from.y*k*k,to.y*k),1.),.7,1.7);
      gl_Position=quakeTime<when.x?vec4(2.,2.,2.,1.):projectionMatrix*modelViewMatrix*vec4(site,1.);
    }`,fragmentShader:`${quakeShader}uniform float alpha;varying vec3 site,bary;varying float down,glint,clear_;
    void main(){
      float e=min(bary.x,min(bary.y,bary.z)),w=fwidth(e),line=1.-smoothstep(w*.2,w*1.1,e);line*=.35+.65*step(.45,qsH(floor(site.xy*2.7)));

      vec3 cold=vec3(.050,.072,.125)*(.6+1.4*glint),hot=vec3(.26,.040,.022)*quakeRed*(.25+glint)+vec3(.50,.13,.015)*quakeHeat.x*(.12+.7*glint);
      vec3 rgb=cold+hot*.5+vec3(.55,.46,.36)*quakePower.y*(.4+.6*glint);
      gl_FragColor=vec4(rgb*(.8+1.2*line+1.6*glint*down),(mix(.07,.24,down)+line*mix(.20,.30,down))*alpha*clear_);
    }`}));
  m.fade=v=>{alpha.value=v;};   // (as the front it stands in, in close-ups)
  m.name='Cataclysm windows';m.frustumCulled=false;m.renderOrder=6;
  return m;
}
const HANG=[3.03,4.17,5.87,7.17,8.97,10.17,11.9];   // stars and flakes on their wires, x along the back wall
LOOSE.baubles={box:[4.9,12.5,1.30,2.08,3.62,4.10],only:/^(Static|Glass|HouseLights|doorsRoot)\//};
HANG.forEach((x,i)=>{LOOSE['hang'+i]={box:[x-.36,x+.36,2.12,2.97,.085,.42],only:/^(Static|Glass|HouseLights|Neon|doorsRoot)\//};});
export async function lift(root,idle,LIST=LOOSE){
  root.updateMatrixWorld(true);
  const back=root.matrixWorld.clone().invert(),place=new T.Matrix4();
  const names=Object.keys(LIST),boxes=names.map(k=>LIST[k].box),groups=Object.fromEntries(names.map(k=>[k,new T.Group()])),rest=[],v=new T.Vector3(),bb=new T.Box3(),meshes=[];
  root.traverse(o=>{
    if(!o.isMesh||o.isInstancedMesh||/^Cataclysm/.test(o.name))return;
    for(let n=o;n&&n!==root;n=n.parent)if(!n.visible&&n.name!=='Marquee'||/^(Car |Cataclysm|City|Prop108|Snowfall|BlizzardRoad)/.test(n.name))return;
    meshes.push(o);
  });
  for(const o of meshes){
    const g=o.userData.fullGeometry||o.geometry,p=g.attributes.position,ix=g.index;
    if(!p||g.isInstancedBufferGeometry)continue;
    if(!g.boundingBox)g.computeBoundingBox();
    place.multiplyMatrices(back,o.matrixWorld);
    bb.copy(g.boundingBox).applyMatrix4(place);
    const path=(o.parent?.name||'')+'/'+o.name,hit=boxes.map((b,i)=>!(bb.max.x<b[0]||bb.min.x>b[1]||bb.max.y<b[2]||bb.min.y>b[3]||bb.max.z<b[4]||bb.min.z>b[5])&&!LIST[names[i]].skip?.test(path)&&(!LIST[names[i]].only||LIST[names[i]].only.test(path+'/'+o.material.name)));
    if(!hit.some(Boolean))continue;
    const inside=new Uint32Array(p.count);
    for(let i=0;i<p.count;i++){
      v.fromBufferAttribute(p,i).applyMatrix4(place);let m=0;
      for(let k=0;k<boxes.length;k++)if(hit[k]){const b=boxes[k];if(v.x>=b[0]&&v.x<=b[1]&&v.y>=b[2]&&v.y<=b[3]&&v.z>=b[4]&&v.z<=b[5])m|=1<<k;}
      inside[i]=m;
      if(!(i&65535)&&i)await idle();
    }
    const n=ix?ix.count:p.count,at=k=>ix?ix.getX(k):k,take=names.map(()=>[]),keep=[];let any=false;
    for(let i=0;i<n;i+=3){
      const a=at(i),b=at(i+1),c=at(i+2),m=inside[a]&inside[b]&inside[c];
      if(m){take[31-Math.clz32(m)].push(a,b,c);any=true;}else keep.push(a,b,c);
    }
    if(!any)continue;
    const copy=list=>{const q=new T.BufferGeometry();for(const [k,a] of Object.entries(g.attributes))q.setAttribute(k,a);q.setIndex(new T.BufferAttribute(p.count>65535?new Uint32Array(list):new Uint16Array(list),1));q.boundingSphere=g.boundingSphere;q.boundingBox=g.boundingBox;return q;};
    // The same for City view (three-city.js draws without the wide shot's backdrop): made when it is first needed.
    let far;
    rest.push({o,full:g,rest:copy(keep),get far(){
      const city=g.userData.cityIndex?.array;if(!city)return this.rest;
      if(!far){const list=[];for(let i=0;i<city.length;i+=3)if(!(inside[city[i]]&inside[city[i+1]]&inside[city[i+2]]))list.push(city[i],city[i+1],city[i+2]);far=copy(list);}
      return far;}});
    take.forEach((list,k)=>{
      if(!list.length)return;
      const piece=new T.Mesh(copy(list),o.material);piece.name='Cataclysm piece';piece.frustumCulled=false;piece.renderOrder=o.renderOrder;
      piece.matrixAutoUpdate=false;piece.matrix.multiplyMatrices(back,o.matrixWorld);
      groups[names[k]].add(piece);
    });
    await idle();
  }
  return {groups,rest};
}

export const ease=(t,a,b)=>{const x=T.MathUtils.clamp((t-a)/(b-a),0,1);return x*x*(3-2*x);};
// swings out like something heavy: overshoots, settles
export const settle=(t,at,quick=1.6,ring=6.5)=>t<at?0:1-Math.exp(-(t-at)*quick)*Math.cos((t-at)*ring);
// falls faster and faster, bounces once
export const topple=(t,at,time=1.1)=>{const s=(t-at)/time;if(s<=0)return 0;if(s<1)return s*s;const b=(s-1)*2.2;return b<1?1-.055*4*b*(1-b):1;};

export const flight=t=>{const s=Math.max(0,t-19.6);return [-(26*s+30*s*s),-(6*s+44*s*s)];};   // how far the sleigh has flown, stage px

// panels in the torn-open rooms of the café's house and the one behind it
const CAFE=[[-2.55,2.23,7.75,.36],[-1.55,2.23,7.2,.30],[-.85,2.23,8.35,.24],[-2.0,2.23,8.35,.26],[-3.6,2.03,4.0,.40],[-2.2,2.03,3.6,.34],[-1.55,2.03,5.0,.38],[-3.9,2.03,5.5,.34],[-2.7,2.03,5.9,.30],[-1.1,2.03,5.95,.24],[-1.05,1.18,8.0,.20],[-2.3,1.18,8.2,.24],
  [-3.4,2.13,.9,.36],[-1.9,2.13,-.6,.38],[-3.0,2.13,-1.2,.32],[-2.2,2.13,1.5,.30],[-3.8,2.13,-2.7,.34],[-2.2,2.13,-2.5,.28]].map((p,i)=>[...p,(i<12?36.9:41.9)+i%4*.2]);
export async function ruins({root,u,idle}){
  const uniforms=shared(u),group=new T.Group();group.name='Cataclysm ruins';
  houses();cracksAll();
  const geo=(attrs)=>{const g=new T.BufferGeometry();for(const [k,[a,n]] of Object.entries(attrs))g.setAttribute(k,new T.Float32BufferAttribute(a,n));return g;};
  const built=new T.Mesh(geo({position:[kit.pos,3],normal:[kit.nor,3],tint:[kit.col,3],more:[kit.more,3]}),new T.ShaderMaterial({uniforms,side:T.DoubleSide,
    vertexShader:`attribute vec3 tint,more;uniform float quakeTime;varying vec3 site,facing,dye;varying float sky;
      void main(){vec3 p=position;float grown=more.y<=0.?1.:smoothstep(more.y,more.y+.45,quakeTime);if(more.z<90.)p.y=mix(more.z,p.y,grown);
        site=p;facing=normal;dye=tint;sky=more.x;gl_Position=more.y>0.&&quakeTime<=more.y?vec4(2.,2.,2.,1.):projectionMatrix*modelViewMatrix*vec4(p,1.);}`,
    fragmentShader:`${quakeShader}${eventLight}varying vec3 site,facing,dye;varying float sky;
      void main(){
        vec3 n=normalize(facing);float g=qf(site*vec3(17.,19.,17.)),big=qn(site*4.3);
        vec3 c=dye*(.62+.72*g)*(.8+.35*big);
        quakeDusty=1.92;float dusty=powdered(site,n,c);
        // these rooms have no light of their own: the sky through the hole, dust, and the rift's glow from the street
        float moon=max(0.,dot(n,vec3(-.46,.72,.52)));
        vec3 rgb=c*(vec3(.20,.265,.42)*(.20+.30*max(0.,n.y)+1.05*moon)*sky*1.45+vec3(.026,.028,.042));
        float street=smoothstep(4.6,9.2,site.z)*(1.-smoothstep(12.5,17.,site.x));
        rgb+=c*vec3(.95,.17,.014)*quakeHeat.x*street*exp(-max(0.,site.y)*.42)*(.3+.7*max(0.,n.z))*mix(.32,.95,clamp((quakeHeat.y+2.)*.5,0.,1.));
        // snow finds its way in
        float up=smoothstep(.72,.95,n.y)*smoothstep(.52,.72,qn(site*vec3(3.1,1.,3.1)+7.)+.18*sky)*step(.55,sky);
        rgb=mix(rgb,vec3(.034,.053,.108)*(.7+.5*g),up*.8*(1.-.75*dusty));
        gl_FragColor=vec4(rgb,1.);
      }`}));
  built.name='Cataclysm houses';
  const maskMesh=new T.Mesh(geo({position:[mask.pos,3],at:[mask.at,1]}),new T.ShaderMaterial({uniforms,colorWrite:false,depthWrite:false,depthTest:false,side:T.DoubleSide,
    stencilWrite:true,stencilRef:2,stencilWriteMask:2,stencilFuncMask:255,stencilFunc:T.AlwaysStencilFunc,stencilZPass:T.ReplaceStencilOp,
    vertexShader:'attribute float at;uniform float quakeTime;void main(){gl_Position=quakeTime<at?vec4(2.,2.,2.,1.):projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader:'void main(){gl_FragColor=vec4(0.);}'}));
  maskMesh.name='Cataclysm house masks';maskMesh.renderOrder=-999;
  const lines=new T.Mesh(geo({position:[crack.pos,3],side:[crack.side,2]}),new T.ShaderMaterial({uniforms,transparent:true,...veil,depthWrite:false,side:T.DoubleSide,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-6,
    vertexShader:'attribute vec2 side;uniform float quakeTime;varying float across;void main(){across=side.x;gl_Position=quakeTime<side.y?vec4(2.,2.,2.,1.):projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader:'varying float across;void main(){float a=abs(across);gl_FragColor=vec4(mix(vec3(.004,.003,.003),vec3(.05,.035,.03),smoothstep(.45,.9,a)),1.-smoothstep(.55,1.,a));}'}));
  lines.name='Cataclysm wall cracks';lines.renderOrder=3;
  const flying=litter(uniforms),pieces=chunkMesh(bits,uniforms,quakeShader+eventLight);
  for(const o of [built,maskMesh,lines,flying])o.frustumCulled=false;
  group.add(maskMesh,built,lines,flying,pieces,panels('lobby',{uniforms,light:quakeShader+eventLight,extra:CAFE}),falls({uniforms,light:quakeShader+eventLight,top:3.45,ground:(x,z)=>x>4.6&&x<12.2&&z>2.75&&z<3.5?.95:.0}));

  const {groups,rest}=await lift(root,idle);
  const pivots={};
  group.add(groups.lane);
  const pivot=(name,x,y,z)=>{const g=new T.Group();g.name='Cataclysm '+name;g.position.set(x,y,z);const inner=groups[name];inner.position.set(-x,-y,-z);g.add(inner);group.add(g);pivots[name]=g;return g;};
  pivot('sign',3.7,3.5,-.62);pivot('letterK',11.55,5.72,-.6);pivot('letterS',10.95,4.45,-.6);pivots.sign.add(pivots.letterK,pivots.letterS);
  pivots.letterK.position.sub(pivots.sign.position);pivots.letterS.position.sub(pivots.sign.position);pivot('boardA',-1.05,3.42,5.6);pivot('boardB',-1.0,3.42,1.7);pivot('shelterRoof',1.3,1.45,9.9);pivot('shelter',1.3,.02,9.9);pivot('sleigh',7.6,3.5,-5.7);
  // the emergency lamps: a small wired box with a hot core and its halo
  const lampBox=[],lampSide=[],lampAt=[];
  LAMPS.slice(0,6).forEach(([x,y,z],i)=>{
    const wall=i<4?[1,0,0,0,0,1]:[0,0,-1,1,0,0],R=new T.Vector3(...wall.slice(0,3)),O=new T.Vector3(...wall.slice(3)),base=new T.Vector3(i<4?x:.03,y,i<4?.03:z);
    const face=(w,h,d,k)=>{const c=base.clone().addScaledVector(O,d),q=(a,b)=>c.clone().addScaledVector(R,a*w).add(new T.Vector3(0,b*h,0));for(const [a,b] of [[-1,-1],[1,-1],[1,1],[-1,-1],[1,1],[-1,1]]){lampBox.push(...q(a,b).toArray());lampSide.push(a,b);lampAt.push(k);}};
    face(.075,.055,.085,1);face(.34,.34,.10,2);
  });
  const lampGeo=new T.BufferGeometry();lampGeo.setAttribute('position',new T.Float32BufferAttribute(lampBox,3));lampGeo.setAttribute('at',new T.Float32BufferAttribute(lampSide,2));lampGeo.setAttribute('kind',new T.Float32BufferAttribute(lampAt,1));
  const lamps=new T.Mesh(lampGeo,new T.ShaderMaterial({uniforms,transparent:true,depthWrite:false,side:T.DoubleSide,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneFactor,blendSrcAlpha:T.ZeroFactor,blendDstAlpha:T.OneFactor,
    vertexShader:'attribute vec2 at;attribute float kind;varying vec2 st;varying float k;void main(){st=at;k=kind;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader:'uniform float quakeRed;varying vec2 st;varying float k;void main(){float r=length(st);vec3 c=k<1.5?mix(vec3(3.,.11,.07),vec3(5.,.95,.62),(1.-smoothstep(.1,.9,length(st*vec2(.8,1.1))))):vec3(1.05,.045,.028)*pow(max(0.,1.-r),2.4);gl_FragColor=vec4(c*quakeRed,0.);}'}));
  lamps.name='Cataclysm lamps';lamps.frustumCulled=false;lamps.renderOrder=7;group.add(lamps);
  const shards=windows(uniforms);group.add(shards,groups.panes);
  // the whole panes go dull while the cracks run through them, not all at once in one frame
  const dull=[];for(const o of groups.panes.children){const m=o.material,u=m.uniforms;m.uniforms={};const c=m.clone();m.uniforms=u;c.uniforms={...u,alpha:{value:u.alpha.value}};o.material=c;dull.push([c.uniforms.alpha,m.uniforms.alpha]);}
  pivot('poster0',5.60,1.50,.07);pivot('poster1',9.72,1.50,.07);pivot('poster2',12.0,1.50,.07);
  pivot('baubles',8.7,2.06,3.86);HANG.forEach((x,i)=>pivot('hang'+i,x,2.97,.2));
  // The marquee hangs by its left arm. It stays in its own node, which fades and goes when the camera comes close.
  pivot('marquee',7.3,3.0,9.1);pivots.marquee.add(groups.marqueeTrim);groups.marqueeTrim.position.copy(groups.marquee.position);
  (root.getObjectByName('Marquee')||group).add(pivots.marquee);pivots.marquee.visible=false;
  const glows=root.getObjectByName('HaloMarquee'),back=new T.Matrix4().makeTranslation(-7.3,-3,-9.1);   // (points: they can't be lifted out, so they are turned along)
  if(glows)glows.matrixAutoUpdate=false;
  // parts that are already on their own
  const own=[],hold=(names,x,y,z)=>{
    const list=names.map(n=>root.getObjectByName(n)).filter(Boolean);if(!list.length)return null;
    const g=new T.Group();g.name='Cataclysm own';g.position.set(x,y,z);root.updateMatrixWorld(true);
    own.push({g,list:list.map(o=>({o,home:o.parent,index:o.parent.children.indexOf(o),m:o.matrix.clone()}))});
    return g;
  };
  const nut1=hold(['Dressing6994'],3.6,0,.32),nut2=hold(['Dressing6995'],7.36,0,.32),tree=hold(['Tree','Dressing6993'],9.55,.02,5.62);
  let out=false;
  for(const r of rest){r.far;await idle();}
  root.userData.citySwap=on=>{if(out)for(const r of rest)r.o.geometry=on?r.far:r.rest;};   // around each draw of City view
  // Take the loose things out of the still room, or give them back.
  function apart(on){
    if(on===out)return;out=on;pivots.marquee.visible=on;   // (it hangs in the marquee's own node, not in this group)
    if(on){
      for(const r of rest){r.o.userData.fullGeometry??=r.full;r.o.geometry=r.rest;}   // (City view and three-cut.js always work from the full one)
      for(const {g,list} of own){group.add(g);g.rotation.set(0,0,0);const home=g.userData.home??=g.position.clone();g.position.copy(home);g.updateMatrixWorld(true);for(const e of list)g.attach(e.o);}
    }else{
      for(const r of rest)r.o.geometry=r.full;
      if(glows){glows.matrix.identity();glows.matrixWorldNeedsUpdate=true;}
      for(const {g,list} of own){const home=g.userData.home;g.position.copy(home);g.rotation.set(0,0,0);g.updateMatrixWorld(true);for(const e of list){e.home.add(e.o);e.m.decompose(e.o.position,e.o.quaternion,e.o.scale);e.o.updateMatrix();}group.remove(g);}
    }
  }
  // (once there and back, so that everything knows its place; what was mounted stays mounted)
  const mounted=rest.map(r=>r.o.geometry);apart(true);apart(false);rest.forEach((r,i)=>{r.o.geometry=mounted[i];});
  return {group,apart,mask:maskMesh,fade:shards.fade,board:pivots.marquee,lane:groups.lane.children,swaps:rest.map(r=>[r.o,r.rest]),
    step(m){
      const t=m.t,wreck=m.wreck;
      group.visible=wreck;
      apart(wreck&&t>.5);
      if(!wreck)return;
      maskMesh.visible=pieces.visible=t>36;built.visible=t>20;
      const live=Math.min(1,m.shake),tremble=(k,a)=>a*live*Math.sin(t*k);
      const s=pivots.sign,q=settle(t,36.2,1.5,5.2),q2=settle(t,46.6,1.8,6);
      s.rotation.set(-.075*q-.06*q2+tremble(23,.004),0,-.030*q-.040*q2+tremble(17,.003));s.position.y=3.5-.05*q-.05*q2;
      // "almost about to fall": first one arm tears, then it drops again; every aftershock lets it swing and sink a little
      const sag=.052*settle(t,36.6,1.5,5.4)+.036*settle(t,46.9,1.3,5.),again=m.after,ring=again?again.strength*Math.exp(-again.s*.55)*Math.sin(again.s*4.4)*T.MathUtils.smoothstep(again.s,0,.35):0;
      pivots.marquee.rotation.set(.020*settle(t,36.6,1.5,5)+tremble(21,.004),0,-sag-.004*Math.min(5,again?again.n+Math.min(1,again.s):0)-.017*ring-.0022*Math.sin(t*.9)*Math.min(1,sag*20)+tremble(16,.004)-.006*m.sway*Math.sin(t*2.7)*(sag?0:1));
      pivots.marquee.position.y=3.0-.05*settle(t,36.6,1.6,6);
      if(glows){pivots.marquee.updateMatrix();glows.matrix.multiplyMatrices(pivots.marquee.matrix,back);glows.matrixWorldNeedsUpdate=true;}
      const k1=settle(t,38.3,1.1,5.6),fallS=Math.max(0,t-41.5);
      pivots.letterK.position.y=2.22-.62*Math.min(1.12,k1);pivots.letterK.rotation.z=-.95*k1+.05*Math.sin(t*1.9)*Math.exp(-Math.max(0,t-60)/40)*k1;
      pivots.letterS.position.y=.95-Math.min(1.05,2.6*fallS*fallS);pivots.letterS.rotation.z=-1.1*Math.min(1,fallS*1.7);
      const a=topple(t,38.1,1.5);pivots.boardA.rotation.set(0,.05*a,1.43*a+tremble(19,.012)*(1-a));pivots.boardA.position.y=3.42-.12*a;
      const b=settle(t,41.3,1.3,4.6);pivots.boardB.rotation.set(-.12*b+tremble(21,.01),0,.24*b);
      const c=topple(t,36.9,.75);pivots.shelterRoof.position.y=1.45-.80*c;pivots.shelterRoof.position.z=9.9+.10*c;pivots.shelterRoof.rotation.set(.17*c+tremble(27,.012)*(1-c),.05*c,-.17*c);
      pivots.shelter.scale.y=1-.50*c;pivots.shelter.rotation.set(0,0,-.34*c+tremble(25,.012)*(1-c));
      // what hangs begins to swing before anybody feels anything, and never quite stops afterwards
      const sw=m.sway*(.35+1.1*Math.min(1.2,m.shake+Math.max(0,.55-Math.abs(t-6)*.09)));
      pivots.baubles.rotation.set(.17*sw*Math.sin(t*3.05),0,.012*sw*Math.sin(t*2.1));

      const drop=topple(t,36.9,.7),drop2=topple(t,46.75,.7);
      HANG.forEach((x,i)=>{const g=pivots['hang'+i];g.rotation.set(.14*sw*Math.sin(t*3.6+i),0,(.26*sw)*Math.sin(t*(3.1+.13*i)+i*1.7));
        if(i===2){g.position.y=2.97-2.1*drop;g.position.z=.2+.75*drop;g.rotation.x-=1.35*drop;}
        if(i===5){g.position.y=2.97-2.1*drop2;g.position.z=.2+.55*drop2;g.rotation.x-=1.4*drop2;g.rotation.z+=.6*drop2;}
        if(i===4)g.rotation.z+=.55*settle(t,41.4,1.2,4.2);if(i===0)g.rotation.z-=.4*settle(t,36.7,1.2,4.4);});
      {const k=1-ease(t,18.25,19.7);groups.panes.visible=k>0;for(const [a,b] of dull)a.value=b.value*k;}
      // one nail left: the posters swing round it and stay crooked
      pivots.poster0.rotation.z=-.30*settle(t,36.7,1.5,5.2);pivots.poster1.rotation.z=.21*settle(t,41.3,1.5,5.6);pivots.poster2.rotation.z=-.52*settle(t,46.8,1.3,4.8);
      // Santa doesn't wait for the end: the page flies him and the reindeer, the sleigh keeps up with them (stage pixels)
      const [sx,sy]=flight(t);pivots.sleigh.position.set(7.6+sx/120,3.5-sy/73.485,-5.7-sx/120);pivots.sleigh.rotation.z=-.16*ease(t,20,22);pivots.sleigh.visible=sy>-900;
      if(nut1)nut1.rotation.set(tremble(15,.03),0,-.075*settle(t,36.5,1.2,4.4)+tremble(12,.03));
      if(nut2){
        const f=topple(t,41.6,1.25),roll=ease(t,42.9,45.2);
        nut2.rotation.set(0,.20*f,-1.535*f+tremble(13,.03)*(1-f));nut2.position.set(7.36+.25*f+.35*roll,.30*f,.32+.55*f+.35*roll);
      }
      if(tree){const f=topple(t,46.8,1.7);tree.rotation.set(-.36*f+tremble(9,.018)*(1-f),0,.98*f+tremble(7,.02)*(1-f));tree.position.set(9.55+.35*f,.02+.10*f,5.62+.12*f);}
    }};
}
