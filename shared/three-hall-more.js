// The second round of damage in the auditorium (queue 141, owner 24 Dec 2026: "the cinema needs way more destruction"), and the
// coarse map of everything that has come down, which the room's light asks for shadows (three-cataclysm.js, hallShader).
// 1 hole to the outside, 2 the first hole (three-hall-quake.js), 3 and 4 the screen wall left and right, 5 the edge of the torn
// ceiling, 6 roof beams, 7 a crack through the floor, 8 the hallway. Times from 1000 on count from the hallway's own collapse.
import * as T from 'three';
import {VOLUME} from './three-cataclysm.js';

const BRICK=[.21,.088,.056],PLASTER=[.47,.42,.36],WOOD=[.25,.155,.085],STEEL=[.20,.215,.235],RUST=[.19,.085,.045],TAR=[.045,.045,.050],SNOW=[.55,.60,.70],WOOL=[.50,.33,.065],VELVET=[.30,.012,.018],TILE=[.42,.40,.37],DARK=[.030,.030,.034],CABLE=[.035,.035,.040],CARPET=[.20,.010,.014];
export const A=36.4,B=41.3,C=46.8,HALLWAY=1000;

export function more(K){
  const {box,beam,hole,rubble,split,span,rnd,quad,tri,ragged}=K;
  const cable=(pts,at,r=.013,color=CABLE)=>{const c=new T.CatmullRomCurve3(pts.map(p=>new T.Vector3(...p))),n=Math.max(8,Math.round(c.getLength()*7));for(let i=0;i<n;i++)beam(c.getPoint(i/n).toArray(),c.getPoint((i+1)/n).toArray(),r,color,.7,{at,base:99});};
  // a lattice girder: two chords, posts and diagonals
  const truss=(a,b,h,color,at,n=9)=>{
    const p=new T.Vector3(...a),q=new T.Vector3(...b),d=q.clone().sub(p),side=new T.Vector3(-d.z,0,d.x).normalize(),up=side.clone().cross(d).normalize().multiplyScalar(h),P=(k,u)=>p.clone().addScaledVector(d,k).addScaledVector(up,u).toArray();
    for(const u of [0,1])for(const s of [-1,1]){const o=side.clone().multiplyScalar(.05*s),v=x=>[x[0]+o.x,x[1],x[2]+o.z];for(let i=0;i<n;i++)beam(v(P(i/n,u)),v(P((i+1)/n,u)),.028,color,.8,{at,base:99});}
    for(let i=0;i<=n;i++){beam(P(i/n,0),P(i/n,1),.020,color,.75,{at,base:99});if(i<n)beam(P((i+(i%2))/n,0),P((i+1-(i%2))/n,1),.018,color.map(k=>k*.9),.75,{at,base:99});}
  };
  const side=(z,y)=>[.05,y,z],front=(x,y)=>[x,y,.045];
  // broken bricks behind an opening
  const bricks=(put,u0,u1,v0,v1)=>{for(let v=v0,r=0;v<v1;v+=.155,r++)for(let u=u0-(r%2)*.16;u<u1;u+=.325){const c=span(.55,1.15);if(rnd()<.05)continue;const p=put(u,v),q=put(Math.min(u+.31,u1),v+.142);quad(p,put(Math.min(u+.31,u1),v),q,put(u,v+.142),BRICK.map(k=>k*c),.8);}};

  // --- 1: through the side wall, to the night outside ---
  K.stage=B+.25;
  hole([[10.85,3.75],[11.5,3.25],[12.4,3.20],[13.05,3.7],[13.22,4.7],[13.1,5.8],[12.5,6.45],[11.6,6.40],[10.95,5.7],[10.75,4.6]],side,[-1,0,0],.34,BRICK,B,.17,{ground:1.75,skin:[.17,.018,.022],fling:1.1,step:.2});
  // what is out there: the neighbor's snowy roof, a chimney, the sky
  // (drawn only where the hole is: see `outside` in three-hall-quake.js)
  // broken laths, wires and a rebar in the opening, snow that has blown in on the edge
  for(const z of [11.35,12.75]){beam([-.14,6.6,z],[-.10,z>12?5.1:5.6,z+.05],.036,WOOD,.8);beam([-.14,3.0,z],[-.12,z>12?3.75:4.2,z-.04],.036,WOOD,.8);}
  beam([-.2,3.55,10.9],[.35,3.35,11.9],.018,RUST,.9);beam([-.2,5.9,13.1],[.42,5.45,12.75],.018,RUST,.9);
  for(let i=0;i<26;i++){const z=span(11.2,12.9);box([span(-.32,.02),3.27+Math.abs(z-12)*.18+span(0,.05),z],[span(.07,.16),span(.025,.06),span(.08,.2)],SNOW,1.,{yaw:rnd()*6});}
  K.stage=0;
  const D=B+.75;
  // the pieces lie on the last rows at the wall and in front of them
  for(const [x,y,z,a,c,yaw,tip,lean] of [[1.05,2.42,12.0,.70,.50,.5,.24,-.20],[.72,2.30,11.2,.46,.36,1.1,-.3,.16],[1.95,2.22,12.55,.44,.34,-.5,.2,.26]]){box([x,y,z],[a,.06,c],BRICK.map(k=>k*1.1),.9,{yaw,tip,lean,at:D,base:99});box([x,y+.07,z],[a*.96,.016,c*.94],[.17,.018,.022],.9,{yaw,tip,lean,at:D,base:99});}
  rubble([.85,1.95,11.9],[.80,1.05],.38,110,D-.1,[BRICK,BRICK,PLASTER,BRICK]);rubble([1.7,1.95,12.9],[.45,.5],.18,36,D,[BRICK,PLASTER]);
  for(let i=0;i<34;i++)box([span(.2,1.9),2.10+span(0,.22),span(11.,13.)],[span(.05,.14),span(.015,.035),span(.05,.14)],SNOW,1.,{yaw:rnd()*6,at:D+1+rnd()*6,base:1.9});   // snow settles on it

  // --- 3: the screen wall left of the curtain, down to studs and brick ---
  K.stage=C-.3;
  hole([[.55,4.1],[1.2,3.45],[2.0,3.55],[2.62,4.2],[2.70,5.3],[2.3,6.2],[1.5,6.42],[.8,6.1],[.45,5.2]],front,[0,0,-1],.12,PLASTER,C-.6,.16,{ground:.34,skin:[.17,.012,.018],fling:.9,step:.2});
  bricks((u,v)=>[u,v,-.40],.3,2.75,3.3,6.45);quad([.3,3.3,-.41],[2.75,3.3,-.41],[2.75,6.5,-.41],[.3,6.5,-.41],[.07,.06,.055],.5);
  for(const x of [.85,1.62,2.35])box([x,x===1.62?5.7:4.9,-.16],[.036,x===1.62?.95:1.75,.06],WOOD.map(k=>k*span(.8,1.2)),.7);
  beam([.3,5.05,-.14],[2.9,5.15,-.14],.032,WOOD,.7);beam([1.62,4.75,-.14],[1.95,3.85,.32],.036,WOOD,.8);
  for(let i=0;i<54;i++)box([[.62,1.2,2.1][i%3]+span(-.22,.22),[4.4,6.0,4.3][i%3]+span(-.28,.28),-.20+span(-.08,.14)],[span(.05,.12),span(.05,.12),span(.04,.09)],WOOL.map(v=>v*span(.6,1.2)),.75,{yaw:rnd()*6,tip:rnd()*6});
  K.stage=0;
  rubble([1.35,.34,.62],[1.05,.42],.34,90,C-.1,[PLASTER,PLASTER,BRICK,WOOD]);
  for(const [x,y,z,a,c,yaw,tip,lean] of [[1.0,.72,.62,.52,.34,.3,.55,.1],[2.05,.60,.70,.40,.30,-.5,.45,-.2]]){box([x,y,z],[a,.03,c],PLASTER,.9,{yaw,tip,lean,at:C,base:99});box([x,y+.036,z+.01],[a,.01,c],[.17,.012,.018],.9,{yaw,tip,lean,at:C,base:99});}

  // --- 4: the screen wall far right ---
  K.stage=A+.9;
  hole([[16.15,4.15],[16.7,3.75],[17.12,4.0],[17.2,5.0],[17.15,6.0],[16.8,6.45],[16.25,6.2],[16.02,5.2]],front,[0,0,-1],.12,PLASTER,A+.6,.13,{ground:.34,skin:[.17,.012,.018],fling:.9,step:.18});
  bricks((u,v)=>[u,v,-.36],15.8,17.08,3.6,6.45);quad([15.8,3.6,-.37],[17.1,3.6,-.37],[17.1,6.5,-.37],[15.8,6.5,-.37],[.07,.06,.055],.5);
  for(const x of [16.4,17.05])beam([x,3.6,-.2],[x+.03,6.6,-.2],.035,STEEL,.7);beam([16.1,4.5,-.18],[17.35,5.9,-.18],.028,STEEL,.7);
  K.stage=0;
  rubble([17.0,.34,.45],[.42,.34],.22,40,A+1.2,[PLASTER,BRICK,PLASTER]);

  // --- 5: what is left of the ceiling along both walls ---
  // One ragged stub without gaps: its depth wanders, bites are missing, here and there a slab sags or a joist sticks out.
  const edge=(along,depth,at0,n)=>{   // along(k, inwards, y): a point; depth: how far the stub reaches in
    const h=i=>{const x=Math.sin(i*12.9898+n)*43758.5453;return x-Math.floor(x);},soft=x=>{const i=Math.floor(x),f=x-i;return h(i)+(h(i+1)-h(i))*f*f*(3-2*f);};
    const D=[],Y=[];for(let i=0;i<=n;i++){const k=i/n,w=.62*soft(i*.13)+.38*soft(i*.41+50);D.push(Math.max(.03,depth(k)*(1.75*w-.28)*(1+span(-.13,.13))));Y.push(6.80-.16*D[i]*soft(i*.21+90)*2);}
    for(let i=0;i<n;i++){const a=i/n,b=(i+1)/n,t=at0(a),snow=soft(i*.17+20)>.24;
      // from the wall inwards: roofing with its snow, a lip of snow over the break, then plaster, lath and dark
      quad(along(a,-.05,6.86),along(b,-.05,6.86),along(b,D[i+1],Y[i+1]),along(a,D[i],Y[i]),snow?SNOW.map(c=>c*span(.56,.74)):[.13,.13,.145].map(c=>c*span(.8,1.4)),1.,t,100);
      if(snow&&D[i]>.12)quad(along(a,D[i]*.45,Y[i]+.055),along(b,D[i+1]*.45,Y[i+1]+.055),along(b,D[i+1]*.97,Y[i+1]+.018),along(a,D[i]*.97,Y[i]+.018),SNOW.map(c=>c*span(.8,.95)),1.,t,100);
      quad(along(a,D[i],Y[i]),along(b,D[i+1],Y[i+1]),along(b,D[i+1]-.02,Y[i+1]-.055),along(a,D[i]-.02,Y[i]-.055),PLASTER.map(c=>c*span(.6,1.)),.8,t,100);
      quad(along(a,D[i]-.05,Y[i]-.055),along(b,D[i+1]-.05,Y[i+1]-.055),along(b,D[i+1]-.07,Y[i+1]-.16),along(a,D[i]-.07,Y[i]-.16),WOOD.map(c=>c*span(.4,.9)),.5,t,100);
      if(D[i]>.14&&rnd()<.15){const l=span(.12,.55);beam(along(a,-.05,Y[i]-.10),along(a+span(-.003,.003),D[i]+l,Y[i]-.10-l*span(.1,.8)),span(.020,.036),rnd()<.55?WOOD:STEEL,.85,{at:t,base:99});}
      if(D[i]>.12&&rnd()<.10){const l=span(.35,1.25),r=D[i]*.9;cable([along(a,r,Y[i]-.1),along(a+.003,r+.05,Y[i]-l*.6),along(a+span(-.008,.008),r+span(-.05,.12),Y[i]-l)],t);}
    }
  };
  edge((k,r,y)=>[Math.max(.0,r),y,14.8*k+.05],k=>k>.42&&k<.66?1.0:k>.72&&k<.9?.95:.42,k=>(k>.7?B+.2:A+.3)+(k*7.3%1)*.5,104);
  edge((k,r,y)=>[17.4*k+.05,y,Math.max(.0,r)],k=>k>.27&&k<.80?.20:k>=.80?.85:.62,k=>(k>.8?A+.9:C-.4)+(k*7.3%1)*.4,122);
  // loops of cable from hook to hook along the walls
  for(const [z0,z1,l] of [[1.9,4.6,.9],[4.4,6.6,1.3],[9.4,11.0,1.0],[12.8,14.4,.8]])cable([[.22,6.6,z0],[.34,6.6-l*.8,z0+(z1-z0)*.3],[.36,6.6-l,z0+(z1-z0)*.55],[.22,6.6,z1]],A+.6);
  cable([[14.3,6.6,.22],[14.8,5.5,.36],[15.5,5.2,.40],[16.1,6.55,.22]],A+1);cable([[.5,6.6,.2],[1.3,5.9,.36],[2.2,5.7,.36],[2.9,6.5,.2]],C-.2);

  // --- 6: roof girders: one leans against the corner, one lies before the front row on the right ---
  truss([16.35,6.30,.10],[15.35,.60,4.55],.42,RUST,A+.75,12);truss([14.35,.46,1.25],[17.25,.95,3.75],.36,STEEL,C+.1,8);
  beam([16.2,.45,4.9],[17.3,2.6,2.2],.055,WOOD,.85,{at:A+.9,base:99});beam([15.0,.40,4.2],[17.4,.48,4.95],.05,WOOD,.85,{at:A+1,base:99});
  rubble([16.35,.34,4.25],[.95,.62],.30,90,A+1.1,[PLASTER,TILE,WOOD,BRICK]);rubble([15.2,.34,2.0],[.55,.4],.16,30,C+.3,[PLASTER,TILE]);
  // roofing with its snow, folded over the girder
  for(const [x,y,z,a,c,yaw,tip,lean] of [[15.75,.78,4.55,.42,.32,-.3,.24,.20]]){box([x,y,z],[a,.022,c],TAR,.9,{yaw,tip,lean,at:A+.95,base:99});box([x+.02,y+.03,z+.02],[a*.8,.014,c*.75],SNOW,1.,{yaw,tip,lean,at:A+.95,base:99});}

  // --- 7: a crack through the floor before the first row, narrow where people walk over it ---
  K.stage=0;
  const y=.334,line=[];let z=3.70;for(let x=2.4;x<17.05;x+=.17){z+=span(-.085,.085)+(3.70-z)*.14;const walk=Math.exp(-(((x-3.4)/.55)**2))+Math.exp(-(((x-13.1)/.6)**2)),w=(.58+.17*Math.sin(x*1.3)+span(-.09,.09))*Math.min(1,(x-2.2)/1.2,(17.15-x)/1.3)*(1-.68*Math.min(1,walk));line.push([x,z,Math.max(.02,w)]);}
  for(let i=0;i<line.length-1;i++){const [x0,z0,w0]=line[i],[x1,z1,w1]=line[i+1],t=B+.1+i*.018;
    K.cut([[x0,y,z0-w0/2],[x1,y,z1-w1/2],[x1,y,z1+w1/2],[x0,y,z0+w0/2]],t);
    // its far side, layer by layer: carpet, boards, concrete, dark
    let a=0;for(const [d,c,s] of [[.014,CARPET.map(k=>k*.8),1.],[.034,WOOD,.75],[.062,[.20,.19,.18],.5],[.44,[.007,.006,.006],.05]]){quad([x0,y-a,z0-w0/2],[x1,y-a,z1-w1/2],[x1,y-d,z1-w1/2],[x0,y-d,z0-w0/2],c.map(k=>k*span(.8,1.15)),s,t,100);a=d;}
    // the edges have come up a little
    if(w0>.12){const l=span(.02,.07);quad([x0,y+.004,z0+w0/2+.12],[x1,y+.004,z1+w1/2+.12],[x1,y+l,z1+w1/2],[x0,y+l,z0+w0/2],CARPET.map(k=>k*span(.8,1.1)),.95,t,100);quad([x0,y+l,z0+w0/2],[x1,y+l,z1+w1/2],[x1,y-.1,z1+w1/2],[x0,y-.1,z0+w0/2],[.16,.13,.11],.5,t,100);}
  }
  for(const [i,d,l] of [[14,-1.15,1.1],[38,1.0,.8],[52,-1.0,1.2],[70,.9,.6]])split((u,v)=>[u,.332,v],[0,1,0],[line[i][0],line[i][1]],d,l,.035,B+.6,1);
  rubble([5.4,.34,4.7],[.5,.22],.09,16,B+.7,[TILE,WOOD]);

  // --- ceiling tiles on the floor, in the aisles and between the rows; loose boards ---
  for(let i=0;i<46;i++){const where=i%4,x=where===0?span(3.1,3.75):where===1?span(4.4,13.6):where===2?span(5,14.6):span(12.8,13.4),zz=where===0||where===3?span(5.9,13.6):where===1?span(3.75,5.35):span(.8,2.4),g=zz<5.6?.336:.60+.38*(zz>5.9)+.1089*Math.max(0,Math.floor((zz-5.9)/.7)),half=rnd()<.4?.5:1;
    box([x,g+span(.02,.05),zz],[.17*half,.012,.17],TILE.map(k=>k*span(.7,1.1)),.9,{yaw:rnd()*6,tip:span(-.12,.12),lean:span(-.12,.12),at:[A,B,C][i%3]+.4+rnd()*1.2,base:99});}
  for(const [x,zz,yaw,l] of [[6.3,4.9,.3,.55],[10.9,1.2,-.8,.6],[8.0,5.1,1.2,.4],[12.4,3.9,.5,.5]])box([x,.37,zz],[l,.018,.055],WOOD.map(k=>k*span(.8,1.2)),.9,{yaw,at:B+.5,base:99});

  // --- 8: the hallway, once the camera has come through it ---
  const E=HALLWAY;K.stage=E+.35;
  hole([[16.3,.95],[17.1,.72],[18.2,.80],[19.0,1.15],[19.1,1.95],[18.5,2.50],[17.2,2.55],[16.4,2.15]],(u,v)=>[.392,v,u],[-1,0,0],.10,PLASTER,E+.1,.13,{ground:.02,skin:[.20,.016,.020],fling:1.2,step:.17});
  bricks((u,v)=>[.10,v,u],15.3,20.9,.6,2.36);quad([.09,.4,15.2],[.09,.4,21.0],[.09,2.50,21.0],[.09,2.50,15.2],[.07,.06,.055],.5);   // (longer than the hole: a flight looks along it)
  for(const u of [16.9,18.3])box([.16,1.7,u],[.05,.98,.034],WOOD,.7);
  K.stage=0;
  // the ceiling lies in it: slabs, joists, plaster up to the doors
  for(const [x,y0,zz,a,c,yaw,tip,lean] of [[1.35,.95,15.75,.78,.60,.2,.42,.10],[1.75,.62,16.75,.72,.62,-.3,-.30,-.24],[.95,.80,17.45,.55,.66,.4,.28,.34],[1.65,.52,18.35,.66,.52,.1,-.20,.22],[1.15,1.35,15.35,.62,.34,-.2,.95,.06],[1.9,.35,19.4,.46,.42,.8,.16,-.12],[1.9,1.15,15.3,.46,.30,.3,1.15,-.12]]){
    // (it has turned over: painted side up, its laths below)
    box([x,y0,zz],[a,.035,c],WOOD.map(k=>k*.7),.7,{yaw,tip,lean,at:E+.25,base:99});box([x,y0+.055,zz],[a*.98,.022,c*.96],PLASTER.map(k=>k*span(.8,1.1)),.95,{yaw,tip,lean,at:E+.25,base:99});}
  for(const [a,b] of [[[.5,2.35,15.3],[2.2,.35,16.6]],[[2.35,2.1,15.4],[.7,.5,17.2]],[[.45,2.3,17.0],[2.1,.30,18.6]],[[.6,1.9,18.8],[1.9,.22,19.9]],[[2.42,1.95,15.5],[2.20,.30,17.5]]])beam(a,b,.055,WOOD.map(k=>k*span(.8,1.2)),.9,{at:E+.32,base:99});
  truss([.55,2.42,16.0],[2.30,.55,18.0],.26,STEEL,E+.30,7);
  rubble([1.4,.0,15.65],[1.02,.68],1.15,240,E+.2,[PLASTER,PLASTER,BRICK,PLASTER]);rubble([1.35,.0,17.1],[.95,.95],.52,150,E+.3,[PLASTER,BRICK,PLASTER,WOOD]);rubble([1.45,.0,18.6],[.85,.85],.30,90,E+.4,[PLASTER,TILE,BRICK]);rubble([1.4,.0,20.0],[.7,.6],.12,36,E+.55,[PLASTER,TILE]);
  cable([[.45,2.55,16.3],[1.0,1.7,16.5],[1.25,1.15,16.7]],E+.3);cable([[.45,2.55,18.6],[.9,1.6,18.5],[1.0,.9,18.7]],E+.3);
}

