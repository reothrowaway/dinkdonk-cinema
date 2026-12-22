// Dust in the projector beam (perf, 22 Dec 2026). It was 48 page elements with endless animations: they made the browser
// composite the whole picture at its full rate during the entire film, 33 % of the GPU against 20 % without them at 30 fps.
// Same motes, paths and clock (three-aud-life.js placeBeam), drawn into the canvas. ?dust=dom = the page elements.
import * as T from 'three';

export function beamDust(renderer){
  const scene=new T.Scene(),camera=new T.Camera();
  let mesh=null,made=null;
  const uniforms={clock:{value:0},level:{value:0},view:{value:new T.Vector3(960,540,1)},pixels:{value:1},
    hull:{value:Array.from({length:5},()=>new T.Vector2())},film:{value:Array.from({length:4},()=>new T.Vector2())}};
  function build(dust){
    const n=dust.motes.length,at=new Float32Array(n*3),way=new Float32Array(n*2),beat=new Float32Array(n*3);
    dust.motes.forEach((m,i)=>{at.set([m.x,m.y,m.size],3*i);way.set([m.dx,m.dy],2*i);beat.set([m.duration,m.delay,m.peak],3*i);});
    const g=new T.InstancedBufferGeometry().copy(new T.PlaneGeometry(1,1));
    g.instanceCount=n;
    for(const [name,a,k] of [['at',at,3],['way',way,2],['beat',beat,3]])g.setAttribute(name,new T.InstancedBufferAttribute(a,k));
    dust.hull.forEach((p,i)=>uniforms.hull.value[i].fromArray(p));
    dust.film.forEach((p,i)=>uniforms.film.value[i].fromArray(p));
    mesh=new T.Mesh(g,new T.ShaderMaterial({uniforms,side:T.DoubleSide,toneMapped:false,transparent:true,depthTest:false,depthWrite:false,
      blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneMinusSrcAlphaFactor,
      vertexShader:`
        attribute vec3 at,beat; attribute vec2 way;
        uniform float clock,level,pixels; uniform vec3 view;
        varying vec2 offset,place; varying float alpha,radius;
        void main(){
          // An alternating loop, eased in and out like CSS: cubic-bezier(.42,0,.58,1) over the whole pass.
          float turn=(clock-beat.y)/beat.x,p=fract(turn);
          if(mod(floor(turn),2.)>.5)p=1.-p;
          float t=p;
          for(int i=0;i<5;i++){
            float x=t*(1.26*(1.-t)*(1.-t)+t*(1.74*(1.-t)+t))-p,slope=1.26+t*(-2.04+2.04*t);
            t=clamp(t-x/max(.2,slope),0.,1.);
          }
          float e=t*t*(3.-2.*t);
          alpha=level*(e<.5?mix(.15,beat.z,2.*e):mix(beat.z,.2,2.*e-1.));
          float k=pixels*view.z;
          radius=.5*at.z*k;
          offset=position.xy*(2.*radius+2.);
          place=at.xy+.5*at.z+way*e+offset/k;
          vec2 stage=(place-view.xy)*view.z;
          gl_Position=vec4(stage.x/960.,-stage.y/540.,0.,1.);
        }`,
      fragmentShader:`
        uniform vec2 hull[5],film[4];
        varying vec2 offset,place; varying float alpha,radius;
        float side(vec2 a,vec2 b){vec2 e=b-a,d=place-a;return e.x*d.y-e.y*d.x;}
        void main(){
          // Inside the beam, off the film.
          bool lit=false; float filmLow=1e9,filmHigh=-1e9;
          for(int i=0;i<5;i++){
            vec2 a=hull[i],b=hull[i<4?i+1:0];
            if((a.y>place.y)!=(b.y>place.y)&&place.x<a.x+(place.y-a.y)*(b.x-a.x)/(b.y-a.y))lit=!lit;
          }
          for(int i=0;i<4;i++){float s=side(film[i],film[i<3?i+1:0]);filmLow=min(filmLow,s);filmHigh=max(filmHigh,s);}
          if(!lit||filmLow>=0.||filmHigh<=0.)discard;
          float a=alpha*clamp(radius-length(offset)+.5,0.,1.);
          gl_FragColor=vec4(1.,.9647,.8863,1.)*a;
        }`}));
    mesh.frustumCulled=false;
    scene.add(mesh);
    made=dust.motes;
  }
  return (dust,cam)=>{
    if(!dust?.motes.length)return;
    if(made!==dust.motes){
      if(mesh){scene.remove(mesh);mesh.geometry.dispose();mesh.material.dispose();}
      build(dust);
      renderer.compileAsync(scene,camera).catch(()=>{});   // the room is parked long before the film starts
    }
    if(dust.level<=.001)return;
    uniforms.clock.value=dust.clock;uniforms.level.value=dust.level;
    uniforms.view.value.set(cam.x,cam.y,cam.z);
    uniforms.pixels.value=renderer.domElement.width/1920;
    const clear=renderer.autoClear;
    renderer.autoClear=false;
    try{renderer.render(scene,camera);}finally{renderer.autoClear=clear;}
  };
}
