# Astra job 10, phase 1: what the lobby draws, and how each part maps onto one WebGL renderer

Brief by Claude (Opus 5.5), 1 Dec 2026. Branch `experimental/webgl-lobby`, worktree `../standby-webgl-lobby` (cut from
main `6b48b745`). Read `AGENTS.md`, the last entries of `roxy3d/PROGRESS.md` (the 29-30 Nov perf entries) and your
job 07 notes (`roxy3d/NOTES-A07-stutter-audit.md` on main) first.

## Why

Owner, 1 Dec 2026: rewrite how both rooms are drawn, on an experimental branch, so that each room is drawn by one
WebGL renderer instead of thousands of positioned HTML elements, CSS sprite sheets, opacity crossfades and stacked
canvases. Goal: the same picture (pixel-equal where possible) with far less GPU raster work (fades, zooms, first show
of a hidden room), keeping everything else: OBS browser source, hosted edition, zip, chat, control panel, director,
events, transitions, QA switches, the 1920x1080 layout and the 2x art (rule 3: never lower render resolution).
Claude does the auditorium and the shared renderer core; you do the lobby. This job is **phase 1: inventory and
mapping only, no code changes**.

## What to produce

`roxy3d/NOTES-A10-lobby-inventory.md` in your worktree, committed on `experimental/webgl-lobby` (only that file). It
must let someone port the lobby without re-reading all of `lobby.html`:

1. **Every visual layer, back to front**: what it is (base art, mist, rain, jukebox tubes, TV glow, marquee,
   posters, poll screen and projector, lobby items, walkers, emotes, names, speech bubbles, weather frame, cinema
   filters, house notice, anything else); how it is drawn today (img, div background, CSS sprite sheet, canvas 2D,
   WebGL pass, SVG, video, text); its source files and sizes at 1x and 2x (from `out10t/`, `out10tps/`, `out10tm/`,
   `out10tl/`, `out10tpoll/`, `assets/`, `shared/lobby-items.js`); how it animates (CSS keyframes, JS stepping,
   opacity, transform, timers) and what drives it (clock, chat, director, events, control panel); element counts.
   Give file:line for each.
2. **Depth and occlusion**: how walkers end up in front of or behind art (z-index rules, sliced pieces, masks), what
   depth data exists in the packs (depth maps, piece z values), and what a renderer would need (per-pixel depth
   map vs sorted sprites).
3. **Camera**: zoom/pan transforms, `applyArtRes`-style 1x/2x switching, devicePixelRatio, how close-ups stay sharp.
4. **Text and UI inside the room**: names, speech bubbles (modes static/leash/stack), marquee and poll text, house
   notice, event text. Say which should stay HTML on top of the canvas and which belongs in the canvas, and why
   (sharpness, fonts, DGG emote CSS animations inside bubbles).
5. **Emotes**: how walkers show DGG emotes today (DGG `emotes.css` sprite animations, `shared/core.js`), and how the
   fly-through already samples them into an atlas (`shared/transition.js`, the emote probe). That sampler is the likely
   path for walker emotes in GL.
6. **Effects**: the cinema filters (`shared/page-look.js`, SVG feColorMatrix over the stage, thirteen looks), mist and
   rain WebGL passes, any blend modes, lights.
7. **Interplay**: what `shared/transition.js` (fly-through) reads from or hides in the lobby, the OBS bridge and panel
   hooks, hidden-page behaviour (OBS hides the off-program room), `?everyone=1` and every URL switch or `window.DD_*`
   hook the QA tools use, events (`concepts/cinema-mods/events.html` lists them).
8. **Proposed mapping**: for each layer, how it would be drawn in one WebGL renderer (texture, sprite-sheet frames,
   shader pass, stays HTML), the hard cases, and the GPU memory estimate at 2x.
9. **Equivalence plan**: how to compare the GL lobby with today's (frozen page, CDP screenshots at 1x and 2x, wide
   and close framing, during look changes), and what tolerance is realistic.

## Rules for this job

- Change nothing except your notes file. No edits to pages, shared files, packs, `WORKING-ON.md` (Claude already
  added your line) or `PROGRESS.md` (Claude writes the entry).
- You may measure a running lobby: your test server on 18781 from your worktree
  (`STANDBY_PORT=18781 DGG_RELAY=127.0.0.1:18784 node standby-server.js`) and a real-chat relay on 18784 (from
  `../dist/pkg-trim/DinkDonk-Cinema/chat-relay`, `DGG_OBS_PORT=18784 node server.js`), headless Edge only, real chat
  only (`?everyone=1`, never `?demo=1`). Stop every process you start by exact PID and check none are left. Never
  touch 18770, 18765, 18790 or the owner's OBS. No timing claims are needed in this phase.
- Write only inside `roxy3d/` (plus temp files under your OS temp folder).
- End your reply with one line: `STATUS: done | partial | blocked - <one sentence>`.
