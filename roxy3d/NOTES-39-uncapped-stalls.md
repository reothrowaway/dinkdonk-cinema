# Job 39 • GL lobby stalls under recording load • 15 Dec 2026

**Hold the live trial.** On the final build the recurring wide and recovery collapse disappeared in four fresh uncapped GL visits. The first six ready seconds also cleared the target. Every uncapped window beat HTML on presentation rate. Four worst gaps, a visible director freeze and one flight with 12 render and 12 encoder skips still fail the brief.

| Decision | Installed OBS result |
|---|---|
| Settled and recovery | GL 425.27 and 380.84 complete presentations/s. Worst gaps 23.8 and 28.6 ms. Zero near-static runs for either arm in these windows. |
| Director | GL 349.7 ms worst gap against 56.5 ms HTML. The recording had a 183 ms near-static run, including 83 ms identical at the comparison resolution. |
| Three other gap failures | Zoom in 70.6 ms vs 48.9, close 145.0 vs 40.6, return 178.1 vs 95.9. Each exceeds HTML plus 10 ms. |
| Flight | One of four GL flights accounted for all 12/12 skips. HTML logged 0/0. The GL flight window averaged 54.8 s against 85.7 s for HTML. |
| Startup | Fresh GL ready in 11.36 s vs HTML 7.17 s. First six ready seconds 309.91/s vs 148.45/s, gaps 49.0 vs 45.9 ms. Switching HTML to GL took 8.19 s to ready. |
| 30 fps | GL had 0 missing in 9,881, 0/0 skips, worst gap 41.5 ms and poll-tour renderer CPU 4.43 ms/frame. Recovery alone cost 5.20 ms/frame. |
| 60 fps | GL had 0 missing in 9,310 and 0/0 skips. Poll-tour CPU 4.33 ms/frame. The flight averaged only 49.49/s with a 53.0 ms gap. |

## Cause and fix

An uncapped animation callback could submit the next room long before the browser presented the last one. Every change of scenery sheet ended a draw, even when the next few sprites alternated between the same sheets. Wide framing kept nearly all of them visible. Zoom culling removed most of those runs. With VLC playing, isolated Edge submitted 5,127 wide room draws in 4.5 s but presented only about 12 complete frames/s. The wide and recovery gaps reached 138 and 140 ms. Suppressing only indexed draws in a deliberately blank diagnostic layer raised those rates to 706 and 653/s. This kept the simulation, sorting, buffer setup, video and DOM active.

A separate 1.30 s wide capture used GPU service, cc, viz, timeline and renderer sampling. The second column below used the batching and queue changes before the final mipmap change. Counts of timed slices include trace boundaries and can overlap.

| Edge trace | Original GL | Batched with backpressure |
|---|---:|---:|
| Room draws | 732 | 548 |
| Full / dropped browser reports | 15 / 1,269 | 490 / 334 |
| CommandBufferHelper WaitForAvailableEntries1 | 2,132 calls, 322 ms | 0 |
| CommandBufferProxyImpl WaitForGetOffset | 2,133 calls, 318 ms, up to 37.7 ms | 0 |
| CommandBufferStub OnAsyncFlush | 22,673 calls, 1,024 ms | 2,609 calls, 427 ms |
| Display DrawAndSwap | 24 | 499 |

The old CPU profile had 192 samples in drawElements, 140 in bindTexture and 21 in stepFigure. Minor GC took about 4 ms. In the 4.5 s wide sample the room canvas had 122 small 648×138 LED subuploads, one 244×167 update and one mip rebuild. No repeated staging of the plate, 4K loop or full atlas, viewport resize through the poll move, readback, finish, repeated error/parameter queries or shader rebuild on this path. The initial error check remains. The stall reproduced without navigation, source switching, discardable-memory purge or the bridge. That rules out a required return-cut trigger. It does not explain every individual stall.

