// Dust on everything (queue 145, owner 24 Dec 2026: "more dusty looking overall area, not like smoke, but just dust over surfaces";
// draft C, "Ceiling Collapse"): pale plaster lies on whatever faces up, trodden away where people walk, and broken ceiling panels lie
// in it. The dust itself is part of the rooms' light (`powder` in three-cataclysm.js). Here: the picture it reads, one per room
// (layer 0 = seen from above, how thick it lies; layer 1 = its grain, repeated), and the panels.
import * as T from 'three';
import {GROUND} from './three-cataclysm.js';

const N=1024;
// Where people walk (measured in the page, 24 Dec 2026): how wide, how worn, the line.
const PATHS={
  lobby:[[.30,1,[[9.5,10],[9.5,9.3],[9.4,7.9],[8.6,7.4],[6.4,7.3],[5.1,6.9],[4.9,5.6],[4.5,4.8],[3.95,4.],[3.85,2.8],[4.1,1.8],[5,1.25],[6.2,1.2],[8.3,1.3],[9.3,1.2]]],
    [.24,.75,[[9.5,7.5],[11.2,7.2],[12.2,6.4],[12.3,5.7]]],[.24,.75,[[4.1,1.6],[2.8,1.4],[1.7,1.5]]],[.18,.8,[[8.3,1.2],[8.3,.2]]],[.22,.8,[[9.3,1.2],[11.2,1.2],[11.2,.2]]],
    [.2,.5,[[11.2,1.25],[12.7,1.5]]],[.18,.8,[[5,1.2],[5.3,.3]]],[.26,.75,[[-.8,9.85],[4,9.9],[9.5,9.95],[13.4,10.05]]]],
  hall:[[.30,1,[[.1,1.65],[1,1.95],[1.75,2.36],[3.2,2.42],[3.475,3],[3.475,8]]],[.24,.8,[[3.475,8],[3.475,14.3]]],[.28,1,[[1.65,4.15],[3.475,4.15],[9,4.15],[15.15,4.15]]],[.24,.75,[[15.15,4.15],[15.15,14.3]]],[.22,.7,[[1.65,5.1],[1.65,4.15]]]]
};
const SEATS=[.8,1.6,2.4,4.5,5.3,6.1,6.9,7.7,8.5,9.3,10.1,10.9,11.7,12.5,13.3,14.1,16.1,16.9],ROWS=[2.9,5.9,7.3,8.7,10.1,11.5,12.9,14.3];
const ss=(a,b,x)=>{const k=Math.min(1,Math.max(0,(x-a)/(b-a)));return k*k*(3-2*k);};
const inside=(x,z,x0,x1,z0,z1,soft)=>ss(x0-soft,x0+soft,x)*(1-ss(x1-soft,x1+soft,x))*ss(z0-soft,z0+soft,z)*(1-ss(z1-soft,z1+soft,z));
// how much lies there before anybody has walked through it, 0-1
const LIES={
  lobby(x,z){
    const house=x>0&&x<13.06&&z>0&&z<9.02?1:0,wet=x<2.93&&z>2.98;   // (the restroom is under water)
    return Math.max(house&&!wet?1:0,.92*inside(x,z,-.6,13.35,9.,10.42,.16));
  },
  hall(x,z){
    if(z>14.9)return x<2.6?1:0;
    for(const v of ROWS)if(z>v-.27&&z<v+.33)for(const u of SEATS)if(Math.abs(x-u)<.31)return z<v+.17&&Math.abs(x-u)<.24?.20:1;   // (people keep their cushions clean)
    return 1;
  }
};

