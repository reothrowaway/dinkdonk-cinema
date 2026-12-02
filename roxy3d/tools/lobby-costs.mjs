// Imported by lobby-glab.mjs --costs. Installed only in the diagnostic Edge process.
import {writeFile} from 'node:fs/promises';
import {join} from 'node:path';
import {setTimeout as sleep} from 'node:timers/promises';

function installProbe() {
  const probe=window.lobbyProbe={mode:'',rows:[]};
  let context, timer, current, pass, target, width, height, scope, bounds, quadPixels=0;
  const queries=[];
  function endPass() {
    if (scope) context.endQuery(timer.TIME_ELAPSED_EXT);
    scope=null;
    pass=null;
  }
  function poll() {
    if (!timer) return;
    const disjoint=context.getParameter(timer.GPU_DISJOINT_EXT);
    for (const q of queries) if (disjoint) q.invalid=true;
    while (queries.length && context.getQueryParameter(queries[0].id,context.QUERY_RESULT_AVAILABLE)) {
      const q=queries.shift();
      if (!q.invalid) q.pass.ms=context.getQueryParameter(q.id,context.QUERY_RESULT)/1e6;
      context.deleteQuery(q.id);
    }
  }
  const getContext=OffscreenCanvas.prototype.getContext;
  OffscreenCanvas.prototype.getContext=function(type,...args) {
    const gl=getContext.call(this,type,...args);
    if (!gl || context || type!=='webgl2') return gl;
    context=gl;
    timer=gl.getExtension('EXT_disjoint_timer_query_webgl2');
    probe.timer=!!timer;
    const debug=gl.getExtension('WEBGL_debug_renderer_info');
    probe.renderer=debug && gl.getParameter(debug.UNMASKED_RENDERER_WEBGL);
    function wrap(name,before) {
      const original=gl[name];
      gl[name]=function(...args) {before(...args); return original.apply(gl,args);};
    }
    wrap('bindFramebuffer',(_,fbo)=>{endPass();target=fbo;});
    wrap('viewport',(_,y,w,h)=>{endPass();width=w;height=h;});
    wrap('uniform4f',(_,x,y,w,h)=>{bounds=[x,y,w,h];});
    // Clip the submitted triangles to the active world viewport. Sample fill
    // on different frames than the timer queries to keep JS clipping out of them.
    wrap('bufferData',(_,data,usage,offset,length)=>{
      quadPixels=0;
      if (!current?.fill || !bounds || !length || !data.subarray) return;
      const [x,y,w,h]=bounds;
      for (let i=offset;i<offset+length;i+=42) {
        let poly=[[data[i],data[i+1]],[data[i+14],data[i+15]],[data[i+28],data[i+29]]];
        for (const [axis,edge,sign] of [[0,x,1],[0,x+w,-1],[1,y,1],[1,y+h,-1]]) {
          const clipped=[];
          for (let j=0;j<poly.length;j++) {
            const a=poly[j],b=poly[(j+1)%poly.length];
            const da=(a[axis]-edge)*sign,db=(b[axis]-edge)*sign;
            if (da>=0) clipped.push(a);
            if ((da<0)!==(db<0)) {
              const t=da/(da-db); clipped.push([a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])]);
            }
          }
          poly=clipped;
        }
        let twiceArea=0;
        for (let j=0;j<poly.length;j++) {
          const a=poly[j],b=poly[(j+1)%poly.length]; twiceArea+=a[0]*b[1]-a[1]*b[0];
        }
        quadPixels+=Math.abs(twiceArea)*.5*width*height/(w*h);
      }
    });
    wrap('drawArrays',(_,start,count)=>{
      if (!current) return;
      if (!pass) {
        const kind=target ? (width===1920 && height===1080 ? 'weather' : 'actor') :
          (width===innerWidth && height===innerHeight ? 'viewport' : 'shelf');
        pass={kind,width,height,draws:0,triangles:0};
        current.passes.push(pass);
        if (timer && current.timed) {
          scope=gl.createQuery(); gl.beginQuery(timer.TIME_ELAPSED_EXT,scope);
          queries.push({id:scope,pass});
        }
      }
      pass.draws++; pass.triangles+=count/3;
      if (current.fill) pass.coveredPixels=(pass.coveredPixels||0)+(pass.kind==='weather' ? width*height : quadPixels);
    });
    for (const name of ['bufferData','texImage2D','texSubImage2D','checkFramebufferStatus']) {
      wrap(name, (...args)=>{
        if (!current) return;
        current[name]++;
        if (name==='bufferData') current.vertexBytes+=(args[4] ?? args[1].length)*args[1].BYTES_PER_ELEMENT || 0;
        if (name.startsWith('tex') && args.at(-1) instanceof HTMLVideoElement) current.videoUploads++;
      });
    }
    return gl;
  };
  Object.defineProperty(window,'GLLobby',{configurable:true,set(api) {
    Object.defineProperty(window,'GLLobby',{configurable:true,value:api});
    const create=api.create;
    api.create=function(...args) {
      const room=create(...args),draw=room.draw;
      probe.stats=room.stats; probe.poll=poll;
      room.draw=function(...args) {
        if (probe.mode!=='gpu') return draw(...args);
        poll();
        current={passes:[],timed:probe.rows.length%6===0,fill:probe.rows.length%12===1,bufferData:0,vertexBytes:0,texImage2D:0,
          texSubImage2D:0,checkFramebufferStatus:0,videoUploads:0};
        try { return draw(...args); }
        finally {
          endPass();
          const s=room.stats();
          Object.assign(current,{ms:s.ms,textures:s.textureMiB,bitmaps:s.bitmapMiB,buffer:s.scratchMiB});
          probe.rows.push(current); current=null;
        }
      };
      return room;
    };
  }});
}

