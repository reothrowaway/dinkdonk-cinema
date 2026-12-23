// Wide-only index masks over room-cut.bin (job 107, across meshes since 23 Dec 2026). Regenerate AFTER room-cut.mjs.
// A triangle goes when each of the four samples it could touch is certainly covered by a nearer one of the room's still, solid
// meshes. Two masks a mesh: the resting room, and Blizzard (its drifts rise, so there they stay whole and cover nothing).
// PW=<playwright-core file URL> node roxy3d/tools/room-wide.mjs <server> <relay host:port> [cdp] [out]
// Use the QA server with its own real relay. One muted Edge. No change to a vertex, UV, lightmap or draw order.
import fs from 'node:fs';
import {spawn,execFileSync} from 'node:child_process';
const {chromium}=await import(process.env.PW||'playwright-core');
const [,,port,relay,cdp='18787',out='shared/room-wide.bin']=process.argv;
if(!port||!relay||![port,cdp].every(p=>/^187[78]\d$/.test(p)))throw Error('Use QA ports');
if(/blender\.exe/i.test(execFileSync('nvidia-smi').toString())||
   new RegExp(':'+cdp+' +.*LISTEN').test(execFileSync('netstat',['-ano']).toString()))throw Error('GPU or port busy');
const sleep=t=>new Promise(r=>setTimeout(r,t));
const profile=fs.mkdtempSync((process.env.TEMP||'.')+'/room-wide-');
const edge=spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',[
  '--remote-debugging-port='+cdp,'--remote-debugging-address=127.0.0.1','--user-data-dir='+profile,
  '--window-size=2560,1440','--no-first-run','--no-default-browser-check','--disable-sync','--disable-extensions',
  '--headless=new','--mute-audio','--hide-scrollbars','--force-device-scale-factor=1','--ignore-gpu-blocklist','about:blank'
],{windowsHide:true,stdio:'ignore'});
let browser;
try{
  const host='http://127.0.0.1:'+cdp;
  for(let i=0;i<60;i++){try{await fetch(host+'/json/version');break;}catch{await sleep(300);}}
  browser=await chromium.connectOverCDP(host);
  const ctx=browser.contexts()[0],page=await ctx.newPage(),dev=await ctx.newCDPSession(page);
  await dev.send('Emulation.setDeviceMetricsOverride',{width:2560,height:1440,deviceScaleFactor:1,mobile:false});
  page.on('console',m=>{if(m.type()==='error'||/^\[(wide|extra)\]/.test(m.text()))console.log(m.text().slice(0,320));});
  page.on('pageerror',e=>console.error(e.message));
  await page.goto('http://127.0.0.1:'+port+'/cinema-3d.html?everyone=1&relay='+relay+
    '&room=0&bridge=0&ctl=0&director=0&morerain=2&lod=0',{waitUntil:'domcontentloaded',timeout:90000});
  await page.waitForFunction(()=>window.RoomLoading?.stats.readyAt&&!document.querySelector('#room-loading')&&
    ['lobby','aud'].every(n=>window.__threeRoom?.cuts[n]?.state==='ready'),null,{timeout:150000,polling:200});
  const result=await page.evaluate(async({E,FAST})=>{
    const T=await import('three'),{wideKey,widePattern,candidates,extras,placeOf,cornerIds}=await import(new URL('shared/three-cut.js',document.baseURI));
    const room=__threeRoom,R=room.renderer,gl=R.getContext();
    let points=[[3,1],[7,3],[1,5],[5,7]].map(([x,y])=>[x/8,y/8]);
    if(!await widePattern(R,points)){
      points=points.map(([x,y])=>[x,1-y]);
      if(!await widePattern(R,points))throw Error('Unexpected sample pattern');
    }
    const head={version:2,points,lobby:{},aud:{}},bytes=[];
    // Record the actual shader's output, including the resting folds in the linked drifts. Point k
    // writes to texel k. A new geometry references the original attribute and has no index.
    function project(o,cut,eye){
      const p=cut.attributes.position,W=2048,H=Math.ceil(p.count/W),m=o.material;
      const rt=new T.WebGLRenderTarget(W,H,{type:T.FloatType,depthBuffer:false,minFilter:T.NearestFilter,magFilter:T.NearestFilter});
      const g=new T.BufferGeometry();
      for(const [n,a] of Object.entries(cut.attributes))g.setAttribute(n,a);
      const mat=new T.ShaderMaterial({defines:{...m.defines},uniforms:{blizzard:{value:0}},toneMapped:false,
        vertexShader:'flat out vec4 locationWide;\n'+(m.isShaderMaterial?m.vertexShader.slice(0,m.vertexShader.lastIndexOf('}')):
          'void main(){gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);')+
          '\nlocationWide=gl_Position;gl_PointSize=1.;gl_Position=vec4((vec2(gl_VertexID%2048,gl_VertexID/2048)+.5)/vec2(2048.,'+H+'.)*2.-1.,0.,1.);}',
        fragmentShader:'flat in vec4 locationWide; void main(){gl_FragColor=locationWide;}'});
      const cloud=new T.Points(g,mat),scene=new T.Scene(),pixels=new Float32Array(W*H*4);
      cloud.matrixAutoUpdate=false;cloud.matrix.copy(o.matrixWorld);cloud.frustumCulled=false;scene.add(cloud);
      R.setRenderTarget(rt);R.render(scene,eye);R.readRenderTargetPixels(rt,0,0,W,H,pixels);
      R.setRenderTarget(null);rt.dispose();mat.dispose();for(const n of Object.keys(g.attributes))g.deleteAttribute(n);g.dispose();
      if(gl.getError()!==gl.NO_ERROR)throw Error('projection '+o.name);
      for(let k=0;k<p.count;k++)if(pixels[4*k+3]!==1||!Number.isFinite(pixels[k*4]+pixels[k*4+1]+pixels[k*4+2]))
        throw Error('missing point '+k+' in '+o.name);
      return pixels;
    }

    // The camera may rest a few thousandths of a pixel off and the card rounds corners, so nothing is taken at one exact point. A
    // cover counts where it hides a sample from its place and from four places e pixels around it (the far depth of
    // the five). The tested triangle reaches e pixels further on every side, with the near end of its depth there.
    const e=E,slack=.00005;
    function scan(m,ix,p,w,h,[u,v],depth,keep){
      const n=ix.length/3,write=!keep,d=write?0:e;
      for(let t=0;t<n;t++){
        if(!write&&keep[t])continue;
        const i=ix[3*t]*4,j=ix[3*t+1]*4,k=ix[3*t+2]*4;
        const ax=(1+p[i])*w/2-u,ay=(1+p[i+1])*h/2-v,bx=(1+p[j])*w/2-u,by=(1+p[j+1])*h/2-v,
          cx=(1+p[k])*w/2-u,cy=(1+p[k+1])*h/2-v,az=p[i+2],bz=p[j+2],cz=p[k+2];
        const low=Math.min(az,bz,cz),high=Math.max(az,bz,cz);
        const x0=Math.max(0,Math.ceil(Math.min(ax,bx,cx)-d)),x1=Math.min(w-1,Math.floor(Math.max(ax,bx,cx)+d));
        const y0=Math.max(0,Math.ceil(Math.min(ay,by,cy)-d)),y1=Math.min(h-1,Math.floor(Math.max(ay,by,cy)+d));
        if(x0>x1||y0>y1)continue;
        if(low<=-1||high>=1){if(!write)keep[t]=1;continue;}
        const area=(bx-ax)*(cy-ay)-(by-ay)*(cx-ax),sign=area<0?-1:1;
        const a=(ay-by)*sign,b=(bx-ax)*sign,c=(by-cy)*sign,f=(cx-bx)*sign,g=(cy-ay)*sign,l=(ax-cx)*sign;
        const ab=d*(Math.abs(a)+Math.abs(b)),bc=d*(Math.abs(c)+Math.abs(f)),ca=d*(Math.abs(g)+Math.abs(l));
        let gx=0,gy=0;const thin=Math.abs(area)<1e-6;
        if(!thin){gx=((bz-az)*(cy-ay)-(cz-az)*(by-ay))/area;gy=((cz-az)*(bx-ax)-(bz-az)*(cx-ax))/area;}
        const off=write?slack:(Math.abs(gx)+Math.abs(gy))*e+slack;
        each:for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++){
          if(a*(x-ax)+b*(y-ay)+ab<0||c*(x-bx)+f*(y-by)+bc<0||g*(x-cx)+l*(y-cy)+ca<0)continue;
          const at=y*w+x,z=thin?write?high:low:Math.min(high,Math.max(low,az+gx*(x-ax)+gy*(y-ay)));
          if(write){if(z+off<depth[at])depth[at]=z+off;}
          else if(z-off<=depth[at]){keep[t]=1;break each;}
        }
      }
    }
    const depth=new Float32Array(2560*1440),one=new Float32Array(2560*1440);
    for(const name of FAST?['lobby']:['lobby','aud']){
      if(room.flight.part!=='lobby')throw Error('start in lobby');
      room.controls.update({x:960,y:540,z:1},0);
      const hall=name==='aud',root=hall?room.audRoot:room.lobbyRoot,eye=hall?root.getObjectByName('RoomCamera'):room.camera;
      root.updateMatrixWorld(true);eye.updateWorldMatrix(true,false);
      const matrix=new T.Matrix4().multiplyMatrices(eye.projectionMatrix,eye.matrixWorldInverse).elements;
      for(const w of FAST?[2560]:[2560,1920])head[name][w]={w,h:w*9/16,scale:eye.projectionMatrix.elements[5],matrix,meshes:[]};
      const swaps=new Map(room.cuts[name].swaps.map(s=>[s.o,s])),still=candidates(root,name),list=[],twice=new Set(),seen=new Set();
      const holes=d=>!!(d.PRINTED||d.CLEAR_SILLS||d.PASS_FIR||d.FINISH_walksnow||d.FINISH_billboard||d.FINISH_bulbs||d.FINISH_pine);
      for(const o of still){
        // (a mesh room-cut keeps whole has no swap. It still covers, in full.)
        const s=swaps.get(o),d=o.material.defines,cut=s?s.cut:o.userData.fullGeometry||o.geometry;
        if(/\bdiscard\b/.test(o.material.fragmentShader)&&!d.LINKED_LOBBY&&!d.THEATER)throw Error('holes in '+o.name);
        list.push({o,cut,key:s?.key,covers:!holes(d)&&o.material.side===T.DoubleSide,
          snow:!!(d.LINKED_LOBBY&&(d.FINISH_ridge||d.FINISH_snow||d.FINISH_sculpt))});
      }
      const more=extras(root,new Set(swaps.keys()));
      for(const o of more){const k=placeOf(o,root);(seen.has(k)?twice:seen).add(k);}
      for(const o of more){
        const m=o.material,key=placeOf(o,root),d=m.defines||{};
        if(twice.has(key))continue;
        // Only a vertex shader whose place depends on nothing but the matrices. blizzard is read by the room's own code for its drifts only.
        const own=m.isShaderMaterial?[...m.vertexShader.matchAll(/uniform\s+\w+\s+([^;]+);/g)].flatMap(x=>x[1].split(',').map(y=>y.trim().replace(/\[.*/,''))):[];
        const room=!!d[hall?'THEATER':'LINKED_LOBBY'],drift=room&&(d.FINISH_ridge||d.FINISH_snow||d.FINISH_sculpt);
        // Data of its own per corner (an event number, a phase) can move it as well.
        const data=m.isShaderMaterial?[...m.vertexShader.matchAll(/attribute\s+\w+\s+(\w+)/g)].map(x=>x[1]).filter(n=>!/^(uv[123]?|color|shelter|loose)$/.test(n)):[];
        // (quake, quakeTime and loose move things in the cataclysm only, and then the masks are off: three-model.js, quake.active)
        const free=!data.length&&own.every(u=>/^quake(Time)?$/.test(u)||room&&['blizzard','snowLattice'].includes(u))&&!drift;
        if(!free||!m.isShaderMaterial&&m.onBeforeCompile!==T.Material.prototype.onBeforeCompile){console.log('[wide] whole:',key,own.join(' '),data.join(' '));continue;}
        console.log('[extra]',key,m.type,m.transparent?'see-through':'solid');
        list.push({o,cut:o.geometry,key,extra:true});
      }
      for(const s of list){s.ix=cornerIds(s.cut);s.p=project(s.o,s.cut,eye);if(s.key)s.hash=wideKey(s.o,s.cut);}
      for(const view of Object.values(head[name])){
        const {w,h}=view,test=list.filter(s=>s.key);
        for(const s of test)s.keep=[0,1].map(()=>new Uint8Array(s.ix.length/3));
        for(const storm of hall||FAST?[0]:[0,1])for(const at of points){
          depth.fill(-Infinity);
          for(const [dx,dy] of [[0,0],[-e,-e],[e,-e],[-e,e],[e,e]]){
            one.fill(Infinity);
            for(const s of list)if(s.covers&&!(storm&&s.snow))scan(s,s.ix,s.p,w,h,[at[0]+dx,at[1]+dy],one,null);
            for(let i=0;i<w*h;i++)if(one[i]>depth[i])depth[i]=one[i];
          }
          for(const s of test)if(!(storm&&s.snow))scan(s,s.ix,s.p,w,h,at,depth,s.keep[storm]);
        }
        const sum=[0,0,0];
        for(const s of test){
          const n=s.ix.length/3,count=s.keep.map(k=>k.reduce((a,b)=>a+b,0)),ats=[-1,-1];
          sum[0]+=n;sum[1]+=count[0];sum[2]+=s.snow?n:count[1];
          if(count[0]===n&&(hall||s.snow||count[1]===n))continue;
          for(const storm of hall||s.snow?[0]:[0,1]){
            ats[storm]=bytes.length*8;
            for(let t=0;t<n;t+=8){
              let b=0;
              for(let j=0;j<8;j++)b|=s.keep[storm][t+j]<<j;
              bytes.push(b);
            }
          }
          view.meshes.push({key:s.key,hash:s.hash,n,keep:count[0],at:ats[0],keep2:count[1],at2:ats[1],...(s.extra?{extra:1,rest:s.o.matrixWorld.elements}:{})});
          if(w===2560&&n-count[0]>15000)console.log('[wide]',s.key,n,count.join(' '));
        }
        const part=f=>test.filter(f).reduce((a,s)=>a+s.keep[0].reduce((x,y)=>x+y,0),0);
        console.log('[wide] solid still',part(s=>!s.o.material.transparent&&!s.extra),'solid extra',part(s=>!s.o.material.transparent&&s.extra),'see-through',part(s=>s.o.material.transparent));
        console.log('[wide]',name,w,'triangles',sum.join(' -> '),'meshes',view.meshes.length);
      }
      if(!head[name][2560].meshes.length)throw Error('no masks for '+name);
    }
    let text='';
    for(let i=0;i<bytes.length;i+=8192)text+=String.fromCharCode(...bytes.slice(i,i+8192));
    return {head,bits:btoa(text)};
  },{E:+(process.env.E||.008),FAST:!!process.env.FAST});
  const body=Buffer.concat([Buffer.from(JSON.stringify(result.head)+'\0'),Buffer.from(result.bits,'base64')]);
  const check=Buffer.alloc(4);
  check.writeUInt32LE(body.reduce((h,v)=>Math.imul(h^v,16777619),2166136261)>>>0);
  fs.writeFileSync(out,Buffer.concat([check,body]));
  console.log(out,4+body.length,'bytes',result.head.points);
}finally{
  const b=await browser?.newBrowserCDPSession().catch(()=>null);
  await b?.send('Browser.close').catch(()=>{});
  await sleep(1500);if(edge.exitCode===null)edge.kill();
  await sleep(500);fs.rmSync(profile,{recursive:true,force:true,maxRetries:8,retryDelay:400});
}
