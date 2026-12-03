# Auditorium sprite-list timing under OBS and recording load

3 Dec 2026. **Keep the reference builder live.** The cached builder reduces renderer CPU and delivers more uncapped frames, but drops visible floor litter and can leave a chatter empty-handed after a popcorn pass.

With the owner's OBS recording NVENC and VLC playing 4K HEVC, both builders held 30.0 fps. Renderer main-thread CPU fell **11.6%**, from 7.12 to 6.29 ms per frame. Uncapped delivery under that load rose **18.5%**, from 213.0 to 252.3 fps. The p95 interval improved from 8.6 to 7.2 ms, and the worst observed interval rose from 33 to 36 ms. With the floor swept, the uncapped comparison was 233.0 to 257.8 fps.

## Overall results

| Rig and rate | Blocks A / B | FPS A / B | CPU ms/frame A / B | p95 ms A / B | Worst ms A / B | OBS render skips A / B |
|---|---:|---:|---:|---:|---:|---:|
| Portable OBS, 30 fps | 8 / 8 | 30.0 / 30.0 | 6.32 / 5.96 | 35.0 / 35.1 | 69 / 68 | 0 / 0 |
| Portable OBS, synced 60 | 8 / 8 | 60.0 / 60.0 | 5.28 / 4.80 | 18.1 / 18.1 | 47 / 29 | 0 / 0 |
| Portable OBS, uncapped | 8 / 8 | 283.9 / 327.4 | 3.44 / 2.98 | 5.5 / 4.9 | 25 / 26 | 0 / 0 |
| Portable OBS, uncapped, CPU stress | 8 / 8 | 124.5 / 156.0 | 7.85 / 6.26 | 12.7 / 10.7 | 84 / 84 | 0 / 0 |
| OBS recording + VLC, 30 fps | 2 / 2 | 30.0 / 30.0 | 7.12 / 6.29 | 35.2 / 35.2 | 50 / 46 | 0 / 0 |
| OBS recording + VLC, uncapped | 2 / 2 | 213.0 / 252.3 | 4.58 / 3.86 | 8.6 / 7.2 | 33 / 36 | 0 / 0 |

## Measurement

A used `spr=ref` and B used `spr=fast` on the same QA page at prototype commit `9a2a22c3`. Both rooms used `everyone=1` and a relay receiving real DGG messages on 18781. The room server on 18780 started from the 18773 seed. The lobby used the live page with cover framing. Both 2560×1440 sources stayed loaded. The renderer kept the production art and canvas resolution.

Each portable leg used four ABBA sequences, eight independently reloaded blocks per arm. Each block covered the same five moments twice. The first pass enabled the room's litter clock with its 180-minute QA preview, giving exactly 140 floor pieces. Turning litter off removed all 140 before the second pass. Every pass included wide framing, a follow toward 2.6×, a return toward wide, lights down while following, and lights up while returning wide. Both fade windows lasted 6.2 seconds. Choosing a real chatter for each follow varied the camera target. Raw interval samples, endpoint camera transforms, crowd counts, lighting state, builder counters and OBS deltas are in the ignored A18 evidence folder.

The interval columns pool successive foreground animation callbacks measured within each window. FPS divides delivered callbacks by elapsed time. The CPU column divides the Chromium renderer main thread's `ThreadTime` delta by delivered callbacks. OBS lag gives skipped render frames over total OBS render frames during the same window. OBS ran at 60 Hz. At the owner's 30 fps setting, each browser source used its custom rate. At synced 60 the sources followed OBS. The uncapped measurements came from GPU-accelerated, frame-unlimited Edge with the corresponding OBS sources still loaded and rendering at 60 Hz. The stress repeat used Job 16's worker on half the logical processors, at 95% duty.

Rates and CPU figures are weighted over the five measured moments at both litter levels. The interval tails use the nearest-rank p95 and the longest observed gap. Page callbacks and encoded program frames measure different stages of delivery. All timed blocks ran exactly one sprite builder and had the parity debugger disabled.

