# Astra job 88: analyze flight candidate 3 (18 Dec 2026)

Resume of your candidate 3 session (job 87). The owner watched the five candidates and picked yours:

> "i like number 3, now make astra analyze it."

Now look at it properly. **Report only:** don't change `shared/flight-paths/fly-3.js` or anything else. Claude brings
your findings to the owner, and he decides what gets fixed.

## What to look at

- The owner's video: `../standby-qa83/roxy3d/qa87/flight-candidate-3.mp4` (QA OBS, real chat, 1080p30). The flight to
  the auditorium starts at about 6 s and the way back at about 56 s. Decode its frames (no media players, no computer
  use).
- Your own stills where the video is too small or too fast: server on 18785 (`DGG_RELAY=127.0.0.1:18786`), relay on 18786
  (`../dist/DinkDonk-Cinema/chat-relay`, `DGG_OBS_PORT=18786`), off-screen headful Edge, real chat,
  `cinema-3d.html?everyone=1&flypath=3`. Seek rows with `window.__threeRoom.flight` (`play()`, `seek(row)`,
  `park(false)`). Stop your processes by exact PID.

Check both directions, every stretch, for:

1. The ends of the set (road and snow-bank ends, gray strip, black void), and undrawn or unfinished areas.
2. Cut-away walls or props seen from angles they weren't built for (the open restroom, the poster wall stub), props
   floating, and objects built for the room camera that break from other angles. The poster-wall garland was one; it's
   fixed now.
3. The camera clipping into walls, props, the canopy, the bus or the doors, and near-plane cuts (black patches).
4. Motion: jerks, speed jumps, sudden turns or lens/zoom pops, especially at the joins (row 1 into the path, and your
   blend into the authored camera before row 1080), and on the way back.
5. Doors: do the entrance and auditorium doors open in time as the camera passes?
6. Framing: dead or empty frames, too long on nothing, the walkers and their names cut off badly.

## Deliverables

- Numbered labelled pictures of every finding in `roxy3d/three/p88/` (the frame with the problem marked, and its
  row and video time).
- `roxy3d/NOTES-88-analyze-fly3.md`: findings ranked worst first. Each one gets the rows, the video time, what is
  wrong, the picture and a suggested fix in one line. Then a short list of what works well.
- No speed or OBS tests, no commits, no edits outside `roxy3d/three/p88/` and the notes. Stop at 90% Codex weekly
  usage.
- End with one line: `STATUS: <done|partial|blocked> - <one sentence>`.
