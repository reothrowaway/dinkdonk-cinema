# OBS 33.0.3 comparison and CEF trace

4 Dec 2026. **Keep the owner’s OBS 32.2.2 for streaming.** Both versions held the owner’s 30 fps setting through recording, 4K playback and the film transitions. OBS 33 shortened some long browser frames and used less graphics memory in the recording visits. It provided no repeatable throughput improvement under that load. Its two uncapped recording visits averaged 163.4 and 162.2 browser fps. The bracketing OBS 32 visits averaged 189.5 and 158.5. OBS 33 recorded one render skip and one output skip in the same fly-through. OBS 32 recorded zero. Two visits per version under real load are sufficient to withhold an upgrade recommendation but give limited precision for small differences.

| Leg | Visits per version | Browser fps, 32 / 33 | p95 interval (ms), 32 / 33 | Worst interval (ms), 32 / 33 |
|---|---:|---:|---:|---:|
| Quiet 30 | 8 | 29.9 / 29.9 | 34.9 / 34.7 | 205.5 / 134.7 |
| Quiet synced 60 | 8 | 59.7 / 59.7 | 18.9 / 18.8 | 280.6 / 252.6 |
| Quiet uncapped | 8 | 210.0 / 215.9 | 12.0 / 11.0 | 718.8 / 1,047.6 |
| Uncapped with CPU stress | 8 | 70.7 / 66.9 | 45.5 / 45.8 | 673.8 / 593.2 |
| Recording and 4K playback, 30 | 2 | 29.8 / 29.9 | 35.0 / 34.8 | 256.6 / 187.2 |
| Recording and 4K playback, uncapped | 2 | 173.7 / 162.8 | 16.2 / 15.6 | 485.0 / 334.0 |

All 72 visits completed the native fly-through and T1/T2/T3. All eight timed recordings showed a moving film across the sampled aperture. The stress helper used 43.2–44.9% of the machine’s 16 logical processors in aggregate. The trace points to **avenue 7, reducing overlapping composited layers in the lobby**, as the next experiment. If the owner later upgrades for another reason, verify the NVIDIA adapter in both room sources, keep their 30 fps setting, and make a short NVENC recording that exercises the shaderfilter corner pin, VLC Game Capture, the fly-through and the three film shots.

The [numeric evidence](NOTES-A22-counters.json.gz) includes the moment intervals, per-PID CPU/GPU/memory samples summarized by visit and moment, OBS counters, validated traces, picture observations and tile-budget comparison. The raw CEF traces and 78 full-size program pictures remain in the private job directory. Public changes are confined to notes, numeric evidence and QA tools on `experimental/obs33`.

## Rig and preflight

The read-only preflight found one enabled inbound block rule, for all profiles and protocols, on the exact OBS 33 executable. The browser helper had zero exact-path rules. At startup the OBS process owned both the IPv4 wildcard websocket on port 18787 and the loopback debugger on 18789. The browser helpers had no non-loopback TCP listener. The authenticated QA bridge reached OBS via 127.0.0.1, found the live corner-pin filter and recognized the keyed auditorium. The cinema server, chat relay and bridge listened on 127.0.0.1 on 18780, 18781 and 18782. [Read-only preflight](tools/obs33-firewall-preflight.ps1)

| Portable OBS | CEF runtime in the OBS log | OBS D3D11 adapter | Lobby WebGL renderer | Auditorium WebGL renderer |
|---|---|---|---|---|
| 32.2.2 | Chromium 127.0.6533.120 | NVIDIA GeForce RTX 3050 6GB Laptop GPU (0) | ANGLE, RTX 3050, D3D11 | ANGLE, RTX 3050, D3D11 |
| 33.0.3 | Chromium 150.0.7871.287 | NVIDIA GeForce RTX 3050 6GB Laptop GPU (0) | ANGLE, RTX 3050, D3D11 | ANGLE, RTX 3050, D3D11 |

All four page probes returned `ANGLE (NVIDIA, NVIDIA GeForce RTX 3050 6GB Laptop GPU (0x000025AC) Direct3D11 vs_5_0 ps_5_0, D3D11)`. Both arms served the same lobby (`fcc4ea46380f16163db8c4250c45f5673caf942914947e5fc73f8f2a785e850c`) and auditorium (`04a81fed5004acef471d1b0e280164a74535e97aa9f89fbf8314c230cc0501a6`), SHA-256.

Each application used its own A22 profile and a copy of the portable OwnerCopy2 collection. Both 2560 × 1440 browser sources loaded with real chat. Both applications loaded obs-shaderfilter 2.6.1. The OBS 33 pilot completed the 53.3-second fly-through and T1, T2 and T3 using the film bridge. Each timed visit checked the OBS program scene at the transitions. The quiet rig used the portable collection’s local film stand-in. In the recording rig, D3D11 Game Capture shared a texture with VLC playing a 3840 × 2160 HEVC movie from Z:. A separate Edge process had DGG chat open. Windows reported hardware video decoding by VLC. Each OBS log confirmed NVENC recording with the owner’s allowlisted recording and encoder settings. The owner’s profile shares its encoder for recording. The portable copy selected that NVENC encoder explicitly. A preliminary compatibility-mode capture used system memory and was excluded.

In the first 30 fps quartet, the harness measured the opening 2.2 seconds of each camera move. The early runs reversed before reaching 2.6×. The revised harness waits for scale ≥ 2.595 before returning to wide and ≤ 1.005 before the next close shot. The first quartet is excluded from the final timing tables.

The quiet and recording visits used ABBA order, restarting portable OBS between visits. Each visit counted new real DGG messages, waited for real walkers in both rooms, then measured the settled rooms, two moves in each direction per room, both auditorium light fades with a camera move, the cut to the lobby, the full fly-through back and T1/T2/T3. Frame counts and interval percentiles use the active page’s requestAnimationFrame callbacks inside each marked moment. The tables pool callbacks without bridging the gaps between windows. OBS render and output skips come directly from GetStats deltas. The uncapped configuration requested a 1,000 fps CEF off-screen window with frame-rate limiting and GPU vsync disabled. The OBS program kept its configured output rate. Source callbacks, Chromium compositor presentations and encoded output frames are separate measurements.

## Picture check

The 1920 × 1080 OBS scene captures showed the same room geometry, fine art, lighting and filter treatments on both engines. The wide lobby retained the rainy facade, concession counter, emotes, speaker labels and chat bubbles. In the auditorium the names and emotes followed the seats at 2.6×, the room darkened through the mid-fade, and the projected film remained inside its keyed aperture. T1 moved into the film, T2 returned from fullscreen, T3 restored the room, and the fly-through reached the auditorium. The two visits followed different live chatters on the close shots and played different movie frames. This was a visual comparison of the running rooms at the same scale. The playback position, crowd and individual pixels were allowed to differ.

