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
