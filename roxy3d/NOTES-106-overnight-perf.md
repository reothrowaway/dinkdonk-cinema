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
