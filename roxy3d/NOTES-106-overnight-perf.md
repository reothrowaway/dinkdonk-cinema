# Overnight performance pass · 21-22 Dec 2026 (Claude)

Branch `perf/overnight-21dec`, worktree `standby-city`, from main `d745f523`. Uncapped (`?fps=0`), real chat through the
package relay (18776), test server 18778, muted headless Edge at 2560x1440, RTX 3050 laptop at its 75 W limit
(~1,650 MHz). GPU ms = WebGL timer per frame. Test script `cache/night/survey.mjs` (local): one short run per part of the
scene (weathers, City view, flights, events, poll, film, shots, filters).

## What changed

| Change | Before | After |
|---|---|---|
| Triangles the room camera can never see are left out (`shared/three-cut.js`, `shared/room-cut.bin`) | Snow wide 12.1 ms, Blizzard wide 17.5, auditorium 6.8 | 9.6, 13.4, 5.4 |
| Film push-in and pull-out: the light layers keep one raster (`.film-aperture #cam` had `will-change:auto`) | 22.7 ms GPU per frame, 49 ms GPU-process CPU, +1.2 GB VRAM | 7.6 ms, 11 ms |
| Emote poses are enlarged on the GPU from their native pixels (`shared/gl-emotes.js`) | 160-280 MB/s uploads, lobby 15.3 ms renderer CPU per frame, auditorium 36 frames over 33 ms in 9 s | 16-26 MB/s, 7.1 ms, 1 frame |
| First switch to Blizzard: the storm is built in the background after loading | 494 ms freeze | 40 ms worst frame |
| Background warm-up drew parts without the sky light, so three.js linked 20 programs nobody uses | 20 sync links after the reveal | 0 |
| First car, film cut-out, marquee fade: compiled before use | one compile on screen each | none |
| Auditorium queue check for everyone waiting (up to 270) on every frame; live-sampled emotes keep their probe element | 5 % and 7 % of the page's CPU | ~0, not re-measured alone |

The view cut: of 4.74 million still, opaque lobby triangles 2.48 million are kept, in the auditorium 0.57 of 1.13 million.
Checked on frozen frames, full against cut: 28 of 3.7 million pixels differ in the wide lobby (3 by more than 16 levels), 1-75
at eleven other positions up to 6.3x zoom, 0-24 in the auditorium. **Run `roxy3d/tools/room-cut.mjs` again after any change to a room
model, its vertex code or the load-time splits.** Until then the page notices the difference and draws that room in full
(console: `[three-cut] ... drawn in full`).

GPU enlargement against the old canvas cells: mean difference under 0.9 of 255 levels on every emote, mostly bilinear rounding.
Tints, hue filters, sleeping faces and pictures larger than their cell keep the canvas path.

Switches for comparing: `?cut=0`, `?emotegpu=0`, `?carwarm=0`.

## Tried and dropped

- Drawing opaque parts near to far (`setOpaqueSort`): -0.3 ms with the cut, but more program changes and CPU. By nearest corner or by
  triangle size: slower than three.js's own order.
- Skipping hidden triangles by an ID render alone: tiny triangles slip between the samples (missing neon sign). The corner depth test
  fixed it.
- The single 100-170 ms stall at the first event or lights-down of a page is Edge compiling its own drawing pipelines
  (`createGraphicsPipeline` in the GPU process). Once per page, not ours, may differ in OBS.
- GPU-process CPU per frame in uncapped auditorium runs swings 3-15 ms: `--disable-frame-rate-limit` makes the compositor thread
  spin. Judge by renderer CPU and the GPU main thread instead.

## Whole-scene check after round 1

| Moment | GPU ms per frame before | After |
|---|---:|---:|
| Lobby wide, Snow / Snowstorm / Blizzard | 12.1 / 12.4 / 18.1 | 9.6 / 9.8 / 13.9 |
| City view, Snow / Blizzard | 9.3 / 11.5 | 9.1 / 11.3 |
| Lobby events (eight) | 8.4-11.5 | 7.8-10.1 |
| Lobby with Curved CRT / Neon rain (heaviest filters) | 20.5 / 18.7 | 17.4 / 15.8 |
| Auditorium film push / pull-out | 20.1 / 21.6 | 6.2 / 8.0 |
| Auditorium events (six) | 7.3-9.0 | 6.2-8.3 |