All 13 filter selections took effect in each room on each engine. Across the two visits the auditorium reported 139 name elements and displayed speech bubbles. The lobby showed the chatter’s name in the bubble header. Over 16 short samples, five of eight observed lobby CSS animations changed atlas positions on 32 and six of nine on 33. At the point where the auditorium selected atlas cells for its actual seated audience, nine of nine tracked emotes advanced on 32 and seven of nine on 33. Both picture passes logged zero console errors or unhandled page exceptions. Local full-size program captures and side-by-side sheets are under `roxy3d/qa-night/a22/pictures-32/`, `pictures-33/` and `compare-*.jpg`.

## What limits the rooms during recording

**Lobby.** Chromium’s compositor and the work it sends through the GPU process place the largest demand on the lobby during cuts and zooms. At 30 fps the settled room stayed on cadence. On the cut into the lobby, the active renderer submitted 38 frames per trace on each version, and Chromium classified seven sequences on 32 and eight on 33 as dropped. GPU-process CPU time reached about 34 ms per page callback on both. The three largest identifiable costs were processing the composite in the GPU process, building and drawing the overlapping layer tree, and painting or rasterizing frequently invalidated tiles. A wide shot carried 294–304 layers on the capped rig. Moving to close framing caused 1,496 repeat raster tasks on 32 and 1,488 on 33. Every listed tile had a GPU allocation at the dump. Neither version approached the measured 512 MiB tile limit. Some zoom frames reported missing content. These measurements establish repeat rasterization but do not identify a specific emote as its cause.

**Auditorium.** The 30 fps setting paced both versions in the settled room. Neither missed a compositor presentation in the short settled or fade traces. Under uncapped load the wider performance limit varied by moment. JavaScript and style changes used much of the main thread during the fades. GPU-side work also consumed headroom. The three largest measured costs during lights-down were GPU-process work (9.14 / 7.78 ms per callback on 32 / 33), script (4.49 / 4.10 ms) and style recalculation (2.19 / 2.59 ms). In the untraced uncapped fade-down visits, the CEF GPU process averaged about 81% on the NVIDIA 3D engine for both versions. During the uncapped fly-through, the same engine averaged 84% / 83%. The trace cannot apportion that hardware time between plate sampling, other draw calls and copies. The browser counters give no basis for a room-wide claim that a particular shader or the walker loop alone limits stream output.

**Next research avenue.** Start with [avenue 7, lobby compositor hygiene](RESEARCH-perf-github-4dec.md). Trace the largest overlapping paint layers through one cut and one close-up, isolate a single change to grouping or invalidation, and compare it with these recording-load windows. Overlap was the most frequent compositing reason in every wide and close capture. Avenue 6, grouping animated emotes by depth, needs a layer-to-emote attribution first. For the auditorium, avenue 3’s settled plate cache can be tested independently. The repeated stream-load pressure occurred during motion and fades, where that cache would rebuild. A whole-room rewrite has weaker support than the measured lobby experiment.

The trace tables below are in milliseconds per active-page callback. Main-thread categories charge each wall-time slice once, to the innermost matching category. Compositor and raster are summed worker wall time. GPU-process CPU comes from Chromium’s process time counter, which includes multiple threads. Those columns overlap in time. Windows 3D, decode and encode counters in the timing legs measure hardware activity. Submitted frames count the source renderer’s `STEP_SUBMIT_COMPOSITOR_FRAME`. Presented and dropped count unique compositor frame sequences reported by that same renderer. A sequence with both partial and complete presentation is counted once. Marker boundaries can put submission and feedback for the same frame in different windows. These are off-screen Chromium presentations. The OBS output counters separately cover the recorded program.

Four selected trace sets contain both boundary markers in all 36 windows, live page callbacks, and no reported trace loss. The marked intervals were approximately 1.6 s at 30 fps and 1.1 s uncapped, separate from the timing visits. The original verbose CEF 127 capture lost early markers and a first uncapped capture timed out. Both were excluded. The initial uncapped transition timing attempt also exceeded the harness’s original 80-second wait. On the repeated visit, the native cut completed in 81.5 seconds, with the video clock advancing throughout. Across the four uncapped recording visits, the fly-through took 81.5–89.8 seconds wall time. At 30 fps it took 55.2 seconds on all four. This affects the interpretation of aggregate callbacks and fps, which weight each moment by its actual duration.

The renderer?s tile assignment counter reported `did_oom_on_last_assign = false` throughout the measured lobby zooms in both engines at both rates. The most expensive lobby window was entering the room. The sampled Windows hardware counters and independent short trace windows measure different parts of a variable real-chat workload.

### OBS 32, 30 fps, recording

| Room and moment | rAF | Script | Style | Layout | Paint | GC | Other main | Compositor | Raster | GPU process CPU | Submitted / presented / dropped |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| auditorium-settled | 48 | 1.05 | 0.12 | 0.00 | 0.31 | 0.02 | 0.43 | 0.89 | 0.00 | 3.63 | 48 / 45 / 0 |
| auditorium-zoom | 48 | 1.46 | 0.29 | 0.03 | 0.59 | 0.03 | 0.61 | 1.05 | 0.08 | 4.46 | 48 / 46 / 0 |
| auditorium-fade-down | 48 | 4.49 | 2.19 | 0.25 | 1.32 | 0.23 | 1.28 | 2.28 | 0.20 | 9.14 | 48 / 45 / 0 |
| auditorium-fade-up | 48 | 4.03 | 2.08 | 0.12 | 1.34 | 0.14 | 1.06 | 1.79 | 0.09 | 5.85 | 48 / 45 / 0 |
| lobby-cut | 38 | 9.53 | 1.45 | 0.43 | 2.49 | 0.18 | 5.51 | 6.62 | 5.44 | 34.54 | 38 / 36 / 7 |
| lobby-settled | 48 | 2.77 | 0.92 | 0.09 | 1.93 | 0.06 | 2.38 | 5.01 | 0.48 | 13.14 | 48 / 47 / 0 |
| lobby-zoom | 48 | 2.55 | 1.92 | 0.24 | 1.96 | 0.10 | 2.60 | 5.10 | 0.70 | 15.91 | 48 / 47 / 0 |
| lobby-zoom-out | 48 | 2.53 | 0.88 | 0.25 | 1.85 | 0.06 | 2.64 | 4.85 | 0.55 | 12.96 | 48 / 44 / 0 |
| auditorium-cut | 49 | 1.56 | 0.55 | 0.14 | 0.98 | 0.20 | 0.84 | 1.19 | 0.13 | 8.44 | 48 / 46 / 0 |

### OBS 33, 30 fps, recording

