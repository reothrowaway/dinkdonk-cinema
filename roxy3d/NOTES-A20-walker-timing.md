# Auditorium walker timing in OBS

4 Dec 2026. **Recommend promoting B to the live auditorium.** Under the owner’s NVENC recording and game-captured 4K HEVC playback, B used 18.1% less renderer CPU at 30 fps and delivered 34.2% more uncapped page frames. Both held 30 fps with zero render or encode skips across the four capped recordings. The picture check passed, including seated emote animation. Promotion awaits the owner.

Job 20 compares the two walker implementations at `d10f7f83` on `experimental/aud-walkers`. A is `walk=ref`. B is the default walker step, which caches unchanged style inputs and pauses the hidden HTML emote animations in the WebGL room. Both use the released sprite-list cache.

## Owner’s recording load

Renderer CPU fell from 6.04 to 4.95 ms per frame at 30 fps. The walker loop fell from 0.99 to 0.41 ms and style recalculation from 1.40 to 1.12 ms per frame. B used less CPU in all 12 measured moments. During lights down with a zoom and 140 pieces of litter, CPU fell from 10.10 to 8.45 ms per frame. During “Everyone leaves,” it fell from 4.74 to 4.00 ms.

Uncapped delivery rose from 322.3 to 432.6 fps, p95 fell from 5.3 to 4.3 ms, and the longest gap fell from 34.3 to 32.4 ms. The visits in ABBA order delivered 337.8, 444.3, 420.9 and 306.8 fps. Across the two uncapped recording workloads per version, OBS counted four render and seven encode skips for A, and zero render and four encode skips for B. All occurred outside the measured auditorium windows. With two recordings per version at each rate, these runs establish the observed headroom gain but give limited evidence about rare stalls.

The test ran the owner’s recording profile in a copy of the collection, with muted D3D11-decoded VLC, Game Capture, both cinema sources and a separate browser on DGG chat. Each recording included a cut to the lobby, a lobby zoom and return, and a cut back to the auditorium. The uncapped companion browser had its film bridge disabled. Each measured program window had an open film aperture. The Game Capture hook was active in every recording. The movie header confirmed 3840 × 2160 HEVC. Two decoded wide frames roughly 0.85 s apart showed the entire projected movie moving in each 1920 × 1080 recording. Mean luma change inside the screen ranged from 9.41 to 28.81 on a 0–255 scale. Mean VLC GPU decoder utilization ranged from 6.75% to 9.11%.

## Measurement

Each portable leg uses four ABBA sequences. Each owner-load leg calls for one ABBA sequence, with a separate recording for each visit. Both rooms use real DGG chat on the isolated relay at 18781. The 2560 × 1440 auditorium and lobby sources use `everyone=1`, and the lobby also uses `fit=cover`. The QA server runs on 18780. The served auditorium matched the checked-out page by SHA-256 (`5a02c3cf64986abf6e426754da1afc1b99ea9e3bbaca6ac5a0204a99635c7c0a`).

“Everyone leaves” clears the server’s assigned audience immediately while people on the page stand up over time. In the setup pilot, the first two blocks started with 135 and 117 people seated. Those two blocks are excluded. Before each measured block, the harness restores the same room from the saved 18773 real-chat roster, reloads the auditorium and waits for at least 130 people to be seated. Live chat continues during each block.

Each block covers five camera and lighting windows with 140 pieces of litter, then repeats the five after the sweep. The settled window lasts 2.3 s. Zoom-in and zoom-out cover the first 2.2 s of each move. Lights down with a follow toward 2.6× and lights up with a return to wide each run for 6.2 s. The last two windows cover 12 s after “Everyone leaves” and 3.5 s after reopening, while the crowd is still walking. The reopen measurement covers the transition back to accepting arrivals.

The 30 fps and synced-60 legs measure the OBS browser source. At 30 the sources use their custom rate. At 60 they follow OBS. The uncapped legs measure a foreground, GPU-accelerated, frame-unlimited Edge renderer alongside the two OBS sources at 60 Hz, following Job 18b. The stressed leg adds eight workers at 95% duty on the 16-logical-processor i7-12650H. The GPU is an RTX 3050 Laptop 6 GB. The harness checks the shared GPU claim, Blender process list and weekly usage before every block.

