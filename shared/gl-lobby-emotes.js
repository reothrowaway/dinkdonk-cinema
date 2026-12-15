// Lobby-only copy of gl-emotes.js. Keep the shared sampler and 4096² GPU layout,
// but stage one cell at a time instead of retaining a second 64 MiB sheet in RAM.
// The auditorium uses the original full-sheet QA readback and remains independent.
/* WebGL rooms (experimental, 1 Dec 2026; roxy3d/WEBGL-ROOMS-PLAN.md): one emote atlas for a WebGL context.
 * Taken from shared/aud-shots.js (the T2 hold's crowd), made a factory so the room renderer (shared/gl-room.js) can
 * have its own: every frame of each DGG emote, sampled from DGG's own CSS in a hidden probe iframe (the page's
 * stylesheets, the body's children as empty shells for DGG's sibling selectors), GIF/WebP frames through ImageDecoder,
 * sleepers' still frame with the page's lids (SB.drawSleepLids), carried items ('img:<url>'), all packed into one
 * 4096 x 4096 texture, a few cells per frame inside a 1 ms budget.
 *
 *   const E = createLobbyAtlas(gl, { cellH: 128 });
 *   E.info(key)   -> { mx, mt, frames: [{ u0, v0, u1, v1, ms }], total } | undefined (asks for it) | 'pending' | null
 *   E.frameOf(info, phase, now), E.tex (texture), E.flushMips() before drawing
 * Keys: an emote name, 'sleep:<name>' (asleep), 'img:<absolute url>' (an item picture).
 */
