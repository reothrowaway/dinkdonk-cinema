// Experimental lobby renderer. One GL context paints contiguous runs of the CSS
// paint order. Bitmap presenters let a retained HTML layer sit *between* runs.
// Only the changed runs are repainted. Actor-local presenters also preserve the
// browser's door clips, rare filters, street reflections and compound opacity.
(() => {
  'use strict';
  const rect = (x, y, w, h) => [[x,y], [x+w,y], [x+w,y+h], [x,y+h]];
  const unit = rect(0, 0, 1, 1);
  const px = parseFloat;
  const vertex = `#version 300 es
    in vec4 point;
    uniform vec4 bounds;
    out vec2 uv;
    void main() {
      vec2 p = (point.xy - bounds.xy) / bounds.zw;
      gl_Position = vec4(p * vec2(2., -2.) + vec2(-1., 1.), 0., 1.);
      uv = point.zw;
    }`;
  const fragment = `#version 300 es
    precision highp float;
    in vec2 uv;
    uniform sampler2D art;
    uniform float alpha;
    uniform vec3 gain;
    uniform vec3 lift;
    uniform bool shadow;
    uniform bool additive;
    out vec4 color;
    void main() {
      color = shadow ? vec4(0., 0., 0., .55 * max(0., 1. - length(2.*uv-1.))) : texture(art, uv);
      color.rgb = clamp(color.rgb*gain + lift*color.a, vec3(0.), vec3(color.a));
      color *= alpha;
      if (additive) color.a=0.;
    }`;

  function create(cam, world, pieces) {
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
    const bounds = loc('bounds'), alpha = loc('alpha'), shadow = loc('shadow');
    const additive = loc('additive');
    const gain = loc('gain'), lift = loc('lift');
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    const point = gl.getAttribLocation(program, 'point');
    gl.enableVertexAttribArray(point);
    gl.vertexAttribPointer(point, 4, gl.FLOAT, false, 0, 0);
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
      failed = true;
      stage.classList.remove('gl-lobby');
      for (const {canvas} of outputs.values()) canvas.remove();
      outputs.clear();
      for (const a of animations.values()) releaseAnimation(a);
      animations.clear();
    }
    buffer.addEventListener('webglcontextlost', disable);

    function texture(im, version = 0) {
      if (!im) return null;
      const image = im instanceof HTMLImageElement;
      const w = image ? im.naturalWidth : im.width, h = image ? im.naturalHeight : im.height;
      if ((image && !im.complete) || !w || !h || Math.max(w,h)>maxTexture) return null;
      const key = image ? im.currentSrc || im.src : im;
      let t = textures.get(key);
      if (!t || t.version !== version) {
        const handle = t?.handle || gl.createTexture();
        gl.bindTexture(gl.TEXTURE_2D, handle);
        gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, im);
        gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
        t = {handle, id:++serial, bytes:w*h*4, version};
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
    function paintDirty() {
      if (!dirty.length) return;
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
        for (const q of p.batch) {
          gl.bindTexture(gl.TEXTURE_2D, q.tex?.handle || emotes.tex);
          gl.uniform1i(shadow, !q.tex);
          gl.uniform1i(additive, !!q.add);
          gl.uniform3fv(gain, q.light?.gain || [1,1,1]);
          gl.uniform3fv(lift, q.light?.lift || [0,0,0]);
          gl.uniform1f(alpha, q.opacity);
          gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(q.xy.flatMap((point,i)=>[...point,...q.uv[i]])), gl.STREAM_DRAW);
          gl.drawArrays(gl.TRIANGLE_FAN,0,q.xy.length);
          calls++;
        }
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
    function worldActor(w, now, counts) {
      const box = w.em, sprite = box?.firstElementChild;
      if (!sprite?.classList.contains('emote') || w.out || w.rare || w.thru || w.wet ||
          w.el.children.length!==3 || !/^w(?: staff)?$/.test(w.el.className) ||
          (w.el.style.opacity && +w.el.style.opacity!==1) || w.bod.style.filter ||
          !w.tEl || !w.tBod || sprite.getAnimations().length || w.bod.getAnimations().length ||
          (box.style.transform && box.style.transform!=='scaleX(-1)')) return null;
      const items = [...w.bod.children].filter(el=>el!==box && !el.classList.contains('gl-lobby-output'));
      if (items.some(el=>el.tagName!=='IMG' || !el.classList.contains('item'))) return null;
      const info = emotes.info(w.emName);
      if (!info || info==='pending') return null;
      const cell = emotes.frameOf(info,0,now);
      const root = new DOMMatrix(w.tEl), body = root.multiply(new DOMMatrix(w.tBod));
      const transform = (corners,m)=>corners.map(([x,y])=>[m.a*x+m.c*y+m.e,m.b*x+m.d*y+m.f]);
      const W = px(box.style.width), H = px(box.style.height), sw = px(w.sh.style.width)||38, k=+w.shS;
      const shade = quad(null,transform(rect(-sw*k/2,-7*k,sw*k,14*k),root),unit,k);
      const uv = rect(cell.u0,cell.v0,cell.u1-cell.u0,cell.v1-cell.v0);
      const {mx,mt}=info;
      const card = quad(atlas,transform(rect(-W*(.5+mx),-H*(1+mt),W*(1+2*mx),H*(1+mt)),body),
        box.dataset.flip==='true' ? [uv[1],uv[0],uv[3],uv[2]] : uv);
      card.light = sceneLight(w.lt);
      const result = [shade,card];
      for (const im of items) {
        if (im.style.display==='none') continue;
        const tex = texture(im);
        if (!tex) return null;
        result.push(quad(tex,transform(rect(...['left','top','width','height'].map(k=>px(im.style[k]))),body)));
      }
      cover(w.sh);
      cover(w.ground);
      counts.emotes++;
      counts.worldActors++;
      counts.items += result.length-2;
      return result;
    }
    function sourceImage(url) {
      if (!sheets.has(url)) {
        const im = new Image();
        im.src = url;
        sheets.set(url,im);
      }
      return sheets.get(url);
    }

    // The shared probe samples a bare .emote. The lobby's wearable has extra
    // scoped :hover keyframes and --sb-k. Use its actual CSS cell, preserving
    // the live element's rotation, scale, transform-origin and pseudo-elements.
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

    function layerCard(el,cs) {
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
      const start = performance.now(), counts = {roomCards:0,emotes:0,liveCells:0,worldActors:0,nativeAnimated:0,items:0,placements:0,wallTops:0};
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
      const breaks = {};
      let run = [], keys = [], anchor = null, blend, zi;
      function flush(reason) {
        if (!run.length) return;
        if (frozen) breaks[reason] = (breaks[reason] || 0) + 1;
        present(anchor,anchor.parentNode,anchor,run,keys.join('|')+'@'+cameraKey,zi,blend);
        run=[]; keys=[]; anchor=null;
      }
      for (const {el,z} of order) {
        const p = pieces.get(el);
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
          const body = w && !animated && worldActor(w,now,counts);
          if (body) {
            if (!anchor) { anchor=el; blend='normal'; zi=String(z); }
            run.push(...body);
            for (const q of body) keys.push([q.tex?.id,q.uv[0],q.xy,q.opacity,w.lt].join());
            if (!w.staff && getComputedStyle(w.nm).opacity!=='0') flush('walker name');
          } else {
            flush(w ? 'local actor' : el.id || el.classList[0] || el.tagName);
            if (w) {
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
      let bytes = 0;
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
      stats = {frame,breaks,...counts,sprites:cards,drawCalls:calls,ms:performance.now()-start,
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
