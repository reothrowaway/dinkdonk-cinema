# Job 58 · Christmas lobby parity, pass 5 · 17 Dec 2026

**Pass 5 selected.** Global mean absolute RGB error fell from 22.600 to **21.208**, down 6.2%. The entrance went from 22.50 to 15.31. All nine tiles improved over Job 57. The worst is now the top left at 26.60. I stopped at the five-change limit, still 9.208 points above 12.

[Selected comparison](three/p58/score-5.png) · [Roofs at 1×](three/p58/roof-5.png) · [Installed wide](three/progress/58-6-look.png) · [Editable geometry](three/p58/lobby-58.blend) · [Viewer GLB](three/p58/lobby.glb)

I worked in `standby-3d` on `experimental/threejs-world` at `9ff24323`. The uncommitted experimental files are `shared/three-materials.js`, `shared/three-model.js` and `shared/three-post.js`. No edits to live pages, walkers, labels, camera, auditorium look or PROGRESS. No speed tests, commit or shipping.

## Changes and evidence

1. **Wet paving.** The five entrance slabs .038, .040, .042, .044 and .046 occupy x 7.012–11.988 and z 9.162–9.813 m on sheet 22. [Samples on the top faces](three/p58/paving.log) show no emission. The red and green lightmap channels clip at 4.0 in the middle even though the [archived denoised HDR bake](three/p58/hdr.log) has 9.105 / 5.964 / 3.156 on .042. I checked the EXR against the entire exported sheet to within one encoded level. On those slabs only, the shader estimates clipped channels using the intact blue channel and the measured ratios, attenuates the canopy wash and gloss, and models two amber pools at x 9.19 and 10.25. It preserves the surface texture. This is an approximation to transmission. Pass 1 alone took entrance MAE to 16.91. Final bright warm coverage is 52.1% against 55.7%, with the center 5 px right and 4 px high. The previous offsets were 28 right and 9 high.
2. **Roof shadows.** I inspected the [original meshes and lights](three/p58/original-casters.json), [original curves](three/p58/original-curves.json) and [Job 57 meshes](three/p58/selected-casters.json) at phase zero. The WCAT face and its supports, vents, chimney pots, booth bodies and felt caps, access hatch, truss rails, uprights and diagonal braces are shadow enabled. The enclosing sky and hidden-city cards have shadows off. The truss is built from curves. The replacement solid backing is an extra blocker. The D7 area lamps are 0.32 m across, the D8 lamp 0.60 m. They aim west and down. Two 0.72 m radius point lights behind the truss cast toward the front, with diverging directions. They were 50 W each in the original and 0.48 W in the later master. The broad moon is linked to other receivers. There is no single directional sun shadow to match. I replaced an infinite dark line with bounded soft contact areas on the snow, using the direction from the fixtures, wider falloff for D8 than D7 and separate vent and booth shadows. The truss treatment approximates the lower rail. The checks establish which objects can cast, without attributing individual painted shadows to specific lights. Top middle improved from 29.57 to 28.85, but top left rose 0.06.
3. **Cap shapes.** Rounded the 39 existing boxy cap pieces around their own centers, raised the sign crests and supplied smooth normals for the illuminated sides and shaded undersides. Retained the original UVs. The 9,984 triangles passed the winding check with no reversals. These caps still reuse baked powder maps. The new crest positions have no separately baked bounce. The upper right improved by 0.47. The lower left slipped 0.09.
4. **Garland overhang.** The [worst tile after pass 3](three/p58/worst-3.png) was the upper middle at 28.52. [Strips along the rails](three/p58/rail.py) showed a bright snow underside extending about 10–20 px into the dark garlands. One 6 px band on the east run averaged RGB 148 / 111 / 128 against 74 / 51 / 15. I pulled the raised snow back by up to 10.5 cm on the long wall and 5.6 cm on the return, and shaded the underside separately. The upper middle fell to 26.73. The left became the worst tile.
5. **Fine edges at wide framing.** The [west roof and billboard](three/p58/worst-4.png) showed both misplaced forms and excessive single-pixel contrast in sign ribs, lettering, trim and fir. The [luminance check](three/p58/freq.py) measured one-pixel RMS differences of 21.75 in the billboard crop against 14.55 in the reference. At eight pixels they were already close at 40.90 and 41.21. A five-tap filter now averages neighboring HDR samples in a compressed range at wide framing, with the original glare input, depth and full resolution intact. It fades out with zoom and is off at the tested close-ups. The billboard measure fell to 14.06. Full-frame one-pixel RMS fell from 18.79 to 13.28 against 13.34. The west tile is a little soft at 10.67 against 11.72. This does not fix missing forms or reposition lettering. It was the largest single measured gain at 0.723 MAE.

