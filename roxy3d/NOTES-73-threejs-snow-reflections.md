# Job 73 · Snow folds, wet paving and moving spill · 17 Dec 2026

[Final comparison](three/p73/eye-8.png) · [Wide](three/progress/73-8-selected.png) · [Director at 2×](three/progress/73-10-director.png) · [Chase phases](three/progress/73-9-chase.png) · [Real chat](three/progress/73-11-real-chat.png)

I picked pass 8 by eye. The warm crowns now sit above blue-lavender folds, and the light below the entrance breaks into two amber pools with small reflected glints. The original still has more irregular cornice edges, finer folds across the center of the canopy and softer grout. A couple of tiny fir tips still break through the cornice. The street stays cold.

## Visual decisions

Each sheet places the old still at left and the 3D lobby at right. The top row is the 1920 × 1080 wide view. The bottom row is the same 2× director view centered on (1060, 689). The reference uses the corresponding crop from `out10x9/full@2x.png`. I kept `night=clear`, paused the chase at phase zero for the comparisons, and inspected the moving chase separately. The color difference outdoors is intentional.

| Pass | What I saw | Center MAE |
| --- | --- | ---: |
| [0 · Job 72](three/p73/eye-0.png) | Reused the selected job 72 captures. The roof looked evenly dusted at wide and lacked the deeper lavender pockets at 2×. The entrance was one broad peach strip. | 15.55 |
| [1 · Displaced drifts](three/p73/eye-1.png) | The silhouette filled out. The small ripples were too busy up close and the cornice had dark scallops. | 16.07 |
| [2 · Softer folds](three/p73/eye-2.png) | Fewer furrows, lower scallops, warmer lip. The front half of the canopy lost too much light. | 16.34 |
| [3 · Warm ridges](three/p73/eye-3.png) | The light caught the broad folds and separated them at wide. The close view needed a warmer top edge. | 15.69 |
| [4 · Wet slabs](three/p73/eye-4.png) | Distinct streaks appeared beneath the bay. They were too regular, especially at left, and the two doorway pools merged. | 15.79 |
| [5 · Broken reflections](three/p73/eye-5.png) | The two pools read separately. The side streaks looked wavy like wood grain. | 15.78 |
| [6 · Moving spill](three/p73/eye-6.png) | Narrower, dimmer streaks let the door reflections lead. Warm light moves across the powder without lifting the whole room. | 15.77 |
| [7 · Slab mask and glints](three/p73/eye-7.png) | More definition between the bulb reflections and the warm doorway. Too many pinpoints at 2×. | 15.84 |
| [8 · Selected](three/p73/eye-8.png) | Fewer pinpoints, a warmer doorway, and wider highlights over the snow in the director view. | 15.84 |

I used the central 640 × 360 mean absolute RGB error as a guard. It rose by 0.29 on a 0–255 scale. The counter crop moved from 20.68 to 20.67. Real chat and some scene details vary between captures.

## Implementation and checks

- The canopy now has seven overlapping, wind-shaped mounds. The cross sections turn under the rim. Separate drifts warp the long and return cornices. The mesh went from 15,575 to 34,191 vertices across three strips. I checked finite positions and UVs, index bounds and exact buffer length. The 1,083,204-byte mesh and the 206,034-byte light map are a pair.
- I ran three local snow bakes in sequence using Blender 5.2.3 Cycles, OptiX on the RTX 3050, 48 samples, 1024 × 512. The black world and isolated lamp rig keep the warm return separate from the cold sky. The final linear sheet was finite and nonblack. OptiX could not open its disk cache, but the GPU completed each bake. No cloud job.
- The paving shader projects the view onto the bay and the two rows of marquee lamps. It stretches highlights across the stone, breaks them up with surface variation and darkens the wet base. It uses the existing slab material, depth and per-group bulb values. No additional scene draw, reflection target or alpha write. This approximates the fixed sources. It does not reflect passing people or traffic.
- All four phase values together average 0.675 at every step. A flat average would leave the bake frozen. I used two overlapping local averages with weights 1, 2, 1, blended along the facade. Their gains range from 0.909 to 1.091, one quarter-cycle apart. They scale the existing entrance and powder bakes, halo strength, reflected streaks and brass return. The distant roof, room lamps and sky grade stay independent.
- QA used real chat with `everyone=1` on isolated ports 18780–18782. The first test inherited a saved auditorium state, so I reset that test server to the lobby and repeated the capture. In staging I fixed a missing fragment projection value and a variable collision with the searchlight functions. The harness suppressed the previously recorded ANGLE `f_decodeMap` warning. No performance tests.
- I checked 0, 500, 1000 and 1500 ms on the existing clock. Across those frames the left and right canopy samples varied by 1.87 and 1.90 levels respectively in mean RGB, peaking at 0 and 500 ms. A paving sample varied by 3.44 levels. A distant roof sample stayed fixed. These were local samples on a 0-255 scale.
- The installed cinema-3d page showed 40 people in the lobby with clear night selected. After a cut to the auditorium in film mode, the screen center read RGBA (0, 0, 0, 0) and an outside pixel read (3, 4, 6, 255). The return cut showed 40 people again. WebGL reported zero errors at all three checks. Test services and headless Edge exited. No test ports remained open.

## Handoff

The checkout is `standby-3d` on `experimental/threejs-world`, starting at `b1da6450`. I checked the staged copies, saved originals to `three/p73/before/`, then installed `shared/three-lights.js` and `shared/three-winter.js`. Both pass `node --check` and the installed copies match the tested files. The two new runtime assets are **Git-ignored** under `roxy3d/three/p73/`. Include `rolls.bin` and `wrap.png` together in any later promotion. Keep the existing `p72/lenses.json` and `p72/practicals.png`. The old snow pair is untouched. Local bake sources are `three/p73/bake.py` and `three/p73/snow.py`.

No live page, package, deployment, commit or PROGRESS change.
