# Astra 60 · Three.js checklist fixes · 17 Dec 2026

**Ready for Claude's independent viewing.** [Checklist and live references](three/p59/checklist.md) · [15 clips with four frame links each](three/p60/index.md) · [Job 59 handoff](NOTES-59-threejs-checklist.md)

Local standby-3d on experimental/threejs-world, base f10b89b6e3bd8362b6004720a0e9f1e4cfd3a917. Uncommitted. Only cinema-3d.html, seven experimental shared/three-*.js files, the checklist, these notes and local QA evidence changed. No live page, material library, postprocessing, bake, PROGRESS, deployment, package, speed test or owner app work.

| Checklist | Same | Different | Missing |
|---|---:|---:|---:|
| Lobby A1–D8 | 16 | 20 | 3 |
| Auditorium H1–H7 | 1 | 6 | 0 |

These are behavior judgments. B8, B9 and C7 now match the sampled clocks and placements. The three missing lighting rows A2, A8 and B2 remain on hold for the owner's look feedback. Differences on other rows remain visible in the paired checklist.

## 1 · Cast and camera

- In cinema-3d.html and shared/three-crowd.js, moved the winter singularity and dance floor inward. The directed shot clears the canopy and glass over the stage, respecting the solid setting. The crew keeps its normal depth test against the room. Nearby bystanders and labels ease back around marks. The portal no longer cuts across the curb. [Ring](three/p60/frames/black-hole-2.png) · [Dancers](three/p60/frames/mirrorball-4.png)
- The winter Quickdraw cells were 74 × 23.68 stage pixels. Their wide transparent margins left very small faces. The tighter shot scales the actors around their feet and gives the fallen actor clearance. A trial spot was inside the snack counter and left a cue waiting. Interrupted that take and verified both new marks from both public entrances with guestRoute and the winter tree obstacles. [Face-off](three/p60/frames/quickdraw-2.png) · [Fall](three/p60/frames/quickdraw-3.png)
- In shared/three-model.js, the directed restroom shot looks down the aisle and follows the pair. Hearts rise above the partition. Reactions wait for the public doorway. The closed-stall interval still conceals the occupants. [Exit](three/p60/frames/restroom-gag-4.png)

## 2 · World cards

The shutter saves the identity, facing, animation phase and time for each tile in cast order. shared/three-events.js pairs the SVG drawing with its transforms and removes embedded HTML from the decoded art. shared/three-crowd.js samples the existing emote atlas at exposure time, protects those cells for the draw and defers repacking during the print. No cross-origin pixel reads. Compare the [directed print](three/progress/60-11-print.png) and [same print after an orbit](three/progress/60-12-orbit.png). Both faces hold. Physical scenery can cross the paper at oblique angles.

Bell rings, DINK/DONK, cat hearts, reactions and the conversion burst, rings, beam, sparks and banner use world anchors. The body samples animated scale, rotation, horizontal shake and opacity. The exact CSS filter sequence remains a visual difference. No eligible lobby wearer at either eligibility check. Do not infer conversion coverage from the panel's temporary costumes. Priority 6 still needs real eligible chat for the conversion, combo chain, rare arrivals and gifts. Shared-room votes and remote follows remain separate checks.

## 4 · Props and street

shared/three-scenery.js now clips each menu span against the trimmed art. The capture logged 11 placements per state across both states, 22 total. Winter register B stays closed and the existing holiday offsets and routes remain. The sampler saw indices 0–71 on both popcorn machines, the three menu animations, soda and the TICKETS letter. All three poster chases switched with idle. Each steam plume reached all 48 indices. The TV window reached all 14 frames. The sample included window changes, neon dips, the dog and watchers. This was a sample of the wall clock. [Winter room](three/progress/60-13-crowd.png)

shared/three-traffic.js resets pooled vehicle state and distinguishes sedan paints, taxi roof, bus signs and patrol panels and bar. Two sedan colors, a taxi and a bus appeared. Patrol dispatch, every signal and boarding combination and every street interaction remain unverified. [Taxi at the curb](three/p60/frames/marquee-photo-3.png)

## 5 · Auditorium and film

shared/three-aud-life.js inverts the seated pose for the face and glasses cut at the backrest. The vendor route uses the open cross aisle. The runner favors seats near an aisle. Neighbors dip, labels and speech leave room, and the camera follows the visible route and holds near the tunnel during the hidden wait. shared/three-aud-cards.js gives held crew tiles a small depth offset while retaining rail occlusion. The existing surround pass now receives the room dimmer.

The final seating sample reported 121 of 135 occupied with 199 waiting. shared/room.js reserves the front row for Yee wearers. This was a queued house with open reserved places. A literal 135/135 was not observed. [Room](three/progress/60-5-hall.png) · [Seat zoom](three/progress/60-6-seats.png) · [Vendor](three/p60/frames/aisle-vendor-3.png) · [Corridor](three/p60/frames/aisle-vendor-4.png) · [Runner](three/p60/frames/popcorn-run-3.png)

The [live reference](three/progress/59-30-film-live.png) shows green with the bridge disconnected. obs-bridge.js checks for an enabled color_key or chroma_key source filter and orders the film behind the auditorium for keying. In auditorium.html, film plus a reported key opens an alpha aperture and supplies the enlarged underlay quad. The live shot canvas uses exact green. The 3D film path opens alpha regardless of bridge state. The striped test background showed through [without a filter](three/progress/60-29-film-3d.png) and [with filter 10](three/progress/60-31-key-3d.png). This checks browser behavior and bridge code. The owner's actual OBS configuration and composite were not inspected.

## Verification and viewing

Real DGG messages, everyone=1, isolated server 18787, read-only relay 18788, own headless Edge 18789. Both event switches were off. Used Run event in the panel. Every selected cue reached finished with its matching request ID. Earlier takes and one corrected QA driver syntax error are excluded. No page errors or WebGL errors at the final check. The QA browser, server and relay exited and the listeners were clear. Weekly usage was 36% at the 01:49 check.

The local p60 index selects silent timestamped H.264 captures. Frames hold at 24 fps for playback. FFmpeg decoded each clip with error checking. All 60 extracted PNGs verified at 1920×1080. The comparison pairs reuse the Job 59 live side. Checked the seven modules with node --check, parsed all six inline scripts and ran git diff --check.

Claude arranges the second viewing. Watch the back line of dancers, the stall approach and separate exits, the print during orbit, the aisle rail at the handoff and the runner returning through dark heads. Dense labels and a dark emote can still make individual actions hard to follow.
