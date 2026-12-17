'use strict';

// Which files the lobby (lobby.html) and the auditorium (auditorium.html) load at runtime, shared by the zip package
// (package/build.js) and the hosted edition (web/build.js). Returns paths relative to the standby folder.

const fs = require('node:fs');
const path = require('node:path');

const ART_EXT = /\.(png|webp|webm|jpg|avif|mp4|json)$/i;
const NOT_ART = /\.(md|txt|py|ps1|log)$/i;
const with2x = (rel) => { const m = rel.match(/^(.*)(\.[a-z0-9]+)$/i); return m ? [rel, `${m[1]}@2x${m[2]}`] : [rel]; };

function walkFiles(dir, base, out) {
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const a = path.join(dir, e.name);
    if (e.isDirectory()) walkFiles(a, base, out);
    else if (!NOT_ART.test(e.name)) out.push(path.relative(base, a).replace(/\\/g, '/'));
  }
}

function artFiles(standby, fail) {
  const files = [];
  // Native lobby foreground and depth maps for both seasons. Only runtime files.
  for (const pack of ['out10t', 'out10x9']) {
    files.push('roxy3d/out10bounds/' + pack + '-bounds.json');
    for (const f of ['_depth@2x.png', '_depth2@2x.png', 'foreground@2x.png', 'pieces.json']) {
      files.push('roxy3d/' + pack + 'depth/' + f);
    }
  }
  // The lobby (roxy3d/out10 + out10mist) is read through manifests that list everything, so those folders go in whole.
  // out10m is the street marquee's layer pack (marquee.json), drawn over out10 by lobby.html.
  // out10l is the "Dear Leader" poster's layer pack (leader.json), drawn over out10 and out10m by lobby.html.
  // out10p is the lobby props' layer pack (props.json: claw machine, jukebox, TV), drawn over those by lobby.html.
  // auditorium.html also loads roxy3d/out10/ (ITEM_ART), already covered.
  // out10r is the Brief 95 re-render (12 Nov 2026), the lobby's base and mist pack now (out10 stays for the auditorium's
  // item pictures and ?artdir=out10).
  // out10s (Brief 96, 13 Nov 2026) is the lobby's base now (claw machine in the arcade's place, the leftover page
  // drawings as pictures); out10ps its props pack (jukebox and TV). out10r and out10p stay for ?artdir=out10r.
  // out10t (Brief 104, 17 Nov 2026) is the second lobby look, the dark magenta/cyan "gamer lobby" (the panel's Lobby look,
  // or ?look=gamer), with its own mist maps and its layer packs out10tps (jukebox tubes, TV glow), out10tm (marquee body
  // and chase) and out10tl (poster body), named in its manifest (brief104.layer_packs).
  // 29 Nov 2026 (owner): the retired normal-lobby packs out10s, out10ps, out10r, out10mist, out10m, out10l and out10p are no
  // longer shipped (and no longer in git; history keeps them): the one lobby is out10t + its layer packs + out10tpoll
  // (the Blender poll screen), out10titems (lobby props) and out10taud (draft 15 auditorium props and optics).
  // out10 stays: the auditorium's ITEM_ART.
  // 6 Dec 2026 (owner): the Christmas lobby, revision 09 (out10x9 + its layer packs out10x9m/l/ps/poll and items
  // out10x9items, named in its manifest), is the lobby while lobby.html's XMAS is on; out10t stays for ?xmas=0 and for
  // January, when the makeover comes out.
  for (const dir of ['out10', 'out10t', 'out10tps', 'out10tm', 'out10tl', 'out10tpoll', 'out10titems', 'out10taud',
    'out10x9', 'out10x9m', 'out10x9l', 'out10x9ps', 'out10x9poll', 'out10x9items']) walkFiles(path.join(standby, 'roxy3d', dir), standby, files);
  // lobby.html (24 Nov 2026): how bright each light loop ever gets, so the page leaves out the ones that add next to
  // nothing (?loopmin=). Without the file every loop is drawn, as before. out10m/fold3 (the marquee's light folded
  // into the wall pictures) comes with out10m above.
  if (!fs.existsSync(path.join(standby, 'roxy3d/loop-peaks.json'))) fail('roxy3d/loop-peaks.json missing (node roxy3d/marquee/loop_peaks.mjs)');
  files.push('roxy3d/loop-peaks.json');

  // The auditorium (roxy3d/qa11, 2 GB of drafts) loads one draft: its layout JSON names every picture it needs.
  const aud = fs.readFileSync(path.join(standby, 'auditorium.html'), 'utf8');
  // (Christmas, 6 Dec 2026: the default reads `(XMAS ? '16' : '15')`; the shipped draft is the Christmas one, 16, and
  // draft 15 stays in git for ?xmas=0 locally and for January)
  const draft = aud.match(/\? q\.get\('draft'\) : (?:\(XMAS \? )?'(\d{2})'/)?.[1] || fail('default draft not found in auditorium.html');
  const audArt = aud.match(/const ART = '(roxy3d\/[^']+\/)';/)?.[1] || fail('ART folder not found in auditorium.html');
  const layoutRel = `cinema_layout_${draft}.json`;
  const wanted = new Set([layoutRel, ...with2x(`cinema_draft_${draft}.png`)]);
  // the WebGL room's depth maps (roxy3d/tools/room-depth.mjs; the default since 2 Dec 2026): occlusion of the chatters
  for (const d of ['_depth', '_depth2']) with2x(`cinema_draft_${draft}${d}.png`).forEach((r) => wanted.add(r));
  (function walk(o) {
    if (typeof o === 'string') { if (ART_EXT.test(o) && !/^(roxy3d|qa\d+)\//.test(o)) with2x(o).forEach((r) => wanted.add(r)); }
    else if (o && typeof o === 'object') Object.values(o).forEach(walk);
  })(JSON.parse(fs.readFileSync(path.join(standby, audArt, layoutRel), 'utf8')));
  let audCount = 0;
  for (const rel of wanted) {
    // the @2x guesses and provenance-only names may not exist
    if (fs.existsSync(path.join(standby, audArt, rel))) { files.push(audArt + rel); audCount++; }
  }
  // Christmas (6 Dec 2026, Astra job 27): while the pages' XMAS default is on, the builds carry the Christmas fly-through
  // (fly/transition-xmas/) and screen shots (aud101/page/xmas/), as they carry draft 16; the rainy sets stay local for
  // ?xmas=0 and for January
  const xmasDefault = /\(XMAS \? '\d{2}'/.test(aud);
  const fly = xmasDefault ? 'roxy3d/fly/transition-xmas' : 'roxy3d/fly/transition';
  // the lobby -> auditorium fly-through (shared/transition.js): packed video, camera table and the layout used to project its cards
  for (const rel of [`${fly}/transition.webm`, `${fly}/transition-camera.json`,
    'roxy3d/qa11/cinema_layout_13.json']) {
    if (!fs.existsSync(path.join(standby, rel))) fail(`fly-through file missing: ${rel}`);
    if (!files.includes(rel)) files.push(rel);
  }
  // the auditorium's screen shots T1 / T2 / T3 (Brief 102, shared/aud-shots.js): packed videos, cameras, screen corners,
  // the T2 hold plate and its depth
  const shots = xmasDefault ? 'roxy3d/aud101/page/xmas' : 'roxy3d/aud101/page/final';
  const shotFiles = ['T1.webm', 'T2.webm', 'T3.webm', 'T2r.webm', 'T3r.webm', 'T1-camera.json', 'T2-camera.json', 'T3-camera.json',
    't1_screen_corners.json', 't2_screen_corners.json', 't3_screen_corners.json',
    'hold_t2.png', 'hold_t2@2x.png', 'hold_t2.json', 'hold_t2_camera.json', 'hold_t2_depth_tiles.png'];
  for (const f of shotFiles) {
    if (!fs.existsSync(path.join(standby, shots, f))) fail(`screen shot file missing: ${shots}/${f}`);
    files.push(`${shots}/${f}`);
  }
  const world = threeArtFiles(standby, fail);
  files.push(...world, THREE_MANIFEST);
  const worldBytes = world.reduce((sum, rel) => sum + fs.statSync(path.join(standby, rel)).size, 0);
  return { files, draft, audArt, audCount, worldCount: world.length, worldBytes };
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
  if (version !== 1 || Object.keys(maps).length !== 179 || files.size !== 372 ||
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

module.exports = { artFiles, threeArtFiles };
