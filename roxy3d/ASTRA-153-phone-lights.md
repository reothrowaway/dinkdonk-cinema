# Astra 153: phone lights and the sound's handover (report only)

You did not build this. Change no code, start no server, no GPU, no commits.

**1. Light.** The owner's words (25 Dec 2026): "Also can you make the lighting from all the emotes more prominent and better looking?" It is about the lights the people hold in the cataclysm. Pictures in `roxy3d/cataclysm140/light153/`: `before-*.png` (last pass), and now `lobby.jpg`, `lobby-close.jpg` (2x), `lobby-45s.jpg`, `auditorium.jpg`, `auditorium-close.jpg` (2x). New: lamps with a soft cone drawn over the people, light on floors, seats and faces, faces lit by fires and the screen, phone lights in the lobby (there were none).
Look at each at full size. Is it more prominent, better looking, and still draft L1 "Black crust" (fire and lava lead, darkness between)? Can faces still be recognized? Anything wrong: burnt out faces, hard edges, lights without a holder, false colors, one place too full?

**2. Sound.** The page plays `sound149/live/quake-unfolds.mp3` (M2, the owner's pick) and fades `quake-after.mp3` in from 92 to 100 s with sin(x * pi/2). At the loop point the last 3 s of the file and its first 3 s lie over each other with an equal-power crossfade (cos / sin). Render that handover (86-106 s) and that loop point (10 s before to 10 s after) with ffmpeg into `sound149/live/`, listen to both and say if they pass: no dip, bump, click or phasing.

Write `roxy3d/NOTES-153-phone-lights.md` (short): PASS, PASS WITH FIXES or FAIL for each of the two, at most five fixes, most important first, with spot and what it should be. End with `STATUS: ...`. Stop at a clean point if the Codex week reaches 90%.
