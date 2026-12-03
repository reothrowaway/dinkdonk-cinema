# CPU cost of the cinema rooms

2 Dec 2026 · `experimental/cpu-research` · baseline `c32b6ce6`

**Advance only the auditorium prop cache to a paired recording test before promotion.** In uncapped Edge, the settled full house rose from **249 to 359 fps** normally and **105 to 163 fps** under eight-worker stress. Dimming while zooming rose from **195 to 286 fps** normally and **92 to 120 fps** under stress. The matched draw saved about 1 ms and preserved every pixel in all three views.

At the owner's 30 fps, the auditorium spent **13.78 to 12.00 browser-helper CPU ms per delivered frame** normally and **17.00 to 15.29** under stress. All variants held 30 through the settled, zoom and fade windows. Cuts into the lobby still stalled. At stressed 30 the worst lobby cut gap went from **290 to 421 ms** in the cache run. A single cut per configuration with changing chat does not establish a regression, but it does leave a release question. Keep the hidden-draw prototype off and retain the current OBS scheduling. The lobby's larger CPU opportunity is in native compositing.

The two opt-in prototypes are in `auditorium-qa.html`. Use `a16=matrix` for cached prop image keys and deferred matrices, or `a16=hidden` for suppressed off-program drawing. They were tested independently. The release page and the lobby source used in every A/B were the current branch baseline.

## Test conditions

Portable QA OBS used its own A16 collection and profile, a 2560×1440 source for each room, and a raw scene cut. The lobby used `fit=cover`. Both rooms used `everyone=1`, the current art and their stream renderer. The server on 18780 loaded the 18773 room seed. A separate relay on 18781 supplied live DGG traffic. The auditorium reached 135 seated guests. The automatic camera was switched off for the scripted follow and wide commands. Chat, animation, timed events and the cinema look continued. Windows reported 16 logical processors. The added load used eight workers at a 95% busy duty cycle, as in Job 15.

The OBS output clock stayed at 60. The 30 fps leg used the browser source’s custom rate. Each unprofiled leg started with the auditorium off program for at least 30 seconds. Each room had a two-second cut window, a six-second settled window and two close/wide cycles. The auditorium also had a seven-second fade in each direction while the camera moved. Camera commands follow real guests, so the exact close-ups and lobby populations vary. The settled window measures the period after the cut and can include a director or event move.

The on-program and off-program pages ran in separate renderers. The sampled CPU columns use Windows scheduled process and thread time. **1,000 ms/s equals one fully occupied logical processor.** GPU-process CPU measures host work in the Chromium GPU process. The raster column measures CPU spent in Chrome raster task slices on the shown renderer’s worker pool. A thread or task column is a subset of its process. The browser-helper total includes the GPU process, both room renderers and other services. OBS has its own graphics thread and also hosts the CEF browser process.

For the script breakdown, each V8 sample is assigned to the nearest matching frame in its call stack. GL list includes construction of the sprites and their transforms. GL submit covers the WebGL renderer’s vertex packing, texture selection and draw calls. Style/layout and paint/prepaint use Chrome thread-clock events, subtracting nested events from the same table. The two instruments have different sampling boundaries. Adding their columns would overstate precision. Small or zero sampled values can mean that an infrequent event missed the profiler.

## CPU attribution

The settled auditorium spent 347 ms/s on the renderer main thread at synced 60. V8 attributed 152 ms/s to constructing the WebGL sprite list and 6 ms/s to packing and submitting the draw. With eight busy workers, the same measurements rose to 619, 304 and 14 ms/s. The lights-up zoom raised main-thread CPU to 450 ms/s normally and 835 ms/s under stress.

The settled lobby spent 297 ms/s on its compositor thread and 824 ms/s across the GPU process, alongside 344 ms/s on renderer main. Under stress these rose to 742, 1,632 and 449 ms/s. This is the room where CPU contention most affected the visible frame rate. A slow frame with spare encoder capacity is consistent with the earlier real-load runs. The scheduled times identify which threads got CPU. They cannot separate ready-queue delay from GPU waits, thermal clock changes or changes in the room workload.

All values below are ms/s. Zoom cycles combine moves inward and outward. The final column of each script table is sampled GL work in the *other*, hidden room.
### Normal load, synced 60

| Shown | Window | OBS | OBS graphics | All helpers | GPU process | GPU main | Viz compositor | Shown renderer | Hidden renderer | Shown main | Shown compositor | Raster tasks |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| auditorium | cut | 221.1 | 83.9 | 1166.6 | 213.5 | 114.4 | 53.4 | 861.6 | 53.4 | 587.1 | 68.6 | 0.4 |
| auditorium | settled | 77.9 | 54.6 | 678.0 | 148.1 | 85.7 | 35.1 | 463.7 | 54.6 | 346.8 | 19.5 | 0.5 |
| auditorium | zoom cycles | 117.0 | 64.4 | 745.2 | 177.5 | 87.8 | 48.8 | 509.2 | 48.8 | 378.5 | 48.8 | 3.0 |
| auditorium | fade down + zoom | 162.7 | 73.5 | 1022.9 | 234.0 | 133.7 | 46.8 | 717.6 | 57.9 | 510.3 | 53.5 | 6.6 |
| auditorium | fade up + wide | 135.9 | 57.9 | 857.6 | 189.3 | 89.1 | 49.0 | 588.1 | 55.7 | 450.0 | 60.1 | 4.1 |
| lobby | cut | 132.8 | 46.9 | 2023.0 | 859.2 | 546.8 | 140.6 | 1054.5 | 93.7 | 312.4 | 265.6 | 27.8 |
| lobby | settled | 156.2 | 66.4 | 1776.5 | 823.8 | 515.4 | 175.7 | 816.0 | 109.3 | 343.6 | 296.7 | 23.7 |
| lobby | zoom cycles | 116.9 | 64.3 | 1549.1 | 701.4 | 411.1 | 144.2 | 748.3 | 81.8 | 344.9 | 257.2 | 23.8 |

| Shown | Window | GL list | GL submit | Walkers | Bubbles/names | Camera/director | Look | Events | Chat/emotes | GC | Style/layout | Paint/prepaint | Hidden GL |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| auditorium | cut | 175.9 | 6.5 | 25.3 | 0.0 | 0.4 | 0.0 | 0.0 | 13.1 | 20.2 | 54.9 | 60.0 | 0.0 |
| auditorium | settled | 152.2 | 6.2 | 27.0 | 1.6 | 1.2 | 0.0 | 0.2 | 0.5 | 8.4 | 27.8 | 56.6 | 0.0 |
| auditorium | zoom cycles | 152.0 | 8.2 | 29.5 | 1.7 | 2.5 | 0.0 | 0.2 | 0.1 | 9.3 | 29.5 | 57.2 | 0.0 |
| auditorium | fade down + zoom | 160.4 | 9.8 | 37.6 | 1.8 | 0.9 | 0.1 | 0.1 | 0.5 | 8.3 | 86.8 | 71.5 | 0.0 |
| auditorium | fade up + wide | 164.0 | 9.2 | 47.6 | 0.3 | 1.1 | 0.0 | 0.3 | 0.3 | 10.0 | 94.1 | 74.3 | 0.0 |
| lobby | cut | 0.0 | 0.0 | 24.2 | 2.8 | 0.2 | 1.0 | 0.2 | 0.0 | 6.0 | 66.1 | 104.3 | 11.4 |
| lobby | settled | 0.0 | 0.0 | 25.0 | 1.9 | 0.9 | 0.0 | 0.4 | 0.7 | 4.7 | 76.4 | 124.1 | 11.1 |
| lobby | zoom cycles | 0.0 | 0.0 | 24.1 | 2.3 | 0.8 | 0.0 | 0.5 | 1.1 | 5.2 | 94.0 | 108.4 | 8.7 |


