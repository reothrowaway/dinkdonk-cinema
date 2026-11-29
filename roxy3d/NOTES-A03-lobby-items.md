# Stage A · Lobby poll screen and projector

28 Nov 2026 (Astra). First draft for Claude’s independent review. Art is under `../standby/roxy3d/lobby-items/`. The editable scene opens on frame 16.

| File | Contents |
|---|---|
| `pollscreen-compare01.jpg` | Today on the page, researched ImageGen concept, Blender. All three show stage rectangle (738, 180) to (1158, 495). The third panel uses a separate high-resolution render of that camera region. |
| `lobby-items-draft01.png` | One 1280 × 720 fixed-camera room still, screen lowered, projector on. |
| `pollscreen-unroll-strip01.jpg` | Frames 1, 4, 6, 9, 11, 13 and 16. |
| `lobby_items01.blend` | Editable production-room copy with screen geometry, keyframes, projector optics and a volume shader. |
| `roxy3d/build_lobby_items01.py` | Builder on this branch. From the worktree run background Blender with `-b --factory-startup --python-exit-code 1 --python roxy3d/build_lobby_items01.py -- ../standby/roxy3d`. Append `--render-dir <temporary directory>` for the draft and review frames. Use `--proof-only` to render an existing editable scene. |

## References and design

