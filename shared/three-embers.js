// Steam, smoke, dust, fire and sparks of the cataclysm (queue 140): soft cards in two draws. Each one repeats its own short
// life from the clock alone, so nothing is counted or stored, and a late screen shows the same clouds.
import * as T from 'three';
import {quakeUniforms,veil,nearby} from './three-cataclysm.js';
import {middle} from './three-rift.js';

let seed=4242;
const rnd=()=>{seed=(seed*1664525+1013904223)>>>0;return seed/4294967296;},span=(a,b)=>a+(b-a)*rnd();
export function embers(u){
  const uniforms=Object.fromEntries(Object.keys(quakeUniforms()).map(k=>[k,u[k]]));
  const soft={a:[],b:[],c:[]},hot={a:[],b:[],c:[]};
  // a: x y z start | b: drift x, rise, drift z, life | c: size from, size to, kind, end
  const put=(s,at,start,move,life,size,kind,end=1e9)=>{s.a.push(...at,start);s.b.push(...move,life);s.c.push(size[0],size[1],kind,end);};
  // kinds soft: 0 white steam, 1 dark smoke, 2 plaster dust, 3 powder snow   hot: 0 fire, 1 spark that flies, 2 electric spark
  for(let i=0;i<34;i++){const x=span(-6,12.4),z=middle(x)+span(-1.2,1.2);for(let k=0;k<4;k++)put(soft,[x+span(-.03,.03),.02,z],span(8.8,15.5)+k*.35,[span(-.05,.12),span(.9,1.7),0],span(1.2,2.),[.045,span(.2,.36)],0,span(18.6,21.5));}
  for(let i=0;i<70;i++){const x=-7+19.8*rnd()**1.7,z=middle(x)+span(-.9,.7);put(soft,[x,span(-1.5,-.5),z],span(19,27)+Math.max(0,x+4)*.2,[span(.05,.5),span(1.3,2.6),span(-.3,.1)],span(3.2,5.6),[span(.18,.3),span(.6,1.15)],1);}
  for(let i=0;i<84;i++){const x=span(-6.2,-1.6),z=span(11.,13.4);put(soft,[x,span(-.2,.1),z],span(53,62),[span(-.35,.15),span(1.7,3.1),span(-.2,.25)],span(4.5,7.5),[span(.3,.5),span(1.1,2.)],1);}
  const burst=(x,z,y,rx,rz,t,n,kind=2)=>{for(let i=0;i<n;i++)put(soft,[x+span(-rx,rx),y+span(0,.5),z+span(-rz,rz)],t+rnd()*1.1,[span(-.5,.5),span(.15,.7),span(-.1,.7)],span(2.2,4.2),[span(.14,.3),span(.5,1.)],kind,t+4.6);};
  burst(-1.7,9.0,.9,1.4,.4,36.4,34);burst(-2.7,5.2,3.4,1.2,1.4,37.2,30);burst(-2.6,.6,3.4,1.1,1.1,41.3,26);burst(15.7,.3,1.,1.1,.4,41.7,26);burst(19.8,6.4,2.,1.1,.6,46.9,30);burst(1.3,9.9,.4,1.5,.3,37.0,20);
  burst(9.,1.,.1,.9,.4,42.8,14);burst(9.,5.4,.2,.7,.5,48.3,14);burst(8.,.3,2.9,4.6,.2,18.6,16);burst(8.,.3,2.9,4.6,.2,36.3,16);
  for(let i=0;i<46;i++)put(soft,[span(-.3,3.1),1.6,10.35],span(8.5,15),[span(-.12,.12),span(-.9,-.35),span(.05,.22)],span(.9,1.7),[.09,span(.24,.5)],3,18);
  burst(-3.0,-2.4,3.4,1.2,1.2,41.5,24);
  for(let i=0;i<150;i++){const k=i%4;put(soft,k===0?[span(.2,12.8),3.3,.25]:k===1?[span(7.3,11.8),2.7,10.4]:k===2?[span(-6,-.4),3.1,9.2]:[span(3.6,12.8),5.6,-.4],span(8.2,15),[span(-.1,.1),span(-1.2,-.5),span(.05,.25)],span(1.1,2.2),[.12,span(.35,.75)],3,18);}
  // the road breaking: a wall of dust runs along with it, chips of asphalt jump out of the joint
  for(let i=0;i<110;i++){const x=span(-7,13),t=18.25+Math.max(0,(x+6)/19)*2.5+rnd()*1.7;put(soft,[x,.03,middle(x)+span(-1.3,1.3)],t,[span(-.2,.5),span(.6,1.5),span(-.35,.35)],span(1.3,2.7),[span(.12,.22),span(.55,1.05)],2,t+1.2);}
  for(let i=0;i<150;i++){const x=span(-7,13),t=18.2+Math.max(0,(x+6)/19)*2.5+rnd()*1.3;put(hot,[x,.03,middle(x)+span(-1.2,1.2)],t,[span(-.8,.8),span(1.3,3.),span(-.7,.7)],span(.8,1.3),[span(.018,.05),.018],3,t+.2);}
  // fire at the curbs once the lava reaches them, out of the rift before
  for(let i=0;i<34;i++){
    const x=span(-7,12.6),near=rnd()<.6,z=near?10.64+span(-.06,.10):13.46+span(-.1,.1),t=span(64,73),big=rnd()<.35?1.5:.8;
    for(let k=0;k<6;k++)put(hot,[x+span(-.16,.16)*big,.02,z+span(-.05,.05)],t+rnd(),[span(-.08,.12),span(.30,.75)*big,0],span(.5,1.),[span(.13,.22)*big,.03],0);
    for(let k=0;k<3;k++)put(soft,[x,.35*big,z],t+rnd()*2,[span(.05,.3),span(1.,1.7),span(-.2,.1)],span(2.4,4.),[.14,span(.5,.9)],1);
  }
  for(let i=0;i<80;i++){const x=span(-6.5,12.6);put(hot,[x,span(-1.6,-.6),middle(x)+span(-.9,.9)],span(20,30),[span(-.3,.5),span(1.6,3.4),span(-.4,.3)],span(1.4,3.2),[.018,.006],1);}
  // short circuits: the roof sign, the marquee, a wall lamp, the café
  for(const [x,y,z,t] of [[4.2,5.4,-.5,22.3],[12.3,4.4,-.5,24.9],[8.1,4.1,-.5,28.1],[7.4,2.6,10.4,26.2],[11.6,2.4,10.4,28.9],[2.4,2.1,.3,27.4],[-2.1,2.3,9.1,25.3],[10.9,4.3,-.5,37.4],[-2.0,1.9,8.6,39.6],[8.1,4.1,-.5,47.2]])
    for(let i=0;i<22;i++)put(hot,[x,y,z],t+Math.floor(rnd()*3)*.33+rnd()*.05,[span(-1.3,1.3),span(-.2,1.5),span(-.2,1.1)],span(.35,.8),[.022,.008],2,t+1.6);
  const mesh=(s,blending,fragment,name,order)=>{
    const g=new T.InstancedBufferGeometry();
    g.setAttribute('position',new T.Float32BufferAttribute([-1,-1,0,1,-1,0,1,1,0,-1,1,0],3));g.setIndex([0,1,2,0,2,3]);
    for(const k of ['a','b','c'])g.setAttribute(k,new T.InstancedBufferAttribute(new Float32Array(s[k]),4));
    g.instanceCount=s.a.length/4;
    const m=new T.Mesh(g,new T.ShaderMaterial({uniforms,transparent:true,depthWrite:false,side:T.DoubleSide,...(blending===T.AdditiveBlending?{blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneFactor,blendSrcAlpha:T.ZeroFactor,blendDstAlpha:T.OneFactor}:veil),
      vertexShader:`attribute vec4 a,b,c;uniform float quakeTime;varying vec2 st;varying float age,kind,mine,clear_;varying vec3 site;${nearby}
        float h1(float n){return fract(sin(n*127.1)*43758.5453);}
        void main(){
          float s=quakeTime-a.w,id=a.x*7.3+a.z*3.1+b.w,turn=floor(s/b.w);
          age=fract(s/b.w);kind=c.z;mine=h1(id+turn);
          bool off=s<0.||quakeTime-age*b.w>c.w;
          vec3 p=a.xyz;
          p.x+=(h1(id+turn*1.7)-.5)*.35*step(turn,1e6)*step(.5,turn);
          float k=age*b.w;
          ${name==='soft'?'p+=vec3(b.x*k,b.y*(1.-exp(-k*.85))/.85,b.z*k);p.x+=.10*sin(k*1.7+id)*k;':
            'if(kind>=2.){p+=vec3(b.x,0.,b.z)*k;p.y+=b.y*k-2.9*k*k;}else{p+=b.xyz*k;p.x+=.12*sin(k*4.+id)*k;}'}
          float size=mix(c.x,c.y,${name==='soft'?'sqrt(age)':'age'});
          vec3 right=vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0]),up=vec3(viewMatrix[0][1],viewMatrix[1][1],viewMatrix[2][1]);
          float w=mine*6.28+age*(mine-.5)*2.2,cs=${name==='soft'?'cos(w)':'1.'},sn=${name==='soft'?'sin(w)':'0.'};
          vec2 q=mat2(cs,-sn,sn,cs)*position.xy;st=position.xy;
          ${name==='soft'?'if(kind==0.)q=position.xy*vec2(.62,2.3);':'if(kind==0.)q=vec2(q.x*.8,q.y*1.55+.85);if(kind==2.)q.y*=2.2;if(kind==3.)q*=.7+.6*mine;'}
          site=p+(right*q.x+up*q.y)*size;
          clear_=nearby(viewMatrix*vec4(p,1.),${name==='soft'?'1.1+size,2.6+size*1.6':'.3,.9'});
          gl_Position=off||clear_<=0.?vec4(2.,2.,2.,1.):projectionMatrix*viewMatrix*vec4(site,1.);
        }`,
      fragmentShader:`uniform float quakeTime;uniform vec2 quakeHeat;uniform vec4 quakePower;varying vec2 st;varying float age,kind,mine,clear_;varying vec3 site;
        float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
        float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}
        void main(){float kd=floor(kind+.5);   // (in perspective a whole number arrives a hair beside itself)
${fragment}}`}));
    m.name='Cataclysm '+name;m.frustumCulled=false;m.renderOrder=order;
    return m;
  };
  const cloud=mesh(soft,T.NormalBlending,`
    float r=length(st),f=.55*n(st*2.1+mine*40.)+.3*n(st*4.7+mine*17.-age)+.15*n(st*9.+mine*9.);
    float a=(1.-smoothstep(.12,1.,r+.55*(.5-f)))*smoothstep(0.,.14,age)*pow(1.-age,1.35);
    if(a<.004)discard;
    float up=site.y-quakeHeat.y,glow=quakeHeat.x*exp(-max(up,0.)*.85);
    float day=quakePower.z;
    vec3 col;float dense;
    if(kd==0.){col=vec3(.030,.035,.048)+vec3(.10,.018,.001)*glow+vec3(.30,.24,.17)*day;dense=.26;}
    else if(kd==1.){col=vec3(.017,.016,.020)*(.6+1.5*f)+vec3(.05,.045,.045)*day*.3+vec3(.30,.036,.002)*glow*(.15+.85*f*f);dense=mix(.78,.42,day);}
    else if(kd==2.){col=vec3(.020,.019,.021)+vec3(.20,.14,.09)*day+vec3(.20,.05,.01)*glow;dense=.72;}
    else{col=vec3(.050,.060,.085)+vec3(.42,.36,.32)*day;dense=.55;}
    gl_FragColor=vec4(col*(.75+.5*f),a*dense*clear_);`,'soft',8);
  const fire=mesh(hot,T.AdditiveBlending,`
    float r=length(st*vec2(1.,kd==0.?.8:1.)),a;vec3 col;
    if(kd==0.){
      if(quakeHeat.y<-.12)discard;
      float f=n(vec2(st.x*2.3+mine*30.,st.y*1.6-age*3.4+mine*11.)),body=1.-smoothstep(.15,.95,abs(st.x)*(1.15+.9*max(0.,st.y))+max(0.,st.y)*.55+.7*(.5-f));
      a=body*smoothstep(0.,.15,age)*(1.-age)*smoothstep(-1.,-.35,st.y);col=mix(vec3(.80,.055,.001),vec3(1.35,.36,.012),smoothstep(.28,.85,body*f*1.7));
    }else if(kd==1.){a=(1.-smoothstep(.1,1.,r))*(1.-age)*step(.25,fract(mine*7.+age*5.));col=vec3(3.2,.85,.08)*quakeHeat.x;}
    else if(kd==2.){a=(1.-smoothstep(.05,1.,r))*(1.-age);col=mix(vec3(5.,6.2,8.),vec3(6.,2.6,.5),age);}
    else{a=step(abs(st.x)+abs(st.y)*.8,.8)*(1.-smoothstep(.8,1.,age));col=vec3(.10,.085,.07)*(.35+quakePower.z)+vec3(.18,.04,.004)*quakeHeat.x;}
    if(a<.004)discard;
    gl_FragColor=vec4(col*a*clear_,0.);`,'hot',9);
  const group=new T.Group();group.name='Cataclysm air';group.add(cloud,fire);
  return {group,step(m){group.visible=m.wreck&&m.t>8;}};
}
