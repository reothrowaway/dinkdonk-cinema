import {materialLibrary} from './three-materials.js';
import {snowfall} from './three-snow.js';
import {vehicles} from './three-traffic.js';
// Christmas lobby. Coordinates are glTF (u, height, v), in Blender units.
import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';

const root='roxy3d/three/lobby/';
const V=T.Vector3, clamp=T.MathUtils.clamp;
const W=1920,H=1080;
export function floor(x,y,stand=0,out=new V()){
  const a=(x-900)/120,b=(y+stand-350)/60;
  return out.set(b+a,stand/Math.sqrt(5400),b-a);
}


// Rasterize walkable top faces once in glTF coordinates. Keep the highest
// sample at each cell, omitting signs, chair seats and vehicle bodies.
function heightField(root){
  const step=32,width=32*step,heights=new Float32Array(width*width);
  const a=new V(),b=new V(),c=new V();
  root.updateMatrixWorld(true);
  root.traverse(o=>{
    if(!o.isMesh||!(o.userData.walkable??/floor|tile|paving|carpet|snow|curb|step|stage|asphalt|pavement|platform|sidewalk/i.test(o.material.name)))return;
    const g=o.geometry,p=g.attributes.position,idx=g.index;
    const read=(out,i)=>out.fromBufferAttribute(p,idx?idx.getX(i):i).applyMatrix4(o.matrixWorld);
    for(let i=0;i<(idx?.count??p.count);i+=3){
      read(a,i);read(b,i+1);read(c,i+2);
      if(Math.min(a.y,b.y,c.y)<-.15||Math.max(a.y,b.y,c.y)>.48)continue;
      b.sub(a);c.sub(a);
      const det=b.x*c.z-b.z*c.x;
      if(Math.abs(det)<1e-8||Math.hypot(b.y*c.z-b.z*c.y,b.x*c.y-b.y*c.x)>1.4*Math.abs(det))continue;
      const lo=(x,e,f)=>Math.max(0,Math.ceil((x+8+Math.min(0,e,f))*step));
      const hi=(x,e,f)=>Math.min(width-1,Math.floor((x+8+Math.max(0,e,f))*step));
      const x0=lo(a.x,b.x,c.x),x1=hi(a.x,b.x,c.x),z1=hi(a.z,b.z,c.z);
      for(let z=lo(a.z,b.z,c.z);z<=z1;z++)for(let x=x0;x<=x1;x++){
        const dx=x/step-8-a.x,dz=z/step-8-a.z;
        const u=(dx*c.z-dz*c.x)/det,v=(dz*b.x-dx*b.z)/det;
        if(u>=0&&v>=0&&u+v<=1){
          const j=z*width+x;
          heights[j]=Math.max(heights[j],a.y+b.y*u+c.y*v);
        }
      }
    }
  });
  return (x,z)=>{
    const u=(x+8)*step,v=(z+8)*step;
    if(u<0||v<0||u>=width-1||v>=width-1)return 0;
    const j=Math.floor(v)*width+Math.floor(u),lerp=T.MathUtils.lerp;
    const row=i=>lerp(heights[i],heights[i+1],u%1);
    return lerp(row(j),row(j+width),v%1);
  };
}

