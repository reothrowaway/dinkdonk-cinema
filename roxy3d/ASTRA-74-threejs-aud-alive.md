# Astra job 74: three.js auditorium: the same by-eye look pass (17 Dec 2026)

Resume of the same session. "Lobby and auditorium means both rooms" (AGENTS). Jobs 72-73 brought the lobby close to the
old render by eye (selective bloom + halos, pooled local light, warm snow, reflections, breathing spill). Do the same
judgement for the auditorium, lights up and lights down, against the approved draft 16 plates
(`roxy3d/qa11/cinema_draft_16@2x.png` and its dim/dark versions, see `NOTES-49`): wreaths and fairy lights with halos,
wall sconces with warm pools, the tree as a light source, exit signs and aisle lights glowing in the dark, the screen
glow, the corridor posters and lamps; contact shadows under seats. Keep the film hole alpha intact in every state, and
the lights down/up fade working. Local bakes only if needed (one Blender job at a time).
Side-by-sides `roxy3d/three/p74/eye-<n>.png` (old left, 3D right; lights up wide, lights down wide, a seated close-up);
notes `roxy3d/NOTES-74-threejs-aud-alive.md`; pictures `roxy3d/three/progress/74-<n>-<what>.png`. Ports 18780-18784. No
speed tests, live files untouched, no commit, no PROGRESS edit, stop at 90% Codex weekly usage. End with the STATUS line.
