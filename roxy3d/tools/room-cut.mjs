// Makes shared/room-cut.bin: which triangles of both rooms can ever show from the room's camera (perf, 21 Dec 2026).
// The room cameras pan and zoom but never turn, so a triangle hidden from that direction never reaches the screen.
//   PW=<file URL of playwright-core> node roxy3d/tools/room-cut.mjs <server port> <relay host:port> [cdp port] [out file]
// Loads the real page (real chat) with ?cut=0, waits for the finished model, and renders every still, opaque mesh with
// its own vertex and pixel code at 16x the wide shot, for five Blizzard strengths and both drawing orders. Kept: every
// triangle some sample shows, every triangle with a corner at or in front of the nearest surface there (tiny ones slip
// between samples), and everything reaching outside the wide frame. City view (used beyond zoom 0.6) starts from its own index
// without the backdrop, over 2.5 times the frame's width, and keeps what a sample shows and its neighbours. Run it again after any change to a room's model, its
// materials' vertex code or the load-time splits: shared/three-cut.js checks every mesh and draws a room in full if one differs.
import fs from 'node:fs';
import {spawn} from 'node:child_process';
const {chromium}=await import(process.env.PW||'playwright-core');
const [,,PORT,RELAY,CDP='18779',OUT='shared/room-cut.bin']=process.argv,sleep=t=>new Promise(r=>setTimeout(r,t));
const profile=fs.mkdtempSync((process.env.TEMP||'.')+'/room-cut-');
const edge=spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',['--remote-debugging-port='+CDP,'--remote-debugging-address=127.0.0.1','--user-data-dir='+profile,
  '--window-size=2560,1440','--no-first-run','--no-default-browser-check','--disable-sync','--disable-extensions','--headless=new','--mute-audio','--hide-scrollbars',
  '--force-device-scale-factor=1','--ignore-gpu-blocklist','about:blank'],{windowsHide:true,stdio:'ignore'});
