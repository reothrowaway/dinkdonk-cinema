# Astra job 18: time the auditorium sprite-list change in OBS and under real load

Brief by Claude (Opus 5.5), 3 Dec 2026. Branch `experimental/aud-spritelist`, worktree `../standby-sprites` (main
`32c8c676` + Claude's prototype `9a2a22c3`). Read `AGENTS.md` (especially "Test like the stream, judge by headroom"
and the zoom/fade rule), `roxy3d/NOTES-sprites-3dec.md` (the change and its checks), your job 16/16b notes
`../standby-cpu/roxy3d/NOTES-A16-cpu.md` (branch `experimental/cpu-research`) and job 15's Safety section
`../standby-load/roxy3d/ASTRA-15-real-load-headroom.md`. Your job 17 setup (`../standby-return`,
`roxy3d/NOTES-A17-lobby-return.md`) is the latest working real-load harness; reuse it.

## Why

Owner, 3 Dec 2026, asked you to time this. Your job 16 found the WebGL auditorium's main-thread cost is mostly
building the sprite list each frame (152 ms/s settled). Claude's prototype caches the parsed inline values per element
(MutationObserver + `takeRecords()` each frame). Headless numbers: build time per frame 1.56 -> 0.35 ms with 140
pieces of litter, 0.74 -> 0.18 ms swept (worst 1.6 -> 0.6 ms); 47,866 frames with identical lists. Nobody has yet
measured what that buys on stream.

## What is being compared

Same page, only a flag differs:
- **A (old):** `auditorium-qa.html?everyone=1&spr=ref`
- **B (new):** `auditorium-qa.html?everyone=1&spr=fast` (the default)

Don't use `spr=ab` or `sprcheck=1` in timed legs (`sprcheck` builds both lists every frame). `DD_SPR.stats()` gives
each builder's per-frame build time; `roxy3d/tools/sprprof.mjs` gives a CPU profile. Keep the lobby (`lobby.html?everyone=1&fit=cover`)
loaded as a second browser source as in 16b.

## Do

1. **Portable QA OBS** (your setup, own collection/profile, server on your port serving this worktree, the 18773
   full-house seed, real chat from your own relay outside `dist/DinkDonk-Cinema`). Paired ABBA, at least 8 blocks per
   arm, at his **30 fps**, **synced 60** and **uncapped**. In each block, measure separately:
   - settled room (baseline)
   - repeated wide -> tight close-up -> wide zooms
   - lights going down and coming up, with zooms during the fades
   - with the litter clock on (litter on the floor) and after the sweep

   Report median / p95 / worst frame interval, frames delivered, renderer main CPU per frame and OBS render lag for
   each leg and moment. Repeat the uncapped leg with your ~50 % CPU stress helper.
2. **Under his real load**, uncapped plus his 30 fps: his OBS **recording** (never streaming) with his NVENC
   settings, his VLC playing a 4K x265 movie from `Z:` with GPU decoding, game-captured, both rooms with real chat and
   transitions, as in 16b/17 with every Safety step (start only if his OBS and VLC are not running, else report
   `blocked`; a copy of his collection; `user.ini`/`global.ini` restored byte-for-byte; close by exact PID; delete
   every recording; `recguard.mjs`). Paired ABBA.
3. **Picture check:** A and B must look the same. Compare stills at wide and close framing and during a fade (the
   chat moves, so compare the room, the seats, litter and held items, not the people's positions). Also run
   `node roxy3d/tools/sprscenario.mjs http://127.0.0.1:<your port>` (untimed, `sprcheck=1`) at least until beach-ball
   arms, loose popcorn being passed and lost glasses have been on screen with `diff 0`. Extend the script's steps if
   needed. Those three were not on screen during Claude's run.
4. If B is not faster on stream, say where the frame time goes instead (one profile is enough). Don't start a new
   optimization.

## Rules

- Real chat only (`?everyone=1`). Full render resolution. Your ports 18780-18789. Never touch 18770, 18765, 18790
  (don't start them). No tree kills; close everything you start by exact PID and check none are left.
- Keep your line in `../standby/WORKING-ON.md` for the whole run with `TIMING` in it while a timed leg or recording
  runs (`setup` otherwise). Before each timed leg, check that no other line says `headless` and that `nvidia-smi` shows
  no `blender.exe`; if one does, wait. Claude is not using the GPU during this job.
- Don't change `auditorium-qa.html`'s sprite code. If you find a bug in it, stop that leg, write it up with the
  evidence and go on with the rest. Live pages, `shared/*.js`, `obs-bridge.js` and `control.html` stay unchanged.
  Nothing to main, hosted or the zip.
- Git-ignored art your worktree needs is already copied (`roxy3d/qa11/`); more can come from `../standby` (read only).
- Codex weekly usage: pause at a clean point at 95 % used.
- Write only inside this worktree, your QA output folders, and the files the Safety section allows.

## Deliver

`roxy3d/NOTES-A18-spritelist-timing.md`: tables per fps leg and per moment (settled, zooms, fades, litter), the
real-load result, the picture check and parity coverage, and a clear recommendation: promote B to the live auditorium
or not, with the reason. Commit notes and tools on `experimental/aud-spritelist` and push. End with
`STATUS: done | partial | blocked - <one sentence>`.
