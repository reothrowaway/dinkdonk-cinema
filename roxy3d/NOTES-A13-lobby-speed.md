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