| Room and moment | rAF | Script | Style | Layout | Paint | GC | Other main | Compositor | Raster | GPU process CPU | Submitted / presented / dropped |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| auditorium-settled | 48 | 1.43 | 0.24 | 0.00 | 0.40 | 0.03 | 0.59 | 0.85 | 0.02 | 3.42 | 48 / 46 / 0 |
| auditorium-zoom | 48 | 1.33 | 0.27 | 0.00 | 0.66 | 0.03 | 0.76 | 0.98 | 0.03 | 3.91 | 48 / 46 / 0 |
| auditorium-fade-down | 48 | 4.10 | 2.59 | 0.41 | 1.32 | 0.20 | 1.69 | 2.12 | 0.47 | 7.78 | 48 / 46 / 0 |
| auditorium-fade-up | 48 | 3.92 | 2.24 | 0.12 | 1.27 | 0.07 | 1.06 | 1.79 | 0.23 | 5.84 | 48 / 46 / 0 |
| lobby-cut | 40 | 1.67 | 1.49 | 0.48 | 2.84 | 0.09 | 4.01 | 6.09 | 1.95 | 33.97 | 38 / 37 / 8 |
| lobby-settled | 48 | 1.03 | 0.95 | 0.13 | 1.89 | 0.03 | 1.06 | 4.22 | 0.46 | 11.61 | 48 / 48 / 0 |
| lobby-zoom | 48 | 1.11 | 2.54 | 0.15 | 1.90 | 0.02 | 1.17 | 4.96 | 0.71 | 13.42 | 48 / 48 / 0 |
| lobby-zoom-out | 48 | 1.03 | 1.02 | 0.08 | 2.01 | 0.02 | 1.90 | 4.36 | 0.51 | 11.88 | 48 / 46 / 0 |
| auditorium-cut | 48 | 1.93 | 0.61 | 0.08 | 0.75 | 0.16 | 1.01 | 1.39 | 0.16 | 18.21 | 47 / 46 / 0 |

### OBS 32, uncapped, recording

| Room and moment | rAF | Script | Style | Layout | Paint | GC | Other main | Compositor | Raster | GPU process CPU | Submitted / presented / dropped |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| auditorium-settled | 148 | 2.76 | 2.14 | 0.03 | 1.41 | 0.10 | 0.97 | 1.34 | 0.02 | 4.02 | 149 / 147 / 0 |
| auditorium-zoom | 248 | 1.91 | 0.61 | 0.02 | 1.13 | 0.03 | 0.70 | 1.41 | 0.23 | 8.53 | 250 / 52 / 200 |
| auditorium-fade-down | 160 | 2.63 | 1.38 | 0.05 | 1.41 | 0.10 | 1.29 | 2.40 | 0.07 | 7.57 | 163 / 149 / 12 |
| auditorium-fade-up | 237 | 1.86 | 0.86 | 0.03 | 1.14 | 0.03 | 0.71 | 1.90 | 0.02 | 7.75 | 237 / 194 / 41 |
| lobby-cut | 46 | 2.13 | 1.99 | 0.58 | 4.46 | 0.21 | 14.10 | 11.68 | 13.86 | 48.24 | 78 / 7 / 69 |
| lobby-settled | 244 | 0.66 | 0.60 | 0.02 | 1.77 | 0.04 | 0.68 | 3.88 | 0.25 | 10.21 | 244 / 237 / 8 |
| lobby-zoom | 107 | 1.21 | 2.33 | 0.09 | 2.49 | 0.17 | 1.57 | 9.49 | 0.90 | 22.57 | 124 / 70 / 55 |
| lobby-zoom-out | 102 | 1.71 | 1.31 | 0.22 | 3.92 | 0.11 | 1.91 | 10.11 | 2.62 | 22.64 | 114 / 89 / 21 |
| auditorium-cut | 235 | 1.71 | 0.59 | 0.03 | 1.37 | 0.13 | 0.71 | 1.39 | 0.15 | 8.53 | 234 / 210 / 24 |

### OBS 33, uncapped, recording

| Room and moment | rAF | Script | Style | Layout | Paint | GC | Other main | Compositor | Raster | GPU process CPU | Submitted / presented / dropped |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| auditorium-settled | 151 | 2.49 | 2.20 | 0.03 | 1.33 | 0.05 | 1.15 | 1.14 | 0.02 | 3.30 | 151 / 150 / 0 |
| auditorium-zoom | 349 | 1.34 | 0.21 | 0.00 | 0.78 | 0.01 | 0.75 | 1.23 | 0.00 | 3.68 | 349 / 344 / 3 |
| auditorium-fade-down | 130 | 3.00 | 1.95 | 0.04 | 1.44 | 0.01 | 1.88 | 2.98 | 0.52 | 9.64 | 135 / 115 / 18 |
| auditorium-fade-up | 273 | 1.59 | 0.77 | 0.03 | 0.81 | 0.01 | 0.78 | 1.34 | 0.06 | 3.59 | 273 / 271 / 0 |
| lobby-cut | 91 | 1.45 | 1.46 | 0.35 | 3.08 | 0.06 | 4.65 | 4.99 | 4.58 | 24.10 | 113 / 9 / 107 |
| lobby-settled | 165 | 1.07 | 1.24 | 0.18 | 2.74 | 0.02 | 1.33 | 4.37 | 0.68 | 12.32 | 166 / 113 / 53 |
| lobby-zoom | 190 | 0.72 | 1.60 | 0.11 | 1.91 | 0.03 | 0.98 | 3.46 | 0.59 | 10.41 | 191 / 123 / 68 |
| lobby-zoom-out | 216 | 0.81 | 0.91 | 0.12 | 1.97 | 0.03 | 1.01 | 3.76 | 0.45 | 8.27 | 216 / 209 / 5 |
| auditorium-cut | 316 | 1.29 | 0.47 | 0.02 | 0.72 | 0.10 | 0.74 | 1.04 | 0.10 | 4.44 | 315 / 299 / 16 |

### Lobby composited layers

RGBA footprint multiplies drawing-layer width by height and four bytes. The memory dump in the following table measures Chromium’s tile allocations. A layer can have several reasons. The page can retire a layer before CDP returns its reasons.

| Recording load | OBS | Framing | Layers / drawing | RGBA footprint (MiB) | Reason responses | Most frequent reasons |
|---|---:|---|---:|---:|---:|---|
| real30 | 32 | wide | 304 / 302 | 234.4 | 265 | Overlap (97), Canvas (75), WillChangeTransform (60), Trivial3DTransform (49) |
| real30 | 32 | close | 293 / 291 | 233.6 | 256 | Overlap (93), Canvas (75), WillChangeTransform (54), Trivial3DTransform (47) |
| real30 | 33 | wide | 294 / 292 | 196.4 | 294 | Overlap (104), WillChangeTransform (81), Canvas (74), Trivial3DTransform (54) |
| real30 | 33 | close | 295 / 293 | 196.4 | 259 | Overlap (94), Canvas (68), WillChangeTransform (57), Trivial3DTransform (53) |
| realunlimited | 32 | wide | 306 / 304 | 234.3 | 280 | Overlap (104), Canvas (75), WillChangeTransform (62), Trivial3DTransform (47) |
| realunlimited | 32 | close | 305 / 303 | 234.0 | 233 | Overlap (84), Canvas (75), WillChangeTransform (43), Trivial3DTransform (37) |
| realunlimited | 33 | wide | 290 / 288 | 195.8 | 280 | Overlap (104), Canvas (74), WillChangeTransform (63), Trivial3DTransform (50) |
| realunlimited | 33 | close | 281 / 279 | 195.2 | 246 | Overlap (92), Canvas (74), WillChangeTransform (52), Trivial3DTransform (47) |