## Owner's recording and portable comparison

The portable ABBA quartets all favored B in uncapped FPS, by 9.3% to 19.3% without stress and 22.7% to 29.5% with stress. With litter swept, those pooled comparisons were 313.9 to 341.9 fps normally and 139.5 to 167.6 fps under stress. The portable sample had 117 to 122 seated at measured endpoints. Real chat and room turnover continued throughout.

The real load used the copied owner collection, the owner's recording profile and game-captured, muted VLC with D3D11 hardware decoding. An isolated browser also loaded DGG chat. Each 30 fps and uncapped leg used one ABBA sequence, with one recording per arm visit. Each recording included a cut to the lobby, a lobby zoom and return, a cut back to the auditorium, and both auditorium floor conditions. The recording output was 1920 by 1080 at 60 Hz. The separate uncapped browser had its bridge disabled so only the OBS program source controlled the keyed movie. The portable setup used the same auditorium and lobby sources without the 4K movie workload.

The real auditorium had 133 to 135 seated. The Game Capture hook, enabled film layer and open program aperture were verified. Decoded samples 0.85 seconds apart showed moving film in the wide auditorium in all eight recordings. The screen was fully inside each sample. Mean absolute luma change inside the screen ranged from 9.09 to 24.24 out of 255. Mean VLC GPU decoder utilization ranged from 6.2% to 8.2% per recording.

At 30 fps both arms had zero OBS render and encode skips. Under uncapped contention A recorded zero of either. B accumulated three render and three encode skips across the two recording workloads. All three fell outside the five measured auditorium moments. The uncapped ABBA visits delivered 237.0, 283.6, 221.1 and 189.0 fps in order. With only two recordings per arm and variation between visits, the precise size of the real-load gain and the difference in rare skips remain uncertain.

## Picture and event coverage

The picture probe drew A and B back-to-back with the same camera, fade, simulation time, crowd and emote atlas on the page's full 2560 by 1440 WebGL canvas. The count below is the number of pixels where any RGBA channel differed by more than 8 on a 0 to 255 scale. HTML overlays were outside this comparison. Seats and other static room geometry aligned in the inspected pairs.

| Moment | Camera scale | Fade fraction | Differing pixels | Observation |
|---|---:|---:|---:|---|
| Wide | 1.000 | 0.005 | 3,944 | Floor litter was missing in B. |
| Close | 2.597 | 0.005 | 10,699 | Missing pieces were visible along the rows and aisle. |
| During lights down and return to wide | 1.178 | 0.438 | 0 | All four channels matched exactly. |
| Popcorn being passed | 2.019 | 0.005 | 0 | The reference and candidate matched on this frame. |
| After a wide command interrupted the pass | 1.782 | 0.005 | 614 | A restored the owner's red-and-white popcorn bucket. B showed an empty hand. The difference occupied a 26 by 33 pixel box. |

The wide picture run's first unequal frame had **376 reference sprites and 236 candidate sprites**. The first missing entries had the depth, UV and brightness fields of floor tiles. This occurred with all 140 litter elements present. The timed floor count checks DOM elements. It cannot certify that B submitted those elements to WebGL. Speedups with litter enabled therefore include an unknown contribution from omitted drawing.

The cache uses empty MutationObserver callbacks and invalidates entries from `takeRecords()` at draw time. A mutation delivered to the callback between draws can leave that queue empty. The page initially creates litter at opacity zero, then sets it to one in a separate animation callback. The popcorn event hides the held item when it starts and restores its previous visibility when canceled. Both transitions can leave the cached value stale. The sprite-list and pixel comparisons establish the regression independently of this explanation.