function rig(camera,cal,canvas,free){
  const basis=new T.Matrix4().fromArray(cal.gltfWorld);
  const back=new V().setFromMatrixColumn(basis,2).normalize();
  const distance=cal.gltfWorld[13]/back.y;
  const target=floor(960,540);
  const position=target.clone().addScaledVector(back,distance);
  const height=cal.scale*H/W;
  const spherical=new T.Spherical(),offset=new V();
  let shot={position,target,height,perspective:0},flight=null,manual=free;
  const snapshot=()=>({...shot,position:shot.position.clone(),target:shot.target.clone()});
  const axis=v=>Array.isArray(v)?new V(...v):v.clone();
  function flyTo(pose,ms=900){
    const from=snapshot(),to=snapshot();
    if(pose.position)to.position.copy(axis(pose.position));
    if(pose.target)to.target.copy(axis(pose.target));
    if(pose.perspective!=null)to.perspective=clamp(+pose.perspective,0,1);
    const d=to.position.distanceTo(to.target);
    if(d<.01)throw Error('camera and target coincide');
    to.height=pose.fov?2*d*Math.tan(pose.fov*Math.PI/360):(pose.height??from.height);
    if(!(to.height>0))throw Error('invalid camera height');
    manual=true;
    flight={from,to,ms,start:performance.now()};
  }
  function orbit(yaw,pitch){
    flight=null;manual=true;
    spherical.setFromVector3(offset.subVectors(shot.position,shot.target));
    spherical.theta+=yaw;
    spherical.phi=clamp(spherical.phi+pitch,.025,Math.PI-.025);
    shot.position.setFromSpherical(spherical).add(shot.target);
  }
  function pan(x,y){
    flight=null;manual=true;
    offset.set(x,-y,0).applyQuaternion(camera.quaternion).multiplyScalar(shot.height/H);
    shot.position.add(offset);shot.target.add(offset);
  }
  function zoom(factor){
    flight=null;manual=true;
    shot.height=clamp(shot.height/factor,.15,65);
  }
  const keys=new Set(),velocity=new V(),wish=new V(),look=new V();
  let wheel=0,last=0;
  function reset(){
    if(manual)parked=snapshot();
    manual=false;flight=null;keys.clear();wheel=0;velocity.setScalar(0);
  }
  let parked=null;
  function takeControl(){
    if(!manual&&parked){
      shot=parked;
      parked=null;
    }
    flight=null;manual=true;
  }
  function drive(t){
    const dt=clamp((t-last)/1000,0,.1);
    last=t;
    if(flight||!manual)return;
    const axis=(a,b)=>Number(keys.has(a)||keys.has(b));
    const forward=axis('KeyW','ArrowUp')-axis('KeyS','ArrowDown');
    const strafe=axis('KeyD','ArrowRight')-axis('KeyA','ArrowLeft');
    const vertical=axis('KeyE')-axis('KeyQ');
    const speed=axis('ShiftLeft','ShiftRight')?8:2.4;
    wish.set(strafe,0,-forward).applyQuaternion(camera.quaternion);
    wish.y+=vertical;
    const k=1-Math.exp(-11*dt);
    velocity.lerp(wish.normalize().multiplyScalar(speed),k);
    offset.copy(velocity).multiplyScalar(dt).addScaledVector(look.subVectors(shot.target,shot.position).normalize(),wheel*k);
    wheel*=1-k;
    shot.position.add(offset);shot.target.add(offset);
  }
  if(free){
    window.addEventListener('keydown',e=>{
      if(e.altKey||e.ctrlKey||e.metaKey||e.target.matches?.('input,textarea,[contenteditable=true]'))return;
      if(e.code==='Home'||e.code==='Escape'){e.preventDefault();reset();return;}
      if(!/^(Key[WASDQE]|Arrow(Up|Down|Left|Right)|Shift(Left|Right))$/.test(e.code))return;
      e.preventDefault();keys.add(e.code);
      if(!e.code.startsWith('Shift'))takeControl();
    });
    window.addEventListener('keyup',e=>keys.delete(e.code));
    window.addEventListener('blur',()=>{keys.clear();wheel=0;velocity.setScalar(0);});
    canvas.addEventListener('contextmenu',e=>e.preventDefault());
    canvas.addEventListener('pointerdown',e=>canvas.setPointerCapture(e.pointerId));
    canvas.addEventListener('pointermove',e=>{
      if(!canvas.hasPointerCapture(e.pointerId)||!e.buttons)return;
      takeControl();
      const s=H/canvas.getBoundingClientRect().height;
      const yaw=-e.movementX*.004*s,pitch=e.movementY*.004*s;
      if(e.buttons&4)pan(-e.movementX*s,-e.movementY*s);
      else if(e.buttons&2||e.shiftKey)orbit(yaw,-pitch);
      else{
        manual=true;flight=null;
        spherical.setFromVector3(offset.subVectors(shot.target,shot.position));
        spherical.theta+=yaw;
        spherical.phi=clamp(spherical.phi+pitch,.025,Math.PI-.025);
        shot.target.setFromSpherical(spherical).add(shot.position);
      }
    });
    canvas.addEventListener('wheel',e=>{
      e.preventDefault();takeControl();
      wheel-=clamp(e.deltaY*(e.deltaMode?16:1)*.006,-3,3)*(e.shiftKey?3:1);
    },{passive:false});
    flyTo({position:[11.4,1.52,10.6],target:[7.4,1,4.2],perspective:1,fov:62},0);
  }
  const viewProjection=new T.Matrix4();
  function update(cam,t){
    if(free)drive(t);
    if(!manual){
      floor(cam.x,cam.y,0,shot.target);
      shot.position.copy(shot.target).addScaledVector(back,distance);
      shot.height=height/cam.z;
      shot.perspective=0;
    }else if(flight){
      const {from,to,ms,start}=flight;
      const u=ms>0?clamp((t-start)/ms,0,1):1,k=u*u*(3-2*u);
      shot.target.lerpVectors(from.target,to.target,k);
      shot.position.lerpVectors(from.position,to.position,k);
      for(const key of ['height','perspective'])shot[key]=T.MathUtils.lerp(from[key],to[key],k);
      if(u===1)flight=null;
    }
    const {position,target,height:h,perspective:p}=shot;
    camera.position.copy(position);
    camera.lookAt(target);
    camera.updateMatrixWorld();
    // Clip w = 1-p + p*distance/focus. The target plane keeps its exact
    // framing through a lens blend. Remap near and far to -w and +w.
    const n=camera.near,f=camera.far,a=1-p,b=p/Math.max(.01,position.distanceTo(target));
    const z=(2*a+b*(n+f))/(f-n);
    camera.projectionMatrix.set(2*H/(W*h),0,0,0, 0,2/h,0,0, 0,0,-z,-a-n*(b+z), 0,0,-b,a);
    camera.projectionMatrixInverse.copy(camera.projectionMatrix).invert();
    viewProjection.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse);
    canvas.parentElement.classList.toggle('detached-camera',manual);
  }
  return {update,viewProjection,flyTo,orbit,pan,zoom,snapshot,
    resume:reset,get perspective(){return shot.perspective;},get manual(){return manual;},get moving(){return !!flight;}};
}

