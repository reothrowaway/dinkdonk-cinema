# Job 51 · Christmas lobby parity · 16 Dec 2026

Worktree `standby-3d` on `experimental/threejs-world`, starting at `996ceec135165c4b1a068f51fdacc443206350ef`. This is the existing approved Christmas set. The goal here is the original exterior. The darker, colder revision belongs to a later job. No new design brief, ImageGen, plate projection, speed run, live page edit, deployment, package, commit or PROGRESS change.

**Partial.** [Final comparison and region table](three/p51/score-21.png) · [Starting comparison](three/p51/score-1.png) · [Editable master](three/p51/lobby-51.blend)

The installed experimental page scored **27.679** against **28.815** for Job 50 under the corrected method. The target was about **12**. The center improved from 22.91 to 18.21. The upper right regressed from 31.07 to 38.48. The largest differences are the snow edges, the distribution of warm spill and shadows across the roofs, and the contrast around the truss. There are small dark patches at the left roof return. The 99th percentile channel error rose from 137 to 153. This is not parity. Keep the colder exterior change separate.

| Region | Left | Center | Right |
|---|---:|---:|---:|
| Top | 33.98 | 37.47 | 38.48 |
| Middle | 19.92 | 18.21 | 28.69 |
| Bottom | 27.07 | 20.49 | 24.80 |

## Model

[Editable Blender master](three/p51/lobby-51.blend) · [material log](three/p51/materials.json) · [geometry builder](three/p51/master.py) · [circuit settings](three/p51/circuits.json)

Verified the doors30b input against the Job 43 SHA-256 list. Used Blender 5.2.3 and the original `winter_render26.Circuits` with the marquee and claw metadata from Brief 104. Applied phase 0, render flags, render subdivisions and curve resolutions with simplification off. The source had no mismatched modifier switches or subdivision levels. The saved source view said AgX None at 0 stops. I tested Medium High Contrast first. The final master uses the source AgX base contrast at +0.25.

All 54 camera-paint names in the Job 48 measurement list are accounted for. Eight were empty loops and tails. Reused the authored velvet folds on the return rail, with a red cloth shader. Replaced the flat roof faces with a displaced snow grid, retained the notch, varied the cap surfaces and added snow grain with a bump node. Foliage, wire, cast iron, paving, brick, poster recesses and bronze rails use physical materials. Added 919 emissive colored bulbs to the garland and pendant paths. The original modeled lenses and spruce sprays remain. The material log includes disabled objects that shared those materials.

## Lightmaps

[Chart builder](three/p51/unwrap.cjs) · [packer](three/p51/packuv.py) · [coverage](three/p51/coverage.json) · [thin faces](three/p51/thin.json)

The UV builder grows each chart along shared edges in the seed triangle's tangent frame. It rejects folds, material boundaries and triangle intersections before packing. It rotates narrow islands onto principal axes when that saves room. Charts are packed in separate rectangles with padding. No box projection. The final pass groups similar receiver memberships to avoid repeating Cycles scene preparation. All 4,770,428 input triangles were assigned across 26 sheets. The source has 40,209 zero-area triangles and 2,840 further triangles with zero representable UV area at float32 precision. Those total 0.266 mm² in world space, primarily door and trim slivers. The overlap test runs before float32 storage. There is no independent exact post-quantization overlap proof.

The light sheets are 2048² and base sheets are 4096². The critical-surface coverage report lists nominal density and minimum area-equivalent density on triangles over 5e-8 m², including the 40.1 texel/m terrain and 46.3 texel/m minimum on the roof caps. The long curb, sidewalk and snow cover are split. Original print resolution is retained. The final meshopt GLB has 4,681,876 unique triangles including 30 dressing objects from the route export, and omits the three loose rain sets suppressed in the Christmas viewer. The auxiliary dressing keeps its Job 46 maps. The main room uses new UVs and lighting.

## Measurement

Read `out10x9/full@2x.png` only in offline scoring. Composite against the same dark background as Job 50 and reduce bilinearly to 1920 × 1080. The comparison shows the real-chat page next to the reference. The score uses the full static color buffer from a second draw before page overlays and actors, without traffic, flakes or the page snowman. This excludes the foreground by render layer, without ignoring the underlying room pixels. No registration shift, image fitting or error-based mask. The old model uses its saved light state, with no phase control for its baked textures. The replacement uses the authored phase-zero state. Both use a wide fixed camera, filters off and the model clock at zero for scoring.



