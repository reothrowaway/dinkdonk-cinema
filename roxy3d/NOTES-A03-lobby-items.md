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
