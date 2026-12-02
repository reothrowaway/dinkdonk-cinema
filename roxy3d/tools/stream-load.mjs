// A14. Run from the stream-load worktree, with the isolated A14 portable profile
// and collection active. Arguments: auditorium|lobby 30|60 base|record|full.
// With OBS closed, use "uncapped base" for the headless Edge headroom check.
// "both" is the recording + two-room control without film. An optional final
// argument "repeat" keeps a second run separately. The sibling QA workspace
// supplies the shared lock. One invocation = one leg.
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { mkdir, readdir, writeFile } from 'node:fs/promises';
import { cpus } from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { setTimeout as sleep } from 'node:timers/promises';

const root = fileURLToPath(new URL('../../', import.meta.url));
const out = path.join(root, 'roxy3d/qa-night/a14');
const [room, fpsArg, condition, repeat] = process.argv.slice(2);
const fps = Number(fpsArg);
const uncapped = fpsArg === 'uncapped';
assert(['lobby', 'auditorium'].includes(room));
assert(uncapped ? condition === 'base' : [30, 60].includes(fps) && ['base', 'record', 'both', 'full'].includes(condition));
assert(!repeat || repeat === 'repeat');
await import('../../../standby/roxy3d/qa-night/tools/obslock.mjs');
const full = condition === 'full';
const both = full || condition === 'both';
const recording = condition !== 'base';
const other = room === 'lobby' ? 'auditorium' : 'lobby';
const scenes = { lobby: 'DinkDonk Lobby', auditorium: 'DinkDonk Cinema' };
const url = 'http://127.0.0.1:18780';
const stamp = Date.now();
const result = { room, fps, condition, stamp };
const child = [];
const sockets = [];
let recordStarted = false;

