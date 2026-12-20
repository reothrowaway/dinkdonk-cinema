import * as T from 'three';

// Glass centers from the winter lobby export. Front faces look down +Z,
// returns down +X. Stay between the glass and the first strip of trim.
const panes=[];
function glass(id,x,y,z,w,h,side=false){
  panes.push({id,x,y,z,w,h,side});
}
function west(n){
  return 'west-'+String(n).padStart(3,'0');
}
for(const n of [0,1,2,3,11,12,13,22,23,24,25]){
  glass(west(n),-4.55+(n%11)*.85,1.23835+Math.floor(n/11)*.74845,8.7625,.51,.4355);
} // .014 belongs to the binoculars
glass('east-057',18.50,1.667,6.5625,.48,.3674);
glass('east-048',19.35,.9322,6.5625,.48,.3674);
glass('east-059',20.20,1.667,6.5625,.48,.3674);
glass('east-076',22.0625,2.3474,5.90,.45,.3674,true);
glass('cafe',-6.925,.4015,7.477,.83,.585);
glass('cabge',-2.165,.429,8.899,.73,.6396);
// B95. The other distant blocks are behind the roof and the big sign.
glass('sky-03',-7.7928,1.13,-.665,.13,.1,true);
glass('sky-05',-9.5158,.23,-.142,.13,.1);
glass('sky-07',-8.9158,.53,-.142,.13,.1);
glass('sky-11',-9.6578,.53,.885,.13,.1,true);
glass('sky-17',-10.3717,.83,2.135,.13,.1,true);
glass('sky-18',-10.3717,.83,2.735,.13,.1,true);
glass('sky-28',-10.152,2.03,3.985,.13,.1,true);

// Activity attribute: effect number, elapsed seconds, fade, light modulation.
const effect={warm:1,dark:2,tv:3,walk:4,cat:5,smoker:6,party:7,curtain:8,bulb:9};
// One street-wide slot. A visit can move within its group of three, so
// even the closest visits to the same pane are ten slots apart.
const visits=[
  [west(23),'walk',10],['east-076','smoker',30],['cabge','bulb',8],
  [west(13),'cat',45],['east-048','curtain',18],[west(24),'bulb',8],
  ['east-057','party',52],['cafe','walk',12],[west(12),'curtain',21],
  [west(25),'bulb',9],[west(1),'walk',11],[west(11),'curtain',17]
];
const preview=[[west(23),'walk',6.4],[west(13),'cat',3],['east-057','party',5.7],
  ['east-076','smoker',3],['sky-03','warm',1]];
// Stable per-pane offsets, including when a screen joins partway through.
function hash(s){
  let h=2166136261;
  for(let i=0;i<s.length;i++)h=Math.imul(h^s.charCodeAt(i),16777619);
  h=Math.imul(h^(h>>>16),0x7feb352d);
  h=Math.imul(h^(h>>>15),0x846ca68b);
  return ((h^(h>>>16))>>>0)/4294967296;
}
const fade=t=>T.MathUtils.smoothstep(t,0,1);
function schedule(q,levels){
  const seed=q.get('k')||'local';
  const mode=q.get('lifetest'), offset=hash(seed)*108;
  const test=mode==='1'||mode==='all'||Object.hasOwn(effect,mode)?mode:null;
  const pin=q.get('pane')||visits.find(v=>v[1]===test)?.[0]||west(3);
  const at=Number(q.get('at'));
  // First six are the old L9 shader levels, in uniform order. They adjust
  // the existing emission behind the new quads, including the 1.8 s fade.
  const switches=[24,25,12,23,13,2].map(west);
  const lamps=[...switches,west(0),west(22),'east-059',...panes.filter(p=>p.id.startsWith('sky-')).map(p=>p.id)]
    .map(id=>({id,shift:hash(seed+id)*1440}));
  let second,show;
  function plan(now){
    const t=now+offset, slot=Math.floor(t/108), group=Math.floor(slot/3);
    const i=group%4*3+(slot+Math.floor(hash(seed+'group'+group)*3))%3;
    const [id,kind,length]=visits[i];
    show={id,kind,length,start:slot*108-offset+5+Math.floor(hash(seed+'start'+slot)*21)};
    // Alternate on/off at a jittered boundary in each twelve-minute
    // interval. The previous boundary is always at least six minutes back.
    for(const lamp of lamps){
      const k=Math.floor((now+lamp.shift)/720);
      lamp.start=k*720-lamp.shift+Math.floor(hash(seed+lamp.id+'/'+k)*360);
      lamp.target=k%2;
    }
  }
  return (now,paint)=>{
    if(Math.floor(now)!==second){second=Math.floor(now);plan(second)}
    for(let i=0;i<lamps.length;i++){
      const {id,start,target}=lamps[i];
      const a=fade((now-start)/1.8);
      const value=test==='1'?1:test?0:target?a:1-a;
      if(i<switches.length)levels[i]=value;
      else if(value)paint(id,id==='east-059'?'warm':'dark',0,value);
    }
    const tvTime=test?2:now+offset;
    paint(west(3),'tv',tvTime,1);
    if(test==='all'){
      for(const [id,kind,t] of preview)paint(id,kind,t,1);
    }else if(test&&test!=='1'){
      paint(pin,test,Number.isFinite(at)?Math.max(0,at):0,1);
    }else if(!test){
      const t=now-show.start;
      if(t>=0&&t<show.length)paint(show.id,show.kind,t,fade(Math.min(t,show.length-t)/1.6));
    }
  };
}