FPS divides foreground page callbacks by measured elapsed time. Interval statistics pool gaps within windows, using the median, nearest-rank p95 and longest observed gap. Renderer main CPU is the Chromium `ThreadTime` delta divided by delivered page frames. Style is the `RecalcStyleDuration` delta per delivered frame. The walker mean weights `DD_WALK.stats().ms` by its own loop count, and the maximum is the worst individual loop. The parity checker was disabled during timing. OBS render skips and total frames come from `GetStats`. Paint time was unavailable from these counters.

## Portable results

All 64 portable blocks began with 135 seated, and 19–25 figures were walking at the end of the departure window. Every capped quartet favored B on renderer CPU, with savings of 11.9–13.8% at 30 fps and 14.9–17.0% at synced 60. Each uncapped quartet favored B on frame delivery, by 29.5–37.6% normally and 32.0–40.9% under CPU stress. The worst normal uncapped interval grew from 55 to 65 ms, while the stressed maximum fell from 76 to 63 ms. All four portable legs had zero measured OBS render skips in both arms.

The stressed browser was restarted after a setup evaluation failed before its third block. The collector retained the two complete visits and retried the unfinished visit from a fresh seed. The three complete quartets after the restart all favored B.

## Picture and motion

The eight full-size PNGs compare independently loaded A and B pages receiving live chat. Both showed the same room and seat geometry at wide, the same occupied seat at 2.599×, and comparable lighting at 40.7% and 40.3% through the fade. Names tracked the followed seat on both pages. The separate wide overlay captures show real speech bubbles and dozers’ Zzz in each arm. Chat text, preshow slides, animation phases and the individual sleepers varied between captures. The wide images agreed within eight levels in every RGB channel for 98.1% of their pixels.

The close-up followed the same seated RIPBOZO wearer at the same projected position in both arms. Both atlases contained 16 frames for that emote. A had 21 running hidden CSS animations at the close capture. B had 24 paused and zero running. The 3.27-second, 1920 × 1080 candidate clip visibly shows the seated figure exhaling smoke. Decoded frames at 1.46 and 2.60 s show a steady seat and popcorn while the smoke changes. Inside a 72 × 34 pixel crop of the emote, 53.7% of pixels changed by more than 12 levels in at least one channel. The prior numeric parity runs also found zero mismatches across 5,963,649 chatter-frames and 5,640,605 with accelerated dozing. [Walker implementation and parity checks](NOTES-walkers-4dec.md)

The local evidence directory is `roxy3d/qa-night/a20/`. Open `room-comparison.jpg` for the four A/B picture pairs, `seated-emote.mp4` for the stream-size clip, and `emote-motion-detail.png` for the two decoded crops.

## Verification and cleanup

All 72 blocks started with 135 seated, received real chat and completed with zero uncaught page exceptions. The room roster and QA ports were isolated from the live services. The watchdog ran for the owner-load recordings. The OBS log contained eight recording starts, eight recording stops and zero stream starts. All eight recording files were deleted after decoding (510,721,590 bytes). The retained motion clip was captured separately from the QA browser.

Both owner INIs and both portable INIs matched their original bytes after exit. The owner’s original collection, profile and VLC preferences matched their preflight hashes. The temporary collection, portable profile, private backups, QA processes and listeners were cleared. The experiment adds one small cache object per chatter. This comparison did not isolate its heap cost.

The timing collector is `roxy3d/tools/sprite-timing.mjs <portable|real> <30|60|edge|stress> --walkers`. Its private rig setup and recording watchdog follow Job 18b. The `--walkers` mode uses `walker-reseed.ps1`. The untimed evidence comes from `walker-pictures.mjs`. Regenerate the tables from the local raw JSON with `python roxy3d/tools/sprite-timing-summary.py roxy3d/qa-night/a20`.

## Timing by leg and moment

