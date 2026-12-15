# Lobby renderer feasibility | Astra 33

14 Dec 2026 · experimental/lobby-rewrite · source 7bfe627c

## Plan review

- Keep the poll return as the test. Job 32 (e0ac9692, Poll zoom diagnosis) measured 716–744 layers, 512.8–512.9 MiB sampled tiles and 18/19/30 missing reports on three returns. First return prop labels accounted for 277.5 + 61.9 MiB. The labels identify first painted elements, not exclusive owners. The reset still missed on 3/3. This supports transient raster starvation. Persistent black emotes and non-recovery remain unproven. Lobby .w requests promotion and drawFigure changes transform and z among .prop siblings. Chromium decides actual grouping. The 5 Dec layer experiments are good reasons to try fewer siblings.
- Keep state-driven batches. A10 inventories the old paths. A12's synchronized 0.712% / 6.334% wide / close errors exceeded 0.126% / 0.168% repeat noise. A13 measured 313.4 vs 78.3 wide callbacks/s. Its 18.1–35.0 MP auxiliary figures are projected coverage. Its wide actor, room card and list costs add to 8.81 ms including composition and bookkeeping. Assigning all that time to style reads, or assuming two fresh video uploads every callback, overstates the evidence. A13 measured getAnimations at 0.95 ms wide and already updated video by version. Prefer the existing GL code. This test cannot rank three.js.
- Check **color separately from depth**. out10t/manifest.json lit_bg_composition explicitly calls for foreground over the lit image. setupArt adds a whole parent at minimum child z, then the children, plus hand-built wall tops. The parallel render_layers array would double count. shared/gl-room.js reads two integer texels and tests strict greater-than. room-depth.mjs combines all farther opacity at the next z, an approximation when three distinct depths overlap. Combine equal depths first. Keep DOM insertion order for ties, frontV, through-door overrides and cutouts. A flattened static composite can supply missing color once, with separate masks for exceptions that change. A translucent foreground over a moving actor needs correct source-over color as well as attenuation. Multiplying the actor alone is approximate at those edges.
- Do not fade z ranges. stepCamera quantizes --mqa in 0.02 steps (default minimum 0.26). Only the named glass, canopy, corresponding loops and lettering fade. Ground receivers stay. .frontdoor uses a different formula. Whole and sliced copies fade independently. Keep these out of the fixed mask or store group-specific transmittance. Neon dips, the disappearing corridor standee, the optional bridge and the two menu states also need explicit handling.
- The live #loop at z 2 adds to the temporal-minimum base below actors because #world has no stacking z. Use the matched 4K pair, retain the lit fallback and keep foreground weather separate. An isolated transparent additive batch cannot generally reproduce saturation or screen blending against an unseen backdrop. Check bright overlaps. Canvas clear and composition still touch the viewport. Test the image layer with actual tile attribution before claiming a single upload.
- Keep poll HTML initially. shared/poll-screen.js uses four clipped panes (only the winter clothDepth path nests them in isolated fabric bands) at 1107/1202/1297/1392. 1094 is a beam. Use the actual fabric masks, roll state, hidden standee and overlap edges, not just a rectangular pane. Preserve the empty soft-light descendant that kept text sharp in 34480e7d. Covers need the foreground colors and correct z on each band. Test TV and LED faces separately. Drawing a whole skit above GL breaks depth where actors cross the set.
- Reuse shared/gl-emotes.js (called by gl-room.js), including the CSS probe, ImageDecoder, position, tint and sleep keys. The normal CSS path calls ImageDecoder for GIF, and the explicit local WebP path uses plainFrames. Check arbitrary animated WebP before promising full coverage. Budget for its 4096² atlas, gutters, mips, 16-frame cap and full-atlas behavior. Two RGBA8 depth textures alone cost 63.3 MiB. Test long-session churn, close-up offsets, context loss and HTML fallback before promotion.
- Do the bake before timing. Require 2× against the contemporaneous uncapped OBS control for settled and moving views separately, zero missing reports, then recheck after each system. Job 32's 51/40 were a different workload. A stripped floor can disqualify an approach but cannot certify parity, OBS stability under stream load or a production speedup. Follow with same-state freezes, repeated returns, fades, event and transition checks only if the gate passes. Keep out10x9 separate. It is today's default and has different occluders and moving trim. This job explicitly tests out10t on both sides.

