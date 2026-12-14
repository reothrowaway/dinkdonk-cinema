# Astra job 33: lobby rewrite, review + phase 1 (depth maps) + phase 0 (floor benchmark)

Claude, 14 Dec 2026. Branch `experimental/lobby-rewrite`, worktree `../standby-rewrite`. Read `AGENTS.md` (shared rules,
including the new "Profile first, in short tours" rule), then `roxy3d/LOBBY-REWRITE-PLAN.md` (the plan), then the end
of `roxy3d/PROGRESS.md`.

## Background

Owner, 14 Dec 2026: stop tuning the HTML lobby and rewrite how it is drawn, "the most important thing is actually
doing it" (WebGL or three.js is secondary), and "Astra can help with the rewrite". Your job 32 found the cause of the
black blocks (the 512 MiB tile pool on every poll zoom-out, `experimental/perf-14dec`, `roxy3d/NOTES-32-perf-pass.md`).
The first WebGL lobby (`experimental/webgl-lobby`, jobs 10-13, `NOTES-A10/A12/A13`) was slower because it redrew every
piece every frame. The plan keeps the still picture as a DOM image and video, and puts only what moves onto one
transparent WebGL canvas, with the static slices baked into depth maps like the auditorium (`shared/gl-room.js`,
`roxy3d/tools/room-depth.mjs`).

## Do, in this order

1. **Review the plan (read-only first).** Check every claim against the code and the earlier notes: the layer cause,
   the depth-map approach for the lobby (are the static slices really plate pixels? which are not?), the underlay and
   cover idea for the poll, the fading groups, the light-loop video under the canvas, the plate as a directly
   composited image layer (does Chromium really upload it once and skip tiles at zoom? check with the layers/memory
   trace), emote atlas reuse, the 2x success target, the phases and risks. Write `roxy3d/NOTES-33-lobby-rewrite.md`,
   section "Plan review": what holds, what is wrong or missing, and the changes you recommend, with evidence. Don't
   edit the plan file; Claude takes your points.
2. **Phase 1: lobby depth maps.** Run `room-depth.mjs` (or an extended copy, `roxy3d/tools/lobby-depth.mjs`) on the
   lobby's static occluders: `roxy3d/out10t` plus the static pieces of `out10tm`, `out10tl`, `out10tpoll`, `out10titems`,
   `out10tps` as the page merges them (`lobby.html` `loadArtPack`, `mergeMarquee`, `mergeLeader`, `merge96`,
   `mergeProps`). Write the outputs **only** to a new folder `roxy3d/out10tdepth/` (never into existing packs; rule 8),
   at 2x: `_depth@2x.png`, `_depth2@2x.png`, a JSON listing every piece with its z, whether it matches the plate
   pixels (`--check`), and the exception list (pieces that must be sprites). Note the wall-top polygon clips
   (`tile_clips`) and how the depth map represents them.
3. **Phase 0: the floor benchmark.** Bring in Claude's untested spike from branch `experimental/lobby-glfloor`
   (`concepts/lobby-glfloor.html`, `roxy3d/tools/glfloor-tour.mjs`; copy them from `../standby-glfloor`, they are not
   committed there) and rework it to the plan's design: the DOM plate (lit_bg_dry@2x or the base + light-loop video as
   the live page uses it) under a **transparent** WebGL canvas that draws the room's real chatters as atlas sprites,
   occluded by your depth maps, along the poll zoom tour (wide, then 3 x in to the poll, hold, out, wide). Measure it
   against `lobby-qa.html` (poll screen open, director off) with the same tour, three runs each:
   - headless Edge, GPU rasterization, uncapped, 2560x1440: rAF fps, p95 and worst gap, main-thread and GPU-process
     ms per frame, GPU tile pool and missing-content reports (your job 32 trace tools);
   - the portable OBS (`roxy3d/qa-night/obs-portable`, your own collection copy) at 30, 60 and uncapped, one short
     visit each.
   Report whether the plan's gate holds: at least 2x headroom and no missing content. Include one wide and one close
   frozen frame of the benchmark next to the HTML lobby (crops are enough), so the depth occlusion can be checked.

## Rules

- Real chat only (`?everyone=1`; your own test server and relay on **18780-18789**, `DGG_RELAY=127.0.0.1:<relay>` as in
  job 32). Never touch 18770, 18765, 18790. If real chat can't be reached, report `blocked`.
- Portable OBS and headless Edge only; never the owner's OBS, VLC or other apps. Your line in
  `../standby/WORKING-ON.md`, `TIMING` while timing. No tree kills; close everything you start by exact PID.
- Live pages, `control.html`, `standby-server.js`, `shared/*.js` unchanged (copy a shared file into a new name if the
  benchmark needs changes). Nothing to main, hosted or the zip.
- Write only inside this worktree and `../standby/WORKING-ON.md`. Art packs are byte-exact: new files only, in new folders.
- Codex weekly usage: stop at a clean point at **75 % used** (owner, 14 Dec, for this run: "keep going until 75% usage on
  either"), and in any case at 90 %. Check with `bash roxy3d/tools/codex-usage.sh`.

## Deliver

`roxy3d/NOTES-33-lobby-rewrite.md` (plan review, phase 1 results, phase 0 tables and verdict, frames), the depth
folder, the reworked benchmark page and tools. Commit on `experimental/lobby-rewrite` and push. End with
`STATUS: done | partial | blocked - <one sentence>`.
