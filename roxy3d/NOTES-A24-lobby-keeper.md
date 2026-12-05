# Job 24 · Lobby return cut

5 Dec 2026 · `experimental/lobby-keep` · Portable OBS 32.2.2 · RTX 3050, 6,144 MiB

**Hold promotion. Keep the keeper opt-in on the experimental branch.** At the owner's 30 fps source rate, the keeper shortened the median of each visit's longest raw-cut callback gap from **309.0 to 59.8 ms** while recording (5 crowd-matched pairs). Quiet 30 improved from **248.2 to 36.4 ms**. After at least ten minutes away, quiet 30 improved from **305.8 to 89.4 ms**. Under uncapped recording load the matched medians were **327.7 / 45.8 ms** (baseline / keeper).

The return can still put a visibly held lobby on program. Through the six keeper recordings at 30 fps, the first substantial change in the program image took **100–183 ms** after the lobby first appeared. The loaded auditorium at uncapped ran at **254.2 / 172.3 fps** while settled and **173.2 / 143.7 fps** during lights-down with a zoom. A faster callback does help at the owner's rate, but the recording and auditorium headroom both matter to the promotion decision.

## Raw return cuts

A lets OBS hide the lobby. B keeps the same lobby source shown off-canvas and pauses it while the auditorium or fullscreen film is on program. Each observation is the longest lobby callback interval in one return window. All measured recordings appear under **All**. **Matched** uses image-comparable visits with lobby crowds within 15%. Recording-30 visit 01-A showed text substitutes for most auditorium heads in the wide and close views. It is included in the all-visit results. Visit 05-A supplied a baseline with image heads for the visual comparison.

| Load and source rate | Off program | Selection | Visits A / B | Median A / B, ms | p95 A / B, ms | Worst A / B, ms |
| --- | --- | --- | --- | --- | --- | --- |
| Quiet 30 | 20 s | All | 8 / 8 | 248.2 / 36.4 | 311.1 / 50.6 | 311.1 / 50.6 |
| Quiet 30 | 20 s | Matched | 8 / 8 | 248.2 / 36.4 | 311.1 / 50.6 | 311.1 / 50.6 |
| Quiet 30 | ≥605 s | All | 2 / 2 | 305.8 / 89.4 | 309.3 / 116.4 | 309.3 / 116.4 |
| Quiet 30 | ≥605 s | Matched | 2 / 2 | 305.8 / 89.4 | 309.3 / 116.4 | 309.3 / 116.4 |
| Quiet synced 60 | 20 s | All | 2 / 2 | 234.8 / 33.9 | 248.2 / 41.9 | 248.2 / 41.9 |
| Quiet synced 60 | 20 s | Matched | 2 / 2 | 234.8 / 33.9 | 248.2 / 41.9 | 248.2 / 41.9 |
| Quiet uncapped | 20 s | All | 8 / 8 | 309.1 / 23.1 | 5,535.2 / 106.5 | 5,535.2 / 106.5 |
| Quiet uncapped | 20 s | Matched | 8 / 8 | 309.1 / 23.1 | 5,535.2 / 106.5 | 5,535.2 / 106.5 |
| Recording 30 | 20 s | All | 6 / 6 | 315.3 / 49.6 | 397.2 / 70.0 | 397.2 / 70.0 |
| Recording 30 | 20 s | Matched | 5 / 5 | 309.0 / 59.8 | 324.9 / 70.0 | 324.9 / 70.0 |
| Recording uncapped | 20 s | All | 4 / 4 | 327.7 / 45.8 | 1,128.3 / 98.1 | 1,128.3 / 98.1 |
| Recording uncapped | 20 s | Matched | 4 / 4 | 327.7 / 45.8 | 1,128.3 / 98.1 | 1,128.3 / 98.1 |

At these sample sizes nearest-rank p95 is the observed maximum. The 5,535.2 ms uncapped baseline gap occurred in `unlimited-01-A`, whose nominal 1.8-second return window stretched to 7.168 seconds. A separate traced return in the same visit measured 481.6 ms. The cause of the multi-second stall is unresolved.

## Chromium work inside the longest gap

| Probe | Walkers | Longest gap, ms | Gap start after mark, ms | Decode workers | Image decodes | Image uploads | Raster tasks |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 30-07-B-long | 56 | 116.4 | 173.6 | 17 | 17 | 21 | 53 |
| 30-08-A-long | 61 | 302.2 | 76.8 | 255 | 251 | 289 | 467 |
| 30-09-A | 38 | 248.0 | 26.4 | 253 | 235 | 266 | 283 |
| 30-10-B | 45 | 37.5 | 98.1 | 2 | 2 | 3 | 34 |
| real30-01-A | 62 | 290.1 | 48.1 | 277 | 274 | 289 | 299 |
| real30-02-B | 56 | 50.8 | 49.9 | 10 | 10 | 14 | 47 |
| realunlimited-01-A | 61 | 248.7 | 26.2 | 315 | 303 | 311 | 272 |
| realunlimited-02-B | 55 | 24.8 | 917.4 | 5 | 5 | 6 | 39 |
| unlimited-01-A | 51 | 481.6 | 47.4 | 336 | 306 | 316 | 309 |
| unlimited-02-B | 52 | 17.6 | 15.4 | 3 | 3 | 0 | 4 |

Under uncapped recording load the baseline and keeper traces contained 303 and 5 image decodes in the longest gap, respectively. The short quiet uncapped trace pair had 51 and 52 walkers. Its longest gaps contained 306 and 3 image decodes and 309 and 4 raster tasks. The keeper still did work after ten minutes, with 17 decodes and 53 raster tasks. The short 30 fps traces had 38 and 45 walkers, outside the 15% matching band.

