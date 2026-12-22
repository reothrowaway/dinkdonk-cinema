# 107 · Wide shot geometry · 22 Dec 2026

Local experiment in `standby-lod` on `perf/lod-107`, based on `83cc2e26`. No commit or deployment.
The server and real DGG relay were private QA instances on 18786 and 18785. Muted headless Edge used 18787.

## How it works

The centered wide shot uses a subset of the existing room cut, in the same order. No vertex or UV moves.
`roxy3d/tools/room-wide.mjs` projects the actual vertex shader into a float texture, including the folds of the resting drifts.
It checks all four MSAA samples at 2560×1440 and 1920×1080. Each triangle gets an extra 0.05 pixel on every side.
A sample counts as hidden only when another face of the **same opaque mesh** covers it with 0.05 pixel to spare
and even that face's farthest corner is closer than the tested face's nearest corner, with a depth margin.
Materials that can discard fragments never hide other faces. This leaves texture, lightmap and silhouette detail on
the original triangles, including small lights. The two grids use separate bit masks in `shared/room-wide.bin`.

`shared/three-model.js` passes the actual room camera and current weather to `shared/three-cut.js`. At z = 1.00001
the outer edge moves 0.0128 pixel at 1440p. A further 0.012 pixel is allowed for pan and orientation over the model.
At 1.000011 the regular cut is already back. An off-center camera can leave the light index earlier. During any
nonzero Blizzard weight, even during a fade, displaced meshes use the ordinary cut. The rest keep their savings.
City, free camera, manual views, flights and other output sizes get no wide index. A resize away from the loaded
grid disables it. A reload selects the new grid.

Run `room-cut.mjs` first after changing models or materials. Then, on the QA server, with PW set to the file URL
of the installed playwright-core entry point, run `node roxy3d/tools/room-wide.mjs 18786 127.0.0.1:18785 18787`.
The release list includes the new file. The runtime verifies its checksum and version, probes sample positions,
checks cut order, all positions, interleaved layout, transforms, shader code and defines per mesh, and primes the new
indexes before switching a room. Unsupported or stale data leaves the ordinary cut. Use `&lod=0` for the previous
behavior with room cuts still enabled. No art, original cut data or resolution changes.

## Geometry

| Camera | Room cut triangles | Wide triangles | Removed | Meshes switched |
|---|---:|---:|---:|---:|
| 1440p Snow / Snowstorm | 2,482,124 | 1,325,643 | 1,156,481 | 32 |
| 1440p Blizzard | 2,482,124 | 1,539,441 | 942,683 | 17 |
| 1440p auditorium | 574,226 | 290,574 | 283,652 | 7 |
| 1080p Snow / Snowstorm | 2,482,124 | 1,170,098 | 1,312,026 | 33 |
| 1080p Blizzard | 2,482,124 | 1,476,298 | 1,005,826 | 17 |
| 1080p auditorium | 574,226 | 266,948 | 307,278 | 7 |

Counts cover the room-cut candidates only. The new file is 695,318 bytes. It stores one bit per tested triangle
on meshes worth switching. Both rooms together add 11,824,434 + 2,632,020 bytes of GPU index data at 1440p
(13.79 MiB), or 11,299,704 + 2,352,876 at 1080p (13.02 MiB). The typed arrays also occupy that much CPU memory.
These are buffer payloads, excluding driver allocation overhead. There are no additional vertex buffers.

The wide work is asynchronous. Across the four timed pages below, the request began 440–1,135 ms after
`RoomLoading.stats.readyAt` and took 4.4–5.6 ms locally. The lobby's background decode and prime took
417–644 ms of elapsed time over many frames, and the hall took 31–118 ms after its regular cut. These are
wall times, not stalls. A fresh Snow start reported ready in 11.16 s, compared with 13.50 s with `lod=0`
on a separate start. Startup varies, so no load speedup is inferred. No wide request on the baseline.

## GPU per frame

RTX 3050 laptop, 2560×1440, `?everyone=1&fps=0`, one live page per case. A = today's cut, B = wide enabled.
Five alternating pairs, 6.4 s per window, 850 ms between windows. `p82/tour.mjs` WebGL timer and 250 ms
NVIDIA samples, with CPU profiles saved next to each run. Each A/B cell below shows mean GPU ms.

