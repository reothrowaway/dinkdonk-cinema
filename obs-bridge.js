'use strict';

// OBS bridge for the auditorium's film screen. The auditorium page inside OBS (Browser 3) sends where the screen is
// on every camera move; this pins the VLC capture ("Film screen (src)") onto it through obs-websocket and shows it
// only while the phase is Film. The other things it does, both on the lobby's request during the fly-through: at the
// start (POST /warm-cinema) it puts the auditorium source off-canvas into the lobby scene so OBS loads it (see
// warmCinema; removed again after the cut), at the end (POST /cut-to-cinema) it cuts the program to the cinema scene
// (see cutToCinema). The panel uses POST /warm-lobby and /cut-to-lobby for the return trip.
// Old managed cinema filters are disabled when OBS connects or changes collection.
//
// Page -> bridge (WebSocket on PORT, text frames of JSON):
//   { film: true|false, w: <viewport px>, h: <viewport px>, quad: [[x,y] TL, TR, BR, BL] }   (viewport px)
// Bridge -> page: { obs: true|false } whenever OBS becomes ready / goes away (the page keeps the screen green
//   when false, so a missing bridge never leaves a black screen with no film).
//   { glow: [r, g, b] } about twice a second while the film is up: its average colour, for the screen glow (queue 58).
// The OBS password is read from obs-websocket's own config on this PC; it never goes to the page.
// Usage: node obs-bridge.js   (env: OBS_BRIDGE_PORT=18790, OBS_WS=ws://127.0.0.1:4455, OBS_PASSWORD to override)
//
// Brief 102 (15 Nov 2026): the auditorium's screen shots T1 / T2 / T3 (shared/aud-shots.js).
//   - Keyed setup: when the auditorium's browser source in SCENE has a colour key filter, the page is told
//     { obs: true, keyed: true } and opens its screen aperture. The film stays under the page throughout the normal room and all three shots.
//   - During a shot the page sends the usual { film, w, h, quad } once per video frame it shows (the rendered screen
//     corners), latest-only as always.
//   - Page -> bridge { shot: 'cut-film' | 'warm' | 'cut-cinema', rid }: cut to FILM_SCENE (the fullscreen film) at T1's
//     last frame; before T2 the warm-up (the auditorium source off-canvas in the program scene) and the cut back to
//     SCENE. Each cut uses the Cut transition and restores the usual one 1.5 s later, as /cut-to-cinema does.
//     Answer: { rid, ok, ...result | error }. Also POST /cut-to-film for a manual test.
//   env OBS_FILM_SCENE (default "Film fullscreen").

const crypto = require('node:crypto');
const fs = require('node:fs');
const http = require('node:http');
const os = require('node:os');
const path = require('node:path');
const zlib = require('node:zlib');
const CinemaLookDirector = require('./shared/obs-look-director.js');

const PORT = Number(process.env.OBS_BRIDGE_PORT || 18790);
const OBS_URL = process.env.OBS_WS || 'ws://127.0.0.1:4455';
const SCENE = 'DinkDonk Cinema';
const LOBBY_SCENE = process.env.OBS_LOBBY_SCENE || 'DinkDonk Lobby';
const FILM = 'Film screen (src)';
const FILM_SCENE = process.env.OBS_FILM_SCENE || 'Film fullscreen';   // Brief 102: the fullscreen film scene
const FILTER = 'Corner pin (live)';
const SHADER = 'C:/Program Files/obs-studio/data/obs-plugins/obs-shaderfilter/examples/corner-pin.shader';
const OBS_CONFIG = path.join(process.env.APPDATA || '', 'obs-studio', 'plugin_config', 'obs-websocket', 'config.json');
const log = (...a) => console.log(new Date().toTimeString().slice(0, 8), ...a);

// ---------- OBS side (obs-websocket v5) ----------
const obs = { ws: null, ready: false, keyed: false, itemId: null, pending: new Map(), seq: 0, setupAt: 0 };
const cinemaPort = Number(process.env.STANDBY_PORT || 18770);
let lookGeneration = 0;
function cleanLegacyLooks(ws) {
  const generation = ++lookGeneration;
  const current = () => generation === lookGeneration && obs.ws === ws && ws.readyState === WebSocket.OPEN;
  async function clean() {
    if (!current()) return;
    try {
      await CinemaLookDirector.disableLegacy({ request, current,
        matchSource: url => CinemaLookDirector.localRoom(url, cinemaPort, ownAddresses()),
        readShader: () => fs.promises.readFile(path.join(__dirname, 'concepts/vaporwave/cinema-looks.shader'), 'utf8') });
    } catch (error) {
      if (current()) { log('legacy cinema filter cleanup:', error.message); setTimeout(clean, 15000); }
    }
  }
  void clean();
}

function obsPassword() {
  if (process.env.OBS_PASSWORD) return process.env.OBS_PASSWORD;
  try { return JSON.parse(fs.readFileSync(OBS_CONFIG, 'utf8')).server_password || ''; } catch { return ''; }
}
const sha256b64 = (s) => crypto.createHash('sha256').update(s).digest('base64');

