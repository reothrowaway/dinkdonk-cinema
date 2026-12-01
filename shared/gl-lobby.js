// Experimental lobby renderer. One GL context paints contiguous runs of the CSS
// paint order. Bitmap presenters let a retained HTML layer sit *between* runs.
// Only the changed runs are repainted. Actor-local presenters also preserve the
// browser's door clips, rare filters, street reflections and compound opacity.
(() => {
  'use strict';
  const rect = (x, y, w, h) => [[x,y], [x+w,y], [x+w,y+h], [x,y+h]];
  const unit = rect(0, 0, 1, 1);
  const px = parseFloat;
  const slots = 8;
  const stride = 13;
  const vertex = `#version 300 es
    in vec4 point;
    in vec3 style;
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
      uv = point.zw; material=style; lightGain=gain; lightLift=lift;
    }`;
  const fragment = `#version 300 es
    precision highp float;
    in vec2 uv;
    flat in vec3 material;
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
      if (material.z<0.) color.rgb=.84*mix(vec3(dot(color.rgb,vec3(.213,.715,.072))),color.rgb,.9);
      if (material.z>0.) color.a=0.;
    }`;

  function create(cam, world, pieces, onFallback) {
    const buffer = new OffscreenCanvas(1, 1);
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
    for (const [name,n,offset] of [['point',4,0],['style',3,4],['gain',3,7],['lift',3,10]]) {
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
    const dirty = [];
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
      seen.add(key);
      return t;
    }

    // The points wind around the quad. A wall top uses stage-space plate UVs.
    function quad(tex, xy, uv = unit, opacity = 1) {
      return {tex, xy, uv, opacity};
    }
    function present(owner, parent, before, batch, key, z = '', blend = 'normal', className = '') {
      let out = outputs.get(owner);
      if (!out) {
        const canvas = document.createElement('canvas');
        canvas.setAttribute('aria-hidden','true');
        canvas.className = 'gl-lobby-output ' + className;
        const ctx = canvas.getContext('2d');
        if (!ctx) throw Error('bitmap presenter unavailable');
        out = {canvas, ctx};
        outputs.set(owner, out);
      }
      const {canvas,ctx} = out;
      out.active = true;
      const classes = 'gl-lobby-output ' + className;
      if (canvas.className !== classes) canvas.className = classes;
      if (canvas.parentNode !== parent || canvas.nextSibling !== before) parent.insertBefore(canvas, before);
      canvas.style.zIndex = z;
      canvas.style.mixBlendMode = blend;
      cards += batch.length;
      if (out.key === key) return canvas;
      const pts = batch.flatMap(q => q.xy);
      let x = Math.floor(Math.min(...pts.map(p=>p[0]))), y = Math.floor(Math.min(...pts.map(p=>p[1])));
      let right = Math.ceil(Math.max(...pts.map(p=>p[0]))), bottom = Math.ceil(Math.max(...pts.map(p=>p[1])));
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
      Object.assign(canvas.style, {left:x+'px', top:y+'px', width:w+'px', height:h+'px'});
      const width = Math.ceil(w*density), height = Math.ceil(h*density);
      dirty.push({canvas,ctx,batch,x,y,w,h,width,height});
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
          vertices[n++]=g[0]; vertices[n++]=g[1]; vertices[n++]=g[2];
          vertices[n++]=l[0]; vertices[n++]=l[1]; vertices[n++]=l[2];
        }
      }
      submit();
      gl.activeTexture(gl.TEXTURE0);
    }
    function paintDirty() {
      if (!dirty.length) return;
      gl.useProgram(program); gl.bindVertexArray(roomVao); gl.bindBuffer(gl.ARRAY_BUFFER,roomBuffer);
      for (let i=0;i<slots;i++) { gl.activeTexture(gl.TEXTURE0+i); gl.bindTexture(gl.TEXTURE_2D,emotes.tex); }
      gl.activeTexture(gl.TEXTURE0);
      const extent = key => Math.ceil(Math.max(2048,...dirty.map(p=>p[key]))/256)*256;
      const W = extent('width'), H = extent('height');
      if (Math.max(W,H)>maxTexture) throw Error('Projected viewport exceeds the GL texture limit');
      if (buffer.width !== W) buffer.width=W;
      if (buffer.height !== H) buffer.height=H;
      dirty.sort((a,b)=>b.height-a.height);
      let x=0, y=0, row=0;
      const page=[];
      function submit() {
        const bitmap=buffer.transferToImageBitmap();
        for (const p of page) {
          if (p.canvas.width!==p.width) p.canvas.width=p.width;
          if (p.canvas.height!==p.height) p.canvas.height=p.height;
          p.ctx.globalCompositeOperation='copy';
          p.ctx.drawImage(bitmap,p.sx,p.sy,p.width,p.height,0,0,p.width,p.height);
        }
        bitmap.close();
        page.length=0;
        x=y=row=0;
      }
      for (const p of dirty) {
        if (x+p.width>W) { x=0; y+=row; row=0; }
        if (y+p.height>H) submit();
        if (!page.length) {
          gl.disable(gl.SCISSOR_TEST);
          gl.clearColor(0,0,0,0);
          gl.clear(gl.COLOR_BUFFER_BIT);
        }
        p.sx=x;
        p.sy=y;
        gl.viewport(x,H-y-p.height,p.width,p.height);
        gl.enable(gl.SCISSOR_TEST);
        gl.scissor(x,H-y-p.height,p.width,p.height);
        gl.uniform4f(bounds,p.x,p.y,p.w,p.h);
        drawBatch(p);
        page.push(p);
        x+=p.width;
        row=Math.max(row,p.height);
      }
      submit();
      dirty.length=0;
    }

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
    function bodyCards(w,now,animated) {
      const box=w.em, sprite=box?.firstElementChild;
      if (!box || w.rare || box.children.length!==1 || !sprite?.classList.contains('emote')) return null;
      const parts=[];
      for (const el of w.bod.children) {
        if (el.classList.contains('gl-lobby-output')) continue;
        const cs=getComputedStyle(el);
        if (cs.display==='none' || cs.visibility==='hidden' || cs.opacity==='0') continue;
        let q;
        if (el===box) {
          if (animated || sprite.getAnimations().length) {
            q=liveCell(w,sprite,animated,true);
            if (!q) return null;
            q.xy=matrixQuad(q.xy,elementMatrix(cs));
          } else {
            const info=emotes.info(w.emName);
            if (!info || info==='pending') return null;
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
    const cardKey=q=>[q.tex?.id,q.xy,q.uv,q.opacity,q.light?.gain,q.light?.lift,q.night].join();
    function worldActor(w,now,counts,animated) {
      if (!w.tEl || !w.tBod || w.el.children.length!==3 || !/^w(?: (?:out|staff))*$/.test(w.el.className)) return null;
      const parts=bodyCards(w,now,animated);
      if (!parts) return null;
      const root=new DOMMatrix(w.tEl), body=root.multiply(new DOMMatrix(w.tBod));
      if (w.thru || w.wet || w.bod.style.filter || w.bod.getAnimations().length ||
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
      for (const q of parts) q.xy=matrixQuad(q.xy,body);
      const sw=px(w.sh.style.width)||38, k=+w.shS;
      parts.unshift(quad(null,matrixQuad(rect(-sw*k/2,-7*k,sw*k,14*k),root),unit,k));
      cover(w.sh); cover(w.ground);
      counts.emotes++; counts.worldActors++; counts.items+=parts.length-2;
      return parts;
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
    function liveCell(w, sprite, animated, asCard = false) {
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
      if (asCard) {
        if (cs.filter!=='none' || cs.rotate!=='none' || cs.scale!=='none' || cs.translate!=='none') return null;
        for (const pseudo of ['::before','::after']) {
          const ps=getComputedStyle(sprite,pseudo);
          if (ps.display!=='none' && !['normal','none'].includes(ps.content)) return null;
        }
        return quad(t,matrixQuad(xy,elementMatrix(cs)),uv,+cs.opacity);
      }
      const baseDensity = density;
      const matrix = cs.transform==='none' ? null : new DOMMatrix(cs.transform);
      if (matrix) density *= Math.max(1,Math.hypot(matrix.a,matrix.b),Math.hypot(matrix.c,matrix.d));
      present(sprite,sprite,null,[quad(t,xy,uv)],[t.id,x,y,bw,bh,W,H,density].join());
      density = baseDensity;
      mark(sprite,'data-gl-cell');
      return true;
    }

    function actor(w, now, counts, animated) {
      if (!w.el.isConnected || w.gone) return;
      const sw = px(w.sh.style.width) || 38;
      present(w.sh, w.sh, null, [quad(null,rect(0,0,sw,14))], [sw,density].join());
      mark(w.sh,'data-gl-fill');
      const box = w.em, sprite = box?.firstElementChild;
      // Conditional CSS cells and native-image failures keep their original
      // box until the exact replacement is available.
      if (box?.tagName==='IMG' && w.emName==='cpMOP') {
        const info=emotes.info(w.emName);
        if (box.complete && box.naturalWidth && info && info!=='pending') {
          const W=px(box.style.width), H=px(box.style.height);
          const f=emotes.frameOf(info,0,now), uv=rect(f.u0,f.v0,f.u1-f.u0,f.v1-f.v0);
          const xy=rect(px(box.style.left)-W*info.mx,-H*(1+info.mt),W*(1+2*info.mx),H*(1+info.mt));
          const mirrored=box.dataset.flip==='true' ? [uv[1],uv[0],uv[3],uv[2]] : uv;
          present(box,box.parentNode,box,[quad(atlas,xy,mirrored)],[f.u0,f.v0,mirrored[0],W,H,density].join(),'','normal','em');
          cover(box);
          counts.emotes++;
        }
      } else if (sprite?.classList.contains('emote') && (animated || w.rare || sprite.getAnimations().length)) {
        reveal(sprite);
        if (liveCell(w,sprite,animated)) { counts.emotes++; counts.liveCells++; }
        else sprite.removeAttribute('data-gl-cell');
      } else if (sprite?.classList.contains('emote')) {
        sprite.removeAttribute('data-gl-cell');
        const info = emotes.info(w.emName);
        if (info && info !== 'pending') {
          const W = px(box.style.width), H = px(box.style.height);
          const animation = sprite.getAnimations()[0];
          const f = emotes.frameOf(info, 0, Number(animation?.currentTime ?? now));
          const xy = rect(-W*info.mx, -H*info.mt, W*(1+2*info.mx), H*(1+info.mt));
          const uv = rect(f.u0, f.v0, f.u1-f.u0, f.v1-f.v0);
          present(box,box,null,[quad(atlas,xy,uv)],[f.u0,f.v0,W,H,density].join());
          cover(sprite);
          counts.emotes++;
        }
      }
      for (const im of [w.carry,w.stub,w.cap,w.umb,w.fold?.el]) {
        if (!im?.isConnected) continue;
        const image = im.tagName === 'IMG';
        let src = im, uv = unit;
        if (!image) {
          const url = /^url\(["']?(.*?)["']?\)$/.exec(im.style.backgroundImage)?.[1];
          if (!url) continue;
          src = sourceImage(url);
          const [bw,bh] = im.style.backgroundSize.split(' ').map(px);
          const [bx,by] = im.style.backgroundPosition.split(' ').map(px);
          uv = rect(-(bx||0)/bw, -(by||0)/bh, px(im.style.width)/bw, px(im.style.height)/bh);
        }
        const t = texture(src);
        if (!t) { reveal(im); im.removeAttribute('data-gl-fill'); continue; }
        const W = px(im.style.width), H = px(im.style.height);
        if (!(W>0 && H>0)) continue;
        const x = image ? px(im.style.left)||0 : 0, y = image ? px(im.style.top)||0 : 0;
        const output = present(im,image?im.parentNode:im,image?im:null,[quad(t,rect(x,y,W,H),uv)],
          [t.id,uv[0],x,y,W,H,density].join(), im.style.zIndex,'normal',image?im.className:'');
        if (image) {
          // Keep the original in place for item/umbrella state and density swaps.
          for (const prop of ['display','visibility','opacity','transform','transformOrigin']) output.style[prop]=im.style[prop];
          cover(im);
        } else mark(im,'data-gl-fill');
        counts.items++;
      }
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
      const W=px(cs.width), H=px(cs.height);
      if (!(W>0 && H>0)) return null;
      const clip=crop || [0,0,W,H];
      const key=[W,H,cs.left,cs.top,cs.marginLeft,cs.marginTop,cs.transform,cs.transformOrigin,...clip].join();
      let geom=geomCache.get(el);
      if (geom?.key!==key) {
        geom={key,xy:matrixQuad(rect(...clip),elementMatrix(cs))};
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
      return artCard(el,cs,el,unit,null,version);
    }

    function layerCard(el,cs) {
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
      if (el.dataset.item && el.tagName==='DIV' || el.classList.contains('sheet')) return backgroundCard(el,cs);
      if (el.tagName==='IMG' && (el.classList.contains('veh') || el.classList.contains('item') || el.classList.contains('prop') ||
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

    function draw(now, figures, scale) {
      if (failed) return;
      const start = performance.now(), counts = {roomCards:0,localBodies:0,emotes:0,liveCells:0,worldActors:0,nativeAnimated:0,items:0,placements:0,wallTops:0};
      const view = cam.getBoundingClientRect(), k = view.width / 1920;
      if (!(k>0)) return;
      // Round up in quarter steps to avoid reallocating on every spring step.
      density = Math.ceil(Math.max(k,scale)*devicePixelRatio*4)/4;
      // Round the visible area out to tiles to reuse a pass across small pans.
      viewport = [Math.floor(-view.left/k/128)*128, Math.floor(-view.top/k/128)*128,
        Math.ceil((innerWidth-view.left)/k/128)*128, Math.ceil((innerHeight-view.top)/k/128)*128];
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
      const breaks = {}, retained = {};
      let run = [], keys = [], anchor = null, blend, zi;
      function flush(reason) {
        if (!run.length) return;
        if (frozen) breaks[reason] = (breaks[reason] || 0) + 1;
        present(anchor,anchor.parentNode,anchor,run,keys.join('|')+'@'+cameraKey,zi,blend);
        run=[]; keys=[]; anchor=null;
      }
      for (const {el,z} of order) {
        const p = pieces.get(el);
        if (el.id==='rain' && !el._glRain) continue;
        const cs = getComputedStyle(el);
        if (cs.display==='none' || cs.opacity==='0' || cs.visibility==='hidden' && !el.children.length) continue;
        if (!p) {
          const layer=layerCard(el,cs);
          if (layer) {
            layer.add ||= cs.mixBlendMode==='plus-lighter';
            if (!anchor) { anchor=el; blend='normal'; zi=String(z); }
            run.push(layer);
            keys.push([layer.tex.id,layer.xy,layer.uv,layer.opacity,layer.add].join());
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
            for (const q of body) keys.push(cardKey(q));
            const name=nameCard(w);
            if (!name) flush('walker name');
            else for (const q of name) { run.push(q); keys.push([q.tex.id,q.xy,q.opacity].join()); }
          } else {
            if (frozen) {
              const kind=w ? (body===false ? 'grouped actor' : 'special actor') : el.id || el.classList[0] || el.dataset.item || el.tagName;
              retained[kind]=(retained[kind] || 0)+1;
            }
            flush(w ? 'local actor' : el.id || el.classList[0] || el.tagName);
            if (w && body!==false) {
              const worldDensity = density;
              if (w.tEl && w.tBod) {
                const matrix = new DOMMatrix(w.tEl).multiply(new DOMMatrix(w.tBod));
                density *= Math.max(1,Math.hypot(matrix.a,matrix.b),Math.hypot(matrix.c,matrix.d));
              }
              actor(w,now,counts,animated);
              density = worldDensity;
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
        for (const shape of p.shapes) {
          const q=quad(t,shape.xy,shape.uv,Number(cs.opacity));
          q.add=cs.mixBlendMode==='plus-lighter';
          run.push(q);
        }
        keys.push([p.id,t.id,cs.opacity,cs.mixBlendMode].join());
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
      for (const pass of weatherPasses.values()) bytes+=pass.bytes;
      for (const [url,a] of animations) {
        if (a.frame===frame) bytes+=a.tex?.bytes || 0;
        else { releaseAnimation(a); animations.delete(url); }
      }
      for (const [key,t] of textures) {
        if (seen.has(key)) bytes+=t.bytes;
        else { gl.deleteTexture(t.handle); textures.delete(key); }
      }
      const displayBytes = [...outputs.values()].reduce((s,o)=>s+o.canvas.width*o.canvas.height*4,0);
      if (frozen) for (const [owner,out] of outputs) {
        if (out.canvas.parentNode===world || out.canvas.parentNode===cam) continue;
        const reason='actor '+(owner.classList[0] || owner.tagName);
        breaks[reason]=(breaks[reason] || 0)+1;
      }
      stats = {frame,breaks,retained,...counts,sprites:cards,drawCalls:calls,ms:performance.now()-start,
        textureMiB:(bytes + (4096**2*4*4/3))/1048576,bitmapMiB:displayBytes/1048576,
        scratchMiB:buffer.width*buffer.height*4/1048576, presenters:outputs.size, density, atlas:emotes.stats()};
    }
    return {draw,disable,freeze:on=>{frozen=on;},stats:()=>({ready:!failed && !!stats.placements,...stats})};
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
