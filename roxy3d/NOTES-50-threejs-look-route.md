# Job 50 · Christmas lobby and flight · 16 Dec 2026

[Final lobby pair](three/p50/look-5.png) · [Flight video](three/p50/flight.webm) · [Decoded video samples](three/p50/movie-grid.png) · [Cut strip](three/p50/cut.png)

The page now flies from the lobby into a populated auditorium and back. The lobby is closer to the Cycles reference at stream size, with **30.191** mean RGB error after the five allowed rounds, down from job 49's 32.876. It still misses the auditorium's 5–7 range. Ready for Claude's independent visual review.

## Lobby

Both tables use absolute 8-bit RGB channel differences at 1920 × 1080. The columns give the three 640 × 360 tiles in each row from left to right. Approved 2× plates were reduced bilinearly. No registration adjustment, masking, exposure correction or filter. People, moving props, weather, speech and current film data vary with real chat, so small changes in the means are inconclusive. The full plate contains the fixtures absent from lit_bg. The pairs use full on the left and the page on the right.

| full | MAE | p99 | Top | Middle | Bottom |
|---|---:|---:|---|---|---|
| [look-1](three/p50/look-1.png) | 31.484 | 141 | 32.55 / 36.67 / 32.18 | 27.15 / 24.65 / 34.22 | 30.04 / 34.05 / 31.84 |
| [look-2](three/p50/look-2.png) | 30.791 | 148 | 32.16 / 36.91 / 33.76 | 27.88 / 25.57 / 33.38 | 29.33 / 30.65 / 27.48 |
| [look-3](three/p50/look-3.png) | 33.608 | 166 | 29.54 / 37.85 / 43.33 | 29.33 / 34.13 / 34.35 | 28.77 / 40.20 / 24.98 |
| [look-4](three/p50/look-4.png) | 30.765 | 149 | 29.26 / 37.63 / 34.62 | 27.40 / 26.44 / 33.10 | 28.80 / 33.97 / 25.66 |
| [look-5](three/p50/look-5.png) | 30.191 | 144 | 28.14 / 37.59 / 31.98 | 28.31 / 25.57 / 32.83 | 28.73 / 32.63 / 25.94 |

| lit_bg | MAE | p99 | Top | Middle | Bottom |
|---|---:|---:|---|---|---|
| [look-1](three/p50/look-1.png) | 37.434 | 174 | 35.39 / 38.45 / 32.06 | 30.18 / 47.74 / 35.73 | 32.47 / 50.65 / 34.24 |
| [look-2](three/p50/look-2.png) | 36.589 | 177 | 35.85 / 38.70 / 33.66 | 30.61 / 46.10 / 35.00 | 32.25 / 45.18 / 31.96 |
| [look-3](three/p50/look-3.png) | 37.967 | 180 | 33.35 / 40.90 / 43.25 | 31.60 / 45.89 / 36.15 | 31.76 / 49.54 / 29.25 |
| [look-4](three/p50/look-4.png) | 36.395 | 174 | 32.99 / 40.15 / 34.54 | 30.16 / 46.09 / 34.90 | 31.81 / 46.87 / 30.05 |
| [look-5](three/p50/look-5.png) | 36.209 | 172 | 31.79 / 40.23 / 31.91 | 30.57 / 47.01 / 34.67 | 31.75 / 47.63 / 30.33 |

1. Cut lobby bloom from .26 to .15 and reduced cool fill to separate the shop lights from the street. Warmed the glazing and restored the blue shutter.
2. Narrowed the pools of window light. Added variation in roof illumination, shadows and snow grain in model space to replace missing painted detail.
3. Added physical snow ridges to parapets and sign rails with warmer brick and skylights. Shadows were too strong, one ridge was misplaced and a chat bubble also affected this capture.
4. Corrected the sign rail heights, east and south snow and skylights. Softened the shadows and broke up the road reflection.
5. Added bus shelter snow, adjusted truss shade, night blue fill, red and gold light spill and road highlights. Kept AgX and full render resolution.

The roof and street now have more depth. The upper middle is still the worst full tile at 37.59. The sign backing looks open, snow has less fine variation and warm edge light, and glass, road reflections and the small holiday lights are weaker. Job 46 removed camera-specific paint and baked a static glossy response. I found no evidence of another broken light state or lost receiver links to justify a re-bake. No reference pixels are projected onto the room.

[Director at 2.09×](three/progress/50-6-director.png) · [Poll at 3.98×](three/progress/50-7-poll.png) · [Over the counter](three/progress/50-8-counter.png). Sign edges, poll text, menu prices and register details resolve. Emote detail is limited by the source sprites. The poll shows the real waiting layout, held open for capture by suppressing the draft refresh in the QA copy.

## Route 97b

Open `cinema-3d.html?everyone=1` on this worktree. The panel's **Fly** command starts the trip. The command handler was exercised locally without driving the owner's panel. Press it again after arrival for the return. `&fly=1` queues departure after one second and waits for room reveal. `DD_FLY_PLAY({reverse:true})` or the `flyback` command explicitly requests reverse. This applies to the default 3D page. The old plate test, standalone hall and P1 preview are separate.

