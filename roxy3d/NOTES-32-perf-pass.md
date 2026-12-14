# Performance of both cinema rooms in portable OBS and Edge

14 Dec 2026 · `experimental/perf-14dec` · Live page baseline `e650e91e`. The branch started at `90572804`, which added the job brief.

**Stopped at the owner's direction on 14 Dec 2026.** No prototype is recommended for promotion. The owner asked Claude to plan a lobby renderer rewrite. See [final decisions](#final-decisions).

**Update after Addendum 2.** The current tour findings are under [Poll zoom diagnosis](#poll-zoom-diagnosis). The earlier live baseline and completed paired measurements are preserved below. They predate the new poll styling in `34480e7d`. The QA copy used for the tours includes that update. It removes the washed-out blending and moving film overlays while retaining the empty blend layer needed for sharp counts. The earlier prop cache is **rejected** and removed from the QA page.

## What the numbers measure

Portable OBS 32.2.2 ran on the RTX 3050 Laptop GPU. Both 2560×1440 sources stayed loaded on a 2560×1440, 60 Hz canvas and output. The browser rates were custom 30, synchronized 60, and custom 1,000 with CEF's frame limiter and GPU vsync disabled. The last setting measures uncapped browser headroom. OBS still records at 60. The encoder was NVENC H.264, CBR 10 Mbps, P5 HQ, quarter-resolution multipass, high profile, two B-frames, eight-frame lookahead and adaptive quantization. The muted, looping QA video played under the keyed auditorium through the worktree's corner-pin bridge. These tests exclude the owner's OBS, VLC, 4K movie and game capture.

The test server on 18782 received real DGG chat from the isolated relay on 18781. Both rooms started empty. Everyone was selected in the test room and both URLs used `everyone=1`, with `fit=cover` in the lobby. The Christmas packs were enabled. The two ignored fly-through assets matched the shared checkout by SHA-256. The eight poll entries came from accepted suggestions in rounds 9 and 11. The server received the draft in building state. The projector displayed four depth bands, each with a strip of eight posters plus six wraparound cards. The house fills according to the real seat rules, including a Yee-only front row. A waiting list can coexist with empty front seats.

Each baseline used a lobby at least ten minutes old. The camera director and automatic phase changes were off. The look director, weather, speech and room activity continued. Two follows and returns per room targeted real chatters at 2.6×. Zoom rows pool the first 2.4 seconds of each movement. The harness waited for close and wide framing before reversing. It excluded failed follow attempts. Lights down plus follow and lights up plus return each ran for 6.3 seconds. The panel test replayed the panel's HTTP requests on the isolated bridge, allowing 5.1 seconds to warm the incoming source, then measuring the first 2.4 seconds after requesting the cut. Warm-up rows measure the **incoming off-canvas page**. Raw switches used OBS directly for 2.6 seconds. The auditorium raw cut followed a recent warm-up. The lobby raw cut followed the auditorium workload. The two hidden intervals differ.

Frames are delivered page animation callbacks. FPS divides that count by the full wall window. Median, p95 and worst are successive callback gaps in milliseconds. First is the wait from the start of the window to its first callback, reported separately. Late counts gaps over 50 ms at 30 and over 25 ms at 60. Uncapped uses the same 25 ms reference to count long gaps. Main is renderer main-thread CPU from CDP ThreadTime. GPU proc is CPU consumed by the entire browser GPU process across both rooms, including parallel threads. Both are milliseconds per delivered page frame. GPU proc does not measure hardware execution time. OBS ms is the endpoint rolling average render time, averaged over repeated windows. Render lag and output skips are separate GetStats counter deltas. The same missed output can affect both counters.

## Baseline

### 30 fps

| Room and moment | Frames | fps | Median | p95 | Worst | First | Late | Main | GPU proc | OBS ms | Render lag | Output skips |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Lobby settled | 360 | 29.99 | 33.40 | 37.00 | 45.40 | 25.70 | 0 | 10.77 | 22.58 | 0.29 | 0 | 0 |
| Lobby zoom in | 140 | 29.15 | 33.40 | 45.40 | 66.80 | 20.10 | 4 | 13.69 | 25.51 | 0.33 | 0 | 0 |
| Lobby zoom out | 144 | 29.95 | 33.40 | 37.10 | 46.60 | 21.80 | 0 | 12.45 | 24.36 | 0.30 | 0 | 0 |
| Lobby poll ×8 | 414 | 29.55 | 33.30 | 39.40 | 73.40 | 41.00 | 6 | 12.01 | 27.69 | 0.29 | 0 | 0 |
| Aud. warm-up | 86 | 16.86 | 40.80 | 144.80 | 302.10 | 85.20 | 30 | 24.74 | 87.70 | 0.51 | 0 | 0 |
| Aud. panel cut | 70 | 29.15 | 33.10 | 35.70 | 67.80 | 55.20 | 1 | 7.91 | 15.42 | 0.53 | 0 | 0 |
| Lobby warm-up | 116 | 22.71 | 34.90 | 68.20 | 337.40 | 42.50 | 21 | 17.69 | 64.17 | 0.86 | 0 | 0 |
| Lobby panel cut | 67 | 27.89 | 33.90 | 54.40 | 97.00 | 37.40 | 4 | 13.97 | 36.82 | 0.33 | 0 | 0 |
| Aud. raw cut | 78 | 29.98 | 33.30 | 35.90 | 52.80 | 23.70 | 1 | 8.05 | 41.43 | 0.60 | 0 | 0 |
| Aud. settled | 360 | 29.99 | 33.30 | 35.00 | 36.60 | 25.80 | 0 | 5.65 | 5.96 | 0.43 | 0 | 0 |
| Aud. zoom in | 144 | 29.99 | 33.30 | 34.70 | 36.20 | 31.40 | 0 | 6.01 | 6.86 | 0.49 | 0 | 0 |
| Aud. zoom out | 144 | 29.98 | 33.20 | 34.80 | 35.80 | 29.40 | 0 | 6.09 | 7.00 | 0.50 | 0 | 0 |
| Aud. down + in | 189 | 29.98 | 33.20 | 37.20 | 50.30 | 12.40 | 1 | 10.67 | 9.43 | 0.51 | 0 | 0 |
| Aud. up + out | 189 | 29.99 | 33.10 | 38.00 | 40.10 | 34.00 | 0 | 8.88 | 6.96 | 0.50 | 0 | 0 |
| Lobby raw cut | 61 | 23.35 | 34.20 | 69.90 | 379.40 | 22.90 | 3 | 13.48 | 48.99 | 0.55 | 0 | 0 |
| Lobby fly-through | 1651 | 29.65 | 33.30 | 37.00 | 188.50 | 18.00 | 11 | 11.87 | 18.81 | 0.37 | 2 | 2 |
| Aud. t1 | 333 | 29.99 | 33.30 | 35.50 | 47.70 | 30.80 | 0 | 7.29 | 5.68 | 0.53 | 0 | 0 |
| Aud. t2 | 385 | 29.91 | 33.30 | 35.60 | 38.80 | 51.50 | 0 | 6.87 | 4.19 | 0.51 | 0 | 0 |
| Aud. t3 | 333 | 30.01 | 33.30 | 35.60 | 38.10 | 24.80 | 0 | 7.35 | 4.38 | 0.50 | 0 | 0 |

1 visit(s), 880 new messages. Peak sampled working set per process in MiB, largest instance of each type, browser 656, renderer 446, GPU 1686, storage 18, network 37.

### 60 fps

| Room and moment | Frames | fps | Median | p95 | Worst | First | Late | Main | GPU proc | OBS ms | Render lag | Output skips |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Lobby settled | 373 | 31.06 | 32.70 | 44.30 | 57.30 | 16.90 | 316 | 14.57 | 45.77 | 0.38 | 0 | 0 |
| Lobby zoom in | 156 | 32.40 | 31.70 | 49.60 | 70.80 | 20.20 | 113 | 14.85 | 39.71 | 0.37 | 0 | 0 |
| Lobby zoom out | 153 | 31.71 | 32.50 | 43.80 | 55.50 | 16.40 | 121 | 16.02 | 40.19 | 0.38 | 0 | 0 |
| Lobby poll ×8 | 444 | 31.69 | 32.70 | 40.30 | 61.10 | 21.90 | 381 | 13.48 | 44.55 | 0.36 | 0 | 0 |
| Aud. warm-up | 150 | 29.33 | 32.00 | 54.40 | 164.90 | 67.20 | 104 | 11.79 | 52.93 | 0.71 | 0 | 0 |
| Aud. panel cut | 142 | 59.10 | 16.70 | 18.80 | 27.40 | 9.30 | 2 | 5.60 | 8.09 | 0.52 | 0 | 0 |
| Lobby warm-up | 133 | 25.97 | 33.70 | 60.90 | 382.10 | 45.90 | 111 | 15.11 | 61.06 | 0.70 | 0 | 0 |
| Lobby panel cut | 74 | 30.58 | 32.90 | 49.70 | 78.90 | 16.90 | 62 | 13.50 | 44.49 | 0.37 | 0 | 0 |
| Aud. raw cut | 132 | 50.51 | 17.20 | 30.50 | 73.70 | 37.20 | 21 | 7.45 | 32.95 | 0.67 | 0 | 0 |
| Aud. settled | 721 | 60.02 | 16.70 | 18.10 | 20.80 | 3.00 | 0 | 4.63 | 4.76 | 0.51 | 0 | 0 |
| Aud. zoom in | 289 | 60.00 | 16.70 | 18.10 | 19.50 | 16.00 | 0 | 5.19 | 5.12 | 0.54 | 0 | 0 |
| Aud. zoom out | 289 | 60.08 | 16.60 | 18.10 | 22.40 | 13.50 | 0 | 4.98 | 5.53 | 0.55 | 0 | 0 |
| Aud. down + in | 378 | 59.95 | 16.70 | 19.60 | 21.10 | 11.80 | 0 | 9.20 | 7.01 | 0.51 | 0 | 0 |
| Aud. up + out | 375 | 59.43 | 16.80 | 20.90 | 32.30 | 21.90 | 4 | 9.31 | 6.12 | 0.59 | 0 | 0 |
| Lobby raw cut | 66 | 25.23 | 33.00 | 52.70 | 337.70 | 20.60 | 61 | 14.41 | 61.19 | 0.61 | 0 | 0 |
| Lobby fly-through | 3040 | 54.97 | 17.10 | 31.90 | 96.40 | 11.50 | 270 | 9.16 | 14.27 | 0.44 | 3 | 3 |
| Aud. t1 | 665 | 58.74 | 16.70 | 20.50 | 24.10 | 7.60 | 0 | 5.88 | 4.48 | 0.57 | 0 | 0 |
| Aud. t2 | 771 | 59.78 | 16.70 | 19.80 | 26.20 | 69.00 | 2 | 5.85 | 3.51 | 0.59 | 0 | 0 |
| Aud. t3 | 676 | 59.98 | 16.60 | 20.70 | 26.80 | 15.30 | 1 | 6.66 | 3.88 | 0.57 | 0 | 0 |

1 visit(s), 988 new messages. Peak sampled working set per process in MiB, largest instance of each type, browser 675, renderer 383, GPU 2023, storage 18, network 33, tracing 38.

### Uncapped

| Room and moment | Frames | fps | Median | p95 | Worst | First | Late | Main | GPU proc | OBS ms | Render lag | Output skips |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Lobby settled | 617 | 51.37 | 19.30 | 29.00 | 38.40 | 11.70 | 94 | 12.53 | 42.53 | 0.41 | 0 | 0 |
| Lobby zoom in | 192 | 39.62 | 22.70 | 47.40 | 66.10 | 10.30 | 80 | 16.71 | 55.26 | 0.44 | 0 | 0 |
| Lobby zoom out | 225 | 46.22 | 20.60 | 35.80 | 47.20 | 10.20 | 59 | 14.75 | 47.53 | 0.43 | 0 | 0 |
| Lobby poll ×8 | 687 | 48.98 | 20.80 | 28.60 | 36.80 | 8.10 | 130 | 12.89 | 44.64 | 0.42 | 0 | 0 |
| Aud. warm-up | 374 | 73.06 | 10.60 | 27.80 | 195.20 | 122.80 | 24 | 13.21 | 30.84 | 0.59 | 1 | 1 |
| Aud. panel cut | 372 | 154.52 | 6.10 | 9.70 | 14.10 | 6.70 | 0 | 6.33 | 7.26 | 0.66 | 0 | 0 |
| Lobby warm-up | 158 | 30.90 | 29.20 | 48.90 | 383.80 | 18.80 | 106 | 18.38 | 71.14 | 0.80 | 0 | 0 |
| Lobby panel cut | 108 | 44.89 | 22.30 | 33.10 | 39.40 | 10.20 | 30 | 15.08 | 47.26 | 0.45 | 0 | 0 |
| Aud. raw cut | 319 | 122.19 | 7.90 | 10.60 | 67.90 | 14.20 | 1 | 7.72 | 17.86 | 0.84 | 0 | 0 |
| Aud. settled | 2765 | 225.57 | 4.10 | 6.30 | 261.80 | 3.30 | 2 | 4.16 | 4.59 | 0.67 | 0 | 0 |
| Aud. zoom in | 1028 | 212.71 | 4.60 | 6.30 | 9.10 | 4.20 | 0 | 4.59 | 4.56 | 0.69 | 0 | 0 |
| Aud. zoom out | 981 | 203.19 | 4.80 | 6.70 | 10.50 | 4.80 | 0 | 4.80 | 4.28 | 0.69 | 0 | 0 |
| Aud. down + in | 820 | 129.86 | 7.10 | 12.70 | 34.40 | 4.80 | 1 | 7.48 | 6.48 | 0.58 | 0 | 0 |
| Aud. up + out | 1015 | 160.86 | 5.60 | 11.60 | 16.70 | 3.80 | 0 | 6.08 | 4.98 | 0.60 | 0 | 0 |
| Lobby raw cut | 94 | 36.00 | 23.10 | 44.60 | 362.30 | 22.40 | 30 | 14.71 | 57.64 | 0.71 | 0 | 0 |
| Lobby fly-through | 4147 | 54.36 | 17.30 | 29.60 | 57.30 | 7.80 | 541 | 13.73 | 39.54 | 0.63 | 3 | 3 |
| Aud. t1 | 1900 | 168.28 | 5.50 | 9.30 | 17.70 | 3.70 | 0 | 5.68 | 6.61 | 0.54 | 0 | 0 |
| Aud. t2 | 2290 | 177.87 | 5.30 | 8.80 | 16.40 | 33.40 | 0 | 4.83 | 5.68 | 0.50 | 0 | 0 |
| Aud. t3 | 1954 | 172.75 | 5.50 | 9.00 | 19.80 | 5.20 | 0 | 5.63 | 6.52 | 0.52 | 0 | 0 |

1 visit(s), 864 new messages. Peak sampled working set per process in MiB, largest instance of each type, browser 714, renderer 478, GPU 2198, storage 18, network 34.

The 30, 60 and uncapped lobby windows ended at page ages 618, 617 and 617 seconds. At entry, `/ctl/room-state` and `/ctl/room-roster` showed 34 / 39 / 34 lobby chatters, including 6 / 9 / 10 on the street, 8 / 10 / 5 chatting and 2 / 0 / 3 at the jukebox. The auditorium had 123 / 124 / 124 seated and 187 / 168 / 167 waiting. One failed random follow each at 30 and uncapped was retried. No page exceptions or console errors were captured in the accepted baseline visits. The separate relay observer counts include warm-up. Initial working sets in MiB follow.

| Browser setting | OBS | Renderer processes, descending | GPU process | Network | Storage | Trace service |
|---|---:|---|---:|---:|---:|---:|
| 30 | 417 | 446, 189, 24 | 993 | 37 | 18 | — |
| 60 | 423 | 383, 233, 25 | 1,335 | 32 | 18 | 38 |
| Uncapped | 417 | 478, 232, 24 | 1,100 | 34 | 18 | — |

The 60 fps pages were used for separate return-cut attribution during warm-up. Tracing was detached and the lobby back on program for more than three minutes before recording. The uncapped auditorium's 261.8 ms interval was internal to the settled window. Its cause is unresolved. The fly-through reached its native cut in 55.7 / 55.3 / 76.3 seconds. The uncapped player's video quality counter read 235 dropped frames at the end of the 53.33 s media timeline. Animation callbacks can continue during a stalled video. Each screen shot reached its expected state and OBS scene. Nine decoded frames per baseline were saved locally, then the recordings were deleted.

## Where the time went

1. **Returning to a hidden lobby.** The worst raw return intervals were 379 / 338 / 362 ms versus 97 / 79 / 39 ms after warm-up. The panel moved much of the cost off program. The incoming lobby still hit 337 / 382 / 384 ms while warming. Neither cut method eliminated all late frames. The first callback came quickly on the raw returns. The long stall came afterward.

   Two extra 60 Hz CEF diagnostic runs reached 360 and 312 ms. The latter stalled between callbacks one and two. Inside the 312 ms gap, Chromium's wait for commit covered 275 ms, concurrent workers ran 412 image decodes (565 ms summed), 417 uploads (92 ms), 337 raster tasks (126 ms) and GPU raster flushes (95 ms). The corresponding auditorium return had a 37 ms gap and two decodes. These browser-wide trace scopes overlap. No attempt was made to sum them into elapsed time.

2. **Lobby paint and compositing.** At synchronized 60, the baseline wide room produced 31.1 callbacks/s without the poll and 31.7 with it. Uncapped, those figures were 51.4 and 49.0. Different chat, looks and windows limit the inference about the poll's incremental cost. In headless Edge the poll raised passes per callback from 38.8 to 45.8 and 50.1. The four picture layers accounted for 153/2,782 and 151/3,237 raster tasks. The layers identified by their first painted walker element (`.sh`) accounted for 1,924 and 2,218. This label does not isolate a shadow's own painting cost. Zoom-in reached 27.6 raster tasks per callback including 672 tasks on fading glass and marquee layers and 1,451 on walker layers. Wide paint and layerization were costlier than the sampled script functions.
3. **Fly-through playback.** All three baseline recordings showed OBS skips during this transition. In Edge, `sampleIn` was the leading sampled function at entry. The lobby continued to paint underneath. In flight there were 1,983 walker-layer raster tasks out of 2,483, but only 2.9 display passes per callback compared with 38.8 in the settled lobby. These counters do not partition the packed VP9 decoder, WebGL drawing and bridge wait. The measured 76 s uncapped visit is a reason to check playback separately from page FPS.
4. **Auditorium fades.** The keyed OBS room held 60.0 fps settled, 60.0 going dark and 59.4 coming up. Main-thread work approximately doubled on both fades. The Edge trace showed extra script and style work. The names layer accounted for 1,016/1,321 raster tasks going down, then 778/1,386 coming up, with another 173 on individual name layers. No image frame decodes appeared in either fade sample. The later queue experiment tested whether the auditorium could still gain headroom.

### Trace attribution

Headless Edge ran alone with GPU rasterization, uncapped, 2560×1440, `everyone=1&ctl=0`, one room at a time. The auditorium trace harness exposed the existing control function in memory to drive the actual phase changes without connecting the panel. The first attempted fade traces were discarded because phase requests to the server did not switch the disconnected pages' lights. The repeats verified the lights-down class and camera transforms. Edge had no OBS key or film decoder. OBS provided the recording numbers above.

Trace entries are summed event CPU duration in ms per page callback where available, elapsed duration otherwise. Script uses FunctionCall, style uses UpdateLayoutTree, GPU main uses non-nested CrGpuMain tasks, decode uses ImageFrameGenerator image decoding. Tiles and passes count RasterTask and DirectRenderer draw-pass events per callback. The trace includes overlapping tasks and nested scopes. V8 self samples show the three busiest named page entries per window. Trace overhead, changing filters, speech and the sampled camera paths preclude using these for delivery rates.

| Edge window | Script | Style | Layout | Prepaint | Paint | Layerize | Raster | Tiles | Passes | GPU main | Decode | V8 self samples, ms/frame |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| lobby settled | 1.48 | 1.52 | 0.13 | 0.67 | 5.74 | 3.72 | 0.58 | 18.57 | 38.84 | 10.37 | 0.21 | drawFigure 0.08, frame 0.06, stepPropLoops 0.06 |
| lobby in | 1.75 | 2.82 | 0.20 | 0.92 | 6.23 | 4.55 | 1.77 | 27.60 | 35.62 | 12.93 | 0.13 | drawFigure 0.14, stepPropLoops 0.13, frame 0.07 |
| lobby out | 1.10 | 2.06 | 0.23 | 0.65 | 4.76 | 2.97 | 1.34 | 19.37 | 23.57 | 6.76 | 0.01 | drawFigure 0.06, stepPropLoops 0.05, place 0.04 |
| lobby poll | 1.24 | 1.46 | 0.23 | 0.63 | 5.73 | 3.79 | 0.47 | 15.54 | 45.80 | 10.41 | 0.10 | stepPropLoops 0.10, drawFigure 0.05, frame 0.03 |
| lobby poll-second | 1.39 | 1.49 | 0.25 | 0.66 | 5.94 | 3.77 | 0.62 | 18.50 | 50.09 | 11.94 | 0.05 | stepPropLoops 0.09, drawFigure 0.06, measurePending 0.05 |
| lobby flight-entry | 1.36 | 1.34 | 0.21 | 0.59 | 4.73 | 3.28 | 0.48 | 17.47 | 18.13 | 7.37 | 0.08 | sampleIn 0.24, stepPropLoops 0.07, drawFigure 0.05 |
| lobby flight | 1.99 | 1.36 | 0.45 | 0.63 | 4.99 | 3.34 | 0.47 | 16.12 | 2.87 | 4.88 | 0.03 | setMarqueeText 0.08, stepPropLoops 0.07, drawFigure 0.05 |
| auditorium settled | 1.05 | 0.21 | 0.00 | 0.13 | 1.15 | 0.13 | 0.01 | 0.17 | 3.31 | 0.85 | 0.00 | spawn 0.21, glBuildFast 0.07, step 0.05 |
| auditorium in | 1.06 | 0.40 | 0.00 | 0.14 | 1.34 | 0.32 | 0.11 | 1.75 | 3.74 | 1.52 | 0.00 | spawn 0.18, glBuildFast 0.07, step 0.06 |
| auditorium out | 1.04 | 0.26 | 0.00 | 0.14 | 1.19 | 0.30 | 0.08 | 1.00 | 3.58 | 1.19 | 0.00 | spawn 0.21, glBuildFast 0.06, tick 0.04 |
| auditorium down | 1.72 | 0.63 | 0.07 | 0.26 | 1.53 | 0.30 | 0.14 | 1.82 | 2.83 | 1.16 | 0.00 | spawn 0.24, glBuildFast 0.12, step 0.11 |
| auditorium up | 1.40 | 0.54 | 0.02 | 0.18 | 1.33 | 0.26 | 0.13 | 1.56 | 3.76 | 1.03 | 0.00 | spawn 0.18, setHouse 0.11, step 0.08 |

## Archived portable OBS pairs before Addendum 2

Only the prop cache ran this series, at 30 and 60. The owner stopped it before uncapped recording. Within one OBS session the same two QA pages stay resident across twelve full visits in order `ABBA ABBA ABBA`. A is off, B is on. The other room has its candidate off throughout. The QA lobby loads the existing QA transition script, which differs from the live one. The QA auditorium includes its existing clock diagnostics. The arrival check was factored into a function after the first cache series started, with its normal per-person call retained when off. Compare B to its same-series A, especially for transitions. Keep the live baseline separate.

Each visit uses a fresh NVENC recording. Wide and poll windows last 3.6 and 6.5 seconds here. Moves, fades, cuts and all four transitions follow the baseline procedure. A separate observer checks incoming chat. Start and end samples check room state, process memory and the candidate setting. After stopping each recording the harness decodes nine frames across the program and deletes the MKV. Only short silent review excerpts and local diagnostics are retained. The source size, 1920×1080 coordinate system, original art, zoom and canvas resolution stay the same.

In full tables, each cell reads **A / B**. Frames and counts are totals, intervals are pooled, CPU times are per delivered frame, and First is the longest wait for a first callback. For the paired analysis the six adjacent AB or BA pairs get equal weight. Delta is the median of B minus A within pairs, which can differ from subtracting the two medians. Faster FPS and lower costs count as improvements. The number of walkers or people waiting is context only. Ordinary windows combine settled, both zoom directions and either the poll or both fades. They exclude cuts and transitions. Memory rows sum each process type at visit start. Working sets can retain allocations or share pages, and the same GPU process handles both sources. These tests are live samples with different looks, chatter activity, follow targets and queues. A small difference without a consistent direction across pairs is weak evidence.

## Lobby candidate · retain static props

`lobby-qa.html?everyone=1&fit=cover&propcache=1` copies 303 plain static depth slices at native size to CPU-backed canvases in their original positions. The image remains available for load, error and context-loss fallback. This extends the existing art-plate idea to small occluders. It leaves animated props, glass, neon, bridge, poll trim and standee alone. In `propcache=ab`, switching off restores the images and releases the canvas stores. The raw RGBA budget is 98,333,568 bytes (93.78 MiB), before DOM and browser overhead. The test targets re-decoding on return to program. Keeping the hidden room actively rendering would spend headroom throughout the other scene, as the earlier keeper test showed. I excluded the previously tested lobby renderer replacements, November script tweaks and further walker layer changes.

### Picture check

The headless Edge capture uses one page and A → B → A again at 2560×1440. It holds animation callbacks, fallback intervals, video and CSS motion, hides transient DOM walkers and speech for the static comparison and retains the actual rendered room. Absolute mean per-channel differences on a 0–255 scale for A/B versus A/A again were 0.331 versus 0.140 wide, 1.769 versus 1.739 close, and 0.378 versus 0.235 with the poll. The close reference itself changed as a transient element disappeared. Edges differed slightly between the image and canvas paths. No missing scenery, changed depth order or obvious loss of detail appeared in the inspected frames. Pixel identity was not established. The unchanged auditorium gave zero difference wide and close, with 0.0244 for both comparisons during a fade. Local `perf32/pair-30-{1,2}.mp4` are 11.5 s stream-size excerpts with the crowd visible, covering lobby wide, follow, poll, auditorium wide and dimming with follow. Decoded samples showed the poster strips, decorations, names, seated crowd and keyed test pattern in both. The clips have different live chat and camera targets.

### Decision on the old experiment

**Reject.** In six adjacent pairs at 60, raw return gaps improved every time (median of worst gaps 365 → 240 ms), but the warmed visible cut stayed essentially flat (46.2 → 46.5 ms). All six zoom pairs lost FPS (31.92 → 29.46 median), with paired median increases of 4.45 ms main and 5.00 ms GPU-process CPU per frame and 171 MiB across renderer working sets. All six 30 fps zoom pairs also used more main CPU. No captured console errors in 24 completed visits. Two retries at 30 and one at 60 missed a follow. One additional 60 visit was set aside after a GPU reservation interrupted the series. The complete 60 series restarted in a fresh session. The canceled uncapped attempt produced no paired result.

### Earlier paired OBS tables

Cells show off / on. Reproduction of the discontinued path would require the original prototype. Its diff remains locally with the measurements. Do not start another long series.

### 30 fps

| Room and moment | Frames | fps | Median | p95 | Worst | First | Late | Main | GPU proc | OBS ms | Render lag | Output skips |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Lobby settled | 652 / 650 | 30.01 / 29.98 | 33.40 / 33.40 | 38.10 / 37.80 | 66.40 / 45.60 | 22.60 / 27.80 | 1 / 0 | 10.84 / 11.86 | 22.67 / 22.73 | 0.37 / 0.38 | 0 / 0 | 0 / 0 |
| Lobby zoom in | 857 / 845 | 29.65 / 29.25 | 33.40 / 33.50 | 38.20 / 40.40 | 66.80 / 68.90 | 26.20 / 38.90 | 10 / 19 | 12.28 / 13.92 | 23.75 / 24.84 | 0.37 / 0.38 | 0 / 0 | 0 / 0 |
| Lobby zoom out | 860 / 834 | 29.70 / 28.77 | 33.50 / 33.50 | 38.10 / 42.30 | 69.20 / 83.40 | 29.80 / 24.60 | 6 / 30 | 12.11 / 14.16 | 23.53 / 25.46 | 0.37 / 0.41 | 0 / 0 | 0 / 0 |
| Lobby poll ×8 | 1169 / 1170 | 29.89 / 29.96 | 33.40 / 33.40 | 37.50 / 38.10 | 74.10 / 60.00 | 17.20 / 22.10 | 5 / 2 | 12.25 / 12.07 | 29.84 / 27.46 | 0.39 / 0.38 | 0 / 0 | 0 / 0 |
| Aud. warm-up | 872 / 921 | 28.44 / 30.05 | 33.30 / 33.30 | 36.30 / 35.70 | 291.80 / 59.30 | 102.70 / 34.60 | 18 / 4 | 8.36 / 6.75 | 39.97 / 33.20 | 0.45 / 0.42 | 8 / 0 | 8 / 0 |
| Aud. panel cut | 432 / 434 | 29.91 / 30.05 | 33.40 / 33.40 | 35.70 / 35.70 | 46.40 / 37.30 | 29.20 / 30.20 | 0 / 0 | 6.39 / 6.03 | 8.58 / 7.57 | 0.58 / 0.57 | 0 / 0 | 0 / 0 |
| Lobby warm-up | 827 / 859 | 26.94 / 27.99 | 33.30 / 33.40 | 39.80 / 39.20 | 385.90 / 355.10 | 31.30 / 43.40 | 17 / 18 | 12.67 / 12.71 | 40.44 / 35.66 | 0.63 / 0.60 | 0 / 0 | 0 / 0 |
| Lobby panel cut | 436 / 434 | 30.10 / 29.94 | 33.20 / 33.40 | 38.20 / 37.10 | 45.80 / 45.90 | 21.30 / 25.40 | 0 / 0 | 11.07 / 11.50 | 24.38 / 24.70 | 0.38 / 0.39 | 0 / 0 | 0 / 0 |
| Aud. raw cut | 472 / 470 | 30.11 / 30.04 | 33.30 / 33.30 | 36.20 / 35.40 | 44.30 / 49.50 | 27.30 / 37.30 | 0 / 0 | 6.93 / 6.19 | 34.79 / 32.25 | 0.70 / 0.62 | 0 / 0 | 0 / 0 |
| Aud. settled | 649 / 649 | 29.98 / 29.97 | 33.30 / 33.30 | 35.90 / 35.50 | 38.30 / 38.60 | 33.50 / 31.60 | 0 / 0 | 5.60 / 5.79 | 4.88 / 4.99 | 0.71 / 0.57 | 0 / 0 | 0 / 0 |
| Aud. zoom in | 872 / 867 | 30.14 / 29.99 | 33.40 / 33.30 | 35.60 / 35.70 | 39.10 / 38.50 | 21.20 / 31.50 | 0 / 0 | 6.01 / 6.24 | 5.22 / 5.34 | 0.59 / 0.56 | 0 / 0 | 0 / 0 |
| Aud. zoom out | 869 / 869 | 30.06 / 30.05 | 33.40 / 33.30 | 35.40 / 35.70 | 38.90 / 38.90 | 32.60 / 36.10 | 0 / 0 | 5.96 / 5.85 | 5.08 / 5.14 | 0.58 / 0.56 | 0 / 0 | 0 / 0 |
| Aud. down + in | 1137 / 1135 | 30.03 / 29.98 | 33.10 / 33.40 | 41.80 / 40.30 | 53.10 / 51.60 | 32.30 / 43.50 | 2 / 1 | 13.87 / 14.03 | 7.54 / 7.39 | 0.57 / 0.57 | 0 / 0 | 0 / 0 |
| Aud. up + out | 1134 / 1136 | 29.95 / 30.00 | 33.10 / 33.10 | 43.30 / 43.30 | 51.80 / 49.00 | 44.90 / 45.20 | 1 / 0 | 13.09 / 13.17 | 6.15 / 5.83 | 0.60 / 0.57 | 0 / 0 | 0 / 0 |
| Lobby raw cut | 376 / 397 | 24.00 / 25.29 | 33.60 / 33.30 | 61.20 / 49.10 | 430.80 / 364.80 | 45.70 / 35.40 | 25 / 18 | 14.32 / 14.50 | 49.68 / 47.19 | 0.65 / 0.66 | 0 / 0 | 0 / 0 |
| Lobby fly-through | 9891 / 9930 | 29.89 / 29.89 | 33.30 / 33.40 | 37.00 / 37.50 | 164.70 / 75.20 | 30.10 / 20.60 | 21 / 27 | 12.20 / 13.23 | 17.85 / 18.95 | 0.41 / 0.42 | 1 / 5 | 1 / 5 |
| Aud. t1 | 1991 / 1989 | 29.75 / 29.75 | 33.30 / 33.30 | 36.90 / 37.10 | 51.80 / 50.50 | 39.00 / 33.80 | 4 / 1 | 9.30 / 9.05 | 5.91 / 5.86 | 0.57 / 0.59 | 0 / 0 | 0 / 0 |
| Aud. t2 | 2309 / 2305 | 29.95 / 29.91 | 33.30 / 33.30 | 36.40 / 36.60 | 80.60 / 65.70 | 60.40 / 88.50 | 2 / 1 | 8.12 / 8.42 | 4.64 / 4.60 | 0.59 / 0.59 | 0 / 0 | 0 / 0 |
| Aud. t3 | 1998 / 1996 | 30.02 / 30.01 | 33.30 / 33.30 | 37.30 / 37.50 | 48.90 / 43.50 | 26.00 / 33.70 | 0 / 0 | 10.82 / 11.32 | 5.27 / 5.21 | 0.59 / 0.58 | 0 / 0 | 0 / 0 |

A · 6 visit(s), 1729 new messages. Peak sampled working set per process in MiB, largest instance of each type, browser 677, renderer 543, GPU 2539, storage 18, network 34.

B · 6 visit(s), 960 new messages. Peak sampled working set per process in MiB, largest instance of each type, browser 675, renderer 685, GPU 2348, storage 18, network 34.

### 60 fps

| Room and moment | Frames | fps | Median | p95 | Worst | First | Late | Main | GPU proc | OBS ms | Render lag | Output skips |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Lobby settled | 708 / 670 | 32.68 / 30.87 | 31.90 / 32.60 | 42.30 / 48.00 | 55.40 / 74.80 | 22.50 / 35.10 | 539 / 532 | 15.88 / 16.26 | 24.81 / 26.16 | 0.55 / 0.54 | 0 / 0 | 0 / 0 |
| Lobby zoom in | 933 / 829 | 32.09 / 28.55 | 31.90 / 33.50 | 45.00 / 56.40 | 68.00 / 84.50 | 20.40 / 24.80 | 698 / 675 | 17.52 / 21.18 | 25.05 / 28.47 | 0.54 / 0.55 | 0 / 0 | 0 / 0 |
| Lobby zoom out | 939 / 859 | 32.31 / 29.53 | 31.90 / 32.60 | 46.00 / 54.00 | 64.20 / 78.50 | 26.20 / 30.40 | 672 / 658 | 17.47 / 20.91 | 23.83 / 27.43 | 0.53 / 0.54 | 0 / 0 | 0 / 0 |
| Lobby poll ×8 | 1235 / 1206 | 31.52 / 30.82 | 32.40 / 32.60 | 45.20 / 45.70 | 76.70 / 72.30 | 35.40 / 23.00 | 962 / 1001 | 16.06 / 18.33 | 28.74 / 30.00 | 0.54 / 0.53 | 0 / 0 | 0 / 0 |
| Aud. warm-up | 1750 / 1829 | 57.06 / 59.57 | 16.60 / 16.70 | 20.10 / 19.70 | 272.70 / 27.30 | 133.10 / 62.60 | 31 / 1 | 9.01 / 8.33 | 19.68 / 18.65 | 0.56 / 0.58 | 0 / 0 | 0 / 0 |
| Aud. panel cut | 863 / 869 | 59.72 / 60.04 | 16.60 / 16.60 | 19.60 / 19.60 | 42.20 / 24.40 | 16.00 / 14.70 | 5 / 0 | 7.72 / 7.64 | 4.86 / 4.87 | 0.85 / 0.82 | 1 / 0 | 1 / 0 |
| Lobby warm-up | 926 / 922 | 30.14 / 30.03 | 32.00 / 32.40 | 43.40 / 45.40 | 376.40 / 264.00 | 46.90 / 55.60 | 726 / 744 | 15.69 / 17.35 | 37.92 / 36.14 | 0.80 / 0.82 | 0 / 0 | 0 / 0 |
| Lobby panel cut | 474 / 467 | 32.67 / 32.04 | 32.10 / 32.10 | 43.40 / 42.30 | 65.90 / 51.40 | 19.20 / 24.10 | 354 / 364 | 15.28 / 16.53 | 26.05 / 25.85 | 0.54 / 0.53 | 0 / 0 | 0 / 0 |
| Aud. raw cut | 939 / 940 | 59.97 / 59.97 | 16.70 / 16.70 | 19.40 / 19.70 | 32.40 / 24.20 | 24.80 / 30.80 | 2 / 0 | 7.61 / 7.97 | 17.70 / 18.51 | 0.82 / 0.84 | 0 / 0 | 0 / 0 |
| Aud. settled | 1299 / 1300 | 59.99 / 60.00 | 16.70 / 16.60 | 19.20 / 19.20 | 28.20 / 29.00 | 14.10 / 16.20 | 3 / 4 | 7.04 / 6.68 | 3.92 / 3.78 | 0.81 / 0.83 | 0 / 0 | 0 / 0 |
| Aud. zoom in | 1739 / 1735 | 60.09 / 60.03 | 16.70 / 16.70 | 19.30 / 19.40 | 28.50 / 24.30 | 16.60 / 15.80 | 1 / 0 | 7.26 / 7.61 | 3.99 / 4.03 | 0.82 / 0.84 | 0 / 0 | 0 / 0 |
| Aud. zoom out | 1737 / 1735 | 60.06 / 60.02 | 16.60 / 16.70 | 19.30 / 19.30 | 25.40 / 24.60 | 15.80 / 14.00 | 1 / 0 | 6.75 / 6.84 | 3.85 / 3.80 | 0.81 / 0.83 | 0 / 0 | 0 / 0 |
| Aud. down + in | 1697 / 1698 | 44.83 / 44.85 | 21.00 / 20.90 | 35.40 / 35.40 | 62.20 / 58.40 | 24.00 / 27.50 | 502 / 472 | 20.15 / 20.46 | 6.01 / 6.32 | 0.84 / 0.85 | 0 / 0 | 0 / 0 |
| Aud. up + out | 1947 / 1834 | 51.39 / 48.45 | 18.40 / 19.30 | 30.80 / 34.40 | 57.30 / 59.50 | 36.00 / 35.70 | 311 / 386 | 17.67 / 18.47 | 4.81 / 5.25 | 0.82 / 0.83 | 0 / 0 | 0 / 0 |
| Lobby raw cut | 394 / 418 | 25.01 / 26.59 | 33.90 / 33.30 | 64.40 / 54.40 | 514.70 / 260.90 | 38.90 / 42.00 | 322 / 361 | 18.43 / 19.19 | 47.37 / 43.93 | 0.83 / 0.83 | 0 / 0 | 0 / 0 |
| Lobby fly-through | 10292 / 10339 | 30.59 / 30.84 | 32.90 / 32.90 | 41.70 / 42.30 | 177.00 / 142.20 | 43.80 / 22.10 | 9328 / 9077 | 18.31 / 19.15 | 20.23 / 19.27 | 0.60 / 0.60 | 4 / 10 | 4 / 10 |
| Aud. t1 | 3725 / 3753 | 55.38 / 55.97 | 17.10 / 17.10 | 30.00 / 29.40 | 55.10 / 59.00 | 43.60 / 26.20 | 589 / 546 | 13.23 / 13.18 | 4.60 / 4.59 | 0.84 / 0.84 | 0 / 0 | 0 / 0 |
| Aud. t2 | 4627 / 4627 | 59.72 / 59.70 | 16.60 / 16.60 | 22.70 / 22.50 | 31.20 / 28.60 | 117.90 / 159.60 | 33 / 24 | 9.29 / 9.03 | 3.10 / 3.09 | 0.83 / 0.85 | 0 / 0 | 0 / 0 |
| Aud. t3 | 3013 / 3020 | 44.82 / 45.02 | 20.90 / 21.50 | 45.00 / 42.70 | 71.30 / 64.70 | 20.70 / 10.80 | 1080 / 1032 | 19.03 / 18.71 | 5.40 / 5.35 | 0.80 / 0.84 | 0 / 0 | 0 / 0 |

A · 6 visit(s), 3684 new messages. Peak sampled working set per process in MiB, largest instance of each type, browser 737, renderer 539, GPU 1850, storage 18, network 36.

B · 6 visit(s), 1521 new messages. Peak sampled working set per process in MiB, largest instance of each type, browser 679, renderer 654, GPU 1694, storage 18, network 36.

## Poll zoom diagnosis

**The return to wide is the repeatable failure point.** On the RTX 3050 in uncapped headless Edge at 2560×1440, with real chat, the updated poll and a 3.98× close-up, the lobby tile pool reached the measured **512 MiB** hard limit on all three returns. Chromium reported missing content that needed rasterization on every return. At the wide shot with the poll already open, there were no such reports. Looking only at the page animation clock misses this failure. The first return had a worst sampled callback gap of just 16.1 ms, even while the compositor was missing content.

### Diagnostic trace before the short A/B

| Lobby sample | Layers | Tile pool MiB | Image cache MiB | GPU allocator MiB | Policy events | Missing / needs raster | Dropped | Partial |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Wide | 708 | 219.9 | 1303.6 | 3667 | 0 | 0 | 4 | 233 |
| Poll wide | 717 | 250.7 | 1317.7 | 3705 | 0 | 0 | 2 | 252 |
| In 1 | 763 | 352.8 | 287.4 | 4015 | 30 | 4 | 11 | 231 |
| Out 1 | 744 | 512.8 | 326.9 | 4358 | 145 | 18 | 80 | 158 |
| In 2 | 756 | 373.1 | 289.8 | 3979 | 15 | 2 | 2 | 232 |
| Out 2 | 737 | 512.8 | 259.8 | 4382 | 124 | 19 | 11 | 187 |
| In 3 | 730 | 410.7 | 265.5 | 4038 | 10 | 4 | 2 | 275 |
| Out 3 | 716 | 512.9 | 253.8 | 4394 | 169 | 30 | 7 | 241 |

This first diagnostic used 1.2 s trace samples during motion with a detailed memory dump at each endpoint. The original trace transfer left long gaps between movements. The faster repeated tours below are the comparison. Tile pool is the positive-ID page provider in `cc/tile_memory`, excluding browser chrome. Limit is the tile manager's reported hard and soft limit. MiB of allocator totals can slightly exceed that limit. The limit governs scheduling. The table does not imply a GPU out-of-memory error. The GPU allocator, image cache and tile pool overlap and do not measure free or resident VRAM. Policy events count `TileManager::AssignGpuMemory tile violates memory policy` events, which can include deferral of low-priority tiles. Dropped, partial and missing are browser-wide PipelineReporter records. Reports can overlap, include more than one rendering pipeline and extend through the memory dump. They are not counts of distinct frames seen on stream. Missing matched checkerboarded-needs-raster throughout these eight windows. See Chromium's [tile assignment and eviction](https://chromium.googlesource.com/chromium/src/+/refs/heads/main/cc/tiles/tile_manager.cc) and [frame reporting](https://chromium.googlesource.com/chromium/src/+/HEAD/cc/metrics/compositor_frame_reporter.cc).

1. **Scenery tiles dominate the pressure.** On the first return, layers labeled by a plain prop used 277.5 MiB and fading glass and marquee props 61.9 MiB. Together that is about two thirds of the budget. The corresponding plain-prop group used 98.7 MiB wide. A layer label identifies its first item and can include other content.
2. **Moving characters drive recurring raster work.** Layers labeled by a walker shadow took 2,013 of 2,554 raster tasks in the wide diagnostic and occupied 51.8 MiB on the first return. The lobby is mostly still art, but the browser repeatedly paints changing sprites and keeps hundreds of interleaved depth layers ready to draw at different scales. The zoom also changes the glass opacity.
3. **Image residency changes abruptly.** The compositor image cache went from 1,318 MiB at poll wide to 287 MiB on the first approach. This is consistent with pressure or cache turnover. The dump does not identify a discarded emote as the reason for a particular black rectangle. No WebGL or 2D context loss or restoration event fired across the six moves.

**What this explains.** When the view expands, much more scenery needs to be rasterized before it can fill the screen. Missing content and fallback to already available tiles are plausible causes of transient soft or missing areas. I have not established the cause of permanently black emotes or a scene that never recovers. No frame is labeled as reproducing those symptoms without seeing them. The earlier portable OBS return-cut decode stall is a separate measurement.

## Renderer choices

The sizing below is a relative engineering estimate. No external project's FPS is treated as a result for this cinema. I checked the earlier research in `roxy3d/RESEARCH-perf-14dec.md` on main (`e215976c`) against this branch and the sources below.

| Option | Potential gain and CEF risk | Art, walkers and controls | Size |
|---|---|---|---|
| Keep DOM and limit out-of-view work | First test. Can reduce unnecessary tile demand. Reappearing content can cost extra raster or pop in, so check the return separately. | Reuse the depth slices, effects, chat, built-in animated images and panel. Keep full pixels. | Small |
| Single WebGL canvas using the auditorium approach | Highest direct leverage on the hundreds of compositor layers. Requires an explicit texture budget and recovery after context loss. Alpha blending, uploads and intermediate surfaces can consume the saving. | Reuse native packs, pack sprites, preserve depth and masks, port animated emotes and keep the panel command interface. Test the poll's sharp text separately. | Large |
| PixiJS WebGL | Batches compatible sprites. Interleaved blend modes and masks split batches. Test CEF limits on the atlas and render targets. | Reuse art, add an atlas manifest and map each walker to a container. Keep panel logic. A rectangular tilemap alone cannot represent these irregular depth cuts. | Large |
| Three.js orthographic planes | Instancing can reduce draw calls for repeated compatible quads. Distinct translucent surfaces still need ordered drawing and texture management. | Convert depth slices to quads with atlas UVs, preserve alpha and emote timing, adapt camera and panel. Little 3D geometry to exploit. | Large |
| Godot web export | Could consolidate the scene, but keeps a browser graphics context and adds WebAssembly startup and a new memory model. Verify compatibility in the actual OBS CEF. | Import art and sprite animations, rebuild effects and bridge room state, live emotes and panel commands through JavaScript. | Very large |
| Hybrid canvas / worker | Offload animation decode or batch neighboring walkers only where depth permits. Fewer main-thread updates could help, but this leaves the largest prop tile pool. | Keep poll and controls in DOM. One transparent walker sheet would incorrectly put everyone on the same side of each wall. | Medium to large |

[OBS browser-source code](https://github.com/obsproject/obs-browser/blob/master/obs-browser-source.cpp) shows the separate browser and OBS frame paths. [RealityRipple's EmoteWall](https://github.com/RealityRipple/EmoteWall) explains the animated-format advantage of image elements. [A batched WebGL2 sprite example](https://github.com/m2-md/webgl2-sprite-batching-atlas) demonstrates packing compatible quads into one buffer. Our depth, transparency and many source textures limit that technique. See also [MDN's WebGL memory and batching advice](https://developer.mozilla.org/en-US/docs/Web/API/WebGL_API/WebGL_best_practices), [PixiJS performance guidance](https://pixijs.com/8.x/guides/concepts/performance-tips), [Pixi tilemap](https://github.com/pixijs-userland/tilemap), [Three.js instancing](https://threejs.org/docs/pages/InstancedMesh.html) and [Godot web export](https://docs.godotengine.org/en/4.3/tutorials/export/exporting_for_web.html).

## Short feature tours

Each room ran alone in GPU-rasterized, uncapped headless Edge at 2560×1440 with real chat and `everyone=1&ctl=0`. CDP delivered camera and lighting commands to the existing control function without opening the real panel. Times refer to sampled windows, typically 0.8 seconds beginning about 0.55 seconds into an action. This separates action from lengthy trace export and memory enumeration. Memory is the detailed dump requested immediately after the sample. The initial diagnostics took longer than the scripted action because of trace export. No changes were made to renderer resolution or FPS.

The columns after FPS give milliseconds for callback gaps (p95 and worst), main CPU (ThreadTime), script, style plus layout, paint, layerization, raster tasks, compositor thread and GPU process CPU per callback. The scopes overlap. Layers counts reported composited layers. Pool is page tile memory, images is the compositor image cache, alloc is GPU allocator size in MiB. A dash means not retained. The remaining columns count dropped, partial, missing-content and raster checkerboarding reports, tile policy events and explicit reports of insufficient memory for immediately needed tiles where available. Uncapped Edge can submit hundreds of frames per second, so many compositor drops are normal. These are unrelated to the OBS output counters. The initial auditorium diagnostic did not collect the final scarce indicator.

### Auditorium

1. **Lights down with zoom** cost 3.60 ms main and 4.29 ms GPU process, against 1.31 and 2.06 wide. The names layer accounted for 279 of 351 raster tasks and about 89 MiB. Going up also cost 3.11 ms main and 4.28 ms GPU process. `glBuildFast`, walker stepping and `setHouse` were prominent samples.
2. **Screen shots.** T2 had the highest GPU process CPU per callback at 4.42 ms. The page reached film, hold and idle in order. Only page work is included here.
3. **Settled full house.** All 135 seats were occupied with 95 waiting when the tour started. In this sample `glBuildFast` led at 0.048 ms self per callback. The earlier more expensive `spawn` sample motivates the queue test. The cost depends on whether the house is completely full or the front row has unfillable openings. No missing-content reports or context-loss events were seen.

| Feature | fps | p95 | worst | main | script | style | paint | layer | raster | comp | gpu | layers | pool | images | alloc | drop | part | miss | rasterMiss | policy | scarce |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| wide | 720.87 | 1.8 | 3.2 | 1.31 | 0.47 | 0.06 | 0.35 | 0.03 | 0 | 0.22 | 2.06 | 63 | — | 134.67 | 1294.38 | 761 | 208 | 0 | 0 | 0 | 0 |
| close | 512.12 | 2.4 | 6.2 | 1.87 | 0.62 | 0.12 | 0.37 | 0.17 | 0.05 | 0.45 | 3.11 | 63 | — | — | 879.32 | 381 | 223 | 0 | 0 | 0 | 0 |
| wide-out | 589.7 | 2.1 | 6.6 | 1.62 | 0.53 | 0.05 | 0.33 | 0.15 | 0 | 0.3 | 2.24 | 63 | — | 13.63 | 842.99 | 513 | 220 | 0 | 0 | 0 | 0 |
| down | 267.46 | 5.2 | 9.6 | 3.6 | 1.11 | 0.63 | 0.57 | 0.21 | 0.19 | 0.88 | 4.29 | 63 | 140.44 | 28.81 | 1486.23 | 46 | 194 | 0 | 0 | 0 | 0 |
| up | 308.04 | 4.5 | 10.1 | 3.11 | 1.04 | 0.44 | 0.47 | 0.27 | 0.1 | 0.76 | 4.28 | 71 | 154.61 | 30.94 | 1516.75 | 110 | 194 | 0 | 0 | 0 | 0 |
| t1 | 324.1 | 4.6 | 9.4 | 2.92 | 0.98 | 0.42 | 0.47 | 0.2 | 0.1 | 0.65 | 3.91 | 84 | 46.88 | 30.94 | 1251.47 | 126 | 199 | 0 | 0 | 0 | 0 |
| t2 | 391.23 | 3.7 | 8.6 | 2.44 | 0.86 | 0.24 | 0.43 | 0.2 | 0.08 | 0.38 | 4.42 | 84 | 17.81 | 30.69 | 1035.4 | 122 | 257 | 0 | 0 | 0 | 0 |
| t3 | 411.55 | 3.6 | 4.4 | 2.32 | 0.72 | 0.19 | 0.44 | 0.25 | 0 | 0.29 | 3.59 | 82 | — | 30.69 | 1007.75 | 181 | 243 | 0 | 0 | 0 | 0 |

### Lobby

1. **Paint and layerization** together took 5.80 ms of the 9.90 ms per wide callback, well ahead of script (0.76 ms). The actual new poll wide sample was similar. A source change that only makes the poll text easier to read does not address zoom-out tile demand.
2. **Zoom and return** brought additional raster work and tile deferral. In this shorter and earlier sample of the movement, the three returns used 484, 445 and 469 MiB, with policy events each time. This does not contradict the later-in-motion samples at the limit. The wide-to-sign peek reached 513 MiB too.
3. **Changing faces and speech** remain visible contributors. In the first on-poll approach, walkers accounted for 580 of 936 raster tasks, speech for 79, and one animated emote layer for 77. Raster task counts indicate work frequency, not per-layer duration.

The initial feature table includes a real marquee-photo event during the off sample. The attempted extra Quickdraw did not get its cast. For the repeats the harness requests Black Hole and verifies an active event. The separate return from hidden is also measured in the repeats. Full portable OBS hidden-source cuts are in the earlier tables.

| Feature | fps | p95 | worst | main | script | style | paint | layer | raster | comp | gpu | layers | pool | images | alloc | drop | part | miss | rasterMiss | policy | scarce |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| wide | 99.41 | 13.1 | 15.9 | 9.9 | 0.76 | 0.73 | 3.44 | 2.36 | 0.61 | 4.58 | 12.87 | 719 | 187.11 | 1297.39 | 3637.42 | 0 | 86 | 0 | 0 | 0 | 0 |
| poll-wide | 100.41 | 11.5 | 14.2 | 9.83 | 0.73 | 0.79 | 3.48 | 2.31 | 0.75 | 4.62 | 13.51 | 721 | 287.56 | 316.07 | 3842.13 | 0 | 87 | 0 | 0 | 0 | 0 |
| poll1 | 91.98 | 12.4 | 14.2 | 10.45 | 0.78 | 0.84 | 4.34 | 2.21 | 1.27 | 4.92 | 12.08 | 719 | 319.27 | 318.53 | 4020.24 | 9 | 76 | 0 | 0 | 0 | 0 |
| out1 | 91.15 | 12.4 | 14.9 | 10.65 | 0.8 | 0.94 | 3.5 | 2.24 | 1.24 | 4.81 | 10.27 | 772 | 484.09 | 328.02 | 4475.65 | 2 | 76 | 0 | 0 | 39 | 0 |
| poll2 | 90.13 | 13.8 | 16 | 11.13 | 0.84 | 0.88 | 3.64 | 2.53 | 1.45 | 4.82 | 11.04 | 755 | 367.94 | 244.17 | 4116.99 | 0 | 81 | 6 | 6 | 0 | 0 |
| out2 | 102.94 | 10.7 | 13.4 | 9.55 | 0.65 | 0.66 | 4.14 | 1.99 | 1.3 | 4.74 | 8.84 | 727 | 445.08 | 254.96 | 4404.73 | 0 | 89 | 2 | 2 | 89 | 0 |
| poll3 | 93.51 | 12.2 | 15.9 | 10.48 | 0.73 | 0.8 | 3.71 | 2.62 | 1.39 | 5.11 | 11.69 | 726 | 353.88 | 281.59 | 4152.73 | 1 | 79 | 2 | 2 | 0 | 0 |
| out3 | 95.29 | 11.7 | 15.5 | 10.2 | 0.71 | 0.86 | 3.37 | 2.06 | 1.58 | 4.72 | 10.01 | 743 | 468.62 | 234.12 | 4382.86 | 0 | 82 | 2 | 2 | 83 | 0 |
| close | 86.84 | 14.8 | 17.3 | 11.09 | 0.85 | 1.23 | 3.44 | 2.05 | 1.6 | 5.64 | 14.51 | 756 | 348.79 | 354.78 | 4179.08 | 0 | 77 | 8 | 8 | 0 | 0 |
| sign | 89.62 | 14.8 | 16.2 | 10.81 | 0.73 | 1.65 | 3.17 | 2.45 | 1.46 | 5.55 | 13.9 | 723 | 512.91 | 340.08 | 4460.84 | 0 | 85 | 6 | 6 | 4 | 0 |
| cashiers | 93.72 | 14.5 | 15.9 | 10.47 | 0.72 | 0.93 | 3.24 | 1.98 | 1.47 | 5.46 | 13.85 | 704 | 323 | 258.81 | 3956.99 | 0 | 83 | 6 | 6 | 0 | 0 |
| poster1 | 37.08 | 31.9 | 33.3 | 25.94 | 2.06 | 2.12 | 7.56 | 5.89 | 1.06 | 15.46 | 40.11 | 713 | 332.49 | 272 | 3986.37 | 0 | 65 | 3 | 3 | 0 | 0 |
| looks | 112.65 | 10.3 | 10.7 | 8.65 | 0.6 | 0.79 | 2.95 | 2.01 | 0.74 | 5.3 | 14.96 | 681 | 314.56 | 242.68 | 3941.34 | 14 | 87 | 0 | 0 | 0 | 0 |
| off | 107.29 | 13.2 | 15.6 | 9.13 | 0.68 | 0.82 | 3 | 2.16 | 0.99 | 4.1 | 12.19 | 718 | 427.37 | 301.33 | 4308.93 | 0 | 91 | 0 | 0 | 0 | 0 |

## Short comparisons

The auditorium completed six independent Edge processes in order A B B A A B. The lobby comparison stopped early, as detailed below. A is the ordinary path and B enables just the candidate. Each table shows the median of three off visits / three on visits. FPS and CPU pool the sampled frames within a visit, worst and memory take its maximum and report counts sum within it. These are small live-chat samples. The same room sequence and windows run on both arms. Targets, emotes, chatter rate and bubble counts vary. The comparison uses the same trace categories with light memory dumps at wide, first poll approach, each return and dimming only. Dashes are unsampled. Timing excludes the dump and trace export. GPU proc here starts immediately before the callback sample rather than before trace startup. Compare within each table. This is diagnostic performance under tracing, not an estimate of OBS FPS.

### Auditorium entry gate

**Hold.** In `auditorium-qa.html?everyone=1&entrygate=1`, test room capacity and the portal once before scanning the queue. A failed seat search cannot change those conditions and a successful one ends the scan. The same first eligible guest enters in the same frame. No persistent image or buffer allocation. An earlier trace showed costly repeated spawn attempts. Seat availability at each attempt was not logged. In these six tours all 48 samples were at 135/135. With 110–189 waiting at the opening sample, the existing early full-capacity return bypassed the expensive portal walk. Median whole-tour main CPU was 2.41 ms on both paths and median callback rate was 396.90 versus 396.54. The isolated faster zoom sample does not establish a general saving. No errors or context loss. All three shots reached their target states each time. The sub-full case remains unverified in a paired tour. No OBS confirmation or promotion on this evidence.

| Feature | fps | main | GPU proc | raster | tiles MiB | image MiB | worst | drops | partial | missing | policy |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| wide | 648.74 / 594.75 | 1.46 / 1.59 | 2.21 / 2.32 | 0 / 0 | 7.69 / 10.86 | 168.69 / 137.09 | 4.3 / 3.4 | 637 / 558 | 205 / 211 | 0 / 0 | 0 / 0 |
| moves | 419.48 / 452.68 | 2.28 / 2.12 | 3.41 / 3.52 | 0.1 / 0.1 | — / — | — / — | 7.4 / 6.7 | 534 / 613 | 443 / 425 | 0 / 0 | 0 / 0 |
| fades | 292.79 / 280.68 | 3.3 / 3.43 | 4.25 / 4.32 | 0.12 / 0.18 | 170.63 / 128.27 | 33.12 / 31.18 | 15.4 / 12 | 246 / 190 | 353 / 346 | 0 / 0 | 19 / 2 |
| shots | 356.95 / 362.89 | 2.68 / 2.66 | 3.74 / 3.76 | 0.02 / 0.01 | — / — | — / — | 13 / 9.5 | 366 / 430 | 688 / 676 | 0 / 0 | 0 / 0 |
| all | 396.9 / 396.54 | 2.41 / 2.41 | 3.4 / 3.39 | 0.05 / 0.06 | 170.63 / 128.27 | 168.69 / 137.09 | 15.7 / 12 | 1730 / 1771 | 1603 / 1681 | 0 / 0 | 19 / 2 |

## Final decisions

The owner ended the pass at about 22:50 on 14 Dec 2026. The earlier portable OBS baseline, 24 completed prop-cache visits, diagnostics and tour data remain available locally under `roxy3d/perf32/`. No live files changed. The experiments default off. The only other lobby QA difference is the poll readability fix already on main in `34480e7d`.

### Lobby raster refresh

**Reject.** One full reference tour (`hla1`) and one refresh tour (`hlb2`) completed. With `tour32=refresh`, the camera briefly releases its compositor hint while descending through 2.45x and 1.24x after a deep zoom. This tests [Chrome's rerasterization guidance](https://developer.chrome.com/blog/re-rastering-composite) at the current camera scale. Both tours included all three returns, the director close-ups, filter changes, real speech, Black Hole and a verified hide and return. Neither recorded a page error or context loss.

| Return from the poll | Missing, off / on | Worst callback gap in ms, off / on |
|---|---:|---:|
| First | 4 / 6 | 18.0 / 37.8 |
| Second | 4 / 2 | 17.0 / 31.0 |
| Third | 4 / 4 | 19.2 / 35.2 |

Missing content persisted on every return. The total stayed at 12 reports and the worst gap grew on all three returns. Peak sampled page tiles stayed around the 512 MiB limit (511.73 / 512.98 MiB). Whole-tour main cost was 11.28 ms per callback on both paths. This single comparison cannot establish a repeatable gain. The later samples did not show an explicit failure to schedule immediately needed tiles. The tile pressure and missing raster content are documented. The exact cause of persistent black blocks remains unconfirmed.

### Other prototypes and handoff

- **Out-of-view culling is partial.** `tour32=cull` hides bounded prop slices beyond a margin and restores them before they re-enter view. Claude stopped `hlc1` after seven saved windows through the third approach. No complete comparison, picture check or recommendation is available.
- **Auditorium entry gate is held.** Median main CPU cost was 2.41 ms per frame in both arms. The six full-house tours showed no reliable gain.
- **Prop cache is rejected.** The faster raw cuts came with slower zooms and about 171 MiB more renderer working set at 60. The code was removed.
- No candidate advanced to the new portable OBS confirmation. The earlier portable OBS and picture results above belong to the initial method. The owner's OBS, VLC and live ports stayed untouched.
- **The owner asked Claude to plan a lobby renderer rewrite next.** Use the three poll returns as the acceptance case. Preserve the native art, depth ordering, animated emotes, readable poll and panel commands. Compare tile pressure and missing content alongside CPU, GPU process time and worst gaps. This pass did not implement or validate a replacement renderer.