## Phase 1 | Static bake

Run `node roxy3d/tools/lobby-depth.mjs --check` from the checkout root. Checks always run. The only output directory is [out10tdepth](out10tdepth/). [pieces.json](out10tdepth/pieces.json) records the source, stage rectangle, effective z, layer role and native pixel counts for each placement, including the repeated seam copies. Indices in missingColor and sprites refer to that array. Null means no qualifying pixels. Sheet checks include every grid cell against the same stage rectangle. These are counts of source samples, so they include repeats.

**The foreground is required.** Of 2,493,981 opaque fixed samples, 2,411,991 (96.71%) differ from lit_bg_dry@2x.png by at least one RGB level. Only the 14 wall-top crops are exact, by construction. 130 placements have opaque differences, five have only translucent pixels and differ there, two are empty (bus_stop_02 and paste_wall). Even the body of the jukebox needs the foreground. The separate props pack contributes only lights.

| Role in the 262-entry inventory | Count | Treatment |
|---|---:|---|
| Fixed | 151 | Composite once in z order to foreground@2x.png and bake both depths. Includes Dear Leader, payphone, gumball and J6. |
| Glass and canopy | 36 | Sprite atlas. Preserve the 11 glass and 25 marquee placements, including seam copies, at their own z and fade each independently. |
| Entrance neon | 2 | Atlas, held on for the floor. Retain the dip clock in production. |
| Standee and bridge | 2 + 3 | Standee hidden with poll down. Default items installation hides the bridge board. Use bridge-base patch over base. |
| Claw and prop lights | 9 | Four chase pieces and five animated additions. Excluded from the fixed mask. |
| Poll | 14 | Four motion, four hold and six projector pieces. No permanently lowered screen in the bake. |
| Menu states | 22 | Both states of five soda and six nachos spans at partition_right slice z + 1. |
| Remaining item entries | 23 | 12 animated, one selected patch, ten alternate or unused. |

**Clips.** The 115 manifest tile_clips describe projected volumes. They are not 115 wall caps. The bus stop alone has 18 vs 14 supplied depth slices. Follow setupArt/wallTop, not a fill of each hull. Project the four footprint corners at height_px, grow radially 1.5 logical px, round to hundredths and sample 4×4 subpixels per native texel. The five partition_left, six restroom_side_wall and three restroom_closet_wall caps use lit_bg_dry at slice depth before the face. The 159×99 side-wall slice also loses its bottom-right 16×89 strip. CSS edge antialiasing can differ.

**Encoding.** Both 3840×2160 maps store high z byte, low z byte, coverage and 255. Zero coverage is empty. The nearest depth combines same-z alpha first. The second takes the maximum lower z with combined remaining coverage. PNG read-back checks every byte. 1,052,487 native pixels are covered, 787,261 have multiple distinct depths, 116,727 have a soft nearest edge over another depth and 261,961 have at least three depths. The latter is an upper bound on where the lower-depth approximation can matter. Do not treat this as exact per-pixel parity.

## Phase 0 | Method

The benchmark uses two DOM images, the matching additive light_loop_2x.webm, the bridge patch and an HTML poll under one transparent WebGL2 canvas. Camera projection maps directly to all 2560×1440 device pixels, including at close range. No reduced scene resolution. A single sorted draw batches the 38 variable fixtures, contact shadows and real atlas faces. The stage uses the lobby's spring, clamping, frontV and default zoom. The floor uses shared/core.js and shared/cinema.js for live room events and avatar selection. Routes between lobby stops are simplified. It omits staff, speech, names, umbrellas, reflections, weather beyond the loop, moving props, traffic, events and looks. These omissions favor the floor.

