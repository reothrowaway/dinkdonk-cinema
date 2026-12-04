# Astra job 22: OBS 33.0.3 (Chromium 150) vs OBS 32.2.2 (Chromium 127), and a trace inside OBS's own browser

Brief by Claude (Opus 5.5), 4 Dec 2026. Branch `experimental/obs33`, worktree `../standby-obs33` (main `7c7305ff`).
Owner, 4 Dec 2026, after the GitHub research (`roxy3d/RESEARCH-perf-github-4dec.md`, avenues 1 and 2): "you can go
ahead with 1 and 2". Read `AGENTS.md` ("Test like the stream, judge by headroom", the zoom/fade rule, the 30 fps rule),
the research notes, and your job 20 notes (`roxy3d/NOTES-A20-walker-timing.md`, same rig and block design; its tools are
on `experimental/aud-walkers` in `../standby-walkers/roxy3d/qa-night/a20/` and `roxy3d/tools/`).

## Why

The owner's OBS is 32.2.2, whose browser sources run CEF 127 (Chromium 127, July 2024). OBS 33.0 (23 Oct 2026) moved
to CEF 150 (obs-studio#13900); 33.0.3 is the latest. Nobody has measured our pages in it. The second question is where
the frame time goes on stream: our traces so far ran in headless Edge or without his load, never inside OBS's own CEF
under his real load.

## What is ready

- **OBS 33.0.3 portable**: `../standby/roxy3d/qa-night/obs33-portable/` (official Windows x64 zip from the GitHub
  release, SHA-256 `18a68c325adbda6f6082d5281021a8d1e35a6432842800618e8690b71925c107` = the release digest, Authenticode
  valid, OBS Project LLC; CEF `150.0.30-7871 chromium-150.0.7871.287` in `core/obs-browser/`). Nothing configured yet:
  make it portable (check where 33 expects `portable_mode.txt`; its layout has `core/` instead of `obs-plugins/`) with
  its own config inside that folder.
- **OBS 32.2.2 portable**: the established `../standby/roxy3d/qa-night/obs-portable/` (CEF 127).
- The pages: today's main (walker change live). Serve them from this worktree on your ports.

## Do

1. **Same scene in both.** A fresh copy of the established `OwnerCopy2` collection for each OBS (your ports for pages,
   relay, bridge, websocket), both rooms loaded (`auditorium.html?everyone=1` and `lobby.html?everyone=1&fit=cover`),
   real chat, browser sources at 30 fps as the owner has them, hardware acceleration on. Record in each OBS's log the
   adapter line, and from each page once `WEBGL_debug_renderer_info` UNMASKED_RENDERER: both must render on the NVIDIA
   RTX 3050. If 33's `obs-browser-page.exe` (new path) lands on the Intel GPU, stop that leg and report it: changing the
   Windows per-app GPU setting is the owner's call.
2. **Portable A/B (quiet rig)**: paired ABBA, at least 8 blocks per arm, at **30 fps**, **synced 60** and **uncapped**,
   plus uncapped with your ~50 % CPU stress helper. Moments per block as in job 20: settled rooms, repeated wide -> 2.6
   close-up -> wide zooms in both rooms, auditorium lights down and up with zooms during the fades, a cut to the lobby
   and back (the fly-through), T1/T2/T3. Report median / p95 / worst frame interval, frames delivered, OBS render lag
   and skipped frames, CPU and GPU per process (obs64, the browser GPU process, renderers), VRAM per process.
3. **Real load**, his 30 fps and uncapped, paired ABBA: the same as job 20's real-load leg but the recording runs in the
   portable OBS of each arm, with a copy of **only his recording/encoder settings** (NVENC settings from his profile;
   never his stream service file or anything with a key) and his VLC playing a 4K x265 movie from `Z:` with GPU
   decoding, captured by game capture, plus a browser open on DGG chat. His installed OBS stays closed and untouched
   (start only if his OBS and VLC are not running, else report `blocked`). Every safety step from jobs 15-21: his VLC
   prefs restored byte for byte, close by exact PID, delete every recording, `recguard.mjs`.
4. **Trace inside OBS's CEF**, both versions, under the real load: start each OBS with
   `--remote-debugging-port=<your port>` and `--remote-allow-origins=http://127.0.0.1:<that port>` and drive it from a
   script over CDP (no GUI, rule 9). Per room and moment (settled, zoom, fade, cut): main-thread time per frame by
   category (script, style, layout, paint, GC), GPU process time per frame, frames produced vs presented; for the lobby
   the layer count with compositing reasons and memory (LayerTree), tile memory and whether tiles go out of memory or
   re-raster during zooms (`cc` trace categories). Answer plainly: **on stream, is each room limited by its main thread,
   by Chromium's compositor/raster, or by the GPU?** Name the three biggest costs per room.
5. **Picture check**: both rooms must look the same in 33 and 32 (wide, 2.6x, mid-fade, names, bubbles, emotes
   animating, the cinema filters, the keyed film cut-out in the auditorium, transitions). Report any difference or new
   console error in CEF 150.
6. **Optional, only if time and usage allow**: one A/B of `--force-gpu-mem-available-mb=1024` on the faster OBS, only
   if step 4 shows lobby tiles going out of memory or re-rastering.

## Rules

- Real chat only (`?everyone=1`). Full render resolution. Browser sources stay at 30 fps for the owner's setting (the
  60 and uncapped legs are measurements, not a suggestion). Your ports 18780-18789; the debugging port is one of them,
  loopback only. Never touch 18770, 18765, 18790 or the owner's installed OBS and its config.
- **No Windows network prompts**: if 33's new `obs64.exe` (or its browser) would make Windows ask about network access
  (for example obs-websocket listening on all interfaces), find a loopback-only setting; if there is none, stop and
  report it instead of adding firewall rules.
- No tree kills; close everything you start by exact PID and check none are left (ports, OBS, CEF, VLC, Edge).
- Your line in `../standby/WORKING-ON.md` for the whole job, `TIMING` while a timed leg or recording runs. Before each
  timed leg: no other `headless` line, no `blender.exe` in `nvidia-smi`. Claude is not using the GPU during this job.
- **Disk**: C: has about 25 GB free. Delete each recording once measured; stop and report if free space drops below 10 GB.
- Don't change pages, `shared/*.js`, `obs-bridge.js`, `control.html` or the server. Nothing to main, hosted or the zip.
  Git-ignored files the pages need can be copied from `../standby` (read only there).
- Write only inside this worktree, `roxy3d/qa-night/a22/`, the two portable OBS folders' own config, and the files the
  safety steps allow.
- Codex weekly usage: pause at a clean point at 95 % used.

## Deliver

`roxy3d/NOTES-A22-obs33-trace.md`: one table per leg (30 / 60 / uncapped / stress / real load) and moment, OBS 32 vs 33;
the trace findings per room (what limits it on stream, the three biggest costs, lobby layer and tile numbers); the
picture check; and a clear recommendation: **should the owner upgrade to OBS 33.0.3** (with anything he must check
after upgrading), and **which research avenue the trace says to do next** (with the evidence). Commit notes and tools
on `experimental/obs33` and push. End with `STATUS: done | partial | blocked - <one sentence>`.