### Lobby tiles

The memory dump followed each marked interval. A repeated raster task used a tile ID already rasterized in that window. Missing content counts unique frame sequences reporting missing content or checkerboarding.

| Recording load | OBS | Moment | Tile pool (MiB) | Hard limit (MiB) | Tiles with GPU allocation / listed | Raster tasks / repeats | Missing-content frames |
|---|---:|---|---:|---:|---:|---:|---:|
| real30 | 32 | settled | 193.2 | 512.0 | 214 / 214 | 1317 / 1184 | 0 |
| real30 | 32 | zoom | 221.0 | 512.0 | 204 / 204 | 1717 / 1496 | 2 |
| real30 | 33 | settled | 125.2 | 512.0 | 201 / 201 | 1257 / 1134 | 0 |
| real30 | 33 | zoom | 172.9 | 512.0 | 192 / 192 | 1666 / 1488 | 4 |
| realunlimited | 32 | settled | 122.4 | 512.0 | 202 / 202 | 2681 / 2495 | 0 |
| realunlimited | 32 | zoom | 260.2 | 512.0 | 205 / 205 | 3083 / 2820 | 4 |
| realunlimited | 33 | settled | 134.0 | 512.0 | 204 / 204 | 2664 / 2368 | 0 |
| realunlimited | 33 | zoom | 200.8 | 512.0 | 179 / 179 | 3594 / 3278 | 2 |

## Optional tile-budget comparison

On OBS 32, the faster arm by aggregate uncapped recording fps, four additional quiet uncapped visits tested the default and requested 1,024 MiB limits in ABBA order. A memory dump from the lobby renderer confirmed 512, 1,024, 1,024 and 512 MiB in that order. The larger limit reduced the worst full-run gap but also reduced delivered fps and increased the p95 interval, including during lobby zooms. Keep the default. Neither pair recorded an OBS render skip.

| Measured windows | Frames, 512 / 1,024 | Browser fps, 512 / 1,024 | p95 (ms), 512 / 1,024 | Worst (ms), 512 / 1,024 |
|---|---:|---:|---:|---:|
| All | 64,624 / 62,800 | 205.5 / 190.1 | 12.4 / 15.3 | 502.8 / 403.2 |
| Lobby settled | 968 / 875 | 210.2 / 190.0 | 6.5 / 7.0 | 16.2 / 19.0 |
| Lobby zooms, both directions | 4,006 / 3,537 | 227.3 / 200.6 | 7.3 / 8.0 | 23.5 / 20.6 |

## Per-moment timing and resources

The 72 visits contain 1,224 measured windows. Each row for zoom in or zoom out combines two complete moves per visit. Random close-ups select real chatters. One additional synced-60 setup on OBS 33 selected a chatter that the lobby camera did not acquire. Its partial visit is recorded locally and was repeated. The archive retains complete visits only. All 72 visits reported zero page exceptions or console errors. The highest whole-window source rate was 666 fps, below the configured 1,000 fps CEF ceiling.

An aligned crop from the original 2.6? OBS pictures shows the same concession-counter edge, tile detail, auditorium seat backs and emote scale across builds. The crop preserves the program pixels at native size. The moving crowd and current animation cells vary. The local comparison is `roxy3d/qa-night/a22/compare-close-overlap.jpg`.

Windows process-counter averages use overlapping samples at most three seconds apart, covering approximately 19?32% of measured wall time depending on the leg. The archive includes coverage per PID and moment. Some short windows have no usable process sample. Page clocks and OBS frame counters cover the whole measured window. Windows? dedicated-usage counter sometimes returned values above the adapter?s 6 GiB capacity for obs64. Treat those readings as unreliable. The independently sampled resident-local column measures physical VRAM. Renderer hardware allocations were attributed to the CEF GPU process. In real uncapped recording its mean resident local use was 1,716 MiB on 32 and 1,535 MiB on 33. At the owner?s 30 fps it was 1,586 and 1,565 MiB.

### Quiet, 30 fps

| Room and moment | Frames 32 / 33 | FPS 32 / 33 | OBS 32 median / p95 / max (ms) | OBS 33 median / p95 / max (ms) | Render skips 32 / 33 | Output skips 32 / 33 |
|---|---:|---:|---:|---:|---:|---:|
| All measured windows | 30,244 / 30,289 | 29.9 / 29.9 | 33.3 / 34.9 / 205.5 | 33.3 / 34.7 / 134.7 | 0 / 0 | 0 / 0 |
| auditorium settled | 552 / 552 | 30.0 / 30.0 | 33.4 / 34.4 / 49.0 | 33.3 / 34.8 / 38.5 | 0 / 0 | 0 / 0 |
| auditorium zoom in | 1,057 / 1,057 | 30.0 / 30.0 | 33.3 / 34.5 / 35.9 | 33.3 / 34.6 / 40.0 | 0 / 0 | 0 / 0 |
| auditorium zoom out | 1,056 / 1,056 | 30.0 / 30.0 | 33.3 / 34.4 / 40.2 | 33.3 / 34.5 / 39.2 | 0 / 0 | 0 / 0 |
| auditorium fade-down-zoom | 1,488 / 1,488 | 30.0 / 30.0 | 33.3 / 35.0 / 45.7 | 33.3 / 35.1 / 44.3 | 0 / 0 | 0 / 0 |
| auditorium fade-up-wide | 1,488 / 1,488 | 30.0 / 30.0 | 33.3 / 35.1 / 36.4 | 33.3 / 35.0 / 47.1 | 0 / 0 | 0 / 0 |
| lobby return-cut | 382 / 396 | 26.5 / 27.5 | 33.4 / 92.2 / 205.5 | 33.3 / 66.2 / 134.7 | 0 / 0 | 0 / 0 |
| lobby settled | 552 / 552 | 30.0 / 30.0 | 33.4 / 36.6 / 39.0 | 33.3 / 34.7 / 42.3 | 0 / 0 | 0 / 0 |
| lobby zoom in | 1,056 / 1,056 | 30.0 / 30.0 | 33.4 / 36.3 / 38.9 | 33.3 / 34.6 / 39.8 | 0 / 0 | 0 / 0 |
| lobby zoom out | 1,056 / 1,056 | 30.0 / 30.0 | 33.3 / 36.6 / 40.1 | 33.3 / 34.6 / 38.1 | 0 / 0 | 0 / 0 |
| lobby fly-through | 13,171 / 13,202 | 30.0 / 29.9 | 33.3 / 34.9 / 67.9 | 33.3 / 34.6 / 49.6 | 0 / 0 | 0 / 0 |
| auditorium t1 | 2,650 / 2,648 | 29.9 / 29.6 | 33.3 / 34.6 / 38.8 | 33.3 / 34.7 / 40.1 | 0 / 0 | 0 / 0 |
| auditorium t2 | 3,079 / 3,079 | 30.0 / 30.0 | 33.3 / 34.5 / 37.1 | 33.3 / 34.6 / 36.9 | 0 / 0 | 0 / 0 |
| auditorium t3 | 2,657 / 2,659 | 30.0 / 30.0 | 33.3 / 34.6 / 36.3 | 33.3 / 34.6 / 37.1 | 0 / 0 | 0 / 0 |

