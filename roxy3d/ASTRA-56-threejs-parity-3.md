# Astra job 56: three.js lobby parity, pass 3 (17 Dec 2026)

Resume of the job 51/52 session. Same goal, scoring and rules as jobs 51-52 (score vs `out10x9/full@2x.png` phase 0,
overlays excluded; target ~12; parity first, darker outside later). Job 52 ended at 25.310 (center 18.21, upper right
28.58). Your named gaps: entrance warmth, fairy-light distribution, snow relief, canopy shading. The owner's words on
the old lobby: warm, well lit by many local sources adding up (pools of light, not global illumination).

1. Entrance warmth and the light pools of the fairy lights, stands and signs: compare pool shapes region by region and
   fix the cause (emitter strength/size, light-linking receivers, bloom/glare matched to Blender's glare node).
2. Snow relief (roof caps, banks) and canopy shading.
3. RunPod: the account has **$0.99**; this pass may spend **up to $0.60** on one re-bake (canary first; delete pods and
   volumes; confirm $0/h). If a needed re-bake costs more, stop and say so in your notes (the owner can top up).
4. Five changes at most; score after each (`roxy3d/three/p56/score-<n>.png`); report what still differs and why.
Job 55 runs in parallel on `cinema-3d.html` and `shared/three-shots.js` (T shots, portable OBS): don't touch those or
the walker/label code; ports 18780-18784 only. Notes `roxy3d/NOTES-56-threejs-parity-3.md`, progress pictures
`roxy3d/three/progress/56-<n>-<what>.png`. No speed tests, live files untouched, no commit, no PROGRESS edit, stop at 90%
Codex weekly usage. End with the STATUS line.