- Paced at 60 fps, auditorium wide: main thread 4.9 -> 4.1 ms, board power 56 -> 32 W, no gap over 33 ms. The 100-260 ms gaps of
  uncapped auditorium runs (old and new code alike) are the page flooding the GPU queue at 150+ fps; they are gone when paced.
- Portable test OBS 32.2.2 (Chrome 127): both cuts active, no errors, film push at 60 fps with 58 % GPU use instead of 75-91 %.
- An independent read-only code review found two real defects (a cut left on in the other room while flying through the doorway;
  corridor trims built from the cut geometry) and five small ones. All fixed and checked: during both flights no mesh has its cut mounted.

## Round 2 (shipped 22 Dec 2026, main 13483f96)

- City view beyond zoom 0.6 has its own view cut (`city` in `shared/room-cut.bin`): made from the index without the backdrop, sampled at 16x
  the wide shot over 2.5 times its width, seen triangles plus their neighbours, meshes under 15,000 triangles whole. 4.65 -> 2.14
  million triangles, GPU 9.2 -> 8.15 ms in Snow, 11.35 -> 10.2 in Blizzard. 0-36 pixels over 4 levels at six zooms from 0.59 to 0.08.
  File 0.76 -> 1.36 MB.
- `room-cut.mjs` opens its page with `room=0`: with the film on in the shared room the page starts in the auditorium and the lobby map came
  out nearly full. It now also refuses an empty render, and gives the same file every time.
- Dropped: 32-bit float glow buffers (R11F_G11F_B10F), at most 0.2 ms and up to 9 levels of colour shift.
- Left in the lobby's 9.6 ms: about 3.3 without the lobby at all (glow 1.3, final pass 1.5, clear and resolve), the rest spread evenly.
  Page code takes 22 % of one core at 60 fps in the lobby, 12 % in the auditorium. Next lever: lighter geometry for the wide shot
  (Astra job 107).
- Beam dust drawn in the canvas (`shared/three-aud-dust.js`, `?dust=dom` = the 48 page elements). Endless page animations make the
  browser composite the whole picture at its own full rate. Held film shot paced at 30 fps, share of the full-power GPU (board load x
  clock): Edge 33 -> 20 %, board 24 -> 13 W. In the portable OBS at 30 fps, which drives the page itself, 28 -> 25 %. Same motes, paths, size and
  brightness at a fixed clock. Not drawn in flights, free camera and T1-T3, like the page layers. No other endless animation costs
  anything measurable in the lobby or the seated auditorium.
- The hidden room's matrices are no longer composed every frame (not measured alone).
- Soak (first one, early in the night), 42 minutes at 30 fps with real chat, events, director, flights, film and all three snowfalls: heap 34-56 MB, 99 programs,
  201-203 textures, 838-841 geometries at the end, VRAM flat at 3.3-3.95 GB board-wide, no errors, longest frame 64 ms.
- First event of a page inside OBS: longest frame 32 ms. The 150 ms hitch is Edge only.
- Full Blizzard: surfaces wholly under the drifts skip their shading (`buried` in `shared/three-materials.js`). 13.6 -> 12.2 ms,
  pixel-identical.
- The storm's noise comes from a woven texture made once at start (`weave` in `shared/three-snow.js`) instead of hashes per pixel, for snow, winter
  and City shaders. Blizzard 12.2 -> 11.0 ms, City 8.15 -> 8.1 in Snow and 10.2 -> 9.8 in Blizzard. Looks the same. Only the finest grain differs, beyond
  1,024 cells from the origin.
- Astra job 107 merged (`shared/room-wide.bin`, `?lod=0` = off): the wide shot leaves out triangles that no pixel sample touches. Lobby cut
  2.48 -> 1.32 million, auditorium 0.57 -> 0.29. My repeat, three alternating pairs: Snow 9.45 -> 9.2 ms, Blizzard 10.95 -> 10.65. Frozen frames differ no more
  than two frames of the same version do. +14 MB graphics memory. Works at 2560x1440 and 1920x1080 only, elsewhere the normal cut stays.
  **After a model or shader change run `room-cut.mjs`, then `room-wide.mjs`.**