The harness copies the QA page's already populated four poll panes, hold layers and style after the eight-film draft from job 32 opens. The copy keeps CSS motion but receives no further poll data. The fixed foreground covers the underlay. The shader handles the four picture polygons for chatters, not the outer hardware or moving cloth. The benchmark URL alone lacks that poll. This is a feasibility test, not a deployable page.

The test server on 18782 used DGG_RELAY=127.0.0.1:18781 and the packaged real relay. Both URLs use everyone=1, xmas=0, fit=cover and director=0. The HTML control receives its commands through an in-memory CDP hook, with timed events and look director disabled. Every window checks live room state, all four panes, 4K video and context loss. The camera moves from 1× toward 3.982× for 2.5 seconds, holds 3 seconds, returns for 2.5 seconds and settles for 3 seconds. Repeat three times after six seconds wide. The spring continues into both holds. “Wide again” includes late return work.

FPS counts rAF callbacks per elapsed window. It does not count distinct frames on the display. P95 and worst are callback gaps in ms. Main uses CDP ThreadTime and GPU process uses the process CPU delta, both in ms per callback. GPU process can include several threads. Browser-wide PipelineReporter missing flags may overlap. They are not counts of visibly black frames. Tables pool durations and CPU by view within each visit, use the median window p95 and the maximum gap, then take medians across visits except for maximum gaps and summed reports. Paired values are HTML / floor.

