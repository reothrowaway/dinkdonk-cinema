# Job 95 · Owner queue 111–117 · 20 Dec 2026

[Brief](ASTRA-95-owner-batch-111-117.md) · [Queue](QUEUE-owner.md) · [Blizzard at lobby wide](three/p95a/112-wide-after.png)

## Fix 1 · 20 Dec 2026

This pass supersedes the first 111 treatment. The owner confirmed that **outdoor snow should cross the view of the carpet**. Before shows the initial job 95 implementation. Both sides use the same camera and weather. The entrance close-up uses the faded marquee from [owner-8](three/p94a/owner-8.png). Actors, speech, traffic and wind vary with the live scene.

| View | Before | After |
|---|---|---|
| 111 · Owner-8, 4× through the entrance | [Before](three/p95a/111-glass-before-fix1.png) | [After](three/p95a/111-glass-after-fix1.png) |
| 111 · Snowstorm wide | [Before](three/p95a/111-wide-before-fix1.png) | [After](three/p95a/111-wide-after-fix1.png) |
| 112 · Blizzard at the entrance, 2.4× | [Before](three/p95a/112-entrance-before-fix1.png) | [After](three/p95a/112-entrance-after-fix1.png) |
| 112 · Blizzard wide | [Before](three/p95a/112-wide-before-fix1.png) | [After](three/p95a/112-wide-after-fix1.png) |
| 113 · Left boughs, 4× | [Before](three/p95a/113-before-fix1.png) | [After](three/p95a/113-after-fix1.png) |
| 110 · Owner road crop, 3.52× | [Before](three/p95a/110-road-before-fix1.png) | [After](three/p95a/110-road-after-fix1.png) |
| 110 · Bus stop, 4× | [Before](three/p95a/110-curb-before-fix1.png) | [After](three/p95a/110-curb-after-fix1.png) |
| 110 · Road wide | [Before](three/p95a/110-wide-before-fix1.png) | [After](three/p95a/110-wide-after-fix1.png) |

- **111** — `shared/three-snow.js` tests the flake center against the exterior footprint after wind and flutter. A center inside x = −0.2…13.2 and z = −0.2…9.14 contributes no snow. Removed the flake shader's room-surface lookup and the forced foreground depth for indoor actors in `shared/three-crowd.js`. Room geometry and actor silhouettes still occlude flakes behind them. Names and speech stay legible.
- **112** — `shared/three-model.js` and `shared/three-snow.js` draw Blizzard haze between the room and the actor cards. The isometric view feathers the projected glass, walls and roof edge over about one world unit, including at director zoom. An angled view uses the room surface for haze. Cards take haze from their world anchors. Chatter faces and attachments on the sidewalk cap at 21% in full Blizzard and blend toward 68% on the street. Names and announcements stay clear. The switch is still Snowfall → Blizzard (6).
- **113** — `shared/three-materials.js` brings the three front boughs closer to the brightness and saturation of adjacent needles. `shared/three-winter.js` adds six warm points to the existing fairy lights. They follow the bough visibility and tree fade.
- **110** — `shared/three-model.js` spreads the lowest edge of scattered chips without adding triangles. `shared/three-lights.js` shades a thin gray-brown rim and darker wet contact from the height above the asphalt. Reduced the initial dark outline after reviewing the close crop. Muted broad amber bands between the wheel tracks and strengthened wet highlights while keeping the warm reflections and colored traffic light. The three road afters show the final adjustment. The other comparisons preceded that last road-only refinement.
- **QA** — Real relay on 18782, local server on 18781, one muted headless Edge at a time, 55 real chatters, `?everyone=1&fps=10`, 1920 × 1080 with labeled crops. Inspected Snowstorm, Blizzard and Off. No page or console errors. The server reported a failed film refresh. No speed tests, OBS, flight or separate ZIP launch. The temporary page, browser and both listeners are gone.
- **Checks** — All nine changed JS files passed `node --check`. The road geometry check found 1,361 flecks, 65,089 street triangles, 124,292 bank triangles, finite positions and normals and no isolated spikes in either bus-stop sample. `node package/build.js --base-package ../dist/DinkDonk-Cinema --out cache/job95/fix1/DinkDonk-Cinema` passed with 373 world files. All ten changed runtime files matched the 578 MB ZIP by SHA-256. Local review only, no commits or deployment.

## Initial pass · Labeled stills

The same camera coordinates, crop and zoom were used for each pair. The owner screenshots in `three/p94a/` guided the framing. Some crops include extra space to show both ends of a moving door or the whole sleigh. Chat, traffic, lamps and animation phases vary between captures.