- Dropped: glow passes merged into one (0.1-0.2 ms); contact shadow in the auditorium without the matrix (no measurable gain);
  hiding the parked room's page layers (none).
- Curved CRT (+8 ms) and Neon rain (+6 ms) stay the heaviest filters. In CRT the lens bend costs about 5 ms. The look needs
  it, so it stays. Both are off by default.
  Why: the bent picture is used three times in the filter and the browser works it out again for each use (about 1.6 ms each). Lead, not done: put
  the lens on the stage and the rest of the filter on an element around it. A prototype saved 2 ms of 17, but needs a new wrapper and rescaled sizes.
- The canvas itself no longer runs 4x multisampling (`?aa=1` = as before). The room is smoothed in its own HDR buffer before it gets
  there. Snow 9.2 -> 8.85 ms, Blizzard 10.8 -> 9.9, auditorium 0.1-0.3 less, about 120 MB less graphics memory by size. The hard slanted
  edges drawn after the room now smooth themselves by exact pixel coverage: the film cut-out (`shared/three-aud.js`), posters, the TV
  and the open poll picture (`framed()` in `shared/three-crowd.js`). **A new opaque picture on a wall needs `hard=true` around its
  `sprite()` call in `shared/three-scenery.js`.** One frozen frame drawn both ways, crowd and flakes included, before the picture edges were
  fixed: 0.01-0.1 % of the pixels differ by more than 4 levels. Close stills of poster, TV and poll look like the old ones.
- Room textures drop their unpacked copy in RAM after the upload (`tex.onUpdate` in `shared/three-materials.js`): page process
  2,380 -> 1,160 MB.
- First flight: its path is loaded and the corridor trimmed in the background once both rooms are ready, instead of when you press Fly. That
  was a 170 ms stop in the page's own code plus one shader compile, live version included. The trimming marks each vertex once and gives
  identical geometry (60 test meshes, old against new).
- Dropped: drawing the marquee front solid while it isn't fading (no gain, one compile hitch).

## Whole-scene check of the final branch

| Moment | GPU ms before the night | Round 1 (live) | Branch |
|---|---:|---:|---:|
| Lobby wide, Snow / Snowstorm / Blizzard | 12.1 / 12.4 / 18.1 | 9.6 / 9.8 / 13.9 | 8.8 / 9.1 / 10.3 |
| Lobby close, Blizzard | 13.5 | 11.3 | 8.5 |
| City view, Snow / Blizzard | 9.3 / 11.5 | 9.1 / 11.3 | 7.6 / 8.6 |
| City back to the lobby, Blizzard | 16.1 | 15.3 | 11.0 |
| Lobby events (eight) | 8.4-11.5 | 7.8-10.1 | 7.3-8.8 |
| Flight to the auditorium | 6.3-6.6 | 4.9-5.9 | 4.8-5.0 |
| Auditorium film push / pull-out | 20.1 / 21.6 | 6.2 / 8.0 | 6.3 / 6.9 |
| Auditorium events (six) | 7.3-9.0 | 6.2-8.3 | 6.2-7.3 |
| Curved CRT / Neon rain | 20.5 / 18.7 | 17.4 / 15.8 | 16.6 / 14.8 |

91 cases, no console errors. The auditorium flips between two GPU speeds (4.4 and 6.0 ms, before 4.7 and 6.3) from run to run in every version.

## Start of the page (branch)

Warm start in a normal browser at the 30 fps cap, navigation to reveal, back to back: **7.1 -> 4.7-5.1 s**. A cold start (new browser, no
shader cache) varies between 8.2 and 10.7 s, before and after: it waits for shader compiling.

- The BC7 textures are downloaded and unpacked in two background threads (`shared/ktx2-worker.js`, `?ktxworker=0` = on the page): 0.9-1.3 s.
  All 179 textures have identical bytes and settings either way. If a worker fails, the page unpacks as before.
- Faces get up to 24 ms per frame while the loading card covers the page, instead of 3.5 (`shared/gl-emotes.js`): 1.3 s. Unchanged after
  the reveal.
