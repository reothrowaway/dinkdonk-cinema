# Astra job 64: three.js: Black Hole return fix (17 Dec 2026)

Same events session. The second reviewer passed Pepe vs Yee, Quickdraw, Beach Ball and Mirrorball (p62). Only Black
Hole fails: in black-hole-4 the returning cast lands stacked on each other, on the claw machine (~800-1010,740-860)
and on the rope between the stanchions (~530-760,350-520), and one lavender sprite is see-through. Give every returning
cast member its own landing spot clear of the ropes, the claw machine and each other, fully opaque; check against the
live lobby's Black Hole. Also remove leftover faded effect text when an effect ends ("there you are!" mirrorball-3,
"OOOH!" yee-vs-pepe-3, a faint "BREAKING NEWS" at the top of quickdraw-4). Re-record Black Hole (4 stills to
`roxy3d/three/p64/frames/`). Job 63 runs in parallel on the lobby look: don't touch the look files or bakes; ports
18785-18789 only. Same rules otherwise (real chat, no speed tests, live files untouched, no commit, no PROGRESS edit).
Notes `roxy3d/NOTES-64-threejs-black-hole.md`. End with the STATUS line.
