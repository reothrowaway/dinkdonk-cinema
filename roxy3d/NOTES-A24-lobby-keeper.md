# Job 24 · Lobby return cut

5 Dec 2026 · `experimental/lobby-keep` · Portable OBS 32.2.2 · RTX 3050, 6,144 MiB

**Keep the keeper experimental and opt-in. Hold promotion.** At the owner's 30 fps source rate, the median longest gap on a raw lobby return fell from **248.2 to 34.8 ms** after 20 seconds away. After at least ten minutes, it fell from **305.8 to 89.4 ms**. The uncapped results show the cost elsewhere. During auditorium fade-down with a zoom, throughput fell from **295.5 to 260.1 fps**. During fade-up it fell from **304.7 to 263.5 fps**.

**Coverage ended at the disk stop.** At 15:45:10 UTC, C: had **9,998,348,288 bytes free**, below the 10 GB floor. The stop interrupted `60-03-B` before its fly-through. Thirty complete visits enter the tables. Quiet 30 reached six matched pairs of the requested eight, quiet uncapped reached eight of eight, and synced 60 reached one pair. Both ten-minute pairs completed. The two recording-load legs had **zero visits**. Recorded program frames, film-load VRAM and paging, and picture comparisons remain open.

## Raw return cuts

A is the hidden lobby. B is the same lobby source kept shown off-canvas and quiet. Every completed visit found a match within 15% on crowd size, so the all-visit and matched distributions are identical.

| Load and source rate | Off program | Selection | Visits A / B | Median A / B, ms | p95 A / B, ms | Worst A / B, ms |
| --- | --- | --- | --- | --- | --- | --- |
| Quiet 30 | 20 s | Matched | 6 / 6 | 248.2 / 34.8 | 311.1 / 50.6 | 311.1 / 50.6 |
| Quiet 30 | ≥605 s | Matched | 2 / 2 | 305.8 / 89.4 | 309.3 / 116.4 | 309.3 / 116.4 |
| Quiet synced 60 | 20 s | Matched | 1 / 1 | 221.3 / 41.9 | 221.3 / 41.9 | 221.3 / 41.9 |
| Quiet uncapped | 20 s | Matched | 8 / 8 | 309.1 / 23.1 | 5,535.2 / 106.5 | 5,535.2 / 106.5 |

The clearest short trace had 51 walkers in A and 52 in B. During their respective longest gaps the lobby performed 306 versus 3 image decodes and 309 versus 4 raster tasks. The ten-minute keeper trace still had 17 decodes and 53 raster tasks. The short 30 fps traces had 38 and 45 walkers, outside the 15% trace-to-trace difference.

The 5,535.2 ms uncapped gap occurred in the separate timed return of `unlimited-01-A`. Its nominal 1.8-second measurement stretched to 7.168 seconds. The trace from an earlier return in that visit measured 481.6 ms. The multi-second stall stays in the distribution; its cause is unresolved. At these sample sizes nearest-rank p95 is the observed maximum.

## Chromium work inside the longest gap

| Probe | Walkers | Longest gap, ms | Gap start after mark, ms | Decode workers | Image decodes | Image uploads | Raster tasks |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 30-07-B-long | 56 | 116.4 | 173.6 | 17 | 17 | 21 | 53 |
| 30-08-A-long | 61 | 302.2 | 76.8 | 255 | 251 | 289 | 467 |
| 30-09-A | 38 | 248.0 | 26.4 | 253 | 235 | 266 | 283 |
| 30-10-B | 45 | 37.5 | 98.1 | 2 | 2 | 3 | 34 |
| unlimited-01-A | 51 | 481.6 | 47.4 | 336 | 306 | 316 | 309 |
| unlimited-02-B | 52 | 17.6 | 15.4 | 3 | 3 | 0 | 4 |

## Memory and auditorium headroom