function obsConnect() {
  let ws;
  try { ws = new WebSocket(OBS_URL, 'obswebsocket.json'); } catch (e) { log('OBS:', e.message); return setTimeout(obsConnect, 3000); }
  obs.ws = ws;
  ws.onmessage = (ev) => {
    let m;
    try { m = JSON.parse(ev.data); } catch { log('OBS sent a message that is not JSON: ignored'); return; }   // (audit 15 Nov 2026, F13)
    if (m.op === 0) {   // Hello
      const a = m.d.authentication;
      const identify = { rpcVersion: 1, eventSubscriptions: 2 | 8 | 16 | 32 | 128 }; // Config, inputs, transitions, filters, scene items
      if (a) identify.authentication = sha256b64(sha256b64(obsPassword() + a.salt) + a.challenge);
      ws.send(JSON.stringify({ op: 1, d: identify }));
    } else if (m.op === 2) {   // Identified
      log('OBS connected');
      setup();
      cleanLegacyLooks(ws);
    } else if (m.op === 5 && m.d.eventType === 'CurrentSceneCollectionChanging') {
      resetKeeper();
      forgetWarm();
      lookGeneration++;
    } else if (m.op === 5 && m.d.eventType === 'CurrentSceneCollectionChanged') {
      setReady(false);
      lookGeneration++;
      setup();
      cleanLegacyLooks(ws);
    } else if (m.op === 5 && m.d.eventType === 'SceneTransitionStarted') {
      keeperTransition++;
      emitKeeper({wake:true});
    } else if (m.op === 5 && m.d.eventType === 'SceneTransitionEnded' && keeperEnabled) {
      // The CEF scene event and our early wake travel on different channels. Publish the
      // settled program on the wake channel, even if its wake arrived after CEF's event.
      const transition = keeperTransition;
      request('GetCurrentProgramScene').then(({currentProgramSceneName}) => {
        if (transition === keeperTransition && keeperEnabled) emitKeeper({program:currentProgramSceneName});
      }).catch(e => log('lobby keeper program:', e.message));
    } else if (m.op === 5 && m.d.eventType === 'InputSettingsChanged' && m.d.eventData?.inputUuid === keeperInput) {
      queueWarm(keepLobby).catch(e => log('lobby keeper:', e.message));
    } else if (m.op === 5 && keeperEnabled && ['SceneItemCreated', 'SceneItemRemoved', 'SceneItemEnableStateChanged'].includes(m.d.eventType)) {
      // Recheck the effective program graph after edits, including edits inside groups.
      // One OBS batch can emit several item events. Reconcile only once after it settles.
      clearTimeout(keeperGraphTimer);
      keeperGraphTimer = setTimeout(() => queueWarm(keepLobby).catch(e => log('lobby keeper:', e.message)), 50);
    } else if (m.op === 5 && obs.ready && ['SourceFilterEnableStateChanged', 'SourceFilterCreated', 'SourceFilterRemoved'].includes(m.d.eventType)) {
      refreshLayer();
    } else if (m.op === 7 || m.op === 9) {   // RequestResponse or RequestBatchResponse
      const p = obs.pending.get(m.d.requestId);
      if (!p) return;
      obs.pending.delete(m.d.requestId);
      if (m.op === 9) p.resolve(m.d.results);
      else if (m.d.requestStatus.result) p.resolve(m.d.responseData || {});
      else p.reject(Object.assign(new Error(`${m.d.requestType}: ${m.d.requestStatus.comment || m.d.requestStatus.code}`), { code: m.d.requestStatus.code }));
    }
  };
  ws.onclose = (ev) => {
    if (obs.ws !== ws) return;
    // 4009 = wrong password: say so instead of retrying silently forever
    log(ev.code === 4009 ? 'OBS refused the password (Tools > WebSocket Server Settings)' : `OBS not reachable at ${OBS_URL}, retrying`);
    obs.ws = null;
    resetKeeper();
    forgetWarm();
    lookGeneration++;
    setReady(false);
    for (const p of obs.pending.values()) p.reject(new Error('OBS closed'));
    obs.pending.clear();
    setTimeout(obsConnect, 3000);
  };
  ws.onerror = () => {};
}

// (audit 15 Nov 2026, F13) a request OBS never answers fails after 10 s instead of holding its caller (and pump()) for good
const OBS_TIMEOUT_MS = 10000;
function request(requestType, requestData = {}) {
  return sendRequest(6, { requestType, requestData }, requestType);
}
function sendRequest(op, data, label) {
  return new Promise((resolve, reject) => {
    if (!obs.ws || obs.ws.readyState !== WebSocket.OPEN) return reject(new Error('OBS not connected'));
    const requestId = String(++obs.seq);
    const timer = setTimeout(() => {
      if (obs.pending.delete(requestId)) reject(new Error(`${label}: no answer from OBS in ${OBS_TIMEOUT_MS / 1000} s`));
    }, OBS_TIMEOUT_MS);
    const done = (fn) => (v) => { clearTimeout(timer); fn(v); };
    obs.pending.set(requestId, { resolve: done(resolve), reject: done(reject) });
    obs.ws.send(JSON.stringify({ op, d: { ...data, requestId } }));
  });
}

// Find the film item and make sure the live corner-pin filter exists (created once; the two fixed pins stay as
// a manual fallback but are switched off while the bridge drives the screen).
async function setup() {
  obs.setupAt = Date.now();
  try {
    const { sceneItemId } = await request('GetSceneItemId', { sceneName: SCENE, sourceName: FILM });
    const { filters } = await request('GetSourceFilterList', { sourceName: FILM });
    if (!filters.some((f) => f.filterName === FILTER)) {
      await request('CreateSourceFilter', { sourceName: FILM, filterName: FILTER, filterKind: 'shader_filter',
        filterSettings: { from_file: true, shader_file_name: SHADER, Antialias_Edges: true } });
      log(`created filter "${FILTER}" on "${FILM}"`);
    }
    for (const f of filters) {
      if (f.filterName !== FILTER && f.filterEnabled && /corner pin/i.test(f.filterName)) {
        await request('SetSourceFilterEnabled', { sourceName: FILM, filterName: f.filterName, filterEnabled: false });
      }
    }
    await request('SetSourceFilterEnabled', { sourceName: FILM, filterName: FILTER, filterEnabled: true });
    obs.itemId = sceneItemId;
    obs.keyed = await keyedSetup().catch(() => false);
    await recoverWarm();
    await queueWarm(keepLobby).catch((e) => log('lobby keeper:', e.message));
    sent.quad = null;
    sent.film = null;
    setReady(true);
    for (const c of pages) wsSend(c, { obs: true, keyed: obs.keyed });
    log(`ready: "${FILM}" is item ${sceneItemId} in "${SCENE}"${obs.keyed ? ' (film under the keyed auditorium)' : ''}`);
    pump();
  } catch (e) {
    log(`not ready (${e.message}); is the "Moobies 1440p poll" collection loaded?`);
  }
}

