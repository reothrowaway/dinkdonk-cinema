# A13 · Lobby WebGL speed round

2 Dec 2026. Job 12 renderer `b31688c6` on `experimental/webgl-lobby`. The branch also contains the job 13 brief at `34edd225`.

## Profile before renderer changes

The test server on 18781 loaded the job 12 seed of 44 real lobby occupants. The relay on 18784 delivered a live MSG. The first profile started with 55 walkers, a 3840-pixel source plate, and ANGLE D3D11 on the RTX 3050. Headless Edge used 2560×1440, DPR 1 and uncapped rAF. The GPU was idle before testing. The initial HTML baseline measured 287.0 fps wide (3.48 ms per callback). Its random server pick did not reach close framing, so that run was excluded from the comparison. Subsequent runs use the same production follow camera with a walker eligible on the screen.

| Cost per rendered frame | Wide | Follow | Return |
|---|---:|---:|---:|
| CPU actor composition, inclusive ms | 3.84 | 3.70 | 3.76 |
| CPU room layer cards, inclusive ms | 2.58 | 2.32 | 2.48 |
| CPU draw-list and bookkeeping, ms | 2.39 | 2.60 | 2.76 |
| CPU presenter submission, inclusive ms | 0.69 | 0.63 | 0.71 |
| GPU auxiliary surface draws, ms | 2.84 | 4.23 | 3.65 |
| GPU direct viewport draws, ms | 0.87 | 2.34 | 1.18 |
| GPU weather + reflection draws, ms | 0.12 | 0.14 | 0.12 |
| Projected coverage, auxiliary / direct, megapixels | 18.1 / 6.0 | 35.0 / 12.0 | 26.4 / 9.0 |
| GL draw calls per frame | 45.2 | 40.1 | 42.6 |
| Auxiliary viewports per frame | 4.11 | 3.75 | 5.41 |
| Vertex uploads, KiB/frame | 147.7 | 127.6 | 129.2 |
| Texture image / subimage calls per frame | 1.50 / 0.31 | 1.70 / 0.31 | 1.93 / 0.38 |
| Framebuffer checks per frame | 0.004 | 0.009 | 0.017 |

CPU samples cover 383 / 340 / 259 renderer frames. Leaf samples for `artCard` cost 1.15 / 0.91 / 1.04 ms and `getAnimations` cost 0.95 / 0.90 / 0.86 ms. These are included in the CPU groups above. GPU counts cover a separate 459 / 346 / 237 frames. The asynchronous disjoint timer queries cover draw ranges on 77 / 58 / 40 frames. They exclude clears, transfers to bitmaps and browser composition. Projected coverage sums viewport-clipped triangle area on separate samples and includes transparent texels and overlap. CPU and GPU timings overlap. Estimated textures / bitmap presenters / main backing averaged 728.0 / 35.6 / 30.4 MiB wide, 732.2 / 60.0 / 30.4 MiB following and 757.8 / 56.5 / 30.4 MiB returning. Those figures exclude driver, compositor, decoder and native image caches.

The auxiliary surfaces carried three times the direct surface's coverage. Job 12 selected the direct surface by card count, so a group of small sprites could win over the run with costly full-room layers. The first candidate will give direct presentation to the run with the largest visible coverage. Both weather and video already update by version, and framebuffer checks were infrequent.

## Measured surface-selection trial

The candidate weights the bounding-box area of each card inside the viewport by how often its run needs painting. The incumbent retains job 12's 25% preference. Depth order, source assets, blending, canvas resolution and the page's animation loop use the original paths.