### Quiet, synced 60 fps

| Room and moment | Frames 32 / 33 | FPS 32 / 33 | OBS 32 median / p95 / max (ms) | OBS 33 median / p95 / max (ms) | Render skips 32 / 33 | Output skips 32 / 33 |
|---|---:|---:|---:|---:|---:|---:|
| All measured windows | 60,328 / 60,430 | 59.7 / 59.7 | 16.7 / 18.9 / 280.6 | 16.7 / 18.8 / 252.6 | 0 / 0 | 0 / 0 |
| auditorium settled | 1,104 / 1,105 | 60.0 / 60.0 | 16.7 / 17.9 / 24.1 | 16.7 / 17.8 / 19.9 | 0 / 0 | 0 / 0 |
| auditorium zoom in | 2,114 / 2,115 | 60.0 / 60.0 | 16.6 / 17.8 / 19.3 | 16.7 / 17.7 / 23.0 | 0 / 0 | 0 / 0 |
| auditorium zoom out | 2,115 / 2,116 | 60.0 / 60.1 | 16.7 / 17.7 / 18.9 | 16.7 / 17.8 / 18.9 | 0 / 0 | 0 / 0 |
| auditorium fade-down-zoom | 2,976 / 2,977 | 60.0 / 60.0 | 16.7 / 18.1 / 29.7 | 16.6 / 18.0 / 35.3 | 0 / 0 | 0 / 0 |
| auditorium fade-up-wide | 2,976 / 2,977 | 60.0 / 60.0 | 16.6 / 18.1 / 23.3 | 16.7 / 18.0 / 21.1 | 0 / 0 | 0 / 0 |
| lobby return-cut | 673 / 698 | 46.6 / 48.4 | 16.8 / 39.0 / 280.6 | 16.7 / 25.3 / 252.6 | 0 / 0 | 0 / 0 |
| lobby settled | 1,104 / 1,107 | 60.0 / 60.1 | 16.7 / 20.6 / 22.3 | 16.6 / 19.2 / 33.5 | 0 / 0 | 0 / 0 |
| lobby zoom in | 2,112 / 2,113 | 59.9 / 60.0 | 16.7 / 20.1 / 38.7 | 16.6 / 18.2 / 43.0 | 0 / 0 | 0 / 0 |
| lobby zoom out | 2,115 / 2,113 | 60.0 / 60.0 | 16.7 / 19.6 / 21.8 | 16.7 / 18.2 / 22.0 | 0 / 0 | 0 / 0 |
| lobby fly-through | 26,264 / 26,311 | 59.8 / 59.9 | 16.7 / 18.5 / 58.2 | 16.7 / 18.5 / 54.7 | 0 / 0 | 0 / 0 |
| auditorium t1 | 5,312 / 5,311 | 59.9 / 59.3 | 16.6 / 19.3 / 28.3 | 16.6 / 19.3 / 21.5 | 0 / 0 | 0 / 0 |
| auditorium t2 | 6,153 / 6,157 | 59.9 / 60.0 | 16.6 / 19.1 / 21.2 | 16.6 / 19.1 / 21.5 | 0 / 0 | 0 / 0 |
| auditorium t3 | 5,310 / 5,330 | 60.0 / 60.0 | 16.7 / 19.3 / 21.2 | 16.6 / 19.3 / 21.1 | 0 / 0 | 0 / 0 |

### Quiet, uncapped

| Room and moment | Frames 32 / 33 | FPS 32 / 33 | OBS 32 median / p95 / max (ms) | OBS 33 median / p95 / max (ms) | Render skips 32 / 33 | Output skips 32 / 33 |
|---|---:|---:|---:|---:|---:|---:|
| All measured windows | 265,485 / 251,267 | 210.0 / 215.9 | 3.4 / 12.0 / 718.8 | 3.4 / 11.0 / 1047.6 | 0 / 0 | 0 / 0 |
| auditorium settled | 9,934 / 9,174 | 519.2 / 498.0 | 1.4 / 2.5 / 718.8 | 1.4 / 2.7 / 857.6 | 0 / 0 | 0 / 0 |
| auditorium zoom in | 13,198 / 11,768 | 374.5 / 332.7 | 2.5 / 3.5 / 476.7 | 2.5 / 4.1 / 1047.6 | 0 / 0 | 0 / 0 |
| auditorium zoom out | 13,010 / 12,714 | 366.7 / 360.7 | 2.6 / 3.4 / 462.7 | 2.6 / 3.4 / 689.5 | 0 / 0 | 0 / 0 |
| auditorium fade-down-zoom | 13,770 / 13,895 | 277.5 / 280.0 | 3.3 / 5.7 / 20.9 | 3.2 / 5.6 / 25.6 | 0 / 0 | 0 / 0 |
| auditorium fade-up-wide | 14,284 / 14,428 | 287.8 / 290.7 | 3.1 / 5.6 / 16.9 | 3.1 / 5.6 / 13.3 | 0 / 0 | 0 / 0 |
| lobby return-cut | 1,528 / 1,944 | 105.8 / 134.7 | 6.6 / 15.1 / 234.1 | 5.3 / 13.8 / 221.5 | 0 / 0 | 0 / 0 |
| lobby settled | 3,662 / 4,192 | 198.8 / 227.5 | 4.9 / 7.6 / 22.5 | 4.3 / 6.1 / 16.7 | 0 / 0 | 0 / 0 |
| lobby zoom in | 6,597 / 7,789 | 187.2 / 220.9 | 5.0 / 8.9 / 28.4 | 4.1 / 8.0 / 14.9 | 0 / 0 | 0 / 0 |
| lobby zoom out | 7,668 / 8,919 | 217.5 / 252.9 | 4.3 / 7.4 / 37.1 | 3.7 / 6.1 / 15.3 | 0 / 0 | 0 / 0 |
| lobby fly-through | 87,767 / 78,777 | 127.4 / 133.6 | 5.8 / 18.6 / 401.0 | 6.0 / 15.5 / 216.1 | 0 / 0 | 0 / 0 |
| auditorium t1 | 28,804 / 27,784 | 318.8 / 309.4 | 2.9 / 5.2 / 389.6 | 2.9 / 5.1 / 452.2 | 0 / 0 | 0 / 0 |
| auditorium t2 | 35,439 / 32,940 | 342.6 / 319.4 | 2.7 / 4.7 / 426.3 | 2.9 / 4.8 / 16.9 | 0 / 0 | 0 / 0 |
| auditorium t3 | 29,824 / 26,943 | 334.6 / 299.8 | 2.7 / 5.1 / 34.1 | 3.0 / 5.4 / 494.4 | 0 / 0 | 0 / 0 |

