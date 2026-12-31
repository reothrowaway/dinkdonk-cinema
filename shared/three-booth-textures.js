import * as T from 'three';
import {KTX2Loader} from 'three/addons/loaders/KTX2Loader.js';

// The booth's baked pictures (roxy3d/three/booth, encode.py then compress.py). Graphics cards that read BC7 get <name>.ktx2, a
// quarter of the graphics memory; any other card, or a missing or broken file, gets <name>.webp. Both hold the same numbers.
//   const map=await loadBoothTexture(renderer,dir,'desk');       ?boothtex=webp = always the .webp
const plain=new URLSearchParams(globalThis.location?.search||'').get('boothtex')==='webp',released=new Uint8Array(0);
let ktx=null,turn=0;
const lanes=[Promise.resolve(),Promise.resolve()];                    // two files at a time

// Download and unpack beside the page (ktx2-worker.js, the room textures' own). null = it did not work.
function unpack(url){
  return new Promise(done=>{
    let w=null;
    const end=buffer=>{clearTimeout(late);w?.terminate();done(buffer);};
    const late=setTimeout(()=>end(null),40000);
    try{
      w=new Worker(new URL('./ktx2-worker.js',import.meta.url),{type:'module'});
      w.onmessage=({data})=>end(data.buffer||null);
      w.onerror=e=>{e.preventDefault?.();end(null);};
      w.postMessage({id:1,url});
    }catch{end(null);}
  });
}

async function compressed(renderer,url){
  ktx||=new KTX2Loader().detectSupport(renderer);
  let buffer=await unpack(url);
  if(!buffer){
    const res=await fetch(url,{signal:AbortSignal.timeout(30000)});
    if(!res.ok)throw Error('HTTP '+res.status);
    buffer=await res.arrayBuffer();
  }
  const map=await new Promise((resolve,reject)=>ktx.parse(buffer,resolve,reject)),{width,height}=map.image;
  if(map.format!==T.RGBA_BPTC_Format||map.mipmaps.length!==Math.floor(Math.log2(Math.max(width,height)))+1||
     map.mipmaps.some(m=>m.data.byteLength!==16*Math.ceil(m.width/4)*Math.ceil(m.height/4))){map.dispose();throw Error('not BC7 with all its mips');}
  // Once uploaded only the graphics card needs it: let the 22 MB copy go (as three-materials.js does; a lost context reloads the page).
  map.onUpdate=()=>{
    map.onUpdate=null;
    const buffers=new Set(map.mipmaps.map(m=>m.data.buffer));
    for(const m of map.mipmaps)m.data=released;
    for(const b of buffers)b.transfer?.(0);
  };
  return map;
}

export async function loadBoothTexture(renderer,dir,name){
  let map=null;
  if(!plain&&renderer.extensions.has('EXT_texture_compression_bptc')){
    const lane=turn++%lanes.length,job=lanes[lane].then(()=>compressed(renderer,new URL(name+'.ktx2',dir).href));
    lanes[lane]=job.catch(()=>{});
    map=await job.catch(error=>{console.warn('[booth] using the .webp for',name,error);return null;});
  }
  map||=await new T.TextureLoader().loadAsync(new URL(name+'.webp',dir).href);
  map.flipY=false;map.colorSpace=T.NoColorSpace;map.anisotropy=8;
  return map;
}
