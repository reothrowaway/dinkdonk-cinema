import * as T from 'three';

// Lamp centers measured on the Christmas mesh. Width is the full halo
// diameter in room units, so the footprints grow with the camera.
export async function winterDetails(root,marquee,lights,url,fade){
  await snowRolls(root,marquee,url,fade);
  const res=await fetch(url('p72/lenses.json'));
  if(!res.ok)throw Error('Missing winter lamp positions');
  const lamps=await res.json(),pixels={value:540},canopyFade={value:1};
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
      uniforms:{pixels,bulbs:lights.uniforms.bulbs,alpha:canopy?canopyFade:{value:1}},
      vertexShader:`
        attribute vec3 lamp;
        uniform float pixels,bulbs[4];
        varying float gain;
        void main(){
          vec4 p=modelViewMatrix*vec4(position,1.);
          p.z+=min(.085,lamp.x*.245);
          gl_Position=projectionMatrix*p;
          gl_PointSize=clamp(pixels*projectionMatrix[1][1]*lamp.x/gl_Position.w,1.,512.);
          gain=lamp.y*(lamp.y>1.2&&lamp.z<0.?.37:.56);
          if(lamp.z>=0.&&lamp.z<4.)gain*=bulbs[int(lamp.z)];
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
  return (height,opacity)=>{pixels.value=height*.5;canopyFade.value=opacity;};
}


// Three indexed strips share one linear Cycles sheet. The first is mounted
// on the fading marquee. The other two follow the back and return cornices.
async function snowRolls(root,marquee,url,fade){
  const [res,map]=await Promise.all([fetch(url('p72/rolls.bin')),
    new T.TextureLoader().loadAsync(url('p72/wrap.png').href)]);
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
      uniforms:{wrap:{value:map},alpha:{value:1},canopy:{value:canopy}},
      vertexShader:`
        varying vec2 st;
        varying vec3 p,n;
        void main(){
          p=position;n=normal;st=uv;
          gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);
        }`,
      fragmentShader:`
        uniform sampler2D wrap;
        uniform float alpha;
        uniform bool canopy;
        varying vec2 st;
        varying vec3 p,n;
        vec3 light(vec2 uv){
          vec3 a=texture2D(wrap,uv).rgb;
          return 4.*a*a;
        }
        void main(){
          vec3 N=normalize(n);
          vec3 key=normalize(vec3(.3,.94,-.44));
          float up=clamp(.54+.46*dot(N,key),0.,1.);
          float edge=pow(1.-abs(dot(N,normalize(cameraPosition-p))),2.);
          // Forward scatter across the powder above the row of filaments.
          vec2 r=vec2(4./1024.,4./512.);
          vec3 spill=.44*light(st)+.14*(light(st+vec2(r.x,0.))+light(st-vec2(r.x,0.))
                       +light(st+vec2(0.,r.y))+light(st-vec2(0.,r.y)));
          float frost=.83+.05*sin(15.*p.x+sin(11.*p.z))+.045*cos(19.*p.z+sin(8.*p.x));
          vec3 sky=mix(vec3(.053,.046,.138),vec3(.27,.29,.82),up*up);
          float roll=clamp(.45+.8*N.z+.42*N.x,0.,1.);
          vec3 warm=vec3(.29,.105,.065)*roll*up;
          vec3 snow=sky*(canopy?1.22:.82)+warm+vec3(.145,.097,.083)*edge;
          snow+=spill*vec3(1.35,1.03,1.06)/(1.+.47*spill.r);
          gl_FragColor=vec4(snow*(frost+.028*sin(58.*p.x+sin(28.*p.z))+.022*sin(73.*p.z+2.*sin(18.*p.x))),alpha);
        }`
    });
    const roll=new T.Mesh(geo,mat);
    roll.name=['Marquee powder','North cornice','West cornice'][strip];
    (canopy?marquee:root).add(roll);
    if(canopy)fade.push([mat,1]);
    else{
      // Two faceted slivers per drip, attached to the front of the roll.
      const stride=25;
      const pos=geo.attributes.position;
      for(let i=1;i<n/stride-1;i++){
        const seed=Math.sin(47.37*i+strip)*43758.54,k=seed-Math.floor(seed);
        if(k<.63)continue;
        const j=i*stride+22;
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

