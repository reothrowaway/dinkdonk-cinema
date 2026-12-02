// Experimental lobby renderer. One GL context paints contiguous runs of the CSS
// paint order. Bitmap presenters let a retained HTML layer sit *between* runs.
// The largest run presents directly. Changed auxiliary runs preserve native
// depth, door clips and compound opacity. Wet reflections share the room GL.
(() => {
  'use strict';
  const rect = (x, y, w, h) => [[x,y], [x+w,y], [x+w,y+h], [x,y+h]];
  const unit = rect(0, 0, 1, 1);
  const px = parseFloat;
  const slots = 8;
  const stride = 14;
  const vertex = `#version 300 es
    in vec4 point;
    in vec4 style;
    out float mirrorDistance;
    in vec3 gain;
    in vec3 lift;
    uniform vec4 bounds;
    out vec2 uv;
    flat out vec3 material;
    flat out vec3 lightGain;
    flat out vec3 lightLift;
    void main() {
      vec2 p = (point.xy - bounds.xy) / bounds.zw;
      gl_Position = vec4(p * vec2(2., -2.) + vec2(-1., 1.), 0., 1.);
      uv = point.zw; material=style.xyz; mirrorDistance=style.w; lightGain=gain; lightLift=lift;
    }`;
  const fragment = `#version 300 es
    precision highp float;
    in vec2 uv;
    flat in vec3 material;
    in float mirrorDistance;
    flat in vec3 lightGain;
    flat in vec3 lightLift;
    uniform sampler2D art[${slots}];
    out vec4 color;
    void main() {
      int slot=int(material.x);
      if (slot<0) color=vec4(0.,0.,0.,.55*max(0.,1.-length(2.*uv-1.)));
      ${Array.from({length:slots},(_,i)=>'else if (slot=='+i+') color=texture(art['+i+'],uv);').join('\n')}
      color.rgb=clamp(color.rgb*lightGain+lightLift*color.a,vec3(0.),vec3(color.a));
      color*=material.y;
      if (mirrorDistance>-500.) {
        if (mirrorDistance<0. || mirrorDistance>=54.) discard;
        color*=mirrorDistance<24. ? mix(.44,.20,mirrorDistance/24.) : .20*(54.-mirrorDistance)/30.;
      }
      if (material.z<0.) color.rgb=.84*mix(vec3(dot(color.rgb,vec3(.213,.715,.072))),color.rgb,.9);
      if (material.z>0.) color.a=0.;
    }`;

  function create(cam, world, pieces, onFallback) {
    const surface=document.createElement('canvas');
    surface.setAttribute('aria-hidden','true');
    surface.dataset.roomGl='';
    const buffer=surface.transferControlToOffscreen();
    const gl = buffer.getContext('webgl2', { alpha:true, premultipliedAlpha:true, depth:false, stencil:false, antialias:true });
    if (!gl) throw Error('WebGL2 unavailable');
    const program = gl.createProgram();
    for (const [type, source] of [[gl.VERTEX_SHADER, vertex], [gl.FRAGMENT_SHADER, fragment]]) {
      const shader = gl.createShader(type);
      gl.shaderSource(shader, source);
      gl.compileShader(shader);
      if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(shader));
      gl.attachShader(program, shader);
      gl.deleteShader(shader);
    }
    gl.linkProgram(program);
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(program));
    gl.useProgram(program);
    const loc = name => gl.getUniformLocation(program, name);
    const bounds=loc('bounds');
    gl.uniform1iv(loc('art[0]'),Int32Array.from({length:slots},(_,i)=>i));
    const roomVao=gl.createVertexArray(), roomBuffer=gl.createBuffer();
    gl.bindVertexArray(roomVao);
    gl.bindBuffer(gl.ARRAY_BUFFER,roomBuffer);
    for (const [name,n,offset] of [['point',4,0],['style',4,4],['gain',3,8],['lift',3,11]]) {
      const attrib=gl.getAttribLocation(program,name);
      gl.enableVertexAttribArray(attrib);
      gl.vertexAttribPointer(attrib,n,gl.FLOAT,false,stride*4,offset*4);
    }
    gl.enable(gl.BLEND);
    gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    const emotes = GLEmotes.create(gl, {cellH:96, tag:'gl-lobby'});
    const textures = new Map(), sheets = new Map(), outputs = new Map();
    const animations = new Map();
    const maxTexture = gl.getParameter(gl.MAX_TEXTURE_SIZE);
    let serial = 0, density = 1, stats = {}, seen, cards, calls;
    let primary=null;
    let failed = false, frozen = false;
    const stage = cam.parentElement;
    const marked = new Map();
    let frame = 0;
    function mark(el, attr) {
      if (marked.get(el)?.attr !== attr) {
        if (marked.has(el)) el.removeAttribute(marked.get(el).attr);
        el.setAttribute(attr,'');
        marked.set(el,{attr,frame});
      } else marked.get(el).frame = frame;
    }
    const cover = el => mark(el,'data-gl-cover');
    const reveal = el => el.removeAttribute('data-gl-cover');
    function disable() {
      if (failed) return;
      failed = true;
      stage.classList.remove('gl-lobby');
      for (const {canvas} of outputs.values()) canvas.remove();
      outputs.clear();
      for (const a of animations.values()) releaseAnimation(a);
      animations.clear();
      onFallback?.();
    }
    buffer.addEventListener('webglcontextlost', disable);

    function texture(im, version = 0) {
      if (!im) return null;
      const image = im instanceof HTMLImageElement;
      const video=im instanceof HTMLVideoElement;
      const w=image ? im.naturalWidth : video ? im.videoWidth : im.width;
      const h=image ? im.naturalHeight : video ? im.videoHeight : im.height;
      if ((image && !im.complete) || !w || !h || Math.max(w,h)>maxTexture) return null;
      const key = image ? im.currentSrc || im.src : im;
      let t = textures.get(key);
      if (!t || t.version !== version) {
        const handle = t?.handle || gl.createTexture();
        gl.bindTexture(gl.TEXTURE_2D, handle);
        gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
        if (t && t.w===w && t.h===h) gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,gl.RGBA,gl.UNSIGNED_BYTE,im);
        else gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,im);
        gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
        t = {handle, id:++serial, bytes:w*h*4, w,h,version};
        textures.set(key, t);
      }
      t.lastUsed=frame; seen.add(key);
      return t;
    }

    // The points wind around the quad. A wall top uses stage-space plate UVs.
    function quad(tex, xy, uv = unit, opacity = 1) {
      return {tex,stamp:tex?.id,xy,uv,opacity};
    }
    function samePoints(a,b) {
      if (a===b) return true;
      if (a.length!==b.length) return false;
      for (let i=0;i<a.length;i++) if (a[i][0]!==b[i][0] || a[i][1]!==b[i][1]) return false;
      return true;
    }
    function sameBatch(a,b) {
      if (!a || a.length!==b.length) return false;
      for (let i=0;i<a.length;i++) {
        const p=a[i],q=b[i];
        if (p===q) continue;
        if (p.tex!==q.tex || p.stamp!==q.stamp || p.light!==q.light || p.opacity!==q.opacity ||
            p.add!==q.add || p.night!==q.night || p.mirrorAt!==q.mirrorAt ||
            !samePoints(p.xy,q.xy) || !samePoints(p.uv,q.uv)) return false;
      }
      return true;
    }
    function present(owner, parent, before, batch, key, z = '', blend = 'normal', className = '', compare = false) {
      let out = outputs.get(owner);
      if (!out) {
        const canvas = document.createElement('canvas');
        canvas.setAttribute('aria-hidden','true');
        canvas.className = 'gl-lobby-output ' + className;
        out = {canvas, bitmap:canvas};
        outputs.set(owner, out);
      }
      const {canvas} = out;
      out.room=parent===world || parent===cam;
      const previous=out.batch;
      out.batch=batch;
      out.active = true;
      const classes = 'gl-lobby-output ' + className;
      if (canvas.className !== classes) canvas.className = classes;
      out.parent=parent; out.before=before;
      if (canvas.style.zIndex!==z) canvas.style.zIndex=z;
      if (canvas.style.mixBlendMode!==blend) canvas.style.mixBlendMode=blend;
      cards += batch.length;
      if (out.key===key && (!compare || sameBatch(previous,batch))) return canvas;
      let x=Infinity,y=Infinity,right=-Infinity,bottom=-Infinity;
      let coverage=0;
      const viewRight=screenBounds.x+screenBounds.w, viewBottom=screenBounds.y+screenBounds.h;
      for (const q of batch) {
        let l=Infinity,t=Infinity,r=-Infinity,b=-Infinity;
        for (const v of q.xy) {
          l=Math.min(l,v[0]);t=Math.min(t,v[1]);r=Math.max(r,v[0]);b=Math.max(b,v[1]);
        }
        x=Math.min(x,l);y=Math.min(y,t);right=Math.max(right,r);bottom=Math.max(bottom,b);
        coverage+=Math.max(0,Math.min(r,viewRight)-Math.max(l,screenBounds.x))*
          Math.max(0,Math.min(b,viewBottom)-Math.max(t,screenBounds.y));
      }
      out.coverage=coverage;
      x=Math.floor(x);y=Math.floor(y);right=Math.ceil(right);bottom=Math.ceil(bottom);
      // The plate and long runs can cross the viewport at tight zoom. Only
      // allocate device pixels that can be seen, with a small offscreen gutter.
      if (parent === world || parent === cam) {
        x = Math.max(x, viewport[0]); y = Math.max(y, viewport[1]);
        right = Math.min(right, viewport[2]); bottom = Math.min(bottom, viewport[3]);
      }
      const w = right-x, h = bottom-y;
      canvas.hidden = w <= 0 || h <= 0;
      out.key = key;
      if (canvas.hidden) return canvas;
      if (out!==primary) Object.assign(canvas.style, {left:x+'px', top:y+'px', width:w+'px', height:h+'px'});
      const width = Math.ceil(w*density), height = Math.ceil(h*density);
      Object.assign(out,{x,y,w,h,width,height,dirty:true});
      return canvas;
    }

    // Pack the changed runs into a shared drawing buffer. One bitmap transfer
    // per shelf-packed page avoids resizing a WebGL swapchain for every hand,
    // wall or moving emote. Canvas2D only copies completed GPU pixels 1:1.
    let vertices=new Float32Array(4096*stride);
    const white=[1,1,1], black=[0,0,0];
    function drawBatch(p) {
      let n=0;
      const handles=[];
      function submit() {
        if (!n) return;
        for (let i=0;i<handles.length;i++) {
          gl.activeTexture(gl.TEXTURE0+i);
          gl.bindTexture(gl.TEXTURE_2D,handles[i]);
        }
        gl.bufferData(gl.ARRAY_BUFFER,vertices,gl.STREAM_DRAW,0,n);
        gl.drawArrays(gl.TRIANGLES,0,n/stride);
        calls++; n=0; handles.length=0;
      }
      const limitX=p.x+p.w, limitY=p.y+p.h;
      for (const q of p.batch) {
        const xy=q.xy;
        if (xy.every(v=>v[0]<=p.x) || xy.every(v=>v[1]<=p.y) ||
            xy.every(v=>v[0]>=limitX) || xy.every(v=>v[1]>=limitY)) continue;
        let slot=-1;
        if (q.tex) {
          slot=handles.indexOf(q.tex.handle);
          if (slot<0) {
            if (handles.length===slots) submit();
            slot=handles.push(q.tex.handle)-1;
          }
        }
        const g=q.light?.gain || white, l=q.light?.lift || black;
        const required=n+(xy.length-2)*3*stride;
        if (required>vertices.length) {
          const larger=new Float32Array(Math.max(vertices.length*2,required));
          larger.set(vertices); vertices=larger;
        }
        for (let i=1;i<xy.length-1;i++) for (const j of [0,i,i+1]) {
          vertices[n++]=xy[j][0]; vertices[n++]=xy[j][1]; vertices[n++]=q.uv[j][0]; vertices[n++]=q.uv[j][1];
          vertices[n++]=slot; vertices[n++]=q.opacity; vertices[n++]=q.add ? 1 : q.night ? -1 : 0;
          vertices[n++]=q.mirrorAt==null ? -1024 : xy[j][1]-q.mirrorAt;
          vertices[n++]=g[0]; vertices[n++]=g[1]; vertices[n++]=g[2];
          vertices[n++]=l[0]; vertices[n++]=l[1]; vertices[n++]=l[2];
        }
      }
      submit();
      gl.activeTexture(gl.TEXTURE0);
    }
    function bindRoom() {
      gl.useProgram(program); gl.bindVertexArray(roomVao); gl.bindBuffer(gl.ARRAY_BUFFER,roomBuffer);
      for (let i=0;i<slots;i++) { gl.activeTexture(gl.TEXTURE0+i); gl.bindTexture(gl.TEXTURE_2D,emotes.tex); }
      gl.activeTexture(gl.TEXTURE0);
    }
    function replaceSurface(out,canvas) {
      canvas.className=out.canvas.className; canvas.hidden=out.canvas.hidden;
      canvas.style.cssText=out.canvas.style.cssText;
      out.canvas.replaceWith(canvas); out.canvas=canvas; out.dirty=true;
    }
    let lastDisplayW=0, lastDisplayH=0;
    function paintDirty() {
      const active=[];
      let best=null, score=0;
      for (const out of outputs.values()) if (out.active && !out.canvas.hidden) {
        active.push(out);
        // A run of full-room layers can cost more to paint and copy than
        // hundreds of small sprites. Favor frequently changing, visible area.
        out.activity=.9*(out.activity ?? 1)+.1*Number(!!out.dirty);
        const area=out.coverage*out.activity*(out===primary ? 1.25 : 1);
        if (out.room && area>score) { best=out; score=area; }
      }
      for (const out of outputs.values()) if (out.active) {
        const {canvas,parent,before}=out;
        if (canvas.parentNode!==parent || canvas.nextSibling!==before) parent.insertBefore(canvas,before);
      }
      if (best!==primary) {
        if (primary) {
          replaceSurface(primary,primary.bitmap);
          Object.assign(primary.canvas.style,{left:primary.x+'px',top:primary.y+'px',width:primary.w+'px',height:primary.h+'px'});
        }
        if (best) replaceSurface(best,surface);
        primary=best;
      }
      if (!active.length) return;
      const dirty=active.filter(out=>out!==primary && out.dirty);
      // The largest room surface goes directly to the compositor. Smaller
      // interleaved surfaces copy their rectangles before the final GL draw.
      const displayW=Math.ceil(innerWidth*devicePixelRatio), displayH=Math.ceil(innerHeight*devicePixelRatio);
      const requiredW=Math.max(displayW,...dirty.map(p=>p.width));
      const requiredH=Math.max(displayH,...dirty.map(p=>p.height));
      if (Math.max(requiredW,requiredH)>maxTexture) throw Error('Projected viewport exceeds the GL texture limit');
      // Keep shelf capacity across zoom steps. The direct scene occupies the exact
      // physical viewport in the top-left, independent of extra shelf capacity.
      const resized=lastDisplayW!==displayW || lastDisplayH!==displayH;
      const W=Math.min(maxTexture,Math.max(resized ? 0 : buffer.width,Math.ceil(requiredW/128)*128));
      const H=Math.min(maxTexture,Math.max(resized ? 0 : buffer.height,Math.ceil(requiredH/128)*128));
      if (buffer.width!==W) buffer.width=W;
      if (buffer.height!==H) buffer.height=H;
      lastDisplayW=displayW; lastDisplayH=displayH;
      bindRoom();
      const clear=()=>{ gl.disable(gl.SCISSOR_TEST); gl.clearColor(0,0,0,0); gl.clear(gl.COLOR_BUFFER_BIT); };
      dirty.sort((a,b)=>b.height-a.height);
      const page=[];
      let x=0,y=0,row=0;
      function copy() {
        if (!page.length) return;
        const bitmap=buffer.transferToImageBitmap();
        for (const p of page) {
          const cv=p.canvas,ctx=p.ctx ||= cv.getContext('2d');
          if (!ctx) throw Error('Bitmap presenter unavailable');
          if (cv.width!==p.width) cv.width=p.width;
          if (cv.height!==p.height) cv.height=p.height;
          ctx.globalCompositeOperation='copy';
          ctx.drawImage(bitmap,p.sx,p.sy,p.width,p.height,0,0,p.width,p.height);
          p.dirty=false;
        }
        bitmap.close(); page.length=0; x=y=row=0;
      }
      for (const p of dirty) {
        if (x+p.width>W) { x=0; y+=row; row=0; }
        if (y+p.height>H) copy();
        if (!page.length) clear();
        p.sx=x;p.sy=y;
        gl.viewport(x,H-y-p.height,p.width,p.height); gl.enable(gl.SCISSOR_TEST);
        gl.scissor(x,H-y-p.height,p.width,p.height); gl.uniform4f(bounds,p.x,p.y,p.w,p.h);
        drawBatch(p); page.push(p); x+=p.width; row=Math.max(row,p.height);
      }
      copy();
      if (primary) {
        clear(); gl.viewport(0,H-displayH,displayW,displayH);
        const {x,y,w,h}=screenBounds;
        Object.assign(surface.style,{left:x+'px',top:y+'px',width:(W*w/displayW)+'px',height:(H*h/displayH)+'px'});
        gl.uniform4f(bounds,x,y,w,h);
        drawBatch({batch:primary.batch,x,y,w,h}); primary.dirty=false;
      }
    }

    let screenBounds={x:0,y:0,w:1920,h:1080};
    let viewport = [0,0,1920,1080];
    const atlas = {handle:emotes.tex};
    const lights = new Map();
    function sceneLight(key) {
      if (!key) return null;
      if (!lights.has(key)) {
        const values = document.getElementById('lt-'+key)?.firstElementChild?.getAttribute('values')?.trim().split(/\s+/).map(Number);
        if (values?.length === 20) lights.set(key,{gain:[values[0],values[6],values[12]],lift:[values[4],values[9],values[14]]});
      }
      return lights.get(key);
    }

    // GIF and APNG advance independently of CSS/WAAPI. Keep their *wearer's*
    // CSS cell and margins (including SpeedLaugh's inline margins and origin).
    // Read frame delays without packing another atlas of full-sized images.
    function pngDelays(data) {
      const dv = new DataView(data), times = [];
      if (dv.byteLength<8 || dv.getUint32(0)!==0x89504e47) return times;
      let declared=false;
      for (let at=8; at+12<=dv.byteLength;) {
        const n=dv.getUint32(at), type=dv.getUint32(at+4);
        if (at+12+n>dv.byteLength) break;
        if (type===0x6163544c) declared=true;
        if (type===0x49444154 && !declared) return times; // IDAT of an ordinary PNG
        if (type===0x6663544c && n===26) { // fcTL
          const delay=dv.getUint16(at+28)*1000/(dv.getUint16(at+30)||100);
          times.push((times.at(-1)||0)+(delay<11 ? 100 : delay));
        }
        at+=12+n;
      }
      return times;
    }

    function releaseAnimation(a) {
      a.closed = true;
      a.image?.close();
      a.decoder?.close();
      if (a.tex) gl.deleteTexture(a.tex.handle);
    }

    function gifDelays(data) {
      const b=new Uint8Array(data), times=[];
      if (b.length<13 || b[0]!==71 || b[1]!==73 || b[2]!==70) return times;
      const palette = flags => flags&128 ? 3*(2<<(flags&7)) : 0;
      let i=13+palette(b[10]), delay=100;
      function skipBlocks() {
        while (i<b.length) { const size=b[i++]; if (!size) break; i+=size; }
      }
      while (i<b.length) {
        const tag=b[i++];
        if (tag===0x21) {
          const label=b[i++];
          if (label===0xf9 && b[i]===4) {
            const ms=(b[i+2]+256*b[i+3])*10;
            delay=ms<11 ? 100 : ms;
          }
          skipBlocks();
        } else if (tag===0x2c && i+9<=b.length) {
          i+=9+palette(b[i+8])+1; // descriptor, optional palette, LZW code size
          skipBlocks();
          times.push((times.at(-1)||0)+delay);
          delay=100;
        } else break;
      }
      return times;
    }

    function animatedImage(w, now) {
      const url = SB.emotes.imageUrls?.get(w.emName);
      const suffix = url && /\.(png|gif)(?:\?|$)/i.exec(url)?.[1].toLowerCase();
      if (!suffix || !window.ImageDecoder) return null;
      let a = animations.get(url);
      if (!a) {
        a = {start:now, frame, current:-1, pending:false, tex:null};
        animations.set(url,a);
        fetch('/dgg/emote-img?u='+encodeURIComponent(url),{cache:'force-cache',signal:AbortSignal.timeout(6000)})
          .then(r=>r.ok ? r.arrayBuffer() : null).then(async data=>{
            if (!data || a.closed) return;
            const times=suffix==='png' ? pngDelays(data) : gifDelays(data);
            if (times.length<2) return;
            const decoder=new ImageDecoder({data,type:'image/'+suffix});
            a.decoder=decoder;
            await decoder.tracks.ready;
            if (!a.closed && decoder.tracks.selectedTrack.frameCount===times.length) a.times=times;
          }).catch(()=>{});
      }
      a.frame=frame;
      if (frozen) return a.tex;
      if (!a.times) return null;
      if (a.image) {
        const image=a.image;
        if (!a.tex) {
          a.tex={handle:gl.createTexture(),bytes:image.displayWidth*image.displayHeight*4};
          gl.bindTexture(gl.TEXTURE_2D,a.tex.handle);
          gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);
          gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
          gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);
          gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
        }
        gl.bindTexture(gl.TEXTURE_2D,a.tex.handle);
        gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,true);
        gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,image);
        gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);
        a.tex.id=++serial;
        a.current=a.decoded;
        image.close();
        a.image=null;
      }
      const phase=Math.max(0,now-a.start)%a.times.at(-1);
      const index=a.times.findIndex(end=>phase<end);
      if (!a.pending && index!==a.current) {
        a.pending=true;
        a.decoder.decode({frameIndex:index}).then(({image})=>{
          if (a.closed) image.close();
          else { a.decoded=index; a.image=image; }
        }).catch(()=>{a.times=null;}).finally(()=>{a.pending=false;});
      }
      return a.tex;
    }

    // Opaque indoor figures with no active local effects can feed their quads
    // directly into the same run as the walls. A visible name ends that run.
    // For doors, reflections and compound fades the local path below leaves
    // those CSS compositing operations at the original figure's depth.
    function bodyCards(w,now,animated,counts) {
      const box=w.em, sprite=box?.firstElementChild;
      const mop=box?.tagName==='IMG' && w.emName==='cpMOP';
      if (!box || w.rare || (!mop && (box.children.length!==1 || !sprite?.classList.contains('emote')))) return null;
      const parts=[];
      for (const el of w.bod.children) {
        if (el.classList.contains('gl-lobby-output')) continue;
        const cs=getComputedStyle(el);
        if (cs.display==='none' || cs.visibility==='hidden' || cs.opacity==='0') continue;
        let q;
        if (el===box) {
          const moving=!mop && (animated || sprite.getAnimations().length);
          const info=moving ? null : emotes.info(w.emName);
          if (!info || info==='pending') {
            if (mop) return null;
            q=liveCell(w,sprite,animated);
            if (!q) return null;
            q.xy=matrixQuad(q.xy,elementMatrix(cs));
            counts.liveCells++;
          } else {
            const f=emotes.frameOf(info,0,now), W=px(cs.width), H=px(cs.height);
            q=quad(atlas,matrixQuad(rect(-W*info.mx,-H*info.mt,W*(1+2*info.mx),H*(1+info.mt)),elementMatrix(cs)),
              rect(f.u0,f.v0,f.u1-f.u0,f.v1-f.v0));
          }
          q.light=sceneLight(w.lt);
          if (w.out && !w.lt) q.night=true;
        } else if (el.tagName==='IMG') q=artCard(el,cs,el,unit);
        else if (el.classList.contains('sheet')) q=backgroundCard(el,cs);
        if (!q) return null;
        parts.push(q);
      }
      return parts.length ? parts : null;
    }
    const cardKey=q=>[q.tex?.id,q.xy,q.uv,q.opacity,q.light?.gain,q.light?.lift,q.night,q.add,q.mirrorAt].join();
    const bodies=new Map();
    function bodyTexture(w,parts,k) {
      // Composite the actual body before mirroring. Held items obscure the
      // emote once, including during the reflected gradient.
      let target=bodies.get(w);
      if (!target) {
        target={handle:gl.createTexture(),fbo:gl.createFramebuffer(),w:0,h:0}; bodies.set(w,target);
      }
      target.frame=frame;
      if (target.density!==k || !sameBatch(target.parts,parts)) {
        let x=Infinity,y=Infinity,r=-Infinity,b=-Infinity;
        for (const q of parts) for (const v of q.xy) {
          x=Math.min(x,v[0]);y=Math.min(y,v[1]);r=Math.max(r,v[0]);b=Math.max(b,v[1]);
        }
        x=Math.floor(x)-1; y=Math.floor(y)-1; r=Math.ceil(r)+1; b=Math.ceil(b)+1;
        // Grow in small blocks so a swinging hand does not continually resize
        // its color attachment. The padded edge is transparent.
        const neededW=Math.ceil((r-x)*k), neededH=Math.ceil((b-y)*k);
        if (!neededW || !neededH || Math.max(neededW,neededH)>maxTexture) return null;
        const shrink=target.density>k*1.75;
        const width=Math.min(maxTexture,Math.max(shrink ? 0 : target.w,Math.ceil(neededW/64)*64));
        const height=Math.min(maxTexture,Math.max(shrink ? 0 : target.h,Math.ceil(neededH/64)*64));
        r=x+width/k; b=y+height/k;
        gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D,target.handle);
        gl.bindFramebuffer(gl.FRAMEBUFFER,target.fbo);
        if (width!==target.w || height!==target.h) {
          gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,width,height,0,gl.RGBA,gl.UNSIGNED_BYTE,null);
          for (const [name,val] of [[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],
            [gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D,name,val);
          gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,target.handle,0);
          if (gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE) throw Error('Actor framebuffer incomplete');
          target.w=width; target.h=height;
        }
        bindRoom(); gl.disable(gl.SCISSOR_TEST); gl.viewport(0,0,width,height);
        gl.clearColor(0,0,0,0); gl.clear(gl.COLOR_BUFFER_BIT);
        gl.uniform4f(bounds,x,y,r-x,b-y);
        drawBatch({batch:parts,x,y,w:r-x,h:b-y});
        gl.bindFramebuffer(gl.FRAMEBUFFER,null);
        target.xy=rect(x,y,r-x,b-y); target.parts=parts; target.density=k; target.id=++serial;
      }
      return quad(target,target.xy,weatherUV);
    }
    function worldActor(w,now,counts,animated) {
      if (!w.tEl || !w.tBod || w.el.children.length!==3 || !/^w(?: (?:out|staff))*$/.test(w.el.className)) return null;
      const parts=bodyCards(w,now,animated,counts);
      if (!parts) return null;
      const root=new DOMMatrix(w.tEl), body=root.multiply(new DOMMatrix(w.tBod));
      if (w.thru || w.bod.style.filter || w.bod.getAnimations().length ||
          (w.el.style.opacity && +w.el.style.opacity!==1)) {
        // Keep the native contact line, doorway mask and compound fade on the
        // parent. All the wearables share one local surface inside that group.
        const oldDensity=density;
        density*=Math.max(1,Math.hypot(body.a,body.b),Math.hypot(body.c,body.d));
        present(w.bod,w.bod,w.bod.firstElementChild?.classList.contains('gl-lobby-output') ?
          w.bod.firstElementChild.nextElementSibling : w.bod.firstElementChild,parts,
          parts.map(cardKey).join('|')+'@'+density);
        density=oldDensity;
        for (const el of w.bod.children) if (!el.classList.contains('gl-lobby-output')) cover(el);
        counts.localBodies++; counts.emotes++; counts.items+=parts.length-1;
        return false;
      }
      const sw=px(w.sh.style.width)||38, k=+w.shS;
      const result=[quad(null,matrixQuad(rect(-sw*k/2,-7*k,sw*k,14*k),root),unit,k)];
      if (w.wet) {
        const densityK=density*Math.max(1,Math.hypot(body.a,body.b),Math.hypot(body.c,body.d));
        const surface=bodyTexture(w,parts,Math.ceil(densityK*4)/4);
        if (!surface) return null;
        const inset=px(w.ground.style.getPropertyValue('--foot-inset'))||0;
        const m=root.translate(0,inset).multiply(new DOMMatrix(w.tBod));
        surface.xy=matrixQuad(surface.xy,m);
        const mirrorAt=root.f;
        const mirror=quad(surface.tex,surface.xy.map(([x,y])=>[x,2*mirrorAt-y]),surface.uv);
        mirror.mirrorAt=mirrorAt; result.push(mirror,surface);
      } else {
        for (const q of parts) { q.xy=matrixQuad(q.xy,body); result.push(q); }
      }
      cover(w.sh); cover(w.ground);
      counts.emotes++; counts.worldActors++; counts.items+=parts.length-1;
      return result;
    }
    function sourceImage(url) {
      if (!sheets.has(url)) {
        const im = new Image();
        if (new URL(url,location.href).origin!==location.origin) im.crossOrigin='anonymous';
        im.src = url;
        sheets.set(url,im);
      }
      return sheets.get(url);
    }

    // The shared probe samples a bare .emote. The lobby's wearable has extra
    // scoped :hover keyframes and --sb-k. Use its actual CSS cell, preserving
    // the live element's rotation, scale, transform-origin and pseudo-elements.
    const pseudoCache=new WeakMap();
    function plainSprite(sprite) {
      let entry=pseudoCache.get(sprite);
      if (entry?.cls===sprite.className) return entry.plain;
      const plain=['::before','::after'].every(p=>{
        const cs=getComputedStyle(sprite,p);
        return cs.display==='none' || ['none','normal'].includes(cs.content);
      });
      pseudoCache.set(sprite,{cls:sprite.className,plain}); return plain;
    }
    function liveCell(w, sprite, animated) {
      const cs = getComputedStyle(sprite);
      const url = /^url\(["']?(.*?)["']?\)$/.exec(cs.backgroundImage)?.[1];
      if (!url) return false;
      const asset = new URL(url,location.href);
      let src = asset.href;
      if (asset.origin !== location.origin) {
        const listed = SB.emotes.imageUrls?.get(w.emName);
        if (!listed || asset.hostname !== 'cdn.destiny.gg') return false;
        src = '/dgg/emote-img?u='+encodeURIComponent(new URL(asset.pathname.split('/').pop(),listed).href);
      }
      const im = sourceImage(src), t = animated || texture(im);
      if (!t || !im.naturalWidth) return false;
      const W = px(cs.width), H = px(cs.height);
      const [sx,sy] = cs.backgroundSize.split(' ');
      const size = (v,base) => v?.endsWith('%') ? px(v)*base/100 : px(v);
      const bw = size(sx,W) || im.naturalWidth, bh = size(sy,H) || im.naturalHeight*bw/im.naturalWidth;
      const offset = (v,box,full) => {
        // Blink interpolates 0% to a pixel offset as calc(0% - Npx)
        // for DGG's stepped strips. A percentage uses the remaining space.
        if (v.startsWith('calc(')) {
          const terms = v.replace(/\s/g,'').match(/[+-]?(?:\d*\.)?\d+(?:e[+-]?\d+)?(?:%|px)/gi) || [];
          return terms.reduce((n,t)=>n+px(t)*(t.endsWith('%') ? (box-full)/100 : 1),0);
        }
        return v.endsWith('%') ? px(v)*(box-full)/100 : px(v)||0;
      };
      const repeat = cs.backgroundRepeat;
      const origin = (p,full,repeats) => repeats ? ((p%full)+full)%full : p;
      const x = origin(-offset(cs.backgroundPositionX,W,bw),bw,/^repeat(?: |$)/.test(repeat) || repeat==='repeat-x');
      const y = origin(-offset(cs.backgroundPositionY,H,bh),bh,repeat==='repeat' || repeat.endsWith(' repeat') || repeat==='repeat-y');
      // Clip an unpainted background margin. Sheets that wrap within the
      // current cell keep the browser's native repeat for that frame.
      if (x>=0 && x<bw && x+W>bw+.01 && repeat!=='no-repeat') return false;
      const left = Math.max(0,-x), top = Math.max(0,-y);
      const right = Math.min(W,bw-x), bottom = Math.min(H,bh-y);
      if (left>=right || top>=bottom) return false;
      const xy = rect(left,top,right-left,bottom-top);
      const uv = rect((x+left)/bw,(y+top)/bh,(right-left)/bw,(bottom-top)/bh);
      if (cs.filter!=='none' || cs.rotate!=='none' || cs.scale!=='none' || cs.translate!=='none') return null;
      if (!plainSprite(sprite)) return null;
      return quad(t,matrixQuad(xy,elementMatrix(cs)),uv,+cs.opacity);
    }

    function matrixQuad(xy, m) {
      return xy.map(([x,y])=>[m.a*x+m.c*y+m.e,m.b*x+m.d*y+m.f]);
    }

    // Local CSS pixel coordinates, including border-box transform origin.
    function elementMatrix(cs) {
      const x=(px(cs.left)||0)+(px(cs.marginLeft)||0);
      const y=(px(cs.top)||0)+(px(cs.marginTop)||0);
      const m=new DOMMatrix().translateSelf(x,y);
      if (cs.transform==='none') return m;
      const [ox,oy]=cs.transformOrigin.split(' ').map(px);
      return m.translateSelf(ox,oy).multiplySelf(new DOMMatrix(cs.transform)).translateSelf(-ox,-oy);
    }

    function backgroundSource(el) {
      const value=el.style.backgroundImage;
      if (!value.startsWith('url("') || !value.endsWith('")')) return null;
      return sourceImage(value.slice(5,-2));
    }

    const geomCache=new WeakMap();
    function artCard(el, cs, im, uv, crop, version) {
      const tex=texture(im,version);
      if (!tex) return null;
      // Packed loops, poll sheets and LED/video canvases have fixed stage
      // geometry. Sheet playback and video frames change only their UVs.
      const fixed=!crop && (el._glLoop || el._glSource || el.tagName==='VIDEO' ||
        el.classList.contains('led') || el.classList.contains('poll-render-layer'));
      let geom=geomCache.get(el);
      const signature=fixed && [el.className,el.style.left,el.style.top,el.style.width,el.style.height,
        el.style.transform,el.style.transformOrigin].join('|');
      if (fixed && geom?.signature===signature) return quad(tex,geom.xy,uv,Number(cs.opacity));
      const W=px(cs.width), H=px(cs.height);
      if (!(W>0 && H>0)) return null;
      const clip=crop || [0,0,W,H];
      const key=[W,H,cs.left,cs.top,cs.marginLeft,cs.marginTop,cs.transform,cs.transformOrigin,...clip].join();
      if (geom?.key!==key) {
        geom={key,signature,xy:matrixQuad(rect(...clip),elementMatrix(cs))};
        geomCache.set(el,geom);
      }
      return quad(tex,geom.xy,uv,Number(cs.opacity));
    }

    function backgroundCard(el,cs) {
      const im=backgroundSource(el);
      const w=px(cs.width), h=px(cs.height);
      const [bw,bh]=el.style.backgroundSize.split(' ').map(px);
      if (!im || !bw || !bh) return null;
      let left=0, right=0;
      if (cs.clipPath!=='none') {
        const match=/^inset\(([^)]+)\)$/.exec(cs.clipPath);
        if (!match) return null;
        const values=match[1].split(' ');
        if (!values.every(v=>/^[\d.]+px$/.test(v))) return null;
        const [top,r=top,b=top,l=r]=values.map(px);
        if (top || b) return null;
        right=r; left=l;
      }
      const x=-(px(el.style.backgroundPositionX)||0)+left;
      const y=-(px(el.style.backgroundPositionY)||0);
      return artCard(el,cs,im,rect(x/bw,y/bh,(w-left-right)/bw,h/bh),[left,0,w-left-right,h]);
    }

    const glassImages=new WeakMap();
    function glassCard(el,cs) {
      const b=el.viewBox.baseVal;
      const shape=el.lastElementChild.getAttribute('d');
      let image=glassImages.get(el);
      if (!image || image.shape!==shape || image.density!==density) {
        const cv=image?.cv || document.createElement('canvas');
        cv.width=Math.ceil(b.width*density); cv.height=Math.ceil(b.height*density);
        const ctx=cv.getContext('2d');
        ctx.setTransform(cv.width/b.width,0,0,cv.height/b.height,-b.x*cv.width/b.width,-b.y*cv.height/b.height);
        for (const path of el.children) {
          const d=new Path2D(path.getAttribute('d')), style=getComputedStyle(path);
          if (style.fill!=='none') { ctx.fillStyle=style.fill; ctx.fill(d); }
          if (style.stroke!=='none') {
            ctx.strokeStyle=style.stroke; ctx.lineWidth=px(style.strokeWidth);
            ctx.lineCap=style.strokeLinecap; ctx.lineJoin=style.strokeLinejoin; ctx.stroke(d);
          }
        }
        image={cv,density,shape,version:(image?.version || 0)+1};
        glassImages.set(el,image);
      }
      return artCard(el,cs,image.cv,unit,null,image.version);
    }

    const lettering=new Map();
    document.fonts?.addEventListener('loadingdone',()=>lettering.clear());
    function labelImage(key,w,h,paint) {
      let entry=lettering.get(key);
      const k=Math.max(2,Math.ceil(density));
      if (!entry || entry.k<k) {
        const cv=document.createElement('canvas');
        cv.width=Math.ceil(w*k); cv.height=Math.ceil(h*k);
        const ctx=cv.getContext('2d');
        ctx.scale(k,k); paint(ctx);
        entry={cv,k,frame};
        lettering.set(key,entry);
      }
      entry.frame=frame;
      return entry.cv;
    }
    function cssText(ctx,cs,text,x,y,h) {
      ctx.font=cs.fontWeight+' '+cs.fontSize+' '+cs.fontFamily;
      ctx.fillStyle=cs.color;
      ctx.letterSpacing=cs.letterSpacing==='normal' ? '0px' : cs.letterSpacing;
      ctx.textAlign='center';
      const m=ctx.measureText(text);
      ctx.fillText(text,x,y+(h+m.fontBoundingBoxAscent-m.fontBoundingBoxDescent)/2);
    }
    function nameCard(w) {
      const el=w.nm, cs=getComputedStyle(el);
      if (cs.display==='none' || cs.opacity==='0') return [];
      if (el.children.length) return null;  // moving rainbow glyphs
      const wdt=px(cs.width)+(cs.boxSizing==='border-box' ? 0 : 8), h=15;
      const key=['name',el.textContent,wdt,cs.color,cs.fontFamily,cs.fontWeight].join('|');
      const im=labelImage(key,wdt+8,h+8,ctx=>{
        ctx.fillStyle=cs.backgroundColor;
        ctx.beginPath(); ctx.roundRect(4,4,wdt,h,2); ctx.fill();
        ctx.shadowColor='#000'; ctx.shadowBlur=2*Math.max(2,Math.ceil(density));
        ctx.shadowOffsetY=Math.max(2,Math.ceil(density));
        cssText(ctx,cs,el.textContent,4+wdt/2,4,14);
      });
      const root=new DOMMatrix(w.tEl);
      const xy=matrixQuad(rect(-wdt/2-4,3,wdt+8,h+8),root);
      cover(el);
      return [quad(texture(im),xy,unit,+cs.opacity)];
    }
    function marqueeCard(el,cs) {
      if (el.children.length!==2 || el.classList.contains('victory-marquee')) return null;
      const [a,b]=el.children;
      const W=640,H=116;
      const key=['marquee',a.textContent,b.textContent,a.style.fontSize,b.style.fontSize].join('|');
      const im=labelImage(key,W,H,ctx=>{
        const lines=[a,b].map(child=>[child,getComputedStyle(child)]);
        const heights=lines.map(([,style])=>px(style.lineHeight));
        let y=(H-heights[0]-heights[1]-4)/2;
        for (const [i,[child,style]] of lines.entries()) {
          cssText(ctx,style,child.textContent.toUpperCase(),W/2,y,heights[i]); y+=heights[i]+4;
        }
      });
      const [left,right]=el._glBand || [];
      if (left==null) return null;
      return artCard(el,cs,im,rect(left/W,0,(right-left)/W,1),[left,0,right-left,H]);
    }
    function posterCard(el,cs) {
      const im=el.querySelector('img'), ph=el.querySelector('.ph');
      if (!im || !ph || el.children.length!==2) return null;
      if (im.complete && im.naturalWidth && im.style.display!=='none') {
        const r=im.naturalWidth/im.naturalHeight, view=100/150;
        const w=Math.min(1,view/r), h=Math.min(1,r/view);
        const src=im.currentSrc || im.src;
        if (new URL(src,location.href).origin!==location.origin && !im.crossOrigin) return null;
        return artCard(el,cs,im,rect((1-w)/2,(1-h)/2,w,h));
      }
      const style=getComputedStyle(ph), title=ph.textContent;
      const image=labelImage('poster|'+title,100,150,ctx=>{
        ctx.fillStyle=cs.backgroundColor; ctx.fillRect(0,0,100,150);
        ctx.font=style.fontWeight+' '+style.fontSize+' '+style.fontFamily;
        const lines=[]; let line='';
        for (const word of title.trim().split(/\s+/)) {
          const next=line ? line+' '+word : word;
          if (line && ctx.measureText(next).width>88) { lines.push(line); line=word; } else line=next;
        }
        lines.push(line);
        const h=px(style.lineHeight);
        lines.forEach((value,i)=>cssText(ctx,style,value,50,(150-lines.length*h)/2+i*h,h));
      });
      return artCard(el,cs,image,unit);
    }

    const weatherPasses=new Map();
    const weatherUV=[[0,1],[1,1],[1,0],[0,0]];
    const weatherXY=rect(0,0,1920,1080);
    function makeWeatherPass(state) {
      // Keep exactly the legacy pixel coordinates and shader arithmetic. The
      // output texture has the native pass dimensions and lives on this GL context.
      const pr=gl.createProgram();
      const vs='#version 300 es\nvoid main(){ vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2); gl_Position=vec4(p*2.-1.,0.,1.); }';
      const fs='#version 300 es\n'+state.fs.replace('precision highp float;','precision highp float; out vec4 weatherColor;')
        .replaceAll('texture2D(','texture(').replaceAll('gl_FragColor','weatherColor');
      for (const [type,src] of [[gl.VERTEX_SHADER,vs],[gl.FRAGMENT_SHADER,fs]]) {
        const shader=gl.createShader(type); gl.shaderSource(shader,src); gl.compileShader(shader);
        if (!gl.getShaderParameter(shader,gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(shader));
        gl.attachShader(pr,shader); gl.deleteShader(shader);
      }
      gl.linkProgram(pr);
      if (!gl.getProgramParameter(pr,gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(pr));
      gl.useProgram(pr);
      const uniforms={};
      for (const name of ['uRes','uT','uMode','uGain','uV','uVid','uW','uS','uHL[0]']) uniforms[name]=gl.getUniformLocation(pr,name);
      gl.uniform2f(uniforms.uRes,1920,1080);
      const maps=[];
      let bytes=1920*1080*4;
      for (const [name,im] of Object.entries(state.texs)) {
        const handle=gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D,handle);
        gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB,gl.RGB,gl.UNSIGNED_BYTE,im);
        for (const [key,val] of [[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],
          [gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D,key,val);
        gl.uniform1i(gl.getUniformLocation(pr,name),maps.length);
        maps.push(handle); bytes+=(im.naturalWidth||im.width)*(im.naturalHeight||im.height)*3;
      }
      gl.uniform1i(uniforms.uV,3);
      const handle=gl.createTexture();
      gl.bindTexture(gl.TEXTURE_2D,handle);
      gl.texStorage2D(gl.TEXTURE_2D,1,gl.RGBA8,1920,1080);
      gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
      const fbo=gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER,fbo);
      gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,handle,0);
      if (gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE) throw Error('Weather framebuffer incomplete');
      return {pr,uniforms,maps,fbo,bytes,version:-1,tex:{handle,id:++serial}};
    }
    function weatherCard(state,opacity) {
      let pass=weatherPasses.get(state);
      if (!pass) { pass=makeWeatherPass(state); weatherPasses.set(state,pass); }
      const fg=state.fg?.readyState>=2 && texture(state.fg,state.videoVersion);
      if (state.version!==pass.version) {
        const {pr,uniforms:u,maps,fbo}=pass;
        gl.bindFramebuffer(gl.FRAMEBUFFER,fbo); gl.useProgram(pr); gl.bindVertexArray(null);
        gl.disable(gl.BLEND); gl.disable(gl.SCISSOR_TEST); gl.viewport(0,0,1920,1080);
        for (let i=0;i<maps.length;i++) { gl.activeTexture(gl.TEXTURE0+i); gl.bindTexture(gl.TEXTURE_2D,maps[i]); }
        if (u.uVid) {
          gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D,fg?.handle || emotes.tex);
          gl.uniform1f(u.uVid,fg ? 1 : 0); gl.uniform1f(u.uS,state.clock || 0);
          const wt=state.weights || [0,0,0,0]; gl.uniform4f(u.uW,wt[0],wt[1],wt[2],wt[3]);
          if (state.lamps) gl.uniform4fv(u['uHL[0]'],state.lamps);
        }
        gl.uniform1i(u.uMode,state.mode); gl.uniform1f(u.uGain,state.gain); gl.uniform1f(u.uT,state.time);
        gl.drawArrays(gl.TRIANGLES,0,3); calls++;
        gl.bindFramebuffer(gl.FRAMEBUFFER,null); gl.enable(gl.BLEND); gl.activeTexture(gl.TEXTURE0);
        pass.tex.id=++serial; pass.version=state.version;
      }
      return quad(pass.tex,weatherXY,weatherUV,opacity);
    }
    const mediaFrames=new WeakMap();
    function videoCard(el,cs) {
      if (el.readyState<2) return null;
      let clock=mediaFrames.get(el);
      if (!clock) {
        clock={n:0}; mediaFrames.set(el,clock);
        const next=()=>{ clock.n++; if (!failed) el.requestVideoFrameCallback(next); };
        el.requestVideoFrameCallback?.(next);
      }
      const version=el.requestVideoFrameCallback ? clock.n : el.getVideoPlaybackQuality().totalVideoFrames;
      return artCard(el,cs,el,unit,null,frozen ? -1 : version);
    }

    function streetMark(el,cs) {
      const cls=el.classList[0],w=px(cs.width),h=px(cs.height);
      const im=labelImage(cls,w,h,ctx=>{
        if (cls==='splash') {
          ctx.fillStyle=cs.borderTopColor;
          ctx.beginPath(); ctx.ellipse(w/2,h/2,w/2,h/2,0,0,Math.PI*2);
          ctx.ellipse(w/2,h/2,w/2-1,h/2-1,0,0,Math.PI*2); ctx.fill('evenodd');
        } else if (cls==='paper') {
          const g=ctx.createLinearGradient(0,0,0,h);
          g.addColorStop(0,'#d9d3c2');g.addColorStop(1,'#a9a393');
          ctx.fillStyle=g;ctx.fillRect(0,0,w,h);ctx.fillStyle='rgba(60,60,60,.35)';ctx.fillRect(0,h-2,w,2);
        } else {
          ctx.scale(w/2,h/2);
          const glow=ctx.createRadialGradient(1,1,0,1,1,1);
          const door=cls==='doorglow';
          glow.addColorStop(0,door?'rgba(255,196,120,.55)':'rgba(170,195,235,.32)');
          glow.addColorStop(door ? .55 : .7,door?'rgba(255,150,80,.18)':'rgba(120,150,200,.12)');
          glow.addColorStop(1,'transparent');ctx.fillStyle=glow;ctx.fillRect(0,0,2,2);
        }
      });
      return artCard(el,cs,im,unit);
    }

    // Rendered night-life overlays are all in the same early camera layer.
    // Keep an unconverted sticker or fallback drawing in its exact slot.
    function streetCards(el,cs) {
      if (el.classList.contains('items-j6') && document.body.classList.contains('lobby-items-ready')) {
        const stickers=[...el.querySelectorAll('.stk')].filter(s=>s.style.display!=='none');
        const key='j6|'+stickers.map(s=>s.textContent).join('|');
        const w=px(cs.width), h=px(cs.height);
        const im=labelImage(key,w,h,ctx=>{
          ctx.beginPath();
          for (const [i,[x,y]] of [[0,0],[47.2,0],[47.2,64],[22.3,64],[0,42.4]].entries()) {
            if (i===0) ctx.moveTo(x,y); else ctx.lineTo(x,y);
          }
          ctx.closePath(); ctx.clip();
          for (const sticker of stickers) {
            const st=getComputedStyle(sticker), m=elementMatrix(st);
            const sw=px(st.width)+(st.boxSizing==='border-box' ? 0 : px(st.paddingLeft)+px(st.paddingRight));
            const sh=px(st.height);
            ctx.save(); ctx.transform(m.a,m.b,m.c,m.d,m.e,m.f);
            ctx.fillStyle=st.backgroundColor; ctx.shadowColor='rgba(0,0,0,.5)';
            ctx.shadowOffsetY=.5; ctx.shadowBlur=1; ctx.fillRect(0,0,sw,sh);
            ctx.shadowColor='transparent'; cssText(ctx,st,sticker.textContent,sw/2,0,sh);
            ctx.restore();
          }
        });
        const q=artCard(el,cs,im,unit);
        return q && [q];
      }
      if (el.dataset.item) { const q=backgroundCard(el,cs); return q && [q]; }
      if (!el.classList.contains('artov')) return null;
      const m=elementMatrix(cs), result=[];
      for (const im of el.children) {
        const child=getComputedStyle(im);
        if (child.display==='none' || child.opacity==='0') continue;
        const q=artCard(im,child,im,unit);
        if (!q) return null;
        q.xy=matrixQuad(q.xy,m); q.opacity*=Number(cs.opacity); q.add=child.mixBlendMode==='plus-lighter';
        result.push(q);
      }
      return result;
    }
    function streetLayer(parent) {
      let batch=[],anchor=null,keys=[];
      const groups=[];
      for (const el of parent.children) {
        if (el.classList.contains('gl-lobby-output')) continue;
        const cs=getComputedStyle(el);
        if (cs.display==='none' || cs.opacity==='0') continue;
        const q=streetCards(el,cs);
        if (!q) {
          if (batch.length) groups.push({anchor,batch,keys});
          groups.push(null); anchor=null; batch=[]; keys=[];
        } else {
          anchor ||= el; batch.push(...q); keys.push(...q.map(cardKey)); cover(el);
        }
      }
      if (batch.length) groups.push({anchor,batch,keys});
      if (groups.every(Boolean)) return groups.flatMap(g=>g.batch);
      for (const g of groups) if (g) present(g.anchor,parent,g.anchor,g.batch,g.keys.join('|')+'@'+density);
      return null;
    }
    function gnomeCards(el,cs) {
      const body=el.querySelector('[data-item]'),box=el.querySelector('.sb-emote');
      if (!body || !box) return null;
      const q=backgroundCard(body,getComputedStyle(body)),info=emotes.info('NiceMeMe');
      if (!q || !info || info==='pending') return null;
      const m=elementMatrix(cs), f=emotes.frameOf(info,0,performance.now());
      const boxStyle=getComputedStyle(box), W=px(boxStyle.width), H=px(boxStyle.height);
      const xy=rect(-W*info.mx,-H*info.mt,W*(1+2*info.mx),H*(1+info.mt));
      q.xy=matrixQuad(q.xy,m);
      return [q,quad(atlas,matrixQuad(xy,m.multiply(elementMatrix(boxStyle))),rect(f.u0,f.v0,f.u1-f.u0,f.v1-f.v0))];
    }
    function layerCard(el,cs) {
      if (el.classList.contains('tvscr')) {
        const bell=getComputedStyle(el.firstElementChild), band=getComputedStyle(el.lastElementChild);
        const im=labelImage('news|'+el.className+'|'+bell.transform,96,72,ctx=>{
          const g=ctx.createLinearGradient(0,0,0,72);g.addColorStop(0,'#2a55b8');g.addColorStop(1,'#0d1f5c');
          ctx.fillStyle=g;ctx.fillRect(0,0,96,72);
          ctx.save(); const m=elementMatrix(bell); ctx.transform(m.a,m.b,m.c,m.d,m.e,m.f);
          cssText(ctx,bell,el.firstElementChild.textContent,px(bell.width)/2,0,30);ctx.restore();
          const dgg=getComputedStyle(el.children[1]);
          for (const [i,v] of ['DGG','NEWS'].entries()) cssText(ctx,dgg,v,90-ctx.measureText(v).width/2,6+i*12,12);
          ctx.fillStyle='#fff';ctx.fillRect(0,28,96,2);
          ctx.fillStyle=band.backgroundColor;ctx.fillRect(0,30,96,35);
          cssText(ctx,band,'BREAKING',48,33,15);cssText(ctx,band,'NEWS',48,48,15);
          ctx.fillStyle='rgba(0,0,0,.2)';for (let y=0;y<72;y+=3) ctx.fillRect(0,y,96,1);
        });
        return artCard(el,cs,im,unit);
      }
      if (el.id==='lifefx') return streetLayer(el);
      if (el.id==='hang' || el.id==='skyfx' || el.id==='fx') {
        // The packed lobby hides its original drawing helpers one at a time.
        // An empty, transparent container paints nothing at this depth.
        const empty=Array.from(el.children).every(child=>{
          const style=getComputedStyle(child);
          return style.display==='none' || style.opacity==='0';
        });
        return empty ? [] : null;
      }
      if (el.classList.contains('rendered-gnome')) return gnomeCards(el,cs);
      if (['paper','splash','wetprint','doorglow'].includes(el.classList[0])) return streetMark(el,cs);
      if (cs.mixBlendMode==='screen') return null;
      if (el._glDry) {
        const {im,x,y,w,h,mask}=el._glDry;
        const stencil=sourceImage(mask);
        if (!im.complete || !im.naturalWidth || !stencil.naturalWidth) return null;
        const image=labelImage('dry|'+im.currentSrc,w,h,ctx=>{
          ctx.drawImage(im,-x,-y,1920,1080);ctx.globalCompositeOperation='destination-in';ctx.drawImage(stencil,0,0,w,h);
        });
        return artCard(el,cs,image,unit);
      }
      if (el._glWeather) return weatherCard(el._glWeather,+cs.opacity);
      if (el.id==='rain' && el._glRain) return artCard(el,cs,el,unit,null,el._glVersion);
      if (el.tagName==='VIDEO' && (el.id==='loop' || el.id==='rainfg')) return videoCard(el,cs);
      if (el._glBand) return marqueeCard(el,cs);
      if (el.classList.contains('led')) return artCard(el,cs,el,unit,null,el._glVersion || 0);
      if (el.classList.contains('poster')) return posterCard(el,cs);
      if (el._glLoop) {
        const l=el._glLoop, {columns,w,h,frames}=l.p, rows=Math.ceil(frames/columns);
        if (l.frame<0) return null;
        const im=l.bmp || backgroundSource(el);
        const q=artCard(el,cs,im,rect((l.frame%columns)/columns,Math.floor(l.frame/columns)/rows,1/columns,1/rows));
        if (q) q.add=l.p.blend!=='source-over';
        return q;
      }
      if (el._glSource) {
        const q=artCard(el,cs,el._glSource,unit);
        if (q) q.add=true;
        return q;
      }
      if (el.classList.contains('frontdoor')) return glassCard(el,cs);
      if (el.dataset.item && el.tagName==='DIV' || el.classList.contains('sheet') || el.classList.contains('poll-render-layer')) return backgroundCard(el,cs);
      if (el.tagName==='IMG' && (el.classList.contains('wetsign') || el.classList.contains('veh') || el.classList.contains('item') || el.classList.contains('prop') ||
          (el.classList.contains('layer') && el!==plate))) {
        if (cs.transformStyle==='preserve-3d' || cs.clipPath!=='none' || el.classList.contains('items-fixture')) return null;
        return artCard(el,cs,el,unit);
      }
      if (el.classList.contains('pigeon')) {
        const bird=el.querySelector('[data-item="pigeon-fly"]');
        if (!bird) return null;
        const q=backgroundCard(bird,getComputedStyle(bird));
        if (q) q.xy=matrixQuad(q.xy,elementMatrix(cs));
        return q;
      }
      return null;
    }
    const plate=document.getElementById('bgimg');

    function pieceStyle(p,el,bodyClass,fade) {
      const st=el.style;
      if (el._glPulse) return getComputedStyle(el);
      const key=[bodyClass,el.className,el.hidden,st.display,st.opacity,st.visibility,fade].join('|');
      if (key!==p.styleKey) {
        const cs=getComputedStyle(el);
        p.styleKey=key;
        p.style={opacity:cs.opacity,visibility:cs.visibility,display:cs.display,mixBlendMode:cs.mixBlendMode};
      }
      return p.style;
    }

    let lastTransform, cameraMatrix;
    function draw(now, figures, scale) {
      if (failed) return;
      if (gl.isContextLost()) { disable(); return; }
      const start = performance.now(), counts = {roomCards:0,localBodies:0,emotes:0,liveCells:0,worldActors:0,nativeAnimated:0,items:0,placements:0,wallTops:0};
      // mountStage centers a scaled 1920x1080 stage. Read the transform the
      // director just wrote without forcing layout of the whole crowd.
      if (cam.style.transform!==lastTransform) {
        lastTransform=cam.style.transform;
        cameraMatrix=new DOMMatrix(lastTransform || undefined);
      }
      const k=scale*cameraMatrix.a;
      const view={left:(innerWidth-1920*scale)/2+scale*cameraMatrix.e,
        top:(innerHeight-1080*scale)/2+scale*cameraMatrix.f};
      if (!(k>0)) return;
      // Round up in quarter steps to avoid reallocating on every spring step.
      density = Math.ceil(Math.max(k,scale)*devicePixelRatio*4)/4;
      // Round the visible area out to tiles to reuse a pass across small pans.
      viewport = [Math.floor(-view.left/k/128)*128, Math.floor(-view.top/k/128)*128,
        Math.ceil((innerWidth-view.left)/k/128)*128, Math.ceil((innerHeight-view.top)/k/128)*128];
      screenBounds={x:-view.left/k,y:-view.top/k,w:innerWidth/k,h:innerHeight/k};
      const cameraKey = [density,...viewport].join();
      frame++;
      seen = new Set(); cards = calls = 0;
      for (const out of outputs.values()) out.active = false;
      emotes.flushMips();
      const actors = new Map(figures.map(w=>[w.el,w]));
      // #world has z-index:auto. Its positioned children and #cam's other
      // layers therefore participate in the SAME stacking context.
      const nodes = [];
      for (const el of cam.children) {
        if (el === world) nodes.push(...world.children); else nodes.push(el);
      }
      const order = nodes.filter(el=>!el.classList.contains('gl-lobby-output'))
        .map(el=>({el, z: Number(el.style.zIndex || getComputedStyle(el).zIndex)||0}));
      order.sort((a,b)=>a.z-b.z); // stable tree order breaks CSS depth ties
      const breaks = {}, retained = {}, specialActors={};
      let run = [], anchor = null, blend, zi;
      function flush(reason) {
        if (!run.length) return;
        if (frozen) breaks[reason] = (breaks[reason] || 0) + 1;
        present(anchor,anchor.parentNode,anchor,run,cameraKey,zi,blend,'',true);
        run=[]; anchor=null;
      }
      const bodyClass=document.body.className, fade=cam.style.getPropertyValue('--mqa');
      for (const {el,z} of order) {
        const p = pieces.get(el);
        if (el.id==='rain' && !el._glRain || el.id==='fx' && !el.children.length) continue;
        const cs=p ? pieceStyle(p,el,bodyClass,el.classList.contains('mqfade') ? fade : '') : getComputedStyle(el);
        if (cs.display==='none' || cs.opacity==='0' || cs.visibility==='hidden' && !el.children.length) continue;
        if (!p) {
          const layer=layerCard(el,cs);
          if (layer) {
            if (Array.isArray(layer) && !layer.length) continue;
            if (!anchor) { anchor=el; blend='normal'; zi=String(z); }
            for (const q of Array.isArray(layer) ? layer : [layer]) {
              q.add ||= cs.mixBlendMode==='plus-lighter';
              run.push(q);
            }
            cover(el);
            counts.roomCards++;
            continue;
          }
          const w = actors.get(el);
          const animated = w && animatedImage(w,now);
          if (animated) counts.nativeAnimated++;
          const body = w && worldActor(w,now,counts,animated);
          if (body) {
            if (!anchor) { anchor=el; blend='normal'; zi=String(z); }
            run.push(...body);
            const name=nameCard(w);
            if (!name) flush('walker name');
            else run.push(...name);
          } else {
            if (frozen) {
              const kind=w ? (body===false ? 'grouped actor' : 'special actor') : el.id || el.classList[0] || el.dataset.item || el.tagName;
              retained[kind]=(retained[kind] || 0)+1;
            }
            flush(w ? 'local actor' : el.id || el.classList[0] || el.tagName);
            // Unsupported CSS effects and unavailable assets keep the complete
            // native figure at its depth, including its shadow and accessories.
            if (w && body==null && frozen) {
              const kind=[w.el.className,w.em?.tagName,w.em?.firstElementChild?.classList[0],
                w.bod.children.length,!!w.rare,!!w.thru].join('/');
              specialActors[kind]=(specialActors[kind]||0)+1;
            }
          }
          continue;
        }
        const t = texture(p.im);
        if (!t || cs.display === 'none' || cs.visibility === 'hidden' || Number(cs.opacity) === 0) {
          flush('asset fallback'); reveal(el);
          continue;
        }
        if (!anchor) { anchor=el; blend='normal'; zi=String(z); }
        if (!p.cards || p.texture!==t || p.cardOpacity!==cs.opacity || p.cardBlend!==cs.mixBlendMode) {
          p.texture=t; p.cardOpacity=cs.opacity; p.cardBlend=cs.mixBlendMode;
          p.cards=p.shapes.map(shape=>{
            const q=quad(t,shape.xy,shape.uv,+cs.opacity); q.add=cs.mixBlendMode==='plus-lighter'; return q;
          });
        }
        run.push(...p.cards);
        cover(el);
        if (p.top) counts.wallTops++; else counts.placements++;
      }
      flush('end');
      paintDirty();
      for (const [owner,out] of outputs) {
        if (out.active) continue;
        out.canvas.remove();
        outputs.delete(owner);
      }
      for (const [el,state] of marked) {
        if (state.frame !== frame) {
          el.removeAttribute(state.attr);
          marked.delete(el);
        }
      }
      for (const [key,label] of lettering) if (frame-label.frame>180) lettering.delete(key);
      let bytes = 0;
      for (const [w,target] of bodies) {
        if (frame-target.frame>120) { gl.deleteFramebuffer(target.fbo); gl.deleteTexture(target.handle); bodies.delete(w); }
        else bytes+=target.w*target.h*4;
      }
      for (const pass of weatherPasses.values()) bytes+=pass.bytes;
      for (const [url,a] of animations) {
        if (a.frame===frame) bytes+=a.tex?.bytes || 0;
        else { releaseAnimation(a); animations.delete(url); }
      }
      // A blink or traffic step may hide an otherwise frequently used sheet.
      // Keep at most 32 MiB of idle image textures for half a second at 60 Hz.
      let idleBytes=0;
      for (const [key,t] of textures) {
        if (seen.has(key)) bytes+=t.bytes;
        else if (typeof key==='string' && frame-t.lastUsed<30 && idleBytes+t.bytes<=32*1048576) {
          idleBytes+=t.bytes; bytes+=t.bytes;
        } else { gl.deleteTexture(t.handle); textures.delete(key); }
      }
      const displayBytes = [...outputs.values()].reduce((s,o)=>s+(o===primary?0:o.canvas.width*o.canvas.height*4),0);
      if (frozen) for (const [owner,out] of outputs) {
        if (out.canvas.parentNode===world || out.canvas.parentNode===cam) continue;
        const reason='actor '+(owner.classList[0] || owner.tagName);
        breaks[reason]=(breaks[reason] || 0)+1;
      }
      stats = {frame,breaks,retained,specialActors,direct:!!primary,...counts,sprites:cards,drawCalls:calls,ms:performance.now()-start,
        textureMiB:(bytes + (4096**2*4*4/3))/1048576,bitmapMiB:displayBytes/1048576,
        scratchMiB:buffer.width*buffer.height*4/1048576, presenters:outputs.size, density, atlas:emotes.stats()};
    }
    return {draw,disable,loseContext:()=>gl.getExtension('WEBGL_lose_context')?.loseContext(),freeze:on=>{frozen=on;},stats:()=>({ready:!failed && !!stats.placements,...stats})};
  }
  // The roof beams, TV and menu items have their own rAF loop outside the
  // lobby clock. In A/B only, hold their outstanding callbacks on the same
  // frame. Keep the original request IDs cancellable while held.
  function comparisonClock() {
    const request = window.requestAnimationFrame.bind(window);
    const cancel = window.cancelAnimationFrame.bind(window);
    const held = new Map();
    let frozen = false;
    window.requestAnimationFrame = callback => {
      const id = request(t => {
        if (frozen) held.set(id,callback);
        else callback(t);
      });
      return id;
    };
    window.cancelAnimationFrame = id => { held.delete(id); cancel(id); };
    return on => {
      frozen = on;
      if (!on) request(t => {
        if (frozen) return;
        for (const [id,callback] of held) {
          held.delete(id);
          callback(t);
        }
      });
    };
  }
  window.GLLobby = {create,rect,comparisonClock};
})();
