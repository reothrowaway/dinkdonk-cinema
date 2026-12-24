// The helicopter of the cataclysm (queue 141, owner 24 Dec 2026: "every once in a while a military helicopter zooming by really
// fast, with lots of motion blur"). When it comes and which way is in shared/cataclysm.js (flyby). It is drawn into a small
// picture of its own and that is smeared along its path: one soft streak instead of a row of ghosts. Its searchlight is a real
// light in the lobby's materials (quakeSpot), its rotor whips up the snow it passes over.
// Proportions: UH-60 (fuselage 15.3 m, rotor 16.4 m, height 5.1 m; two meters are one unit here).
import * as T from 'three';
import {veil,quakeRay} from './three-cataclysm.js';

const OLIVE=[.040,.047,.032],DARK=[.012,.013,.014],GLASS=[.006,.009,.014],METAL=[.055,.058,.055],LIT=[.062,.072,.052];
const SPEED=30,HIGH=5.3;   // units a second, how high it flies
// Over the ground, from where to where. On the picture it is about 390 px higher.
const ROUTES=[[[-15,16],[31,-6]],[[-21,5],[36,5]],[[32,-3],[-15,17.5]],[[8,36],[8,-22]]].map(([a,b])=>({a:new T.Vector3(a[0],0,a[1]),d:new T.Vector3(b[0]-a[0],0,b[1]-a[1])}));
export const LASTS=2.6;

