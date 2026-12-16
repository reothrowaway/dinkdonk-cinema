# Job 44 · Christmas lobby P1 · 16 Dec 2026

[QA page](../cinema-3d.html) · [Renderer](../shared/three-world.js) · [Real chat at 1080p](three/p1/cinema-3d-chat.png) · [Free orbit](three/p1/free.png)

**For Claude's review on `experimental/threejs-world` at 52250aad.** Local experiment only. No commit, release, deployment, OBS session, bake or production render. The HTML, renderer and notes are new. Git ignores the entire `roxy3d/three/` directory. Include the eight files in [the asset manifest](three/lobby/MANIFEST.sha256) and that manifest explicitly when committing. Keep QA dependencies, intermediate files, screenshots containing chat and the .blend local. The scripts and evidence under `three/p1/` are also ignored. Select them individually for review.

## What draws the picture

[DOM inventory during QA](three/p1/views.json) · [Page generation](three/p1/page.py)

| Live source | P1 |
|---|---|
| `#bgimg` and SB's adjacent plate canvas, additive `#loop` at 2 | The single three.js room canvas samples the approved base, adds one phase in display space and clamps. With `loop=0` it uses the lit dry still. The first artImgs record keeps the filename for the scenery selector. The Yule clock shares the phase time. |
| `#glow`, MARQ.dry, wet canopy patches, foreground rain movie | No separate glow in out10x9. The dry box and wet effects are disabled for winter. There is no rain movie in the pack. |
| Occluders, seam repairs, wall tops, winter trim, other fixed slices | The visible portion is the premultiplied 2× foreground, previously a DOM image at 1390. Three composites it over the loop. The original GL image remains a hidden source for the walker shader's edge correction. The page's dummy placements are still hidden. |
| Marquee shadow/light and chase, `.artov` windows and dips, prop loops, glass, jukebox, TV, claw, animated occluders | Already painted by gl-lobby2's scenery and fixture batches. No second paint. Their DOM state and listeners still drive those batches. Skipped redundant .artov image requests. |
| Poll cloth and picture (1391/1392), walker canvas (1401), event performers, reactions, weather, names, bubbles, filters | Retained the live renderers and order. The original walker canvas also contains moving scenery, including the marquee. It stays above the fixed foreground. |

The calibrated camera views the receiver and loaded model together under lobbyRoot. The director's orthographic view uses the live rounded camera transform. At a fixed projection every mesh hit along one ray samples the same texel. Drawing the meshes plus the receiver took **7.3 ms median, 925 draws** vs **1.5 ms, one draw** for the receiver alone, three synchronous samples each at 3840×2160 including a one-pixel readback. The room hides the meshes after warm-up. Free view draws them and omits the receiver. Drag to orbit and wheel to zoom. A debug-only 2× depth pass limits repeated projections on hidden faces. Newly exposed surfaces use flat colors and lack route bakes. Some stretched details and dark patches remain visible off axis. The room projection ends at the original frame.

The first version rendered each changed camera position directly into the device viewport. It lost speed on zooms. The final version retains a larger orthographic crop between phase changes, mapping the director's exact subrectangle by compositor transform. At 1080p it keeps a 3840×2160 backing store. If the view escapes the crop or devicePixelRatio × scale × zoom exceeds its sample density, it redraws immediately. The 2× plate activates above 1.3, retaining the live director's resolution floor. No per-frame video uploads. The GL loop and its flight pause, GPU backpressure, fps cap and loading reveal gate both renderers. Textures upload with initTexture, followed by compileAsync and an actual render under the cover.

## Export and registration

[Export script](three/p1/export.py) · [Log](three/p1/export.log) · [Mesh summary](three/p1/mesh.json) · [Camera](three/lobby/camera.json) · [Landmarks](three/lobby/landmarks.json) · [Browser check](three/p1/register.mjs) · [Measurements](three/p1/registration.json)

