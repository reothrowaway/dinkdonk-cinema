// The rift in the street (queue 140): one break pattern (Voronoi cells, fixed seed) makes the cracks before, the slabs that
// drop, the edge, the rock walls below and the way the lava spreads, so every step grows out of the one before.
import * as T from 'three';
import {quakeShader,quakeUniforms,veil} from './three-cataclysm.js';

let seed=140;
const rnd=()=>{seed=(seed*1664525+1013904223)>>>0;return seed/4294967296;};
const lerp=(a,b,t)=>a+(b-a)*t;
const wave=x=>.34*Math.sin(x*.83+1.3)+.22*Math.sin(x*1.9+.4)+.12*Math.sin(x*4.1+2.);
export const middle=x=>11.98+.18*Math.sin(x*.41+.6)+.10*Math.sin(x*1.3);
const half=x=>(1.24+.26*wave(x))*Math.min(1,Math.max(0,(x+15.5)/3),Math.max(0,(16.5-x)/2.6));

// ---------- the break pattern ----------
function pattern(){
  const sites=[],step=.86;
  for(let i=-21;i<=21;i++)for(let j=0;j<9;j++){
    const x=i*step+.43*(j%2)+(rnd()-.5)*.62,z=9.05+j*.86+(rnd()-.5)*.6;
    sites.push([x,z]);
  }
  const cells=sites.map(([x,z],n)=>{
    let poly=[[x-1.6,z-1.6],[x+1.6,z-1.6],[x+1.6,z+1.6],[x-1.6,z+1.6]].map(p=>({p,to:-1}));
    for(let k=0;k<sites.length;k++){
      if(k===n)continue;
      const [a,b]=sites[k],dx=a-x,dz=b-z,d=dx*dx+dz*dz;
      if(d>9)continue;
      const c=(a*a+b*b-x*x-z*z)/2,side=q=>q[0]*dx+q[1]*dz-c,out=[];
      for(let e=0;e<poly.length;e++){
        const u=poly[e],v=poly[(e+1)%poly.length],s=side(u.p),t=side(v.p);
        if(s<=0)out.push(u);
        if(s<=0!==t<=0){
          const f=s/(s-t),q=[lerp(u.p[0],v.p[0],f),lerp(u.p[1],v.p[1],f)];
          // the edge that starts here: along the cut when leaving, along the old edge when coming back in
          out.push({p:q,to:s<=0?k:u.to});
        }
      }
      poly=out;
      if(poly.length<3)break;
    }
    return {n,x,z,poly};
  });
  for(const c of cells){
    const off=(c.z-middle(c.x))/Math.max(.01,half(c.x));
    c.falls=Math.abs(off)<1&&half(c.x)>.2&&c.z>10.6&&c.z<13.62;
    // it tears open from the café side towards the entrance, the middle first
    c.at=c.falls?18.15+Math.max(0,(c.x+6)/19)*2.5+Math.abs(off)*1.5+rnd()*.7:0;
    c.hangs=false;
  }
  const by=new Map(cells.map(c=>[c.n,c]));
  for(const c of cells)if(c.falls){
    const edge=c.poly.some(e=>e.to>=0&&!by.get(e.to)?.falls);
    if(edge&&rnd()<.34){c.hangs=true;c.at+=.6;}
  }
  return {cells,by};
}

// Broken straight lines: every edge of the pattern gets the same jagged course from both sides.
function jag(a,b,n=5,amount=.055){
  const flip=a[0]>b[0]||(a[0]===b[0]&&a[1]>b[1]);
  if(flip)[a,b]=[b,a];
  const dx=b[0]-a[0],dz=b[1]-a[1],l=Math.hypot(dx,dz)||1,out=[];
  for(let i=0;i<=n;i++){
    const t=i/n,h=Math.sin(a[0]*91.7+a[1]*37.3+i*12.9898)*43758.5453,k=(h-Math.floor(h)-.5)*2*amount*Math.min(1,l*1.6)*(i&&i<n?1:0);
    out.push([a[0]+dx*t-dz/l*k,a[1]+dz*t+dx/l*k]);
  }
  return flip?out.reverse():out;
}
const outline=c=>c.poly.flatMap((e,i)=>jag(e.p,c.poly[(i+1)%c.poly.length].p).slice(0,-1));