function setReady(on) {
  if (obs.ready === on) return;
  obs.ready = on;
  for (const c of pages) wsSend(c, { obs: on, keyed: on && obs.keyed });
}
// Brief 102: the auditorium's browser source in SCENE has an enabled colour key, and the film item is in SCENE too
async function keyedSetup() {
  const items = (await request('GetSceneItemList', { sceneName: SCENE })).sceneItems || [];
  const film = items.find(i => i.sourceName === FILM);
  if (!film) return false;
  let aud;
  for (const item of items.filter(i => i.inputKind === 'browser_source')) {
    const { inputSettings } = await request('GetInputSettings', { inputName: item.sourceName });
    const page = inputSettings.is_local_file ? inputSettings.local_file : new URL(inputSettings.url || 'about:blank').pathname;
    if (!/(?:^|[\\/])auditorium(?:-qa)?\.html$/i.test(page || '')) continue;
    if (aud) return false; // Multiple auditorium items: preserve the collection's order.
    aud = item;
  }
  if (!aud) return false;
  const { filters } = await request('GetSourceFilterList', { sourceName: aud.sourceName });
  const keyed = filters.some(f => f.filterEnabled && /color_key|chroma_key/.test(f.filterKind));
  if (keyed && film.sceneItemIndex > aud.sceneItemIndex) {
    await request('SetSceneItemIndex', { sceneName: SCENE, sceneItemId: film.sceneItemId, sceneItemIndex: aud.sceneItemIndex });
  }
  return keyed;
}
let layerRefresh = Promise.resolve();
function refreshLayer() {
  layerRefresh = layerRefresh.then(async () => {
    if (!obs.ready) return;
    const keyed = await keyedSetup();
    if (!obs.ready || obs.keyed === keyed) return;
    obs.keyed = keyed;
    for (const c of pages) wsSend(c, { obs: true, keyed });
  }).catch(e => log('film layer check failed:', e.message));
}
// One hard cut to a scene: the transition is a Cut for this one switch and is put back 1.5 s later. A second cut inside
// those 1.5 s (a double Fly, audit 15 Nov 2026, F1) read our own "Cut" as the current transition and put Cut back for
// good; the real one is now kept in cutBack until it has been restored. A failed switch still puts it back.
let cutBack = null, cutBackTimer = 0, cutAfter = [];
async function transitionToRestore() {
  return cutBack || (await request('GetCurrentSceneTransition')).transitionName;
}
async function hardCut(sceneName, after) {
  const back = await transitionToRestore();
  cutBack = back;
  if (after) cutAfter.push(after);
  try {
    try { await request('SetCurrentSceneTransition', { transitionName: 'Cut' }); } catch (e) { log(`no Cut transition (${e.message}): using ${back}`); }
    await request('SetCurrentProgramScene', { sceneName });
  } finally {
    clearTimeout(cutBackTimer);
    cutBackTimer = setTimeout(async () => {
      const to = cutBack, fns = cutAfter;
      cutBack = null;
      cutAfter = [];
      try { await request('SetCurrentSceneTransition', { transitionName: to }); } catch (e) { log(`restore after the cut failed: ${e.message}`); }
      for (const fn of fns) { try { await fn(); } catch (e) { log(`after the cut: ${e.message}`); } }
    }, 1500);
  }
}
// T1's end (Brief 102): one hard cut to the fullscreen film scene; T1's last frame shows the film filling the frame
async function cutToFilm(dry) {
  const plan = { scene: FILM_SCENE, transition: await transitionToRestore() };
  if (dry) return { dry: true, ...plan };
  await hardCut(FILM_SCENE);
  return plan;
}
// page -> bridge shot requests (driver page only), answered on the same socket
async function onShot(socket, m) {
  const reply = (o) => wsSend(socket, { rid: String(m.rid || ''), ...o });
  if (!obs.ready) return reply({ ok: false, error: 'OBS not ready' });
  try {
    const r = m.shot === 'cut-film' ? await cutToFilm(!!m.dry) : m.shot === 'warm' ? await warmCinema() : m.shot === 'cut-cinema' ? await cutToCinema(!!m.dry) : null;
    if (!r) return reply({ ok: false, error: `unknown shot request ${m.shot}` });
    log(`shot ${m.shot}: ${JSON.stringify(r)}`);
    reply({ ok: true, ...r });
  } catch (e) {
    log(`shot ${m.shot} failed: ${e.message}`);
    reply({ ok: false, error: e.message });
  }
}

// ---------- page side: a minimal WebSocket server (text frames only) ----------
const pages = new Set();
let driver = null;   // the page whose corners we follow: the latest one to connect
const want = { film: false, quad: null };
const sent = { film: null, quad: null };
let busy = false;

const ownAddresses = () => new Set(['127.0.0.1', '::1', ...Object.values(os.networkInterfaces()).flat().map((i) => i.address)]);