Verified the doors30b master against P0. The earlier Blender executable was absent. Used the official Windows x64 5.2.3 archive after matching Blender's SHA-256. Background mode, auto-execution off, frame 1. Evaluated meshes grouped by material and changing part, excluding hidden helpers and enclosing sky/volume. Kept the fir geometry. No baked lighting. gltfpack 1.3.0 with `-cc -ce ext -noq -kn -km` and the vendored decoder. Kept floating point positions after a precision warning on the integer trial. **26,223,732 bytes, 4,727,518 triangles, 814 flat materials, 44 named nodes**. Door leaves and trim, sign groups, marquee, projector, poll housing, TV, jukebox and claw are separated. Front hinges, cloth and vehicles have anchors for page-only pieces. This is a static export. It does not rig the door animations or author vehicle meshes.

For each of 12 distributed survey targets the exporter recorded an evaluated vertex and independent P(u,v,z) coordinates. Three.js found the nearest decoded GLB vertex in world space and projected it at 1920×1080. **Maximum error 0.000068 px** against 0.5 px allowed.

**Depth differs.** Rendered only the GLB with a depth test at 3840×2160. Converted the nearest surface to the lobby scale with `1000 + round(100 × (u + v))` and compared with R×256+G where B was positive in `_depth@2x.png`. All 2,765,811 covered pixels had geometry. 35,744 exact, 2,218,378 within half a tile. Absolute error median 26, mean 52.39, p95 180, p99 686, max 1301 in sort units (100 per tile). Signed bias +39.04. A physical surface varies across a slice that has one assigned sort value. The mask also omits moving pieces and uses hand-drawn tops. This rules out substituting the raw Z buffer for either live walker mask. Both original masks remain in use. No depth equality claim.

## Loop and color

[Builder](three/p1/phases.py) · [Index](three/lobby/loop/index.json) · [Reconstruction](three/p1/reconstruction.json) · [Checks](three/p1/check.py)

FFmpeg 7.1, BT.709 RGB24. A 4×4 block lookup per phase addresses a shared lossless PNG atlas per resolution. Black is slot zero. Repeated tiles share indices. Bilinear taps cross tile boundaries in source space. The 48 phases repeat every 2 seconds at 24 fps. Reopened the PNGs and compared each reconstructed phase plus the matching base to that base plus the decoded frame, saturated per channel. Both sizes had **zero mean and peak error over all 144 frames**. Also checked the first 48 deltas before addition. 49,849 and 223,066 unique slots. RGBA8 allocation including lookup pages is 26.86 + 108.55 = **135.40 MiB**, without mips. The GLB buffers expand to 71.3 MiB. Both bases and foreground add 71.2 MiB. The cached color surface alone is 31.6 MiB at 1080p, before depth, browser copies and the live walker assets.

[Capture script](three/p1/compare.mjs) · [Metric script](three/p1/metrics.py) · [Regional results](three/p1/regions.json)

Paired 1920×1080 captures with identical CSS transforms, phase 17 of the 2× loop, filters off and real messages arriving. The test hid walkers and their shared scenery canvas, weather, reactions and other moving overlays in both pages. It kept the poll underlay and held the local screen switch through the draft refresh. The poll showed the current standby message. The full chat screenshots are separate. RGB mean absolute errors on a 0–255 scale for nine equal rectangles, in reading order.

| View | Live | P1 | Overall | Top L/C/R | Middle L/C/R | Bottom L/C/R | p99 / max |
|---|---|---|---:|---|---|---|---|
| Wide | [PNG](three/p1/lobby-wide.png) | [PNG](three/p1/cinema-3d-wide.png) | 0.1985 | .246 / .202 / .019 | .300 / .256 / .141 | .198 / .227 / .198 | 2 / 61 |
| Director 1.85× | [PNG](three/p1/lobby-director.png) | [PNG](three/p1/cinema-3d-director.png) | 0.1107 | .050 / .061 / .126 | .092 / .129 / .151 | .102 / .193 / .093 | 2 / 61 |
| Poll 3.9816× | [PNG](three/p1/lobby-poll.png) | [PNG](three/p1/cinema-3d-poll.png) | 0.2127 | .259 / .254 / .339 | .234 / .008 / .290 | .198 / .094 / .240 | 3 / 32 |

The largest differences are sparse. At most 0.069% of pixels differ by more than 25 in any channel. Browser video color conversion, fractional sampling and compositing differ from the offline test. The plate comparison does not certify every event, emote or poster.

## Headless check