| Load and source rate | Settled CEF dedicated A / B, MiB | Settled CEF local A / B, MiB | Settled CEF nonlocal A / B, MiB | Peak board A / B, MiB | Board headroom A / B, MiB |
| --- | --- | --- | --- | --- | --- |
| Quiet 30 | 2,463.8 / 3,185.8 | 2,458.3 / 2,476.8 | 209.4 / 245.8 | 4,721.0 / 4,707.0 | 1,423.0 / 1,437.0 |
| Quiet synced 60 | 2,469.7 / 3,119.3 | 2,464.9 / 2,401.4 | 202.7 / 336.1 | 4,367.0 / 4,733.0 | 1,777.0 / 1,411.0 |
| Quiet uncapped | 2,931.6 / 3,367.5 | 1,977.4 / 2,529.2 | 292.6 / 274.5 | 4,872.0 / 4,781.0 | 1,272.0 / 1,363.0 |

The quiet-30 settled auditorium held 30.0 fps in both arms. Keeper mode raised median CEF dedicated allocation by **722.0 MiB**, locally resident usage by **18.5 MiB**, GPU-process CPU from **9.8% to 23.3%** of one core, and CEF 3D from **7.2% to 17.9%**. The two-second whole-board peaks across visits were 4,721 and 4,707 MiB.

Uncapped, the settled keeper used **551.8 MiB** more local video memory. Its fade-down and fade-up rates fell 12.0% and 13.5%, respectively. Lobby zoom-out throughput was similar at 191.2 versus 191.4 fps; the fly-through measured 111.9 versus 105.8 fps. Nonlocal usage was present in both arms. These are working-set observations. Driver eviction/page-in events were not captured, and the recording workload never ran.

## Behavior and picture evidence

| Check | Observation |
|---|---|
| Keeper creation and opt-out | Both target scenes contained exactly one keeper. Editing the actual source URL removed both. Restoring `keep=1` restored one per scene. A visible quarter-size lobby reference kept the page awake. |
| Panel return | All three executions of the QA panel's Cut-to-lobby handler reached the lobby. Both keeper counts remained one. The harness routed its warm and cut requests to the isolated bridge. |
| Fly-through and T1/T2/T3 | All 30 completed fly-throughs reached the native auditorium cut. The lobby's quiet flag stayed false throughout every observed fly-through. All three native screen shots completed in 28 visits, 14 per arm. The first long-hold A/B pair predates the instrumented shot sequence. |
| Usual Fade and filter | The usual Fade was 3,000 ms. During the B behavior run the lobby woke within 12 ms of the scene request and stayed awake through the dissolve. A manual filter change held at 0 while quiet and appeared as 2 on return. |
| Bridge recovery | An offline test exercised failed-batch rollback, the second scene, repeated setup, base-width changes, ordinary visible references and opt-out. Another exercised the late-wake event ordering. The native restart, reconnect, collection reload and interrupted-warm-up recovery sequence was queued after quiet timing and did not run. |
| Program pixels | No OBS recording or valid frame crop was obtained before the stop. Native state and callback traces cannot establish which pixels OBS first displayed. A frozen first frame, moving walkers and animated emotes at that frame, visible bubbles, rain and loop continuity, and automatic filter catch-up are unverified on recorded program output. The extra delayed-event and quiet-time video-source replacement test in portable OBS also remains open. |

### Off-program browser reload

Reloading the lobby while the auditorium was on program left it awake. At 30 fps, two 9.003-second windows had 22 and 23 visible heads. The lobby main thread rose from 22.2 to 137.7 ms per second, CEF GPU-process CPU from 16.5% to 40.8% of one core and CEF 3D from 15.2% to 25.8%.

| Uncapped window | Walkers | Lobby main thread, ms/s | Auditorium fps | Worst auditorium interval, ms |
|---|---:|---:|---:|---:|
| Quiet before reload | 49 | 27.0 | 616.1 | 6.3 |
| Awake after reload | 50 | 827.0 | 398.3 | 6.1 |
| Quiet after the next return and departure | 49 | 16.5 | 517.9 | 20.7 |

The first uncapped diagnostic timed out waiting for background-video progress. The repeated diagnostic waited for populated room art and recorded each video's actual state. Both layer videos were paused while quiet and unpaused after reload. These observations come from CEF. The recordings that would show their visible motion on program remain outstanding.

