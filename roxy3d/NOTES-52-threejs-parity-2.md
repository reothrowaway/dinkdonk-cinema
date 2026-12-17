# Job 52 · Christmas lobby parity, pass 2 · 16 Dec 2026

Worktree `standby-3d` on `experimental/threejs-world`, starting at `6faf2c6b`. This pass compares the existing Christmas scene to the approved exterior. The darker exterior is still deferred. No plate projection, artwork redesign, speed tests, synthetic messages, live edits, PROGRESS edits, shipping or commit.

## Upper-right regression

I traced the exported triangles at the wide camera to identify what the faulty pixels showed. The depth labels are approximate. They ignore transparency, linked trim and page-only props. In the 640 × 360 upper-right tile, the rounded roof mesh alone accounts for about 5.3 points of the 7.41-point regression. Two original 50 W unrestricted amber lights behind the truss hit the new light-reactive snow. At their footprints the Job 51 model gave RGB 164/157/167 and 186/177/181. The plate gave 87/105/162 and 86/100/154. This was largely snow, even where it looked like sky. Job 51 had replaced camera-dependent powder with lit geometry.

I reduced those two sources to 0.48 W each and rebalanced the nearby roof disks. The canaries were sheets 1 and 2, covering about 148,000 pixels of that tile’s roof. They also contain other snow surfaces. With only these two updated sheets, the average behind the sign moved from 109/112/142 to 70/91/139 against 73/91/142. The two sheets measure several lighting changes together. The upper right fell from 38.48 to 33.40. The old pre-51 result was 31.07.

A separate [sightline check](three/p52/occlusion.py) found the added Job 51 crest blocked the center of 31 out of 32 bulbs on the top rail. After setting it behind the lenses, the same test found zero blocked by that snow. It tests straight rays to centers. Other props and partial coverage can still affect the image.

## Sources and receivers

- I compared the render-enabled lamps, mesh emission inputs, collection members, nested groups and include/exclude states at frame 1 with `Circuits.set(0)`. All 366 original lamp assignments and 32 receiver collections matched. The new master has 568 enabled positive diffuse lights, up from 440 in Job 51 and 356 in the original. Job 51’s two reduced large fill lights are unchanged.
- The [per-mesh report](three/p52/spill-audit.json) covers all 1,243 render-enabled meshes with positive or linked emission inputs. Of 984 marked camera-visible, 671 had at least one pixel in the approximate base-mesh visibility pass. For 652 of these the nearest eligible lamp was within 2 m of the world bounds. The other 19 had fixed emission, including 15 skyline windows. The only mesh in the full inventory without fixed emission or a lamp within that distance was a hidden distant sky catcher. The 54 former camera-paint names retain the Job 51 substitutions, including 919 modeled bulbs. Grouped meshes can cover several fixtures. A linked input can still be gated by the shader. Proximity to a bounding box cannot guarantee radiant output, visibility or useful bounce from every individual bulb.
- Original exclusions matter. The 78 D13 truss practicals exclude the general roof, and the 36 shelter lights include the canopy but exclude general roof snow. I kept those rules. The 63 M80 lamps can light both. The new 128 unrestricted point sources supplement the existing practicals at the garlands, cornices, glass bays, bus shelter, marquee and fir. The number of eligible diffuse lights on roof snow rose from 241 to 369 and on the canopy from 277 to 405. A receiver must still face the lamp and be unshadowed for direct light. The region results below check the combined effect.
- [Lighting changes](three/p52/lights.py) · [Receiver inventory](three/p52/final-receivers.json) · [Original](three/p52/original-receivers.json) · [Job 51](three/p52/baseline-receivers.json) · [Geometry labels](three/p52/rays.cjs)

## Measurement

I used the Job 51 offline comparison against `out10x9/full@2x.png` reduced to 1920 × 1080. The score uses the full static RGB buffer at phase zero, filters off and fixed wide camera. It excludes flakes, traffic, actors, labels and overlays by drawing before their layer. The paired screenshots show real chat. The unchanged scene checked against Job 51 differed by one code value in two color channels across the entire frame. Each of the following rows represents a scored scene state. Lower is better. The three entries in each row group are left, center and right.

