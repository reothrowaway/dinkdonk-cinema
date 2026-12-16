/* WebGL rooms (experimental, 1 Dec 2026; roxy3d/WEBGL-ROOMS-PLAN.md): one WebGL2 canvas draws a pre-rendered room
 * and everyone in it, in place of the page's background <img>s, its depth-slice pieces and their dim twins, and the
 * chatters' bodies.
 *
 *   const room = GLRoom.create(stageEl, { scale: () => SB stage scale });
 *   await room.load({ lit, dim, depth, depth2 })   // URLs; depth(2) = roxy3d/tools/room-depth.mjs output (z_index + alpha)
 *   room.draw({ cam: { x, y, z }, fade, sprites, hole })   // once per page frame; hole = the screen's 4 corners in keyed OBS
 *
 * Coordinates are the page's: stage px of the 1920 x 1080 layout; the camera is the page's own (#cam's
 * translate(960 - x*z, 540 - y*z) scale(z)). The canvas is sized to the pixels it covers (stage scale x
 * devicePixelRatio) and the camera is applied here, so a close-up samples the 2x textures directly (rule 3).
 *
 * The plate: lit and dim pictures mixed by `fade` (the lights). Occlusion: the depth map holds, per pixel, the
 * z_index of the nearest pre-rendered slice and its alpha; the page draws a slice piece over a chatter whose z is
 * lower (cullPieces: piece.z > walker z), and since every slice's pixels are the plate's own pixels (checked by
 * room-depth.mjs --check: 0 of 3.9 M differ at 2x), covering a sprite there = letting the plate show through by the
 * slice's alpha. Same result as the DOM's piece over walker over plate.
 *
 * A sprite: { quad: [[x, y] x 4] (TL, TR, BL, BR in stage px), uv: { u0, v0, u1, v1 } (atlas, flip by swapping),
 *   z (z_index), alpha, bright (brightness multiplier), local: [[lx, ly] x 4] + clip: [edge, slope, cx] (hidden where
 *   ly > edge + slope * (lx - cx): the seated backrest cut, in the emote's own px; omit for none), kind: 0 atlas |
 *   1 contact shadow (soft ellipse) }. Drawn in array order (the caller sorts by z like the page's z-index).
 */
