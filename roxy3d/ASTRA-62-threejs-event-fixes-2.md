# Astra job 62: three.js world: last event fixes (17 Dec 2026)

Same session. The second reviewer re-checked your p61 stills: 11 of 15 pass. Remaining:
1. **Bystander fade (biggest left)**: the 68% opacity fade turns square photo emotes into pink see-through tiles with
   hard edges that stack. In directed shots keep bystanders opaque and darken/desaturate them instead (or opacity >= 85%).
2. Fading bubbles show as ghost text over the crowd (beach-ball 3, aisle-vendor 3-4, black-hole 1): shorten that fade.
3. black-hole: returning cast fully opaque; their marks one tile clear of the ropes (4: ~650,520 and ~720,600).
4. yee-vs-pepe: keep other walkers off the cast's marks (Pepe stands on a dog in a sweater, 4); crowd behind opaque.
5. quickdraw: both duelists on marks clear of the queue, in front, opaque (Dr Disrespect is lost in the queue, 3).
6. beach-ball: hold the push-in for the whole rally at ~2.5x or more (frames 1 and 3 cut back wide); bigger hand
   reactions.
Optional: ticket-stub sprites slightly smaller in close shots; phone-check opens wide for 6.7 s.
Re-record those four events plus one other to check item 1, stills to `roxy3d/three/p62/frames/` (same names). Same
rules (no look/bake changes, real chat, ports 18780-18789, no speed tests, live files untouched, no commit, no PROGRESS
edit, stop at 90% Codex weekly usage). Notes `roxy3d/NOTES-62-threejs-events-2.md`. End with the STATUS line.
