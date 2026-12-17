'use strict';

// Builds the shareable "DinkDonk Cinema" package: the lobby (lobby.html) and the auditorium (auditorium.html) with only
// the art they load, the standby server, the OBS film-screen bridge, the DSA chat relay, ready-to-import OBS scene
// collections (1080p / 1440p / 2160p) and one START.bat. The live files here are only read, never changed.
// Usage: node package/build.js [--out <folder>] [--no-zip] [--zip-dir <folder>] [--base-package <previous extracted package>]
// Output: ..\dist\DinkDonk-Cinema\ and ..\dist\DinkDonk-Cinema.zip (next to the standby folder's parent).

const fs = require('node:fs');
const path = require('node:path');
const { execFileSync } = require('node:child_process');
const { artFiles } = require('./art');
const { eventFiles, extrasFiles, shaderFile, lookGuide } = require('./cinema-release');

const STANDBY = path.resolve(__dirname, '..');
const SHADER = 'C:/Program Files/obs-studio/data/obs-plugins/obs-shaderfilter/examples/corner-pin.shader';

const args = process.argv.slice(2);
const OUT = path.resolve(args.includes('--out') ? args[args.indexOf('--out') + 1] : path.join(STANDBY, '..', 'dist', 'DinkDonk-Cinema'));
const baseIndex = args.indexOf('--base-package');
if (baseIndex !== -1 && (!args[baseIndex + 1] || args[baseIndex + 1].startsWith('--'))) throw Error('Expected an extracted package after --base-package');
const base = baseIndex === -1 ? null : path.resolve(args[baseIndex + 1]);
if (base && (!fs.existsSync(path.join(base, 'START.bat')) || [path.relative(OUT, base), path.relative(base, OUT)].some(p => !p || (!path.isAbsolute(p) && p.split(path.sep)[0] !== '..')))) {
  throw Error('The base package and output must be separate package directories.');
}
// Isolated GL rehearsal only. Never replace a release, a previous build or a live file.
const glQA = args.includes('--gl-qa');
if (glQA && (!base || !args.includes('--out') || !OUT.startsWith(path.join(STANDBY, 'cache') + path.sep) ||
    fs.existsSync(OUT) || fs.existsSync(OUT + '.zip'))) throw Error('Use --base-package and a fresh --out under cache/ for --gl-qa');
const template = base && path.join(base, 'obs', 'DinkDonk Cinema 1440p.json');
const RELAY = base ? path.join(base, 'chat-relay') : path.join(process.env.USERPROFILE || '', 'Desktop', 'customchat', 'destinygg-obs-overlay');
const OBS_SCENES = template || path.join(process.env.APPDATA || '', 'obs-studio', 'basic', 'scenes', 'Moobies_1440p_poll.json');
const SCREENS = path.join(OUT, 'screens');

const log = (...a) => console.log(...a);
const fail = (msg) => { console.error(`build failed: ${msg}`); process.exit(1); };
let bytes = 0;

function copy(from, to) {
  fs.mkdirSync(path.dirname(to), { recursive: true });
  fs.copyFileSync(from, to);
  bytes += fs.statSync(to).size;
}
function copyTree(from, to, skip = () => false) {
  for (const e of fs.readdirSync(from, { withFileTypes: true })) {
    const a = path.join(from, e.name), b = path.join(to, e.name);
    if (skip(a, e)) continue;
    if (e.isDirectory()) copyTree(a, b, skip);
    else copy(a, b);
  }
}
// A text edit that must apply exactly once, so a changed source fails the build instead of shipping unpatched.
function patch(file, from, to) {
  const s = fs.readFileSync(file, 'utf8');
  if (s.split(from).length !== 2) fail(`patch target not found once in ${path.relative(OUT, file)}: ${from}`);
  fs.writeFileSync(file, s.replace(from, to));
}

// ---------- 0. clean ----------
if (fs.existsSync(OUT)) {
  if (!fs.existsSync(path.join(OUT, 'START.bat'))) fail(`${OUT} exists and does not look like an earlier build; not touching it`);
  fs.rmSync(OUT, { recursive: true, force: true });
}
fs.mkdirSync(SCREENS, { recursive: true });

