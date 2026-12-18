# Astra job 89: fix the Christmas tree in flight 3 (18 Dec 2026)

Resume of your candidate 3 session (jobs 87 and 88). The owner went through your job 88 findings:

> "yeah the christmas tree is fucked, yes you can see the restroom i think thats ok, marquee was fine, walkers are fine,
> speech bubbles were fine, red bow was fine, after this corrections give me a video again"

So fix **only finding 01**: the lobby fir looks bent and grows a black wedge of needles as flight 3 passes it
(rows ~585-739 both ways; `roxy3d/three/p88/01-tree.jpg`). Leave everything else as it is: the restroom view, the
marquee snow, walkers, bubbles, the bow and the auditorium items (02, 07-10) aren't to be touched.

The tree must still look as it does today from the fixed room camera and the director's zooms. Find the cause first
(the tree mesh is `Tree` in `p63/lobby.glb`; see `treeFade` in `shared/three-flight.js` `rigDoors()`, the material
code in `shared/three-materials.js` and the tree spill in `shared/three-winter.js`), then fix it in code or in
flight 3's path, whichever is right. Any file in this worktree may change, but keep the change to the tree. If the fix
needs art (a re-export of the tree), say so in your notes and stop instead.

## Deliverables

- Worktree `../standby-fly5`, no commits. Server 18785 / relay 18786 for your own stills if you need them, real chat,
  off-screen Edge; stop your processes by PID.
- Before/after pictures of the tree at two or three rows of the pass, and one of the fixed room view, in
  `roxy3d/three/p89/`.
- `roxy3d/NOTES-89-fly3-tree.md`: the cause, what changed (files and lines) and the check.
- No speed or OBS tests (Claude records the video). Stop at 90% Codex weekly usage.
- End with one line: `STATUS: <done|partial|blocked> - <one sentence>`.