## What the camera tests found

The first two sheets passed numeric checks while the complete scene failed visually. A large group of closed meshes had negative signed volume. The street, carpet and structural slab had their top faces pointing down. Cycles was baking irradiance inside the solids. The snow above the street is a separate open surface. I corrected winding in world space on the bake copies, after setting the UV loops. I also oriented the open horizontal snow meshes upward. The export remains double-sided. The carpet’s mean linear RGB irradiance on 10,000 area-weighted top-face samples changed from (0.00012, 0.00005, 0.00002) to (1.4002, 0.7869, 0.3469). The transparent walk snow was writing black over the lit pavement. Its cutouts now let the underlying real slabs show.

The conversion originally colored the fir’s ornaments and lamp filaments as needles. The editable assembly restores them. The viewer separates these finishes and keeps emission on the physical tiny lenses, skylights, neon and bulbs where the atlas loses them. Some thin printed decals need a minimum diffuse value. These material corrections are local to those surfaces. The lobby bypasses the old global fill, trigonometric snow replacement and procedural road reflections. Route A still has its own previous treatment. Camera-view glossy maps keep the lit street and glazing inexpensive, but highlights cannot move with the viewer.

Each blur pass runs at the full render target dimensions. Five separable stages use tap spacing of 1, 2, 4, 8 and 16 pixels. The first stage gates highlights between 0.018 and 0.19 linear. The display LUT contains only numeric RGB ramps through Blender’s view transform, 64 samples along each axis. The approved art is never a runtime input. The shader interpolates the two nearest blue slices and keeps display-referred overlays out of the grade.

## Scores

Lower is better. Each pair includes a 3 × 3 region table. The first combined pass measures geometry, materials and baking together. The move to the corrected normals also includes changes to the light coverage of the roof returns. Neither difference isolates a single change.

| Pass | RGB MAE | Change from previous | What changed |
|---|---:|---:|---|
| [1](three/p51/score-1.png) | 28.815 | — | Job 50 under the corrected score. The old light textures have no phase selector. |
| [2](three/p51/score-2.png) | 29.209 | +0.394 | New materials, chart layout and phase-zero bake together. Old shader lighting still on. |
| [3](three/p51/score-3.png) | 67.169 | +37.960 | Removed the fill, shader snow, extra powder mesh and wet-road effects. Gloss off. |
| [4](three/p51/score-4.png) | 62.884 | -4.285 | Added the wider glow and the first AgX approximation at +0.25. |
| [5](three/p51/score-5.png) | 62.761 | -0.123 | Added the camera-view glossy pass. The unlit floor and roofs made this attempt unusable. |
| [6](three/p51/score-6.png) | 44.696 | -18.065 | Repaired inward-facing receivers and roof coverage, retaining the same display settings. |
| [7](three/p51/score-7.png) | 31.875 | -12.821 | Used Blender’s sampled AgX Medium High Contrast instead of the log approximation. |
| [8](three/p51/score-8.png) | 39.718 | +7.843 | Tested lower gain on diffuse, gloss, bulbs and bloom. Lost too much interior light. Rejected. |
| [9](three/p51/score-9.png) | 31.096 | -8.622 | Restored the pass levels and the source AgX base look at +0.25. |
| [10](three/p51/score-10.png) | 29.875 | -1.221 | Separated the real tree lights, ornaments, printed decals, lamp lenses and fixture finishes. |
| [11](three/p51/score-11.png) | 29.501 | -0.374 | Added the truss backing, raised skylights and linked drifts at the roof edges. |
| [12](three/p51/score-12.png) | 28.912 | -0.589 | Cut out transparent snow above lit paving and restored the cyan glass envelope of the neon. |
| [13](three/p51/score-13.png) | 28.921 | +0.009 | Shared one drift mesh across the repeated caps at native or higher texel density. |
| [14](three/p51/score-14.png) | 29.333 | +0.412 | Baked the exposed rounded caps with coarse and fine relief, roof fixture spill and the truss in place. |
| [15](three/p51/score-15.png) | 27.701 | −1.632 | Balanced the layered snow material, the emissive lenses and the glow strength. |
| [16](three/p51/score-16.png) | 27.679 | −0.022 | Mixed compact and wide halos and limited the ink correction to the two rooftop decals. The difference is small. |
| [20](three/p51/score-20.png) | 27.679 | 0.000 | Tagged the decals in the GLB and checked the staged modules. |
| [21](three/p51/score-21.png) | 27.679 | 0.000 | Loaded the installed modules directly without intercepting their requests. |

