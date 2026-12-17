# Astra job 59: three.js world: parity checklist QA and small fixes (17 Dec 2026)

New session. Branch `experimental/threejs-world`, worktree `standby-3d`, Codex Fast. Read decision 10 in the report,
`roxy3d/THREEJS-PARITY-LOBBY.md` (the lobby checklist, rows A1-D8) and `NOTES-47` to `NOTES-58` briefly. The look
passes are paused for the owner's feedback; **don't touch the look** (`three-materials.js`, `three-post.js`, bakes).

1. Walk every checklist row in `cinema-3d.html` against the live lobby with real chat (`?everyone=1`): mark each row
   same / different / missing with a screenshot pair where it's visual, in `roxy3d/three/p59/checklist.md`. Include the
   auditorium the same way (seating, lights, film hole, events, jannies, usher, the pre-show) against the live
   auditorium.
2. Fix small differences yourself (behavior, missing pieces, wrong timing) in the page code; list bigger ones for
   Claude with a cause and an estimate.
3. Events: run each released lobby and auditorium event once with Run event (Auto off), record each as a short clip
   from a headless capture, and check the cast stands and reacts readably at stream size (AGENTS rule: a second
   reviewer will watch them; Claude arranges that).
4. The populated poll (a real or test ballot from the panel's own flow, not fake chat), and close-up emote sharpness
   (the owner noticed soft close-ups): improve if cheap.
Ports 18780-18789. Notes `roxy3d/NOTES-59-threejs-checklist.md`, pictures `roxy3d/three/progress/59-<n>-<what>.png`. No
speed tests, live files untouched, no commit, no PROGRESS edit, stop at 90% Codex weekly usage. End with the STATUS line.
