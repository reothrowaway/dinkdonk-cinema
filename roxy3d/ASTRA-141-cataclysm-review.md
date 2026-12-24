# Astra job 141: independent review of the owner's cataclysm fixes, in motion (queue 141 and 142, 24 Dec 2026)

Read AGENTS.md and docs/workflows/review-and-qa.md ("Visual review"). You did not build this. **Report only: change no code, no art.** Don't read NOTES-141 or the git log before your verdict is written.

The owner has seen the live cataclysm ("damn man this is really good") and then asked for 18 changes. Their exact words: `roxy3d/QUEUE-owner.md`, items 141 a-q and 142 ("Idea (Claude ...)" and "Seen in it" lines are not theirs). Their two screenshots: `roxy3d/cataclysm140/owner-141/glass-flicker.png`, `hall-wall-light.png`.

What to judge, folder `roxy3d/cataclysm140/review4/`, every frame of real-time recordings (file name = second of the event unless said otherwise):
- `lobby-break/` 33-59 s, `lobby-aftershock/` 103-125 s (aftershock at 107, helicopter at 118, trickles of dust, lights that try to come back)
- `hall-break/` 33-57 s, `hall-aftershock/` 106-115 s, `hall-hallway/` (the hallway comes down about 2 s in; other changes there are chance), `hall-lights-out/` (house lights down from the panel at 126 s), `hall-lights-on/` (seconds since the start), `hall-repair/` (seconds after Repair)
- `flight-in/` (lobby to auditorium) and `flight-back/`: numbered frames, about 30 a second.
- The live page for a closer look: `node standby-server.js` in this worktree on a port from 18780-18789 with a relay of your own (AGENTS.md, "Run and check"), headless, muted, `/cinema-3d.html?everyone=1`, auditorium `&room=aud`. `await window.__threeRoom.quake.make()`, then `window.__quake.jump(t)`; with the hallway down for h seconds `jump(t, null, h)`. No timing runs, one browser at a time.
- The state before these changes: `roxy3d/cataclysm140/result/` and `review3/crops/`.

Done when (yes or no, and where):
1. Each of the owner's points 141 a-q and 142 is there and reads at stream size (1080p). One line each. (p, the movie shaking with the wall, is measured in OBS by somebody else; the lines of m stand in the code, `QUAKE_LINES` in `shared/three-aud-life.js`: judge whether they sound like DGG, half joke, half serious, and embarrass nobody.)
2. Light on the damage in the auditorium: does it look real now (falloff, shadows, depth in the holes, color of each lamp)? What still looks pasted on?
3. Is it "way more destruction", and can one still follow the screen and recognize the emotes?
4. Nothing pops, floats, slides like a sticker, passes through something or flickers. Give the second.
5. Both flights: no veil, no blob, no jump, nothing seen through a wall.
6. The bathroom: funny and believable, reads at stream size?
7. The helicopter: reads as a military helicopter in about a second, fast, with real motion blur?
8. No light flashes more than three times a second, nobody is hit or hurt.

Write `roxy3d/cataclysm140/review4/REVIEW.md`: verdict (PASS, PASS WITH FIXES, FIX), the 8 answers, then **at most 14** points a viewer would notice, most important first, each with second, place, a crop next to it (`review4/crops/`) and what to change. Mark expensive ones. "Nothing to fix" is a good answer. End with what must stay as it is. English. Stop your servers and browsers by PID. No commits. Stop at a clean point at 90 % weekly usage. STATUS line at the end.