function model(){
  const pos=[],nor=[],col=[],glow=[];
  const tri=(a,b,c,k,e=0,flip)=>{const u=b.map((v,i)=>v-a[i]),v=c.map((w,i)=>w-a[i]);let n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]];const l=Math.hypot(...n)||1;n=n.map(x=>x/l*(flip?-1:1));for(const p of [a,b,c]){pos.push(...p);nor.push(...n);col.push(...k);glow.push(e);}};
  const quad=(a,b,c,d,...r)=>{tri(a,b,c,...r);tri(a,c,d,...r);};
  // a body through sections: [x, middle height, half width, half height, how square]
  const loft=(S,color,n=22,zo=0)=>{
    const ring=([x,y,w,h,q])=>Array.from({length:n},(_,i)=>{const a=(i+.5)/n*6.283,c=Math.cos(a),s=Math.sin(a);return [x,y+h*Math.sign(s)*Math.abs(s)**q,zo+w*Math.sign(c)*Math.abs(c)**q];});
    const R=S.map(ring);
    for(let j=0;j<R.length-1;j++)for(let i=0;i<n;i++){const k=(i+1)%n,mid=[(S[j][0]+S[j+1][0])/2,(S[j][1]+S[j+1][1])/2,0],q=[R[j][i],R[j+1][i],R[j+1][k],R[j][k]],c=q.reduce((s,p)=>s.map((v,m)=>v+p[m]/4),[0,0,0]);
      const u=q[1].map((v,m)=>v-q[0][m]),v=q[2].map((w,m)=>w-q[0][m]),N=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]],out=N[1]*(c[1]-mid[1])+N[2]*(c[2]-zo)<0;
      quad(...q,typeof color==='function'?color(c):color,0,out);}
    for(const [r,s] of [[R[0],S[0]],[R.at(-1),S.at(-1)]])for(let i=0;i<n;i++)tri([s[0],s[1],zo],r[i],r[(i+1)%n],typeof color==='function'?color([s[0],s[1],0]):color);
  };
  const box=([x,y,z],[a,b,c],k,e=0,yaw=0,lean=0)=>{const m=new T.Matrix4().makeRotationFromEuler(new T.Euler(0,yaw,lean)).setPosition(x,y,z),P=[[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]].map(([i,j,l])=>new T.Vector3(i*a,j*b,l*c).applyMatrix4(m).toArray());
    for(const [f,fl] of [[[0,1,2,3],1],[[4,5,6,7],0],[[0,4,7,3],0],[[1,5,6,2],1],[[3,2,6,7],1],[[0,1,5,4],0]])quad(P[f[0]],P[f[1]],P[f[2]],P[f[3]],k,e,!!fl);};
  // cockpit and cabin (nose at +x), dark glass where the panes are, open cabin door
  const skin=([x,y,z])=>x>1.72&&x<2.75&&y>.02&&y<.50&&!(Math.abs(x-2.2)<.035)&&!(Math.abs(z)<.03)?GLASS:x>.15&&x<1.15&&Math.abs(z)>.40&&y>-.30&&y<.34?DARK:x>-.95&&x<-.25&&Math.abs(z)>.40&&y>-.02&&y<.32?GLASS:OLIVE;
  loft([[3.05,-.22,.10,.09,1],[2.92,-.21,.27,.19,.85],[2.62,-.16,.42,.30,.72],[2.30,-.05,.51,.43,.62],[1.95,.03,.56,.53,.55],[1.60,.05,.58,.57,.50],[1.2,.05,.59,.57,.48],[.8,.05,.59,.57,.48],[.4,.05,.59,.57,.48],[0,.05,.59,.57,.48],[-.4,.05,.59,.57,.48],[-.8,.05,.58,.56,.50],[-1.25,.09,.50,.50,.58],[-1.75,.16,.36,.38,.70],[-2.4,.22,.24,.26,.85],[-3.2,.27,.18,.20,.9],[-4.1,.33,.12,.15,1]],skin,26);
  // engines and the fairing between them
  for(const z of [-.36,.36])loft([[1.05,.78,.10,.11,.8],[.85,.79,.20,.19,.75],[.2,.80,.23,.21,.7],[-.6,.79,.22,.20,.75],[-1.0,.77,.15,.14,.9]],METAL.map(k=>k*.62),14,z);
  loft([[1.25,.72,.12,.08,.8],[.9,.86,.24,.18,.7],[.3,.96,.27,.22,.7],[-.4,.92,.25,.20,.7],[-1.3,.72,.16,.12,.8]],OLIVE,16);
  box([.25,1.24,0],[.08,.16,.08],DARK);box([.25,1.40,0],[.24,.05,.24],DARK,0,.6);
  // tail: fin, stabilator, wheels, stub sponsons, the refueling probe
  quad([-3.75,.36,.045],[-4.25,.40,.045],[-4.78,1.55,.045],[-4.42,1.60,.045],OLIVE);quad([-3.75,.36,-.045],[-4.25,.40,-.045],[-4.78,1.55,-.045],[-4.42,1.60,-.045],OLIVE,0,true);quad([-3.75,.36,-.045],[-3.75,.36,.045],[-4.42,1.60,.045],[-4.42,1.60,-.045],OLIVE);
  box([-4.05,.36,0],[.24,.022,1.08],OLIVE);
  for(const z of [-.62,.62]){box([.95,-.60,z*1.1],[.17,.17,.055],DARK,0,0,.78);box([.80,-.42,z],[.22,.03,.03],METAL,0,0,-.5);}
  box([-3.55,-.02,0],[.03,.20,.03],METAL);box([-3.60,-.22,0],[.09,.09,.035],DARK,0,0,.78);
  box([2.55,-.30,.40],[.75,.022,.022],METAL);
  // what makes it a military one at a glance: stub wings with two long tanks a side, a gun in each door
  for(const s of [-1,1]){
    box([.70,.46,s*1.18],[.21,.035,.66],LIT,0,0,-.04);box([.70,.20,s*.82],[.04,.27,.03],METAL);
    for(const [z,l] of [[1.02,1.],[1.62,.94]]){loft([[1.75,-.02,.02,.02,1],[1.60,-.02,.10,.10,1],[1.30,-.02,.175,.175,1],[.6,-.02,.19,.19,1],[-.05,-.02,.175,.175,1],[-.40,-.02,.09,.09,1],[-.55,-.02,.02,.02,1]].map(([x,y,w,h,q])=>[.6+(x-.6)*l,y+.16,w,h,q]),LIT,14,s*z);box([.62,.40,s*z],[.16,.07,.03],DARK);}
    box([1.42,.02,s*.98],[.05,.05,.40],METAL);box([1.42,-.02,s*1.42],[.035,.035,.16],DARK);
  }
  // the frame between the panes, and the wires' cutter on the nose
  for(const z of [-.30,0,.30])box([2.30,.30,z],[.36,.018,.018],LIT,0,0,-.62);box([1.72,.27,0],[.022,.25,.50],LIT);box([2.05,.66,0],[.02,.13,.02],DARK);
  // lights: red to the left, green to the right, white behind; the lamp under the nose
  box([.35,-.10,-.66],[.05,.04,.035],[1.,.03,.02],1);box([.35,-.10,.66],[.05,.04,.035],[.03,1.,.15],1);box([-4.62,1.50,0],[.05,.04,.05],[1.,1.,1.],2);
  box([2.35,-.50,0],[.09,.07,.09],[1.,.95,.82],3);
  const g=new T.BufferGeometry();for(const [k,a,n] of [['position',pos,3],['normal',nor,3],['tint',col,3],['glow',glow,1]])g.setAttribute(k,new T.Float32BufferAttribute(a,n));
  return g;
}