| Rig and rate | Blocks A / B | FPS A / B | CPU ms/frame A / B | p95 ms A / B | Worst ms A / B | OBS render skips A / B | Walker mean ms A / B | Walker max ms A / B | Style ms/frame A / B | Median ms A / B | Frames A / B |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Portable OBS, 30 fps | 8 / 8 | 30.0 / 30.0 | 5.37 / 4.68 | 34.8 / 34.7 | 46 / 46 | 0 / 0 | 0.84 / 0.42 | 2.7 / 2.2 | 1.21 / 1.03 | 33.3 / 33.3 | 12,890 / 12,891 |
| Portable OBS, synced 60 | 8 / 8 | 60.0 / 60.0 | 4.39 / 3.68 | 17.9 / 17.9 | 29 / 29 | 0 / 0 | 0.79 / 0.36 | 2.3 / 2.3 | 0.94 / 0.75 | 16.7 / 16.7 | 25,781 / 25,785 |
| Portable OBS, uncapped | 8 / 8 | 391.3 / 521.1 | 2.49 / 1.87 | 3.8 / 3.1 | 55 / 65 | 0 / 0 | 0.51 / 0.20 | 6.2 / 5.2 | 0.50 / 0.33 | 2.4 / 1.8 | 168,179 / 223,966 |
| Portable OBS, uncapped, CPU stress | 8 / 8 | 150.6 / 208.4 | 6.47 / 4.67 | 10.6 / 8.4 | 76 / 63 | 0 / 0 | 1.40 / 0.53 | 14.4 / 11.7 | 1.31 / 0.85 | 6.2 / 4.4 | 64,783 / 89,589 |
| OBS recording + VLC, 30 fps | 2 / 2 | 30.0 / 30.0 | 6.04 / 4.95 | 35.0 / 34.9 | 51 / 46 | 0 / 0 | 0.99 / 0.41 | 3.4 / 3.5 | 1.40 / 1.12 | 33.3 / 33.3 | 3,223 / 3,224 |
| OBS recording + VLC, uncapped | 2 / 2 | 322.3 / 432.6 | 3.04 / 2.25 | 5.3 / 4.3 | 34 / 32 | 0 / 0 | 0.64 / 0.27 | 7.5 / 5.9 | 0.65 / 0.42 | 2.8 / 2.1 | 34,634 / 46,487 |


### Portable OBS, 30 fps

| Floor | Moment | A interval ms, median / p95 / max | B interval ms, median / p95 / max | Frames A / B | CPU ms/frame A / B | OBS skipped/total A · B | Walker mean ms A / B | Walker max ms A / B | Style ms/frame A / B |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 140 pieces | settled | 33.3 / 34.5 / 40 | 33.3 / 34.5 / 40 | 553 / 552 | 3.42 / 2.37 | 0/1104 · 0/1105 | 0.61 / 0.13 | 1.5 / 1.1 | 0.49 / 0.25 |
| 140 pieces | zoom in | 33.3 / 34.5 / 36 | 33.4 / 34.4 / 39 | 528 / 528 | 3.60 / 3.06 | 0/1057 · 0/1058 | 0.66 / 0.24 | 1.5 / 1.0 | 0.52 / 0.38 |
| 140 pieces | zoom out | 33.3 / 34.6 / 46 | 33.3 / 34.4 / 43 | 528 / 528 | 3.68 / 3.02 | 0/1057 · 0/1059 | 0.66 / 0.21 | 1.7 / 1.0 | 0.55 / 0.36 |
| 140 pieces | fade down + zoom | 33.3 / 35.1 / 45 | 33.3 / 35.0 / 46 | 1,488 / 1,488 | 8.07 / 7.38 | 0/2979 · 0/2977 | 0.79 / 0.37 | 1.7 / 1.3 | 1.98 / 1.82 |
| 140 pieces | fade up + wide | 33.4 / 35.1 / 40 | 33.3 / 35.1 / 38 | 1,488 / 1,488 | 7.93 / 7.30 | 0/2976 · 0/2977 | 0.80 / 0.37 | 1.8 / 1.1 | 2.04 / 1.87 |
| swept | settled | 33.3 / 34.5 / 36 | 33.3 / 34.4 / 36 | 552 / 552 | 3.60 / 2.83 | 0/1104 · 0/1105 | 0.78 / 0.33 | 1.3 / 1.1 | 0.65 / 0.43 |
| swept | zoom in | 33.3 / 34.5 / 36 | 33.3 / 34.4 / 36 | 528 / 529 | 3.74 / 3.00 | 0/1057 · 0/1056 | 0.81 / 0.35 | 1.7 / 1.0 | 0.71 / 0.50 |
| swept | zoom out | 33.4 / 34.5 / 36 | 33.4 / 34.4 / 35 | 529 / 528 | 3.71 / 2.93 | 0/1058 · 0/1058 | 0.79 / 0.32 | 1.4 / 1.1 | 0.70 / 0.49 |
| swept | fade down + zoom | 33.3 / 34.9 / 39 | 33.3 / 34.8 / 40 | 1,488 / 1,489 | 5.69 / 5.03 | 0/2980 · 0/2979 | 0.84 / 0.37 | 1.6 / 1.0 | 1.47 / 1.31 |
| swept | fade up + wide | 33.3 / 35.0 / 39 | 33.3 / 35.0 / 39 | 1,488 / 1,489 | 5.71 / 5.07 | 0/2976 · 0/2976 | 0.84 / 0.39 | 1.5 / 1.0 | 1.46 / 1.31 |
| swept | everyone leaves | 33.3 / 34.5 / 39 | 33.3 / 34.4 / 36 | 2,880 / 2,880 | 4.58 / 3.89 | 0/5764 · 0/5761 | 1.01 / 0.63 | 2.7 / 2.2 | 0.93 / 0.73 |
| swept | house open again | 33.3 / 34.5 / 38 | 33.3 / 34.4 / 36 | 840 / 840 | 4.29 / 3.55 | 0/1681 · 0/1681 | 0.97 / 0.59 | 1.6 / 1.8 | 0.83 / 0.62 |

