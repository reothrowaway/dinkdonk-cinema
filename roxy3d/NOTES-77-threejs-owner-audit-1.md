# Astra 77 | Owner parity audit, round 1 | 17 Dec 2026

Local experimental/threejs-world on 446516e9, standby-3d. Changes are confined to shared/three-lights.js, shared/three-model.js and shared/three-traffic.js. Claude's original captures remain in three/p77/out. The new review files are under [three/p77/astra](three/p77/astra/).

## What changed

- The wet paving pass ended at the sidewalk. The asphalt and shallow slush now receive broken, view-dependent reflections from the marquee chase, window sills, shops, neon, street lamp and festoon. The surrounding snow keeps its moonlight. Vehicle positions drive contact shadows, wheel shadows, headlight cones, rear pools, indicators and patrol spill in the same road shader. It handles up to eight vehicles per frame.
- The regular lobby uses the Blender vehicle slices and additive road lights from build_vehicles.py. The 3D rigs had only hemisphere lighting and opaque glazing. They now use panel normals reconstructed from the mesh, a glossy coat with moving street highlights, warm and cool directional lighting, translucent glazing, lit seats, roof vent shading and HDR lamp cores. Moved the side labels clear of the body trim. Reflections approximate local light sources analytically. No scene-copy textures, extra render passes or Blender bake.
- The roof emote's thin cores lost coverage in the emission atlas. Its position-based switch also cut across the face and the two arm shapes. Replaced that section of the merged sign with a single indexed mesh of continuous tubes from the original build_pass10_final.py and build_pass10_draft6.py paths. The original loop still changes circuits every 12 frames. Both poses have their own unbroken hand and bell, and the idle glass stays dim. The lettering and bulb chase are unchanged.

## Framing

The supplied zoom labeled 1-sign shows the lobby interior in both pages. In both stepCamera functions an active follow takes precedence over a test spot. The look hook sets a spot without ending the follow. A five-second wait also catches the camera while it is still easing. The earlier capture has no record of the active cue, so its exact cause is unconfirmed.

I kept the director mapping. The two pages use the same stage origin, rider and walker targets, lead, clamp and damping for ordinary follows and peeks. The local projection.mjs check used the actual 3D rig, p63 calibration and six landmarks at 11 framings including Claude's eight spots and two follow zooms. Maximum difference from the regular page's stage projection was 0.00011 stage pixels across 66 comparisons. Special event and stall shots retain their intentional overrides.

## Review files

- Progress images 01 through 04 show the reference and the first pass. Images 05 through 09 show the bus, sedan A, sedan B, taxi and patrol car in both directions. The fleet check placed the actual rigs in opposing lanes for repeatability, including the normally one-way bus. Only vehicle inputs were held for these shots. All chat came from the real relay.
- [Labeled pairs](three/p77/astra/out/pairs/) cover wide, 1-sign, 4-entrance, 5-street-left and an extra 9-road framing to see both lanes. Raw captures and logs are one directory up. The adapted shots.mjs uses the original 1920 × 1080 viewport at 2×, a separate off-screen headful Edge profile, everyone=1 and relay 18786 on server 18785. It clears any follow with DD_FLY.wide(), calls __doors.look and waits for the transform to settle. Crop centers were matched directly to the original 4K pixels. The stock crop.ps1 and a lobby-only copy of pair.ps1 keep the original labels and dimensions. Captures are sequential, so chat, traffic, snow and bell phase can differ.

## Verification

Reviewed all nine labeled pairs. Images 10 and 11 show the two final bell states. Images 12 and 13 are the road and wide comparisons. The 3D snow and road remain darker and bluer between the warm pools. The regular page has more snow sparkle and haze. The wide 3D shot includes a naturally arriving bus. The staged fleet checks preceded the final small festoon adjustment and preview-only lamp guard.

The first development probe fell back to the regular page on a shader compile error. Renamed the reserved GLSL identifier and repeated the checks. The final unmodified-page capture reported a 3D world, 21 nonstaff figures at wide and no logged page or shader errors. The regular capture had 12 nonstaff figures. The logger filters the known f_decodeMap diagnostic. Final zoom translations matched to within 0.03 CSS pixels per axis at the recorded samples. All three files passed node --check and git diff --check.

Closed the isolated Edge contexts and stopped server PID 39424 and relay PID 49704. Verified zero recorded PIDs, zero listeners on 18785 and 18786 and no test profiles. Weekly usage was 51%. No speed tests, live page edits, commit or PROGRESS change.

