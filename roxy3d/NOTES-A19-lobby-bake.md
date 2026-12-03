# A19 · Baking same-depth lobby art

3 Dec 2026 · `experimental/lobby-bake` · tested QA page based on `28630535`

**Stop this bake and keep the current lobby.** Combining 33 pairs removed 33 image placements. Across four ABBA quartets, ordinary uncapped delivery went from **151.7 to 150.8 fps**, and stressed uncapped delivery went from **84.2 to 83.9 fps**. The longest return-cut interval increased in both. The fixed-camera comparison also found different pixels. A new Blender render has no demonstrated payoff for this change.

| Portable rig | Blocks A / B | FPS A → B | p95 interval (ms) | Worst interval (ms) | OBS render skips A → B |
|---|---:|---:|---:|---:|---:|
| 30 fps browser source | 8 / 8 | 29.7 → 29.8 | 36.9 → 36.6 | 274 → 199 | 0 → 0 |
| Synced 60 | 8 / 8 | 59.2 → 59.3 | 20.5 → 21.2 | 217 → 215 | 0 → 0 |
| Uncapped Edge with portable OBS | 8 / 8 | 151.7 → 150.8 | 10.7 → 10.8 | 300 → 433 | 6 → 2 |
| Uncapped Edge with portable OBS and CPU stress | 8 / 8 | 84.2 → 83.9 | 19.5 → 19.7 | 474 → 594 | 7 → 11 |

All averages here include the auditorium-to-lobby cut. The settled room alone did gain under stress, from 92.6 to 101.3 fps. That gain did not carry through the follow or return to wide. The four stressed quartet results ranged from −12.7% to +11.8%. A single worst frame cannot establish a regression, but neither uncapped series supplies a reason to promote B. The owner's OBS/VLC recording leg was conditional on a portable gain across the workload and was skipped.

## What the lobby draws

The moody lobby was already extensively baked on 18 Nov. The historical comparison was about 290 compositor layers for Moody versus 590 for Normal. The 188 blended pieces in the old marquee merge packs and the 58 wet-wall loops discussed in Brief 95 belong to the retired path. The earlier approximately 19% result at 30 fps cannot be applied to this build.

Job 10's source dimensions still apply. Git shows identical lobby pages and identical six lobby packs between its audited revision `98195a25` and the Job 19 baseline `28630535`. Its per-file table includes the 1x and 2x PNG dimensions, grid, cell count and placement source for the independently selectable art. [Exact asset sizes and layer register](https://github.com/reothrowaway/dinkdonk-cinema/blob/af549fc0436dd1a5fb53ee63a9ed30c89ff600fc/roxy3d/NOTES-A10-lobby-inventory.md#source-dimensions-and-layer-register)

The local raw registers are `pack-register.json` and `paint-register-{0,1}-{wide,follow}.json.gz`. The latter retain each layout box, including text and pseudo-elements, its CSS blend, source, dimensions, clip, transformed bounds, parent and paint-order group. Adjacent groups give the paint immediately before and after each group. Chromium can paint multiple nodes into a single layer. Each register also includes the compositor layer tree with backing bounds and promotion reasons. The registers are diagnostic snapshots. The casts, traffic, poll and timed events can change their contents.