On fresh pages, the beach-ball arm was visible on checked frames 113 and 114, with zero differing lists through frame 219. Lost glasses on the floor were visible on frames 2 and 3, with zero differences through frame 106. On a fresh page the loose popcorn bucket was visible at frames 1 and 2, remained visible at frame 527, and the complete 15-second event ended with zero differing lists through frame 1,765. The continuous multi-event run also observed the loose bucket on consecutive checked frames with zero differences. Interrupting that pass exposed the held-item failure, which persisted into the subsequent events on the same page. This is why the isolated arm and glasses checks used separate page loads.

Local visual evidence is in `roxy3d/qa-night/a18/`. Open `room-comparison.jpg` for wide, close and fade pairs and `sprite-difference.png` for the enlarged bucket comparison. The ten full-size RGBA files and `pixel-comparison.json` are alongside them.

## Timing by moment

### Portable OBS, 30 fps

| Floor | Moment | A interval ms, median / p95 / max | B interval ms, median / p95 / max | Frames A / B | CPU ms/frame A / B | OBS skipped/total A · B |
|---|---|---:|---:|---:|---:|---:|
| 140 pieces | settled | 33.3 / 34.8 / 69 | 33.3 / 35.2 / 68 | 550 / 550 | 5.27 / 5.24 | 0/1109 · 0/1107 |
| 140 pieces | zoom in | 33.3 / 34.8 / 41 | 33.3 / 34.6 / 37 | 529 / 528 | 5.35 / 4.20 | 0/1056 · 0/1058 |
| 140 pieces | zoom out | 33.3 / 34.8 / 36 | 33.4 / 34.8 / 37 | 528 / 528 | 5.07 / 3.97 | 0/1058 · 0/1056 |
| 140 pieces | fade down + zoom | 33.3 / 35.6 / 43 | 33.3 / 35.8 / 42 | 1,488 / 1,488 | 8.31 / 8.12 | 0/2978 · 0/2978 |
| 140 pieces | fade up + wide | 33.3 / 35.5 / 42 | 33.2 / 35.4 / 40 | 1,488 / 1,489 | 8.46 / 8.13 | 0/2980 · 0/2978 |
| swept | settled | 33.3 / 34.5 / 36 | 33.4 / 34.6 / 36 | 553 / 553 | 4.22 / 3.67 | 0/1107 · 0/1106 |
| swept | zoom in | 33.3 / 34.6 / 37 | 33.3 / 34.6 / 36 | 528 / 528 | 4.38 / 3.99 | 0/1059 · 0/1057 |
| swept | zoom out | 33.3 / 34.6 / 36 | 33.3 / 34.6 / 37 | 528 / 528 | 4.40 / 3.97 | 0/1058 · 0/1058 |
| swept | fade down + zoom | 33.3 / 34.8 / 37 | 33.3 / 35.1 / 40 | 1,488 / 1,488 | 5.92 / 5.65 | 0/2976 · 0/2976 |
| swept | fade up + wide | 33.3 / 34.9 / 38 | 33.3 / 35.1 / 40 | 1,488 / 1,488 | 5.91 / 5.80 | 0/2979 · 0/2978 |

### Portable OBS, synced 60

