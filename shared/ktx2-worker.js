// Unpacks the native BC7 textures off the main thread (perf 22 Dec 2026): downloads one KTX2 file and answers with the
// same file without its zstd packing. KTX2Loader reads that as it is, so the texture is built by the same code as before
// from the same bytes. three-materials.js falls back to unpacking on the page when anything here fails.
import {ZSTDDecoder} from '../vendor/three/addons/libs/zstddec.module.js';
const zstd=new ZSTDDecoder(),ready=zstd.init();
self.onmessage=async({data:{id,url}})=>{
  try{
    const res=await fetch(url,{signal:AbortSignal.timeout(15000)});
    if(!res.ok)throw Error('HTTP '+res.status);
    const packed=await res.arrayBuffer(),v=new DataView(packed);
    // KTX2 header: level count at 40, packing at 44 (0 none, 2 zstd), then 24 bytes per level from byte 80
    const count=v.getUint32(40,true),scheme=v.getUint32(44,true);
    let out=packed;
    if(scheme===2&&count>0){
      await ready;
      const levels=[];
      let head=80+24*count,size;
      for(let i=0;i<count;i++){
        const at=80+24*i;
        levels.push({at,from:Number(v.getBigUint64(at,true)),length:Number(v.getBigUint64(at+8,true)),raw:Number(v.getBigUint64(at+16,true))});
      }
      head=Math.min(...levels.map(l=>l.from));
      size=Math.ceil(head/16)*16;
      for(const l of levels){l.to=size;size=Math.ceil((size+l.raw)/16)*16;}
      out=new ArrayBuffer(size);
      const bytes=new Uint8Array(out),w=new DataView(out);
      bytes.set(new Uint8Array(packed,0,head));
      w.setUint32(44,0,true);
      for(const l of levels){
        const data=zstd.decode(new Uint8Array(packed,l.from,l.length),l.raw);
        if(data.byteLength!==l.raw)throw Error('short level');
        bytes.set(data,l.to);
        w.setBigUint64(l.at,BigInt(l.to),true);
        w.setBigUint64(l.at+8,BigInt(l.raw),true);
      }
    }
    self.postMessage({id,buffer:out},[out]);
  }catch(error){self.postMessage({id,error:String(error?.message||error)});}
};
