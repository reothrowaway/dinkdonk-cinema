import {auditoriumLight} from './three-aud-light.js';
import {snowRelief,windCarving} from './three-snow.js';
import {nightShader,circuit} from './three-lights.js';
import {hallQuake,hallShader} from './three-cataclysm.js';
import * as T from 'three';
import {KTX2Loader} from 'three/addons/loaders/KTX2Loader.js';
import {EXRLoader} from 'three/addons/loaders/EXRLoader.js';
import {HDRLoader} from 'three/addons/loaders/HDRLoader.js';

// The original P1 GLB omitted alpha and fade flags. These material and node
// indices apply only to that immutable 814-material, 44-node export.
const p1Glass=new Set([0,1,50,62,197,405,420,421,431,434,435,587,589,591,605,606]);
const p1Ground=new Set([8,9,12,13,14,15,16,24,87,102,105,108,183,237,436,443,445,446,447,448,491,551,581]);
const p1Fade=new Set([10,20,26,27]);

// P1 packed the canopy's snow into a city-wide mesh. Partition the
// indices only. The vertex buffers and unrelated roof snow stay shared.
function separateCanopy(model,refs){
  const parts=[];
  model.traverse(o=>{
    if(!o.isMesh||refs.get(o.parent)?.nodes!==9)return;
    const id=refs.get(o.material)?.materials;
    if(id===514||id===556)parts.push(o);
  });
  for(const mesh of parts){
    const g=mesh.geometry,p=g.attributes.position;
    const fixed=[],roof=[];
    for(let i=0;i<g.index.count;i+=3){
      const a=g.index.getX(i),b=g.index.getX(i+1),c=g.index.getX(i+2);
      const x=(p.getX(a)+p.getX(b)+p.getX(c))/3;
      const z=(p.getZ(a)+p.getZ(b)+p.getZ(c))/3;
      const y=(p.getY(a)+p.getY(b)+p.getY(c))/3;
      (x>7&&x<12&&z>8.85&&z<10.4&&y>2.9?roof:fixed).push(a,b,c);
    }
    if(!roof.length)continue;
    if(!fixed.length){mesh.userData.fade=true;continue;}
    const geo=new T.BufferGeometry();
    for(const [name,attr] of Object.entries(g.attributes))geo.setAttribute(name,attr);
    geo.setIndex(roof);
    g.setIndex(fixed);g.computeBoundingSphere();
    const cap=new T.Mesh(geo,mesh.material);
    cap.name='CanopySnow';cap.userData.fade=true;
    mesh.parent.add(cap);
  }
}

// A failed request must not poison subsequent trips. Share the entire retry
// sequence between consumers, including the delay between attempts.
export async function retryAsset(read) {
  const delays=[350,1400];
  for (let attempt=0;;attempt++) {
    try { return await read(); }
    catch (error) {
      if (attempt===delays.length) throw error;
      await new Promise(resolve=>setTimeout(resolve,delays[attempt]));
    }
  }
}

// The baked atlases have large solid regions, especially between UV islands.
// Keep every source texel. Store constant 64x64 tiles as one color, including
// their one-texel bilinear halo in the equality test. Pack the rest with that
// halo so sampling never blends two unrelated tiles. The first rows hold
// the lookup table itself, without another sampler or a new asset format.
function compactBake(bitmap) {
  const size=bitmap.width;
  if((size!==4096 && size!==2048) || size!==bitmap.height || typeof OffscreenCanvas==='undefined')return;
  const canvas=new OffscreenCanvas(size,size);
  const ctx=canvas.getContext('2d',{willReadFrequently:true,alpha:false});
  if(!ctx)return;
  ctx.drawImage(bitmap,0,0);
  const src=new Uint32Array(ctx.getImageData(0,0,size,size).data.buffer);
  canvas.width=canvas.height=1;
  const side=size/64, tiles=[], solid=[];
  for(let y=0;y<size;y+=64)for(let x=0;x<size;x+=64){
    const l=Math.max(0,x-1),r=Math.min(size,x+65),b=Math.min(size,y+65);
    const color=src[y*size+x];
    let flat=true;
    rows:for(let j=Math.max(0,y-1);j<b;j++){
      const end=j*size+r;
      for(let i=j*size+l;i<end;i++)if(src[i]!==color){flat=false;break rows;}
    }
    const index=y/64*side+x/64;
    if(flat)solid.push({index,color});
    else tiles.push({index,x,y,l,r});
  }
  // Skip dense sheets. Avoid paying a second sample for a marginal saving.
  const columns=Math.max(1,Math.ceil(Math.sqrt(tiles.length)));
  const w=columns*66,h=side+Math.ceil(tiles.length/columns)*66;
  if(w*h>=size*size*.94){
    const full=new T.DataTexture(new Uint8Array(src.buffer),size,size);
    full.magFilter=T.LinearFilter;
    return full;
  }
  const data=new Uint8Array(w*h*4),dst=new Uint32Array(data.buffer);
  const entry=i=>Math.floor(i/side)*w+i%side;
  for(const {index,color} of solid)dst[entry(index)]=color;
  tiles.forEach(({index,x,y,l,r},i)=>{
    const col=i%columns,row=Math.floor(i/columns),p=4*entry(index);
    data[p]=col;data[p+1]=row; // alpha zero marks a non-constant tile
    const to=(side+row*66)*w+col*66;
    for(let j=0;j<66;j++){
      const start=Math.min(size-1,Math.max(0,y+j-1))*size,offset=to+j*w;
      dst.set(src.subarray(start+l,start+r),offset+l-x+1);
      if(!x)dst[offset]=src[start];
      if(r===size)dst[offset+65]=src[start+size-1];
    }
  });
  const tex=new T.DataTexture(data,w,h);
  tex.magFilter=T.LinearFilter;
  return tex;
}