// Lobby fly-through -> cinema (lobby page, POST /cut-to-cinema, body {dry?}): one hard cut to SCENE on the flight's last
// frame, where the lobby shows the auditorium's own picture: the transition is a Cut for this one switch and is put
// back right after. The auditorium source's settings are never touched here: changing any browser-source setting makes
// OBS reload the page (seen in the 7 Nov real-OBS test: black at the cut). Its "Refresh browser when scene becomes
// active" must be off for a seamless cut; if it is on, the cut still happens and the log says so.
// {dry: true} only reads what it would do.
async function cutToCinema(dry) {
  const aud = await roomBrowser(SCENE);
  const transitionName = await transitionToRestore();
  const prev = aud ? (await request('GetInputSettings', { inputName: aud.sourceName })).inputSettings || {} : {};
  const refreshOn = !!prev.restart_when_active;
  const plan = { scene: SCENE, auditorium: aud?.sourceName || null, transition: transitionName, refreshOn };
  if (dry) return { dry: true, ...plan };
  if (refreshOn) log(`warning: "${aud.sourceName}" has "Refresh browser when scene becomes active" on: it reloads at the cut`);
  await cutRoom(SCENE);
  return plan;
}

// Match the page inside the room's scene, including nested scenes and groups.
async function roomBrowser(target) {
  const lobby = target === LOBBY_SCENE;
  const lobbyPage = /(?:^|[\\/])(?:lobby|roxy)(?:-qa)?\.html$/i;
  const match = lobby ? lobbyPage : /(?:^|[\\/])auditorium(?:-qa)?\.html$/i;
  const seen = new Set();
  let cinemaFallback;
  async function walk(sceneName, group = false) {
    if (seen.has(sceneName)) return null;
    seen.add(sceneName);
    const { sceneItems } = await request(group ? 'GetGroupSceneItemList' : 'GetSceneItemList', { sceneName });
    for (const item of sceneItems) {
      if (item.inputKind !== 'browser_source') continue;
      const { inputSettings: cfg } = await request('GetInputSettings', { inputName: item.sourceName });
      const page = cfg.is_local_file ? cfg.local_file : URL.canParse(cfg.url) ? new URL(cfg.url).pathname : '';
      if (match.test(page || '')) return { ...item, home: sceneName };
      // Older cinema collections can use a custom URL. Exclude an off-canvas lobby reference.
      if (!lobby && sceneName === target && !lobbyPage.test(page || '')) cinemaFallback ??= { ...item, home: sceneName };
    }
    for (const item of sceneItems) {
      if (!item.isGroup && item.sourceType !== 'OBS_SOURCE_TYPE_SCENE') continue;
      const found = await walk(item.sourceName, item.isGroup);
      if (found) return found;
    }
    return null;
  }
  return await walk(target) || cinemaFallback;
}

// Both directions share one queue and one owned item. Delayed teardown belongs to that exact warm-up.
let warm = null, warmTimer, warmQueue = Promise.resolve();
const cleanupErrors = new Set();
function forgetWarm() {
  clearTimeout(warmTimer);
  warm = null;
  cleanupErrors.clear();
}
function queueWarm(fn) {
  const next = warmQueue.then(fn);
  warmQueue = next.catch(() => {});
  return next;
}
function recoverWarm() {
  return queueWarm(async () => {
    try {
      await cleanupLeftovers();
      cleanupErrors.clear();
    } catch (e) {
      const kind = e.code || e.message;
      if (!cleanupErrors.has(kind)) log('warm-up leftover check:', e.message);
      cleanupErrors.add(kind);
    }
  });
}
function warmCinema() { return queueWarm(() => warmRoom(SCENE)); }
async function cutRoom(target) {
  return queueWarm(async () => {
    const item = warm?.target === target ? warm : null;
    await hardCut(target, () => queueWarm(() => unwarm(item)));
  });
}
async function cutToLobby(dry) {
  const plan = { scene: LOBBY_SCENE, lobby: (await roomBrowser(LOBBY_SCENE))?.sourceName, transition: await transitionToRestore() };
  if (dry) return { dry: true, ...plan };
  await cutRoom(LOBBY_SCENE);
  return plan;
}
function expireWarm(item, ms) {
  clearTimeout(warmTimer);
  warmTimer = setTimeout(() => queueWarm(() => unwarm(item)).catch(e => log('warm-up cleanup:', e.message)), ms);
}
async function unwarm(item) {
  if (!item || warm !== item) return;
  const { sceneUuid, sceneItemId } = item;
  try {
    const { sceneItems } = await request('GetSceneItemList', { sceneUuid });
    if (sceneItems.some(i => i.sceneItemId === sceneItemId && i.sourceUuid === item.sourceUuid)) {
      await request('RemoveSceneItem', { sceneUuid, sceneItemId });
      log('warm-up: taken out of "' + item.scene + '"');
    }
  } catch (e) {
    // 600 means the scene or item was already removed in OBS.
    if (e.code !== 600) {
      if (warm === item) expireWarm(item, 3000);
      throw e;
    }
  }
  if (warm === item) { clearTimeout(warmTimer); warm = null; }
}
async function warmRoom(target) {
  const { currentProgramSceneName: scene, currentProgramSceneUuid: sceneUuid } = await request('GetCurrentProgramScene');
  if (scene === target) return { skipped: 'the requested scene is already on' };
  if (warm?.target === target && warm.sceneUuid === sceneUuid) {
    expireWarm(warm, 120000);
    return { already: true };
  }
  if (warm && warm.target !== target) throw new Error('A warm-up for "' + warm.target + '" is in progress');
  await unwarm(warm);
  const source = await roomBrowser(target);
  if (!source) throw new Error(`No room browser source in "${target}"`);
  const { sourceName, sourceUuid } = source;
  // OBS can still report the outgoing browser active just after a cut. Hold our
  // own reference for the full warm-up even when the director reverses quickly.
  const { baseWidth } = await request('GetVideoSettings');
  // Send creation and positioning together. A lost bridge connection cannot interrupt the
  // client between the two. Keep the item disabled until it is at the cleanup marker.
  const inputVariables = { sceneItemId: 'sceneItemId' };
  const results = await sendRequest(8, { executionType: 0, haltOnFailure: true, requests: [
    { requestType: 'CreateSceneItem', requestData: { sceneUuid, sourceName, sceneItemEnabled: false }, outputVariables: inputVariables },
    { requestType: 'SetSceneItemTransform', inputVariables, requestData: { sceneUuid, sceneItemTransform: { positionX: baseWidth + 400, positionY: 0 } } },
    { requestType: 'SetSceneItemEnabled', inputVariables, requestData: { sceneUuid, sceneItemEnabled: true } }
  ] }, 'warm room').catch(e => {
    // OBS may have executed the batch even if its response timed out.
    void recoverWarm();
    throw e;
  });
  const sceneItemId = results?.[0]?.responseData?.sceneItemId;
  if (Number.isInteger(sceneItemId)) warm = { target, scene, sceneUuid, sceneItemId, sourceUuid };
  const failed = results?.find(r => !r.requestStatus.result);
  if (failed || results?.length !== 3 || !warm) {
    await unwarm(warm);
    if (!Number.isInteger(sceneItemId)) void recoverWarm();
    if (!failed) throw new Error('Incomplete warm-up batch response');
    throw new Error(`${failed.requestType}: ${failed.requestStatus.comment || failed.requestStatus.code}`);
  }
  expireWarm(warm, 120000);
  return { warmed: sourceName, scene };
}

