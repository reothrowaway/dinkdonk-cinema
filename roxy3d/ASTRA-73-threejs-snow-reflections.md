# Astra job 73: three.js lobby: snow folds and wet-pavement reflections, by eye (17 Dec 2026)

Resume of the same session. Job 72's by-eye pass worked (selected pass 7; the close-up is now very close to the old
render). Your notes name what still differs: deeper snow folds and stronger pavement reflections; also the baked
spill stays static while the bulbs animate. Same rules as job 72 (judge by eye side by side with
`out10x9/full@2x.png`, wide + 2x director close-up; MAE only as a guard; keep the cold outside; local bakes only, one
Blender job at a time).

1. Snow folds: the canopy and cornice drifts in the old render have deep soft folds and lumps with warm/lavender
   shading; add that relief (geometry/displacement density and the snow shading) where it shows.
2. Wet pavement and entrance slabs: reflections of the rim bulbs, the glass bay and the warm spill like the old render
   (planar reflector limited to the sidewalk/slabs, or screen-space reflections, or stretched reflection sprites;
   whichever looks right and stays cheap; keep the film hole alpha intact).
3. Make the baked warm spill breathe with the animated bulbs (modulate the spill/halo strength with the chase average
   so lit surfaces don't stay constant while the bulbs flicker), subtly.
Side-by-sides `roxy3d/three/p73/eye-<n>.png`; notes `roxy3d/NOTES-73-threejs-snow-reflections.md`; pictures
`roxy3d/three/progress/73-<n>-<what>.png`. Ports 18780-18784. No speed tests, live files untouched, no commit, no
PROGRESS edit, stop at 90% Codex weekly usage. End with the STATUS line.
