// The Christmas route vehicle rigs in local coordinates (+X forward).
// Geometry is shared. Each instance reuses a finish across like parts.
import * as T from 'three';

// The traffic export contains positions only. Reconstruct the panels'
// normals and reflect the street in world space so the highlights travel
// across the clear coat as the vehicle passes each lit frontage.
function finish(source,bus,lights){
  const {name}=source,glass=name.includes('glazing'),chrome=name==='chrome';
  const coat=glass?.68:chrome?.95:name==='paint'?.52:name==='cream'?.26:.035;
  const cabin=['seat','floor','interior'].includes(name);
  const color=source.color.clone(),emissive=new T.Color(0);
  if(name==='interior'&&bus)emissive.setRGB(3.1,1.56,.54);
  const mat=new T.ShaderMaterial({
    name,side:T.DoubleSide,transparent:glass,depthWrite:!glass,
    uniforms:{coloring:{value:color},radiance:{value:emissive},coat:{value:coat},
      cabin:{value:cabin},coach:{value:bus},glazing:{value:glass},parallelView:lights.uniforms.parallelView},
    vertexShader:`varying vec3 site,body,offset;
      uniform bool coach;
      void main(){
        site=(modelMatrix*vec4(position,1.)).xyz;
        body=position;
        offset=mat3(modelMatrix)*(position*(coach?vec3(.1,0.,.46):vec3(.37,0.,.86)));
        gl_Position=projectionMatrix*viewMatrix*vec4(site,1.);
      }`,
    fragmentShader:`varying vec3 site,body,offset;
      uniform vec3 coloring,radiance;
      uniform float coat,parallelView;
      uniform bool cabin,coach,glazing;
      float shine(vec3 ray,vec3 source){
        return pow(max(0.,dot(ray,normalize(source))),5.);
      }
      void main(){
        vec3 n=normalize(cross(dFdx(site),dFdy(site)));
        vec3 axis=vec3(viewMatrix[0][2],viewMatrix[1][2],viewMatrix[2][2]);
        vec3 eye=mix(normalize(cameraPosition-site),axis,parallelView);
        float h=body.y/(coach?.91:.42);
        float x=site.x;
        float gate=exp(-.29*(x-9.45)*(x-9.45));
        float shop=exp(-.24*(x+3.72)*(x+3.72));
        float pole=exp(-.92*(x-5.06)*(x-5.06));
        // Bend the reflected normal around the car, including when it
        // turns on the route. Keep the actual panel edges from the mesh.
        float top=max(0.,n.y);
        float shoulder=1.-smoothstep(0.,.32,abs(h-.59));
        vec3 curve=offset;
        curve.y=(1.-top)*(.34*shoulder-.14);
        n=normalize(n+curve*min(1.,coat*2.));
        vec3 ray=reflect(-eye,n);
        float fresnel=pow(1.-clamp(dot(n,eye),0.,1.),4.);
        // Broad sky and frontage reflections. The warm lobe follows
        // the direction of each light, never a repeated world-space mask.
        vec3 sky=normalize(vec3(-.34,.83,.47));
        float key=max(0.,dot(n,sky));
        vec3 warm=vec3(1.,.51,.21);
        vec3 spill=warm*(.49*gate+.38*shop+.72*pole);
        vec3 light=vec3(.046,.068,.12)+vec3(.18,.26,.45)*key+spill*(.18+.68*max(0.,n.y));
        light*=.27+.73*smoothstep(.03,.86,h);
        if(cabin&&coach)light+=vec3(1.22,.58,.21)*(.22+.78*key);
        if(coach&&body.y>.86&&body.y<.89){
          vec2 vent=max(abs(body.xz-vec2(-.3,.04))-vec2(.325,.23),0.);
          light*=1.-.77*exp(-dot(vent,vent)*96.);
        }
        float skyGloss=pow(max(0.,dot(ray,normalize(vec3(-.74,.61,-.27)))),14.);
        vec3 env=vec3(.032,.042,.071)*(.29+.52*max(0.,ray.y)+3.6*skyGloss);
        float reflection=gate*shine(ray,vec3(9.45,2.1,8.7)-site)
          +shop*shine(ray,vec3(-3.72,1.8,9.1)-site)
          +pole*shine(ray,vec3(5.06,1.72,10.1)-site);
        env+=warm*.56*reflection;
        float gloss=coat*(.42+fresnel)*smoothstep(.04,.44,h);
        if(!coach&&coat>.5){
          // The cabin shades the inboard ends of the hood and trunk.
          // Let light catch the shoulder above the darker lower doors.
          float deck=top*(1.-smoothstep(.66,.93,h));
          float occlusion=deck*(1.-smoothstep(.42,.73,abs(body.x)));
          float shade=(.57+.18*top+.28*shoulder)*(1.-.57*occlusion);
          // Local bounce from the rear lamps on the trunk and fenders.
          light+=vec3(.28,.019,.008)*smoothstep(.57,.84,-body.x)*smoothstep(.2,.6,h);
          light*=shade;
          gloss*=shade;
        }
        vec3 surface=coloring*light+gloss*env;
        if(glazing){
          float pane=smoothstep(.485,.755,site.y);
          float lamp=.63+.37*cos(body.x*14.);
          surface=env*.22+(coach?vec3(1.,.454,.122)*(.023+1.51*pane*pane*lamp):vec3(.009,.013,.024));
        }
        float peak=max(radiance.r,max(radiance.g,radiance.b));
        gl_FragColor=vec4(surface+radiance,glazing?.37+.26*fresnel:1.+smoothstep(2.,3.,peak));
      }`
  });
  mat.forceSinglePass=true;
  mat.color=color;mat.emissive=emissive;
  return mat;
}