### Portable OBS, synced 60

| Floor | Moment | A interval ms, median / p95 / max | B interval ms, median / p95 / max | Frames A / B | CPU ms/frame A / B | OBS skipped/total A · B | Walker mean ms A / B | Walker max ms A / B | Style ms/frame A / B |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 140 pieces | settled | 16.6 / 17.7 / 20 | 16.7 / 17.8 / 23 | 1,104 / 1,105 | 3.02 / 2.15 | 0/1104 · 0/1105 | 0.58 / 0.13 | 1.4 / 1.1 | 0.42 / 0.24 |
| 140 pieces | zoom in | 16.7 / 17.8 / 24 | 16.6 / 17.8 / 20 | 1,056 / 1,056 | 3.28 / 2.52 | 0/1057 · 0/1058 | 0.63 / 0.18 | 1.6 / 0.9 | 0.49 / 0.29 |
| 140 pieces | zoom out | 16.6 / 17.8 / 24 | 16.6 / 17.9 / 19 | 1,056 / 1,056 | 3.27 / 2.50 | 0/1058 · 0/1056 | 0.62 / 0.18 | 1.7 / 0.8 | 0.48 / 0.28 |
| 140 pieces | fade down + zoom | 16.6 / 18.1 / 29 | 16.7 / 18.1 / 29 | 2,978 / 2,978 | 6.13 / 5.38 | 0/2979 · 0/2977 | 0.73 / 0.29 | 1.6 / 1.1 | 1.37 / 1.18 |
| 140 pieces | fade up + wide | 16.7 / 18.1 / 21 | 16.6 / 18.1 / 26 | 2,977 / 2,978 | 6.08 / 5.31 | 0/2978 · 0/2977 | 0.75 / 0.30 | 1.9 / 1.2 | 1.39 / 1.19 |
| swept | settled | 16.7 / 17.8 / 19 | 16.7 / 17.8 / 19 | 1,104 / 1,105 | 3.19 / 2.46 | 0/1104 · 0/1106 | 0.75 / 0.30 | 1.3 / 0.9 | 0.59 / 0.39 |
| swept | zoom in | 16.7 / 17.8 / 19 | 16.7 / 17.8 / 19 | 1,056 / 1,058 | 3.37 / 2.67 | 0/1057 · 0/1058 | 0.76 / 0.32 | 1.5 / 1.1 | 0.66 / 0.47 |
| swept | zoom out | 16.7 / 17.8 / 19 | 16.7 / 17.8 / 20 | 1,056 / 1,056 | 3.35 / 2.60 | 0/1060 · 0/1057 | 0.77 / 0.30 | 1.5 / 0.8 | 0.66 / 0.45 |
| swept | fade down + zoom | 16.7 / 18.0 / 26 | 16.7 / 18.0 / 24 | 2,976 / 2,977 | 4.44 / 3.78 | 0/2977 · 0/2977 | 0.77 / 0.33 | 2.0 / 1.0 | 1.05 / 0.91 |
| swept | fade up + wide | 16.7 / 17.9 / 20 | 16.7 / 17.9 / 20 | 2,976 / 2,976 | 4.45 / 3.78 | 0/2977 · 0/2978 | 0.78 / 0.32 | 1.6 / 1.4 | 1.04 / 0.89 |
| swept | everyone leaves | 16.7 / 17.8 / 24 | 16.7 / 17.8 / 21 | 5,762 / 5,760 | 4.01 / 3.37 | 0/5763 · 0/5761 | 0.93 / 0.55 | 2.3 / 2.3 | 0.85 / 0.66 |
| swept | house open again | 16.7 / 17.8 / 20 | 16.7 / 17.8 / 23 | 1,680 / 1,680 | 3.77 / 3.12 | 0/1681 · 0/1682 | 0.92 / 0.53 | 1.6 / 1.1 | 0.78 / 0.58 |

