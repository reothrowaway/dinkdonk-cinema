# Job 72 · Warm light in the winter lobby · 17 Dec 2026

[Final comparison](three/p72/eye-7.png) · [Wide](three/progress/72-7-final.png) · [Director at 2×](three/progress/72-8-director.png) · [Real chat](three/progress/72-9-real-chat.png)

I picked pass 7 by eye. The tree now lights the presents and train, the counter has a line of small pools, and the rim bulbs read against the snow without losing the sign lettering. At the wide view the garlands look fuller and the stars stay distinct. In the close view the turned-under canopy edge catches warm light and the red and gold baubles have smooth reflections. The old render still has deeper blue folds in the snow, more irregular garlands and stronger streaks on the paving. The 3D cornice is more even and a few decorations poke through it. The cold street and roofs are intentional.

## Comparisons in order

Each sheet shows `out10x9/full@2x.png` on the left and the model on the right, wide above and 2× director below. Both views use 1920 × 1080 frames. The close camera is centered on stage pixel (1060, 689). Its reference is the corresponding native 1920 × 1080 crop of the 2× plate. The model was drawn with the director camera at that zoom. No reference image enters the renderer. The comparisons isolate the phase-zero room before traffic, weather, cards and text. The separate real-chat picture includes those layers.

| Pass | What I saw and changed | Center RGB MAE |
|---|---|---:|
| [0 · Baseline](three/p72/eye-0.png) | The tree and trim looked dark between sharp pinpoints. The canopy was smooth and the poster lights were flat. | 14.45 |
| [1 · Emission](three/p72/eye-1.png) | The stars carried across the wide shot. The broad glow washed over the roof lettering and turned the tree into a yellow haze. | 18.26 |
| [2 · Pool preview](three/p72/eye-2.png) | Reduced the wide glow. Warm additive floor and wall patches located the pools, but orange light flattened the carpet and gifts. | 15.74 |
| [3 · Local bake](three/p72/eye-3.png) | Shadows returned around the presents, train and counter. The carpet stayed red. The sconces and doors read as individual sources. | 15.59 |
| [4 · Snow](three/p72/eye-4.png) | The new rolls softened the silhouette. The first overhang hid several marquee bulbs. | 16.19 |
| [5 · Entrance](three/p72/eye-5.png) | Recut and rebaked the lip. The bulbs became visible and the glass and slab reflections warmed up. The dark gap at the rim was too wide. | 16.83 |
| [6 · Trim](three/p72/eye-6.png) | Rebalanced the roll and baked it again. More fir tips filled the garlands. Reduced the tree halos to bring back green needles. | 15.70 |
| [7 · Installed](three/p72/eye-7.png) | Warm return light on the brass lip closes the dark gap. The lettering remains readable in the populated page. | 15.55 |

The center guard covers (640, 360) to (1280, 720). It moved by +1.10 on an 8-bit RGB scale. The inner lobby moved from 12.66 to 13.66. The counter improved from 21.03 to 20.68. I kept the extra light despite the center score. The job 65 clear grade and its switch are unchanged. Mean sampled roof RGB went from (19.41, 36.26, 67.86) to (19.50, 36.28, 67.86), and street RGB from (34.73, 36.61, 41.72) to (36.19, 37.20, 41.89).

## Implementation

- The linked room tags high-emission opaque samples in the spare range above 1 in the half-float scene alpha channel. The threshold starts at 2.6 and reaches full strength at 3.25 in linear radiance. Six separable full-resolution passes spread the glow. Blended surfaces keep their coverage. The light sprites use additive blending, depth testing and widths in room units. The marquee sprites follow the chase and camera fade.
- Blender supplied 1,209 centers across 620 garland lights, 524 tree lamps, 60 rim bulbs, four stars and the topper. The material shader adds reflections to the 19 counter ornaments, warm glass and stretched reflections on the entry slabs. Soft contact shadows anchor the two counter plinths, bench, claw and jukebox.
- Local Blender 5.2.3 Cycles on the RTX 3050, one job at a time, OptiX, 48 samples, black world. The 1024 × 1024 supplemental diffuse bake includes direct light and one diffuse bounce from 101 emitters with 21 original scene blockers. The five receivers cover the floor, back and return walls, counter front and entrance. Tree lights include sampled positions from the actual strand. The original linked material maps still provide fine detail and some existing indirect illumination. There is no separate hemisphere term in the linked lobby shader. I retained the street hemisphere for the separate vehicle materials.
- The 1024 × 512 snow bake uses an isolated scene with only the rim, garland, sign and soft return sources. The browser uses the actual indexed receiver mesh and its UVs. Side sampling approximates subsurface light spread and fine surface variation breaks up the highlights. The cornice carries paired icicle facets. These are supplemental bakes, with static indirect spill as the bulbs animate.
- Local working files under `three/p72/` include `extract.py`, `bake.py`, `snow.py`, `eye.py`, test harnesses and backups in `before/`. Blender warned that its OptiX disk cache could not open. Sampling completed on the NVIDIA device and both light sheets were finite and nonblack. No cloud job or cost.

## Handoff

The changes are uncommitted in `standby-3d` on `experimental/threejs-world`. The modules are `shared/three-lights.js`, `three-materials.js`, `three-model.js`, `three-post.js` and new `three-winter.js`. **Four runtime assets are ignored by Git** under `roxy3d/three/p72/`. Include exactly `lenses.json`, `practicals.png`, `rolls.bin` and `wrap.png` with the modules in any later promotion. Package and hosted asset lists were outside this job. Live pages, PROGRESS and other sessions' edits were untouched.

Headless Edge used real chat with `everyone=1` on isolated ports 18780–18782. The installed page selected clear with 36 people. A cut to the auditorium and film mode gave RGBA (0, 0, 0, 0) at the projected screen center and (11, 12, 15, 255) at the outside probe after the aperture draw. The cut back returned to the lobby with no WebGL errors. The baseline and staged runs showed an existing ANGLE X4000 compiler warning about `f_decodeMap`. The harness omitted that repeated warning after the first comparison. No speed tests. All test processes exited and the ports cleared.