function random(seed){return ()=>{seed=(seed*16807)%2147483647;return seed/2147483647;};}
function field(size,rnd){   // smooth noise that repeats after `size` cells
  const g=new Float32Array(size*size).map(()=>rnd());
  return (x,y)=>{const i=Math.floor(x),j=Math.floor(y);let f=x-i,h=y-j;f=f*f*(3-2*f);h=h*h*(3-2*h);const a=((i%size)+size)%size,b=(a+1)%size,c=((j%size)+size)%size*size,d=((j+1)%size+size)%size*size;return (g[c+a]*(1-f)+g[c+b]*f)*(1-h)+(g[d+a]*(1-f)+g[d+b]*f)*h;};
}
let grain=null;
async function grains(idle){   // (the same for both rooms)
  if(grain)return grain;
  const rnd=random(9001),high=new Float32Array(N*N),tone=new Float32Array(N*N).fill(.5),a=field(16,rnd),b=field(64,rnd),c=field(256,rnd);
  for(let y=0;y<N;y++){if(!(y&31))await idle();for(let x=0;x<N;x++){const v=.50*a(x/64,y/64)+.30*b(x/16,y/16)+.20*c(x/4,y/4);high[y*N+x]=.52*v+.12;tone[y*N+x]=.34+.32*c(x/4+77.3,y/4+31.7)+.12*(rnd()-.5);}}
  // crumbs, from sand up to the size of a thumb: each a rough little stone of its own tone
  for(let i=0;i<5200;i++){
    if(!(i&127))await idle();
    const big=rnd()**7,r=2.2+26*big,X=rnd()*N,Y=rnd()*N,w=rnd()*6.283,s=.62+.38*rnd(),cs=Math.cos(w),sn=Math.sin(w),t=.42+.5*rnd(),k=[0,0,0,0].map(()=>rnd()*6.283),R=Math.ceil(r*1.3);
    for(let y=-R;y<=R;y++)for(let x=-R;x<=R;x++){
      const u=(x*cs+y*sn)/r,v=(y*cs-x*sn)/(r*s),q=Math.atan2(v,u),d=Math.hypot(u,v)*(1+.14*Math.sin(q*3+k[0])+.10*Math.sin(q*5+k[1]));if(d>=1)continue;
      const o=((Math.floor(Y)+y)%N+N)%N*N+((Math.floor(X)+x)%N+N)%N,h=.34+(.20+.42*big)*Math.min(1,(1-d)*2.4)*(1+.35*(u*Math.cos(k[2])+v*Math.sin(k[2])));
      if(h>high[o]){high[o]=h;tone[o]=t;}
    }
  }
  const out=new Uint8Array(N*N*4);
  for(let y=0;y<N;y++){if(!(y&31))await idle();for(let x=0;x<N;x++){const o=y*N+x,dx=high[y*N+(x+1)%N]-high[y*N+(x+N-1)%N],dz=high[(y+1)%N*N+x]-high[(y+N-1)%N*N+x];
    out[o*4]=Math.max(0,Math.min(255,128-dx*560));out[o*4+1]=Math.max(0,Math.min(255,128-dz*560));out[o*4+2]=Math.min(255,high[o]*255);out[o*4+3]=Math.min(255,tone[o]*255);}}
  return grain=out;
}
// The picture for one room. slabs: what lies in it and shades the dust around.
export async function dustMap(room,slabs,idle){
  const rnd=random(room==='hall'?611:417),[X0,Z0,W,D]=GROUND[room],px=N/W,pz=N/D,lie=new Float32Array(N*N),shade=new Float32Array(N*N).fill(1),left=new Float32Array(N*N).fill(1),big=field(32,rnd),mid=field(64,rnd);
  for(let y=0;y<N;y++){if(!(y&31))await idle();for(let x=0;x<N;x++){const u=X0+(x+.5)/px,v=Z0+(y+.5)/pz,l=LIES[room](u,v);lie[y*N+x]=l&&l*(.80+.34*(.6*big(u*.9+3,v*.9+5)+.4*mid(u*3.1,v*3.1)));}}
  // the paths: one scuffed lane (`left` = how much of the dust is left there), with fainter prints beside it. Never single dark spots.
  const dab=(u,v,ru,rv,w,k)=>{
    const c=Math.cos(w),s=Math.sin(w),R=Math.max(ru,rv);
    for(let y=Math.max(0,Math.floor((v-R-Z0)*pz));y<=Math.min(N-1,(v+R-Z0)*pz);y++)for(let x=Math.max(0,Math.floor((u-R-X0)*px));x<=Math.min(N-1,(u+R-X0)*px);x++){
      const a=X0+(x+.5)/px-u,b=Z0+(y+.5)/pz-v,d=Math.hypot((a*c+b*s)/ru,(b*c-a*s)/rv);if(d<1)left[y*N+x]*=1-k*(1-ss(.35,1,d));}
  };
  for(const [wide,worn,line] of PATHS[room]){
    const at=[];for(let i=0;i<line.length-1;i++){const [a,b]=line[i],[c,d]=line[i+1],l=Math.hypot(c-a,d-b),n=Math.max(1,Math.round(l/.07));for(let k=0;k<n;k++)at.push([a+(c-a)*k/n,b+(d-b)*k/n,Math.atan2(d-b,c-a)]);}
    for(let i=0;i<at.length;i++){if(!(i&15))await idle();const [u,v,w]=at[i];dab(u,v,wide*(.92+.34*rnd()),wide*(.62+.36*rnd()),w,.26*worn);dab(u+(rnd()-.5)*wide*.9,v+(rnd()-.5)*wide*.9,wide*(.35+.4*rnd()),wide*(.2+.25*rnd()),w+(rnd()-.5),.16*worn);}
    for(let pass=0;pass<5*worn;pass++){
      const off=(rnd()+rnd()-1)*wide*1.05,back=pass%2?Math.PI:0;let left=1;
      for(let i=Math.floor(rnd()*3);i<at.length;i+=2+Math.round(rnd())){const [u,v,w]=at[i],o=off+.055*left+(rnd()-.5)*.05;left=-left;dab(u-Math.sin(w)*o,v+Math.cos(w)*o,.078,.036,w+back+(rnd()-.5)*.7,.20*worn);}
      await idle();
    }
  }
  for(const [u,,v,r] of slabs)for(let y=Math.max(0,Math.floor((v-r*1.5-Z0)*pz));y<=Math.min(N-1,(v+r*1.5-Z0)*pz);y++)for(let x=Math.max(0,Math.floor((u-r*1.5-X0)*px));x<=Math.min(N-1,(u+r*1.5-X0)*px);x++){
    const d=Math.hypot(X0+(x+.5)/px-u,Z0+(y+.5)/pz-v)/r;shade[y*N+x]=Math.min(shade[y*N+x],.22+.78*ss(.80,1.30,d));}
  const data=new Uint8Array(N*N*8);
  for(let i=0;i<N*N;i++){data[i*4]=Math.min(255,lie[i]*230);data[i*4+1]=shade[i]*255;data[i*4+2]=(1-left[i])*255;data[i*4+3]=255;}
  await idle();data.set(await grains(idle),N*N*4);
  const map=new T.DataArrayTexture(data,N,N,2);map.format=T.RGBAFormat;map.minFilter=T.LinearMipmapLinearFilter;map.magFilter=T.LinearFilter;map.wrapS=map.wrapT=T.RepeatWrapping;map.generateMipmaps=true;map.needsUpdate=true;
  return map;
}

