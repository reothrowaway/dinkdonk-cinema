# Returning to the lobby after a film

3 Dec 2026 · `experimental/lobby-return` · room source from `32c8c676`

**Use the existing control panel’s Cut to lobby for planned returns.** Start it during a quiet moment in the auditorium. Warming the lobby five seconds early moves most of the image reconstruction ahead of the cut, and can briefly slow the outgoing auditorium. Keep retained slices as an opt-in QA experiment. They shorten direct scene switches, but cost settled frames under load.

## What the two controls do

A direct OBS scene switch activates the lobby as it cuts to program. The control panel's **Cut to lobby** first asks the bridge to add the same browser source to the current program scene. The bridge creates it disabled, moves it 400 pixels beyond the right edge of the base canvas, then enables it. The panel waits five seconds after the bridge acknowledges the request, makes the cut, and the bridge removes its extra reference. An OBS hotkey or direct scene click bypasses this sequence. The bridge also accepts a direct cut without a warm-up. See `control.html` (`cutlobby`) and `obs-bridge.js` (`warmRoom`, `cutRoom`).

The lobby clamps each simulation step to 100 ms. Its fallback timer can run one step when animation callbacks stall. The walker loop does not replay a 20-second absence.

## Measurement

The A17 portable collection uses the established portable OBS binary and a separate A17 profile. Both browser sources are 2560×1440. The output is 1920×1080 at 60 Hz. The lobby uses the stream's cover framing and both rooms use `everyone=1`. The QA server on 18780 loaded the 18773 room seed. An isolated relay on 18781 received live DGG frames. At setup there were 53 lobby walkers and 135 seated in the WebGL auditorium. The bridge on 18782 found the keyed auditorium and the lobby nested inside its scene. The owner's three service ports were reserved throughout.

Each return starts after at least 20 seconds off program. Arm A waits another five seconds and makes a raw OBS cut. Arm B executes the panel's two bridge requests and five-second wait. The cut metric includes time to the first animation callback and the gaps between subsequent callbacks over the next two seconds. The warm-up has its own measurement window. A page callback, the program switch and a changing encoded pixel are three different observations.

## What occupies the gap

The raw return's first callbacks started; the long gap began 52–55 ms after the request. In each case the lobby's frame callback waited inside Chromium's `LayerTreeHost::WaitForCommitCompletion`. Chromium scheduled hundreds of image decode, upload and raster tasks. The GPU process's main thread consumed about a core while the lobby's main thread spent most of the interval waiting. With the panel, the same burst occurred on **warm-lobby**, while the auditorium was still on program. By the actual cut only two image decode tasks fell inside each longest gap.

| Return | Longest callback gap, ms | Commit wait, ms | Image decode tasks | Image upload tasks | Raster tasks |
|---|---:|---:|---:|---:|---:|
| Raw 1 | 237 | 216 | 244 | 241 | 344 |
| Panel 1, warm-up | 247 | 232 | 249 | 248 | 317 |
| Panel 1, cut | 37 | <1 | 2 | 2 | 34 |
| Panel 2, warm-up | 303 | 288 | 249 | 246 | 311 |
| Panel 2, cut | 35 | <1 | 2 | 2 | 23 |
| Raw 2 | 336 | 320 | 254 | 259 | 346 |

| Same gap | Lobby main CPU, ms | Lobby compositor CPU, ms | Raster task CPU, ms | GPU process CPU, ms | Of which GPU main, ms | OBS graphics CPU, ms |
|---|---:|---:|---:|---:|---:|---:|
| Raw 1 | 16 | 47 | 30 | 297 | 234 | 31 |
| Panel 1, warm-up | 16 | 31 | 28 | 297 | 250 | 31 |
| Panel 1, cut | 16 | 16 | 1 | 16 | 16 | 0 |
| Panel 2, warm-up | 16 | 16 | 20 | 359 | 266 | 31 |
| Panel 2, cut | 0 | 0 | <1 | 0 | 0 | 0 |
| Raw 2 | 31 | 63 | 20 | 375 | 297 | 31 |

These are four portable returns at 30 fps in ABBA order. Trace timestamps from the lobby bracket each gap. Windows thread and process clocks were sampled about every 15 ms and are quantized on this machine. A zero in a short warm-cut window is below that instrument's resolution. Raster CPU uses the workers' thread-clock slices, clipped proportionally at the boundaries. The GPU process includes other threads, so its CPU can exceed elapsed time. The trace establishes that Chrome rebuilt image and tile resources during activation. It does not identify which hidden-cache eviction policy discarded them or assign all of the work to 2× scenery rather than sprites and other page images.

