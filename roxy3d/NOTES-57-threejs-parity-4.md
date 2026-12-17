# Job 57 · Christmas lobby parity, pass 4 · 17 Dec 2026

**Selected pass 4.** Global mean absolute RGB error fell from 23.762 to **22.600**, down 4.9%. The 99th percentile fell from 148 to 141. All three top tiles improved, especially the middle one. The target near 12 remains unmet. Five changes scored. The fifth did not improve the doorway and was left out.

[Selected comparison](three/p57/score-4.png) · [Roofs at 1×](three/p57/roof-4.png) · [Installed wide](three/progress/57-6-look.png) · [Editable geometry](three/p57/lobby-57.blend) · [Viewer GLB](three/p57/lobby.glb)

I worked in `standby-3d` on `experimental/threejs-world` at `42e0b549`. The two experimental files are `shared/three-materials.js` and `shared/three-model.js`. The lobby loads the local p57 asset. The auditorium path, postprocessing, live pages, camera, actors and labels stayed unchanged. No speed test, live promotion, commit or PROGRESS edit.

## Why the roofs differ

- I opened the [approved source](three/p57/xmas_doors30b.json), [Job 51 roof master](three/p57/winter-final.json) and [Job 56 selection](three/p57/lobby-56.json) in headless Blender 5.2.3 and set the lighting circuit to phase zero. The world is identical in all three, with RGB 0.095 / 0.12 / 0.24 at strength 0.004. The broad moon fixture changed from 700 to 385 W, but the B104 street receiver list excludes the roof snow by omission. The interior pink wash and marquee-side entrance lamp also lack roof receivers. Changing those fixtures alone would miss this snow.
- The [link inventory](three/p52/final.json) includes the roof snow and caps in the fir practical collection. The unrestricted billboard spill lights changed from 50 to 0.48 W each. The bake also has separate overcast lamps, cornice and garland lights. The two rail systems overlap at the inside corner. The same baked shelter mesh is repeated on several elevated runs. Those repeated caps inherit the shelter shading even where the truss, lamps and occluders differ.
- The original painted powder took its base color and a 1.14-strength emission branch from an image. The Principled lobe had roughness 0.79 and subsurface weight 0.15. The replacement uses broad and fine noise bump, roughness 0.86 and zero subsurface or emission. The roof underlayer grew from 258 to 122,842 triangles at about seven grid intervals per meter on its large spans, but the visible rounded roof layer stayed at 28,774 triangles. Its bump is baked into the lighting. More density in the buried grid alone would leave the outer silhouette unchanged.
- The approved painted lighting cannot be carried across camera moves by a surface projection under decision 10. I used the existing lightmaps, mesh geometry and a snow-only approximation to colored scattering. No screen-coordinate textures or reference pixels enter the viewer. The material does not simulate full Cycles subsurface transport.

## Five changes

1. **Restore local color.** Compute the repeated drifts' positions in room space. Retain the baked shading, reduce the bright wash at the parapet and add a lavender response to the darker powder. The top middle fell from 34.91 to 29.24. The right roof remained too bright in places.
2. **Raise the crests.** Displace the crust and create folds with multiscale noise. The approximate reference and model means nearly matched in the left and right roof samples, but [the surface became patchy](three/p57/roof-2.png). The middle tile lost 0.73. I reduced the effect in the next pass.
3. **Restore the smaller caps.** Added 39 modeled pieces along the two billboard tops, truss, vents and chimney pots, using 9,984 triangles from the existing mapped powder geometry. The [placements](three/p57/assembly.json) only scale down the source, preserving the original UV density. Tightened the shading along the sign bases, restored warm skylight spill and reduced the displacement and contrast. The top right fell to 26.41. The bottom left got slightly worse.
4. **Reduce miniature highlights.** Changed the glass envelope from 1.32× to 1.075× the source size around each of 713 original centers, preserving emission and the canopy split. Of 702 in-frame centers, 667 still had a red peak above 205 within a 5 × 5 neighborhood, against 665 in the reference. Mean neighborhood red fell from 174.28 to 155.97 against 146.10. Peak red averaged 235.4 against 231.8. The [measurement](three/p57/lenscheck.py) includes neighboring lights and occluders. Bulbs remain a little broad.
5. **Test sheltered sidewalk spill.** Attenuated the open-sky snow response under the marquee and tried two amber pools at the door panels. Only 256 of 37,950 entrance pixels moved by more than five levels in any channel. Entrance MAE went from 22.50 to 22.54. The 0.001 global difference is tiny. The intended pool failed to appear, so I retained pass 4.