// The P1 export grouped the tufting, stitching and hardware by material,
// separate from the six swinging cores. Split only those index lists. Keep
// the common vertex buffers (including any UVs) and leave wall trim fixed.
function doorDetails(root,doors){
  const fixed=root.getObjectByName('Static');
  if(!fixed)return;
  const leaves=new Map();
  for(const d of doors){
    const pair=['L','R'].map(s=>root.getObjectByName('Screen'+d.screen+s));
    leaves.set(d,pair);
    for(const leaf of pair)if(leaf){
      // Christmas bows at the two jambs stay on the wall.
      for(const o of [...leaf.children]){
        if(['Christmas | balsam shadow','30 | claret velvet'].includes(o.material?.name))fixed.attach(o);
      }
    }
  }
  for(const mesh of [...fixed.children]){
    if(!mesh.isMesh||!/(oxblood leather upholstery|burgundy upholstery stitching|worn theatre brass plates|Pass6 rubbed metal)/i.test(mesh.material.name))continue;
    const g=mesh.geometry,points=g.attributes.position,index=g.index;
    const groups=new Map();
    for(let i=0;i<(index?.count??points.count);i+=3){
      const ids=[i,i+1,i+2].map(j=>index?index.getX(j):j);
      const x=ids.reduce((sum,id)=>sum+points.getX(id),0)/3;
      const door=doors.find(d=>Math.abs(x-d.at)<.46);
      const leaf=door&&ids.every(id=>points.getZ(id)>-.02&&points.getZ(id)<.13&&
        points.getY(id)>.02&&points.getY(id)<1.48&&Math.abs(points.getX(id)-door.at)<.47)
        ?leaves.get(door)[x<door.at?0:1]:null;
      if(!groups.has(leaf))groups.set(leaf,[]);
      groups.get(leaf).push(...ids);
    }
    if(groups.size===1&&groups.has(null))continue;
    for(const [parent,ids] of groups){
      const geometry=new T.BufferGeometry();
      for(const [name,data] of Object.entries(g.attributes))geometry.setAttribute(name,data);
      geometry.setIndex(ids);
      const part=new T.Mesh(geometry,mesh.material);
      part.name=mesh.name;
      fixed.add(part);
      if(parent)parent.attach(part);
    }
    fixed.remove(mesh);
  }
}

// Door sheets still own the simulation clocks (including hold and reversal).
// Move the named leaves in the GLB instead of painting a second set of doors.
function doorRig(root,art,shots){
  const drives=[];
  if(!root.userData.baked)doorDetails(root,art.door_anims||[]);
  function hinge(spec,name,x,z,direction){
    const leaf=root.getObjectByName(name);
    if(!leaf)return;
    const pivot=new T.Group();
    pivot.name=name+'Hinge';
    pivot.position.set(x,0,z);
    root.add(pivot);
    pivot.attach(leaf);
    drives.push({spec,pivot,direction});
  }
  for(const d of art.door_anims||[]){
    if(!d.screen)continue;
    const [l,r]=d.opening_world;
    hinge(d,'Screen'+d.screen+'L',l[0]+.09,l[1],1);
    hinge(d,'Screen'+d.screen+'R',r[0]-.09,r[1],-1);
  }
  const wc=art.restroom?.door_anim;
  if(wc)hinge(wc,'WC',wc.opening_world[0][0]+.04,wc.opening_world[0][1],-1);
  for(const [i,stall] of (art.restroom?.stalls||[]).entries()){
    const d=stall.door_anim;
    if(d)hinge(d,'Stall'+(i+1),d.opening_world[0][0],d.opening_world[0][1],-1);
  }
  return ()=>{
    for(const {spec,pivot,direction} of drives){
      const shot=shots.find(s=>s.spec===spec);
      const t=shot?shot.t*(spec.fps||18)/spec.frames:0;
      const k=clamp(Math.min(t,1-t)/.35,0,1);
      pivot.rotation.y=direction*1.43*k*k*(3-2*k);
    }
  };
}