## Retaining static lobby art

`lobby-qa.html?a17=slices` draws each eligible static occluder once onto a canvas at the loaded image's intrinsic dimensions. The canvas takes the same position in the depth stack, with the original element's geometry, classes, opacity behavior and clip path. The source image still handles resolution changes and is reinstated on canvas loss. Animated lights, additive layers, the entrance neon and the bridge board keep their regular presenters. The experiment is off by default.

The QA page retained **146 slices, 41.5 MiB** of RGBA backing pixels, before driver overhead and any extra copies. A separate traced ABBA, with the QA page reloaded for every raw return, produced the following results.

| Arm in order | Longest gap, ms | Commit wait, ms | Decode tasks | Upload tasks |
|---|---:|---:|---:|---:|
| Original | 296 | 262 | 271 | 267 |
| Retained | 159 | 124 | 100 | 106 |
| Retained | 167 | 138 | 108 | 107 |
| Original | 179 | 134 | 242 | 239 |

For the picture check, the camera, room step, videos and running document animations were held while the original images and their canvases were swapped in place. At wide framing, 1.23% of pixels differed by more than 8/255 in any RGB channel between presenters; the canvas repeat differed by 1.22%. At the same close camera, these figures were both 0.009%. Some live content continued between captures. The sign lettering, wall edges, occlusion and framing matched on inspection. Raw PNGs and a side-by-side are in the ignored QA evidence folder.

## Portable OBS, raw versus panel

The columns give the median / nearest-rank p95 / worst longest lobby gap per return. At 12 or fewer observations, the nearest-rank p95 equals the worst. The settled columns give mean lobby fps and browser-helper CPU milliseconds per delivered frame outside the cut. Uncapped used the GPU-accelerated, frame-unlimited Edge companion with portable OBS still running at 60. Its tab was brought forward at the raw switch or at the start of the panel lead. That leg measures browser headroom under contention and has no independent OBS program output at the Edge frame rate.

| Load | Returns per path | Raw gap, ms | Panel gap, ms | Raw settled fps / CPU | Panel settled fps / CPU |
|---|---:|---:|---:|---:|---:|
| 30 | 12 | 278 / 389 / 389 | 36 / 40 / 40 | 30.0 / 35.66 | 30.0 / 32.77 |
| 30, CPU stress | 12 | 495 / 626 / 626 | 49 / 81 / 81 | 29.2 / 74.79 | 29.8 / 59.56 |
| 60 | 2 | 285 / 304 / 304 | 22 / 22 / 22 | 59.9 / 27.79 | 60.0 / 24.71 |
| 60, CPU stress | 2 | 376 / 399 / 399 | 47 / 61 / 61 | 41.9 / 66.06 | 56.5 / 40.45 |
| Uncapped | 2 | 768 / 1098 / 1098 | 18 / 19 / 19 | 145.3 / 28.59 | 114.2 / 35.62 |
| Uncapped, CPU stress | 2 | 926 / 1321 / 1321 | 31 / 32 / 32 | 66.9 / 57.95 | 72.1 / 54.20 |

Warming the lobby is visible in the outgoing room. At 30 fps the auditorium's longest callback gap during the five-second lead was **37 / 40 / 40 ms** without warming and **90 / 134 / 134 ms** with warming. Under stress that was **37 / 40 / 40 ms** and **262 / 387 / 387 ms**. Its average rate over the lead fell from 30.0 to 29.7 fps normally and from 30.0 to 26.2 under stress. Both browser sources are active during the panel lead. The same lobby is shown after either cut, but short uncapped settled windows varied substantially with real chat, the filter director and the companion OBS workload.

A separate picture pass locked the same cinema look for both routes. The two 2560×1440 captures matched in static artwork, depth, framing and close-up lettering while the live walkers and speech changed naturally. The measured close-camera scales were 4.7233 and 4.7232. The QA filter settings were restored after capture.

## Portable OBS, retained slices on a direct cut

Both arms used the QA lobby. Every return began with a fresh page, its current real crowd and the same off-program dwell. The candidate kept its canvases throughout steady playback. Each 30 fps load used six ABBA blocks. The shorter 60 and uncapped legs used one block each.

