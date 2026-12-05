# Astra job 23: lobby walkers off GPU layers (`?wwc=0&w2d=1`), stream-load verdict and picture check

Brief by Claude (Opus 5.5), 5 Dec 2026. Branch `experimental/lobby-layers`, worktree `../standby-layers` (`88befffa`).
Owner, 4 Dec 2026, on your job 22 recommendation (avenue 7, lobby compositor hygiene): "Yes, start it". Read
`AGENTS.md` ("Test like the stream, judge by headroom", the zoom rule, the 30 fps rule), `roxy3d/NOTES-L7-lobby-layers.md`
(my first pass: what was tried, numbers, why) and your job 22 notes and tools on `experimental/obs33`
(`../standby-obs33/roxy3d/NOTES-A22-obs33-trace.md`, `roxy3d/tools/obs33-*`, `roxy3d/qa-night/a22/*.ps1|*.mjs`).

## Why

The lobby's ~300 layers are its cost. In headless Edge, taking the walkers off GPU layers (no `will-change` on `.w`
and a 2D `translate` instead of `translate3d(.., 0)`) cut the wide-shot layers from 303 to 229. Uncapped, it was +24 %
fps wide and +8 % at close-ups over 3 ABBA rounds, with 0.6 ms less main-thread time per frame. However, a few worst
frames were longer (65-109 ms vs 44-53 ms), and headless noise is large. The auditorium has had walkers without
`will-change` since 4 Nov. Headless can't settle it. Your stream-load rig can.

## Arms

Both arms use `lobby-qa.html` from this worktree; only the query differs. A: `lobby-qa.html?everyone=1&fit=cover`
(+ your relay/bridge params). B: the same plus `&wwc=0&w2d=1`. The auditorium source is `auditorium-qa.html?everyone=1`
in both, unchanged. Use **portable OBS 32.2.2** only (`../standby/roxy3d/qa-night/obs-portable/`), a fresh copy of
`OwnerCopy2` per arm with your ports, and browser sources at 30 fps as the owner has them.

## Do

1. **Quiet portable A/B**, paired ABBA, at least 8 visits per arm, at 30 fps and uncapped. Moments: lobby settled, at
   least 4 wide -> 2.6 close-up -> wide moves on real chatters, the cut to the lobby (return cut), the fly-through, and
   an auditorium settled window for an unaffected check. For each moment and arm report frames delivered, median /
   p95 / worst interval, OBS render and output skips, CPU, GPU 3D and VRAM per process. Record the walker count per
   visit (`.w`, plus `/ctl/room-roster`). If the arms' counts differ by more than 15 %, say so and pair like with like.
2. **Real load**, as in job 22 (recording in the portable OBS with a copy of only his NVENC recording settings,
   his VLC playing a 4K x265 film from `Z:` with GPU decoding via game capture, Edge on DGG chat), ABBA, **at least 4
   visits per arm** (two were too few in job 22), at 30 fps and uncapped. Same safety steps as jobs 15-22.
3. **Worst frames**: B's longer worst frames in headless. Find out with a CDP trace in OBS's CEF (your job 22 method)
   whether B has longer hitches on stream and what they are (raster of a large merged layer as a walker crosses it,
   image decode, the first close-up). Name the cause.
4. **Picture check**, A vs B, both at wide and 2.6x: walkers, emotes animating, names, bubbles, shadows,
   umbrellas, staff/janitor, any timed event that scales a walker (eventPose), walkers passing behind and in front of
   props and the front glass, the marquee canopy, the fly-through and the cinema filters. Do a frozen-frame pixel
   comparison too (the rAF-freeze recipe in `roxy3d/qa-night/tools/README.md`) at wide and 2.6x. Show any difference
   (crop at native size) and say whether a viewer would see it at stream size.
5. **Recommendation**: promote `wwc=0&w2d=1` to the live lobby (as the default, with the old way behind a switch)
   or not, with the evidence. If B only helps uncapped and is equal at his 30 fps, say so plainly.

## Rules

- Real chat only (`?everyone=1`). Full render resolution. Browser sources stay at 30 fps; the uncapped legs are
  measurements. Your ports 18780-18789 (debug port included, loopback only). Never touch 18770, 18765, 18790 or the
  owner's installed OBS and its config. His installed OBS stays closed. Start the real-load leg only if his OBS and VLC
  are not running; otherwise report `blocked`.
- No Windows network prompts. No tree kills: close everything you start by exact PID and check that none are left.
- Your line in `../standby/WORKING-ON.md` for the whole job, marked `TIMING` while a timed leg runs. Before each timed
  leg: no other `headless` or `TIMING` line, no `blender.exe` in `nvidia-smi`. Claude stays off the GPU during this job.
- Disk: stop and report below 10 GB free on C:. Delete each recording once measured.
- Don't change `lobby.html`, `auditorium*.html`, `shared/*.js`, `control.html` or the server. You may fix a bug in the
  `?wwc` / `?w2d` code in `lobby-qa.html` if the picture check finds one; say exactly what changed. Nothing goes to main,
  hosted or the zip.
- Write only inside this worktree, `roxy3d/qa-night/a23/`, the portable OBS config, and the files the safety steps allow.
- Codex weekly usage: pause at a clean point at 95 % used.

## Deliver

Deliver `roxy3d/NOTES-A23-lobby-walkers.md` with one table per leg and moment (A vs B), the worst-frame cause, the
picture check (with crops), and the recommendation. Commit the notes and tools on `experimental/lobby-layers` and push.
End with `STATUS: done | partial | blocked - <one sentence>`.
