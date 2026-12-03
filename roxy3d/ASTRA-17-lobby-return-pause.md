# Astra job 17: the pause when the stream cuts back to the lobby

Brief by Claude (Opus 5.5), 3 Dec 2026. Branch `experimental/lobby-return`, worktree `../standby-return` (from main
`32c8c676`, which has the WebGL auditorium and the prop cache live). Read `AGENTS.md` (especially "Test like the
stream, judge by headroom"), then your job 16/16b notes `../standby-cpu/roxy3d/NOTES-A16-cpu.md` (branch
`experimental/cpu-research`) and job 15's Safety section `../standby-load/roxy3d/ASTRA-15-real-load-headroom.md`.

## Why

Owner, 3 Dec 2026, picked this as the next lag job. Your 16b recordings show it is the last stutter visible on stream:
on a cut back into the lobby after 20+ s off program the lobby's longest page gap is ~270-290 ms median at his 30 fps
(worst ~460) and ~470 ms median under stress (worst ~700), with either auditorium. The auditorium return is short.
Job 16 attribution of the lobby cut window: shown renderer main 312 ms/s, shown compositor 266, GPU process 859,
paint/prepaint 104, style/layout 66; the hidden lobby still made ~700 inline style mutations in 6 s.

## What we don't know yet

What the lobby (or Chrome, or OBS) is doing in that gap. Candidates to confirm or rule out, not to assume:
- Chrome dropping the hidden page's raster tiles / GPU textures / decoded images, then re-rastering and re-uploading
  the large 2x art layers on `WasShown`.
- Catch-up work in the page on the first visible frames: walkers, bubbles, timers, director, the cinema look, events
  stepping 20 s of backlog or doing a big style/layout burst.
- OBS side: the browser source's shared texture or the source becoming active again.

Two return paths exist and both matter:
1. A **raw cut** (OBS scene switch, what 16b measured).
2. The panel's **Cut to lobby** (`control.html` -> bridge `POST /warm-lobby`, wait 5 s, `POST /cut-to-lobby`; see
   `obs-bridge.js` `warmRoom`): the lobby source is added off-canvas to the program scene 5 s before the cut so it is
   already active. Measure whether that warm-up actually removes the pause. If it does, the cheapest fix may be using
   the same warm-up for every return (and saying where the owner cuts without it); if it doesn't, find why.

## Do

1. **Attribute the gap.** Portable QA OBS (your A16 setup, own collection/profile, your ports 18780-18789, server on
   18780 serving this worktree, 18773 seed for a full house, real chat from your own relay outside
   `dist/DinkDonk-Cinema`). Lobby `lobby.html?everyone=1&fit=cover` (or its QA copy), auditorium `auditorium.html?everyone=1`.
   Trace several returns (Chromium trace + per-thread CPU across renderer main, compositor, raster, GPU process,
   OBS graphics) for both paths, and say what fills the gap, with numbers.
2. **Prototype fixes** for the top causes in `lobby-qa.html` (and `shared/*-qa.js` copies or a `?a17=` flag if a
   shared file is involved), default off. Ideas only if the trace points there: keep the art layers resident while
   hidden, spread catch-up over several frames, cap the hidden backlog, pre-warm on a signal before the cut, make the
   panel warm-up cover raw cuts. Not allowed: lower resolution, smaller art, fewer chatters, a different look
   (rule 3; "Preserve visual fidelity"). Picture after return must match today's (wide, close).
3. **A/B in portable OBS**: paired ABBA, >= 12 returns per arm at his 30 fps, plus synced 60 and uncapped legs, with
   and without your ~50 % CPU stress helper. Report median / p95 / worst of the longest gap after the switch, page fps
   outside cuts (no regression allowed), CPU per frame.
4. **Confirm the best candidate under his real load** (his OBS recording, never streaming, + his VLC 4K x265 from `Z:`
   game-captured, exactly as in 16b with every Safety step: start only if his OBS and VLC are not running, else
   report `blocked`; a copy of his collection; `user.ini`/`global.ini` restored byte-for-byte; close by exact PID;
   delete every recording; `recguard.mjs`). Paired ABBA as in 16b, both return paths if step 1 showed they differ.

## Rules

- Real chat only (`?everyone=1`). Full render resolution. Your ports 18780-18789. Never touch 18770, 18765, 18790
  (all off; don't start them). No tree kills; close everything you start by exact PID and check none are left.
- **One GPU, shared with Claude today.** Claude is working on the auditorium (branch `experimental/aud-spritelist`)
  and will run short headless browser checks. Keep your line in `../standby/WORKING-ON.md` for the whole run and put
  the word `TIMING` in it while a timed leg or recording runs (`setup` otherwise). Before each timed leg, check that
  no other line there says `headless` and that `nvidia-smi` shows no `blender.exe`; if one does, wait.
- Live pages (`lobby.html`, `auditorium.html`), `shared/*.js`, `obs-bridge.js`, `control.html` stay unchanged on
  this branch; prototypes go in QA copies or behind flags. Nothing to main, hosted or the zip.
- Git-ignored art your worktree needs (e.g. `roxy3d/qa11/`) can be copied from `../standby` (read only there); the
  server refuses junctions.
- Codex weekly usage: pause at a clean point at 95 % used.
- Write only inside this worktree, your QA output folders, and the files the Safety section allows.

## Deliver

`roxy3d/NOTES-A17-lobby-return.md`: what fills the gap (both return paths, tables), each prototype's A/B numbers and
picture check, the real-load confirmation, and a clear recommendation (what to promote, what to drop). Commit notes,
tools and prototypes on `experimental/lobby-return` and push. End with `STATUS: done | partial | blocked - <one sentence>`.
