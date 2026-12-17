import * as T from 'three';
import {retryAsset} from './three-materials.js';
import {houseScreen} from './three-preshow.js';
import {snowCaps} from './three-powder.js';

// The production tracks are 1-based at 30 Hz. B's camera and geometry
// already include the shift to the common world. Never interpolate the cut.
const cut=1100,end=1600,clamp=x=>T.MathUtils.clamp(x,1,end);
function tracks(root,data){
  const updates=[];
  for(const [name,values] of Object.entries(data.matrices)){
    const o=root.getObjectByName(name);
    if(!o)throw Error('Missing motion target '+name);
    o.matrixAutoUpdate=false;
    updates.push(i=>{o.matrix.fromArray(values[i]);o.matrixWorldNeedsUpdate=true;});
  }
  for(const [name,values] of Object.entries(data.visibility)){
    const o=root.getObjectByName(name);
    if(!o)throw Error('Missing visibility target '+name);
    updates.push(i=>{o.visible=values[i];});
  }
  return i=>{for(const update of updates)update(i);};
}
function flakes(root,points,fields){
  return fields.map(({start,count,velocity,frequency,drift,wrap,radius},i)=>{
    const group=root.getObjectByName('Snow'+i);
    if(group.userData.count!==count)throw Error('Snow field mismatch');
    const data=new Float32Array(points,start,count*4);
    const geom=new T.BufferGeometry();
    const pos=new T.BufferAttribute(new Float32Array(count*3),3);
    geom.setAttribute('position',pos);
    const mat=new T.PointsMaterial({color:0xcddfff,size:2*radius,transparent:true,opacity:.098,depthWrite:false});
    const mesh=new T.Points(geom,mat);
    mesh.frustumCulled=false;group.add(mesh);
    return t=>{
      let active=0;
      for(let j=0;j<data.length;j+=4){
        const y=T.MathUtils.euclideanModulo(data[j+1]-velocity*t,wrap);
        if(y>data[j+3])pos.setXYZ(active++,data[j]+drift*Math.sin(frequency*t+data[j]),y,data[j+2]);
      }
      pos.needsUpdate=true;geom.setDrawRange(0,active);
    };
  });
}
export function flightRig({url,library,loader,hall,audUrl,lobbyRoot,scene,stage,camera,controls,removeRunoff}){
  const {near,far}=camera;
  const roots={lobby:lobbyRoot,aud:hall.scene};
  let frames,motion,snow,screen,refreshAt=0,previous=0,position=0,parked=false;
  let generation=0,loading=null,windowKey='';
  // The atlas sheets span street AND interior primitives throughout A.
  // Evict by root, never by distance to a doorway. With at most three
  // authored rows per update, these leads exceed a full room of batches.
  function windowFor(row,dir){
    if(row<=cut){
      if(dir<0)return row<=450?['A','lobby']:['A'];
      if(row<=560)return ['A','lobby'];
      return row>=820?['A','B']:['A'];
    }
    return dir<0&&row<=1350?['B','A']:['B','aud'];
  }
  function prepare(parts){
    windowKey=parts.join('/');
    return library.stream(...parts);
  }
  function advance(row,dir){
    const parts=windowFor(row,dir);
    if(parts.join('/')!==windowKey)void prepare(parts);
  }
  async function warmHall(){
    try{
      await library.bind(hall,audUrl,null,'aud');
      flight.hallReady=true;
      flight.hallError='';
    }catch(error){
      flight.hallError='Auditorium textures unavailable, retrying';
      console.warn(flight.hallError,error);
      setTimeout(warmHall,8000);
    }
  }
  async function load(){
    async function read(file,binary=false){
      const res=await fetch(url(file),{signal:AbortSignal.timeout(30000)});
      if(!res.ok)throw Error('Flight asset unavailable '+file);
      return binary?res.arrayBuffer():res.json();
    }
    const a=url('route/A.glb'),b=url('route/B.glb');
    const [A,B,cameras,actions,points,fields]=await retryAsset(()=>Promise.all([
      loader.loadAsync(a.href),loader.loadAsync(b.href),read('route/camera.bin',true),
      read('route/motion.json'),read('route/flakes.bin',true),read('route/flakes.json')
    ]));
    frames=new Float64Array(cameras);
    if(frames.length!==48*end)throw Error('Incomplete flight cameras');
    motion={A:tracks(A.scene,actions.A),B:tracks(B.scene,actions.B)};
    await Promise.all([library.bind(A,a,null,'A'),library.bind(B,b,null,'B')]);
    removeRunoff(A.scene);
    A.scene.add(snowCaps());
    snow=flakes(A.scene,points,fields);
    screen=houseScreen(hall.scene,B.scene,flight.layout);
    roots.A=A.scene;roots.B=B.scene;
    roots.A.visible=roots.B.visible=false;
    scene.add(roots.A,roots.B);
    flight.seats=screen.seats;
  }
  function select(part){
    if(flight.part===part)return;
    for(const [key,root] of Object.entries(roots))root.visible=key===part;
    stage.classList.toggle('route-view',part!=='lobby');
    flight.part=part;
    flight.inHall=part==='B'||part==='aud';
  }
  // Normal cuts select a warm room immediately. During travel a cut may
  // target a retired root. Keep drawing the current shot until it is ready.
  async function park(aud){
    const token=++generation,dest=aud?'aud':'lobby';
    if(!library.ready(dest)){
      flight.direction=0;
      flight.destination=dest;
      await prepare([flight.part,dest]);
      if(token!==generation)return;
    }
    parked=aud;
    flight.direction=flight.stops=previous=0;
    flight.destination=null;
    flight.error='';
    position=flight.row=aud?end:0;
    select(dest);
    void prepare(['lobby','aud']);
    camera.matrixAutoUpdate=camera.matrixWorldAutoUpdate=!aud;
    if(!aud){
      camera.near=near;camera.far=far;
      controls.resume();window.DD_FLY?.wide();
    }
  }
  async function play({reverse=false}={}){
    const dest=reverse?'lobby':'aud';
    if(!flight.layout || !flight.hallReady || flight.destination===dest)return;
    if(!flight.direction&&flight.part===dest){
      if(flight.destination)park(dest==='aud');
      return;
    }
    const token=++generation;
    flight.destination=dest;
    flight.error='';
    try{
      if(!screen)await (loading??=load().finally(()=>{loading=null;}));
      if(token!==generation)return;
      // Finish the first upload before departure. A reversal close to
      // either boundary also prepares the new destination before turning.
      const dir=reverse?-1:1;
      const parts=windowFor(Math.round(position)||1,dir);
      flight.direction=0;
      if(!parts.includes(flight.part))parts.push(flight.part);
      await prepare(parts);
      if(token!==generation)return;
      if(!position||parked){
        await screen.refresh();
        if(token!==generation)return;
        refreshAt=performance.now()+8000;
        window.DD_FLY?.wide();
      }
      flight.direction=dir;
      if(!position)position=reverse?end:1;
      parked=false;previous=0;
    }catch(error){
      if(token!==generation)return;
      flight.error='Flight unavailable. Retry Fly or cut directly.';
      flight.destination=null;
      if(!position||parked)void prepare(['lobby','aud']);
      console.warn(flight.error,error);
    }
  }
  function update(cam,t){
    if(parked)return;
    if(!position){controls.update(cam,t);return;}
    // Advance in authored time. Keep both sides of the dark hand-off
    // even if the previous frame took longer than the fade.
    if(previous&&flight.direction)position+=flight.direction*T.MathUtils.clamp(t-previous,0,100)*.03;
    previous=t;
    if(position<1){park(false);controls.update(cam,t);return;}
    if(position>=end&&flight.direction>0){park(true);return;}
    const row=flight.row=Math.round(position),offset=48*(row-1);
    const part=row<=cut?'A':'B';
    select(part);
    if(flight.direction)advance(row,flight.direction);
    camera.matrixAutoUpdate=camera.matrixWorldAutoUpdate=false;
    camera.matrixWorldInverse.fromArray(frames,offset+7);
    camera.matrixWorld.copy(camera.matrixWorldInverse).invert();
    camera.matrix.copy(camera.matrixWorld);
    camera.matrix.decompose(camera.position,camera.quaternion,camera.scale);
    camera.projectionMatrix.fromArray(frames,offset+23);
    camera.projectionMatrixInverse.copy(camera.projectionMatrix).invert();
    camera.near=frames[offset+43];camera.far=frames[offset+44];
    controls.viewProjection.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse);
    flight.stops=frames[offset+39];
    flight.lens=frames[offset+40]?0:1;
    motion[part](row-(part==='A'?1:cut+1));
    if(part==='A')for(const move of snow)move(row/30);
    else screen.paint((row-cut)/30);
    if(t>=refreshAt){
      refreshAt=t+8000;
      screen.refresh();
    }
  }
  const flight={play,park,update,hallReady:false,hallError:'',error:'',destination:null,
    get loading(){return !!flight.destination&&!flight.direction;},row:0,part:'lobby',direction:0,stops:0,inHall:false,seats:[],
    async seek(row){
      if(!screen||!Number.isFinite(row))throw Error('Start flight before seeking');
      const token=++generation;
      const next=clamp(Math.round(row));
      flight.direction=0;
      await prepare([flight.part,next<=cut?'A':'B']);
      if(token!==generation)return;
      position=next;parked=false;previous=0;
    }};
  void warmHall();
  return flight;
}
