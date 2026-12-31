'use strict';

// Both editions use the same world. Some original packs also supply animation
// sheets and layout data. Never copy a pack wholesale or follow its old plates.
const fs = require('node:fs');
const path = require('node:path');

function artFiles(standby, fail = message => { throw Error(message); }) {
  const support = new Set();
  function add(name) {
    if (!/^[\w.-]+(?:\/[\w@.-]+)+$/.test(name) || name.includes('..')) fail('Invalid art path: ' + name);
    const rel = 'roxy3d/' + name;
    if (!fs.existsSync(path.join(standby, rel))) fail('Missing world support file: ' + rel);
    support.add(rel);
    return rel;
  }
  function manifest(pack) {
    return JSON.parse(fs.readFileSync(path.join(standby, add(pack + '/manifest.json')), 'utf8'));
  }
  // Include both scales for changes in pixel density and for sprite fallbacks.
  function sprites(pack, spec) {
    if (typeof spec === 'string') {
      if (/^[\w@./-]+\.png$/i.test(spec)) add(pack + '/' + spec);
    } else if (spec && typeof spec === 'object') {
      for (const value of Object.values(spec)) sprites(pack, value);
    }
  }

  // The shared room and three-aud-life agree on physical seats. three-shots
  // replays the camera matrices using the GLB and the live audience.
  add('qa11/cinema_layout_16.json');
  add('qa11/cinema_layout_14.json'); // concepts/seating-plan/plan.js reads the same rows here
  for (const shot of ['T1','T2','T3']) add('aud101/page/xmas/' + shot + '-camera.json');
  sprites('out10', manifest('out10').items);
  sprites('out10taud', manifest('out10taud').sheets);

  // cinema-3d.html, three-crowd and three-scenery. Keep rare events, manual
  // settings and every traffic direction, even when absent from a short visit.
  const pack = 'out10x9', m = manifest(pack);
  add('out10bounds/' + pack + '-bounds.json');
  add('out10x9m/marquee.json');
  add('out10x9l/leader.json');
  add('out10x9ps/props.json');
  add('buddy138/buddy.png');   // the plush a claw winner carries
  add('buddy138/buddy@2x.png');
  for (const pass of ['catch','height','rim','light']) add(pack + '/' + pass + '.png');
  for (const key of ['scene_light','items','vehicles','cat','janitor','door_anims','restroom','wc_indicator',
    'wet_floor_sign','police_bar','steam','tv_yule','claw']) sprites(pack, m[key]);
  sprites(pack, [m.xmas.train, m.xmas.roof, m.xmas.snowman, m.xmas.icicles]);
  sprites(pack, m.prop_loops.filter(p => /^(popcorn_|menu_|soda_logo|tickets_letter_|steam_)/.test(p.name)));
  sprites(pack, m.street_states.overlays.filter(p => /^(dog_up|snarkers_up|snarkers_glint)$/.test(p.name)));
  sprites(pack + 'poll', manifest(pack + 'poll').render_layers);
  for (const [key, layer] of Object.entries(manifest(pack + 'items').layers)) {
    if (/^(gnome-|pigeon-fly|soda|nachos|tv-flicker)/.test(key)) sprites(pack + 'items', layer);
  }
  const world = threeArtFiles(standby, fail);
  const native = nativeArtFiles(standby, fail);
  const booth = boothArtFiles(standby, fail);
  const files = [...support, 'roxy3d/loop-peaks.json', ...world, THREE_MANIFEST, ...native, NATIVE_MANIFEST, ...booth, BOOTH_MANIFEST];
  const worldBytes = world.reduce((sum, rel) => sum + fs.statSync(path.join(standby, rel)).size, 0);
  return { files, worldCount: world.length, worldBytes };
}

// The manifest doubles as an exact allowlist. Never walk the working art folders.
const THREE_MANIFEST = 'package/three-v1.sha256';
function threeArtFiles(standby, fail = message => { throw Error(message); }) {
  const lines = fs.readFileSync(path.join(standby, THREE_MANIFEST), 'utf8').trimEnd().split(/\r?\n/);
  const files = new Set();
  for (const line of lines) {
    const match = /^([a-f0-9]{64})  (roxy3d\/(?:three-ktx2\.json|three\/(?:[\w-]+\/)+[\w.-]+\.(?:glb|png|bin|json|ktx2)))$/.exec(line);
    if (!match || files.has(match[2])) fail('Invalid or duplicate entry in ' + THREE_MANIFEST);
    const [, hash, rel] = match, file = path.join(standby, rel);
    if (!fs.existsSync(file) || require('node:crypto').createHash('sha256').update(fs.readFileSync(file)).digest('hex') !== hash)
      fail('Missing or corrupt 3D asset (check git lfs pull): ' + rel);
    files.add(rel);
  }
  const index = 'roxy3d/three-ktx2.json';
  if (!files.has(index)) fail('Missing 3D texture index');
  const {version, maps} = JSON.parse(fs.readFileSync(path.join(standby, index), 'utf8'));
  const hashes = new Map(lines.map(line => [line.slice(66), line.slice(0, 64)]));
  // The subway entrance and the cleaning cart (queue 128): plain PNG maps, listed by their own props.json.
  const props = 'roxy3d/three/props108/', list = props + 'props.json';
  const wanted = files.has(list) ? Object.values(JSON.parse(fs.readFileSync(path.join(standby, list), 'utf8')))
    .flatMap(p => [p.model, p.floor, ...Object.values(p.maps).flatMap(m => typeof m === 'string' ? m : Object.values(m))]) : [];
  const have = [...files].filter(f => f.startsWith(props));
  if (!wanted.length || have.length !== new Set(wanted).size + 1 || wanted.some(f => !files.has(props + f)))
    fail('Incomplete props108 list');
  if (version !== 1 || Object.keys(maps).length !== 179 || files.size - have.length !== 373 ||
      !files.has('roxy3d/three/p93a/panes.png') ||
      Object.keys(maps).filter(key => key.startsWith('buddy80/')).length !== 4 ||
      !files.has('roxy3d/three/route/camera.bin') || !files.has('roxy3d/three/route/travel.json') ||
      !files.has('roxy3d/three/p63/lobby.glb') || !files.has('roxy3d/three/aud/aud.glb'))
    fail('Incomplete 3D v1 manifest');
  for (const [png, map] of Object.entries(maps)) {
    if (!png.endsWith('.png') || map.file !== png.slice(0, -4) + '.ktx2' ||
        !map.sourceSha256 || !map.sha256 || hashes.get('roxy3d/three/' + png) !== map.sourceSha256 ||
        hashes.get('roxy3d/three/' + map.file) !== map.sha256)
      fail('Mismatched 3D texture pair: ' + png);
  }
  return [...files];
}