export function vehicles(scene,extras,traffic,sirens,groundHeight,preview,lights){
  const active=new Map(),idle=[];
  const road=lights?.uniforms;
  const trim=extras.getObjectByName('Trim');
  if(preview&&trim)scene.add(trim);
  // Share the fleet markings even when a pooled sedan changes duty.
  const labels=new Map();
  function sign(root,text,w,h,x,y,z,angle){
    if(!labels.has(text)){
      const cv=document.createElement('canvas');
      cv.width=256;cv.height=64;
      const ctx=cv.getContext('2d');
      ctx.fillStyle=text==='TAXI'?'#ffcd52':text==='POLICE'?'#eeeeea':'#181918';
      ctx.fillRect(0,0,256,64);
      ctx.fillStyle=/TAXI|POLICE/.test(text)?'#151a22':'#ffb548';
      ctx.font='bold 54px sans-serif';ctx.textAlign='center';
      ctx.fillText(text,128,52,244);
      const map=new T.CanvasTexture(cv);
      map.colorSpace=T.SRGBColorSpace;
      labels.set(text,new T.MeshBasicMaterial({map}));
    }
    const panel=new T.Mesh(new T.PlaneGeometry(w,h),labels.get(text));
    panel.position.set(x,y,z);panel.rotation.y=angle;
    root.add(panel);
  }
  function instance(bus){
    const root=extras.getObjectByName(bus?'Bus':'Car').clone();
    const parts={root,bus};
    function part(id,x,y,z=0){
      const o=extras.getObjectByName(id).clone();
      root.add(o);o.position.set(x,y,z);
      return o;
    }
    const r=bus?.115:.091;
    parts.axles=[part(bus?'BusFront':'CarFront',bus?.82:.5376,r),
      part(bus?'BusRear':'CarRear',bus?-.83:-.5376,r)];
    if(bus)parts.doors=[part('BusDoorFront',1.21,0,-.415),part('BusDoorRear',.88,0,-.415)];
    root.traverse(o=>{
      if(!o.isMesh)return;
      const name=o.material.name;
      if(lights||['paint','amber','tail','headlamp','sign'].includes(name)){
        o.material=parts[name]??=(lights?finish(o.material,bus,lights):o.material.clone());
        if(name==='headlamp'&&lights)o.material.emissive.setRGB(10.,7.4,4.2);
        else if(name==='headlamp')o.material.emissive.set(0xffedc2);
        if(name==='sign')o.material.emissive.set(0xe4a352);
      }
    });
    const bar=new T.Group();
    for(const x of [-1,1]){
      const light=new T.Mesh(new T.BoxGeometry(.115,.055,.17),new T.MeshStandardMaterial({color:x<0?0xc51017:0x1655dc}));
      light.position.set(0,.448,x*.093);bar.add(light);
    }
    root.add(bar);parts.bar=bar;
    if(bus){
      for(const side of [-1,1]){
        sign(root,side>0?'05 DINK DONK':'DGG 05',.49,.083,side*1.345,.789,0,side*Math.PI/2);
        sign(root,'d.gg TRANSIT',.92,.108,-.13,.332,side*.431,side>0?0:Math.PI);
      }
    }else{
      parts.taxi=new T.Group();parts.patrol=new T.Group();
      root.add(parts.taxi,parts.patrol);
      const box=new T.Mesh(new T.BoxGeometry(.27,.088,.14),new T.MeshStandardMaterial({color:0xffba24}));
      box.position.set(0,.46,0);parts.taxi.add(box);
      for(const side of [-1,1]){
        const yaw=side>0?0:Math.PI;
        sign(parts.taxi,'TAXI',.266,.083,0,.46,.072*side,yaw);
        sign(parts.patrol,'POLICE',.49,.105,0,.198,.374*side,yaw);
      }
    }
    parts.color=parts.paint.color.clone();
    return parts;
  }
  // Reuse the same lit fleet, axles and road reflections. Route vehicles
  // have stable identities and never enter the live traffic simulation.
  const convoy=[{type:'bus',sign:1},{type:'sedan',sign:-1}];
  const drive=(t,approach)=>{
    const fleet=approach?convoy:traffic;
    if(approach){
      const [x,z,yaw,u,v]=approach;
      convoy[0].u=x;convoy[0].lane=z;convoy[0].yaw=yaw;
      convoy[1].u=u;convoy[1].lane=v;
    }
    if(road)road.motorCount.value=0;
    for(const [v,car] of active)if(v.gone||!fleet.includes(v)){
      scene.remove(car.root);idle.push(car);active.delete(v);
    }
    for(const v of fleet){
      if(v.gone)continue;
      let car=active.get(v);
      if(!car){
        const bus=v.type==='bus',i=idle.findIndex(c=>c.bus===bus);
        car=i<0?instance(bus):idle.splice(i,1)[0];
        active.set(v,car);scene.add(car.root);
        car.variant=null;
      }
      const {root,tail,amber,bar}=car;
      const variant=sirens.some(s=>s.v===v)?'patrol':v.type;
      if(variant!==car.variant||v.paint!==car.ordered){
        car.variant=variant;car.ordered=v.paint;
        car.paint.color.copy(car.color);
        if(variant==='taxi')car.paint.color.set(0xffb019);
        if(v.paint!==undefined)car.paint.color.set(v.paint);
        else if(variant==='sedan_a')car.paint.color.set(0x953644);
        if(variant==='patrol')car.paint.color.set(0x182338);
        if(car.taxi)car.taxi.visible=variant==='taxi';
        if(car.patrol)car.patrol.visible=variant==='patrol';
      }
      root.position.set(v.u,groundHeight(v.u,v.lane)+.008,v.lane);
      root.rotation.y=v.sign<0?Math.PI:approach?v.yaw:0;
      for(const axle of car.axles)axle.rotation.z=-v.sign*v.u/axle.position.y;
      if(car.doors){
        const angle=v.open?1.38:0;
        car.doors[0].rotation.y=angle;
        car.doors[1].rotation.y=-angle;
      }
      const brake=v.lightMode==='brake',blink=(v.signalling||v.lightMode==='ind')&&Math.floor(t/400)%2===0;
      if(lights)tail.emissive.setRGB(brake?10:3.3,brake?.13:.027,.012);
      else tail.emissive.set(brake?0xff1610:0x620606);
      amber.emissive.set(blink?0xff9600:0x351202).multiplyScalar(lights&&blink?5:1);
      bar.visible=variant==='patrol';
      if(road&&road.motorCount.value<8){
        const i=road.motorCount.value++,motors=road.motorists.value,flash=road.signals.value;
        motors[4*i]=v.u;motors[4*i+1]=v.lane;
        motors[4*i+2]=v.sign*(car.bus?1.34:.86);motors[4*i+3]=brake?1:0;
        flash[2*i]=blink?1:0;flash[2*i+1]=bar.visible?(Math.floor(t/250)%2?1:-1):0;
      }
      if(bar.visible)bar.children.forEach((lamp,i)=>{
        lamp.material.emissive.copy(lamp.material.color).multiplyScalar(Math.floor(t/250)%2===i?3:.1);
      });
    }
  };
  // The taxi sign, siren bar and lettering have their own materials. Show one car and one bus with every part to
  // the loading warm-up, so the first one on the street compiles nothing. Returns the call that parks them.
  drive.showcase=()=>{
    const cars=[instance(false),instance(true)],drawn=[];
    for(const car of cars){
      for(const part of [car.bar,car.taxi,car.patrol])if(part)part.visible=true;
      car.root.traverse(o=>{if(o.isMesh&&o.frustumCulled){o.frustumCulled=false;drawn.push(o);}});
      scene.add(car.root);
    }
    return ()=>{
      for(const o of drawn)o.frustumCulled=true;
      for(const car of cars){scene.remove(car.root);car.variant=null;idle.push(car);}
    };
  };
  return drive;
}
