# Astra 64 · Black Hole return · 17 Dec 2026

[Watch Black Hole](three/p64/clips/black-hole.mp4) · [Review all four stills](three/p64/index.md) · [Inspect the landing](three/p64/frames/black-hole-4.png)

## Follow-up after dc40cb9d

Claude flagged the regular rows in the first recording. Rechecked `lobby.html` and the shared director. The live cue uses moving walker positions as destinations and staggers releases from the claw. For the requested 3D scatter, the page keeps the live release order and samples free carpet around the portal once per show. It checks distances in camera space, including the corners of square emotes. Each guest has its own flight duration, arc height and rotation. The landing stays fixed while the rest of the cast arrives.

## Changes

- Checked the unchanged live lobby on the isolated server and traced its shared event director in `concepts/cinema-mods/lobby-events.js`. It staggers returns from the claw, grows the guests at the prize chute and sends them toward their moving walkers. In 3D the earlier correction projected many of these paths onto the same two lines.
- `cinema-3d.html` now sends each returning guest along an arc as soon as the shared cue starts its growth. Each gets one reserved position on the open carpet. The camera follows the release, pushes in on the smaller figures and pulls back before the underlying walks resume on screen. Speech avoids the group. Actual paths, queue positions, the shared clock, incoming chat and reduced motion stay intact.
- `shared/three-crowd.js` draws each returning body at opacity 1 with its original cutout. Nearby passersby move aside in the directed view. If the live pose disappears before release, a swallowed walker stays hidden. A real room departure still removes the actor.
- The three cited texts all use `floatText`. In the 3D room these captions stay opaque for 1.15 seconds, then leave the drawing list and release their textures. Speech, hearts, tickets and bursts keep their own timing.

## Checks

- Used **Run event** with Auto off and `everyone=1` on an isolated server, read-only DGG relay and headless Edge on 18787–18789. The selected take received 101 real messages. The cue advanced from playing to finished. No browser warnings or errors in this take, WebGL error code 0.
- All 45 cast members returned and settled on 45 distinct positions over 3.01 seconds. They had 45 different x coordinates, y coordinates and flight timing offsets. Across 166 sampled return frames, the opacity multiplier stayed at 1. Settled emote rectangles never intersected and had at least 7.87 pixels between them. The closest feet were 1.039 tiles from the ropes, 4.65 from the claw, 0.39 from the box office and 0.28 from the snack counter. These checks cover landing points and settled bodies. They exclude accessories and crossing flight paths.
- Tested 3,160 randomized layouts covering 2–80 performers with winter on and off. Checked 129,560 landing points against fixture footprints and 3,412,800 pairs for spacing. The original job's caption checks passed for all three texts. No further caption changes in the follow-up.
- Replaced the local review clip and all four PNGs. FFmpeg decoded the 19.75 s silent H.264 recording without errors. Verified four 1920 × 1080 frames at 4.19, 8.91, 14.50 and 16.19 seconds. The ignored files contain unfiltered chat and stay local. Independent visual review is pending.
- Checked all six inline scripts and the crowd module. The QA processes exited and all three listeners were clear. Weekly usage was 40% at 03:10.

Follow-up on `experimental/threejs-world` at base `dc40cb9d` changes only `cinema-3d.html`, these notes and local QA files. No live-page, look, bake or PROGRESS edits, speed tests or commit.