| Stack from back to front | Source and high-density size | Blend and driver | Ordering constraint |
|---|---|---|---|
| Opaque plate and base repairs | `out10t` 3840×2160 base or lit fallback. `out10titems` pavement repair 408×432, haze 3840×440 | Plate and pavement use source-over. Haze adds light. Repair depends on the bridge setting and active plate. | z 0. Repair and haze precede the light movie. |
| Light movie, dry patch, street and sky | 3840×2160 complementary light movie, 144 frames at 24 fps. Dry canopy mask samples the matching plate. Six window states, two neon dips, two two-cell beams, TV window, five phased steam placements and four pigeons | Movie, haze and beams add light. The sky group uses screen. Street fixtures mix posed cells, fades and source-over replacements. Bird flight responds to traffic. | Movie and its clipped cover at z 2. Most sky/street effects at 3. Second beam at 3200. |
| Fixed furniture, walls and glass | `out10t` 41 whole placements and 110 depth slices. Fourteen top covers sample the lit plate at native density. `out10tl` portrait 118×224 | Mostly static source-over. Front glass and canopy fade during camera moves. Neon has a timed dip. | Each whole sits at its lowest slice z. Higher slices, caps, street lights and people interleave by depth. The portrait at 1675 sits above its wall at 1674. |
| Marquee, bulb chase and ground light | `out10tm` whole canopy, 24 slices and 26 selected 48-frame chase sheets. Nineteen clipped bands share two lines of page text. | Body is source-over. Chase adds light at 24 fps. Text follows titles, overrides and time. Only selected pieces fade with camera zoom. | Street reflection receivers at 5. Each canopy, letter band, glass or lamp receiver retains its own depth. |
| Signs, counters and light fixtures | Three LED canvases. Fourteen main prop loops, plus five steam and 26 marquee hosts, **45 stepped sheets** total. `out10tps` TV glow 294×264, rear pink/teal 410×452 and 238×366, front pink/teal 314×296 and 134×36. | LEDs, chase lamps, tube lights and TV use additive light. The implementation converts many into normal-blend premultiplied canvases. Poster idle/chase states are independent. Jukebox dance and breaking-news cues change lamp opacities. | LEDs at 901, poster bulbs at 902. TV at 2042. Rear tubes at 2558, front at 2745. |
| Posters, dishes and small fixtures | Three film posters, J6 118×198 plus stickers, payphone 100×150, gumball 82×128, soda/nachos 224×152 and 232×156. Gnome has seven 68×64 body alternatives. | Source-over. Film art, timed menu alternatives, sticker states, wandering gnome and emote can change independently. | Poster faces sit on their mapped walls. Menu art is clipped into five soda and six nacho bands. Payphone and gumball have independent supporting depths. |
| Poll cloth, content and projector | `out10tpoll` four 2016×2304 unroll sheets and four 504×576 holds. Three beam segments, pilot, lens and vents. Four clipped content panes with changing DOM text and pictures. | Cloth is source-over. Beams, lamps and projected content add light. Poll state, clock, film suggestions and reversible roll drive them. | Cloth and content at 1107/1202/1297/1392. Projector and its receivers occupy other depths. Walkers can pass between them. |
| Traffic, doors and street water | `out10t` bus, taxi, two sedan families, separate body slices, roof rain, lights, spray and shadows. Two live hinged glass leaves. Three cinema doors, WC and four stalls have separate pose sheets. | Source-over bodies, additive lamp/road effects. Vehicle state, speed, boarding, direction and door motion vary. | Bus has three body depths, cars two. Footprints, spray and road lights use distinct z offsets. Glass leaves move across walker depths. |
| People, staff, props and performances | Live emotes, six staff positions, body and shadow, labels, reflections, hats, carried items, NPC sheets and temporary performers. | Chat, route, emote frames, events and camera affect transforms, opacity and held objects. | Walker depth changes continuously. Names are world-space. Foreground event particles can rise above the room. |
| Foreground weather, chat and final look | 1920×1080 foreground rain video feeds the weather canvas. Optional mist, fallback rain, tickets and bubbles. | Additive rain/mist, source-over chat. Weather, traffic, speech, screen framing and the room look are independent. | Mist/rain z 69990–70002; speech is screen-space outside the camera. The room look includes the speech. |

### Actual compositor counts

| Page and view | Walker DOM roots | Compositor layers | Layers drawing content | Explicit blend boxes (plus-lighter / screen) | Prop images / loop hosts |
|---|---:|---:|---:|---:|---:|
| A wide | 48 | 331 | 329 | 18 / 1 | 190 / 45 |
| A follow, 2.581× on the way to 2.6× | 48 | 344 | 342 | 16 / 1 | 190 / 45 |
| B wide | 51 | 301 | 299 | 16 / 1 | 157 / 45 |
| B follow, 2.580× on the way to 2.6× | 55 | 349 | 347 | 21 / 1 | 157 / 45 |

Explicit blend boxes count boxes in the layout snapshot with a non-normal CSS blend and visible CSS visibility. They can be clipped, transparent or off-screen. Converted additive canvases use normal blending and are counted separately from explicit CSS blends. The original November counts did not hold today's crowd, viewport and browser state constant. Only the **33 fewer prop images** is a fixed A/B difference.

### Where native composition spends time