## Scores

Same Job 51–56 comparison against `out10x9/full@2x.png` reduced to 1920 × 1080. Phase zero, fixed wide view and filters off. Static RGB captured before page layers with traffic and flakes removed. No alignment or masked regions. Each tile is 640 × 360. Comparison pictures show the real-chat page, while scores exclude overlays. Pass zero reuses the saved Job 56 frame.

| Pass | MAE | Upper row | Middle row | Lower row | p99 |
|---|---:|---|---|---|---:|
| [0 · Job 56](three/p57/score-0.png) | 23.762 | 28.85 / 34.91 / 28.67 | 18.62 / 15.67 / 26.85 | 22.52 / 17.23 / 20.54 | 148 |
| [1 · Roof light and scatter](three/p57/score-1.png) | 22.918 | 27.71 / 29.24 / 28.64 | 18.59 / 15.67 / 26.12 | 22.52 / 17.23 / 20.54 | 143 |
| [2 · Raised crests and hollows](three/p57/score-2.png) | 22.997 | 27.32 / 29.97 / 28.53 | 18.51 / 15.67 / 26.67 | 22.52 / 17.23 / 20.54 | 141 |
| [3 · Powder caps and restrained relief](three/p57/score-3.png) | 22.720 | 27.35 / 29.92 / 26.41 | 18.53 / 15.67 / 26.22 | 22.61 / 17.23 / 20.54 | 141 |
| [4 · Smaller miniature lenses](three/p57/score-4.png) | 22.600 | 27.35 / 29.57 / 26.40 | 18.50 / 15.47 / 25.90 | 22.61 / 17.10 / 20.50 | 141 |
| [5 · Amber door spill](three/p57/score-5.png) | 22.601 | 27.35 / 29.57 / 26.40 | 18.50 / 15.47 / 25.90 | 22.61 / 17.11 / 20.50 | 141 |

## Light pools

The table uses the same fixed rectangles in each static frame. Bright warm area counts pixels with red over 145, green over 65 and red more than 28 above blue. Center and spread use weights of max(red − blue − 16, 0) × min(green / 70, 1). The shift is model minus reference, in pixels to the right and down. Spread is one standard deviation in each direction. A few orange points on a mostly blue roof can shift the centroid a long way. These are image comparisons and include colored objects, so a warm pixel alone does not establish a lamp’s contribution. RGB means, bounds and weighted summaries are in the [pool report](three/p57/pools-4.json).

| Area | Job 56 MAE | Selected MAE | Warm % ref / model | Center shift x,y | Spread x,y ref / model |
|---|---:|---:|---|---|---|
| roof behind neon | 22.80 | 17.83 | 0.0 / 0.0 | +42,+3 | 48,10 / 64,12 |
| right roof | 28.08 | 25.97 | 0.5 / 0.1 | +1,+9 | 12,15 / 11,16 |
| truss | 35.78 | 33.42 | 11.1 / 5.6 | -28,+12 | 88,78 / 73,83 |
| west roof | 31.07 | 27.57 | 0.2 / 1.5 | +2,+49 | 36,22 / 26,34 |
| left rail | 27.41 | 24.25 | 45.7 / 57.0 | +1,+2 | 85,38 / 86,38 |
| center rail | 28.17 | 26.76 | 15.5 / 14.9 | -14,+11 | 121,46 / 117,43 |
| right rail | 29.58 | 27.96 | 23.5 / 20.3 | -9,+3 | 100,37 / 98,37 |
| restrooms | 17.17 | 17.17 | 23.3 / 30.5 | +1,+0 | 92,61 / 92,60 |
| screen doors | 18.85 | 18.17 | 16.5 / 14.8 | -8,+2 | 174,70 / 173,71 |
| carpet | 11.27 | 11.06 | 22.1 / 20.5 | -7,+0 | 89,19 / 88,19 |
| counter | 22.08 | 22.04 | 32.4 / 31.0 | +6,+0 | 94,57 / 94,56 |
| tree | 20.93 | 20.81 | 31.6 / 29.8 | -1,+1 | 52,66 / 53,66 |
| canopy | 16.33 | 16.22 | 9.3 / 5.0 | -11,+0 | 104,37 / 101,40 |
| bus stop | 23.33 | 23.34 | 9.9 / 8.6 | -26,+6 | 48,42 / 47,37 |
| near bank | 7.67 | 7.67 | 0.4 / 0.8 | +33,+2 | 111,28 / 101,27 |
| entrance | 22.77 | 22.50 | 55.7 / 37.6 | +28,-9 | 90,32 / 84,31 |
| street | 7.79 | 7.79 | 1.8 / 2.0 | -32,+3 | 116,32 / 124,32 |
| far bank | 34.09 | 34.09 | 8.2 / 15.3 | -3,+6 | 59,26 / 45,23 |
| bottom left | 36.81 | 37.33 | 2.7 / 4.6 | +63,-32 | 27,27 / 99,15 |
| bottom right | 23.53 | 23.53 | 2.9 / 0.4 | +65,+57 | 81,70 / 43,71 |