## Memory and auditorium headroom

| Load and source rate | Settled CEF dedicated A / B, MiB | Settled CEF local A / B, MiB | Settled CEF nonlocal A / B, MiB | Peak board A / B, MiB | Board headroom A / B, MiB |
| --- | --- | --- | --- | --- | --- |
| Quiet 30 | 2,449.9 / 3,190.0 | 2,443.8 / 2,457.3 | 264.6 / 206.4 | 5,618.0 / 5,434.0 | 526.0 / 710.0 |
| Quiet synced 60 | 2,447.7 / 3,115.6 | 2,442.9 / 2,349.3 | 256.9 / 277.3 | 5,417.0 / 5,437.0 | 727.0 / 707.0 |
| Quiet uncapped | 2,931.6 / 3,367.5 | 1,977.4 / 2,529.2 | 292.6 / 274.5 | 4,872.0 / 4,781.0 | 1,272.0 / 1,363.0 |
| Recording 30 | 3,042.8 / 3,263.7 | 1,561.4 / 1,745.2 | 162.9 / 184.1 | 5,477.0 / 5,605.0 | 667.0 / 539.0 |
| Recording uncapped | 3,198.9 / 3,457.5 | 1,725.0 / 1,837.5 | 231.7 / 223.5 | 5,433.0 / 5,601.0 | 711.0 / 543.0 |

With recording running, the keeper's highest sampled board usage was **5,605 of 6,144 MiB**. In the settled auditorium at recording 30, GPU-process CPU was 12.6 / 12.0% of a core and CEF 3D was 10.9 / 11.6%. The corresponding uncapped figures were 130.4 / 119.1% and 79.8 / 81.5%. Values are A / B.

Quiet uncapped, the settled keeper used 551.8 MiB more locally resident CEF memory. Auditorium fade-down and fade-up throughput fell 12.0% and 13.5%. Under recording load, the uncapped fade-up ran at 213.0 / 173.1 fps. Lobby zoom-out ran at 126.7 / 116.0 fps and the fly-through at 45.1 / 57.4 fps. The per-moment tables include the worst intervals and T1/T2/T3.

Both arms used nonlocal memory. The table gives peak nonlocal CEF usage over all completed recording visits and OBS render/output skips summed over matched measurement windows. NVIDIA sampled total-board occupancy, including other desktop applications, about every two seconds. There were no recorded OBS GPU errors. Nonlocal residency and reduced free board memory show pressure, but the rig did not trace driver evictions or page faults, so a stall cannot be attributed to paging from these readings.

| Recording rate | Arm | Peak CEF nonlocal, MiB | Render skips / frames | Output skips / frames |
|---|---|---:|---:|---:|
| 30 | A | 388.3 | 0 / 44,174 | 0 / 44,175 |
| 30 | B | 337.7 | 2 / 44,271 | 2 / 44,270 |
| Uncapped | A | 362.0 | 11 / 48,298 | 11 / 48,297 |
| Uncapped | B | 352.0 | 8 / 50,620 | 8 / 50,619 |

## Behavior and recorded program output

| Check | Observation |
|---|---|
| Keeper creation, opt-out and visible source | Both target scenes contained exactly one keeper. Editing the actual source URL removed both. Restoring `keep=1` restored one per scene. A visible quarter-size lobby reference kept the page awake. |
| Native restart, reconnect and collection reload | Restarting the bridge cleared an interrupted +400 warm-up and retained the +800 keeper in each scene. After reconnect, native collection A had zero keepers. Reloading B restored one per scene with the same item IDs. |
| Panel returns and screen shots | All three executions of the QA panel's Cut-to-lobby handler reached the lobby with both keepers intact. The timed fly-throughs reached their native cut. The first long-hold A/B pair predates T1/T2/T3 instrumentation. The per-moment tables give the measured shot counts. |
| Quiet state | The lobby stayed awake during each observed fly-through. With an intentionally delayed bridge wake, CEF delivered the native scene event first. The subsequent settled-state message returned the off-program lobby to quiet. Replacing both videos' sources while quiet left each paused at zero. Both advanced after returning. |
| Usual transition and automatic filter | During the recorded 3,000 ms Fade the lobby woke within 2 ms of the scene request, held look 11 off program and returned on the expected current look 8. On the recording clock, the dissolve crossed 5%, 50% and 95% at 400, 2,133 and 3,233 ms. The lobby was awake at the end. |

VLC played a 3840×2160 HEVC film from the owner's Z: drive with RTX hardware decoding. Portable OBS used the eight verified NVENC encoder settings from the owner's recording configuration and captured VLC through native shared-texture Game Capture. All 20 recordings passed the film-aperture check. The mean hardware-decode utilization per visit ranged from 7.6% to 10.2%. Edge was open on DGG chat. Each recording was deleted after decoding and measurement.

**The first keeper frame can look frozen.** At the room edge the recorded program switched directly from the auditorium to a populated lobby. The keeper preserved the heads, rain and chat bubbles that were already present. Minute codec-level differences can register on the next output frame while the characters, umbrellas and glass still look stationary. In recording-30 keeper visits, at least 1% of the room image first changed substantially 6–11 output slots after the cut. In the illustrated uncapped keeper visit 03-B that took 15 slots (250 ms). Rain, moving walkers and animated emotes are visible in the later native frames. The room callback gap measures a different interval from the time until a changed browser surface reaches program.