// The same 179 textures as BC7 blocks for graphics cards that read them directly (Astra job 105, 21 Dec 2026).
// three-materials.js falls back to the Basis files above, so every entry must replace exactly one of them.
const NATIVE_MANIFEST = 'package/native-bc7.sha256';
function nativeArtFiles(standby, fail = message => { throw Error(message); }) {
  const files = new Set();
  for (const line of fs.readFileSync(path.join(standby, NATIVE_MANIFEST), 'utf8').trimEnd().split(/\r?\n/)) {
    const match = /^([a-f0-9]{64})  (roxy3d\/native105\/(?:index\.json|([a-f0-9]{64})\.ktx2))$/.exec(line);
    if (!match || files.has(match[2]) || (match[3] && match[3] !== match[1])) fail('Invalid or duplicate entry in ' + NATIVE_MANIFEST);
    const [, hash, rel] = match, file = path.join(standby, rel);
    if (!fs.existsSync(file) || require('node:crypto').createHash('sha256').update(fs.readFileSync(file)).digest('hex') !== hash)
      fail('Missing or corrupt native texture: ' + rel);
    files.add(rel);
  }
  const index = 'roxy3d/native105/index.json';
  if (!files.has(index)) fail('Missing native texture index');
  const {version, maps} = JSON.parse(fs.readFileSync(path.join(standby, index), 'utf8'));
  const basis = Object.values(JSON.parse(fs.readFileSync(path.join(standby, 'roxy3d/three-ktx2.json'), 'utf8')).maps);
  if (version !== 1 || files.size !== 180 || Object.keys(maps).length !== basis.length ||
      basis.some(map => !files.has('roxy3d/native105/' + maps[map.sha256])))
    fail('Native textures do not match the 3D pack (rerun roxy3d/tools/stage-bc7-105.cjs)');
  return [...files];
}

// The projectionist's booth: 21 atlases, each a model, its data, a .webp and the same picture as BC7 blocks, and
// (but for the hall's walls) a -dim.webp for the light switches. Made by
// roxy3d/booth (bake.py, encode.py, compress.py); after a new bake: node package/booth-manifest.js
const BOOTH_MANIFEST = 'package/booth.sha256';
function boothArtFiles(standby, fail = message => { throw Error(message); }) {
  const files = new Set(), hash = file => require('node:crypto').createHash('sha256').update(fs.readFileSync(file)).digest('hex');
  for (const line of fs.readFileSync(path.join(standby, BOOTH_MANIFEST), 'utf8').trimEnd().split(/\r?\n/)) {
    const match = /^([a-f0-9]{64})  (roxy3d\/three\/booth\/[a-z0-9]+(?:\.(?:glb|json|webp|ktx2)|-dim\.webp))$/.exec(line);
    if (!match || files.has(match[2])) fail('Invalid or duplicate entry in ' + BOOTH_MANIFEST);
    const file = path.join(standby, match[2]);
    if (!fs.existsSync(file) || hash(file) !== match[1]) fail('Missing or corrupt booth file: ' + match[2]);
    files.add(match[2]);
  }
  const names = new Set([...files].map(file => path.basename(file).split(/[.-]/)[0]));
  if (names.size !== 21 || files.size !== 104) fail('Incomplete booth manifest');
  // the page can't tell an old .ktx2 from a new one: it must have been made from this very .webp
  const note = JSON.parse(fs.readFileSync(path.join(standby, 'roxy3d/three/booth/bc7.json'), 'utf8'));
  for (const name of names) for (const kind of ['webp', 'ktx2'])
    if (note[name]?.[kind] !== hash(path.join(standby, 'roxy3d/three/booth', name + '.' + kind))) fail('Stale booth texture (run compress.py): ' + name);
  return [...files];
}

module.exports = { artFiles, threeArtFiles, nativeArtFiles, boothArtFiles };