| Load | Returns per arm | Original gap, ms | Retained gap, ms | Original settled fps / CPU | Retained settled fps / CPU |
|---|---:|---:|---:|---:|---:|
| 30 | 12 | 257 / 349 / 349 | 145 / 168 / 168 | 30.0 / 30.73 | 30.0 / 31.58 |
| 30, CPU stress | 12 | 521 / 760 / 760 | 265 / 308 / 308 | 30.0 / 62.69 | 28.4 / 77.35 |
| 60 | 2 | 221 / 221 / 221 | 130 / 130 / 130 | 60.1 / 27.05 | 60.0 / 29.41 |
| 60, CPU stress | 2 | 326 / 329 / 329 | 231 / 238 / 238 | 33.1 / 85.56 | 32.9 / 85.40 |
| Uncapped | 2 | 373 / 375 / 375 | 226 / 228 / 228 | 120.2 / 32.12 | 138.8 / 27.43 |
| Uncapped, CPU stress | 2 | 855 / 1019 / 1019 | 405 / 505 / 505 | 48.8 / 76.36 | 40.9 / 94.36 |

During each visit the same camera commands moved into and out of the auditorium fades and into and out of a fixed lobby close-up. Entries give average fps during the 2.5-second movement window / worst callback interval in ms. The auditorium used the release WebGL page in both arms.

| Load | Lobby presenter | Lobby zoom in | Lobby zoom out | Auditorium dim + zoom in | Auditorium lights up + zoom out |
|---|---|---:|---:|---:|---:|
| 30 | Original | 30.0 / 39 | 30.0 / 38 | 30.1 / 40 | 30.0 / 39 |
| 30 | Retained | 30.0 / 42 | 30.0 / 39 | 30.0 / 46 | 30.0 / 44 |
| 30, CPU stress | Original | 29.7 / 77 | 30.0 / 43 | 29.9 / 59 | 30.0 / 58 |
| 30, CPU stress | Retained | 28.7 / 91 | 29.8 / 77 | 30.0 / 51 | 30.0 / 47 |
| 60 | Original | 59.9 / 27 | 60.0 / 19 | 59.9 / 27 | 60.1 / 20 |
| 60 | Retained | 59.9 / 21 | 60.0 / 23 | 59.9 / 22 | 60.1 / 20 |
| 60, CPU stress | Original | 46.7 / 81 | 53.6 / 46 | 59.2 / 31 | 59.1 / 30 |
| 60, CPU stress | Retained | 48.3 / 64 | 53.0 / 44 | 56.5 / 35 | 59.2 / 33 |
| Uncapped | Original | 146.6 / 43 | 160.7 / 39 | 168.7 / 22 | 156.2 / 15 |
| Uncapped | Retained | 159.3 / 24 | 159.8 / 17 | 177.4 / 19 | 205.3 / 13 |
| Uncapped, CPU stress | Original | 72.0 / 115 | 79.2 / 29 | 79.2 / 57 | 89.0 / 23 |
| Uncapped, CPU stress | Retained | 67.9 / 51 | 73.3 / 35 | 81.6 / 47 | 77.8 / 28 |

## Installed OBS recording with 4K playback

The installed OBS used a copy of the owner's scene collection, the owner's recording profile and NVENC. VLC played a muted 4K HEVC title from the mapped movie drive with D3D11 hardware decoding. OBS Game Capture placed it inside the auditorium's keyed screen. Both rooms and a separate real DGG chat browser stayed loaded. An independent recording watchdog ran throughout. Source resolution was 2560×1440, with 1920×1080 program output at 60 fps. The 30 fps setting applies to the two browser sources.

Each recording alternated six auditorium visits with six lobby returns, including three direct cuts and three panel cuts. Both routes gave the outgoing auditorium the same five seconds after the initial hidden dwell. The normal 30 fps comparison ran two four-recording ABBA blocks, alternating which route went first. The stressed 30 fps comparison ran one accepted ABBA block. Synced 60 and uncapped each had one recording per presenter, so their three returns per route are a headroom check. In the uncapped leg, the foreground callback and CPU measurements come from a separate uncapped Edge instance while OBS records the synced sources. The outgoing measurements always come from OBS.

The cut metric includes the initial callback wait and any subsequent interval starting in the first two seconds. Outside-cut fps and CPU cover 2.2–21.4 seconds after each cut, including camera movement. CPU sums scheduled time across browser helpers and divides by foreground callbacks. The outgoing page metric is the longest auditorium callback interval in the five seconds before each return. All gap distributions below use median / nearest-rank p95 / maximum in milliseconds.

The first stressed recording lost its Game Capture hook in three auditorium visits. Each corresponding pair of decoded film samples had zero luma change, including where part of the movie screen remained in shot. The other three recordings in that block were also excluded from the comparisons. The full four-recording block was repeated after restarting the same movie in QA's VLC.

### Real-load page delivery