During the synced-60 baseline trace, the largest named raster family was walker shadows at **14.2 ms/s wide and 8.4 ms/s following**. The speech layer was the largest single identified layer at **8.5 and 5.9 ms/s**. Layers mapped to `img.prop` accounted for **0.5 and 0.9 ms/s** respectively. Close framing also brought film posters to **2.0 ms/s**. These numbers use RasterTask durations joined to Chromium layer IDs; newly created or unmapped layers are left unattributed.

Across the browser trace, compositor frame submission took 66.3/46.4 ms/s wide/follow, and Viz drawing render passes took 56.5/38.5 ms/s. The GPU main thread's RunTask total was 462.9/330.0 ms/s. These event totals are inclusive, can overlap, and use the thread duration when present or wall duration otherwise. Chromium reports whole render passes there, so they cannot assign GPU-process milliseconds to individual pictures. The Windows process/thread clocks in the ABBA tables measure scheduled CPU. Job 16's 297 compositor and 824 GPU-process ms/s were different visits with different scene loads.

## Merge choices

| Candidate | Expected change in submitted art | Decision |
|---|---|---|
| Whole object plus first slice at identical z | 33 fewer PNG placements. Candidate eliminates 4.82 MiB of separate 2x slice texels if decoded once as RGBA8. | Built offline at 1x and 2x from the shipped source PNGs. Higher slices and every walker z stay in place. The staging manifest maps each whole to its source slice. |
| Remaining wall caps and faces | Up to 14 fewer clipped cap wrappers and their backing pictures. | A renderer could assign each cap to its wall's own visibility pass. The current CSS uses an expanded antialiased polygon and one face is specially trimmed. A new cap pass needs comparison with those edges. No frame-rate saving measured. |
| Street marquee floor reflections | Three of four shipped ground sheets survive the default peak filter. One larger sheet could remove two hosts. | Same z, same 24 Hz phase. A default-density union spanning x=520–1000 and y=851–1080 has 480×229 logical pixels per cell. Its 2x 8×6 sheet is 7680×2748; it would add about 29 MiB of decoded RGBA8 over the three current sheets. The opt-in peak threshold can select a different subset. Offline follow-up only. |
| Pavement patch and sky haze into base | At most two z-0 placements. | Needs separate unchanged plate variants for bridge on/off, lit fallback and optional sky. The base is also sampled by other clipped covers. Savings are limited to two boxes; physical GPU passes depend on Chromium's grouping. |
| Pink/teal jukebox tubes, TV, claw, letter bands, poll | Up to one fewer host per combined pair only at a particular pose or cue. | Different opacity tracks, camera fades, text or walker depths rule out a single static composite. A full multistate render would multiply assets. There is no demonstrated gain. |
| Whole frontage or room | Many fewer picture placements, but walkers, traffic and glass would cross the wrong pixels. | Retain depth slices. A new render alone would not reproduce arbitrary live depth order. |

## Pixel check

The staged pack contains 66 PNGs, a pair map and the SHA-256 list. The builder's read-only check independently recomputed the source-over operation at each density, compared all decoded RGBA bytes, and verified the lengths and digests of all 67 manifest entries. At both densities, every parent texel outside its first slice's rectangle matched the original parent exactly.

For the browser test, a real `bake=1` visit supplied the baked elements' URLs, placement rectangles and z-indices. All 33 agreed with the replacements used in each matched `bake=0` visit. The probe then exchanged the original and baked elements **at the same insertion slot**, with a fixed camera, paused videos and animations, and gated page callbacks. This preserves the same crowd and loop phase across the change. Every output is 2560×1440. The fourth visit used the page's `dancetest=1` route for real chatters and waited until the jukebox's rear and front pink tubes both reached 0.4 opacity. No generated chatter entered the room.

| View | Whole-room A/B changed pixels | Pixels that changed in same-arm controls | Stable A/B differences | Max channel change on stable pixels | Pair-only differences / max channel change | Full-room compositor layers A → B |
|---|---:|---:|---:|---:|---:|---:|
| Wide, TV glow 0.84 | 129,119 | 98,996 | 43,391 | 28 | 73,182 / 35 | 319 → 319 |
| 2.5998× follow, TV glow 0.89 | 217,833 | 157,649 | 78,499 | 16 | 112,926 / 16 | 378 → 378 |
| Second wide loop phase, TV glow 0.95 | 77,487 | 33,800 | 49,670 | 41 | 63,710 / 40 | 303 → 303 |
| Active jukebox, TV glow 0.93 | 97,237 | 59,336 | 43,559 | 29 | 52,973 / 25 | 304 → 304 |

