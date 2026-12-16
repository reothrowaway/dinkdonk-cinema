import * as T from 'three';

// Resolve the HDR scene and its depth before drawing display-referred cards.
export function roomPass(renderer){
  // Gather only the model's light. The screen-space pass has no reference inputs.
  const hdr=new T.WebGLRenderTarget(1920,1080,{type:T.HalfFloatType,samples:4,
   depthTexture:new T.DepthTexture(1920,1080),
   generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter});
  const post=new T.Scene(),flat=new T.OrthographicCamera(-1,1,1,-1,0,1);
  const grade=new T.ShaderMaterial({
   depthFunc:T.AlwaysDepth,depthWrite:true,
   uniforms:{src:{value:hdr.texture},bg:{value:new T.Color()},strength:{value:.26},
    depthMap:{value:hdr.depthTexture},inv:{value:new T.Matrix4()},occlusion:{value:1}},
   vertexShader:`varying vec2 coord;
   void main(){coord=uv;gl_Position=vec4(position.xy,0.,1.);}`,
   fragmentShader:`varying vec2 coord;
   uniform sampler2D src;
   uniform vec3 bg;
   uniform float strength;
   uniform float occlusion;
   uniform sampler2D depthMap;
   uniform mat4 inv;
   vec3 pointAt(vec2 xy){
    vec4 p=inv*vec4(vec3(xy,textureLod(depthMap,xy,0.).x)*2.-1.,1.);
    return p.xyz/p.w;
   }
   float contact(){
    vec3 p=pointAt(coord);
    vec3 dx=dFdx(p),dy=dFdy(p);
    vec3 n=cross(dx,dy);
    float radius=clamp(.38/max(.0001,length(dx)),3.,48.);
    float sum=0.;
    if(dot(n,n)<1.e-14||length(p)>200.)return 1.;
    n=normalize(n);
    vec2 dir=vec2(1.,0.);
    for(int i=0;i<32;++i){
     dir=mat2(-.73737,.67549,-.67549,-.73737)*dir;
     vec3 v=pointAt(coord+dir*(2.+float(i)*radius/32.)/vec2(textureSize(depthMap,0)))-p;
     float len=max(.00001,length(v));
     sum+=max(0.,dot(n,v)/len-.09)*(1.-smoothstep(.2,.8,len));
    }
    return max(.33,1.-occlusion*sum/11.);
   }
   vec3 gather(float level){
    vec3 c=textureLod(src,coord,level).rgb;
    return c*smoothstep(.04,.40,max(c.r,max(c.g,c.b)));
   }
   void main(){
    gl_FragDepth=texture2D(depthMap,coord).x;
    vec4 pixel=textureLod(src,coord,0.);
    vec3 glow=.24*gather(2.)+.34*gather(3.)+.26*gather(4.)+.16*gather(5.);
    gl_FragColor=vec4(pixel.rgb*contact()+glow*strength,1.);
    #include <tonemapping_fragment>
    gl_FragColor.rgb+=bg*(1.-pixel.a);
    #include <colorspace_fragment>
   }`
  });
  post.add(new T.Mesh(new T.PlaneGeometry(2,2),grade));
  const dark=new T.Color(0x030406);
  renderer.toneMapping=T.AgXToneMapping;
  renderer.toneMappingExposure=1;
  renderer.setClearColor(0,0);
  const corridor=new T.Color(0x0a0d10);
  return (scene,camera,aud,down,stops=0,part='')=>{
    renderer.toneMappingExposure=2**stops;
    hdr.setSize(renderer.domElement.width,renderer.domElement.height);
    grade.uniforms.bg.value.setHex(aud?0x0c0d10:0x090a10).lerp(dark,aud?down:0);
    const bg=grade.uniforms.bg.value;
    if(part==='B')bg.setHex(0x171a20).lerp(corridor,T.MathUtils.smoothstep(camera.position.y,4,14));
    bg.multiplyScalar(Math.min(1,renderer.toneMappingExposure));
    grade.uniforms.strength.value=aud?.26:.15;
    grade.uniforms.inv.value.copy(camera.projectionMatrixInverse);
    renderer.setRenderTarget(hdr);
    renderer.render(scene,camera);
    renderer.setRenderTarget(null);
    renderer.render(post,flat);
  };
}