## Scores

Same phase-zero static RGB comparison as Job 57 against `out10x9/full@2x.png` reduced to 1920 × 1080. Fixed wide framing and filters off. Static buffer captured without flakes, traffic, page actors, labels or other overlays. The pictures alongside the reference show the separate real-chat page capture. No registration shift, error mask or reference projection. Each tile is 640 × 360. Pass zero reuses Job 57's selected static frame.

| Pass | MAE | Upper row | Middle row | Lower row | p99 |
|---|---:|---|---|---|---:|
| [0 · Job 57](three/p58/score-0.png) | 22.600 | 27.35 / 29.57 / 26.40 | 18.50 / 15.47 / 25.90 | 22.61 / 17.10 / 20.50 | 141 |
| [1 · Wet paving](three/p58/score-1.png) | 22.453 | 27.35 / 29.57 / 26.40 | 18.50 / 15.47 / 25.90 | 22.61 / 15.78 / 20.50 | 141 |
| [2 · Directional contact shadows](three/p58/score-2.png) | 22.337 | 27.41 / 28.85 / 26.37 | 18.50 / 15.47 / 25.55 | 22.61 / 15.78 / 20.50 | 141 |
| [3 · Rounded powder](three/p58/score-3.png) | 22.219 | 27.06 / 28.52 / 25.90 | 18.50 / 15.47 / 25.55 | 22.70 / 15.78 / 20.50 | 142 |
| [4 · Garland overhang](three/p58/score-4.png) | 21.931 | 27.05 / 26.73 / 25.32 | 18.50 / 15.47 / 25.33 | 22.70 / 15.78 / 20.50 | 140 |
| [5 · Wide optical resolve](three/p58/score-5.png) | 21.208 | 26.60 / 26.07 / 25.05 | 17.42 / 14.45 / 24.73 | 22.02 / 14.59 / 19.94 | 138 |

## Light pools

The table uses the same fixed rectangles in each static frame. Bright warm area counts pixels with red over 145, green over 65 and red more than 28 above blue. Center and spread use weights of max(red − blue − 16, 0) × min(green / 70, 1). The shift is model minus reference, in pixels to the right and down. Spread is one standard deviation in each direction. A few orange points on a mostly blue roof can shift the centroid a long way. These are image comparisons and include colored objects, so a warm pixel alone does not establish a lamp’s contribution. RGB means, bounds and weighted summaries are in the [pool report](three/p58/pools-5.json).

| Area | Job 57 MAE | Selected MAE | Warm % ref / model | Center shift x,y | Spread x,y ref / model |
|---|---:|---:|---|---|---|
| roof behind neon | 17.83 | 17.79 | 0.0 / 0.0 | +87,+11 | 48,10 / 1,0 |
| right roof | 25.97 | 25.84 | 0.5 / 0.1 | +1,+10 | 12,15 / 11,15 |
| truss | 33.42 | 31.19 | 11.1 / 5.9 | -24,+14 | 88,78 / 73,79 |
| west roof | 27.57 | 26.82 | 0.2 / 1.1 | -6,+57 | 36,22 / 20,31 |
| left rail | 24.25 | 23.61 | 45.7 / 56.6 | +2,+2 | 85,38 / 85,38 |
| center rail | 26.76 | 22.39 | 15.5 / 12.9 | -13,+8 | 121,46 / 117,44 |
| right rail | 27.96 | 27.16 | 23.5 / 20.0 | -5,+2 | 100,37 / 100,37 |
| restrooms | 17.17 | 15.67 | 23.3 / 29.3 | +1,+1 | 92,61 / 92,60 |
| screen doors | 18.17 | 16.82 | 16.5 / 14.8 | -7,+1 | 174,70 / 173,71 |
| carpet | 11.06 | 10.27 | 22.1 / 20.5 | -7,+0 | 89,19 / 87,19 |
| counter | 22.04 | 21.03 | 32.4 / 31.1 | +6,+0 | 94,57 / 94,56 |
| tree | 20.81 | 19.94 | 31.6 / 30.0 | -1,+1 | 52,66 / 53,66 |
| canopy | 16.22 | 15.82 | 9.3 / 5.5 | -10,+0 | 104,37 / 101,40 |
| bus stop | 23.34 | 22.61 | 9.9 / 8.9 | -26,+5 | 48,42 / 48,37 |
| near bank | 7.67 | 6.40 | 0.4 / 0.6 | +35,+2 | 111,28 / 100,27 |
| entrance | 22.50 | 15.31 | 55.7 / 52.1 | +5,-4 | 90,32 / 88,32 |
| street | 7.79 | 6.59 | 1.8 / 2.0 | -33,+3 | 116,32 / 125,32 |
| far bank | 34.09 | 33.73 | 8.2 / 15.3 | -2,+6 | 59,26 / 45,23 |
| bottom left | 37.33 | 37.61 | 2.7 / 4.2 | +56,-35 | 27,27 / 100,10 |
| bottom right | 23.53 | 23.43 | 2.9 / 0.4 | +72,+52 | 81,70 / 24,74 |

