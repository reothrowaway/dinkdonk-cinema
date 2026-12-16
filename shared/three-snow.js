// Snow in the street and on the two exterior roofs. The page interpolates
// the same five weather states for both renderers, including the off fade.
import * as T from 'three';
export function snowfall(scene,weather){
  const count=16500,xyz=new Float32Array(count*3);
  for(let i=0;i<count;i++){
    xyz[i*3]=Math.random()*30-10;
    xyz[i*3+1]=Math.random()*7;
    xyz[i*3+2]=Math.random()*26-9;
  }
  const geo=new T.BufferGeometry();
  geo.setAttribute('position',new T.BufferAttribute(xyz,3));
  const uniforms={time:{value:0},weights:{value:new T.Vector3()},gain:{value:1},pixels:{value:540}};
  const flakes=new T.Points(geo,new T.ShaderMaterial({
    uniforms,transparent:true,depthWrite:false,
    vertexShader:`
      uniform float time,pixels,gain;
      uniform vec3 weights;
      varying float alpha;
      void main(){
        float seed=fract(position.x*73.42+position.z*7.61);
        float size=fract(position.y*9.15);
        vec3 p=position;
        p.y=mod(p.y-time*(.76+size*.45),7.);
        p.x+=.18*sin(time+position.z)+.42*weights.z*sin(time*.8+p.y*.4);
        p.z+=.12*cos(position.y+time);
        bool roof=p.z<-.2||p.x<-.2||p.x>13.2;
        bool outside=p.z>9.14||roof;
        bool falling=p.z>9.14||p.y>3.64;
        float density=size<.72?weights.x:weights.y;
        alpha=outside&&falling&&seed<density*.5?min(.92,gain*(.38+size*.5)):0.;
        gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);
        gl_PointSize=clamp(pixels*projectionMatrix[1][1]*(.012+.023*size)/gl_Position.w,1.3,18.);
      }`,
    fragmentShader:`
      varying float alpha;
      void main(){
        float a=alpha*(1.-smoothstep(.15,.5,length(gl_PointCoord-.5)));
        if(a<.01)discard;
        gl_FragColor=vec4(.86,.93,1.,a);
      }`
  }));
  flakes.frustumCulled=false;
  scene.add(flakes);
  let last=0;
  return (t,h)=>{
    const w=weather.weights;
    flakes.visible=!!w&&(w[0]>0||w[1]>0);
    if(flakes.visible){
      uniforms.weights.value.fromArray(w);
      uniforms.gain.value=weather.gain;
      uniforms.pixels.value=h*.5;
      uniforms.time.value+=(t-last)*.002*weather.speed;
    }
    last=t;
  };
}