export function materialLibrary(renderer,glbUrl){
  const ktx=new KTX2Loader().setTranscoderPath('vendor/three/addons/libs/basis/').detectSupport(renderer);
  const png=new T.TextureLoader(),exr=new EXRLoader(),hdr=new HDRLoader();
  const anisotropy=renderer.capabilities.getMaxAnisotropy(),maps=new Map();
  const uniforms={treeFade:{value:1},gain:{value:1},glossGain:{value:1},emitGain:{value:1},fill:{value:1},down:{value:0}};
  const black=new T.DataTexture(new Uint8Array([0,0,0,255]),1,1);
  black.needsUpdate=true;
  const closeMap={value:black},closeAmount={value:0};
  // Bound simultaneous 4K decodes. Context restoration rebuilds the page.
  const queue=[];
  let active=0,bytes=0;
  // Only the close tile needs an explicit residency toggle.
  const records=new Map();
  const released=new Uint8Array(0);
  function makeResident(tex,record){
    tex.needsUpdate=true;
    renderer.initTexture(tex);
    record.resident=true;
    bytes+=record.bytes;
  }
  // One optional index, never a speculative request per PNG. An incomplete
  // installation or an unsupported transcode falls back to the same URL.
  const base=new URL('roxy3d/three/',document.baseURI).href;
  const index=fetch(new URL('../three-ktx2.json',base),{cache:'no-store',signal:AbortSignal.timeout(4000)})
    .then(r=>r.ok?r.json():null).then(m=>m?.version===1?m.maps:null).catch(()=>null);
  // The staged pack is indexed by the exact Basis payload it replaces.
  // One capability check and index request, no per-map discovery requests.
  const nativeBase=new URL('../native105/',base);
  const nativeIndex=renderer.extensions.has('EXT_texture_compression_bptc') ?
    fetch(new URL('index.json',nativeBase),{cache:'no-store',signal:AbortSignal.timeout(4000)})
      .then(r=>r.ok?r.json():null).then(m=>m?.version===1?m.maps:null).catch(()=>null) : null;
  // Two background threads download and unpack them (ktx2-worker.js, perf 22 Dec 2026: about a second of the page's own
  // thread per start). They close after ten idle seconds. ?ktxworker=0 = unpack on the page as before.
  const crew=[],calls=new Map();
  let crewOff=typeof Worker==='undefined'||new URLSearchParams(location.search).get('ktxworker')==='0',call=0,rest;
  function dismiss(off){
    crewOff||=off;
    for(const w of crew.splice(0))w.terminate();
    for(const done of calls.values())done(null);
    calls.clear();
  }
  function unpack(href){
    if(crewOff)return null;
    clearTimeout(rest);
    try{
      while(crew.length<2){
        const w=new Worker(new URL('./ktx2-worker.js',import.meta.url),{type:'module'});
        w.jobs=0;
        w.onmessage=({data})=>{
          w.jobs--;
          if(data.error)console.warn('Unpacking on the page:',data.error);
          calls.get(data.id)?.(data.buffer||null);
          calls.delete(data.id);
          if(!calls.size)rest=setTimeout(()=>dismiss(false),10000);
        };
        w.onerror=e=>{e.preventDefault?.();dismiss(true);};
        crew.push(w);
      }
    }catch{dismiss(true);return null;}
    return new Promise(done=>{
      const w=crew[0].jobs<=crew[1].jobs?crew[0]:crew[1],id=++call;
      w.jobs++;calls.set(id,done);
      w.postMessage({id,url:href});
      // A worker that never answers (its script stuck in a half-open download) must not hold the start.
      setTimeout(()=>{if(calls.has(id))dismiss(true);},40000);
    });
  }
  async function sidecar(url,space,packed){
    if(!url.startsWith(base))return null;
    const key=url.slice(base.length),entry=(await index)?.[key];
    if(!entry||entry.file!==key.replace(/\.png$/,'.ktx2')||
       entry.tf!==(space===T.SRGBColorSpace?'srgb':'linear')||packed!==(entry.levels===1))return null;
    const matches=tex=>tex.image.width===entry.width&&tex.image.height===entry.height&&tex.mipmaps.length===entry.levels;
    const native=(await nativeIndex)?.[entry.sha256];
    if(typeof native==='string'&&/^[a-f0-9]{64}\.ktx2$/.test(native)){
      try{
        const file=new URL(native,nativeBase);
        let buffer=await unpack(file.href);
        if(!buffer){
          const res=await fetch(file,{signal:AbortSignal.timeout(30000)});
          if(!res.ok)throw Error('Missing native texture');
          buffer=await res.arrayBuffer();
        }
        const tex=await new Promise((resolve,reject)=>ktx.parse(buffer,resolve,reject));
        if(matches(tex)&&tex.format===T.RGBA_BPTC_Format&&
           tex.mipmaps.every(m=>m.data.byteLength===16*Math.ceil(m.width/4)*Math.ceil(m.height/4)))return tex;
        tex.dispose();
        throw Error('Unexpected BC7 format or size');
      }catch(error){console.warn('Using Basis for '+key,error);}
    }
    try{
      const tex=await ktx.loadAsync(base+entry.file);
      if(matches(tex))return tex;
      tex.dispose();
      throw Error('Unexpected image dimensions or mip count');
    }catch(error){
      console.warn('Using PNG for '+key,error);
      return null;
    }
  }
  async function upload(url,loader,space,channel,packed,repeat,root){
    if(active>=(crewOff||!nativeIndex?3:6))await new Promise(resolve=>queue.push(resolve));
    active++;
    try{
      let tex=loader===png?await sidecar(url,space,packed):await loader.loadAsync(url);
      if(!tex){
        const res=await fetch(url,{signal:AbortSignal.timeout(30000)});
        if(!res.ok)throw Error('Missing room texture '+url);
        const options={premultiplyAlpha:'none',colorSpaceConversion:'none'};
        // Only the auditorium's glossy bakes pass the close-view error gate.
        if(packed && /\/route\/maps\/aud-\d+-(up|down)-[a-f0-9]+-gloss\.png$/.test(url)){
          Object.assign(options,{resizeWidth:1024,resizeHeight:1024,resizeQuality:'high'});
        }
        const bitmap=await createImageBitmap(await res.blob(),options);
        tex=packed ? compactBake(bitmap) : null;
        if(tex)bitmap.close();else tex=new T.Texture(bitmap);
      }
      tex.flipY=false;tex.channel=channel;tex.colorSpace=space;
      if(channel===2)tex.anisotropy=anisotropy;
      if(repeat)tex.wrapS=tex.wrapT=T.RepeatWrapping;
      if(packed){tex.generateMipmaps=false;tex.minFilter=T.LinearFilter;}
      let {width:w,height:h}=tex.image;
      let size=w*h*4;
      if(tex.isCompressedTexture){
        size=tex.mipmaps.reduce((total,mip)=>total+mip.data.byteLength,0);
      }else while(tex.generateMipmaps&&(w>1||h>1)){
        w=Math.max(w>>1,1);h=Math.max(h>>1,1);
        size+=w*h*4;
      }
      const record={bytes:size,resident:false};
      records.set(tex,record);
      // Once uploaded only the graphics card needs a room texture: let its unpacked copy go, about 1.1 GB for both rooms
      // (perf 22 Dec 2026). A lost context reloads the page. The close detail map comes and goes, so it keeps its own.
      if((root==='lobby'||root==='aud')&&tex.isCompressedTexture)tex.onUpdate=()=>{
        tex.onUpdate=null;
        // transfer(0) hands the memory back at once, not in one long clean-up seconds after the reveal
        const buffers=new Set(tex.mipmaps.map(mip=>mip.data.buffer));
        for(const mip of tex.mipmaps)mip.data=released;
        for(const b of buffers)b.transfer?.(0);
      };
      if(root==='lobby'||root==='aud')makeResident(tex,record);
      return tex;
    }finally{active--;queue.shift()?.();}
  }
  function readMap(glbUrl,root,path,space,channel,packed,repeat){
    if(!path)return null;
    const url=new URL(path,glbUrl).href;
    const key=[url,space,packed?0:channel,packed,repeat].join('|');
    if(!maps.has(key)){
      const extension=path.split(/[?#]/)[0].split('.').pop().toLowerCase();
      const loader=({ktx2:ktx,exr,hdr})[extension]||png;
      const task=retryAsset(()=>upload(url,loader,space,channel,packed,repeat,root));
      maps.set(key,task);
      task.catch(()=>{if(maps.get(key)===task)maps.delete(key);});
    }
    return maps.get(key);
  }

  // Keep the decoded tile on the CPU between close passes.
  // The actual GPU allocation is only bound above the close threshold.
  let loadingDetail=false,detail;
  function zoomDetail(z){
    if(z<1.6){
      closeAmount.value=0;
      closeMap.value=black;
      if(detail&&records.get(detail).resident){
        const r=records.get(detail);
        detail.dispose();r.resident=false;bytes-=r.bytes;
      }
      return;
    }
    if(!detail&&!loadingDetail&&z>1.85){
      loadingDetail=true;
      readMap(base,'detail','detail78/close.png',T.NoColorSpace,2,false,true)
        .then(tex=>{detail=tex;})
        .catch(error=>{
          console.warn('Close texture unavailable',error);
          setTimeout(()=>{loadingDetail=false;},30000);
        });
    }
    if(!detail)return;
    const r=records.get(detail);
    if(!r.resident){
      if(z<=1.85)return;
      makeResident(detail,r);
      closeMap.value=detail;
    }
    closeAmount.value=T.MathUtils.smoothstep(z,1.9,3.8);
  }
  async function bind(gltf,baseUrl=glbUrl,lights=null,root='lobby'){
    const texture=(...args)=>readMap(baseUrl,root,...args);
    const model=gltf.scene,data=model.userData,variants=new Map(),fade=[],tasks=[],bindings=[];
    const parser=gltf.parser,refs=parser?.associations;
    const preview=!data.baked&&parser?.json.materials?.length===814&&parser.json.nodes.length===44;
    if(preview)separateCanopy(model,refs);
    let missing=0;
    async function build(source,spec,o,flags,fixture,tree){
      const attrs=o.geometry.attributes,name=source.name;
      const map=attrs.uv?source.map:null;
      if(map)map.anisotropy=anisotropy;
      if(preview){
        // Keep the vertex-only preview legible without any baked lighting.
        const emissive=source.color.clone().multiplyScalar(.035).addScalar(.0004);
        return new T.MeshStandardMaterial({...flags,color:source.color,map,emissive,flatShading:!attrs.normal,roughness:.84});
      }
      const encoding=String(spec.encoding??data.encoding??'').toLowerCase();
      const packed=encoding==='linear sqrt';
      const cs=spec.lightMapColorSpace??spec.colorSpace??data.lightMapColorSpace??data.colorSpace??encoding;
      const space=String(cs).toLowerCase()==='srgb'?T.SRGBColorSpace:T.NoColorSpace;
      const colorSpace=packed?T.NoColorSpace:T.SRGBColorSpace;
      const [base,light,gloss,emit,ink]=await Promise.all([
        texture(spec.baseColor,colorSpace,0,packed),
        texture(spec.lightMap,space,1,packed),
        texture(spec.glossy,T.NoColorSpace,1,packed),
        texture(spec.emissive,colorSpace,packed?1:0,packed),
        attrs.uv2?texture(spec.sourcePrint,T.SRGBColorSpace,2,false,spec.wrap==='REPEAT'):null
      ]);
      if(!packed){
        return new T.MeshStandardMaterial({...flags,name,color:base?0xffffff:source.color,map:base||map,
          emissive:emit?0xffffff:source.emissive||0,emissiveMap:emit||source.emissiveMap||null,
          lightMap:light||source.lightMap,lightMapIntensity:spec.intensity??Math.PI,flatShading:!attrs.normal});
      }
      const dim=spec.down,house=name.startsWith('aud-');
      const [dimBase,dimLight,dimGloss,dimEmit]=dim?await Promise.all([
        texture(dim.baseColor,colorSpace,0,true),texture(dim.lightMap,space,1,true),
        texture(dim.glossy,space,1,true),texture(dim.emissive,space,1,true)
      ]):[];
      const sampler=t=>({value:t||black});
      // Only a map packed by compactBake (the PNG fallback) needs the lookup. The compressed ones are plain, and asking four to
      // eight times a pixel cost the lobby about 0.3 ms a frame (perf, 23 Dec 2026).
      const packedBake=[base,light,gloss,emit,dimBase,dimLight,dimGloss,dimEmit].some(t=>t&&t.image.width%66===0&&[32,64].includes(t.image.height%66));
      return new T.ShaderMaterial({...flags,toneMapped:true,
        defines:{...(packedBake?{COMPACT_BAKES:1}:{}),...(data.phaseZero?{LINKED_LOBBY:1}:{}),
          ...(name==='doors-23-solid'?{RESTROOM_TYPE:1}:{}),
          ...(name==='doors-24-solid'?{LOBBY_CARPET:1}:{}),
          ...(/^doors-(20|21|7|8)-solid$/.test(name)?{ROOF_BOARDS:1}:{}),
          ...(tree?{PASS_FIR:1}:{}),
          ...(o.parent?.name==='Dressing6993'?{TRIMMED_FIR:1}:{}),
          ...(data.job57 && name==='doors-22-solid'?{WET_PAVING:1}:{}),
          ...(lights&&name==='doors-21-solid'?{ROAD_FLAKES:1}:{}),
          ...(data.trim63?{HOLIDAY_TRIM:1}:{}),
          ...(spec.sills?{CLEAR_SILLS:1}:{}),
          ...(ink?{PRINTED:1}:{}),...(spec.finish?{['FINISH_'+spec.finish]:1}:{}),...(dim?{THEATER:1}:{})},
        uniforms:{...uniforms,...lights?.uniforms,...(house?hallQuake:{}),closeMap,closeAmount,fixture:{value:fixture},alpha:{value:flags.opacity},base:sampler(base),light:sampler(light),gloss:sampler(gloss),
          emit:sampler(emit),ink:sampler(ink),dimBase:sampler(dimBase),dimLight:sampler(dimLight),
          dimGloss:sampler(dimGloss),dimEmit:sampler(dimEmit)},
        vertexShader:`
         uniform float blizzard;
         #if defined(LINKED_LOBBY) && (defined(FINISH_ridge) || defined(FINISH_snow) || defined(FINISH_sculpt))
          ${snowRelief}
         #endif
         attribute vec2 uv1;
         attribute vec2 uv2;
         varying vec2 albedoUV, lightUV, inkUV;
         varying vec3 local;
         ${lights?'varying vec3 site;':''}
         #ifdef FINISH_softcap
          varying vec3 crownNormal;
         #endif
         void main(){
          #if defined(LINKED_LOBBY) && (defined(FINISH_ridge) || defined(FINISH_snow))
           // Repeated snow caps share a mesh but face different practical lights.
           local=(modelMatrix*vec4(position,1.)).xyz;
           if(blizzard>0.){
            // Roll the leading lip down in irregular scallops, extending
            // only free eaves. Never grow the rim into the cutaway.
            float x=local.x,z=local.z;
            if(local.y>1.1)local.y+=blizzard*smoothstep(1.1,1.52,local.y)*relief(local.xz);
            float wave=.5+.31*sin(6.7*(x+z)+sin(4.31*z))+.19*sin(11.*x+13.5*z);
            float roll=blizzard*(.052+.129*wave);
            if(x<0.&&z>8.38&&z<9.&&local.y>3.12)
             local.y+=roll*smoothstep(8.38,8.75,z);
            if(x>-.37&&x<3.1&&z>9.2&&z<10.3&&local.y>1.3){
             float end=smoothstep(2.37,2.89,x);
             local.x+=roll*end;
             local.y+=roll*(.41+end);
            }
            if(z<.3&&z>-.8&&x>12.48&&x<13.36&&local.y<3.6)
             local.x+=roll*smoothstep(12.48,13.04,x);
            if(local.y>3.1&&local.y<3.69&&z<9.)
             local.y+=blizzard*.013*sin(7.*x+8.*z+.8*sin(2.*x-1.6*z));
           }
           // Displace shared chart boundaries by the same amount on both sides.
           // Low rolls under the crust and deeper drifts on the raised edges.
           if(local.y>3.1 && local.z<9.){
            float x=local.x,z=local.z;
            float drift=sin(5.2*x+2.7*z+sin(4.3*z))+.55*sin(6.7*z-3.1*x);
            float lip=smoothstep(3.43,3.55,local.y);
            float fold=sin(10.*(x+z)+.92*sin(3.*x-4.*z));
            local.y+=.01*drift+lip*(.012+.019*fold);
            // Set the snow back from the garland mounting rails. Taper
            // across the return, where the west sign starts a lower run.
            float back=smoothstep(-.6,.15,x)*(1.-smoothstep(12.88,13.43,x))
                      *(1.-smoothstep(.1,.68,abs(z)));
            float side=smoothstep(-.38,.33,z)*(1.-smoothstep(4.05,4.52,z))
                      *(1.-smoothstep(.1,.57,abs(x)));
            float crust=1.-smoothstep(3.6,3.8,local.y);
            local.z-=.105*back*crust;
            local.x-=.056*side*crust;
            local.y+=.054*max(back,side)*lip*crust;
           }
          #else
           local=position;
          #endif
          #ifdef FINISH_softcap
           crownNormal=normal;
          #endif
          ${lights?'site=(modelMatrix*vec4(position,1.)).xyz;':''}
          #if defined(LINKED_LOBBY) && defined(FINISH_sculpt)
           if(blizzard>0.&&site.z>5.9)site.y+=blizzard*relief(site.xz);
          #endif
          albedoUV=uv; lightUV=uv1; inkUV=uv2;
          #if defined(LINKED_LOBBY) && (defined(FINISH_ridge) || defined(FINISH_snow))
           gl_Position=projectionMatrix*viewMatrix*vec4(local,1.);
          #elif defined(LINKED_LOBBY) && defined(FINISH_sculpt)
           if(blizzard>0.&&site.z>5.9)gl_Position=projectionMatrix*viewMatrix*vec4(site,1.);
           else gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
          #else
           vec3 point=position;
           ${house&&spec.finish==='ornaments'?`
           // Seat the existing star against the tree tip, just in front of the needles.
           if(local.y>3.13&&abs(local.x+local.z-17.31)<.05)
             point+=vec3(.075,-.12,.075);
           `:''}
           gl_Position=projectionMatrix*modelViewMatrix*vec4(point,1.);
          #endif
         }`,
        fragmentShader:`
         ${lights?nightShader:''}
         ${house?hallShader:''}
         uniform sampler2D base,light,gloss,emit,ink;
         #ifdef THEATER
          uniform sampler2D dimBase,dimLight,dimGloss,dimEmit;
          uniform float down;
         #endif
         uniform float alpha,gain,emitGain,glossGain,fill,closeAmount,treeFade;
         uniform sampler2D closeMap;
         varying vec2 albedoUV, lightUV, inkUV;
         varying vec3 local;
         #ifdef FINISH_softcap
          varying vec3 crownNormal;
         #endif
         #if defined(LINKED_LOBBY) && (defined(FINISH_ridge) || defined(FINISH_snow))
          // Soft contact on the powder plane. Expand the footprint in the
          // direction away from each lamp as the caster gets taller.
          float snowShadow(vec2 p,vec2 center,vec2 halfSize,float blur){
           vec2 d=abs(p-center)-halfSize;
           return 1.-smoothstep(-.4*blur,blur,length(max(d,0.))+min(max(d.x,d.y),0.));
          }
         #endif
         #if defined(LINKED_LOBBY) && (defined(FINISH_ridge) || defined(FINISH_snow) || defined(FINISH_softcap) || defined(FINISH_sculpt))
          ${windCarving}
         #endif
         vec3 decodeMap(sampler2D t,vec2 coord){
          #ifdef COMPACT_BAKES
          ivec2 size=textureSize(t,0);
          // Compact bakes are a whole number of 66-pixel columns plus
          // 32 or 64 lookup rows. The original bakes are square powers of two.
          int side=size.y%66;
          if(size.x%66==0 && (side==32 || side==64)){
           vec2 pixel=clamp(coord*float(side*64),vec2(.5),vec2(float(side*64)-.5));
           ivec2 tile=ivec2(pixel/64.);
           vec4 address=texelFetch(t,tile,0);
           if(address.a>.5)return address.rgb*address.rgb;
           vec2 origin=round(address.rg*255.)*66.+vec2(1.,float(side)+1.);
           coord=(origin+(pixel-vec2(tile*64)))/vec2(size);
          }
          #endif
          vec3 x=texture2D(t,coord).rgb;
          return x*x;
         }
         float falloff(vec3 center,vec3 scale){
          vec3 q=(local-center)*scale;
          return 1./(1.+dot(q,q));
         }
         // The fine layer is authored in room units, independent of the
         // much coarser lightmap UVs. Mips suppress subpixel weave at grazing angles.
         vec3 surfaceGrain(vec3 p){
          vec3 a=abs(cross(dFdx(p),dFdy(p)));
          vec2 uv=a.y>max(a.x,a.z)?p.xz:(a.x>a.z?p.zy:p.xy);
          return texture2D(closeMap,uv*.5).rgb-.5;
         }
         ${house?auditoriumLight:''}
         vec3 shade(float dim,sampler2D albedo,sampler2D illumination,sampler2D sheen,sampler2D emission){
          #if defined(LINKED_LOBBY) && defined(FINISH_buddy_glass)
           {
            // Clear showcase glazing. The former panes reflected the round
            // prize pile. Return just the tube and a cool grazing reflection.
            vec3 axis=vec3(viewMatrix[0][2],viewMatrix[1][2],viewMatrix[2][2]);
            vec3 eye=mix(normalize(cameraPosition-site),axis,parallelView);
            vec3 n=normalize(cross(dFdx(site),dFdy(site)));
            float edge=pow(1.-clamp(abs(dot(n,eye)),0.,1.),4.);
            float rim=exp(-46.*abs(.99-site.y));
            return illuminate(vec3(.016,.023,.039)+edge*vec3(.17,.24,.31),
                              vec3(1.,.51,.21)*rim*emitGain);
           }
          #endif
          vec3 color=decodeMap(albedo,albedoUV);
          ${lights||house?'quakeDye=color;':''}
          #ifdef PRINTED
            #ifdef FINISH_billboard
             if(min(inkUV.x,1.-inkUV.x)<.009)discard;
            #endif
            vec4 printColor=texture2D(ink,inkUV);
            if(printColor.a<.1)discard;
            color=mix(color,printColor.rgb,printColor.a);
          #endif
          #ifdef LINKED_LOBBY
           vec3 diffuse;
          #else
           vec3 diffuse=color*(4.*decodeMap(illumination,lightUV)*gain+fill*mix(.17,.052,dim));
          #endif
          vec3 specular=4.*glossGain*decodeMap(sheen,lightUV);
          vec3 glow=16.*emitGain*decodeMap(emission,lightUV);
          #ifdef THEATER
           // The fixed-camera dye formerly shared by the runner, plaster and seats
           // has no useful color off-axis. Tint each physical finish separately.
           vec3 normal=normalize(cross(dFdx(local),dFdy(local)));
           float top=clamp(normal.y,0.,1.);
           float key=.48+.62*max(0.,dot(normal,normalize(vec3(.35,.8,.42))));
           vec3 ambient=mix(vec3(.17,.115,.09),vec3(.029,.013,.018),dim);
           float s=falloff(vec3(.15,5.31,1.2),vec3(3.,1.7,2.4))
                  +falloff(vec3(.15,5.40,5.65),vec3(3.,1.7,2.4))
                  +falloff(vec3(.15,5.80,10.1),vec3(3.,1.7,2.4))
                  +falloff(vec3(.15,5.99,13.7),vec3(3.,1.7,2.4));
           float c=falloff(vec3(.41,1.83,17.2),vec3(4.,2.,1.55))
                  +falloff(vec3(.41,1.83,19.3),vec3(4.,2.,1.55));
           ambient+=s*s*mix(vec3(8.,6.2,2.4),vec3(2.4,.025,.02),dim);
           if(local.z>14.94){
            ambient+=c*vec3(2.8,1.9,.76);
            ambient+=mix(vec3(.07,.08,.04),vec3(.005,.14,.18),dim);
           }
           #ifdef FINISH_corridor
            color=local.y>.1?vec3(.026,.061,.052):vec3(.057,.059,.038);
            float pool=1.-.6*smoothstep(.15,1.12,abs(local.x-1.42));
            diffuse=color*(ambient+4.*decodeMap(illumination,lightUV)*.26)*pool;
           #elif defined(FINISH_velvet)
            diffuse*=vec3(.54,.28,.16)*(.59+.55*top);
           #elif defined(FINISH_carpet)
            vec3 carpet=mix(vec3(.14,.082,.054),vec3(.075,.063,.071),dim);
            vec3 spill=dim*vec3(.01,.38,.55)*exp(-2.2*abs(local.z-.5));
            diffuse=carpet*(ambient+spill+vec3(.13,.12,.1)+4.*decodeMap(illumination,lightUV)*.66)*key;
           #elif defined(FINISH_cloth)
            diffuse=(diffuse+ambient*color)*vec3(.44,1.45,.65)*key;
           #elif defined(FINISH_pine)
            diffuse=(diffuse+ambient*color)*vec3(1.4,.52,.45)*key;
            diffuse+=mix(vec3(.075,.034,.002),vec3(.012,.006,.001),dim)*top;
           #elif defined(FINISH_bulbs)
            glow+=mix(1.,.36,dim)*vec3(6.,1.95,.14);
           #elif defined(FINISH_ornaments)
            diffuse*=vec3(3.,.43,.19);
            glow+=vec3(.25,.07,.006);
           #elif defined(FINISH_screen)
            glow*=.65;
           #elif defined(FINISH_sconce)
            if(local.z<14.94 && dim>.5){glow=vec3(3.,.07,.05);diffuse*=.03;specular*=.02;}
           #else
            diffuse+=color*ambient*key;
            // Spill from the amber inserts along both flights of stairs.
            float aisle=min(abs(local.x-3.475),abs(local.x-15.15));
            float inside=smoothstep(4.,4.52,local.z)*(1.-smoothstep(13.6,14.4,local.z));
            float floorLevel=.46+(local.z-4.52)*.19;
            float pool=inside*exp(-2.*aisle*aisle-5.*abs(local.y-floorLevel));
            diffuse+=top*pool*vec3(.096,.057,.032);
            diffuse+=top*inside*vec3(.012,.006,.003);
           #endif
          #elif defined(LINKED_LOBBY)
           // The Christmas room already includes the linked direct and indirect passes.
           diffuse=color*4.*decodeMap(illumination,lightUV)*gain;
           #ifdef LOBBY_CARPET
            // MIDNIGHT left black light and gloss texels on the intact rug.
            // Interpolate across its foot at the same distance from the
            // glass, retaining the original pile color and live lamp spill.
            vec2 d=abs(local.xz-vec2(7.41,8.53));
            if(abs(local.y)<.0001&&d.x<.42&&d.y<.24){
              float blend=(1.-smoothstep(.30,.42,d.x))*(1.-smoothstep(.15,.24,d.y));
              float t=(local.x-6.99)/.84;
              vec2 left=lightUV+vec2(.024105*(6.99-local.x),0.);
              vec2 right=left+vec2(.024105*.84,0.);
              vec3 lit=mix(decodeMap(illumination,left),decodeMap(illumination,right),t);
              vec3 shine=mix(decodeMap(sheen,left),decodeMap(sheen,right),t);
              diffuse=mix(diffuse,4.*color*lit*gain,blend);
              specular=mix(specular,4.*glossGain*shine,blend);
            }
           #endif
           #ifdef ROOF_BOARDS
            // The wire shadows are also present in the bake. Average one
            // pitch along the dark backing's UV axis, clear of the ink.
            if(abs(local.x+.900)<.0001&&local.z>3.64&&local.z<7.46&&local.y>3.65&&local.y<4.94){
              vec2 stepUV=vec2(.00148,-.00018);
              vec3 lightSum=vec3(0.);
              for(int i=-1;i<=1;i++){
                vec2 at=lightUV+float(i)*stepUV;
                lightSum+=decodeMap(albedo,at)*decodeMap(illumination,at);
              }
              diffuse=lightSum*(4./3.)*gain;
            }
           #endif
           #ifdef RESTROOM_TYPE
            // The embossed face and edges share the solid atlas with
            // the room. Keep the small ivory strokes clear of baked shadows.
            if(abs(local.z-3.12)<.002 && abs(local.x-1.4)<.2 && abs(local.y-1.573)<.028){
              glow=vec3(2.35,1.94,1.36);
              diffuse=specular=vec3(0.);
            }
           #endif
           #if defined(ROOF_BOARDS) || defined(FINISH_billboard) || defined(FINISH_goldInk)
            // Static goosenecks above the west roof. Broaden each pool
            // down the artwork and keep the exposed lip of the shade warm.
            if(local.x> -1.04 && local.x<-.1 && local.y>3.23 && local.z>.39 && local.z<7.56){
              bool cat=local.z>3.4;
              float dx=local.x+(cat?.41:.25);
              float dz=cat?min(abs(local.z-4.35),abs(local.z-6.60)):abs(local.z-1.80);
              float drop=(cat?4.978:4.611)-local.y;
              float width=(cat?.48:.6)+.40*max(0.,drop);
              float pool=exp(-1.6*dz*dz/(width*width)-.95*(drop-.48)*(drop-.48));
              if(dx<-.35 && drop>-.03){
                vec3 warm=vec3(1.,.64,.34);
                glow+=warm*(color*(cat?1.32:.78)+vec3(.049))*(.20+pool);
                #ifdef FINISH_goldInk
                 // Ink20/21 are the raised foil and rule over the dark print.
                 glow+=vec3(1.,.61,.21)*(.47+.91*pool);
                #endif
              }else if(abs(dx)<.15 && dz<.11 && drop>-.12){
                glow+=vec3(.23,.129,.072)*smoothstep(-.098,-.015,drop);
                float rim=smoothstep(-.042,-.015,drop);
                glow+=vec3(2.7,1.53,.54)*rim;
              }
            }
           #endif
           #ifdef FINISH_buddy_tube
            // Preserve the filament through sub-texel islands on the bent ends.
            glow=max(glow,emitGain*vec3(4.5,2.1,.78));
           #elif defined(FINISH_buddy_plush)
            // Warm return off the two rails, strongest on the front row.
            float rim=max(smoothstep(7.86,8.13,local.z),smoothstep(12.4,12.68,local.x));
            diffuse+=color*vec3(.066,.046,.026)*rim;
           #endif
           #ifdef WET_PAVING
            // Slabs 038 through 046 under the entrance. The baked R and G
            // exceed the 4.0 map ceiling. Recover their ratio to intact B
            // from the linear EXR, then separate door light from canopy shade.
            if(abs(local.y)<.002 && local.z>9.16 && local.z<9.815 && local.x>7. && local.x<12.){
             vec3 e=4.*decodeMap(illumination,lightUV);
             e.rg=mix(e.rg,max(e.rg,e.b*vec2(2.94,1.90)),smoothstep(3.90,4.,e.rg));
             vec2 dx=local.x-vec2(9.19,10.25);
             float along=1.-smoothstep(9.41,9.98,local.z);
             float doors=dot(exp(-4.3*dx*dx),vec2(1.));
             float edge=smoothstep(7.,7.43,local.x)*(1.-smoothstep(11.57,12.,local.x));
             float canopy=edge*(.54+.46*along);
             vec3 transmission=vec3(.30,.205,.152)+doors*vec3(1.31,.33,.079);
             diffuse=mix(diffuse,gain*color*e*transmission,canopy);
             specular*=mix(vec3(1.),vec3(.56,.39,.33),canopy);
            }
           #endif
           // Retain the baked shading on the individual materials. Some
           // miniature bulbs are smaller than a texel on the emission sheet.
           #ifdef CLEAR_SILLS
            // The snow shell was wrapping over the bottom of the glass, above the wet sill.
            if(local.y<.27&&abs(local.z-9.)<.145&&local.x>2.91&&local.x<13.09)discard;
           #endif
           #ifdef FINISH_vestibule
            // The amber glass uses a transparent mix. Preserve its emitting lobe on thin panes.
            if(abs(local.z-9.)<.025&&local.x>=2.99&&local.x<=13.01&&local.y<1.98){
             glow=max(glow,emitGain*.72*vec3(1.,.46,.097));
            }
           #elif defined(FINISH_firlight)
            glow=max(glow,emitGain*vec3(5.,2.05,.44));
           #elif defined(FINISH_redglass)
            diffuse*=vec3(16.,.3,.16);
           #elif defined(FINISH_goldglass)
            diffuse*=vec3(18.,3.2,.35);
           #elif defined(FINISH_needle)
            diffuse=diffuse*vec3(1.84,1.83,1.12)+vec3(.024,.084,.013);
            // The added fans lack the original fir's baked lamp spill.
            // Shade their individual needle faces under the same warm bulbs.
            #ifdef TRIMMED_FIR
             vec3 n=normalize(cross(dFdx(local),dFdy(local)));
             float key=.5+.5*dot(n,vec3(.35,.87,.34));
             float tip=.5+.5*sin(36.*local.y+9.*local.x);
             float shadow=smoothstep(.37,.95,key+.19*tip);
             diffuse=diffuse*(.29+.65*shadow)+vec3(.060,.023,.009)*(.23+.91*shadow+.35*tip);
            #endif
           #elif defined(FINISH_lamp) || defined(FINISH_fairy)
            glow=max(glow,emitGain*vec3(3.2,1.34,.38));
           #elif defined(FINISH_skylight)
            glow=max(glow,emitGain*vec3(1.5,.63,.24));
           #elif defined(FINISH_tube)
            glow*=1.8;
           #elif defined(FINISH_cyan)
            glow=max(glow,emitGain*vec3(.6,2.4,3.8));
           #elif defined(FINISH_festive)
            glow*=1.35;
           #elif defined(FINISH_softcap)
            // Individual rolls on the two signs, the neon header and vent caps.
            // Retain the powder map. Its repeated lighting lacks the local rim.
            vec3 n=normalize(crownNormal);
            float top=smoothstep(-.68,.74,n.y);
            float lamp=local.y>5.6 ? n.z : n.x;
            float rim=max(0.,lamp-.24*n.y);
            float hot=local.y>4.35 ? 1. : .49;
            float arc=local.y>5.6 ? local.x : local.z;
            float bulbs=.84+.16*cos(12.*arc);
            diffuse*=.33+.36*top;
            diffuse+=gain*(vec3(.043,.026,.057)+top*vec3(.31,.28,.59)
                    +vec3(1.,.51,.28)*hot*rim*rim*bulbs);
            if(local.x<-.38 && local.x>-1.32 && local.y>4.4 && local.z>.38 && local.z<7.6){
              float d=min(abs(local.z-1.8),min(abs(local.z-4.35),abs(local.z-6.60)));
              glow+=vec3(.25,.136,.064)*exp(-4.*d*d)*rim*rim;
            }
           #elif defined(FINISH_goldInk)
            diffuse=vec3(.63,.289,.085)+.16*diffuse;
           #elif defined(FINISH_sculpt)
            // Same layered-snow response on the newly charted powder.
            diffuse*=vec3(1.48,1.34,1.49);
           #elif defined(FINISH_snow) || defined(FINISH_ridge)
            diffuse*=vec3(1.43,1.45,1.74);
            if(local.y>3.1 && local.z<9.){
             // The linked powder bake lost the colored scatter of the original
             // snow. Soften the rail wash, keeping the baked occlusion underneath.
             float x=local.x,z=local.z;
             float west=1.-smoothstep(-1.3,.3,x);
             float edge=min(abs(x+.25),abs(z+.18));
             float rail=1.-smoothstep(.2,1.46,edge);
             float corner=exp(-.34*((x+1.)*(x+1.)+z*z));
             float high=smoothstep(3.55,3.73,local.y);
             float wash=smoothstep(.04,.31,diffuse.r);
             float cornice=smoothstep(5.,8.,z);
             vec3 sky=mix(vec3(1.11,1.04,1.03),vec3(.56,.49,.59),west*(1.-.56*cornice));
             diffuse*=mix(sky,vec3(.46,.31,.36),rail*wash);
             vec3 scatter=vec3(.021,.017,.05)*(1.+6.*corner);
             scatter+=west*vec3(.047,.031,.066)*cornice;
             scatter+=high*vec3(.112,.067,.135);
             // Warm spill from the skylight glass, with a tighter contact
             // shadow along the feet of the two billboards and neon truss.
             vec2 well=(local.xz-vec2(-3.65,6.35))*vec2(2.4,3.2);
             float pocket=dot(well,well);
             scatter+=vec3(.33,.145,.05)*exp(-1.2*pocket);
             vec2 bed=local.xz;
             // The D7 and D8 area lamps face west and down across each board.
             float board=max(snowShadow(bed,vec2(-1.16,5.55),vec2(.31,1.98),.32),
                             snowShadow(bed,vec2(-.99,1.8),vec2(.29,1.39),.52));
             float stacks=max(snowShadow(bed,vec2(-.78,3.75),vec2(.13,.095),.18),
                              snowShadow(bed,vec2(-.7,7.88),vec2(.13,.09),.2));
             stacks=max(stacks,snowShadow(bed,vec2(-4.46,4.59),vec2(.13,.09),.2));
             stacks=max(stacks,snowShadow(bed,vec2(-4.02,7.62),vec2(.14,.1),.2));
             // Light comes toward the truss from behind. Keep light between
             // the supports. The three booths sit just behind the bottom rail.
             float boothX=clamp(round((x-8.)/3.333),-1.,1.)*3.333+8.;
             float booth=snowShadow(bed,vec2(boothX,-.94),vec2(.56,.51),.31);
             float truss=snowShadow(bed,vec2(8.12,-.53),vec2(4.54,.21),.34);
             float occlusion=1.-(1.-high)*max(max(.43*board,.74*stacks),max(.34*booth,.25*truss));
             diffuse*=occlusion;
             scatter*=occlusion;
             // Diffuse return at the lamps, strongest between shadowed feet.
             vec2 dz=z-vec2(4.35,6.6);
             float signs=dot(exp(-2.*dz*dz),vec2(1.))+.84*exp(-1.4*(z-1.8)*(z-1.8));
             scatter+=vec3(.107,.064,.043)*signs*exp(-4.*(x+.5)*(x+.5))*occlusion;
             float foot=x+(z>3.4?.64:.43);
             glow+=vec3(.44,.205,.087)*signs*exp(-5.*foot*foot)*occlusion
                  *(1.-smoothstep(3.43,3.63,local.y));
             float lip=snowShadow(bed,vec2(8.12,-.16),vec2(4.58,.15),.41);
             scatter+=lip*vec3(.14,.065,.044)*(.7+.3*cos(x*8.));
             // Cool wrap on the outer face of the return.
             diffuse*=1.-.23*west*cornice;
             scatter+=vec3(.024,.033,.08)*snowShadow(bed,vec2(-1.98,1.7),vec2(.74,1.2),.56);
             // Wind-packed ridges break up the warm points along the eaves.
             vec2 p=local.xz;
             float field=snowNoise(p*2.7);
             float detail=snowNoise(9.*p+field);
             float relief=.63*field+.26*detail+.11*snowNoise(22.*p);
             float folds=smoothstep(.27,.75,relief);
             float rim=max(rail,max(cornice,high));
             float light=.48+.52*cos(6.65*(x+z)+field);
             scatter+=rim*vec3(.145,.055,.055)*light*folds;
             float shade=1.+(.16+.27*rim)*(folds-.5);
             diffuse*=shade;
             scatter*=shade;
             // Keep the undersides of tall crests tucked in shadow.
             float crown=smoothstep(3.43,3.61,local.y);
             scatter+=crown*rail*vec3(.122,.062,.054);
             if(local.y>4.42){
              float rounded=smoothstep(.32,.68,relief);
              scatter+=vec3(.21,.125,.186)*(.43+.57*rounded);
             }
             // Skylight falls off under the overhang. Restore the warm
             // underside between the separately lit scallops of the garland.
             float back=smoothstep(-.5,.18,x)*(1.-smoothstep(12.92,13.3,x))
                       *(1.-smoothstep(.23,.66,abs(z)));
             float side=smoothstep(-.35,.2,z)*(1.-smoothstep(4.1,4.48,z))
                       *(1.-smoothstep(.16,.56,abs(x)));
             float run=max(back,side)*(1.-smoothstep(3.67,3.82,local.y));
             float height=local.y+.036*(folds-.5);
             float under=1.-smoothstep(3.315+.084*back,3.448+.072*back,height);
             float contact=run*under;
             float gleam=run*(1.-under)*(.56+.44*folds);
             scatter+=gleam*vec3(.39,.226,.244);
             diffuse+=gain*scatter;
             diffuse*=mix(vec3(1.),vec3(.23,.145,.043),contact);
             specular*=1.-.91*contact;
            }
           #elif defined(FINISH_masonry)
            diffuse*=vec3(.72,.60,.60);
           #elif defined(FINISH_asphalt)
            specular*=.7;
           #elif defined(FINISH_walksnow)
            if(max(color.r,max(color.g,color.b))<.0005)discard;
            specular*=.63;
           #elif defined(FINISH_billboard)
            // Both cutout decals lack the diffuse pass of their backing.
            diffuse=max(diffuse,color*.64);
           #endif

          #else
           // Legacy route A only. Keep these coordinates in
           // model space so the lighting holds when the camera leaves the route.
           vec3 n=normalize(cross(dFdx(local),dFdy(local)));
           float top=max(n.y,0.);
           float x=local.x, y=local.y, z=local.z;
           float room=smoothstep(-.4,.15,x)*(1.-smoothstep(14.4,15.,x))
                     *smoothstep(-.7,.0,z)*(1.-smoothstep(8.7,9.2,z));
           float roof=smoothstep(2.7,3.2,y);
           float key=.52+.48*max(dot(n,normalize(vec3(.32,.85,.39))),0.);
           float edge=exp(-1.6*abs(z-8.92))*smoothstep(-.2,.3,x)*(1.-smoothstep(14.,15.,x));
           float win=exp(-.9*abs(z-.25));
           vec3 sky=vec3(.094,.128,.33)*(.45+.55*top);
           vec3 warm=vec3(1.,.53,.215);
           vec3 outside=sky+warm*(.78*edge+.45*exp(-abs(z-10.))+.21*exp(-abs(z-12.)));
           vec3 interior=warm*(.77+win*.32);
           vec3 fillLight=mix(mix(outside,interior,room),sky,roof)*key;
           float pale=smoothstep(.35,.68,min(color.r,color.b))*roof;
           float rim=exp(-2.*abs(x))*smoothstep(-.25,.25,z)+exp(-2.*abs(z))
                     +exp(-2.*abs(z-9.5))+exp(-2.*abs(x-14.4));
           float drift=.63+.28*sin(4.6*x+sin(7.*z))+.12*sin(4.8*z+x);
           float canopy=exp(-2.*abs(y-3.1))*exp(-abs(z-9.68));
           fillLight+=vec3(.9,.35,.29)*(rim*.65+canopy*.75)*pale*drift;
           fillLight+=pale*vec3(.086,.048,.125)*(drift-.42);
           fillLight+=warm*(.36*falloff(vec3(.2,2.,5.),vec3(.5,.4,.32))
                            +.43*falloff(vec3(9.,.6,8.5),vec3(.26,.65,.5)));
           diffuse=color*(4.*decodeMap(illumination,lightUV)*gain+fillLight*fill);
           // Keep the street blue outside the pools cast by the windows.
           float entrance=exp(-.10*(x-9.)*(x-9.));
           float sidewalk=exp(-1.75*abs(z-9.38));
           float shutter=falloff(vec3(14.55,1.35,.1),vec3(.72,.64,2.));
           float east=smoothstep(13.45,14.,x)*(1.-smoothstep(2.4,3.,y));
           diffuse+=vec3(.07,.135,.39)*shutter*east;
           diffuse+=vec3(.012,.024,.062)*east*falloff(vec3(14.85,.22,4.),vec3(.82,2.,.28));
           if(y<2.1){
             diffuse+=warm*.26*entrance*sidewalk*exp(-abs(y-.38));
           }
           // The packed powder used a camera-dependent dye in Cycles.
           // Vary its grain, sky and bounced light in physical roof space.
           float bank=smoothstep(.22,.62,min(color.r,color.b))*smoothstep(.45,.88,top);
           float shelter=float(x>-.17&&x<2.9&&z>9.08&&z<10.21&&y>1.36&&y<1.6);
           float powder=bank*max(max(roof,shelter),max(step(15.,x),step(16.,z)));
           if(powder>.0){
             float grain=.53+.22*sin(4.6*x+sin(7.*z))+.12*cos(5.4*z+2.*x)
                        +.084*sin(17.*z+5.*sin(4.*x))+.05*sin(43.*x+7.*sin(8.*z));
             float edgeLight=exp(-2.2*abs(x)) + exp(-2.6*abs(z))
                            +exp(-2.6*abs(x-15.35))+exp(-2.4*abs(z-16.95));
             float ridge=exp(-4.*abs(z-8.8))*step(x,0.);
             vec3 blue=vec3(.082,.116,.321)*(.52+.92*grain);
             vec3 bounce=vec3(1.,.395,.35)*(edgeLight+ridge+canopy*.75+.11*shelter)*(.20+.84*grain);
             float signShadow=smoothstep(2.3,4.2,x)*(1.-smoothstep(10.3,12.4,x))
                              *smoothstep(-4.7,-2.6,z)*(1.-smoothstep(-1.,-.7,z));
             diffuse=mix(diffuse,(blue+bounce)*(1.-.79*signShadow),min(1.,powder));
           }
           if(x<-.06&&x>-5.1&&y>3.18){
             float lamp=falloff(vec3(-3.65,3.3,6.35),vec3(3.,7.,4.));
             float card=exp(-7.*abs(x+.89))*smoothstep(3.3,3.74,y)*smoothstep(3.3,3.58,z);
             glow+=vec3(1.,.51,.22)*(lamp*lamp*1.1+.079*card);
           }
           if(y>3.32&&z<-.5&&z>-5.3&&x>3.2&&x<12.8){
             float shade=exp(-2.*abs(z+.91))*smoothstep(3.2,4.2,x)*(1.-smoothstep(11.9,12.8,x));
             diffuse*=1.-.53*shade;
             if(y>3.66&&z>-.58)glow*=1.8;
           }
           // The brick wall receives warm reflected light from the line of bulbs.
           diffuse+=vec3(.086,.021,.002)*falloff(vec3(.05,2.38,4.),vec3(3.,.9,.26));
           if(z>16.5&&y>1.17&&y<1.85){
             float sx=min(abs(x-5.04),min(abs(x-10.44),abs(x+.01)));
             float p=max(sx/.31,abs(z-19.55)/.22);
             glow+=vec3(1.,.51,.23)*(.065*exp(-p*.5)+1.2*(1.-smoothstep(.85,1.1,p)));
           }
           #ifdef FINISH_lamp
            glow+=vec3(3.2,1.34,.38);
           #elif defined(FINISH_stock)
            glow+=vec3(.44,.26,.12);
           #elif defined(FINISH_poster)
            glow+=mix(vec3(.065,.24,.31),vec3(.57,.31,.16),smoothstep(.41,1.21,y));
           #elif defined(FINISH_fairy)
            glow+=vec3(3.2,1.29,.29);
           #elif defined(FINISH_garland)
            // The authored garland is a single mesh. Keep its missing fairy
            // light finish tied to the branches, including from the reverse side.
            vec2 cord=vec2(8.5*(x+.56*z),19.*y);
            vec2 cell=floor(cord);
            float f=fract(sin(dot(cell,vec2(15.27,46.6)))*741.71);
            float spot=length(fract(cord)-.5);
            float aa=clamp(length(fwidth(cord))*.45,.025,.25);
            glow+=step(.54,f)*(1.-smoothstep(.12-aa,.12+aa,spot))*mix(vec3(4.,.04,.01),vec3(5.,2.85,.89),smoothstep(.62,.85,f));
           #elif defined(FINISH_leather)
            diffuse*=vec3(.62,.27,.25);
           #endif
           if(y<.08 && z>8.85 && z<14.4){
            float road=smoothstep(10.3,10.6,z);
            vec3 wet=mix(vec3(.052,.035,.021),vec3(.022,.019,.016),road);
            diffuse+=top*wet*(.52+.8*edge);
            float streak=.48+.32*cos(3.5*x+sin(z*1.6))+.20*sin(84.*z+5.*sin(4.*x));
            specular+=top*vec3(.096,.042,.013)*streak*edge;
            float pool=exp(-.21*(x-9.5)*(x-9.5));
            specular+=top*pool*(.53+.8*streak)*vec3(.34,.134,.031)*exp(-.56*abs(z-10.));
           }
           if(y>.2 && y<2.8 && x>0. && x<14.4 && z>-.1 && z<.35){
            diffuse+=warm*.029*max(n.z,0.);
           }
          #endif
          #ifdef HOLIDAY_TRIM
           #ifdef FINISH_festive
            if(local.y>2.5 && abs(local.x)<.29 && local.z<4.6)glow*=.68;
           #endif
           #ifdef FINISH_billboard
            if(local.x<-.84){
             float paper=smoothstep(.03,.78,color.r);
             diffuse=mix(diffuse,vec3(.97,.63,.363)*paper+.055,.52);
            }
           #endif
          #endif
          #ifdef HOLIDAY_TRIM
           // Nineteen blown-glass ornaments above the snack counter.
           // Reconstruct each ellipsoid normal in object space so the fine
           // bright reflections survive the original low-density atlas.
           if(abs(local.z-3.85)<.153&&local.x>5.13&&local.x<12.76&&local.y>1.3&&local.y<1.90){
             float id=round((local.x-5.29)/.40555556);
             float radius=mix(.146,.127,mod(id,2.));
             const float centers[19]=float[19](1.676,1.59192,1.51833,1.5569,1.62243,1.63884,1.53652,1.53782,1.57505,1.69224,1.57082,1.53688,1.53931,1.64404,1.61726,1.55419,1.51936,1.5962,1.67048);
             float drop=centers[int(clamp(id,0.,18.))];
             vec3 n=(local-vec3(5.29+id*.40555556,drop,3.85))/vec3(radius,radius*1.04,radius);
             if(abs(length(n)-1.)<.08){
               n=normalize(n);
               vec3 metal=mix(vec3(.51,.018,.006),vec3(.96,.43,.115),mod(id,2.));
               float key=max(0.,dot(n,normalize(vec3(.38,.72,.69))));
               vec3 ray=reflect(normalize(local-cameraPosition),n);
               float spot=pow(max(0.,dot(ray,normalize(vec3(.59,.62,.48)))),44.);
               float strip=exp(-82.*pow(abs(ray.y-.28),2.));
               diffuse=metal*(.18+.86*key);
               specular=vec3(1.,.84,.58)*(spot*2.95+.19*strip)+.17*specular;
             }
           }
          #endif
          #if defined(LINKED_LOBBY) || defined(THEATER)
           if(closeAmount>0.){
            vec3 micro=surfaceGrain(local)*closeAmount;
            #ifdef LINKED_LOBBY
             #ifdef FINISH_cyan
              // Keep the glass jacket luminous between core segments. The
              // baked core is narrower than one emission texel in places.
              if(local.y>3.5&&local.z<-.4){
               vec3 n=normalize(cross(dFdx(local),dFdy(local)));
               float facing=abs(dot(n,normalize(vec3(viewMatrix[0][2],viewMatrix[1][2],viewMatrix[2][2]))));
               glow+=emitGain*closeAmount*vec3(1.7,3.8,4.2)*smoothstep(.2,.91,facing);
              }
             #elif defined(FINISH_leather)
              diffuse*=1.+.42*micro.g;
              specular*=1.+.35*micro.r;
             #elif defined(FINISH_needle) || defined(FINISH_sprigs)
              diffuse*=1.+.68*micro.r+.37*micro.g;
             #elif defined(FINISH_buddy_plush)
              // Fine velour pile, without the round toys' regular dot pattern.
              diffuse*=1.+.25*micro.r+.11*micro.g;
             #elif defined(FINISH_buddy_metal) || defined(FINISH_buddy_case)
              diffuse*=1.+.18*micro.r;
              specular*=1.+.31*micro.r;
             #elif !defined(PRINTED)
              if(local.y>=.53&&local.y<=.61&&local.x>5.59&&local.x<11.61&&local.z>=4.&&local.z<4.61){
               diffuse*=1.+.86*micro.g;
               specular*=1.+.63*micro.g;
              }else if(local.z>3.09&&local.z<3.49&&local.x>5.5&&local.x<11.7&&local.y>.45&&local.y<1.21){
               diffuse*=1.+.42*micro.r;
               specular*=1.+.58*micro.r;
              }else if(local.z<.3&&local.x>5.4&&local.x<12.7&&local.y<1.63){
               specular*=1.+.42*micro.r;
              }
             #endif
            #else
             #if defined(FINISH_velvet) || defined(FINISH_cloth)
              diffuse*=1.+.77*micro.b;
              specular*=1.+.44*micro.b;
             #elif !defined(FINISH_screen)
              if(local.z<.24&&local.y>1.1)diffuse*=1.+.43*micro.r;
             #endif
            #endif
           }
          #endif
          ${house?'return houseLight(diffuse,specular,glow,normal,dim);':
            lights?'return illuminate(localLight(site,color,diffuse)+specular,glow);':'return diffuse+specular+glow;'}
         }
         void main(){
          #ifdef PASS_FIR
           if(treeFade<1.&&fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.00584))))>treeFade)discard;
          #endif
          // At full Blizzard the storm replaces these surfaces completely (mix by blizzard in carved / matteCap): don't shade
          // what it covers (perf, 22 Dec 2026).
          bool buried=false;
          #if defined(LINKED_LOBBY) && !defined(PRINTED)
           #if defined(FINISH_ridge) || defined(FINISH_snow) || defined(FINISH_softcap)
            buried=blizzard>=1.;
           #elif defined(FINISH_sculpt)
            buried=blizzard>=1.&&site.z>5.9;
           #endif
           #ifdef CLEAR_SILLS
            if(buried&&local.y<.27&&abs(local.z-9.)<.145&&local.x>2.91&&local.x<13.09)discard;
           #endif
          #endif
          #if defined(LINKED_LOBBY) && (defined(FINISH_ridge) || defined(FINISH_snow) || defined(FINISH_softcap) || defined(FINISH_sculpt))
           bool shed=quake>0.&&quakeShed(site);
           #ifndef FINISH_snow
            if(shed)discard;
           #endif
          #endif
          vec3 rgb=vec3(0.);
          if(!buried)rgb=shade(0.,base,light,gloss,emit);
          #ifdef THEATER
           // Interpolate complete linear radiance, including the practicals.
           rgb=mix(rgb,shade(1.,dimBase,dimLight,dimGloss,dimEmit),down);
          #endif
          #if defined(LINKED_LOBBY) && (defined(FINISH_ridge) || defined(FINISH_snow))
           if(blizzard>0.){
            float lip=1.-smoothstep(.06,.43,min(abs(local.z),abs(local.x)));
            float roll=local.y>3.1&&local.y<3.69?lip:0.;
            if(local.x<0.&&local.z>8.15&&local.z<9.)roll=max(roll,smoothstep(8.15,8.69,local.z));
            if(local.z>9.2&&local.z<10.35&&local.y>1.3)roll=.86;
            rgb=carved(rgb,local,roll);
           }
          #elif defined(LINKED_LOBBY) && defined(FINISH_softcap)
           if(blizzard>0.){
            if(local.y>4.32)rgb=matteCap(rgb,local);
            else rgb=carved(rgb,local,.6);
           }
          #elif defined(LINKED_LOBBY) && defined(FINISH_sculpt)
           if(blizzard>0.&&site.z>5.9)rgb=carved(rgb,site,.095);
          #endif
          ${house?`if(quake>0.){
            quakeDusty=${/pine|ornaments|bulbs/.test(spec.finish||'')?'.5':'1.'};rgb=hallLight(rgb,quakeDye,local);houseMask*=quakePower.y;
            #ifdef FINISH_sconce
             rgb+=quakeRed*vec3(2.1,.030,.022);houseMask=max(houseMask,quakeRed*.55);
            #endif
          }`:''}
          #if defined(LINKED_LOBBY) && defined(FINISH_snow)
           // under the snow: wet roofing felt, a rim of slush round every bare patch
           if(shed){rgb*=vec3(.085,.082,.092);quakeDye=vec3(.050,.049,.055)*(.7+.6*qsN(site.xz*31.));}
          #endif
          ${lights?(/snow|ridge|softcap|sculpt|needle/.test(spec.finish||'')?'':'quakeDusty=1.;')+'if(quake>0.){rgb=quakeLight(rgb,quakeDye,site,parallelView);bloomMask*=quakePower.y;}':''}
          gl_FragColor=vec4(rgb,alpha);
          // Pack an emission mask in the unused HDR range of opaque samples.
          // Blended materials retain their coverage. The display pass consumes
          // this tag before the auditorium aperture or any page cards draw.
          ${lights&&!flags.transparent?'gl_FragColor.a+=bloomMask;':''}
          ${house&&!flags.transparent?'gl_FragColor.a+=houseMask;':''}
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
         }`
      });
    }
    if(data.encoding==='linear sqrt')renderer.toneMapping=T.AgXToneMapping;
    model.traverse(o=>{
      if(!o.isMesh)return;
      const source=o.material,name=source.name,attrs=o.geometry.attributes;
      const spec={...data.materials?.[name],...source.userData};
      // The trimmed front fans were exported as ordinary dark solids.
      // Give them the needle finish and the tree's flight fade.
      const boughs=o.parent?.name==='Dressing6993';
      if(boughs)spec.finish='needle';
      // Each billboard carries a single cutout. Repeating it smears the
      // opaque edge of the artwork onto the opposite transparent margin.
      if(spec.finish==='billboard')spec.wrap='CLAMP';
      let fades=spec.fade===true;
      for(let node=o;node&&node!==model;node=node.parent){
        if(node.userData.fade||preview&&p1Fade.has(refs.get(node)?.nodes))fades=true;
      }
      if(preview)o.userData.walkable=p1Ground.has(refs.get(source)?.materials);
      const pane=preview&&p1Glass.has(refs.get(source)?.materials);
      const opacity=spec.opacity??(pane?.18:source.opacity);
      const flags={name,side:T.DoubleSide,transparent:fades||!!spec.transparent||source.transparent||opacity<1,
        opacity,depthWrite:opacity>=1&&!source.transparent&&!spec.transparent};
      function fallback(reason){
        console.warn('Room material fallback',o.name,name,reason);
        const color=source.color.clone();
        if(Math.max(color.r,color.g,color.b)<.02)color.setHex(0x9d94a0);
        const mat=new T.MeshBasicMaterial({...flags,color,map:attrs.uv?source.map:null});
        if(fades)fade.push([mat,opacity]);
        bindings.push([o,mat]);
      }
      // Validate before consulting the material cache. The same source
      // material can be shared by meshes with different UV attributes.
      if(!attrs.uv1||!attrs.uv||!(spec.lightMap||source.lightMap)){
        if(preview)missing++;
        else{
          fallback(!attrs.uv1?'missing UV2':!attrs.uv?'missing UV1':'missing lightmap');return;
        }
      }
      const fixture=lights?circuit(o):0;
      const tree=!!lights&&(o.parent?.name==='Tree'||boughs);
      const id=[source.uuid,fixture,tree,fades,!!attrs.normal,!!attrs.uv2].join(':');
      if(!variants.has(id)){
        variants.set(id,build(source,spec,o,flags,fixture,tree).then(mat=>{
          if(fades)fade.push([mat,opacity]);
          return mat;
        }));
      }
      tasks.push(variants.get(id).then(mat=>bindings.push([o,mat])));
    });
    if(missing)console.warn('P1 preview: '+missing+' meshes without baked UVs or lightmaps, using emissive preview materials');
    // Keep the source materials intact until the whole model is ready.
    await Promise.all(tasks);
    for(const [mesh,material] of bindings)mesh.material=material;
    return fade;
  }
  // What all materials share, as plain values: the picture is the same while these are (three-post.js draw.still).
  const look=()=>[...Object.values(uniforms).map(u=>u.value),closeAmount.value,closeMap.value?.id];
  return {ktx,bind,uniforms,look,zoomDetail,get textureBytes(){return bytes;}};
}
