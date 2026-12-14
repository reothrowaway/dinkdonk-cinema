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

## Addendum 2 (Claude, 14 Dec 2026, ~22:05): new method, profile first

Claude stopped your session during the uncapped prop-cache series (`pair-unlimited-1 A`), at the owner's direction.
**First clean up what is still running from it**: portable OBS (PID 36472, ports 18787/18789, it may still be
recording: stop and delete the recording), bridge 34700 (18783), screens server 26500 (18782), test relay 7888 (18781),
and any headless Edge. Reuse them later if you like, but don't leave them idle on the GPU.

**What the owner wants, in his words (14 Dec):** the long measurement sessions take far too long. The rooms are "at the
end of the day just static images", so it makes no sense that they take so much CPU and GPU. His real complaint: when
he zooms in and out in the lobby (zoom in to the poll, then out), fps drop hard, and then "the whole scene starts
getting really foggy", stutters, emotes and layers disappear, emotes turn into **black blocks**, other layers pop in
black, "and sometimes it doesn't even recover". The goal is to cut the CPU and GPU cost of both rooms and avoid fps
collapses. He is open to **anything**: different methods found online or on GitHub, and even "completely changing the
whole method of how we render stuff ... maybe we use three.js, maybe WebGL, maybe Godot, maybe something completely
different. A complete rewrite is not out of the question if the performance gains are there."

**Drop** the 12-visit ABBA OBS series and the prop cache (it targets returns, slowed every zoom pair and cost about 171
MiB; write its result into the notes as rejected). The entry gate can be checked in the auditorium tour below.

**New method:**

1. **Profile tours (short).** One scripted tour per room, about 2-3 minutes each, headless Edge, 2560x1440, GPU
   rasterization, uncapped, real chat, using every feature of the room:
   - Lobby: settled wide; poll on; **zoom in to the poll and back out, three times** (the owner's case); the other
     director close-ups; cinema filters cycling and off; one event; speech bubbles; a return from hidden.
   - Auditorium: settled; zooms; lights down and up with zooms during the fades; the page side of the screen shots.
   Trace with timeline, cc, gpu, viz, frame and **memory-infra** categories, plus a CPU profile. Out of it, a ranked
   table of what costs the most, per feature and per element or layer: main thread (script, style, paint, layerize),
   raster, compositor, GPU process, layer count, GPU and tile memory against Chromium's budget, decoded image memory,
   dropped and partial frames, checkerboarded or missing tiles.
2. **Explain the black blocks** with evidence. Likely suspects to confirm or rule out: GPU tile memory over budget at
   the poll close-up (2x art times zoom, many large layers), so tiles are evicted and drawn empty or black; decoded
   emote frames discarded under memory pressure; a lost WebGL context that is never restored ("doesn't recover").
   Reproduce it if you can (the portable OBS at the owner's 2560x1440 canvas) and show it in a frame.
3. **Research online** (web and GitHub): how comparable projects (browser stream overlays, OBS browser-source scenes,
   2D isometric scenes made of layered pre-rendered art with many sprites, Chromium/CEF compositor and tile-memory
   limits) got their pages cheaper. Weigh the renderer options against our ranked costs: tune the current DOM lobby;
   move the lobby to one WebGL canvas like the auditorium's `shared/gl-room.js`; PixiJS; three.js; a Godot web export;
   anything else you find. For each: expected gain, risk in OBS's CEF, what it means for the art packs, the walkers and
   the control panel, and how big the job is. Link the sources. `roxy3d/RESEARCH-perf-14dec.md` (on main) has
   Claude's earlier research.
4. **Quick prototypes, quick A/B.** Build the most promising options as small prototypes in QA copies or new
   `*-qa`/concept pages (a rewrite starts as a spike: the lobby plates plus walkers at the poll zoom is enough to
   measure). Judge each with the **same tour trace**, 3 runs off and 3 runs on, in minutes. Only a winner gets one short
   confirmation in the portable OBS: one visit each at 30, 60 and uncapped, focused on the poll zoom in and out, plus
   the picture check at wide and close framing. Full render resolution and the look stay (hard rules 2 and 3).
5. **Write the ranked table, the black-block explanation and the research early** in `NOTES-32-perf-pass.md` (by
   about 45 minutes in), before the prototypes, so Claude can show the owner. Then add each prototype's result.

A full rewrite is the owner's call: recommend it with the numbers from your spike and a plan, but don't port the whole
room. Small in-page wins that pass the tour A/B are recommended for promotion as before. All other rules of this brief
stay.
