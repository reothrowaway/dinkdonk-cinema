# Job 48 · Lobby world extras · 16 Dec 2026

[Director](../cinema-3d.html?everyone=1) · [Game camera](../cinema-3d.html?everyone=1&view=free) · [49 local progress pictures](three/progress/)

WASD or arrows move, Q/E descend and rise, Shift speeds up, left drag looks around, right drag or Shift-drag orbits, middle drag pans and the wheel dollies. Home or Escape returns to the director. Move again to resume the parked pose. Scripted flyTo, pan, orbit and lens blending remain available.

## Look check

[Wide](three/progress/48-41-walkers.png) · [Director 2.09×](three/progress/48-42-director.png) · [Poll 3.98×](three/progress/48-43-poll.png) · [Street](three/progress/48-44-street.png) · [Entrance](three/progress/48-45-entrance.png) · [Counter](three/progress/48-46-counter.png) · [Corridor](three/progress/48-47-corridor.png)

[Approach](three/progress/48-29-approach.png) → [Marquee](three/progress/48-30-marquee.png) → [Inside](three/progress/48-31-threshold.png) → [Arrival](three/progress/48-33-arrival.png)

- [38](three/progress/48-38-fade.png) exposed static snow blocking the fading roof. [49](three/progress/48-49-fade.png) shows the fix at 2.68×. Split the canopy snow indices from city snow. The marquee, channel, cap and glass start transparent. The director drove opacity to 0.26 with depth writes off.
- Removed screen and traffic layers 2 and 3. Fixtures, [LEDs and posters](three/progress/48-27-doors.png), both board lines, TV, menus, street patches, WC lamp and [poll](three/progress/48-28-free-poll.png) use world planes. Shifted the poll case and cloth together 0.19 along u and v with matching rise to clear the nutcracker. Snow particles follow the weather weights. Verified deluge and off.
- [Mirrorball](three/progress/48-14-event.png) · [Sedan](three/progress/48-23-traffic.png) · [Train](three/progress/48-25-train.png) · [Santa](three/progress/48-26-rooftop.png) · [Bus braking](three/progress/48-34-bus.png) · [Gifts](three/progress/48-35-gifts.png) · [Reaction](three/progress/48-36-reaction.png). Page traffic drives steering direction, rolling axles, bus doors and emissive lamps. Sedans and taxis share one body.
- Cards use biased foot depth, a 32-sample-per-unit height grid and tilt at steep angles. Reuse vectors, vertex storage and queries. Names wait for visibility and refresh on changes. DGG originals use 192 px cells with the shared frame clock. Small originals still soften up close. Animated holiday figures and SVG props remain textured cards. The unbaked model has flat lighting and exposed set edges.

## Handoff

Keep the new **ignored** files beside the P1 GLB. [extras.glb](three/lobby/extras.glb) contains the Christmas production_A bus and sedan in rig coordinates and both doors30b nutcrackers. [poll-logo.png](three/lobby/poll-logo.png) is the existing [poll logo](https://cdn.dinkdonk.mov/images/DinkDonk.png) mirrored byte-for-byte because the CDN blocks canvas reads. The SHA-256 values follow in the same order.

```
749bbba20853488c5b7c51245df0e6cdb7b03c963bb22ce7f69647fa94330589  extras.glb
8b098e01834d38b59bbca440e51e83742f463aecff84182046aef8714b5fa7d1  poll-logo.png
```

[Materials](../shared/three-materials.js) read job 46’s linear square-root encoding, channel scales, prints, alpha and fade extras. The original P1 export uses a separate material/node index table and one aggregate warning for 928 emissive preview meshes. Recheck the poll mount and walkable flags when replacing it. Verified all 11 loader and Basis files against three 0.187.0 from npm, archive integrity `sha512-Qiu7R+Cmh8CstZsY1uJOSWnVlfo7ZtNLV7mF8Jltk3LB3AtDu9cRZlcnRKkAk8Y4z6KKw35z7Y7Urd7jWY8etA==`.

[Captures](three/p48/check.mjs) and [root checks](three/p48/smoke.json) used headless Edge and real DGG chat on 18784–18786. Final checks had no page or GL errors. Verified controls, resume, lens blend, context recovery and fallback, 2560×1440 backing, square-root shader compilation, explicit sRGB, anisotropy and per-mesh fallback for missing UV2 on a shared material and missing lightmap. The poll was between votes. Populated poll states, every event costume and actual EXR/HDR/KTX2 or finished bake playback remain unverified.

Local QA only. No timing, bakes, live edits, PROGRESS change, commit or shipping. Test processes stopped.