The table below compares each program slot to the first visible lobby slot after scaling to 240×135 and applying a one-pixel Gaussian blur. A changed pixel has mean absolute RGB difference above 10/255. The reported time is when at least 1% of the image meets that threshold. A camera or filter change also counts. The retained strips cover 200 ms. Later full decodes searched one second. A small subject can move below this threshold. Across keeper visits the longest near-static run in the full decoded window, using the separate sensitive threshold below, was 216.7 ms. No black intervening frame was detected in the decoded returns.

| Recorded visit | First substantial program change, ms | Source |
|---|---:|---|
| real30-01-A | — | early end-look detector, native strip unavailable |
| real30-02-B | 117 | retained filmstrip |
| real30-03-B | 133 | retained filmstrip |
| real30-04-A | 17 | retained filmstrip |
| real30-05-A | 17 | retained filmstrip |
| real30-06-B | 133 | retained filmstrip |
| real30-07-B | 100 | retained filmstrip |
| real30-08-A | 17 | retained filmstrip |
| real30-09-A | 50 | retained filmstrip |
| real30-10-B | 150 | retained filmstrip |
| real30-11-B | 183 | retained filmstrip |
| real30-12-A | 33 | retained filmstrip |
| realunlimited-01-A | >200 | retained filmstrip |
| realunlimited-02-B | >200 | retained filmstrip |
| realunlimited-03-B | 250 | decoded output |
| realunlimited-04-A | 617 | decoded output |
| realunlimited-05-A | 100 | decoded output |
| realunlimited-06-B | 100 | decoded output |
| realunlimited-07-B | 200 | decoded output |
| realunlimited-08-A | 750 | decoded output |

The early end-look detector sometimes found a filter change after the actual cut. The consecutive strips for 30-03-B and 30-04-A show the earlier direct room switch and supply the native-edge measurement above. The first baseline recording did not retain the necessary strip. [Frame-change measurements for the retained cut strips](NOTES-A24-evidence/program-motion.json).

Both layer videos advanced between the two post-return snapshots on every keeper recording. The baseline loop added zero frames during the uncapped 05-A snapshot interval. In uncapped 07-B the film aperture changed only 0.04 luma units over the sampled pair. The native capture hook and hardware decode were active.

[Raw cut, consecutive output frames](NOTES-A24-evidence/raw-return.jpg) · [Native detail across the return, realunlimited-03-B](NOTES-A24-evidence/return-detail.jpg) · [Recorded usual Fade](NOTES-A24-evidence/usual-fade.jpg)

The full-resolution QA views cover wide, 2.6× close and, in the auditorium, a zoom during the lighting fade. The two rooms in each comparison show the same art, clear image heads and rain. Real chatters and the tracked camera subject change between visits. [Lobby comparison](NOTES-A24-evidence/lobby-recording-views.jpg) · [Auditorium comparison](NOTES-A24-evidence/auditorium-recording-views.jpg)

| Visit | Initial near-static, ms | Longest near-static, ms | Black frames at cut | Visible heads after return | Walkers moving | CSS emotes advancing | Loop / rain new frames | Visible bubbles |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| real30-01-A | — | 33.3 | 0 | 54 | 16 | 4 | 9 / 9 | 10 |
| real30-02-B | 16.7 | 50.0 | 0 | 49 | 13 | 3 | 9 / 9 | 1 |
| real30-03-B | — | 66.7 | 0 | 51 | 12 | 8 | 9 / 8 | 8 |
| real30-04-A | — | 66.7 | 0 | 54 | 16 | 4 | 12 / 9 | 9 |
| real30-05-A | 16.7 | 133.3 | 0 | 50 | 11 | 9 | 9 / 8 | 9 |
| real30-06-B | 16.7 | 66.7 | 0 | 54 | 19 | 8 | 10 / 9 | 8 |
| real30-07-B | 16.7 | 33.3 | 0 | 53 | 9 | 11 | 8 / 8 | 10 |
| real30-08-A | 16.7 | 200.0 | 0 | 54 | 31 | 5 | 9 / 9 | 11 |
| real30-09-A | 16.7 | 266.7 | 0 | 54 | 25 | 8 | 8 / 9 | 8 |
| real30-10-B | 16.7 | 50.0 | 0 | 53 | 18 | 5 | 8 / 9 | 9 |
| real30-11-B | 16.7 | 66.7 | 0 | 55 | 22 | 10 | 9 / 8 | 9 |
| real30-12-A | 16.7 | 200.0 | 0 | 46 | 32 | 5 | 10 / 9 | 11 |
| realunlimited-01-A | 16.7 | 616.7 | 0 | 52 | 22 | 6 | 18 / 8 | 9 |
| realunlimited-02-B | 16.7 | 200.0 | 0 | 50 | 15 | 4 | 7 / 11 | 10 |
| realunlimited-03-B | 16.7 | 150.0 | 0 | 55 | 19 | 10 | 14 / 12 | 9 |
| realunlimited-04-A | 16.7 | 233.3 | 0 | 55 | 21 | 7 | 6 / 4 | 8 |
| realunlimited-05-A | 16.7 | 150.0 | 0 | 55 | 11 | 9 | 0 / 3 | 8 |
| realunlimited-06-B | 16.7 | 100.0 | 0 | 54 | 11 | 9 | 9 / 1 | 10 |
| realunlimited-07-B | 16.7 | 216.7 | 0 | 43 | 39 | 5 | 1 / 1 | 9 |
| realunlimited-08-A | 16.7 | 400.0 | 0 | 47 | 15 | 9 | 12 / 8 | 9 |