const fragmentShader=`
  uniform sampler2D atlas;
  varying vec2 vUv;
  varying vec4 event;
  vec4 tile(float id,vec2 p){
    vec2 cell=vec2(mod(id,3.),floor(id/3.));
    return texture2D(atlas,(cell+.016+.968*clamp(p,0.,1.))/3.);
  }
  // Diffusion through sheer fabric, measured in the walker's local UV.
  float shadow(vec2 p){
    vec2 d=vec2(.014,0.);
    return .28*tile(4.,p).a+.18*(tile(4.,p-d).a+tile(4.,p+d).a+
      tile(4.,p-d.yx).a+tile(4.,p+d.yx).a);
  }
  void main(){
    vec2 p=vUv;
    float kind=floor(event.x+.5), t=event.y;
    vec3 rgb=tile(0.,p).rgb*vec3(1.95,1.35,.93);
    if(kind==2.)rgb=tile(8.,p).rgb*.25;
    if(kind==3.){
      float scene=smoothstep(.15,.83,event.w);
      rgb=tile(1.,p).rgb*mix(vec3(.04,2.4,1.6),vec3(7.5,.085,3.8),scene);
    }
    if(kind==4.||kind==5.||kind==6.||kind==7.){
      vec2 uv=p;
      float sprite=3.;
      if(kind==4.||kind==5.){
        float folds=.93+.07*cos(35.*p.x+sin(3.*p.y));
        rgb*=vec3(4.,2.55,1.52)*folds;
      }
      if(kind==4.){
        uv.x=(uv.x+.95-.185*t-.4)*1.1+.4;
        uv.y=uv.y*1.14+.018*sin(t*7.);
      }else if(kind==5.){
        float twitch=sin(t*3.)*smoothstep(.3,.9,sin(t*.85)+.32*sin(t*.4));
        uv.y+=.065*twitch*(1.-smoothstep(.05,.4,p.x));
      }else if(kind==6.){
        sprite=5.;
        uv.x+=.057;
        rgb*=.25;
      }else{
        sprite=7.;
        float phase=t*3.2-18.24;
        float shift=.30*sin(phase)+.095*sin(phase*.47);
        vec3 gel=tile(2.,vec2(1.55*p.x-.29+shift,p.y)).rgb;
        rgb=pow(gel,vec3(1.7))*vec3(3.2,3.8,3.3);
        rgb.b*=1.+.62*sin(phase+2.);
        // This higher bay has blinds over its top half. Let the heads
        // bob in the clear strip above the sill.
        uv.x=1.21*p.x-.16;
        uv.y=1.12*uv.y+.155+.037*sin(t*4.+floor(uv.x*3.)*2.);
      }
      vec4 figure=kind==4. ? vec4(.094,.032,.011,shadow(uv)) : tile(sprite,uv);
      rgb=mix(rgb,figure.rgb,figure.a);
      if(kind==6.){
        // The side pane projects to 27 px across and 27 px tall at 1x.
        vec2 delta=uv-vec2(.799,.611);
        float d=length(vec2(delta.x,delta.y+.5*delta.x));
        float coal=1.-smoothstep(.035,.068,d);
        rgb+=event.w*(vec3(15.,2.7,.22)*coal+vec3(3.,.18,.008)*exp(-14.*d));
      }
    }
    if(kind==4.||kind==8.){
      float width=kind==8. ? .39+.18*sin(t*1.1+p.y*.85) : .15+.023*sin(t*2.+p.y);
      vec4 fabric=tile(6.,vec2(min(p.x,1.-p.x)/width,p.y));
      rgb=mix(rgb,fabric.rgb*(kind==4. ? 2.4 : .95),fabric.a*.92);
    }
    if(kind==9.)rgb*=event.w;
    gl_FragColor=vec4(rgb,event.z);
  }
`;