const shared=u=>Object.fromEntries(Object.keys(quakeUniforms()).map(k=>[k,u[k]]));
// The street's own light for new parts: moon and shop light while the mains are on, then the event's light.
export const eventLight=`
 vec3 eventLight(vec3 p,vec3 n,vec3 dye){
   float mains=quakeMains(p);
   float gate=exp(-.16*(p.x-9.4)*(p.x-9.4)),shop=exp(-.24*(p.x+3.7)*(p.x+3.7)),lamp=exp(-.8*(p.x-5.)*(p.x-5.));
   vec3 warm=vec3(1.,.55,.22)*(.62*gate+.34*shop+.45*lamp)*exp(-max(0.,p.z-10.2)*.42);
   vec3 street=vec3(.055,.075,.125)*(.4+.6*max(0.,n.y))+warm*(.25+.75*max(0.,n.y));
   return dye*street*mains+quakeAmbient(p,n,dye);
 }
 float qh(vec3 p){p=fract(p*vec3(.1031,.1030,.0973));p+=dot(p,p.yxz+33.33);return fract((p.x+p.y)*p.z);}
 float qn(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
   return mix(mix(mix(qh(i),qh(i+vec3(1,0,0)),f.x),mix(qh(i+vec3(0,1,0)),qh(i+vec3(1,1,0)),f.x),f.y),
              mix(mix(qh(i+vec3(0,0,1)),qh(i+vec3(1,0,1)),f.x),mix(qh(i+vec3(0,1,1)),qh(i+vec3(1,1,1)),f.x),f.y),f.z);}
 float qf(vec3 p){return .5*qn(p)+.27*qn(p*2.03+7.)+.15*qn(p*4.1+3.)+.08*qn(p*8.3);}
`;
// How a loose piece falls: held, sinking and tilting, then gone. Also used by the snowbanks lying on it.
export const slabFall=`
 float slabDrop(float at,float t){float s=max(0.,t-at);return .11*(1.-exp(-s*7.))+(s>.42?1.75*(s-.42)*(s-.42):0.);}
`;

