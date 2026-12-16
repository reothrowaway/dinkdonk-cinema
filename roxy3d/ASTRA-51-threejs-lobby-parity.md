# Astra job 51: three.js lobby: parity with the old lobby (lights, snow, re-bake) (16 Dec 2026)

Branch `experimental/threejs-world`, worktree `standby-3d`, Codex Fast. Start after job 50 is done (same files).
Owner, 16 Dec 2026: **reach parity with the old (approved) Christmas lobby first**; only afterwards, in a separate job,
make the outside darker and colder. His words on what the old lobby has: "warm colors, well lit, but lit on their own
spots, not like global illumination, illuminated because there's so many lights inside, from the trees, from the
stands ... that gives it more life"; the 3D outside now "seems like there's a really bright full moon". Snow on the
roofs and the illumination are his named gaps. Decision 10 stands: **full 3D, no plate projection** anywhere.
No speed tests. Numbered progress pictures to `roxy3d/three/progress/51-<n>-<what>.png`.

## Why job 50's look passes failed (independent Opus review, Claude checked)

Not framing (edge-map block matching: 0,0 offset in 55/63 tiles) and not global tone (best per-channel curve only
30.2 -> 28.7; light is in the wrong places):

A. **Camera-paint materials were stripped from the bake** (~8-10 MAE): `p48/measured.txt` lists 54 objects whose
   material is fixed-camera paint (roof/cap snow "packed powder", the roof-line garlands with fairy lights, velvet bows,
   glass-bay pendant and mini lights, the left brick apartment facade and fire escapes, one-sheet frames, forecourt and
   alley masonry). `route/bake46.py:29-47` cut their Base Color and Emission and put flat colors in (snow flat
   (.84,.9,.98)); the fairy lights emit nothing; "snow caught on roof" is a 258-triangle flat sheet.
B. **Hand-made light in the shader** (~3-5): `three-materials.js:223-324` adds `fillLight` everywhere, replaces baked
   snow light with procedural powder, fakes wet-road sheen; darks lifted and desaturated (plate darks (41,18,15) vs
   (58,33,33)); four lobby light sheets average 0.002-0.011 linear, so there the fill IS the picture.
C. **Lightmap UVs and density** (~2-3): `atlas.py` box projection overlaps folded meshes (garlands, fir, bows, palms);
   terrain ~4 texels/m, outer roofs ~21; sheet 0 holds terrain, sky dome, roof snow, carpet and the cinema slab.
D. **Glow** (~2-3): no fog-glow halo; bloom 0.15 with high threshold. E. **Reflections** (~1-2): static gloss bake.
F. **Exposure/AgX** (<=1.5): plate exposure +0.25 and the scene's AgX look. G. Risks: no `Circuits.set(0)` in the
   bake (marquee/neon state as saved), geometry read with viewport settings (render-only modifiers/subdivision).

## Do

1. **Fix the scoring first** (page, free): score against `roxy3d/out10x9/full@2x.png` at light-loop phase 0 (not
   `lit_bg`, which is the temporal minimum with emission off), snowfall off, live chatters/labels/vehicles/snowman and
   page-only extras masked for the score (screenshots still real chat). Realistic target **~12** (a low-sample Cycles
   render of the same scene scored 11.5).
2. **Rebuild the 54 camera-paint objects as real 3D** in a copy of the lobby master: displaced/sculpted snow drifts and
   caps with a proper snow material (soft shading, lavender/amber like the plate), real emissive bulbs on the garlands
   and pendants, real materials for bows, facade and masonry. Research references as needed (AGENTS design workflow
   step 1 for anything new; this is matching existing approved art, so no ImageGen drafts unless a part has no
   reference).
3. **Re-bake on RunPod** in one run with 2: lightmap-style unwrap (no box projection; no overlaps), >= 40 texels/m for
   roof snow, street, sidewalk and carpet (or more sheets), `Circuits.set(0)`, geometry with render settings
   (render-level modifiers/subdivision), light-linking and exclusions preserved as in job 46. Budget for this job
   **$3.00** (job total cap $10; spent $1.14). Canary first, delete pods/volumes, confirm $0/h, note the spend.
4. **Then remove the hand lighting**: drop `fillLight`, the powder override and the fake wet road; keep only what the bake
   lacks.
5. **Glow**: full-resolution bloom chain, lower threshold, larger radius, tuned to Blender's glare on the restored
   emitters. **Tone**: exposure +0.25 and the plate's AgX contrast look.
6. **Reflections** for the wet street and glass if cheap (planar or screen-space), else a camera-view glossy bake.
7. Score after each step; one side-by-side `roxy3d/three/p51/score-<n>.png` with the region table; say what each step
   changed. Close-ups (director, poll, counter) must stay sharp.

## Deliver

`roxy3d/NOTES-51-threejs-parity.md`, the score images, progress pictures, the new master and bake files (local, with
manifests). Live files untouched; nothing shipped; no commit (Claude commits); no PROGRESS edit; ports 18780-18789;
stop processes and pods by ID; big temporary data on `Y:\Angelthump-archive\standby-3d-scratch`; stop at 90% Codex
weekly usage.

End with one line: `STATUS: DONE` (or `STATUS: PARTIAL - <why>` / `STATUS: BLOCKED - <why>`).