// What is seen through the hole: the neighbor's snowy roof, chimneys, the edge of the street's glow.
export function outside(K){
  const {quad,box}=K;
  quad([-9,2.25,2],[-.36,2.25,2],[-.36,2.25,16],[-9,2.25,16],[.42,.47,.56],2.4);quad([-.36,2.25,9],[-.36,2.25,14.5],[-.36,3.05,14.5],[-.36,3.05,9],[.10,.05,.04],2.1);
  box([-2.7,2.75,9.6],[.30,.58,.28],[.13,.065,.05],2.2);box([-2.7,3.38,9.6],[.36,.06,.34],[.50,.55,.64],2.4);box([-1.7,2.36,10.7],[.55,.13,.38],[.50,.55,.64],2.3,{yaw:.3});box([-4.6,2.6,11.2],[.28,.40,.28],[.12,.06,.05],2.2);
}

// The hanging air duct: a mesh of its own, because it sways.
export function duct(K){
  const {quad,beam,span,rnd}=K,path=new T.CatmullRomCurve3([[1.05,6.95,5.05],[1.12,6.45,4.90],[1.36,5.80,4.62],[1.72,5.15,4.25],[2.02,4.62,3.92]].map(p=>new T.Vector3(...p))),n=16,m=22,r=.30;
  const up=new T.Vector3(0,0,1),ring=k=>{const c=path.getPoint(k),d=path.getTangent(k),a=new T.Vector3().crossVectors(d,up).normalize(),b=new T.Vector3().crossVectors(d,a),dent=1-.30*Math.exp(-(((k-.46)/.07)**2));return Array.from({length:n},(_,i)=>{const w=i/n*6.283,q=r*(1+(Math.round(k*m)%2?.035:0));return c.clone().addScaledVector(a,Math.cos(w)*q*dent).addScaledVector(b,Math.sin(w)*q*(2-dent)).toArray();});};
  let last=ring(0);for(let j=1;j<=m;j++){const next=ring(j/m);for(let i=0;i<n;i++){const k=(i+1)%n;quad(last[i],last[k],next[k],next[i],STEEL.map(c=>c*1.55*span(.92,1.06)),.9);}last=next;}
  // torn open at its end, dark inside
  const c=path.getPoint(1),d=path.getTangent(1);for(let i=0;i<n;i++){const k=(i+1)%n,p=last[i],q=last[k],o=span(.02,.13),f=v=>[v[0]+d.x*o+(v[0]-c.x)*.25,v[1]+d.y*o+(v[1]-c.y)*.25,v[2]+d.z*o+(v[2]-c.z)*.25];quad(p,q,f(q),f(p),STEEL.map(c2=>c2*1.2),.8);K.tri(p,q,[c.x-d.x*.5,c.y-d.y*.5,c.z-d.z*.5],[.018,.018,.020],.2);}
  for(const k of [.18,.62])beam([path.getPoint(k).x-.1,path.getPoint(k).y+.34,path.getPoint(k).z],[path.getPoint(k).x+.05,path.getPoint(k).y+.95,path.getPoint(k).z+.1],.010,CABLE,.7);
  return [1.05,6.95,5.05];
}

