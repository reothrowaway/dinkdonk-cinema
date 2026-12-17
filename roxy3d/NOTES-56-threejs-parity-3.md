# Job 56 · Christmas lobby parity, pass 3 · 17 Dec 2026

**Pass 5 selected.** MAE fell from 25.310 to 23.762, a 6.1% reduction. The center improved from 18.21 to 15.67. The upper right rose slightly from 28.58 to 28.67. I stopped at five changes. The target near 12 remains unmet.

[Selected comparison](three/p56/score-5.png) · [Real-chat wide](three/progress/56-6-look.png) · [Editable selection](three/p56/lobby-56.blend) · [Selected model](three/p56/lobby.glb)

Worktree `standby-3d` on `experimental/threejs-world`. I started at `98ec68dc`. Job 55 landed separately at `73357552`. This pass matches the existing approved Christmas lobby. The colder exterior remains deferred. No speed tests, plate projection, new design, live changes, commit, shipping or PROGRESS edit. No edits to cinema-3d.html, the shot module, walkers or labels.

## Scoring and changes

The reference was `out10x9/full@2x.png` reduced to 1920 × 1080 with the Job 51–52 comparison function. The page held phase zero, filters off and the fixed wide camera. I compared the complete static RGB buffer before the actor, traffic, label, flake and other page layers. The pictures alongside the reference include real chat. No image alignment, plate sampling at runtime or error mask. Each tile is 640 × 360. Lower is better.

1. **Sill lamps and glare.** The glass was contributing too little amber and the snow shell covered the bottom trim. I cut the shell back at the wet sill in model coordinates, restored the emitting lobe on the two panes using the original 0.62 strength and RGB 1/0.43/0.075, and placed 41 real lenses along the glass with a clear door opening. I reduced the existing colored fairy multiplier from 1.85 to 1.35. The [Blender compositor](three/p56/glare.json) uses bloom at 2.8 with strength 0.22, fog glow at 3.2 with strength 0.045 and four streaks at 5 with strength 0.018. Previously the viewer admitted values as low as 0.018 into bloom. The new lobby pass gates highlights in linear light using the measured thresholds and a 0.15 transition on each side. Bloom and fog share the full-resolution five-stage blur, with 76% compact and 24% broad. Four diagonal streaks use a 0.74 falloff. This approximates the nodes. It does not duplicate Blender’s convolution kernels, sizes or iterative streaks exactly. The display LUT and exposure stay unchanged.
2. **Entrance canary.** Tried 20 wet stone tops with the same grout spacing, three low doorway lights and 21 small sill spill lights. Preserved the original B95 ground and fir receiver memberships. The side slabs picked up brown patches while the central crossing remained pale and bright. Entrance MAE rose from 22.63 to 26.01. Rejected sheet 26. The selected model retains the lit panes and sill bulbs with the earlier paving and its baked reflections. It has no new separately baked pavement bounce from those bulbs.
3. **Snow canary, starting from 1.** Added the new five-lobe canopy, a truss crest and rolled bus shelter cap. The canopy received the same shelter and fir fixtures as the old one. The canopy crop improved to 21.12, but the end of the neon crest went dark above the small chase lights. The shelter went brown, with its crop rising to 29.91. Rejected those two caps.
4. **Outer roofs and bank.** Kept the new canopy with a layered powder reflectance adjustment. Tested independent rolled forms at the west and east eaves, garland runs, billboard tops, south roof signs, neighboring apartment, alley and opposite curb. The canopy crop reached 16.40. The billboard rolls occluded too much of the structures, the east lip had a hot edge and the far curb grew too tall. The [surface comparison](three/p56/regions.py) measures changes inside projected triangle outlines for diagnosis only. It can include overlapping props. Applying all these shapes lost ground overall.
5. **Selected shapes and existing miniature lenses.** Retained the new canopy, apartment front cap and two pairs of foreground roof rolls from sheets 27 and 29. Kept Job 52’s other drifts and plowed banks. Restored a little more blue response on the older layered snow after correcting glare. I reused the original 713 handblown lens components, preserving their centers, with an outer glass envelope 1.32 times their size. Each gets the master’s linear 4/2.16/0.64 emission on its own surface. The original median width was 0.028 m, about 1.7 px along a horizontal axis at wide. Sampling the atlas alone lost many bright cores. The viewer carries these values on tiny constant emission maps. They add no synthetic point lights to the shader. The canopy, sill lights and canopy lenses follow the marquee fade.

