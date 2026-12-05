# Lobby walkers in portable OBS 32.2.2

5 Dec 2026 · Astra job 23 · `experimental/lobby-layers`

**Keep the current layered walkers as the live default.** The painted version (`?wwc=0&w2d=1`) lost headroom during lobby camera moves and the fly-through under NVENC recording and 4K playback. At the owner's 30 fps setting, both arms kept up through the zooms, but the painted version had a longer stall when OBS switched back to the lobby.

| Recording load | Default A | Painted B |
|---|---:|---:|
| 30 fps, lobby return p95 / longest callback interval | 59.9 / 328.3 ms | 106.1 / 394.5 ms |
| Uncapped, settled wide / settled close | 134.9 / 129.9 fps | 122.2 / 134.8 fps |
| Uncapped, zooming in / zooming out | 128.3 / 119.9 fps | 116.1 / 105.6 fps |
| Uncapped, full fly-through | 60.0 fps | 39.9 fps |
| Uncapped, mean wall time to the native auditorium cut | 113.5 s | 129.5 s |

Sixty timing visits completed, including the native cut on every fly-through. All 20 timing recordings passed the moving-film check. The uncapped recording leg includes six visits per arm. The first eight visits yielded three matches within the 15% crowd limit. An additional ABBA quartet brought that to five matches, with median measured crowds of 47.25 walkers for A and 46 for B across all visits. In the five matched pairs, B lost zoom-out FPS in all five (median −22.8%), lost zoom-in FPS in four (median −19.9%), and lost fly-through FPS in four (median −41.2%). B's higher pooled settled-close FPS varied by crowd pairing, with a matched median change of −1.0%. The sole OBS render skip and sole output skip in the uncapped recording leg both occurred during a default-arm fly-through.

At the owner's 30 fps browser setting, the default delivered 29.9 fps across measured recording windows and the painted walkers delivered 29.8 fps. Both had a 35.2 ms p95 callback interval and zero OBS render or output skips. The largest difference was returning from the auditorium to the lobby. The default's p95 and longest intervals were 59.9 and 328.3 ms. For painted walkers they were 106.1 and 394.5 ms. Eight intervals exceeded 100 ms in each arm. The painted arm had a median 66.2 ms longer worst return gap across four crowd-matched pairs. Median lobby populations were 50 and 50.75 walkers. One of four adjacent pairs exceeded the 15% threshold, and all four visits per arm could be matched.

The quiet 30 fps run had a different longest return interval, 378.6 ms for the default and 315.3 ms for the candidate. Quiet 60 fps favored the default at the return, with worst intervals of 307.5 and 337.8 ms. Both arms maintained roughly 30 or 60 fps through the zooms at their respective caps. With quiet uncapped rendering, painted walkers improved the wide average from 158.1 to 163.7 fps. Zoom-in averaged 168.7 and 169.2 fps, and the fly-through fell from 75.4 to 59.9 fps. The unchanged auditorium also varied across runs, especially uncapped.

## What stalled on the return to the lobby

**Reactivating the lobby triggered image decoding and tile rasterization across many layers. The renderer waited for Chromium to commit the result while the GPU process flushed raster work and finished render passes.** The recorded 30 fps return trace showed a 457.1 ms callback gap with 58 painted walkers. A second default-arm trace, taken to match that crowd, showed a 208.6 ms gap with 54 walkers. The original default-arm trace had 49 walkers and a 245.4 ms gap.

During the painted-arm gap, the GPU main thread spent 183.6 ms in command-buffer processing and 155.6 ms flushing raster work. The comparable default trace spent 83.6 and 76.6 ms in those scopes. The painted lobby issued 242 raster tasks and entered the image-cache decode routine 235 times. The default issued 210 tasks and entered decode 219 times. Their renderer main threads spent 193.1 and 184.2 ms waiting for commit. These scopes run on separate threads. Their wall times overlap.

The largest identified painted-arm raster contribution in that 30 fps gap came from six tiles on a 1920×1080 layer. Together those raster-worker scopes accounted for 9.7 ms. The longest single image-cache decode spanned 61.0 ms. Many layers participated, and the trace did not identify one walker crossing a prop as the trigger. First-close traces at 30 fps had longest gaps of 35.4–35.8 ms. The timing visits caught rarer zoom-in gaps of 95.3 and 101.4 ms that the separate short trace windows did not reproduce. Their precise cause remains unverified.

The uncapped recording traces showed the same return-cut mechanism. The longest traced gap was 405.1 ms in A with 46 walkers and 341.1 ms in B with 50. The respective renderer waits for commit were 381.4 and 315.3 ms, with 276 and 237 image-cache decodes. Painted walkers reduced the initial drawing layer count from 311 to 233 in these traces. Fewer layers did not translate into better sustained camera or fly-through throughput in the timed visits.

Each trace ran in a separate NVENC recording. Both page markers were present and their clock span matched CEF trace time. All selected windows had live callbacks and reported no trace-buffer loss. The trace intervals were approximately 1.6 s at 30 fps and 1.1 s uncapped. The three longest gaps, thread scopes, layer sizes and raster and image-decode work are included in the numeric evidence. The 30 fps painted trace whose film sample was static was excluded and repeated with a verified active hook.

<details><summary>All CEF trace windows</summary>

| Trace | Window | Walkers | Drawing layers at start | CEF callbacks | Longest gap (ms) | Lobby raster tasks in gap | Lobby image-cache decodes in gap |
|---|---|---:|---:|---:|---:|---:|---:|
| real30-A | first-close | 50 | 291 | 48 | 35.4 | 53 | 2 |
| real30-A | return-cut | 49 | 293 | 40 | 245.4 | 234 | 221 |
| real30-A | second-close | 50 | 285 | 48 | 40.6 | 62 | 3 |
| real30-A | wide-return | 50 | 322 | 48 | 35.7 | 21 | 0 |
| real30-A-matched | first-close | 53 | 318 | 48 | 35.5 | 25 | 4 |
| real30-A-matched | return-cut | 54 | 291 | 42 | 208.6 | 210 | 219 |
| real30-A-matched | second-close | 47 | 316 | 48 | 35.2 | 58 | 0 |
| real30-A-matched | wide-return | 51 | 322 | 48 | 35.3 | 24 | 2 |
| real30-B | first-close | 58 | 262 | 48 | 35.8 | 19 | 2 |
| real30-B | return-cut | 58 | 252 | 37 | 457.1 | 242 | 235 |
| real30-B | second-close | 57 | 247 | 48 | 35.9 | 24 | 1 |
| real30-B | wide-return | 59 | 285 | 48 | 35.5 | 28 | 1 |
| realunlimited-A | first-close | 47 | 288 | 70 | 28.7 | 103 | 1 |
| realunlimited-A | return-cut | 46 | 311 | 51 | 405.1 | 227 | 276 |
| realunlimited-A | second-close | 46 | 309 | 52 | 36.6 | 115 | 2 |
| realunlimited-A | wide-return | 44 | 328 | 64 | 41.3 | 35 | 8 |
| realunlimited-B | first-close | 45 | 239 | 71 | 37.7 | 81 | 2 |
| realunlimited-B | return-cut | 50 | 233 | 22 | 341.1 | 132 | 237 |
| realunlimited-B | second-close | 42 | 271 | 66 | 31.9 | 1 | 1 |
| realunlimited-B | wide-return | 45 | 258 | 89 | 20.5 | 22 | 0 |

</details>

## Picture checks

The native program pictures showed animated emotes, readable names and bubbles, contact shadows, street umbrellas, uniformed staff and the cpMOP janitor in both arms. With the normal camera at 2.6×, both arms showed up to two umbrellas, four visible staff and a visible janitor during the sampled sequence. Individual emote sprite styles advanced at both framings. In a default-arm sample, four emotes advanced wide and seven close. The painted-arm samples recorded eight wide and seven close. Actual crowd membership and conversation changed between native runs.

The depth check sampled overlapping walker bounds and nontransparent prop pixels, recorded the prop image and compared the two scene elements' depth. Each arm yielded both front and behind examples for ordinary props, the front glass and the marquee canopy at wide and close. All 13 filter settings produced program pictures in both arms and both framings. The standard fly-through advanced in both and reached the auditorium. The same auditorium source showed seated audiences and both light fades. [Native depth crops](NOTES-A23-evidence/depth-crops.jpg) · [All 52 filter captures in one contact sheet](NOTES-A23-evidence/cinema-filters.jpg) · [Auditorium control pictures](NOTES-A23-evidence/auditorium-control.jpg)

Black Hole Matinee preserved its per-walker scale in both transform forms. In consecutive program shots, A reached `scale(0.476)` and B reached `scale(0.416)`. A separate picture pass held the camera at exactly 1× and 2.6× while the real event continued, and photographed the janitor, uniform and umbrella at 2.6×. This camera override was confined to the detail captures. [Walker and event details](NOTES-A23-evidence/walker-details.jpg) · [Picture observations](NOTES-A23-evidence/picture-observations.json) · [Detail capture scales](NOTES-A23-evidence/detail-observations.json)

![Program pictures of both arms at wide, close, during Black Hole and in the native fly-through](NOTES-A23-evidence/program-pictures.jpg)

### Frozen source and program output

For each starting arm, a real wide pose and a real 2.6× pose were captured in A–B–B–A order. The harness paused page animation callbacks, CSS animations, video and virtual time. It held every decoded walker image it could access (44–57 images per pose, zero failures). The repeated A and B controls catch intrinsic CSS image animation and other movement that can continue between captures. A pixel qualified when both within-arm repeats agreed to within two levels per color channel, and both A/B comparisons differed by more than eight levels in at least one channel.

| Starting pose | Native surface | Wide changed / repeat-stable pixels | 2.6× changed / repeat-stable pixels |
|---|---|---:|---:|
| Default A | 2560×1440 CEF | 4,767 / 3,643,568 | 978 / 3,571,195 |
| Default A | 1920×1080 OBS | 1,761 / 2,048,017 | 342 / 2,006,763 |
| Painted B | 2560×1440 CEF | 4,386 / 3,671,657 | 544 / 3,577,635 |
| Painted B | 1920×1080 OBS | 1,292 / 2,065,022 | 123 / 1,991,388 |

