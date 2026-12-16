// Christmas lobby. Coordinates are glTF (u, height, v), in Blender units.
import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';

const root='roxy3d/three/lobby/';
const V=T.Vector3, clamp=T.MathUtils.clamp;
const W=1920,H=1080;
export function floor(x,y,stand=0){
  const a=(x-900)/120,b=(y+stand-350)/60;
  return new V(b+a,stand/Math.sqrt(5400),b-a);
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
  if(free){
    canvas.addEventListener('contextmenu',e=>e.preventDefault());
    canvas.addEventListener('pointerdown',e=>canvas.setPointerCapture(e.pointerId));
    canvas.addEventListener('pointermove',e=>{
      if(!canvas.hasPointerCapture(e.pointerId))return;
      const s=H/canvas.getBoundingClientRect().height;
      if(e.shiftKey||e.buttons&6)pan(-e.movementX*s,-e.movementY*s);
      else orbit(-e.movementX*.004*s,-e.movementY*.004*s);
    });
    canvas.addEventListener('wheel',e=>{e.preventDefault();zoom(Math.exp(-e.deltaY*.001));},{passive:false});
    orbit(.42,.12);
  }
  const viewProjection=new T.Matrix4();
  function update(cam,t){
    if(!manual){
      shot.target.copy(floor(cam.x,cam.y));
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
    resume(){manual=false;flight=null;},get perspective(){return shot.perspective;},get manual(){return manual;},get moving(){return !!flight;}};
}

// Optional material overrides in the baked GLB's scene extras, keyed by
// Blender material name. Embedded glTF color and emissive maps also work.
async function surfaces(model){
  const loader=new T.TextureLoader(),maps=new Map(),variants=new Map(),fade=[];
  function texture(path,channel=0){
    const key=channel+':'+path;
    if(!maps.has(key))maps.set(key,loader.loadAsync(root+path).then(tex=>{
      tex.flipY=false;tex.channel=channel;
      tex.colorSpace=channel?T.NoColorSpace:T.SRGBColorSpace;
      return tex;
    }));
    return maps.get(key);
  }
  const tasks=[];
  model.traverse(o=>{
    if(!o.isMesh)return;
    const source=o.material,name=source.name;
    let group=o;
    while(group.parent&&group.parent!==model)group=group.parent;
    const fades=/^Marquee|^Glass$/.test(group.name);
    const id=source.uuid+':'+fades+':'+!!o.geometry.attributes.normal;
    if(!variants.has(id)){
      const spec=model.userData.materials?.[name]||source.userData;
      const mat=new T.MeshStandardMaterial({name,color:source.color,map:source.map,
        emissive:source.emissive||0,emissiveMap:source.emissiveMap||null,roughness:.84,
        side:T.DoubleSide,flatShading:!o.geometry.attributes.normal});
      variants.set(id,mat);
      for(const key of ['baseColor','emissive','lightMap']){
        if(typeof spec[key]!=='string')continue;
        if(!o.geometry.attributes.uv)throw Error('Missing UV1 for '+name);
        if(key==='lightMap'&&!o.geometry.attributes.uv1)throw Error('Missing UV2 for '+name);
        tasks.push(texture(spec[key],key==='lightMap'?1:0).then(tex=>{
          if(key==='baseColor'){mat.map=tex;mat.color.set(0xffffff);}
          if(key==='emissive'){mat.emissiveMap=tex;mat.emissive.set(0xffffff);}
          if(key==='lightMap'){mat.lightMap=tex;mat.lightMapIntensity=spec.intensity??Math.PI;}
        }));
      }
      const clear=/^(glass|water streak)$|vestibule glass|perspex|guard glass|glass glint|water beads|physical runoff/i.test(name);
      if(clear||source.transparent){
        mat.transparent=true;mat.opacity=clear ? .18 : source.opacity;mat.depthWrite=false;
      }
      if(fades)fade.push([mat,mat.opacity]);
    }
    o.material=variants.get(id);
  });
  await Promise.all(tasks);
  return fade;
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

export async function createThreeWorld({canvas,q,fail,art,shots}){
  const stage=document.getElementById('stage');
  stage.insertBefore(canvas,document.getElementById('cam'));
  stage.classList.add('model-room');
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
  const [cal,model]=await Promise.all([
    fetch(root+'camera.json').then(r=>r.json()),
    new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(root+'lobby.glb')
  ]);
  const scene=new T.Scene(),lobbyRoot=model.scene;
  const fade=await surfaces(lobbyRoot);
  scene.add(lobbyRoot);
  const stepDoors=doorRig(lobbyRoot,art,shots);
  // Temporary diffuse rig for the unlit, vertex-only export.
  if(!lobbyRoot.userData.baked){
    const key=new T.DirectionalLight(0xffe6d6,2.1);
    key.position.set(6,12,4);
    scene.add(new T.HemisphereLight(0xfff4ff,0xa6a6d8,1.3),key);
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
    stepDoors();
    const opacity=controls.manual?1:cam.mqa??1;
    if(opacity!==previousFade){
      for(const [m,base] of fade){
        m.opacity=base*opacity;
        m.transparent=m.opacity<1;
        m.depthWrite=!m.transparent;
      }
      previousFade=opacity;
    }
    renderer.render(scene,camera);
  }
  return {scene,lobbyRoot,camera,renderer,controls,draw,update:controls.update,get lost(){return lost;}};
}