STATUS: COMPLETE - Astra 77 round 1 applied locally and checked in off-screen Edge.

## 17 Dec 2026 | Follow-up to d22dfb41 | Warm light on snow

The owner narrowed the road comparison to the light that reaches the snow. I used the regular side of the wide, entrance, street-left, tree-claw and road comparisons as the target for each pool. I kept the 3D night exposure, sky, road reflections, cold roofs outside the pools, vehicle lights and airborne snow settings from round 1.

- In shared/three-materials.js and shared/three-lights.js the curb banks use three solid mesh materials. They had missed the snow shading. The new local light follows the glass, marquee, shop windows, street lamps and opposite string lights. The tops of the mounds catch more light than the sides. Surface grains stay in world coordinates through zooms. The sidewalk has individual contact spots at the sill. The asphalt contribution fades out by z = 11.05, just beyond the lobby curb.
- In shared/three-winter.js the marquee snow catches the bulbs along its edge. Added sill halos and restored the upper shaft and lantern above the existing café post. The export stopped partway up the shaft. In shared/three-scenery.js the upright snowman picks up a little warm light on the window side when its texture loads. The source sheet, silhouette and animation are unchanged.
- The black board in the left lane view was the L30 BRIDGE OUT prop still in the static model. The regular page gates the joke on `?bridge=1`. In shared/three-model.js the default lobby now removes those triangles while retaining the separate snow and string-light fence. The opt-in path is unchanged and was not exercised.

### Review

[Progress pictures](three/p77/astra2/) start with the previous road and the first pass at wide, shelter and snowman. The next passes softened the sidewalk stripes, extended the shelter light over the drift, restored the café lantern and reduced stretched glints on steep faces. One intermediate probe hit a locked screenshot while making thumbnails. The repeat completed before making the final captures.

[Labeled pairs](three/p77/astra2/out/pairs/) cover wide, 4-entrance, 5-street-left, 7-tree-claw, 9-road and 10-snow. The last spot is a 4.2× view of the snowman, sill, curb and lamp. The others use the original 2.5× spots. Separate crops come from the wide frames. The original 4K screenshots and logs are in [out](three/p77/astra2/out/). The pages ran sequentially in isolated off-screen headful Edge profiles with everyone=1 and real chat on 18785/18786. The regular wide was quiet with zero nonstaff figures at the sample. Chat arrived during the zooms. Moving actors, traffic, flakes and lamp phases differ between shots.

### Final checks

Reviewed all 11 pairs. The final 3D wide had 18 nonstaff figures and the 3D world active. Neither final capture logged a page or shader error with the existing f_decodeMap filter. The zoom targets matched and the largest sampled translation difference was 0.66 CSS pixels at the entrance. The five JS files passed node --check and the diff passed git diff --check.

Median sRGB in small patches of the original 3840 ? 2160 captures, measured with [samples.cjs](three/p77/astra2/samples.cjs). A passing figure covered the sill pavement sample in the final road zoom, so I judged that spot from the snow close-up.

| Patch | Regular | d22dfb41 | Final 3D |
| --- | --- | --- | --- |
| Glass-front bank | 154/147/146 | 118/117/123 | 160/153/151 |
| Opposite bank by the string lights | 120/111/112 | 35/46/59 | 118/112/115 |
| Caf? lamp | 255/253/235 | 65/67/69 | 254/245/233 |
| Shelter center | 178/169/210 | 63/75/108 | 176/168/203 |
| Road away from curb | 84/86/92 | 31/41/52 | 31/41/52 |
| West roof away from lights | 107/118/173 | 25/44/83 | 25/44/83 |
| East roof away from lights | 30/72/97 | 8/24/40 | 8/24/40 |

The bank faces are still more angular in 3D and the regular shot has denser falling flakes. The shelter end is a little cooler and the caf? bank a little dimmer in 3D. A dark seam between foreground roof sections remains below the left run of lights. It is separate from the removed board.

Closed the isolated Edge instances and stopped the server and relay by PID (35900 and 24972). Checked all recorded PIDs, both listeners and test profiles were gone. Weekly usage was 52%. No speed tests, live file edits, PROGRESS edits or commit.

STATUS: COMPLETE - Astra 77 snow follow-up applied locally and verified in off-screen Edge.

## 17 Dec 2026 | Snow round 3 | Follow-up to aec8486d

