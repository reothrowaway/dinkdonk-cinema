# Astra job 16: where the CPU goes, and how to need less of it (research + prototypes)

Brief by Claude (Opus 5.5), 2 Dec 2026. Branch `experimental/cpu-research`, worktree `../standby-cpu` (from main
`6af84ac5`, which has the WebGL auditorium live by default since today). Read `AGENTS.md` (especially "Test like the
stream, judge by headroom"), `roxy3d/LAG-OPTIONS-2DEC.md`, and your job 15 notes
(`../standby-load/roxy3d/NOTES-A15-real-load.md`, branch `experimental/stream-load`) first.

## Why

Owner, 2 Dec 2026: "Get webgl live, then research cpu optimization." Your job 15/15b showed CPU contention is what
is left: with your eight duty-cycled workers the WebGL auditorium held 53 fps synced to 60 but the HTML lobby fell to
41 fps, the old auditorium to 26, fades to 12-14 fps and the cut to 1.1 s; at his 30 fps the remaining visible lag is
the first cut into a hidden room. On stream his laptop also runs VLC (4K x265), OBS + NVENC, his browser with DGG and
both rooms. We want the rooms (and OBS's browser processes) to need less CPU, without lowering what they show.

## Already measured (don't redo; say if you find these wrong)

- 13 Nov: page-side CPU tricks in both rooms measured at ~0 gain (see PROGRESS "Perf goal 13 Nov").
- 11 Nov: the lobby's CPU was half blending (255 light pieces); fixed with alpha-0 light via WebGL (`?addgl=0` off).
- 23-24 Nov: four load fixes (lobby -14 %, auditorium -15 %/-12 %); 29-30 Nov rounds 1+2 (fades GPU-bound).
- 1-2 Dec: a WebGL lobby is slower than the HTML one (78 vs 313 fps uncapped): the lobby stays HTML.
- 2 Dec: keeping the off room live costs both rooms (22 fps); the OBS shader filters are already off.

## Do

1. **Attribute the CPU.** Both rooms as on stream (lobby `lobby.html?everyone=1&fit=cover`, auditorium
   `auditorium.html?everyone=1`, full house in the auditorium from the 18773 seed as in job 15, real chat through your
   own relay). Per process and per thread (renderer main, compositor, raster, GPU process, OBS, obs-browser-page),
   then the renderer main thread from Chrome traces by subsystem: walker stepping, chat parsing and emote setup,
   bubbles and names, the director, the cinema-look filter, timed events, style/layout, paint, GC. Settled room,
   zoom cycles, auditorium fades, and the moment a hidden room is shown. Then the same under your CPU stress helper
   (~50 %): which part grows or starves.
2. **Rank the candidates** by measured share and expected saving, with a one-line risk each. Look at least at: the
   WebGL auditorium drawing in a worker (OffscreenCanvas works in OBS here), work the hidden room still does (OBS
   hides a source with `WasHidden`; timers, chat handling and style writes may still run), per-frame DOM style writes
   in the lobby walkers, chat/emote handling cost per message (real chat rate observed, no synthetic floods),
   GC churn, and OBS-side settings that change CPU scheduling (process priority of OBS and its browser processes,
   browser source hardware acceleration), measured only in the portable QA OBS or a copy of his collection.
3. **Prototype the top 2-3** on this branch, in the QA copies (`lobby-qa.html`, `auditorium-qa.html`, `shared/*-qa.js`
   or a `?flag`), default off. A/B each against today: uncapped (most frames, shortest worst frames win), synced 60,
   and his 30 fps, settled and during zooms/fades/cuts, with and without the CPU stress. Picture must stay the same
   (wide, close, during fades); full render resolution (rule 3).
4. Optional, only for the best candidate and only if steps 1-3 point to it: one confirmation leg under his real load
   with his OBS (record, never stream) and his VLC, with every safety step of `../standby-load/roxy3d/ASTRA-15-real-load-headroom.md`.

## Rules for this job

- Real chat only (`?everyone=1`; never `?demo=1` or synthetic chatters). Your ports 18780-18789; run the relay from a
  copy outside `dist/DinkDonk-Cinema` (a process inside that folder blocks the zip build). Never touch 18770, 18765,
  18790 (all off right now; don't start them).
- One GPU: a line in `../standby/WORKING-ON.md` for the whole run, removed at the end; no timing while another GPU job
  runs. Close every headless browser, server, relay and helper you start by exact PID; no tree kills.
- Codex weekly usage: pause at a clean point at 95 % used.
- Write only inside this worktree (and your temp/QA output folders). Nothing goes to main, hosted or the zip.

## Deliver

`roxy3d/NOTES-A16-cpu.md`: the attribution tables (normal and under stress), the ranked list, each prototype's A/B
numbers and picture check, and your recommendation (what to promote, what to drop). Commit notes, tools and prototypes
on `experimental/cpu-research`. End with `STATUS: done | partial | blocked - <one sentence>`.