| Item | Before | After |
|---|---|---|
| 111 · Roof actors | [Santa and reindeer](three/p95a/111-before.png) | [Snow in front](three/p95a/111-after.png) |
| 111 · Street actor | [Snowman](three/p95a/111b-before.png) | [Snow in front](three/p95a/111b-after.png) |
| 112 · Street haze | [Snowstorm](three/p95a/112-before.png) | [Blizzard](three/p95a/112-after.png) |
| 113 · Tree | [Left branches](three/p95a/113-before.png) | [Needle lighting](three/p95a/113-after.png) |
| 114 · Restroom | [Floating marker](three/p95a/114-before.png) | [Moving marker](three/p95a/114-after.png) |
| 115 · All three screens | [Open](three/p95a/115-before.png) | [Open](three/p95a/115-after.png) |
| 115 · Screen 2 | [Close](three/p95a/115b-before.png) | [Close](three/p95a/115b-after.png) |
| 116 · West roof | [Both signs](three/p95a/116-before.png) | [Both signs](three/p95a/116-after.png) |
| 116 · Business | [Close](three/p95a/116b-before.png) | [Close](three/p95a/116b-after.png) |
| 116 · Nothing Burgers | [Close](three/p95a/116c-before.png) | [Close](three/p95a/116c-after.png) |
| 117 and 111 · Queue ropes in Snowstorm | [MIDNIGHT and foreground flakes](three/p95a/117-before.png) | [Exposed carpet](three/p95a/117-after.png) |

## Initial changes

- **111** — The 3D room used to render falling snow before the raw WebGL actor cards. `shared/three-crowd.js` now reuses the card batches to write depth from covered pixels after the normal visibility probes. Names, announcements and indoor actors are protected. Speech remains above the canvas. `shared/three-model.js` and `shared/three-snow.js` draw the weather against that depth. The room depth exposed by `shared/three-post.js` identifies interior surfaces per pixel even when the marquee fades. The same card path handles roof and street actors, walkers, emotes, the cat and seasonal sheets including icicles and the toy train. The train circles the tree indoors, so the interior exclusion takes priority there.
- **112** — Weather → Snowfall → Blizzard, or `?everyone=1&morerain=6`. `shared/settings.js` and `cinema-3d.html` keep Off through Snowstorm at 0–4 and automatic weather at 5. The seventh mixture component fades the full exterior haze separately, with the same wind, density and speed as Snowstorm. The base opacity is 0.585, three times the old strip's 0.195 maximum before gusts. Bands drift across the street, roofs and sky. This is a visual approximation of low visibility.
- **113** — In `shared/three-materials.js` the extra front boughs in Dressing6993 use the fir needle finish, shading by individual face and the same zoom grain and flight fade as the tree.
- **114–115** — `shared/three-model.js` attaches the marker strokes on stalls 2 and 3 and the leather buttons on all six screen leaves to their respective doors. This supersedes the first pair's special case in `shared/three-flight.js`. The original door clocks, hinges, flight path and fixed trim stay in place.
- **116** — Removed 720 thin wire triangles across the business sign in the runtime model and softened the residual shadows on its backing. Kept the lamps, lettering, frame and artwork. The print shader clamps both billboard decals and excludes the extreme side pixels that bled through around the burger graphic.
- **117** — Removed 11,707 triangles from the two static batches containing the MIDNIGHT artwork, board and foot. The carpet runs continuously underneath. The exposed black footprint persisted in the light and gloss maps even though the pile color was intact. The carpet shader interpolates only those two maps from either side at the same distance from the glass. The bow ends and small lamp lenses projecting onto that area now clear with the rest of the marquee.

## Initial checks and limits

- Used the merged `astra/job94` checkout at `90de9334`. The QA server and real relay ran on 18781 and 18782. One muted headless Edge at a time, `everyone=1&fps=10`, at 1920 × 1080. The first attempt intercepted the HTML and Edge blocked its local chat socket. All delivered images were recaptured from a temporary page served by the QA server with a real connection and a roster of 55. The helper set the camera, selected weather, held door animation frames and added labels. No synthetic chat. The paired door views show the same partially open pose. The last targeted check disabled background auditorium warming to reduce load.
- No page or browser console errors in the successful captures. The server logged a failed dinkdonk.mov refresh. Cached film data was available. Checked Snowstorm, Blizzard and Off. Returning to automatic weather midway through a Blizzard fade retained a 0.5 haze weight. The checks used the page's setting handler. No separate control panel or OBS session.
- The GLB geometry check found 1,488 moving triangles on stall 2, 176 on stall 3 and 4,480 button triangles per screen leaf. No selected group cut through adjacent triangles. Confirmed the same counts and parents in Edge. Inspected both roof signs, open doors, the left tree branches, the exposed floor and the wide and close weather shots. The cat and falling icicles were checked through the shared render path, without waiting for individual events. The fly-through was not run.
- Snow adds a depth-only replay of blended cards while active and a room-depth lookup for covered weather pixels. Blizzard adds a full-screen haze shader in place of the street strip. The moving details use shared vertex buffers and separate index lists. No speed tests or new art files. Keep the stills and `cache/job95/` helpers local.
- All seven edited JS files passed `node --check`. The five inline scripts in `cinema-3d.html` parsed. The package check used `node package/build.js --base-package ../dist/DinkDonk-Cinema --out cache/job95/DinkDonk-Cinema` with the public base package for the relay. The 373-file world build passed. Both QA listeners and the browser were stopped before packaging.
- All eight runtime files in the 578 MB ZIP matched the tested worktree by SHA-256. No extra ZIP launch. No commits or deployment. Ready for Claude's review.
