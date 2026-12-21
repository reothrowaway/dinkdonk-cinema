// Leave out the triangles a room's own camera can never see (perf, 21 Dec 2026).
// Each room camera pans and zooms along one fixed direction. Of the lobby's 5 million still, opaque triangles most lie
// behind something else from there and were still transformed, and often shaded, every frame. roxy3d/tools/room-cut.mjs
// finds the ones that can show and writes shared/room-cut.bin. Each mesh gets a second index over the same vertices. The
// full one comes back whenever the camera turns (flight, free camera). City view beyond 0.6 has a map of its own, made with the
// backdrop taken off and without triangles far below a pixel. Every mesh of a room must still match the file, or that
// room is drawn in full.
import * as T from 'three';

// Parts that open, move, fade or come and go. They neither get cut nor hide anything.
const LOOSE=/^(DoorL|DoorR|Screen$|Corridor trim|Marquee|Screen\d|WC|Stall|Curtains?|Projector|Poll|LivingWindows|Bus|Car|CafeLamp|RoomCamera|BlizzardRoad|Cloud shell|Corridor|CanopySnow|CanopyDrift|WinterCanopy|SillLamps|CanopyLenses|DoorTrim|Doors$|City |Snowfall)/;

// The triangles a view starts from: City view has taken the backdrop off (three-city.js).
export const indexOf=(o,room)=>{
  const g=o.userData.fullGeometry||o.geometry;
  return room==='city'&&g.userData.cityIndex||g.index;
};

export function candidates(root,room){
  const kind=room==='aud'?'THEATER':'LINKED_LOBBY';
  const list=[];
  const visit=o=>{
    if(!o.visible||o.isLight||LOOSE.test(o.name)||/-front$/.test(o.name))return;
    const m=o.material;
    if(o.isMesh&&!o.isInstancedMesh&&o.geometry.index&&m.isShaderMaterial&&!m.transparent&&m.depthWrite&&m.defines?.[kind])list.push(o);
    o.children.forEach(visit);
  };
  root.children.forEach(visit);
  return list;
}

// Place in the model, finish, position and a sample of the triangles. Cheap enough to check on every load.
export function signature(o,root){
  const path=[];
  for(let n=o;n&&n!==root;n=n.parent)path.push(n.name||n.type);
  const {index,attributes:{position:p}}=o.userData.fullGeometry||o.geometry,ix=index.array;
  let h=2166136261;
  const mix=v=>{h=Math.imul(h^v,16777619);};
  mix(ix.length);mix(p.count);
  for(let i=0;i<ix.length;i+=1+(ix.length>>10)){
    const k=ix[i];
    mix(k);mix(Math.round(p.getX(k)*2048));mix(Math.round(p.getY(k)*2048));mix(Math.round(p.getZ(k)*2048));
  }
  for(const v of o.matrixWorld.elements)mix(Math.round(v*4096));
  return path.reverse().join('/')+'|'+o.material.name+'|'+(h>>>0).toString(36);
}

let file=null;   // both rooms are in it
export function roomCut(root,room,url,lost,prime){
  const swaps=[];
  let on=false,state='loading';
  async function load(){
    file??=fetch(url).then(r=>{if(!r.ok)throw Error('HTTP '+r.status);return r.arrayBuffer();});
    const data=await file,size=new DataView(data).getUint32(0,true);
    const {version,[room]:meshes}=JSON.parse(new TextDecoder().decode(new Uint8Array(data,4,size))),bits=new Uint8Array(data,4+size);
    if(version!==2)throw Error('version '+version);
    root.updateMatrixWorld(true);
    const list=candidates(root,room),byKey=new Map(meshes.map(m=>[m.key,m]));
    const pairs=list.map(o=>[o,byKey.get(signature(o,root)),o.userData.fullGeometry||o.geometry]);
    const strange=pairs.filter(([o,m])=>!m||m.n*3!==indexOf(o,room).count);
    if(strange.length||list.length!==meshes.length)
      throw Error(`${strange.length} of ${list.length} meshes differ from the file (${meshes.length}), run roxy3d/tools/room-cut.mjs`);
    // One mesh a frame, uploaded in a 1x1 draw (prime), so neither the loop nor the first switch shows.
    for(const [o,m,full] of pairs){
      if(m.keep===m.n)continue;
      const ix=indexOf(o,room).array,Type=ix.constructor,keep=new Type(m.keep*3);
      let n=0;
      for(let t=0;t<m.n;t++){
        const at=m.at+t;
        if(bits[at>>3]>>(at&7)&1){keep[n++]=ix[3*t];keep[n++]=ix[3*t+1];keep[n++]=ix[3*t+2];}
      }
      const cut=new T.BufferGeometry();
      for(const [name,a] of Object.entries(full.attributes))cut.setAttribute(name,a);
      cut.setIndex(new T.BufferAttribute(keep,1));
      cut.boundingBox=full.boundingBox;cut.boundingSphere=full.boundingSphere;
      await prime([[o,cut]]);
      if(lost())return;
      o.userData.fullGeometry=full;
      swaps.push({o,full,cut});
      if(on&&o.geometry===full)o.geometry=cut;
    }
    state='ready';
  }
  load().catch(error=>{state='off';file=null;console.warn('[three-cut] '+room+' drawn in full:',error.message);});
  const set=value=>{
    if(value===on)return;
    on=value;
    // Another part of the page may have given a mesh a geometry of its own since. Leave that alone.
    for(const s of swaps)if(s.o.geometry===(value?s.full:s.cut))s.o.geometry=value?s.cut:s.full;
  };
  return {set,get state(){return state;},get on(){return on;},swaps};
}

// Orthographic and looking exactly along the room camera (panned or zoomed at most).
export function along(camera,reference){
  if(camera.projectionMatrix.elements[15]!==1)return false;
  const a=camera.matrixWorld.elements,b=reference.elements;
  for(let i=0;i<11;i++)if(Math.abs(a[i]-b[i])>1e-5)return false;
  return true;
}
