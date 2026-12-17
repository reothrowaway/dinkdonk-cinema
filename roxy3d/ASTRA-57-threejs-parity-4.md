# Astra job 57: three.js lobby parity, pass 4: the roofs (17 Dec 2026)

Resume of the job 51/52/56 session. Same goal, scoring and rules (score vs `out10x9/full@2x.png` phase 0, overlays
excluded; target ~12; parity first). Job 56 ended at 23.762; the worst regions are now the top row (28.85 / 34.91 /
28.67): the roofs. In the approved render the roof snow is soft and warm-lit with pink/lavender tones from the city
glow and the signs, with relief and shadowed hollows; ours is flatter and bluish white. Also named by you: entrance
spill, oversized bulb highlights.

1. Roof snow first: find the cause (world/sky light and its color in the original scene vs the bake, the snow
   material's subsurface/roughness, the neon and marquee light reaching the roofs, relief/displacement density) and fix
   it in the bake or material. Compare region by region.
2. Then the bulb highlight size and the entrance spill.
3. RunPod: account $0.89; up to **$0.50** this pass (canary first, delete pods/volumes, confirm $0/h); say in your notes
   if a needed bake costs more.
4. Five changes at most, score after each (`roxy3d/three/p57/score-<n>.png`); report what still differs.
Nothing else runs in parallel now, but keep to the lobby look files. Ports 18780-18784. Notes
`roxy3d/NOTES-57-threejs-parity-4.md`, pictures `roxy3d/three/progress/57-<n>-<what>.png`. No speed tests, live files
untouched, no commit, no PROGRESS edit, stop at 90% Codex weekly usage. End with the STATUS line.