## Remaining gaps

The [roof samples](three/p57/roof.py) use Job 52's depth labels for the two rounded-cap surfaces in each top tile. They are approximate because the new pieces can cover earlier geometry. RGB values are rounded means. These samples help locate the error, while the full frame above determines selection.

| Top tile | Reference RGB | Job 56 RGB | Selected RGB | Sample MAE before → after |
|---|---|---|---|---|
| Left | 114 / 109 / 143 | 119 / 120 / 154 | 117 / 110 / 147 | 40.8 → 34.9 |
| Middle | 129 / 116 / 135 | 119 / 107 / 119 | 133 / 114 / 137 | 55.7 → 41.5 |
| Right | 90 / 102 / 142 | 73 / 93 / 136 | 91 / 103 / 146 | 27.1 → 23.9 |

The means are much closer than the local shading. The top middle still has the most error. The original shows rounded, warm-lit lips and darker cavities under the billboards, truss and vents. The replacement caps look flatter and more angular, especially at their ends. Their reused maps lack individual shadows from the new placements. The left rail is too warm and the truss lights have too little warm coverage. Some billboard art and garland details differ. The lower left tile slipped from 22.52 to 22.61 and the far bank remains at 34.09.

**Doorway correction for the next job.** I initially used the closest geometric surface from the old depth labels. That missed the shader's discard on the walk. The [mesh and atlas trace](three/p57/threshold.log) sampled six x positions at two distances across the entrance. At all twelve points the first surface was the snow shell at 0.014 m on sheet 6 with black base texels. The walk shader discards them. Immediately below are wet paving slabs .038, .040, .042, .044 and .046 on **sheet 22**. A small piece of gum covers one probe. The [trace script](three/p57/threshold.py) produced a NumPy warning on degenerate projections that failed its barycentric test. The reported hits have finite coordinates. The next entrance test should check the diffuse and glossy contributions on sheet 22, especially slabs .042 and .044. The selected warm area is 37.6% against 55.7%, centered 28 pixels right and nine above the reference. I stopped at the five-change limit.

## Delivery and checks

- [Wide](three/progress/57-6-look.png), [director](three/progress/57-7-director.png), [poll](three/progress/57-8-poll.png) and [counter](three/progress/57-9-counter.png) were verification captures of the same installed selection. Headless Edge at 1920 × 1080 used real chat on isolated ports 18780–18782. There were 50 people in the installed wide shot. The repeat static buffer differed by at most one level per channel. All six sessions closed with zero WebGL, page or console errors. The director at 2.094× cleared the canopy. Poll at 3.9805× used the empty QA response, so a populated ballot remains unverified. Sign text stayed legible. The counter close-up shows faceted ornaments and pixelated emotes, and some names overlap in the director view.
- The [geometry builder](three/p57/pack.py) takes `--caps --glass` for pass 4. It uses the local Job 52 and 56 inputs. [selected.py](three/p57/selected.py) made a separate editable Blender copy with the 39 caps and 28,470 adjusted glass vertices. The viewer adds the snow displacement and scattering in its material. A Blender rerender alone will differ. Existing maps and prints remain in their earlier local folders. Texture accounting remained at 3,646,416,220 bytes, excluding geometry, render targets and driver overhead.
- [Verification](three/p57/final-check.log) covered [145 runtime files](three/p57/MANIFEST.sha256), [40 master and build files](three/p57/MASTER.sha256) and [35 QA files](three/p57/QA.sha256). The GLB bounds, UV presence, map references and matching installed scripts passed. Pre-install copies are in `three/p57/before`. All generated art and evidence stay local.
- **RunPod spend was $0.00 of $0.50.** The material and mapped geometry path required no new bake or canary. A read-only inventory at 00:30 on 17 Dec confirmed zero pods, zero volumes and $0/h. No top-up needed. Weekly usage was 33% at the last check.