- The first request loads A, B and outstanding hall maps while the lobby remains on screen. Both rooms and both flight roots stay resident. Maps share a URL cache. The page counted 2,992,104,284 bytes of room textures after loading, excluding geometry, atlases, render targets and driver overhead.
- The same page camera reads the 1,600 exported view and projection matrices and exposure values at 30 samples per second in either direction. A1100 switches to B1 in darkness. Only one root is visible. The hall holds the final camera. The lobby director stays wide under the route to prevent an arrival follow from changing the return framing.
- Job 46's motion table already incorporates the bus and car path transforms and the rolling wheel tracks. The page applies them along with door, curtain and visibility tracks. All five snow fields use the exported velocity, drift, wrap and landing heights. The live wall posters and LEDs remain visible. Lobby walkers keep their actual poses, depth testing and a near-lens fade. Flat names and speech are hidden during the trip.
- The hall uses show state from `/ctl/room-state` and actual seat IDs and emotes from `/ctl/room-roster?page=auditorium`. **128 occupied anchors** in the comparison run. A 1920 × 1080 texture on the screen cycles through upcoming film, loading and audience credits. This is a simplified pre-show. No full auditorium simulation, film capture or OBS cut. The lobby and route use different traffic and dressing, so those can change on departure and return.

| Frame | MAE | p99 | Top | Middle | Bottom |
|---|---:|---:|---|---|---|
| [A1](three/p50/A1.png) | 31.368 | 143 | 29.75 / 38.47 / 31.28 | 28.82 / 27.44 / 34.53 | 30.65 / 33.16 / 28.21 |
| [A550](three/p50/A550.png) | 31.647 | 149 | 39.13 / 30.82 / 12.22 | 47.28 / 42.20 / 18.33 | 42.49 / 29.87 / 22.47 |
| [A1000](three/p50/A1000.png) | 31.079 | 172 | 37.90 / 34.48 / 47.10 | 37.51 / 24.79 / 37.00 | 27.76 / 20.90 / 12.28 |
| [A1100](three/p50/A1100.png) | 0.001 | 0 | 0.00 / 0.00 / 0.00 | 0.00 / 0.00 / 0.00 | 0.00 / 0.00 / 0.00 |
| [B1](three/p50/B1.png) | 0.016 | 0 | 0.13 / 0.00 / 0.00 | 0.00 / 0.01 / 0.00 | 0.00 / 0.00 / 0.00 |
| [B250](three/p50/B250.png) | 17.085 | 152 | 2.25 / 3.52 / 23.34 | 15.97 / 32.17 / 23.07 | 22.44 / 17.18 / 13.83 |
| [B470](three/p50/B470.png) | 10.237 | 106 | 5.71 / 14.71 / 2.66 | 13.60 / 24.21 / 14.74 | 3.09 / 10.58 / 2.84 |
| [B500](three/p50/B500.png) | 9.845 | 106 | 6.32 / 14.00 / 2.47 | 13.54 / 22.90 / 12.79 | 3.45 / 10.29 / 2.85 |

Left sides are job 46's decoded Christmas video frames, top 1080 color lines only, at indices 0, 549, 999, 1099, 1100, 1349, 1569 and 1599. Right sides are exact camera samples on the running page. The video lacks the live emotes, current posters and projected pre-show. The page lacks shutter blur and has fainter snow, different street and door lighting, darker stairs and less wall glow. The source set's open edges are visible during the outside turn. The dark frames test only the switch. A1100 at −12 stops was black and B1 at −10.5 peaked at 1/255. [B500](three/progress/50-26-B500.png) to [parked hall](three/progress/50-27-seated.png) measured 0.431 MAE.

## Evidence and scope

The silent clip shows the full 53.3-second path in 26.67 seconds. Headless Edge captured 800 frames from the rendered canvas, including the live crowd, sampled at roughly every second route frame. WebCodecs encoded VP9 directly to WebM at 1920 × 1080, 30 fps. Verified duration, dimensions and 20 decoded samples. The camera follows the sampled timeline while chat continues on wall time. This is a look check only.

Numbered [progress pictures](three/progress/) 1–8 cover lobby passes and details, 9–18 the first flight, 19–28 the revised flight with live signs and posters. [29](three/progress/50-29-reverse.png) caught the unwanted director zoom on return. Pictures 30–38 are the final continuous trip using `?fly=1` on the actual page, including [entry](three/progress/50-32-entry.png), [arrival](three/progress/50-35-arrive.png) and the [corrected wide return](three/progress/50-38-home.png). The direct run received 218 real chat messages. One visible world root and GL error 0 at all nine checks. No page errors, console warnings or legacy flight/bridge requests in that run. The earlier exact-frame and video checks use an instrumented local copy with the same renderer. No fake chat.

Worktree `standby-3d`, `experimental/threejs-world` at `ed3f36bb`. Changes are in `cinema-3d.html` and `shared/three-{materials,post,powder,model,scenery,crowd,flight,preshow}.js`. Job 46 assets, live pages, OBS and PROGRESS untouched. No speed tests, commit, deployment or packaging. RunPod spend $0.00, no pods or volumes created. Test server, relay and headless Edge closed. Verified the recorded process IDs and ports 18784–18786 were clear.