| Pass | MAE | Upper row | Middle row | Lower row | p99 |
|---|---:|---|---|---|---:|
| [0 · Job 52](three/p56/score-0.png) | 25.310 | 29.18 / 35.55 / 28.58 | 20.57 / 18.21 / 27.85 | 25.37 / 21.02 / 21.45 | 148 |
| [1 · Glare and lit storefront](three/p56/score-1.png) | 24.232 | 28.90 / 35.19 / 30.11 | 18.67 / 16.40 / 27.46 | 23.78 / 17.51 / 20.07 | 150 |
| [2 · Wet entrance](three/p56/score-2.png) | 24.541 | 28.90 / 35.19 / 30.11 | 18.68 / 16.40 / 27.46 | 24.49 / 19.58 / 20.07 | 150 |
| [3 · Canopy and truss](three/p56/score-3.png) | 24.883 | 28.90 / 35.86 / 34.86 | 18.74 / 16.52 / 27.46 | 23.78 / 17.76 / 20.07 | 154 |
| [4 · Roof edges and banks](three/p56/score-4.png) | 25.012 | 32.49 / 36.38 / 30.34 | 18.78 / 15.88 / 29.56 | 23.37 / 17.43 / 20.87 | 150 |
| [5 · Final tuning](three/p56/score-5.png) | 23.762 | 28.85 / 34.91 / 28.67 | 18.62 / 15.67 / 26.85 | 22.52 / 17.23 / 20.54 | 148 |

## Light pools

The table uses the same fixed rectangles in each static frame. Bright warm area counts pixels with red over 145, green over 65 and red more than 28 above blue. Center and spread use weights of max(red − blue − 16, 0) × min(green / 70, 1). The shift is model minus reference, in pixels to the right and down. Spread is one standard deviation in each direction. A few orange points on a mostly blue roof can shift the centroid a long way. These are image comparisons and include colored objects, so a warm pixel alone does not establish a lamp’s contribution. RGB means, bounds and weighted summaries are in the [pool report](three/p56/pools-5.json).

| Area | Job 52 MAE | Selected MAE | Warm % ref / model | Center shift x,y | Spread x,y ref / model |
|---|---:|---:|---|---|---|
| roof behind neon | 21.59 | 22.80 | 0.0 / 0.0 | +44,+3 | 48,10 / 63,12 |
| right roof | 28.11 | 28.08 | 0.5 / 0.1 | +1,+9 | 12,15 / 11,16 |
| truss | 36.40 | 35.78 | 11.1 / 7.0 | -18,+6 | 88,78 / 82,86 |
| west roof | 31.85 | 31.07 | 0.2 / 1.0 | -10,+60 | 36,22 / 13,30 |
| left rail | 30.84 | 27.41 | 45.7 / 51.1 | +1,+2 | 85,38 / 86,37 |
| center rail | 28.69 | 28.17 | 15.5 / 15.6 | -15,+10 | 121,46 / 117,43 |
| right rail | 29.96 | 29.58 | 23.5 / 21.1 | -9,+4 | 100,37 / 98,37 |
| restrooms | 19.21 | 17.17 | 23.3 / 30.6 | +1,+0 | 92,61 / 92,60 |
| screen doors | 20.30 | 18.85 | 16.5 / 15.3 | -7,+2 | 174,70 / 172,70 |
| carpet | 13.73 | 11.27 | 22.1 / 20.8 | -7,+0 | 89,19 / 88,19 |
| counter | 23.42 | 22.08 | 32.4 / 31.2 | +6,+0 | 94,57 / 94,56 |
| tree | 22.43 | 20.93 | 31.6 / 30.0 | -1,+1 | 52,66 / 53,66 |
| canopy | 21.93 | 16.33 | 9.3 / 5.2 | -10,+0 | 104,37 / 101,40 |
| bus stop | 23.12 | 23.33 | 9.9 / 8.6 | -26,+6 | 48,42 / 47,37 |
| near bank | 9.40 | 7.67 | 0.4 / 0.8 | +33,+2 | 111,28 / 101,27 |
| entrance | 29.57 | 22.77 | 55.7 / 37.8 | +28,-9 | 90,32 / 84,31 |
| street | 9.83 | 7.79 | 1.8 / 2.0 | -32,+3 | 116,32 / 124,32 |
| far bank | 33.79 | 34.09 | 8.2 / 15.3 | -3,+6 | 59,26 / 45,23 |
| bottom left | 36.06 | 36.81 | 2.7 / 4.1 | +61,-36 | 27,27 / 104,9 |
| bottom right | 24.21 | 23.53 | 2.9 / 0.4 | +65,+57 | 81,70 / 43,71 |