| Source / load | Art | Route | Returns | Lobby gap, ms | Outside-cut fps / CPU ms | Outgoing gap, ms |
|---|---|---|---:|---|---:|---|
| 30 normal | original | raw | 12 | 304 / 380 / 380 | 30.0 / 36.50 | 36 / 38 / 38 |
| 30 normal | original | panel | 12 | 36 / 40 / 40 | 30.0 / 35.93 | 102 / 206 / 206 |
| 30 normal | retained | raw | 12 | 186 / 268 / 268 | 30.0 / 37.81 | 36 / 38 / 38 |
| 30 normal | retained | panel | 12 | 36 / 52 / 52 | 30.0 / 37.69 | 121 / 185 / 185 |
| 30 stress | original | raw | 6 | 504 / 758 / 758 | 26.9 / 87.35 | 38 / 41 / 41 |
| 30 stress | original | panel | 6 | 70 / 107 / 107 | 28.4 / 80.80 | 332 / 486 / 486 |
| 30 stress | retained | raw | 6 | 299 / 314 / 314 | 25.6 / 93.49 | 38 / 39 / 39 |
| 30 stress | retained | panel | 6 | 67 / 92 / 92 | 27.8 / 82.78 | 241 / 309 / 309 |
| 60 normal | original | raw | 3 | 268 / 370 / 370 | 59.1 / 34.49 | 20 / 21 / 21 |
| 60 normal | original | panel | 3 | 34 / 73 / 73 | 57.8 / 34.71 | 176 / 179 / 179 |
| 60 normal | retained | raw | 3 | 193 / 196 / 196 | 59.2 / 32.90 | 20 / 22 / 22 |
| 60 normal | retained | panel | 3 | 31 / 46 / 46 | 58.2 / 34.12 | 120 / 199 / 199 |
| uncapped normal | original | raw | 3 | 434 / 675 / 675 | 112.3 / 33.13 | 20 / 25 / 25 |
| uncapped normal | original | panel | 3 | 39 / 96 / 96 | 100.4 / 37.44 | 402 / 594 / 594 |
| uncapped normal | retained | raw | 3 | 189 / 261 / 261 | 111.8 / 31.33 | 21 / 22 / 22 |
| uncapped normal | retained | panel | 3 | 22 / 24 / 24 | 104.7 / 36.07 | 278 / 357 / 357 |

### What appeared in the recording

Each 30 fps visit was decoded at the 60 Hz recording cadence. The first large scene change locates the actual program cut. Each entry gives the longest hold per visit, summarized as median / p95 / maximum in milliseconds. “Exact” means identical decoded 240×135 luma samples. “Near-static” allows less than 0.20 luma units of average change, so small movement and codec noise can register differently. The auditorium lead includes the movie. The lobby window starts at the detected picture change and lasts two seconds.

| 30 fps load | Art | Route | Outgoing exact hold | Lobby exact hold | Lobby near-static hold |
|---|---|---|---|---|---|
| normal | original | raw | 33 / 33 / 33 | 17 / 167 / 167 | 358 / 467 / 467 |
| normal | original | panel | 33 / 50 / 50 | 17 / 17 / 17 | 50 / 100 / 100 |
| normal | retained | raw | 33 / 33 / 33 | 17 / 17 / 17 | 208 / 300 / 300 |
| normal | retained | panel | 33 / 33 / 33 | 17 / 17 / 17 | 50 / 50 / 50 |
| stress | original | raw | 33 / 50 / 50 | 258 / 267 / 267 | 683 / 733 / 733 |
| stress | original | panel | 17 / 33 / 33 | 17 / 17 / 17 | 50 / 67 / 67 |
| stress | retained | raw | 33 / 33 / 33 | 66 / 83 / 83 | 400 / 450 / 450 |
| stress | retained | panel | 33 / 33 / 33 | 17 / 17 / 17 | 67 / 67 / 67 |

### Recording and graphics load

| Source / load | Art | Files | OBS render / encode skips | Missing 60 Hz file slots | Peak board MiB | Real chat messages |
|---|---|---:|---:|---:|---:|---:|
| 30 normal | original | 4 | 0 / 0 | 0 | 5360 | 3205 |
| 30 normal | retained | 4 | 0 / 0 | 0 | 5272 | 3646 |
| 30 stress | original | 2 | 2 / 2 | 0 | 5371 | 1955 |
| 30 stress | retained | 2 | 0 / 0 | 0 | 5323 | 2227 |
| 60 normal | original | 1 | 0 / 0 | 0 | 5283 | 1143 |
| 60 normal | retained | 1 | 0 / 0 | 0 | 5061 | 781 |
| uncapped normal | original | 1 | 102 / 128 | 0 | 5803 | 824 |
| uncapped normal | retained | 1 | 131 / 170 | 0 | 5754 | 528 |

