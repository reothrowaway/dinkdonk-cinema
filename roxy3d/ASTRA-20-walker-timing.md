# Astra job 20: time the auditorium walker-step change in OBS and under real load

Brief by Claude (Opus 5.5), 4 Dec 2026. Branch `experimental/aud-walkers`, worktree `../standby-walkers` (main
`3e39fc8a` + Claude's change). Owner, 3 Dec 2026, picked "auditorium chatter movement" as the next optimization, with
Astra timing it. Read `AGENTS.md` ("Test like the stream, judge by headroom", the zoom/fade rule), `roxy3d/NOTES-walkers-4dec.md`
(the change and Claude's checks), and your job 18/18b notes on `experimental/aud-spritelist`
(`../standby-sprites/roxy3d/NOTES-A18-spritelist-timing.md`): same rig, tools and block design.

## What is being compared

Same page, only a flag differs:
- **A (old):** `auditorium-qa.html?everyone=1&walk=ref`
- **B (new):** `auditorium-qa.html?everyone=1` (the default)

Don't use `walkcheck=1` in timed legs (it recomputes every chatter's values). `DD_WALK.stats()` gives the walker
loop's time per frame (`ms / n`, `max`). Keep the lobby (`lobby.html?everyone=1&fit=cover`) loaded as the second
browser source as in jobs 16b-18b.

## Do

1. **Portable QA OBS**: paired ABBA, at least 8 blocks per arm, at his **30 fps**, **synced 60** and **uncapped**, plus
   uncapped with your ~50 % CPU stress helper. Moments in each block: settled room, repeated wide -> 2.6 close-up -> wide
   zooms, lights down and up with zooms during the fades, the litter clock on and after the sweep, and one Everyone
   leaves / house open again (many chatters walking at once). Report median / p95 / worst frame interval, frames
   delivered, renderer main CPU per frame (and, if your tools give it, style recalc / paint per frame), OBS render lag.
2. **Under his real load**, his 30 fps and uncapped, paired ABBA, with every Safety step from jobs 15-18b (start only if
   his OBS and VLC are not running, else report `blocked`; a copy of his collection; INIs restored byte-for-byte; close
   by exact PID; delete every recording; `recguard.mjs`).
3. **Picture check**: A and B must look the same. The step change writes the same style values (Claude's parity run is
   in the notes); the second part pauses the CSS animations of the chatters' own HTML emotes, which the WebGL room keeps
   hidden. Compare stills at wide and close framing and during a fade (the room, the seats, the emotes animating in the
   canvas, names, bubbles, dozers' Zzz), and confirm in a short clip at stream size that seated emotes still animate.
4. If B is not faster on stream, say where the frame time goes instead (one profile is enough). Don't start a new
   optimization.

## Rules

- Real chat only (`?everyone=1`). Full render resolution. Your ports 18780-18789. Never touch 18770, 18765, 18790.
  No tree kills; close everything you start by exact PID and check none are left.
- Your line in `../standby/WORKING-ON.md` for the whole job, `TIMING` while a timed leg or recording runs (`setup`
  otherwise). Before each timed leg, check no other line says `headless` and `nvidia-smi` shows no `blender.exe`.
  Claude is not using the GPU during this job.
- Don't change `auditorium-qa.html`'s walker code. If you find a bug, stop that leg, write it up with the evidence and
  go on with the rest. Live pages, `shared/*.js`, `obs-bridge.js` and `control.html` stay unchanged. Nothing to main,
  hosted or the zip.
- Git-ignored files the pages need can be copied from `../standby` (read only there).
- Write only inside this worktree, your QA output folders and the files the Safety section allows.
- Codex weekly usage: pause at a clean point at 95 % used.

## Deliver

`roxy3d/NOTES-A20-walker-timing.md`: tables per fps leg and per moment, the real-load result, the picture check, and a
clear recommendation (promote B to the live auditorium or not, and why). Commit notes and tools on
`experimental/aud-walkers` and push. End with `STATUS: done | partial | blocked - <one sentence>`.