[Driver](three/p1/edge.mjs) · [A1](three/p1/A1.json) · [A2](three/p1/A2.json) · [C1](three/p1/C1.json) · [C2](three/p1/C2.json) · [Wide repeat](three/p1/C3wideOnly.json)

Edge 159.0.4402.55, ANGLE D3D11 on RTX 3050 6 GB, 1920×1080 at DPR 1, frame limit and GPU vsync disabled. Test server 18784, package relay 18785 because 18765 was down, Edge control on loopback 18786. Both pages used `everyone=1&fps=0&events=0&earlyPrep=0` with that relay and a fixed off filter. This checkout lacks the optional Christmas transition preload. No flight in this job. Live DGG traffic changed between sessions. No chat generation or replay.

QA copies used the same target overrides and timed consecutive completions of glWorld.draw with performance.now. Each leg ran 60 seconds. Wide fixed at 1×. Zoom alternated wide and six targets every five seconds, including two poll close-ups via the real camera command. The springs reached 3.95×. The speed leg kept the poll rolled up. The color check lowered it. These are draw intervals. Actual display presentations and real-load frame drops need OBS.

| Page / run | Wide fps | p50 / p99 ms | Worst ms | Zoom fps | p50 / p99 ms | Worst ms | Reveal s |
|---|---:|---|---:|---:|---|---:|---:|
| Live A1 | 611.1 | 1.2 / 19.2 | 67.8 | 625.2 | 1.4 / 3.3 | 36.6 | 8.27 |
| Live A2 | 591.5 | 1.4 / 18.6 | 38.6 | 525.4 | 1.7 / 3.8 | 116.3 | 8.62 |
| Direct B1 | 727.0 | 1.2 / 2.5 | 181.0 | 512.9 | 1.8 / 3.8 | 157.1 | 9.16 |
| Direct B2 | 682.0 | 1.4 / 2.8 | 76.0 | 572.4 | 1.6 / 3.3 | 55.3 | 9.41 |
| Cached C1 / repeat | 601.3 | 1.6 / 3.3 | 37.7 | 717.6 | 1.3 / 2.6 | 25.6 | 9.05 |
| Cached C2 | 731.4 | 1.2 / 2.5 | 31.9 | 660.2 | 1.4 / 2.8 | 22.4 | 9.58 |

A1/B1/B2/A2 measured the first implementation. Both cached runs followed that block. A discarded initial test intercepted the HTML response, which blocked access to the local chat socket. The driver now serves instrumented local files and checks incoming MSG frames. C1 wide began at 1.076× and settled to 1×. Its 770.6 fps is excluded. The replacement explicitly reset the position and spring velocities before timing.

**The cached version averaged 666.3 vs 601.3 fps wide (+10.8%) and 688.9 vs 575.3 fps on zooms (+19.7%).** Wide p50 varied and the repeat's 1.6 ms was worse than both live runs. The cached p99 was lower in every comparison. The reveal averaged 9.32 s vs 8.45 s for the two full runs. The separate wide repeat revealed at 9.53 s. No normal-run page or console errors. The last free-view improvement affects only orbit mode.

[Root page checks](three/p1/smoke.json) · [Loss and recovery](three/p1/fallback.json) · [Free camera](three/p1/orbit.json)

The uninstrumented QA page revealed with real chat at the default 30 setting and at 60 with director off, selecting the 2× and 1× loops respectively. These were smoke checks. Simulated WebGL2 creation failure, a shader error, glroom=0 and an unrecovered context loss all navigated to lobby.html with the query intact. A context restored after 400 ms resumed drawing. The real transition was not exercised. Test services, browsers and export processes were closed and their PIDs and listening ports checked. Codex weekly usage finished at 17%.

## Job 45

Review the pairs and the depth exception first. Keep both original masks for the room. Run the real-load OBS comparison at 30, 60 and uncapped. Check presented frames, CPU per draw against 4.43 ms, first reveal, worst director and poll gaps, memory pressure and recovery after repeated zooms. Verify the transition pack is available, then check skips, the pause and the first frame back. Include a close-up past 2× and the maximum poll zoom to look for softening or an exposed crop edge. Real-load speed, flight behavior, and the cost of a resident auditorium remain open.