Channel differences are on a 0–255 scale. The full-room comparisons use three A screenshots and two B screenshots. A pixel counts as stable only if all three A samples agree and both B samples agree. Native image animation and other composited updates can still change parts of the room between screenshots. The separate pair-only test kept the measured camera transform and displayed only the affected art. **Every pair-only A→A repeat had zero differing pixels.** The count of compositor layers was identical before and after each same-scene swap, even though B removed 33 images.

The largest wide differences by slice footprint included the snack counter, standee, restroom entry wall and bench. The close view placed the claw cabinet in the foreground. In the first wide pair-only check, the changed area lay within x=369–2029 and y=414–1302. On follow it spanned x=0–2559 and y=0–1081. The files `*-pairs-delta.png` store the largest absolute RGB change at **each output pixel**. The `*-stable-delta.png` files give the full-room stable differences. `pixel-differences.json` has the remaining bounding boxes, counts above eight levels and per-slice counts. Per-slice rectangles can overlap.

Precompositing changes the operation Chromium performs. A scales and filters the whole and slice separately and then blends them. B scales one image after their alpha edges have already been combined and rounded. At the wide view's 4/3 output pixels per logical pixel (2/3 per source texel) and at the fractional follow scale, these operations need not agree. The room look and Chromium rasterization can spread differences beyond a source crop. On the first wide frame, 4,632 pair-only differing pixels fell outside the padded first-slice rectangles, including 125 outside even the padded whole rectangles. The test isolates the effect of replacing the pair. It does not divide the remaining error among color rounding, filtering and the page look. The differences are sufficient to reject pixel parity.

## Measurements

A is the original `lobby-qa.html?bake=0` and B is the same page with `bake=1`. Every visit used `everyone=1`, the unchanged auditorium, and the 3840-pixel lobby plate. A loopback-only relay on 18781 passed live messages from Destiny.gg. The QA server on 18780 started from an existing real room snapshot for port 18771. The two OBS sources used 2560×1440, with 1920×1080 at 60 Hz output. The auditorium had 133–135 seated at the measured endpoints. Real arrivals and departures changed lobby load between visits.

Each leg used four ABBA quartets. A visit covered a return cut, settled wide, two wide→2.6×→wide cycles, and a held follow on a real guest. Each move had five seconds to approach its target. The normal camera spring reaches about 2.58× by the end of the inward window. The companion Edge browser used the same two rooms without a frame-rate limit. The stress helper ran eight workers at 95% duty on 16 logical processors. No recording ran in the portable legs.

A startup pilot reused a callback tracer and was excluded in full. Timed visits use fresh URLs and check for duplicate callbacks. Incomplete visits where a follow failed to reach close framing were retried at the same ABBA position. The final collector favors an eligible live guest in the ticket line or a chat group. A stale auditorium target and an inaccessible temporary Edge profile were recovered before their legs. All 64 accepted blocks had live chat traffic and zero reported page exceptions during the instrumented windows. These are live-route tests; a particular guest or camera position can differ between arms.

In the tables each pair reads **A / B**. For interval and skip triplets the middle dot separates the arms. FPS uses callback count per elapsed second. Intervals use pooled median, nearest-rank p95 and maximum. The cut includes time to the first callback. Callback spacing is measured inside the page. OBS render skips cover the same on-program windows. Main-thread ms/frame comes from Chromium Performance metrics. Compositor ms/s comes from the lobby renderer's Windows compositor-thread clock, identified by tracing. GPU-process ms/s comes from cumulative CPU time in Chromium's GPU process and includes other active surfaces in that browser. It can exceed 1,000 ms/s when several threads run. The working set sums the measured renderer and GPU process, with shared pages potentially counted twice.

In a separate synced-60 ABBA residency check, the two A / two B wide samples for portable OBS plus its CEF processes were **1,912 and 2,297 / 2,237 and 2,064 MiB**. Following, they were **2,365 and 2,445 / 2,453 and 2,357 MiB**. These are local RTX allocations reported by Windows. The wide medians differed by about +46 MiB for B, and the follow medians by less than 1 MiB. The observed spread exceeded the 4.82 MiB reduction in first-slice source texels.

### Portable OBS at 30 fps

