# Astra job 63: three.js lobby parity: the bigger levers (17 Dec 2026)

New session. Branch `experimental/threejs-world`, worktree `standby-3d`, Codex Fast. Read decision 10 in the report,
`roxy3d/ASTRA-51-threejs-lobby-parity.md` (goal, scoring, rules) and `NOTES-51`, `NOTES-52`, `NOTES-56`, `NOTES-57`,
`NOTES-58` (especially job 58's "Honest assessment"). The lobby is at 21.208 MAE vs `out10x9/full@2x.png` phase 0
(top row 26.60 / 26.07 / 25.05, center 14.45). Shader tuning has stopped paying off; work on the three levers job 58
named, in this order, scoring after each:

1. **Roof edges with their real casters** (est. 1.5-3 pts): rebuild the exposed roof edges and caps (west cornice,
   stacks, billboards, the cinema parapet) with the objects that actually shadow them in the original scene, give them
   distinct receiver maps (no shared lighting between repeated parts), and re-bake them. Start with one matched roof
   section to prove the gain before doing all of them (job 58's suggestion).
2. **Restore omitted local detail** (0.5-1.2): fir volume, bows, contrasting bulb colors, shaded trim, sign printing and
   openings in the sign/garland/facade group; the left rail is too warm.
3. **HDR light and glossy transport** (0.4-1): validate unclipped direct/indirect channels on representative sheets
   first; a second reflection direction or local probes for wet paving and glass.

RunPod: the account has **$0.89**; spend at most **$0.80** in this job (canary first; delete pods/volumes; confirm
$0/h). If a lever needs more, do the part that fits, write the cost of the rest in your notes, and stop that lever.
Score each step (`roxy3d/three/p63/score-<n>.png` with the region table), at most six steps; report honestly what each
lever gave. Keep to the lobby look files and bakes. Ports 18780-18784. Notes `roxy3d/NOTES-63-threejs-levers.md`,
pictures `roxy3d/three/progress/63-<n>-<what>.png`. No speed tests, live files untouched, no commit, no PROGRESS edit,
stop at 90% Codex weekly usage. End with the STATUS line.