### Portable OBS, uncapped

| Floor | Moment | A interval ms, median / p95 / max | B interval ms, median / p95 / max | Frames A / B | CPU ms/frame A / B | OBS skipped/total A · B | Walker mean ms A / B | Walker max ms A / B | Style ms/frame A / B |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 140 pieces | settled | 1.8 / 2.6 / 55 | 1.0 / 1.7 / 65 | 9,491 / 16,897 | 1.90 / 1.06 | 0/1109 · 0/1106 | 0.36 / 0.06 | 4.4 / 1.9 | 0.28 / 0.11 |
| 140 pieces | zoom in | 2.0 / 2.8 / 7 | 1.6 / 2.4 / 6 | 8,348 / 10,801 | 2.06 / 1.59 | 0/1059 · 0/1059 | 0.38 / 0.09 | 4.2 / 3.6 | 0.29 / 0.15 |
| 140 pieces | zoom out | 2.0 / 2.8 / 7 | 1.6 / 2.4 / 8 | 8,351 / 10,624 | 2.06 / 1.62 | 0/1061 · 0/1060 | 0.37 / 0.09 | 4.2 / 3.4 | 0.29 / 0.16 |
| 140 pieces | fade down + zoom | 2.8 / 4.3 / 23 | 2.1 / 3.6 / 22 | 16,747 / 21,634 | 2.89 / 2.24 | 0/2981 · 0/2977 | 0.47 / 0.17 | 6.2 / 4.1 | 0.57 / 0.39 |
| 140 pieces | fade up + wide | 2.8 / 4.5 / 11 | 2.1 / 3.9 / 10 | 16,520 / 21,206 | 2.94 / 2.29 | 0/2981 · 0/2976 | 0.49 / 0.19 | 4.9 / 4.0 | 0.59 / 0.41 |
| swept | settled | 2.1 / 2.8 / 8 | 1.5 / 2.2 / 17 | 8,482 / 11,738 | 2.13 / 1.53 | 0/1107 · 0/1107 | 0.47 / 0.17 | 3.8 / 3.4 | 0.39 / 0.24 |
| swept | zoom in | 2.2 / 2.9 / 9 | 1.6 / 2.3 / 7 | 7,823 / 10,344 | 2.20 / 1.66 | 0/1060 · 0/1059 | 0.49 / 0.19 | 3.6 / 4.1 | 0.41 / 0.28 |
| swept | zoom out | 2.2 / 2.9 / 8 | 1.6 / 2.3 / 7 | 7,859 / 10,414 | 2.19 / 1.65 | 0/1060 · 0/1059 | 0.49 / 0.19 | 3.8 / 4.5 | 0.42 / 0.28 |
| swept | fade down + zoom | 2.4 / 3.4 / 11 | 1.8 / 2.8 / 17 | 19,959 / 26,401 | 2.43 / 1.83 | 0/2977 · 0/2980 | 0.51 / 0.20 | 4.3 / 3.7 | 0.50 / 0.35 |
| swept | fade up + wide | 2.4 / 3.6 / 19 | 1.9 / 3.1 / 9 | 19,268 / 24,699 | 2.51 / 1.95 | 0/2977 · 0/2981 | 0.52 / 0.21 | 4.7 / 4.5 | 0.52 / 0.38 |
| swept | everyone leaves | 2.5 / 4.6 / 17 | 1.9 / 3.7 / 16 | 34,639 / 45,286 | 2.70 / 2.06 | 0/5762 · 0/5765 | 0.60 / 0.31 | 6.0 / 5.2 | 0.60 / 0.41 |
| swept | house open again | 2.5 / 3.4 / 16 | 1.9 / 2.7 / 16 | 10,692 / 13,922 | 2.56 / 1.97 | 0/1682 · 0/1685 | 0.61 / 0.33 | 4.8 / 4.0 | 0.59 / 0.41 |

