# Astra job 32: perf optimization pass, both rooms (portable OBS)

Brief by Claude (Opus 5.5), 14 Dec 2026. Branch `experimental/perf-14dec`, worktree `../standby-perf14` (from main
`e650e91e`). Owner, 14 Dec 2026: "another perf optimization run of the whole thing", in the **portable QA OBS only**
(his own OBS and VLC stay closed for this job: no real-load legs, ignore the real-load steps of older briefs).

Read first: `AGENTS.md` (Performance and OBS, "Test like the stream, judge by headroom", zoom/fade rule, fidelity
rule), `roxy3d/LAG-OPTIONS-2DEC.md`, the PROGRESS entries of 12 Dec (lobby poll-screen and film-overlay fix, shipped but
never timed under load; cold-load sheet queue) and your notes from jobs 14, 18/18b, 20-22 (same rig and tools:
`roxy3d/qa-night/tools/README.md`, `obsmeasure.mjs`, `obsprof.mjs`, `tracestate.mjs`, `pollprof.mjs`, `memcensus.mjs`,
`switchtest.mjs`, `roxy3d/tools/`).

## Scope

The live pages as they are today, both rooms: `lobby.html` (HTML lobby, moody `out10t` packs, Christmas art) and
`auditorium.html` (WebGL room, `shared/gl-room.js`), plus what happens between them: the panel's cut and the
fly-through/screen-shot transitions. The club is out of scope.

## Do

### Phase 1: baseline (report)

In the portable QA OBS (`roxy3d/qa-night/obs-portable`), both rooms loaded as browser sources as on stream (lobby
`?everyone=1&fit=cover`, auditorium `?everyone=1`), NVENC recording on (delete it afterwards), the auditorium showing a
keyed film stand-in as in job 14. Legs at his **30 fps**, **60 fps** and **uncapped**; for each, these moments,
reported separately:

- Lobby: settled (a page open 10+ min, a normal mix: people outside, chatting, at the jukebox; check
  `/ctl/room-state` and `/ctl/room-roster` on your server), repeated wide -> tight close-up -> wide zooms, and the poll
  screen up with 8 films (rebuild a poll from real data as in `pollprof.mjs draft:N`) at the wide shot.
- Auditorium: settled full house, repeated zooms, lights down and up with zooms during both fades.
- Between rooms: a cut through the panel (with its warm-up) and a raw OBS scene switch to the hidden room; the
  fly-through and T1/T2/T3 once each if your rig can drive them.

Per moment: median / p95 / worst frame interval, frames delivered, late frames, renderer main CPU per frame, GPU-process
time, OBS render lag and skipped frames. Note memory per process.

### Phase 2: where the time goes (report)

Profile the moments that are worst against their budget (33.3 ms at 30, 16.7 ms at 60, uncapped headroom). For each,
split the frame: script (which functions), style/layout, paint/raster (which layers, how many tiles), render passes,
GPU process, decode. Use headless Edge traces (`trace.mjs`, `tracestate.mjs`, `UNCAP=1`) to attribute, and OBS for the
real numbers. Rank the top costs with evidence.

### Phase 3: candidates (prototype + A/B)

Pick up to **four** candidates from phase 2 with the best expected gain for the least risk, and build each in the
**QA copies** on your branch (`lobby-qa.html`, `auditorium-qa.html`; a `shared/*.js` change is allowed in your worktree
when the cost is there, behind a URL flag so A and B can run from the same files). For each candidate:

- Paired ABBA in the portable OBS at 30, 60 and uncapped, at least 6 blocks per arm, the same moments as phase 1.
- **Picture check**: A and B must look the same at wide and close framing and during a fade (stills with animations
  frozen as in the README's pixel-identity recipe, plus a short clip at stream size). Anything that changes the look is
  rejected, however fast.
- Keep the full render resolution (1920x1080 layout, 2x art, canvases at devicePixelRatio x zoom). No lowering of
  quality, fps caps or art.

Don't retry what earlier passes measured as dead ends (page-side CPU tricks of 13 Nov, WebGL lobby, WebGPU, PixiJS,
see LAG-OPTIONS-2DEC.md and PROGRESS); say so if a candidate overlaps one and why it differs.

## Rules

- **Real chat only** (`?everyone=1&ctl=0` for headless pages). No `?demo=1`, no synthetic chat floods. The owner's relay
  on 18765 and his server on 18770 are **down and stay untouched**: start your own test server and test relay on your
  ports **18780-18789** (as in the 12-13 Dec PROGRESS entries: `DGG_RELAY=127.0.0.1:<your relay port>` for the screens
  server's own room). Never touch 18770, 18765, 18790. If real chat can't be reached, report `blocked`.
- Never open or drive the owner's own OBS, VLC, browser or other apps. Portable OBS and headless Edge only.
- Your line in `../standby/WORKING-ON.md` for the whole job, `TIMING` while a timed leg runs (`setup` otherwise). Before
  each timed leg, check `nvidia-smi` for `blender.exe` and no other line says `headless`. Claude is not using the GPU
  during this job.
- No tree kills. Close everything you start by exact PID and check none are left (Edge profiles, OBS, servers, relay).
- Live pages (`lobby.html`, `auditorium.html`), `control.html`, `obs-bridge.js`, `standby-server.js` stay unchanged.
  Nothing to main, hosted or the zip; Claude reviews and promotes.
- Git-ignored files the pages need can be copied from `../standby` (read only there). Write only inside this worktree,
  your QA output folder `roxy3d/perf32/` and `../standby/WORKING-ON.md`.
- Codex weekly usage: stop at a clean point at **90 % used** (`bash roxy3d/tools/codex-usage.sh`), write up what you
  have and end with `STATUS: partial`.

## Deliver

`roxy3d/NOTES-32-perf-pass.md`: the phase 1 tables (per fps leg and moment), the ranked cost breakdown with evidence,
and per candidate: what it changes, the A/B tables, the picture check result, memory cost, and a clear recommendation
(promote to the live page or not, and why). List what you could not measure. Commit notes, tools and the QA-copy
changes on `experimental/perf-14dec` and push the branch. End with
`STATUS: done | partial | blocked - <one sentence>`.

## Addendum (Claude, 14 Dec 2026, during the job)

Owner: "i don't care there's no drops at 30 or 60 fps, if you can find any gains use them" (now in AGENTS.md, "Take
every measured gain"). Judge every candidate by uncapped headroom and CPU/GPU per frame, not by late frames at 30/60.
Recommend promoting any candidate that measurably cuts cost and keeps the look, **in both rooms**: look for gains in
the auditorium too, even though it is clean at 30 and 60. The four-candidate limit is lifted while usage allows.