## What still differs

**Entrance.** The warm fraction rose from 27.4% to 37.8%, still short of 55.7%. The pool is 28 px right and 9 px high. A [diagnostic using Job 52 surface IDs](three/p56/inspect52.py) puts the tinted storefront sample at RGB 150/69/40 before and 176/105/55 now, near the reference 169/100/52. Snow on the walk went from 181/170/153 to 173/162/145 against 181/143/114. The labels are approximate where geometry changed. The remaining gap is mainly the pale foreground spill. The rejected wet panels gave patchy direct light and baked gloss without view-dependent wet transmission. A future test could put broader sources at the foot of the jambs and share the wet ground receiver across the threshold.

**Fairy lights, stands and signs.** The [lens check](three/p56/lenscheck.py) found 702 usable projected centers above ground and in frame. A red peak over 205 within a 5 × 5 neighborhood occurred at 665 centers in the reference, 363 in Job 52, 355 in pass 1 and 667 in pass 5. The back run gave 353 / 154 / 356, front 147 / 88 / 146 and return 83 / 38 / 85 in reference / Job 52 / selected order. A neighbor can contribute a peak and some lenses are occluded. Mean peak red was 235.4 in the selection against 231.8. Mean red across the neighborhoods was 174.28 against 146.1. The bright cores are back but cover too much glass. A smaller envelope with better subpixel coverage could help. The left rail is too warm and the center rail's pool has the right area but sits left and low. The tree and counter pools have nearly the right spread and centers. The truss still lacks warm light. The roof behind the neon is dark at 58/82/137 against 73/91/142 after restricting glare. Fascia garlands and print placement and sharpness still differ. The upper middle remains the weakest tile at 34.91.

**Snow.** Canopy mean RGB is 164/147/157 against 167/147/157. The five lobes still look too smooth at their tips. The front lip hides some tiny chase lights and one end stays dark. The near bank improved but the far bank slipped. Reused drift lighting cannot reproduce all the camera-painted powder, crest shadows and roof ridges. There are dark sign backs at the foreground gap. The next snow test should separate the shadowing of individual crests.

## Files and verification

- The [bake source](three/p56/doors.blend) contains the 39 proposed forms. The [coverage report](three/p56/coverage.json) covers 190,298 triangles, 39 disjoint UV rectangles and a minimum area-equivalent density of 131 texels/m. No flipped charts. The curled lip includes 610 side or underside faces. [Receiver memberships](three/p56/memberships.json) record the original light links.
- [selected.py](three/p56/selected.py) made the editable selection after baking. It retains six new forms and scales the original lenses. A fresh render of that selection will differ from the viewer, which adds glass shells, clips snow at the sill in the shader and combines selected bakes with earlier maps. To reproduce the local viewer asset with the earlier Job 51, Job 52 and route files available, use [pack.py](three/p56/pack.py) with arguments `<job56 scratch> 27 29 --mixed --lenses`. The scratch directory is `Y:\Angelthump-archive\standby-3d-scratch\job56`. The installed experimental files are `shared/three-model.js`, `shared/three-materials.js` and `shared/three-post.js`. Pre-change copies are in `three/p56/before`.
- One RunPod allocation. I checked canary sheets 26 and 27 before continuing with 28 and 29. All four phase-zero logs and raw and cleaned OpenEXRs were checked, with 256 samples, active-camera gloss and OptiX denoising. The irradiance PNG check differed by at most one level. The settled charge was **$0.09532 of $0.60**. No top-up needed. I verified zero pods, zero volumes and $0/h at 00:15:34 and again at 00:18:58. [SHA-256 checks](three/p56/final-check.log) passed for 145 entries in MANIFEST, 51 in MASTER and 45 in the scratch BAKE manifest.
- Real-chat headless Edge QA at 1920 × 1080 used ports 18780–18782. The installed [wide](three/progress/56-6-look.png) had 38 people and matched pass 5's static capture within one level per channel. The [director](three/progress/56-7-director.png) at 2.0944× cleared the canopy. The [poll](three/progress/56-8-poll.png) at 3.9805× used an empty QA response, so a populated ballot remains unverified. The [counter](three/progress/56-9-counter.png) used perspective. Text stayed sharp. Some baubles show facets, some emotes pixelate and tiny accents can be too bright. No console, page or WebGL errors. Captures 6–9 verify the installation and add no changes.
- The loader reports 3,646,416,220 texture bytes, up from 3,445,089,308. The extra 201,326,912 bytes are about **192 MiB**, excluding render targets and driver overhead. No timing claims.
