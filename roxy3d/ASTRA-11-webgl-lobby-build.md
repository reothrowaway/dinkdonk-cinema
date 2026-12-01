# Astra job 11 (phase 2a): the lobby drawn by WebGL, behind ?glroom=1

Brief by Claude (Opus 5.5), 1 Dec 2026. Branch `experimental/webgl-lobby`, worktree `../standby-webgl-lobby` (now
contains Claude's core, merged from `experimental/webgl-rooms` at `680180c7`). Read `AGENTS.md`,
`roxy3d/WEBGL-ROOMS-PLAN.md`, your own `roxy3d/NOTES-A10-lobby-inventory.md` and the WebGL parts of
`auditorium-qa.html` (search `GLROOM`, `glDraw`, `DD_GLAB`) first.

## Where things stand

The auditorium works behind `auditorium-qa.html?glroom=1`: `shared/gl-room.js` draws its lit/dim plate and every
chatter (shadow, emote from `shared/gl-emotes.js`, items, glasses, phones, litter) in one WebGL2 canvas placed under
`#cam`; HTML that stays (names, bubbles, screen, glow) draws above it. Occlusion there is one baked depth map, which is
exact for that room only because every auditorium slice is an opaque copy of the plate. Your inventory showed the
lobby is different (front glass, wall tops, stacked translucent pieces): **use your sorted back-to-front quad list for
the lobby**, as you proposed. A/B of one frozen moment: `?glab=1` + `window.DD_GLAB` (`freeze(on)`, `view('dom'|'gl')`,
`stats()`), captured with `../standby/roxy3d/qa-night/tools/glab.mjs` and scored with `gldiff.mjs` (copy them under
new names if you change them). Full house, 135 walkers: 3.4% of pixels differ by more than 8/255, almost all of it
animated emotes caught on different frames.

## What to build (phase 2a)

In `lobby-qa.html` only (never `lobby.html`), behind `?glroom=1` (default off), with `?glab=1` + `DD_GLAB` of the
same shape as the auditorium's:

1. A lobby renderer in a **new file `shared/gl-lobby.js`** (yours). Reuse `shared/gl-emotes.js` for emotes. Do not
   edit `shared/gl-room.js` or `shared/gl-emotes.js` (Claude is changing them); if you need something there, copy it
   into your file or write the change you need into your notes.
2. Drawn in GL: the plate (still is fine for 2a; say if you also do the light loop video), the main occluders (the
   151 placements, wall-top exceptions, seams), and the walkers (shadow, emote, carried items) interleaved with the
   occluders in the page's order, at the page's camera and full device resolution (rule 3: never lower it).
   Textures: multi-texture batching is your call (texture array, several draws, an art atlas); keep 2x art sharp.
3. Everything not drawn in GL yet stays as it is today, but must not end up wrongly on top of GL content (the
   auditorium hit this with litter: an HTML piece left in `#world` drew over the WebGL crowd). List what is still HTML.
4. A/B evidence in `roxy3d/NOTES-A11-webgl-lobby.md`: an A/A run (two DOM captures of one freeze) for the noise
   floor, then DOM vs GL of the same freeze, wide and one close-up, with `gldiff` numbers, the worst regions and why
   they differ; console errors (must be none new); GL stats (sprites/draw calls, ms per frame, texture memory).

No performance claims are needed in 2a; Claude times both rooms in the portable OBS later.

## Rules for this job

- Test on your ports only: server `STANDBY_PORT=18781 DGG_RELAY=127.0.0.1:18784 node standby-server.js` from your
  worktree, relay on 18784 (`../dist/pkg-trim/DinkDonk-Cinema/chat-relay`, `DGG_OBS_PORT=18784 node server.js`), headless
  Edge only, real chat only (`?everyone=1`, never `?demo=1`). For a full lobby you may copy
  `../standby-perf60/cache/room-state-18781.json` into your worktree's `cache/` (keep a copy of whatever is there).
  Stop everything you start by exact PID; never touch 18770, 18765, 18790, Claude's 18771-18779 or the owner's OBS.
- The GPU is shared: add one line to `../standby/WORKING-ON.md` while you run headless GPU batches and remove it
  when done (Claude times frames only when no such line is there).
- Commit your own files on `experimental/webgl-lobby` (`shared/gl-lobby.js`, `lobby-qa.html`, your notes, tools you
  add under `roxy3d/`). Do not edit `PROGRESS.md` (Claude writes the entry), `lobby.html`, `auditorium*.html` or other
  shared files.
- Codex weekly usage: pause at a clean point (committed, servers stopped) if 95% or more is used.
- End your reply with one line: `STATUS: done | partial | blocked - <one sentence>`.