// Each reply must succeed. In particular a failed recording must not be timed.
function rpc(address, obs = false, onEvent) {
  const ws = new WebSocket(address);
  sockets.push(ws);
  const waiters = new Map();
  let seq = 0;
  const ready = new Promise((resolve, reject) => {
    ws.onerror = () => reject(new Error('WebSocket connection failed: ' + address));
    ws.onopen = () => { if (!obs) resolve(); };
    ws.onmessage = ({ data }) => {
      const m = JSON.parse(data);
      if (obs && m.op === 0) {
        assert(!m.d.authentication, 'Expected unauthenticated portable QA OBS');
        ws.send(JSON.stringify({ op: 1, d: { rpcVersion: 1, eventSubscriptions: 0 } }));
      }
      if (obs && m.op === 2) resolve();
      const id = obs ? m.d?.requestId : m.id;
      const p = waiters.get(id);
      if (!p) { onEvent?.(m); return; }
      waiters.delete(id);
      clearTimeout(p.timer);
      const error = obs ? !m.d.requestStatus.result && m.d.requestStatus.comment : m.error?.message;
      if (error) p.reject(new Error(p.method + ': ' + error));
      else p.resolve((obs ? m.d.responseData : m.result) ?? {});
    };
  });
  return async (method, params = {}) => {
    await ready;
    const id = obs ? String(++seq) : ++seq;
    return new Promise((resolve, reject) => {
      const timer = setTimeout(() => { waiters.delete(id); reject(new Error('Timed out: ' + method)); }, 12000);
      waiters.set(id, { method, resolve, reject, timer });
      ws.send(JSON.stringify(obs ? { op: 6, d: { requestType: method, requestData: params, requestId: id } } : { id, method, params }));
    });
  };
}
const obs = uncapped ? null : rpc('ws://127.0.0.1:4466', true);
const program = sceneName => obs('SetCurrentProgramScene', { sceneName });
const roomUrl = r => url + '/' + r + '.html?everyone=1&ctl=1&director=0&relay=127.0.0.1:18781&flybridge=127.0.0.1:18782&bridge=' + (full && r === 'auditorium' ? '127.0.0.1:18782' : '0') + '&run=' + stamp;
const film = 'Film screen (src)';
async function cmd(r, command) {
  const res = await fetch(url + '/ctl/cmd', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ ...command, page: r }) });
  assert(res.ok, 'Command failed: ' + command.cmd);
}
async function attach(r) {
  const targets = await (await fetch('http://127.0.0.1:9333/json')).json();
  const target = targets.find(t => t.type === 'page' && t.url === roomUrl(r));
  assert(target, r + ' missing from portable CEF');
  const cdp = rpc(target.webSocketDebuggerUrl, false, m => {
    if (m.method === 'Runtime.exceptionThrown') {
      result.exceptions ??= [];
      result.exceptions.push({ room: r, text: m.params.exceptionDetails.text });
    }
  });
  await cdp('Runtime.enable');
  return async expression => {
    const v = await cdp('Runtime.evaluate', { expression, returnByValue: true });
    assert(!v.exceptionDetails, v.exceptionDetails?.text);
    return v.result.value;
  };
}
const census = `({ walkers: document.querySelectorAll('.w').length, seated: document.querySelectorAll('.w.sit').length, hidden: document.hidden, keyed: document.documentElement.classList.contains('film-aperture'), width: innerWidth, height: innerHeight, dpr: devicePixelRatio })`;
async function setup() {
  assert.equal((await obs('GetSceneCollectionList')).currentSceneCollectionName, 'A14');
  assert.equal((await obs('GetProfileList')).currentProfileName, 'A14');
  assert.equal((await obs('GetRecordStatus')).outputActive, false);
  const recDir = (await obs('GetRecordDirectory')).recordDirectory;
  assert.equal(path.resolve(recDir), path.join(out, 'rec'));
  await program('Blank');
  // Only the disposable A14 collection reaches this point.
  const existing = (await obs('GetSceneList')).scenes.map(s => s.sceneName);
  for (const sceneName of Object.values(scenes)) {
    if (!existing.includes(sceneName)) await obs('CreateScene', { sceneName });
    else {
      for (const item of (await obs('GetSceneItemList', { sceneName })).sceneItems) {
        if (item.inputKind === 'browser_source') await obs('SetInputSettings', { inputName: item.sourceName, inputSettings: { url: 'about:blank' } });
        await obs('RemoveSceneItem', { sceneName, sceneItemId: item.sceneItemId });
      }
    }
  }
  await sleep(1200);
  assert.equal((await obs('GetInputList')).inputs.length, 0, 'Previous inputs still present');
  await obs('SetCurrentSceneTransition', { transitionName: 'Cut' });
  await obs('SetVideoSettings', { baseWidth: 2560, baseHeight: 1440, outputWidth: 2560, outputHeight: 1440, fpsNumerator: fps, fpsDenominator: 1 });
  result.video = await obs('GetVideoSettings');
  assert.equal(result.video.fpsNumerator / result.video.fpsDenominator, fps);
  if (full) {
    const file = (await readdir(path.join(root, 'intro-dinkdonk'))).find(f => f.endsWith('(1080p).mp4'));
    assert(file);
    const source = await obs('CreateInput', { sceneName: scenes.auditorium, inputName: film, inputKind: 'ffmpeg_source', inputSettings: { local_file: path.join(root, 'intro-dinkdonk', file), is_local_file: true, looping: true, hw_decode: true, restart_on_activate: false, close_when_inactive: false } });
    await obs('SetInputMute', { inputName: film, inputMuted: true });
    await obs('SetSceneItemTransform', { sceneName: scenes.auditorium, sceneItemId: source.sceneItemId, sceneItemTransform: { boundsType: 'OBS_BOUNDS_STRETCH', boundsWidth: 2560, boundsHeight: 1440, alignment: 5 } });
  }
  for (const r of both ? [other, room] : [room]) {
    await obs('CreateInput', { sceneName: scenes[r], inputName: r, inputKind: 'browser_source', inputSettings: { url: 'about:blank', width: 2560, height: 1440, fps_custom: fps === 30, fps, shutdown: false, restart_when_active: false } });
    // Prime the browser process with a blank page. The measured URL first opens off program.
    await program(scenes[r]);
    await sleep(900);
  }
  await program(both ? scenes[other] : 'Blank');
  for (const r of both ? [other, room] : [room]) {
    await cmd(r, { cmd: 'wide' });
    await cmd(r, { cmd: 'director', on: false });
    if (r === 'auditorium') {
      await cmd(r, { cmd: 'phase', value: 'seating' });
      await cmd(r, { cmd: 'screen', value: full ? 'film' : 'auto' });
    }
    await obs('SetInputSettings', { inputName: r, inputSettings: { url: roomUrl(r) } });
  }
  if (full) {
    await obs('CreateSourceFilter', { sourceName: 'auditorium', filterName: 'Key green', filterKind: 'color_key_filter_v2', filterSettings: { key_color_type: 'custom', key_color: 0xff00ff00, similarity: 1, smoothness: 1 } });
    const bridge = spawn(process.execPath, ['obs-bridge.js'], { cwd: root, windowsHide: true, stdio: ['ignore','pipe','pipe'], env: { ...process.env, APPDATA: path.resolve(root, '../standby/roxy3d/qa-night/obs-portable/config'), OBS_WS: 'ws://127.0.0.1:4466', OBS_BRIDGE_PORT: '18782', STANDBY_PORT: '18780' } });
    child.push(bridge);
    bridge.stdout.on('data', b => process.stdout.write(b));
    bridge.stderr.on('data', b => process.stderr.write(b));
  }
  if (recording) {
    await obs('StartRecord');
    recordStarted = true;
    let active = false;
    for (let i=0; i<40 && !active; i++) {
      await sleep(250);
      active = (await obs('GetRecordStatus')).outputActive;
    }
    assert(active, 'NVENC recording did not start');
  }
}
function cpuTicks() {
  return cpus().reduce(([idle, total], { times }) => [idle + times.idle, total + Object.values(times).reduce((a,b) => a+b, 0)], [0,0]);
}
async function stats() {
  const s = await obs('GetStats');
  const v = recording ? await obs('GetOutputStatus', { outputName: result.encoderOutput }) : null;
  const media = full ? await obs('GetMediaInputStatus', { inputName: film }) : null;
  return { wall: Date.now(), cpu: cpuTicks(), obs: s, output: v, media };
}
function scenario() {
  const wide = { cmd: 'wide' }, random = { cmd: 'random' }, zoom = { cmd: 'zoom', value: 2.6 };
  const down = { cmd: 'phase', value: 'dim' }, up = { cmd: 'phase', value: 'seating' };
  const steps = [['settled wide', [], 20]];
  for (let i=1; i <= (room === 'lobby' ? 4 : 3); i++) steps.push(['zoom 2.6 follow #' + i, [zoom, random], 5], ['back to wide #' + i, [wide], 4]);
  return steps.concat(room === 'lobby' ? [['follow next arrival', [{ cmd: 'next' }], 10], ['wide', [wide], 5], ['settled wide 2', [], 15]] :
    [['lights down', [down], 8], ['settled dark', [], 8], ['zoom follow (dark)', [zoom, random], 5], ['wide (dark)', [wide], 4],
     ['lights up + zoom follow', [up, random], 8], ['wide', [wide], 4], ['lights down + wide', [down], 8], ['lights up', [up], 8], ['settled wide 2', [], 10]]);
}
async function measureHeadroom() {
  const port = 18783;
  const profile = path.join(out, 'edge-' + stamp);
  const edgeExe = path.join(process.env['ProgramFiles(x86)'], 'Microsoft/Edge/Application/msedge.exe');
  const edge = spawn(edgeExe, ['--headless=new', '--ignore-gpu-blocklist', '--enable-gpu-rasterization', '--hide-scrollbars',
    '--disable-renderer-backgrounding', '--disable-background-timer-throttling', '--disable-backgrounding-occluded-windows',
    '--autoplay-policy=no-user-gesture-required', '--disable-gpu-vsync', '--disable-frame-rate-limit',
    '--remote-debugging-port=' + port, '--user-data-dir=' + profile, '--window-size=2560,1440', 'about:blank'], { windowsHide: true, stdio: 'ignore' });
  let browser;
  try {
    let target;
    for (let i=0; i<60 && !target; i++) {
      await sleep(250);
      const targets = await fetch('http://127.0.0.1:' + port + '/json').then(r => r.json()).catch(() => []);
      target = targets.find(t => t.type === 'page' && t.url === 'about:blank');
    }
    assert(target && edge.exitCode === null);
    const version = await (await fetch('http://127.0.0.1:' + port + '/json/version')).json();
    browser = rpc(version.webSocketDebuggerUrl);
    const cdp = rpc(target.webSocketDebuggerUrl);
    const ev = async expression => (await cdp('Runtime.evaluate', { expression, returnByValue: true })).result.value;
    await cdp('Emulation.setDeviceMetricsOverride', { width: 2560, height: 1440, deviceScaleFactor: 1, mobile: false });
    await cmd(room, { cmd: 'wide' });
    await cmd(room, { cmd: 'director', on: false });
    if (room === 'auditorium') {
      await cmd(room, { cmd: 'phase', value: 'seating' });
      await cmd(room, { cmd: 'screen', value: 'auto' });
    }
    await cdp('Page.navigate', { url: roomUrl(room) });
    await sleep(40000);
    const visible = await ev(census);
    assert(visible.walkers > 0 && (room !== 'auditorium' || visible.seated >= 100));
    await ev('window.__times=[]; requestAnimationFrame(function tick(t){__times.push(t); requestAnimationFrame(tick)}); true');
    const steps = [];
    for (const [name, commands, seconds] of scenario()) {
      steps.push({ name, at: await ev('performance.now()') });
      for (const command of commands) await cmd(room, command);
      await sleep(seconds * 1000);
    }
    steps.push({ name: 'end', at: await ev('performance.now()') });
    const times = await ev('__times');
    assert(times.length > 100);
    await writeFile(path.join(out, room + '-uncapped.json'), JSON.stringify({ visible, steps, times }));
  } finally {
    if (browser) await browser('Browser.close').catch(() => {});
    if (edge.exitCode === null) {
      await sleep(1200);
      if (edge.exitCode === null) edge.kill();
    }
  }
}
async function measureObs() {
  await setup();
  if (recording) {
    result.encoderOutput = 'simple_file_output';
    assert((await obs('GetOutputStatus', { outputName: result.encoderOutput })).outputActive);
  }
  console.log(room, fps, condition, 'loading hidden for 30 s');
  await sleep(30000);
  const ev = await attach(room);
  const targets = await (await fetch('http://127.0.0.1:9333/json')).json();
  result.roomTargets = targets.filter(t => t.type === 'page' && t.url.startsWith(url + '/')).map(t => new URL(t.url).pathname);
  assert.equal(result.roomTargets.length, both ? 2 : 1);
  const off = both ? await attach(other) : null;
  result.before = await ev(census);
  if (off) result.otherBefore = await off(census);
  assert(result.before.hidden && result.before.walkers > 0, 'Hidden load failed: ' + JSON.stringify(result.before));
  if (full) assert((room === 'auditorium' ? result.before : result.otherBefore).keyed, 'Film aperture is closed');
  const gpu = spawn('nvidia-smi', ['--query-gpu=utilization.gpu,utilization.encoder,utilization.decoder,memory.used,clocks.gr', '--format=csv,noheader,nounits', '-lms', '250'], { windowsHide: true });
  child.push(gpu);
  let pending = '';
  result.gpu = [];
  gpu.stdout.on('data', b => {
    const lines = (pending + b).split(/\r?\n/); pending = lines.pop();
    for (const line of lines) if (line.trim()) result.gpu.push([Date.now(), ...line.split(',').map(s => Number.isFinite(+s) ? +s : null)]);
  });
  await ev(`window.__cut=[]; requestAnimationFrame(function tick() {__cut.push(performance.now()); if (!window.__cutDone) requestAnimationFrame(tick)}); true`);
  result.cutStats0 = await stats();
  result.cutAt = await ev('performance.now()');
  await program(scenes[room]);
  await sleep(12000);
  result.cutTimes = await ev('window.__cutDone=true; __cut');
  result.cutStats1 = await stats();
  assert(result.cutTimes.some(t => t >= result.cutAt), 'No visible frames after cut');
  await sleep(28000);
  result.visible = await ev(census);
  if (off) result.otherHidden = await off(census);
  assert(!result.visible.hidden && result.visible.walkers > 0 && (!off || result.otherHidden.hidden));
  if (room === 'auditorium') assert(result.visible.seated >= 100, 'Full-house seed did not seat 100: ' + JSON.stringify(result.visible));
  console.log('visible', JSON.stringify(result.visible));
  await ev(`window.__times=[]; requestAnimationFrame(function tick(t){__times.push(t); if (!window.__done) requestAnimationFrame(tick)}); true`);
  result.steps = [];
  for (const [name, commands, seconds] of scenario()) {
    result.steps.push({ name, stats: await stats(), at: await ev('performance.now()') });
    for (const c of commands) await cmd(room, c);
    await sleep(seconds * 1000);
  }
  result.steps.push({ name: 'end', stats: await stats(), at: await ev('performance.now()') });
  result.times = await ev('window.__done=true; __times');
  result.end = await ev(census);
  if (full) {
    const aud = room === 'auditorium' ? ev : off;
    assert((await aud(census)).keyed);
    assert(result.steps.every(s => s.stats.media.mediaState === 'OBS_MEDIA_STATE_PLAYING') && new Set(result.steps.map(s => s.stats.media.mediaCursor)).size > 2, 'Film cursor did not advance throughout scenario');
  }
  assert(result.times.length > 100 && result.gpu.length > 100, 'Incomplete samples');
  if (recordStarted) { result.record = await obs('StopRecord'); recordStarted = false; }
  await mkdir(out, { recursive: true });
  await writeFile(path.join(out, [room, fps, condition, repeat].filter(Boolean).join('-') + '.json'), JSON.stringify(result));
  console.log('completed', room, fps, condition);
}
try {
  if (uncapped) await measureHeadroom();
  else await measureObs();
} finally {
  if (recordStarted) await obs('StopRecord').catch(console.error);
  for (const c of child) c.kill();
  for (const ws of sockets) ws.close();
}