| Test | Pair 1 | Pair 2 | Pair 3 | Pair 4 | Pair 5 | Mean A / B | B wins |
|---|---|---|---|---|---|---|---:|
| Snow | 9.73 / 9.66 | 9.49 / 9.23 | 9.56 / 9.22 | 9.53 / 9.20 | 9.54 / 9.20 | 9.57 / 9.30 | 5 |
| Blizzard | 13.68 / 13.16 | 13.57 / 13.14 | 13.82 / 13.24 | 13.48 / 13.15 | 15.13 / 13.22 | 13.93 / 13.18 | 5 |
| Auditorium | 5.99 / 5.85 | 6.00 / 6.16 | 6.07 / 5.63 | 6.01 / 5.69 | 5.43 / 5.31 | 5.90 / 5.73 | 4 |
| Auditorium repeat | 5.92 / 6.17 | 5.96 / 5.61 | 5.35 / 5.05 | 5.35 / 5.41 | 5.22 / 5.01 | 5.56 / 5.45 | 3 |

| Test | Clock MHz A / B | Power W A / B | GPU share at 30 A / B | At 60 A / B | Mean window GPU p99 ms A / B | Worst GPU ms A / B |
|---|---|---|---|---|---|---|
| Snow | 1640 / 1629 | 73.7 / 73.3 | 28.7 / 27.9% | 57.4 / 55.8% | 10.00 / 9.92 | 12.58 / 86.00 |
| Blizzard | 1629 / 1639 | 71.3 / 74.1 | 41.8 / 39.6% | 83.6 / 79.1% | 15.02 / 13.76 | 193.25 / 16.18 |
| Auditorium | 1642 / 1639 | 74.2 / 74.5 | 17.7 / 17.2% | 35.4 / 34.4% | 6.74 / 6.63 | 14.37 / 9.50 |
| Auditorium repeat | 1640 / 1636 | 74.6 / 74.7 | 16.7 / 16.3% | 33.4 / 32.7% | 6.64 / 6.60 | 13.20 / 12.89 |

The active clock limit was 0x4 (software power cap), also 0x400 in Snow B1 and Blizzard A5. Keep the two
outliers in the totals. Without the fifth Blizzard pair the averages are **13.63 / 13.17**. The first four
still favor B. Uncapped display gaps can be much longer than GPU work. Worst A / B draw intervals were
25 / 106 ms Snow, 170 / 31 ms Blizzard and 246 / 269 ms across the auditorium runs. No claim about paced drops.

Use the `profiles/*-issued.json` summaries. The raw survey's total timer results divided by draw count
gave 9.60 / 9.30 Snow and 14.01 / 13.22 Blizzard. Query results can arrive late (up to 1.45 s in the hall),
so the tables above instead average GPU queries issued inside each window, with a 2 ms margin. The first
three tests exclude results still pending at the end of each window. The repeat kept a continuous query log
and recovered late results by their original timestamps. The auditorium benefit is smaller and noisier.

A separate 90-second auditorium sample alternated every 40 frames. Of 212 complete pairs with at least
32 in-window queries on both sides, B won 133. Mean **5.421 / 5.275 ms**, median paired saving 0.166 ms,
1,635 MHz, 74.5 W, limit 0x4. Estimated shares at 30 and 60 are 16.3 / 15.8% and 32.5 / 31.7%.
Four of six consecutive groups of pairs favored B. Use this as evidence for a modest average saving,
not a guarantee for any one interval. Raw queries, groups and pairs are in `profiles/AudFast*.json`.

### Camera and lights

| Movement | Push A / B ms | Close A / B ms | Pull back A / B ms |
|---|---|---|---|
| Snow poll to 6.45× | 8.40 / 8.25 | 7.63 / 7.90 | 9.54 / 9.47 |
| Blizzard poll to 6.45× | 9.24 / 9.06 | 8.34 / 8.35 | 11.15 / 10.99 |
| Auditorium lights down and up, held wide | 5.89 / 5.61 | 5.55 / 5.55 | 5.79 / 5.87 |
| Auditorium lights down and up, film camera to 2.25× | 6.32 / 6.58 | 6.34 / 6.62 | 6.55 / 6.43 |

