# Migrating a live visual product to a new renderer safely (pre-rendered stills + overlays -> one three.js world)

Research pass 16 Dec 2026, web only (no local project files, servers or GPU touched). Every claim below carries its source; points marked "Inference" are my reasoning applied to the DinkDonk lobby/auditorium port, not sourced facts.

## 1. Migration strategy: strangler fig, parallel run, feature flags, parity, gates

### Takeaway
The safe pattern is incremental replacement behind a seam (strangler fig / branch by abstraction), with the old renderer kept selectable at all times and a parallel-run or "dark launch" phase before cut-over. "Feature parity" defined as "exactly what we have today" is the classic trap; define parity as a written, measurable list per room (look, life, events, perf), and set go/no-go gates on it. The best game precedent, Diablo II: Resurrected, kept the original game running underneath the new 3D renderer with an instant legacy-graphics toggle.

### Cited Findings
**Strangler fig / legacy displacement (Fowler, Cartwright, Horn, Lewis)**
- Fowler revisited the strangler fig in Aug 2024 ("Rewriting Strangler Fig"), describing it as a metaphor for the gradual replacement of a legacy system and pointing to the longer legacy-displacement patterns article for the core activities — [Fowler 2024](https://www.martinfowler.com/articles/2024-strangler-fig-rewrite.html); [Fowler bliki](https://www.martinfowler.com/bliki/StranglerFigApplication.html)
- Feature parity is called out as a pitfall: a promise of exactly what users have today (plus hidden improvements) is hard to deliver; defining and agreeing current "as is" functionality was "a huge effort"; and parity goals tend to push teams into a single, risky big-bang cut-over — [Patterns of Legacy Displacement, "Treadmill" section](https://martinfowler.com/articles/patterns-legacy-displacement/)
- Big-bang programs risk abandoning most of the work when needs change; requirements signed off up front drift away from real needs — [same](https://martinfowler.com/articles/patterns-legacy-displacement/)
- Useful named patterns: **Transitional Architecture** (temporary software that eases displacement and is removed afterwards; the risk-mitigation value of this "throw away" work should be made explicit), **Parallel Run** (legacy and new run side by side), **Dark Launching** (call the new feature without using its results, to assess performance impact), **Event Interception** (intercept state updates and route some to the new component), **Legacy Mimic** (new system keeps the old system's consumers working without them noticing) — [same](https://martinfowler.com/articles/patterns-legacy-displacement/)
- **Branch by Abstraction**: put an abstraction layer in front of the thing being replaced, move all clients onto it, build the new implementation behind the same abstraction, switch clients section by section, then delete the old one (and maybe the abstraction). Core theme: the system must build and run correctly at all times; use feature flags to run the new supplier in test environments and compare behavior; one variation verifies that old and new return the same results — [Fowler, BranchByAbstraction](https://martinfowler.com/bliki/BranchByAbstraction.html)

**Game precedent: Diablo II: Resurrected (2D/pre-rendered sprites -> real-time 3D)**
- The new 3D graphics engine runs on top of the original game as a layer; the legacy toggle swaps to classic visuals instantly at any time because the old game is still running underneath — [TweakTown](https://www.tweaktown.com/news/77944/diablo-2-remaster-lets-you-swap-to-classic-visuals-at-any-time/index.html); [Shacknews](https://shacknews.com/article/123758/switch-between-modern-and-legacy-graphics-diablo-2-resurrected)
- Developers said the toggle shows it is "the exact same code" underneath, and the original engine was kept so core loop, mechanics and feel stayed identical — [NME interview](https://www.nme.com/features/diablo-2-resurrected-interview-accessibility-to-the-front-3050815); [Blizzard news](https://news.blizzard.com/en-us/article/23722094/bringing-the-original-diablo-ii-experience-to-console)
- GDC talks: "Remastering a Classic: Diablo II: Resurrected" (half postmortem) and "Resurrecting a Classic" (building a modern 3D engine on top of an inherently 2D game); GDC 2022 talk by Drew McCrory on legacy vs modern design decisions — [GDC Vault 1028091](https://gdcvault.com/play/1028091/Remastering-a-Classic-Diablo-II); [GDC Vault 1028028](https://gdcvault.com/play/1028028/Resurrecting-a-Classic-Bringing-Diablo); [Game Developer](https://www.gamedeveloper.com/marketing/exploring-modernity-legacy-and-accessibility-in-diablo-ii-resurrected) (full talk contents not verified; partly gated)

**Counter-example: Warcraft III: Reforged (what went wrong)**
- Bloomberg (internal postmortem + 11 interviews) reported an early unclear vision and misalignment over remaster vs remake, which led to scope problems; leadership seemed out of touch with velocity and scope until very late; a small team struggled with scope; it shipped prematurely partly because pre-orders were taken; the postmortem cited the urge to ship an unfinished product under financial pressure — [PC Gamer summary](https://www.pcgamer.com/mismanagement-and-cut-costs-doomed-warcraft-3-reforged-a-new-report-finds); [Game Developer](https://gamedeveloper.com/business/report-blizzard-s-misfiring-i-warcraft-iii-i-remake-was-the-result-of-cost-cutting-and-mismanagement); [Bloomberg (paywalled)](https://www.bloomberg.com/news/articles/2021-07-22/inside-activision-blizzard-s-botched-warcraft-iii-reforged-game). Caveat: most sources unnamed.

### Inferences
- **Seam for this project**: the chat/roster/walker simulation, room director, events and control-panel commands are the "game logic"; the renderer is the replaceable "supplier". Branch by abstraction means: first make the live pages draw through a thin renderer interface (sprites, props, lights, camera, filters), then implement a three.js backend behind the same interface. This is exactly the D2R architecture (same simulation, swappable presentation) and makes a URL flag (`?renderer=three|classic`) cheap.
- **Fallbacks to keep** for the whole port: (a) URL flag; (b) panel switch per room; (c) automatic fallback to the classic page if WebGL2 context creation fails, if `webglcontextlost` fires and is not restored within N seconds, or if a frame-time watchdog trips (e.g. p95 above budget for 10 s). Remove the classic path only after the owner promotes and a stated number of clean streams pass.
- **Vertical slice vs broad shell**: given the earlier lobby WebGL rewrite lost 78 vs 313 fps uncapped and was dropped *after* measurement, the first milestone should be a **perf-representative vertical slice**: the lobby's fixed camera, the full static set, ~150 real-chat walkers, one filter, one zoom in/out, measured uncapped under the owner's load against the classic page. Only if it clears the perf gate do look and life work proceed. Broad shell first risks repeating the dropped attempt with more sunk cost.
- **Parity spec written up front** (avoid the "Treadmill" trap): per room, a checklist of (1) camera framings (fixed wide, director zoom targets, poll zoom); (2) static look (reference stills per framing, with numeric tolerance, see section 2); (3) life features (walkers, bubbles, sleeping emotes, jukebox, poll, marquee, events list); (4) control-panel commands; (5) perf budget. Explicitly list what is allowed to differ (e.g. light falloff in real time) so "parity" is not "identical pixels".
- **Milestone gates (proposal)**: G0 seam in place, classic still identical (pixel diff ~0 vs pre-seam). G1 slice perf gate passes uncapped and at 30/60. G2 static look parity per framing. G3 life parity (all checklist items). G3b auditorium. G4 camera move between rooms. G5 soak (hours) + OBS QA recording. G6 owner promotion. **Abandon/rethink** if G1 fails after a bounded number of optimization rounds (the club port succeeded in days; the lobby slice taking several times that without clearing the gate is the signal).
- Dark launch analogue: run the three.js page as a hidden/extra OBS source in the portable QA OBS (never live) while the classic page drives the view, to measure its cost under realistic load before it is visible.

### Gaps
- No public postmortem found for a web/three.js app porting pre-rendered 2D scenes to real-time 3D with numbers; precedent here is from games.
- GDC talk transcripts (D2R) were not readable; specific lessons (e.g. sprite/3D alignment, perf on low-end hardware) not verified.
- Grim Fandango Remastered / Monkey Island SE (also had old/new toggles) not researched in this pass.

## 2. Visual parity testing for WebGL

### Takeaway
Make frames deterministic (frozen clock, seeded randomness, fixed chat fixture only for test harness frames, render-on-demand, fixed viewport/DPR), capture the canvas, and diff with an anti-aliasing-aware tool. three.js's own CI uses headless Chromium screenshots with a per-pixel threshold of 0.1 and at most 0.1% differing pixels. Use pixelmatch/odiff for regression (three.js vs three.js), and a perceptual metric (NVIDIA FLIP) with per-region error maps for "three.js vs Blender reference", where exact equality is impossible.

### Cited Findings
**three.js's own screenshot test harness (good template)**
- Each example renders in headless Chromium; a deterministic-injection script is injected into every page via `evaluateOnNewDocument` (and prepended into workers, with `Math.random` rewritten); rendering is gated by `window._renderStarted` / `_renderFinished` flags — [three.js test/e2e/puppeteer.js](https://github.com/mrdoob/three.js/blob/dev/test/e2e/puppeteer.js)
- Numbers: `pixelThreshold = 0.1` (per-pixel error), `maxDifferentPixels = 0.1` (at most 0.1% of pixels differ); capture 800x500, downscaled by 1/2 before comparing; JPG quality 95; 2 s network idle; render timeout 5 s; 2 retries for timeouts or fully black frames; input events ignored — [same](https://github.com/mrdoob/three.js/blob/dev/test/e2e/puppeteer.js)
- Chromium flags used include `--ignore-gpu-blocklist`, `--disable-gpu-driver-bug-workarounds`, `--disable-gpu-watchdog`, Vulkan via lavapipe (software); 50 examples are on an exception list, with reasons such as timing issues (16), needing more render time (14), black screens (6), and sub-pixel rasterizer differences (2) — [same](https://github.com/mrdoob/three.js/blob/dev/test/e2e/puppeteer.js)

**Diff tools**
- **pixelmatch**: `threshold` default 0.1 (per-pixel, 0..1); `includeAA` false by default (anti-aliased pixels detected and ignored using Vyšniauskas 2009 detector); colors compared in OKLab with HyAB distance; outputs a diff image (`diffColor` red, `aaColor` yellow, optional `diffMask` transparent background); no dependencies, raw typed arrays, Node and browser — [pixelmatch README](https://github.com/mapbox/pixelmatch)
- **odiff**: native (Zig + SIMD); author benchmarks: full page 1.17 s vs pixelmatch 7.71 s; 8K pair 1.95 s vs 10.61 s; options `threshold`, `antialiasing`, `ignoreRegions` (rectangles), `outputDiffMask`, `captureDiffLines`; Node package `odiff-bin`, server mode keeps a process alive — [odiff README](https://github.com/dmtrKovalenko/odiff)
- pixelmatch is single-threaded pure JS, fine under ~500 screenshots; odiff faster for large suites or 4K captures — [camoa dev guide](https://camoa.github.io/dev-guides/testing/visual-regression/pixelmatch/)
- **Playwright `toHaveScreenshot`**: `threshold` default 0.2 (per-pixel, 0 strict to 1 lax), `maxDiffPixels`, `stylePath` (CSS to hide volatile elements); rendering "can vary based on the host OS, version, settings, hardware, power source... headless mode"; generate baselines in the same environment; baselines are named per browser+platform — [Playwright docs](https://playwright.dev/docs/test-snapshots)
- Vitest notes pages are not instantly stable (images, animations, fonts) and recommends consistent environments for reliable visual tests — [Vitest visual regression](https://vitest.dev/guide/browser/visual-regression-testing)
- **NVIDIA FLIP** (HPG 2020): approximates the difference a human perceives when alternating ("flipping") between two images; outputs a per-pixel error map; aimed at comparing renderings against a reference; in a user study its error maps matched perceived errors better than SSIM and LPIPS; depends on viewing distance and monitor pixel size; LDR version (HDR variant exists); authors recommend the **mean FLIP** value when one number is needed; code in C++, CUDA, MATLAB, NumPy/SciPy, PyTorch (Rust binding `nv-flip`) — [NVIDIA blog](https://developer.nvidia.com/blog/flip-a-difference-evaluator-for-alternating-images); [NVIDIA Research](https://research.nvidia.com/publication/flip); [paper PDF](https://research.nvidia.com/sites/default/files/node/3260/FLIP_Paper.pdf); [nv-flip crate](https://docs.rs/nv-flip)

**Matching three.js to a Blender reference**
- three.js r152 changed color management: hex/CSS colors are treated as sRGB; set texture color spaces explicitly; use OutputPass last in post-processing — [three.js forum, r152 color management](https://discourse.threejs.org/t/updates-to-color-management-in-three-js-r152/50791)
- Blender's default view transform is Filmic in 3.x and AgX in 4.x; Filmic is deprecated in favour of AgX — [three.js forum](https://discourse.threejs.org/t/matching-blender-with-threejs-colors/60716); [Blender manual, Color Management](https://docs.blender.org/manual/en/4.2/render/color_management.html)
- Practical matching advice (Don McCurdy, three.js contributor): Blender output is closer to `SRGBColorSpace`; put effects before tone mapping with the output pass last; "rendering to linear images and skipping Blender's view transform helps"; light falloff is the same but light strength units differ, so intensity/exposure usually need manual adjustment; the original poster matched only after applying exposure before the sRGB step — [three.js forum thread 60716](https://discourse.threejs.org/t/matching-blender-with-threejs-colors/60716)
- A contributor believes three.js and Blender AgX are very close, and says matching lighting conditions is harder than matching the tone mapper — [three.js forum, AgX thread](https://discourse.threejs.org/t/is-agx-tonemapping-implemented-correctly/60609)
- A r155 change (inline tone mapping only when rendering to screen) caused a brightness mismatch for one user rendering to a render target — [same thread](https://discourse.threejs.org/t/matching-blender-with-threejs-colors/60716)

**Readback**
- `readPixels` to CPU without a PIXEL_PACK buffer forces a GPU finish; use async readback (PIXEL_PACK buffer + fence + `clientWaitSync` + `getBufferSubData`) — [MDN WebGL best practices](https://developer.mozilla.org/en-US/docs/Web/API/WebGL_API/WebGL_best_practices)

### Inferences
- **Two kinds of visual test, two thresholds**:
  1. *Regression* (three.js build N vs N-1, same machine, same GPU): strict, three.js-CI style (per-pixel 0.1, <=0.1% pixels, AA ignored). Catches accidental changes.
  2. *Parity* (three.js frame vs the Blender `out10t` still / classic page capture at the same camera): perceptual. Report mean FLIP for the whole frame **and per region** (named rectangles: marquee, poster, jukebox, poll screen, floor, walls, street), plus the FLIP heatmap for the owner to look at. Set thresholds after a calibration step: compute FLIP between two Blender renders that the owner considers "the same" (e.g. different sample counts/denoise) to learn what "invisible" means here.
- Compare in the same color pipeline: export the Blender reference with Standard view transform (or linear EXR) and the same exposure as the three.js scene, or bake AgX into textures and turn three.js tone mapping off. Mixing AgX in Blender with ACES/none in three.js will dominate every diff.
- Determinism hooks for the test build only: `?test=1` freezes `performance.now`/`Date`, seeds `Math.random`, pauses the rAF loop and exposes `renderOnce()`; capture via `toDataURL` right after render (or `preserveDrawingBuffer: true` in test mode only). Walkers come from a recorded fixture **only for pixel tests of the empty/static set**; owner-facing screenshots and perf runs still use real chat (`?everyone=1`) per the project rules.
- Test on the owner's real GPU (headed or headless with hardware GPU), not SwiftShader/lavapipe: three.js's own suite needed an exception list for sub-pixel rasterizer differences on software Vulkan.
- Diff at the stream size and at the director's tightest zoom; a mismatch invisible at 1080p wide can be obvious in a close-up.

### Gaps
- Playwright's `maxDiffPixelRatio`, `animations: "disabled"` and `mask` options were not confirmed in the fetched page (they exist in the API to my knowledge; verify before relying on them).
- No source found that publishes concrete FLIP thresholds for "pass" in rendering-port QA; thresholds must be calibrated locally.
- SSIM tooling (e.g. ssim.js) not researched in this pass.

## 3. Performance acceptance testing

### Takeaway
Judge by frame-time distributions (p50/p90/p95/p99, longest frames, count of frames over budget) and GPU time per frame, uncapped and capped, under the owner's real load, never by average fps. GPU time can be measured with `EXT_disjoint_timer_query_webgl2` (discard disjoint samples; some drivers are buggy). Headless/software GPU and hidden/background pages give meaningless numbers. Leak testing in three.js relies on explicit `dispose()` and watching `renderer.info.memory` over a soak.

### Cited Findings
**Metrics**
- Average FPS misses intermittent hitches; Android's game guidance uses P90 as the consistent baseline and P99 as the stutter indicator; e.g. a 60 fps average with a 15 fps P99 signals shader compilation or asset streaming stutter — [Android developers, Frame rate](https://developer.android.com/games/optimize/framerate)
- Methodology caveat: compute percentiles from properly bucketed data, and report the 1-second minimum alongside the 1% low (a 1% low close to the 1 s min is arguably insignificant) — [Opinali, "The Highs & Lows of Frame Counting"](https://medium.com/@opinali/the-highs-lows-of-frame-counting-ce50e943272b) (individual opinion)

**GPU timing**
- `EXT_disjoint_timer_query_webgl2` provides GPU timer queries; `GPU_DISJOINT_EXT` signals a disjoint event that invalidates timings — [Khronos registry](https://registry.khronos.org/webgl/extensions/EXT_disjoint_timer_query_webgl2/); [MDN](https://developer.mozilla.org/en-US/docs/Web/API/EXT_disjoint_timer_query)
- Support statistics per browser/GPU — [web3dsurvey](https://web3dsurvey.com/webgl2/extensions/EXT_disjoint_timer_query_webgl2)
- Figma's webgl-profiler warns some graphics card/driver combinations have unresolvably buggy timer behavior — [figma/webgl-profiler](https://github.com/figma/webgl-profiler)
- A developer sampled GPU time every 10th frame to estimate GPU-bound FPS — [webgl-dev-list](https://groups.google.com/g/webgl-dev-list/c/rWXtjit_Lsg)
- **stats-gl**: FPS, CPU and GPU timing for WebGL/WebGPU; `trackGPU: true` needs the timer extension; `stats.init(renderer)` then `stats.update()` per frame; newer versions add `getData()` — [stats-gl README](https://cdn.jsdelivr.net/npm/stats-gl@4.2.3/README.md); [GitHub](https://github.com/RenaudRohlinger/stats-gl)
- three.js `renderer.info` gives GPU memory (geometries, textures) and per-render stats (calls, triangles); values reset each `render()`, so with multiple passes set `info.autoReset = false` and `info.reset()` once per frame — [three.js Info docs](https://threejs.org/docs/pages/Info.html); [spite/rstats note](https://github.com/spite/rstats)

**Headless / background caveats**
- SwiftShader (software) WebGL needs opt-in flags (`--use-angle=swiftshader-webgl --enable-unsafe-swiftshader`); automatic SwiftShader fallback is being removed, after which WebGL context creation fails instead — [Chromium SwiftShader doc](https://chromium.googlesource.com/chromium/src/+/da170c2267b2201954efe1c8fa5d2d89ab09f7bf/docs/gpu/swiftshader.md); [Blink-dev intent](https://groups.google.com/a/chromium.org/g/Blink-dev/c/yhFguWS_3pM)
- Headless Chrome uses `--enable-gpu` to stop forcing software rendering — [Chromium, Using GPU hardware in headless Chrome](https://chromium.googlesource.com/chromium/src.git/+/lkgr/docs/gpu/using-gpu-hardware-in-headless-chrome.md)
- Chrome does not call `requestAnimationFrame()` for background pages; rAF can also be throttled for hidden content/iframes — [Chrome blog, background tabs](https://developer.chrome.com/blog/background_tabs); [blink-dev rAF viewport throttling](https://groups.google.com/a/chromium.org/g/blink-dev/c/_SRHebxivJs)

**Memory / leaks**
- three.js disposal is manual: call `dispose()` on geometries, materials and textures; resources may be shared; some `renderer.info.memory` counts persist after cleanup by design (reused internals, e.g. from `envMap`, `scene.background`, `scene.environment`) and are not leaks — [three.js manual, How to dispose of objects](https://threejs.org/manual/en/how-to-dispose-of-objects.html)
- Forum reports: replacing a texture without disposing makes `renderer.info.textures` climb; env maps left residual textures/geometries; `renderLists.dispose()` alone is not enough — [forum 33105](https://discourse.threejs.org/t/how-to-dispose-a-texture-from-the-renderer-renderer-info-textures-increases-with-replacement-of-texture/33105); [forum 55478](https://discourse.threejs.org/t/residual-textures-geometries-created-for-objectloader-originated-envmap/55478.md); [forum 21228](https://discourse.threejs.org/t/how-to-free-up-render-memory/21228)
- WebGL has no API for total VRAM; estimate it yourself by counting buffers and textures; GPU memory is freed when the object is deleted and the GPU is done, not at GC — [MDN WebGL best practices](https://developer.mozilla.org/en-US/docs/Web/API/WebGL_API/WebGL_best_practices)

### Inferences
- **Acceptance gate (proposal, per room, per framing state: settled wide, zoom moves, poll zoom, auditorium fades)**: uncapped (`?fps=0`) under the owner's real load (OBS NVENC recording + 4K VLC via game capture + other room loaded + real chat): three.js candidate frame time p50 and p99 no worse than the classic page, and no frames > 2x budget at the 30 fps cap; at 30 and 60 caps, zero missed cap frames in the tour. Since the earlier attempt lost 78 vs 313 fps, require the slice to be at least on par with the classic page uncapped before investing further (owner's "take every measured gain" rule implies parity is a floor, not a goal).
- Record per frame in-page: rAF delta, JS time (`performance.now()` around update+render), GPU time (timer query, every frame or every Nth, disjoint discarded), `renderer.info.render.calls/triangles`, `renderer.info.memory.*`, JS heap. Dump to JSON at the end of the scripted 2-3 min tour (project rule), and compare candidates over several runs with the median of per-run p95/p99, not one run.
- Noise control: same tour script, same chat time window or back-to-back alternating A/B (ABAB), GPU idle check (no blender.exe), visible page (not occluded/background), same power plan; discard warm-up seconds (shader compile, texture upload) but report them separately because they are stream-visible hitches too.
- Soak: 3-4 hours with real chat churn (150 walkers arriving/leaving, emote GIFs changing); pass = `renderer.info.memory.textures/geometries` plateau, JS heap plateau after GC, no rising p99 over time. Each walker leaving must dispose its material/texture unless pooled.
- Measure inside the portable QA OBS too: OBS browser sources render offscreen through CEF, so headless Edge numbers are only a proxy; the final perf gate is the portable OBS recording, as the project already does.

### Gaps
- No source on how CEF in OBS (offscreen rendering, shared texture) affects WebGL frame pacing or timer-query availability; must be measured.
- No authoritative cross-platform standard for frame-time percentile reporting was found (PresentMon/CapFrameX methodology not researched).
- `performance.measureUserAgentSpecificMemory` / Chrome memory-infra approaches for soak tests not researched.

## 4. Risk register typical for this port

### Takeaway
The recurring failure modes are: texture/VRAM blowups (6 GB card shared with OBS/NVENC and 4K decode), first-use shader compile hitches, transparency sorting of many sprites, color mismatch vs Blender, GC stutter from per-frame allocations, WebGL context loss inside OBS/CEF, and CEF/Chromium version changes when OBS updates.

### Cited Findings
- **VRAM**: no VRAM query API; mipmaps add ~33%; use `texStorage` with exact levels (some drivers allocate full mip chains); RGB8 may be emulated (use RGBA8); depth/stencil rounded to 4 bytes, request stencil only if used; compressed textures (S3TC/ETC/ASTC, Basis Universal) are smaller and faster to sample, best for color data — [MDN WebGL best practices](https://developer.mozilla.org/en-US/docs/Web/API/WebGL_API/WebGL_best_practices)
- **Context loss**: `webglcontextlost` can fire when the GPU runs out of memory, among other reasons; test with `WEBGL_lose_context.loseContext()` / `restoreContext()` — [MDN best practices](https://developer.mozilla.org/en-US/docs/Web/API/WebGL_API/WebGL_best_practices); [MDN webglcontextlost event](https://developer.mozilla.org/en-US/docs/Web/API/HTMLCanvasElement/webglcontextlost_event)
- **Shader compile hitches**: compile all, link all, then check status; avoid synchronous status queries; prefer `KHR_parallel_shader_compile` and poll `COMPLETION_STATUS_KHR` — [MDN best practices](https://developer.mozilla.org/en-US/docs/Web/API/WebGL_API/WebGL_best_practices); [MDN KHR_parallel_shader_compile](https://developer.mozilla.org/docs/Web/API/KHR_parallel_shader_compile)
- three.js added `renderer.compileAsync()` (PR #19752, merged Oct 2023); without the extension every program reports ready immediately, so it gives no real wait — [three.js PR 19752](https://github.com/mrdoob/three.js/pull/19752)
- Community note: the target color space is part of the program key, so a material compiled for the screen recompiles on first draw into a composer buffer; compile under the exact render conditions — [three.js forum 94734](https://discourse.threejs.org/t/why-a-heavy-three-js-scene-tanks-pagespeed-and-it-is-not-your-javascript/94734) (opinion)
- `useProgram()` may wait on queued GL work, undermining parallel compile on some drivers — [Khronos public_webgl list](https://www.khronos.org/webgl/public-mailing-list/public_webgl/1904/msg00040.php)
- **Sync stalls**: avoid `getError()`, `get*Parameter()`, `checkFramebufferStatus()` and unfenced readbacks in production (each can stall >1 ms) — [MDN best practices](https://developer.mozilla.org/en-US/docs/Web/API/WebGL_API/WebGL_best_practices)
- **Draw calls**: batch draws, use atlases (e.g. 1,000 sprites in one call) — [same](https://developer.mozilla.org/en-US/docs/Web/API/WebGL_API/WebGL_best_practices)
- **Color mismatch**: see section 2 (r152 color management, AgX vs Filmic, light units) — [forum 60716](https://discourse.threejs.org/t/matching-blender-with-threejs-colors/60716); [forum r152](https://discourse.threejs.org/t/updates-to-color-management-in-three-js-r152/50791)
- **OBS / CEF**: obs-browser disables browser-source hardware acceleration for blacklisted drivers (Linux NVIDIA report); a Windows user saw crashes with acceleration on and suspected many accelerated sources exhaust VRAM (hypothesis); browser-source freeze reports with mixed fixes; OBS's CEF upgrade path and shared-texture acceleration overhaul are tracked in a GitHub discussion — [OBS forum 190787](https://obsproject.com/forum/threads/linux-nvidia-obs-browser-always-disables-hw-acceleration-when-gl_version-contains-nvidia.190787); [OBS forum 196188](https://obsproject.com/forum/threads/obs-crashes-with-hardware-acceleration-enabled-on-fresh-windows.196188/); [OBS forum 155725](https://obsproject.com/forum/threads/obs-browser-source-scenes-freeze.155725/); [OBS forum 184305](https://obsproject.com/forum/threads/browser-sources-overloading-gpu.184305/); [obs-studio discussion 3853](https://github.com/obsproject/obs-studio/discussions/3853)
- **Leaks**: undisposed textures climb in `renderer.info`; env maps leave residuals — [three.js manual](https://threejs.org/manual/en/how-to-dispose-of-objects.html); [forum 33105](https://discourse.threejs.org/t/how-to-dispose-a-texture-from-the-renderer-renderer-info-textures-increases-with-replacement-of-texture/33105)

### Inferences (risk register, with mitigation)
| Risk | Why here | Mitigation / check |
|---|---|---|
| VRAM blowup | 2x art at 1920x1080 for sharp zooms, plus OBS NVENC + 4K HEVC decode on a 6 GB RTX 3050; lobby + auditorium in one world | Texture budget table (sum of w*h*4*1.33 per texture); KTX2/Basis for color maps; no mipmaps on textures never minified; load auditorium assets lazily / unload lobby-only assets after the camera move; measure with GPU-Z/nvidia-smi during the OBS test |
| Shader compile hitch on first zoom, filter switch or room move | 13 cinema filters, director zooms, room transition | `compileAsync` all materials and every filter pass under the real render target before showing; prewarm by rendering offscreen once; report first-occurrence frame times separately |
| Transparency sorting | ~150 alpha emote sprites over a set with glass, rain, mist | Alpha-tested or depth-sorted sprites in one instanced/batched draw; explicit `renderOrder` layers matching the classic page's layering; parity checklist item "who stands in front of what" |
| Color mismatch vs Blender | Moody magenta/cyan art is sensitive to tone mapping | One agreed pipeline (Standard view transform or baked AgX), calibration still compared with FLIP per region |
| GC stutter | Per-frame allocation of vectors/arrays for 150 walkers | Preallocate, pool walker objects and materials; check JS heap sawtooth in the trace |
| Context loss in OBS/CEF | VRAM pressure, driver reset, OBS source reload | `preventDefault()` on `webglcontextlost` (general WebGL knowledge, not confirmed on the fetched MDN page), rebuild on restore, fall back to classic page if not restored; test with `WEBGL_lose_context` |
| OBS/CEF update changes behavior | OBS updates ship a new Chromium | Pin OBS version in the portable QA OBS; rerun the perf tour after every OBS update before going live |
| Scope creep / "remake vs remaster" drift | WC3 Reforged lesson; temptation to add new 3D features mid-port | Parity first, new features only after promotion; one change at a time |
| Perf regression vs classic | Earlier lobby WebGL attempt lost 78 vs 313 fps | Perf gate at the vertical slice before look/life work |

### Gaps
- No source confirmed the exact behavior of `webglcontextlost` + `preventDefault()` in OBS's CEF, or how often context loss happens in OBS browser sources in practice.
- No measurement found of three.js memory/fps in OBS browser sources specifically.

## 5. Splitting work between two AI agents and an owner reviewing visuals

### Takeaway
General best practice from the sources: keep the system releasable at every step, change one thing at a time behind a flag, verify new against old by comparison, and keep reviewers independent of the implementer.

### Cited Findings
- Branch by abstraction: every step leaves the system building and running; feature flags let the new path be compared with the old in test environments; Steve Smith's variation verifies old and new produce the same results — [Fowler, BranchByAbstraction](https://martinfowler.com/bliki/BranchByAbstraction.html)
- Make the value of temporary (transitional) work explicit, and avoid parity-driven big-bang cut-overs — [Patterns of Legacy Displacement](https://martinfowler.com/articles/patterns-legacy-displacement/)
- A remake failed partly because leadership lost sight of scope and velocity until late, and because of pressure to ship unfinished — [PC Gamer on Bloomberg report](https://www.pcgamer.com/mismanagement-and-cut-costs-doomed-warcraft-3-reforged-a-new-report-finds)

### Inferences
- One brief per milestone with: what changes, what must stay identical (parity checklist items), deliverables (diff report + FLIP heatmaps + perf JSON + one owner-facing screenshot from real chat), and the gate thresholds. The implementing agent never grades its own gate; a separate read-only reviewer reruns the diff/perf scripts and compares at stream size.
- Owner reviews only at gates (G1 perf numbers, G2 look stills side by side with heatmap, G3 life video, G5 OBS recording), with one question at a time.
- Keep a living parity checklist and a gate log in `PROGRESS.md` so either agent can continue.

### Gaps
- No specific source on multi-agent (AI) review workflows for rendering ports; recommendations are general practice.
