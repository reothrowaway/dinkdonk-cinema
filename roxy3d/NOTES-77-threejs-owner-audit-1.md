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
