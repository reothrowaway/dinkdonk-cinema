# 3D lobby GPU profile, 17 Dec 2026 (Claude)

Uncapped, real chat, branch `experimental/threejs-world`, off-screen Edge 2560x1440, RTX 3050 laptop GPU at its 75 W
cap (~1,670 MHz). Per-pass GPU timer (`tour.mjs ... passes`): each frame's GPU time is split at every three.js
`setRenderTarget`. Short `diag-lobby` tour (wide, zoom in, close, zoom out, wide).

## Where a lobby frame's GPU time goes (l1)

| Pass | GPU ms per frame | Share |
|---|---|---|
| 3D scene into the 4x MSAA half-float target (incl. resolve and HDR mip chain) | 9.1-11.4 | ~68 % |
| Glow (bloom): 12 blur passes at full 2560x1440 | 2.6-2.8 | ~18 % |
| Final pass (grade, wide resolve, streaks, AgX lookup) | 2.0-2.2 | ~14 % |
| Total | 13.8-16.3 | 42-49 % of the GPU at 30 fps, 83-98 % at 60 |

## Switches (one short run each, total GPU ms per frame)

| Run | Total | Saves |
|---|---|---|
| Base (l1) | 15.0 | - |
| No MSAA (l4-nomsaa) | 12.2 | 2.8 ms (edges get jaggy) |
| No HDR mip chain in the lobby (l4-lobbynomip) | 14.2 | 0.8 ms (the lobby never reads those mips) |
| No glow (l4-noblur) | 12.1 | 2.9 ms (look change; half-res glow would keep most of the saving) |

## Scene objects (l2, l3: hide one group at a time, scene pass)

- Only the main building model (`doorsRoot`, 5.9 M triangles, 365 meshes) matters: hiding it saves 8.2 of ~10 ms.
  Bus, cars, curb banks, street drifts and screens each cost under 1 ms (within run noise of about 1 ms).
- Inside it the cost is spread out: each big part costs 0.4-0.6 ms. Over-dense parts: nine snow drifts on signs,
  bus stop and parapets at 118,406 triangles each (~0.2-0.4 ms each, ~3 ms together), Tree 353 k (0.5 ms), Glass 333 k
  (0.9 ms), Claw 272 k (0.6 ms), Marquee 221 k (0.6 ms).

## Built (17 Dec 2026): half-res wide glow + no lobby mip chain (`shared/three-post.js`)

| Room (diag tour, uncapped) | Before GPU ms/frame | After | Saves |
|---|---|---|---|
| Lobby | 15.4 (glow 2.65, final 2.10) | 12.9 (glow 1.33, final 1.82) | 2.5 ms, -16 % |
| Auditorium | 8.4 (glow 2.48) | 7.7 (glow 1.51) | 0.7 ms, -9 % |

Glow radii 1-2 (the filament core) stay full-res; radii 4-32 run at half resolution. `?halfglow=0` and `?lobbymips=1`
switch back. Look checked with labeled before/after stills (`out/glow/`): marquee neon, stars, sconces unchanged.