export async function createThreeWorld({canvas,q,fail,art,shots,traffic,sirens,weather}){
  const stage=document.getElementById('stage');
  stage.insertBefore(canvas,document.getElementById('cam'));
  stage.classList.add('model-room');
  stage.classList.toggle('game-camera',q.get('view')==='free');
  const renderer=new T.WebGLRenderer({canvas,alpha:false,depth:true,antialias:true,powerPreference:'high-performance'});
  renderer.debug.onShaderError=(gl,p,vs,fs)=>fail(gl.getProgramInfoLog(p)||gl.getShaderInfoLog(vs)||gl.getShaderInfoLog(fs)||'room shader');
  let lost=false,timer;
  canvas.addEventListener('webglcontextlost',event=>{
    event.preventDefault();lost=true;
    timer=setTimeout(()=>fail('room context did not recover'),3000);
  });
  canvas.addEventListener('webglcontextrestored',()=>{
    clearTimeout(timer);
    // Rebuild the sprite atlas and all its raw GL resources too.
    location.reload();
  });
  const library=materialLibrary(renderer,root);
  const [cal,model,extras]=await Promise.all([
    fetch(root+'camera.json').then(r=>r.json()),
    new GLTFLoader().setKTX2Loader(library.ktx).setMeshoptDecoder(MeshoptDecoder).loadAsync(root+'lobby.glb'),
    new GLTFLoader().setKTX2Loader(library.ktx).setMeshoptDecoder(MeshoptDecoder).loadAsync(root+'extras.glb')
  ]);
  const scene=new T.Scene(),lobbyRoot=model.scene;
  const fade=await library.bind(model);
  scene.add(lobbyRoot);
  // The original projection collapses the nutcracker and cloth onto
  // one another. Advance the case and cloth together along the camera ray.
  const housing=lobbyRoot.getObjectByName('PollScreen');
  if(housing&&!lobbyRoot.userData.baked)housing.position.set(.19,.19*Math.sqrt(2/3),.19);
  const snow=snowfall(scene,weather);
  const driveTraffic=vehicles(scene,extras.scene,traffic,sirens);
  const stepDoors=doorRig(lobbyRoot,art,shots);
  // Temporary diffuse rig for the unlit, vertex-only export.
  if(!lobbyRoot.userData.baked){
    const key=new T.DirectionalLight(0xffe6d6,2.1);
    key.position.set(6,12,4);
    scene.add(new T.HemisphereLight(0xfff4ff,0xa6a6d8,1.3),key);
  }else{
    // Baked shaders ignore scene lights. Moving traffic still needs fill.
    scene.add(new T.HemisphereLight(0xfff4ff,0xa6a6d8,1.6));
  }
  const camera=new T.OrthographicCamera(-1,1,1,-1,.035,cal.far);
  const controls=rig(camera,cal,canvas,q.get('view')==='free');
  controls.update({x:960,y:540,z:1},0);
  renderer.setClearColor(0x16132a);
  renderer.setSize(W,H,false);
  await renderer.compileAsync(scene,camera);
  renderer.render(scene,camera);
  const gl=renderer.getContext();
  if(gl.getError()!==gl.NO_ERROR)throw Error('room warm-up failed');
  let previousFade;
  function draw(cam,scale,t){
    if(lost)return;
    const w=Math.round(W*scale*devicePixelRatio),h=Math.round(H*scale*devicePixelRatio);
    if(canvas.width!==w||canvas.height!==h)renderer.setSize(w,h,false);
    stepDoors();driveTraffic(t);snow(t,h);
    const opacity=controls.manual?1:cam.mqa??1;
    if(opacity!==previousFade){
      for(const [m,base] of fade){
        m.opacity=base*opacity;
        if(m.uniforms?.alpha)m.uniforms.alpha.value=m.opacity;
        m.depthWrite=m.opacity>=1;
      }
      previousFade=opacity;
    }
    renderer.render(scene,camera);
  }
  return {groundHeight:heightField(lobbyRoot),scene,lobbyRoot,camera,renderer,controls,draw,update:controls.update,get lost(){return lost;}};
}
