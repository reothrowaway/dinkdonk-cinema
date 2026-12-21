// Leave out the lobby triangles its camera can never see (perf, 21 Dec 2026).
// The room camera pans and zooms along one fixed direction. Of the 5 million triangles of the still, opaque model most lie
// behind something else from there and were still transformed, and often shaded, every frame. roxy3d/tools/lobby-cut.mjs
// finds the ones that can show and writes shared/lobby-cut.bin. Each mesh gets a second index over the same vertices. The
// full one comes back for the flight, the free camera and City view. Every mesh must still match the file, or none is cut.
import * as T from 'three';

// Parts that open, move, fade or come and go. They neither get cut nor hide anything.
const LOOSE=/^(Marquee|Screen\d|WC|Stall|Curtains?|Projector|Poll|LivingWindows|Bus|Car|CafeLamp|RoomCamera|BlizzardRoad|Cloud shell|Corridor|CanopySnow|CanopyDrift|WinterCanopy|SillLamps|CanopyLenses|DoorTrim|Doors$|City |Snowfall)/;

export function candidates(root){
  const list=[];
  const visit=o=>{
    if(!o.visible||o.isLight||LOOSE.test(o.name)||/-front$/.test(o.name))return;
    const m=o.material;
    if(o.isMesh&&!o.isInstancedMesh&&o.geometry.index&&m.isShaderMaterial&&!m.transparent&&m.depthWrite&&m.defines?.LINKED_LOBBY)list.push(o);
    o.children.forEach(visit);
  };
  root.children.forEach(visit);
  return list;
}

// Place in the model, finish, position and a sample of the triangles. Cheap enough to check on every load.
export function signature(o,root){
  const path=[];
  for(let n=o;n&&n!==root;n=n.parent)path.push(n.name||n.type);
  const {index,attributes:{position:p}}=o.geometry,ix=index.array;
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

export function lobbyCut(root,url,lost){
  const swaps=[];
  let on=false,state='loading';
  async function load(){
    const response=await fetch(url);
    if(!response.ok)throw Error('HTTP '+response.status);
    const data=await response.arrayBuffer(),size=new DataView(data).getUint32(0,true);
    const {version,meshes}=JSON.parse(new TextDecoder().decode(new Uint8Array(data,4,size))),bits=new Uint8Array(data,4+size);
    if(version!==1)throw Error('version '+version);
    root.updateMatrixWorld(true);
    const list=candidates(root),byKey=new Map(meshes.map(m=>[m.key,m]));
    const pairs=list.map(o=>[o,byKey.get(signature(o,root))]);
    const strange=pairs.filter(([o,m])=>!m||m.n*3!==o.geometry.index.count);
    if(strange.length||list.length!==meshes.length)
      throw Error(`${strange.length} of ${list.length} meshes differ from the file (${meshes.length}), run roxy3d/tools/lobby-cut.mjs`);
    // One mesh a frame, so neither the loop nor the upload of its index shows.
    for(const [o,m] of pairs){
      if(m.keep===m.n)continue;
      await new Promise(r=>requestAnimationFrame(r));
      if(lost())return;
      const full=o.geometry,ix=full.index.array,Type=ix.constructor,keep=new Type(m.keep*3);
      let n=0;
      for(let t=0;t<m.n;t++){
        const at=m.at+t;
        if(bits[at>>3]>>(at&7)&1){keep[n++]=ix[3*t];keep[n++]=ix[3*t+1];keep[n++]=ix[3*t+2];}
      }
      const cut=new T.BufferGeometry();
      for(const [name,a] of Object.entries(full.attributes))cut.setAttribute(name,a);
      cut.setIndex(new T.BufferAttribute(keep,1));
      cut.boundingBox=full.boundingBox;cut.boundingSphere=full.boundingSphere;
      swaps.push({o,full,cut});
      if(on&&o.geometry===full)o.geometry=cut;
    }
    state='ready';
  }
  load().catch(error=>{state='off';console.warn('[three-cut] drawing the full lobby:',error.message);});
  const set=value=>{
    if(value===on)return;
    on=value;
    for(const s of swaps){
      if(o_is(s,!value))s.o.geometry=value?s.cut:s.full;
    }
  };
  // Another part of the page may have given the mesh a geometry of its own since. Leave that alone.
  const o_is=(s,cut)=>s.o.geometry===(cut?s.cut:s.full);
  return {set,get state(){return state;},get on(){return on;},swaps};
}