### Added CPU load, synced 60

| Shown | Window | OBS | OBS graphics | All helpers | GPU process | GPU main | Viz compositor | Shown renderer | Hidden renderer | Shown main | Shown compositor | Raster tasks |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| auditorium | cut | 147.1 | 92.9 | 1479.0 | 503.3 | 294.3 | 100.7 | 882.8 | 92.9 | 611.7 | 77.4 | 13.2 |
| auditorium | settled | 214.0 | 93.4 | 1194.7 | 272.4 | 159.5 | 54.5 | 848.3 | 54.5 | 618.7 | 89.5 | 6.8 |
| auditorium | zoom cycles | 169.4 | 83.7 | 1256.0 | 253.1 | 112.9 | 79.8 | 948.3 | 44.8 | 654.3 | 87.6 | 3.3 |
| auditorium | fade down + zoom | 193.8 | 89.1 | 1497.1 | 365.4 | 211.6 | 89.1 | 1051.6 | 62.4 | 748.6 | 122.5 | 8.7 |
| auditorium | fade up + wide | 178.0 | 93.5 | 1453.3 | 280.4 | 144.7 | 93.5 | 1061.6 | 86.8 | 834.6 | 55.6 | 11.8 |
| lobby | cut | 171.4 | 85.7 | 2891.1 | 1239.1 | 904.0 | 171.4 | 1543.0 | 70.1 | 358.5 | 374.1 | 44.0 |
| lobby | settled | 195.2 | 89.8 | 3142.9 | 1632.0 | 831.6 | 499.7 | 1432.9 | 54.7 | 449.0 | 741.8 | 28.4 |
| lobby | zoom cycles | 211.9 | 93.3 | 2624.8 | 1287.1 | 762.2 | 350.0 | 1277.4 | 42.8 | 495.8 | 558.0 | 43.7 |

| Shown | Window | GL list | GL submit | Walkers | Bubbles/names | Camera/director | Look | Events | Chat/emotes | GC | Style/layout | Paint/prepaint | Hidden GL |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| auditorium | cut | 310.6 | 17.6 | 66.2 | 1.7 | 1.0 | 0.0 | 0.2 | 0.2 | 16.7 | 64.8 | 92.3 | 0.0 |
| auditorium | settled | 304.2 | 13.9 | 68.1 | 2.2 | 1.4 | 0.1 | 0.8 | 0.3 | 14.6 | 66.1 | 90.7 | 0.0 |
| auditorium | zoom cycles | 329.4 | 15.8 | 67.6 | 0.5 | 1.1 | 0.0 | 0.1 | 0.4 | 16.2 | 53.6 | 87.4 | 0.0 |
| auditorium | fade down + zoom | 299.3 | 12.8 | 60.5 | 2.4 | 0.8 | 0.1 | 0.1 | 0.6 | 17.5 | 138.8 | 95.0 | 0.0 |
| auditorium | fade up + wide | 345.0 | 16.0 | 77.7 | 0.6 | 1.2 | 0.0 | 0.0 | 0.5 | 18.7 | 144.7 | 105.7 | 0.0 |
| lobby | cut | 0.0 | 0.0 | 31.0 | 3.3 | 0.0 | 0.2 | 0.2 | 0.3 | 7.4 | 63.4 | 91.9 | 16.9 |
| lobby | settled | 0.0 | 0.0 | 26.8 | 3.2 | 1.0 | 0.2 | 0.6 | 2.6 | 7.2 | 92.3 | 163.7 | 10.9 |
| lobby | zoom cycles | 0.0 | 0.0 | 25.0 | 2.4 | 2.2 | 0.1 | 0.3 | 0.6 | 6.2 | 133.6 | 169.2 | 12.3 |



## Real chat and off-program work

The isolated WebSocket received a DGG roster and eight live messages in the initial nine-second check. The collector then counted actual MSG frames during visible windows and timed the synchronous handlers in both pages across the full profiling pass, including their time off program. The shared-room event channel carries arrivals, updates and other room events. Its counts can differ from raw chat. Each callback entry gives **count / mean / p95 / maximum** in milliseconds. Handler times exclude later animation, image decode and network waits.

| Load | Room | Live MSG/min on program | Raw MSG callback | Room event callback |
|---|---|---|---|---|
| normal | auditorium | 32.0 | 47 / 0.13 / 0.3 / 0.5 | 50 / 0.41 / 1.5 / 7.1 |
| normal | lobby | 38.5 | 47 / 0.12 / 0.4 / 0.6 | 54 / 1.94 / 6.5 / 9.2 |
| stress | auditorium | 34.2 | 51 / 0.36 / 1.1 / 3.2 | 56 / 0.41 / 2.5 / 3.2 |
| stress | lobby | 42.7 | 51 / 0.16 / 0.6 / 1.3 | 77 / 1.64 / 7.7 / 16.2 |

When OBS hid a source, its visibility flag changed and ordinary animation callbacks stalled. The 40 ms fallback timers could still simulate a room after a 150 ms frame gap. In a separate off-program check, both rooms delivered zero animation callbacks. The unmodified auditorium submitted seven plate draws in 6.49 seconds. The hidden-draw prototype submitted zero in 6.50 seconds. The hidden lobby still produced 700 inline style mutations in 6.16 seconds in the reference run. With the lobby settled, the hidden auditorium consumed 109 ms/s of renderer CPU in the normal profile, including about 11 ms/s of sampled GL work. Source visibility, chat handling and the admission of real guests continued through the cut. In the hidden-draw prototype only the redundant picture submission is skipped. Its first ready hidden draw warms the renderer and the visibility handler redraws before the next animation callback.

## Ranked candidates

| Rank | Candidate and measured opportunity | Expected saving and risk |
|---:|---|---|
| 1 | Cache auditorium prop image keys and defer building a guest's DOM matrices until a prop needs them. In the settled reference, URL construction sampled at 20.4 ms/s and the DOMMatrix constructor at 9.1 ms/s, before counting derived transforms. | The same-pose A/B saved 1.0–1.1 ms per draw. At 30 draws/s this suggests 30–33 ms/s in this code path alone. The key must follow a changed `litSrc`, atlas entries must still be checked while pending, and rare hand-held props require the original transform order. |
| 2 | Skip redundant WebGL draws while the auditorium is hidden. Hidden GL work sampled at roughly 9–11 ms/s with the normal lobby shown. | A saving of that order is plausible on renderer main. It can defer texture preparation or move work into the first visible frame. The off-program simulation and chat still need to run. |
| 3 | Reduce lobby compositor work. With a normal settled lobby the compositor thread used 297 ms/s and the GPU process used 824 ms/s across the two sources. | Potentially the largest lobby saving. This profile does not identify a visually redundant layer or give a defensible savings estimate. Glass, street lights, moving guests and the marquee share depth ordering. Previous full-room WebGL and worker-rain experiments already covered broader replacements. |
| 4 | Reduce per-frame lobby walker style writes. A dedicated five-second observer saw 2,445 walker style mutations/s settled and 2,924/s during a follow, across 19 and 22 changed walkers. Under stress it saw 1,740/s and 1,432/s with a smaller crowd. | `drawFigure` and its callees sampled at 11.7 ms/s normally and 15.6 under stress when settled. That bounds the direct script opportunity in that function. The indirect compositor cost is unisolated. The existing code already compares transform, shadow and z-order values before writing. Rounding or delaying updates changes close-up motion. |
| 5 | Move auditorium drawing into an OffscreenCanvas worker. Main-thread GL submission sampled at 6.2 ms/s normally and 13.9 ms/s under stress in the settled room. The preceding list build cost 152 and 304 ms/s. | Moving submission alone could release at most its measured main-thread share, before transfer overhead. Moving list construction would require publishing DOM-derived prop, atlas, camera and fade state to the worker in order. A stale snapshot can misplace a guest, screen aperture or prop. |
| 6 | Reduce short-lived allocations in sprite construction. Settled GC sampled at 8.4 ms/s normally and 14.6 under stress in the auditorium, and 4.7 / 7.2 in the lobby. | A broad object pool could recover only part of those totals. Stale UVs, alpha and clip fields can show the previous sprite's appearance. The prop cache already removes a measured allocation source. |
| 7 | Change chat, bubbles, labels, camera, filter control or timed-event dispatch. Normal mean callback times were 0.12 ms in the lobby and 0.13 ms in the auditorium. A lobby shared-room callback could exceed 9 ms. | The usual chat message offers little CPU to recover at these observed rates. Queueing messages can delay visible speech or entrance order. The filter column covers JavaScript updates, while raster/compositor work from an active look stays in the native columns. Named shows and movie-night bursts can have different costs. |
| 8 | Change OBS scheduling or browser acceleration. The portable priority comparison below shifted the worst frame between rooms. | Priority redistributes runnable CPU time. The larger risk is giving the browser less time to render the next frame, or less time to other playback processes. See the separate hardware capability check below. |