export function livingWindows(root,q,page,levels){
  const positions=[],uv=[],indices=[],bounds=new Map();
  for(const {id,x,y,z,w,h,side} of panes){
    const a=positions.length/3, box=new T.Box3();
    for(const [u,v] of [[0,0],[1,0],[1,1],[0,1]]){
      const dx=w*(u-.5);
      const point=new T.Vector3(x+(side?0:dx),y+h*(v-.5),z-(side?dx:0));
      positions.push(point.x,point.y,point.z);
      uv.push(u,v);
      box.expandByPoint(point);
    }
    bounds.set(id,{box,a});
    indices.push(a,a+1,a+2,a,a+2,a+3);
  }
  const geo=new T.BufferGeometry();
  geo.setAttribute('position',new T.Float32BufferAttribute(positions,3));
  geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2));
  geo.setIndex(indices);
  const events=new T.BufferAttribute(new Float32Array(panes.length*16),4).setUsage(T.DynamicDrawUsage);
  geo.setAttribute('activity',events);
  let ready=false;
  const atlas=new T.TextureLoader().load(new URL('../roxy3d/three/p93a/panes.png',import.meta.url).href,()=>{
    ready=true;
    page.lifeOn=false; // retire the original scenery TV sheet only once its replacement is ready
  });
  atlas.colorSpace=T.SRGBColorSpace;
  atlas.generateMipmaps=false;
  atlas.minFilter=T.LinearFilter;
  const mesh=new T.Mesh(geo,new T.ShaderMaterial({
    transparent:true,depthWrite:false,uniforms:{atlas:{value:atlas}},
    vertexShader:`
      attribute vec4 activity;
      varying vec4 event;
      varying vec2 vUv;
      void main(){
        event=activity;vUv=uv;
        gl_Position=activity.z>0.?projectionMatrix*modelViewMatrix*vec4(position,1.):vec4(2.,2.,2.,1.);
      }
    `,fragmentShader
  }));
  mesh.name='LivingWindows';
  mesh.visible=false;
  mesh.frustumCulled=false; // Cull individual panes, not the street-wide bounding sphere.
  root.add(mesh);
  const frustum=new T.Frustum(), matrix=new T.Matrix4(), step=schedule(q,levels);
  function paint(id,kind,t,opacity){
    const pane=bounds.get(id);
    if(!pane||!frustum.intersectsBox(pane.box))return;
    let value=1;
    if(kind==='tv')value=hash('tv'+Math.floor(t*2.6));
    if(kind==='smoker'){
      const d=Math.min(Math.abs(t-3),Math.abs(t-11.4),Math.abs(t-23));
      value=.12+2*fade(1-d/1.7);
    }
    if(kind==='bulb'){
      const d=Math.min(Math.abs(t-2.1),Math.abs(t-2.42),Math.abs(t-3.15),Math.abs(t-5.8));
      value=.05+.95*fade(d/.16);
    }
    if(id==='cafe'||id==='cabge')opacity*=.55;
    for(let i=pane.a;i<pane.a+4;i++)events.setXYZW(i,effect[kind],t%1000,opacity,value);
    mesh.visible=true;
  }
  return camera=>{
    mesh.visible=false;
    if(!ready||!page.windowsVisible())return;
    frustum.setFromProjectionMatrix(matrix.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse));
    events.array.fill(0);
    step(page.windowTime(),paint);
    if(mesh.visible)events.needsUpdate=true;
  };
}