### Uncapped with CPU stress

| Room and moment | Frames 32 / 33 | FPS 32 / 33 | OBS 32 median / p95 / max (ms) | OBS 33 median / p95 / max (ms) | Render skips 32 / 33 | Output skips 32 / 33 |
|---|---:|---:|---:|---:|---:|---:|
| All measured windows | 121,965 / 108,902 | 70.7 / 66.9 | 8.5 / 45.5 / 673.8 | 9.5 / 45.8 / 593.2 | 0 / 0 | 0 / 0 |
| auditorium settled | 4,169 / 2,893 | 226.2 / 156.9 | 4.0 / 7.8 / 27.9 | 4.9 / 14.1 / 59.3 | 0 / 0 | 0 / 0 |
| auditorium zoom in | 6,594 / 5,067 | 186.9 / 143.4 | 5.2 / 8.6 / 64.0 | 6.1 / 12.8 / 143.0 | 0 / 0 | 0 / 0 |
| auditorium zoom out | 7,146 / 6,027 | 202.6 / 170.8 | 4.8 / 6.7 / 23.4 | 5.8 / 7.8 / 21.7 | 0 / 0 | 0 / 0 |
| auditorium fade-down-zoom | 5,322 / 4,486 | 107.2 / 90.4 | 8.9 / 16.1 / 40.1 | 10.1 / 19.1 / 55.9 | 0 / 0 | 0 / 0 |
| auditorium fade-up-wide | 5,028 / 4,359 | 101.3 / 87.8 | 9.1 / 18.7 / 37.6 | 10.2 / 21.3 / 50.8 | 0 / 0 | 0 / 0 |
| lobby return-cut | 270 / 300 | 18.5 / 20.6 | 24.4 / 192.8 / 673.8 | 23.3 / 199.1 / 552.9 | 0 / 0 | 0 / 0 |
| lobby settled | 1,278 / 1,057 | 69.3 / 57.2 | 13.3 / 25.5 / 45.3 | 14.7 / 35.1 / 84.1 | 0 / 0 | 0 / 0 |
| lobby zoom in | 2,136 / 2,168 | 60.5 / 61.4 | 14.4 / 32.6 / 92.0 | 13.5 / 33.6 / 127.7 | 0 / 0 | 0 / 0 |
| lobby zoom out | 2,366 / 2,453 | 66.8 / 69.0 | 13.1 / 27.7 / 91.4 | 12.6 / 28.2 / 98.2 | 0 / 0 | 0 / 0 |
| lobby fly-through | 44,893 / 39,703 | 39.0 / 37.8 | 20.8 / 57.2 / 443.1 | 20.3 / 64.8 / 593.2 | 0 / 0 | 0 / 0 |
| auditorium t1 | 12,655 / 12,359 | 140.2 / 137.0 | 6.4 / 12.5 / 35.7 | 6.5 / 12.6 / 35.4 | 0 / 0 | 0 / 0 |
| auditorium t2 | 16,448 / 15,067 | 160.3 / 145.9 | 5.8 / 10.5 / 30.3 | 6.3 / 11.5 / 23.3 | 0 / 0 | 0 / 0 |
| auditorium t3 | 13,660 / 12,963 | 151.5 / 143.4 | 5.9 / 11.7 / 73.9 | 6.2 / 12.1 / 53.6 | 0 / 0 | 0 / 0 |

### Recording and 4K playback, 30 fps

| Room and moment | Frames 32 / 33 | FPS 32 / 33 | OBS 32 median / p95 / max (ms) | OBS 33 median / p95 / max (ms) | Render skips 32 / 33 | Output skips 32 / 33 |
|---|---:|---:|---:|---:|---:|---:|
| All measured windows | 7,558 / 7,571 | 29.8 / 29.9 | 33.3 / 35.0 / 256.6 | 33.3 / 34.8 / 187.2 | 0 / 0 | 0 / 0 |
| auditorium settled | 138 / 138 | 30.0 / 30.0 | 33.2 / 35.6 / 37.9 | 33.5 / 35.5 / 37.0 | 0 / 0 | 0 / 0 |
| auditorium zoom in | 264 / 264 | 30.0 / 30.0 | 33.3 / 34.8 / 35.6 | 33.3 / 34.7 / 36.2 | 0 / 0 | 0 / 0 |
| auditorium zoom out | 264 / 264 | 30.0 / 30.0 | 33.4 / 34.3 / 36.2 | 33.3 / 34.5 / 35.5 | 0 / 0 | 0 / 0 |
| auditorium fade-down-zoom | 372 / 372 | 30.0 / 30.0 | 33.4 / 35.0 / 40.1 | 33.4 / 35.0 / 37.0 | 0 / 0 | 0 / 0 |
| auditorium fade-up-wide | 372 / 372 | 30.0 / 30.0 | 33.3 / 35.3 / 37.0 | 33.4 / 35.3 / 37.2 | 0 / 0 | 0 / 0 |
| lobby return-cut | 90 / 94 | 24.9 / 26.1 | 33.2 / 88.3 / 256.6 | 33.3 / 68.5 / 187.2 | 0 / 0 | 0 / 0 |
| lobby settled | 138 / 138 | 29.9 / 30.0 | 33.4 / 37.8 / 57.4 | 33.4 / 34.6 / 34.9 | 0 / 0 | 0 / 0 |
| lobby zoom in | 264 / 264 | 30.0 / 30.0 | 33.4 / 36.2 / 38.6 | 33.3 / 34.6 / 62.6 | 0 / 0 | 0 / 0 |
| lobby zoom out | 264 / 264 | 30.0 / 30.0 | 33.3 / 36.8 / 38.5 | 33.4 / 34.6 / 35.3 | 0 / 0 | 0 / 0 |
| lobby fly-through | 3,294 / 3,305 | 29.9 / 30.0 | 33.3 / 35.0 / 107.1 | 33.3 / 34.7 / 81.4 | 0 / 0 | 0 / 0 |
| auditorium t1 | 663 / 662 | 29.9 / 29.9 | 33.3 / 34.5 / 40.2 | 33.3 / 34.8 / 45.7 | 0 / 0 | 0 / 0 |
| auditorium t2 | 770 / 770 | 30.0 / 30.0 | 33.3 / 34.6 / 36.6 | 33.4 / 34.6 / 36.2 | 0 / 0 | 0 / 0 |
| auditorium t3 | 665 / 664 | 30.0 / 30.0 | 33.4 / 34.6 / 36.1 | 33.4 / 34.6 / 36.1 | 0 / 0 | 0 / 0 |