In the stock lobby, the panel cut the median near-static interval in the recorded picture from 358 to 50 ms normally and from 683 to 50 ms under stress. Under stress, the longest observed exact lobby hold fell from 267 to 17 ms. The outgoing auditorium page did stall while warming, reaching 486 ms on the stressed stock panel path. The independently captured movie kept the outgoing program changing. Its longest exact hold on that path was 33 ms. A quiet cue is still preferable if the audience should see a particular auditorium movement.

The retained slices shortened real direct cuts from 304 to 186 ms normally and from 504 to 299 ms under stress. On stressed direct cuts, outside-cut lobby delivery fell from 26.9 to 25.6 fps and CPU per frame rose from 87.35 to 93.49 ms. They also added little to the existing panel route. The cost in the real recording and the portable stressed results rules out enabling this prototype by default.

Under the real 30 fps stress condition, the lobby zoom-follow window averaged 24.7 fps with either presenter. Worst intervals were 121 ms original and 109 ms retained. Auditorium dim-plus-zoom averaged 29.3 / 29.0 fps (worst 81 / 69 ms), and lights-up-plus-zoom averaged 29.7 / 29.8 fps (worst 65 / 69 ms), original / retained. The auditorium page was identical in both recordings.

The Windows dedicated GPU memory samples for OBS browser helpers, expressed as the median of recording medians, were 1,693 MiB original and 1,713 MiB retained at normal 30, and 1,717 and 1,713 MiB under stress. The 41.5 MiB of canvas pixels did not translate into a consistent increase in sampled GPU residency. GPU caches, real crowds and driver allocation varied across the recordings. Across all accepted recordings, VLC's mean video decode engine utilization ranged from 6.7% to 7.9%.

All 96 accepted auditorium visits had the game hook, enabled keyed film layer and 134 to 135 seated viewers. The lobby had 43 to 60 walkers. There were zero reported page exceptions. The paired film samples changed on 66 visits. In 29 close views the screen interior lay outside the sampled frame. The remaining pair, on a wide uncapped visit, was black at both timestamps. Later samples from that same visit showed visible film changing at 10, 14 and 18.5 seconds. The encoded files contained no missing 60 Hz presentation slots or repeated timestamps. OBS render/encode skips can still leave repeated program images inside a continuous file.

## Reproducing the measurements

The portable controller reads the active QA OBS PID from `roxy3d/qa-night/a17/portable.pid`. For a trace, save the UTF-8 output of Job 16's `cpu-thread-names.ps1 <pid>` alongside it as `thread-names.json` while that instance and both browser sources are running.

- For portable OBS, use the isolated Job 17 collection with the Job 16 Windows CPU helpers available in the sibling `standby-cpu` checkout. Run `node roxy3d/tools/lobby-return.mjs trace-return 30 ABBA` for raw versus panel traces. Use `trace-slices` for the direct-cut prototype trace. Pass its resulting JSON to `lobby-return-trace.py`. For timing, the controller accepts the source rate (`30`, `60` or `edge`) and a sequence of A/B visits. Bench labels containing `slices` select the presenter comparison and `stress` adds the eight-worker CPU load. Reserve the GPU and use fresh output labels for each run.
- For installed OBS, follow the Job 15 Safety procedure and Job 16b real-load setup. `lobby-return-record.mjs <capture-folder> <leg-label> <abba|baab> <30|60|edge>` records one six-return leg with the watchdog active. `lobby-return-frames.py <capture-folder> <ffmpeg>` decodes the program holds. `lobby-return-summary.py <capture-folder> <accepted-labels...>` generates the comparison. The raw traces, exact recording paths and per-visit data stay in the local QA folder.
- The local comparison sheet at `roxy3d/qa-night/a17/trace-slices-pictures.jpg` compares the original and retained presenters. `return-pictures.jpg` compares the two cut routes. Both sheets include wide and close views.

## Restoration

The owner applications were closed at preflight. After recording, QA's OBS closed gracefully and its VLC was closed by exact PID. Both owner OBS INIs matched the original bytes, and the original scene collection, profile and VLC preferences matched their preflight SHA-256 values. The portable OBS configuration was also restored. All 20 journaled recordings (5,763,135,734 bytes), the temporary collection and the private configuration backups were removed. The isolated processes exited and all QA and reserved service ports were clear.
