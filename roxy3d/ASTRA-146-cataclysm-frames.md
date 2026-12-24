# Astra job 146: every frame of the cataclysm, both rooms (24 Dec 2026)

Read AGENTS.md and docs/workflows/review-and-qa.md ("QA pass"). You did not build this. **Report only: change no code, no art, no commits.** No servers, no browsers, no timing.

Owner's words: "Make a video of both rooms while cataclysm starts and until it's complete. Then tell astra to examine all frames of those videos to look for errors in layering, flickering, etc and tell them to you."

**Material** in `roxy3d/cataclysm140/frames146/` (this folder is local):
- `lobby/` and `auditorium/`: every frame as recorded, 1920x1080 JPEG, numbered from 00000. `lobby.json`, `auditorium.json`: for each frame its second of the event (0 = the panel's start command).
- `cataclysm-lobby.mp4`, `cataclysm-auditorium.mp4`: the same as video.
- What should happen when: the table in `docs/cataclysm.md`. Gaps between frames are listed in the JSON; a gap is the recorder's, not a fault.

**Go through all frames, not a sample.**
1. By script, over every consecutive pair: per-tile brightness and color change, and above all A-B-A patterns (a tile that changes and is back within 1-4 frames), objects there for only a few frames, single black or bright frames, sudden jumps of the whole picture. Write the ranked list to `flicker.csv`.
2. Look with your own eyes at every spike, and at contact sheets that together cover the whole of both recordings, at least 4 frames a second, enlarged where something moves.
3. For each suspicion look at the full-size frames before, during and after.

**Look for:** flicker and z-fighting (dust, panels, cracks, floor, puddle, lava edge); wrong layering (people, names, bubbles, helicopter, marquee, tree, garland, panels, debris in front of or behind the wrong thing); parts that pop in or out instead of moving; things that float, sink into the floor or pass through each other; holes that show the background; dust on what it can't lie on; light that jumps; more than three flashes in a second; people cut off, stretched or left behind.

**On purpose, not faults:** dark from about 30 to 31 s, lights that fail unevenly from 21 s and try to come back later (at most about one step a second), the shaking picture, people's own animated emotes, bubbles that lie over each other, the hallway's collapse in the auditorium after 62 s, silent video.

**Deliver** `roxy3d/cataclysm140/frames146/REPORT.md`: each finding with severity (broken / looks wrong / minor), room, second and frame numbers, where in the picture (pixels), what you see and what you expected, how sure you are, and a crop or strip `finding-NN.jpg`. Worst first. Then what you checked and found fine, and what you couldn't judge. Say how many frames the script covered and how many you looked at. Finish within about 60 minutes, stop at a clean point at 90% weekly usage, end with a STATUS line.
