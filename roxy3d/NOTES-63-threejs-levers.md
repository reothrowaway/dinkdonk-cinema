# Job 63 · Christmas lobby parity · 17 Dec 2026

**Step 5 selected. MAE fell from 21.208 to 21.179**. The target near 12 remains unmet. The three forecast gains in job 58 were estimates. This test did not reproduce them.

[Selected comparison](three/p63/score-5.png) · [Installed wide](three/progress/63-7-look.png) · [Director](three/progress/63-8-director.png) · [Poll](three/progress/63-9-poll.png) · [Counter](three/progress/63-10-counter.png)

## Six scored changes

I recaptured the unchanged lobby first. The same phase-zero static buffer as jobs 51–58 scored 21.208 again. The reference is `out10x9/full@2x.png` reduced to 1920 × 1080. The comparison pictures include real chat. The numbers use all pixels of the separate static RGB draw at wide framing with filters off, before occupants, labels, traffic, flakes and other page overlays. No plate in the viewer, alignment adjustment or error mask. Each tile covers 640 × 360 pixels. Lower is better.

| Pass | MAE | Top L / C / R | Middle L / C / R | Bottom L / C / R | p99 |
|---|---:|---|---|---|---:|
| [0 · Baseline](three/p63/score-0.png) | 21.208 | 26.60 / 26.07 / 25.05 | 17.42 / 14.45 / 24.73 | 22.02 / 14.59 / 19.94 | 138 |
| [1 · West replacement](three/p63/score-1.png) | 21.896 | 30.43 / 28.22 / 25.05 | 17.63 / 14.45 / 24.73 | 22.02 / 14.59 / 19.94 | 141 |
| [2 · Individual caps](three/p63/score-2.png) | 21.219 | 26.65 / 26.12 / 25.05 | 17.42 / 14.45 / 24.73 | 22.02 / 14.59 / 19.94 | 138 |
| [3 · Raised cornice](three/p63/score-3.png) | 21.725 | 29.14 / 28.13 / 25.05 | 17.48 / 14.45 / 24.73 | 22.02 / 14.59 / 19.94 | 141 |
| [4 · Full trim and openings](three/p63/score-4.png) | 21.766 | 26.48 / 27.92 / 28.07 | 17.42 / 14.45 / 25.00 | 22.02 / 14.59 / 19.94 | 137 |
| [5 · West sign and rail](three/p63/score-5.png) | 21.179 | 26.44 / 25.97 / 25.05 | 17.42 / 14.45 / 24.73 | 22.02 / 14.59 / 19.94 | 138 |
| [6 · HDR and two angles](three/p63/score-6.png) | 21.187 | 26.44 / 25.97 / 25.05 | 17.42 / 14.45 / 24.73 | 22.02 / 14.66 / 19.94 | 138 |

### 1 · Roof edges

The west canary failed. I retained the job 58 roof. [Comparison](three/p63/roof-1.png) · [Receiver mesh builder](three/p63/surfaces.py) · [Phase-zero master](three/p63/doors.blend) · [Light links](three/p63/memberships.json) · [Chart check](three/p63/coverage.json)

- The canary replaces the west deck, gutter, return, two sign crests and five individual stack caps. I kept the original D4 vents, chimney pots and skylights, D7 and D8 signs, lamps, braces and supports in the scene. The new receivers inherit the original roof links. Ten disjoint charts on sheet 30 have their own lighting. Mean red irradiance over the five cap rectangles ranged from 0.020 to 0.834 [in the EXR](three/p63/results/doors-30-up/validated.json). The bake master includes revised cornice lights and local spill from the sign lamps and wells. It uses the job 58 rig at phase zero. It does not reconstruct the painted snow emission.
- Step 1 raised error 0.688. The lowered deck revealed dark utility runs. The bright lip covered too much of the fir. The west crop rose from 26.82 to 28.99 and the left rail from 23.61 to 27.71. The raw bake is visibly noisy. The renderer uses the constant powder base and a blue scattering approximation over the baked response.
- Step 2 kept just the new stack and billboard caps over the old roof and raised the sign crests. It lost 0.011 against the baseline. Step 3 raised the deck and cornice around the existing fixtures, restoring the old rail and crowns. It lost 0.517. The two height variants reuse sheet 30, so the altered silhouettes do not have recomputed bounce. Neither justified expanding the bake. The cinema deck, truss crest and parapets are modeled and charted on sheet 31 in the test master. I left that sheet unbaked under the brief’s canary rule.

### 2 · Local detail

- Step 4 started again from the unchanged roof. I reused the archived branches, folded loops, tails, gold lettering and sign edge geometry, with 82 differently colored miniature lenses on the two runs. I opened the truss by dropping its added infill in the viewer. [The result](three/p63/roof-4.png) showed a bright roof behind the letters, unlike the dark space behind much of the original neon. Some doubled bows stuck out. Truss MAE rose from 31.19 to 37.93. Overall loss was 0.558.
- Step 5 kept the west sign print treatment, a thin gold face on the original raised lettering, and 21 colored bulbs with less light on the left rail. This gained **0.029**. Left rail MAE fell from 23.61 to 23.42 and center rail from 22.39 to 22.29. Bright warm coverage on the left is still 56.5% versus 45.7% in the reference. The fir expansion, extra bows, weatherstrip and truss cutout are excluded. [Detail builder](three/p63/detail.py) · [Step 5](three/p63/roof-5.png)