Near-static is a mean difference below 0.25/255 on a 320×180 decode of 60 fps program output. This sensitive whole-frame threshold can register compression noise. The filmstrip comparison above uses a separate threshold for visible change. An empty initial value marks an early detector that located the settled filter instead of the native cut. Head, pose, CSS animation and bubble counts come from the page snapshots at the end of the nominal 1.8-second return window and approximately 350 ms later. Loop and rain values count decoded video frames in the same interval. Bubbles depend on actual chat traffic.

### Off-program browser reload

Reloading the lobby while the auditorium was on program left it awake. At 30 fps, two 9.003-second windows had 22 and 23 visible heads. The lobby main thread rose from 22.2 to 137.7 ms per second, CEF GPU-process CPU from 16.5% to 40.8% of one core and CEF 3D from 15.2% to 25.8%.

| Uncapped window | Walkers | Lobby main thread, ms/s | Auditorium fps | Worst auditorium interval, ms |
|---|---:|---:|---:|---:|
| Quiet before reload | 49 | 27.0 | 616.1 | 6.3 |
| Awake after reload | 50 | 827.0 | 398.3 | 6.1 |
| Quiet after the next return and departure | 49 | 16.5 | 517.9 | 20.7 |

The first uncapped diagnostic timed out waiting for background-video progress. The repeat waited for populated room art and sampled each video's actual state. Both layer videos were paused while quiet and unpaused after reload.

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

## Visit coverage

| Load and source rate | Arm | Visits | Matched visits | Incoming messages | Page errors | OBS GPU errors |
| --- | --- | --- | --- | --- | --- | --- |
| Quiet 30 | A | 8 | 8 | 1675 | 0 | 0 |
| Quiet 30 | B | 8 | 8 | 1618 | 0 | 0 |
| Quiet synced 60 | A | 2 | 2 | 454 | 0 | 0 |
| Quiet synced 60 | B | 2 | 2 | 459 | 0 | 0 |
| Quiet uncapped | A | 8 | 8 | 1064 | 0 | 0 |
| Quiet uncapped | B | 8 | 8 | 1113 | 0 | 0 |
| Recording 30 | A | 6 | 5 | 2931 | 0 | 0 |
| Recording 30 | B | 6 | 5 | 1590 | 0 | 0 |
| Recording uncapped | A | 4 | 4 | 1308 | 0 | 0 |
| Recording uncapped | B | 4 | 4 | 1781 | 0 | 0 |

| Load and source rate | Arm | Visit number = median DOM walkers |
| --- | --- | --- |
| Quiet 30 | A | 05=58, 08=55, 09=39.5, 12=44.5, 13=43.5, 16=48.5, 17=57, 20=60 |
| Quiet 30 | B | 06=50, 07=51, 10=46, 11=47.5, 14=45, 15=45.5, 18=53.5, 19=56.5 |
| Quiet synced 60 | A | 01=46, 04=60 |
| Quiet synced 60 | B | 02=45.5, 03=58 |
| Quiet uncapped | A | 01=49, 04=42, 05=44.5, 08=46, 09=46, 12=44, 13=44, 16=44.5 |
| Quiet uncapped | B | 02=50, 03=47, 06=44.5, 07=46, 10=43.5, 11=45.5, 14=45, 15=44 |
| Recording 30 | A | 01=58, 04=56, 05=55.5, 08=59, 09=61, 12=60.5 |
| Recording 30 | B | 02=53, 03=55, 06=56, 07=54, 10=57, 11=58 |
| Recording uncapped | A | 01=52, 04=56.5, 05=56.5, 08=52 |
| Recording uncapped | B | 02=52, 03=50, 06=57.5, 07=61.5 |

## Results by moment

### 30

8 A and 8 B visits. 8 one-to-one crowd matches within 15%.