| Floor | Moment | A interval ms, median / p95 / max | B interval ms, median / p95 / max | Frames A / B | CPU ms/frame A / B | OBS skipped/total A · B |
|---|---|---:|---:|---:|---:|---:|
| 140 pieces | settled | 16.7 / 18.1 / 47 | 16.6 / 18.0 / 25 | 1,100 / 1,104 | 4.27 / 3.93 | 0/1107 · 0/1106 |
| 140 pieces | zoom in | 16.6 / 18.0 / 25 | 16.6 / 17.8 / 22 | 1,056 / 1,058 | 4.73 / 3.61 | 0/1058 · 0/1058 |
| 140 pieces | zoom out | 16.7 / 17.8 / 20 | 16.7 / 17.9 / 19 | 1,058 / 1,057 | 4.51 / 3.62 | 0/1059 · 0/1056 |
| 140 pieces | fade down + zoom | 16.7 / 18.3 / 30 | 16.7 / 18.3 / 23 | 2,975 / 2,977 | 6.54 / 6.24 | 0/2978 · 0/2978 |
| 140 pieces | fade up + wide | 16.7 / 18.3 / 32 | 16.7 / 18.3 / 29 | 2,975 / 2,974 | 6.65 / 6.31 | 0/2978 · 0/2977 |
| swept | settled | 16.6 / 17.9 / 20 | 16.7 / 17.8 / 20 | 1,107 / 1,104 | 4.00 / 3.40 | 0/1106 · 0/1107 |
| swept | zoom in | 16.6 / 17.9 / 20 | 16.6 / 17.8 / 21 | 1,056 / 1,056 | 4.15 / 3.53 | 0/1056 · 0/1057 |
| swept | zoom out | 16.7 / 18.0 / 20 | 16.7 / 17.9 / 23 | 1,056 / 1,056 | 4.13 / 3.68 | 0/1058 · 0/1056 |
| swept | fade down + zoom | 16.7 / 18.1 / 27 | 16.6 / 18.1 / 25 | 2,976 / 2,977 | 5.07 / 4.62 | 0/2978 · 0/2979 |
| swept | fade up + wide | 16.7 / 18.0 / 21 | 16.7 / 18.0 / 22 | 2,976 / 2,976 | 5.00 / 4.59 | 0/2976 · 0/2978 |

### Portable OBS, uncapped

| Floor | Moment | A interval ms, median / p95 / max | B interval ms, median / p95 / max | Frames A / B | CPU ms/frame A / B | OBS skipped/total A · B |
|---|---|---:|---:|---:|---:|---:|
| 140 pieces | settled | 2.9 / 4.5 / 20 | 2.1 / 3.4 / 8 | 5,990 / 8,226 | 3.01 / 2.19 | 0/1106 · 0/1106 |
| 140 pieces | zoom in | 3.4 / 5.2 / 10 | 2.6 / 4.0 / 25 | 4,907 / 6,472 | 3.51 / 2.66 | 0/1061 · 0/1063 |
| 140 pieces | zoom out | 3.4 / 5.2 / 25 | 2.6 / 3.9 / 12 | 4,915 / 6,492 | 3.51 / 2.65 | 0/1060 · 0/1061 |
| 140 pieces | fade down + zoom | 4.0 / 6.4 / 24 | 3.5 / 5.9 / 26 | 11,495 / 13,308 | 4.22 / 3.63 | 0/2979 · 0/2978 |
| 140 pieces | fade up + wide | 4.0 / 6.4 / 15 | 3.4 / 6.1 / 18 | 11,497 / 13,337 | 4.22 / 3.63 | 0/2981 · 0/2978 |
| swept | settled | 2.7 / 4.1 / 8 | 2.3 / 3.5 / 9 | 6,418 / 7,579 | 2.81 / 2.37 | 0/1108 · 0/1107 |
| swept | zoom in | 3.0 / 4.5 / 10 | 2.7 / 4.0 / 10 | 5,600 / 6,211 | 3.07 / 2.77 | 0/1059 · 0/1059 |
| swept | zoom out | 3.0 / 4.9 / 10 | 2.7 / 4.2 / 19 | 5,433 / 6,181 | 3.17 / 2.79 | 0/1058 · 0/1058 |
| swept | fade down + zoom | 2.9 / 4.7 / 16 | 2.8 / 4.4 / 10 | 15,741 / 16,788 | 3.07 / 2.88 | 0/2976 · 0/2979 |
| swept | fade up + wide | 3.1 / 4.9 / 12 | 3.0 / 4.7 / 14 | 14,803 / 15,521 | 3.26 / 3.11 | 0/2981 · 0/2979 |

### Portable OBS, uncapped, CPU stress

