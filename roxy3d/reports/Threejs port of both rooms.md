# Build one cinema world, lobby first

We build one three.js page that holds the lobby and the auditorium, with the camera moving between them. The first gate is a lobby speed test under your real stream load, run before any look work: if the 3D lobby is slower than today's live WebGL lobby, we stop. The first question for you: must the stream picture at the normal room views stay exactly the approved Cycles render, or may it become a re-lit 3D version?

**Recommendation in more detail.** Port the rooms the way the Anything Else? club was ported. Copy the page logic whole, change only the drawing, and keep the old page as a one-switch rollback. Do it in gated steps. The bar is the live WebGL lobby (`gl-lobby2`), which has been live since 15 Dec 2026 with known open issues, not the old HTML lobby. A three.js lobby that loses to it would repeat the 1-2 Dec attempt, which lost 78 vs 313 fps and was dropped ([WEBGL-ROOMS-PLAN](../WEBGL-ROOMS-PLAN.md)). Test the hardest risk early: in step P1b the approved camera route plays live with both rooms loaded, before any look passes. One fact shapes the move between rooms. **The two rooms were never one 3D world.** The approved fly-through is two separate camera parts with a hard cut in darkness at frame 1100/1101 ([camera_path.json](../fly/v11/camera_path.json)). So "the camera just moves to them" means one of two things. Either we replay that route live in one page, or we join the rooms with a new corridor that goes through the full design workflow. This also reverses one earlier choice. On 1 Dec 2026 you picked hand-written WebGL2 with no engine library ([WEBGL-ROOMS-PLAN](../WEBGL-ROOMS-PLAN.md)). On 16 Dec 2026 you picked three.js for the room renderer. That is settled and not reopened here, but it must be logged in `roxy3d/PROGRESS.md` as a dated decision.

How claims are marked: **verified** means read in code, data files or a dated log entry. **Inferred** means reasoned from those. **Unknown** means nobody has checked yet. A summary table near the end sorts the main claims into the three groups.

## The baseline is a live WebGL lobby with known open issues

The lobby has been rewritten for the GPU twice. The first WebGL lobby (1-2 Dec 2026) copied the DOM's paint order into GL. Every frame it drew every piece, rendered 18-35 megapixels of offscreen surfaces, uploaded both videos and rebuilt its draw list from the DOM. In the portable OBS it reached only **2-25 fps at 60, with 963 late frames** ([LOBBY-REWRITE-PLAN](../LOBBY-REWRITE-PLAN.md); [PROGRESS](../PROGRESS.md), jobs 12-13) (verified).

The second design keeps the plate and the light-loop video in the DOM. Only moving things are drawn, on transparent GL canvases. Walkers are hidden by baked depth maps and a baked foreground. Its numbers depend on where they were measured (all verified in [PROGRESS](../PROGRESS.md), lines 5150-5325):

- **Portable OBS:** 2.72-4.81x the HTML lobby's uncapped presented frames in the rainy room (job 35) and 4.88-6.49x in the Christmas room (job 36). Compositor layers were 26-39 vs about 300-350 for HTML in the rainy room, and 22-36 vs 740-818 in the Christmas room.
- **Your installed OBS under recording load (job 38):** at 30 fps, renderer CPU fell from 13.64 to 3.72 ms. Uncapped, GL gained only **1.74x** over the poll tour, and it collapsed on wide shots to 6.46 presentations per second ([NOTES-38](../NOTES-38-real-obs.md)).
- **After job 39's fix:** draws in flight are bounded and scenery is grouped from about 326 draws down to 32. Uncapped wide shots came back to 425 per second, with **4.43 ms renderer CPU at 30 fps**. The job still ended "Hold promotion": one 350 ms director gap, one flight with 12/12 skips, three worst-gap outliers, and a slower ready time of 11.4 vs 7.2 s ([NOTES-39](../NOTES-39-uncapped-stalls.md)).
- **You pushed it live anyway on 15 Dec 2026** ("push it live"). The HTML lobby stays behind `?glroom=0`, and Christmas art is the default until January (`?xmas=0` gives the normal look) ([lobby.html](../../lobby.html) around line 646).

So the 3D lobby has two jobs: match the GL lobby where it is good, and also beat it on the four failures job 39 left open.

A one-page, both-rooms test already exists. On 2 Dec 2026, `rooms-qa.html` put both rooms in one page (headless, full houses). Keeping the off room live cut the switch hitch from 134-544 ms to 10-57 ms. But it cost the shown room **5-12 late frames in 10 s** at about 100 fps, and a separate process per room measured better than one ([PROGRESS](../PROGRESS.md), lines 4407-4410; [LAG-OPTIONS-2DEC](../LAG-OPTIONS-2DEC.md), lines 19-29) (verified). It was never confirmed in OBS. Today's room changes don't freeze when they go through the panel, because the panel warms the room for 5 s first ([LAG-OPTIONS-2DEC](../LAG-OPTIONS-2DEC.md), line 13). The return trip is a warmed cut too (`/warm-lobby`, then `/cut-to-lobby`; [obs-bridge.js](../../obs-bridge.js), line 8; [control.html](../../control.html), lines 718-730). The job 24 lobby "keeper" cut the return stall from 309 to 60 ms under real load ([PROGRESS](../PROGRESS.md), line 4593). So one world does not mainly remove stalls. **Its real benefit is one browser source and less dependence on OBS.** Its real cost is whatever the off-screen room takes from the shown room, and that becomes a gate.