| Moment | Windows A/B | FPS A/B | p95 interval A/B, ms | Worst A/B, ms | Renderer CPU A/B, % | GPU process CPU A/B, % | CEF 3D A/B, % | RTX 3D A/B, % | CEF dedicated A/B, MiB | CEF local A/B, MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| auditorium settled | 8 / 8 | 30.0 / 30.0 | 34.6 / 34.5 | 40.8 / 35.4 | 17.3 / 18.8 | 11.1 / 23.3 | 8.3 / 14.7 | 23.5 / 23.7 | 2,449.9 / 3,190.0 | 2,443.8 / 2,457.3 |
| auditorium zoom-in | 8 / 8 | 30.0 / 30.0 | 34.5 / 34.5 | 38.0 / 40.0 | 15.8 / 21.6 | 11.6 / 27.7 | 9.0 / 16.0 | 23.4 / 24.4 | 2,488.1 / 3,139.2 | 2,448.9 / 2,522.1 |
| auditorium zoom-out | 8 / 8 | 30.0 / 30.0 | 34.5 / 34.5 | 37.3 / 42.8 | 16.9 / 22.5 | 14.2 / 23.7 | 9.4 / 15.0 | 24.3 / 24.5 | 2,540.5 / 3,084.8 | 2,478.7 / 2,460.6 |
| auditorium fade-down-zoom | 8 / 8 | 30.0 / 30.0 | 35.1 / 35.0 | 43.6 / 43.6 | 31.8 / 36.6 | 11.6 / 27.9 | 8.3 / 15.6 | 23.7 / 23.5 | 2,199.3 / 2,740.7 | 2,100.0 / 2,071.3 |
| auditorium fade-up-wide | 8 / 8 | 30.0 / 30.0 | 35.1 / 35.0 | 128.9 / 40.8 | 30.7 / 36.5 | 13.1 / 25.1 | 9.4 / 17.4 | 22.7 / 23.5 | 2,210.9 / 2,735.3 | 2,112.7 / 2,130.4 |
| lobby long-return-cut | 2 / 2 | 24.1 / 28.3 | 80.7 / 43.8 | 309.3 / 116.4 | 114.4 / — | 102.9 / — | 11.0 / — | — / — | 2,460.0 / — | 2,341.9 / 1,952.9 |
| lobby return-cut | 8 / 8 | 26.0 / 30.0 | 36.6 / 34.5 | 311.1 / 50.6 | 57.1 / 44.1 | 55.9 / 52.3 | 11.9 / 14.8 | 25.1 / 24.5 | 2,888.1 / 3,034.8 | 2,200.3 / 2,259.4 |
| lobby settled | 8 / 8 | 30.0 / 30.0 | 34.6 / 34.4 | 37.0 / 36.2 | 41.0 / 45.5 | 43.7 / 43.5 | 11.6 / 13.1 | 29.4 / 25.0 | 2,806.8 / 2,981.3 | 2,209.9 / 2,205.2 |
| lobby zoom-in | 16 / 16 | 30.0 / 30.0 | 34.7 / 34.4 | 57.4 / 55.1 | 42.9 / 40.1 | 38.6 / 37.5 | 12.2 / 12.1 | 32.9 / 27.8 | 2,806.2 / 3,057.0 | 2,266.8 / 2,284.4 |
| lobby close-settled | 8 / 8 | 30.0 / 30.0 | 34.6 / 34.4 | 35.7 / 36.9 | 40.2 / 37.4 | 31.3 / 31.3 | 12.2 / 11.8 | 30.9 / 30.9 | 2,874.9 / 3,138.3 | 2,311.0 / 2,224.9 |
| lobby zoom-out | 16 / 16 | 30.0 / 30.0 | 34.6 / 34.4 | 53.9 / 36.5 | 42.9 / 40.0 | 40.3 / 40.6 | 11.6 / 11.9 | 27.0 / 26.7 | 2,888.8 / 3,066.0 | 2,313.5 / 2,277.6 |
| lobby fly-through | 8 / 8 | 30.0 / 30.0 | 34.7 / 34.5 | 101.4 / 98.2 | 45.7 / 48.7 | 33.6 / 33.9 | 18.5 / 17.4 | 31.4 / 24.6 | 3,312.8 / 3,282.3 | 2,309.5 / 2,215.7 |
| auditorium t1 | 7 / 7 | 29.9 / 29.9 | 35.2 / 35.2 | 59.9 / 46.3 | 35.5 / 40.0 | 13.0 / 27.1 | 11.0 / 17.8 | 27.4 / 27.6 | 2,293.9 / 2,896.5 | 2,269.3 / 2,271.4 |
| auditorium t2 | 7 / 7 | 30.0 / 30.0 | 34.6 / 34.6 | 48.1 / 85.3 | 18.9 / 41.5 | 11.3 / 40.8 | 9.1 / 19.7 | 21.8 / 27.4 | 2,356.4 / 3,215.4 | 2,332.9 / 2,257.5 |
| auditorium t3 | 7 / 7 | 30.0 / 30.0 | 34.6 / 34.6 | 38.1 / 43.5 | 25.8 / 31.1 | 10.9 / 29.4 | 9.4 / 19.4 | 22.5 / 27.2 | 2,302.6 / 3,062.8 | 2,297.8 / 2,281.3 |

### 60

2 A and 2 B visits. 2 one-to-one crowd matches within 15%.