I started with the owner’s [exact Google Images query](https://www.google.com/search?tbm=isch&q=roll+out+and+roll+in+animation+for+the+projector+screen). Google returned a script-dependent search page. The same wording in image search surfaced the roll-direction diagrams and retraction sequence. The existing Brief 95 case, wall bracket, lens barrel and vent determined the mounting points.

- Da-Lite’s Model B specification shows the spring roller, tubular lower slat, plated pull and optional cord. I used its matte face, weighted hem and centered pull assembly. The short cord clears this lobby’s floor. [Da-Lite Model B specification](https://www.biz2bizonline.com/da-lite/pdf/specification/240.pdf)
- Reflecta’s three-position illustration shows the lower slat traveling with the cloth and coming up to the case. [CrystalLine Softlift](https://reflecta.de/en/crystalline/314-reflecta-crystalline-rollo-softlift-240x240-cm-11.html)
- Epson’s period PowerLite 5000 manual supplied the optical and cooling reference. The red pilot color comes from the cinema brief. [Epson PowerLite 5000 manual](https://files.support.epson.com/pdf/pl5k__/pl5k__u1.pdf)

**ImageGen prompt**

> Edit the reference crop as a precise design study for a late-1990s isometric cinema game, 4:3 landscape, keep exactly the same field of view, scale, camera, walls, roller case, floor, silhouette, poster placement and dark magenta/cyan night lighting. Change only the hanging screen and light from the existing little black projector on the far left. Follow the practical construction of a Da-Lite Model B manual spring-roller: taut matte warm-ivory vinyl with narrow charcoal side masking, a slim dark graphite metal weight slat caught in the bottom pocket, capped ends, a small centered wire bail, short braided cord and black pull knob. The face is BLANK, unprinted and evenly illuminated with soft warm grey light, reserved for a separately projected live poll. Remove all poll text, film scratches and image grain from the face. Keep projector and existing case exactly where they are. Show a very small red pilot light, subdued amber grille slots and small warm lens. Change the solid triangular beam to delicate feathered dusty haze, strongest near lens, transparent enough to clearly see the dog poster behind it. No changes to enclosure or scenery, no labels, no arrows, no inset. A plausible 3D render with subtle material distinctions legible from this distance; no large handles, sag, folds or added equipment.

The page capture used the branch server on 18784, guarded headless Edge on 18785, `?everyone=1&director=0`, the cinema filter switched off and the test server’s `pollscreen` command. The page showed its genuine “next poll starts soon” state, six walkers, and the beam on. No uncaught JavaScript exceptions were recorded. Both test ports and the tagged Edge processes were checked after shutdown. Capture and checks are in `../standby/roxy3d/qa-night/lobby-items-28nov/`.

## Geometry and handoff to the page

A single cloth mesh has a matte face, opaque backing and charcoal edge masking. A graphite slat with capped ends carries a wire bail, two braided strands and a molded knob. Scrubbing frames 1–16 pays out the cloth while the slat and cord translate together. The last pose turns on the pilot, five vent slits, warm optical pupil and emissive haze. The shader feathers the rectangular light volume at its edges and attenuates it along its length. A separate collection contains the eight projector-on objects for additive export.

**Fully lowered image area**, measured again from the saved mesh through the production camera. Coordinates use the 1920 × 1080 stage, origin at top left.

| TL | TR | BR | BL |
|---|---|---|---|
| (883.260, 219.985) | (1106.940, 331.825) | (1106.940, 466.125) | (883.260, 354.285) |

The modeled lens exit projects to (805.860, 284.130). Brief 95’s SVG anchor (802.8, 282.6) is inside the barrel. Use the rendered light’s placement after integration.

1. Follow `out10t/manifest.json` → `door_anims[0]` for 16 frames, 18 fps, a 4 × 4 row-major grid, straight RGBA and source-over. Play poses 1–16 once to lower, hold 16, reverse to raise. One traversal occupies 0.889 s at the native rate. To preserve the page’s 2.6 s cue, map normalized elapsed time to those same poses. The draft’s neutral, lit face is for the down/hold state. Export the unlit final pose for the motion sheet and a separate on-state face for the hold, so raising can extinguish the picture first.
2. Proposed stage crop for the moving hardware is (870, 200), cell 252 × 288. That gives a 1008 × 1152 sheet at 1× and 2016 × 2304 at 2×. Keep both densities on the same logical grid. The case is already in the plate. Reserve the cloth face for the changing logo, cards, countdown and results. In `buildPollScreen`, map the live content to the four corners and clip it to the deployed area. Remove the CSS cloth, slat, pull and their transition when the rendered pack is loaded.
3. The cloth spans u = 0.132–3.948 at v = 0.455. Depth varies along its width. In production, split the moving layers by the existing world-position/depth bands, use the same bounds in all poses, and sort them by `1000 + round(100 * (u + v))`. Split the live-picture plane at the same locations, using one shared texture/DOM image transform. A single z-index would put walkers on the wrong side near the far end. Check a walker behind the fabric and one in front in the integrated page. Check the standee is revealed progressively as the cloth rises.
4. Export the light-only difference with the same body and walls present in both captures, clamp to positive RGB on black and add it with `plus-lighter`. Split the volume and hardware glow by scene depth where walkers cross. Preserve the down/hold cue and extinguish before raising. Replace the SVG lens, beam, vent and LED in `buildProjector` for the new pack. The current draft has no page implementation or exported production sheets.

## Render and verification

The builder opened the Brief 104e bundled scene read-only. Source SHA-256 before and after was `bbefbf9cc4bf4b565ec64c83caa1f3fca2117cfa741159ae5e6706adf79cc6c9`. The room uses its production camera, materials and lights, the separated marquee and poster geometry, and the 1,435 frozen rain curves from Brief 104d. Runtime poster artwork and live display pictures appear only in the page reference. The white face in the draft lets the reviewer judge the material and compare it to ImageGen.

Local RTX 3050 OptiX, seed 1701, adaptive 64–256 samples at 0.01, Blackman-Harris 1.5 px. The full still took 76.38 s. The six additional strip crops took 10.36 s together at 16–64 samples. The supersampled comparison crop took 30.85 s. The initial run logged a driver cache warning and completed on the GPU.

Reopened the saved scene and checked all 16 slat positions, projector visibility at every frame, camera-projected mesh corners, packed images and referenced paths. Visually checked the still, comparison and seven-frame strip. At room size the dark pull is small against the carpet. The beam is fainter than the concept; the larger Blender crop also shows a few fine dark marks on the lower-left cloth. Their cause is unverified. Claude’s independent visual review, walker occlusion in the integrated page and production export are pending.

## Draft 02

29 Nov 2026 (Astra). Took all six points from Opus’s draft 01 review. The original page capture and ImageGen concept occupy the first two panels of `pollscreen-compare02.jpg`. Panel 3 shows the revised Blender scene. The 1280 × 720 still, seven-pose strip, marked standee detail, unlit pose 16 sprite and editable scene are alongside it in the live checkout’s `roxy3d/lobby-items/`.

1. **Unlit cloth.** The camera sees the ivory polygon, with world normal (0, −1, 0) and a positive 0.642 dot product toward the camera. The brown came from the warm scene light on warm-tinted diffuse vinyl. In the pose 13 test a central cloth region averaged RGB (44, 29, 19). Equalizing the material’s diffuse RGB gave (40, 30, 24). Disabling the 209 warm-colored lamps in a separate control gave (14, 6, 6) on the original material. At pose 16 the original shader also switched on uniform self-emission at strength 0.48. One material now carries neutral diffuse cloth, mauve room fill, a world-height magenta wash under the case, and a separate projector shutter. The weighted hem and pull use the original motion. The new strip measures RGB (69.2, 54.1, 69.8) at pose 6, (64.8, 52.5, 66.9) at pose 9 and (62.9, 51.4, 65.6) at pose 13. The unlit pose 16 export is a clean 252 × 288 RGBA cell at stage (870, 200).
2. **Hold exposure.** The lowered bare face averages **104.3 luma at 1280** and **104.4 at 960**, down from 169.2 in draft 01 under the same sampling method. The 1280 center is 116.3 (+11.5%). Four inset corners average 82.6 (−20.9%). The top band averages RGB (110.0, 95.5, 106.2). The face keeps the same four stage corners for the page’s additive poll picture.
3. **Dark dashes.** Hiding the whole 1,435-curve Brief 104d rain collection left all 88 dark outlier pixels in place. A Cycles object-index pass identified the actual geometry as `D5 hem edge drips and glass runnels` and `D5 physical surface beads`. Those camera rays crossed the deployed screen. Their copied materials now pass camera rays inside the paid-out silhouette, following the hem at each frame. The exterior water still renders. At the same fixed crop, dark interior outliers fell from 88 to 0. The isolated unlit sprite excludes all room weather.
4. **Projector.** The optical pupil now uses a 3000 K blackbody. Its bright core fell from RGB (255.0, 253.0, 245.0) to (244.0, 215.7, 192.4). The shaft has a wider soft penumbra, localized light at the lens, and 26 sparse dust grains in free air. The wall patch at stage x 814–829, y 284–292 gains **14.6 luma** with the shaft on (15.7 → 30.3). The Dogtober poster patch gains 14.9. Draft 01 already added 43.5 and 40.0 in those two patches, so I reduced the broad haze to the requested exposure and concentrated the new detail near the lens. The pilot diameter grew 50% and the five amber apertures widened 45%. The poster remains legible.
5. **Standee.** Mesh intersection tests at full deployment found zero contacts between the cloth, slat, end caps or pull and the standee’s six pieces. The weighted foot spans y −0.380 to −0.220 m and z 0–0.0408 m. Across that foot’s width, the slat’s rear edge is at y −0.432 m and its underside at z 0.1644 m. The foot sits at least **52 mm behind** the slat and **124 mm below** its underside. Perspective exposes the foot under the right end. `pollscreen-standee-base02.jpg` points to the exposed edge. The original standee transform is preserved for the owner’s layout decision.
6. **Bottom bar.** A fine satin enamel edge follows the upper part of the existing weighted slat. The pull cord and knob retain their original size, position and travel.

Luma is display-referred Rec. 709 on 8-bit sRGB. Measurements use a rectified grid inside the cloth, a central patch and four patches 5% in from the corners. Unlit color uses the visible fabric above the moving hem. Beam figures compare matched camera crops of the same final pose with the shaft and dust enabled and disabled. For the mark check, an outlier is more than five luma below its 5 × 5 median in the face interior. Draft 01 and 02 use the same camera crop for that check.

Rebuild from the saved draft 01 with background Blender and `--python roxy3d/build_lobby_items02.py -- <temporary-directory>` on a fresh output destination. The builder derives the new scene, guards the 2 GiB disk floor before each render, and renders the two beam controls and separate unlit endpoint. The four draft 01 deliverables matched their original SHA-256 hashes. The next step is Claude’s independent review of panel 3 and the strip at room size.

## Draft 03

The projector now casts a narrow, warm cone from the optical pupil to the cloth's left edge. Its elliptical section widens toward the screen, with a soft edge across the lower Dogtober poster. I checked the fixed-camera still at 1280 and 960 wide. The cone can be followed from the lens at both sizes and the poster lettering stays visible through it.

| Beam centerline sample | Luma gain at 1280 | Luma gain at 960 |
| --- | ---: | ---: |
| Near lens, 14% of the way to the cloth | +35.0 | +37.9 |
| Midway, over the poster | +20.8 | +20.8 |
| Approaching the cloth, 91% | +9.3 | +9.3 |
| Last sample before the left edge, 95.5% | +6.4 | +6.4 |

Each value is the difference in mean 8-bit display luma between matched beam-on and beam-off crops of frame 16. Both renders keep the lens lit. The 960 samples use the same crops reduced to room scale. The central cloth inset measured 104.7 luma, compared with 107.0 in draft 02 using the same inset.

Dust fell from 26 grains to 13 and emission strength from 0.36 to 0.18. All 13 grains fit inside the cone. Reopening the scene confirmed the beam and dust switch on at frame 16, and all 9,224 other objects retain their transforms and assignments, including the camera and standee. The draft 02 scene matched its starting SHA-256.

The editable scene, room still and three-panel comparison are `lobby_items03.blend`, `lobby-items-draft03.png` and `pollscreen-compare03.jpg` in the live checkout's `roxy3d/lobby-items/`. The first two panels match the decoded draft 02 comparison pixel for pixel. Panel 3 is ready for Claude's room-size review.