The [Chromium picture layer implementation](https://github.com/chromium/chromium/blob/main/cc/layers/picture_layer_impl.cc) has scale handling even for directly composited images. The [OBS browser source](https://github.com/obsproject/obs-browser/blob/master/obs-browser-source.cpp) has separate custom and externally driven frame paths. These links explain the measurements to check. They are not version pins for the installed binaries.

### Portable OBS

OBS 32.2.2, RTX 3050, ANGLE D3D11. Each visit used a fresh A33 copy of the QA collection and profile, one 2560×1440 lobby browser source, 60 fps output, HTML first and floor second. The three source settings were custom 30, synchronized 60, then custom 1000 with the rate limit and GPU vsync disabled. No second room, movie, recording, stream or load injection. This tests browser headroom in portable OBS. It cannot measure delivered stream FPS.

The [compositor trace](https://github.com/chromium/chromium/blob/main/cc/metrics/compositor_frame_reporter.cc) was restricted to frame reporting and user timing after the pilot traces proved too large. CEF exposes has_missing_content under chrome_frame_reporter. A dash means no separate raster flag was available. Crowd counts use non-staff walker nodes in HTML and ready atlas actors on the floor, including offscreen actors. These are live visits in sequence. They do not have identical crowds.

#### 30 fps

| Visit | Crowd | Layers | Wide | In | Hold | Out | Wide again | Missing / raster | Reports |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| obs-30-1-dom | 52–53 | 321–365 | 30.06 | 29.39 | 30.01 | 29.85 | 29.42 | 34 / — | 2336 |
| obs-30-2-gl | 53–55 | 19–20 | 29.97 | 30.07 | 29.91 | 29.96 | 29.99 | 0 / — | 2342 |

| View | HTML fps | Floor fps | Ratio | p95 | Worst | Main | GPU process | Missing |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| wide | 30.06 | 29.97 | 1.00× | 37.10 / 34.30 | 42.10 / 35.00 | 12.22 / 0.64 | 11.46 / 3.02 | 0 / 0 |
| in | 29.39 | 30.07 | 1.02× | 38.60 / 34.40 | 75.30 / 44.70 | 15.53 / 1.17 | 9.93 / 7.80 | 30 / 0 |
| hold | 30.01 | 29.91 | 1.00× | 35.90 / 34.50 | 37.40 / 36.10 | 12.50 / 0.99 | 6.37 / 10.21 | 2 / 0 |
| out | 29.85 | 29.96 | 1.00× | 37.50 / 34.50 | 41.90 / 35.60 | 14.65 / 1.09 | 9.66 / 7.76 | 0 / 0 |
| wide again | 29.42 | 29.99 | 1.02× | 39.40 / 34.40 | 66.60 / 35.40 | 17.88 / 1.11 | 13.77 / 6.28 | 2 / 0 |

#### 60 fps

| Visit | Crowd | Layers | Wide | In | Hold | Out | Wide again | Missing / raster | Reports |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| obs-60-1-dom | 55–56 | 312–366 | 53.82 | 50.49 | 59.62 | 53.88 | 38.28 | 2 / — | 4346 |
| obs-60-2-gl | 55–55 | 19–20 | 59.97 | 60.00 | 59.99 | 59.92 | 60.01 | 0 / — | 4683 |

| View | HTML fps | Floor fps | Ratio | p95 | Worst | Main | GPU process | Missing |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| wide | 53.82 | 59.97 | 1.11× | 32.40 / 17.70 | 39.40 / 18.30 | 12.24 / 0.57 | 10.33 / 2.49 | 0 / 0 |
| in | 50.49 | 60.00 | 1.19× | 35.30 / 17.80 | 49.50 / 37.70 | 15.16 / 0.92 | 8.77 / 6.79 | 2 / 0 |
| hold | 59.62 | 59.99 | 1.01× | 20.00 / 17.80 | 37.70 / 18.30 | 13.73 / 0.79 | 4.71 / 9.17 | 0 / 0 |
| out | 53.88 | 59.92 | 1.11× | 31.40 / 17.70 | 37.70 / 18.60 | 14.15 / 0.90 | 8.28 / 6.91 | 0 / 0 |
| wide again | 38.28 | 60.01 | 1.57× | 37.50 / 17.50 | 50.30 / 18.40 | 16.48 / 0.93 | 17.12 / 5.44 | 0 / 0 |

#### Uncapped

| Visit | Crowd | Layers | Wide | In | Hold | Out | Wide again | Missing / raster | Reports |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| obs-unlimited-1-dom | 51–55 | 305–364 | 64.21 | 63.47 | 68.55 | 67.92 | 61.18 | 712 / — | 7003 |
| obs-unlimited-2-gl | 51–55 | 19–20 | 1766.66 | 190.29 | 200.20 | 146.47 | 722.56 | 0 / — | 42547 |

| View | HTML fps | Floor fps | Ratio | p95 | Worst | Main | GPU process | Missing |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| wide | 64.21 | 1766.66 | 27.51× | 22.50 / 0.90 | 32.60 / 15.50 | 14.21 / 0.47 | 31.00 / 1.44 | 0 / 0 |
| in | 63.47 | 190.29 | 3.00× | 25.40 / 9.00 | 36.90 / 51.10 | 15.42 / 0.84 | 21.29 / 9.60 | 87 / 0 |
| hold | 68.55 | 200.20 | 2.92× | 19.10 / 10.80 | 31.40 / 20.30 | 14.50 / 0.61 | 14.58 / 10.60 | 625 / 0 |
| out | 67.92 | 146.47 | 2.16× | 19.40 / 9.80 | 34.20 / 16.60 | 14.60 / 0.79 | 19.05 / 12.37 | 0 / 0 |
| wide again | 61.18 | 722.56 | 11.81× | 28.20 / 6.00 | 48.20 / 15.60 | 15.60 / 0.66 | 28.77 / 3.09 | 0 / 0 |

**OBS clears the floor gate.** The narrowest margin is zoom-out, 146.47 vs 67.92 callbacks/s. At the same baseline, spending another 0.53 ms per callback on the critical path would use up that margin. Wide numbers are especially sensitive to uncapped scheduling and culling. The floor had zero flags across all three settings. In this control the 712 uncapped flags clustered on approach and hold, unlike job 32's return failures. The workload and browser differ. This is evidence against assuming one exact failure point across configurations.

The 30 and 60 visits held the target on average. There are still long callbacks. The floor's worst uncapped approach gap increased from 36.9 to 51.1 ms despite the improved p95. At 60 the return to wide recovered to 60.01 vs 38.28. At both caps the floor's GPU-process CPU per callback **increased at the close hold**, by 3.84 ms at 30 and 4.46 ms at 60. The main thread got much cheaper throughout. Recheck the close hold and worst approach as systems return.

#### How much of that work gets presented?

Job 32 defines browser headroom using delivered animation callbacks. A second reading of the same trace gives a more conservative check. Count only STATE_PRESENTED_ALL records starting inside each window, divided by seconds. These are browser pipeline reports, which can include multiple reports for a single source frame. Neither series measures unique OBS output frames.

| OBS setting, HTML / floor | Wide | In | Hold | Out | Wide again |
|---|---:|---:|---:|---:|---:|
| 30 | 30.06 / 29.97 | 29.52 / 30.07 | 30.01 / 29.91 | 29.98 / 30.10 | 28.86 / 29.77 |
| 60 | 53.98 / 59.97 | 50.49 / 59.86 | 59.51 / 59.99 | 54.14 / 60.05 | 37.95 / 59.68 |
| Uncapped | 63.71 / 852.41 | 63.34 / 98.67 | 68.44 / 49.83 | 67.66 / 100.62 | 60.62 / 75.09 |

The uncapped floor had 2,707 STATE_DROPPED reports out of 3,608 at the close hold, despite zero missing tiles reported. Synchronized 60 had none in the hold. **Do not promise twice the delivered frames.** Check actual output pacing and compositor pressure alongside callbacks in any follow-up.

### Headless Edge

GPU rasterization enabled, frame limiter and GPU vsync disabled. One clean headless profile, six navigations in the order below. An earlier pilot put the whole poll in its own stacking context, leaving a black rectangle behind the additive projector despite zero floor missing reports. Removing the wrapper's stacking z and placing the foreground at 1400 restored the backdrop. These results use the corrected version throughout.

| Visit | Crowd | Layers | Wide | In | Hold | Out | Wide again | Missing / raster | Reports |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| final-1-dom | 54–55 | 294–347 | 77.37 | 68.61 | 75.55 | 72.68 | 65.73 | 49 / 49 | 6250 |
| final-2-gl | 50–55 | 20–21 | 2101.36 | 182.92 | 212.96 | 143.73 | 567.32 | 0 / 0 | 44083 |
| final-3-gl | 55–55 | 20–21 | 1969.57 | 201.17 | 211.81 | 140.70 | 567.21 | 0 / 0 | 42471 |
| final-4-dom | 53–56 | 330–382 | 70.02 | 62.89 | 67.97 | 64.75 | 56.71 | 66 / 66 | 5878 |
| final-5-dom | 45–51 | 306–361 | 87.06 | 71.54 | 78.05 | 71.64 | 60.91 | 30 / 30 | 6294 |
| final-6-gl | 49–54 | 20–21 | 2091.97 | 173.05 | 211.51 | 135.22 | 572.43 | 0 / 0 | 43601 |

| View | HTML fps | Floor fps | Ratio | p95 | Worst | Main | GPU process | Missing |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| wide | 77.37 | 2091.97 | 27.04× | 15.80 / 0.70 | 82.50 / 3.10 | 12.77 / 0.45 | 8.14 / 1.12 | 0 / 0 |
| in | 68.61 | 182.92 | 2.67× | 23.60 / 9.90 | 115.50 / 20.60 | 14.49 / 0.67 | 7.41 / 5.40 | 21 / 0 |
| hold | 75.55 | 211.81 | 2.80× | 16.70 / 11.00 | 28.00 / 36.00 | 13.15 / 0.55 | 4.05 / 7.17 | 15 / 0 |
| out | 71.64 | 140.70 | 1.96× | 17.60 / 10.40 | 30.20 / 114.60 | 13.92 / 0.81 | 6.96 / 6.85 | 20 / 0 |
| wide again | 60.91 | 567.32 | 9.31× | 25.10 / 6.10 | 33.30 / 37.70 | 16.34 / 0.50 | 10.56 / 3.22 | 89 / 0 |

**Edge 159.0.4402.55 misses 2× on zoom-out.** The median is 140.70 vs 71.64 callbacks/s. All three floor visits had zero missing or raster flags across 130,155 reports. HTML had 145 missing with 145 raster flags across 18,422 reports, 89 missing just after the return. The floor improved p95 in every view but had a 114.6 ms gap on its last return (final-6-gl, out3), with no missing flag. Its cause is unresolved. The floor's close GPU-process CPU increased from 4.05 to 7.17 ms per callback. The accepted timing visits had no captured console errors, exceptions, lost contexts or failed live/poll/video checks. The atlas never reported full and there were no pending actors at sampled endpoints. Readiness alone cannot rule out placeholders or visual defects.

### Edge tile memory, MiB

Each timing visit was followed by a separate single-cycle replay. Requested renderer memory dumps during wide, close, return and the first wide hold after return. First pair detailed, rest light. Matched cc/tile_memory to the renderer PID that emitted the window marks. Dump overhead can exceed 100 ms, so the timing tables exclude these replays. These are samples, not peaks. OBS did not run memory replays.

| Edge replay | Wide | Close | During return | Wide again |
|---|---:|---:|---:|---:|
| final-1-dom | 280.2 | 343.3 | 384.7 | 406.9 |
| final-2-gl | 71.9 | 511.7 | 242.9 | 210.0 |
| final-3-gl | 71.9 | 511.1 | 242.9 | 207.2 |
| final-4-dom | 294.0 | 348.8 | 418.5 | 437.7 |
| final-5-dom | 260.9 | 337.8 | 378.8 | 393.7 |
| final-6-gl | 71.9 | 510.5 | 258.7 | 232.0 |

**The stills use tiles.** Before moving, LayerTree showed separate 1920×1080 plate and foreground image layers, each with paintCount 1, plus the video and 2560×1440 canvas. Across all 12 floor dumps the two images held at 34.594 MiB each. This supports stable cost across zoom. It cannot prove a single upload. Initial wide tiles fell from a median 280.2 to 71.9 MiB. After return they fell from 406.9 to 210.0 MiB.

**The close hold is still at risk.** All three floor replays came within 1.5 MiB of the 512 MiB reference. Tiles labeled poll-render-layer accounted for 440.547–441.734 MiB at close, up from 1.984 wide. The label can cover grouped descendants and retained scales. It does not isolate a particular poster, beam or pane. The control peaked lower in these samples, yet it missed content in the separate timing visits. No inference about the exact moment of an eviction follows from these dumps.

Budget separately for WebGL. Two RGBA8UI maps cost 63.28 MiB, the 4096² RGBA8 emote atlas with mips about 85.33 MiB, and the 4096² fixture atlas 64 MiB. Each 2560×1440 RGBA buffer adds 14.06 MiB. These are nominal texture sizes before driver overhead, CPU staging, decoding and additional buffers. They are not measurements of total VRAM.

### Verdict

**The portable OBS callback gate passes. The combined evidence falls short of a clean 2× result.** Zero missing reports on the floor in both engines is encouraging. Edge missed 2× on the return, close tiles still approach the limit, and uncapped CEF presented reports do not scale with rAF. The floor also omits substantial production work. Stop here before porting systems. Keep the depth bake and batch design. First isolate the poll group's scale retention, keep the additive backdrop intact, check text sharpness and the unexplained long return, then rerun the same gate. No production parity, follows, stream-load, winter pack, event, fallback or transition sign-off.

### Occlusion checks

HTML left, floor right. These are native crops from a separate 2560×1440 run. Paused the HTML animation loop, intervals, CSS and video, hid labels and speech, and replayed the actual actor positions, z, opacity, lift, emote keys, camera and loop time on the floor. The two captures had 38 and 39 ready actors respectively. Emote animation phase, facing, weather, local lighting and props can differ. This checks depth order qualitatively. It is not the final A/A noise test.

**Wide, 1×.** The indoor group stays behind the glass and opaque marquee. The outdoor snowman stays in front. The missing umbrella, rain, car, marquee text and people working the counters are visible examples of the work still absent from the floor.

![Wide lobby, HTML on the left and depth floor on the right](NOTES-33-evidence/wide.png)

**Close, 2.6× at the entrance.** The glass and canopy fade over the same group. The green fixture cuts in front on the right. The floor is darker through the glass and the held tickets are absent. The spot check does not exercise every wall-top edge, soft overlap or the rolling poll.

![Close lobby, HTML on the left and depth floor on the right](NOTES-33-evidence/close.png)

### Reproducing the measurements

Use the Windows QA checkout with Node 26, Python from the local Codex runtime, the existing Edge path, the portable QA OBS binary and profile in the sibling standby checkout, and the real packaged chat relay. Claim the GPU as Codex job 33 with TIMING in both WORKING-ON files. Check that the assigned ports are free and no other headless, OBS or render job is running. Use an isolated relay on DGG_OBS_PORT=18781 and start standby-server.js with STANDBY_PORT=18782 and DGG_RELAY=127.0.0.1:18781. Use only a disposable room. The harness posts the real eight-option job 32 draft to that test server. It reads the local drafts.local object in ../standby-perf14/cache/poll-draft-18782.json. A33_DRAFT_FILE can point to another local copy of that real draft. Keep that input, profiles and raw traces private.

From the worktree root, run one series at a time. The OBS wrapper requires the established firewall block on the QA executable. It uses only A33's local configuration under cache/a33/obs and shuts down the named A33 window by its saved PID. Stop the test server and relay by their own PIDs when finished.

```powershell
node roxy3d/tools/lobby-depth.mjs --check
node roxy3d/tools/glfloor-tour.mjs edge picture dom gl
foreach ($rate in '30','60','unlimited') {
  ./roxy3d/tools/glfloor-obs.ps1 $rate
  try {
    node roxy3d/tools/glfloor-tour.mjs $rate "obs-$rate" dom gl
    if ($LASTEXITCODE) { throw 'incomplete tour' }
  } finally { ./roxy3d/tools/glfloor-obs.ps1 close }
  node roxy3d/tools/glfloor-table.mjs "obs-$rate-1-dom" "obs-$rate-2-gl"
}
node roxy3d/tools/glfloor-tour.mjs edge final dom gl gl dom dom gl
node roxy3d/tools/glfloor-table.mjs final-1-dom final-2-gl final-3-gl final-4-dom final-5-dom final-6-gl
node roxy3d/tools/glfloor-evidence.mjs
```

The picture command writes the full frames locally. For the comparisons above, the wide crop starts at (735,695) and measures 1100×620 per side. The close crop starts at (795,410) and measures 1024×690. The subject changes with the crowd. The evidence command writes CSV under cache/a33. See the saved [156 timing windows](NOTES-33-evidence/windows.csv) and [24 tile samples](NOTES-33-evidence/tiles.csv). In the timing file, n counts callbacks and ms measures the window. Quads counts the visible batch after culling. AtlasWaiting counts actors without ready frames at window end. Blank fields mean unavailable or inapplicable.