## QA and limits

[Wide](three/progress/51-21-look.png) · [Director](three/progress/51-22-director.png) · [Poll](three/progress/51-23-poll.png) · [Counter](three/progress/51-24-counter.png)

The 1920 × 1080 captures used the isolated test server, real chat relay and headless Edge on 18784–18786. The wide frame had 52 people. The director reached 2.09× and the poll reached 3.98×. QA forced the empty poll response to check the waiting sign. No populated ballot was checked. The counter uses the perspective camera. Poll and menu text remain legible. Some spheres have visible facets and source emotes pixelate close up. No page error, console error, fallback or WebGL error appeared in the final run. The display kept the configured resolution. Texture allocation reported by the loader is 3,445,089,116 bytes before framebuffers and driver overhead. The glow uses three full-resolution half-float targets, about 47.5 MiB at 1080p. No performance tests, auditorium pass or flight pass.

## Local handoff

The [editable assembly](three/p51/lobby-51.blend) and [viewer GLB](three/p51/lobby.glb) are local. The assembly adds a dark backing to the open truss and repeats the existing five-drift snow form as an actual mesh. The GLB contains 13 additional linked instances of the one 118,406-triangle drift mesh. Their scales never exceed one. These pieces reuse the source lightmap. Their irradiance is not unique per location. The roof bake saw the larger continuous trim before it was divided into linked sections. The emitter finishes added after the main bake have no separately recomputed indirect bounce on the older sheets.

- [Master manifest](three/p51/MASTER.sha256) covers the edited Blender files, source scripts, material changes and bake inputs. [Runtime manifest](three/p51/MANIFEST.sha256) includes the GLB and referenced assets, including original ink and shared route A dependencies. Keep the existing route and auxiliary model directories.
- Scratch is `Y:\Angelthump-archive\standby-3d-scratch\job51`. The final `BAKE-FINAL.sha256` is relative to that folder. It covers the mesh, UV atlas, plan and returned maps, logs and verification records. The complete bake was repaired in stages. Sheets 0–8 use `caps/results` from `winter-final.blend`. Sheets 9–25 use `fix/results` from `roof3.blend`. The original rejected results are separate. The first and second complete sets are not cumulative layers.
- For reproducibility, the retained inputs for 22 and 24 are in `INPUTS3.sha256`. The rest of the corrected batch used `INPUTS3-rest.sha256` with the upward open road surface. The nine final cap inputs are in `INPUTS4.sha256`. All 26 use the same charts, 256 samples, linked receivers, phase zero, diffuse direct and indirect passes, active-camera glossy and OptiX denoising. The base, irradiance, gloss and emission PNGs use the square-root encoding from Job 46.
- Blender reported 512 unreleased bytes on exit for sheet 25 after writing and validating it. I verified the single exit diagnostic separately, restored the full log as `cycles.full.log` and matched its SHA-256 to the remote original. Independent EXR decoding and PNG comparisons passed. The transport log excludes that last line.

- [Verified records](three/p51/final-check.log) cover the final hashes and sheet assignment. The scripts in the local job folder are working records for this workstation. The new viewer needs the ignored p51 files as well as the three experimental JS changes. A Git checkout by itself does not contain the new model. The old route maps remain in place.
- RunPod charged **$1.18054** by balance difference, below the owner's **$2.00** limit. The balance moved from $2.56497 to $1.38443 after billing caught up. All job pods were deleted, no volumes remain and the final rate was $0/h. No more funds are needed for this handoff. The first slower allocation was stopped early. The full bake and its two repair runs each had a canary gate. This took multiple allocations instead of the planned single run.
- Changed only `shared/three-model.js`, `shared/three-materials.js`, `shared/three-post.js` and this note outside the ignored job assets. Backups are in `three/p51/before`. The current branch is uncommitted for Claude. Neither the live lobby nor the auditorium HTML changed.
