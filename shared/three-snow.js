// The same exterior volume for the weather cycle and panel presets.
// The second half of the draw range only runs during a storm.
import * as T from 'three';
export function snowfall(weather){
  // Composite the whiteout behind the cards. Physical flakes follow
  // the cards and test their depth. DOM speech is above both passes.
  const scene=new T.Scene(),fogScene=new T.Scene();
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
    wind:{value:0},gust:{value:0},wet:{value:0},blizzard:{value:0},
    roomView:{value:1},roomDepth:{value:null},worldFromClip:{value:new T.Matrix4()}};
  // Only the haze needs the resolved room surface. Flakes live in world
  // space, including the air in front of the glass when it fades away.
  const exterior=`
    uniform highp sampler2D roomDepth;
    uniform mat4 worldFromClip;
    vec3 surface(){
      vec2 uv=gl_FragCoord.xy/vec2(textureSize(roomDepth,0));
      float depth=texelFetch(roomDepth,ivec2(gl_FragCoord.xy),0).r;
      vec4 p=worldFromClip*vec4(vec3(uv,depth)*2.-1.,1.);
      return p.xyz/p.w;
    }
    float exposureAt(vec3 p){
      // The solid west wall behind the shelter is outdoors. Keep the
      // threshold, glass and top edges protected until the outer sill.
      float sill=p.x<2.99&&p.y>.04?8.86:9.06;
      float edge=max(max(-p.x-.31,p.x-13.09),max(-p.z-.43,p.z-sill));
      float side=smoothstep(0.,.26,edge);
      float roof=smoothstep(3.35,3.54,p.y);
      return max(max(side,roof),1.-smoothstep(-.4,-.17,p.y));
    }`;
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
        // Test the center after wind and flutter, never the projected floor.
        bool outside=p.z>9.14||p.z<-.2||p.x<-.2||p.x>13.2;
        float density=size<.72?weights.x:weights.y;
        float amount=smoothstep(seed*.96,seed*.96+.04,density*.5);
        if(gl_VertexID>=${count})amount*=storm;
        alpha=outside?amount*min(.92,gain*(.38+size*.5)):0.;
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
        gl_FragColor=vec4(mix(vec3(.88,.93,1.),vec3(1.,.89,.71),light),a);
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
    fragmentShader:exterior+`
      uniform vec4 weights;
      uniform float blizzard;
      uniform float gust;
      varying vec2 st;
      void main(){
        float cover=exposureAt(surface());
        vec2 edge=smoothstep(vec2(0.),vec2(.12,.34),min(st,1.-st));
        float fog=(.04+.155*(1.-smoothstep(.15,.73,st.x)))*(.76+.41*gust);
        gl_FragColor=vec4(.54,.64,.77,(weights.w-blizzard)*edge.x*edge.y*fog*cover);
      }`
  }));
  haze.name='StreetSnowHaze';
  haze.rotation.x=-Math.PI/2;
  haze.position.set(5,1.65,13.25);
  haze.visible=flakes.visible=false;
  haze.renderOrder=-1;
  scene.add(haze);
  // Three times the storm's peak street haze across the whole exterior.
  // Advect softer bands through it, including over distant roofs and sky.
  const whiteout=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({
    uniforms,transparent:true,depthWrite:false,
    vertexShader:`
      void main(){gl_Position=vec4(position.xy,-.999,1.);}`,
    fragmentShader:exterior+`
      uniform float gust,wind,blizzard,roomView;
      void main(){
        vec3 p=surface();
        // Distance to the cutaway's projected wall, roof and glass edges.
        // On the fixed isometric sightline this is continuous even where
        // depth jumps from a window to the street or from the wall to sky.
        vec2 q=p.xz-1.224745*p.y;
        vec2 rear=-q-1.224745*3.4;
        float back=max(rear.x,rear.y);
        float sides=max(q.x-q.y-13.1,q.y-q.x-9.08);
        float front=max(q.x-13.1,q.y-9.08);
        float border=max(max(back,sides),front);
        float cover=mix(exposureAt(p),smoothstep(-.44,.55,border),roomView);
        if(cover<=0.)discard;
        float high=1.-smoothstep(-5.,5.,q.y);
        float band=sin(.71*q.x+.46*q.y-.56*wind+.53*sin(q.y-.29*wind));
        float curl=sin(1.4*q.y-.13*wind+.66*band);
        float fog=.585+.14*gust+.07*band+.035*curl+.08*high;
        gl_FragColor=vec4(.71,.78,.87,blizzard*fog*cover);
      }`
  }));
  whiteout.name='Blizzard';
  whiteout.frustumCulled=false;
  fogScene.add(whiteout);
  let last=0;
  function update(t,h,approachZ){
    const w=weather.weights,dt=last?Math.min(.1,(t-last)*.001):0;
    last=t;
    // Fade as the fly-through crosses the glass, in either direction.
    const outside=approachZ==null?1:T.MathUtils.smoothstep(approachZ,9.04,9.85);
    flakes.visible=outside>0&&!!w&&(w[0]>0||w[1]>0);
    const blizzard=(w?.[6]||0)*outside;
    uniforms.blizzard.value=blizzard;
    whiteout.visible=blizzard>0;
    haze.visible=flakes.visible&&w[3]*outside>blizzard;
    if(!flakes.visible)return;
    const gust=.5+.32*Math.sin(t*.0017)+.18*Math.sin(t*.0039);
    geo.setDrawRange(0,w[3]>0?count*2:count);
    uniforms.weights.value.fromArray(w);
    uniforms.weights.value.w*=outside;
    uniforms.gain.value=weather.gain*outside;
    uniforms.pixels.value=h*.5;
    uniforms.time.value+=dt*2*weather.speed;
    uniforms.wind.value+=dt*w[3]*(2.2+3.6*gust);
    uniforms.gust.value=gust;
    uniforms.wet.value=w[5];
  }
  function overlay(renderer,camera,layer){
    const clear=renderer.autoClear;
    renderer.autoClear=false;
    try{renderer.render(layer,camera);}
    finally{renderer.autoClear=clear;}
  }
  return {update,get visible(){return flakes.visible;},
    get blizzard(){return uniforms.blizzard.value;},
    prepare(renderer,camera,depth){
      if(!flakes.visible||(!haze.visible&&!whiteout.visible))return;
      uniforms.roomDepth.value=depth;
      uniforms.worldFromClip.value.multiplyMatrices(camera.matrixWorld,camera.projectionMatrixInverse);
      if(!whiteout.visible)return;
      const m=camera.matrixWorld.elements;
      const aligned=.612372*(m[8]+m[10])+.5*m[9];
      uniforms.roomView.value=camera.projectionMatrix.elements[15]*T.MathUtils.smoothstep(aligned,.995,.9999);
      overlay(renderer,camera,fogScene);
    },
    draw(renderer,camera){overlay(renderer,camera,scene);}
  };
}