The first follow command stayed at 1×. Those are fade-only results. The repeat used the film camera
to verify both directions during the fades. The close frames and the moving portion of each zoom used the
same geometry on A and B. These short single movement pairs check the switch, with no speedup claimed.

## Picture and switch

Local stills and profiles are in `roxy3d/three/p107/`. The comparison isolates the HDR room through its final post pass,
before actor cards and airborne snow. A and B use identical time, projection, lights and weather on one page.
The live screenshots 16–25 include the crowd and effects. Each difference image shows maximum absolute RGB channel
change ×16 and labels counts over 4 and 16 on the 0–255 scale. At 1440p all 15 comparisons had **0 / 0** pixels
over those thresholds, including all three snow settings and the auditorium with lights up, half down and down.
The largest single change was 3 levels, also seen in the repeat draw control. At 1080p only the lit auditorium
at z = 1 had any over 4 (eight pixels, maximum 6), none over 16. The 3× close checks use the ordinary cut.

| Case | 1440p wide / last / close | 1080p wide / last / close | 1440p adjacent frames >4 / >16 | 1080p adjacent frames >4 / >16 |
|---|---|---|---:|---:|
| Snow | 01 / 02 / 03 | 41 / 42 / 43 | 2,286 / 264 | 2,244 / 516 |
| Snowstorm | 04 / 05 / 06 | 44 / 45 / 46 | 2,103 / 220 | 1,368 / 250 |
| Blizzard | 07 / 08 / 09 | 47 / 48 / 49 | 1,754 / 203 | 1,149 / 210 |
| Auditorium lit | 10 / 11 | 50 / 51 | 240 / 29 | 133 / 26 |
| Auditorium dark | 13 / 14 | 53 / 54 | 78 / 12 | 69 / 15 |
| Auditorium half down | 12 / — / 15 | 52 / — / 55 | — | — |

The adjacent counts are the actual camera step from z = 1.00001 to 1.000011. **All ten match the old step at
both thresholds**. For the switch alone, comparing indexes at the same camera gave 0 / 0 on both sides.
See `-base`, `-lod`, `-post` (next zoom) and `-diff` PNGs, with raw counts in `profiles/still.json` and `small.json`.

Screens 16–18 show the three snowfalls, 19–20 City and return, 21–24 both flights and landings, 25 free camera.
No visible holes or console errors. During 8,365 flight draws neither room nor City had a cut mounted. At City
z = 0.14 the city index was active alone. Free camera skipped the wide request. See `profiles/route.json` and
`free.json`. The offline randomized check compared 50,000 triangles against independent barycentric coverage
at four sample locations with jitter. Stale data, camera motion, resize, replacement geometry and weather switches
also passed local checks.

## Choices and limits

A general edge collapse risks chart seams and cannot assume the same silhouette after displacement. The mask
keeps the original interpolation. Some drifts still cover many samples, especially the bus stop, where the 1440p
savings fell below the cutoff. The largest savings came from Static. The first generator version rejected Claw's
interleaved positions. Hashing the layout and complete interleaved buffer fixed that. Remaining tradeoff is the
very narrow zoom interval and the two tested pixel grids. No claim of a speedup during zoom or flight.

References used for the approach include [conservative rasterization](https://developer.nvidia.com/gpugems/gpugems2/part-v-image-oriented-computing/chapter-42-conservative-rasterization),
[MSAA pattern choices](https://learn.microsoft.com/en-us/windows/win32/api/d3d11/ne-d3d11-d3d11_standard_multisample_quality_levels)
and [UV seams in mesh simplification](https://github.com/zeux/meshoptimizer/discussions/878).

## Handoff

The local QA driver is `p107/qa.mjs`, with `summarize.mjs` and `fast.mjs` for issue-time analysis.
No live files or ports touched. No install or download of tools. The sandboxed Edge connection dropped
during startup, so the isolated headless QA browser ran with elevated sandbox permission. Stopped the QA
server, relay and browsers and confirmed ports 18785–18787 were clear. Syntax checks, release list presence,
binary integrity and Git whitespace checks passed. Independent Claude review is still open.

STATUS: Local candidate tested. No commit, merge or shipping.