### Portable OBS, uncapped, CPU stress

| Floor | Moment | A interval ms, median / p95 / max | B interval ms, median / p95 / max | Frames A / B | CPU ms/frame A / B | OBS skipped/total A · B | Walker mean ms A / B | Walker max ms A / B | Style ms/frame A / B |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 140 pieces | settled | 4.8 / 6.6 / 76 | 2.5 / 4.3 / 50 | 3,750 / 6,830 | 4.80 / 2.62 | 0/1118 · 0/1110 | 1.03 / 0.18 | 5.4 / 2.6 | 0.64 / 0.27 |
| 140 pieces | zoom in | 5.2 / 6.9 / 15 | 3.8 / 5.4 / 20 | 3,379 / 4,614 | 5.10 / 3.72 | 0/1060 · 0/1062 | 1.07 / 0.23 | 7.2 / 2.3 | 0.72 / 0.38 |
| 140 pieces | zoom out | 5.2 / 6.8 / 20 | 3.8 / 5.3 / 43 | 3,371 / 4,589 | 5.12 / 3.73 | 0/1061 · 0/1061 | 1.06 / 0.23 | 8.2 / 5.4 | 0.70 / 0.38 |
| 140 pieces | fade down + zoom | 8.6 / 13.4 / 52 | 6.9 / 11.1 / 63 | 5,540 / 7,026 | 8.74 / 6.87 | 0/2982 · 0/2984 | 1.37 / 0.50 | 10.7 / 6.0 | 1.82 / 1.32 |
| 140 pieces | fade up + wide | 8.5 / 13.6 / 67 | 6.4 / 10.8 / 25 | 5,588 / 7,398 | 8.67 / 6.55 | 0/2984 · 0/2979 | 1.42 / 0.52 | 11.2 / 9.5 | 1.84 / 1.27 |
| swept | settled | 5.4 / 7.1 / 31 | 3.8 / 5.1 / 29 | 3,336 / 4,768 | 5.42 / 3.78 | 0/1109 · 0/1109 | 1.34 / 0.45 | 8.5 / 5.0 | 0.93 / 0.53 |
| swept | zoom in | 5.6 / 7.5 / 16 | 3.9 / 5.2 / 12 | 3,091 / 4,495 | 5.59 / 3.82 | 0/1062 · 0/1063 | 1.39 / 0.49 | 7.6 / 5.9 | 1.02 / 0.58 |
| swept | zoom out | 5.6 / 7.0 / 14 | 3.9 / 5.0 / 12 | 3,170 / 4,529 | 5.44 / 3.82 | 0/1061 · 0/1061 | 1.35 / 0.47 | 6.3 / 2.0 | 1.00 / 0.59 |
| swept | fade down + zoom | 6.6 / 8.9 / 35 | 4.6 / 6.9 / 18 | 7,435 / 10,396 | 6.51 / 4.64 | 0/2983 · 0/2982 | 1.39 / 0.51 | 11.4 / 6.0 | 1.47 / 0.95 |
| swept | fade up + wide | 6.4 / 9.3 / 27 | 4.5 / 7.3 / 18 | 7,492 / 10,355 | 6.45 / 4.66 | 0/2983 · 0/2981 | 1.40 / 0.51 | 12.1 / 8.2 | 1.41 / 0.92 |
| swept | everyone leaves | 6.2 / 10.9 / 40 | 4.7 / 8.9 / 48 | 14,376 / 18,925 | 6.48 / 4.91 | 0/5767 · 0/5766 | 1.62 / 0.78 | 14.4 / 11.7 | 1.41 / 0.99 |
| swept | house open again | 6.5 / 8.6 / 18 | 4.9 / 6.3 / 15 | 4,255 / 5,664 | 6.45 / 4.84 | 0/1689 · 0/1687 | 1.68 / 0.84 | 9.4 / 5.6 | 1.48 / 1.04 |