## What ran

Arm A used the QA lobby with `everyone=1&fit=cover`. Arm B added `keep=1`. Both used the same QA auditorium, full-resolution art, real DGG relay and 2560×1440 browser sources. Each visit started a fresh portable OBS 32.2.2 process with a disposable copy of `OwnerCopy2`. The bridge put the **same lobby source** outside both the cinema and fullscreen film canvases. Its three-second quiet delay starts after an eligible scene change.

The order was A, B, B, A. Each return used a direct OBS Cut. The separate panel checks used the actual click-handler body with its two requests directed to the QA bridge. Custom 30 fps reproduced the owner's source rate. Synced 60 used OBS's program rate. Uncapped used the job 23 browser flags and a 1000 fps custom source ceiling. The program output and recordings remained at 60 fps. Room rates below come from the source's animation callbacks.

The lobby rendered with its director disabled during the repeatable camera moves. Each visit measured the auditorium at wide, during the zoom in and out, during both lighting fades with camera movement, and during the screen shots. After returning, it measured the lobby at wide, moving to and from 2.6×, at settled close framing, and through the fly-through to its native cut. Natural arrivals, chat and room heartbeats continued. Each accepted visit records its DOM count, roster count, seat count and received chat-message count.

The crowd reference is the median lobby walker count over that visit's lobby windows. Within each leg, the matching algorithm maximizes the number of distinct A/B pairs within 15% of A, then minimizes relative crowd difference and distance in run order. The moment tables use the matched visits. Pooling active-window frames gives FPS. The p95 is the nearest-rank interval. The worst includes the measured leading interval from the action mark to the first callback. Return distributions use one maximum per visit. A dash means no sample fell in the window. An early four-visit pilot exposed missing emote heads on the first frame and was excluded as a full quartet.

CPU percentages are process CPU time per wall second, where 100% is one logical core. Renderer CPU combines OBS's CEF renderers. CEF 3D is the GPU process's Windows engine utilization. RTX 3D is the busiest physical RTX 3D engine across processes. CEF dedicated is the sum of Windows dedicated allocations for OBS browser processes. Local and nonlocal usage come from D3DKMT on the RTX adapter. These counters have different scopes. Whole-board peaks come from NVIDIA's two-second samples. Shorter spikes can fall between samples.

Each trace uses the cut's user-timing mark in the lobby renderer to align callback times with native Chromium events. The trace table counts events that intersect the single longest gap, including work begun before the interval. The timed short returns and the separate short trace probes have independent clocks. The two ten-minute trace probes also bracket the timed return. `GpuImageDecodeCache::DecodeImage` and `RasterTask` are the image-decode and tile-raster tracks emitted by this Chromium build. Worker, decode and upload events can be nested and must not be added together.

## What the review changed

An independent read-only review covered the prototype against main through `82e03df6`, then checked the repairs.

- Changing the source URL in OBS now reconciles both keeper items. A persistent off-canvas marker distinguishes them from the panel's temporary warm-up and survives canvas-width changes. A failed transform rolls back the item created by that batch. The remaining scene still gets checked.
- The bridge reports which eligible scenes actually have a working keeper and checks enabled sources in groups and nested scenes. An ordinary visible reference, including a lobby picture-in-picture, keeps the lobby awake. Losing the bridge's event stream wakes it.
- The original three-second Fade delivered the browser's scene-change notification at the end of the dissolve. The bridge now wakes the lobby at native transition start. A follow-up review found that the browser scene event can arrive before that wake. The bridge sends the settled program after native transition end so the two channels converge. This last change and explicit video startup were added after quiet-30 visit 08.
- Off-program timed performances release their owned actors and timers. Hidden cues stay suppressed. The page holds filter changes until it wakes and presents the director's current look. Animated heads get a still image while quiet, including new arrivals. Their animation resumes on return. The two muted layer videos use explicit playback in keeper mode so replacing a source while quiet cannot restart autoplay.