### Recording and 4K playback, uncapped

| Room and moment | Frames 32 / 33 | FPS 32 / 33 | OBS 32 median / p95 / max (ms) | OBS 33 median / p95 / max (ms) | Render skips 32 / 33 | Output skips 32 / 33 |
|---|---:|---:|---:|---:|---:|---:|
| All measured windows | 54,270 / 51,918 | 173.7 / 162.8 | 4.0 / 16.2 / 485.0 | 4.1 / 15.6 / 334.0 | 0 / 1 | 0 / 1 |
| auditorium settled | 1,870 / 1,118 | 405.8 / 242.2 | 1.6 / 6.1 / 61.2 | 3.6 / 7.2 / 13.5 | 0 / 0 | 0 / 0 |
| auditorium zoom in | 2,794 / 2,025 | 316.9 / 229.7 | 2.6 / 5.5 / 363.4 | 3.8 / 7.7 / 25.8 | 0 / 0 | 0 / 0 |
| auditorium zoom out | 3,148 / 2,775 | 356.9 / 314.8 | 2.5 / 4.1 / 485.0 | 3.0 / 4.4 / 9.6 | 0 / 0 | 0 / 0 |
| auditorium fade-down-zoom | 2,190 / 2,510 | 176.5 / 202.3 | 5.4 / 8.7 / 35.8 | 4.5 / 8.4 / 17.4 | 0 / 0 | 0 / 0 |
| auditorium fade-up-wide | 2,591 / 3,178 | 208.8 / 256.2 | 4.4 / 7.4 / 133.0 | 3.5 / 6.6 / 15.2 | 0 / 0 | 0 / 0 |
| lobby return-cut | 310 / 384 | 85.8 / 106.3 | 6.4 / 19.1 / 377.5 | 6.8 / 16.1 / 234.4 | 0 / 0 | 0 / 0 |
| lobby settled | 943 / 898 | 204.6 / 194.9 | 4.5 / 7.3 / 51.5 | 5.0 / 7.0 / 10.0 | 0 / 0 | 0 / 0 |
| lobby zoom in | 1,795 / 1,674 | 203.6 / 189.8 | 4.5 / 8.3 / 24.6 | 4.6 / 9.6 / 38.9 | 0 / 0 | 0 / 0 |
| lobby zoom out | 1,701 / 1,852 | 193.0 / 210.0 | 5.0 / 7.7 / 13.3 | 4.4 / 8.1 / 16.0 | 0 / 0 | 0 / 0 |
| lobby fly-through | 15,908 / 15,574 | 94.2 / 88.7 | 7.3 / 27.8 / 298.6 | 7.9 / 26.5 / 334.0 | 0 / 1 | 0 / 1 |
| auditorium t1 | 5,646 / 6,299 | 251.4 / 282.1 | 3.7 / 6.5 / 122.4 | 3.2 / 5.7 / 55.0 | 0 / 0 | 0 / 0 |
| auditorium t2 | 8,092 / 7,414 | 312.4 / 287.3 | 3.0 / 5.2 / 24.3 | 3.3 / 5.2 / 16.7 | 0 / 0 | 0 / 0 |
| auditorium t3 | 7,282 / 6,217 | 326.7 / 279.0 | 2.9 / 5.3 / 37.2 | 3.3 / 5.7 / 17.0 | 0 / 0 | 0 / 0 |

### OBS render time

Median and maximum of the OBS panel’s rolling average, read at each moment’s end. The skip fraction uses exact counter deltas.

| Leg | OBS | Median (ms) | Maximum (ms) | Render skips / frames |
|---|---:|---:|---:|---:|
| Quiet, 30 fps | 32 | 0.24 | 0.39 | 0 / 60,643 |
| Quiet, 30 fps | 33 | 0.24 | 0.37 | 0 / 60,812 |
| Quiet, synced 60 fps | 32 | 0.26 | 0.43 | 0 / 60,660 |
| Quiet, synced 60 fps | 33 | 0.26 | 0.45 | 0 / 60,723 |
| Quiet, uncapped | 32 | 0.29 | 0.83 | 0 / 75,883 |
| Quiet, uncapped | 33 | 0.29 | 0.76 | 0 / 69,868 |
| Uncapped with CPU stress | 32 | 0.43 | 0.87 | 0 / 103,642 |
| Uncapped with CPU stress | 33 | 0.41 | 0.87 | 0 / 97,738 |
| Recording and 4K playback, 30 fps | 32 | 0.35 | 0.41 | 0 / 15,200 |
| Recording and 4K playback, 30 fps | 33 | 0.35 | 0.40 | 0 / 15,195 |
| Recording and 4K playback, uncapped | 32 | 0.47 | 0.92 | 0 / 18,757 |
| Recording and 4K playback, uncapped | 33 | 0.43 | 1.25 | 1 / 19,139 |

### Fly-through wall time

Time from the live control command to the native OBS cut, including preparation and playback. The early harness returned only when the native cut completed. Later visits also sampled the video clock.

| Leg | OBS | Native cuts / visits | Minimum / median / maximum (s) |
|---|---:|---:|---:|
| Quiet, 30 fps | 32 | 8 / 8 | 54.9 / 54.9 / 54.9 |
| Quiet, 30 fps | 33 | 8 / 8 | 55.1 / 55.2 / 55.2 |
| Quiet, synced 60 fps | 32 | 8 / 8 | 54.9 / 54.9 / 54.9 |
| Quiet, synced 60 fps | 33 | 8 / 8 | 54.9 / 54.9 / 54.9 |
| Quiet, uncapped | 32 | 8 / 8 | 74.3 / 85.4 / 105.5 |
| Quiet, uncapped | 33 | 8 / 8 | 63.5 / 74.7 / 79.6 |
| Uncapped with CPU stress | 32 | 8 / 8 | 140.7 / 144.1 / 147.0 |
| Uncapped with CPU stress | 33 | 8 / 8 | 128.6 / 131.3 / 135.4 |
| Recording and 4K playback, 30 fps | 32 | 2 / 2 | 55.2 / 55.2 / 55.2 |
| Recording and 4K playback, 30 fps | 33 | 2 / 2 | 55.2 / 55.2 / 55.2 |
| Recording and 4K playback, uncapped | 32 | 2 / 2 | 81.5 / 84.5 / 87.4 |
| Recording and 4K playback, uncapped | 33 | 2 / 2 | 85.7 / 87.8 / 89.8 |

### Process resources

