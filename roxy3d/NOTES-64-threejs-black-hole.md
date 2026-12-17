# Astra 64 · Black Hole return · 17 Dec 2026

[Watch Black Hole](three/p64/clips/black-hole.mp4) · [Review all four stills](three/p64/index.md) · [Inspect the landing](three/p64/frames/black-hole-4.png)

## Changes

- Checked the unchanged live lobby on the isolated server and traced its shared event director in `concepts/cinema-mods/lobby-events.js`. It staggers returns from the claw, grows the guests at the prize chute and sends them toward their moving walkers. In 3D the earlier correction projected many of these paths onto the same two lines.
- `cinema-3d.html` now sends each returning guest along an arc as soon as the shared cue starts its growth. Each gets one reserved position on the open carpet. Rows fit the cast in screen space, allowing for wide faces. The camera follows the release, pushes in on the smaller figures and pulls back before the underlying walks resume on screen. Speech avoids the group. Actual paths, queue positions, the shared clock, incoming chat and reduced motion stay intact.
- `shared/three-crowd.js` draws each returning body at opacity 1 with its original cutout. Nearby passersby move aside in the directed view. If the live pose disappears before release, a swallowed walker stays hidden. A real room departure still removes the actor.
- The three cited texts all use `floatText`. In the 3D room these captions stay opaque for 1.15 seconds, then leave the drawing list and release their textures. Speech, hearts, tickets and bursts keep their own timing.

## Checks

- Ran the panel's **Run event** with Auto off and `everyone=1` on an isolated server, a read-only DGG relay and headless Edge on 18787–18789. The live lobby reference and 3D runs used separate real crowds. Discarded a diagnostic page load where Edge blocked the relay. The selected take received 120 real messages during the test, finished the same cue ID, logged no browser errors or warnings and returned WebGL error code 0.
- The selected take began with 40 cast members. Two left the room before returning. All 38 who returned reached 38 distinct marks, with up to 37 present at once. Across 86 sampled return frames, the body opacity multiplier stayed at 1. Settled emote rectangles never intersected. The minimum gap was 10.7 screen pixels. Feet stayed at least 1.05 tiles from the queue footprints and 5.30 tiles from the claw. Measurements cover settled bodies, excluding accessories and airborne paths. The large figures along the edges of still 4 are ordinary bystanders. The repeat in the populated room had 33 returns and 33 separate landings.
- Exercised the layout for 2–80 performers, checking 3,239 marks and 85,320 pairs. Exercised the actual caption producer and renderer with “there you are!”, “OOOH!” and “BREAKING NEWS” in isolation. All three stayed opaque until expiry, with zero remaining quads or textures at expiry. Early cancellation also cleared. Only Black Hole was re-recorded for review.
- FFmpeg decoded the 20.08 s silent H.264 recording without errors. Verified four 1920 × 1080 PNGs at 4.58, 8.41, 15.54 and 17.78 seconds. The ignored review files contain unfiltered chat and stay local. Independent visual review is pending.
- Checked all six inline scripts, the crowd module and `git diff --check`. The QA processes exited and all three listeners were clear. Weekly usage was 39% at 03:01.

Local only on `experimental/threejs-world` at base `81110f62`. No live-page, look, bake or PROGRESS edits, speed tests or commit.