What won in the second design was a set of rules, not a library. Draw only what changes, never read the DOM per frame, skip full-screen offscreen passes, never upload video every frame, batch draws and cap the GPU queue. A three.js world has to keep every one of them. three.js does not batch on its own ([three.js forum](https://discourse.threejs.org/t/what-is-the-recommended-way-to-do-sprite-or-mesh-batching/11110)). It sorts transparent objects by their centre, not per pixel ([three.js forum](https://discourse.threejs.org/t/overlapping-off-centred-translucent-objects/5038)). It also compiles shaders and uploads textures on first use unless you warm them up first ([three.js forum](https://discourse.threejs.org/t/reduce-first-render-lag-renderer-compileasync-is-not-doing-anything/86191)).

The club shows that the method works, and where it falls short. Its 3D page went from first export to "FULL PARITY" in about 18 hours (10 Dec 17:45 to 11 Dec 11:40). It got there by copying the 2D crowd code unchanged ("everyone lives in stage pixels... only the drawing is 3D") and by running a capture, an independent review and a fix after every pass ([mrmouton PROGRESS](../../../mrmouton/PROGRESS.md), lines 1569-1644; [NOTES-M43](../../../mrmouton/NOTES-M43.md)). Merging the roughly 2,500 exported pieces by material cut draws from 3,478 to 48-82 ([mrmouton PROGRESS](../../../mrmouton/PROGRESS.md), line 1569). But **the 3D club has never been measured in OBS or under your stream load**. Every 3D ship entry lists "Not checked: OBS" ([mrmouton PROGRESS](../../../mrmouton/PROGRESS.md), lines 1740, 1790, 1810), and its 148-415 fps are headless numbers ([NOTES-M45](../../../mrmouton/NOTES-M45.md)) (verified). Under your real load, the 2D club held only **23.1 fps during camera moves** ([NOTES-PERF-02](../../../mrmouton/NOTES-PERF-02.md)).

## The two rooms share a camera angle but not a world

Both rooms use the same orthographic camera angle, rotation (60°, 0, 45°). The lobby's ortho scale is 22.627 and the auditorium's is 32, a zoom factor of about 0.707 ([BRIEF](../BRIEF.md); [cinema_layout_16.json](../qa11/cinema_layout_16.json)) (verified). With the same angle in both, pans and zooms inside a room are pure view offsets of one orthographic camera. The club runs its director the same way, with `setViewOffset` driven by the page's own centre and zoom ([club/3d-test.js](../../../mrmouton/club/3d-test.js), lines 1980-1991) (verified for the club, inferred for the cinema).

The rooms are not in one coordinate frame. The approved route 97b in `fly/v11/camera_path.json` has two parts (verified, [camera_path.json](../fly/v11/camera_path.json)):

- **Part A** (lobby, 1,100 frames) opens about 11,600 units away with a long-lens perspective camera, a frustum far under 1 degree that mimics the orthographic page view. It flies the street and the hallway, outside the plate, and ends at world point (4.8, 0.32, 1.15) at the back of the lobby.
- **Part B** (500 frames) starts at (1.45, -21.43, 1.15) in the auditorium corridor and lands on the orthographic page camera at scale 32.

The file says "Hard cut A1100 -> B1 in darkness" and "Godot live/preview route is authoritative". Each room's page camera sits near (25, -24, 17) in its own file, so the two worlds lie on top of each other. The route also comes with `bus_path.json` and `car_path.json`. Today it plays as a 53.3 s pre-rendered video over the lobby, with live chatters drawn in and the auditorium's pre-show slides projected onto the cinema screen. A separate Christmas video lives in `fly/transition-xmas/` ([shared/transition.js](../../shared/transition.js), lines 1-34).

The club's trick for its club and beach does not carry over as is. Both club scenes shared one camera line of sight, which made one tall 1920x2688 stage where moving between places is just a scroll ([NOTES-M44](../../../mrmouton/NOTES-M44.md)). The cinema has three honest options:

1. **Replay route 97b live.** Both rooms load into one scene and play the route: dive into the lobby corridor, hand off in darkness, fly the auditorium corridor and hall. There is no video and no OBS cut, but the hand-off is still hidden in darkness.
2. **Join the rooms physically.** Place the auditorium behind the lobby's screen corridor and build a connecting corridor, so the camera never cuts. That is a layout change, so it starts as a labelled blockout ([AGENTS.md](../../AGENTS.md), hard rule 6).
3. **Slide between the rooms, club-style.** That reads like panning across a dollhouse.

Recommendation: put both rooms in one world frame at export time, which costs only a transform and keeps option 2 open, and ship option 1 first (inferred).

## The recommended method, part by part

### Art pipeline from Blender: one glTF per room, baked and unlit

**Source scenes.** The out10t production scene (`lobby104/bundle104/bundle/pipe/scene.blend`, 7,771 objects) and the auditorium's `aud-moody/roxy_cinema_moody04.blend` are not in the checkout ([NOTES-104](../NOTES-104.md); [NOTES-A02](../NOTES-A02-moody-auditorium.md)). They were moved to `Y:\Angelthump-archive\standby\roxy3d\lobby104`, `\aud-moody` and `\rerender96` on 9 Dec 2026 (verified by the coordinator; contents not inspected). The Christmas scenes are in the sibling `standby-xmas` worktree. `fly/v11/production_A.blend` and `production_B.blend` hold the lobby and the auditorium corridor and hall as the route saw them ([NOTES-A05](../NOTES-A05-moody-videos.md)). Whether they hold all the route geometry is a P0 check (unknown).

**Export recipe.** Follow the club's, because it worked. Astra worked on a copy of the scene and exported one binary glTF with named nodes, modifiers applied, and the camera written as both a node and a `camera.json`. The JSON is needed because glTF cannot carry lens shift or sensor fit ([briefs/ASTRA-M36](../../../mrmouton/briefs/ASTRA-M36-club-3d-export.md); [glTF-Blender-IO docs](https://raw.githubusercontent.com/KhronosGroup/glTF-Blender-IO/main/docs/blender_docs/scene_gltf2.rst)). Check it against the current plates: the club's nine landmarks landed within 0.5 px ([NOTES-M36](../../../mrmouton/NOTES-M36.md)).

**No live lights.** The club's exported lights came out pure white. The fix was a repack into unlit, baked materials (`KHR_materials_unlit`) with all 56 lights hidden ([NOTES-M38](../../../mrmouton/NOTES-M38.md)). This is a known unit mismatch in the Blender exporter ([Blender issue #91035](https://projects.blender.org/blender/blender-addons/issues/91035)). The moody lobby relies on 59 of 64 light-linking sets, caustics and AgX glare ([NOTES-104](../NOTES-104.md)), so baking is the only way to keep its look (inferred).

**Four rules from others' pitfalls:**

1. **Save bakes as linear float before compressing them.** The club later rebuilt its look from the uncompressed bakes without a new bake ([NOTES-M38](../../../mrmouton/NOTES-M38.md)).
2. **Apply the view transform once, and decide where.** Either bake the AgX look into the textures and render with `NoToneMapping`, or bake linear and use three.js AgX, which is close but not identical ([three.js forum](https://discourse.threejs.org/t/is-agx-tonemapping-implemented-correctly/60609)).
3. **Keep everything that moves or changes as separate named objects:** doors, marquee board, TV, poll screen and projector, jukebox tubes, claw lights, glass, screen.
4. **Ship textures as KTX2.** A PNG decodes to full RGBA on the GPU, about 90 MB for a 4096² image with mips. Compressed formats need 4-8x less memory and upload 4-8x faster ([Don McCurdy, 2024](https://www.donmccurdy.com/2024/02/11/web-texture-formats/)).

Cycles bakes count as full renders. They need your word first (rule 6), and RunPod needs a budget you name (decision 7).

**Auditorium lights.** Lights down and up becomes two lightmaps with one shared UV layout, mixed by one uniform. A cheaper alternative is one "house lights" layer added on top of a dark base ([webgl2fundamentals](https://webgl2fundamentals.org/webgl/lessons/webgl-qna-show-a-night-view-vs-a-day-view-on-a-3d-earth-sphere.html)). glTF has no lightmap slot, and the occlusion slot loses colour ([three.js forum](https://discourse.threejs.org/t/will-light-map-that-store-as-ao-map-in-blender-cause-any-lighting-data-loss/25030)). Ship lightmaps as separate KTX2 files and assign them in code.

**Approved plates at the room cameras.** The club's beach projects the pack's Cycles plates onto a light model from the page camera: "At the page camera every beach pixel is the pack's pixel" ([NOTES-M44](../../../mrmouton/NOTES-M44.md)). The cinema can do the same. Because the director only pans and zooms one orthographic camera, the projection stays pixel-exact at every director framing. The baked textures take over only during moves. Projection costs memory for both plates and bakes. It is also the safest way to keep approved art ([AGENTS.md](../../AGENTS.md): "Never redo something the owner already approved"). This is decision 1 (inferred).

### Runtime architecture: one page, two room groups, the old pages as rollback

**Page structure.** One new page, for example `cinema-3d.html`, on its own experimental branch. It has one `WebGLRenderer`, one scene with `lobbyRoot` and `auditoriumRoot`, one walker batch and one effects group. Room logic is copied, not rewritten. As in the club and in Diablo II: Resurrected, the old simulation runs unchanged underneath the new renderer ([TweakTown](https://www.tweaktown.com/news/77944/diablo-2-remaster-lets-you-swap-to-classic-visuals-at-any-time/index.html)). First move the lobby's drawing behind a thin renderer interface and check that the classic page is unchanged, then add the three.js backend behind it ([Fowler](https://martinfowler.com/bliki/BranchByAbstraction.html)).

**Two rooms, one page.** The page has to report both rooms. That means `/ctl/state` and the panel's two room cards must keep working: each room's Auto event switch, its Run event list, its filter director and its commands. The bridge's `{glow}` film-colour message must keep reaching the auditorium ([obs-bridge.js](../../obs-bridge.js)). Job 40's loading reveal also has to cover the 3D page: the neon card hides the room until everything is drawn, so nothing paints in on a fresh load ([PROGRESS](../PROGRESS.md), line 5380; [shared/room-loading.js](../../shared/room-loading.js)). The hosted edition's room URLs and the LAN proxy (`lan-proxy.js`) assume two pages today and need a plan when they become one (inferred).

**Versions and fallbacks.** Pin the club's three.js (npm `three` 0.187.0; [mrmouton PROGRESS](../../../mrmouton/PROGRESS.md), line 1560), so its known r187 traps arrive with known fixes ([mrmouton PROGRESS](../../../mrmouton/PROGRESS.md), lines 1806-1809; [NOTES-M48](../../../mrmouton/NOTES-M48.md); [qa/astra-4/REPORT](../../../mrmouton/qa/astra-4/REPORT.md)). Stay on WebGL2. OBS 32.1.2's CEF 127 returns no WebGPU adapter ([OBS PR #13910 mirror](https://obs-versions.com/community/pulls/13910)), and the project's own probe in OBS 32.2.2 found the same ([WEBGL-ROOMS-PLAN](../WEBGL-ROOMS-PLAN.md)). The frame cap stays `shared/fps-cap.js`. If `webglcontextlost` fires, fall back to the classic page.

**Resolution and warm-up.** The canvas stays at output size, and camera zooms sample 2x textures, as `shared/gl-room.js` already does ([shared/gl-room.js](../../shared/gl-room.js)) (verified). Warm everything at load. `compileAsync()` alone uploads nothing. The method that works is one offscreen render with every mesh visible and culling off, with texture uploads spread over several frames ([three.js forum](https://discourse.threejs.org/t/reduce-first-render-lag-renderer-compileasync-is-not-doing-anything/86191)). Every hitch the club found after shipping was a first-use compile or upload, 97-276 ms each ([mrmouton PROGRESS](../../../mrmouton/PROGRESS.md), lines 1693-1700, 1821-1824).

**The light loop.** `light_loop` is a 144-frame, 6 s video at 24 fps, but it holds only **48 unique phases (a 2 s cycle) repeated three times**. `rain_fg` is a separate 1080p video ([docs/art-pipeline.md](../../docs/art-pipeline.md), line 132) (verified). Uploading those frames every frame is what sank attempt one. There are three ways around it, and the first two need no new art (inferred):

- **(a)** Pre-pack the 48 phases, cropped to the regions that change, as one compressed texture array.
- **(b)** At the room camera, keep today's DOM plate and loop under a transparent three.js canvas, as `gl-lobby2.js` does now. Use the geometry only during moves.
- **(c)** Break the loop down into its sources: animated sheets for the marquee chase and the sign flicker, and a live rain layer.

Which one is cheapest is unknown until the slice measures it.

### Walkers and occlusion: stage pixels, depth maps at the room camera, real depth in motion

**Logic.** Walkers keep their current logic in stage coordinates: routes, `ambientPath`, seats, director and events ([docs/lobby.md](../../docs/lobby.md); [guest-routes.js](../../concepts/cinema-mods/guest-routes.js)).

**Drawing.** All walkers are one instanced batch of upright, camera-facing cards. `THREE.Sprite` costs one draw call per sprite ([three.js forum](https://discourse.threejs.org/t/instancedmesh-implement-billboard/29354)). Draw people at full output resolution from the start. The club's room-resolution people looked washed out, and drawing them after the room's effects cut the error by 65-72% ([NOTES-Q5C](../../../mrmouton/NOTES-Q5C.md)).

**Emotes.** The lobby loads them through `shared/gl-lobby-emotes.js` (imported by [gl-lobby2.js](../../shared/gl-lobby2.js), line 3) and the auditorium through `shared/gl-emotes.js` ([auditorium.html](../../auditorium.html), line 432). Astra job 42 is changing the 16-frame emote cap right now ([PROGRESS](../PROGRESS.md), line 5480). Build on its result rather than running a parallel fix. Add the club's two emote fixes: a full `background-position` parser for `calc()` values, and byte-sniffed `ImageDecoder` decoding for APNG and AVIF ([NOTES-M47](../../../mrmouton/NOTES-M47.md); [mrmouton PROGRESS](../../../mrmouton/PROGRESS.md), line 1796).

**Occlusion.** Skip the club's four rounds of trial and error. Its final answer at the page camera was not 3D depth. It used the 2D page's own walk-behind pieces as a GPU cover map, with 0 differing cells at 11 probes, where room depth had been off by up to 51 percentage points ([NOTES-M47](../../../mrmouton/NOTES-M47.md)). The cinema already has the equivalent baked and checked: `out10tdepth/` and the auditorium's two depth maps (0 of 3.9 M slice pixels differ from the plate) ([NOTES-33](../NOTES-33-lobby-rewrite.md); [docs/auditorium.md](../../docs/auditorium.md)) (verified). Use them at the room cameras. During moves, switch to the z-buffer, as `shared/transition.js` already does against the video's depth. The lobby's front glass and canopy (36 pieces with their own fades) need a fixed, hand-sorted draw order ([NOTES-33](../NOTES-33-lobby-rewrite.md)).

**Names and bubbles** stay HTML at first. Measure their cost under OBS before replacing them ([three.js forum](https://discourse.threejs.org/t/many-html-elements-from-three-js-fiber-drei-causes-low-framerate-in-chrome/28540)).

### The move between rooms: replay the approved route live, both rooms resident

**Playback.** `camera_path.json` stores a per-frame camera matrix, camera type and ortho scale or lens for all 1,600 frames ([camera_path.json](../fly/v11/camera_path.json)) (verified). The club's live ending works from the same kind of input. Its Blender move was sampled into `camera.bin` and played forward or in reverse, with a landmark error of at most 0.008 px ([NOTES-E1](../../../mrmouton/NOTES-E1.md)). Your club rule applies here too: "Camera moves and lights are designed in Blender and exported with the model" ([mrmouton PROGRESS](../../../mrmouton/PROGRESS.md), line 1665).

**Scope.** Route 97b is more than a camera. The authoritative version is the Godot route, so the Blender and Godot copies must be checked against each other. It needs:

- the street and hallway geometry outside the lobby plate;
- the bus and car paths;
- falling rain;
- live chatters during the flight;
- the pre-show slides on the cinema screen;
- the far, near-orthographic opening, where precision and the near and far planes need care;
- a Christmas variant.

All of these go into the P6 export brief (inferred).

**Club lessons for the first build, not later fixes.** While a room is off screen, step its life only every 0.5 s and frustum-cull its meshes. Plan a seam where the rooms meet. Watch the near plane on far-away cameras ([club/3d-test.js](../../../mrmouton/club/3d-test.js), lines 2036-2078; [NOTES-M45](../../../mrmouton/NOTES-M45.md)). The 2 Dec test shows the risk: a live off-screen room cost the shown room 5-12 late frames in 10 s ([PROGRESS](../PROGRESS.md), lines 4407-4410). That cost is a P6 gate.

### Film screen key: one alpha path from the scene to OBS

The film never enters the page. In keyed OBS the plates have a transparent opening at the screen. The VLC capture sits under the browser source, and the page sends `{film, w, h, quad}` to the bridge on every camera step ([docs/auditorium.md](../../docs/auditorium.md); [obs-bridge.js](../../obs-bridge.js)) (verified).

In three.js the canvas needs `alpha: true, premultipliedAlpha: true` and a transparent clear. The screen mesh writes alpha 0, and every pass after it keeps alpha. `UnrealBloomPass` turns a transparent background black, and generic shader passes can drop alpha ([three.js forum](https://discourse.threejs.org/t/unrealbloompass-makes-background-black/38994); [three.js forum](https://discourse.threejs.org/t/shaderpass-post-processing-in-effectcomposer-removes-alpha-channel-of-objects-in-the-scene/9481)). pmndrs postprocessing drops alpha unless you ask for RGBA16F ([pmndrs manual](https://pmndrs.github.io/postprocessing/manual/getting-started)). So use one custom final pass that carries the scene's alpha, multiply grain and scanlines by it, and mask bloom out of the hole.

With one page there is one browser source over the film capture in a single scene. Only T1's "Film fullscreen" still needs an OBS scene cut (decision 5).

### Filters: the 13 looks as one uniform-driven pass

Today the 13 looks are one SVG filter graph (`shared/page-look.js`) that mirrors the OBS shader. Before job 41, the filter was the auditorium's main cost: 241-272 fps wide with a look, 822 without. Job 41 then skipped the green-key steps whenever no green screen shows. Uncapped Edge rose 282.7 to 372.8 fps (+32%), and OBS GPU time per frame fell 19-21% ([PROGRESS](../PROGRESS.md), lines 5465-5472) (verified).

In three.js, all looks become one full-screen shader whose settings are uniforms, so switching looks never recompiles. Any variant that needs different shader code is compiled at load, under the exact render target ([three.js forum](https://discourse.threejs.org/t/why-a-heavy-three-js-scene-tanks-pagespeed-and-it-is-not-your-javascript/94734)). The reference is the original OBS shader captures in `concepts/vaporwave/index.html`. Each room keeps its own look settings and director, and the move crossfades from one room's look to the other's (inferred).

### Performance budget: beat the GL lobby, fit in today's VRAM

All targets are judged by the short scripted tours from the rules. The lobby tour includes wide-to-close zooms and the poll zoom in and out. The auditorium tour includes lights down and up, with zooms during the fades. Each tour runs uncapped (`?fps=0`), at 60 and at 30, under your OBS recording (NVENC), your VLC playing 4K x265 through game capture, and real chat ([AGENTS.md](../../AGENTS.md)). Judge by frame-time percentiles, not average fps ([Android developers](https://developer.android.com/games/optimize/framerate)).

| Budget item | Target | Why this number |
|---|---|---|
| Uncapped frame time, each tour | p50 and p99 no worse than `gl-lobby2` (lobby) and `gl-room` (auditorium), median of several ABAB runs | The live GL rooms are the baseline; "take every measured gain" makes parity the floor ([AGENTS.md](../../AGENTS.md)) |
| Job 39's open failures | no director gap over the limit (GL: 350 ms), no flight skips (GL: 12/12 in one flight), no zoom-in, close-hold or return outliers, ready time at or under HTML's 7.2 s | They held promotion ([NOTES-39](../NOTES-39-uncapped-stalls.md)) |
| Capped legs | 0 missed frames at 30 and at 60 across the tour | GL lobby: 0 missing at 30 after job 39 ([PROGRESS](../PROGRESS.md), line 5228) |
| Renderer CPU at 30 fps | at or under 4.43 ms per frame | Live GL lobby after job 39 (same source) |
| Off-screen room cost | the shown room loses no frames when the other room is resident | 2 Dec one-page test: 5-12 late frames in 10 s ([LAG-OPTIONS-2DEC](../LAG-OPTIONS-2DEC.md)) |
| Draw calls | room under about 100 merged draws; walkers 1-2 instanced draws; one post pass | Club got 48-82 room draws after merging ([mrmouton PROGRESS](../../../mrmouton/PROGRESS.md), line 1569) |
| Per-frame uploads and DOM reads | none, except new emote frames and labels | What sank attempt one ([LOBBY-REWRITE-PLAN](../LOBBY-REWRITE-PLAN.md)) |
| GPU memory, both rooms resident | board peak under load no higher than today's GL pair (5.51 GB in job 38); aim for about 1 GB of page textures with KTX2 | Board peaks 5.0-5.9 of 6.1 GB under load; one uncapped run left 288 MiB and OBS began missing deadlines (`git show experimental/stream-load:roxy3d/NOTES-A15-real-load.md`) |
| Soak, 3-4 hours of real chat | texture, geometry and JS heap counts level off; p99 does not climb | three.js frees memory only when told to ([three.js manual](https://threejs.org/manual/en/how-to-dispose-of-objects.html)) |

Memory is the tightest line. The lobby's named art at 2x is 575.55 MiB, the marquee alone 246.57 MiB, and the GL lobby holds about 950 MiB of textures ([PROGRESS](../PROGRESS.md), line 5155) (verified). Render targets at 2x run about 66 MB each in half-float, so they can outweigh compressed textures (inferred).

## A phased plan with go/no-go gates

The cheapest test runs first and can stop the port early. Each phase ends with a gate checked by someone who did not do the work: a read-only Opus 5.5 reviewer, or an Astra QA pass in report-only mode. Every finding is checked against the code before it is fixed ([AGENTS.md](../../AGENTS.md)). Astra (GPT-6.3 Astra, high effort) does the export, bakes and look passes from briefs Claude writes. Claude writes the page code and orchestrates. Codex jobs stop at 90% weekly usage, and then Opus 5.5 takes over. One Astra job runs at a time ([mrmouton PROGRESS](../../../mrmouton/PROGRESS.md), line 1804). Live `lobby.html` and `auditorium.html` stay untouched until you promote.

| Phase | Work | Gate (go only if all pass) |
|---|---|---|
| **P0 Prepare** (no art changes) | Copy `lobby104`, `aud-moody` and `rerender96` from `Y:`, hash them and open them in Blender 5.2.3. Check that `production_A/B.blend` contain the full route geometry (street, hallway, bus and car paths) and match the Godot route. Probe the portable OBS for BC7, parallel shader compile, GPU timer queries, `ImageDecoder` and `navigator.gpu`. Write the lobby parity checklist, with each item marked baked or page-drawn. Plan how one page reports two rooms (`/ctl/state`, panel cards, Auto event, Run event, filter director, `{glow}`), the loading reveal, and hosted URLs and the LAN proxy. Add `.glb`, `.bin` and `.ktx2` MIME types to `standby-server.js` and `web/server.js` (on a copy). Add the 3D art to `package/art.js`. Vendor three r187. Log the 16 Dec three.js decision in PROGRESS. | Sources open and match the live packs. Capability probe passes. Checklist reviewed. Your answers to decisions 1-3. |
| **P1 Lobby speed slice** | Astra exports the out10t scene (one glTF, named dynamic objects, `camera.json`, landmarks); bakes only with your word. Claude builds `cinema-3d.html` with the lobby only: registered camera, the room drawn the chosen way, the light loop by option (a) or (b), real-chat walkers as one instanced batch with depth-map occlusion, one filter pass, director zoom and poll zoom. | Reprojection within 0.5 px at 9 or more landmarks. Uncapped p50/p99 no worse than `gl-lobby2` in the lobby tour under your load. Job 39's four open failures beaten. 0 missed frames at 30 and 60. CPU at or under 4.43 ms. **Stop rule:** if it still loses after three optimization rounds, stop and bring you the numbers. |
| **P1b Hardest risk early** | Add a rough export of the auditorium. Play route 97b part A live, with the auditorium loaded off screen. | Board VRAM peak within budget under your load. Frame time during the flight no worse than today's video flight. The shown room loses no frames from the resident auditorium. |
| **Owner go/no-go** | You see the P1 and P1b numbers and one real-chat screenshot. | Your word to continue to look work, or stop. |
| **P2 Lobby look match** | About five look passes, as the club needed. Side-by-side captures at the wide view and the tightest zoom. | Per-region error table under a threshold calibrated on two Cycles renders you consider "the same" ([NVIDIA FLIP](https://research.nvidia.com/publication/flip)). Reviewer says it reads as the same lobby. You approve one still. |
| **P3 Lobby life match** | Port every system on the checklist: weather and snow, marquee text and chase, TV, LEDs, posters, poll screen, doors, traffic, staff, jannies, cat, events, Reeducate, panel commands with both room cards, glass fades, loading reveal. | Checklist complete, or each gap accepted by you. Astra QA pass (report only). A video of each full event in the portable OBS, watched at stream size by a second reviewer ([AGENTS.md](../../AGENTS.md)). Speed gate rerun. |
| **P4 Lobby promotion** (your call) | The 3D lobby goes live. The current GL lobby stays behind a URL switch, the HTML lobby behind `?glroom=0`. Until P6, the fly-through video and the warmed OBS cuts stay as they are. | Your word. Ship to all four copies; the zip smoke test reaches seats; hosted files match by SHA-256. |
| **P5 Auditorium in the same world** | Export the moody04 hall and corridor into the same world frame. Lit and dim states, seats, film hole, `{glow}`, pre-show projector, jannies and usher, events, loading reveal. | P1-P3 gates for the auditorium tour, with fades measured separately. Film key test in the portable OBS with a copy of your keyed collection. Event videos checked by a second reviewer at stream size. |
| **P6 Live move between rooms** | Play route 97b live in both directions: street, hallway, traffic paths, rain, live chatters, pre-show slides, Christmas variant. The off-screen room steps slowly. Handle the seam and the near plane. Retire `/warm-cinema` and `/cut-to-cinema` in 3D mode. | Camera matches the approved route at landmarks. No frame over budget during the move under load. **The off-screen room costs the shown room no frames.** A portable-OBS recording with real chat goes to you ([AGENTS.md](../../AGENTS.md)). |
| **P7 Soak and switch-over** | 3-4 hour real-chat soak; one OBS scene with the film under the single source. | Memory levels off; p99 does not climb; your promotion. The classic pages stay as fallbacks for a number of clean streams you choose. |

**Rough effort (inferred).** The club needed about 18 hours just to reach parity, for one room plus a lightly modelled beach. The cinema has two far busier rooms and a long route. Expect several times that, spread over weeks once gates and your reviews are included. On Codex usage: lobby jobs 35-39 used about 13 points of weekly usage, 36% to 49%, so roughly 2-3 points per job ([PROGRESS](../PROGRESS.md), lines 5148-5234). The full port is likely 15-25 Astra jobs, which is most of one to two Codex weeks. Up to P1b, it is about 3-5 jobs.

**Process rules.** Commit the 3D art from the start, with SHA-256 manifests. The club kept its models untracked at first, and a fresh checkout could not build without them ([mrmouton PROGRESS](../../../mrmouton/PROGRESS.md), line 1618). Deploy only from a clean worktree of a commit ([mrmouton PROGRESS](../../../mrmouton/PROGRESS.md), lines 1550, 1575). For automated pixel checks, a test-only mode freezes the clock and seeds randomness. It adds no chatters of any kind and compares the empty room only. three.js's own CI uses a per-pixel threshold of 0.1 with at most 0.1% differing pixels ([three.js puppeteer.js](https://github.com/mrdoob/three.js/blob/dev/test/e2e/puppeteer.js)). Everything with people in it uses real chat with `?everyone=1`.

## Risk register

| Risk | Likelihood and evidence | Mitigation |
|---|---|---|
| The 3D lobby is slower than the live GL lobby under OBS | High. Attempt one lost 78 vs 313 fps; the club was never measured in OBS | Speed slice, stop rule and owner go/no-go before any look work |
| The GL baseline is not clean (job 39's open failures) | Verified | Make beating them part of the P1 gate, not a later fix |
| VRAM runs out (both rooms resident, 2x detail, NVENC and 4K decode on 6 GB) | High. One uncapped run left 288 MiB | KTX2 throughout; budget table; P1b measures it early with `nvidia-smi` |
| The off-screen room slows the shown room | Measured: 5-12 late frames in 10 s in the 2 Dec one-page test | Slow stepping and culling off screen; a P1b and P6 gate |
| The light loop and rain video become per-frame uploads | High if left as video | Option (a) or (b) first; (c) only if needed |
| First-use hitches on zoom, filter switch or room move | Medium-high. Every post-ship club hitch was one | Offscreen warm-up at load; report first-occurrence frames separately |
| Look drifts from the approved Cycles art | High with pure baking; the club needed five passes | Decision 1; per-region error table |
| Occlusion differs from today | Medium. Room depth was off by up to 51 points in the club | Existing depth maps at room cameras; hand-sorted glass |
| Film key breaks (noise or bloom over the film) | Medium. Known alpha traps | One custom final pass; keyed-OBS test as a gate |
| The route needs more than a camera (street, traffic, rain, slides, Christmas) | Verified scope | P0 check of `production_A/B`; full list in the P6 brief |
| The two rooms do not fit one continuous world | Verified: separate frames today | Darkness hand-off first; joining them follows the design workflow |
| Lobby features keep landing in the old page | High. Club shows had to be ported twice | Decision 3 |
| Two pages becoming one breaks panel cards, hosted URLs or the LAN proxy | Medium | P0 plan, P3/P5 checks |
| Context loss or an OBS update changes behaviour | Unknown frequency | Fallback to the classic page; pin the portable OBS; rerun tours after updates |
| Source scenes on `Y:` differ from the live packs | Unknown | P0 hash and reprojection check |
| Codex usage or GPU contention stalls art jobs | Medium | One Astra job at a time; usage watch; Opus 5.5 takes over at 90% |
| Hosted visitors download tens of MB | Medium. Never measured for the club | Measure before hosted promotion; lazy-load the auditorium |

## Decisions taken (owner, 16 Dec 2026)

These answers override the recommendations and options below where they differ.

1. **Picture at the room views: A.** Real 3D geometry, with the approved Cycles plates projected onto it at each room camera; baked textures show only during moves.
2. **Season: Christmas only for now** (lobby `out10x9`, auditorium draft 16; sources in the `experimental/christmas` worktree, now on the NAS: `//NAS-3TB-1TB/1TB/Angelthump-archive/standby-xmas`). The normal look will change later, so it is not ported now.
3. **No new lobby features during the port.** The 3D version is a separate page that leaves the current rooms alone. Only when everything is done (both rooms and the move) does the owner decide whether it replaces production. **P4 (mid-way lobby promotion) is dropped**; promotion is one decision at the end.
4. **Move between rooms: A.** Replay route 97b (Christmas variant) live, with its hand-off in darkness.
5. **OBS: A.** One browser source in one scene over the film capture; only T1 cuts to "Film fullscreen" (on a copy of the collection).
6. **T1/T2/T3: B.** Rebuilt as live camera moves with the real chatters, not kept as videos.
7. **Bakes: RunPod**, budget EUR 10 for the job (capped at $10). The local test bake ran out of GPU memory; the RunPod test passed ($0.07).
9. **Zoom-ins use the 3D model** (owner, 16 Dec 2026: the plates pixelate when zoomed; "when we zoom in, we won't lose much detail ... we can use LOD"). Amends decision 1: the approved plate stays the picture at the wide view and light zooms (up to its native density, about 2x at 1080p); deeper director, peek and poll zooms cross-fade to the real 3D model. For sharpness up close, lighting is baked separately (lightmap, low frequency) from the surface colors (Blender material textures at high resolution, tiling where possible), with extra texture detail (LOD) for the director's zoom targets: poll screen, counters, posters, peek spots.
8. **No speed, load or VRAM tests while building** (owner, later on 16 Dec 2026): the P1/P1b speed and memory gates and the job 45 real-load test move to **one final measurement phase after P6**, on the finished world, compared with the live rooms. Until then every phase gate is QA and look checks only.

**Decision 10 (owner, 16 Dec 2026) replaces decisions 1 and 9: full 3D everywhere.** "My main idea is for this to
be a full 3D thing ... as if it was just a camera from a video game where you can zoom in wherever ... and you can move
in 3D space." The 3D model is what the page shows at every view, wide included; no plate is projected. Lighting is
baked in Cycles on RunPod for the whole scene (lightmaps separate from high-resolution material textures, LOD for
close-ups), animated lights become emissive materials with bloom, walkers are emote cards in the 3D scene with real
depth (as in the 3D club). The wide view must read as the same lobby after look passes (P2), not match pixel for
pixel. The plate-projection page from job 44 is a stepping stone (page logic, loop pack and export reuse).

## Decisions you still have to make (one at a time)

Ask these in order, one per message. The recommended option comes first. Decision 1 comes before decision 4 for a reason. Decision 1 decides what gets exported and baked in P1. Decision 4 only decides where the auditorium sits, and placing both rooms in one world frame at export is just a transform that keeps every answer to 4 open.

| # | Question | Options (recommended first) | When it is needed |
|---|---|---|---|
| 1 | How exact must the stream picture stay at the normal room views? | **A.** Real 3D geometry everywhere, with the approved Cycles plates projected onto it at each room camera, so the stream looks the same; baked textures show only during moves. **B.** Baked textures everywhere, club-style; the room "reads as the same lobby" after about five look passes, and the plates retire. | Before P1 |
| 2 | Which season do we port first? | **A.** Normal `out10t` first: it becomes the default in January, and the port will not land before Christmas ends (inferred). **B.** Christmas `out10x9` too, from the start. | Before P1 |
| 3 | What happens to new lobby features during the port? | **A.** Freeze new 2D features; fixes only. **B.** Keep adding them and port each one twice. | Before P1 |
| 4 | How should the camera get from the lobby to the auditorium? | **A.** Replay the approved route 97b live, with its hand-off in darkness. **B.** Join the rooms with a new connecting corridor: a labelled blockout first, then the full design workflow (online research, ImageGen draft, Blender build, independent Opus review), then a new move designed in Blender. **C.** A club-style slide between the rooms. | Before P6 (A can be followed by B later) |
| 5 | How should OBS be set up once both rooms are one page? | **A.** One browser source over the film capture in one scene; only T1 cuts to "Film fullscreen". **B.** Keep two scenes. | Before P6 |
| 6 | What happens to the T1/T2/T3 screen shots? | **A.** Keep the rendered videos at first. **B.** Rebuild them as live camera moves, as the club did with its ending. | After P6 |
| 7 | May the bakes run, and where? Cycles bakes count as full renders, so each one needs your word (rule 6). | **A.** Locally on the RTX 3050, each bake on your word. **B.** RunPod, within a budget you name. | Before the P1 export |

## What is verified, inferred and unknown

| Status | Claim |
|---|---|
| Verified | The live lobby is a WebGL2 world by default (`?glroom=0` fallback), with Christmas art default (`?xmas=0`) |
| Verified | It went live on 15 Dec 2026 on your word, after job 39 said "Hold promotion"; CPU 4.43 ms at 30; 1.74x uncapped under real load in job 38 |
| Verified | A both-rooms page (`rooms-qa.html`) was tested headless on 2 Dec; the live off room cost the shown room 5-12 late frames in 10 s |
| Verified | Today's cuts in both directions are warmed by the panel and bridge |
| Verified | Both rooms use orthographic cameras at (60°, 0, 45°); scales 22.627 and 32 |
| Verified | Route 97b is two parts in overlapping frames with a hard cut in darkness; the Godot route is authoritative; it has bus and car paths and a Christmas variant |
| Verified | The light loop is 48 unique phases on a 2 s cycle |
| Verified | Depth maps for walker occlusion exist for both rooms |
| Verified | Job 42 is changing the emote frame cap now |
| Verified (coordinator) | The source scenes were moved to `Y:\Angelthump-archive\standby\roxy3d\` on 9 Dec 2026 |
| Inferred | Plates projected at the room cameras stay pixel-exact under director pans and zooms |
| Inferred | KTX2 keeps both rooms within today's VRAM peak |
| Inferred | Effort and Codex-usage estimate |
| Unknown | Contents of the `Y:` scenes and of `production_A/B.blend`, and whether they hold the full route geometry |
| Unknown | Which light-loop option is cheapest |
| Unknown | Whether OBS's CEF exposes BC7, parallel shader compile, GPU timer queries and `ImageDecoder` |
| Unknown | Any three.js frame time or memory figure under OBS and your stream load |
| Unknown | Whether a physically joined corridor between the rooms is wanted |

## Conclusion

The careful port is mostly the club's method plus three things the club never did. It measures in OBS before any look work, it tests the moving camera with both rooms loaded early, and it settles how the rooms connect before the move is built. Most of what a three.js world needs already exists here: depth maps for occlusion, a stored camera route, page logic in stage coordinates, and a live GL lobby that sets an honest bar, open issues included. The real unknowns are narrow and checkable in P0 to P1b: speed and memory under your real load, the cost of a resident second room, and how the light loop survives. If the slice clears its gate, the rest is a long but known road. If it does not, stopping after P1b costs a handful of jobs, not weeks of look passes.
