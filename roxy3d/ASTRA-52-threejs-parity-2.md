# Astra job 52: three.js lobby parity, pass 2 (16 Dec 2026)

Resume of the job 51 session. Same goal and scoring as `ASTRA-51-threejs-lobby-parity.md` (score against
`out10x9/full@2x.png` at phase 0, overlays excluded; target ~12; owner: parity first, darker outside only later).
Job 51 ended at 27.679 (center 18.21; upper right regressed 31.07 -> 38.48). Your notes name the largest gaps: snow
edges, the distribution of warm spill (light from the lobby, fairy lights and signs falling onto snow, roofs and
street), and the upper-right roof/sky.

1. Find out why the upper right regressed and fix it first.
2. Warm spill: the owner's point is that the old lobby is lit by many local sources adding up. Check every emitter in
   the plate's lit areas has a real light (or emission strong enough to light its surroundings in the bake), that
   light-linking receivers match the original scene, and that the snow receives that spill. Compare light-pool shapes
   region by region.
3. Snow edges and drift shapes against the plate (roof caps, sidewalk banks, the canopy).
4. One re-bake on RunPod if needed: **cap $1.00** (account balance $1.38; tell Claude in your notes if more is
   needed; the owner can top up). Canary first, delete pods/volumes, confirm $0/h.
5. Score after each change (`roxy3d/three/p52/score-<n>.png` with the region table); stop at the target or after five
   changes; report what still differs and why.
6. Don't touch the walker labels/bubbles code (`shared/three-crowd.js`, the label/bubble parts of `cinema-3d.html`):
   job 53 runs in parallel there.

Deliver `roxy3d/NOTES-52-threejs-parity-2.md`, progress pictures `roxy3d/three/progress/52-<n>-<what>.png`, same rules
as job 51 (no speed tests, live files untouched, no commit, no PROGRESS edit, ports 18780-18784 only (job 53 uses
18785-18789), stop at 90% Codex weekly usage). End with the STATUS line.