// ---------- 1. pages, server, bridge ----------
// (poll-draft.js: the server requires it since 7 Nov; the userscript is what the server hands out for the poll builder)
// (movie-suggest.js + movie-test-list.js: chat movie suggestions, required by the server since 15 Nov 2026)
for (const f of ['cinema-3d.html', 'lobby.html', 'auditorium.html', 'control.html', 'standby-server.js', 'dinkdonk.js', 'poll-draft.js', 'movie-suggest.js', 'movie-test-list.js', 'obs-bridge.js', 'lan-proxy.js',
  'userscripts/dinkdonk-poll-draft.user.js']) {
  copy(path.join(STANDBY, glQA && f === 'lobby.html' ? 'lobby-qa.html' : f), path.join(SCREENS, f));
}
copyTree(path.join(STANDBY, 'vendor', 'three'), path.join(SCREENS, 'vendor', 'three'));
copyTree(path.join(STANDBY, 'shared'), path.join(SCREENS, 'shared'));
copyTree(path.join(STANDBY, 'assets'), path.join(SCREENS, 'assets'));
for (const file of [...eventFiles, ...extrasFiles]) copy(path.join(STANDBY, file), path.join(SCREENS, file));
copy(path.join(STANDBY, shaderFile), path.join(SCREENS, shaderFile)); // the running OBS bridge reads its own copy
// last good dinkdonk.mov data, so the screens have film titles before the first refresh
if (fs.existsSync(path.join(STANDBY, 'cache', 'dinkdonk.json'))) copy(path.join(STANDBY, 'cache', 'dinkdonk.json'), path.join(SCREENS, 'cache', 'dinkdonk.json'));
fs.writeFileSync(path.join(SCREENS, 'index.html'),
  '<!doctype html><meta charset="utf-8"><title>DinkDonk Cinema</title><meta http-equiv="refresh" content="0; url=control.html">\n');

// the bridge points the corner-pin filter at the shader shipped in obs\ instead of an OBS install path
patch(path.join(SCREENS, 'obs-bridge.js'), `const SHADER = '${SHADER}';`,
  "const SHADER = path.join(__dirname, '..', 'obs', 'corner-pin.shader').replace(/\\\\/g, '/');");
copy(base ? path.join(base, 'obs', 'corner-pin.shader') : SHADER, path.join(OUT, 'obs', 'corner-pin.shader'));
for (const file of [shaderFile, lookGuide]) copy(path.join(STANDBY, file), path.join(OUT, 'obs', path.basename(file)));

// ---------- 2. art: only what the two pages load ----------
const art = artFiles(STANDBY, fail);
for (const rel of art.files) copy(path.join(STANDBY, rel), path.join(SCREENS, rel));
log(`auditorium draft ${art.draft}: ${art.audCount} files from ${art.audArt}`);
log(`3D world: ${art.worldCount} files, ${art.worldBytes} bytes`);

// ---------- 3. chat relay (DSA OBS overlay) ----------
if (!fs.existsSync(path.join(RELAY, 'server.js'))) fail(`chat relay not found at ${RELAY}`);
copyTree(RELAY, path.join(OUT, 'chat-relay'), (a, e) => /tests?\.c?js$/i.test(e.name) || e.name === 'start-unix.sh');