[Chromium's frame lifecycle](https://github.com/chromium/chromium/blob/main/docs/life_of_a_frame.md) and [display scheduler](https://github.com/chromium/chromium/blob/main/components/viz/service/display/display_scheduler.cc) informed the distinction between submission and presentation. The trace shows command-buffer pressure. It does not establish a specific swap-throttling branch. [WebGL best practices](https://developer.mozilla.org/en-US/docs/Web/API/WebGL_API/WebGL_best_practices) and [zero-timeout fence checks](https://github.com/mdn/content/blob/main/files/en-us/web/api/webgl2renderingcontext/clientwaitsync/index.md) informed the changes.

- **Group scenery textures.** Preserve painter order and additive light. Index up to eight sheets per draw with constant shader sampler indices. Keep the separate face, depth, foreground, prop and poll textures. In a short portable run this reduced about 317 indexed draws per wide room draw to 32. No changes to resolution, camera, masks, 2× art or the stage scale × DPR canvas.
- **Limit outstanding work.** At five pending room fences, poll the oldest with timeout zero. If still pending, yield a task before requesting another frame. Defer the camera, simulation and GL together and integrate elapsed time on the next step. No frame-rate cap. Keep the existing background fallback and immediate flight return repaint. Flight playback has its own video callback.
- **Build mipmaps when a sheet becomes usable.** The 4096² atlas rebuilt its mip chain during partial animated uploads even though the sprite could only use the completed entry. Mark it dirty at publication. In two-source portable ABBA startup diagnostics, first-second rebuilds fell from 36 and 48 to 13 and 16 with 46–47 walkers.

| Portable uncapped diagnostic | Wide/s | Wide gap ms | Recovery/s | Recovery gap ms |
|---|---:|---:|---:|---:|
| Original | 8 | 147.8 | 10 | 150.8 |
| Batch only | 216 | 261.3 | 387 | 273.0 |
| Two fences only | 580 | 35.7 | 175 | 39.3 |
| Grouping, five fences and yield | 636 | 23.2 | 462 | 22.4 |

One short single-source cycle each with varying real crowds. Complete presentations can include compositor-only updates. The last row made 1,439 actual room draws in 4.5 s wide. Smaller queues and foreground caching left long gaps. A detailed first zoom trace showed a 48 ms gap at +556 ms with a burst of raster and image-decode work. Later scheduling variants were scratch only. The checked-in loop yields only under pressure.

## Remaining failures

- In final uncapped visit 6, about 35 s into director, successive gaps grew from 48 to over 300 ms with hundreds of dropped reports per gap. The large throughput gain doesn't prevent this intermittent backlog. The close and return traces have a different signature. Visit 2's return repeatedly reported no update desired during its first 1.6 s. The five-second rate alone hides that problem. The bridge had already warmed the lobby for five seconds.
- Decoded GL exceeded HTML's maximum near-static run during close and out by one recorded frame each, and during director by 183 ms. Return improved to 67 ms vs 100 ms despite the trace outlier. The film sample also had 750 ms vs 450 ms of little change on different VLC frames. A quiet film or held transition image can qualify. Visit 7's flight accounted for the GL skips. No attribution to a specific transition function from these traces.
- The first installed iteration, before the mipmap change, also completed eight uncapped visits. It had 386.04/s over the poll tour, 1/1 whole-recording skips against 13/13 HTML and no near-static GL director run. Fresh GL varied from 56.64/s with a 226.9 ms gap to 381.87/s with a 46.7 ms gap on repeat. These are separate trials. The final single startup pass cannot establish repeatability or isolate the effect of the mipmap change on later flights.

## Installed comparison

A is unchanged `lobby.html`. B is the measured `lobby-gl-candidate.html`. The [job 38 setup](NOTES-38-real-obs.md) ran again with A39 copies, both 2560×1440 sources, real DGG chat in everyone mode, a separate headless Edge chat tab and the owner's installed OBS recording only. NVENC H.264, CBR 8,000 kbps, P5, 1920×1080 at 60 fps. Game Capture kept VLC hooked offscreen in the lobby. Same muted Z: 2160p HEVC Main 10 **TV episode** as job 38. VLC logged D3D11VA on the RTX 3050. No desktop or mic inputs or owner watcher script in the copies. All recording logs verified game hook, NVENC and no stream. Checked GPU availability and watched C: free space.

Each visit covered six seconds wide, three poll in/close/out/recovery cycles (2.5/3/2.5/3 seconds), a director minute, flight through cut, 6.2 seconds of film, five seconds warming the lobby and five seconds back from the cut request. Film uses the auditorium renderer. All scored visits reached keyed film with 135 seated, the film source enabled and zero recorded JS exceptions.

Uncapped used fresh launches in ABBA ABBA order with the job 38 high source ceiling and browser limiter and GPU vsync disabled. No visits selected out. Time-weighted window-end walker counts differed by 5.0% over the poll tour and 2.5% over lobby windows relative to the smaller mean. The 30 fps ABBA sanity run differed by 14.5% and 15.2%, just outside 15% for the latter. The additional 60 fps AB pair had a heavier GL crowd. Treat it as a sanity check.

## Change from job 38

Each pair is **job 38 GL → job 39 GL**, using the previous matched tours. Different crowds and separate sessions make this a historical comparison. The concurrent HTML measurements below determine the gates.

| Window | Uncapped/s | Uncapped gap ms | 30 gap ms | 60 gap ms |
|---|---:|---:|---:|---:|
| Settled | 6.46 → 425.27 | 214.9 → 23.8 | 35.8 → 35.5 | 18.9 → 19.3 |
| In | 333.54 → 374.90 | 262.5 → 70.6 | 42.2 → 36.9 | 21.4 → 20.0 |
| Close | 587.21 → 577.57 | 171.0 → 145.0 | 36.0 → 36.0 | 18.6 → 19.4 |
| Out | 348.52 → 450.21 | 158.3 → 73.2 | 36.1 → 37.1 | 18.6 → 18.8 |
| Recovery | 27.17 → 380.84 | 211.6 → 28.6 | 35.7 → 36.1 | 19.3 → 19.6 |
| Director | 60.47 → 433.84 | 444.3 → 349.7 | 41.7 → 35.9 | 19.6 → 20.0 |
| Fly-through | 107.52 → 180.48 | 1179.9 → 212.9 | 36.4 → 39.5 | 52.3 → 53.0 |
| Auditorium | 376.16 → 468.46 | 302.4 → 30.6 | 36.7 → 41.5 | 25.7 → 20.7 |
| Return | 4.35 → 272.64 | 527.5 → 178.1 | 36.3 → 35.9 | 19.0 → 18.9 |

First six ready seconds on fresh GL went from 15.16 to 309.91/s, worst gap 214.7 to 49.0 ms. After the URL switch GL went from 15.83 to 310.09/s, gap 149.3 to 43.0 ms. Fresh GL ready time rose from 9.55 to 11.36 s with a larger crowd.

## Final results by window

**HTML → fixed GL** in each paired cell. Count complete PipelineReporter presentations by marked renderer and frame identity. Rates use total frames divided by time. Gaps are maxima between presentation endpoints within each window. Missing counts use the missing-content flag. Renderer and GPU process are CPU ms per full presentation from process deltas. The GPU process includes other sources. Board memory samples every 500 ms include VLC and OBS and can miss shorter peaks. R/E means render/encoder skips. Timed counts use OBS status deltas. Log counts cover whole recordings.

Decoded every final recording to 320×180 gray using area filtering in FFmpeg. Counted consecutive differences within each window at mean absolute luma change ≤0.025 on the 0–255 scale and at exactly zero. Tables show longest runs in milliseconds at the recorded 60 fps. A trace gap need not be a visible freeze.

Startup covers browser attachment through second 60 after launch or switch. Readiness requires the active room, people, playing 4K loop and, for GL, ready actors. The scored six seconds start then. The unobserved launch interval is excluded. The startup luma table compares fresh sources. The switch had 50 ms across startup and 17 ms after readiness.

### Uncapped

| Arm | Poll crowd | Lobby crowd | Peak MiB | Log R/E | Timed R/E | Missing / shown | Worst ms | Flight s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 38.03 | 29.28 | 5452 | 0/0 | 0/0 | 197/72201 | 568.0 | 85.7 |
| B | 36.21 | 30.00 | 5475 | 12/12 | 12/12 | 24/230311 | 349.7 | 54.8 |

| Poll tour | Presented/s | Max gap ms | Renderer | GPU process | Peak MiB | Skips R/E | Missing / shown |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 104.27 | 193.9 | 18.45 | 18.10 | 5139 | 0/0 | 107/16302 |
| B | 445.27 | 145.0 | 3.56 | 3.95 | 4780 | 0/0 | 6/69511 |

| Window | Presented/s | Max gap ms | Renderer | GPU process | Peak MiB | Skips R/E | Missing / shown |
|---|---:|---:|---:|---:|---:|---:|---:|
| Settled | 91.88 → 425.27 | 45.4 → 23.8 | 19.98 → 3.57 | 24.75 → 4.36 | 4811 → 4670 | 0/0 → 0/0 | 0/2207 → 1/10213 |
| In | 104.56 → 374.90 | 48.9 → 70.6 | 18.42 → 4.26 | 17.81 → 4.57 | 5128 → 4743 | 0/0 → 0/0 | 33/3142 → 1/11255 |
| Close | 132.46 → 577.57 | 40.6 → 145.0 | 15.68 → 2.60 | 9.96 → 2.90 | 5128 → 4764 | 0/0 → 0/0 | 4/4778 → 3/20805 |
| Out | 112.19 → 450.21 | 95.4 → 73.2 | 17.70 → 3.59 | 16.31 → 3.94 | 5138 → 4780 | 0/0 → 0/0 | 19/3379 → 1/13516 |
| Recovery | 77.49 → 380.84 | 193.9 → 28.6 | 22.92 → 4.38 | 29.24 → 4.71 | 5139 → 4743 | 0/0 → 0/0 | 51/2796 → 0/13722 |
| Director | 107.24 → 433.84 | 56.5 → 349.7 | 17.14 → 3.27 | 20.61 → 3.80 | 5045 → 4631 | 0/0 → 0/0 | 86/25740 → 18/104127 |
| Fly-through | 65.99 → 180.48 | 568.0 → 212.9 | 27.77 → 5.18 | 32.76 → 9.84 | 5452 → 5475 | 0/0 → 12/12 | 4/22627 → 0/39595 |
| Auditorium | 259.07 → 468.46 | 132.0 → 30.6 | 5.11 → 2.88 | 7.52 → 3.82 | 5378 → 5442 | 0/0 → 0/0 | 0/6429 → 0/11624 |
| Return | 55.10 → 272.64 | 95.9 → 178.1 | 32.26 → 3.64 | 40.32 → 7.94 | 5438 → 5466 | 0/0 → 0/0 | 0/1103 → 0/5454 |

| Window | Near-static ms | Identical ms |
|---|---:|---:|
| wide | 0 → 0 | 0 → 0 |
| in | 0 → 0 | 0 → 0 |
| hold | 0 → 17 | 0 → 0 |
| out | 0 → 17 | 0 → 0 |
| recovery | 0 → 0 | 0 → 0 |
| director | 0 → 183 | 0 → 83 |
| flight | 1167 → 583 | 533 → 50 |
| film | 450 → 750 | 0 → 17 |
| return | 100 → 67 | 0 → 0 |

### 30 fps

| Arm | Poll crowd | Lobby crowd | Peak MiB | Log R/E | Timed R/E | Missing / shown | Worst ms | Flight s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 36.56 | 30.02 | 5616 | 0/0 | 0/0 | 130/9896 | 124.8 | 54.9 |
| B | 31.92 | 34.59 | 5447 | 0/0 | 0/0 | 0/9881 | 41.5 | 54.7 |

| Poll tour | Presented/s | Max gap ms | Renderer | GPU process | Peak MiB | Skips R/E | Missing / shown |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 29.93 | 40.6 | 15.91 | 13.65 | 5616 | 0/0 | 90/2336 |
| B | 29.93 | 37.1 | 4.43 | 7.08 | 5447 | 0/0 | 0/2335 |

| Window | Presented/s | Max gap ms | Renderer | GPU process | Peak MiB | Skips R/E | Missing / shown |
|---|---:|---:|---:|---:|---:|---:|---:|
| Settled | 29.99 → 30.00 | 35.3 → 35.5 | 14.35 → 4.07 | 16.73 → 6.77 | 5475 → 5176 | 0/0 → 0/0 | 0/360 → 0/360 |
| In | 30.06 → 29.99 | 37.0 → 36.9 | 16.32 → 4.20 | 13.29 → 6.93 | 5616 → 5382 | 0/0 → 0/0 | 14/451 → 0/450 |
| Close | 29.98 → 29.99 | 36.3 → 36.0 | 13.54 → 3.98 | 7.94 → 6.46 | 5615 → 5430 | 0/0 → 0/0 | 6/540 → 0/540 |
| Out | 29.99 → 29.99 | 38.8 → 37.1 | 16.14 → 4.58 | 12.91 → 7.19 | 5529 → 5430 | 0/0 → 0/0 | 15/450 → 0/450 |
| Recovery | 29.70 → 29.71 | 40.6 → 36.1 | 18.81 → 5.20 | 18.27 → 7.96 | 5607 → 5447 | 0/0 → 0/0 | 55/535 → 0/535 |
| Director | 29.96 → 29.95 | 70.1 → 35.9 | 14.21 → 4.39 | 13.56 → 7.12 | 5422 → 5291 | 0/0 → 0/0 | 26/3595 → 0/3594 |
| Fly-through | 29.98 → 30.00 | 124.8 → 39.5 | 14.14 → 3.71 | 10.08 → 6.24 | 5496 → 5348 | 0/0 → 0/0 | 14/3293 → 0/3280 |
| Auditorium | 29.99 → 29.99 | 35.4 → 41.5 | 4.58 → 4.79 | 10.51 → 5.65 | 5239 → 5126 | 0/0 → 0/0 | 0/372 → 0/372 |
| Return | 30.00 → 29.99 | 39.4 → 35.9 | 13.92 → 3.93 | 16.09 → 7.48 | 5270 → 5106 | 0/0 → 0/0 | 0/300 → 0/300 |

| Window | Near-static ms | Identical ms |
|---|---:|---:|
| wide | 0 → 17 | 0 → 0 |
| in | 0 → 0 | 0 → 0 |
| hold | 0 → 0 | 0 → 0 |
| out | 0 → 0 | 0 → 0 |
| recovery | 0 → 0 | 0 → 0 |
| director | 17 → 17 | 0 → 0 |
| flight | 583 → 583 | 33 → 33 |
| film | 200 → 183 | 0 → 0 |
| return | 17 → 100 | 0 → 0 |

### 60 fps

| Arm | Poll crowd | Lobby crowd | Peak MiB | Log R/E | Timed R/E | Missing / shown | Worst ms | Flight s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 26.91 | 24.77 | 5475 | 0/0 | 0/0 | 34/9876 | 111.3 | 54.7 |
| B | 41.54 | 30.98 | 5474 | 0/0 | 0/0 | 0/9310 | 53.0 | 54.7 |

| Poll tour | Presented/s | Max gap ms | Renderer | GPU process | Peak MiB | Skips R/E | Missing / shown |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 59.91 | 21.7 | 12.62 | 9.63 | 5088 | 0/0 | 25/2338 |
| B | 59.89 | 20.0 | 4.33 | 5.70 | 5474 | 0/0 | 0/2337 |

| Window | Presented/s | Max gap ms | Renderer | GPU process | Peak MiB | Skips R/E | Missing / shown |
|---|---:|---:|---:|---:|---:|---:|---:|
| Settled | 59.95 → 59.98 | 19.6 → 19.3 | 12.55 → 4.10 | 12.96 → 6.64 | 4805 → 5200 | 0/0 → 0/0 | 0/360 → 0/360 |
| In | 59.97 → 59.96 | 21.7 → 20.0 | 12.83 → 3.97 | 9.10 → 5.81 | 5078 → 5376 | 0/0 → 0/0 | 6/450 → 0/450 |
| Close | 59.98 → 60.06 | 20.3 → 19.4 | 11.04 → 4.19 | 4.79 → 4.85 | 5075 → 5474 | 0/0 → 0/0 | 0/540 → 0/541 |
| Out | 59.91 → 59.96 | 19.3 → 18.8 | 12.50 → 4.58 | 8.69 → 5.60 | 5038 → 5474 | 0/0 → 0/0 | 4/450 → 0/450 |
| Recovery | 59.75 → 59.53 | 19.8 → 19.6 | 14.19 → 4.71 | 13.50 → 5.90 | 5088 → 5415 | 0/0 → 0/0 | 15/538 → 0/536 |
| Director | 59.91 → 59.93 | 35.1 → 20.0 | 12.85 → 3.86 | 10.50 → 5.50 | 4812 → 5224 | 0/0 → 0/0 | 6/3595 → 0/3596 |
| Fly-through | 59.82 → 49.49 | 111.3 → 53.0 | 12.06 → 3.32 | 7.65 → 4.85 | 5475 → 5066 | 0/0 → 0/0 | 3/3271 → 0/2705 |
| Auditorium | 59.98 → 59.98 | 19.5 → 20.7 | 3.35 → 4.26 | 9.50 → 4.16 | 4893 → 5055 | 0/0 → 0/0 | 0/372 → 0/372 |
| Return | 59.99 → 59.99 | 21.7 → 18.9 | 14.13 → 4.42 | 15.18 → 5.33 | 4995 → 5049 | 0/0 → 0/0 | 0/300 → 0/300 |

| Window | Near-static ms | Identical ms |
|---|---:|---:|
| wide | 0 → 0 | 0 → 0 |
| in | 0 → 0 | 0 → 0 |
| hold | 0 → 0 | 0 → 0 |
| out | 0 → 0 | 0 → 0 |
| recovery | 0 → 0 | 0 → 0 |
| director | 0 → 0 | 0 → 0 |
| flight | 583 → 567 | 33 → 33 |
| film | 267 → 33 | 0 → 0 |
| return | 33 → 33 | 0 → 0 |

### Startup and live URL change, uncapped

| Source | Attach s | Ready s | Covered s | Presented/s | Max gap ms | Renderer | GPU process | Peak MiB | Skips R/E | Missing / shown |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| HTML | 3.42 | 7.17 | 56.55 | 136.60 | 299.8 | 13.24 | 16.41 | 4706 | 0/0 | 0/7725 |
| GL | 3.53 | 11.36 | 56.30 | 394.32 | 584.0 | 3.64 | 4.21 | 4620 | 0/0 | 3/22202 |
| HTML to GL | 0.66 | 8.19 | 59.32 | 327.46 | 311.6 | 3.85 | 4.51 | 4648 | 0/0 | 0/19425 |

| First six ready seconds | Crowd | Presented/s | Max gap ms | Renderer | GPU process | Peak MiB | Skips R/E | Missing / shown |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| HTML | 43 | 148.45 | 45.9 | 12.38 | 15.53 | 4690 | 0/0 | 0/892 |
| GL | 40 | 309.91 | 49.0 | 4.35 | 4.69 | 4588 | 0/0 | 0/1860 |
| HTML to GL | 40 | 310.09 | 43.0 | 4.00 | 4.49 | 4648 | 0/0 | 0/1861 |

| Window | Near-static ms | Identical ms |
|---|---:|---:|
| startup | 150 → 150 | 133 → 50 |
| first | 50 → 0 | 33 → 0 |

## Appearance

| Job 38 GL | Job 39 GL |
|---|---|
| ![Previous wide](NOTES-38-evidence/gl-wide.jpg) | ![Fixed wide](NOTES-39-evidence/wide.jpg) |
| ![Previous close](NOTES-38-evidence/gl-close.jpg) | ![Fixed close](NOTES-39-evidence/close.jpg) |

The new frames are from final uncapped visit 2. Marquee, foreground, counter, screen edges and poster detail line up. Cast, speech, passing traffic, snow phase and card scroll differ on separate real visits. No black blocks or missing layers seen in the stills.

Checked [look 5](NOTES-39-evidence/look.jpg), [Black Hole](NOTES-39-evidence/snow.jpg) and the [rainy fight](NOTES-39-evidence/rain.jpg) in isolated Edge. Verified the stage filter was active and returned it to off. Black Hole had 34 participants and a visible portal at the counter. The fight had two performers and all eight GL puffs. The foreground crowd partly obscures the cloud in this sample. Both events reached finished without exceptions or a full atlas.

## Cleanup and handoff

- No OBS or browser helpers remained at wrap-up. Closed job Edge 6120 and VLC 44996. Stopped the isolated bridge 17520, server 44212 and relay 22684 by exact PID. Checked that ports 18780–18789 had no listeners. Released the two worktree claims.
- Restored user.ini. VLC's original vlcrc was already intact. Twice verified SHA-256 equality to the pre-test backups for both, the owner's collection and the profile's basic.ini and streamEncoder.json. Removed only the A39 collection, its backup and the A39 profile including its generated multi-output files.
- Matched all 27 recordings to the job journal before deleting them and the empty Z:/dd-a39-rec directory. Removed the private scratch backups, separate VLC preferences, temporary profiles, trial variants, previews, process markers and logs. Detached the two portable QA junctions without touching their targets. Local harness, traces and reduced results stay ignored under cache/a39.
- Both changed JS modules passed `node --check`. Parsed five inline scripts in each changed HTML file. No edits to live pages, transitions, shared core, production bridge or server. Experimental branch only, no merge, hosted deployment or package. Weekly usage 49% at wrap-up. Owner stopped further experiments.