The walker observer counted changes to the inline style attribute on the walker or any descendant. Base, body and shadow updates can all count in the same animation frame. The age and number of walkers differed across the windows. The cost of the observer is excluded from all scored frame tests.


## Frame timing by scenario

All 18 A/B legs completed, with 252 measured windows. The auditorium maintained 135 occupied seats and 135–138 total walkers. The lobby ranged from 15 to 47 walkers. Each entry gives **mean fps / worst gap in ms**. The cut column includes the wait from the switch request to the first callback and the longest subsequent gap in the first two seconds. These are page callbacks. The source's first visible frame on a recording can arrive later. Normal runs used base, matrix, hidden order. Stress runs reversed that order. Each combination ran once.

The uncapped test used two tabs in the same dedicated headless Edge 158.0.4370.45 instance with frame limiting and GPU vsync disabled. The input pair in portable OBS was blank during these tests. The collector verified which Edge tab was visible on each cut. The 60 and 30 fps cuts switched actual OBS scenes. The target geometry stayed 2560×1440 at DPR 1 in both engines.

| Rate | Load | Prototype | Room | Settled | Zoom cycles | Fade down + zoom | Fade up + wide | Cut |
|---|---|---|---|---|---|---|---|---|
| edge | normal | base | auditorium | 249 / 58 | 251 / 10 | 195 / 23 | 202 / 13 | 178 / 149 |
| edge | normal | base | lobby | 295 / 47 | 281 / 15 | — | — | 197 / 243 |
| edge | normal | matrix | auditorium | 359 / 8 | 305 / 9 | 286 / 10 | 266 / 15 | 303 / 71 |
| edge | normal | matrix | lobby | 300 / 39 | 266 / 44 | — | — | 195 / 182 |
| edge | normal | hidden | auditorium | 279 / 10 | 270 / 12 | 224 / 12 | 201 / 16 | 213 / 72 |
| edge | normal | hidden | lobby | 346 / 40 | 342 / 14 | — | — | 182 / 278 |
| edge | stress | base | auditorium | 105 / 19 | 130 / 30 | 92 / 27 | 100 / 30 | 63 / 165 |
| edge | stress | base | lobby | 121 / 36 | 99 / 38 | — | — | 60 / 518 |
| edge | stress | matrix | auditorium | 163 / 14 | 169 / 23 | 120 / 20 | 107 / 36 | 101 / 175 |
| edge | stress | matrix | lobby | 94 / 39 | 103 / 77 | — | — | 19 / 790 |
| edge | stress | hidden | auditorium | 119 / 17 | 115 / 19 | 96 / 24 | 101 / 22 | 97 / 132 |
| edge | stress | hidden | lobby | 139 / 105 | 147 / 27 | — | — | 75 / 386 |
| 60 | normal | base | auditorium | 60 / 19 | 60 / 23 | 60 / 20 | 60 / 19 | 60 / 27 |
| 60 | normal | base | lobby | 60 / 20 | 60 / 20 | — | — | 52 / 176 |
| 60 | normal | matrix | auditorium | 60 / 20 | 60 / 19 | 60 / 28 | 60 / 20 | 55 / 95 |
| 60 | normal | matrix | lobby | 60 / 21 | 60 / 28 | — | — | 52 / 166 |
| 60 | normal | hidden | auditorium | 60 / 19 | 60 / 20 | 60 / 28 | 60 / 20 | 57 / 50 |
| 60 | normal | hidden | lobby | 60 / 22 | 60 / 32 | — | — | 51 / 175 |
| 60 | stress | base | auditorium | 60 / 22 | 60 / 22 | 59 / 35 | 59 / 28 | 36 / 71 |
| 60 | stress | base | lobby | 48 / 53 | 56 / 41 | — | — | 26 / 426 |
| 60 | stress | matrix | auditorium | 60 / 21 | 60 / 41 | 60 / 37 | 60 / 23 | 57 / 49 |
| 60 | stress | matrix | lobby | 57 / 41 | 56 / 42 | — | — | 43 / 578 |
| 60 | stress | hidden | auditorium | 60 / 24 | 60 / 24 | 60 / 24 | 60 / 22 | 59 / 46 |
| 60 | stress | hidden | lobby | 59 / 48 | 58 / 82 | — | — | 37 / 329 |
| 30 | normal | base | auditorium | 30 / 36 | 30 / 35 | 30 / 45 | 30 / 36 | 30 / 48 |
| 30 | normal | base | lobby | 30 / 36 | 30 / 36 | — | — | 27 / 168 |
| 30 | normal | matrix | auditorium | 30 / 36 | 30 / 36 | 30 / 43 | 30 / 36 | 29 / 67 |
| 30 | normal | matrix | lobby | 30 / 37 | 30 / 59 | — | — | 26 / 263 |
| 30 | normal | hidden | auditorium | 30 / 35 | 30 / 36 | 30 / 43 | 30 / 36 | 28 / 90 |
| 30 | normal | hidden | lobby | 30 / 39 | 30 / 38 | — | — | 26 / 241 |
| 30 | stress | base | auditorium | 30 / 38 | 30 / 39 | 30 / 41 | 30 / 43 | 29 / 98 |
| 30 | stress | base | lobby | 30 / 38 | 30 / 40 | — | — | 23 / 290 |
| 30 | stress | matrix | auditorium | 30 / 37 | 30 / 37 | 30 / 43 | 30 / 38 | 29 / 70 |
| 30 | stress | matrix | lobby | 30 / 36 | 30 / 36 | — | — | 23 / 421 |
| 30 | stress | hidden | auditorium | 30 / 37 | 30 / 38 | 30 / 41 | 30 / 40 | 30 / 38 |
| 30 | stress | hidden | lobby | 30 / 72 | 30 / 39 | — | — | 23 / 494 |

## CPU cost per delivered frame and memory

Entries give **CPU ms per wall second / CPU ms per delivered frame / peak combined helper working set in MiB** during non-cut windows. OBS entries sum its browser helpers for both rooms. Edge entries sum its private browser process group using Chromium process counters and omit working set. Uncapped CPU per wall second can rise when a faster page draws more frames. Full-house auditorium CPU per delivered frame fell with the prop cache in all six rate/load comparisons. Working-set peaks include shared pages and other room activity. They do not isolate the small image-key map or measure VRAM.

