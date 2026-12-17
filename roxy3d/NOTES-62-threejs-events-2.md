# Astra 62 · Three.js event fixes · 17 Dec 2026

[Five clips and 20 stills for independent review](three/p62/index.md) · [Previous set](three/p61/index.md) · [Brief](ASTRA-62-threejs-event-fixes-2.md)

## Changes

- **Crowd and speech.** Walkers beside the cast keep the source sprite's alpha. The old 68% opacity multiplier now reduces RGB by up to 32% instead. The cast is exempt. Square photo artwork retains its original silhouette. Ordinary entrances, doors, exits and intentional animation remain. During events in both rooms, speech comes in over 60 ms and leaves over 65 ms, down from 250 and 400 ms. Ended speech is still removed immediately. Close shots scale ticket stubs down by up to 22%.
- **Black Hole.** The shared clock, shrinking spiral and claw release stay intact. The returning cast keeps foreground priority until the end. Projected landings avoid both sides and both ends of the queue, then ease back to the real positions. No queue slot changes. The selected take had 40 cast members. Some arrive together and can still cover each other.
- **YEE vs PEPE and Quickdraw.** Treat both marks and the space between them as one lane. Nearby guests yield to the outside of the pair. Quickdraw uses the carpet behind the queue at (4.95, 5.80) and (6.90, 5.32). Natural pairs now walk to the marks too, subject to the existing free-walker checks. The recorded manual events used the normal panel casting rules. Automatic matching was not exercised.
- **Mirrorball.** Chosen as the fifth recording to check the background crowd with 11 dancers and several rectangular photo emotes.
- **Beach Ball.** Hold 2.65× through the live ball's flight. Follow the existing arc, show the 46 px palm and wider arm over the seat backs and exaggerate the hitter's lift and tilt. Reduced motion keeps the camera still. The camera reached 2.5× after 0.594 s and stayed at or above 2.518× for all remaining samples through the exit. See `three/p62/take-tracking.json`, sampled every 100 ms.
- **Phone Check.** The manual cue can wait for an usher before the event clock starts. Follow the approach at 1.9× during that wait and blend into the existing row shot. An intermediate test timed out because the shared start check required a wide shot after the camera had already pushed in. The 3D controller now remembers when the waiting cue acquired the wide view. In the final test the camera passed 1.8× in 1.60 s, held 1.9× by the end of the 6.7 s wait and stayed between 1.9× and 3.2× through the finished cue. This optional check is separate from the five review clips.

## Verification

The isolated server, read-only DGG relay and headless Edge used 18787–18789 with `everyone=1`. Both automatic switches were off. Used **Run event** in the control panel with real chat. The auditorium had 121 of 135 seats occupied at the seating check. All five selected cue IDs progressed from playing to finished. No browser errors or warnings were logged and the WebGL checks returned zero.

- Verified both Quickdraw paths with the existing guest router. Checked the Black Hole landing calculation against the two queue footprints in the out10t manifest over 271,502 sampled positions and return sides. The minimum floor clearance was 1.045 tiles. This measures the landing point, not the outer edge of every sprite.
- Zero speech-box intersections in the selected lobby takes over 2,107 directed layout frames, and zero in 168 Beach Ball samples with 108 visible rectangles. Ordinary static speech outside directed shots can overlap. Aisle Vendor shares the shorter fade but was outside the requested recording set.
- FFmpeg decoded all five silent H.264 clips with error checking. The timestamped captures play at 24 fps and total 111.37 seconds. Verified all 20 extracted PNGs at 1920 × 1080 with the matching p61 names and four ordered times per clip. The local review folder contains unfiltered chat and stays ignored.
- Checked all six inline scripts, both edited JS modules and `git diff --check`. The QA processes exited and all three listeners were clear. Weekly use was 38% at 02:37.

Work remains local on `experimental/threejs-world` at base `2952a3e9`. Edited `cinema-3d.html`, `shared/three-crowd.js` and `shared/three-aud-life.js`. No live-page, look, bake or PROGRESS changes, speed tests or commit. Independent review is pending.