// Return cut (experimental, 5 Dec 2026, lobby-qa.html ?keep=1). OBS hides a browser source that is off program and
// Chromium then drops its decoded art and tiles, so the cut back to the lobby stalls ~200-450 ms while they are rebuilt
// (Astra jobs 17 and 23). A lobby page that opts in with keep=1 in its URL gets a keeper: the same lobby source
// off-canvas (keepX, not the warm-up's +400 that cleanupLeftovers removes) in each KEEP_SCENES scene, so OBS never hides
// it; the page goes quiet while one of those scenes is on program. Without keep=1 our keepers are taken out again.
// Checked when OBS connects and when the collection changes. env OBS_KEEP_SCENES="A|B" (default the cinema and film
// scenes; the page's ?quietin= must name the same ones).
const KEEP_SCENES = (process.env.OBS_KEEP_SCENES || `${SCENE}|${FILM_SCENE}`).split('|').map((x) => x.trim()).filter(Boolean);
const keepX = (baseWidth) => baseWidth + 800;
// This Y marker stays outside the canvas when its width changes. The first prototype used Y=0.
const KEEP_Y = -16384;
const keeperClients = new Set();
let keeperInput, keeperGraphTimer, keeperEnabled = false, keeperGeneration = 0, quietRooms = [];
let keeperTransition = 0;
function emitKeeper(message) {
  for (const client of keeperClients) client.write('data: ' + JSON.stringify(message) + '\n\n');
}
function resetKeeper() {
  keeperTransition++;
  clearTimeout(keeperGraphTimer);
  keeperGeneration++;
  keeperEnabled = false;
  keeperInput = null;
  quietRooms = [];
  emitKeeper({rooms:[], wake:true});
}
async function keepLobby() {
  const generation = keeperGeneration;
  const source = await roomBrowser(LOBBY_SCENE);
  if (generation !== keeperGeneration) return;
  if (!source) { resetKeeper(); return; }
  keeperInput = source.sourceUuid;
  const { inputSettings: cfg } = await request('GetInputSettings', { inputName: source.sourceName });
  const on = !cfg.is_local_file && URL.canParse(cfg.url || '') && new URL(cfg.url).searchParams.get('keep') === '1';
  keeperEnabled = on;
  const { baseWidth } = await request('GetVideoSettings');
  const { scenes } = await request('GetSceneList');
  const safe = [];
  const errors = [];
  for (const { sceneName, sceneUuid } of scenes) {
    if (sceneName === source.home) continue;
    try {
      const { sceneItems } = await request('GetSceneItemList', { sceneUuid });
      if (generation !== keeperGeneration) return;
      const ours = sceneItems.filter(i => i.sourceUuid === source.sourceUuid &&
        (i.sceneItemTransform?.positionY === KEEP_Y || (i.sceneItemTransform?.positionX === keepX(baseWidth) && i.sceneItemTransform?.positionY === 0)));
      if (!on || !KEEP_SCENES.includes(sceneName)) {
        for (const it of ours) {
          await request('RemoveSceneItem', { sceneUuid, sceneItemId: it.sceneItemId });
          log(`lobby keeper: taken out of "${sceneName}"`);
        }
        continue;
      }
      // Exclude the panel's temporary +400 reference. A normal reference (including a nested
      // scene or group showing this lobby) must keep its on-program picture moving.
      async function showsLobby(items, seen) {
        for (const i of items.filter(i => i.sceneItemEnabled)) {
          if (i.sourceUuid === source.sourceUuid) return true;
          if ((!i.isGroup && i.sourceType !== 'OBS_SOURCE_TYPE_SCENE') || seen.has(i.sourceUuid)) continue;
          seen.add(i.sourceUuid);
          const nested = await request(i.isGroup ? 'GetGroupSceneItemList' : 'GetSceneItemList', {sceneName:i.sourceName});
          if (await showsLobby(nested.sceneItems, seen)) return true;
        }
        return false;
      }
      const other = sceneItems.filter(i => !ours.includes(i) && !(i.sourceUuid === source.sourceUuid &&
        i.sceneItemTransform?.positionX === baseWidth + 400 && i.sceneItemTransform?.positionY === 0));
      if (await showsLobby(other, new Set())) continue;
      if (generation !== keeperGeneration) return;
      const position = {positionX:keepX(baseWidth), positionY:KEEP_Y};
      for (const it of ours.slice(1)) await request('RemoveSceneItem', {sceneUuid,sceneItemId:it.sceneItemId});
      if (ours.length) {
        const it = ours[0], ref = {sceneUuid,sceneItemId:it.sceneItemId};
        if (it.sceneItemTransform.positionX !== position.positionX || it.sceneItemTransform.positionY !== KEEP_Y)
          await request('SetSceneItemTransform', {...ref,sceneItemTransform:position});
        if (!it.sceneItemEnabled) await request('SetSceneItemEnabled', {...ref,sceneItemEnabled:true});
        safe.push(sceneName);
        continue;
      }
      // the same order as warmRoom: created disabled, moved off-canvas, then enabled, in one batch
      const inputVariables = { sceneItemId: 'sceneItemId' };
      const results = await sendRequest(8, { executionType: 0, haltOnFailure: true, requests: [
        { requestType: 'CreateSceneItem', requestData: { sceneUuid, sourceName: source.sourceName, sceneItemEnabled: false }, outputVariables: inputVariables },
        { requestType: 'SetSceneItemTransform', inputVariables, requestData: { sceneUuid, sceneItemTransform: position } },
        { requestType: 'SetSceneItemEnabled', inputVariables, requestData: { sceneUuid, sceneItemEnabled: true } }
      ] }, 'lobby keeper');
      const failed = results?.find((r) => !r.requestStatus.result);
      if (failed || results?.length !== 3) {
        const sceneItemId = results?.[0]?.responseData?.sceneItemId;
        if (Number.isInteger(sceneItemId)) await request('RemoveSceneItem', {sceneUuid,sceneItemId});
        throw new Error(failed ? failed.requestType + ': ' + (failed.requestStatus.comment || failed.requestStatus.code) : 'incomplete batch response');
      }
      safe.push(sceneName);
      log(`lobby keeper: "${source.sourceName}" off-canvas in "${sceneName}"`);
    } catch (e) { errors.push(sceneName + ': ' + e.message); }
  }
  if (generation !== keeperGeneration) return;
  if (safe.length !== quietRooms.length || safe.some(name => !quietRooms.includes(name))) {
    quietRooms = safe;
    emitKeeper({rooms:safe});
  }
  if (errors.length) throw new Error(errors.join(', '));
}