| Floor | Moment | A interval ms, median / p95 / max | B interval ms, median / p95 / max | Frames A / B | CPU ms/frame A / B | OBS skipped/total A · B |
|---|---|---:|---:|---:|---:|---:|
| 140 pieces | settled | 6.9 / 9.7 / 84 | 4.5 / 6.3 / 84 | 2,615 / 3,924 | 6.88 / 4.58 | 0/1113 · 0/1117 |
| 140 pieces | zoom in | 7.6 / 10.2 / 19 | 5.2 / 7.0 / 22 | 2,322 / 3,406 | 7.41 / 5.05 | 0/1062 · 0/1060 |
| 140 pieces | zoom out | 7.5 / 10.1 / 18 | 5.1 / 6.8 / 17 | 2,368 / 3,457 | 7.32 / 5.00 | 0/1064 · 0/1063 |
| 140 pieces | fade down + zoom | 10.4 / 15.1 / 67 | 8.8 / 13.0 / 45 | 4,700 / 5,584 | 10.31 / 8.68 | 0/2984 · 0/2984 |
| 140 pieces | fade up + wide | 10.0 / 15.9 / 38 | 8.4 / 13.7 / 32 | 4,761 / 5,732 | 10.22 / 8.47 | 0/2984 · 0/2982 |
| swept | settled | 6.3 / 8.1 / 15 | 5.3 / 6.5 / 16 | 2,955 / 3,534 | 6.12 / 5.11 | 0/1111 · 0/1110 |
| swept | zoom in | 6.4 / 8.4 / 15 | 5.4 / 6.8 / 16 | 2,749 / 3,295 | 6.30 / 5.25 | 0/1062 · 0/1061 |
| swept | zoom out | 6.5 / 8.6 / 18 | 5.3 / 6.6 / 15 | 2,727 / 3,354 | 6.35 / 5.14 | 0/1063 · 0/1060 |
| swept | fade down + zoom | 7.6 / 10.6 / 24 | 6.4 / 8.7 / 20 | 6,433 / 7,743 | 7.54 / 6.26 | 0/2982 · 0/2984 |
| swept | fade up + wide | 7.5 / 10.7 / 27 | 6.3 / 9.1 / 35 | 6,480 / 7,704 | 7.49 / 6.28 | 0/2984 · 0/2984 |

### OBS recording + VLC, 30 fps

| Floor | Moment | A interval ms, median / p95 / max | B interval ms, median / p95 / max | Frames A / B | CPU ms/frame A / B | OBS skipped/total A · B |
|---|---|---:|---:|---:|---:|---:|
| 140 pieces | settled | 33.4 / 34.5 / 35 | 33.3 / 34.7 / 36 | 138 / 138 | 4.34 / 3.40 | 0/277 · 0/276 |
| 140 pieces | zoom in | 33.3 / 34.8 / 36 | 33.3 / 34.7 / 37 | 132 / 132 | 4.80 / 3.68 | 0/265 · 0/266 |
| 140 pieces | zoom out | 33.3 / 35.1 / 36 | 33.3 / 34.4 / 35 | 132 / 133 | 4.90 / 3.36 | 0/264 · 0/264 |
| 140 pieces | fade down + zoom | 33.3 / 35.7 / 50 | 33.3 / 35.4 / 46 | 372 / 372 | 10.59 / 9.20 | 0/744 · 0/744 |
| 140 pieces | fade up + wide | 33.3 / 35.6 / 43 | 33.4 / 35.7 / 41 | 372 / 372 | 9.14 / 8.87 | 0/744 · 0/745 |
| swept | settled | 33.3 / 34.9 / 36 | 33.3 / 34.7 / 36 | 138 / 138 | 4.51 / 3.80 | 0/276 · 0/276 |
| swept | zoom in | 33.2 / 34.9 / 36 | 33.4 / 34.5 / 36 | 133 / 132 | 4.76 / 4.12 | 0/265 · 0/266 |
| swept | zoom out | 33.3 / 34.9 / 36 | 33.3 / 34.5 / 35 | 132 / 132 | 4.60 / 4.25 | 0/264 · 0/264 |
| swept | fade down + zoom | 33.3 / 35.2 / 37 | 33.1 / 35.9 / 42 | 372 / 372 | 7.21 / 6.45 | 0/744 · 0/744 |
| swept | fade up + wide | 33.4 / 35.1 / 37 | 33.3 / 35.1 / 37 | 372 / 372 | 6.88 / 6.12 | 0/744 · 0/745 |

