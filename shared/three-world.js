// Christmas P1. The existing GL canvas still owns moving scenery and people.
import * as THREE from 'three';

const root='roxy3d/three/lobby/';
const json=async path=>{
  const r=await fetch(root+path);
  if(!r.ok) throw Error(path+' '+r.status);
  return r.json();
};

// Add the loop in display space. DOM foreground stays above the signs.
const vertexShader=`
  uniform mat4 projector;
  varying vec2 page;
  #ifdef ORBIT_VIEW
    varying float projectedDepth;
  #endif
  void main(){
    vec4 p=modelMatrix*vec4(position,1.);
    page=(projector*p).xy*vec2(.5,-.5)+.5;
    #ifdef ORBIT_VIEW
      projectedDepth=(projector*p).z*.5+.5;
    #endif
    gl_Position=projectionMatrix*viewMatrix*p;
  }`;
const fragmentShader=`
  uniform sampler2D basePlate, tiles, lookup;
  uniform ivec2 origin, extent;
  uniform bool activeLoop;
  #ifdef ORBIT_VIEW
    uniform sampler2D roomDepth;
    uniform vec3 albedo;
    varying float projectedDepth;
  #endif
  varying vec2 page;
  vec3 lightAt(ivec2 p){
    p=clamp(p,ivec2(0),extent-1);
    ivec3 rgb=ivec3(texelFetch(lookup,origin+p/4,0).rgb*255.+.5);
    int id=rgb.r+256*rgb.g+65536*rgb.b;
    if(id==0) return vec3(0.);
    return texelFetch(tiles,ivec2(id%2048,id/2048)*4+(p%4),0).rgb;
  }
  vec3 phase(vec2 uv){
    vec2 p=uv*vec2(extent)-.5;
    ivec2 a=ivec2(floor(p));
    vec2 f=fract(p);
    return mix(mix(lightAt(a),lightAt(a+ivec2(1,0)),f.x),
               mix(lightAt(a+ivec2(0,1)),lightAt(a+ivec2(1)),f.x),f.y);
  }
  void main(){
    if(any(lessThan(page,vec2(0.)))||any(greaterThan(page,vec2(1.)))) discard;
    #ifdef ORBIT_VIEW
      // Do not paint the same sign again on the wall hidden behind it.
      float surface=texture2D(roomDepth,vec2(page.x,1.-page.y)).r;
      if(projectedDepth>surface+.00015){
        gl_FragColor=vec4(albedo,1.);
        return;
      }
    #endif
    vec3 plate=texture2D(basePlate,page).rgb;
    if(activeLoop) plate=min(plate+phase(page),vec3(1.));
    gl_FragColor=vec4(plate,1.);
  }`;

function orbit(canvas,camera){
  const center=new THREE.Vector3(5,0,4);
  const position=new THREE.Spherical(32,1.12,1.08);
  let dirty=true;
  canvas.addEventListener('pointerdown',e=>canvas.setPointerCapture(e.pointerId));
  canvas.addEventListener('pointermove',e=>{
    if(!canvas.hasPointerCapture(e.pointerId)) return;
    position.theta-=e.movementX*.004;
    position.phi=THREE.MathUtils.clamp(position.phi-e.movementY*.004,.12,1.5);
    dirty=true;
  });
  canvas.addEventListener('wheel',e=>{
    e.preventDefault();
    camera.zoom=THREE.MathUtils.clamp(camera.zoom*Math.exp(-.001*e.deltaY),.5,5);
    dirty=true;
  },{passive:false});
  return ()=>{
    if(!dirty) return false;
    camera.position.setFromSpherical(position).add(center);
    camera.lookAt(center);
    camera.updateProjectionMatrix();
    dirty=false;
    return true;
  };
}