// idle: gives the frame back when it has worked long enough (the room is on screen meanwhile)
export async function rift(u,idle=async()=>{}){
  await idle();
  const {cells,by}=pattern(),group=new T.Group();
  await idle();
  group.name='Cataclysm rift';
  const uniforms=shared(u);

  // ---- mask: the ground is left out where a slab has gone ----
  const mask={pos:[],at:[]};
  // ---- slabs ----
  const slab={pos:[],nor:[],mid:[],turn:[],kind:[]};
  // ---- walls ----
  const wall={pos:[],in:[]};
  const push=(a,...v)=>a.push(...v);
  for(const c of cells)if(c.falls){
    await idle();
    const o=outline(c),n=o.length;
    const spin=[rnd()-.5,rnd()-.5],len=Math.hypot(...spin)||1,axis=[spin[0]/len,spin[1]/len],rate=(.5+rnd()*1.3)*(rnd()<.5?-1:1);
    // hanging slabs lean into the hole
    const lean=c.hangs?[0,0]:null;
    if(lean){const s=Math.sign(c.z-middle(c.x))||1;axis[0]=-s*.97;axis[1]=.2*(rnd()-.5);}
    const thick=.10+.05*rnd();
    const vert=(p,y,nx,ny,nz,k)=>{
      push(slab.pos,p[0]-c.x,y,p[1]-c.z);push(slab.nor,nx,ny,nz);push(slab.mid,c.x,c.z,c.at,c.hangs?1:0);push(slab.turn,axis[0],axis[1],rate,thick);slab.kind.push(k);
    };
    const mid=[c.x,c.z];
    for(let i=0;i<n;i++){
      const a=o[i],b=o[(i+1)%n];
      push(mask.pos,mid[0],0,mid[1],b[0],0,b[1],a[0],0,a[1]);push(mask.at,c.at,c.at,c.at);
      vert(mid,0,0,1,0,0);vert(b,0,0,1,0,0);vert(a,0,0,1,0,0);
      const dx=b[0]-a[0],dz=b[1]-a[1],l=Math.hypot(dx,dz)||1,nx=dz/l,nz=-dx/l;
      const low=.72+.28*rnd();
      vert(a,0,nx,0,nz,1);vert(b,0,nx,0,nz,1);vert(b,-thick*low,nx,0,nz,1);
      vert(a,0,nx,0,nz,1);vert(b,-thick*low,nx,0,nz,1);vert(a,-thick*low,nx,0,nz,1);
    }
    // wall below every edge towards ground that stays
    for(let i=0;i<c.poly.length;i++){
      const e=c.poly[i],to=by.get(e.to);
      if(to?.falls)continue;
      const line=jag(e.p,c.poly[(i+1)%c.poly.length].p),depth=[0,-.09,-.13,-.30,-.42,-.78,-1.05,-1.5,-2.1,-3.1];
      const inward=(p,k,s)=>{
        // each layer steps back or juts out a little; further down it leans under the street
        const h=Math.sin(p[0]*53.1+p[1]*17.7+k*7.1)*43758.5453,r=h-Math.floor(h);
        const d=k<2?.0:(k===2?-.045:-.02-.10*r-.018*k*k*.3);
        const dx=c.x-p[0],dz=c.z-p[1],l=Math.hypot(dx,dz)||1;
        return [p[0]+dx/l*d,depth[k]+(k>2?.05*(r-.5):0),p[1]+dz/l*d];
      };
      for(let s=0;s<line.length-1;s++)for(let k=0;k<depth.length-1;k++){
        const a=inward(line[s],k),b=inward(line[s+1],k),d=inward(line[s],k+1),f=inward(line[s+1],k+1);
        push(wall.pos,...a,...b,...f,...a,...f,...d);
      }
    }
  }
  const geo=(attrs)=>{const g=new T.BufferGeometry();for(const [k,[a,n]] of Object.entries(attrs))g.setAttribute(k,new T.Float32BufferAttribute(a,n));return g;};

  const maskMesh=new T.Mesh(geo({position:[mask.pos,3],at:[mask.at,1]}),new T.ShaderMaterial({uniforms,colorWrite:false,depthWrite:false,depthTest:false,
    stencilWrite:true,stencilRef:1,stencilWriteMask:1,stencilFunc:T.AlwaysStencilFunc,stencilZPass:T.ReplaceStencilOp,side:T.DoubleSide,
    vertexShader:`attribute float at;uniform float quakeTime;void main(){gl_Position=quakeTime<at?vec4(2.,2.,2.,1.):projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
    fragmentShader:'void main(){gl_FragColor=vec4(0.);}'}));
  maskMesh.name='Cataclysm mask';maskMesh.renderOrder=-1000;

  const slabs=new T.Mesh(geo({position:[slab.pos,3],normal:[slab.nor,3],mid:[slab.mid,4],turn:[slab.turn,4],kind:[slab.kind,1]}),new T.ShaderMaterial({uniforms,side:T.DoubleSide,
    vertexShader:`${slabFall}
      attribute vec4 mid,turn;attribute float kind;uniform float quakeTime;uniform vec2 quakeHeat;
      varying vec3 site,facing,rest;varying float face;
      vec3 roll(vec3 v,vec3 k,float a){return v*cos(a)+cross(k,v)*sin(a)+k*dot(k,v)*(1.-cos(a));}
      void main(){
        float s=max(0.,quakeTime-mid.z);
        vec3 axis=normalize(vec3(turn.x,0.,turn.y));
        float drop,angle;
        if(mid.w>.5){float e=1.-exp(-s*1.9);drop=.10*e+.02*sin(quakeTime*3.+mid.x)*exp(-s*.2);angle=(.30+.22*fract(mid.x*3.7))*e;}
        else{drop=slabDrop(mid.z,quakeTime);angle=turn.z*(.17*(1.-exp(-s*6.))+max(0.,s-.42)*1.25);}
        vec3 p=roll(position,axis,angle);
        facing=roll(normal,axis,angle);face=kind;
        rest=vec3(position.x+mid.x,position.y,position.z+mid.y);
        site=p+vec3(mid.x,.004-drop,mid.y);
        gl_Position=s<=0.||drop>3.4?vec4(2.,2.,2.,1.):projectionMatrix*modelViewMatrix*vec4(site,1.);
      }`,
    fragmentShader:`${quakeShader}${eventLight}
      varying vec3 site,facing,rest;varying float face;
      void main(){
        vec3 n=normalize(facing);
        float grit=qf(rest*vec3(22.,40.,22.)),wide=qn(rest*vec3(1.7,1.,4.6)+3.);
        vec3 dye;
        if(face<.5){
          // the wet road with its tracks of old snow
          float snow=smoothstep(.56,.74,wide+.35*(grit-.5));
          dye=mix(vec3(.045,.043,.045)*(.6+.8*grit),vec3(.50,.52,.57),snow*.8);
        }else{
          float h=-rest.y;
          dye=h<.052?vec3(.055,.052,.055)*(.6+.9*grit):vec3(.27,.235,.20)*(.45+.95*grit);
        }
        if(quake>0.&&site.y<-.02&&quakeHeat.x>0.)dye+=vec3(.05,.02,.01);
        vec3 rgb=eventLight(site,n,dye);
        // near the lava its underside glows
        rgb+=vec3(1.5,.30,.03)*quakeHeat.x*(1.-smoothstep(.0,1.5,site.y-quakeHeat.y))*(.25+.75*max(0.,-n.y))*.55;
        gl_FragColor=vec4(rgb,1.);
      }`}));
  slabs.name='Cataclysm slabs';

  const walls=new T.Mesh(geo({position:[wall.pos,3]}),new T.ShaderMaterial({uniforms,side:T.DoubleSide,
    vertexShader:`varying vec3 site;void main(){site=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
    fragmentShader:`${quakeShader}${eventLight}
      varying vec3 site;
      void main(){
        vec3 n=normalize(cross(dFdx(site),dFdy(site)));
        n=normalize(mix(n,vec3(-.12,.22,1.),.5));   // (the facets of the outline would show as curtains)
        float d=-site.y,g=qf(site*vec3(9.,13.,9.)),big=qf(site*vec3(2.3,4.1,2.3)+5.);
        // asphalt, its bed, gravel, brown earth, dark rock
        vec3 dye=d<.092?vec3(.06,.057,.06)*(.7+.7*g):d<.15?vec3(.30,.27,.235)*(.6+.8*g):
          mix(mix(vec3(.25,.19,.135),vec3(.17,.105,.065),smoothstep(.2,.62,d+.25*(big-.5))),vec3(.082,.052,.043),smoothstep(.62,1.35,d+.5*(big-.5)))*(.42+1.15*g);
        float stone=smoothstep(.60,.72,qn(site*vec3(7.,9.,7.)));
        if(d>.15)dye=mix(dye,dye*1.7+.015,stone*.7);
        float shade=mix(1.,.36,smoothstep(.1,1.5,d));
        vec3 rgb=eventLight(vec3(site.x,max(site.y,-.1),site.z),n,dye)*shade*mix(1.,.42,smoothstep(.05,.25,d));
        // the lava lights its walls from below, strongest just above it, and shines out of seams in the rock
        float up=site.y-quakeHeat.y;
        float flick=.86+.09*sin(quakeTime*4.7+site.x*2.1)+.05*sin(quakeTime*10.3+site.x);
        rgb+=dye*mix(vec3(4.4,1.05,.05),vec3(4.6,.60,.045),smoothstep(-1.2,0.,quakeHeat.y))*quakeHeat.x*exp(-max(up,0.)*2.0)*(.35+.65*g)*flick;
        rgb+=vec3(.60,.130,.004)*quakeHeat.x*exp(-max(up,0.)*4.2)*smoothstep(.5,.72,big)*flick;
        gl_FragColor=vec4(rgb,1.);
      }`}));
  walls.name='Cataclysm walls';

  // ---- lava ----
  // Distance to the hole for every point of the sheet: inside it is negative.
  const gone=(x,z)=>{let best=null,d=1e9;for(const c of near(x,z)){const e=(c.x-x)**2+(c.z-z)**2;if(e<d){d=e;best=c;}}return best?.falls;};
  const bins=new Map();
  for(const c of cells){const k=Math.floor(c.x)+','+Math.floor(c.z);if(!bins.has(k))bins.set(k,[]);bins.get(k).push(c);}
  const around=new Map();
  function near(x,z){const u=Math.floor(x),v=Math.floor(z),k=u*4096+v;let out=around.get(k);if(!out){out=[];for(let i=-1;i<=1;i++)for(let j=-1;j<=1;j++)out.push(...bins.get((u+i)+','+(v+j))||[]);around.set(k,out);}return out;}
  const nx=250,nz=64,x0=-15,x1=16.4,z0=9.35,z1=15.75,open=new Uint8Array((nx+1)*(nz+1)),lava={pos:[],away:[]},index=[];
  for(let j=0;j<=nz;j++,await idle())for(let i=0;i<=nx;i++)open[j*(nx+1)+i]=gone(lerp(x0,x1,i/nx),lerp(z0,z1,j/nz))?1:0;
  const dx=(x1-x0)/nx,dz=(z1-z0)/nz,R=13;
  for(let j=0;j<=nz;j++,await idle())for(let i=0;i<=nx;i++){
    const me=open[j*(nx+1)+i];let d=R*dx;
    for(let b=-R;b<=R;b++)for(let a=-R;a<=R;a++){
      const p=i+a,q=j+b;if(p<0||q<0||p>nx||q>nz)continue;
      if(open[q*(nx+1)+p]!==me)d=Math.min(d,Math.hypot(a*dx,b*dz));
    }
    lava.pos.push(lerp(x0,x1,i/nx),0,lerp(z0,z1,j/nz));lava.away.push(me?-d:d);
    if(i<nx&&j<nz){const k=j*(nx+1)+i;index.push(k,k+nx+1,k+1,k+1,k+nx+1,k+nx+2);}
  }
  await idle();
  const lavaGeo=geo({position:[lava.pos,3],away:[lava.away,1]});lavaGeo.setIndex(index);
  const melt=new T.Mesh(lavaGeo,new T.ShaderMaterial({uniforms,side:T.DoubleSide,
    vertexShader:`attribute float away;uniform vec2 quakeHeat;uniform float quakeTime;varying vec3 site;varying float edge;
      void main(){
        edge=away;
        vec3 p=position;
        // it bulges in the middle and thins out to a rolled front
        p.y=quakeHeat.y+.02*sin(p.x*2.3+quakeTime*.7)*sin(p.z*3.1-quakeTime*.5)+(quakeHeat.y>-.15?.05*(1.-smoothstep(-.9,.3,away)):0.);
        site=p;
        gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);
      }`,
    fragmentShader:`${quakeShader}${eventLight}
      varying vec3 site;varying float edge;
      void main(){
        float t=quakeTime,level=quakeHeat.y;
        if(quakeHeat.x<=0.)discard;
        // how far the front has crept over the rim: tongues, stopping at the curb
        float full=smoothstep(-.12,.1,level),creep=full*(.62+.30*qn(vec3(site.xz*1.7,3.))+.12*qn(vec3(site.xz*5.,9.)))-.10;
        float curb=smoothstep(10.42,10.66,site.z)*(1.-smoothstep(13.7,14.02,site.z));
        float into=creep*curb-edge-(1.-curb)*.8;
        if(into<0.&&edge>-.02)discard;
        // drifting crust: large plates pulled along the street, torn by bright seams
        vec2 q=vec2(site.x*.62-t*.045,site.z*1.25+.12*sin(site.x*.8+t*.05));
        vec2 w=vec2(qf(vec3(q*1.6,t*.035)),qf(vec3(q*1.6+9.,t*.03)))-.5;
        q+=w*mix(1.3,.75,full);
        // black plates with thin glowing seams; deep down the skin is torn wide open
        float a=qf(vec3(q*1.55,t*.022)),d=abs(a-.5),b=qf(vec3(q*4.3+4.,t*.035)),e=abs(b-.5),c=qn(vec3(q*.7,t*.02+3.));
        float wide=mix(3.1,1.,full)*(.55+1.1*c);
        float seam=1.-smoothstep(.006*wide,.026*wide,d);
        seam=max(seam,(1.-smoothstep(.004,.017*wide,e))*(1.-smoothstep(.03,.115,d))*.8);
        float heat=exp(-d*mix(17.,31.,full)/(.6+.8*c));
        // the front and the rim of the hole glow
        float lip=full*(1.-smoothstep(.0,.085,into))*step(-.02,edge)*curb;
        seam=max(seam,lip*.8);heat=max(heat,lip);
        float pulse=.86+.14*sin(t*1.3+site.x*1.1+site.z);
        vec3 crust=vec3(.026,.018,.018)*(.35+1.5*qn(vec3(q*19.,1.)));
        vec3 n=normalize(vec3((qn(vec3(q*7.+vec2(.13,0.),2.))-qn(vec3(q*7.,2.)))*3.,1.,(qn(vec3(q*7.+vec2(0.,.13),2.))-qn(vec3(q*7.,2.)))*3.));
        vec3 rgb=eventLight(site,n,crust*1.8)*.55;
        rgb+=(mix(vec3(.46,.105,.004),vec3(.50,.030,.0008),full)*heat+mix(vec3(1.60,.42,.012),vec3(1.60,.285,.008),full)*seam+vec3(.75,.36,.035)*seam*seam*seam*(.3+.7*c))*pulse*mix(1.25,1.,full);
        float peak=max(rgb.r,rgb.g);
        gl_FragColor=vec4(rgb*quakeHeat.x,1.+.6*smoothstep(1.5,3.2,peak));
      }`}));
  melt.name='Cataclysm lava';

  // ---- cracks: ribbons along the pattern's edges, before it opens and around it afterwards ----
  const crack={pos:[],side:[],when:[]};
  const done=new Set();
  for(const c of cells)for(let i=0;i<c.poly.length;i++){
    const e=c.poly[i],to=by.get(e.to);if(!to)continue;
    const key=Math.min(c.n,to.n)+'_'+Math.max(c.n,to.n);if(done.has(key))continue;done.add(key);
    const a=e.p,b=c.poly[(i+1)%c.poly.length].p,mx=(a[0]+b[0])/2,mz=(a[1]+b[1])/2;
    const from=Math.min(Math.abs(mz-middle(mx))/1.3,3),road=mz>10.62&&mz<13.5,both=c.falls&&to.falls,rim=c.falls!==to.falls;
    // on the road nearly every joint, on the sidewalks a few that run away from it
    if(!(both?rnd()<.62:rim?rnd()<.8:rnd()<(road?.5:.34-.09*from)))continue;
    const when=8.3+from*2.6+Math.max(0,Math.abs(mx-1.5)-2)*.42+rnd()*1.6+(both||rim?0:3),wide=(both?.072:rim?.080:.042)*(1-.18*from)*(.7+.6*rnd());
    const line=jag(a,b,7,.075);
    for(let s=0;s<line.length-1;s++){
      const p=line[s],q=line[s+1],ex=q[0]-p[0],ez=q[1]-p[1],l=Math.hypot(ex,ez)||1,sx=-ez/l,sz=ex/l;
      const w=f=>wide*(.35+.65*Math.sin(Math.PI*(.12+.76*f)));
      const w0=w(s/(line.length-1)),w1=w((s+1)/(line.length-1)),t0=when+s*.07,t1=when+(s+1)*.07;
      const P=[[p,-1,w0,t0],[q,-1,w1,t1],[q,1,w1,t1],[p,-1,w0,t0],[q,1,w1,t1],[p,1,w0,t0]];
      for(const [v,sd,ww,tt] of P){push(crack.pos,v[0],0,v[1]);push(crack.side,sx*sd*ww,sz*sd*ww,sd);crack.when.push(tt);}
    }
  }
  const cracks=new T.Mesh(geo({position:[crack.pos,3],side:[crack.side,3],when:[crack.when,1]}),new T.ShaderMaterial({uniforms,transparent:true,...veil,depthWrite:false,side:T.DoubleSide,
    stencilWrite:true,stencilRef:1,stencilFuncMask:1,stencilFunc:T.NotEqualStencilFunc,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-8,
    vertexShader:`attribute vec3 side;attribute float when;uniform float quakeTime;varying float across,grown;varying vec3 site;
      void main(){grown=clamp((quakeTime-when)*1.1,0.,1.);across=side.z;
        vec3 p=position+vec3(side.x,0.,side.y)*(.25+.75*grown)*(1.+.35*smoothstep(18.,30.,quakeTime));p.y=.022;site=p;
        gl_Position=grown<=0.?vec4(2.,2.,2.,1.):projectionMatrix*modelViewMatrix*vec4(p,1.);}`,
    fragmentShader:`${quakeShader}${eventLight}varying float across,grown;varying vec3 site;
      void main(){
        float a=(1.-smoothstep(.45,1.,abs(across)))*grown;
        // cold and black at first, then the glow from below climbs into it
        float d=abs(quakeRift(site.xz)),hot=quakeHeat.x*smoothstep(-1.2,.05,quakeHeat.y)*exp(-max(0.,d-1.2)*1.1);
        float core=(1.-smoothstep(.0,.75,abs(across)));
        vec3 rgb=vec3(.004,.004,.006)+vec3(3.4,.55,.03)*hot*core*(.75+.25*qn(vec3(site.xz*4.,quakeTime*.5)));
        gl_FragColor=vec4(rgb,a*.93);
      }`}));
  cracks.name='Cataclysm cracks';cracks.renderOrder=2;

  // a broken water main sticking out of the far wall
  const pipe=new T.Group(),steel=new T.ShaderMaterial({uniforms,side:T.DoubleSide,
    vertexShader:`varying vec3 site,facing;void main(){vec4 w=modelMatrix*vec4(position,1.);site=w.xyz;facing=mat3(modelMatrix)*normal;gl_Position=projectionMatrix*viewMatrix*w;}`,
    fragmentShader:`${quakeShader}${eventLight}varying vec3 site,facing;
      void main(){vec3 n=normalize(facing);float g=qf(site*14.);vec3 dye=mix(vec3(.21,.22,.23),vec3(.20,.10,.05),smoothstep(.45,.7,g));
        float up=site.y-quakeHeat.y;vec3 rgb=eventLight(vec3(site.x,0.,site.z),n,dye)*.55+dye*vec3(3.4,.72,.09)*quakeHeat.x*exp(-max(up,0.)*1.1)*(.35+.65*max(0.,-n.y));
        gl_FragColor=vec4(rgb,1.);}`});
  const tube=(r,l,x,y,z,rx,rz)=>{const m=new T.Mesh(new T.CylinderGeometry(r,r,l,18,1,true),steel);m.position.set(x,y,z);m.rotation.set(rx,0,rz);pipe.add(m);return m;};
  tube(.105,1.0,1.55,-.62,11.06,Math.PI/2,.12);tube(.128,.09,1.52,-.62,11.3,Math.PI/2,.12);tube(.105,.55,1.49,-.70,11.72,Math.PI/2+.5,.12);
  tube(.052,.9,6.9,-.42,11.0,Math.PI/2,-.3);tube(.04,.8,-2.4,-.5,11.05,Math.PI/2,.22);
  pipe.name='Cataclysm pipe';

  group.add(maskMesh,slabs,walls,melt,cracks,pipe);
  for(const o of [maskMesh,slabs,walls,melt,cracks])o.frustumCulled=false;
  const at=new Map();
  return {group,cells,
    // when the ground under a point goes (0 = it stays)
    leaves(x,z){let best=null,d=1e9;for(const c of near(x,z)){const e=(c.x-x)**2+(c.z-z)**2;if(e<d){d=e;best=c;}}return best?.falls?best.at+(best.hangs?0:0):0;},
    step(m){
      const open=m.t>18&&m.wreck;
      maskMesh.visible=slabs.visible=walls.visible=melt.visible=pipe.visible=open;
      cracks.visible=m.wreck&&m.t>8;
      if(open&&m.t>32)slabs.visible=true;
    }};
}