| Moment | Windows A/B | FPS A/B | p95 interval A/B, ms | Worst A/B, ms | Renderer CPU A/B, % | GPU process CPU A/B, % | CEF 3D A/B, % | RTX 3D A/B, % | CEF dedicated A/B, MiB | CEF local A/B, MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| auditorium settled | 2 / 2 | 60.0 / 60.0 | 17.9 / 17.8 | 18.6 / 20.1 | 20.8 / 39.5 | 16.8 / 40.1 | 18.8 / 31.9 | 28.8 / 47.6 | 2,447.7 / 3,115.6 | 2,442.9 / 2,349.3 |
| auditorium zoom-in | 2 / 2 | 60.0 / 60.0 | 17.9 / 17.7 | 19.5 / 18.9 | 27.9 / 38.0 | 17.6 / 39.9 | 21.1 / 30.6 | 31.0 / 47.1 | 2,514.1 / 3,124.1 | 2,509.3 / 2,399.4 |
| auditorium zoom-out | 2 / 2 | 60.0 / 60.0 | 17.8 / 17.7 | 19.5 / 18.5 | 21.8 / 40.2 | 23.3 / 45.9 | 23.0 / 31.4 | 32.5 / 47.5 | 2,467.1 / 3,117.0 | 2,465.1 / 2,437.0 |
| auditorium fade-down-zoom | 2 / 2 | 60.0 / 60.0 | 18.0 / 18.1 | 27.1 / 27.9 | 44.2 / 60.5 | 20.8 / 42.4 | 22.6 / 31.3 | 31.2 / 47.0 | 2,179.1 / 2,688.5 | 2,168.7 / 1,996.5 |
| auditorium fade-up-wide | 2 / 2 | 60.0 / 60.0 | 17.9 / 17.8 | 18.8 / 19.9 | 40.5 / 56.8 | 18.8 / 45.0 | 21.3 / 31.5 | 28.5 / 47.0 | 2,076.0 / 2,722.0 | 2,188.3 / 2,047.0 |
| auditorium t1 | 2 / 2 | 59.8 / 59.9 | 19.3 / 19.4 | 30.8 / 25.6 | 46.2 / 61.2 | 23.2 / 46.7 | 25.0 / 31.8 | 32.9 / 47.5 | 2,291.1 / 2,850.4 | 2,285.6 / 2,177.4 |
| auditorium t2 | 2 / 2 | 60.0 / 59.8 | 18.9 / 18.9 | 36.0 / 44.1 | 33.7 / 83.8 | 19.7 / 73.4 | 22.9 / 36.6 | 29.6 / 50.0 | 2,301.3 / 3,154.4 | 2,296.4 / 2,249.8 |
| auditorium t3 | 2 / 2 | 60.0 / 60.0 | 19.3 / 19.3 | 21.5 / 20.6 | 42.4 / 58.2 | 23.6 / 48.2 | 23.4 / 32.2 | 30.0 / 46.2 | 2,375.5 / 3,095.5 | 2,374.5 / 2,307.2 |
| lobby return-cut | 2 / 2 | 49.9 / 59.4 | 18.9 / 18.5 | 248.2 / 41.9 | 89.3 / 96.7 | 92.9 / 99.7 | 21.2 / 21.4 | 29.1 / 33.3 | 2,953.2 / 3,055.1 | 1,915.2 / 2,172.6 |
| lobby settled | 2 / 2 | 60.0 / 60.0 | 18.2 / 17.8 | 19.1 / 20.2 | 81.2 / 79.2 | 75.1 / 77.8 | 23.5 / 22.0 | 32.3 / 31.6 | 2,805.4 / 3,061.2 | 2,108.9 / 2,257.9 |
| lobby zoom-in | 4 / 4 | 59.9 / 59.6 | 18.0 / 19.8 | 45.7 / 45.9 | 71.9 / 74.4 | 67.3 / 68.9 | 24.2 / 23.0 | 33.7 / 36.9 | 2,859.0 / 3,129.7 | 2,178.6 / 2,229.8 |
| lobby close-settled | 2 / 2 | 60.1 / 60.0 | 18.2 / 20.1 | 19.2 / 21.6 | 70.4 / 68.2 | 51.6 / 60.7 | 22.1 / 21.8 | 28.2 / 37.2 | 2,902.0 / 3,136.7 | 2,242.0 / 2,316.6 |
| lobby zoom-out | 4 / 4 | 60.0 / 59.9 | 20.2 / 20.4 | 23.6 / 35.7 | 69.2 / 73.3 | 69.1 / 76.3 | 22.6 / 22.2 | 32.9 / 42.0 | 2,894.8 / 3,214.4 | 2,260.7 / 2,225.9 |
| lobby fly-through | 2 / 2 | 59.8 / 59.4 | 19.5 / 20.0 | 54.6 / 87.3 | 82.0 / 91.7 | 56.2 / 66.5 | 35.1 / 35.6 | 36.4 / 47.3 | 3,235.8 / 3,267.3 | 2,365.4 / 2,350.0 |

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

### real30

6 A and 6 B visits. 5 one-to-one crowd matches within 15%.

| Moment | Windows A/B | FPS A/B | p95 interval A/B, ms | Worst A/B, ms | Renderer CPU A/B, % | GPU process CPU A/B, % | CEF 3D A/B, % | RTX 3D A/B, % | CEF dedicated A/B, MiB | CEF local A/B, MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| auditorium settled | 5 / 5 | 29.9 / 30.0 | 37.5 / 34.8 | 52.6 / 35.8 | 32.6 / 35.8 | 12.6 / 12.0 | 10.9 / 11.6 | 21.7 / 24.5 | 3,042.8 / 3,263.7 | 1,561.4 / 1,745.2 |
| auditorium zoom-in | 5 / 5 | 30.1 / 30.0 | 34.9 / 34.6 | 37.8 / 37.8 | 30.8 / 22.4 | 16.7 / 14.0 | 10.7 / 11.6 | 24.1 / 22.5 | 3,126.7 / 3,311.6 | 1,661.4 / 1,698.2 |
| auditorium zoom-out | 5 / 5 | 30.0 / 30.0 | 34.6 / 34.7 | 36.4 / 41.5 | 17.6 / 18.1 | 12.9 / 17.3 | 10.8 / 10.8 | 24.0 / 23.4 | 2,920.3 / 3,019.9 | 1,559.5 / 1,538.7 |
| auditorium fade-down-zoom | 5 / 5 | 30.0 / 30.0 | 35.6 / 35.5 | 42.7 / 38.5 | — / 32.1 | — / 15.3 | — / 12.6 | — / 23.3 | — / 3,038.4 | 1,299.1 / 1,646.3 |
| auditorium fade-up-wide | 5 / 5 | 30.0 / 30.0 | 35.6 / 35.4 | 40.0 / 41.8 | 35.5 / 33.5 | 14.6 / 17.7 | 11.2 / 11.6 | 24.0 / 22.7 | 2,666.1 / 2,852.4 | 1,114.3 / 1,567.8 |
| auditorium t1 | 5 / 5 | 29.8 / 29.8 | 35.6 / 35.4 | 43.1 / 42.7 | 38.0 / 38.4 | 13.2 / 17.1 | 9.9 / 10.9 | 22.1 / 21.4 | 2,563.8 / 2,911.0 | 1,247.6 / 1,549.5 |
| auditorium t2 | 5 / 5 | 30.0 / 29.9 | 34.7 / 35.0 | 55.2 / 99.3 | 23.8 / 31.6 | 11.8 / 23.9 | 9.0 / 12.7 | 24.0 / 21.8 | 2,445.2 / 3,090.9 | 1,160.0 / 1,815.5 |
| auditorium t3 | 5 / 5 | 30.0 / 30.0 | 34.7 / 34.9 | 36.6 / 37.9 | 27.5 / 30.4 | 12.9 / 23.3 | 8.3 / 14.8 | 22.2 / 20.6 | 2,459.4 / 3,002.1 | 1,224.4 / 1,720.5 |
| lobby return-cut | 5 / 5 | 24.8 / 29.7 | 51.6 / 34.7 | 324.9 / 70.0 | 73.2 / 65.1 | 84.2 / 77.7 | 10.5 / 15.1 | 30.0 / 33.3 | 3,034.7 / 2,929.6 | 1,669.4 / 1,554.9 |
| lobby settled | 5 / 5 | 30.0 / 30.0 | 35.2 / 34.5 | 37.3 / 47.5 | 62.3 / 58.8 | 66.9 / 57.9 | 12.9 / 12.4 | 28.9 / 29.7 | 3,120.7 / 2,855.7 | 1,741.9 / 1,818.2 |
| lobby zoom-in | 10 / 10 | 30.0 / 30.0 | 35.0 / 34.4 | 49.7 / 35.3 | 48.9 / 41.7 | 45.4 / 37.2 | 12.2 / 11.0 | 29.4 / 30.8 | 2,978.6 / 2,922.8 | 1,580.1 / 1,799.8 |
| lobby close-settled | 5 / 5 | 30.0 / 30.0 | 35.1 / 34.4 | 36.2 / 35.0 | 49.2 / 44.8 | 48.1 / 38.1 | 11.4 / 10.9 | 29.5 / 31.8 | 3,034.0 / 2,992.6 | 1,558.5 / 1,727.5 |
| lobby zoom-out | 10 / 10 | 30.0 / 30.0 | 34.9 / 34.4 | 42.0 / 55.9 | 50.2 / 52.7 | 49.1 / 47.0 | 12.2 / 10.9 | 30.5 / 31.6 | 3,040.6 / 2,976.9 | 1,799.5 / 1,766.6 |
| lobby fly-through | 5 / 5 | 30.0 / 30.0 | 35.0 / 34.8 | 62.2 / 67.7 | 53.3 / 54.7 | 38.7 / 38.0 | 15.2 / 17.0 | 27.1 / 35.0 | 3,104.4 / 3,100.9 | 1,895.1 / 1,887.1 |