export async function createThreeWorld({canvas,dir,plate,q,fail,density}){
  const free=q.get('view')==='free', loop=q.get('loop')!=='0';
  const renderer=new THREE.WebGLRenderer({canvas,depth:free,alpha:false,antialias:false,powerPreference:'high-performance'});
  renderer.debug.onShaderError=(gl,p,vs,fs)=>fail(gl.getProgramInfoLog(p)||gl.getShaderInfoLog(vs)||gl.getShaderInfoLog(fs)||'room shader');
  let lost=false, timer, previous='', previousFrame=-1;
  canvas.addEventListener('webglcontextlost',event=>{
    event.preventDefault();
    lost=true;
    timer=setTimeout(()=>fail('room context did not recover'),3000);
  });
  canvas.addEventListener('webglcontextrestored',()=>{
    clearTimeout(timer);
    previous=''; lost=false;
  });
  const scene=new THREE.Scene(), lobbyRoot=new THREE.Group();
  lobbyRoot.name='lobbyRoot';
  scene.add(lobbyRoot);
  const loader=new THREE.TextureLoader();
  async function load(url){
    const t=await loader.loadAsync(url);
    t.flipY=false;
    t.generateMipmaps=false;
    t.minFilter=THREE.LinearFilter;
    renderer.initTexture(t);
    return t;
  }
  const sources=json('loop/index.json');
  async function loadGeometry(){
    const [{GLTFLoader},{MeshoptDecoder}]=await Promise.all([
      import('three/addons/loaders/GLTFLoader.js'),
      import('three/addons/libs/meshopt_decoder.module.js')
    ]);
    const model=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(root+'lobby.glb');
    return model.scene;
  }
  const artLevel=()=>free||density()>1.3?2:1;
  const phases=[];
  async function level(k){
    const size=q.get('loop2x')==='0'?1:k;
    const config=(await sources).levels[size];
    const [base,[tiles,lookup]]=await Promise.all([
      load(dir+(k===2?plate.replace(/\.png$/,'@2x.png'):plate)),
      loop?(phases[size]??=Promise.all([load(root+'loop/'+config.atlas),load(root+'loop/'+config.map)])):[]
    ]);
    return {base,tiles,lookup,size,across:config.across};
  }
  const initial=artLevel();
  const [cal,index,geometry,first]=await Promise.all([
    json('camera.json'),sources,free?loadGeometry():null,level(initial)
  ]);
  const levels={[initial]:first};
  let pending=false;
  if(index.columns!==2048||index.tile!==4) throw Error('unexpected phase layout');
  const w=cal.scale,h=w*9/16;
  const camera=new THREE.OrthographicCamera(-w/2,w/2,h/2,-h/2,cal.near,cal.far);
  new THREE.Matrix4().fromArray(cal.gltfWorld).decompose(camera.position,camera.quaternion,camera.scale);
  camera.updateMatrixWorld();
  const projector=new THREE.Matrix4().multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse);
  const uniforms={
    projector:{value:projector},basePlate:{value:first.base},
    activeLoop:{value:loop},tiles:{value:first.tiles||first.base},lookup:{value:first.lookup||first.base},
    origin:{value:new THREE.Vector2()},extent:{value:new THREE.Vector2(3840,2160)}
  };
  const material=new THREE.ShaderMaterial({uniforms,vertexShader,fragmentShader,side:THREE.DoubleSide});
  // Only free view needs visibility from the fixed projector. Flat exported
  // colors cover newly exposed sides until the later route bakes exist.
  let prepareDepth;
  if(free){
    geometry.visible=free;
    lobbyRoot.add(geometry);
    const fixed=camera.clone();
    const depth=new THREE.DepthTexture(3840,2160);
    const target=new THREE.WebGLRenderTarget(3840,2160,{depthTexture:depth});
    const plain=new THREE.MeshBasicMaterial({side:THREE.DoubleSide,colorWrite:false});
    uniforms.roomDepth={value:depth};
    uniforms.albedo={value:new THREE.Color()};
    material.defines={ORBIT_VIEW:1};
    prepareDepth=()=>{
      scene.overrideMaterial=plain;
      renderer.setRenderTarget(target);
      renderer.render(scene,fixed);
      renderer.setRenderTarget(null);
      scene.overrideMaterial=null;
    };
    canvas.addEventListener('webglcontextrestored',prepareDepth);
    geometry.traverse(o=>{
      if(!o.isMesh) return;
      const color=o.material.color.clone().convertLinearToSRGB().multiplyScalar(.35);
      o.onBeforeRender=()=>{
        uniforms.albedo.value=color;
        material.uniformsNeedUpdate=true;
      };
      o.material=material;
    });
  }
  // All points on a projector ray have identical UVs in room view.
  const receiver=new THREE.Mesh(new THREE.PlaneGeometry(w*1.01,h*1.01),material);
  receiver.quaternion.copy(camera.quaternion);
  receiver.position.copy(camera.position);
  receiver.translateZ(-100);
  receiver.name='RoomProjection';
  lobbyRoot.add(receiver);
  const rotate=free?orbit(canvas,camera):null;
  if(free){
    canvas.closest('#stage').classList.add('free-view');
    receiver.visible=false;
    prepareDepth();
  }
  renderer.setClearColor(0x100b1b);
  renderer.setSize(1920,1080,false);
  await renderer.compileAsync(scene,camera);
  renderer.render(scene,camera);
  const gl=renderer.getContext();
  if(gl.getError()!==gl.NO_ERROR)throw Error('room warm-up failed');
  // Native room pixels persist between the 24 Hz light changes. The director
  // frustum moves every tick. Sample a larger orthographic window once, then
  // show the exact subrect by compositor transform until it no longer fits.
  // Never reuse if the projected density would drop below device resolution.
  const raster=camera.clone();
  let previousK=0, cache=null;
  canvas.style.transformOrigin='0 0';
  canvas.style.willChange='transform';
  function draw(cam,scale,t){
    if(lost) return;
    const requested=artLevel();
    // Keep drawing the loaded level through the first threshold crossing.
    if(!levels[requested]&&!pending){
      pending=true;
      level(requested).then(art=>{levels[requested]=art;},fail);
    }
    const k=levels[requested]?requested:initial;
    const frame=loop?Math.floor(t*index.fps/1000)%index.frames:0;
    const ratio=scale*devicePixelRatio;
    const backing=free?ratio:Math.max(2,ratio);
    const width=Math.round(1920*backing),height=Math.round(1080*backing);
    const resize=canvas.width!==width||canvas.height!==height;
    if(resize) renderer.setSize(width,height,false);
    const moved=free?rotate():previous!==cam.key;
    const stale=resize||previousFrame!==frame||previousK!==k||!previous;
    if(!moved&&!stale) return;
    if(!free){
      const z=+cam.z.toFixed(4),dx=+(960-cam.x*cam.z).toFixed(2),dy=+(540-cam.y*cam.z).toFixed(2);
      const x=-dx/z,y=-dy/z,vw=1920/z,vh=1080/z;
      const redraw=stale||cache.d<ratio*z||x<cache.x||y<cache.y||
        x+vw>cache.x+cache.w||y+vh>cache.y+cache.h;
      previous=cam.key;
      if(!redraw) return;
      // 2x until a tighter shot needs more. A little overscan absorbs
      // motion between phases. At 4K output the crop is the view itself.
      const d=ratio*z<=backing?backing:Math.min(backing,ratio*1.14)*z;
      const w=width/d,h=height/d;
      cache={x:x+(vw-w)/2,y:y+(vh-h)/2,w,h,d};
      if(d===backing) cache.x=cache.y=0;
      raster.setViewOffset(1920,1080,cache.x,cache.y,w,h);
      canvas.style.transform='matrix('+[w/1920,0,0,h/1080,cache.x,cache.y].join(',')+')';
    }
    const a=levels[k];
    uniforms.basePlate.value=a.base;
    if(loop){
      const size=a.size;
      uniforms.tiles.value=a.tiles;
      uniforms.lookup.value=a.lookup;
      uniforms.extent.value.set(1920*size,1080*size);
      uniforms.origin.value.set(frame%a.across*480*size,Math.floor(frame/a.across)*270*size);
    }
    renderer.render(scene,free?camera:raster);
    previousFrame=frame;previousK=k;previous=free?'orbit':cam.key;
  }
  return {draw,scene,lobbyRoot,camera,geometry,receiver,renderer};
}
