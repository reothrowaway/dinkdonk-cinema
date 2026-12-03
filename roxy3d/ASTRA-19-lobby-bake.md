# Astra job 19: fewer lobby layers (art baking), research and prototype

Brief by Claude (Opus 5.5), 3 Dec 2026. Branch `experimental/lobby-bake`, worktree `../standby-bake` (main `d51b078e`).
Owner, 3 Dec 2026, picked "lobby art baking" as the next optimization.

Read `AGENTS.md` (especially "Test like the stream, judge by headroom", the zoom rule and the art workflow), then:
- your job 16 notes `../standby-cpu/roxy3d/NOTES-A16-cpu.md` (branch `experimental/cpu-research`): the settled lobby
  spent 297 ms/s on the compositor thread and 824 ms/s in the GPU process, and "the lobby's larger CPU opportunity is
  in native compositing" (your table row 3: no redundant layer identified, no savings estimate);
- your job 10 inventory `../standby-webgl-lobby/roxy3d/NOTES-A10-lobby-inventory.md` and job 13 `NOTES-A13-lobby-speed.md`;
- `roxy3d/PROGRESS.md` 18 Nov 2026 ("Why Moody runs lighter than Normal") and `roxy3d/NOTES-95.md` point 6.

## Why

The art-baking saving logged in November (NOTES-95 point 6, about 19% at 30 fps) was measured on the retired normal
lobby. Brief 104 already baked most of it into the moody lobby (`out10t`): marquee, Dear Leader, jukebox and TV light
and shadow are in the pictures and the wet loops are gone (~290 layers vs ~590). Since then layer packs and page items
were added (`out10tpoll`, the 29 Nov batches). Nobody has measured what is left: which lobby layers are still stacked,
blended or redrawn, and how much of the compositor/GPU-process time fewer layers would buy.

## Do

1. **Inventory today's lobby** (`lobby-qa.html?everyone=1`, wide and at 2.6 follow): every composited layer/picture,
   with its pack, size at 2x, blend mode, whether it ever changes (static, loop, page-animated, depends on chat or
   the camera), and what sits above and below it. Count layers and blended pieces now vs the 18 Nov figures. Use
   Chrome's layer/raster tracing (or your job 13/16 tools) to say which layers cost the compositor and GPU process most.
2. **Find merge candidates:** groups of static or same-timing pictures that could become fewer, larger pictures
   without changing the picture. Walkers, glass, street lights and the marquee share depth ordering (your job 16 note):
   a merge must keep every walker's occlusion exactly as today.
3. **Prototype without Blender:** build the merged pictures offline from the existing pack PNGs (same pixels, no
   re-render) into a new staged folder (`roxy3d/out10tbake/`, with a SHA-256 manifest like the other packs) and a
   `?bake=1` switch in `lobby-qa.html` only. Check the picture: frames with and without `?bake=1` must match at wide,
   close-up and during the marquee/jukebox/TV loops (pixel difference 0, or say exactly where and why not).
   Merges that would need a new Blender render: list them with their estimated gain, but don't render anything.
4. **Measure** A (`bake=0`) vs B (`bake=1`), paired ABBA, at least 8 blocks per arm, both rooms loaded, real chat:
   - portable QA OBS at his 30 fps, synced 60 and uncapped, plus uncapped with your ~50 % CPU stress helper;
   - moments: settled wide, repeated wide -> 2.6 close-up -> wide zooms, a follow, a cut from the auditorium back to
     the lobby;
   - report fps, median / p95 / worst frame interval, compositor-thread and GPU-process ms/s, renderer main ms/frame,
     OBS render lag, and the memory cost (more VRAM/RAM is fine, note it).
   - If B gains in the portable legs, repeat 30 fps and uncapped **under his real load** with every Safety step from
     jobs 15-18b (start only if his OBS and VLC are not running, else report `blocked`; a copy of his collection; INIs
     restored byte-for-byte; close by exact PID; delete every recording; `recguard.mjs`). If B does not gain, skip
     the real-load leg and say where the lobby's frame time goes instead (one trace is enough).

## Rules

- Real chat only (`?everyone=1`). Full render resolution and 2x art. Your ports 18780-18789. Never touch 18770, 18765,
  18790. No tree kills; close everything you start by exact PID and check none are left.
- Your line in `../standby/WORKING-ON.md` for the whole job, with `TIMING` while a timed leg or recording runs
  (`setup` otherwise). Before each timed leg, check no other line says `headless` and `nvidia-smi` shows no
  `blender.exe`. Claude is not using the GPU during this job.
- No Blender renders, no RunPod. Don't re-save or re-encode existing pack files (rule 8); new merged files go only in
  the new staged folder. Live pages, `shared/*.js`, `control.html`, `standby-server.js` and `obs-bridge.js` stay
  unchanged. Nothing to main, hosted or the zip.
- Git-ignored files the pages need (for example `roxy3d/qa11/` for the auditorium) can be copied from `../standby`
  (read only there). Your job 17/18 harness (`../standby-return`, `../standby-sprites`) is the latest working rig.
- Write only inside this worktree, your QA output folders and the files the Safety section allows.
- Codex weekly usage: pause at a clean point at 95 % used.

## Deliver

`roxy3d/NOTES-A19-lobby-bake.md`: the inventory (table), the merge list (done offline vs needs a render, with estimated
gain each), the picture check, the timing tables per leg and moment, the real-load result if run, and a clear
recommendation (promote `?bake=1`, propose a render for the remaining merges, or stop, and why). Commit the notes,
tools, `lobby-qa.html` and the staged pack on `experimental/lobby-bake` and push. End with
`STATUS: done | partial | blocked - <one sentence>`.