The three remaining issues were the faceted bank silhouettes, the lack of directional warmth and the dark road slush. I left exposure, the outside grade, falling flakes, lights on the vehicles and the original art files alone.

- **Shape.** The p63 export splits each mound at lightmap seams and across several materials. The previous shader used face normals, so the warmer light picked out the individual triangles. In shared/three-model.js I recover the snow volumes by matching coincident points, bed height and footprint ratio at load. The original walking height field is sampled first. A smooth maximum blends the 929 curb mounds, retaining their positions, heights and gaps. The two banks share a mesh with interpolated normals, slight variation on the surface and local occlusion in the folds. The 394 smaller clumps on the road use one instanced rounded mesh. This depends on the p63 geometry and would need a recheck after a new export.
- **Light.** In shared/three-lights.js the normals direct the glass, lamp, shop and marquee spill onto the crowns and lobby side. The opposite bank gets light from the string side. Cool skylight remains on the road-facing slopes. In shared/three-scenery.js the snowman has a stronger amber rim on the glass side, with the original cool shadow, silhouette and animation.
- **Slush.** A broken layer of gray snow follows the rows of road clumps, leaving darker wet tire paths. It sits inside the road lighting calculation so moving headlights and shadows still work. In shared/three-materials.js the low scatter uses a separate shader flag for the little flat chips between clumps. The base asphalt outside these bands and the global night settings are unchanged.

### Iterations and checks

[Numbered progress pairs](three/p77/astra3/) 01–02 show the starting 4.2× and wide. In 03–05 the rounded mounds still had visible intersections. In 06–08 the continuous banks removed those edges, but the far bank was too bright. I reduced the far fill, added occlusion and tightened the slush beside the wheel paths for the final capture. The first probe sampled wide while the camera was still easing. The next probe and final run allow longer for it to settle.

The geometry check on the decoded lobby found 155,330 grid vertices and 169,844 bank triangles. No above-ground normal tested faced down and all occlusion values were in range. The new grid adds about 6.1 MiB of position, normal, occlusion and index data before accounting for removed indices. No speed tests were run.

### Final review

Progress 09?11 show the final wide, entrance and 4.2? snow. Reviewed all nine [labeled pairs](three/p77/astra3/out/pairs/) covering wide, 4-entrance, 5-street-left, 9-road and 10-snow, with crops from the wide and settled camera zooms. [Raw 4K screenshots and logs](three/p77/astra3/out/) are from separate off-screen headful Edge profiles on the same local server and real relay with everyone=1. The wide samples had 13 regular and 14 3D nonstaff figures. The final 3D page reported the world active and 394 clumps. Maximum recorded camera translation difference was 0.07 CSS pixels per axis. No page or shader errors logged with the existing f_decodeMap filter. Traffic, chat and flakes move between frames.

Median sRGB in the [sample patches](three/p77/astra3/samples.cjs) from 10-snow and wide. The lobby crown has a 41-level red to blue difference, matching the reference spread at this spot though brighter. The amber edge on the snowman is stronger than the regular still. The bank under the string lights remains slightly brighter. The wheel tracks stay dark, with blue in the shadows. There are fewer airborne flakes in the 3D version.

| Patch | Regular | aec8486d | Round 3 |
| --- | --- | --- | --- |
| Lobby bank crown | 179/158/138 | 187/176/167 | 209/188/168 |
| Road-facing shadow | 133/131/136 | 139/135/139 | 119/121/130 |
| Snowman lit edge | 189/185/189 | 204/191/182 | 220/196/170 |
| Snowman shadow | 149/164/185 | 149/164/184 | 149/164/184 |
| String-light bank | 122/111/106 | 119/110/112 | 135/123/120 |
| Slush | 79/82/90 | 33/43/56 | 73/81/94 |
| Wheel path | 39/35/37 | 25/32/41 | 26/32/42 |
| Road clump | 64/67/74 | 16/22/30 | 62/70/78 |
| West roof | 107/118/173 | 25/44/83 | 25/44/83 |
| East roof | 30/72/97 | 8/24/40 | 8/24/40 |

Four JS files passed node --check. git diff --check passed. Closed all four isolated Edge sessions and stopped server PID 44876 and relay PID 46348. Verified no recorded PIDs, listeners on 18785/18786 or test profiles remained. Weekly usage was 52%. No live file edits, PROGRESS edits or commit.

STATUS: COMPLETE - Astra 77 snow round 3 applied locally and verified in off-screen Edge.
