import * as T from 'three';
import {windCarving,snowLattice} from './three-snow.js';

// Only the foot and lower shaft of the cafe streetlight survived in
// HouseLights. Continue that shaft to the original square lantern.
function cafeLamp(root){
  const lamp=new T.Group();
  lamp.name='CafeLamp';
  lamp.position.set(-4.35,0,9.725);
  const metal=new T.MeshBasicMaterial({color:0x49332a});
  const glass=new T.ShaderMaterial({
    vertexShader:`void main(){gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
    fragmentShader:`void main(){gl_FragColor=vec4(9.,5.3,1.75,2.);}`
  });
  function section(y,top,bottom,height,sides,material){
    const piece=new T.Mesh(new T.CylinderGeometry(top,bottom,height,sides),material);
    piece.position.y=y;lamp.add(piece);
  }
  section(1.071,.019,.025,.59,8,metal);
  section(1.363,.119,.078,.037,4,metal);
  section(1.474,.174,.114,.19,4,glass);
  section(1.595,.034,.187,.055,4,metal);
  root.add(lamp);
}

// Lamp centers measured on the Christmas mesh. Width is the full halo
// diameter in room units, so the footprints grow with the camera.
export async function winterDetails(root,marquee,lights,url,fade,treeFade){
  await snowRolls(root,marquee,url,fade,lights.uniforms);
  const res=await fetch(url('p72/lenses.json'));
  if(!res.ok)throw Error('Missing winter lamp positions');
  const lamps=await res.json(),pixels={value:540},canopyFade={value:1};
  const tree=root.getObjectByName('Tree'),boughs=root.getObjectByName('Dressing6993');
  // Match the existing fairy-light lenses on the three trimmed fans.
  // These fans disappear separately when the tree turns for the flight.
  const fans={value:1};
  lamps.push([10.091,1.721,6.958,.119,1.30,-2],[10.091,1.739,6.821,.129,1.30,-2],
    [9.998,1.365,6.984,.125,1.30,-2],[10.091,1.451,6.946,.115,1.30,-2],
    [9.908,1.127,6.996,.122,1.30,-2],[10.051,1.231,6.958,.126,1.30,-2]);
  const trunk=new T.Vector3(9.94,0,6.08);
  cafeLamp(root);
  // Glass-front sill bulbs belong to the same fade as the marquee.
  for(let i=0;i<53;i++){
    const x=3.1+i*.187;
    if(i<=28||i>=41)lamps.push([x,.173,9.12,.32,.78,4]);
  }
  lamps.push([-4.35,1.474,9.73,.88,.88,-1],[5.07,2.475,10.37,.68,.89,-1]);
  for(const canopy of [false,true]){
    const pos=[],data=[],fir=[];
    for(const [x,y,z,size,power,group] of lamps){
      if((group>=0)!==canopy)continue;
      pos.push(x,y,z);data.push(size,power,group);
      if(power===.98)fir.push(x,y,z);
    }
    sprigs(canopy?marquee:root,fir,canopy,fade);
    const geo=new T.BufferGeometry();
    geo.setAttribute('position',new T.BufferAttribute(new Float32Array(pos),3));
    geo.setAttribute('lamp',new T.BufferAttribute(new Float32Array(data),3));
    const mat=new T.ShaderMaterial({
      depthWrite:false,transparent:true,blending:T.AdditiveBlending,
      uniforms:{pixels,treeFade,fans,firMatrix:{value:tree.matrixWorld},rimSpill:lights.uniforms.rimSpill,bulbs:lights.uniforms.bulbs,alpha:canopy?canopyFade:{value:1}},
      vertexShader:`
        attribute vec3 lamp;
        uniform float pixels,bulbs[4],treeFade,fans;
        uniform mat4 firMatrix;
        uniform vec2 rimSpill;
        varying float gain;
        void main(){
          bool fir=lamp.z!=-2.&&position.x>8.85&&position.x<10.25&&position.z>4.75&&position.z<6.87;
          vec4 point=vec4(position,1.);
          if(fir)point=firMatrix*point;
          vec4 p=modelViewMatrix*point;
          p.z+=min(.085,lamp.x*.245);
          gl_Position=projectionMatrix*p;
          gl_PointSize=clamp(pixels*projectionMatrix[1][1]*lamp.x/gl_Position.w,1.,512.);
          gain=lamp.y*(lamp.y>1.2&&lamp.z<0.?.37:.56);
          if(fir)gain*=treeFade;
          if(lamp.z==-2.)gain*=fans*treeFade;
          if(lamp.z>=0.&&lamp.z<4.)gain*=bulbs[int(lamp.z)];
          if(lamp.z>=0.)gain*=mix(rimSpill.x,rimSpill.y,smoothstep(7.5,11.5,position.x));
        }`,
      fragmentShader:`
        uniform float alpha;
        varying float gain;
        void main(){
          vec2 uv=2.*gl_PointCoord-1.;
          float r=dot(uv,uv);
          float a=max(0.,exp(-4.8*r)-.0083);
          float core=1.-smoothstep(.06,.20,r);
          gl_FragColor=vec4(vec3(1.,.51,.153)+core*vec3(1.6,.89,.26),gain*a*alpha);
        }`
    });
    const sprite=new T.Points(geo,mat);
    sprite.name='Halo'+(canopy?'Marquee':'Lamps');
    sprite.renderOrder=4;
    (canopy?marquee:root).add(sprite);
  }
  const stands=tree.parent;
  return (height,opacity,row)=>{
    pixels.value=height*.5;canopyFade.value=opacity;
    if(tree.parent!==stands){boughs.visible=true;fans.value=1;return;}   // (the cataclysm has it: it has fallen and lies where it fell, three-ruins.js)
    // The export has a flat side and a separate patch of trimmed front boughs.
    // Turn the full side toward the doors under cover of the marquee. Restore
    // the room pose while the fir is faded out. Both directions use the same rows.
    const yaw=row<806?-1.25*T.MathUtils.smoothstep(row,376,430):0;
    if(tree.rotation.y!==yaw){
      tree.rotation.y=yaw;
      tree.position.copy(trunk).applyQuaternion(tree.quaternion).negate().add(trunk);
      boughs.visible=yaw===0;
      fans.value=boughs.visible?1:0;
    }
  };
}


// Blizzard on the marquee (owner, 22 Dec 2026, queue 130): two or three broad drifts laid across the canopy by the wind, a
// long windward slope and a shorter lee side, flat at every edge so the snow stays on the roof. Same field for shape and light.
const canopyDrift=`
  float canopyDrift(vec2 q){
    float s=q.x*.93+.62*(q.y-9.7)+.10*sin(2.1*q.x-3.4*q.y);
    float w=2.35*s+.55*sin(1.07*s+.8);
    float broad=.5+.5*sin(w+.52*sin(w));
    float small=sin(5.1*s+1.9*q.y+.9*sin(2.3*q.x));
    float hold=smoothstep(7.13,7.62,q.x)*(1.-smoothstep(11.30,11.86,q.x))*smoothstep(8.93,9.18,q.y)*(1.-smoothstep(10.06,10.42,q.y));
    return hold*(.022+.165*pow(broad,1.7)+.017*small);
  }`;

// Three indexed strips share one linear Cycles sheet. The first is mounted
// on the fading marquee. The other two follow the back and return cornices.
async function snowRolls(root,marquee,url,fade,{rimSpill,blizzard}){
  const [res,map]=await Promise.all([fetch(url('p73/rolls.bin')),
    new T.TextureLoader().loadAsync(url('p73/wrap.png').href)]);
  if(!res.ok)throw Error('Missing winter cornice mesh');
  map.flipY=false;
  const bytes=await res.arrayBuffer();
  let off=0;
  function take(Type,count){
    const data=new Type(bytes,off,count);
    off+=data.byteLength;
    return data;
  }
  for(const name of ['CanopyDrift','WinterCanopy']){
    const old=root.getObjectByName(name);
    if(old)old.visible=false;
  }
  const icicles=[];
  for(let strip=0;strip<3;strip++){
    const [n,count]=take(Uint32Array,2);
    const geo=new T.BufferGeometry();
    geo.setAttribute('position',new T.BufferAttribute(take(Float32Array,3*n),3));
    geo.setAttribute('uv',new T.BufferAttribute(take(Float32Array,2*n),2));
    geo.setIndex(new T.BufferAttribute(take(Uint16Array,count),1));
    geo.computeVertexNormals();
    const canopy=strip===0;
    const mat=new T.ShaderMaterial({
      transparent:canopy,side:T.DoubleSide,
      uniforms:{rimSpill,blizzard,snowLattice,strip:{value:strip},wrap:{value:map},alpha:{value:1},canopy:{value:canopy}},
      vertexShader:`
        uniform float blizzard;
        uniform int strip;
        varying vec3 curl;
        varying vec2 st;
        varying vec3 p,n;
        ${canopyDrift}
        void main(){
          p=position;n=normal;st=uv;
          curl=vec3(0.);
          if(blizzard>0.){
            // The two wall strips have 37 points per section. Sweep a
            // solid rolled lip up from the roof and tuck it under at the
            // original rail, never extending into the cutaway.
            float arc=strip==2?p.z:p.x;
            float t=strip==0?clamp((p.z-8.92)/1.52,0.,1.):float(gl_VertexID%37)/36.;
            float phase=5.72*arc+1.23*sin(2.37*arc)+.32*sin(4.7*arc)+.91*t*t;
            float lobe=sqrt(max(.0,.5+.5*cos(phase)));
            float wave=.019*sin(11.*arc)+.029*cos(3.1*arc);
            curl=vec3(arc,t,lobe);
            if(strip==0){
              p.y+=blizzard*canopyDrift(p.xz)*smoothstep(-.05,.6,n.y);
              // The far right corner overhangs the end trim. Let only its outer rim hang lower, over the gap behind the last bulb.
              p.y-=blizzard*.09*smoothstep(11.82,11.90,p.x)*(1.-smoothstep(9.25,9.6,p.z));
            }else{
              float front=smoothstep(.33,1.,t);
              float over=-.81+1.018*sin(1.97*t)+(.129+wave)*lobe*front;
              float top=3.305+(.456+.074*lobe+wave)*sin(3.13*pow(t,1.31));
              top+=.099*front*(1.-lobe)-.041*lobe*front;
              float along=arc+(.028*sin(phase)+.064)*front;
              vec3 swept=strip==1?vec3(along,top,over):vec3(over,top,along);
              p=mix(p,swept,blizzard);
            }
          }
          gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);
        }`,
      fragmentShader:`
        ${windCarving}
        varying vec3 curl;
        uniform sampler2D wrap;
        uniform vec2 rimSpill;
        uniform float alpha;
        uniform bool canopy;
        varying vec2 st;
        varying vec3 p,n;
        ${canopyDrift}
        vec3 light(vec2 uv){
          vec3 a=texture2D(wrap,uv).rgb;
          return 4.*a*a;
        }
        void main(){
          vec3 N=normalize(n);
          vec3 key=normalize(vec3(-.73,.69,-.47));
          float up=clamp(.54+.46*dot(N,key),0.,1.);
          float edge=pow(max(0.,1.-abs(dot(N,normalize(cameraPosition-p)))),2.);
          // Forward scatter across the powder above the row of filaments.
          vec2 r=vec2(4./1024.,4./512.);
          vec3 spill=.44*light(st)+.14*(light(st+vec2(r.x,0.))+light(st-vec2(r.x,0.))
                       +light(st+vec2(0.,r.y))+light(st-vec2(0.,r.y)));
          float frost=.83+.05*sin(15.*p.x+sin(11.*p.z))+.045*cos(19.*p.z+sin(8.*p.x));
          // Cool lee sides, soft peach ridges catching the sign bounce.
          float crest=smoothstep(.743,.957,up);
          vec3 sky=mix(vec3(.084,.082,.30),vec3(.38,.39,1.14),up*up);
          // Windward shoulders receive a longer path of warm scattered light.
          if(canopy){
            float shoulder=smoothstep(3.355,3.535,p.y)*smoothstep(.52,.96,N.y);
            crest+=.52*shoulder;
          }
          vec3 warm=vec3(1.05,.35,.098)*crest;
          vec3 snow=sky*(canopy?1.14:.62)+warm+vec3(.12,.08,.113)*edge;
          if(canopy)spill*=mix(rimSpill.x,rimSpill.y,smoothstep(7.5,11.5,p.x));
          snow+=spill*vec3(1.61,1.06,.93)*(canopy?.54+1.25*crest:1.48+.38*crest)/(1.+.5*spill.r);
          if(canopy){
            float d=abs(p.z-10.17);
            float bulb=fract((p.x-7.35)*23./4.30+.5)-.5;
            float glow=exp(-6.*d)*(.36+.64*exp(-16.*bulb*bulb));
            snow+=vec3(1.,.45,.19)*glow*mix(rimSpill.x,rimSpill.y,smoothstep(7.5,11.5,p.x));
          }
          if(blizzard>0.){
            float arc=curl.x,t=curl.y,lobe=curl.z;
            // Each bright comb line crosses the top then bends under
            // the lip. Occlusion deepens in the clefts between lobes.
            float sweep=arc+.69*t*t+.073*sin(5.8*arc+3.1*t);
            float fiber=snowNoise(vec2(29.*sweep,3.8*t));
            float flute=snowNoise(vec2(9.*sweep,1.94*t));
            float filament=snowNoise(vec2(77.*sweep,7.3*t));
            float lit=smoothstep(.19,.97,lobe+.13*flute);
            float rim=smoothstep(.22,.69,t)*(1.-smoothstep(.76,1.,t));
            float tucked=smoothstep(.79,.984,t);
            float reflectance=.048+.47*flute+.45*fiber+.38*filament;
            float level=(.16+1.45*rim)*(.42+1.03*lit)*reflectance;
            vec3 fresh=vec3(.06,.099,.19)+level*vec3(.89,1.12,1.63);
            fresh=mix(fresh,vec3(.05,.037,.064)+.26*spill,tucked);
            if(canopy){
              // Matte packed powder in the storm's own blue-grey: wide soft slopes, a little grain, the bulbs' warmth at the lip.
              const float e=.035;
              vec2 g=vec2(canopyDrift(p.xz+vec2(e,0.))-canopyDrift(p.xz-vec2(e,0.)),
                          canopyDrift(p.xz+vec2(0.,e))-canopyDrift(p.xz-vec2(0.,e)))/(2.*e);
              vec3 M=normalize(N*(N.y<0.?-1.:1.)-vec3(g.x,0.,g.y)*1.9);
              float day=smoothstep(.36,1.,.5+.5*dot(M,normalize(vec3(-.74,.60,.12))));
              float wide=snowNoise(vec2(2.6*(p.x+.7*p.z),1.5*p.z))-.5,dustGrain=snowNoise(p.xz*vec2(31.,37.))-.5;
              fresh=mix(vec3(.130,.190,.335),vec3(1.02,1.24,1.62),day);
              // wind-packed crusts: short broken ledges across the slope, never continuous strands
              float ledge=snowNoise(vec2(3.1*p.x+1.7*p.z,7.5*(p.z-.42*p.x)));
              fresh*=.90+.24*smoothstep(.42,.70,ledge);
              fresh*=1.+.20*wide+.17*dustGrain;
              float skirt=1.-smoothstep(3.02,3.20,p.y);
              fresh*=1.-.30*skirt;
              float lip=exp(-7.*abs(p.z-10.36))+.45*exp(-9.*abs(p.x-11.80));
              fresh+=vec3(1.,.50,.22)*.20*lip*mix(rimSpill.x,rimSpill.y,smoothstep(7.5,11.5,p.x));
            }
            snow=mix(snow,fresh*snowLit,blizzard);
          }
          gl_FragColor=vec4(snow*(frost+.028*sin(58.*p.x+sin(28.*p.z))+.022*sin(73.*p.z+2.*sin(18.*p.x))),alpha);
        }`
    });
    const roll=new T.Mesh(geo,mat);
    roll.name=['Marquee powder','North cornice','West cornice'][strip];
    (canopy?marquee:root).add(roll);
    if(canopy)fade.push([mat,1]);
    else{
      // Two faceted slivers per drip, attached to the front of the roll.
      const stride=37;
      const pos=geo.attributes.position;
      for(let i=1;i<n/stride-1;i+=2){
        const seed=Math.sin(47.37*i+strip)*43758.54,k=seed-Math.floor(seed);
        if(k<.63)continue;
        const j=i*stride+33;
        const a=new T.Vector3().fromBufferAttribute(pos,j);
        const length=.085+.25*(k-.63)/.37;
        const base=strip===1?[.022,0,0]:[0,0,.022];
        const left=a.clone().sub(new T.Vector3(...base)),right=a.clone().add(new T.Vector3(...base));
        const ridge=a.clone();ridge[strip===1?'z':'x']+=.021;
        const tip=a.clone();tip.y-=length;tip.x+=.014*Math.sin(i);
        for(const v of [left,ridge,tip,ridge,right,tip])icicles.push(...v.toArray());
      }
    }
  }
  if(off!==bytes.byteLength)throw Error('Unexpected snow layout');
  const g=new T.BufferGeometry();
  g.setAttribute('position',new T.BufferAttribute(new Float32Array(icicles),3));
  const drops=new T.Mesh(g,new T.ShaderMaterial({
    transparent:true,depthWrite:false,side:T.DoubleSide,
    vertexShader:`varying vec3 tint;
      void main(){
        tint=gl_VertexID%6<3?vec3(.39,.26,.23):vec3(1.12,.84,.59);
        gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
      }`,
    fragmentShader:`varying vec3 tint;
      void main(){gl_FragColor=vec4(tint,.65);}`
  }));
  drops.name='Eave ice';root.add(drops);
}


// Layer needle fans around the actual fairy-light cable. Keep the lamp
// center clear so it still twinkles between branches at director scale.
function sprigs(parent,positions,canopy,fade){
  const vertices=[],colors=[];
  for(let i=0;i<positions.length;i+=3){
    const x=positions[i],y=positions[i+1],z=positions[i+2];
    if(canopy?y>2.42:!((y>2.53&&(x<.3||z<.3))||(z>4.5&&z<4.8&&y<.85)))continue;
    const west=x<.3;
    for(let j=0;j<20;j++){
      const phase=i*1.3+j*2.39,angle=phase+.32*Math.sin(i);
      const side=Math.sin(angle),up=Math.cos(angle),len=.06+.076*(.5+.5*Math.cos(phase*3.2));
      const b=.008+.006*Math.cos(phase*.67);
      const point=(u,v,d)=>vertices.push(x+(west?d:u),y+v,z+(west?u:d));
      point(up*b-.022*side,-side*b-.038,-.038);
      point(-up*b-.022*side,side*b-.038,-.038);
      point(len*side,len*up-.043,.032+.043*Math.sin(phase*1.71));
      const k=.48+.34*up+.15*Math.sin(8.*phase);
      colors.push(.016,.038,.007,.024,.044,.008,.102*k,.224*k,.044*k);
    }
  }
  const geo=new T.BufferGeometry();
  geo.setAttribute('position',new T.BufferAttribute(new Float32Array(vertices),3));
  geo.setAttribute('tint',new T.BufferAttribute(new Float32Array(colors),3));
  const mat=new T.ShaderMaterial({
    side:T.DoubleSide,transparent:canopy,uniforms:{alpha:{value:1}},
    vertexShader:`attribute vec3 tint; varying vec3 colorOut;
      void main(){colorOut=tint;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
    fragmentShader:`uniform float alpha;varying vec3 colorOut;
      void main(){gl_FragColor=vec4(colorOut,alpha);}`
  });
  const needles=new T.Mesh(geo,mat);
  needles.name='Fir tips';parent.add(needles);
  if(canopy)fade.push([mat,1]);
}