(() => {
  'use strict';
  const VS_FULL = `#version 300 es
    in vec2 aPos; void main() { gl_Position = vec4(aPos, 0.0, 1.0); }`;
  const STAGE = `
    uniform vec3 uCam; uniform vec2 uCanvas;
    vec2 stageAt(vec2 frag) { vec2 s = vec2(frag.x, uCanvas.y - frag.y) / uCanvas * vec2(1920.0, 1080.0);
      return (s - vec2(960.0, 540.0)) / uCam.z + uCam.xy; }`;
  const FS_PLATE = `#version 300 es
    precision highp float; out vec4 o;
    uniform sampler2D uLit, uDim; uniform float uFade; uniform vec2 uHole[4]; uniform float uHoleOn;
    ${STAGE}
    float side(vec2 a, vec2 b, vec2 p) { vec2 e = b - a, d = p - a; return e.x * d.y - e.y * d.x; }
    void main() {
      vec2 s = stageAt(gl_FragCoord.xy);
      if (uHoleOn > 0.5) {   // keyed OBS: the film shows through the screen (the page's film-aperture clip-path on #bg)
        float a = side(uHole[0], uHole[1], s), b = side(uHole[1], uHole[2], s), c = side(uHole[2], uHole[3], s), d = side(uHole[3], uHole[0], s);
        if ((a >= 0.0 && b >= 0.0 && c >= 0.0 && d >= 0.0) || (a <= 0.0 && b <= 0.0 && c <= 0.0 && d <= 0.0)) { o = vec4(0.0); return; }
      }
      vec2 uv = s / vec2(1920.0, 1080.0);
      vec3 c = mix(texture(uLit, uv).rgb, texture(uDim, uv).rgb, uFade);
      o = vec4(c, 1.0);
    }`;
  const VS_SPRITE = `#version 300 es
    in vec2 aPos; in vec2 aUv; in vec2 aLocal; in vec4 aMisc; in vec3 aClip; in vec2 aExtra;
    uniform vec3 uCam;
    out vec2 vUv; out vec2 vLocal; flat out vec4 vMisc; flat out vec3 vClip; flat out vec2 vExtra;
    void main() {
      vec2 s = (aPos - uCam.xy) * uCam.z + vec2(960.0, 540.0);
      gl_Position = vec4(s.x / 960.0 - 1.0, 1.0 - s.y / 540.0, 0.0, 1.0);
      vUv = aUv; vLocal = aLocal; vMisc = aMisc; vClip = aClip; vExtra = aExtra;
    }`;
  // vMisc: z_index, alpha, brightness, kind
  const FS_SPRITE = `#version 300 es
    precision highp float; out vec4 o;
    uniform sampler2D uAtlas; uniform highp usampler2D uDepth, uDepth2; uniform vec2 uDepthSize;
    uniform sampler2D uCut; uniform vec4 uCutRect; uniform float uCutOn;
    in vec2 vUv; in vec2 vLocal; flat in vec4 vMisc; flat in vec3 vClip; flat in vec2 vExtra;
    ${STAGE}
    void main() {
      vec4 c;
      if (vMisc.w > 1.5 && vMisc.w < 2.5) {   // a lit/dark tile pair (the item sheets' two rows), mixed by the house level: plus-lighter of
        // lit x (1 - h) and dark x h inside the tile, as the page's .aud-up / .aud-down
        if (vLocal.y > vClip.x + vClip.y * (vLocal.x - vClip.z)) discard;
        c = texture(uAtlas, vUv) * (1.0 - vExtra.y) + texture(uAtlas, vUv + vec2(0.0, vExtra.x)) * vExtra.y;
        c.rgb *= vMisc.z;
      } else if (vMisc.w > 2.5) {   // procedural glows, vUv 0..1 over their box
        float r = length(vUv * 2.0 - 1.0);
        bool gold = vMisc.w < 3.5 || (vMisc.w > 4.5 && vMisc.w < 5.5);
        if (vMisc.w < 4.5) {   // aura: radial-gradient(closest-side, c0, c1 50%, c2 0) (the page's .w .aura)
          vec4 c0 = gold ? vec4(1.0, 0.839, 0.353, 0.5) : vec4(0.784, 0.549, 1.0, 0.5);
          vec4 c1 = gold ? vec4(1.0, 0.745, 0.196, 0.34) : vec4(0.627, 0.353, 0.941, 0.34);
          vec4 c2 = gold ? vec4(1.0, 0.667, 0.118, 0.0) : vec4(0.549, 0.235, 0.902, 0.0);
          vec4 s = r < 0.5 ? mix(c0, c1, r / 0.5) : mix(c1, c2, clamp((r - 0.5) / 0.5, 0.0, 1.0));
          c = vec4(s.rgb * s.a, s.a);
        } else {   // sparkle: a 4 px dot with a 5 px glow (box-shadow 0 0 5px 2px), vUv over a 14 px box
          vec3 core = gold ? vec3(1.0, 0.984, 0.878) : vec3(0.965, 0.925, 1.0);
          vec3 glow = gold ? vec3(1.0, 0.863, 0.431) : vec3(0.784, 0.588, 1.0);
          float d = r * 7.0;   // px from the centre
          float a = d < 2.0 ? 1.0 : 0.9 * exp(-pow(max(d - 2.0, 0.0) / 2.5, 2.0));
          vec3 col = d < 2.0 ? core : glow;
          c = vec4(col * a, a);
        }
      } else if (vMisc.w > 0.5) {   // contact shadow: radial-gradient(closest-side, rgba(0,0,0,.5), transparent)
        float r = length(vUv * 2.0 - 1.0);
        c = vec4(0.0, 0.0, 0.0, 0.5 * clamp(1.0 - r, 0.0, 1.0));
      } else {
        if (vLocal.y > vClip.x + vClip.y * (vLocal.x - vClip.z)) discard;
        c = texture(uAtlas, vUv);
        c.rgb *= vMisc.z;
      }
      vec2 p = stageAt(gl_FragCoord.xy);
      ivec2 t = clamp(ivec2(p * uDepthSize / vec2(1920.0, 1080.0)), ivec2(0), ivec2(uDepthSize) - 1);
      uvec4 d = texelFetch(uDepth, t, 0), d2 = texelFetch(uDepth2, t, 0);
      float roomZ = float(d.r * 256u + d.g), roomZ2 = float(d2.r * 256u + d2.g);
      // the nearest slice, and every other slice under this pixel (depth2: a soft edge over a farther slice, 2 Dec)
      float cover = 1.0 - (1.0 - (roomZ > vMisc.x ? float(d.b) / 255.0 : 0.0)) * (1.0 - (roomZ2 > vMisc.x ? float(d2.b) / 255.0 : 0.0));
      // a moving door: the closed door's pixels are cut out of the static slices (the page's doorCutout mask)
      if (uCutOn > 0.5 && cover > 0.0) {
        vec2 q = (p - uCutRect.xy) / uCutRect.zw;
        if (all(greaterThanEqual(q, vec2(0.0))) && all(lessThan(q, vec2(1.0)))) cover *= 1.0 - texture(uCut, q).a;
      }
      float k = vMisc.y * (1.0 - cover);
      if (c.a * k < 0.002) discard;
      o = c * k;
    }`;
  const FLOATS = 2 + 2 + 2 + 4 + 3 + 2;   // aPos, aUv, aLocal, aMisc, aClip, aExtra
  const NOCLIP = [1e9, 0, 0];

  function create(stage, { scale = () => 1, before = null, zIndex = 0 } = {}) {
    const canvas = document.createElement('canvas');
    canvas.id = 'glroom';
    canvas.style.cssText = `position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none;z-index:${zIndex}`;
    stage.insertBefore(canvas, before || stage.firstChild);
    const gl = canvas.getContext('webgl2', { premultipliedAlpha: true, alpha: true, antialias: false, depth: false, stencil: false });
    if (!gl) throw new Error('no WebGL2');
    gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
    const compile = (vs, fs) => {
      const p = gl.createProgram();
      for (const [type, src] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) {
        const s = gl.createShader(type);
        gl.shaderSource(s, src); gl.compileShader(s);
        if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s));
        gl.attachShader(p, s);
      }
      gl.linkProgram(p);
      if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
      p.loc = {};
      const n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS);
      for (let i = 0; i < n; i++) { const u = gl.getActiveUniform(p, i); p.loc[u.name] = gl.getUniformLocation(p, u.name); }
      return p;
    };
    const plateProg = compile(VS_FULL, FS_PLATE), spriteProg = compile(VS_SPRITE, FS_SPRITE);
    const fullBuf = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, fullBuf);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
    const plateVao = gl.createVertexArray();
    gl.bindVertexArray(plateVao);
    const aPos0 = gl.getAttribLocation(plateProg, 'aPos');
    gl.enableVertexAttribArray(aPos0);
    gl.vertexAttribPointer(aPos0, 2, gl.FLOAT, false, 0, 0);
    const spriteBuf = gl.createBuffer();
    const spriteVao = gl.createVertexArray();
    gl.bindVertexArray(spriteVao);
    gl.bindBuffer(gl.ARRAY_BUFFER, spriteBuf);
    let off = 0;
    for (const [name, n] of [['aPos', 2], ['aUv', 2], ['aLocal', 2], ['aMisc', 4], ['aClip', 3], ['aExtra', 2]]) {
      const loc = gl.getAttribLocation(spriteProg, name);
      if (loc >= 0) { gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, n, gl.FLOAT, false, FLOATS * 4, off * 4); }
      off += n;
    }
    gl.bindVertexArray(null);
    const emotes = window.GLEmotes.create(gl, { cellH: 128, tag: 'glroom', retainPoses: true });
    // auditorium.glTile applies 1.5 / 4096 on each edge. Keep its 1.5 texel
    // inset even when the pose cache uses the larger texture.
    const insetDelta = 1.5 / 4096 - 1.5 / (emotes.side || 4096);

    const tex = (filter, mip) => {
      const t = gl.createTexture();
      gl.bindTexture(gl.TEXTURE_2D, t);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, mip ? gl.LINEAR_MIPMAP_LINEAR : filter);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, filter);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
      return t;
    };
    const T = { lit: tex(gl.LINEAR, true), dim: tex(gl.LINEAR, true), depth: tex(gl.NEAREST, false), depth2: tex(gl.NEAREST, false) };
    let ready = false, depthSize = [1920, 1080];
    const bitmap = (url) => fetch(url).then((r) => { if (!r.ok) throw new Error(`${url}: ${r.status}`); return r.blob(); })
      .then((b) => createImageBitmap(b, { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }));
    async function load({ lit, dim, depth, depth2 }) {
      const [bl, bd, bz, bz2] = await Promise.all([bitmap(lit), dim ? bitmap(dim) : null, bitmap(depth), depth2 ? bitmap(depth2).catch(() => null) : null]);   // (an older room has no depth2)
      try {
        gl.bindTexture(gl.TEXTURE_2D, T.lit);
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, bl);
        gl.generateMipmap(gl.TEXTURE_2D);
        gl.bindTexture(gl.TEXTURE_2D, T.dim);
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, bd || bl);
        gl.generateMipmap(gl.TEXTURE_2D);
        // the depth maps as integers (R = z_index high byte, G = low byte, B = alpha): no filtering, no rounding
        const c = new OffscreenCanvas(bz.width, bz.height), cx = c.getContext('2d', { willReadFrequently: true });
        const upload = (t, b) => {
          let px = new Uint8Array(4);   // (no depth2: nothing else covers)
          if (b) { cx.clearRect(0, 0, c.width, c.height); cx.drawImage(b, 0, 0); px = new Uint8Array(cx.getImageData(0, 0, b.width, b.height).data.buffer); }
          gl.bindTexture(gl.TEXTURE_2D, t);
          gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8UI, b ? b.width : 1, b ? b.height : 1, 0, gl.RGBA_INTEGER, gl.UNSIGNED_BYTE, px);
        };
        gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
        upload(T.depth, bz);
        upload(T.depth2, bz2 && bz2.width === bz.width && bz2.height === bz.height ? bz2 : null);
        gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4);
        depthSize = [bz.width, bz.height];
      } finally { for (const b of [bl, bd, bz, bz2]) b?.close?.(); }
      ready = true;
    }
    // pictures a sprite can draw from instead of the emote atlas (sprite.tex): loaded once per URL, mipmapped
    const textures = new Map();
    function texture(url) {
      let e = textures.get(url);
      if (e) return e;
      e = { url, tex: null, w: 0, h: 0, ready: false, failed: false };
      textures.set(url, e);
      // (premultiplied like the atlas: the sprite shader and the blend expect it; ImageBitmaps ignore UNPACK_PREMULTIPLY)
      fetch(url).then((r) => { if (!r.ok) throw new Error(`${url}: ${r.status}`); return r.blob(); })
        .then((bl) => createImageBitmap(bl, { premultiplyAlpha: 'premultiply', colorSpaceConversion: 'none' })).then((b) => {
        e.tex = tex(gl.LINEAR, true);
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, b);
        gl.generateMipmap(gl.TEXTURE_2D);
        e.w = b.width; e.h = b.height; b.close(); e.ready = true;
      }).catch(() => { e.failed = true; });
      return e;
    }
    function resize() {
      const k = Math.max(0.25, scale() * (devicePixelRatio || 1));
      const w = Math.round(1920 * k), h = Math.round(1080 * k);
      if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; }
    }
    let data = new Float32Array(FLOATS * 6 * 512);
    const stats = { sprites: 0, ms: 0 };
    function draw({ cam, fade = 0, sprites = [], cut = null, hole = null }) {
      if (!ready || gl.isContextLost()) return false;
      const t0 = performance.now();
      stats.draws = 1;
      resize();
      gl.viewport(0, 0, canvas.width, canvas.height);
      gl.disable(gl.BLEND);
      gl.useProgram(plateProg);
      gl.uniform3f(plateProg.loc.uCam, cam.x, cam.y, cam.z);
      gl.uniform2f(plateProg.loc.uCanvas, canvas.width, canvas.height);
      gl.uniform1f(plateProg.loc.uFade, fade);
      gl.uniform1f(plateProg.loc.uHoleOn, hole ? 1 : 0);
      if (hole) gl.uniform2fv(plateProg.loc['uHole[0]'], hole.flat());
      gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, T.lit); gl.uniform1i(plateProg.loc.uLit, 0);
      gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, T.dim); gl.uniform1i(plateProg.loc.uDim, 1);
      gl.bindVertexArray(plateVao);
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
      // sprites
      let n = 0;
      const need = sprites.length * 6 * FLOATS;
      if (data.length < need) data = new Float32Array(need * 1.5 | 0);
      let o = 0;
      for (const s of sprites) {
        const uv = s.uv || { u0: 0, v0: 0, u1: 1, v1: 1 };
        const d = s.kind === 2 ? insetDelta : 0;
        const U = [[uv.u0 - d, uv.v0 - d], [uv.u1 + d, uv.v0 - d], [uv.u0 - d, uv.v1 + d], [uv.u1 + d, uv.v1 + d]];
        const loc = s.local || U;
        const clip = s.clip || NOCLIP;
        for (const k of [0, 1, 2, 2, 1, 3]) {
          const p = s.quad[k];
          data[o++] = p[0]; data[o++] = p[1]; data[o++] = U[k][0]; data[o++] = U[k][1]; data[o++] = loc[k][0]; data[o++] = loc[k][1];
          data[o++] = s.z; data[o++] = s.alpha ?? 1; data[o++] = s.bright ?? 1; data[o++] = s.kind || 0;
          data[o++] = clip[0]; data[o++] = clip[1]; data[o++] = clip[2];
          data[o++] = s.dv || 0; data[o++] = s.house || 0;
        }
        n++;
      }
      if (n) {
        emotes.flushMips();
        gl.enable(gl.BLEND);
        gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
        gl.useProgram(spriteProg);
        gl.uniform3f(spriteProg.loc.uCam, cam.x, cam.y, cam.z);
        gl.uniform2f(spriteProg.loc.uCanvas, canvas.width, canvas.height);
        gl.uniform2f(spriteProg.loc.uDepthSize, depthSize[0], depthSize[1]);
        gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, T.depth); gl.uniform1i(spriteProg.loc.uDepth, 1);
        gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, T.depth2); gl.uniform1i(spriteProg.loc.uDepth2, 3);
        const cutOn = !!(cut?.entry?.ready);
        gl.uniform1f(spriteProg.loc.uCutOn, cutOn ? 1 : 0);
        if (cutOn) gl.uniform4f(spriteProg.loc.uCutRect, cut.x, cut.y, cut.w, cut.h);
        gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, cutOn ? cut.entry.tex : emotes.tex); gl.uniform1i(spriteProg.loc.uCut, 2);
        gl.uniform1i(spriteProg.loc.uAtlas, 0);
        gl.bindVertexArray(spriteVao);
        gl.bindBuffer(gl.ARRAY_BUFFER, spriteBuf);
        gl.bufferData(gl.ARRAY_BUFFER, data.subarray(0, o), gl.STREAM_DRAW);
        // one draw per run of sprites that share a picture (the atlas, or a sprite's own texture)
        gl.activeTexture(gl.TEXTURE0);
        let from = 0, cur;
        for (let i = 0; i <= n; i++) {
          const t = i < n ? (sprites[i].tex?.ready ? sprites[i].tex.tex : emotes.tex) : null;
          if (i && t !== cur) { gl.bindTexture(gl.TEXTURE_2D, cur); gl.drawArrays(gl.TRIANGLES, from * 6, (i - from) * 6); from = i; stats.draws++; }
          cur = t;
        }
      }
      gl.bindVertexArray(null);
      stats.sprites = n; stats.ms = performance.now() - t0;
      return true;
    }
    return { canvas, gl, emotes, load, draw, texture, get ready() { return ready; }, stats };
  }
  window.GLRoom = { create };
})();