export const createLobbyAtlas = (() => {
  'use strict';
  const q = new URLSearchParams(location.search);
  const PROBE = q.get('emoteprobe') !== '0';
  const ATLAS = 4096, MX = 0.25, MT = 0.3, MAX_FRAMES = 16, GUT = 6;
  const LOCAL_IMG = { cpMOP: 'assets/cpMOP.webp', MOPPING: 'assets/cpMOP.webp' };

  // ---------- emote sampling (shared by every atlas on the page) ----------
  let versionedP = null;
  function versioned() {
    versionedP ||= fetch('/dgg/emotes.json', { cache: 'force-cache' }).then((r) => r.json()).then((list) => {
      const m = new Map();
      for (const e of list) for (const im of e?.image || []) if (im?.name && im?.url) m.set(im.name, im.url);
      return m;
    }).catch(() => new Map());
    return versionedP;
  }
  async function proxied(url) {
    const abs = new URL(url, location.href);
    if (abs.origin === location.origin) return abs.href;
    const map = await versioned();
    const v = map.get(abs.pathname.split('/').pop());
    if (v) return `/dgg/emote-img?u=${encodeURIComponent(v)}`;
    if (abs.hostname === 'cdn.destiny.gg' && /^\/emotes\/[\w-]+\.(png|gif|webp|avif)$/.test(abs.pathname)) {
      const ver = /cdn\.destiny\.gg\/([0-9.]+)\//.exec(map.values().next().value || '')?.[1];
      if (ver) return `/dgg/emote-img?u=${encodeURIComponent(`https://cdn.destiny.gg/${ver}${abs.pathname}`)}`;
    }
    return null;
  }
  const loadImg = (src) => new Promise((res) => { const i = new Image(); i.onload = () => res(i); i.onerror = () => res(null); i.src = src; });
  async function decodeFrames(src, type) {
    if (typeof ImageDecoder === 'undefined') return null;
    try {
      const res = await fetch(src, { signal: AbortSignal.timeout(4000) });
      const dec = new ImageDecoder({ data: await res.arrayBuffer(), type });
      await dec.tracks.ready;
      const count = dec.tracks.selectedTrack.frameCount;
      if (!(count > 1)) { dec.close(); return null; }
      const step = Math.ceil(count / MAX_FRAMES), out = [];
      for (let i = 0; i < count; i += step) {
        const { image } = await dec.decode({ frameIndex: i });
        const c = document.createElement('canvas');
        c.width = image.displayWidth; c.height = image.displayHeight;
        c.getContext('2d', { willReadFrequently: true }).drawImage(image, 0, 0);
        out.push({ src: c, ms: Math.max(20, ((image.duration || 100000) / 1000) * step) });
        image.close();
      }
      dec.close();
      return out;
    } catch { return null; }
  }
  let probe = null;
  const sheetKey = () => [...document.styleSheets].map((sh) => sh.href || `style:${sh.ownerNode?.textContent?.length ?? '?'}`).join('|');
  function probeReady() {
    if (!PROBE) return null;
    const key = sheetKey();
    if (probe?.key !== key) buildProbe(key);
    return probe.ready && !probe.failed && probe.frame.isConnected ? probe.doc : null;
  }
  function buildProbe(key) {
    probe?.frame?.remove();
    const f = document.createElement('iframe');
    f.setAttribute('aria-hidden', 'true'); f.tabIndex = -1;
    f.style.cssText = 'position:absolute;left:-9999px;top:0;width:64px;height:64px;border:0;visibility:hidden;pointer-events:none';
    document.documentElement.append(f);
    const d = f.contentDocument;
    d.open(); d.write('<!doctype html><html><head></head><body></body></html>'); d.close();
    const p = { key, frame: f, doc: d, ready: false, failed: false };
    const waits = [];
    for (const sh of document.styleSheets) {
      const n = sh.ownerNode;
      if (!n) continue;
      let c;
      if (n.tagName === 'LINK') {
        c = d.createElement('link'); c.rel = 'stylesheet'; c.href = n.href;
        waits.push(new Promise((r) => { c.onload = r; c.onerror = () => { p.failed = true; r(); }; }));
      } else { c = d.createElement('style'); c.textContent = n.textContent; }
      if (n.media) c.media = n.media;
      d.head.append(c);
    }
    Promise.all(waits).then(() => { p.ready = true; });
    probe = p;
  }
  const bodySig = () => [...document.body.children].map((e) => `${e.tagName}#${e.id}.${e.className}`).join(',');
  function syncShells(d) {
    const sig = bodySig();
    if (d.shellSig === sig) return;
    d.body.replaceChildren(...[...document.body.children].map((e) => {
      const c = d.createElement(e.tagName);
      if (e.id) c.id = e.id;
      if (typeof e.className === 'string' && e.className) c.className = e.className;
      return c;
    }));
    d.shellSig = sig;
  }
  function sampleEmote(name, still = false, pos = null) {
    const d = probeReady();
    if (d) { syncShells(d); const r = sampleIn(d, name, still, pos); if (r) return r; }
    return sampleIn(document, name, still, pos);
  }
  function sampleIn(doc, name, still, pos = null) {
    const el = doc.createElement('span');
    el.className = `emote ${name}`;
    el.style.cssText = 'position:absolute;left:-9999px;top:0';
    if (pos) el.style.backgroundPosition = pos;   // (as the page sets it inline: an animation would still win)
    if (still) el.style.animation = 'none';
    // The real face is the only child of its .sb-emote. Sibling selectors
    // such as AMOGUS:nth-child(6n-5) must see the same index in the probe.
    const wrap=doc.createElement('span');
    wrap.className='sb-emote';
    wrap.append(el);
    doc.body.append(wrap);
    try {
      const cs = doc.defaultView.getComputedStyle(el);
      const w = parseFloat(cs.width), h = parseFloat(cs.height);
      const url = /url\(["']?([^"')]+)["']?\)/.exec(cs.backgroundImage)?.[1];
      if (!url || !(w > 1) || !(h > 1)) return null;
      const bg = still && window.SB?.sleepInfo?.(name, url)?.bg;
      if (bg) el.style.backgroundPosition = bg;
      const origin = cs.transformOrigin.split(/\s+/).map((v) => parseFloat(v) || 0);
      const read = (ms) => ({ pos: cs.backgroundPosition, bs: cs.backgroundSize, tf: still ? 'none' : cs.transform, op: parseFloat(cs.opacity) || 1, hue: /^hue-rotate\(/.test(cs.filter) ? cs.filter : '', ms });
      const anims = el.getAnimations().filter((a) => a.effect);
      let samples;
      if (anims.length) {
        anims.forEach((a) => a.pause());
        const t = anims[0].effect.getTiming();
        const dur = typeof t.duration === 'number' ? t.duration : 0;
        const alt = String(t.direction || '').includes('alternate');
        if (!(dur > 0) || t.iterations !== Infinity) {
          anims.forEach((a) => { a.currentTime = (t.delay || 0) + dur * (Number.isFinite(t.iterations) ? t.iterations : 1) + 1000; });
          samples = [read(1000)];
        } else {
          const period = dur * (alt ? 2 : 1);
          const ease = anims[0].effect.getKeyframes().map((k) => k.easing).find((e) => /^steps\(/.test(e || ''));
          const n = ease ? parseInt(/steps\((\d+)/.exec(ease)[1], 10) * (alt ? 2 : 1) : 16;
          const N = Math.max(1, Math.min(MAX_FRAMES, n));
          samples = [];
          for (let k = 0; k < N; k++) {
            anims.forEach((a) => { a.currentTime = (t.delay || 0) + ((k + 0.5) / N) * period; });
            samples.push(read(period / N));
          }
        }
      } else samples = [read(1000)];
      return { url, w, h, origin, samples };
    } finally { wrap.remove(); }
  }
  async function plainFrames(src, type) {
    let frames = type ? await decodeFrames(src, type) : null;
    if (!frames?.length) {
      const img = await loadImg(src);
      if (!img) return null;
      frames = [{ src: img, ms: 1000 }];
    }
    const w = frames[0].src.naturalWidth || frames[0].src.width, h = frames[0].src.naturalHeight || frames[0].src.height;
    return { w, h, origin: [w / 2, h / 2], frames: frames.map((f) => ({ src: f.src, sx: 0, sy: 0, sw: w, sh: h, tf: 'none', op: 1, ms: f.ms })) };
  }
  async function emoteFrames(name, still = false, pos = null) {
    // DGG can now supply MOPPING. Sample the sleeper's CSS just like the page, including its
    // local 36 x 32 fallback when the catalog has no MOPPING. Leave awake atlas keys alone.
    if (LOCAL_IMG[name] && !still) return plainFrames(LOCAL_IMG[name], 'image/webp');
    const s = sampleEmote(name, still, pos);
    if (!s && LOCAL_IMG[name]) {
      const job = await plainFrames(LOCAL_IMG[name]);
      return job && { ...job, w: 36, h: 32, url: LOCAL_IMG[name] };
    }
    if (!s) return null;
    const src = (still && window.SB?.sleepSource?.(s.url)) || await proxied(s.url);
    if (!src) return null;
    const frame = still && window.SB?.sleepInfo?.(name, s.url)?.frame;
    const selected = frame && await window.SB?.sleepFrame?.(src, frame);
    const gif = !still && s.samples.length === 1 && /\.gif(\?|$)/i.test(s.url) ? await decodeFrames(src, 'image/gif') : null;
    // Canvas drawImage freezes animated images on frame zero unless a different still was selected.
    const base = gif ? null : selected || await loadImg(src);
    if (!gif && !base) return null;
    const rect = (im, smp) => {
      const nw = im.naturalWidth || im.width, nh = im.naturalHeight || im.height;
      // (values split at top-level spaces and commas only: Chrome reports an animated position as `calc(0% - 567px) 50%`;
      // split on every space, NOTHINGBURGER's last frame came out NaN and its cell stayed empty, 1 Dec 2026)
      const parts = (str) => { const out = []; let d = 0, cur = ''; for (const ch of String(str)) {
        if (ch === '(') d++; else if (ch === ')') d--;
        if (!d && (ch === ',')) break;
        if (!d && /\s/.test(ch)) { if (cur) out.push(cur); cur = ''; } else cur += ch; }
        if (cur) out.push(cur); return out; };
      const bs = parts(smp.bs), pos = parts(smp.pos);
      let kx = 1, ky = 1;
      if (bs[0] && bs[0] !== 'auto' && parseFloat(bs[0])) { kx = parseFloat(bs[0]) / nw; ky = bs[1] && bs[1] !== 'auto' ? parseFloat(bs[1]) / nh : kx; }
      // a length, a percentage (of box - picture, as CSS positions do) or a calc() sum of them
      const off = (v, box, size) => {
        if (!v) return 0;
        let sum = 0;
        for (const [, sign, num, unit] of v.replace(/\s+/g, '').matchAll(/([+-]?)(\d*\.?\d+(?:e[+-]?\d+)?)(%|px)?/gi)) {
          const n = (sign === '-' ? -1 : 1) * parseFloat(num);
          sum += unit === '%' ? (n / 100) * (box - size) : n;
        }
        return sum;
      };
      const px = off(pos[0], s.w, nw * kx), py = off(pos[1] ?? pos[0], s.h, nh * ky);
      // (a stepped sheet wraps round like the page's repeating background; so does a box that lands wholly outside the picture)
      const wrap = (v, n, cell) => ((s.samples.length > 1 && cell < n - 0.5) || v >= n || v + cell <= 0 ? ((v % n) + n) % n : v);
      return { sx: wrap(-px / kx, nw, s.w / kx), sy: wrap(-py / ky, nh, s.h / ky), sw: s.w / kx, sh: s.h / ky };
    };
    const frames = gif
      ? gif.map((g) => ({ src: g.src, ...rect(g.src, s.samples[0]), hue: s.samples[0].hue, tf: s.samples[0].tf, op: s.samples[0].op, ms: g.ms }))
      : s.samples.map((smp) => ({ src: base, ...rect(base, smp), hue: smp.hue, tf: smp.tf, op: smp.op, ms: smp.ms }));
    return { w: s.w, h: s.h, origin: s.origin, frames, url: s.url, skipLids: frame && !selected };
  }

  // ---------- one atlas per WebGL context ----------
  // the rare looks' face tints ('tint:' keys; keep equal to the pages' .em > [data-tint] filters)
  const TINTS = { gold: 'sepia(1) saturate(3.4) hue-rotate(-12deg) brightness(1.12) contrast(1.05)',
    purple: 'sepia(1) saturate(3) hue-rotate(228deg) brightness(1.02) contrast(1.05)' };
  function create(gl, { cellH = 128, tag = 'gl-emotes' } = {}) {
    const tex = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, tex);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, ATLAS, ATLAS, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    const cv = document.createElement('canvas');
    cv.width = 512; cv.height = 256;
    function fit(w, h) {
      if (w > cv.width) cv.width = w;
      if (h > cv.height) cv.height = h;
    }
    const ctx = cv.getContext('2d', { willReadFrequently: true });
    let ax = 0, ay = 0, rowH = 0, full = false, mipDirty = true;
    const infos = new Map();
    const jobs = [];
    function place(cw, ch) {
      const w = cw + 2 * GUT, h = ch + 2 * GUT;
      if (ax + w > ATLAS) { ax = 0; ay += rowH; rowH = 0; }
      if (w > ATLAS || ay + h > ATLAS) return null;
      const at = [ax + GUT, ay + GUT];
      ax += w; rowH = Math.max(rowH, h);
      return at;
    }
    function enqueue(job) { jobs.push(job); if (jobs.length === 1) requestAnimationFrame(drain); }
    function drain() {
      const deadline = performance.now() + 1;
      do {
        try { if (jobs[0].next().done) jobs.shift(); } catch (e) { jobs.shift(); console.warn(`[${tag}] atlas cell:`, e.message); }
      } while (jobs.length && performance.now() < deadline);
      if (jobs.length) requestAnimationFrame(drain);
    }
    function ensure(key) {
      if (infos.has(key)) return;
      infos.set(key, 'pending');
      const item = key.startsWith('img:');
      const sleeper = key.startsWith('sleep:') ? key.slice(6) : null;
      // 'pos:<name>@<background-position>': a fixed cell of the sheet (the page's gold WEOW / purple Cabge)
      const at = key.startsWith('pos:') ? key.indexOf('@') : -1;
      const posName = at > 0 ? key.slice(4, at) : null, pos = at > 0 ? key.slice(at + 1) : null;
      // 'tint:<gold|purple>:<name>': the emote with its face tinted (the page's golden WEOW / purple Cabge since DGG's
      // Dec 2026 sheets have no rare cell; the same filter as the page's .em > [data-tint] CSS, baked into the cell)
      const tc = key.startsWith('tint:') ? key.indexOf(':', 5) : -1;
      const tint = tc > 0 ? TINTS[key.slice(5, tc)] || null : null, tintName = tc > 0 ? key.slice(tc + 1) : null;
      const limit = (p, ms) => Promise.race([p, new Promise((r) => setTimeout(() => r(null), ms))]);
      limit((item ? plainFrames(key.slice(4)) : emoteFrames(sleeper || posName || tintName || key, !!sleeper, pos)).catch(() => null), 6000)
        .then((job) => enqueue(pack(job)));
      function* pack(job) {
        const w = job?.w || 40, h = job?.h || 30;
        const mx = item ? 0.02 : MX, mt = item ? 0.02 : MT;
        // (an item picture keeps its own size, up to 512 px tall: tile sheets are cut into cells by uv)
        const boxH = item ? Math.min(512, h) : cellH, boxW = boxH * w / h;
        const cellW = Math.ceil(boxW * (1 + 2 * mx)), cellHt = Math.ceil(boxH * (1 + mt));
        const info = { mx, mt, frames: [], total: 0, w, h };
        const list = job?.frames?.length ? job.frames : [null];
        for (const fr of (full ? list.slice(0, 1) : list)) {
          const at = place(cellW, cellHt);
          if (!at) { full = true; break; }
          const [cx, cy] = at, bx = boxW * mx, by = boxH * mt;
          fit(cellW, cellHt);
          ctx.save();
          ctx.clearRect(0, 0, cellW, cellHt);
          ctx.beginPath(); ctx.rect(0, 0, cellW, cellHt); ctx.clip();
          if (fr) {
            ctx.translate(bx, by);
            ctx.scale(boxW / w, boxH / h);
            const m = /matrix\(([^)]+)\)/.exec(fr.tf || '');
            if (m) {
              const [a, b, c2, d, e, f] = m[1].split(',').map(Number);
              ctx.translate(job.origin[0], job.origin[1]);
              ctx.transform(a, b, c2, d, e, f);
              ctx.translate(-job.origin[0], -job.origin[1]);
            }
            ctx.globalAlpha = fr.op;
            if (tint || fr.hue) ctx.filter = tint || fr.hue;
            ctx.drawImage(fr.src, fr.sx, fr.sy, fr.sw, fr.sh, 0, 0, w, h);
            if (tint || fr.hue) ctx.filter = 'none';
            if (sleeper && !job.skipLids) window.SB?.drawSleepLids?.(ctx, sleeper, job.url);
          } else if (!item) {
            ctx.fillStyle = 'rgba(30,26,48,.85)';
            ctx.fillRect(bx, by + boxH * 0.3, boxW, boxH * 0.4);
            ctx.fillStyle = '#ddd';
            ctx.font = `600 ${Math.round(boxH * 0.22)}px Oswald, Arial Narrow, sans-serif`;
            ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
            ctx.fillText(sleeper || key, bx + boxW / 2, by + boxH / 2, boxW);
          }
          ctx.restore();
          const pixels = ctx.getImageData(0, 0, cellW, cellHt);
          gl.bindTexture(gl.TEXTURE_2D, tex);
          gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
          gl.texSubImage2D(gl.TEXTURE_2D, 0, cx, cy, gl.RGBA, gl.UNSIGNED_BYTE, pixels);
          gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
          const ms = fr?.ms || 1000;
          info.frames.push({ u0: (cx + 0.5) / ATLAS, v0: (cy + 0.5) / ATLAS, u1: (cx + cellW - 0.5) / ATLAS, v1: (cy + cellHt - 0.5) / ATLAS, ms });
          info.total += ms;
          yield;
        }
        if (full) console.warn(`[${tag}] emote atlas full: later emotes keep one frame or none`);
        // No frame of this sheet is addressable until the whole entry is
        // published. Avoid rebuilding the 4096² mip chain on every upload slice.
        if (info.frames.length) mipDirty = true;
        infos.set(key, info.frames.length && (job || !item) ? info : null);
      }
    }
    function info(key) {
      const v = infos.get(key);
      if (v === undefined) ensure(key);
      return v;
    }
    // a picture drawn by the page with Canvas 2D (text cards, emoji, small CSS-drawn props): w x h stage px drawn at
    // `scale` px per stage px, packed once under `key` (no margins), uploaded at once; draw(ctx) works in stage px
    function custom(key, w, h, scale, draw) {
      const v = infos.get(key);
      if (v !== undefined) return v;
      const cw = Math.ceil(w * scale), ch = Math.ceil(h * scale);
      const at = place(cw, ch);
      if (!at) { full = true; infos.set(key, null); return null; }
      const [cx, cy] = at;
      fit(cw, ch);
      ctx.save();
      ctx.clearRect(0, 0, cw, ch);
      ctx.beginPath(); ctx.rect(0, 0, cw, ch); ctx.clip();
      ctx.scale(scale, scale);
      try { draw(ctx); } finally { ctx.restore(); }
      const pixels = ctx.getImageData(0, 0, cw, ch);
      gl.bindTexture(gl.TEXTURE_2D, tex);
      gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
      gl.texSubImage2D(gl.TEXTURE_2D, 0, cx, cy, gl.RGBA, gl.UNSIGNED_BYTE, pixels);
      gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
      mipDirty = true;
      const inf = { mx: 0, mt: 0, w, h, total: 1000,
        frames: [{ u0: (cx + 0.5) / ATLAS, v0: (cy + 0.5) / ATLAS, u1: (cx + cw - 0.5) / ATLAS, v1: (cy + ch - 0.5) / ATLAS, ms: 1000 }] };
      infos.set(key, inf);
      return inf;
    }
    function frameOf(inf, phase, now) {
      if (inf.frames.length === 1) return inf.frames[0];
      let t = (now + phase) % inf.total;
      for (const f of inf.frames) { if (t < f.ms) return f; t -= f.ms; }
      return inf.frames[inf.frames.length - 1];
    }
    function flushMips() {
      if (!mipDirty) return;
      gl.bindTexture(gl.TEXTURE_2D, tex);
      gl.generateMipmap(gl.TEXTURE_2D);
      mipDirty = false;
    }
    return { tex, info, ensure, custom, frameOf, flushMips, stats: () => ({ entries: infos.size, scratch: cv.width * cv.height * 4, full, used: ay + rowH }) };
  }
  return create;
})();
