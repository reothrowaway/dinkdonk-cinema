# Job 47 · Full 3D lobby · 16 Dec 2026

Decision 10 on `experimental/threejs-world`. Open [the QA page](../cinema-3d.html?everyone=1) for the model, [free view](../cinema-3d.html?everyone=1&view=free) for mouse controls or [plate comparison](../cinema-3d.html?everyone=1&plate=1) for job 44. Only the comparison uses the projected plate.

## Pictures

[Side by side at wide](three/p47/compare.html) · [Live](three/progress/47-18-live.png) · [Model](three/progress/47-35-walkers.png) · [Director 2.09×](three/progress/47-36-director.png) · [Poll 3.98×](three/progress/47-37-poll.png)

[Street](three/progress/47-42-street-wide.png) · [Counter](three/progress/47-39-counter.png) · [Corridor](three/progress/47-40-corridor.png) · [Opening screen 1](three/progress/47-41-door.png) · [From the tree](three/progress/47-44-entrance.png)

The camera matches the wide footprint, street, counters, door line and tree. The unbaked model has gray roofs, weaker neon, flat tile and carpet, and lacks warm pools of light, reflections, contact shadows, some artwork and holiday dressing. The exposed edges of the set are visible from the street. Close emotes and vehicle cards show their original resolution and angle. Separate real-chat visits have different traffic and crowds.

The [local progress folder](three/progress/) contains 1920×1080 pictures in order. 1–5 show the first model and lens moves. 6–11 exposed flat walkers, corrected in 12–17. 18–19 compare live and job 44. 20–31 cover visibility and vehicle corrections. 32–34 cover free input and the door fix. Use 35 onward for review. Keep chat captures local.

## Implementation

- [Model and camera](../shared/three-model.js) load job 44’s meshopt GLB and camera. The director keeps the original springs and targets. Its stage center maps through inverse P to the floor in glTF coordinates (u, height, v). The camera translates and narrows its orthographic frustum. Every shot renders at stage scale × device pixel ratio.
- Drag to orbit, Shift-drag or right-drag to pan and wheel to zoom. `window.__threeRoom.controls` exposes `snapshot()`, `orbit(yaw,pitch)` in radians, `pan(x,y)` in stage pixels, `zoom(factor)`, `flyTo({position,target,perspective,fov},ms)` and `resume()`. Use XYZ arrays and vertical FOV in degrees or a world-space frame height. Perspective from 0 to 1 blends the lens with constant framing at the focus plane. Resume returns to the running director.
- Job 46 handoff assumption for the replacement lobby GLB in `three/lobby/` is embedded glTF base color and emissive maps, or scene extras `materials[materialName]` with `baseColor`, `emissive` and `lightMap` paths relative to that folder. Material extras also work. Color maps use sRGB UV1, lightmaps linear UV2. Scene extras `baked` set to true disables the temporary diffuse lights and P1 door mesh repair. The current export has no baked UVs. Verify that contract against the delivered assets.
- [Crowd](../shared/three-crowd.js) and [scenery](../shared/three-scenery.js) reuse the page simulation and shared emote decoder. Upright cards render into the same WebGL2 depth buffer as the room. No painter masks. Keep animated frames, tint and sleep variants, poses, Santa hats, carried items, raised staff, jannies, cat, vehicles and ground shadows. Translucent cards sort back to front. HTML names and bubbles project from the body, using the last completed visibility query. The named door leaves follow existing shot clocks. P1’s separate upholstery and hardware indices move with the doors.
- Job 48 still owns the screen-space marquee text, LEDs, TV picture, poll picture and cloth, posters, events, seasonal actors, snow and reactions. These stay at the registered camera and are suppressed when detached. Restore those surfaces in world space, including marquee chases, active prop lights, sky effects and missing dressing. Vehicles are still cards, with visible distortion up close. The current walkable surface uses the lobby floor and raised staff offsets. It does not sample snowbanks or stairs.

## Checks

Headless Edge on 18784–18786 with `everyone=1` and a separate real DGG relay. [Capture driver](three/p47/check.mjs) used local copies to expose the director, hold the poll against draft refresh and invoke a normal door opening. Screen 1 reached 1.43 radians and returned to zero. The [root page checks](three/p47/smoke.json) verified mouse input, lens blend, director resume, 2560×1440 backing, no plate or depth-mask requests and no console or WebGL errors in normal views. Persistent context loss, disabled GL, shader failure and failed context creation fell back with the query intact. A restored context reloads the QA page to rebuild both renderers.

No speed, load or OBS tests. No bakes, live changes, commit or PROGRESS edit. Panel commands and event variants were retained but not exhaustively exercised. The route and auditorium remain separate work.