let browser;
try{
  for(let i=0;i<60;i++){try{await fetch('http://127.0.0.1:'+CDP+'/json/version');break}catch{await sleep(300)}}
  browser=await chromium.connectOverCDP('http://127.0.0.1:'+CDP);
  const page=await browser.contexts()[0].newPage(),cdp=await browser.contexts()[0].newCDPSession(page);
  await cdp.send('Emulation.setDeviceMetricsOverride',{width:2560,height:1440,deviceScaleFactor:1,mobile:false});
  page.on('console',m=>{if(m.type()==='error')console.log('page:',m.text().slice(0,300))});
  await page.goto(`http://127.0.0.1:${PORT}/cinema-3d.html?everyone=1&room=0&relay=${RELAY}&bridge=0&ctl=0&director=0&cut=0`,{waitUntil:'domcontentloaded',timeout:90000});
  await page.waitForFunction(()=>window.RoomLoading?.stats.readyAt&&!document.querySelector('#room-loading')&&window.__threeRoom?.lobbyRoot.getObjectByName('Cloud shell')&&__threeRoom.lobbyRoot.userData.cityCut,null,{timeout:180000,polling:200});
  await page.evaluate(()=>__threeRoom.hallWarm);await sleep(4000);
  const rooms={};
  for(const name of ['lobby','aud','city'])rooms[name]=await page.evaluate(async({name,SS,S,STATES,EPS,CORNERS,FRAME})=>{
    const T=await import('three'),{candidates,signature,indexOf}=await import(new URL('shared/three-cut.js',document.baseURI));
    const room=__threeRoom,R=room.renderer,gl=R.getContext(),started=performance.now();
    const hall=name==='aud',root=hall?room.audRoot:room.lobbyRoot;
    // (a shared room with the film on opens in the auditorium, whose camera would be wrong here: hence room=0)
    if(room.flight.part!=='lobby')throw Error('the page is not in the lobby');
    if(!hall)room.controls.update({x:960,y:540,z:1},0);
    root.updateMatrixWorld(true);
    const eye=hall?root.getObjectByName('RoomCamera'):room.camera;eye.updateWorldMatrix(true,false);
    const list=candidates(root,name).map(o=>({o,n:indexOf(o,name).count/3}));
    let total=1;for(const e of list){e.base=total;total+=e.n;}
    const W=4096,H=Math.ceil(total/W);
    const target=(w,h,type)=>new T.WebGLRenderTarget(w,h,{type,generateMipmaps:false,minFilter:T.NearestFilter,magFilter:T.NearestFilter});
    const ids=target(S,S,T.FloatType),map=target(W,H,T.UnsignedByteType);map.depthBuffer=false;
    const place=`vec4 slot(uint id){return vec4((vec2(id%${W}u,id/${W}u)+.5)/vec2(${W}.,${H}.)*2.-1.,0.,1.);}\n`;
    const head='uniform float cutBase;\n',tail=src=>[src.slice(0,src.lastIndexOf('}')),'}'];
    const near={value:ids.texture},frame={value:false},shared=new Map();
    function pair(m,holes){
      if(shared.has(m))return shared.get(m);
      const [vs,ve]=tail(m.vertexShader),[fs,fe]=tail(m.fragmentShader),write='gl_FragColor=vec4(float(cutId),gl_FragCoord.z,0.,1.);';
      const common={defines:{...m.defines},side:T.DoubleSide,toneMapped:false,blending:T.NoBlending};
      const solid=new T.ShaderMaterial({...common,uniforms:{...m.uniforms,cutBase:{value:0}},
        vertexShader:'flat out uint cutId;\n'+head+vs+'\ncutId=uint(cutBase)+uint(gl_VertexID/3);'+ve,
        fragmentShader:'flat in uint cutId;\n'+(holes?fs+'\n'+write+fe:'void main(){'+write+'}')});
      const corner=new T.ShaderMaterial({...common,depthTest:false,depthWrite:false,uniforms:{...m.uniforms,cutBase:{value:0},near,frame},
        vertexShader:head+'uniform highp sampler2D near;uniform bool frame;\n'+place+vs+`
          uint cutId=uint(cutBase)+uint(gl_VertexID/3);vec3 q=gl_Position.xyz/gl_Position.w;bool keep=false;gl_PointSize=1.;
          if(frame)keep=any(greaterThan(abs(q.xy),vec2(1.)));
          else if(all(lessThan(abs(q.xy),vec2(1.)))){
            ivec2 at=ivec2((q.xy*.5+.5)*${S}.);
            for(int j=-1;j<2;j++)for(int i=-1;i<2;i++){vec4 s=texelFetch(near,clamp(at+ivec2(i,j),ivec2(0),ivec2(${S-1})),0);keep=keep||s.r==0.||q.z*.5+.5-${EPS}<=s.g;}
          }
          gl_Position=keep?slot(cutId):vec4(2.,2.,2.,1.);`+ve,
        fragmentShader:'void main(){gl_FragColor=vec4(1.);}'});
      const v=[solid,corner];shared.set(m,v);return v;
    }
    const solids=new T.Scene(),corners=new T.Scene();
    for(const e of list){
      const d=e.o.material.defines,holes=!!(d.PRINTED||d.CLEAR_SILLS||d.PASS_FIR||d.FINISH_walksnow||d.FINISH_billboard||d.FINISH_bulbs||d.FINISH_pine);
      const g=new T.BufferGeometry(),ix=indexOf(e.o,name).array;
      for(const [name,a] of Object.entries(e.o.geometry.attributes)){
        if(name!=='position'&&name!=='normal'&&!holes)continue;
        const s=a.itemSize,plain=!a.isInterleavedBufferAttribute,out=new (plain?a.array.constructor:Float32Array)(ix.length*s);
        for(let i=0;i<ix.length;i++)for(let c=0;c<s;c++)out[i*s+c]=plain?a.array[ix[i]*s+c]:a.getComponent(ix[i],c);
        g.setAttribute(name,new T.BufferAttribute(out,s,plain&&a.normalized));
      }
      const [solid,corner]=pair(e.o.material,holes);
      for(const [Kind,mat,scene] of [[T.Mesh,solid,solids],[T.Points,corner,corners]]){
        const o=new Kind(g,mat);o.matrixAutoUpdate=false;o.matrix.copy(e.o.matrixWorld);o.frustumCulled=false;
        o.onBeforeRender=()=>{mat.uniforms.cutBase.value=e.base;mat.uniformsNeedUpdate=true;};
        scene.add(o);
      }
    }
    const count=S*S,dots=new T.BufferGeometry();dots.setAttribute('position',new T.BufferAttribute(new Uint8Array(count*3),3));
    const hits=new T.Scene();hits.add(Object.assign(new T.Points(dots,new T.ShaderMaterial({depthTest:false,depthWrite:false,toneMapped:false,blending:T.NoBlending,uniforms:{near},
      vertexShader:'uniform highp sampler2D near;\n'+place+`void main(){float id=texelFetch(near,ivec2(gl_VertexID%${S},gl_VertexID/${S}),0).r;gl_PointSize=1.;gl_Position=id>0.?slot(uint(id)):vec4(2.,2.,2.,1.);}`,
      fragmentShader:'void main(){gl_FragColor=vec4(1.);}'})),{frustumCulled:false}));
    const cam=new T.OrthographicCamera(),P=new T.Matrix4().makeScale(1/FRAME,1/FRAME,1).multiply(eye.projectionMatrix),crop=new T.Matrix4(),blizzard=room.lights.uniforms.blizzard;
    cam.matrixAutoUpdate=false;cam.matrixWorldAutoUpdate=false;cam.matrixWorld.copy(eye.matrixWorld);cam.matrixWorldInverse.copy(eye.matrixWorld).invert();if(P.elements[15]!==1)throw Error('not an orthographic view');
    const old={target:R.getRenderTarget(),auto:R.autoClear,tone:R.toneMapping,alpha:R.getClearAlpha(),color:R.getClearColor(new T.Color()),snow:blizzard.value};
    R.toneMapping=T.NoToneMapping;R.setClearColor(0,0);
    R.setRenderTarget(map);R.clear();
    const draw=(scene,to,clear)=>{R.autoClear=clear;R.setRenderTarget(to);R.render(scene,cam);};
    const nx=Math.ceil(2560*SS*FRAME/S),ny=Math.ceil(1440*SS*FRAME/S),progress=[],sample=new Float32Array(64*64*4);let covered=0,sampled=0;
    const read=()=>{const px=new Uint8Array(W*H*4);R.readRenderTargetPixels(map,0,0,W,H,px);let n=0;for(let i=0;i<total;i++)if(px[i*4])n++;return [n,px];};
    for(const state of STATES){
      blizzard.value=state;
      frame.value=true;cam.projectionMatrix.copy(P);cam.projectionMatrixInverse.copy(P).invert();draw(corners,map,false);frame.value=false;
      for(let ty=0;ty<ny;ty++)for(let tx=0;tx<nx;tx++){
        crop.set(nx,0,0,nx-1-2*tx, 0,ny,0,ny-1-2*ty, 0,0,1,0, 0,0,0,1);
        cam.projectionMatrix.multiplyMatrices(crop,P);cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
        for(const order of [1,-1]){
          solids.children.forEach((o,i)=>{o.renderOrder=order*i;});
          draw(solids,ids,true);
          if(order>0){R.readRenderTargetPixels(ids,S/2-32,S/2-32,64,64,sample);let n=0;for(let i=0;i<sample.length;i+=4)if(sample[i])n++;covered+=n/4096;sampled++;}
          draw(hits,map,false);
        }
        if(CORNERS)draw(corners,map,false);
        gl.finish();
      }
      progress.push([state,read()[0]]);
    }
    const [,px]=read();
    blizzard.value=old.snow;R.setRenderTarget(old.target);R.autoClear=old.auto;R.toneMapping=old.tone;R.setClearColor(old.color,old.alpha);
    // City view hides and shows a few lobby parts by zoom: small meshes stay whole. For the rest, a triangle too small for the
    // samples is kept when it shares a corner position with one that was seen.
    if(!CORNERS)for(const e of list){
      const p=e.o.geometry.attributes.position,ix=indexOf(e.o,name).array,seen=t=>px[(e.base+t)*4],add=[];
      if(e.n<15000){for(let t=0;t<e.n;t++)px[(e.base+t)*4]=255;continue;}
      const weld=new Int32Array(p.count),ids=new Map(),hot=new Uint8Array(p.count);
      for(let i=0;i<p.count;i++){const k=p.getX(i)+','+p.getY(i)+','+p.getZ(i);let id=ids.get(k);if(id===undefined)ids.set(k,id=i);weld[i]=id;}
      for(let t=0;t<e.n;t++)if(seen(t))for(let c=0;c<3;c++)hot[weld[ix[3*t+c]]]=1;
      for(let t=0;t<e.n;t++)if(!seen(t)&&(hot[weld[ix[3*t]]]||hot[weld[ix[3*t+1]]]||hot[weld[ix[3*t+2]]]))add.push(t);
      for(const t of add)px[(e.base+t)*4]=255;
    }
    const bits=new Uint8Array(Math.ceil(total/8)),meshes=[];
    for(const e of list){
      let n=0;for(let i=0;i<e.n;i++)if(px[(e.base+i)*4]){bits[(e.base+i)>>3]|=1<<((e.base+i)&7);n++;}
      meshes.push({key:signature(e.o,root),at:e.base,n:e.n,keep:n});
    }
    let text='';for(let i=0;i<bits.length;i+=8192)text+=String.fromCharCode(...bits.subarray(i,i+8192));
    return {meshes,bits:btoa(text),total:total-1,kept:meshes.reduce((n,m)=>n+m.keep,0),progress,tiles:nx*ny,covered:+(covered/sampled).toFixed(3),seconds:(performance.now()-started)/1000,glError:gl.getError()};
  },{name,SS:16,S:4096,STATES:name==='aud'?[0]:name==='city'?[0,.5,1]:[0,.25,.5,.75,1],EPS:'4e-6',
    CORNERS:name!=='city',FRAME:name==='city'?2.5:1});
  const head={version:2},parts=[];let bytes=0;
  for(const [name,{bits,meshes,...info}] of Object.entries(rooms)){
    console.log(name,meshes.length,'meshes',JSON.stringify(info));
    if(info.glError||info.kept<1e4||info.covered<({lobby:.9,aud:.4,city:.2})[name])throw Error('unusable result: the model did not draw');
    const part=Buffer.from(bits,'base64');
    head[name]=meshes.map(m=>({...m,at:m.at+8*bytes}));parts.push(part);bytes+=part.length;
  }
  const text=Buffer.from(JSON.stringify(head)),size=Buffer.alloc(4);size.writeUInt32LE(text.length);
  fs.writeFileSync(OUT,Buffer.concat([size,text,...parts]));
  console.log(OUT,fs.statSync(OUT).size,'bytes');
}finally{
  const b=await browser?.newBrowserCDPSession().catch(()=>null);await b?.send('Browser.close').catch(()=>{});
  await sleep(1500);if(edge.exitCode===null)edge.kill();await sleep(500);fs.rmSync(profile,{recursive:true,force:true,maxRetries:8,retryDelay:400});
}
process.exit(0);