export function helicopter(u){
  const group=new T.Group();group.name='Cataclysm helicopter';group.visible=false;
  // ---- the machine, in a small scene of its own ----
  const own=new T.Scene(),craft=new T.Group(),time={value:0},heat=u.quakeHeat;
  const body=new T.Mesh(model(),new T.ShaderMaterial({uniforms:{time,heat},side:T.DoubleSide,vertexShader:`attribute vec3 tint;attribute float glow;varying vec3 n,c;varying float e;void main(){n=normalize(mat3(modelMatrix)*normal);c=tint;e=glow;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
    fragmentShader:`uniform float time;uniform vec2 heat;varying vec3 n,c;varying float e;void main(){
      vec3 N=normalize(n);const vec3 V=vec3(.6124,.5,.6124);if(dot(N,V)<0.)N=-N;
      float moon=max(0.,dot(N,vec3(-.46,.72,.52))),rim=pow(max(0.,1.-max(0.,dot(N,V))),3.),spec=pow(max(0.,dot(reflect(-V,N),normalize(vec3(-.5,.9,.1)))),18.);
      // night above, the lava's glow from below
      vec3 rgb=c*(vec3(.55,.75,1.25)*(.35+.65*max(0.,N.y))+vec3(1.5,1.8,2.5)*moon)*1.25+vec3(.085,.115,.185)*rim+vec3(.16,.20,.28)*spec*(c.r<.03?1.6:.45);
      rgb+=(c+.012)*vec3(5.5,1.25,.14)*heat.x*max(0.,.25-N.y)*.75;
      if(e>.5)rgb=e<1.5?c*5.:e<2.5?c*(fract(time*2.)<.5?2.4:.3):c*22.;
      gl_FragColor=vec4(rgb,1.);}`}));
  const disc=(r,axis)=>{const m=new T.Mesh(new T.RingGeometry(.12,r,64,6),new T.ShaderMaterial({uniforms:{time},transparent:true,depthWrite:false,side:T.DoubleSide,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneMinusSrcAlphaFactor,blendSrcAlpha:T.OneFactor,blendDstAlpha:T.OneMinusSrcAlphaFactor,
    vertexShader:'varying vec2 p;void main(){p=position.xy;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader:`uniform float time;varying vec2 p;void main(){float r=length(p)/${r.toFixed(2)},a=atan(p.y,p.x),blade=pow(abs(cos(2.*a-time*${axis?'61.':'27.'})),14.);
      float k=(.10+.62*blade)*smoothstep(.03,.10,r)*(1.-smoothstep(.985,1.,r));float tip=smoothstep(.93,.97,r)*blade;
      gl_FragColor=vec4((vec3(.028,.034,.046)+tip*vec3(.16,.13,.05))*k,k);}`}));return m;};
  const top=disc(4.1,0);top.rotation.x=-Math.PI/2;top.position.set(.25,1.44,0);const tail=disc(.84,1);tail.position.set(-4.6,1.42,.10);
  craft.add(body,top,tail);craft.scale.setScalar(1.04);own.add(craft);
  const W=5.9,H=4.5,eye=new T.OrthographicCamera(-W,W,H,-H,.1,60);eye.position.set(.6124,.5,.6124).multiplyScalar(28.);eye.lookAt(0,0,0);eye.updateMatrixWorld();
  const target=new T.WebGLRenderTarget(1056,806,{type:T.HalfFloatType,samples:4,depthBuffer:true,generateMipmaps:false});
  // ---- the smeared picture of it, standing where it flies ----
  const right=new T.Vector3(.7071,0,-.7071),up=new T.Vector3(-.3536,.8660,-.3536),smear={value:new T.Vector2()},extent={value:new T.Vector2(W,H)},at={value:new T.Vector3()},map={value:target.texture};
  const streak=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({uniforms:{map,smear,extent,at},transparent:true,depthTest:false,depthWrite:false,side:T.DoubleSide,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneMinusSrcAlphaFactor,blendSrcAlpha:T.ZeroFactor,blendDstAlpha:T.OneFactor,
    vertexShader:`uniform vec2 smear,extent;uniform vec3 at;varying vec2 q;void main(){vec2 big=extent+abs(smear)+.05;q=position.xy*big;gl_Position=projectionMatrix*viewMatrix*vec4(at+q.x*vec3(.7071,0.,-.7071)+q.y*vec3(-.3536,.8660,-.3536),1.);}`,
    fragmentShader:`uniform sampler2D map;uniform vec2 smear,extent;varying vec2 q;void main(){
      // The shape itself is only a little soft, so that one sees what it is; the speed is in the trail behind it.
      float shift=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453)-.5;
      vec4 body=vec4(0.),sum=vec4(0.);float whole=0.;
      for(int i=0;i<7;i++){float k=(float(i)+shift*.9)/6.;vec2 uv=(q+smear*k*.032)/extent*.5+.5;if(uv.x>0.&&uv.x<1.&&uv.y>0.&&uv.y<1.)body+=texture2D(map,uv)/7.;}
      for(int i=0;i<30;i++){float k=(float(i)+.5+shift*.8)/30.,w=exp(-3.4*k);vec2 uv=(q+smear*k)/extent*.5+.5;if(uv.x>0.&&uv.x<1.&&uv.y>0.&&uv.y<1.)sum+=w*texture2D(map,uv);whole+=w;}
      sum/=whole;sum*=1.8;sum.a=min(sum.a,.82);sum=body+sum*(1.-smoothstep(0.,.8,body.a));
      if(sum.a<.002&&sum.r<.002)discard;gl_FragColor=sum;}`}));
  streak.name='Cataclysm streak';streak.frustumCulled=false;streak.renderOrder=30;
  // its solid part also stands in the depth: people, posters and the TV are drawn after the room and must stay behind it
  const solid=new T.Mesh(streak.geometry,new T.ShaderMaterial({uniforms:streak.material.uniforms,colorWrite:false,depthWrite:true,depthTest:true,depthFunc:T.AlwaysDepth,side:T.DoubleSide,vertexShader:streak.material.vertexShader,
    fragmentShader:streak.material.fragmentShader.replace('gl_FragColor=sum;','if(sum.a<.42)discard;gl_FragColor=sum;')}));
  solid.name='Cataclysm streak depth';solid.frustumCulled=false;solid.renderOrder=31;
  // ---- the beam of its lamp ----
  const spot=u.quakeSpot.value,from={value:new T.Vector3()},to={value:new T.Vector3()},power={value:0};
  const beam=new T.Mesh(new T.BufferGeometry().setAttribute('position',new T.Float32BufferAttribute([0,-1,0,1,-1,0,1,1,0,0,-1,0,1,1,0,0,1,0],3)),new T.ShaderMaterial({uniforms:{from,to,power},transparent:true,depthTest:false,depthWrite:false,side:T.DoubleSide,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneFactor,blendSrcAlpha:T.ZeroFactor,blendDstAlpha:T.OneFactor,
    vertexShader:`uniform vec3 from,to;varying vec2 q;varying float len;void main(){vec4 A=viewMatrix*vec4(from,1.),B=viewMatrix*vec4(to,1.),p=mix(A,B,position.x);len=length(B.xy-A.xy);vec2 d=(B.xy-A.xy)/len,n=vec2(-d.y,d.x);q=vec2(position.x*len,position.y*2.1);p.xy+=n*q.y;gl_Position=projectionMatrix*p;}`,
    fragmentShader:`uniform float power;varying vec2 q;varying float len;void main(){vec2 st=vec2(q.x/len,q.y/mix(.10,2.1,q.x/len));float a=exp(-3.*st.y*st.y)*(1.-smoothstep(.7,1.,abs(st.y)))*mix(.9,.10,st.x)*(1.-smoothstep(.8,1.,st.x));gl_FragColor=vec4(vec3(.40,.46,.56)*a*power,0.);}`}));
  beam.name='Cataclysm searchlight';beam.frustumCulled=false;beam.renderOrder=29;
  // ---- the snow and ash its rotor throws up ----
  const N=260,puff=new T.InstancedBufferGeometry();puff.setAttribute('position',new T.Float32BufferAttribute([-1,-1,0,1,-1,0,1,1,0,-1,1,0],3));puff.setIndex([0,1,2,0,2,3]);
  let seed=9;const rnd=()=>{seed=(seed*16807)%2147483647;return seed/2147483647;};
  puff.setAttribute('k',new T.InstancedBufferAttribute(new Float32Array(Array.from({length:N},()=>[rnd(),rnd()*2-1,rnd(),rnd()]).flat()),4));puff.instanceCount=N;
  const start={value:new T.Vector3()},way={value:new T.Vector3()},since={value:0};
  const wash=new T.Mesh(puff,new T.ShaderMaterial({uniforms:{start,way,since,heat},transparent:true,...veil,depthWrite:false,side:T.DoubleSide,
    vertexShader:`attribute vec4 k;uniform vec3 start,way;uniform float since;varying vec2 st;varying float age,warm;varying vec3 site;void main(){
      float L=length(way);vec3 d=way/L,side=vec3(-d.z,0.,d.x);float s=since-k.x*L/${SPEED.toFixed(1)}-.12-.25*k.z,life=1.1+1.1*k.w;age=s/life;
      vec3 p=start+way*k.x+side*k.y*(1.1+2.2*sqrt(max(0.,age)));bool house=p.x>-.6&&p.x<13.4&&p.z>-.6&&p.z<9.3,road=p.z>9.3&&p.z<14.;
      p.y=road?.12:3.5;p.y+=1.2*age*(.4+k.w);p+=d*1.4*age;site=p;warm=road?1.:0.;st=position.xy;
      vec4 at=viewMatrix*vec4(p,1.);at.xy+=position.xy*mix(.18,.75+.5*k.z,sqrt(clamp(age,0.,1.)));
      gl_Position=house||s<0.||age>1.?vec4(2.,2.,2.,1.):projectionMatrix*at;}`,
    fragmentShader:`uniform vec2 heat;varying vec2 st;varying float age,warm;void main(){float r=length(st);float a=(1.-smoothstep(.1,1.,r))*smoothstep(0.,.12,age)*(1.-age)*(1.-age)*.42;if(a<.004)discard;
      gl_FragColor=vec4(mix(vec3(.16,.21,.33),vec3(.13,.11,.12)+vec3(.35,.09,.012)*heat.x,warm),a);}`}));
  wash.name='Cataclysm downwash';wash.frustumCulled=false;wash.renderOrder=10;
  group.add(wash,beam,streak,solid);
  const p=new T.Vector3(),dir=new T.Vector3(),clear=new T.Color(),aim=new T.Vector3();
  // (the last pass has long gone: nothing to draw)
  const hide=over=>{group.visible=false;spot.w=0;if(over&&painted){painted=false;target.dispose();}};   // (over: its picture's memory goes back; it is made anew next time)
  let painted=false;
  const out={blur:4.2,group,hide,warm:renderer=>{const was=group.visible;group.visible=true;paint(renderer);group.visible=was;},
    step(m,renderer,parallel){
      const f=m.fly,r=f&&ROUTES[f.way%ROUTES.length],L=r?.d.length();
      if(!m.wreck||!f||f.s>LASTS+1.8||!parallel){hide();return;}   // (on a flight between the rooms the camera isn't where this picture was made for)
      group.visible=true;start.value.copy(r.a);way.value.copy(r.d);since.value=f.s;time.value=m.t%60;
      const k=f.s*SPEED/L,near=k<1.12;
      streak.visible=solid.visible=beam.visible=near;
      if(!near){spot.w=0;return;}
      dir.copy(r.d).normalize();p.copy(r.a).addScaledVector(r.d,k);p.y=HIGH+.35*Math.sin(f.s*2.2+f.n);
      at.value.copy(p);
      // nose down, leaning into it
      craft.rotation.set(0,Math.atan2(-dir.z,dir.x),0);craft.rotateZ(-.16);craft.rotateX(.10*Math.sin(f.s*2.7+f.n*2));
      smear.value.set(dir.dot(right),dir.dot(up)).multiplyScalar(out.blur);
      aim.copy(dir).multiplyScalar(3.2).add(p);aim.y=0;aim.x+=1.6*Math.sin(f.s*3.1+f.n);aim.z+=1.6*Math.cos(f.s*2.6+f.n);
      from.value.copy(dir).multiplyScalar(2.1).add(p);from.value.y-=.5;to.value.copy(aim);power.value=1;
      quakeRay.set(from.value.dot(right),from.value.dot(up),aim.dot(right),aim.dot(up));
      spot.set(aim.x,aim.z,1.9,1);
      paint(renderer);
    }};
  return out;
  function paint(renderer){
    painted=true;
    const was=renderer.getRenderTarget(),alpha=renderer.getClearAlpha(),auto=renderer.autoClear;renderer.getClearColor(clear);
    renderer.setRenderTarget(target);renderer.setClearColor(0,0);renderer.autoClear=true;renderer.clear();
    try{renderer.render(own,eye);}finally{renderer.setRenderTarget(was);renderer.setClearColor(clear,alpha);renderer.autoClear=auto;}
  }
}