| Rate | Load | Prototype | Auditorium | Lobby |
|---|---|---|---|---|
| edge | normal | base | 1815 / 7.88 | 3862 / 13.55 |
| edge | normal | matrix | 2171 / 7.18 | 3885 / 14.11 |
| edge | normal | hidden | 1717 / 6.89 | 3894 / 11.36 |
| edge | stress | base | 1682 / 14.89 | 3721 / 35.54 |
| edge | stress | matrix | 1928 / 13.17 | 3862 / 38.34 |
| edge | stress | hidden | 1713 / 15.67 | 3760 / 25.98 |
| 60 | normal | base | 670 / 11.16 / 1217 | 1073 / 17.88 / 1961 |
| 60 | normal | matrix | 615 / 10.24 / 1558 | 1160 / 19.35 / 1927 |
| 60 | normal | hidden | 712 / 11.86 / 1723 | 1301 / 21.70 / 1807 |
| 60 | stress | base | 1145 / 19.25 / 1473 | 2109 / 39.10 / 1936 |
| 60 | stress | matrix | 899 / 15.01 / 1494 | 2140 / 38.24 / 1760 |
| 60 | stress | hidden | 1026 / 17.11 / 1181 | 1746 / 30.07 / 1775 |
| 30 | normal | base | 414 / 13.78 / 1670 | 640 / 21.31 / 1798 |
| 30 | normal | matrix | 360 / 12.00 / 1517 | 715 / 23.85 / 1878 |
| 30 | normal | hidden | 405 / 13.48 / 1883 | 799 / 26.64 / 2046 |
| 30 | stress | base | 510 / 17.00 / 1716 | 1127 / 37.59 / 2013 |
| 30 | stress | matrix | 458 / 15.29 / 1546 | 893 / 29.81 / 1779 |
| 30 | stress | hidden | 503 / 16.73 / 1227 | 883 / 29.45 / 1630 |

## Picture and draw-time checks

Each of the six comparisons matched in every RGBA channel across all 3,686,400 pixels of the 2560×1440 WebGL canvas. The full OBS source captures also showed the populated auditorium at the expected framing. The screen was in seating mode during these tests. The film and NVENC recording were exercised in Job 15b.

| Prototype | Wide | Close | During lights down |
|---|---:|---:|---:|
| Cached props, differing pixels | 0 at 1.00× | 0 at 2.46× | 0 at 2.58×, fade 0.13 |
| First draw on return from hidden, differing pixels | 0 at 1.00× | 0 at 2.48× | 0 at 2.58×, fade 0.22 |
| Median draw submission with original to cached props | 3.7 to 2.6 ms | 3.5 to 2.5 ms | 3.6 to 2.6 ms |

The prop test froze one real crowd and its animation clock. After eight warm-up frames, the original and candidate alternated in ABBA order for 96 display frames, giving 48 timings per algorithm per pose. Each call measured construction and submission of one drawing at that instant. GPU completion remained asynchronous. For the hidden prototype, the collector waited for OBS to mark the document hidden, switched back, captured the actual redraw in the visibility handler, then compared it with a reference draw at the same instant. The PNGs and a six-view contact sheet are in the private A16 QA folder.

## OBS scheduling

The stock portable OBS process and the visible room's renderer were Normal. The GPU helper was already Above Normal and background renderers could be Idle. The measurements below used the baseline pages and the same eight-worker load. Each experiment raised only the named Normal processes to Above Normal, verified their effective classes in the scenario snapshots, and restored them. Values are mean fps / worst gap outside the cut, followed by the worst cut gap. These three live-chat sequences had different crowds.

| Scheduling at synced 60 under stress | Auditorium fps / worst / cut | Lobby fps / worst / cut |
|---|---|---|
| Baseline | 59.5 / 35 / 71 ms | 53.9 / 53 / 426 ms |
| OBS process raised | 59.9 / 35 / 117 ms | 54.8 / 43 / 289 ms |
| Normal browser helpers raised | 59.6 / 29 / 28 ms | 50.6 / 104 / 360 ms |