// A bridge exit can leave an off-canvas reference saved in the collection. Remove only
// exact matches to a room's browser and warm position outside its home scene.
async function cleanupLeftovers() {
  const { scenes } = await request('GetSceneList');
  const homes = new Map();
  for (const target of [SCENE, LOBBY_SCENE]) {
    if (!scenes.some(s => s.sceneName === target)) continue;
    const source = await roomBrowser(target);
    if (source) homes.set(source.sourceUuid, source.home);
  }
  const { baseWidth } = await request('GetVideoSettings');
  for (const { sceneName, sceneUuid } of scenes) {
    const { sceneItems } = await request('GetSceneItemList', { sceneUuid });
    for (const it of sceneItems) {
      if (!homes.has(it.sourceUuid) || homes.get(it.sourceUuid) === sceneName) continue;
      const t = it.sceneItemTransform;
      if (t?.positionX !== baseWidth + 400 || t.positionY !== 0) continue;
      if (warm?.sceneUuid === sceneUuid && warm.sceneItemId === it.sceneItemId) continue;
      await request('RemoveSceneItem', { sceneUuid, sceneItemId: it.sceneItemId });
      log(`removed a leftover warm-up: "${it.sourceName}" in "${sceneName}"`);
    }
  }
}
const LOCAL_PAGE = /^http:\/\/(127\.0\.0\.1|localhost):187\d\d$/;   // the standby screens (18770 live, 18771 test)
function cutRoute(req, res, what = 'cut') {
  const from = (req.socket.remoteAddress || '').replace(/^::ffff:/, '');
  const origin = req.headers.origin || '';
  const reply = (code, obj) => {
    res.writeHead(code, { 'Content-Type': 'application/json', ...(LOCAL_PAGE.test(origin) ? { 'Access-Control-Allow-Origin': origin } : {}) });
    res.end(JSON.stringify(obj));
  };
  // only the standby pages on this PC: no phone on the LAN and no other web page may switch the stream's scene
  if (!ownAddresses().has(from) || (origin && !LOCAL_PAGE.test(origin))) return reply(403, { error: 'forbidden' });
  let body = '';
  req.on('data', (c) => { body += c; if (body.length > 1024) req.destroy(); });
  req.on('end', async () => {
    let b = {};
    try { b = body ? JSON.parse(body) : {}; } catch { /* empty */ }
    if (!obs.ready) return reply(503, { error: 'OBS not ready' });
    if (what === 'film') {
      try {
        const r = await cutToFilm(!!b.dry);
        log(`cut to film: ${JSON.stringify(r)}`);
        return reply(200, r);
      } catch (e) {
        log(`cut to film failed: ${e.message}`);
        return reply(500, { error: e.message });
      }
    }
    if (what === 'warm' || what === 'warm-lobby') {
      try {
        const r = what === 'warm-lobby' ? await queueWarm(() => warmRoom(LOBBY_SCENE)) : await warmCinema();
        log(`warm-up: ${JSON.stringify(r)}`);
        return reply(200, r);
      } catch (e) {
        log(`warm-up failed: ${e.message}`);
        return reply(500, { error: e.message });
      }
    }
    try {
      const r = what === 'lobby' ? await cutToLobby(!!b.dry) : await cutToCinema(!!b.dry);
      log(`${r.dry ? 'dry cut' : 'cut'} to "${r.scene}"`);
      reply(200, r);
    } catch (e) {
      log(`room cut failed: ${e.message}`);
      reply(500, { error: e.message });
    }
  });
}