- Because the page appears about 3 s earlier, work that used to end behind the card landed in view: one frame of 150-160 ms in OBS. The
  hidden auditorium now seats its people a few per frame (`fillSlowly` in `shared/three-aud-life.js`; in one step when it is on screen or the
  card is up), decoded emote frames share 8 ms per page frame (`decodeTurn` in `shared/gl-emotes.js`), the corridor is trimmed over several
  frames, and texture memory goes back at once (`ArrayBuffer.transfer`). First 50 s after the reveal in OBS: 30 fps, longest frame 50-65 ms, the
  same as before the night (45-67).
- The Blizzard road's grid is written directly instead of through `PlaneGeometry` (41 -> 6 ms, every x, z and index identical), and background parts are
  compiled in parallel before their first hidden draw. One 65 ms frame about 5 s after the reveal stays in some starts: the driver's own work at the
  road's first draw, the same in the live version.
- Splitting meshes at load asks once per corner instead of once per triangle corner (identical in 30 test meshes, 40 % less work).
- Dropped: skipping three.js's shader log round trips (no gain); compiling the lobby's shaders while its textures load (the
  graphics process does both on one thread, so the textures waited instead); unpacking the models in background
  threads (0.1 s). No shaders are compiled twice under different names: 47 large ones on a fresh page, all different.

## First uses in OBS

Every first use on a fresh page of the branch, portable OBS at 30 fps: eight lobby events, poll, three snowfalls, 13 filters in each room, lights,
film, T1-T3, outro, seating, six auditorium events. 61 steps, all at 30.0 fps, longest single frame 51 ms (Mirrorball). First flight 219 ms on the live
version, 42 ms on the branch.

## The whole night in OBS

Portable test OBS 32.2.2 (Chrome 127), page 2560x1440 at its 30 fps default, real chat, one pass each. Share of the full-power GPU (load x clock against
1,650 MHz, OBS itself included) and board power over 8 s. The older pages were served from git by a small proxy in front of the same
test server, and each step's room, weather and film state was read back from the page.

| Scene | Before the night | Round 1 (live) | Branch |
|---|---:|---:|---:|
| Lobby, Snow | 48 %, 55 W | 34 %, 26 W | 30-31 %, 25 W |
| Lobby, Blizzard | 62 %, 63 W | 51 %, 57 W | 33 %, 27 W |
| City view, Blizzard | 37 %, 26 W | 36 %, 26 W | 27 %, 22 W |
| City view, Snow | 30 %, 22 W | 29 %, 22 W | 24 %, 20 W |
| Auditorium | 26 %, 23 W | 22 %, 20 W | 20 %, 19 W |
| Film on the screen | 48 %, 45 W | 28 %, 23 W | 24 %, 21 W |
| Page start | 8.8 s | 9.1 s | 5.8-6.0 s |

Every scene of the branch stays at the card's low 1,492 MHz step. Before, Snow, Blizzard and the film pushed it to 1,800-1,900 MHz.

The panel's 60 fps option, same setup, OBS at 60, before the night -> branch: Snow 87 -> 66 %, Blizzard 101 (GPU full) -> 71 %, City Blizzard
78 -> 60 %, City Snow 66 -> 54 %, auditorium 58 -> 41 %, film 67 -> 51 %. Both hold 60.

## Last checks of the branch (06:00-06:50)

- Soak of the final code, 30 minutes at 30 fps with chat, events, all snowfalls, City, flights and film: 47,600 frames, page memory 31-57 MB,
  no growth in textures or programs, no errors. 25 frames over 50 ms, the longest 170 ms, all in headless Edge, which builds its own drawing pipelines
  at first uses. The same steps in OBS stay under 61 ms.
- Portable OBS: start, Blizzard, City out and back, both flights, film, all at 30.0 fps.
- Trial builds of the zip copy and the hosted edition in a scratch folder: new files byte-identical, both open and run, workers and indexes active.
- Seven read-only code reviews in total, follow-ups included. Every point was fixed or measured, and the last one found nothing.
- 07:00-07:45, after two more small commits: soak 25 minutes, 39,600 frames, 13 over 50 ms, no errors. OBS tour (start, Blizzard, City, both
  flights, film) at 30.0 fps, longest frame 46 ms, none over 50 ms in the first 15 s of the page.
