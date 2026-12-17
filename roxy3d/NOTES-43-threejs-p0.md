# Job 43 · Christmas three.js P0 · 16 Dec 2026

**P1 lobby master — [xmas_doors30b.blend](three/src/xmasdoors30/xmas_doors30b.blend).** Export this scene alone. It includes the three shipped door revisions, wreaths, garlands and updated trim. Preserve the approved 2× plates through director and poll zooms. Test projected geometry, named moving nodes, nine exported landmarks, the job 42 sampler, real chat and GL performance before funding any bake pass.

## Sources and registration

[40 verified sources](three/src/MANIFEST.sha256) · [Inventory](three/p0/inventory.json) · [Measurements](three/p0/summary.json) · [Pack checks](three/p0/checks.json)

Rechecked every copy-time digest against the NAS or local original. Removed bytecode and disabled its creation in the P0 scripts. [Verification](three/p0/check.py) now checks the pinned manifest and rejects missing, extra or changed files. All five scenes opened in background Blender 5.2.3 with packed textures and no linked libraries.

| Input | Objects | Evaluated triangles | Materials | Lights / receiver sets | Images |
|---|---:|---:|---:|---:|---:|
| P1 doors30b | 8,177 | 6,301,201 | 900 | 383 / 32 | 22 |
| 09c historical base | 8,168 | 6,172,253 | 893 | 383 / 32 | 22 |
| Auditorium aud03 | 3,272 | 1,218,240 | 102 | 143 / 23 | 7 |
| Flight A / B | 8,536 / 3,287 | 6,379,839 / 1,218,384 | 927 / 105 | 388 / 32 and 143 / 23 | 22 / 7 |

Room masters use orthographic (60°,0°,45°), zero shift, AUTO fit, scales 22.62741661 and 32. Saved 1280×720 and 1920×1080, production 3840×2160, seed 26, Cycles OptiX 256 samples, minimum 32, adaptive 0.012, AgX. Maximum page error below 0.00005 px over 48 grid points per camera.

[Doors30b comparison](three/p0/lobby-compare-doors30.png) · [09c](three/p0/lobby-compare.png) · [Auditorium](three/p0/aud-compare.png) · [Regional errors](three/p0/regions.json)

Frame 1, 640×360, 12 samples, same static-group visibility for both lobby previews. All align best at zero offset. Doors30b RGB MAE 11.50/255 versus 11.53 for 09c and 8.49 for the auditorium. Lobby residuals include counter, queue and shelter cutouts, temporal light minima and snow. Auditorium differences include restored exterior slate and low-sample shadows. These checks confirm registration. The live plates remain the visual reference.

## Walker depth

[Rebuild script](three/p0/depth.py) · [Input, script and output SHA-256](three/p0/depth.json) · [Archived recipe SHA-256](three/p0/depth-recipes.json)

- **Lobby** — 09c `xmas/prod09/production.blend` → winter_final_depth26.py and winter_final_layers26.py → winter09_prod_pack.py. [Job 30](NOTES-30.md) changed 44 pack files. [Job 29](NOTES-29.md) changed five poll files. All 2,516 current entries passed. [lobby-depth.mjs](tools/lobby-depth.mjs) with `--xmas` combines 320 fixed placements from 432 into out10x9depth. Both 2× masks, foreground and pieces.json rebuilt byte-identically.
- **Auditorium** — `xmas/styled_xmas_aud03.blend`, frames 1 up and 2 down → winter_aud_depth26.py coverage and bands → winter_aud_pack26.py with draft 15 masks and film polygon. All 10,289 hashes passed. [room-depth.mjs](tools/room-depth.mjs) uses 237 draft 16 slices. Both depths reproduced exactly at 1× and 2×. Zero of 3,875,108 opaque 2× samples differed from the plate. Both rebuilds ran on isolated copies.

## P1b and P6

**Keep both roots resident and toggle visibility.** The suggested Blender offset (3.35,21.747348,0) aligns seam positions but leaves overlapping geometry. Translate B cameras and actors with its root. Draw only the active root, swapping in darkness at A1100 → B1 and reversing on return. Measure both resident during P1b. No simultaneous room draw is needed.

[Route](three/p0/route.json) · [Decoded cut](three/p0/cut.json) · [View check](three/p0/views.py) · [Ray hits](three/p0/views.json)

The signed Christmas bundle selects round03 A and round02 B, with round03 vehicle tables. Original flight trim stays. 1920×1080 at 30 fps, 64 samples, 1.25-frame color shutter. Preserve endpoint plates A1 and B471–500. All 1,600 shipped views and projections match v11 exactly. Both rigs match within 0.000003 units. The cut is black at the 99th percentile. Of 144 camera rays per evaluated pose, 19 hit street surfaces at A450, 116 hallway meshes at B60, 134 screen or wall at B350 and four seat meshes at B460. This samples geometry, not full-route material fidelity.

## Browser checks

[Probe](three/probe/probe.html) · [OBS 32.2.2 / CEF 127](three/p0/obs-animated.json) · [Headless Edge 159](three/p0/edge-animated.json)

Both used RTX 3050 D3D11 WebGL2, texture edge 16,384, 2,048 array layers, S3TC/sRGB, BPTC, RGTC, parallel compile, timer queries, float color and linear filtering, context loss and OffscreenCanvas. ETC and ASTC unavailable. Only Edge returned a WebGPU adapter. Both passed bitmap resize and decoded every frame with matching hashes and delays. AlienPls GIF hit the isolated standby server’s actual emote cache (128 frames, 6.4 s). Local assets/cpMOP.webp had 15 frames, 380 ms. AitherWave was static. Port 18784 and all test PIDs cleared. Portable OBS logged two leaks at shutdown.

## Job 43b · B60 RunPod test · 16 Dec 2026

[Original local attempt](three/p0/bake.log) failed with black RGB after OptiX errors (80.16 s wall, 50.05 s sampling, [4,320 MiB peak](three/p0/gpu.csv)).

[Report and timings](three/p0/bake-runpod/REPORT.md) · [Raw](three/p0/bake-runpod/raw.exr) ([PNG](three/p0/bake-runpod/raw.png)) · [OptiX](three/p0/bake-runpod/denoised.exr) ([PNG](three/p0/bake-runpod/denoised.png))

One RTX 4090, US-IL-1, $0.89/h. The same 4096² RouteUV corridor sheet (64/16, 0.03, 16 px extension) took 45.15 s in Blender, 3,906 MiB peak. Saved raw linear RGB before guided OptiX. Both EXRs passed independent hash, finite and non-black checks. Zero Cycles errors. The wrapper rejected an unrelated HIP warning after validation. Rechecked the fallback downloads and fixed the filter offline. 5m01s through deletion, $0.07244 charged. Zero pods, volumes and hourly spend.

**21–34 sheets for moves only** (6–10 street, 4–6 lobby, 1–2 passage, 8–12 hall, 2–4 other angles). Director and poll zooms retain the projected plates. Allow 448–725 MiB BC7 with mips. Estimate **18–34 min, $0.27–0.51** for similar sheets on this GPU with 3–4 staggered workers and concurrent downloads of both EXRs. Scaling is untested.