### 3 · Entrance light and reflections

Step 6 added the entrance probe to step 5. MAE rose **0.008** to 21.187. The entrance crop rose from 15.31 to 15.56, with RGB 163 / 119 / 90 versus 161 / 115 / 84 in the reference. I left this change out of the selected viewer.

I tested five slab tops (.038 to .046, even numbers, previously sheet 22) and the two tinted storefront panes (sheet 25). The receiver patches sit 0.3 mm off the faces and use the originals’ materials and light links. The [new sheet 32](three/p63/results/doors-32-up/validated.json) contains all seven patches at 172 texels/m. The test master includes the proposed roof and its lights, so it differs from the original rig. This is a local probe test. It does not isolate clipping alone or establish how much clipping affects the rest of the room.

With both Cycles sample clamps disabled, the separate direct and indirect RGB EXRs peaked at 31.924 and 36.543. On the central slab, mean direct light was 8.107 / 5.291 / 2.798 and mean bounce was 0.113 / 0.062 / 0.027. Over the five inset slab rectangles, 24.01–57.97% of direct channel samples exceeded 4, compared with 0.68–1.12% on glass. Over 4 was rare for bounce (0.01–0.14%). The active-camera gloss and a second direction rotated 0.68 radians around the doorway had peaks of 6.542 and 3.176. Mean red on the central slab changed from 0.181 to 0.601 and on the left pane from 0.007 to 0.048. Both angles produced distinct maps.

The [encoder](three/p63/encode.py) lightly filters raw noise and stores four 512-row bands at native UV density, with a separate logarithmic range per band. [Mean absolute encoding errors](three/p63/hdr.json) were 0.00465 direct, 0.00065 indirect and below 0.00030 for each gloss band. Step 6 adds direct and bounce before the existing canopy transmission on stone and interpolates the two glossy directions by camera azimuth on stone and glass. The wide score samples the first angle. I verified the second angle in the returned maps only. The extra texture cost 16 MiB. No full-room bake was attempted.

## Verification and handoff

The automatic approval review rejected the RunPod launch because it would have transferred the unpublished Blender scene and bake inputs to an external provider. No upload took place. I used local headless Blender 5.2.3 and Cycles OptiX on the RTX 3050 for these two sheets with 128 samples, 2048² lightmaps and no denoiser. The previous cloud runs used 256 samples and guided denoising. Both passes used the approved camera and light-loop phase for the primary view. [Local bake driver](three/p63/offline.py) · [Validation](three/p63/validate.py)

The first local setup stopped before sampling because it lacked the circuit file. I copied that input from p51. Blender reported a DIFFUSE image user-count error between the west passes when the temporary image was released. Both EXRs reopened, matched Blender’s floating-point buffers, passed independent finite and range checks and agreed with the encoded maps to within one level. I retained the temporary images through the entrance pass. No timing claims.

- **RunPod spend $0.00 of $0.80**. Both read-only inventories showed $0.89223, zero pods, zero network volumes and $0/h. Last check 03:02 UTC. The unused bundle remains under `Y:\Angelthump-archive\standby-3d-scratch\job63`. No lever stopped for cost. As a rough planning allowance, a separate one-sheet follow-up might cost $0.07–0.12 including startup, based on jobs 43b and 56. This is unmeasured. The roof stopped for lack of gain. Codex weekly usage was 40%.
- Real chat on isolated ports 18780–18782 in headless Edge. The installed wide had 58 people and repeated step 5 within one channel level. All eight captures closed without browser, page or WebGL errors. The director reached 2.078× during the canopy fade. Bubbles overlapped in the crowd. The 3.979× poll used the QA waiting message, so a populated ballot was outside this check. Counter text stayed legible in perspective. Some baubles look faceted and emotes pixelate close up. [Checks](three/p63/checks.png)
- [Verification](three/p63/final-check.log) covered [150 runtime files](three/p63/MANIFEST.sha256), [47 build and master files](three/p63/MASTER.sha256), [17 bake files](three/p63/BAKE.sha256) and [48 QA files](three/p63/QA.sha256). The loader reports 3,646,416,540 texture bytes, up 320. The selected [GLB](three/p63/lobby.glb) grew by 5,581,364 bytes, mainly the 82,580 triangles in the gold lettering and rule. This is a small visual improvement for the extra geometry.
- The selected viewer uses the job 58 assembly with the step 5 additions from [pack.py](three/p63/pack.py) and [detail.py](three/p63/detail.py). Rebuild locally with `pack.py --detail --west` from the saved inputs. Keep the earlier asset directories. The bake master is an experimental receiver study. It includes the rejected roof and the test patches, and is separate from the selected GLB. The six command argument sets in order are `30`, `30 --caps`, `30 --lift`, `--detail`, `--detail --west` and `--detail --west --hdr`. Rebuilding another step overwrites the local GLB, so use a separate staging copy for comparisons.
- Worktree `standby-3d` on `experimental/threejs-world`, started at `55a8458f`. HEAD moved to `dc40cb9d` during the separate job 64. I changed only `shared/three-materials.js`, `shared/three-model.js` and this note outside ignored local evidence. I backed up both modules in `three/p63/before`, checked syntax and swapped them in. Job 64 owns its page and crowd changes. No speed tests, live page edits, commit, deployment, package or PROGRESS change.



