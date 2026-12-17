// DinkDonk Cinema, hosted edition: loaded first in lobby.html, auditorium.html and control.html (the server injects it),
// so the pages run unchanged from the local version:
//   - /ctl/* calls get the room key (?k=) from this page's own URL (and /dd/draft.json: the poll screen is up or down per room)
//   - the chat socket (ws://127.0.0.1:18765/__dgg_chat_ws) goes to this server's shared relay instead
//   - the fly-through's cut (POST :18790/cut-to-cinema) goes to this server, which hands it to the room's control panel
//   - the screen shots T1/T2/T3 (Brief 102) ask the bridge for OBS cuts (to the fullscreen film and back) and the film's
//     layer: answered below on both paths, as obs-bridge.js does (Codex audit 15 Nov 2026, C3)
//   - the auditorium's film-screen bridge (ws://<host>:18790) is answered right here, by the same logic as
//     obs-bridge.js, talking to OBS's own WebSocket server on the streamer's PC (ws://127.0.0.1:4455):
//       direct: the auditorium (inside OBS) talks to OBS itself. OBS password/port come from the URL's #fragment
//               (#obs=PASSWORD&obsport=4455), which never leaves the PC.
//       relay:  where OBS's browser may not reach 127.0.0.1 from a website (OBS 33+, Chromium's local network access
//               rules), the auditorium sends the screen corners through this server to the control panel, open in the
//               streamer's normal browser, which talks to OBS instead (password saved there by setup.html).
(() => {
  'use strict';
  const q = new URLSearchParams(location.search);
  const h = new URLSearchParams(location.hash.slice(1));
  const KEY = q.get('k') || '';
  const PAGE = location.pathname.split('/').pop() || '';
  window.DD_WEB = { key: KEY };
  const wsBase = `${location.protocol === 'https:' ? 'wss' : 'ws'}://${location.host}`;

  const keyed = (u) => {
    try {
      const url = new URL(u, location.href);
      // (the poll screen's state is per room too: /dd/draft.json)
      // (and the room's movie suggestions: /ms/state.json, /ms/cmd)
      if (url.origin === location.origin && (url.pathname.startsWith('/ctl/') || url.pathname.startsWith('/ms/') || url.pathname === '/dd/draft.json' ||
          (PAGE === 'cinema-3d.html' && url.pathname === '/auditorium.html'))) { url.searchParams.set('k', KEY); return url.href; }
    } catch { /* not a URL: leave it */ }
    return u;
  };
  const nativeFetch = window.fetch.bind(window);
  // the fly-through's cut (shared/transition.js asks the local obs-bridge on :18790): here it goes to this server, which
  // passes it to the room's control panel (it holds the streamer's OBS link) - see /ctl/cut-to-cinema in server.js
  // (and its start: /warm-cinema, the auditorium loaded off-screen during the flight - queue 55)
  const bridgeCall = (u) => { try { const x = new URL(u, location.href); return x.port === '18790' && ['/cut-to-cinema', '/warm-cinema'].includes(x.pathname) ? x.pathname : null; } catch { return null; } };
  window.fetch = (input, init) => {
    const call = (typeof input === 'string' || input instanceof URL) && bridgeCall(String(input));
    if (call) {
      return nativeFetch(keyed(`/ctl${call}`), { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: '{}', signal: init?.signal });
    }
    return nativeFetch(typeof input === 'string' || input instanceof URL ? keyed(String(input)) : input, init);
  };
  const NativeES = window.EventSource;
  window.EventSource = class extends NativeES { constructor(url, opts) { super(keyed(String(url)), opts); } };
  const NativeWS = window.WebSocket;

  // ---------- OBS film-screen bridge (same protocol and behaviour as obs-bridge.js) ----------
  const SCENE = h.get('obsscene') || 'DinkDonk Cinema';
  const FILM = h.get('obsfilm') || 'Film screen (src)';
  const FULL = h.get('obsfull') || 'Film fullscreen';   // Brief 102: T1 ends with a cut to it (setup.html creates it)
  const FILTER = 'Corner pin (live)';
  const log = (...a) => console.log('[obs-bridge]', ...a);
  const sha256b64 = async (s) => btoa(String.fromCharCode(...new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s)))));

  // page.deliver({obs}) reports whether OBS is linked; onPage(text) takes the auditorium's {film, w, h, quad}.
  // onUnreachable fires once if the very first connection attempt never opens (blocked or nothing listening).
  function makeBridge({ port, password, deliver, onUnreachable, onIdentified, migrationOnly = false }) {
    const OBS_URL = `ws://127.0.0.1:${port || 4455}`;
    const obs = { ws: null, ready: false, keyed: false, itemId: null, pending: new Map(), seq: 0, setupAt: 0, closed: false, everOpen: false, filmShown: false };
    const want = { film: false, quad: null };
    const sent = { film: null, quad: null };
    let busy = false;
    let shaderText = null;
    let lookGeneration = 0;
    function migrateLooks(ws) {
      const version = ++lookGeneration;
      const current = () => !obs.closed && obs.ws === ws && ws.readyState === 1 && version === lookGeneration;
      async function clean() {
        if (!current()) return;
        try {
          const { disableLegacyLooks } = await import('/web/room-looks.js');
          await disableLegacyLooks(request, current);
          if (migrationOnly && current()) close();
        } catch (error) {
          if (current()) { log('legacy cinema filter cleanup:', error.message); setTimeout(clean, 15000); }
        }
      }
      void clean();
    }

    function obsConnect() {
      if (obs.closed) return;
      let ws;
      try { ws = new NativeWS(OBS_URL, 'obswebsocket.json'); } catch (e) {
        log(e.message);
        if (!obs.everOpen && onUnreachable) { onUnreachable(); onUnreachable = null; return; }
        setTimeout(obsConnect, 3000);
        return;
      }
      obs.ws = ws;
      ws.onopen = () => { obs.everOpen = true; };
      ws.onmessage = async (ev) => {
        const m = JSON.parse(ev.data);
        if (m.op === 0) {
          const a = m.d.authentication;
          const identify = { rpcVersion: 1, eventSubscriptions: 2 };   // Config: scene collection switches
          if (a) identify.authentication = await sha256b64(await sha256b64(password + a.salt) + a.challenge);
          ws.send(JSON.stringify({ op: 1, d: identify }));
        } else if (m.op === 2) {
          log('OBS connected');
          onIdentified?.(true);
          migrateLooks(ws);
          if (!migrationOnly) setup();
        } else if (m.op === 5 && m.d.eventType === 'CurrentSceneCollectionChanging') {
          lookGeneration++;
        } else if (m.op === 5 && m.d.eventType === 'CurrentSceneCollectionChanged') {
          migrateLooks(ws);
          setReady(false);
          if (!migrationOnly) setup();
        } else if (m.op === 7) {
          const p = obs.pending.get(m.d.requestId);
          if (!p) return;
          obs.pending.delete(m.d.requestId);
          if (m.d.requestStatus.result) p.resolve(m.d.responseData || {});
          else p.reject(new Error(`${m.d.requestType}: ${m.d.requestStatus.comment || m.d.requestStatus.code}`));
        }
      };
      ws.onclose = (ev) => {
        if (obs.ws !== ws) return;
        onIdentified?.(false);
        lookGeneration++;
        obs.ws = null;
        setReady(false);
        for (const p of obs.pending.values()) p.reject(new Error('OBS closed'));
        obs.pending.clear();
        if (!obs.everOpen && onUnreachable && ev.code !== 4009) { log(`OBS not reachable at ${OBS_URL}`); onUnreachable(); onUnreachable = null; return; }
        log(ev.code === 4009 ? 'OBS refused the password: run the setup page again' : `OBS not reachable at ${OBS_URL}, retrying`);
        // a wrong password stays wrong: retry slowly instead of hammering OBS
        setTimeout(obsConnect, ev.code === 4009 ? 60000 : 3000);
      };
      ws.onerror = () => {};
    }
    function request(requestType, requestData = {}) {
      return new Promise((resolve, reject) => {
        if (!obs.ws || obs.ws.readyState !== 1) { reject(new Error('OBS not connected')); return; }
        const requestId = String(++obs.seq);
        obs.pending.set(requestId, { resolve, reject });
        obs.ws.send(JSON.stringify({ op: 6, d: { requestType, requestId, requestData } }));
      });
    }
    async function setup() {
      obs.setupAt = Date.now();
      try {
        const { sceneItemId } = await request('GetSceneItemId', { sceneName: SCENE, sourceName: FILM });
        const { filters } = await request('GetSourceFilterList', { sourceName: FILM });
        if (!filters.some((f) => f.filterName === FILTER)) {
          // the shader travels inline, so it works wherever obs-shaderfilter is installed
          shaderText = shaderText || await (await nativeFetch('/web/corner-pin.shader')).text();
          await request('CreateSourceFilter', { sourceName: FILM, filterName: FILTER, filterKind: 'shader_filter',
            filterSettings: { from_file: false, shader_text: shaderText, Antialias_Edges: true } });
          log(`created filter "${FILTER}" on "${FILM}"`);
        }
        for (const f of filters) {
          if (f.filterName !== FILTER && f.filterEnabled && /corner pin/i.test(f.filterName)) {
            await request('SetSourceFilterEnabled', { sourceName: FILM, filterName: f.filterName, filterEnabled: false });
          }
        }
        await request('SetSourceFilterEnabled', { sourceName: FILM, filterName: FILTER, filterEnabled: true });
        obs.itemId = sceneItemId;
        // keyed (Brief 102): the auditorium's browser source has a colour key; for T2/T3 the film goes under the page, on
        // top of it otherwise (as obs-bridge.js)
        obs.keyed = await keyedSetup().catch(() => false);
        if (obs.keyed) await setLayer(false).catch((e) => log(`film over the auditorium failed: ${e.message}`));
        await cleanupLeftovers().catch((e) => log(`leftover check failed: ${e.message}`));
        sent.quad = null;
        sent.film = null;
        setReady(true);
        log(`ready: "${FILM}" is item ${sceneItemId} in "${SCENE}"${obs.keyed ? ' (keyed: the film goes under the page for the screen shots)' : ''}`);
        pump();
      } catch (e) {
        log(`not ready (${e.message}); run the setup page to create the "${SCENE}" scene`);
        // the scenes may be created while this page is open: look again
        const ws = obs.ws;
        setTimeout(() => { if (obs.ws === ws && ws?.readyState === 1 && !obs.ready) setup(); }, 10000);
      }
    }
    function setReady(on) {
      if (obs.ready === on) return;
      obs.ready = on;
      deliver({ obs: on, keyed: on && obs.keyed });
    }
    function onPage(text) {
      let m;
      try { m = JSON.parse(text); } catch { return; }
      if (typeof m.shot === 'string') { onShot(m); return; }   // Brief 102: a screen shot's OBS request
      const ok = Array.isArray(m.quad) && m.quad.length === 4 && m.w > 0 && m.h > 0
        && m.quad.every((p) => Array.isArray(p) && Number.isFinite(p[0]) && Number.isFinite(p[1]));
      if (ok) {
        // viewport px -> the shader's -100..100 frame (the browser source fills the canvas, so the viewport is the canvas)
        const [TL, TR, BR, BL] = m.quad.map(([x, y]) => [+(x / m.w * 200 - 100).toFixed(3), +(y / m.h * 200 - 100).toFixed(3)]);
        want.quad = { Top_Left_X: TL[0], Top_Left_Y: TL[1], Top_Right_X: TR[0], Top_Right_Y: TR[1],
          Bottom_Right_X: BR[0], Bottom_Right_Y: BR[1], Bottom_Left_X: BL[0], Bottom_Left_Y: BL[1] };
      }
      if (typeof m.film === 'boolean') want.film = m.film;
      pump();
    }
    // latest-only: a slow OBS never builds a queue that plays back late
    async function pump() {
      if (busy || !obs.ready) return;
      const quadKey = want.quad && JSON.stringify(want.quad);
      const film = want.film && !!want.quad;
      if (quadKey === sent.quad && film === sent.film) return;
      busy = true;
      try {
        if (quadKey && quadKey !== sent.quad) {
          await request('SetSourceFilterSettings', { sourceName: FILM, filterName: FILTER, filterSettings: want.quad, overlay: true });
          sent.quad = quadKey;
        }
        if (film !== sent.film) {
          await request('SetSceneItemEnabled', { sceneName: SCENE, sceneItemId: obs.itemId, sceneItemEnabled: film });
          sent.film = film;
          if (film) obs.filmShown = true;
          log(`film ${film ? 'on' : 'off'}`);
        }
      } catch (e) {
        log(`update failed: ${e.message}`);
        if (obs.ws && Date.now() - obs.setupAt > 2000) { setReady(false); setup(); }
      } finally {
        busy = false;
      }
      // a microtask, not a timer: the relay host may sit in a background tab, where timers are throttled
      if (obs.ready) Promise.resolve().then(pump);
    }
    function close() {
      obs.closed = true;
      lookGeneration++;
      // only the bridge that put the film up takes it down (a relay host closing must not hide a direct page's film)
      if (obs.ready && obs.itemId != null && obs.filmShown) request('SetSceneItemEnabled', { sceneName: SCENE, sceneItemId: obs.itemId, sceneItemEnabled: false }).catch(() => {});
      if (obs.ws) obs.ws.close();
    }
    // One hard cut to a scene, then the streamer's transition back. Restored right after the switch, not on a timer: the
    // relay host may be a background tab. A second cut while one is under way (a double Fly, a screen shot's cut) read
    // our own "Cut" as the transition to restore; the real one is kept until the last cut is done (Codex audit, C3).
    let cutBack = null, cutsRunning = 0;
    async function hardCut(sceneName) {
      const back = cutBack || (await request('GetCurrentSceneTransition')).transitionName;
      cutBack = back;
      cutsRunning++;
      try {
        try { await request('SetCurrentSceneTransition', { transitionName: 'Cut' }); } catch (e) { log(`no Cut transition (${e.message})`); }
        await request('SetCurrentProgramScene', { sceneName });
      } finally {
        if (--cutsRunning === 0) { cutBack = null; await request('SetCurrentSceneTransition', { transitionName: back }).catch(() => {}); }
      }
      return { scene: sceneName, transition: back };
    }
    // The fly-through's end and T2's way back (as obs-bridge.js cutToCinema): one hard cut to SCENE. Never touches source
    // settings (that reloads a browser source).
    async function cut() {
      const r = await hardCut(SCENE);
      log(`cut to "${SCENE}"`);
      await unwarm('after the cut');
      return r;
    }
    // T1's end (Brief 102): one hard cut to the fullscreen film scene
    async function cutToFilm() {
      const r = await hardCut(FULL);
      log(`cut to "${FULL}"`);
      return r;
    }
    // Brief 102 (as obs-bridge.js): the auditorium's browser source in SCENE has an enabled colour key, and the film
    // item is in SCENE too
    // Discovery also runs in the relay panel, whose own URL is control.html.
    async function roomBrowser(items) {
      for (const item of items.filter(i => i.inputKind === 'browser_source')) {
        const { inputSettings } = await request('GetInputSettings', { inputName: item.sourceName });
        let path;
        try { path = new URL(inputSettings.url).pathname; } catch { continue; }
        if (/\/(cinema-3d|auditorium(?:-qa)?)\.html$/i.test(path)) {
          return { ...item, world: /\/cinema-3d\.html$/i.test(path) };
        }
      }
      return items.find(i => i.inputKind === 'browser_source');
    }
    async function keyedSetup() {
      const items = (await request('GetSceneItemList', { sceneName: SCENE })).sceneItems || [];
      const film = items.find((i) => i.sourceName === FILM), aud = await roomBrowser(items);
      if (!film || !aud) return false;
      if (aud.world) return true;
      const { filters } = await request('GetSourceFilterList', { sourceName: aud.sourceName });
      return filters.some((f) => f.filterEnabled && /color_key|chroma_key/.test(f.filterKind));
    }
    // the film just under (during T2/T3) or just over (otherwise) the auditorium's browser source
    async function setLayer(under) {
      const items = (await request('GetSceneItemList', { sceneName: SCENE })).sceneItems || [];
      const film = items.find((i) => i.sourceName === FILM), aud = await roomBrowser(items);
      if (!film || !aud) return { skipped: 'film or auditorium item missing' };
      if (aud.world) under = true;
      const isUnder = film.sceneItemIndex < aud.sceneItemIndex;
      if (isUnder !== under) await request('SetSceneItemIndex', { sceneName: SCENE, sceneItemId: film.sceneItemId, sceneItemIndex: aud.sceneItemIndex });
      return { film: under ? 'under the auditorium' : 'over the auditorium', moved: isUnder !== under };
    }
    // Brief 102: a page's screen-shot request {shot, rid}, answered {rid, ok, ...} (as obs-bridge.js onShot). Before,
    // the hosted bridge ignored these: the shots timed out and no OBS cut happened (Codex audit 15 Nov 2026, C3).
    async function onShot(m) {
      const rid = String(m.rid || '').slice(0, 16);
      const reply = (o) => deliver({ rid, ...o });
      if (!obs.ready) { reply({ ok: false, error: 'OBS not ready' }); return; }
      try {
        const r = m.shot === 'cut-film' ? await cutToFilm() : m.shot === 'warm' ? await warm() : m.shot === 'cut-cinema' ? await cut()
          : m.shot === 'layer-under' || m.shot === 'layer-over' ? (obs.keyed ? await setLayer(m.shot === 'layer-under') : { skipped: 'not keyed' }) : null;
        if (!r) { reply({ ok: false, error: `unknown shot request ${m.shot}` }); return; }
        log(`shot ${m.shot}: ${JSON.stringify(r)}`);
        reply({ ok: true, ...r });
      } catch (e) {
        log(`shot ${m.shot} failed: ${e.message}`);
        reply({ ok: false, error: e.message });
      }
    }
    // The fly-through's start and T2's warm-up (as obs-bridge.js warmCinema, queue 55): the auditorium source goes
    // off-canvas into the program scene so OBS loads it before the cut; taken out again after the cut (or after 2 min).
    // Two requests at once (a double Fly) share one set-up, so the source is added once.
    let warmed = null;
    let warmTimer = 0;
    let warming = null;
    function warm() {
      if (!warming) warming = warmNow().finally(() => { warming = null; });
      return warming;
    }
    async function warmNow() {
      if (warmed) return { already: true };
      const items = (await request('GetSceneItemList', { sceneName: SCENE })).sceneItems || [];
      const aud = await roomBrowser(items);
      if (!aud) return { skipped: `no browser source in "${SCENE}"` };
      const prog = await request('GetCurrentProgramScene');
      const scene = prog.currentProgramSceneName || prog.sceneName;
      if (!scene || scene === SCENE) return { skipped: 'the cinema scene is already on' };
      const active = await request('GetSourceActive', { sourceName: aud.sourceName }).catch(() => ({}));
      if (active.videoActive) return { skipped: 'the auditorium is already shown' };
      const { baseWidth = 1920 } = await request('GetVideoSettings');
      const { sceneItemId } = await request('CreateSceneItem', { sceneName: scene, sourceName: aud.sourceName, sceneItemEnabled: false });
      warmed = { scene, sceneItemId, source: aud.sourceName };
      try {
        await request('SetSceneItemTransform', { sceneName: scene, sceneItemId, sceneItemTransform: { positionX: baseWidth + 400, positionY: 0 } });
        await request('SetSceneItemEnabled', { sceneName: scene, sceneItemId, sceneItemEnabled: true });
      } catch (e) { await unwarm('setup failed'); throw e; }
      clearTimeout(warmTimer);
      warmTimer = setTimeout(() => unwarm('no cut within 2 min'), 120000);
      log(`warm-up: "${aud.sourceName}" loads off-canvas in "${scene}"`);
      return { warmed: aud.sourceName, scene };
    }
    // Leftover warm-ups (owner, 17 Nov 2026; as obs-bridge.js cleanupLeftovers): a warm-up that was never taken out (the
    // page closed within its 2 minutes) keeps the auditorium rendering in that scene; removed when the link comes up,
    // exact matches only (the cinema's browser source, another scene, at canvas width + 400, 0)
    async function cleanupLeftovers() {
      const aud = await roomBrowser((await request('GetSceneItemList', { sceneName: SCENE })).sceneItems || []);
      if (!aud) return 0;
      const { baseWidth = 1920 } = await request('GetVideoSettings');
      let removed = 0;
      for (const { sceneName } of (await request('GetSceneList')).scenes || []) {
        if (sceneName === SCENE || (warmed && warmed.scene === sceneName)) continue;
        for (const it of (await request('GetSceneItemList', { sceneName })).sceneItems || []) {
          const t = it.sceneItemTransform || {};
          if (it.sourceName !== aud.sourceName || Math.round(t.positionX) !== baseWidth + 400 || Math.round(t.positionY) !== 0) continue;
          await request('RemoveSceneItem', { sceneName, sceneItemId: it.sceneItemId }).catch(() => {});   // (the other path may have taken it)
          log(`removed a leftover warm-up: "${it.sourceName}" off-canvas in "${sceneName}"`);
          removed++;
        }
      }
      return removed;
    }
    async function unwarm(why) {
      if (!warmed) return;
      const w = warmed;
      warmed = null;
      clearTimeout(warmTimer);
      await request('RemoveSceneItem', { sceneName: w.scene, sceneItemId: w.sceneItemId })
        .then(() => log(`warm-up: "${w.source}" taken out of "${w.scene}" (${why})`))
        .catch((e) => log(`warm-up: removing "${w.source}" failed (${e.message})`));
    }
    // Queue 58 (as obs-bridge.js sampleGlow): while the film is up, a 96x54 screenshot of the film source about every
    // 500 ms; its alpha-weighted average colour goes to the page as {glow: [r, g, b]} for the screen glow.
    let glowSent = '', glowFails = 0;
    async function sampleGlow() {
      if (!obs.ready || !sent.film) return;
      const { imageData } = await request('GetSourceScreenshot', { sourceName: FILM, imageFormat: 'png', imageWidth: 96, imageHeight: 54 });
      // A bridge without a capture must never turn missing image data into a page request.
      if (typeof imageData !== 'string' || !imageData.startsWith('data:image/png;base64,')) return;
      const bmp = await createImageBitmap(await (await nativeFetch(imageData)).blob());
      const cv = typeof OffscreenCanvas === 'function' ? new OffscreenCanvas(bmp.width, bmp.height) : Object.assign(document.createElement('canvas'), { width: bmp.width, height: bmp.height });
      const cx = cv.getContext('2d');
      cx.drawImage(bmp, 0, 0);
      const px = cx.getImageData(0, 0, bmp.width, bmp.height).data;
      let r = 0, g = 0, b = 0, n = 0;
      for (let i = 0; i < px.length; i += 4) { const a = px[i + 3] / 255; r += px[i] * a; g += px[i + 1] * a; b += px[i + 2] * a; n += a; }
      if (n < 4) return;
      const rgb = [r, g, b].map((c) => Math.round(c / n));
      if (rgb.join(',') === glowSent) return;
      glowSent = rgb.join(',');
      deliver({ glow: rgb });
    }
    (function glowLoop() {
      if (obs.closed || migrationOnly) return;
      sampleGlow().then(() => { glowFails = 0; }, (e) => { if (++glowFails === 1) log(`film colour: ${e.message}`); })
        .finally(() => setTimeout(glowLoop, glowFails > 3 ? 5000 : 500));
    })();
    addEventListener('pagehide', close);
    obsConnect();
    return { onPage, close, cut, warm,
      isReady: () => obs.ready, isKeyed: () => obs.ready && obs.keyed };
  }

  // What auditorium.html gets back from `new WebSocket('ws://<host>:18790')`: a socket-shaped object that answers like
  // obs-bridge.js. It "opens" at once and stays open; {obs:true|false} tells the page whether the film screen is linked.
  class BridgeSocket extends EventTarget {
    constructor() {
      super();
      this.readyState = 0;
      this.onopen = this.onmessage = this.onclose = this.onerror = null;
      this._last = { obs: false };
      this._target = null;
      // #relay=1 (setup.html option): always through the control panel, for OBS builds that block the direct link
      if (h.get('relay') === '1') { log('linking the film through the control panel'); this._relay(); } else this._direct();
      setTimeout(() => { this.readyState = 1; this._emit('open'); this._emit('message', JSON.stringify(this._last)); }, 0);
    }
    // only {obs} is replayed on open; {glow} readings just pass through
    _deliver(obj) { if ('obs' in obj) this._last = obj; if (this.readyState === 1) this._emit('message', JSON.stringify(obj)); }
    _direct() {
      const bridge = makeBridge({ port: Number(h.get('obsport')) || 4455, password: h.get('obs') || '', deliver: (o) => this._deliver(o),
        onUnreachable: () => { log('switching to relay through the control panel'); this._relay(); } });
      this._target = { send: (t) => bridge.onPage(t) };
    }
    _relay() {
      let ws = null, queued = null;
      const open = () => {
        ws = new NativeWS(`${wsBase}/__bridge?k=${encodeURIComponent(KEY)}&role=page`);
        ws.onopen = () => { if (queued) ws.send(queued); queued = null; };
        ws.onmessage = (e) => {
          try {
            const m = JSON.parse(e.data);
            if (typeof m.obs === 'boolean') this._deliver({ obs: m.obs, keyed: m.obs && m.keyed === true });
            else if (Array.isArray(m.glow) && m.glow.length === 3) this._deliver({ glow: m.glow.map(Number) });
            // Brief 102: the panel's answer to a screen-shot request (the waiting shot matches its rid)
            else if (typeof m.rid === 'string') this._deliver({ rid: m.rid, ok: m.ok, ...(m.error ? { error: String(m.error) } : {}), ...(m.skipped ? { skipped: String(m.skipped) } : {}) });
          } catch { /* ignore */ }
        };
        ws.onclose = () => { this._deliver({ obs: false }); setTimeout(open, 3000); };
      };
      open();
      // corners arrive many times a second while the camera moves: send the newest, drop the rest while connecting
      this._target = { send: (t) => { if (ws?.readyState === 1) ws.send(t); else queued = t; } };
    }
    _emit(type, data) {
      const ev = type === 'message' ? new MessageEvent('message', { data }) : new Event(type);
      this.dispatchEvent(ev);
      this[`on${type}`]?.(ev);
    }
    send(text) { if (this.readyState === 1) this._target.send(String(text)); }
    close() { /* the page never closes it on purpose; keep the OBS link for its lifetime */ }
  }
  let bridgeSocket = null;

  function PatchedWebSocket(url, protocols) {
    let u;
    try { u = new URL(String(url), location.href); } catch { return new NativeWS(url, protocols); }
    if (u.pathname === '/__dgg_chat_ws') return new NativeWS(`${wsBase}/__dgg_chat_ws?k=${encodeURIComponent(KEY)}`);
    if (u.port === '18790') {
      bridgeSocket = bridgeSocket || new BridgeSocket();
      return bridgeSocket;
    }
    return protocols === undefined ? new NativeWS(url) : new NativeWS(url, protocols);
  }
  PatchedWebSocket.prototype = NativeWS.prototype;
  for (const k of ['CONNECTING', 'OPEN', 'CLOSING', 'CLOSED']) PatchedWebSocket[k] = NativeWS[k];
  window.WebSocket = PatchedWebSocket;

  // Older setup links gave the lobby its own OBS credentials. Retire its old filters once, then disconnect.
  if (PAGE === 'lobby.html' && window.obsstudio && h.has('obs') && h.get('relay') !== '1') {
    makeBridge({ port: Number(h.get('obsport')) || 4455, password: h.get('obs') || '', migrationOnly: true,
      deliver: () => {}, onUnreachable: () => log('The linked control panel can retire legacy OBS filters.') });
  }

  // ---------- relay host: the control panel in the streamer's own browser ----------
  // Uses the OBS password setup.html saved in this browser. Shows a small status line at the top of the panel.
  if (/^control(-qa)?\.html$/.test(PAGE)) {
    let saved = null;
    try { saved = JSON.parse(localStorage.getItem('dd-obs') || 'null'); } catch { /* storage blocked */ }
    addEventListener('DOMContentLoaded', () => {
      const badge = document.createElement('div');
      badge.style.cssText = 'margin:-6px 0 14px;font:13px/1.4 system-ui,sans-serif;color:#8b90a0';
      document.querySelector('h1')?.after(badge);
      const state = { relay: false, obs: false, filmReady: false, pages: 0 };
      let retired = '';
      const show = () => {
        if (retired) { badge.textContent = retired; return; }
        badge.textContent = !saved ? 'Run setup on the OBS computer to link the control panel for the film screen.'
          : `OBS ${state.obs ? 'connected' : 'not connected'} · server ${state.relay ? 'connected' : 'connecting'}` +
            (state.filmReady ? ' · film screen ready' : '') + (state.pages ? ' · auditorium using this panel' : '') +
            ' · keep this tab open on OBS 33 or newer';
      };
      show();
      if (!saved) return;
      let ws = null;
      const bridge = makeBridge({ port: saved.port, password: saved.pw || '',
        onIdentified: on => { state.obs = on; show(); }, deliver: (o) => {
        if ('obs' in o) { state.filmReady = o.obs; show(); }
        if (ws?.readyState === 1) ws.send(JSON.stringify(o));   // {obs} or a {glow} reading, both relayed to the auditorium
      } });
      const open = () => {
        ws = new NativeWS(`${wsBase}/__bridge?k=${encodeURIComponent(KEY)}&role=obs`);
        ws.onopen = () => { state.relay = true; show(); ws.send(JSON.stringify({ obs: bridge.isReady(), keyed: bridge.isKeyed() })); };
        ws.onmessage = (e) => {
          let m;
          try { m = JSON.parse(e.data); } catch { return; }
          if (typeof m.pages === 'number') { state.pages = m.pages; show(); return; }
          if (m.cut === true) { bridge.cut().catch((err) => log(`cut failed: ${err.message}`)); return; }   // fly-through end
          if (m.warm === true) { bridge.warm().catch((err) => log(`warm-up failed: ${err.message}`)); return; }   // fly-through start
          bridge.onPage(e.data);
        };
        ws.onclose = ev => {
          state.relay = false; state.pages = 0; show();
          if (ev.code === 4000 || ev.code === 4003) {
            retired = ev.code === 4000 ? 'Another control panel now drives OBS. Reload to take over.' : 'This room link was revoked.';
            bridge.close();
            show();
          } else setTimeout(open, 3000);
        };
      };
      open();
    });
  }

  // ---------- control panel shortcut on the lobby and the auditorium ----------
  // Alt+C (Option+C on a Mac) opens this room's control panel in its own tab, any time. When the page is opened in a
  // normal browser, a hint saying so shows for the first 10 seconds. Never inside OBS (window.obsstudio), so it can't
  // end up on stream.
  if (/^(cinema-3d|lobby|auditorium)(-qa)?\.html$/.test(PAGE)) {
    const CTL_URL = `/control.html?k=${encodeURIComponent(KEY)}`;
    const openPanel = () => window.open(CTL_URL, 'dd-control');
    addEventListener('keydown', (e) => {
      if (e.altKey && !e.ctrlKey && !e.metaKey && e.code === 'KeyC') { e.preventDefault(); openPanel(); }
    });
    if (!window.obsstudio) addEventListener('DOMContentLoaded', () => {
      const mac = /Mac|iPhone|iPad/.test(navigator.platform || navigator.userAgent);
      const tip = document.createElement('div');
      tip.setAttribute('role', 'status');
      tip.style.cssText = 'position:fixed;right:20px;bottom:20px;z-index:2147483647;max-width:calc(100vw - 40px);box-sizing:border-box;' +
        'display:flex;align-items:center;gap:14px;padding:12px 14px 12px 18px;border-radius:10px;background:rgba(11,10,18,.92);' +
        'color:#e9ebf0;border:1px solid rgba(255,255,255,.14);box-shadow:0 8px 30px rgba(0,0,0,.5);font:15px/1.4 system-ui,"Segoe UI",sans-serif;' +
        'opacity:0;transform:translateY(8px);transition:opacity .35s,transform .35s';
      const kbd = 'display:inline-block;padding:1px 7px;border-radius:5px;background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.2);font:600 13px/1.5 system-ui,sans-serif';
      tip.innerHTML = `<span><a href="${CTL_URL}" target="dd-control" style="color:#ffd27a;font-weight:600;text-decoration:underline">Click here to open the control panel</a>` +
        ` <span style="color:#a3a8b8">or press</span> <span style="${kbd}">${mac ? 'Option' : 'Alt'}</span> + <span style="${kbd}">C</span></span>` +
        '<button aria-label="Close" style="all:unset;cursor:pointer;color:#a3a8b8;font-size:20px;line-height:1;padding:0 4px">×</button>';
      document.body.appendChild(tip);
      const hide = () => { tip.style.opacity = '0'; tip.style.transform = 'translateY(8px)'; setTimeout(() => tip.remove(), 400); };
      tip.querySelector('button').onclick = hide;
      tip.querySelector('a').addEventListener('click', hide);
      requestAnimationFrame(() => requestAnimationFrame(() => { tip.style.opacity = '1'; tip.style.transform = 'none'; }));
      setTimeout(hide, 10000);
    });
  }
})();