## Delivery and verification

- I installed the three checked files from local staging after backing them up in `three/p58/before`. [pack.py](three/p58/pack.py) builds the GLB with the reshaped pieces and normals. [selected.py](three/p58/selected.py) makes the editable Blender copy from Job 57. The paving response, shadow approximations, rail displacement and wide filter live in the viewer. A fresh Blender render of that geometry alone will differ. Keep the earlier local map folders with p58.
- Headless Edge used real chat and ports 18780–18782. The installed [wide](three/progress/58-6-look.png) had 48 people. The repeated static buffer matched the selection within one channel level. The [director](three/progress/58-7-director.png) at 2.0945× cleared the canopy. The [poll](three/progress/58-8-poll.png) at 3.9804× used the empty QA response, so a populated ballot remains unverified. The [counter](three/progress/58-9-counter.png) used perspective. Text stayed sharp. Emotes still pixelate at close range and ornaments show facets. All six sessions closed without page, console or WebGL errors.
- [Verification](three/p58/final-check.log) passed for [145 runtime files](three/p58/MANIFEST.sha256), [52 master and build files](three/p58/MASTER.sha256) and [35 QA files](three/p58/QA.sha256). The loader still reports 3,646,416,220 texture bytes. The cap normals add 359,424 bytes of vertex data. The wide filter adds four color samples per active pixel. No timing claims.
- **RunPod spend was $0.00 of $0.50.** Existing EXRs and materials were sufficient for these tests. No new bake or canary was needed. A read-only check at 00:45 on 17 Dec confirmed zero pods, zero volumes and $0/h. No top-up needed for this pass. Codex weekly usage was 34%.

## Honest assessment

The remaining 9.208 points to 12 are too large to promise from another round of shader tuning. The bake stores clipped, largely nondirectional light and fixed-view gloss. Repeated parts share shadowing. Some of the approved look was painted into camera-dependent materials, including detail that has no equivalent shape or emitter in the current room. Three.js is displaying those approximations with a different sampling and glare pipeline from Cycles. The biggest mismatch is the content and light transport fed to the viewer. A renderer swap alone would leave both in place.

My rough estimates below are in **global MAE points**. They have not been tested and may overlap. [Approximate attribution](three/p58/limits.log) uses old geometric depth labels. They can misidentify newer or transparent surfaces, as the entrance demonstrated.

1. **Rebuild the exposed roof edges and rebake their actual receivers together, roughly 1.5–3 points.** Rounded roof and cap labels cover 32% of pixels and account for about 10.5 points of current error. This estimate assumes a 15–30% reduction there. Prioritize the west cornice, stacks, billboard returns, individual shadows and the truss openings. The largest caps still have smooth, repeated lobes and the sky-facing sides are too uniform.
2. **Restore omitted local detail, roughly 0.5–1.2 points.** The sign, garland and adjacent facade group accounts for about 2.5 points. Fit the actual fir volume, bows, contrasting bulb colors, shaded trim, sign printing and openings before relighting. The left rail is still too warm, and the truss and right rail lack amber light.
3. **Preserve HDR light and separate glossy transport, roughly 0.4–1 point.** Validate high-range direct and indirect channels on representative sheets before any full bake. Use a second reflection direction or local probes for wet paving and glass. The door test confirms clipping in one area. The amount elsewhere remains unmeasured.

Even the optimistic ends would leave a substantial gap. A useful next decision would come from one matched 3D roof section with its actual casters, unclipped light and distinct receiver maps. The current evidence does not establish a full-room cost or guarantee parity.