### realunlimited

4 A and 4 B visits. 4 one-to-one crowd matches within 15%.

| Moment | Windows A/B | FPS A/B | p95 interval A/B, ms | Worst A/B, ms | Renderer CPU A/B, % | GPU process CPU A/B, % | CEF 3D A/B, % | RTX 3D A/B, % | CEF dedicated A/B, MiB | CEF local A/B, MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| auditorium settled | 4 / 4 | 254.2 / 172.3 | 5.7 / 10.2 | 363.4 / 20.7 | 125.0 / 167.4 | 130.4 / 119.1 | 79.8 / 81.5 | 84.5 / 86.1 | 3,198.9 / 3,457.5 | 1,725.0 / 1,837.5 |
| auditorium zoom-in | 4 / 4 | 242.0 / 250.2 | 7.4 / 5.9 | 669.2 / 17.5 | 138.4 / 170.4 | 101.2 / 158.6 | 81.1 / 82.0 | 84.8 / 87.3 | 3,166.0 / 3,231.1 | 1,654.5 / 1,853.9 |
| auditorium zoom-out | 4 / 4 | 257.9 / 202.5 | 5.2 / 7.0 | 136.0 / 101.4 | 142.0 / 177.9 | 128.2 / 167.3 | 81.0 / 81.9 | 86.1 / 86.9 | 2,865.6 / 3,095.3 | 1,391.6 / 1,791.9 |
| auditorium fade-down-zoom | 4 / 4 | 173.2 / 143.7 | 9.0 / 11.7 | 22.0 / 24.2 | — / — | — / — | — / — | — / — | — / — | 1,427.0 / 1,766.7 |
| auditorium fade-up-wide | 4 / 4 | 213.0 / 173.1 | 7.3 / 9.2 | 121.0 / 23.0 | 138.2 / 156.3 | 100.8 / 143.1 | 81.2 / 79.9 | 86.8 / 86.0 | 2,815.1 / 3,017.6 | 1,218.0 / 1,820.1 |
| auditorium t1 | 4 / 4 | 232.7 / 203.9 | 8.7 / 9.7 | 73.7 / 36.8 | 161.4 / 181.3 | 113.4 / 156.7 | 80.8 / 79.8 | 84.9 / 85.8 | 2,594.9 / 3,012.8 | 1,298.1 / 1,785.4 |
| auditorium t2 | 4 / 4 | 302.3 / 236.4 | 5.4 / 6.9 | 42.8 / 47.7 | 141.6 / 239.6 | 101.8 / 194.6 | 80.9 / 39.2 | 86.1 / 53.0 | 2,479.7 / 3,119.3 | 1,174.3 / 1,823.8 |
| auditorium t3 | 4 / 4 | 308.7 / 245.5 | 5.4 / 7.0 | 43.4 / 44.2 | 170.9 / 181.9 | 129.9 / 153.9 | 81.2 / 81.0 | 85.5 / 85.4 | 2,658.0 / 2,929.9 | 1,380.9 / 1,748.1 |
| lobby return-cut | 4 / 4 | 63.4 / 83.5 | 25.0 / 25.9 | 1,128.3 / 98.1 | 178.2 / 187.1 | 203.1 / 199.0 | 49.2 / 41.2 | 59.1 / 51.3 | 2,842.7 / 3,015.4 | 1,709.5 / 1,522.9 |
| lobby settled | 4 / 4 | 137.5 / 109.3 | 10.7 / 18.6 | 34.9 / 60.0 | 188.3 / 188.0 | 223.0 / 214.3 | 20.2 / 12.4 | 31.3 / 26.3 | 3,022.7 / 2,980.7 | 1,884.2 / 1,823.2 |
| lobby zoom-in | 8 / 8 | 124.1 / 117.9 | 13.3 / 16.2 | 47.3 / 246.7 | 191.5 / 192.2 | 223.1 / 219.4 | 29.6 / 18.5 | 41.3 / 29.9 | 2,926.2 / 2,948.3 | 1,844.6 / 1,756.7 |
| lobby close-settled | 4 / 4 | 135.1 / 103.9 | 10.6 / 22.7 | 18.2 / 69.0 | 196.5 / — | 211.9 / — | 46.2 / — | 55.8 / — | 2,954.7 / — | 1,788.1 / 1,753.0 |
| lobby zoom-out | 8 / 8 | 126.7 / 116.0 | 13.6 / 17.2 | 64.8 / 75.2 | 194.7 / 186.7 | 224.2 / 220.7 | 31.6 / 23.0 | 42.5 / 34.1 | 3,014.2 / 2,978.9 | 1,856.5 / 1,862.2 |
| lobby fly-through | 4 / 4 | 45.1 / 57.4 | 50.7 / 47.3 | 327.0 / 277.2 | 269.9 / 267.5 | 224.8 / 224.8 | 77.1 / 67.3 | 83.2 / 74.5 | 3,138.2 / 3,098.9 | 1,911.6 / 1,860.2 |

