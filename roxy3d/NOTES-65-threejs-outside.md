# Job 65 · Night outside and moving lights · 17 Dec 2026

The experimental three.js lobby defaults to **clear**. Use `cinema-3d.html?everyone=1&night=subtle`, `&night=clear` or `&night=strong`. Clear leaves enough detail to read the snowbanks, shelter and roof edges. Strong loses some of that detail in the shadows.

[Wide](three/p65/night-wide.png) · [Street](three/p65/night-street.png) · [Roof](three/p65/night-roof.png) · [Real chat](three/progress/65-1-chat.png)

Each comparison has three 1920 × 1080 frames in the same order, subtle, clear and strong. The [wide](three/progress/65-2-clear-wide.png), [street](three/progress/65-3-clear-street.png) and [roof](three/progress/65-4-clear-roof.png) singles show clear. The paired pictures show [windows and dips](three/progress/65-5-shop.png), [roof lamps and bell](three/progress/65-6-roof-lights.png) and [poster and prop lights](three/progress/65-7-room-lights.png).

## What changed

- `shared/three-lights.js` defines the winter lobby's circuits and zones. `three-model.js` mounts them, `three-materials.js` binds them by mesh group and world position, and `three-post.js` colors the distant sky. The grade acts on reflected light before HDR glare and the AgX display transform. The entrance includes the entire illuminated marquee, its snow cap and the sheltered paving. The sidewalk falls away beyond the drip line. Emission stays separate, with warm pools at the display, lamp and doors.
- `three-scenery.js` connects the existing page records and skips the old window, neon and poster light patches for the linked model. No plate or movie is projected onto the geometry. The same room still supplies the TV picture, signs, street activity and real chat.
- The winter loop uses the 24 fps manifest and the 48-frame cycle from `three/src/winter_render26.py`, repeated three times in six seconds. The roof bell alternates every 12 frames. Both marquee runs follow the four quarter-cycle cosine groups. The two depth-tested beams use the page's 13 and 16 second alternating sweeps with the second five seconds ahead. The old B95 lamps were buried under the winter parapet. I lifted both rigs and their beams by 1.38 model units.
- The page supplies both 950 ms stepped neon dips, six 1.8 s window transitions, jukebox dance beats, TV levels, and the claw's idle, playing and win switches. Each poster uses the live 72-frame, 12 fps chase clock and the original 56-socket order from `build_pass9.py` and `props_pass9.py`. Idle keeps the original bake.

## Interior check

Mean absolute error in 8-bit RGB against `out10x9/full@2x.png` reduced to 1920 × 1080 using the job 50 scoring code. The comparison uses a fixed phase-zero model draw before people, labels, traffic and weather. The control disables the exterior material grade on the same model. Job 63 is the saved `p63/static-5.png` baseline. Bounds are left, top, right, bottom with the upper limits excluded.

| Region | Job 63 | Control | Subtle | Clear | Strong |
|---|---:|---:|---:|---:|---:|
| Center 640,360–1280,720 | 14.4478 | 14.4478 | 14.4472 | 14.4470 | 14.4469 |
| Inner lobby 687,363–1233,648 | 12.6649 | 12.6650 | 12.6648 | 12.6647 | 12.6646 |
| Counter 1035,587–1368,784 | 21.0344 | 21.0344 | 21.0344 | 21.0344 | 21.0344 |
| Entrance 801,851–986,900 | 15.2754 | 15.2754 | 15.2754 | 15.2754 | 15.2754 |

Clear changes center pixels by 0.0022 RGB on average relative to the control. Mean roof RGB at 1470,0–1800,102 falls from 86,99,152 to 19,36,68. Street RGB at 315,810–645,919 falls from 81,74,72 to 35,37,42. See [measurements](three/p65/scores.json). The exterior deliberately departs from the old plate.

## Verification and limits

Headless Edge on isolated ports 18780–18782 with real chat and `everyone=1`. The comparison harness holds light states for matched pictures. It also checks switched windows, both dip states, the three poster runs and prop changes in the model buffer. The unmodified page with installed modules and no night parameter selected clear. It showed 55 people and received 26 real messages during the check. Sampled both bell poses, 19 marquee levels, all four claw steps, 16 TV levels, both levels of each jukebox tube and 18 distinct poster readings. No console or WebGL errors on the final runs. The test PIDs exited and the ports cleared.

This is a page-side approximation of changing illumination using the existing linked bake. Indirect lighting and reflections do not retrace on every switch. The close roof angle also reveals the edges of the existing distant skyline geometry. No bake, paid render or speed test. Automatic review denied reading archived bounds outside the checkout. The fixture measurements came from local `three/p52/final.json`, the model and the original scripts.

Work remains uncommitted on `experimental/threejs-world`. The four replaced module backups are in `three/p65/before/`. No edits to either job 64 file, live pages or PROGRESS.