### OBS recording + VLC, 30 fps

| Floor | Moment | A interval ms, median / p95 / max | B interval ms, median / p95 / max | Frames A / B | CPU ms/frame A / B | OBS skipped/total A · B | Walker mean ms A / B | Walker max ms A / B | Style ms/frame A / B |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 140 pieces | settled | 33.3 / 34.7 / 35 | 33.4 / 34.6 / 35 | 138 / 138 | 3.13 / 2.54 | 0/276 · 0/276 | 0.68 / 0.21 | 1.5 / 0.7 | 0.47 / 0.28 |
| 140 pieces | zoom in | 33.4 / 35.1 / 43 | 33.3 / 34.5 / 35 | 132 / 132 | 3.97 / 2.91 | 0/265 · 0/264 | 0.83 / 0.29 | 2.9 / 0.7 | 0.53 / 0.34 |
| 140 pieces | zoom out | 33.4 / 34.7 / 35 | 33.4 / 34.5 / 35 | 132 / 132 | 3.84 / 3.03 | 0/264 · 0/264 | 0.76 / 0.24 | 1.5 / 0.9 | 0.66 / 0.37 |
| 140 pieces | fade down + zoom | 33.3 / 35.9 / 51 | 33.3 / 35.5 / 46 | 372 / 373 | 10.10 / 8.45 | 0/744 · 0/745 | 0.99 / 0.36 | 2.2 / 1.3 | 2.62 / 2.21 |
| 140 pieces | fade up + wide | 33.3 / 35.6 / 40 | 33.2 / 35.5 / 41 | 372 / 372 | 8.79 / 7.77 | 0/746 · 0/744 | 0.97 / 0.35 | 1.8 / 1.0 | 2.24 / 2.00 |
| swept | settled | 33.4 / 34.5 / 35 | 33.3 / 34.4 / 35 | 138 / 138 | 3.93 / 2.71 | 0/277 · 0/276 | 0.95 / 0.32 | 1.8 / 0.7 | 0.71 / 0.38 |
| swept | zoom in | 33.3 / 34.6 / 35 | 33.3 / 34.6 / 35 | 132 / 132 | 4.03 / 2.78 | 0/265 · 0/264 | 0.94 / 0.31 | 1.9 / 0.8 | 0.72 / 0.40 |
| swept | zoom out | 33.3 / 34.8 / 36 | 33.3 / 34.8 / 35 | 132 / 132 | 3.82 / 2.95 | 0/265 · 0/265 | 0.88 / 0.32 | 1.4 / 0.6 | 0.69 / 0.45 |
| swept | fade down + zoom | 33.3 / 35.2 / 38 | 33.4 / 35.0 / 36 | 372 / 373 | 7.00 / 5.58 | 0/744 · 0/744 | 1.02 / 0.34 | 1.9 / 0.8 | 1.91 / 1.52 |
| swept | fade up + wide | 33.2 / 35.2 / 37 | 33.3 / 34.9 / 38 | 372 / 372 | 6.41 / 5.16 | 0/744 · 0/744 | 0.99 / 0.37 | 2.0 / 1.2 | 1.64 / 1.33 |
| swept | everyone leaves | 33.3 / 34.7 / 42 | 33.3 / 34.7 / 36 | 720 / 720 | 4.74 / 4.00 | 0/1441 · 0/1441 | 1.10 / 0.63 | 3.4 / 3.5 | 0.96 / 0.76 |
| swept | house open again | 33.3 / 34.8 / 36 | 33.3 / 34.7 / 35 | 211 / 210 | 4.75 / 3.62 | 0/420 · 0/420 | 1.17 / 0.58 | 2.4 / 1.2 | 0.94 / 0.70 |

