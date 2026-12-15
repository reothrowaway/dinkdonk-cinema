// Runs before the room scripts. Both covers sit outside the filtered stage.
(() => {
  'use strict';
  const stage = document.getElementById('stage');
  const lobby = document.currentScript.dataset.room === 'lobby';
  const q = new URLSearchParams(location.search);
  const winter = q.get('xmas') !== '0';
  const demo = q.has('loadingdemo') ? Math.max(0, Math.min(100, +q.get('loadingdemo') || 0)) : null;
  const stats = { readyAt: 0, decoded: 0, unavailable: 0, resources: 0, completed: 0, failed: 0, bytes: 0, restricted: 0 };
  const enabled = q.get('preload') === '1' && demo === null;
  const card = q.get('loading') === '0' ? null : q.get('loading') === 'black' ? blackout() : marquee();
  let observer, stuck, progress = 0, mounted = false;

  function blackout() {
    // Outside the filtered stage, so even a tinted look starts at pure black.
    const el = document.createElement('div');
    el.id = 'room-loading';
    el.style.cssText = 'position:fixed;inset:0;z-index:400000;background:black;transition:opacity .55s;pointer-events:none';
    document.body.append(el);
    return {
      paint() {},
      fade() { el.style.opacity = '0'; setTimeout(() => el.remove(), 600); }
    };
  }

  function marquee() {
    // Match SB.mountStage's framing without inheriting the room's cinema look.
    const style = document.createElement('style');
    style.textContent = `
      #room-loading { position:fixed; inset:0; z-index:400000; pointer-events:none; background:#100015; overflow:hidden;
        font:700 44px/1 Consolas,monospace; color:#ffe3b2; transition:opacity .55s }
      #room-loading .dd-card { position:absolute; left:50%; top:50%; width:1920px; height:1080px;
        transform:translate(-50%,-50%) scale(var(--fit)) }
      #room-loading .dd-card::after { content:''; position:absolute; inset:0; background:repeating-linear-gradient(#0001 0 2px,transparent 2px 5px) }
      #room-loading .dd-sign { position:absolute; left:340px; top:116px; width:1240px; height:440px }
      #room-loading .rail { position:absolute; left:335px; top:731px; width:1250px; box-sizing:border-box;
        padding:9px; display:flex; gap:7px; border:6px solid #9a095c; border-radius:19px; box-shadow:0 0 26px #fb00752e }
      #room-loading .rail i { flex:1; height:42px; border-radius:5px; background:#470e36 }
      #room-loading .rail i.lit { background:var(--tube); box-shadow:0 0 17px var(--tube) }
      #room-loading .runner { position:absolute; bottom:56px; margin-left:-64px; transition:left .32s ease-out }
      #room-loading canvas { display:block; width:128px; height:144px; image-rendering:pixelated; animation:dd-hop .37s ease-out alternate infinite }
      #room-loading .runner::after { content:''; position:absolute; right:12px; top:5px; width:16px; height:16px;
        border-radius:40%; background:#fff2a1; box-shadow:0 0 0 4px #ffd344; animation:dd-pop .74s infinite }
      #room-loading .readout { position:absolute; left:336px; top:834px; width:1248px; display:grid;
        grid-template-columns:260px 1fr 260px; align-items:center; text-shadow:0 0 13px #ff952a66 }
      #room-loading .readout span { color:#29faff; letter-spacing:2px; text-shadow:0 0 14px #00eaff77 }
      #room-loading .readout b { font-size:39px; text-align:center }
      #room-loading .readout strong { color:white; text-align:right; font-size:50px }
      @keyframes dd-hop { from { transform:rotate(-5deg) } to { transform:translateY(-21px) rotate(5deg) } }
      @keyframes dd-pop {
        from { transform:translate(-28px,24px) }
        50% { transform:translateY(-24px) }
        90% { transform:translate(22px,19px) scale(.4); opacity:1 }
        to { transform:translate(24px,26px) scale(0); opacity:0 }
      }`;
    document.head.append(style);
    const el = document.createElement('div');
    el.id = 'room-loading';
    el.setAttribute('role', 'status');
    const letters = 'M206 88V267C305 267 305 88 206 88ZM321 78V277 M373 277V78L437 277V78 M490 78V277 M490 187L559 78 M516 146L566 277';
    el.innerHTML = `<div class="dd-card"><svg class="dd-sign" viewBox="0 0 1240 440" aria-label="DINK DONK CINEMAS">
      <defs>
        <path id="dd-letters" d="${letters} M637 88V267C736 267 736 88 637 88Z
          M757 120V236C757 290 826 290 826 236V120C826 66 757 66 757 120Z
          M875 277V78L939 277V78 M991 78V277 M991 187L1060 78 M1017 146L1067 277"/>
        <path id="dd-star" d="M0 -25L5 -5L25 0L5 5L0 25L-5 5L-25 0L-5 -5Z"/>
        <g id="dd-holly">
          <path id="dd-leaf" fill="#00973c" stroke="#52f345" stroke-width="3" d="M0 0Q-16 -23 -40 -11Q-45 -27 -80 -22Q-56 -32 -55 -48Q-37 -36 -25 -44Q-25 -26 -9 -28Z"/>
          <use href="#dd-leaf" transform="rotate(90)"/><use href="#dd-leaf" transform="rotate(-78) scale(.8)"/>
          <g fill="#e70037" stroke="#820025" stroke-width="3"><circle r="13"/><circle cx="19" cy="-14" r="13"/><circle cx="21" cy="12" r="11"/></g>
          <path stroke="#ffafc5" stroke-width="5" d="M-6 -5h6M13 -19h6M17 7h5"/>
        </g>
      </defs>
      <g fill="none" transform="translate(-16.5 0)" style="filter:drop-shadow(0 0 6px #ff0082) drop-shadow(0 0 19px #e60065)">
        <use href="#dd-letters" stroke="#ffe0ef" stroke-width="23"/><use href="#dd-letters" stroke="#ff1875" stroke-width="10"/>
      </g>
      <g fill="#17faff" style="filter:drop-shadow(0 0 9px #00d9ff)">
        <text x="620" y="363" font-family="Arial,sans-serif" font-size="79" font-weight="normal" text-anchor="middle" textLength="630" lengthAdjust="spacing">CINEMAS</text>
        <path stroke="#17faff" stroke-width="7" d="M90 315H270 M130 339H270 M170 363H270 M970 315H1150 M970 339H1110 M970 363H1070"/>
      </g>
      <g fill="#fff3c1" style="filter:drop-shadow(0 0 10px #ff9a25)">
        <use href="#dd-star" x="620" y="29"/><use href="#dd-star" x="620" y="403"/>
        <use href="#dd-star" x="126" y="216"/><use href="#dd-star" x="1114" y="216"/>
      </g>
      ${winter ? '<use href="#dd-holly" transform="translate(126 107)"/><use href="#dd-holly" transform="translate(1114 107) scale(-1 1)"/>' : ''}
      </svg><div class="rail"><div class="runner"><canvas width="32" height="36"></canvas></div></div>
      <div class="readout"><span>${lobby ? 'LOBBY' : 'AUDITORIUM'}</span><b></b><strong></strong></div></div>`;
    const ctx = el.querySelector('canvas').getContext('2d');
    function box(x,y,w,h,color) { ctx.fillStyle = color; ctx.fillRect(x,y,w,h); }
    const cream = '#fff2bd', red = '#ec1239', ink = '#220d29';
    for (const [x,y] of [[13,3],[9,6],[18,5],[6,9],[13,9],[20,9],[24,9]]) {
      box(x-3,y-2,7,5,'#ffb320'); box(x-2,y-3,5,6,'#ffd344'); box(x-2,y-2,3,3,cream);
    }
    for (let i=0; i<17; i++) {
      const x = 5 + Math.floor(i/5);
      box(x,12+i,32-2*x,1,red);
      for (const offset of [-6,0,6]) box(14+offset-Math.sign(offset)*Math.floor(i/7),12+i,3,1,cream);
    }
    for (const x of [10,19]) { box(x,16,4,5,ink); box(x+1,17,2,2,'white'); }
    box(13,22,6,2,ink); box(14,24,4,2,ink); box(15,24,3,1,'#ff7799');
    for (const side of [-1,1]) {
      for (let j=0; j<5; j++) {
        box(15+side*(10+j),21-j,2,2,'#ff9861');
        box(15+side*(4+j),28+j,2,2,red);
      }
      box(14+side*14,15,4,4,cream); box(14+side*9,31,5,3,cream);
    }
    const rail = el.querySelector('.rail');
    for (let i=0; i<32; i++) {
      const seg = document.createElement('i');
      seg.style.setProperty('--tube', `hsl(${326 - 142 * Math.min(1, i / 19)} 100% 58%)`);
      rail.append(seg);
    }
    const scale = lobby && q.get('fit') === 'cover' ? Math.max : Math.min;
    const fit = () => el.style.setProperty('--fit', scale(innerWidth/1920,innerHeight/1080));
    fit();
    addEventListener('resize', fit);
    document.body.append(el);
    const cells = rail.querySelectorAll('i'), runner = rail.firstElementChild;
    const caption = el.querySelector('b'), pct = el.querySelector('strong');
    // Let the bar advance immediately. Coalesce bursts into the newest caption.
    let changeAt = 0, captionFrame, nextCaption;
    function showCaption() {
      // Start the hold on a paint frame, even when GL setup blocks a timer.
      if (performance.now() < changeAt) {
        captionFrame = requestAnimationFrame(showCaption);
        return;
      }
      captionFrame = 0;
      caption.textContent = nextCaption;
      changeAt = performance.now() + 500;
    }
    return {
      paint(p, text) {
        nextCaption = text;
        if (!captionFrame && caption.textContent !== text) captionFrame = requestAnimationFrame(showCaption);
        if (pct.textContent === p + '%') return;
        pct.textContent = p + '%';
        cells.forEach((s,i) => s.classList.toggle('lit', i < Math.round(p * .32)));
        runner.style.left = p + '%';
      },
      fade() {
        removeEventListener('resize', fit);
        el.style.opacity = '0';
        setTimeout(() => { el.remove(); style.remove(); }, 600);
      }
    };
  }

  // Milestones, not a byte estimate. Resource names come from completed requests,
  // never from chat, URL queries, or a timer. Only a drawn room can reach 100.
  function step(p, text) {
    if (stats.readyAt || demo !== null || p <= progress) return;
    progress = p;
    if (!stuck) card?.paint(progress, text);
  }
  function note(entries) {
    for (const e of entries) {
      const path = new URL(e.name).pathname;
      if (!path.startsWith('/roxy3d/')) continue;
      stats.resources++;
      // Parallel requests can finish out of order. Only advance milestones.
      if (path.includes('_depth2')) step(lobby ? 66 : 75, 'Depth maps');
      if (!lobby) continue;
      if (path.endsWith('/manifest.json')) step(10, 'Art list');
      if (path.endsWith('/pieces.json')) step(70, 'Lobby props');
      if (path.endsWith('-bounds.json')) step(76, 'Lobby scenery');
    }
  }

  // Page-specific prerequisites register at their point of creation. Only a
  // successful room draw can start the final inventory, including URL changes
  // made by the 2x -> 1x, poster and video fallback handlers.
  let pending = 0, checking = false, verified = false, frames = 0, confirming = false;
  const decoded = new WeakMap(), sources = new Map();
  function track(task) {
    if (!card || stats.readyAt) { Promise.resolve(task).catch(() => {}); return; }
    pending++;
    verified = false;
    const settled = () => { pending--; };
    Promise.resolve(task).then(settled, settled);
  }

  function mount(moving) {
    busy = moving;
    mounted = true;
    step(30, 'Building layers');
    // Seat the initial roster under cover. In particular, uncapped CEF can
    // finish the GL room before Cinema has connected its event stream.
    // Match Cinema's local walk-in fallback if no snapshot is forthcoming.
    if (card && Cinema.room?.page && !Cinema.room.live) {
      track(new Promise(resolve => {
        const fallback = setTimeout(resolve, 10000);
        Cinema.onRoom(ev => {
          if (ev.t !== 'snapshot') return;
          clearTimeout(fallback);
          stats.snapshotAt = performance.now();
          resolve();
        });
      }));
    }
  }

  // Cinema calls onRooms immediately with placeholders and again after the
  // first data request. It can already have completed while other scripts load.
  function posters() {
    if (!card || Cinema.data) return;
    track(new Promise(resolve => {
      let initial = true;
      Cinema.onRooms(() => {
        if (!initial) resolve();
        initial = false;
      });
      const request = performance.getEntriesByName(new URL('/dd/data.json', location.href).href).at(-1);
      if (request?.responseStatus >= 400) resolve(); // offline titles
      // A fresh install has no saved film list yet and the server's first dinkdonk.mov fetch can take ~30 s:
      // reveal after 10 s anyway, the posters show their text stand-in until the list lands (owner, 15 Dec 2026)
      setTimeout(resolve, 10000);
    }));
  }

  async function decode(im) {
    const src = im.src;
    try {
      await im.decode();
      if (im.src === src && im.complete && im.naturalWidth && im.naturalHeight) {
        decoded.set(im, src);
        stats.decoded++;
      }
    } catch {
      // A replacement or removal is checked on the next pass. Failed remote
      // posters have a room-owned text fallback. Local art must really decode.
      if (im.src === src && new URL(src).origin !== location.origin && im.complete) {
        decoded.set(im, src);
        stats.unavailable++;
      }
    }
  }

  // Background sheets and SVG <image>s have no decode() method. Hold decoded
  // Image references until the fade begins, then release the extra handles.
  function picture(url) {
    if (!url || url.startsWith('#')) return;
    if (!sources.has(url)) {
      const im = new Image();
      im.src = url;
      sources.set(url, im);
    }
    return sources.get(url);
  }

  // Local OBS responses can be no-store. Reusing the same HTTP src for
  // a new walker still fetches it again in CEF. Keep just the moving props
  // as page-local blobs. Navigation releases their URLs with the document.
  const sprites = new Map();
  function sprite(url) { return sprites.get(url)?.src || url; }

  async function retain(urls) {
    if (!card) return;
    await Promise.all([...new Set(urls)].map(async url => {
      const im = new Image();
      try {
        const response = await fetch(url);
        if (!response.ok) throw Error(response.status);
        im.src = URL.createObjectURL(await response.blob());
      } catch {
        im.src = url.replace('@2x.png', '.png'); // same 1x fallback as the room
      }
      sprites.set(url, im);
    }));
  }

  async function verify() {
    checking = true;
    if (!confirming) step(93, 'Checking artwork');
    for (;;) {
      if (pending) break;
      const images = new Set([...sprites.values(), ...stage.querySelectorAll('img[src]')]);
      for (const el of stage.querySelectorAll('[style*="url("], image[href]')) {
        if (el.closest('.emote, .sb-emote, .em')) continue;
        if (el.localName === 'image') images.add(picture(el.getAttribute('href')));
        for (const value of [el.style.backgroundImage, el.style.maskImage]) {
          // CSSOM serializes URLs in double quotes, including SVG data URLs
          // with their own apostrophes, parentheses and filter references.
          for (const m of value.matchAll(/url\("([^"]+)"\)/g)) images.add(picture(m[1]));
        }
      }
      const todo = [];
      for (const im of images) {
        if (!im?.getAttribute('src') || im.closest('.emote, .sb-emote, .em')) continue;
        if (decoded.get(im) !== im.src) todo.push(im);
      }
      stats.waiting = todo.length;
      if (!todo.length && document.fonts.status === 'loaded') {
        verified = true;
        break;
      }
      await Promise.all([document.fonts.ready, ...todo.map(decode)]);
      // Recheck resolved URLs after image errors and resize callbacks. A
      // broken local image stays covered without spinning on a rejected decode.
      if (todo.some(im => im.complete && !im.naturalWidth && !decoded.has(im))) await sleep(250);
      await new Promise(requestAnimationFrame);
    }
    checking = false;
  }

  function drawn() {
    if (!mounted || pending || checking) return false;
    if (card && !verified) {
      void verify();
      return false;
    }
    // Let the room paint behind the opaque cover before compositing the fade.
    if (card && ++frames < 3) return false;
    // Recheck the live DOM at the end of the Ready beat too. A snapshot,
    // poster or fallback may have replaced a source during the first pass.
    if (card && demo === null && !confirming) {
      confirming = true;
      observer?.disconnect();
      card.paint(100, 'Ready');
      frames = 0;
      track(sleep(250));
      return false;
    }
    stats.readyAt = performance.now();
    observer?.disconnect();
    clearTimeout(timeout);
    if (demo === null && card) {
      stats.fadeAt = performance.now();
      card.paint(100, 'Ready');
      card.fade();
      sources.clear();
    }
    if (enabled) setTimeout(() => warm().catch(() => { stats.failed++; }), 2500);
    return true;
  }

  const timeout = setTimeout(() => {
    stuck = true;
    if (q.get('loading') === 'black') {
      const el = document.getElementById('room-loading');
      el.style.cssText += ';display:grid;place-items:center;color:white;font:24px monospace';
      el.textContent = 'Not ready after 2 min: reload';
    }
    card?.paint(progress, 'Not ready after 2 min: reload');
  }, 120000);
  if (demo !== null) {
    clearTimeout(timeout);
    card?.paint(demo, lobby ? 'Marquee lights' : 'House lights');
  } else if (card) {
    card.paint(0, 'Starting projector');
    if (window.PerformanceObserver) {
      observer = new PerformanceObserver(list => note(list.getEntries()));
      observer.observe({type:'resource', buffered:true});
    }
  }

  // First-cut assets only. Don't instantiate the other renderer, a video
  // element, or an Image. The browser decides what the response may cache.
  function files() {
    if (lobby) {
      const fly = winter ? 'fly/transition-xmas/' : 'fly/transition/';
      const shots = winter ? 'aud101/page/xmas/' : 'aud101/page/final/';
      const draft = winter ? '16' : '15';
      const plate = 'qa11/cinema_draft_' + draft;
      return [fly+'transition-camera.json', fly+'transition.webm', 'qa11/cinema_layout_13.json',
        'qa11/cinema_layout_'+draft+'.json',
        ...['','_dim','_depth','_depth2'].map(part => plate+part+'@2x.png'),
        ...['','_dim'].map(part => 'qa11/draft'+draft+part+'/door_entrance@2x.png'),
        ...['T1','T2','T3'].map(shot => shots+shot+'.webm')];
    }
    const pack = winter ? 'out10x9' : 'out10t';
    return [pack+'/manifest.json', pack+'/base@2x.png', pack+'/light_loop_2x.webm',
      ...['foreground@2x.png','_depth@2x.png','_depth2@2x.png','pieces.json'].map(f => pack+'depth/'+f),
      'out10bounds/'+pack+'-bounds.json', pack+'m/marquee.json', pack+'l/leader.json',
      pack+'ps/props.json', pack+'poll/manifest.json', pack+'items/manifest.json'];
  }

  let busy, holdUntil = 0;
  // Also cover flight setup before the player makes its canvas visible.
  function hold(ms) { holdUntil = Math.max(holdUntil, performance.now() + (Number(ms) || 0)); }
  const sleep = ms => new Promise(resolve => setTimeout(resolve, ms));
  async function warm() {
    const queue = files();
    const paused = () => document.hidden || performance.now() < holdUntil || busy();
    // Serialize across both sources when they share a browser storage partition.
    const serial = task => navigator.locks ? navigator.locks.request('dd-room-preload', task) : task();
    stats.startedAt = performance.now();
    for (const file of queue) {
      while (paused()) await sleep(350);
      if (file.startsWith('fly/') && window.DD_FLY_VIDEO?.src) continue;
      const acquired = await serial(async () => {
        if (paused()) return false;
        const url = 'roxy3d/' + file;
        stats.current = file;
        try {
          const response = await fetch(url, {priority:'low', cache:'force-cache', signal:AbortSignal.timeout(60000)});
          if (!response.ok) { await response.body?.cancel(); throw Error(response.status); }
          const reader = response.body.getReader();
          for (;;) {
            if (paused()) {
              await reader.cancel();
              queue.push(file);
              break;
            }
            const {done, value} = await reader.read();
            if (done) {
              stats.completed++;
              if (/no-store|no-cache/.test(response.headers.get('cache-control') || '')) stats.restricted++;
              break;
            }
            stats.bytes += value.byteLength;
          }
        } catch { stats.failed++; }
        stats.current = null;
        return true;
      });
      if (!acquired) queue.push(file);
      await sleep(180);
    }
    stats.finishedAt = performance.now();
  }
  window.RoomLoading = { step, mount, drawn, hold, stats, track, posters, retain, sprite };
})();