| Window | FPS | Interval median / p95 / max (ms) | Main ms/frame | Compositor ms/s | GPU process ms/s | Working set MiB | OBS skipped / total |
|---|---:|---|---:|---:|---:|---:|---|
| all | 29.7 / 29.8 | 33.3/36.9/274.4 · 33.3/36.6/198.8 | 5.75 / 5.73 | 142 / 141 | 408 / 414 | 1702 / 1800 | 0/12044 · 0/12036 |
| return cut | 26.0 / 26.2 | 33.4/69.8/274.4 · 33.4/69.8/198.8 | 5.06 / 5.06 | 111 / 114 | 542 / 535 | 1748 / 1820 | 0/724 · 0/725 |
| settled wide | 29.9 / 30.0 | 33.3/36.6/39.7 · 33.2/36.2/38.7 | 4.68 / 4.70 | 131 / 131 | 375 / 389 | 1718 / 1804 | 0/870 · 0/868 |
| zoom in | 30.0 / 30.0 | 33.3/36.7/41.5 · 33.3/36.6/42.0 | 5.76 / 5.76 | 140 / 139 | 382 / 391 | 1688 / 1779 | 0/4813 · 0/4811 |
| follow | 30.0 / 30.0 | 33.2/36.9/39.0 · 33.3/36.3/38.3 | 5.21 / 4.97 | 140 / 132 | 350 / 349 | 1640 / 1745 | 0/823 · 0/823 |
| zoom out | 30.0 / 30.0 | 33.3/36.9/40.0 · 33.4/36.7/41.7 | 6.11 / 6.12 | 151 / 149 | 429 / 436 | 1713 / 1822 | 0/4814 · 0/4809 |

FPS changes across the four ABBA quartets were 0.0%, +0.2%, +0.1%, +0.2%.

### Portable OBS at synced 60

| Window | FPS | Interval median / p95 / max (ms) | Main ms/frame | Compositor ms/s | GPU process ms/s | Working set MiB | OBS skipped / total |
|---|---:|---|---:|---:|---:|---:|---|
| all | 59.2 / 59.3 | 16.7/20.5/217.0 · 16.7/21.2/214.7 | 5.38 / 5.16 | 267 / 287 | 718 / 720 | 1894 / 1858 | 0/12050 · 0/12051 |
| return cut | 49.0 / 49.3 | 16.8/21.4/217.0 · 16.7/22.5/214.7 | 4.67 / 4.57 | 198 / 229 | 799 / 786 | 1959 / 1857 | 0/727 · 0/724 |
| settled wide | 60.0 / 60.0 | 16.8/20.2/22.5 · 16.7/21.2/23.2 | 4.45 / 4.50 | 235 / 277 | 708 / 751 | 1858 / 1843 | 0/870 · 0/871 |
| zoom in | 59.9 / 59.8 | 16.7/20.2/33.6 · 16.7/21.0/40.3 | 5.38 / 5.23 | 268 / 284 | 661 / 680 | 1893 / 1841 | 0/4816 · 0/4819 |
| follow | 60.0 / 60.2 | 16.7/20.2/22.9 · 16.7/20.8/22.9 | 4.95 / 4.75 | 262 / 257 | 595 / 634 | 1851 / 1817 | 0/824 · 0/823 |
| zoom out | 59.8 / 59.9 | 16.7/20.8/44.6 · 16.7/21.3/41.2 | 5.70 / 5.35 | 282 / 306 | 787 / 759 | 1944 / 1891 | 0/4813 · 0/4814 |

FPS changes across the four ABBA quartets were 0.0%, -0.4%, +0.4%, +0.4%.

### Uncapped Edge with portable OBS