// ---- the coarse map: how full each cell is, one channel per round of damage (A, B, C, hallway) ----
export async function volume(kits,idle){
  const {at,size,n:[X,Y,Z]}=VOLUME,sum=new Float32Array(X*Y*Z*4),cell=size.map((s,i)=>s/VOLUME.n[i]);
  let work=0;
  for(const {kit,when} of kits)for(let t=0;t<kit.pos.length;t+=9){
    if(!(++work&63))await idle();
    const start=when??kit.more[t+1];if(when===undefined&&!start)continue;
    const ch=start>=1000?3:start<B-.5?0:start<C-1?1:2,p=kit.pos,a=[p[t],p[t+1],p[t+2]],u=[p[t+3]-a[0],p[t+4]-a[1],p[t+5]-a[2]],v=[p[t+6]-a[0],p[t+7]-a[1],p[t+8]-a[2]];
    if(a[0]<-.25||a[1]<.02)continue;   // (what stands behind the walls throws no shadow into the room)
    const l=Math.max(Math.hypot(...u),Math.hypot(...v)),m=Math.max(1,Math.ceil(l/.13)),area=Math.hypot(u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0])/2,share=area/(m*m)/(cell[0]*cell[1])*.55;
    for(let i=0;i<m;i++)for(let j=0;j<m;j++){let f=(i+.33)/m,g=(j+.33)/m;if(f+g>1){f=1-f;g=1-g;}
      const c=[0,1,2].map(k=>Math.floor((a[k]+u[k]*f+v[k]*g-at[k])/cell[k]));if(c[0]<0||c[1]<0||c[2]<0||c[0]>=X||c[1]>=Y||c[2]>=Z)continue;
      sum[(c[2]*Y*X+c[1]*X+c[0])*4+ch]+=share;}
  }
  // softened a little, so that no cell edge shows
  const out=new Uint8Array(sum.length),I=(x,y,z)=>(z*Y*X+y*X+x)*4;
  for(let z=0;z<Z;z++){await idle();for(let y=0;y<Y;y++)for(let x=0;x<X;x++)for(let c=0;c<4;c++){
    let s=Math.min(1.4,sum[I(x,y,z)+c])*2,w=2;
    for(const [i,j,k] of [[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]]){const a=x+i,b=y+j,d=z+k;w+=.62;if(a<0||b<0||d<0||a>=X||b>=Y||d>=Z)continue;s+=Math.min(1.4,sum[I(a,b,d)+c])*.62;}
    out[I(x,y,z)+c]=Math.min(255,Math.round(s/w*255));}}
  const map=new T.Data3DTexture(out,X,Y,Z);map.format=T.RGBAFormat;map.minFilter=map.magFilter=T.LinearFilter;map.unpackAlignment=1;map.needsUpdate=true;
  return map;
}
