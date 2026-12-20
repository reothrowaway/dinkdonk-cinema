// The same exterior volume for the weather cycle and panel presets.
// The second half of the draw range only runs during a storm.
import * as T from 'three';
export function snowfall(scene,weather){
  const count=16500,xyz=new Float32Array(count*2*3);
  // Local seed keeps the distribution stable without changing the room RNG.
  let state=94;
  function sample(){
    state=(Math.imul(state,1664525)+1013904223)>>>0;
    return state/4294967296;
  }
  for(let i=0;i<xyz.length;i+=3){
    xyz[i]=sample()*30-10;
    xyz[i+1]=sample()*7;
    xyz[i+2]=sample()*26-9;
  }
  const geo=new T.BufferGeometry();
  geo.setAttribute('position',new T.BufferAttribute(xyz,3));
  const uniforms={time:{value:0},weights:{value:new T.Vector4()},gain:{value:1},pixels:{value:540},
    wind:{value:0},gust:{value:0},wet:{value:0}};
  const flakes=new T.Points(geo,new T.ShaderMaterial({
    uniforms,transparent:true,depthWrite:false,
    vertexShader:`
      uniform float time,pixels,gain,wind,gust,wet;
      uniform vec4 weights;
      varying float alpha,light,stretch;
      varying vec2 direction;
      void main(){
        float seed=fract(position.x*73.42+position.z*7.61);
        float size=fract(position.y*9.15);
        float storm=weights.w;
        float drift=fract(position.z*9.31+position.y*31.87);
        float speed=fract(position.x*37.81+position.y*18.23);
        vec3 p=position;
        p.y=mod(p.y-time*(.76+size*.45),7.);
        // Advect along the road. Integrate velocity so a fade never
        // rewinds the snow or displaces the entire field at once.
        p.x=mod(p.x+10.+wind*(.51+.91*drift),30.)-10.;
        p.x+=.18*sin(time+position.z)+.42*weights.z*sin(time*.8+p.y*.4);
        p.z+=.12*cos(position.y+time);
        bool roof=p.z<-.2||p.x<-.2||p.x>13.2;
        bool outside=p.z>9.14||roof;
        bool falling=p.z>9.14||p.y>3.64;
        // Project onto the floor along the fixed isometric sightline.
        // The three exposed edges end at different heights: back wall,
        // low ticket frontage, and the open right side at floor level.
        vec2 ground=p.xz-1.224745*p.y;
        vec2 rim=ground+1.224745*3.5;
        float back=max(-rim.x,-rim.y);
        float sides=max(ground.x-ground.y-13.2,ground.y-ground.x-9.14);
        float front=max(ground.x-13.2,ground.y+1.224745*2.35-9.14);
        float exterior=smoothstep(.0,.24,max(max(back,sides),front));
        float density=size<.72?weights.x:weights.y;
        float amount=exterior*smoothstep(seed*.96,seed*.96+.04,density*.5);
        if(gl_VertexID>=${count})amount*=storm;
        alpha=outside&&falling?amount*min(.92,gain*(.38+size*.5)):0.;
        if(alpha<.005){gl_Position=vec4(2.,2.,2.,1.);gl_PointSize=1.;return;}
        float lamp=min(abs(p.x+4.35),abs(p.x-5.07));
        vec2 delta=vec2(lamp,p.z-10.11);
        light=storm*max(0.,1.-.24*dot(delta,delta))*max(0.,1.-.22*abs(p.y-1.6));
        float sweep=storm*(.62+.38*gust);
        // A mix of short tumbling flakes and thin windblown streaks.
        // Vary the aspect independently of diameter and screen coverage.
        stretch=1.+sweep*(.24+5.25*speed*speed+.7*light);
        direction=normalize(vec2(.26+1.14*drift+.34*gust,1.17-.52*speed+.17*size));
        gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);
        float d=(.012+.023*size)*(1.+wet*(.38+1.46*size*size));
        d*=mix(1.,.65+.72*size,storm);
        gl_PointSize=clamp(pixels*projectionMatrix[1][1]*d*stretch/gl_Position.w,1.3,64.);
      }`,
    fragmentShader:`
      varying float alpha,light,stretch;
      varying vec2 direction;
      void main(){
        vec2 d=gl_PointCoord-.5;
        float along=dot(d,direction);
        float across=dot(d,vec2(-direction.y,direction.x))*stretch;
        float taper=smoothstep(1.,4.,stretch);
        across*=1.-.83*along*taper;
        float a=alpha*(1.-smoothstep(.15,.5,length(vec2(along,across))))*(1.+taper*.78*along);
        if(a<.01)discard;
        gl_FragColor=vec4(mix(vec3(.86,.93,1.),vec3(1.7,1.23,.74),light),a);
      }`
  }));
  flakes.name='Snowfall';
  flakes.frustumCulled=false;
  scene.add(flakes);

  // A single depth-tested strip over the street. Feather both ends and
  // let the gusts wash out the distant blocks more than the entrance.
  const haze=new T.Mesh(new T.PlaneGeometry(30,7),new T.ShaderMaterial({
    uniforms,transparent:true,depthWrite:false,
    vertexShader:`
      varying vec2 st;
      void main(){
        st=uv;
        gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
      }`,
    fragmentShader:`
      uniform vec4 weights;
      uniform float gust;
      varying vec2 st;
      void main(){
        vec2 edge=smoothstep(vec2(0.),vec2(.12,.34),min(st,1.-st));
        float fog=(.04+.155*(1.-smoothstep(.15,.73,st.x)))*(.76+.41*gust);
        gl_FragColor=vec4(.54,.64,.77,weights.w*edge.x*edge.y*fog);
      }`
  }));
  haze.name='StreetSnowHaze';
  haze.rotation.x=-Math.PI/2;
  haze.position.set(5,1.65,13.25);
  haze.visible=flakes.visible=false;
  haze.renderOrder=-1;
  scene.add(haze);
  let last=0;
  return (t,h)=>{
    const w=weather.weights,dt=last?Math.min(.1,(t-last)*.001):0;
    last=t;
    flakes.visible=!!w&&(w[0]>0||w[1]>0);
    haze.visible=flakes.visible&&w[3]>0;
    if(!flakes.visible)return;
    const gust=.5+.32*Math.sin(t*.0017)+.18*Math.sin(t*.0039);
    geo.setDrawRange(0,haze.visible?count*2:count);
    uniforms.weights.value.fromArray(w);
    uniforms.gain.value=weather.gain;
    uniforms.pixels.value=h*.5;
    uniforms.time.value+=dt*2*weather.speed;
    uniforms.wind.value+=dt*w[3]*(2.2+3.6*gust);
    uniforms.gust.value=gust;
    uniforms.wet.value=w[5];
  };
}