The native bridge request and event interface is documented in the [OBS WebSocket protocol](https://github.com/obsproject/obs-websocket/blob/master/docs/generated/protocol.md). The QA transport uses the plugin's [local API](https://github.com/obsproject/obs-websocket/blob/5.6.3/lib/obs-websocket-api.h).

## Completed visits

| Load and source rate | Arm | Visits | Matched visits | Incoming messages | Page errors | OBS GPU errors |
| --- | --- | --- | --- | --- | --- | --- |
| Quiet 30 | A | 6 | 6 | 1080 | 0 | 0 |
| Quiet 30 | B | 6 | 6 | 1068 | 0 | 0 |
| Quiet synced 60 | A | 1 | 1 | 119 | 0 | 0 |
| Quiet synced 60 | B | 1 | 1 | 208 | 0 | 0 |
| Quiet uncapped | A | 8 | 8 | 1064 | 0 | 0 |
| Quiet uncapped | B | 8 | 8 | 1113 | 0 | 0 |

| Load and source rate | Arm | Visit number = median DOM walkers |
| --- | --- | --- |
| Quiet 30 | A | 05=58, 08=55, 09=39.5, 12=44.5, 13=43.5, 16=48.5 |
| Quiet 30 | B | 06=50, 07=51, 10=46, 11=47.5, 14=45, 15=45.5 |
| Quiet synced 60 | A | 01=46 |
| Quiet synced 60 | B | 02=45.5 |
| Quiet uncapped | A | 01=49, 04=42, 05=44.5, 08=46, 09=46, 12=44, 13=44, 16=44.5 |
| Quiet uncapped | B | 02=50, 03=47, 06=44.5, 07=46, 10=43.5, 11=45.5, 14=45, 15=44 |

## Matched A/B measurements by moment

### 30

6 A and 6 B visits. 6 one-to-one crowd matches within 15%.

| Moment | Windows A/B | FPS A/B | p95 interval A/B, ms | Worst A/B, ms | Renderer CPU A/B, % | GPU process CPU A/B, % | CEF 3D A/B, % | RTX 3D A/B, % | CEF dedicated A/B, MiB | CEF local A/B, MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| auditorium settled | 6 / 6 | 30.0 / 30.0 | 34.6 / 34.6 | 40.8 / 35.4 | 14.6 / 23.5 | 9.8 / 23.3 | 7.2 / 17.9 | 25.7 / 24.1 | 2,463.8 / 3,185.8 | 2,458.3 / 2,476.8 |
| auditorium zoom-in | 6 / 6 | 30.0 / 30.0 | 34.5 / 34.5 | 35.7 / 40.0 | 14.8 / 21.0 | 11.6 / 27.8 | 9.0 / 17.9 | 24.3 / 24.9 | 2,488.1 / 3,131.5 | 2,448.9 / 2,561.1 |
| auditorium zoom-out | 6 / 6 | 30.0 / 30.0 | 34.5 / 34.6 | 36.6 / 42.8 | 16.2 / 22.5 | 14.7 / 25.5 | 9.4 / 16.9 | 25.1 / 24.5 | 2,542.8 / 3,031.8 | 2,478.7 / 2,448.3 |
| auditorium fade-down-zoom | 6 / 6 | 30.0 / 30.0 | 35.0 / 34.9 | 43.6 / 40.7 | 33.5 / 37.3 | 11.0 / 26.2 | 8.3 / 16.9 | 25.4 / 23.5 | 2,199.8 / 2,740.7 | 2,100.0 / 2,109.5 |
| auditorium fade-up-wide | 6 / 6 | 29.9 / 30.0 | 35.1 / 35.1 | 128.9 / 40.8 | 30.7 / 38.9 | 12.2 / 23.9 | 9.4 / 17.5 | 25.2 / 23.0 | 2,157.2 / 2,735.3 | 2,112.7 / 2,145.7 |
| lobby long-return-cut | 2 / 2 | 24.1 / 28.3 | 80.7 / 43.8 | 309.3 / 116.4 | 114.4 / — | 102.9 / — | 11.0 / — | — / — | 2,460.0 / — | 2,341.9 / 1,952.9 |
| lobby return-cut | 6 / 6 | 26.2 / 30.0 | 36.6 / 34.5 | 311.1 / 50.6 | 57.0 / 40.8 | 55.9 / 50.2 | 11.3 / 14.8 | 26.7 / 25.3 | 2,884.1 / 3,034.8 | 2,200.3 / 2,245.4 |
| lobby settled | 6 / 6 | 30.0 / 30.0 | 34.5 / 34.3 | 37.0 / 36.2 | 40.9 / 41.3 | 43.1 / 41.4 | 11.5 / 13.3 | 29.9 / 26.5 | 2,803.5 / 2,984.6 | 2,209.9 / 2,139.2 |
| lobby zoom-in | 12 / 12 | 30.0 / 30.0 | 34.6 / 34.4 | 57.4 / 55.1 | 41.9 / 39.1 | 38.1 / 36.2 | 12.2 / 12.1 | 34.7 / 28.8 | 2,795.4 / 3,034.3 | 2,259.7 / 2,256.1 |
| lobby close-settled | 6 / 6 | 30.0 / 30.0 | 34.5 / 34.4 | 35.3 / 36.9 | 40.2 / 37.4 | 31.3 / 31.0 | 12.2 / 11.8 | 32.4 / 33.6 | 2,874.9 / 3,052.4 | 2,311.0 / 2,206.5 |
| lobby zoom-out | 12 / 12 | 30.0 / 30.0 | 34.5 / 34.4 | 53.9 / 36.5 | 42.2 / 37.8 | 39.3 / 38.8 | 11.8 / 12.0 | 34.5 / 29.7 | 2,867.2 / 3,032.1 | 2,339.7 / 2,249.5 |
| lobby fly-through | 6 / 6 | 30.0 / 30.0 | 34.7 / 34.5 | 101.4 / 67.5 | 45.0 / 46.8 | 32.6 / 33.2 | 17.4 / 18.3 | 26.3 / 24.5 | 3,327.3 / 3,315.6 | 2,333.1 / 2,242.5 |
| auditorium t1 | 5 / 5 | 29.9 / 29.9 | 35.3 / 35.3 | 59.9 / 46.3 | 35.5 / 43.0 | 12.8 / 22.1 | 11.0 / 20.3 | 28.5 / 27.6 | 2,293.9 / 2,896.5 | 2,289.2 / 2,312.3 |
| auditorium t2 | 5 / 5 | 30.0 / 30.0 | 34.6 / 34.6 | 48.1 / 59.1 | 18.9 / 41.5 | 10.6 / 38.8 | 9.1 / 18.1 | 28.6 / 23.6 | 2,356.4 / 3,215.4 | 2,351.5 / 2,252.1 |
| auditorium t3 | 5 / 5 | 30.0 / 30.0 | 34.6 / 34.5 | 38.1 / 43.5 | 25.8 / 31.1 | 10.9 / 29.6 | 9.4 / 16.5 | 29.1 / 22.9 | 2,359.7 / 3,062.8 | 2,354.7 / 2,281.3 |

### 60

1 A and 1 B visits. 1 one-to-one crowd matches within 15%.

| Moment | Windows A/B | FPS A/B | p95 interval A/B, ms | Worst A/B, ms | Renderer CPU A/B, % | GPU process CPU A/B, % | CEF 3D A/B, % | RTX 3D A/B, % | CEF dedicated A/B, MiB | CEF local A/B, MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| auditorium settled | 1 / 1 | 60.0 / 60.0 | 18.1 / 17.9 | 18.6 / 20.1 | 18.6 / 41.1 | 13.1 / 43.8 | 19.8 / 36.8 | 36.6 / 48.5 | 2,469.7 / 3,119.3 | 2,464.9 / 2,401.4 |
| auditorium zoom-in | 1 / 1 | 60.1 / 60.1 | 17.9 / 17.7 | 18.6 / 18.3 | 31.2 / 36.7 | 19.3 / 43.8 | 19.0 / 34.5 | 35.1 / 48.0 | 2,511.9 / 3,088.9 | 2,507.1 / 2,400.9 |
| auditorium zoom-out | 1 / 1 | 60.0 / 60.1 | 17.8 / 17.7 | 19.5 / 18.3 | 24.4 / 44.4 | 21.9 / 51.4 | 19.9 / 36.2 | 35.5 / 46.8 | 2,532.7 / 3,046.2 | 2,539.0 / 2,433.6 |
| auditorium fade-down-zoom | 1 / 1 | 60.0 / 60.0 | 17.9 / 18.4 | 22.6 / 22.2 | 53.9 / 65.4 | 22.2 / 46.3 | 20.6 / 34.4 | 35.3 / 45.4 | 2,253.0 / 2,779.8 | 2,236.8 / 2,092.0 |
| auditorium fade-up-wide | 1 / 1 | 60.0 / 60.0 | 17.9 / 18.0 | 18.7 / 19.7 | 47.4 / 63.4 | 18.2 / 47.6 | 19.7 / 35.0 | 32.8 / 45.7 | 2,038.7 / 2,810.9 | 2,268.1 / 2,156.4 |
| auditorium t1 | 1 / 1 | 59.7 / 59.9 | 19.3 / 19.4 | 30.8 / 25.6 | 50.4 / 65.4 | 21.8 / 49.7 | 23.2 / 34.4 | 36.7 / 46.2 | 2,348.0 / 2,925.7 | 2,343.1 / 2,276.3 |
| auditorium t2 | 1 / 1 | 60.0 / 59.8 | 19.0 / 18.9 | 20.8 / 38.3 | 34.8 / 80.3 | 17.8 / 71.9 | 24.3 / 37.6 | 36.1 / 51.3 | 2,292.0 / 3,113.8 | 2,287.1 / 2,256.2 |
| auditorium t3 | 1 / 1 | 60.0 / 60.0 | 19.2 / 19.3 | 20.1 / 20.6 | 42.1 / 54.8 | 21.9 / 49.5 | 24.6 / 31.8 | 36.4 / 48.5 | 2,351.7 / 2,946.3 | 2,354.8 / 2,292.9 |
| lobby return-cut | 1 / 1 | 49.9 / 58.9 | 18.2 / 18.0 | 221.3 / 41.9 | 90.1 / 108.0 | 80.7 / 113.5 | 19.6 / 20.7 | 32.5 / 29.0 | 2,979.5 / 2,945.7 | 2,409.7 / 2,126.2 |
| lobby settled | 1 / 1 | 60.0 / 60.0 | 17.9 / 17.7 | 18.7 / 18.6 | 79.6 / 77.4 | 64.3 / 78.9 | 23.2 / 22.4 | 37.9 / 25.5 | 2,825.7 / 2,986.0 | 2,177.6 / 2,172.5 |
| lobby zoom-in | 2 / 2 | 59.9 / 59.8 | 17.9 / 17.8 | 38.9 / 45.9 | 65.6 / 69.7 | 59.9 / 68.4 | 22.3 / 23.0 | 33.7 / 40.4 | 2,796.4 / 3,011.6 | 2,194.8 / 2,048.8 |
| lobby close-settled | 1 / 1 | 60.0 / 60.0 | 18.2 / 17.9 | 19.2 / 18.4 | 62.0 / 68.1 | 37.7 / 59.3 | 20.9 / 23.1 | 32.1 / 41.1 | 2,838.3 / 3,045.0 | 2,286.4 / 2,231.4 |
| lobby zoom-out | 2 / 2 | 60.0 / 59.9 | 17.9 / 17.8 | 19.7 / 20.8 | 64.4 / 69.1 | 66.1 / 73.8 | 22.4 / 22.9 | 33.5 / 45.0 | 2,826.1 / 3,121.6 | 2,284.5 / 1,909.5 |
| lobby fly-through | 1 / 1 | 59.8 / 58.8 | 18.5 / 20.7 | 35.7 / 87.3 | 76.1 / 95.9 | 49.6 / 73.0 | 32.7 / 35.8 | 34.2 / 52.6 | 3,212.8 / 3,355.7 | 2,449.2 / 2,172.4 |

### unlimited

8 A and 8 B visits. 8 one-to-one crowd matches within 15%.

| Moment | Windows A/B | FPS A/B | p95 interval A/B, ms | Worst A/B, ms | Renderer CPU A/B, % | GPU process CPU A/B, % | CEF 3D A/B, % | RTX 3D A/B, % | CEF dedicated A/B, MiB | CEF local A/B, MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| auditorium settled | 8 / 8 | 555.1 / 609.1 | 2.4 / 2.5 | 623.0 / 101.5 | 134.8 / 171.9 | 182.8 / 198.5 | 95.7 / 95.3 | 96.1 / 95.7 | 2,931.6 / 3,367.5 | 1,977.4 / 2,529.2 |
| auditorium zoom-in | 8 / 8 | 437.3 / 390.5 | 3.2 / 3.5 | 285.4 / 13.3 | 141.9 / 162.2 | 148.7 / 173.5 | 95.3 / 96.6 | 95.8 / 97.0 | 2,926.4 / 3,149.3 | 2,074.9 / 2,439.7 |
| auditorium zoom-out | 8 / 8 | 396.7 / 340.2 | 3.4 / 4.0 | 218.6 / 11.9 | 136.1 / 160.4 | 146.0 / 161.4 | 96.0 / 96.7 | 96.5 / 97.1 | 2,887.7 / 2,822.0 | 2,103.5 / 2,103.5 |
| auditorium fade-down-zoom | 8 / 8 | 295.5 / 260.1 | 5.3 / 6.0 | 82.2 / 105.2 | 142.9 / 153.0 | 92.7 / 115.8 | 94.3 / 95.9 | 94.7 / 96.2 | 2,389.3 / 2,557.4 | 1,616.3 / 1,858.1 |
| auditorium fade-up-wide | 8 / 8 | 304.7 / 263.5 | 5.3 / 6.0 | 26.0 / 18.8 | 136.2 / 155.7 | 93.3 / 121.7 | 92.4 / 96.6 | 93.0 / 97.0 | 2,374.1 / 2,568.7 | 1,632.8 / 1,847.6 |
| auditorium t1 | 8 / 8 | 309.8 / 299.2 | 6.6 / 6.9 | 29.6 / 21.2 | 160.9 / 179.2 | 131.3 / 167.7 | 93.0 / 92.9 | 94.2 / 94.2 | 2,625.9 / 2,806.4 | 1,968.9 / 2,145.8 |
| auditorium t2 | 8 / 8 | 371.7 / 360.6 | 4.4 / 5.0 | 154.2 / 72.0 | 153.3 / 219.3 | 128.2 / 201.0 | 93.1 / 91.9 | 94.4 / 93.1 | 2,579.8 / 3,306.9 | 1,947.9 / 2,026.0 |
| auditorium t3 | 8 / 8 | 373.7 / 333.1 | 4.8 / 5.3 | 56.3 / 42.7 | 166.6 / 179.0 | 144.2 / 178.0 | 92.9 / 93.1 | 94.2 / 94.4 | 2,664.7 / 3,133.9 | 2,014.3 / 1,953.5 |
| lobby return-cut | 8 / 8 | 89.3 / 178.1 | 11.3 / 9.0 | 5,535.2 / 106.5 | 191.1 / 191.5 | 206.2 / 202.8 | 41.6 / 60.0 | 46.0 / 62.8 | 3,134.6 / 3,119.5 | 2,267.3 / 2,166.2 |
| lobby settled | 8 / 8 | 182.5 / 203.6 | 8.2 / 7.7 | 32.7 / 36.2 | 192.3 / 187.2 | 225.1 / 228.6 | 33.8 / 44.9 | 37.4 / 48.3 | 3,046.8 / 2,986.7 | 2,128.4 / 2,071.3 |
| lobby zoom-in | 16 / 16 | 179.6 / 199.5 | 8.5 / 8.4 | 3,718.9 / 42.1 | 195.5 / 194.5 | 223.4 / 223.6 | 49.5 / 65.8 | 52.1 / 67.4 | 3,078.8 / 3,055.8 | 2,137.8 / 2,173.7 |
| lobby close-settled | 8 / 8 | 202.6 / 221.2 | 8.1 / 6.8 | 24.2 / 14.3 | 201.9 / 193.3 | 208.4 / 219.2 | 64.9 / 84.2 | 66.4 / 85.1 | 3,025.6 / 3,091.3 | 2,118.8 / 2,250.1 |
| lobby zoom-out | 16 / 16 | 191.2 / 191.4 | 8.6 / 8.5 | 37.0 / 49.8 | 189.5 / 189.6 | 225.6 / 223.9 | 42.4 / 42.5 | 44.4 / 45.1 | 3,102.1 / 3,141.5 | 2,207.2 / 2,217.8 |
| lobby fly-through | 8 / 8 | 111.9 / 105.8 | 20.8 / 23.2 | 328.3 / 403.5 | 282.7 / 285.3 | 223.8 / 230.0 | 95.9 / 95.7 | 96.3 / 96.1 | 3,492.8 / 3,533.1 | 2,346.4 / 2,398.0 |

## Handoff

The portable global settings, user settings and WebSocket settings were restored and compared by SHA-256. The original `OwnerCopy2` collection still matched its pre-run digest. Cleanup found no remaining QA listeners on 18780–18789 or job application processes. The two real-load profiles, VLC, the chat browser and the recording guard were never launched for real load.

Outstanding work is two further matched quiet-30 visits per arm, the remainder of the synced-60 quartet, the native lifecycle and delayed-wake checks, and four matched recording visits per arm at both 30 and uncapped. A new run needs disk headroom for the recording, and the original 10 GB floor still applies.

The [accepted visit counters](NOTES-A24-evidence/counters.json.gz), [native trace event timelines](NOTES-A24-evidence/trace-timelines.json.gz), [trace counts](NOTES-A24-evidence/trace-counts.json), [reload measurements](NOTES-A24-evidence/reload-resources.json), [behavior observations](NOTES-A24-evidence/behavior.json) and [coverage and candidate hashes](NOTES-A24-evidence/coverage.json) contain the measured evidence.

## Reproduce the measurements

The controllers are in [tools/keeper-rig](tools/keeper-rig/). From the repository root, `python roxy3d/tools/keeper-rig/materialize.py` stages them under `roxy3d/qa-night/a24`. It obtains unchanged helpers from the pinned job 23 commit. Use the same portable OBS 32.2.2 QA tree, official local OBS request API, OBS-compatible Python runtime with `websockets.sync`, and the repository's existing FFmpeg and real-load film checker.

1. Claim the GPU, start the ordinary usage watcher in the job directory, and check free disk, the QA ports, and that OBS and VLC are closed. Use the full lobby, auditorium and transition art. Keep a private list of any two transition files that needed hydration in `hydrated.json`.
2. Set `A24_PYTHON_ROOT` to the portable-compatible Python dependency directory. With the local WebSocket Python library in `a24/obs-python-lib`, run `node roxy3d/qa-night/a24/prepare.mjs`, then `services.ps1`. The QA relay gets real chat. The QA OBS endpoint authenticates with a disposable local credential.
3. Use `series.ps1 <leg> <first> <last>` for ABBA visits. The corrected quiet-30 series starts at 05. Visits 05 through 08 run the 605-second holds. Run quiet 30 through 16, uncapped (`unlimited`) 01 through 16 and synced 60 01 through 04. The first four visits of this job used an earlier build and are excluded from the tables.
4. Supply the private test movie path and the eight verified recording encoder fields locally. `final-legs.ps1` completes the quiet-30 quartet, checks crowd matches, tests bridge restart and page behavior, and runs real 30 and real uncapped. `check-record.py` checks the native hook, moving screen aperture, recorded NVENC output and VLC's RTX decode counters. Each successfully measured recording is deleted before the next visit.
5. Run `analyze-traces.py`, `report.py` and `evidence-summary.py` to regenerate the tables. `finish.ps1` restores the portable configuration and checks the test process IDs and ports. The public evidence contains aggregate counters and chosen picture evidence. Credentials, profiles, movie paths and recordings stay in the local rig.
