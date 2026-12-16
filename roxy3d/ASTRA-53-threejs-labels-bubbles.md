# Astra job 53: three.js lobby: name tags and speech bubbles one-to-one with the old lobby (16 Dec 2026)

Branch `experimental/threejs-world`, worktree `standby-3d`, Codex Fast, new session. Read decision 10 in the report,
`NOTES-47` to `NOTES-50` (the page), and this brief. Owner, 16 Dec 2026: walker size is fine, but "they're still not
one-to-one to the old one, because the names are not the same, the name tags ... there's no speech bubbles yet".

1. Name tags must look and behave exactly like the live lobby's (`lobby.html`: the floor names, their font, size,
   colors, outline/box, the Names setting always/recent/off, the "followed > jannies > newest" rule, janny names,
   gold/purple, Kick vs DGG if present), attached to the 3D walkers. Compare side by side with the live lobby at the
   wide view and a director close-up and list any difference.
2. Speech bubbles must look and behave exactly like the live lobby's (`#bubbles`: count default 8, 5.5 s, modes static
   (default)/leash/stack, six styles, spring placement and keep-out rects, emotes inside bubbles), placed from the 3D
   walker positions, at the wide view, close-ups, free camera and during the fly-through. Make sure they appear in
   every view (the owner saw none in the latest pictures).
3. Real chat only (`?everyone=1`); screenshots of live lobby vs 3D lobby for both, saved as
   `roxy3d/three/progress/53-<n>-<what>.png`.
Only touch the label/bubble code (`shared/three-crowd.js` label parts, the bubble/name parts of `cinema-3d.html`, new
files if needed); job 52 runs in parallel on materials/bakes. Ports 18785-18789 only. Notes
`roxy3d/NOTES-53-threejs-labels.md`. No speed tests, live files untouched, no commit, no PROGRESS edit, stop at 90% Codex
weekly usage. End with the STATUS line.