## Handoff and reproduction

The first run stopped at 15:45:10 UTC when C: reached 9,998,348,288 bytes free. The owner freed disk and authorized the remaining legs. The interrupted synced-60 visit was repeated in full. The minimum free space sampled from the first resumed timed visit through cleanup was 12,242,845,696 bytes. Each resumed visit has a Blender overlap receipt. The rig checked the shared claim and NVIDIA process list before timing, then polled Windows process state during each visit.

Portable OBS user, global and WebSocket settings and VLC preferences were restored and checked by hash. The original OwnerCopy2 SHA-256 remained `2fc5f9373a561f1d4f43e0c537158550c22053a9ef30cf9f6a79524d982260b3`. The recording directory was empty. Cleanup verified the tracked processes had closed and ports 18780–18789 were clear. The installed OBS stayed closed. The report covers 56 completed visits.

[Accepted visit counters](NOTES-A24-evidence/counters.json.gz) · [Trace event timelines](NOTES-A24-evidence/trace-timelines.json.gz) · [Trace counts](NOTES-A24-evidence/trace-counts.json) · [Reload measurements](NOTES-A24-evidence/reload-resources.json) · [Panel behavior](NOTES-A24-evidence/behavior.json) · [Native lifecycle](NOTES-A24-evidence/native-lifecycle.json) · [Delayed wake and video replacement](NOTES-A24-evidence/quiet-regressions.json) · [Recorded Fade](NOTES-A24-evidence/recorded-fade.json) · [Recording, picture, skips and residency per visit](NOTES-A24-evidence/recording-evidence.json.gz) · [Coverage, overlap checks and candidate hashes](NOTES-A24-evidence/coverage.json)

## Reproduce the measurements

The controllers are in [tools/keeper-rig](tools/keeper-rig/). From the repository root, `python roxy3d/tools/keeper-rig/materialize.py` stages them under `roxy3d/qa-night/a24`. It obtains unchanged helpers from the pinned job 23 commit. Use the same portable OBS 32.2.2 QA tree, official local OBS request API, OBS-compatible Python runtime with `websockets.sync`, and the repository's existing FFmpeg and real-load film checker.

1. Claim the GPU, start the ordinary usage watcher in the job directory, and check free disk, the QA ports, and that OBS and VLC are closed. Use the full lobby, auditorium and transition art. Keep a private list of any two transition files that needed hydration in `hydrated.json`.
2. Set `A24_PYTHON_ROOT` to the portable-compatible Python dependency directory. With the local WebSocket Python library in `a24/obs-python-lib`, run `node roxy3d/qa-night/a24/prepare.mjs`, then `services.ps1`. The QA relay gets real chat. The QA OBS endpoint authenticates with a disposable local credential.
3. Use `series.ps1 <leg> <first> <last>` for ABBA visits. The corrected quiet-30 series starts at 05. Visits 05 through 08 run the 605-second holds. Run quiet 30 through 16, uncapped (`unlimited`) 01 through 16 and synced 60 01 through 04. The first four visits of this job used an earlier build and are excluded from the tables.
4. Supply the private test movie path and the eight verified recording encoder fields locally. `final-legs.ps1` completes the quiet-30 quartet, runs supplementary ABBA quartets when crowd matching needs them, tests bridge restart, collection switches and page behavior, and runs real 30 and real uncapped. `check-record.py` checks the native hook, moving screen aperture, recorded NVENC output and VLC's RTX decode counters. Each successfully measured recording is deleted before the next visit.
5. Run `analyze-traces.py`, `report.py` and then `evidence-summary.py` and `recording-evidence.py` to regenerate the tables. `finish.ps1` restores the portable configuration and checks the test process IDs and ports. The public evidence contains aggregate counters and chosen picture evidence. Credentials, profiles, movie paths and recordings stay in the local rig. To reproduce the picture-based crowd exclusion, place the published matching-review.json beside the visit data before running report.py. For comparisons, publish-views.py uses captured native QA frames. Before each visit the rig checks the shared claims and NVIDIA process list. Run program-motion.py to reproduce the first 200 ms comparison from retained filmstrips. During visits the rig samples Blender processes and whole-board usage, rejects an overlap and retries that slot.
