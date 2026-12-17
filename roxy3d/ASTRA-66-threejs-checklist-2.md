# Astra job 66: three.js world: checklist pass 2 after the look, lights and event work (17 Dec 2026)

Resume of the job 59-64 session. Since your checklist (`roxy3d/three/p59/checklist.md`) jobs 61-65 changed a lot: event
fixes, the colder outside (`?night=`, clear default) and the animated lights (job 65: light-loop phases, marquee chase,
searchlights, jukebox/TV, claw, poster bulbs; read `NOTES-65`). Many rows (A2, A8, B2, B4 ...) may be stale.

1. Re-walk every row of the lobby and auditorium checklist against the live rooms with real chat, and set each row to
   same / different (behavior) / different (3D look only, accepted by decision 10) / missing, with fresh screenshot
   pairs. Separate real behavior gaps from differences that come only from the 3D look.
2. Fix the remaining behavior gaps you can (walkers, bubbles/names, traffic, special visitors, holiday actors, combos,
   reactions, small interactions, seating/queue, lights timing, usher, pre-show, poll/projector, LEDs/posters/restroom
   sign, doors). The film opening keeps the alpha hole (decision 5), not the live chroma green: mark that row accepted.
3. List what's left for Claude with causes and estimates.
Don't change the look grade, bakes or `three-lights.js` timing unless a row needs it (say so). Ports 18780-18789. Notes
`roxy3d/NOTES-66-threejs-checklist-2.md`, pictures `roxy3d/three/progress/66-<n>-<what>.png`, the updated checklist in
place. No speed tests, live files untouched, no commit, no PROGRESS edit, stop at 90% Codex weekly usage. End with the
STATUS line.