### OBS recording + VLC, uncapped

| Floor | Moment | A interval ms, median / p95 / max | B interval ms, median / p95 / max | Frames A / B | CPU ms/frame A / B | OBS skipped/total A · B | Walker mean ms A / B | Walker max ms A / B | Style ms/frame A / B |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 140 pieces | settled | 2.0 / 2.9 / 6 | 0.9 / 1.8 / 5 | 2,246 / 4,342 | 2.01 / 1.04 | 0/277 · 0/278 | 0.45 / 0.08 | 3.4 / 0.9 | 0.28 / 0.07 |
| 140 pieces | zoom in | 2.2 / 3.2 / 8 | 1.7 / 2.7 / 8 | 1,931 / 2,392 | 2.24 / 1.80 | 0/265 · 0/265 | 0.45 / 0.13 | 3.5 / 2.9 | 0.37 / 0.15 |
| 140 pieces | zoom out | 2.3 / 3.4 / 9 | 1.8 / 2.6 / 7 | 1,829 / 2,290 | 2.37 / 1.89 | 0/266 · 0/265 | 0.48 / 0.14 | 3.6 / 3.5 | 0.40 / 0.16 |
| 140 pieces | fade down + zoom | 3.8 / 6.4 / 34 | 3.4 / 6.0 / 32 | 3,051 / 3,376 | 3.98 / 3.58 | 0/746 · 0/745 | 0.60 / 0.26 | 7.1 / 5.9 | 0.93 / 0.80 |
| 140 pieces | fade up + wide | 3.1 / 5.7 / 16 | 2.9 / 5.6 / 16 | 3,602 / 3,895 | 3.38 / 3.11 | 0/745 · 0/745 | 0.59 / 0.28 | 5.3 / 2.8 | 0.72 / 0.59 |
| swept | settled | 2.2 / 3.1 / 9 | 1.8 / 2.7 / 7 | 2,025 / 2,469 | 2.23 / 1.82 | 0/276 · 0/276 | 0.55 / 0.23 | 3.9 / 1.9 | 0.41 / 0.22 |
| swept | zoom in | 2.4 / 3.4 / 7 | 2.0 / 2.9 / 8 | 1,781 / 2,156 | 2.43 / 2.00 | 0/264 · 0/265 | 0.56 / 0.26 | 3.3 / 4.3 | 0.50 / 0.33 |
| swept | zoom out | 2.6 / 4.4 / 8 | 1.9 / 2.8 / 7 | 1,569 / 2,204 | 2.75 / 1.96 | 0/265 · 0/265 | 0.66 / 0.25 | 1.8 / 4.4 | 0.55 / 0.36 |
| swept | fade down + zoom | 3.5 / 6.3 / 16 | 2.6 / 4.4 / 10 | 3,250 / 4,473 | 3.72 / 2.71 | 0/745 · 0/746 | 0.72 / 0.28 | 5.2 / 1.9 | 0.92 / 0.65 |
| swept | fade up + wide | 3.2 / 5.1 / 12 | 2.1 / 3.6 / 9 | 3,653 / 5,449 | 3.31 / 2.21 | 0/746 · 0/745 | 0.72 / 0.27 | 7.5 / 2.5 | 0.73 / 0.43 |
| swept | everyone leaves | 2.9 / 5.5 / 18 | 2.1 / 4.1 / 19 | 7,482 / 10,433 | 3.13 / 2.24 | 0/1440 · 0/1440 | 0.76 / 0.36 | 5.4 / 3.5 | 0.70 / 0.47 |
| swept | house open again | 2.9 / 5.0 / 11 | 2.2 / 3.2 / 8 | 2,215 / 3,008 | 3.11 / 2.28 | 0/421 · 0/422 | 0.78 / 0.42 | 4.9 / 4.1 | 0.74 / 0.50 |