// ---------- 4. OBS scene collections ----------
// From the live collection: the two cinema scenes and the lobby/film sub-scenes, with their sources, plus the Film
// fullscreen scene and the auditorium's colour key (below). Everything else (the movie scene, audio devices, scripts,
// projectors, other filters) stays out; the bridge creates the corner-pin filter.
const live = JSON.parse(fs.readFileSync(OBS_SCENES, 'utf8'));
const byName = Object.fromEntries(live.sources.map((s) => [s.name, s]));
const SCENES = ['DinkDonk Cinema', 'Lobby + Poll setup', 'Lobby (src)', 'Film screen (src)'];
// OBS adds " 2" to a duplicated or re-made scene (8 Nov 2026 the live one became "Lobby + Poll setup 2", lobby only):
// take the live one under whatever number, and ship it under the plain name (owner's choice, 8 Nov)
if (!byName[SCENES[1]]) {
  // (9 Nov 2026 the live one is called just "Lobby", still holding "Lobby (src)")
  const alt = live.sources.find((s) => s.id === 'scene' && /^Lobby \+ Poll setup \d+$/.test(s.name))
    || live.sources.find((s) => s.id === 'scene' && s.name === 'Lobby' && (s.settings.items || []).some((it) => it.name === 'Lobby (src)'));
  if (alt) { byName[SCENES[1]] = { ...alt, name: SCENES[1] }; log(`OBS scene "${alt.name}" ships as "${SCENES[1]}"`); }
}
const DROP = new Set(['Poll setup label']);   // a scratch text label ("testing")
for (const n of SCENES) if (!byName[n]) fail(`scene "${n}" missing from ${OBS_SCENES}`);
// The screen shots T1/T2/T3 (Brief 102) need two things the poll collection predates: the "Film fullscreen" scene (T1
// ends with a cut to it) and the colour key on the auditorium's browser source (for T2/T3 the bridge moves the film under
// the keyed page, so heads and seat backs stay in front). Both come from the live "transitions" collection, which
// start-all.bat loads since 15 Nov 2026; the build stops if either is missing (Codex audit 15 Nov 2026, C2).
const OBS_SHOTS = template || path.join(process.env.APPDATA || '', 'obs-studio', 'basic', 'scenes', 'Moobies_1440p_transitions.json');
if (!fs.existsSync(OBS_SHOTS)) fail(`${OBS_SHOTS} not found: the screen shots' Film fullscreen scene and colour key come from it`);
const shotsBy = Object.fromEntries(JSON.parse(fs.readFileSync(OBS_SHOTS, 'utf8')).sources.map((s) => [s.name, s]));
const FULL = 'Film fullscreen';
if (!shotsBy[FULL]) fail(`scene "${FULL}" missing from ${OBS_SHOTS}`);
for (const it of shotsBy[FULL].settings.items) if (!byName[it.name]) fail(`"${FULL}" shows "${it.name}", which ${OBS_SCENES} lacks`);
byName[FULL] = shotsBy[FULL];
SCENES.push(FULL);
const AUD = byName['DinkDonk Cinema'].settings.items.map((it) => byName[it.name]).find((s) => s?.id === 'browser_source')?.name;
const KEY = (shotsBy[AUD]?.filters || []).find((x) => /^(color|chroma)_key_filter/.test(x.id) && x.enabled);
if (!AUD || !KEY) fail(`no enabled colour key on the auditorium browser source "${AUD}" in ${OBS_SHOTS}`);
const W0 = live.resolution?.x || 2560;

