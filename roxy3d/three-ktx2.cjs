// Run from the repo root with KTX-Software on PATH. --plan never calls ktx.
// node roxy3d/three-ktx2.cjs [--plan]
'use strict';
const fs=require('node:fs'),path=require('node:path');
const {createHash}=require('node:crypto'),{execFileSync}=require('node:child_process');
const root=path.join(__dirname,'three'),index=path.join(__dirname,'three-ktx2.json');
const plan=process.argv[2]==='--plan';
if(process.argv.length>(plan?3:2))throw Error('Usage: node roxy3d/three-ktx2.cjs [--plan]');
const sha=b=>createHash('sha256').update(b).digest('hex');
const sources=['p63/lobby','aud/aud','route/A','route/B'];
const maps=new Map();
for(const name of sources){
  const glb=fs.readFileSync(path.join(root,name+'.glb'));
  const doc=JSON.parse(glb.toString('utf8',20,20+glb.readUInt32LE(12)));
  const scene=doc.scenes[doc.scene??0].extras||{};
  for(const mat of doc.materials){
    const material={...scene.materials?.[mat.name],...mat.extras};
    for(const spec of [material,material.down]){
      if(!spec)continue;
      const encoding=spec.encoding??material.encoding??scene.encoding;
      if(encoding!=='linear sqrt')throw Error('Review encoding for '+name+' '+mat.name);
      for(const field of ['baseColor','lightMap','glossy','emissive','sourcePrint']){
        if(!spec[field])continue;
        const key=path.posix.join(path.posix.dirname(name),spec[field]);
        if(!/^[a-zA-Z0-9_/-]+\.png$/.test(key)||key.startsWith('/'))throw Error('Unexpected map '+key);
        // The shader squares packed values. An sRGB decode here would apply a second curve.
        const print=field==='sourcePrint';
        const space=spec.lightMapColorSpace??spec.colorSpace??scene.lightMapColorSpace??scene.colorSpace;
        const tf=print||field==='lightMap'&&String(space).toLowerCase()==='srgb'?'srgb':'linear';
        if(maps.has(key)){
          const old=maps.get(key);
          if(old.tf!==tf||old.print!==print)throw Error('Incompatible map uses '+key);
          continue;
        }
        const png=fs.readFileSync(path.join(root,key));
        if(png.toString('ascii',1,4)!=='PNG')throw Error('Expected PNG '+key);
        const w=png.readUInt32BE(16),h=png.readUInt32BE(20);
        // WebGL block-compressed base levels need 4x4 alignment. Round prints
        // up, never crop. Keep the eight approved half-size auditorium glosses.
        const half=field==='glossy'&&/^route\/maps\/aud-\d+-(up|down)-[a-f0-9]+-gloss\.png$/.test(key);
        const width=half?1024:Math.ceil(w/4)*4,height=half?1024:Math.ceil(h/4)*4;
        const levels=print?1+Math.floor(Math.log2(Math.max(width,height))):1;
        const file=key.replace(/\.png$/,'.ktx2');
        const args=['create','--format','R8G8B8A8_'+(tf==='srgb'?'SRGB':'UNORM'),'--assign-tf',tf,
          '--encode','uastc-ldr-4x4','--uastc-quality','3'];
        if(width!==w||height!==h)args.push('--width',String(width),'--height',String(height));
        if(print)args.push('--generate-mipmap');
        maps.set(key,{file,tf,print,width,height,levels,sourceSha256:sha(png),args});
      }
    }
  }
}
function check(data,entry){
  const dfd=data.readUInt32LE(48);
  if(data.subarray(0,12).toString('hex')!=='ab4b5458203230bb0d0a1a0a'||
     data.readUInt32LE(20)!==entry.width||data.readUInt32LE(24)!==entry.height||
     data.readUInt32LE(40)!==entry.levels||data[dfd+12]!==166||
     data[dfd+14]!== (entry.tf==='srgb'?2:1))throw Error('Unexpected KTX2 header '+entry.file);
}
const manifest={version:1,maps:{}};
const checkpoint=index+'.pending';
const previous=JSON.parse(fs.readFileSync(fs.existsSync(checkpoint)?checkpoint:index,'utf8'));
const jobs=[...maps].sort(([a],[b])=>a.localeCompare(b,'en'));
if(plan){
  for(const [key,e] of jobs)console.log(['ktx',...e.args,key,e.file].join(' '));
  console.log('Plan only. '+jobs.length+' maps, '+jobs.filter(([,e])=>e.print).length+' print mip chains.');
  process.exit(0);
}
for(const [key,{args,print,...entry}] of jobs){
  const out=path.join(root,entry.file),tmp=out+'.'+process.pid+'.tmp.ktx2';
  if(fs.existsSync(out)){
    const old=previous.maps[key];
    if(!old||old.sourceSha256!==entry.sourceSha256||old.sha256!==sha(fs.readFileSync(out)))
      throw Error('Refusing to overwrite an existing or changed sidecar: '+entry.file);
  }else{
    execFileSync('ktx',[...args,path.join(root,key),tmp],{stdio:'inherit'});
    execFileSync('ktx',['validate',tmp],{stdio:'inherit'});
    check(fs.readFileSync(tmp),entry);
    // A long run can resume after interruption. Never advertise an
    // incomplete set to the loader, or adopt an unrelated existing file.
    previous.maps[key]={...entry,sha256:sha(fs.readFileSync(tmp))};
    const partial=checkpoint+'.'+process.pid;
    fs.writeFileSync(partial,JSON.stringify(previous)+'\n',{flag:'wx'});
    fs.renameSync(partial,checkpoint);
    fs.copyFileSync(tmp,out,fs.constants.COPYFILE_EXCL);
    fs.unlinkSync(tmp);
  }
  const bytes=fs.readFileSync(out);
  check(bytes,entry);
  manifest.maps[key]={...entry,sha256:sha(bytes)};
}
const tmp=index+'.'+process.pid+'.tmp';
fs.writeFileSync(tmp,JSON.stringify(manifest,null,2)+'\n',{flag:'wx'});
fs.renameSync(tmp,index);
if(fs.existsSync(checkpoint))fs.unlinkSync(checkpoint);
console.log('Indexed '+jobs.length+' KTX2 sidecars.');