export async function profileLobby({ev,send,url,out}) {
  await send('Emulation.setDeviceMetricsOverride',{width:2560,height:1440,deviceScaleFactor:1,mobile:false});
  await send('Page.addScriptToEvaluateOnNewDocument',{source:'('+installProbe.toString()+')()'});
  const cmd=async command=>{
    const resp=await fetch('http://127.0.0.1:18781/ctl/cmd',{method:'POST',
      headers:{'content-type':'application/json'},body:JSON.stringify({...command,page:'lobby'})});
    if (!resp.ok) throw Error('Control command failed '+resp.status);
  };
  await cmd({cmd:'wide'}); await cmd({cmd:'director',on:false});
  await send('Page.navigate',{url:url+'&director=0&ctl=1&uncap=1&glroom=1'});
  await sleep(40000);
  const room=await ev(`({walkers:document.querySelectorAll('.w:not(.staff)').length,
    plate:document.querySelector('#bgimg').naturalWidth,stats:lobbyProbe.stats?.(),
    timer:lobbyProbe.timer,renderer:lobbyProbe.renderer})`);
  console.log('Profile census',room.walkers,room.plate,room.renderer,'timers',room.timer);
  if (!room.stats?.ready || !room.walkers || room.plate!==3840) throw Error('Invalid profile census');
  await send('Profiler.enable');
  for (const mode of ['cpu','gpu']) {
    for (const [phase,delay] of [['wide',6000],['follow',5000],['return',4000]]) {
      await ev('lobbyProbe.rows=[]; lobbyProbe.mode='+JSON.stringify(mode));
      if (mode==='cpu') await send('Profiler.start');
      if (phase==='follow') {await cmd({cmd:'zoom',value:2.6}); await cmd({cmd:'follow'});}
      if (phase==='return') await cmd({cmd:'wide'});
      const first=await ev('lobbyProbe.stats().frame');
      await sleep(delay);
      const last=await ev('lobbyProbe.mode=""; lobbyProbe.stats().frame');
      if (phase==='follow' && await ev("new DOMMatrix(document.querySelector('#cam').style.transform).a")<2)
        throw Error('Profile camera did not reach close framing');
      let data;
      if (mode==='cpu') data=(await send('Profiler.stop')).profile;
      else {
        await sleep(500);
        data=await ev('lobbyProbe.poll(); lobbyProbe.rows');
      }
      await writeFile(join(out,mode+'-'+phase+'.json'),JSON.stringify({frames:last-first,data}));
    }
    await sleep(1200);
  }
  return room;
}