At stream size the repeat-stable differences were visible on close inspection as faint edge changes around sprites, text and overlapping artwork. I saw no displaced walker, lost shadow, missing scale or reversed depth order in the program pictures. In the native wide crop, the same emote changes from pink to purple to green to yellow across A–B–B–A. The color change continues within both controls and is excluded wherever it fails repeat stability. [Four native repeat crops](NOTES-A23-evidence/program-wide-repeats.png) · [Native 2560×1440 source crops](NOTES-A23-evidence/frozen-crops.png) · [1080p pixel counts](NOTES-A23-evidence/program-frozen-counts.json)

![Native 1080p program crops at wide and close, with the repeat-stable difference amplified four times](NOTES-A23-evidence/program-frozen-crops.png)

## CPU, GPU and memory

During recorded 30 fps lobby zoom-ins, the CEF GPU process averaged 42.8% of one logical CPU in A and 47.3% in B. RTX 3D usage was 11.2% and 12.1%. Dedicated allocation was 3,191 and 3,340 MiB, with 1,670 and 1,707 MiB locally resident. During uncapped zoom-ins, B reduced measured 3D activity from 32.0% to 16.2% and still delivered fewer frames. On the uncapped fly-through, B reduced dedicated allocation from 3,262 to 3,099 MiB and local residency from 1,873 to 1,751 MiB while taking 16.0 seconds longer on average to reach the cut. For this decision, frame delivery during motion matters more than a lower utilization reading on its own.

The per-process CSV includes OBS, individual CEF renderers, the CEF GPU and utility processes, VLC and the isolated chat browser. GPU utilization and memory are sampled estimates. The 60 fps and quiet uncapped moment groups had complete CEF GPU-process sample coverage. Recording coverage varied with the Windows counter refresh, down to 25% of a 30 fps moment group and 24% of an uncapped group. The original 30 fps A settled-wide windows all fell between resource samples. That single resource row uses a separately labeled 6.5-second settled window from the matched 30 fps recording, with full counter coverage. The per-visit CSV retains the missing intervals. Physical residency sampling started partway through the quiet 30 fps leg. Dedicated allocation and local residency are distinct counters.

One CPU-side trace summary overlapped part of the additional uncapped quartet. The original eight recording visits independently showed the same direction for pooled zoom and fly-through FPS. There was no concurrent Blender or other reserved GPU job.

[Per-PID resource measurements and coverage](NOTES-A23-evidence/processes.csv.gz) · [Per-visit callback intervals, OBS counters, traces and recording checks](NOTES-A23-evidence/measurements.json.gz) · [Reproduction tools](tools/lobby-walker-rig/README.md)

## What ran

