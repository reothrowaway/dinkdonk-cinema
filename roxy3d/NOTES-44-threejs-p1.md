# Job 44 · Christmas lobby P1 · 16 Dec 2026

[QA page](../cinema-3d.html) · [Renderer](../shared/three-world.js) · Opus follow-up to 1e490182 on `experimental/threejs-world`. Local checks only. The detailed QA files under `three/p1/` are ignored.

## What changed

- Three adds the approved light phase to the base in display space, or uses the lit dry still with `loop=0`. Its canvas is first inside `#cam` so snow and other blend layers see the plate. Only redraws update the crop in page coordinates. The parent applies all director motion. The 2× backing uses overscan on tight 1440p shots and the exact crop at 4K.
- Keep the DOM foreground at 1390 above signs and posters. Poll cloth and picture stay at 1391/1392. The GL canvas at 1401 still draws people, marquee, fixtures, animated occluders and prop overlays. Winter has no separate glow, dry marquee patch or rain video. Weather, performers, speech and filters retain their live layers.
- Room warm-up compiles and draws just the receiver without depth. The first density change across 1.3 loads the other art level while the previous one stays visible. Only [free orbit](three/p1/free2.png) loads meshopt and the GLB and uses depth. The debug projection lacks the separate foreground, and shows flat colors and stretching on exposed surfaces.
- [Original export](three/p1/export.log) · [Registration](three/p1/registration.json) · [Phase checks](three/p1/reconstruction.json). The 26,223,732-byte GLB expands to 71.3 MiB. Maximum landmark error was 0.000068 px over 12 points. All 144 frames reconstructed exactly at both sizes from 48 phases. Atlas and lookup use 108.55 MiB at 2× or 26.86 MiB at 1×.

**Move gate.** The original depth test compared painter’s sort keys with physical surface depth. Those units differ. Keep both room masks. For moves, compare hidden/visible decisions from masks and real depth at each walker spot. A switch can make a walker pop through an edge. Test proxy depth cards from the masks and cross-fade their occlusion into real depth.

## Picture

[All screenshot pairs and nine-region errors](three/p1/pairs.md) · [Capture states](three/p1/pairs2.json). Phase 17, filters off, real chat connected. Hide walkers and speech only. Keep snow, fixed foreground and GL scenery visible. Christmas normally hides the DOM signs once the LEDs load. Both test copies forced all three signs on and held the video watchdog during the freeze. Each cell gives mean absolute RGB error on 0–255 for separate page visits / the same frozen P1 scene swapping in the live cached base and video.

| Output | Wide | Director 1.85× | Poll |
|---|---:|---:|---:|
| 1920×1080 | .856 / .025 | .590 / .015 | .112 / .112 |
| 2560×1440 | .629 / .018 | 1.200 / .196 | .082 / .082 |
| 3840×2160 | 1.990 / .004 | 1.064 / .012 | .017 / .009 |

Traffic, rooftop Santa and marquee text vary between visits. The largest separate-visit region was bottom center at 4K wide (11.899). With identical scenery the largest region was top right at 1440p director (.324). That overscan shot had p99 3 and peak 82, with 0.0061% of pixels over 25 in any channel.

## Uncapped Edge · RTX 3050 · 1080p

[Six interleaved runs, ranges, GPU samples and worst frames](three/p1/timing.md). Fresh processes on this worktree’s server with real chat, early flight prep on, events and filters off. Each run measured 60 s wide and 60 s zooming through two poll visits. Values are means of three runs. Frame intervals measure page draws. OBS presentation remains untested.

| Page | Reveal s | Wide fps · p50/p99 ms | Zoom fps · p50/p99 ms | Plate GPU ms wide / zoom |
|---|---:|---:|---:|---:|
| Live | 9.91 | 576.3 · 1.47/9.73 | 558.5 · 1.67/3.40 | — |
| P1 | 8.42 | 613.6 · 1.47/3.27 | 592.7 · 1.53/3.87 | 0.476 / 0.463 |

Only reveal (8.38–8.48 vs 9.00–11.51 s) and wide p99 (3.0–3.5 vs 4.0–18.5 ms) separated across runs. Both fps gains fell within the spread. Zoom p99 averaged worse and overlapped. `EXT_disjoint_timer_query_webgl2` measured each P1 redraw and every 24th shared GL pass. Live plate composition and video decode sit outside WebGL.

[Root smoke](three/p1/smoke2.json) passed at 30 and 60 with real chat. Director off switched 1× → 2× → 1× → 2× with one request per atlas. [Context recovery](three/p1/fallback2.json) resumed after 400 ms. Persistent loss, WebGL failure, shader failure and `glroom=0` returned to live with the query intact. Free view showed only the canvas inside the untransformed camera. [SHA-256](three/p1/preload.sha256) matched all 13 Christmas preload files against `../standby`. Copied only the missing camera table and WebM into the ignored transition pack. Job 45 still needs the actual flight, pause, return cut and OBS load at 30, 60 and uncapped.
