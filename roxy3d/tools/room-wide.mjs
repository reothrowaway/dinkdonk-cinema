// Wide-only index masks over room-cut.bin (job 107). Regenerate AFTER room-cut.mjs.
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
  page.on('console',m=>{if(m.type()==='error'||m.text().startsWith('[wide]'))console.log(m.text().slice(0,320));});
  page.on('pageerror',e=>console.error(e.message));
  await page.goto('http://127.0.0.1:'+port+'/cinema-3d.html?everyone=1&relay='+relay+
    '&room=0&bridge=0&ctl=0&director=0&morerain=2&lod=0',{waitUntil:'domcontentloaded',timeout:90000});
  await page.waitForFunction(()=>window.RoomLoading?.stats.readyAt&&!document.querySelector('#room-loading')&&
    ['lobby','aud'].every(n=>window.__threeRoom?.cuts[n]?.state==='ready'),null,{timeout:150000,polling:200});
  const result=await page.evaluate(async()=>{
    const T=await import('three'),{wideKey,widePattern}=await import(new URL('shared/three-cut.js',document.baseURI));
    const room=__threeRoom,R=room.renderer,gl=R.getContext();
    let points=[[3,1],[7,3],[1,5],[5,7]].map(([x,y])=>[x/8,y/8]);
    if(!await widePattern(R,points)){
      points=points.map(([x,y])=>[x,1-y]);
      if(!await widePattern(R,points))throw Error('Unexpected sample pattern');
    }
    const head={version:1,points,lobby:{},aud:{}},bytes=[];
    // Record the actual shader's output, including the resting folds in the linked drifts. Point k
    // writes to texel k. A new geometry references the original attribute and has no index.
    function project(o,cut,eye){
      const p=cut.attributes.position,W=2048,H=Math.ceil(p.count/W),m=o.material;
      const rt=new T.WebGLRenderTarget(W,H,{type:T.FloatType,depthBuffer:false,minFilter:T.NearestFilter,magFilter:T.NearestFilter});
      const g=new T.BufferGeometry().setAttribute('position',p);
      const mat=new T.ShaderMaterial({defines:{...m.defines},uniforms:{blizzard:{value:0}},toneMapped:false,
        vertexShader:'flat out vec4 locationWide;\n'+m.vertexShader.slice(0,m.vertexShader.lastIndexOf('}'))+
          '\nlocationWide=gl_Position;gl_PointSize=1.;gl_Position=vec4((vec2(gl_VertexID%2048,gl_VertexID/2048)+.5)/vec2(2048.,'+H+'.)*2.-1.,0.,1.);}',
        fragmentShader:'flat in vec4 locationWide; void main(){gl_FragColor=locationWide;}'});
      const cloud=new T.Points(g,mat),scene=new T.Scene(),pixels=new Float32Array(W*H*4);
      cloud.matrixAutoUpdate=false;cloud.matrix.copy(o.matrixWorld);cloud.frustumCulled=false;scene.add(cloud);
      R.setRenderTarget(rt);R.render(scene,eye);R.readRenderTargetPixels(rt,0,0,W,H,pixels);
      R.setRenderTarget(null);rt.dispose();mat.dispose();g.deleteAttribute('position');g.dispose();
      if(gl.getError()!==gl.NO_ERROR)throw Error('projection '+o.name);
      for(let k=0;k<p.count;k++)if(pixels[4*k+3]!==1||!Number.isFinite(pixels[k*4]+pixels[k*4+1]+pixels[k*4+2]))
        throw Error('missing point '+k+' in '+o.name);
      return pixels;
    }

    // Conservative rasterization. Offset the three half-planes and the bounding box by a square
    // of radius e. Only a definitely covered sample may hide another face. A possibly covered one
    // keeps its whole face. A mesh can only hide itself, and only if its shader never discards.
    function mask(ix,p,w,h,opaque,depth){
      const n=ix.length/3,keep=new Uint8Array(n),e=.05;
      for(let s=0;s<4;s++){
        const [u,v]=points[s];
        if(opaque)depth.fill(Infinity);
        for(let write=opaque?1:0;write>=0;write--)for(let t=0;t<n;t++){
          if(!write&&keep[t])continue;
          const i=ix[3*t]*4,j=ix[3*t+1]*4,k=ix[3*t+2]*4;
          const ax=(1+p[i])*w/2-u,ay=(1+p[i+1])*h/2-v,bx=(1+p[j])*w/2-u,by=(1+p[j+1])*h/2-v,
            cx=(1+p[k])*w/2-u,cy=(1+p[k+1])*h/2-v;
          const low=Math.min(p[i+2],p[j+2],p[k+2]),high=Math.max(p[i+2],p[j+2],p[k+2]);
          if(low<=-1||high>=1){if(!write)keep[t]=1;continue;}
          const d=write?-e:e;
          const x0=Math.max(0,Math.ceil(Math.min(ax,bx,cx)-d)),x1=Math.min(w-1,Math.floor(Math.max(ax,bx,cx)+d));
          const y0=Math.max(0,Math.ceil(Math.min(ay,by,cy)-d)),y1=Math.min(h-1,Math.floor(Math.max(ay,by,cy)+d));
          if(x0>x1||y0>y1)continue;
          const sign=(bx-ax)*(cy-ay)<(by-ay)*(cx-ax)?-1:1;
          const a=(ay-by)*sign,b=(bx-ax)*sign,c=(by-cy)*sign,f=(cx-bx)*sign,g=(cy-ay)*sign,l=(ax-cx)*sign;
          const ab=d*(Math.abs(a)+Math.abs(b)),bc=d*(Math.abs(c)+Math.abs(f)),ca=d*(Math.abs(g)+Math.abs(l));
          scan:for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++){
            if(a*(x-ax)+b*(y-ay)+ab<0||c*(x-bx)+f*(y-by)+bc<0||g*(x-cx)+l*(y-cy)+ca<0)continue;
            const at=y*w+x;
            if(write){if(high<depth[at])depth[at]=high;}
            else if(!opaque||low<=depth[at]+.00005){keep[t]=1;break scan;}
          }
        }
      }
      return keep;
    }
    const depth=new Float32Array(2560*1440);
    for(const name of ['lobby','aud']){
      if(room.flight.part!=='lobby')throw Error('start in lobby');
      room.controls.update({x:960,y:540,z:1},0);
      const hall=name==='aud',root=hall?room.audRoot:room.lobbyRoot,eye=hall?root.getObjectByName('RoomCamera'):room.camera;
      root.updateMatrixWorld(true);eye.updateWorldMatrix(true,false);
      const matrix=new T.Matrix4().multiplyMatrices(eye.projectionMatrix,eye.matrixWorldInverse).elements;
      for(const w of [2560,1920])head[name][w]={w,h:w*9/16,scale:eye.projectionMatrix.elements[5],matrix,meshes:[]};
      for(const {o,key,cut} of room.cuts[name].swaps){
        const ix=cut.index.array,n=ix.length/3,d=o.material.defines;
        if(n<3500||!/(\/Static\/|\/Claw\/|\/Tree\/|\/Seats\/|_drift[^/]*\/)/.test(key))continue;
        const snow=!!(d.LINKED_LOBBY&&(d.FINISH_ridge||d.FINISH_snow||d.FINISH_sculpt));
        const opaque=!(d.PRINTED||d.CLEAR_SILLS||d.PASS_FIR||d.FINISH_walksnow||d.FINISH_billboard||d.FINISH_bulbs||d.FINISH_pine);
        const hash=wideKey(o,cut),projected=project(o,cut,eye);
        for(const view of Object.values(head[name])){
          const flags=mask(ix,projected,view.w,view.h,opaque,depth),keep=flags.reduce((a,b)=>a+b,0);
          if(n-keep<1500||keep>.93*n)continue;
          const at=bytes.length*8;
          for(let t=0;t<n;t+=8){
            let b=0;
            for(let j=0;j<8;j++)b|=flags[t+j]<<j;
            bytes.push(b);
          }
          view.meshes.push({key,hash,n,keep,at,snow});
          if(view.w===2560)console.log('[wide]',key,n,keep,snow?'snow':'');
        }
      }
      if(!head[name][2560].meshes.length)throw Error('no masks for '+name);
    }
    let text='';
    for(let i=0;i<bytes.length;i+=8192)text+=String.fromCharCode(...bytes.slice(i,i+8192));
    return {head,bits:btoa(text)};
  });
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