const server = http.createServer((req, res) => {
  if (req.method === 'GET' && req.url === '/lobby-keeper') {
    const origin = req.headers.origin || '';
    const from = (req.socket.remoteAddress || '').replace(/^::ffff:/, '');
    if (!ownAddresses().has(from) || !LOCAL_PAGE.test(origin)) { res.writeHead(403); res.end(); return; }
    res.writeHead(200, {'Content-Type':'text/event-stream','Cache-Control':'no-store','Access-Control-Allow-Origin':origin});
    res.write('data: ' + JSON.stringify({rooms:quietRooms}) + '\n\n');
    keeperClients.add(res);
    res.on('close', () => keeperClients.delete(res));
    return;
  }
  if (req.method === 'POST' && req.url === '/cut-to-cinema') { cutRoute(req, res); return; }
  if (req.method === 'POST' && req.url === '/warm-cinema') { cutRoute(req, res, 'warm'); return; }
  if (req.method === 'POST' && req.url === '/warm-lobby') { cutRoute(req, res, 'warm-lobby'); return; }
  if (req.method === 'POST' && req.url === '/cut-to-lobby') { cutRoute(req, res, 'lobby'); return; }
  if (req.method === 'POST' && req.url === '/cut-to-film') { cutRoute(req, res, 'film'); return; }
  res.writeHead(200, { 'Content-Type': 'text/plain; charset=utf-8' });
  res.end(`obs-bridge: OBS ${obs.ready ? 'ready' : 'not ready'}, ${pages.size} page(s), film ${want.film ? 'on' : 'off'}\n`);
});

server.on('upgrade', (req, socket) => {
  // only pages on this PC (OBS's own browser source): a phone on the LAN must not switch the film on and off
  const from = (socket.remoteAddress || '').replace(/^::ffff:/, '');
  const key = req.headers['sec-websocket-key'];
  // ... and only the standby pages: any other web page open on this PC could connect, become the driver and cut the
  // stream's scene (audit 15 Nov 2026, F4). Browsers always send Origin; the same rule as the HTTP routes (cutRoute).
  const origin = req.headers.origin || '';
  if (!ownAddresses().has(from) || !key || (origin && !LOCAL_PAGE.test(origin))) { socket.end('HTTP/1.1 403 Forbidden\r\n\r\n'); return; }
  const accept = crypto.createHash('sha1').update(key + '258EAFA5-E914-47DA-95CA-C5AB0DC85B11').digest('base64');
  socket.write(`HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: ${accept}\r\n\r\n`);
  socket.setNoDelay(true);
  pages.add(socket);
  driver = socket;
  wsSend(socket, { obs: obs.ready, keyed: obs.ready && obs.keyed });
  // (Brief 102) the scene may have been rearranged since setup: look again whenever a page connects
  if (obs.ready) refreshLayer();
  log(`page connected (${pages.size} open)`);
  let buf = Buffer.alloc(0);
  socket.on('data', (chunk) => {
    buf = Buffer.concat([buf, chunk]);
    for (;;) {
      const f = readFrame(buf);
      if (!f) break;
      buf = buf.subarray(f.size);
      if (f.op === 1 && socket === driver) onPage(f.data.toString('utf8'), socket);
      else if (f.op === 8) { socket.end(Buffer.from([0x88, 0])); break; }
      else if (f.op === 9) socket.write(frame(f.data, 0xA));
    }
  });
  const gone = () => {
    if (!pages.delete(socket)) return;
    log(`page closed (${pages.size} open)`);
    if (socket !== driver) return;
    // the auditorium source shut down (scene switched away) or reloaded: no film floating over the next page
    driver = [...pages].pop() || null;
    want.film = false;
    pump();
  };
  socket.on('close', gone);
  socket.on('error', gone);
});

function readFrame(b) {
  if (b.length < 2) return null;
  const op = b[0] & 0x0f, masked = b[1] & 0x80;
  let len = b[1] & 0x7f, at = 2;
  if (len === 126) { if (b.length < 4) return null; len = b.readUInt16BE(2); at = 4; }
  else if (len === 127) { if (b.length < 10) return null; len = Number(b.readBigUInt64BE(2)); at = 10; }
  const mask = masked ? b.subarray(at, at + 4) : null;
  if (masked) at += 4;
  if (b.length < at + len) return null;
  const data = Buffer.from(b.subarray(at, at + len));
  if (mask) for (let i = 0; i < data.length; i++) data[i] ^= mask[i & 3];
  return { op, data, size: at + len };
}

function frame(data, op = 0x1) {
  const len = data.length;
  const head = len < 126 ? Buffer.from([0x80 | op, len])
    : len < 65536 ? Buffer.from([0x80 | op, 126, len >> 8, len & 255])
    : Buffer.concat([Buffer.from([0x80 | op, 127]), (() => { const x = Buffer.alloc(8); x.writeBigUInt64BE(BigInt(len)); return x; })()]);
  return Buffer.concat([head, data]);
}
const wsSend = (socket, obj) => { if (!socket.destroyed) socket.write(frame(Buffer.from(JSON.stringify(obj)))); };

function onPage(text, socket) {
  let m;
  try { m = JSON.parse(text); } catch { return; }
  if (typeof m.shot === 'string') { onShot(socket, m); return; }
  const ok = Array.isArray(m.quad) && m.quad.length === 4 && m.w > 0 && m.h > 0
    && m.quad.every((p) => Array.isArray(p) && Number.isFinite(p[0]) && Number.isFinite(p[1]));
  if (ok) {
    // viewport px -> the shader's -100..100 frame (Browser 3 fills the 2560x1440 canvas, so the viewport is the canvas)
    const [TL, TR, BR, BL] = m.quad.map(([x, y]) => [+(x / m.w * 200 - 100).toFixed(3), +(y / m.h * 200 - 100).toFixed(3)]);
    want.quad = { Top_Left_X: TL[0], Top_Left_Y: TL[1], Top_Right_X: TR[0], Top_Right_Y: TR[1],
      Bottom_Right_X: BR[0], Bottom_Right_Y: BR[1], Bottom_Left_X: BL[0], Bottom_Left_Y: BL[1] };
  }
  if (typeof m.film === 'boolean') want.film = m.film;
  pump();
}

