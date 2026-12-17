# Job 53 · Christmas lobby names and speech · 16 Dec 2026

[Wide pair](three/progress/53-15-wide-pair.png) · [Director pair](three/progress/53-16-director-pair.png) · [Free camera](three/progress/53-12-free-direct.png) · [Flight entrance](three/progress/53-9-entry.png)

The pairs put the live Christmas GL lobby on the left and the experimental model on the right, with both 1920 × 1080 screenshots at native size. The pages used the same real DGG relay and test room at different times. Different walkers, lines, vehicles and weather appear. Keep the captures local.

| Framing | Live | Three.js | What I saw |
| --- | --- | --- | --- |
| Wide | [1](three/progress/53-1-live-wide.png) | [2](three/progress/53-2-three-wide.png) | Same text weight, 15 px translucent box, shadow and 7 px gap below the foot. The model had 55 guests versus 33 in the reference. Four visible speech bubbles in the reference and three on the model. |
| Director near (1050, 610) | [3](three/progress/53-3-live-director.png) | [4](three/progress/53-4-three-director.png) | Live zoom 2.0867× and model zoom 2.0868×. The projected tag scale was 2.0868×. Speech stayed screen-sized, with five visible in live and four in 3D. Inline emotes were visible in both. |

## Changes

- `shared/three-crowd.js` draws a screen-aligned label in the walker's own draw order. The 2× raster matches `shared/gl-lobby2.js`, including 500 14px Roboto with Helvetica and sans-serif fallbacks, measured width + 8, dark rounded box, shadow, user ink, rainbow, gold and purple. The old 3D page cloned the DOM fallback. Testing each label pixel against the room buried the text in the floor. The final code checks both torso and foot at the anchor before drawing the whole tag. A nearer walker can still cover it.
- `cinema-3d.html` scales the overlap margins with zoom and waits for the GL font metrics. Names retain the live 0.4 s fade, followed chatter first, jannies and always-named actors next, then recency with the live four-second advantage for an already shown name in Always. Speaking hides the floor name. The live code keeps follow and janny exceptions even in Off. No separate Kick name styling was present in the reference path.
- The active camera now governs both admission and placement of speech. The last completed torso probe is enough even with feet behind the counter. Flight no longer disables probes or hides the speech layer. The layer dims with the flight exposure. In the second part only incoming messages matched to actual occupied seats feed the existing speech queue, with anchors refreshed from the roster. No changes to the standalone auditorium or the route.
- The live bubble CSS, token renderer, default eight, 5.5 seconds of visible time, static placement, leash chips and tethers, stack springs and keep-outs remain. The director uses the live rectangles. Free and moving views project sign, tree and action bounds into the camera. The projected rectangles approximate the silhouettes at oblique angles. Static still permits overlap. Hidden speakers and empty views show no speech. A fast camera cut can briefly suppress a tag or bubble until the depth query catches up. Perspective retains a 1.65× tag ceiling. The full model's ground heights, depth occlusion and foreground order differ from the live masks, so which labels are visible can differ.

## Verification

Headless Edge, `?everyone=1`, real DGG chat on 18785, isolated server on 18786, browser helpers on 18787–18789. Camera and settings checks used temporary copies with a readout. Page filters were off. [Direct free view](three/progress/53-12-free-direct.png) and [return to wide](three/progress/53-14-direct-wide.png) used the actual uninstrumented experimental page, with two and five visible bubbles respectively.

- [Free with leash](three/progress/53-5-free.png) · [Leash](three/progress/53-6-leash.png) · [Stack](three/progress/53-7-stack.png). Checked the six computed bubble styles, two-bubble cap and all three Names settings. Off showed zero ordinary tags and one when following a real guest. Recent admitted an eligible arrival. Compared the raster code, name rank, speech creation and bubble CSS against the live sources. A rainbow user was present. Janny and gold/purple paths were checked in source only. No simultaneous special-role collision or active incident was staged.
- [Departure](three/progress/53-8-lobby-flight.png) · [A550](three/progress/53-9-entry.png) · [B455](three/progress/53-10-hall-flight.png) · [B500](three/progress/53-11-arrival.png) · [Back in lobby](three/progress/53-13-return.png). Seven, five, one, one and three visible bubbles at the checks. The dark A1100 cut reduced layer opacity to 0.000244. The flight used selected camera samples, including 119 occupied seat anchors. No continuous playback claim.
- Final runs had no page, console or WebGL errors and no fallback. Node syntax checks and Git whitespace checks passed. Test processes stopped and all five ports were clear. Weekly usage 29%.

Local handoff in `standby-3d`, `experimental/threejs-world` at `6faf2c6b89afa0260e9555346293efd891538136`. Only the two experimental files above and this note are intended for source control. No speed tests, job 52 edits, live changes, PROGRESS edit, commit or shipping.