The test used portable OBS **32.2.2** on the RTX 3050. A fresh copy of the portable OwnerCopy2 collection loaded the 2560×1440 QA lobby and auditorium in each arm. A used the default walker transform. B added `wwc=0&w2d=1`, removing the walker’s transform/opacity hint and changing its translation from 3D to 2D. Each visit checked the computed hint, the actual inline transform and the NVIDIA renderer. The auditorium used the same page in both arms. The tested lobby and auditorium SHA-256 hashes were `88d1a0eeeb6faf83ca6024c88f3b6f4008d512b6c44551f7e2e804603f5d4d16` and `df76c648809319f293929eb72ef5c386cc57b22ea73a13a9a93a78caf67c5f85`. The [candidate commit](https://github.com/reothrowaway/dinkdonk-cinema/commit/88befffa) and the [brief commit](https://github.com/reothrowaway/dinkdonk-cinema/commit/1b8ae291) contain identical room pages.

Each quartet restarted portable OBS in A–B–B–A order. Both rooms used the isolated DGG relay and `everyone=1`. Every visit counted fresh DGG messages, read the lobby roster, and sampled the rendered walker count. Each visit measured the auditorium at rest, two zoom cycles, lights down with a close-up and lights up returning to wide. It then measured the cut back to the lobby, a settled wide shot, four complete wide–2.6×–wide cycles following real chatters, a settled close-up, and the full fly-through to the native OBS auditorium cut. A camera move counts when its scale reaches 2.595 or 1.005 on the appropriate leg.

The CEF frame count is the active source page’s `requestAnimationFrame` callbacks. The median, p95 and longest interval use consecutive callbacks inside the same marked window. FPS divides callbacks by the full window duration, including time spent waiting for the first callback. OBS render totals, render skips and output skips come separately from before/after `GetStats` counters. Uncapped visits requested a 1,000 fps off-screen browser and disabled CEF frame limiting and GPU vsync. OBS kept its configured output rate. The 60 fps leg used OBS-synced browser sources.

The QA server, real-chat relay, film bridge, OBS control connection and CEF debugger each bound to 127.0.0.1. The stock OBS websocket in this version listens on the wildcard address. To keep the job’s loopback requirement, the disposable collections loaded a Python script that accepts authenticated local QA requests and calls the same native OBS request handlers. The original film bridge issued its normal requests, including the batch that prewarms the auditorium. The native OBS and CEF binaries and the Windows firewall rules stayed at their installed versions. Two existing inbound block rules covered the portable executable on the active network profile. [OBS websocket listener implementation](https://github.com/obsproject/obs-websocket/blob/5.6.3/src/websocketserver/WebSocketServer.cpp) · [OBS local request API](https://github.com/obsproject/obs-websocket/blob/5.6.3/lib/obs-websocket-api.h)

The resource tables average samples overlapping each moment. CPU percent uses one logical processor as 100%. GPU 3D and dedicated allocations are Windows counters for the NVIDIA adapter. The CSV includes per-PID samples summarized by visit and moment, the sample coverage and available local-resident memory measurements. The first eight quiet 30 fps visits used the job 22 sampler, which acquired four observations at a time with gaps between groups. The remaining quiet visits sampled continuously about once per second. During recording, the bounded sampler refreshed counter membership periodically. The final two added timing visits and the matched default trace used continuous counters after verifying VLC decoding. The quiet 30 fps resource estimates cover 50–84% of their marked windows, depending on arm and moment. Source frames and OBS skip counters cover the full windows.

The OBS canvas was 2560×1440 with a 1920×1080 output. Recording used the owner's NVENC H.264 recording settings in the disposable profiles, a shared-texture Game Capture of 3840×2160 HEVC Main 10 playback in VLC, and an isolated Edge instance on DGG chat. VLC's own playback log identified D3D11VA on the RTX 3050. A preflight required two positive decode readings for the VLC PID on that adapter. Most recording visits reacquired the Windows GPU counter instances every 18 observations. Each recording had to show its own positive decoder readings, an NVENC start, a successful shared-texture hook and moving film inside the projected aperture. The first recording probe had moving film but lacked usable VLC decoder counters. Its recording was measured, deleted and excluded, and the full ABBA series restarted.

## Walker counts and paired results

DOM counts include staff and the janitor. The first count is taken as the pages populate. The comparison uses the median DOM count across the measured lobby windows. The room roster counts registered chatters.

| Leg | Median DOM A / B | Median registered, start A / B | Adjacent pairs over 15% | Matched pairs |
|---|---:|---:|---:|---:|
| 30 | 49.75 / 47.5 | 43.5 / 38.5 | 0 / 8 | 8 |
| 60 | 48 / 47.25 | 41 / 42 | 0 / 4 | 4 |
| unlimited | 48.25 / 47 | 42.5 / 41 | 0 / 8 | 8 |
| real30 | 50 / 50.75 | 45 / 44.5 | 1 / 4 | 4 |
| realunlimited | 47.25 / 46 | 45 / 43 | 2 / 6 | 5 |

All visits remain in the main timing tables. The comparison by walker count pairs each visit at most once within its leg, using a maximum 15% DOM count difference relative to A. It maximizes the number of pairs, then favors closer counts and closer run order.

<details><summary>Matched visits and sensitivity by moment</summary>

| Leg | Lobby moment | Pairs | Median B fps change (pair range) | Pairs with higher B fps | Median difference in longest interval (B minus A) |
|---|---|---:|---:|---:|---:|
| 30 | settled | 8 | -0.0% (-1.1 to +0.1%) | 2 | +0.1 ms |
| 30 | zoom-in | 8 | +0.1% (-0.1 to +0.4%) | 4 | +0.8 ms |
| 30 | zoom-out | 8 | -0.0% (-0.2 to +0.4%) | 4 | +2.5 ms |
| 30 | close-settled | 8 | +0.0% (-0.1 to +0.1%) | 5 | -0.4 ms |
| 30 | return-cut | 8 | +3.3% (-8.3 to +9.6%) | 6 | -29.9 ms |
| 30 | fly-through | 8 | -0.1% (-0.4 to +0.5%) | 3 | +1.7 ms |
| 60 | settled | 4 | -0.1% (-0.3 to -0.0%) | 0 | +3.0 ms |
| 60 | zoom-in | 4 | +0.1% (-0.0 to +0.5%) | 3 | -3.4 ms |
| 60 | zoom-out | 4 | -0.0% (-0.2 to +0.5%) | 2 | +5.6 ms |
| 60 | close-settled | 4 | +0.0% (+0.0 to +0.0%) | 4 | +0.2 ms |
| 60 | return-cut | 4 | -9.4% (-31.0 to +38.4%) | 1 | +31.9 ms |
| 60 | fly-through | 4 | -0.1% (-0.6 to -0.0%) | 0 | +3.3 ms |
| unlimited | settled | 8 | +10.6% (-27.8 to +31.8%) | 5 | -2.6 ms |
| unlimited | zoom-in | 8 | -7.9% (-15.8 to +43.6%) | 3 | +4.5 ms |
| unlimited | zoom-out | 8 | +0.1% (-20.6 to +65.1%) | 4 | +7.7 ms |
| unlimited | close-settled | 8 | -3.5% (-23.5 to +50.0%) | 3 | +0.3 ms |
| unlimited | return-cut | 8 | -16.4% (-61.2 to +89.8%) | 3 | -11.1 ms |
| unlimited | fly-through | 8 | -22.3% (-37.3 to +26.1%) | 2 | -99.2 ms |
| real30 | settled | 4 | -1.5% (-2.9 to -0.1%) | 0 | +45.6 ms |
| real30 | zoom-in | 4 | +0.1% (-0.0 to +0.3%) | 3 | -17.8 ms |
| real30 | zoom-out | 4 | -0.1% (-0.3 to +0.0%) | 1 | +0.9 ms |
| real30 | close-settled | 4 | -0.0% (-0.0 to +0.3%) | 1 | +1.1 ms |
| real30 | return-cut | 4 | -1.1% (-32.4 to +5.1%) | 2 | +66.2 ms |
| real30 | fly-through | 4 | -0.1% (-0.5 to +0.2%) | 1 | +17.3 ms |
| realunlimited | settled | 5 | -14.6% (-41.1 to +46.3%) | 2 | -22.0 ms |
| realunlimited | zoom-in | 5 | -19.9% (-24.8 to +2.0%) | 1 | -6.3 ms |
| realunlimited | zoom-out | 5 | -22.8% (-24.9 to -2.0%) | 0 | +19.0 ms |
| realunlimited | close-settled | 5 | -1.0% (-14.2 to +17.7%) | 2 | -1.2 ms |
| realunlimited | return-cut | 5 | -13.3% (-27.2 to +9.7%) | 1 | -22.2 ms |
| realunlimited | fly-through | 5 | -41.2% (-55.5 to +5.7%) | 1 | -96.5 ms |

</details>

<details><summary>Counts for every visit</summary>

| Visit | DOM at start / end | Median DOM in lobby windows (range) | Roster at start / end | Fresh messages received |
|---|---:|---:|---:|---:|
| 30-01-A | 6 / 48 | 54 (48–59) | 45 / 39 | 222 |
| 30-02-B | 6 / 45 | 52.5 (45–54) | 41 / 37 | 185 |
| 30-03-B | 6 / 48 | 52.5 (44–54) | 41 / 40 | 183 |
| 30-04-A | 6 / 46 | 60 (46–62) | 47 / 39 | 246 |
| 30-05-A | 6 / 45 | 49.5 (45–52) | 42 / 38 | 159 |
| 30-06-B | 6 / 47 | 47 (43–50) | 38 / 40 | 124 |
| 30-07-B | 6 / 47 | 48 (45–49) | 43 / 40 | 115 |
| 30-08-A | 6 / 45 | 52 (45–53) | 46 / 40 | 130 |
| 30-09-A | 51 / 47 | 50 (46–53) | 45 / 40 | 106 |
| 30-10-B | 45 / 41 | 46 (41–47) | 39 / 35 | 89 |
| 30-11-B | 42 / 43 | 45.5 (40–48) | 36 / 36 | 134 |
| 30-12-A | 46 / 41 | 48.5 (41–51) | 40 / 34 | 149 |
| 30-13-A | 42 / 44 | 47 (43–50) | 36 / 36 | 117 |
| 30-14-B | 43 / 43 | 47 (43–49) | 37 / 36 | 84 |
| 30-15-B | 43 / 46 | 48 (43–49) | 38 / 39 | 89 |
| 30-16-A | 48 / 40 | 47 (40–47) | 41 / 33 | 66 |
| 60-01-A | 48 / 49 | 55 (48–58) | 42 / 42 | 471 |
| 60-02-B | 59 / 38 | 52.5 (38–63) | 51 / 31 | 301 |
| 60-03-B | 48 / 45 | 47.5 (44–52) | 42 / 37 | 190 |
| 60-04-A | 48 / 42 | 47.5 (41–53) | 42 / 35 | 158 |
| 60-05-A | 44 / 45 | 48.5 (42–51) | 38 / 38 | 153 |
| 60-06-B | 48 / 45 | 45.5 (42–50) | 42 / 39 | 99 |
| 60-07-B | 44 / 42 | 47 (42–52) | 38 / 36 | 136 |
| 60-08-A | 46 / 38 | 44.5 (38–46) | 40 / 32 | 112 |
| unlimited-01-A | 40 / 40 | 45 (40–47) | 35 / 35 | 105 |
| unlimited-02-B | 43 / 38 | 43 (38–47) | 39 / 34 | 101 |
| unlimited-03-B | 42 / 35 | 47 (35–50) | 41 / 29 | 115 |
| unlimited-04-A | 39 / 37 | 48 (37–49) | 31 / 29 | 143 |
| unlimited-05-A | 43 / 42 | 47 (41–49) | 38 / 34 | 198 |
| unlimited-06-B | 44 / 45 | 48 (45–49) | 38 / 38 | 215 |
| unlimited-07-B | 47 / 46 | 46.5 (38–51) | 41 / 39 | 162 |
| unlimited-08-A | 50 / 48 | 51.5 (46–54) | 44 / 42 | 173 |
| unlimited-09-A | 48 / 35 | 51.5 (35–55) | 44 / 29 | 151 |
| unlimited-10-B | 46 / 44 | 45 (32–53) | 42 / 38 | 161 |
| unlimited-11-B | 46 / 49 | 47 (45–49) | 41 / 40 | 221 |
| unlimited-12-A | 48 / 47 | 48.5 (40–56) | 43 / 40 | 207 |
| unlimited-13-A | 53 / 35 | 52 (35–61) | 46 / 27 | 243 |
| unlimited-14-B | 40 / 47 | 50.5 (46–53) | 33 / 39 | 268 |
| unlimited-15-B | 57 / 44 | 50.5 (44–63) | 50 / 35 | 280 |
| unlimited-16-A | 47 / 46 | 46 (45–51) | 42 / 39 | 344 |
| real30-01-A | 60 / 40 | 58.5 (37–62) | 55 / 33 | 118 |
| real30-02-B | 42 / 43 | 44 (40–46) | 39 / 40 | 91 |
| real30-03-B | 50 / 47 | 51 (44–58) | 47 / 42 | 257 |
| real30-04-A | 50 / 48 | 51 (47–56) | 46 / 42 | 261 |
| real30-05-A | 46 / 49 | 49 (42–52) | 43 / 43 | 249 |
| real30-06-B | 50 / 45 | 54 (41–57) | 45 / 40 | 171 |
| real30-07-B | 49 / 45 | 50.5 (40–57) | 44 / 39 | 251 |
| real30-08-A | 48 / 47 | 47.5 (45–51) | 44 / 41 | 282 |
| realunlimited-01-A | 55 / 46 | 59 (46–61) | 49 / 40 | 283 |
| realunlimited-02-B | 47 / 46 | 50 (42–56) | 43 / 41 | 355 |
| realunlimited-03-B | 46 / 48 | 48 (39–51) | 43 / 43 | 275 |
| realunlimited-04-A | 49 / 44 | 45 (42–50) | 45 / 40 | 220 |
| realunlimited-05-A | 50 / 47 | 47 (36–55) | 45 / 41 | 264 |
| realunlimited-06-B | 47 / 46 | 43.5 (41–51) | 42 / 40 | 342 |
| realunlimited-07-B | 49 / 46 | 44 (40–51) | 43 / 40 | 214 |
| realunlimited-08-A | 45 / 38 | 43 (36–51) | 41 / 33 | 183 |
| realunlimited-09-A | 59 / 49 | 57 (42–61) | 55 / 43 | 244 |
| realunlimited-10-B | 52 / 46 | 50 (42–59) | 47 / 39 | 322 |
| realunlimited-11-B | 49 / 38 | 39.5 (33–55) | 44 / 33 | 247 |
| realunlimited-12-A | 45 / 47 | 47.5 (42–51) | 41 / 41 | 323 |

</details>

## Timing and resource tables

The left value is A, the current layered walker. The right value is B, the painted walker. Quiet visits had no recording output. The underlying numeric file includes the OBS output totals for the recording visits.

### Quiet 30 fps

| Moment | CEF frames A / B | fps A / B | A median / p95 / max (ms) | B median / p95 / max (ms) | OBS render total A / B | OBS render skips A / B | Output skips A / B |
|---|---:|---:|---:|---:|---:|---:|---:|
| All measured windows | 35,508 / 35,594 | 29.9 / 29.9 | 33.3 / 35.0 / 378.6 | 33.3 / 35.0 / 315.3 | 71,240 / 71,389 | 0 / 0 | 0 / 0 |
| auditorium settled | 552 / 554 | 30.0 / 30.1 | 33.4 / 34.9 / 38.8 | 33.3 / 34.5 / 42.4 | 1,105 / 1,104 | 0 / 0 | 0 / 0 |
| auditorium zoom in | 2,896 / 2,899 | 30.0 / 30.0 | 33.3 / 34.6 / 36.5 | 33.3 / 34.6 / 41.4 | 5,800 / 5,798 | 0 / 0 | 0 / 0 |
| auditorium zoom out | 2,899 / 2,897 | 30.0 / 30.0 | 33.3 / 34.6 / 89.6 | 33.3 / 34.6 / 85.7 | 5,799 / 5,799 | 0 / 0 | 0 / 0 |
| auditorium fade-down-zoom | 1,488 / 1,487 | 30.0 / 30.0 | 33.3 / 35.1 / 58.5 | 33.3 / 35.3 / 68.7 | 2,978 / 2,976 | 0 / 0 | 0 / 0 |
| auditorium fade-up-wide | 1,488 / 1,488 | 30.0 / 30.0 | 33.4 / 35.4 / 41.3 | 33.4 / 35.3 / 39.4 | 2,977 / 2,976 | 0 / 0 | 0 / 0 |
| lobby return-cut | 361 / 370 | 25.0 / 25.7 | 33.3 / 51.9 / 378.6 | 33.4 / 39.9 / 315.3 | 867 / 865 | 0 / 0 | 0 / 0 |
| lobby settled | 553 / 552 | 30.0 / 30.0 | 33.4 / 35.3 / 38.4 | 33.3 / 35.2 / 39.0 | 1,105 / 1,105 | 0 / 0 | 0 / 0 |
| lobby zoom in | 5,802 / 5,807 | 30.0 / 30.0 | 33.3 / 35.2 / 65.3 | 33.3 / 35.1 / 88.6 | 11,620 / 11,620 | 0 / 0 | 0 / 0 |
| lobby close-settled | 552 / 552 | 30.0 / 30.0 | 33.3 / 35.2 / 37.3 | 33.4 / 35.4 / 40.3 | 1,105 / 1,107 | 0 / 0 | 0 / 0 |
| lobby zoom out | 5,750 / 5,807 | 30.0 / 30.0 | 33.3 / 35.2 / 77.6 | 33.3 / 35.1 / 78.6 | 11,516 / 11,627 | 0 / 0 | 0 / 0 |
| lobby fly-through | 13,167 / 13,181 | 30.0 / 29.9 | 33.3 / 34.9 / 116.7 | 33.3 / 34.9 / 82.7 | 26,368 / 26,412 | 0 / 0 | 0 / 0 |

<details><summary>Process averages by moment</summary>

Each cell gives CPU percent of one logical processor, GPU 3D percent, and dedicated GPU allocation in MiB. An em dash marks an unavailable counter. Renderer rows sum the CEF renderers. The CSV gives each process separately, including utility processes and the chat browser.

| Moment | Process | A CPU / 3D / MiB | B CPU / 3D / MiB |
|---|---|---:|---:|
| All measured windows | obs64.exe | 16.0 / 14.7 / 382.6 | 16.0 / 11.6 / 389.9 |
| All measured windows | gpu-process | 31.4 / 14.9 / 2989.9 | 33.7 / 14.3 / 3052.8 |
| All measured windows | renderer | 40.4 / 0.0 / — | 39.6 / 0.0 / — |
| auditorium settled | obs64.exe | 16.3 / 21.0 / 344.0 | 13.5 / 11.6 / 341.7 |
| auditorium settled | gpu-process | 27.6 / 14.7 / 3079.0 | 22.4 / 12.2 / 3059.1 |
| auditorium settled | renderer | 29.5 / 0.0 / — | 25.8 / 0.0 / — |
| auditorium zoom in | obs64.exe | 15.2 / 23.7 / 341.2 | 16.4 / 10.7 / 340.6 |
| auditorium zoom in | gpu-process | 11.7 / 10.0 / 2648.9 | 12.6 / 8.5 / 2589.8 |
| auditorium zoom in | renderer | 16.6 / 0.0 / — | 15.3 / 0.0 / — |
| auditorium zoom out | obs64.exe | 17.0 / 23.1 / 342.7 | 15.6 / 10.1 / 341.1 |
| auditorium zoom out | gpu-process | 12.8 / 10.0 / 2501.2 | 12.1 / 8.5 / 2481.3 |
| auditorium zoom out | renderer | 15.9 / 0.0 / — | 15.0 / 0.0 / — |
| auditorium fade-down-zoom | obs64.exe | 15.3 / 21.9 / 344.2 | 15.3 / 9.5 / 345.0 |
| auditorium fade-down-zoom | gpu-process | 11.7 / 9.0 / 2352.8 | 10.7 / 7.5 / 2288.1 |
| auditorium fade-down-zoom | renderer | 30.8 / 0.0 / — | 31.2 / 0.0 / — |
| auditorium fade-up-wide | obs64.exe | 15.1 / 22.6 / 344.5 | 17.1 / 10.9 / 341.4 |
| auditorium fade-up-wide | gpu-process | 14.7 / 9.4 / 2422.5 | 13.7 / 8.3 / 2337.2 |
| auditorium fade-up-wide | renderer | 36.0 / 0.0 / — | 31.3 / 0.0 / — |
| lobby return-cut | obs64.exe | 19.4 / 8.3 / 356.2 | 19.4 / 7.4 / 347.3 |
| lobby return-cut | gpu-process | 72.3 / 20.8 / 3152.3 | 72.0 / 20.0 / 3134.8 |
| lobby return-cut | renderer | 89.7 / 0.0 / — | 91.9 / 0.0 / — |
| lobby settled | obs64.exe | 14.6 / 9.2 / 353.0 | 16.6 / 14.2 / 339.3 |
| lobby settled | gpu-process | 44.8 / 12.4 / 2979.1 | 48.6 / 13.3 / 2908.0 |
| lobby settled | renderer | 48.0 / 0.0 / — | 43.9 / 0.0 / — |
| lobby zoom in | obs64.exe | 15.3 / 11.5 / 387.6 | 15.2 / 16.1 / 381.5 |
| lobby zoom in | gpu-process | 35.0 / 12.3 / 2938.9 | 40.1 / 13.5 / 3122.4 |
| lobby zoom in | renderer | 40.1 / 0.0 / — | 40.4 / 0.0 / — |
| lobby close-settled | obs64.exe | 13.9 / 14.3 / 361.0 | 15.3 / 17.3 / 352.5 |
| lobby close-settled | gpu-process | 32.3 / 12.2 / 2896.2 | 38.9 / 12.5 / 3180.2 |
| lobby close-settled | renderer | 35.0 / 0.0 / — | 36.1 / 0.0 / — |
| lobby zoom out | obs64.exe | 15.7 / 10.9 / 390.4 | 15.4 / 16.2 / 390.8 |
| lobby zoom out | gpu-process | 42.5 / 13.5 / 2991.7 | 44.0 / 13.7 / 3178.0 |
| lobby zoom out | renderer | 43.2 / 0.0 / — | 42.8 / 0.0 / — |
| lobby fly-through | obs64.exe | 16.7 / 12.3 / 408.2 | 16.6 / 8.0 / 433.0 |
| lobby fly-through | gpu-process | 35.9 / 20.1 / 3329.7 | 39.1 / 18.9 / 3366.4 |
| lobby fly-through | renderer | 50.6 / 0.0 / — | 49.7 / 0.0 / — |

</details>


### Quiet synced 60 fps

| Moment | CEF frames A / B | fps A / B | A median / p95 / max (ms) | B median / p95 / max (ms) | OBS render total A / B | OBS render skips A / B | Output skips A / B |
|---|---:|---:|---:|---:|---:|---:|---:|
| All measured windows | 35,435 / 35,388 | 59.7 / 59.6 | 16.7 / 19.2 / 307.5 | 16.7 / 18.8 / 337.8 | 35,638 / 35,618 | 0 / 0 | 0 / 0 |
| auditorium settled | 537 / 540 | 58.3 / 58.7 | 16.7 / 18.1 / 61.9 | 16.7 / 18.1 / 60.7 | 553 / 553 | 0 / 0 | 0 / 0 |
| auditorium zoom in | 2,895 / 2,893 | 59.9 / 59.9 | 16.7 / 17.8 / 69.2 | 16.6 / 17.8 / 74.0 | 2,899 / 2,900 | 0 / 0 | 0 / 0 |
| auditorium zoom out | 2,897 / 2,899 | 60.0 / 60.0 | 16.7 / 17.9 / 19.1 | 16.7 / 17.8 / 19.5 | 2,897 / 2,897 | 0 / 0 | 0 / 0 |
| auditorium fade-down-zoom | 1,489 / 1,488 | 60.0 / 60.0 | 16.6 / 18.3 / 24.6 | 16.6 / 18.0 / 23.5 | 1,488 / 1,489 | 0 / 0 | 0 / 0 |
| auditorium fade-up-wide | 1,488 / 1,488 | 60.0 / 60.0 | 16.7 / 18.1 / 22.8 | 16.7 / 18.3 / 22.2 | 1,488 / 1,489 | 0 / 0 | 0 / 0 |
| lobby return-cut | 320 / 301 | 44.4 / 41.6 | 16.9 / 32.2 / 307.5 | 17.6 / 36.3 / 337.8 | 434 / 433 | 0 / 0 | 0 / 0 |
| lobby settled | 552 / 552 | 60.0 / 59.9 | 16.6 / 21.7 / 24.3 | 16.6 / 21.5 / 29.4 | 554 / 555 | 0 / 0 | 0 / 0 |
| lobby zoom in | 5,794 / 5,797 | 59.7 / 59.8 | 16.7 / 20.1 / 85.8 | 16.7 / 18.8 / 73.9 | 5,822 / 5,814 | 0 / 0 | 0 / 0 |
| lobby close-settled | 552 / 552 | 60.0 / 60.0 | 16.7 / 18.2 / 19.6 | 16.7 / 17.9 / 19.3 | 552 / 552 | 0 / 0 | 0 / 0 |
| lobby zoom out | 5,804 / 5,799 | 59.9 / 59.9 | 16.7 / 20.0 / 35.8 | 16.7 / 18.3 / 35.7 | 5,820 / 5,805 | 0 / 0 | 0 / 0 |
| lobby fly-through | 13,107 / 13,079 | 59.9 / 59.8 | 16.7 / 19.2 / 55.4 | 16.7 / 19.0 / 50.3 | 13,131 / 13,131 | 0 / 0 | 0 / 0 |

<details><summary>Process averages by moment</summary>

Each cell gives CPU percent of one logical processor, GPU 3D percent, and dedicated GPU allocation in MiB. An em dash marks an unavailable counter. Renderer rows sum the CEF renderers. The CSV gives each process separately, including utility processes and the chat browser.

| Moment | Process | A CPU / 3D / MiB | B CPU / 3D / MiB |
|---|---|---:|---:|
| All measured windows | obs64.exe | 18.5 / 11.1 / 1640.7 | 17.6 / 12.7 / 4437.4 |
| All measured windows | gpu-process | 57.1 / 29.1 / 3007.2 | 61.5 / 29.8 / 3066.5 |
| All measured windows | renderer | 73.9 / 0.0 / — | 74.6 / 0.0 / — |
| auditorium settled | obs64.exe | 18.7 / 11.9 / 925.9 | 16.9 / 13.7 / 1088.5 |
| auditorium settled | gpu-process | 51.6 / 28.7 / 3017.5 | 54.7 / 28.3 / 3027.3 |
| auditorium settled | renderer | 56.2 / 0.0 / — | 53.0 / 0.0 / — |
| auditorium zoom in | obs64.exe | 17.2 / 15.5 / 924.5 | 17.2 / 17.3 / 1251.0 |
| auditorium zoom in | gpu-process | 22.9 / 21.4 / 2645.9 | 18.8 / 21.2 / 2646.5 |
| auditorium zoom in | renderer | 28.5 / 0.0 / — | 26.7 / 0.0 / — |
| auditorium zoom out | obs64.exe | 18.4 / 15.3 / 924.6 | 17.2 / 17.3 / 1402.6 |
| auditorium zoom out | gpu-process | 20.8 / 22.5 / 2574.4 | 17.5 / 22.0 / 2554.5 |
| auditorium zoom out | renderer | 25.7 / 0.0 / — | 22.4 / 0.0 / — |
| auditorium fade-down-zoom | obs64.exe | 17.5 / 14.7 / 926.6 | 16.7 / 17.1 / 1799.6 |
| auditorium fade-down-zoom | gpu-process | 19.9 / 21.8 / 2353.1 | 22.4 / 21.9 / 2370.2 |
| auditorium fade-down-zoom | renderer | 53.0 / 0.0 / — | 50.5 / 0.0 / — |
| auditorium fade-up-wide | obs64.exe | 18.1 / 14.2 / 927.2 | 19.0 / 16.4 / 2196.8 |
| auditorium fade-up-wide | gpu-process | 23.8 / 21.8 / 2421.2 | 25.9 / 22.0 / 2457.0 |
| auditorium fade-up-wide | renderer | 52.9 / 0.0 / — | 62.4 / 0.0 / — |
| lobby return-cut | obs64.exe | 18.5 / 5.3 / 989.4 | 20.0 / 6.4 / 2452.8 |
| lobby return-cut | gpu-process | 119.1 / 40.5 / 3171.8 | 121.7 / 38.4 / 3198.2 |
| lobby return-cut | renderer | 150.0 / 0.0 / — | 150.1 / 0.0 / — |
| lobby settled | obs64.exe | 21.3 / 6.8 / 1132.1 | 16.4 / 10.7 / 2663.3 |
| lobby settled | gpu-process | 84.9 / 27.4 / 2974.0 | 95.2 / 28.5 / 3026.2 |
| lobby settled | renderer | 81.3 / 0.0 / — | 86.3 / 0.0 / — |
| lobby zoom in | obs64.exe | 18.2 / 11.5 / 1264.4 | 16.8 / 12.7 / 3864.9 |
| lobby zoom in | gpu-process | 68.7 / 24.2 / 3052.1 | 76.2 / 26.8 / 3210.6 |
| lobby zoom in | renderer | 77.8 / 0.0 / — | 78.9 / 0.0 / — |
| lobby close-settled | obs64.exe | 16.9 / 14.8 / 1223.1 | 14.8 / 16.7 / 3217.0 |
| lobby close-settled | gpu-process | 60.5 / 23.7 / 3031.0 | 63.1 / 29.0 / 3229.6 |
| lobby close-settled | renderer | 69.8 / 0.0 / — | 70.7 / 0.0 / — |
| lobby zoom out | obs64.exe | 17.5 / 9.9 / 1281.7 | 16.4 / 13.4 / 4225.9 |
| lobby zoom out | gpu-process | 81.5 / 26.1 / 3102.9 | 82.3 / 25.7 / 3249.4 |
| lobby zoom out | renderer | 79.6 / 0.0 / — | 77.4 / 0.0 / — |
| lobby fly-through | obs64.exe | 19.4 / 9.0 / 2535.1 | 18.7 / 9.4 / 7043.1 |
| lobby fly-through | gpu-process | 61.4 / 37.3 / 3255.4 | 70.1 / 38.3 / 3267.5 |
| lobby fly-through | renderer | 93.1 / 0.0 / — | 95.8 / 0.0 / — |

</details>


### Quiet uncapped

| Moment | CEF frames A / B | fps A / B | A median / p95 / max (ms) | B median / p95 / max (ms) | OBS render total A / B | OBS render skips A / B | Output skips A / B |
|---|---:|---:|---:|---:|---:|---:|---:|
| All measured windows | 244,198 / 234,738 | 163.3 / 152.4 | 4.4 / 18.3 / 565.2 | 4.1 / 22.6 / 571.5 | 89,785 / 92,434 | 0 / 0 | 0 / 0 |
| auditorium settled | 8,596 / 7,540 | 466.7 / 409.3 | 1.8 / 4.1 / 52.5 | 2.1 / 4.1 / 66.9 | 1,114 / 1,112 | 0 / 0 | 0 / 0 |
| auditorium zoom in | 40,578 / 39,678 | 405.8 / 395.0 | 2.2 / 3.7 / 521.6 | 2.3 / 3.9 / 571.5 | 6,004 / 6,032 | 0 / 0 | 0 / 0 |
| auditorium zoom out | 38,939 / 37,228 | 396.1 / 379.4 | 2.3 / 4.0 / 361.9 | 2.4 / 4.1 / 507.0 | 5,901 / 5,892 | 0 / 0 | 0 / 0 |
| auditorium fade-down-zoom | 13,816 / 14,949 | 278.4 / 301.3 | 3.3 / 6.5 / 18.2 | 3.0 / 6.1 / 18.8 | 2,978 / 2,978 | 0 / 0 | 0 / 0 |
| auditorium fade-up-wide | 14,670 / 14,796 | 295.6 / 298.2 | 3.0 / 6.0 / 100.4 | 3.0 / 5.9 / 246.3 | 2,980 / 2,980 | 0 / 0 | 0 / 0 |
| lobby return-cut | 1,196 / 1,087 | 82.9 / 75.1 | 7.9 / 18.5 / 565.2 | 8.0 / 27.9 / 440.0 | 867 / 867 | 0 / 0 | 0 / 0 |
| lobby settled | 2,917 / 3,017 | 158.1 / 163.7 | 5.9 / 9.2 / 92.9 | 5.6 / 9.9 / 84.0 | 1,109 / 1,107 | 0 / 0 | 0 / 0 |
| lobby zoom in | 32,984 / 33,075 | 168.7 / 169.2 | 5.5 / 9.6 / 78.0 | 5.3 / 10.2 / 84.3 | 11,743 / 11,742 | 0 / 0 | 0 / 0 |
| lobby close-settled | 3,436 / 3,506 | 186.4 / 190.3 | 5.2 / 7.9 / 15.3 | 5.1 / 7.6 / 125.5 | 1,107 / 1,107 | 0 / 0 | 0 / 0 |
| lobby zoom out | 31,455 / 33,054 | 161.1 / 169.2 | 5.8 / 10.1 / 89.4 | 5.4 / 10.0 / 73.9 | 11,731 / 11,734 | 0 / 0 | 0 / 0 |
| lobby fly-through | 55,611 / 46,808 | 75.4 / 59.9 | 9.8 / 32.0 / 371.8 | 13.9 / 37.2 / 295.6 | 44,251 / 46,883 | 0 / 0 | 0 / 0 |

<details><summary>Process averages by moment</summary>

Each cell gives CPU percent of one logical processor, GPU 3D percent, and dedicated GPU allocation in MiB. An em dash marks an unavailable counter. Renderer rows sum the CEF renderers. The CSV gives each process separately, including utility processes and the chat browser.

| Moment | Process | A CPU / 3D / MiB | B CPU / 3D / MiB |
|---|---|---:|---:|
| All measured windows | obs64.exe | 27.0 / 2.0 / 34574.7 | 26.2 / 2.7 / 27177.2 |
| All measured windows | gpu-process | 203.2 / 69.3 / 3140.5 | 200.8 / 119779050577.0 / 3181.9 |
| All measured windows | renderer | 223.1 / 0.0 / — | 213.4 / 0.0 / — |
| auditorium settled | obs64.exe | 24.0 / 1.9 / 2473.8 | 25.3 / 3.1 / 1761.9 |
| auditorium settled | gpu-process | 178.3 / 77.1 / 3071.8 | 168.3 / 67.6 / 3092.1 |
| auditorium settled | renderer | 203.8 / 0.0 / — | 192.5 / 0.0 / — |
| auditorium zoom in | obs64.exe | 32.8 / 0.5 / 3189.3 | 32.9 / 0.5 / 3806.3 |
| auditorium zoom in | gpu-process | 148.9 / 94.3 / 2738.9 | 132.3 / 94.4 / 2753.4 |
| auditorium zoom in | renderer | 141.0 / 0.0 / — | 141.0 / 0.0 / — |
| auditorium zoom out | obs64.exe | 32.8 / 0.5 / 4081.1 | 33.0 / 0.5 / 5351.8 |
| auditorium zoom out | gpu-process | 151.3 / 93.2 / 2656.4 | 136.2 / 93.9 / 2666.2 |
| auditorium zoom out | renderer | 141.8 / 0.0 / — | 144.0 / 0.0 / — |
| auditorium fade-down-zoom | obs64.exe | 31.5 / 1.2 / 8888.4 | 30.2 / 0.9 / 9750.6 |
| auditorium fade-down-zoom | gpu-process | 104.5 / 82.3 / 2444.2 | 87.4 / 87.2 / 2443.0 |
| auditorium fade-down-zoom | renderer | 137.8 / 0.0 / — | 140.3 / 0.0 / — |
| auditorium fade-up-wide | obs64.exe | 31.3 / 1.0 / 14543.7 | 28.8 / 0.9 / 13907.4 |
| auditorium fade-up-wide | gpu-process | 107.1 / 87.1 / 2509.1 | 101.2 / 88.7 / 2523.3 |
| auditorium fade-up-wide | renderer | 143.7 / 0.0 / — | 142.1 / 0.0 / — |
| lobby return-cut | obs64.exe | 26.8 / 6.2 / 16098.2 | 24.9 / 6.2 / 15299.7 |
| lobby return-cut | gpu-process | 204.4 / 31.0 / 3188.2 | 204.0 / 30.5 / 3170.9 |
| lobby return-cut | renderer | 289.4 / 0.0 / — | 272.0 / 0.0 / — |
| lobby settled | obs64.exe | 19.7 / 5.3 / 16115.5 | 18.2 / 5.2 / 15308.0 |
| lobby settled | gpu-process | 214.7 / 19.7 / 3120.8 | 217.9 / 15.1 / 3131.4 |
| lobby settled | renderer | 184.8 / 0.0 / — | 178.1 / 0.0 / — |
| lobby zoom in | obs64.exe | 21.2 / 3.3 / 24498.5 | 19.6 / 4.6 / 17254.5 |
| lobby zoom in | gpu-process | 217.1 / 45.8 / 3035.5 | 219.3 / 26.7 / 3220.4 |
| lobby zoom in | renderer | 191.9 / 0.0 / — | 182.6 / 0.0 / — |
| lobby close-settled | obs64.exe | 20.9 / 2.0 / 19443.7 | 21.3 / 3.2 / 16395.8 |
| lobby close-settled | gpu-process | 215.7 / 59.9 / 3057.1 | 217.0 / 41.4 / 3264.6 |
| lobby close-settled | renderer | 188.6 / 0.0 / — | 190.0 / 0.0 / — |
| lobby zoom out | obs64.exe | 20.1 / 4.1 / 26865.4 | 19.3 / 5.3 / 17933.4 |
| lobby zoom out | gpu-process | 220.0 / 34.3 / 3088.7 | 218.1 / 20.4 / 3244.1 |
| lobby zoom out | renderer | 187.9 / 0.0 / — | 183.4 / 0.0 / — |
| lobby fly-through | obs64.exe | 28.6 / 1.5 / 52689.4 | 27.7 / 2.3 / 41019.1 |
| lobby fly-through | gpu-process | 222.5 / 78.2 / 3393.8 | 222.2 / 236038718027.8 / 3366.9 |
| lobby fly-through | renderer | 274.7 / 0.0 / — | 256.6 / 0.0 / — |

</details>


### Recording and 4K playback at 30 fps

| Moment | CEF frames A / B | fps A / B | A median / p95 / max (ms) | B median / p95 / max (ms) | OBS render total A / B | OBS render skips A / B | Output skips A / B |
|---|---:|---:|---:|---:|---:|---:|---:|
| All measured windows | 17,794 / 17,763 | 29.9 / 29.8 | 33.3 / 35.2 / 328.3 | 33.3 / 35.2 / 394.5 | 35,721 / 35,722 | 0 / 0 | 0 / 0 |
| auditorium settled | 276 / 276 | 30.0 / 30.0 | 33.5 / 36.2 / 40.3 | 33.2 / 36.0 / 40.3 | 553 / 554 | 0 / 0 | 0 / 0 |
| auditorium zoom in | 1,452 / 1,450 | 30.0 / 30.0 | 33.3 / 34.9 / 43.7 | 33.3 / 34.9 / 41.1 | 2,903 / 2,904 | 0 / 0 | 0 / 0 |
| auditorium zoom out | 1,452 / 1,451 | 30.0 / 30.0 | 33.3 / 34.6 / 39.9 | 33.3 / 34.7 / 38.3 | 2,908 / 2,903 | 0 / 0 | 0 / 0 |
| auditorium fade-down-zoom | 745 / 744 | 30.0 / 30.0 | 33.3 / 36.1 / 43.6 | 33.3 / 36.4 / 43.7 | 1,488 / 1,489 | 0 / 0 | 0 / 0 |
| auditorium fade-up-wide | 744 / 744 | 30.0 / 30.0 | 33.3 / 36.0 / 39.6 | 33.3 / 36.0 / 45.7 | 1,488 / 1,488 | 0 / 0 | 0 / 0 |
| lobby return-cut | 172 / 159 | 23.8 / 22.0 | 33.3 / 59.9 / 328.3 | 33.6 / 106.1 / 394.5 | 432 / 433 | 0 / 0 | 0 / 0 |
| lobby settled | 276 / 272 | 30.0 / 29.5 | 33.4 / 34.9 / 37.3 | 33.4 / 35.6 / 97.7 | 552 / 555 | 0 / 0 | 0 / 0 |
| lobby zoom in | 2,905 / 2,910 | 30.0 / 30.0 | 33.3 / 35.1 / 95.3 | 33.3 / 35.0 / 101.4 | 5,818 / 5,825 | 0 / 0 | 0 / 0 |
| lobby close-settled | 276 / 276 | 30.0 / 30.0 | 33.3 / 35.4 / 37.4 | 33.3 / 35.3 / 37.2 | 554 / 553 | 0 / 0 | 0 / 0 |
| lobby zoom out | 2,914 / 2,907 | 30.0 / 30.0 | 33.3 / 35.0 / 41.0 | 33.3 / 35.0 / 61.7 | 5,830 / 5,824 | 0 / 0 | 0 / 0 |
| lobby fly-through | 6,582 / 6,574 | 29.9 / 29.9 | 33.3 / 35.2 / 75.9 | 33.3 / 35.1 / 101.1 | 13,195 / 13,194 | 0 / 0 | 0 / 0 |

<details><summary>Process averages by moment</summary>

Each cell gives CPU percent of one logical processor, GPU 3D percent, and dedicated GPU allocation in MiB. An em dash marks an unavailable counter. Renderer rows sum the CEF renderers. The CSV gives each process separately, including utility processes and the chat browser.

| Moment | Process | A CPU / 3D / MiB | B CPU / 3D / MiB |
|---|---|---:|---:|
| All measured windows | obs64.exe | 18.1 / 18.7 / 397.6 | 16.4 / 18.7 / 372.2 |
| All measured windows | gpu-process | 38.7 / 14.5 / 3141.3 | 43.1 / 14.4 / 3184.5 |
| All measured windows | renderer | 50.4 / 0.0 / — | 51.9 / 0.0 / — |
| All measured windows | vlc.exe | 13.1 / 0.2 / 774.6 | 13.4 / 0.2 / 774.5 |
| auditorium settled | obs64.exe | 18.0 / 11.1 / 399.7 | 15.2 / 13.5 / 390.6 |
| auditorium settled | gpu-process | 33.1 / 13.7 / 3211.1 | 26.5 / 12.0 / 3252.1 |
| auditorium settled | renderer | 48.5 / 0.0 / — | 47.4 / 0.0 / — |
| auditorium settled | vlc.exe | 15.0 / 0.4 / 784.4 | 14.5 / 0.4 / 784.2 |
| auditorium zoom in | obs64.exe | 21.6 / 11.9 / 397.6 | 15.3 / 14.6 / 386.6 |
| auditorium zoom in | gpu-process | 17.8 / 10.2 / 3039.4 | 15.1 / 9.7 / 3042.6 |
| auditorium zoom in | renderer | 34.2 / 0.0 / — | 29.5 / 0.0 / — |
| auditorium zoom in | vlc.exe | 15.6 / 0.4 / 784.4 | 11.0 / 0.4 / 784.2 |
| auditorium zoom out | obs64.exe | 20.0 / 16.0 / 400.1 | 15.4 / 14.0 / 388.5 |
| auditorium zoom out | gpu-process | 16.9 / 10.8 / 2739.3 | 14.3 / 10.1 / 2784.0 |
| auditorium zoom out | renderer | 23.0 / 0.0 / — | 22.0 / 0.0 / — |
| auditorium zoom out | vlc.exe | 14.1 / 0.4 / 784.4 | 12.4 / 0.4 / 784.2 |
| auditorium fade-down-zoom | obs64.exe | 17.0 / 17.6 / 403.7 | 14.9 / 10.8 / 388.9 |
| auditorium fade-down-zoom | gpu-process | 17.1 / 13.1 / 2887.4 | 18.9 / 12.0 / 2884.3 |
| auditorium fade-down-zoom | renderer | 40.0 / 0.0 / — | 45.0 / 0.0 / — |
| auditorium fade-down-zoom | vlc.exe | 11.7 / 0.4 / 784.4 | 11.8 / 0.4 / 784.2 |
| auditorium fade-up-wide | obs64.exe | 17.1 / 14.9 / 404.5 | 17.3 / 14.3 / 387.0 |
| auditorium fade-up-wide | gpu-process | 17.4 / 11.0 / 2720.7 | 19.3 / 11.3 / 2786.8 |
| auditorium fade-up-wide | renderer | 40.5 / 0.0 / — | 49.2 / 0.0 / — |
| auditorium fade-up-wide | vlc.exe | 13.4 / 0.4 / 784.4 | 13.2 / 0.4 / 784.2 |
| lobby return-cut | obs64.exe | 25.2 / 10.1 / 407.2 | 22.1 / 11.5 / 394.0 |
| lobby return-cut | gpu-process | 90.4 / 21.0 / 3401.3 | 100.2 / 21.1 / 3471.5 |
| lobby return-cut | renderer | 104.9 / 0.0 / — | 113.8 / 0.0 / — |
| lobby return-cut | vlc.exe | 13.2 / 0.4 / 784.4 | 14.0 / 0.4 / 784.2 |
| lobby settled | obs64.exe | 19.9 / 17.2 / 365.2 | 17.2 / 21.3 / 378.3 |
| lobby settled | gpu-process | 51.7 / 9.6 / 3179.3 | 72.3 / 14.3 / 3299.5 |
| lobby settled | renderer | 59.9 / 0.0 / — | 61.4 / 0.0 / — |
| lobby settled | vlc.exe | 12.4 / 0.1 / 769.8 | 13.9 / 0.1 / 769.8 |
| lobby zoom in | obs64.exe | 16.2 / 21.3 / 400.1 | 15.6 / 21.4 / 372.2 |
| lobby zoom in | gpu-process | 42.8 / 11.2 / 3190.7 | 47.3 / 12.1 / 3340.4 |
| lobby zoom in | renderer | 49.4 / 0.0 / — | 47.4 / 0.0 / — |
| lobby zoom in | vlc.exe | 14.4 / 0.1 / 770.1 | 12.6 / 0.2 / 770.0 |
| lobby close-settled | obs64.exe | 19.3 / 19.9 / 389.8 | 12.5 / 15.2 / 367.5 |
| lobby close-settled | gpu-process | 39.1 / 12.1 / 3213.4 | 52.0 / 12.4 / 3429.9 |
| lobby close-settled | renderer | 44.9 / 0.0 / — | 45.9 / 0.0 / — |
| lobby close-settled | vlc.exe | 15.3 / 0.1 / 769.8 | 11.3 / 0.1 / 769.8 |
| lobby zoom out | obs64.exe | 16.1 / 21.5 / 399.0 | 15.8 / 19.9 / 374.6 |
| lobby zoom out | gpu-process | 53.0 / 11.7 / 3222.7 | 57.7 / 12.5 / 3395.3 |
| lobby zoom out | renderer | 52.6 / 0.0 / — | 55.1 / 0.0 / — |
| lobby zoom out | vlc.exe | 12.5 / 0.1 / 770.1 | 13.3 / 0.2 / 770.0 |
| lobby fly-through | obs64.exe | 18.8 / 19.8 / 392.9 | 17.4 / 21.9 / 356.5 |
| lobby fly-through | gpu-process | 44.9 / 19.5 / 3299.9 | 51.8 / 19.0 / 3228.5 |
| lobby fly-through | renderer | 61.0 / 0.0 / — | 62.0 / 0.0 / — |
| lobby fly-through | vlc.exe | 12.2 / 0.2 / 770.2 | 14.7 / 0.1 / 770.2 |

Arm A, lobby settled uses a 6.5-second settled resource sample from the separate hitch-real30-A-matched recording. The timed visits fell between Windows counter samples here. Frame and OBS counters in the main table come from the original timing visits.

</details>


### Recording and 4K playback uncapped

| Moment | CEF frames A / B | fps A / B | A median / p95 / max (ms) | B median / p95 / max (ms) | OBS render total A / B | OBS render skips A / B | Output skips A / B |
|---|---:|---:|---:|---:|---:|---:|---:|
| All measured windows | 132,179 / 117,263 | 105.8 / 87.1 | 6.6 / 28.0 / 476.6 | 6.8 / 39.9 / 645.1 | 75,009 / 80,812 | 1 / 0 | 1 / 0 |
| auditorium settled | 2,986 / 2,720 | 216.1 / 196.6 | 4.2 / 8.1 / 20.0 | 4.7 / 8.4 / 16.9 | 834 / 833 | 0 / 0 | 0 / 0 |
| auditorium zoom in | 16,059 / 16,266 | 218.6 / 219.6 | 4.3 / 7.6 / 68.8 | 4.3 / 7.5 / 645.1 | 4,414 / 4,449 | 0 / 0 | 0 / 0 |
| auditorium zoom out | 17,018 / 16,507 | 232.4 / 224.8 | 4.2 / 5.8 / 115.5 | 4.4 / 6.1 / 230.7 | 4,396 / 4,407 | 0 / 0 | 0 / 0 |
| auditorium fade-down-zoom | 6,702 / 6,320 | 180.0 / 169.8 | 5.2 / 8.6 / 20.7 | 5.5 / 9.1 / 33.9 | 2,233 / 2,235 | 0 / 0 | 0 / 0 |
| auditorium fade-up-wide | 7,623 / 7,630 | 204.7 / 205.0 | 4.5 / 8.1 / 30.4 | 4.5 / 8.1 / 92.2 | 2,238 / 2,235 | 0 / 0 | 0 / 0 |
| lobby return-cut | 655 / 578 | 60.4 / 53.3 | 11.0 / 31.3 / 476.6 | 12.1 / 45.6 / 426.6 | 651 / 654 | 0 / 0 | 0 / 0 |
| lobby settled | 1,866 / 1,690 | 134.9 / 122.2 | 6.9 / 11.0 / 85.5 | 7.0 / 15.1 / 46.1 | 832 / 833 | 0 / 0 | 0 / 0 |
| lobby zoom in | 18,922 / 17,122 | 128.3 / 116.1 | 7.1 / 13.0 / 75.5 | 7.6 / 15.9 / 77.4 | 8,855 / 8,862 | 0 / 0 | 0 / 0 |
| lobby close-settled | 1,797 / 1,865 | 129.9 / 134.8 | 7.2 / 12.1 / 20.7 | 6.5 / 13.3 / 23.2 | 832 / 832 | 0 / 0 | 0 / 0 |
| lobby zoom out | 17,679 / 15,588 | 119.9 / 105.6 | 7.6 / 14.6 / 58.1 | 8.1 / 17.7 / 107.4 | 8,855 / 8,865 | 0 / 0 | 0 / 0 |
| lobby fly-through | 40,872 / 30,977 | 60.0 / 39.9 | 11.8 / 41.0 / 461.6 | 20.9 / 56.0 / 271.6 | 40,869 / 46,607 | 1 / 0 | 1 / 0 |

<details><summary>Process averages by moment</summary>

Each cell gives CPU percent of one logical processor, GPU 3D percent, and dedicated GPU allocation in MiB. An em dash marks an unavailable counter. Renderer rows sum the CEF renderers. The CSV gives each process separately, including utility processes and the chat browser.

| Moment | Process | A CPU / 3D / MiB | B CPU / 3D / MiB |
|---|---|---:|---:|
| All measured windows | obs64.exe | 27.2 / 6.9 / 21197.5 | 28.5 / 8.6 / 20955.3 |
| All measured windows | gpu-process | 198.2 / 61.9 / 3183.7 | 196.3 / 47.9 / 3138.1 |
| All measured windows | renderer | 220.3 / 0.0 / — | 211.9 / 0.0 / — |
| All measured windows | vlc.exe | 18.6 / 0.2 / 773.2 | 20.2 / 0.1 / 773.1 |
| auditorium settled | obs64.exe | 25.8 / 5.0 / 2451.7 | 24.5 / 6.0 / 1584.3 |
| auditorium settled | gpu-process | 130.3 / 65.0 / 3256.0 | 124.8 / 57.0 / 3248.7 |
| auditorium settled | renderer | 165.1 / 0.0 / — | 161.9 / 0.0 / — |
| auditorium settled | vlc.exe | 15.0 / 0.4 / 784.3 | 20.0 / 0.4 / 784.5 |
| auditorium zoom in | obs64.exe | 27.3 / 4.4 / 4152.2 | 29.2 / 4.9 / 4041.0 |
| auditorium zoom in | gpu-process | 96.7 / 71.4 / 2965.0 | 91.2 / 70.6 / 2919.9 |
| auditorium zoom in | renderer | 142.9 / 0.0 / — | 136.2 / 0.0 / — |
| auditorium zoom in | vlc.exe | 15.0 / 0.4 / 784.3 | 14.1 / 0.4 / 784.4 |
| auditorium zoom out | obs64.exe | 29.4 / 3.5 / 6256.4 | 30.1 / 5.0 / 5505.3 |
| auditorium zoom out | gpu-process | 117.9 / 79.6 / 2807.2 | 120.0 / 79.7 / 2779.3 |
| auditorium zoom out | renderer | 143.5 / 0.0 / — | 139.4 / 0.0 / — |
| auditorium zoom out | vlc.exe | 13.8 / 0.4 / 784.3 | 15.5 / 0.4 / 784.4 |
| auditorium fade-down-zoom | obs64.exe | 25.1 / 4.3 / 14336.1 | 25.0 / 4.3 / 12111.7 |
| auditorium fade-down-zoom | gpu-process | 86.9 / 72.9 / 2899.3 | 75.4 / 73.1 / 2939.1 |
| auditorium fade-down-zoom | renderer | 139.5 / 0.0 / — | 134.9 / 0.0 / — |
| auditorium fade-down-zoom | vlc.exe | 13.0 / 0.4 / 784.3 | 14.7 / 0.4 / 784.5 |
| auditorium fade-up-wide | obs64.exe | 28.5 / 4.2 / 16448.4 | 28.5 / 4.8 / 13980.3 |
| auditorium fade-up-wide | gpu-process | 100.9 / 74.5 / 2755.2 | 97.7 / 74.4 / 2774.2 |
| auditorium fade-up-wide | renderer | 140.0 / 0.0 / — | 136.1 / 0.0 / — |
| auditorium fade-up-wide | vlc.exe | 14.5 / 0.4 / 784.3 | 14.2 / 0.4 / 784.6 |
| lobby return-cut | obs64.exe | 28.5 / 7.9 / 17392.9 | 30.2 / 9.0 / 14915.8 |
| lobby return-cut | gpu-process | 202.0 / 25.0 / 3437.3 | 204.5 / 23.5 / 3446.3 |
| lobby return-cut | renderer | 285.8 / 0.0 / — | 284.1 / 0.0 / — |
| lobby return-cut | vlc.exe | 18.4 / 0.4 / 784.3 | 19.8 / 0.4 / 784.6 |
| lobby settled | obs64.exe | 17.2 / 10.5 / 16700.3 | 18.2 / 11.4 / 16935.7 |
| lobby settled | gpu-process | 213.9 / 23.0 / 3368.4 | 215.7 / 11.2 / 3393.1 |
| lobby settled | renderer | 187.1 / 0.0 / — | 183.2 / 0.0 / — |
| lobby settled | vlc.exe | 17.9 / 0.1 / 770.0 | 14.2 / 0.1 / 770.2 |
| lobby zoom in | obs64.exe | 21.4 / 10.3 / 18954.2 | 20.7 / 11.9 / 15911.1 |
| lobby zoom in | gpu-process | 217.8 / 32.0 / 3207.1 | 217.7 / 16.2 / 3419.7 |
| lobby zoom in | renderer | 188.4 / 0.0 / — | 183.3 / 0.0 / — |
| lobby zoom in | vlc.exe | 16.8 / 0.1 / 769.9 | 16.7 / 0.1 / 770.0 |
| lobby close-settled | obs64.exe | 24.9 / 9.3 / 18083.8 | 25.7 / 8.6 / 14583.7 |
| lobby close-settled | gpu-process | 219.6 / 31.3 / 3218.0 | 216.6 / 31.9 / 3341.1 |
| lobby close-settled | renderer | 186.7 / 0.0 / — | 187.3 / 0.0 / — |
| lobby close-settled | vlc.exe | 15.2 / 0.1 / 769.8 | 19.5 / 0.1 / 769.8 |
| lobby zoom out | obs64.exe | 20.6 / 12.4 / 19839.9 | 22.2 / 13.1 / 15393.0 |
| lobby zoom out | gpu-process | 217.7 / 19.3 / 3268.6 | 217.2 / 12.0 / 3458.8 |
| lobby zoom out | renderer | 188.9 / 0.0 / — | 182.6 / 0.0 / — |
| lobby zoom out | vlc.exe | 17.5 / 0.1 / 769.9 | 18.0 / 0.1 / 770.0 |
| lobby fly-through | obs64.exe | 29.9 / 6.0 / 26698.6 | 31.6 / 8.3 / 27864.8 |
| lobby fly-through | gpu-process | 225.6 / 74.2 / 3262.1 | 222.1 / 53.3 / 3099.2 |
| lobby fly-through | renderer | 261.9 / 0.0 / — | 248.2 / 0.0 / — |
| lobby fly-through | vlc.exe | 21.0 / 0.1 / 770.2 | 23.3 / 0.1 / 770.1 |

</details>

<details><summary>Visits containing the longest lobby intervals and counts over 50 / 100 ms</summary>

| Rate and load | Arm | Lobby moment | Longest interval | Visit and move | Intervals over 50 / 100 ms | Intervals sampled |
|---|---|---|---:|---|---:|---:|
| 30 | A | return-cut | 378.6 ms | 30-04-A / return-cut | 18 / 14 | 353 |
| 30 | A | settled | 38.4 ms | 30-08-A / settled | 0 / 0 | 545 |
| 30 | A | zoom-in | 65.3 ms | 30-16-A / zoom-in-1 | 4 / 0 | 5,770 |
| 30 | A | close-settled | 37.3 ms | 30-08-A / close-settled | 0 / 0 | 544 |
| 30 | A | zoom-out | 77.6 ms | 30-01-A / zoom-out-1 | 4 / 0 | 5,718 |
| 30 | A | fly-through | 116.7 ms | 30-05-A / fly-through | 6 / 1 | 13,159 |
| 30 | B | return-cut | 315.3 ms | 30-02-B / return-cut | 17 / 14 | 362 |
| 30 | B | settled | 39.0 ms | 30-03-B / settled | 0 / 0 | 544 |
| 30 | B | zoom-in | 88.6 ms | 30-10-B / zoom-in-1 | 4 / 0 | 5,775 |
| 30 | B | close-settled | 40.3 ms | 30-07-B / close-settled | 0 / 0 | 544 |
| 30 | B | zoom-out | 78.6 ms | 30-03-B / zoom-out-1 | 5 / 0 | 5,775 |
| 30 | B | fly-through | 82.7 ms | 30-02-B / fly-through | 9 / 0 | 13,173 |
| 60 | A | return-cut | 307.5 ms | 60-08-A / return-cut | 9 / 7 | 316 |
| 60 | A | settled | 24.3 ms | 60-04-A / settled | 0 / 0 | 548 |
| 60 | A | zoom-in | 85.8 ms | 60-01-A / zoom-in-1 | 4 / 0 | 5,778 |
| 60 | A | close-settled | 19.6 ms | 60-05-A / close-settled | 0 / 0 | 548 |
| 60 | A | zoom-out | 35.8 ms | 60-01-A / zoom-out-4 | 0 / 0 | 5,788 |
| 60 | A | fly-through | 55.4 ms | 60-04-A / fly-through | 2 / 0 | 13,103 |
| 60 | B | return-cut | 337.8 ms | 60-06-B / return-cut | 10 / 7 | 297 |
| 60 | B | settled | 29.4 ms | 60-02-B / settled | 0 / 0 | 548 |
| 60 | B | zoom-in | 73.9 ms | 60-02-B / zoom-in-1 | 4 / 0 | 5,781 |
| 60 | B | close-settled | 19.3 ms | 60-07-B / close-settled | 0 / 0 | 548 |
| 60 | B | zoom-out | 35.7 ms | 60-06-B / zoom-out-4 | 0 / 0 | 5,783 |
| 60 | B | fly-through | 50.3 ms | 60-07-B / fly-through | 1 / 0 | 13,075 |
| unlimited | A | return-cut | 565.2 ms | unlimited-09-A / return-cut | 14 / 11 | 1,188 |
| unlimited | A | settled | 92.9 ms | unlimited-09-A / settled | 2 / 0 | 2,909 |
| unlimited | A | zoom-in | 78.0 ms | unlimited-12-A / zoom-in-1 | 7 / 0 | 32,952 |
| unlimited | A | close-settled | 15.3 ms | unlimited-04-A / close-settled | 0 / 0 | 3,428 |
| unlimited | A | zoom-out | 89.4 ms | unlimited-16-A / zoom-out-3 | 2 / 0 | 31,423 |
| unlimited | A | fly-through | 371.8 ms | unlimited-01-A / fly-through | 326 / 30 | 55,603 |
| unlimited | B | return-cut | 440.0 ms | unlimited-10-B / return-cut | 22 / 11 | 1,079 |
| unlimited | B | settled | 84.0 ms | unlimited-06-B / settled | 2 / 0 | 3,009 |
| unlimited | B | zoom-in | 84.3 ms | unlimited-11-B / zoom-in-1 | 8 / 0 | 33,043 |
| unlimited | B | close-settled | 125.5 ms | unlimited-03-B / close-settled | 1 / 1 | 3,498 |
| unlimited | B | zoom-out | 73.9 ms | unlimited-06-B / zoom-out-3 | 2 / 0 | 33,022 |
| unlimited | B | fly-through | 295.6 ms | unlimited-07-B / fly-through | 559 / 24 | 46,800 |
| real30 | A | return-cut | 328.3 ms | real30-04-A / return-cut | 9 / 8 | 168 |
| real30 | A | settled | 37.3 ms | real30-08-A / settled | 0 / 0 | 272 |
| real30 | A | zoom-in | 95.3 ms | real30-04-A / zoom-in-1 | 4 / 0 | 2,889 |
| real30 | A | close-settled | 37.4 ms | real30-08-A / close-settled | 0 / 0 | 272 |
| real30 | A | zoom-out | 41.0 ms | real30-01-A / zoom-out-1 | 0 / 0 | 2,898 |
| real30 | A | fly-through | 75.9 ms | real30-08-A / fly-through | 6 / 0 | 6,578 |
| real30 | B | return-cut | 394.5 ms | real30-06-B / return-cut | 12 / 8 | 155 |
| real30 | B | settled | 97.7 ms | real30-06-B / settled | 3 / 0 | 268 |
| real30 | B | zoom-in | 101.4 ms | real30-03-B / zoom-in-1 | 2 / 1 | 2,894 |
| real30 | B | close-settled | 37.2 ms | real30-06-B / close-settled | 0 / 0 | 272 |
| real30 | B | zoom-out | 61.7 ms | real30-06-B / zoom-out-3 | 2 / 0 | 2,891 |
| real30 | B | fly-through | 101.1 ms | real30-07-B / fly-through | 14 / 1 | 6,570 |
| realunlimited | A | return-cut | 476.6 ms | realunlimited-08-A / return-cut | 17 / 6 | 649 |
| realunlimited | A | settled | 85.5 ms | realunlimited-09-A / settled | 2 / 0 | 1,860 |
| realunlimited | A | zoom-in | 75.5 ms | realunlimited-04-A / zoom-in-3 | 4 / 0 | 18,898 |
| realunlimited | A | close-settled | 20.7 ms | realunlimited-12-A / close-settled | 0 / 0 | 1,791 |
| realunlimited | A | zoom-out | 58.1 ms | realunlimited-04-A / zoom-out-4 | 2 / 0 | 17,655 |
| realunlimited | A | fly-through | 461.6 ms | realunlimited-08-A / fly-through | 760 / 41 | 40,866 |
| realunlimited | B | return-cut | 426.6 ms | realunlimited-11-B / return-cut | 26 / 11 | 572 |
| realunlimited | B | settled | 46.1 ms | realunlimited-02-B / settled | 0 / 0 | 1,684 |
| realunlimited | B | zoom-in | 77.4 ms | realunlimited-10-B / zoom-in-3 | 6 / 0 | 17,098 |
| realunlimited | B | close-settled | 23.2 ms | realunlimited-06-B / close-settled | 0 / 0 | 1,859 |
| realunlimited | B | zoom-out | 107.4 ms | realunlimited-10-B / zoom-out-3 | 16 / 1 | 15,564 |
| realunlimited | B | fly-through | 271.6 ms | realunlimited-10-B / fly-through | 2549 / 62 | 30,971 |

</details>

## Cleanup and handoff

The 20 timing recordings and five diagnostic recordings passed their film checks. Two excluded recordings were also measured and removed. The recording directory was empty at cleanup. Both VLC preference files were checked against their original hashes. The three backed-up portable OBS settings files were restored and verified by SHA-256. No QA listener remained on ports 18780?18789. The job?s OBS, CEF, VLC, chat browser, server, relay, bridge and sampling processes were closed. After one frozen picture the portable parent stayed open after its CEF children and listeners had exited. Its verified PID was stopped individually. Weekly usage was 39% at cleanup. The deliverables are the experiment report, evidence and QA tools on `experimental/lobby-layers`.