// Latest-only: while one update is on its way to OBS, newer corners overwrite the waiting ones, so a slow OBS
// never builds a queue that plays back late.
async function pump() {
  if (busy || !obs.ready) return;
  const quadKey = want.quad && JSON.stringify(want.quad);
  const film = want.film && !!want.quad;
  if (quadKey === sent.quad && film === sent.film) return;
  busy = true;
  try {
    // corners before the item shows, so the film never flashes at the previous shot's corners
    if (quadKey && quadKey !== sent.quad) {
      await request('SetSourceFilterSettings', { sourceName: FILM, filterName: FILTER, filterSettings: want.quad, overlay: true });
      sent.quad = quadKey;
    }
    if (film !== sent.film) {
      await request('SetSceneItemEnabled', { sceneName: SCENE, sceneItemId: obs.itemId, sceneItemEnabled: film });
      sent.film = film;
      log(`film ${film ? 'on' : 'off'}`);
    }
  } catch (e) {
    log(`update failed: ${e.message}`);
    // the film item or filter went away (renamed, other collection): look again, at most every 2 s
    if (obs.ws && Date.now() - obs.setupAt > 2000) { setReady(false); setup(); }
  } finally {
    busy = false;
  }
  if (obs.ready) setImmediate(pump);
}

// ---------- film colour for the screen glow (queue 58) ----------
// While the film is up, a tiny screenshot of the film source (96x54) about every 500 ms; its average colour goes to the
// auditorium pages, which tint the glow round the screen with it. The source is corner-pinned, so most of the frame is
// transparent: the average is weighted by alpha. Pages that don't know {glow} ignore it.
const GLOW_MS = 500;
let glowSent = '';
function pngPixels(buf) {
  // 8-bit RGB or RGBA PNG (what OBS writes) -> { w, h, bpp, px } with the row filters undone
  if (buf.readUInt32BE(0) !== 0x89504e47) throw new Error('not a PNG');
  let at = 8, w = 0, h = 0, type = 0;
  const idat = [];
  while (at + 12 <= buf.length) {
    const len = buf.readUInt32BE(at), kind = buf.toString('latin1', at + 4, at + 8), body = buf.subarray(at + 8, at + 8 + len);
    if (kind === 'IHDR') {
      w = body.readUInt32BE(0); h = body.readUInt32BE(4); type = body[9];
      if (body[8] !== 8 || (type !== 2 && type !== 6) || body[12]) throw new Error(`PNG type ${type}/${body[8]} not handled`);
    } else if (kind === 'IDAT') idat.push(body);
    else if (kind === 'IEND') break;
    at += 12 + len;
  }
  const bpp = type === 6 ? 4 : 3, stride = w * bpp, raw = zlib.inflateSync(Buffer.concat(idat)), px = Buffer.alloc(stride * h);
  for (let y = 0; y < h; y++) {
    const f = raw[y * (stride + 1)], src = y * (stride + 1) + 1, row = y * stride;
    for (let x = 0; x < stride; x++) {
      const a = x >= bpp ? px[row + x - bpp] : 0, b = y ? px[row - stride + x] : 0, c = x >= bpp && y ? px[row - stride + x - bpp] : 0;
      let v = raw[src + x];
      if (f === 1) v += a;
      else if (f === 2) v += b;
      else if (f === 3) v += (a + b) >> 1;
      else if (f === 4) { const p = a + b - c, pa = Math.abs(p - a), pb = Math.abs(p - b), pc = Math.abs(p - c); v += pa <= pb && pa <= pc ? a : pb <= pc ? b : c; }
      px[row + x] = v & 255;
    }
  }
  return { w, h, bpp, px };
}
function averageColour({ w, h, bpp, px }) {
  let r = 0, g = 0, b = 0, n = 0;
  for (let i = 0; i < w * h * bpp; i += bpp) {
    const a = bpp === 4 ? px[i + 3] / 255 : 1;
    r += px[i] * a; g += px[i + 1] * a; b += px[i + 2] * a; n += a;
  }
  return n < 4 ? null : [r, g, b].map((c) => Math.round(c / n));   // under ~4 px of film in the frame: no reading
}
async function sampleGlow() {
  if (!obs.ready || !sent.film || !pages.size) return;
  const { imageData } = await request('GetSourceScreenshot', { sourceName: FILM, imageFormat: 'png', imageWidth: 96, imageHeight: 54 });
  const rgb = averageColour(pngPixels(Buffer.from(String(imageData).replace(/^data:[^,]*,/, ''), 'base64')));
  if (!rgb) return;
  const key = rgb.join(',');
  if (key === glowSent) return;
  glowSent = key;
  for (const c of pages) wsSend(c, { glow: rgb });
}
let glowFails = 0;
(function glowLoop() {
  sampleGlow().then(() => { glowFails = 0; }, (e) => { if (++glowFails === 1 || glowFails % 120 === 0) log(`film colour: ${e.message}`); })
    .finally(() => setTimeout(glowLoop, glowFails > 3 ? 5000 : GLOW_MS));
})();

server.listen(PORT, '0.0.0.0', () => log(`obs-bridge on :${PORT} (pages on this PC only), OBS at ${OBS_URL}`));
obsConnect();
