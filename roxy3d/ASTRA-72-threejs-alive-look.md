# Astra job 72: three.js lobby: the "alive, warm, lit by many sources" look, judged by eye (17 Dec 2026)

Resume of the job 63/65 session. Jobs 51-63 chased the pixel score (MAE) and it rejected by-eye improvements. The owner
judges by eye: the old lobby is "warm colors, well lit, but lit on their own spots ... from the trees, from the
stands, from a lot of different places"; he named the illumination and the snow on the roofs. An independent Opus art
review (Claude checked it) ranked what a viewer notices first. **Judge every step side by side with
`out10x9/full@2x.png` by eye** (wide view and a director close-up, same framing), keep the MAE only as a guard (no big
regression inside), and keep the colder outside (`?night=clear`) as it is.

1. **Glow** (biggest gap, page-side): selective bloom on emissive materials only (an emissive mask, high threshold, a
   wide soft radius, full-resolution chain) plus small additive halo sprites per bulb and star (~2-3x bulb size), so the
   garlands, hanging stars, canopy rim bulbs and the tree glow like the old render. Keep the film hole's alpha intact.
2. **Pooled interior light**: drop the interior hemisphere/ambient fill to near zero and re-bake with many small local
   emitters with short falloff (sconces, door lights, counter strip, the tree as a real light source with a golden pool
   on the carpet, gifts and train). Preview first with additive warm floor/wall pool decals, then the bake.
3. **Warm canopy and cornice snow**: rounded, pillowy snow geometry with a soft lumpy outline and overhang on the
   canopy; a thicker rolled cornice lip with icicle cards; a snow material with light wrap/SSS approximation; rim bulbs
   and the garland light-linked to the snow so the bake picks up their warm spill; the sign face as a backlit emissive box.
4. Then, if time: the cold grade must not leak indoors (interior mask or ~3000K interior white balance: creams and honey
   wood, not grey-brown; reds not magenta); the entrance glass with a warm emissive tint plus a warm spill decal and
   stretched bulb reflections on the slabs; denser garlands with bigger bulbs; higher-resolution or procedural baubles
   (pixelated in close-ups); blob/contact shadows under counters, couch, plinths, claw, jukebox.
Bakes: RunPod uploads of the scene were blocked by Codex's approval review in job 63, so bake locally on the RTX 3050
(one Blender job at a time; check `nvidia-smi` and WORKING-ON first; keep sheets small). After each step save a
side-by-side `roxy3d/three/p72/eye-<n>.png` (old left, 3D right, wide + close-up) and say what changed by eye.
Ports 18780-18784. Notes `roxy3d/NOTES-72-threejs-alive.md`, pictures `roxy3d/three/progress/72-<n>-<what>.png`. No speed
tests, live files untouched, no commit, no PROGRESS edit, stop at 90% Codex weekly usage. End with the STATUS line.