| Pass | MAE | Upper row | Middle row | Lower row | p99 |
|---|---:|---|---|---|---:|
| [0 · Job 51](three/p52/score-0.png) | 27.679 | 33.98 / 37.47 / 38.48 | 19.92 / 18.21 / 28.69 | 27.07 / 20.49 / 24.80 | 153 |
| [1 · Roof canaries](three/p52/score-1.png) | 27.037 | 34.75 / 37.09 / 33.40 | 19.92 / 18.21 / 27.85 | 26.81 / 20.49 / 24.82 | 153 |
| [2 · Exterior spill](three/p52/score-2.png) | 26.026 | 28.89 / 36.76 / 33.32 | 20.21 / 18.21 / 27.86 | 26.77 / 21.02 / 21.18 | 152 |
| [3 · Remaining linked sheets](three/p52/score-3.png) | 26.708 | 29.26 / 38.34 / 35.10 | 21.32 / 18.88 / 28.57 | 25.86 / 21.43 / 21.62 | 154 |
| [4 · Drift profiles](three/p52/score-4.png) | 28.123 | 34.71 / 38.56 / 31.39 | 21.52 / 23.43 / 29.02 | 28.68 / 22.77 / 23.02 | 154 |
| [5 · Lenses and skylights](three/p52/score-5.png) | 25.310 | 29.18 / 35.55 / 28.58 | 20.57 / 18.21 / 27.85 | 25.37 / 21.02 / 21.45 | 148 |

## Light pools

The table uses the same fixed rectangles in each static frame. Bright warm area counts pixels with red over 145, green over 65 and red more than 28 above blue. Center and spread use weights of max(red − blue − 16, 0) × min(green / 70, 1). The shift is model minus reference, in pixels to the right and down. Spread is one standard deviation in each direction. A few orange points on a mostly blue roof can shift the centroid a long way. These are image comparisons and include colored objects, so a warm pixel alone does not establish a lamp’s contribution. Raw RGB means, bounds and weighted statistics are in the [pool report](three/p52/pools-5.json).

| Area | Job 51 MAE | Selected MAE | Warm % ref / model | Center shift x,y | Spread x,y ref / model |
|---|---:|---:|---|---|---|
| roof behind neon | 28.59 | 21.59 | 0.0 / 0.0 | +62,+6 | 48,10 / 53,10 |
| right roof | 39.38 | 28.11 | 0.5 / 0.2 | +0,+10 | 12,15 / 11,15 |
| truss | 42.18 | 36.40 | 11.1 / 7.2 | -13,+5 | 88,78 / 84,86 |
| west roof | 37.56 | 31.85 | 0.2 / 1.0 | -10,+58 | 36,22 / 13,32 |
| left rail | 32.88 | 30.84 | 45.7 / 58.6 | +1,+2 | 85,38 / 87,38 |
| center rail | 29.32 | 28.69 | 15.5 / 14.6 | -15,+10 | 121,46 / 118,44 |
| right rail | 29.73 | 29.96 | 23.5 / 20.2 | -10,+4 | 100,37 / 98,37 |
| restrooms | 19.51 | 19.21 | 23.3 / 32.1 | +2,+0 | 92,61 / 92,59 |
| screen doors | 20.30 | 20.30 | 16.5 / 15.4 | -11,+4 | 174,70 / 172,70 |
| carpet | 13.73 | 13.73 | 22.1 / 22.1 | -6,+1 | 89,19 / 88,19 |
| counter | 23.42 | 23.42 | 32.4 / 33.6 | +7,-2 | 94,57 / 95,56 |
| tree | 22.45 | 22.43 | 31.6 / 22.5 | +3,-4 | 52,66 / 54,64 |
| canopy | 21.92 | 21.93 | 9.3 / 12.3 | +12,-4 | 104,37 / 104,40 |
| bus stop | 22.62 | 23.12 | 9.9 / 9.7 | -24,+5 | 48,42 / 48,37 |
| near bank | 8.61 | 9.40 | 0.4 / 0.8 | +37,+2 | 111,28 / 100,27 |
| entrance | 29.42 | 29.57 | 55.7 / 27.4 | +26,-11 | 90,32 / 83,30 |
| street | 9.16 | 9.83 | 1.8 / 2.2 | -29,+3 | 116,32 / 123,32 |
| far bank | 49.27 | 33.79 | 8.2 / 18.0 | -6,+8 | 59,26 / 44,23 |
| bottom left | 46.71 | 36.06 | 2.7 / 4.5 | +66,-36 | 27,27 / 106,9 |
| bottom right | 41.44 | 24.21 | 2.9 / 0.4 | +56,+61 | 81,70 / 53,67 |

## Selection and remaining differences

**Pass 5 selected.** The full-frame improvement was 2.369 points, or 8.6%, and the upper right improved 9.90 points. The center stayed at 18.21. I stopped at five changes. The target of about 12 remains unmet.