Time-weighted means across measured windows. CPU is percent of one logical core. Windows GPU engine percentages remain separate. Dedicated committed memory and resident local memory are MiB. Renderer values sum the browser renderer PIDs. The evidence archive retains each PID, moment and visit. A dash means the counter was unavailable.

| Leg | OBS | Process | CPU % | 3D % | Copy % | Decode % | Encode % | Dedicated MiB | Resident MiB |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| Quiet, 30 fps | 32 | renderer | 36.0 | 0.0 | 0.0 | 0.0 | 0.0 | — | 0.0 |
| Quiet, 30 fps | 32 | gpu-process | 23.8 | 14.8 | 0.0 | 9.7 | 0.0 | 2964.4 | 2149.8 |
| Quiet, 30 fps | 32 | obs64.exe | 15.9 | 16.5 | 0.0 | 5.3 | 0.0 | 403.7 | 294.9 |
| Quiet, 30 fps | 33 | gpu-process | 21.8 | 5.9 | 0.0 | 2.8 | 0.0 | 2547.5 | 2086.1 |
| Quiet, 30 fps | 33 | obs64.exe | 18.3 | 15.9 | 0.0 | 5.3 | 0.0 | 384.2 | 324.9 |
| Quiet, 30 fps | 33 | renderer | 34.0 | 0.0 | 0.0 | 0.0 | 0.0 | — | 0.0 |
| Quiet, synced 60 fps | 32 | obs64.exe | 17.6 | 9.9 | 0.0 | 5.3 | 0.0 | 4793.4 | 291.5 |
| Quiet, synced 60 fps | 32 | renderer | 54.9 | 0.0 | 0.0 | 0.0 | 0.0 | — | 0.0 |
| Quiet, synced 60 fps | 32 | gpu-process | 35.6 | 28.7 | 0.1 | 9.4 | 0.0 | 2824.3 | 2157.9 |
| Quiet, synced 60 fps | 33 | obs64.exe | 17.6 | 15.2 | 0.0 | 5.1 | 0.0 | 381.4 | 298.0 |
| Quiet, synced 60 fps | 33 | renderer | 51.2 | 0.0 | 0.0 | 0.0 | 0.0 | — | 0.0 |
| Quiet, synced 60 fps | 33 | gpu-process | 35.0 | 17.5 | 0.3 | 2.8 | 0.0 | 2534.9 | 2100.5 |
| Quiet, uncapped | 32 | renderer | 221.8 | 0.0 | 0.0 | 0.0 | 0.0 | — | 0.0 |
| Quiet, uncapped | 32 | gpu-process | 188.8 | 88.9 | 0.3 | 7.5 | 0.0 | 3003.1 | 2146.8 |
| Quiet, uncapped | 32 | obs64.exe | 28.4 | 1.0 | 0.0 | 4.6 | 0.0 | 38340.0 | 288.1 |
| Quiet, uncapped | 33 | gpu-process | 171.3 | 77.8 | 0.2 | 2.3 | 0.0 | 2655.3 | 2169.8 |
| Quiet, uncapped | 33 | renderer | 213.7 | 0.0 | 0.0 | 0.0 | 0.0 | — | 0.0 |
| Quiet, uncapped | 33 | obs64.exe | 28.3 | 1.4 | 0.0 | 4.6 | 0.0 | 49297.9 | 304.2 |
| Uncapped with CPU stress | 32 | gpu-process | 188.4 | 43.4 | 0.2 | 6.0 | 0.0 | 2991.8 | 2153.2 |
| Uncapped with CPU stress | 32 | renderer | 220.4 | 0.0 | 0.0 | 0.0 | 0.0 | — | 0.0 |
| Uncapped with CPU stress | 32 | obs64.exe | 34.1 | 5.5 | 0.0 | 4.7 | 0.0 | 58980.2 | 283.3 |
| Uncapped with CPU stress | 33 | renderer | 217.6 | 0.0 | 0.0 | 0.0 | 0.0 | — | 0.0 |
| Uncapped with CPU stress | 33 | obs64.exe | 34.5 | 7.1 | 0.0 | 4.5 | 0.0 | 33638.9 | 310.3 |
| Uncapped with CPU stress | 33 | gpu-process | 180.0 | 22.0 | 0.3 | 1.6 | 0.0 | 2650.1 | 2081.0 |
| Recording and 4K playback, 30 fps | 32 | renderer | 37.7 | 0.0 | 0.0 | 0.0 | 0.0 | — | 0.0 |
| Recording and 4K playback, 30 fps | 32 | obs64.exe | 18.5 | 18.1 | 0.0 | 0.0 | 25.0 | 392.0 | 275.4 |
| Recording and 4K playback, 30 fps | 32 | gpu-process | 27.4 | 15.4 | 0.0 | 9.2 | 0.0 | 2990.5 | 1585.6 |
| Recording and 4K playback, 30 fps | 33 | renderer | 32.0 | 0.0 | 0.0 | 0.0 | 0.0 | — | 0.0 |
| Recording and 4K playback, 30 fps | 33 | obs64.exe | 17.1 | 20.9 | 0.0 | 0.0 | 24.9 | 379.3 | 286.1 |
| Recording and 4K playback, 30 fps | 33 | gpu-process | 22.2 | 7.2 | 0.0 | 2.8 | 0.0 | 2665.2 | 1565.1 |
| Recording and 4K playback, uncapped | 32 | renderer | 210.2 | 0.0 | 0.0 | 0.0 | 0.0 | — | 0.0 |
| Recording and 4K playback, uncapped | 32 | gpu-process | 188.9 | 80.8 | 0.3 | 7.3 | 0.0 | 3004.8 | 1716.0 |
| Recording and 4K playback, uncapped | 32 | obs64.exe | 27.3 | 4.3 | 0.0 | 0.0 | 21.3 | 20684.7 | 246.6 |
| Recording and 4K playback, uncapped | 33 | obs64.exe | 31.9 | 4.3 | 0.0 | 0.0 | 21.3 | 18995.6 | 279.9 |
| Recording and 4K playback, uncapped | 33 | gpu-process | 179.6 | 74.8 | 0.3 | 2.2 | 0.0 | 2807.7 | 1535.3 |
| Recording and 4K playback, uncapped | 33 | renderer | 207.3 | 0.0 | 0.0 | 0.0 | 0.0 | — | 0.0 |

## Cleanup and handoff

The isolated QA server, relay, bridge, samplers, portable OBS and CEF, VLC, Edge, stress helpers and recording guardian were closed. The final process and listener checks found no job application or listener on 18780?18789. Every QA recording was deleted. Both VLC preference files and the three backed-up OBS 32 portable settings files matched their original hashes. The OBS 33 QA installation retains its portable marker and quiet 30 fps collection with obs-websocket disabled. The owner?s installed OBS stayed closed. Disk remained above the 10 GB stop point. Weekly usage was 29% at completion. The live pages and services, hosted edition and release zip received no changes.