function collection(w, h) {
  const f = w / W0, keep = new Set(SCENES), sources = [];
  for (const n of SCENES) for (const it of byName[n].settings.items) if (!DROP.has(it.name)) keep.add(it.name);
  for (const n of keep) {
    const s = structuredClone(byName[n]);
    s.filters = s.name === AUD ? [structuredClone(KEY)] : [];   // (only the auditorium's colour key; the bridge adds the corner pin)
    delete s.hotkeys;
    if (s.id === 'scene') {
      s.settings.items = s.settings.items.filter((it) => !DROP.has(it.name)).map((it) => {
        it.pos = { x: Math.round(it.pos.x * f), y: Math.round(it.pos.y * f) };
        if (it.bounds_type) it.bounds = { x: Math.round(it.bounds.x * f), y: Math.round(it.bounds.y * f) };
        else if (it.name === 'Poll builder') it.scale = { x: it.scale.x * f, y: it.scale.y * f };   // keep the site's own layout width
        for (const k of ['crop_left', 'crop_top', 'crop_right', 'crop_bottom']) if (it[k]) it[k] = Math.round(it[k] * f);
        return it;
      });
    }
    if (s.id === 'browser_source' && /^http:\/\/127\.0\.0\.1:18770\//.test(s.settings.url)) {
      s.settings.url = s.settings.url.replace('/roxy.html', '/lobby.html');   // renamed 05 Nov; the package has no redirect stub
      s.settings.width = Math.round(s.settings.width * f);
      s.settings.height = Math.round(s.settings.height * f);
    }
    if (s.id === 'game_capture') {
      // any VLC window, whatever skin or film title (the live setup matches the skinned window by class)
      s.settings.window = 'VLC media player:Qt5QWindowIcon:vlc.exe';
      s.settings.priority = 2;
    }
    sources.push(s);
  }
  return {
    name: `DinkDonk Cinema ${h}p`, sources, groups: [],
    scene_order: SCENES.map((name) => ({ name })),
    current_scene: 'DinkDonk Cinema', current_program_scene: 'DinkDonk Cinema',
    current_transition: 'Fade', transition_duration: 300, transitions: [], quick_transitions: [], saved_projectors: [],
    preview_locked: false, scaling_enabled: false, modules: {}, resolution: { x: w, y: h }, version: live.version,
  };
}
for (const [w, h] of [[1920, 1080], [2560, 1440], [3840, 2160]]) {
  fs.writeFileSync(path.join(OUT, 'obs', `DinkDonk Cinema ${h}p.json`), JSON.stringify(collection(w, h), null, 2));

  // Optional single-source collection. OBS stores scene items from bottom to top.
  const world = collection(w, h);
  world.name = 'DinkDonk Cinema 3D ' + h + 'p';
  const keep = new Set(['DinkDonk Cinema', FULL, 'Film screen (src)', AUD]);
  for (const src of world.sources) if (keep.has(src.name) && src.id === 'scene' && src.name !== 'DinkDonk Cinema')
    for (const item of src.settings.items) keep.add(item.name);
  world.sources = world.sources.filter(s => keep.has(s.name));
  world.scene_order = world.scene_order.filter(s => keep.has(s.name));
  const browser = world.sources.find(s => s.name === AUD);
  browser.filters = [];
  Object.assign(browser.settings, { url: 'http://127.0.0.1:18770/cinema-3d.html?everyone=1',
    width: w, height: h, shutdown: false, restart_when_active: false });
  const scene = world.sources.find(s => s.name === 'DinkDonk Cinema');
  const items = scene.settings.items;
  scene.settings.items = ['Film screen (src)', AUD].map(name => {
    const item = items.find(it => it.name === name);
    if (!item) fail('Missing 3D scene item ' + name);
    item.visible = name === AUD;
    return item;
  });
  fs.writeFileSync(path.join(OUT, 'obs', world.name + '.json'), JSON.stringify(world, null, 2));
}

// ---------- 5. launcher + readme ----------
copy(path.join(__dirname, 'START.bat'), path.join(OUT, 'START.bat'));
copy(path.join(__dirname, 'README.txt'), path.join(OUT, 'README.txt'));

log(`package: ${OUT} (${(bytes / 1048576).toFixed(0)} MB)`);

// ---------- 6. zip ----------
if (!args.includes('--no-zip')) {
  const dir = args.indexOf('--zip-dir');
  const zip = dir < 0 ? OUT + '.zip' : path.resolve(args[dir + 1], path.basename(OUT) + '.zip');
  if (dir >= 0) {
    if (fs.existsSync(zip)) fail('Choose a fresh zip destination');
    fs.mkdirSync(path.dirname(zip), { recursive: true });
  } else fs.rmSync(zip, { force: true });
  // Windows' own bsdtar writes real zips; a Git Bash tar earlier on PATH would write a tar named .zip
  const tar = path.join(process.env.SystemRoot || 'C:\\Windows', 'System32', 'tar.exe');
  execFileSync(tar, ['-a', '-c', '-f', zip, '-C', path.dirname(OUT), path.basename(OUT)], { stdio: 'inherit' });
  log(`zip: ${zip} (${(fs.statSync(zip).size / 1048576).toFixed(0)} MB)`);
}