### OBS recording + VLC, uncapped

| Floor | Moment | A interval ms, median / p95 / max | B interval ms, median / p95 / max | Frames A / B | CPU ms/frame A / B | OBS skipped/total A · B |
|---|---|---:|---:|---:|---:|---:|
| 140 pieces | settled | 3.7 / 5.5 / 10 | 3.0 / 4.5 / 10 | 1,210 / 1,470 | 3.72 / 3.05 | 0/278 · 0/277 |
| 140 pieces | zoom in | 3.9 / 5.3 / 11 | 2.8 / 4.8 / 17 | 1,108 / 1,503 | 3.88 / 2.86 | 0/265 · 0/264 |
| 140 pieces | zoom out | 3.9 / 4.9 / 10 | 2.3 / 4.6 / 10 | 1,134 / 1,664 | 3.80 / 2.57 | 0/265 · 0/265 |
| 140 pieces | fade down + zoom | 6.3 / 12.9 / 33 | 5.0 / 8.4 / 36 | 1,745 / 2,319 | 6.93 / 5.21 | 0/746 · 0/745 |
| 140 pieces | fade up + wide | 5.0 / 10.1 / 23 | 4.5 / 9.0 / 17 | 2,183 / 2,484 | 5.55 / 4.88 | 0/746 · 0/745 |
| swept | settled | 3.9 / 5.1 / 10 | 2.7 / 4.2 / 8 | 1,177 / 1,622 | 3.84 / 2.78 | 0/278 · 0/277 |
| swept | zoom in | 3.2 / 4.4 / 8 | 3.2 / 4.6 / 10 | 1,354 / 1,365 | 3.17 / 3.15 | 0/265 · 0/264 |
| swept | zoom out | 3.5 / 5.1 / 10 | 3.1 / 4.3 / 10 | 1,235 / 1,432 | 3.48 / 3.01 | 0/265 · 0/265 |
| swept | fade down + zoom | 4.7 / 7.4 / 14 | 5.8 / 8.5 / 16 | 2,559 / 2,062 | 4.73 / 5.86 | 0/746 · 0/745 |
| swept | fade up + wide | 4.5 / 7.9 / 21 | 3.5 / 5.6 / 11 | 2,585 / 3,371 | 4.68 / 3.58 | 0/746 · 0/746 |

## Verification and handoff

The isolated evacuation test for lost glasses temporarily depleted the room. One subsequent popcorn setup timed out before measurement. The server was reseeded from the original 18773 snapshot while QA OBS was idle, and the popcorn event was checked again in a full house. The first uncapped real-load setup also timed out before recording because it required the independent Edge window to have the OBS aperture. The collector was corrected to check the aperture on the program source at each moment. All eight accepted recordings used the intended configuration. Every timed block received real chat and reported zero uncaught page exceptions.

The established portable OBS exited and its original configuration was restored. The owner's OBS and VLC were closed at preflight. After the eight recordings, the QA applications closed, both original OBS INIs matched their initial bytes, and the original collection, profile and VLC preferences matched their preflight hashes. The temporary collection and all eight recordings (385,949,282 bytes) were removed. The QA service PIDs and listeners cleared. The owner's three reserved service ports were clear at teardown.

Reproduction tools are `roxy3d/tools/sprite-timing.mjs`, `sprite-timing-summary.py`, `sprscenario.mjs` and `sprite-picture-compare.py`. The timing collector expects the isolated Job 17 rig, the A18 claim and usage monitor, and, for recording, its watchdog. Use the summary script with the local A18 evidence directory. The parity and picture modes use fresh headless pages and never run during timing. This branch contains measurements and QA tools only.
