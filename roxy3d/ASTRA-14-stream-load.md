# Astra job 14: how the rooms behave under real stream load (measure only)

Brief by Claude (Opus 5.5), 2 Dec 2026. Branch `experimental/stream-load` (from main `6b48b745`), worktree
`../standby-load`. Read `AGENTS.md` and the last entries of `roxy3d/PROGRESS.md` on main (29 Nov - 2 Dec perf and
WebGL entries), plus the "Decisions" in `../standby-webgl/roxy3d/WEBGL-ROOMS-PLAN.md`.

## Why

The owner wants to know every way the cinema could lag less, not only WebGL. All our timing so far ran the rooms in the
portable QA OBS **without** what a real stream adds: OBS encoding the output, the film playing under the keyed
auditorium, both rooms loaded at once. On a laptop RTX 3050 (6 GB) those share the GPU with the pages. So we don't
know how much lag on stream comes from the pages versus the load around them. This job measures that; no code changes.

## What to measure

In the portable QA OBS (`roxy3d/qa-night/obs-portable`, obs-websocket 4466, DevTools 9333, started with
`--portable --multi --disable-shutdown-check --minimize-to-tray --remote-debugging-port=9333`), 2560x1440 canvas, the
**live pages** from your worktree on your test server, real chat, full house:

1. Baseline: the existing scenarios (`../standby/roxy3d/qa-night/tools/stut60.mjs`, auditorium and lobby; copy it under
   your own name if you change it, set `CTL`/`RELAY` to your ports) at **30 fps** (custom, like the owner) and at 60.
2. The same with OBS **recording** at stream-like settings: NVENC H.264, 2560x1440 at 30 and 60, CBR about 8-12 Mbps
   (write the exact settings you used; do not open the owner's private files in the parent folder, such as
   `streamEncoder.json` or `service.json`).
3. Then also with a **film playing** under the keyed auditorium: a media source with a local video (one of
   `roxy3d/fly/**/*.webm|mp4` or `intro-dinkdonk/`; no downloads), and with **both rooms** loaded as sources in the
   collection (one on program, one hidden), as on stream.
4. For each leg: page late frames and worst gap per step (stut60's own table), OBS skipped/lagged frames (rendering and
   encoding, from obs-websocket `GetStats`), GPU and CPU load. Also one OBS **scene cut** to the hidden room per leg
   (the first-show freeze; `../standby/roxy3d/qa-night/tools/firstshow.mjs` shows how).

## Deliverable

`roxy3d/NOTES-A14-stream-load.md`: a table per room and frame rate (baseline / + recording / + film and both rooms),
what changes, and your read of where stream lag would come from. Commit the notes and any tool you add on
`experimental/stream-load`.

## Rules

- Portable OBS only, never the owner's OBS or collection. The OBS tools take a lock (`res/obs.lock`); Claude will not use
  the portable OBS while you run. Keep recordings under `roxy3d/qa-night/` in your worktree's ignored folders or the
  temp folder, and delete large ones when done (say what you kept).
- Your ports 18780-18789 (server from your worktree, relay from `../dist/pkg-trim/DinkDonk-Cinema/chat-relay`). Copy
  `../standby-perf60/cache/room-state-18773.json` into your worktree's `cache/` as the full-house seed for your server
  port. Real chat only (`?everyone=1`, never `?demo=1`). Stop everything you start by exact PID; never touch 18770,
  18765, 18790 or Claude's 18771-18779. Add a GPU line to `../standby/WORKING-ON.md` while you time; remove it after.
- Codex weekly usage: pause at a clean point at 95% used.
- End your reply with one line: `STATUS: done | partial | blocked - <one sentence>`.
