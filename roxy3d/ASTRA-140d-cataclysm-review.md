# Astra job 140d: independent review of the cataclysm event in motion (queue 140, 23 Dec 2026)

Read AGENTS.md and docs/workflows/review-and-qa.md ("Visual review"). You did not build this. **Report only: change no code, no art.**
Don't read NOTES-140, BRIEF-140 or the git log before your verdict is written.

What to judge (folder `roxy3d/cataclysm140/`):
- `review1/lobby/` and `review1/hall/`: every frame of a real-time recording of the page, about 11 a second; the file name is the second of the event (`t0036.45.jpg`). Look at them densely around 8, 18-24, 30-32, 36-50, 52-75 s (contact sheets, differences between neighbors) and judge the motion.
- For a closer look the live page: `node standby-server.js` in this worktree on a port from 18780-18789 with a relay of your own (AGENTS.md, "Run and check"), headless, muted, `/cinema-3d.html?everyone=1`.
  `window.__quake.jump(t)` sets the second, `window.__quake.jump(t, r)` = r seconds after Repair. Wait until `await window.__threeRoom.quake.make()` is done. No timing runs.
- The approved pictures: `round3/L1..L6` and `H1..H3`. The room without the event: `base/`.

The owner's words: read `IDEA.md`, all "Owner's verdict" parts and the checklist of 15 points at the end. They decide.

Done when (answer each with yes or no, and where):
1. Each of the 15 checklist points is there and reads at stream size (1080p, phone too).
2. Every stage is *animated*: nothing pops, slides like a sticker, floats, passes through something or jumps back. Give the second.
3. Weight: do falling things (street slabs, cars, billboard, nutcracker, trees, wall, curtain, glass, snow) move like heavy or light things should?
4. The street collapse and the rising lava look real for this scene.
5. Compared with the approved pictures: what is weaker, what is missing, what is better?
6. Emotes stay recognizable in both rooms; the film stays watchable (at most about 10-15 % covered, at the edges).
7. No flashing over 3 per second, no injured or dead people.
8. Repair (jump(95) then jump(95, r) for r 0 to 7): believable, everything whole when the light is back.

Write `roxy3d/cataclysm140/review1/REVIEW.md`: verdict, the 8 answers, then **at most 14** points a viewer would notice, most important first, each with the second, the place in the picture, a cropped still next to it, and what to change.
Mark expensive ones. End with what should stay as it is. English. Stop your servers and browsers by PID. No commits. STATUS line at the end.