Both temporary-priority runs recorded zero OBS render skips. Raising OBS helped the lobby in this pair and lengthened the auditorium cut. Raising the helpers gave the lobby its slowest average and longest non-cut frame of the three. Keep the existing priorities. Windows uses process class and thread level together to decide which ready thread runs. [Microsoft scheduling priorities](https://learn.microsoft.com/en-us/windows/win32/procthread/scheduling-priorities)

## Browser hardware acceleration

Keep browser hardware acceleration enabled. The five-second settled checks used the baseline rooms at synced 60 in portable OBS 32.2.2, with CEF 127.0.6533.120. The startup log confirmed the setting at each launch.

| Portable startup setting | Auditorium mean fps / worst gap | Lobby mean fps / worst gap |
|---|---:|---:|
| Enabled | 60.1 / 22 ms | 60.0 / 20 ms |
| Disabled | 3.2 / 330 ms | 3.0 / 488 ms |

The auditorium still seated 135 guests and selected its WebGL renderer in both runs. A WebGL probe still identified NVIDIA Direct3D11 through ANGLE in both rooms with the OBS setting disabled. The OBS startup setting and actual frame delivery distinguished these cases. An initial run changed only the duplicate setting in portable `user.ini`. Its startup log still said enabled, so it was excluded. The verified disabled run changed the portable global and user INIs together.

## Release scope and cleanup

The A/B series used portable OBS and a separate headless browser. The optional owner-OBS/VLC recording leg was skipped. A single candidate recording would leave the slower stressed lobby return cut unresolved. A paired baseline/candidate recording with the same film and alternating cuts would determine whether the CPU saving translates into more headroom on stream. The earlier real-load comparison is in Job 15b.

All twelve scored portable OBS legs completed without a captured page exception. All eighteen A/B legs retained the expected visibility state for both rooms. The local process check found zero test Edge, portable OBS, relay, server or CPU-worker processes after cleanup. The owner's three ports and the used test ports were off. The portable user INI, global INI and WebSocket configuration matched their preflight SHA-256 hashes, and the original QA collection and profile were selected again. The release page, main branch, hosted edition and zip received no changes.

## Reproducing the measurements

The collector accepts `node roxy3d/tools/cpu-research.mjs LABEL RATE VARIANT ACTION` with `30`, `60` or `edge`. Variants are `base`, `matrix` and `hidden`. A label containing `stress` starts the eight-thread helper and stops it when the leg ends. `bench` collects frame times and process counters. `profile` also collects Chromium events and V8 samples. `pictures` compares the two drawings with a frozen room. The optional `priority-obs` and `priority-helpers` actions temporarily raise Normal processes within the portable group. The collector restores those priority changes before exiting.

Use the established portable executable with profile and collection both named A16, a Lobby scene with browser input `lobby` and an Auditorium scene with input `auditorium`. Each input is 2560×1440, with shutdown and reload on activation disabled. Use a Cut transition. Save the exact portable OBS PID in the private `roxy3d/qa-night/a16/obs.pid`. The QA DevTools and WebSocket ports are 18783 and 18784. The uncapped Edge uses its own profile, the established Edge executable and DevTools on 18785. The collector checks the active profile and collection and verifies that recording and streaming are off. Room source URLs use only the QA ports. The bridge is disabled. Local JSON, profiler stacks and pictures stay in the ignored QA folder. The source pages contain real chatters.

Run `python roxy3d/tools/cpu-tables.py full-normal full-stress bench costs` from the checkout to regenerate the tables. The Windows counter helper needs read access to the portable processes. The sampled working sets include shared mappings and can vary as rooms warm. The private output includes raw samples and matched PNGs. Use `python roxy3d/tools/cpu-pictures.py` to verify every channel and generate the contact sheet. Use `cpu-edge.ps1` for the six isolated uncapped runs and `cpu-acceleration.ps1` for the portable restart comparison. `cpu-thread-names.ps1 -ObsId <portable OBS PID>` emits the Windows thread-name map used alongside trace metadata.

## Paired real-load test (16b)

**Recommend promoting `a16=matrix` to the live auditorium for CPU headroom.** Auditorium helper CPU fell in all four adjacent normal 30 fps comparisons. The pooled saving was **9.4%** at the owner's rate and **17.2%** with eight CPU workers active. The uncapped auditorium delivered **143.8 → 179.6 fps** under the concurrent recording load. Under that same contention, the installed OBS reported **123 → 39 render skips** and **153 → 47 encoder skips**. There was one uncapped pair and one synced-60 pair. The candidate had a longer single worst auditorium frame in each, despite better p95 delivery.

**The earlier 131 ms stressed lobby-return penalty did not repeat.** Across 12 stressed returns per arm, the median longest page gap was **467 ms baseline / 471 ms matrix**. The p95 and worst were **698 / 651 ms**. Ten baseline cuts and nine candidate cuts reached 421 ms. The two adjacent stressed comparisons disagreed on direction. Both configurations can pause for roughly half a second on return.

There was a smaller tradeoff at normal 30. Across 24 returns per arm, baseline and matrix had the same **17 ms** median to first lobby callback. The median longest gap rose **272 → 293 ms**, p95 was **377 → 375 ms**, and worst was **461 → 447 ms**. In the actual recordings, near-static lobby output lasted longer with matrix at normal 30, with **267 → 317 ms median, 350 → 400 ms p95, 367 → 600 ms worst**. The exact-match check below found a 17 ms median for both. The recommendation weighs the repeatable auditorium CPU saving and the extra uncapped throughput against that recorded return-cut tail. The lobby return still deserves separate work.

| Auditorium configuration | Base fps | Matrix fps | Base CPU ms/frame | Matrix CPU ms/frame |
| --- | ---: | ---: | ---: | ---: |
| Owner's 30 fps, four legs each | 30.0 | 30.0 | 15.47 | 14.01 |
| Synced 60, one pair | 60.0 | 60.0 | 14.84 | 12.89 |
| Uncapped Edge during OBS recording, one pair | 143.8 | 179.6 | 12.63 | 11.69 |
| Owner's 30 fps with CPU stress, two legs each | 30.0 | 30.0 | 29.16 | 24.13 |

The full series comprised **16 recordings and 192 OBS cuts**. Every measured cut followed **21.1–22.3 seconds** off program. The auditorium seated 134–135 guests, the lobby showed 30–59 walkers, and the independent relay counted 6,367 live messages during the recordings. All 96 auditorium visits had the keyed aperture, enabled film layer and an acquired VLC game-capture texture. No measured leg reported a page exception.

At normal 30, peak board use was 5,268 MiB with baseline and 5,460 MiB with matrix. The CEF helpers themselves peaked at 1,978 and 1,971 MiB of local GPU memory. Peak board use was highest in the uncapped pair at 5,819 and 5,764 MiB on the 6 GiB RTX 3050.

### Recording conditions

The test ran from `experimental/cpu-research` at `a5e68fb1` on 3 Dec 2026. Installed OBS used the owner's **Angelthump h264 1440p** profile and a copy of **Moobies 1440p transitions** named **QA real load**. OBS composited at 2560×1440 and recorded 1920×1080 at 60 fps with NVENC H.264, CBR 8,000 kbps, P5. Installed VLC looped the same 2160p Blu-ray x265 encode from the mapped drive with D3D11VA and a private copy of its preferences. An isolated Edge window loaded real DGG chat throughout. The QA relay, server and film bridge used 18781, 18780 and 18782. Both QA browser sources kept their 2560×1440 viewport, full-resolution art and original visibility behavior.

The server started from the 18773 full-house seed and continued accepting real chat. The normal 30 fps sequence was ABBA ABBA, followed by one A/B pair each at synced 60 and uncapped, then a stressed 30 fps ABBA. A means baseline and B means matrix. The stress helper used eight worker threads, busy 95 ms of every 100 ms. Within a frame-rate block, only the auditorium source URL changed. Every leg took that source through a blank page and back, including base/base and matrix/matrix boundaries. The lobby stayed loaded within each rate block. Both arms used the same QA pages, with `a16=matrix` added only to the candidate auditorium. The film and the chat advanced continuously, so adjacent legs sampled different film frames and patrons.

After confirming a seated crowd, the keyed film aperture and a successful VLC texture hook, the collector put the lobby on program for at least 22 seconds. Each recording then made six raw cuts in each direction. The destination page's visibility clock had to show at least 20 seconds hidden before each request. The first and sixth visits held wide. The second and third visits followed a real patron at 2.6× and returned wide. In the auditorium the fourth visit lowered the lights with a zoom and the fifth raised them with a zoom. Every auditorium visit sampled the film layer and the game-capture hook.

### Reading the tables

Frame cells give **fps / p95 gap ms / worst gap ms / browser-helper CPU ms per foreground callback**. The first 2.2 seconds after each switch were reserved for cut timing. FPS uses the number of callback intervals divided by their elapsed time within each remaining measurement window. CPU sums scheduled time across Chromium's renderer, GPU and utility helper PIDs and divides by foreground callbacks in the same window. It includes the hidden room's helper work. Each raw cut lists the time from the switch request to the first callback and the longest gap starting in the first two seconds, including the initial wait. The cut distributions give **median / nearest-rank p95 / maximum**. Callbacks measure page delivery. The recording check measures the composed program.

At synced 60 the sources followed OBS. For uncapped measurements a GPU-backed headless Edge instance rendered the same two rooms with its frame limit and GPU vsync disabled while OBS continued recording both synced-60 sources and the VLC film. Each OBS cut also brought the corresponding Edge tab forward. The frame-delivery table uses Edge for those two legs. The companion OBS table reports the actual source separately. All OBS cut distributions come from the installed OBS.

OBS render, encoder and recording-output counters are deltas across the measured interval. The encoder and file counters can report the same missed frame. The independent packet count covers the whole saved file, including startup and shutdown. Missing slots count gaps in sorted encoded video presentation timestamps on the 60 Hz grid. A repeated visual image can occupy a valid encoded slot. NVIDIA supplied board utilization and memory. Windows GPU Engine counters supplied process-family 3D and VLC decoder load. Per-PID dedicated memory is the WDDM kernel's local-segment usage, sampled about every two seconds. The table lists every PID that reached 0.5 MiB. Process peaks can occur at different times.

### Frame delivery outside cuts

| Leg | Auditorium fps / p95 / max / CPU | Lobby fps / p95 / max / CPU |
| --- | --- | --- |
| 01-30-base | 30.0 / 35.6 / 73 / 16.00 | 30.0 / 35.4 / 43 / 34.64 |
| 02-30-matrix | 30.0 / 35.0 / 47 / 13.63 | 30.0 / 35.1 / 46 / 35.73 |
| 03-30-matrix | 30.0 / 35.1 / 42 / 13.39 | 30.0 / 35.4 / 54 / 35.28 |
| 04-30-base | 30.0 / 35.4 / 42 / 14.67 | 30.0 / 35.3 / 60 / 34.57 |
| 05-30-base | 30.0 / 35.5 / 45 / 15.63 | 30.0 / 35.7 / 62 / 38.19 |
| 06-30-matrix | 30.0 / 35.1 / 47 / 14.42 | 30.0 / 35.2 / 49 / 38.45 |
| 07-30-matrix | 30.0 / 35.2 / 41 / 14.61 | 30.0 / 35.4 / 49 / 37.75 |
| 08-30-base | 30.0 / 35.6 / 46 / 15.58 | 30.0 / 35.1 / 52 / 34.13 |
| 09-60-base | 60.0 / 19.3 / 33 / 14.84 | 58.7 / 21.9 / 67 / 29.68 |
| 10-60-matrix | 60.0 / 18.6 / 89 / 12.89 | 57.9 / 23.8 / 68 / 34.83 |
| 11-edge-base | 143.8 / 10.8 / 28 / 12.63 | 97.9 / 17.2 / 1135 / 38.18 |
| 12-edge-matrix | 179.6 / 8.0 / 38 / 11.69 | 117.6 / 14.0 / 94 / 30.81 |
| 13-30-base-stress | 29.9 / 37.5 / 65 / 29.62 | 29.6 / 40.5 / 127 / 62.89 |
| 14-30-matrix-stress | 30.0 / 36.3 / 78 / 23.74 | 28.8 / 45.5 / 111 / 72.36 |
| 15-30-matrix-stress | 30.0 / 36.5 / 84 / 24.52 | 29.2 / 41.4 / 114 / 66.50 |
| 16-30-base-stress | 30.0 / 36.9 / 62 / 28.71 | 28.3 / 50.5 / 108 / 77.18 |

### Settled rooms, zooms and fades

| Configuration | Auditorium settled | Auditorium moves | Auditorium fades + zoom | Lobby settled | Lobby moves |
| --- | --- | --- | --- | --- | --- |
| 30 base | 30.0 / 35.4 / 73 / 13.75 | 30.0 / 35.3 / 45 / 14.65 | 30.0 / 36.3 / 46 / 22.17 | 30.0 / 35.3 / 62 / 35.76 | 30.0 / 35.4 / 41 / 34.62 |
| 30 matrix | 30.0 / 35.0 / 47 / 11.85 | 30.0 / 35.0 / 47 / 13.66 | 30.0 / 35.8 / 43 / 20.05 | 30.0 / 35.3 / 54 / 35.97 | 30.0 / 35.2 / 49 / 38.46 |
| 60 base | 60.0 / 19.2 / 26 / 13.38 | 60.0 / 19.2 / 24 / 14.63 | 60.0 / 19.9 / 33 / 18.80 | 58.6 / 21.5 / 67 / 29.83 | 58.9 / 22.6 / 41 / 29.38 |
| 60 matrix | 59.9 / 18.5 / 89 / 11.36 | 60.0 / 18.5 / 24 / 12.63 | 59.9 / 19.0 / 32 / 17.18 | 57.9 / 23.8 / 68 / 36.01 | 57.9 / 23.8 / 49 / 32.47 |
| edge base | 155.4 / 8.8 / 25 / 11.78 | 146.9 / 10.3 / 19 / 12.22 | 106.8 / 15.2 / 28 / 17.37 | 101.6 / 16.6 / 1135 / 36.40 | 90.6 / 18.5 / 113 / 42.17 |
| edge matrix | 186.7 / 7.1 / 36 / 11.33 | 183.1 / 7.7 / 14 / 11.64 | 151.7 / 10.6 / 38 / 12.91 | 126.6 / 12.1 / 94 / 27.84 | 99.6 / 16.2 / 88 / 38.38 |
| stress 30 base | 30.0 / 36.7 / 56 / 25.53 | 30.0 / 36.9 / 62 / 27.52 | 29.7 / 39.3 / 65 / 43.13 | 29.0 / 44.3 / 127 / 71.49 | 28.9 / 44.4 / 104 / 66.65 |
| stress 30 matrix | 29.9 / 36.3 / 84 / 21.25 | 30.0 / 36.1 / 45 / 21.87 | 29.8 / 38.2 / 78 / 38.52 | 28.9 / 44.4 / 114 / 70.94 | 29.2 / 42.2 / 85 / 66.40 |

### Pooled OBS cut distributions

| Configuration | Cuts each way | Auditorium first | Auditorium longest | Lobby first | Lobby longest |
| --- | --- | --- | --- | --- | --- |
| 30 base | 24 | 34/41/58 | 38/84/90 | 17/25/29 | 272/377/461 |
| 30 matrix | 24 | 28/37/41 | 37/72/80 | 17/29/34 | 293/375/447 |
| 60 base | 6 | 26/42/42 | 39/82/82 | 15/32/32 | 311/364/364 |
| 60 matrix | 6 | 33/41/41 | 61/96/96 | 22/28/28 | 274/391/391 |
| edge base | 6 | 80/98/98 | 306/931/931 | 27/37/37 | 409/453/453 |
| edge matrix | 6 | 65/85/85 | 284/498/498 | 35/45/45 | 332/523/523 |
| stress 30 base | 12 | 59/96/96 | 98/284/284 | 23/46/46 | 467/698/698 |
| stress 30 matrix | 12 | 51/89/89 | 78/206/206 | 20/56/56 | 471/651/651 |

### Individual OBS cuts

| Leg | Into auditorium, first/longest ms | Into lobby, first/longest ms | Longest gap median/p95/max, auditorium · lobby |
| --- | --- | --- | --- |
| 01-30-base | 28/36 · 27/36 · 39/39 · 34/40 · 29/59 · 36/47 | 15/274 · 8/304 · 19/232 · 14/274 · 14/199 · 16/274 | 39/59/59 · 274/304/304 |
| 02-30-matrix | 35/71 · 34/36 · 28/36 · 25/36 · 24/72 · 25/36 | 15/216 · 16/351 · 14/323 · 16/275 · 11/290 · 24/301 | 36/72/72 · 296/351/351 |
| 03-30-matrix | 26/56 · 27/35 · 30/36 · 29/36 · 24/80 · 25/37 | 11/294 · 24/320 · 21/310 · 16/312 · 10/218 · 13/288 | 36/80/80 · 302/320/320 |
| 04-30-base | 31/84 · 38/38 · 31/48 · 37/37 · 26/58 · 34/35 | 14/461 · 21/374 · 22/320 · 24/217 · 21/300 · 22/250 | 43/84/84 · 310/461/461 |
| 05-30-base | 35/36 · 34/36 · 36/37 · 28/35 · 22/48 · 41/41 | 20/206 · 17/242 · 17/240 · 15/242 · 25/375 · 29/270 | 37/48/48 · 242/375/375 |
| 06-30-matrix | 27/66 · 36/36 · 37/42 · 28/36 · 32/42 · 32/45 | 21/253 · 25/292 · 20/314 · 25/447 · 34/272 · 25/281 | 42/66/66 · 287/447/447 |
| 07-30-matrix | 34/69 · 30/37 · 41/44 · 14/36 · 32/66 · 23/36 | 14/375 · 6/291 · 29/254 · 20/300 · 17/321 · 15/282 | 40/69/69 · 296/375/375 |
| 08-30-base | 36/76 · 24/36 · 37/37 · 31/37 · 35/90 · 58/66 | 18/304 · 7/254 · 18/250 · 17/377 · 18/229 · 13/286 | 52/90/90 · 270/377/377 |
| 09-60-base | 42/79 · 29/29 · 24/25 · 24/33 · 34/82 · 22/46 | 13/314 · 14/258 · 13/364 · 16/308 · 21/321 · 32/284 | 39/82/82 · 311/364/364 |
| 10-60-matrix | 32/78 · 27/27 · 36/48 · 32/53 · 33/70 · 41/96 | 15/296 · 22/252 · 22/239 · 15/391 · 28/348 · 27/236 | 61/96/96 · 274/391/391 |
| 11-edge-base | 80/317 · 70/190 · 98/134 · 86/296 · 74/506 · 79/931 | 37/402 · 18/416 · 31/250 · 26/453 · 26/428 · 28/304 | 306/931/931 · 409/453/453 |
| 12-edge-matrix | 66/186 · 64/64 · 85/140 · 48/383 · 62/498 · 77/390 | 26/363 · 43/249 · 37/339 · 33/523 · 30/324 · 45/323 | 284/498/498 · 332/523/523 |
| 13-30-base-stress | 96/284 · 50/76 · 63/107 · 44/94 · 57/121 · 53/64 | 25/436 · 21/644 · 21/698 · 21/467 · 27/406 · 46/433 | 100/284/284 · 452/698/698 |
| 14-30-matrix-stress | 46/46 · 53/53 · 52/78 · 45/78 · 51/200 · 89/115 | 32/363 · 31/390 · 19/487 · 56/490 · 26/535 · 32/520 | 78/200/200 · 488/535/535 |
| 15-30-matrix-stress | 57/57 · 34/40 · 50/79 · 49/80 · 64/206 · 39/53 | 18/436 · 17/545 · 19/421 · 18/417 · 18/651 · 20/454 | 68/206/206 · 445/651/651 |
| 16-30-base-stress | 61/61 · 67/67 · 40/95 · 73/102 · 58/185 · 60/108 | 24/634 · 40/468 · 16/388 · 20/515 · 31/620 · 11/426 | 98/185/185 · 491/634/634 |

### Recording and GPU load

| Leg | OBS render / encode / file skips / file frames | Missing slots / encoded packets | Host CPU % | GPU mean / peak % | Board peak MiB | Local peak MiB OBS / CEF / VLC / Edge | 3D mean % OBS / CEF / VLC / Edge | VLC decode % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01-30-base | 0 / 0 / 0 / 15422 | 0 / 15431 | 20.5 | 27.1 / 45 | 5238 | 305 / 1975 / 782 / 90 | 20.8 / 12.2 / 0.2 / 0.5 | 7.5 |
| 02-30-matrix | 0 / 0 / 0 / 15421 | 0 / 15432 | 19.1 | 27.5 / 49 | 5251 | 304 / 1959 / 782 / 93 | 20.5 / 13.0 / 0.2 / 0.4 | 7.4 |
| 03-30-matrix | 0 / 0 / 0 / 15421 | 0 / 15433 | 19.3 | 26.0 / 42 | 5327 | 304 / 1956 / 785 / 123 | 16.9 / 11.4 / 0.4 / 0.7 | 7.5 |
| 04-30-base | 0 / 0 / 0 / 15421 | 0 / 15432 | 18.1 | 26.9 / 41 | 5252 | 306 / 1978 / 782 / 74 | 21.9 / 13.0 / 0.2 / 0.3 | 7.6 |
| 05-30-base | 0 / 0 / 0 / 15423 | 0 / 15434 | 19.9 | 27.0 / 43 | 5268 | 306 / 1973 / 782 / 159 | 19.0 / 12.1 / 0.2 / 0.5 | 7.3 |
| 06-30-matrix | 0 / 0 / 0 / 15423 | 0 / 15434 | 20.9 | 27.1 / 68 | 5460 | 318 / 1954 / 782 / 171 | 15.4 / 11.6 / 0.2 / 0.8 | 7.6 |
| 07-30-matrix | 0 / 0 / 0 / 15423 | 0 / 15434 | 20.8 | 27.3 / 49 | 5252 | 304 / 1971 / 782 / 124 | 17.5 / 12.1 / 0.2 / 0.7 | 6.8 |
| 08-30-base | 0 / 0 / 0 / 15423 | 0 / 15435 | 20.4 | 27.4 / 53 | 5240 | 317 / 1959 / 782 / 117 | 18.0 / 11.8 / 0.2 / 0.7 | 7.8 |
| 09-60-base | 0 / 0 / 0 / 15424 | 0 / 15435 | 24.8 | 41.0 / 65 | 5411 | 306 / 1974 / 782 / 135 | 9.3 / 21.3 / 0.2 / 0.8 | 7.8 |
| 10-60-matrix | 0 / 0 / 0 / 15424 | 0 / 15436 | 25.6 | 43.0 / 63 | 5414 | 304 / 1964 / 782 / 116 | 8.6 / 23.3 / 0.2 / 0.9 | 7.9 |
| 11-edge-base | 123 / 153 / 0 / 15465 | 0 / 15489 | 53.2 | 75.2 / 100 | 5819 | 304 / 1976 / 782 / 1245 | 6.9 / 15.4 / 0.2 / 31.4 | 6.1 |
| 12-edge-matrix | 39 / 47 / 0 / 15475 | 0 / 15487 | 53.2 | 79.6 / 100 | 5764 | 315 / 1913 / 782 / 1464 | 5.5 / 15.5 / 0.2 / 35.0 | 7.0 |
| 13-30-base-stress | 0 / 0 / 0 / 15439 | 0 / 15447 | 75.1 | 27.2 / 51 | 5151 | 306 / 1908 / 782 / 108 | 20.1 / 11.7 / 0.2 / 0.4 | 7.6 |
| 14-30-matrix-stress | 0 / 0 / 0 / 15439 | 0 / 15448 | 75.9 | 26.6 / 43 | 5241 | 318 / 1936 / 782 / 106 | 16.9 / 11.7 / 0.2 / 0.6 | 7.7 |
| 15-30-matrix-stress | 0 / 0 / 0 / 15436 | 0 / 15444 | 75.1 | 27.2 / 46 | 5133 | 306 / 1918 / 782 / 138 | 18.0 / 11.9 / 0.3 / 0.6 | 7.6 |
| 16-30-base-stress | 0 / 0 / 0 / 15442 | 0 / 15451 | 76.5 | 26.9 / 50 | 5079 | 304 / 1974 / 783 / 90 | 21.3 / 11.9 / 0.3 / 0.4 | 7.7 |

### Dedicated GPU memory by process

| Leg | OBS PID/MiB | CEF PID/MiB | VLC PID/MiB | Edge PID/MiB |
| --- | --- | --- | --- | --- |
| 01-30-base | 41808/305 | 35484/1975 | 35660/782 | 30444/90 |
| 02-30-matrix | 41808/304 | 35484/1959 | 35660/782 | 30444/93 |
| 03-30-matrix | 41808/304 | 35484/1956 | 35660/785 | 30444/123 |
| 04-30-base | 41808/306 | 35484/1978 | 35660/782 | 30444/74 |
| 05-30-base | 41808/306 | 35484/1973 | 35660/782 | 30444/159 |
| 06-30-matrix | 41808/318 | 35484/1954 | 35660/782 | 30444/171 |
| 07-30-matrix | 41808/304 | 35484/1971 | 35660/782 | 30444/124 |
| 08-30-base | 41808/317 | 35484/1959 | 35660/782 | 30444/117 |
| 09-60-base | 41808/306 | 35484/1974 | 35660/782 | 30444/135 |
| 10-60-matrix | 41808/304 | 35484/1964 | 35660/782 | 30444/116 |
| 11-edge-base | 41808/304 | 35484/1976 | 35660/782 | 26968/1229 · 30444/115 |
| 12-edge-matrix | 41808/315 | 35484/1913 | 35660/782 | 12556/18 · 30444/106 · 41916/1438 |
| 13-30-base-stress | 41808/306 | 35484/1908 | 35660/782 | 30444/108 |
| 14-30-matrix-stress | 41808/318 | 35484/1936 | 35660/782 | 30444/106 |
| 15-30-matrix-stress | 41808/306 | 35484/1918 | 35660/782 | 30444/138 |
| 16-30-base-stress | 41808/304 | 35484/1974 | 35660/783 | 30444/90 |

### Pooled headroom

| Configuration | Auditorium fps / p95 / max / CPU | Lobby fps / p95 / max / CPU | OBS render / encode / file skips / file frames | Missing slots / encoded packets | Host CPU % | GPU mean / peak % | Board peak MiB | Local peak MiB OBS / CEF / VLC / Edge | 3D mean % OBS / CEF / VLC / Edge | VLC decode % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 30 base | 30.0 / 35.5 / 73 / 15.47 | 30.0 / 35.3 / 62 / 35.38 | 0 / 0 / 0 / 61689 | 0 / 61732 | 19.8 | 27.1 / 53 | 5268 | 317 / 1978 / 782 / 159 | 19.9 / 12.3 / 0.2 / 0.5 | 7.5 |
| 30 matrix | 30.0 / 35.1 / 47 / 14.01 | 30.0 / 35.3 / 54 / 36.80 | 0 / 0 / 0 / 61688 | 0 / 61733 | 20.0 | 27.0 / 68 | 5460 | 318 / 1971 / 785 / 171 | 17.6 / 12.0 / 0.3 / 0.7 | 7.3 |
| 60 base | 60.0 / 19.3 / 33 / 14.84 | 58.7 / 21.9 / 67 / 29.68 | 0 / 0 / 0 / 15424 | 0 / 15435 | 24.8 | 41.0 / 65 | 5411 | 306 / 1974 / 782 / 135 | 9.3 / 21.3 / 0.2 / 0.8 | 7.8 |
| 60 matrix | 60.0 / 18.6 / 89 / 12.89 | 57.9 / 23.8 / 68 / 34.83 | 0 / 0 / 0 / 15424 | 0 / 15436 | 25.6 | 43.0 / 63 | 5414 | 304 / 1964 / 782 / 116 | 8.6 / 23.3 / 0.2 / 0.9 | 7.9 |
| edge base | 143.8 / 10.8 / 28 / 12.63 | 97.9 / 17.2 / 1135 / 38.18 | 123 / 153 / 0 / 15465 | 0 / 15489 | 53.2 | 75.2 / 100 | 5819 | 304 / 1976 / 782 / 1245 | 6.9 / 15.4 / 0.2 / 31.4 | 6.1 |
| edge matrix | 179.6 / 8.0 / 38 / 11.69 | 117.6 / 14.0 / 94 / 30.81 | 39 / 47 / 0 / 15475 | 0 / 15487 | 53.2 | 79.6 / 100 | 5764 | 315 / 1913 / 782 / 1464 | 5.5 / 15.5 / 0.2 / 35.0 | 7.0 |
| stress 30 base | 30.0 / 37.2 / 65 / 29.16 | 29.0 / 44.4 / 127 / 69.88 | 0 / 0 / 0 / 30881 | 0 / 30898 | 75.8 | 27.0 / 51 | 5151 | 306 / 1974 / 783 / 108 | 20.7 / 11.8 / 0.3 / 0.4 | 7.6 |
| stress 30 matrix | 30.0 / 36.4 / 84 / 24.13 | 29.0 / 43.7 / 114 / 69.41 | 0 / 0 / 0 / 30875 | 0 / 30892 | 75.5 | 26.9 / 46 | 5241 | 318 / 1936 / 782 / 138 | 17.4 / 11.8 / 0.3 / 0.6 | 7.6 |

### Individual uncapped tab switches

| Leg | Into auditorium, first/longest ms | Into lobby, first/longest ms |
| --- | --- | --- |
| 11-edge-base | 32/277 · 33/33 · 38/38 · 45/45 · 38/38 · 46/46 | 17/318 · 17/515 · 22/226 · 27/224 · 20/278 · 29/196 |
| 12-edge-matrix | 21/555 · 22/22 · 21/21 · 24/24 · 32/50 · 23/23 | 44/249 · 52/255 · 17/520 · 20/812 · 36/236 · 40/201 |

### Uncapped foreground and companion OBS

| Leg | Edge auditorium first / longest distributions | Edge lobby first / longest distributions | OBS auditorium fps / p95 / max / CPU | OBS lobby fps / p95 / max / CPU |
| --- | --- | --- | --- | --- |
| 11-edge-base | 38/46/46 · 42/277/277 | 21/29/29 · 252/515/515 | 59.5 / 20.0 / 56 / 20.03 | 31.4 / 58.0 / 757 / 81.48 |
| 12-edge-matrix | 22/32/32 · 24/555/555 | 38/52/52 · 252/812/812 | 59.6 / 19.1 / 61 / 18.87 | 37.7 / 48.7 / 196 / 68.78 |

### Cuts in the encoded recording

| Configuration | Auditorium count · change · near-static | Lobby count · change · near-static |
| --- | --- | --- |
| 30 base | 20 · 150/150/150 · 1558/1917/1917 | 24 · 150/150/150 · 267/350/367 |
| 30 matrix | 20 · 133/150/150 · 1584/1933/1967 | 24 · 133/150/150 · 317/400/600 |
| 60 base | 5 · 150/167/167 · 1150/1933/1933 | 6 · 150/150/150 · 267/400/400 |
| 60 matrix | 5 · 133/150/150 · 1067/1383/1383 | 6 · 133/133/133 · 284/483/483 |
| edge base | 5 · 150/200/200 · 1000/1200/1200 | 6 · 166/400/400 · 600/767/767 |
| edge matrix | 5 · 150/217/217 · 950/1733/1733 | 6 · 175/200/200 · 450/683/683 |
| stress 30 base | 10 · 150/167/167 · 1150/1867/1867 | 12 · 150/167/167 · 517/817/817 |
| stress 30 matrix | 10 · 150/167/167 · 1334/1883/1883 | 12 · 142/150/150 · 575/717/717 |

### What the recorded frames showed

The 16 saved recordings contained **247,102 video packets** with **zero missing 60 Hz presentation slots and zero repeated presentation timestamps**. OBS recorded zero render and encode skips in all 14 legs without the extra uncapped room browser. Under uncapped contention, OBS retained a regular file timeline while its render and encoder skip counters increased.

Two timestamped samples from each of the 32 settled wide auditorium visits showed changing pixels inside the projected film screen. For each recording, mean room luminance outside the wide film polygon fell after lights down and rose again after lights up. The close camera followed actual patrons, so some close frames placed the screen outside the picture. The earlier matched render pairs in this report cover pixel fidelity at wide, close and mid-fade.

The encoded-cut table uses Job 15's detector on decoded 60 Hz frames at 240×135. “Change” is the first large change from the previous scene. “Near-static” is the longest run in the next two seconds whose successive whole-image mean grayscale changes stayed below 0.20 on a 0–255 scale. Slow content and a held picture can both qualify. Each recording began too close to its first auditorium cut to supply the detector's half-second reference. The other 80 auditorium cuts and all 96 lobby cuts supplied it. All 192 page cut measurements are available above.

For the owner's 30 fps rate, tightening the difference threshold to 0.02 gave normal lobby holds of **67/183/200 ms** at baseline and **67/217/250 ms** with matrix (median/p95/worst). Requiring identical downsampled frames gave **17/50/83 ms** and **17/150/150 ms**. Under stress the identical-frame results were **192/267/267 ms** and **208/267/267 ms**. Thus the 600 ms normal matrix observation measures an unusually quiet stretch in the recording. The longest exact repeat across that configuration was 150 ms.

### Restoration and handoff

The owner applications were closed at preflight. The watchdog ran for every recording. At the 30-to-60 source change a stale DevTools target timed out during setup. OBS was idle, so the collector reattached and ran the complete 60 fps baseline. After the last leg, the QA OBS update notice was dismissed and its main window closed gracefully by exact PID. Both OBS INIs matched their preflight bytes after restoration. The selected collection and profile were again **Moobies 1440p transitions** and **Angelthump h264 1440p**. SHA-256 also matched for the original collection, profile settings and VLC preferences.

All **16 recordings (4,126,253,769 bytes)** were deleted by their OBS-reported paths. The temporary collection, its backup and the isolated service caches were removed. The test PIDs, QA listeners, OBS debug and WebSocket ports, and the three owner ports were clear after teardown. The local ignored evidence directory is `roxy3d/qa-night/a16b/`. Promotion is left to the owner and Claude.