| Window | FPS | Interval median / p95 / max (ms) | Main ms/frame | Compositor ms/s | GPU process ms/s | Working set MiB | OBS skipped / total |
|---|---:|---|---:|---:|---:|---:|---|
| all | 151.7 / 150.8 | 6.0/10.7/299.9 · 6.0/10.8/432.5 | 5.99 / 6.04 | 685 / 670 | 1796 / 1941 | 2575 / 2592 | 6/12078 · 2/12083 |
| return cut | 135.1 / 131.2 | 5.3/10.9/299.9 · 5.3/9.8/432.5 | 5.37 / 5.49 | 552 / 496 | 1921 / 1936 | 2516 / 2532 | 0/731 · 0/730 |
| settled wide | 167.7 / 170.0 | 5.7/8.5/25.0 · 5.7/8.5/23.0 | 5.72 / 5.61 | 700 / 665 | 1975 / 2096 | 2531 / 2597 | 0/877 · 0/877 |
| zoom in | 156.0 / 154.8 | 5.9/10.6/29.4 · 5.9/10.9/27.2 | 5.94 / 6.00 | 686 / 691 | 1693 / 1875 | 2580 / 2600 | 1/4819 · 0/4826 |
| follow | 168.5 / 170.3 | 5.6/8.9/23.6 · 5.6/8.4/18.6 | 5.64 / 5.53 | 703 / 703 | 1626 / 1880 | 2507 / 2503 | 0/825 · 0/829 |
| zoom out | 144.1 / 143.1 | 6.4/11.3/205.1 · 6.4/11.5/80.0 | 6.27 / 6.36 | 698 / 672 | 1877 / 1989 | 2667 / 2634 | 5/4826 · 2/4821 |

FPS changes across the four ABBA quartets were +0.1%, -4.0%, +9.6%, -7.3%.

### Uncapped Edge with portable OBS and CPU stress

| Window | FPS | Interval median / p95 / max (ms) | Main ms/frame | Compositor ms/s | GPU process ms/s | Working set MiB | OBS skipped / total |
|---|---:|---|---:|---:|---:|---:|---|
| all | 84.2 / 83.9 | 10.8/19.5/474.1 · 10.7/19.7/593.7 | 10.02 / 9.98 | 660 / 656 | 1803 / 1878 | 2558 / 2595 | 7/12109 · 11/12113 |
| return cut | 58.9 / 58.6 | 10.5/28.7/474.1 · 10.3/27.9/593.7 | 9.66 / 9.52 | 449 / 467 | 1785 / 1764 | 2513 / 2566 | 3/735 · 0/738 |
| settled wide | 92.6 / 101.3 | 10.4/15.6/28.7 · 9.6/14.2/47.1 | 9.45 / 8.78 | 655 / 626 | 1993 / 2023 | 2578 / 2620 | 0/881 · 0/880 |
| zoom in | 87.2 / 87.6 | 10.6/19.2/110.2 · 10.5/19.3/95.8 | 10.00 / 9.88 | 676 / 671 | 1718 / 1832 | 2508 / 2592 | 0/4832 · 8/4828 |
| follow | 100.1 / 94.5 | 9.8/14.0/36.6 · 10.2/15.8/24.2 | 9.06 / 9.37 | 685 / 698 | 1508 / 1815 | 2489 / 2614 | 0/831 · 2/834 |
| zoom out | 80.7 / 79.0 | 11.3/21.1/100.4 · 11.6/21.3/112.8 | 10.40 / 10.56 | 673 / 667 | 1907 / 1927 | 2621 / 2664 | 4/4830 · 1/4833 |

FPS changes across the four ABBA quartets were +11.8%, -12.7%, -2.2%, +2.0%.

## Reproduction and cleanup

The staged switch is limited to the moody pack on the QA lobby. Run `python roxy3d/tools/lobby-bake.py --check` to verify every source composite and SHA-256 entry. Without `--check`, the builder regenerates the staged pack from the original PNGs.

The `lobby-bake-*` tools use the isolated A19 portable rig. Its named profile and collection are A19, with the lobby in scene QA (source page) and the auditorium in DinkDonk Cinema (source aud). The browser debugging port is 18783, the portable WebSocket port is 18786 and the uncapped companion uses 18785. Each bench mode reads the shared job claim and the usage monitor. The stress mode uses Job 16's CPU helper. The inventory, register, pictures and report tools reproduce the diagnostics separately from the benchmark. The raw blocks, Chromium traces, per-box registers, source-header register, full-size pictures, exact delta maps and memory samples are in the local ignored directory `roxy3d/qa-night/a19/`.

The established portable OBS process closed by its verified PID. Both portable INIs and its WebSocket configuration matched their preflight bytes after restoration. The A19 collection, profile, temporary browser profiles and seed copy were removed. The test server, relay and stress helper stopped, and ports 18780–18789 cleared. The owner's OBS/VLC recording leg was skipped and no recordings were made. The experimental QA page and staged pack are for reference on this branch.