| Cost per rendered frame | Wide | Follow | Return |
|---|---:|---:|---:|
| CPU actor composition, inclusive ms | 3.95 | 3.68 | 3.20 |
| CPU room layer cards, inclusive ms | 2.72 | 2.52 | 2.42 |
| CPU draw-list and bookkeeping, ms | 1.93 | 1.94 | 2.36 |
| CPU presenter submission, inclusive ms | 0.64 | 0.45 | 0.52 |
| GPU auxiliary surface draws, ms | 2.66 | 2.83 | 2.60 |
| GPU direct viewport draws, ms | 1.03 | 0.92 | 0.96 |
| GPU weather + reflection draws, ms | 0.15 | 0.16 | 0.10 |
| Projected coverage, auxiliary / direct, megapixels | 12.8 / 10.0 | 21.2 / 12.9 | 15.9 / 15.3 |
| GL draw calls per frame | 45.9 | 30.6 | 39.1 |
| Auxiliary viewports per frame | 2.35 | 2.40 | 2.26 |
| Vertex uploads, KiB/frame | 147.0 | 89.2 | 122.0 |
| Texture image / subimage calls per frame | 1.55 / 0.32 | 1.33 / 0.23 | 1.32 / 0.25 |
| Framebuffer checks per frame | 0 | 0.017 | 0 |

This separate live profile started with 48 walkers. The CPU sampled 414 / 374 / 299 frames. GL calls were counted over 439 / 405 / 367 frames, with 74 / 68 / 62 complete GPU timer samples. The average texture / bitmap / main backing estimates were 732.0 / 27.8 / 31.5 MiB wide, 733.8 / 49.6 / 31.5 MiB following and 743.8 / 35.1 / 31.5 MiB returning. Profiles used independent live visits and targets, so variation in the measured workload contributes to differences between them.

### First uncapped comparison

The HTML visit recorded its authoritative room snapshot and timed room events. Both GL visits received those same recorded inputs at the original rate and remained connected to the real chat relay. The room snapshot had 52 occupants. The 76 input records comprised the snapshot, a lead notification, 46 real walk-ins and 28 removals. The capture stayed in the ignored local cache. Different page-load times meant both GL visits had received 74 records at the end of their measurement. Actual walker elements after warm-up numbered 54 / 52 / 54. Each leg ran in a fresh headless Edge process and used the full 3840-pixel source. FPS here measures animation-frame callbacks.

| Segment | HTML fps | Job 12 GL fps | Candidate GL fps | HTML worst ms | Job 12 GL worst ms | Candidate worst ms |
|---|---:|---:|---:|---:|---:|---:|
| Wide | 288.7 | 84.2 | 82.9 | 19.5 | 41.9 | 46.3 |
| Follow 1 | 261.8 | 65.7 | 64.1 | 57.0 | 208.0 | 209.7 |
| Return 1 | 268.9 | 80.4 | 77.4 | 17.3 | 38.1 | 36.7 |
| Follow 2 | 270.4 | 77.2 | 78.4 | 12.6 | 34.2 | 36.1 |
| Return 2 | 274.2 | 77.3 | 75.8 | 32.9 | 48.6 | 49.5 |
| Follow 3 | 280.3 | 88.1 | 70.6 | 9.5 | 32.5 | 38.1 |
| Return 3 | 255.2 | 84.1 | 85.7 | 16.7 | 32.4 | 30.6 |
| Wide again | 280.7 | 83.2 | 81.1 | 32.7 | 59.3 | 38.5 |

### Synchronized frozen picture

At 1920×1080 with the 3840-pixel source, the paused media and all 44 walkers were held on one page. Only the direct surface choice switched between the job 12 rule and the candidate. A/A measures the time-dependent noise between two HTML captures. The score is the percentage of pixels with maximum absolute RGB channel difference over 8.

| Framing | HTML A/A | HTML vs job 12 rule | HTML vs candidate | Published job 12 |
|---|---:|---:|---:|---:|
| Wide 1× | 0.075% | 0.704% | 0.702% | 0.712% |
| Close 2.4× | 0.720% | 6.347% | 6.516% | 6.334% |

The candidate missed the strict close threshold by 0.169 percentage points on the same roster. The A/A variation prevents attributing that small difference solely to the selection change. Both pictures retain the crowd, room geometry and signage. The existing fly-through camera JSON 404 and idle warning were the only reported resource/console issue. [Local frozen frames](../cache/a13/coverage-frozen/comparison.jpg)