1. The two canaries removed the warm wash behind the sign. Sheet 1 also lights part of the foreground, so its score change includes both areas.
2. Applied sheets 3–8 alongside 1–2. Added spill at separate heights for the alley and apartment roofs, and along the eaves and glass frontage. The lower-right roof crop went from 41.44 to 23.90. The near bank and street each lost under a point.
3. Tested all 19 newly baked sheets together. The canopy improved to 20.59, but the right truss backing turned gray and the tree, counter and left rail were too bright. Rejected the additional 11 sheets as a set. No separate per-sheet optimization was attempted.
4. Starting from pass 2, tested more pronounced linked roof rolls, five added canopy humps and smaller bank lobes. This cleared the sign bulbs and reduced truss error but the linked caps repeated an unrelated roof’s shading. Dark rectangles were particularly visible on the canopy. Its crop rose to 47.36. The near-bank error also rose to 12.10. Rejected those pieces.
5. Kept the upper truss clearance and adjusted the existing south parapet and shelter drifts. Removed the repeated caps, canopy additions and curb lobes. Restored six raised skylight assemblies using the existing glass, frames and bars. For example, the southwest glass topped out at 3.31 m beneath snow reaching roughly 3.45 m. The 78 truss bulbs retain three measured phase-zero emission strengths on small lens shells, using constant textures in the existing square-root encoding. No projected image or screen-position color correction. The updated roof edge covers more of the dark foreground sign backs. The far-bank crop includes that roof, so its improvement is not a measurement of curb geometry alone.

The entrance remains too pale and has only half the plate’s bright warm coverage. Light at the left rail and restrooms covers too much area. The right rail and tree have less concentrated amber sparkle than the plate. The counter and carpet are closer in distribution. The canopy is still smoother, grayer and flatter than the five distinct lavender and peach ridges in the reference. The roof edges need individually lit curved lip geometry, more irregular overhang and smaller icy breaks. Thin dark lines and bald patches remain on the shelter and parapets. The foreground roof strip is too straight and light. The next useful work would be unique lightmap charts for those curved caps and direct checks of glass transmission between the entrance lights and the sidewalk. The original painted powder responded differently to practicals, and a single reuse of canopy lighting across several roofs cannot match those separate light pools.

## Handoff and verification

- [Selected comparison](three/p52/score-5.png) · [Wide](three/progress/52-6-look.png) · [Director](three/progress/52-7-director.png) · [Poll](three/progress/52-8-poll.png) · [Counter](three/progress/52-9-counter.png). Pictures 6–9 verify the unchanged fifth model with the installed modules. The headless Edge run used ports 18780–18782, real chat with 55 people at wide, director at 2.10×, the empty poll waiting sign at 3.98× and the perspective counter view. I forced the QA poll response to empty. No populated ballot test. Type was legible, with faceted ornaments and pixelated source emotes in close-up. No final console errors, WebGL errors or fallback. The full static buffer repeated within one RGB code value. Early nested QA paths produced missing resources and one attempted page interception lost chat. I fixed paths only in the harness, held the camera wide and repeated pass 2. The owner’s services and apps were left alone.
- [Viewer](three/p52/lobby.glb) · [Editable assembly](three/p52/lobby-52.blend) · [Exact bake input](three/p52/doors.blend) · [Runtime hashes](three/p52/MANIFEST.sha256) · [Master hashes](three/p52/MASTER.sha256) · [Checks](three/p52/final-check.log). Local assets are ignored. The only shared change is the experimental lobby directory in `shared/three-model.js`. The previous module is in `three/p52/before`. No changes to the auditorium route, crowd, label or bubble code. Keep p51 and route assets. A Git checkout alone does not include them.
- [Packing](three/p52/pack.py) uses the Job 51 geometry and atlas, Job 52 sheets 1–8 and Job 51 maps for the other 18. The display LUT, tone, glow, original print resolution and camera-view gloss method are unchanged. The loader reported 3,445,089,308 texture bytes, up 192 bytes from the three small emission textures. Rebuild the selected model with `pack.py <job52 scratch> 1 2 3 4 5 6 7 8 --shape --lamps`. [Assembly](three/p52/assembly.py) applies the matching transforms to the bake master. The viewer adds slightly larger luminous shells over the truss bulbs. Blender scales the bulb meshes in place. The master contains the full proposed light rig. The selected mixed bake reuses older interior lighting and does not include new indirect passes for the post-bake details.
- One guarded RunPod allocation, two checked canaries, then three workers, 256 samples, render-level geometry and phase 0. Checked raw and denoised EXRs, transport hashes and the decoded irradiance against each light PNG to within one 8-bit level. The 19 returned sets and exact input bundle are covered by `Y:\Angelthump-archive\standby-3d-scratch\job52\BAKE.sha256`. The Job 51 atlas and original geometry remain under the adjacent job51 folder. No second allocation. Spend by balance difference was **$0.39689** under the **$1.00** cap. Deletion confirmed and rechecked after billing caught up, with zero pods, zero volumes and **$0/h**. Claude does not need a top-up for this pass.