// ---------- broken ceiling panels ----------
// x, y, z, radius: they lie off the paths and clear of the furniture (placed on a height map of the rooms, roxy3d/tools/dust-place.py).
const list=a=>{const o=[];for(let i=0;i<a.length;i+=4)o.push(a.slice(i,i+4));return o;};
export const PANELS={
  lobby:list([3.48,0,4.25,.22,8.5,0,5.19,.26,5.3,0,8.7,.15,8.46,0,6.08,.36,6.14,0,5.44,.3,10.07,0,.74,.26,11.9,0,2.41,.3,12.42,0,1.03,.26,6.51,0,8.2,.36,11.66,0,1.8,.26,10.76,0,6.22,.15,6.07,0,8.38,.18,5.64,0,6.03,.15,12.53,0,4.71,.3,12.76,0,1.96,.22,8.24,0,8.3,.22,6.62,0,5.95,.26,11.54,0,7.7,.3,6.9,0,8.52,.18,6.72,0,6.66,.3,7.64,0,8.13,.22,10.8,.01,5.26,.18,10.81,0,8.08,.18,12.15,0,1.54,.18,7.09,0,5.61,.18,6.85,0,.73,.18,6.07,0,5.14,.18,12.08,0,5.02,.3,3.38,0,3.19,.18,7.99,0,2.07,.18,6.73,0,.56,.15,7.63,0,2.31,.3,9.13,.01,6.5,.18,8.71,0,8.33,.22,5.57,0,.68,.18,5.03,0,2.26,.26,7.94,0,5.16,.3,7.8,0,6.25,.42,10.54,.04,5.03,.26,4.47,0,.82,.22,10.4,0,.49,.15,3.36,0,4.79,.22,12.12,0,4.21,.26,11.15,0,8.2,.15,7.33,0,8.58,.22,7.0,0,1.78,.18,8.35,0,2.03,.18,5.06,0,7.42,.15,4.53,0,2.28,.26,11.46,0,5.33,.3,5.78,0,5.66,.22,8.08,0,2.69,.18,7.55,0,5.58,.18,3.43,0,5.22,.15,8.28,.01,5.44,.15,12.48,0,.53,.15,8.88,0,2.17,.26,10.95,0,6.85,.15,3.65,0,7.31,.15,5.78,0,5.17,.26,.3,0,1.47,.15,2.61,0,2.24,.3,1.98,0,2.24,.3,.92,0,.99,.22,1.1,0,1.42,.3,1.07,0,2.02,.26,1.32,0,2.44,.42,1.51,0,.96,.22,5.19,.01,9.47,.18,5.89,.01,9.51,.22,4.32,.01,9.39,.18,12.82,.01,9.44,.3,6.82,.01,9.49,.22,12.26,.01,9.43,.22,3.78,.01,9.36,.15,13.1,.01,9.31,.15,4.81,.01,9.44,.22,4.0,.01,9.54,.15,6.36,.01,9.4,.3,5.54,.01,9.44,.15,4.47,.01,9.55,.15,5.35,.01,9.31,.15,3.51,.01,9.5,.18,12.49,.01,9.44,.15,13.09,.01,9.6,.15,6.12,.01,9.58,.15,9.42,.6,4.19,.11,10.44,.6,4.31,.11,10.2,1.22,3.01,.11,7.82,.6,4.27,.11,10.25,.6,4.46,.13,9.19,.6,4.19,.11,7.85,.6,4.45,.11,9.13,.6,4.47,.13,7.18,.95,3.26,.11]),
  hall:list([10.25,.33,2.42,.22,17.04,.33,1.88,.26,13.26,.33,1.16,.36,2.03,.33,1.58,.18,11.02,.33,1.4,.36,9.3,.33,.84,.15,11.94,.33,1.35,.18,12.58,.33,1.28,.36,.6,.33,.97,.22,9.67,.33,2.23,.15,6.91,.33,2.18,.42,4.44,.33,1.86,.18,14.15,.33,1.41,.18,11.87,.33,2.24,.22,5.13,.33,1.06,.22,6.77,.33,1.09,.26,6.43,.33,1.58,.36,7.57,.33,.84,.18,15.25,.33,1.94,.36,5.68,.33,1.8,.18,16.12,.33,4.35,.18,6.91,.33,4.61,.15,1.37,.33,4.85,.26,2.31,.33,4.87,.3,.73,.33,4.91,.3,16.88,.33,4.35,.18,14.43,.33,4.61,.18,11.68,.33,4.6,.18,8.98,.33,4.68,.22,6.44,.33,4.62,.18,.8,.33,3.99,.36,11.31,.33,4.7,.15,10.78,.33,4.69,.15,17.19,.33,4.46,.3,.96,.33,4.56,.36,1.39,.33,3.57,.3,16.12,.33,4.75,.15,12.59,.33,4.66,.18,8.26,.33,4.66,.18,7.71,.33,4.67,.18,7.12,.33,4.76,.15,1.39,.33,5.15,.15,1.98,.33,4.77,.18,1.95,.33,4.99,.15,1.08,.33,4.99,.22,1.49,.33,4.59,.15])
};
// How high the open floor is, null = something stands there.
function ground(room,x,z){
  if(room==='lobby'){
    if(x<2.98&&z>2.95&&z<9.1||x>5.4&&x<12.7&&z>2.6&&z<4.85||x>3.05&&x<5.45&&z>4.95&&z<8.45||x>9.7&&x<11.1&&z>4.7&&z<7.1||x>12.1&&z>7.4&&z<8.3||x>12.1&&x<13.7&&z>5.9&&z<6.5)return null;
    return 0;
  }
  if(z<4.5)return x>.2&&!(z>2.6&&z<3.25&&(x<2.8||x>4.1&&x<14.5||x>15.7))&&!(z>3.4&&z<4.02)&&z>.75?.33:null;
  const step=Math.floor((z-5.2)/.7);
  if(x>3&&x<3.95||x>14.7&&x<15.6)return z<5.2?.33+.136*Math.ceil((z-4.5)/.35):z<5.9?.735+(z>5.55?.136:0):.98+.109*Math.floor((z-5.9)/.7);
  if(z<5.25||x<2.95&&z<9.45)return null;
  const row=Math.floor((z-5.2)/1.4),into=(z-5.2)-row*1.4;return into>.42&&into<1.06?null:.87+.218*row;
}
const SCATTER={
  lobby:{many:1900,x:[.1,13.1],z:[.12,10.4],here:(x,z)=>z>9?.5:.30+.6*Math.exp(-Math.min(x,z,13.05-x)*2.2)},
  hall:{many:1900,x:[.25,17.3],z:[.8,14.7],here:(x,z)=>z<5?.75:.30+.5*Math.exp(-Math.min(x,17.4-x)*1.5)}
};
// light: the room's eventLight; clock: seconds since a piece's own time `at`; top: where it comes from
export function panels(room,{uniforms,light,since='float since(float at){return quakeTime-at;}',extra=[]}){
  const rnd=random(room==='hall'?77:33),span=(a,b)=>a+(b-a)*rnd(),A={position:[],normal:[],tint:[],mid:[],go:[]},top=room==='hall'?6.5:3.4,when=[36.7,41.6,47.1];
  const v=(a,b)=>[b[0]-a[0],b[1]-a[1],b[2]-a[2]],turn=new T.Matrix4(),eu=new T.Euler(),p=new T.Vector3();
  function piece(x,y,z,r,thick,at,{tip=span(-.19,.19),lean=span(-.19,.19),lift=0}={}){
    const n=r>.12?5+Math.floor(rnd()*4):4+Math.floor(rnd()*2),yaw=rnd()*6.283,long=span(.62,1.),ring=[];
    // a torn sheet: some corners bitten off, the long side often still straight
    for(let i=0;i<n;i++){const a=(i+span(-.32,.32))/n*6.283,k=r*span(.72,1.12);ring.push([Math.cos(a)*k,Math.sin(a)*k*long]);}
    const low=r*Math.max(Math.abs(Math.sin(tip))*long,Math.abs(Math.sin(lean)))*.55;turn.makeRotationFromEuler(eu.set(tip,yaw,lean,'YXZ'));
    const pt=([a,b],h,k=1)=>p.set(a*k,h,b*k).applyMatrix4(turn).toArray(),face=(a,b,c,color)=>{const u=v(a,b),w=v(a,c);let m=[u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]];const l=Math.hypot(...m)||1;m=m.map(q=>q/l);if(m[0]*.6124+m[1]*.5+m[2]*.6124<0)m=m.map(q=>-q);
      for(const q of [a,b,c]){A.position.push(...q);A.normal.push(...m);A.tint.push(...color);A.mid.push(x,y+low+thick*.5+lift,z);A.go.push(at,at>=1000?2.5:top,yaw/6.283);}};
    const g=span(.86,1.10),skin=[.74*g,.68*g,.585*g],raw=[.60*g,.53*g,.44*g],chalk=[.88*g,.82*g,.72*g],h=thick*.5,c=[span(-.2,.2)*r,span(-.2,.2)*r];
    for(let i=0;i<n;i++){const a=ring[i],b=ring[(i+1)%n],s=span(.86,.95),s2=s;   // face, chalky break around it, side
      face(pt(c,h),pt(a,h,s),pt(b,h,s2),skin);face(pt(a,h,s),pt(b,h,s2),pt(b,h*.35),chalk);face(pt(a,h,s),pt(b,h*.35),pt(a,h*.35),chalk);
      face(pt(a,h*.35),pt(b,h*.35),pt(b,-h),raw);face(pt(a,h*.35),pt(b,-h),pt(a,-h),raw);}
  }
  const all=[...PANELS[room],...extra];
  all.forEach(([x,y,z,r,at],i)=>{
    r*=1.16;
    const t=(at??when[i%3])+rnd()*1.1;piece(x,y,z,r,Math.min(.058,.026+r*.08),t);
    if(r>.25&&rnd()<.45){const k=span(.45,.7);piece(x+span(-.4,.4)*r,y,z+span(-.4,.4)*r,r*k,.032,t+.2,{tip:span(-.2,.2),lean:span(-.2,.2),lift:.035});}
    for(let k=0,m=3+Math.round(r*16);k<m;k++){const a=rnd()*6.283,d=r*span(.85,1.75);piece(x+Math.cos(a)*d,y,z+Math.sin(a)*d,span(.022,.075),span(.014,.034),t+span(0,.3),{tip:span(-.4,.4),lean:span(-.4,.4)});}
  });
  // and bits of it all over, most along the walls and round the panels
  for(let i=0;i<SCATTER[room].many;i++){
    const x=span(...SCATTER[room].x),z=span(...SCATTER[room].z);if(rnd()>SCATTER[room].here(x,z))continue;
    const y=ground(room,x,z);if(y===null)continue;piece(x,y,z,span(.02,.05)+(rnd()<.18?span(.02,.07):0),span(.012,.03),when[i%3]+rnd()*1.6,{tip:span(-.35,.35),lean:span(-.35,.35)});
  }
  const g=new T.BufferGeometry();for(const [k,a] of Object.entries(A))g.setAttribute(k,new T.Float32BufferAttribute(a,3));
  const m=new T.Mesh(g,new T.ShaderMaterial({uniforms,side:T.DoubleSide,
    vertexShader:`attribute vec3 tint,mid,go;uniform float quakeTime;varying vec3 site,facing,dye;${since}
      void main(){float s=since(go.x),h=max(.05,go.y-mid.y),air=sqrt(h/3.6),k=clamp(s/air,0.,1.),a=(1.-k)*(1.6+2.6*go.z),c=cos(a),d=sin(a);
        vec3 ax=normalize(vec3(cos(go.z*6.283),0.,sin(go.z*6.283)));mat3 R=mat3(c)+(1.-c)*mat3(ax*ax.x,ax*ax.y,ax*ax.z)+d*mat3(0.,ax.z,-ax.y,-ax.z,0.,ax.x,ax.y,-ax.x,0.);
        site=mid+R*position+vec3(0.,h*(1.-k*k),0.);facing=R*normal;dye=tint;
        gl_Position=s<=0.?vec4(2.,2.,2.,1.):projectionMatrix*modelViewMatrix*vec4(site,1.);}`,
    fragmentShader:`${light}varying vec3 site,facing,dye;void main(){vec3 n=normalize(facing);if(dot(n,vec3(.6124,.5,.6124))<0.)n=-n;
      float g=qn(site*37.),b=qn(site*6.1);vec3 c=dye*(.74+.36*g)*(.84+.30*b);gl_FragColor=vec4(eventLight(site,n,c)+c*dustGlow(n),1.);}`}));
  m.name='Cataclysm ceiling panels';m.frustumCulled=false;return m;
}
