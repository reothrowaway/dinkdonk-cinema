// Run from the checkout root. Output is separate from the three-v1 pack.
const fs=require('node:fs'),path=require('node:path'),z=require('node:zlib');
const sha=b=>require('node:crypto').createHash('sha256').update(b).digest('hex');
const libs=path.resolve('vendor/three/addons/libs');
const k=require(libs+'/ktx-parse.module.js');
const out='roxy3d/native105';
async function stage(){
  const basis=await require(libs+'/basis/basis_transcoder.js')({
    wasmBinary:fs.readFileSync(libs+'/basis/basis_transcoder.wasm')
  });
  basis.initializeBasis();
  const maps=JSON.parse(fs.readFileSync('roxy3d/three-ktx2.json')).maps;
  fs.mkdirSync(out);
  const manifest=[],index={version:1,maps:{}};
  let src=0,disk=0,raw=0;
  function save(file,b){
    fs.writeFileSync(out+'/'+file,b,{flag:'wx'});
    const hash=sha(fs.readFileSync(out+'/'+file));
    if(hash!==sha(b))throw Error(file);
    manifest.push(hash+'  '+file+'\n');
    disk+=b.length;
  }
  for(const entry of Object.values(maps)){
    const bytes=fs.readFileSync('roxy3d/three/'+entry.file);
    if(sha(bytes)!==entry.sha256)throw Error(entry.file);
    src+=bytes.length;
    const f=new basis.KTX2File(new Uint8Array(bytes));
    const {width,height,levels,tf}=entry;
    if(!f.isValid()||f.getWidth()!==width||f.getHeight()!==height||f.getLevels()!==levels||!f.startTranscoding())throw Error(entry.file);
    const c=k.createDefaultContainer(),srgb=tf==='srgb';
    Object.assign(c,{pixelWidth:width,pixelHeight:height,levelCount:levels,
      vkFormat:srgb?k.VK_FORMAT_BC7_SRGB_BLOCK:k.VK_FORMAT_BC7_UNORM_BLOCK,
      supercompressionScheme:k.KHR_SUPERCOMPRESSION_ZSTD});
    // KHR_DF_MODEL_BC7, one 128-bit block per 4 x 4 texels.
    Object.assign(c.dataFormatDescriptor[0],{colorModel:134,transferFunction:srgb?2:1,
      texelBlockDimension:[3,3,0,0],bytesPlane:[16,0,0,0,0,0,0,0],
      samples:[{bitOffset:0,bitLength:127,channelType:0,samplePosition:[0,0,0,0],sampleLower:0,sampleUpper:0xffffffff}]});
    const hashes=[];
    for(let i=0;i<levels;i++){
      // Same target and flags as the vendored KTX2Loader Basis worker.
      const dst=new Uint8Array(f.getImageTranscodedSizeInBytes(i,0,0,7));
      if(!f.transcodeImage(dst,i,0,0,7,0,-1,-1))throw Error(entry.file);
      hashes.push(sha(dst));
      raw+=dst.length;
      c.levels.push({levelData:z.zstdCompressSync(dst),uncompressedByteLength:dst.length});
    }
    f.close();f.delete();
    const b=k.write(c),check=k.read(b);
    if(check.levels.length!==levels||check.levels.some((v,i)=>sha(z.zstdDecompressSync(v.levelData))!==hashes[i]))throw Error(entry.file);
    const name=sha(b)+'.ktx2';
    if(!fs.existsSync(out+'/'+name))save(name,b);
    index.maps[entry.sha256]=name;
    if(Object.keys(index.maps).length%25===0)console.log(manifest.length,disk);
  }
  save('index.json',Buffer.from(JSON.stringify(index)+'\n'));
  fs.writeFileSync(out+'/SHA256SUMS',manifest.sort().join(''),{flag:'wx'});
  console.log({src,disk,raw,files:manifest.length});
}
stage().catch(e=>{console.error(e);process.exitCode=1;});
