# Astra job 100: perf passes for the lobby and City view (owner, 21 Dec 2026)

Owner, right after City view (queue 109) went live: "ship it and after, perf sessions for the lobby and city".
Branch `perf/lobby-city` in worktree `../standby-city` (from main 98e7606b, City view included). Read AGENTS.md
(Performance and OBS rules), `roxy3d/PROGRESS.md` (newest entries), `roxy3d/three/p82/RESULTS-lobby-gpu.md`
(earlier lobby breakdown) and `roxy3d/three/p82/RESULTS-city109.md` (today's City view numbers) first.

## How (owner's standing perf rules, AGENTS.md)

- **Profile first, short tours.** One short scripted tour, about 2-3 minutes, uncapped (`?fps=0`), real chat only,
  under a trace; rank what costs the most GPU, CPU and memory. Judge candidates by the same tour, a few runs each.
- **Judge by GPU work per frame** (WebGL timer query in `roxy3d/three/p82/tour.mjs`), with GPU clock, power and limit
  reason, and the share of the GPU at 30 and 60 fps (GPU ms x fps / 1000). 75 W / ~1,600 MHz = full power.
- **Take every measured gain** that keeps the look: compare original and candidate stills at wide and close framing
  (and City view) before calling it a win. **Keep the full render resolution** (1920x1080 layout, 2x art, canvases at
  devicePixelRatio x zoom): no lowering resolution, MSAA off, or cutting art density as a "fix" unless the look is
  unchanged in labelled before/after stills. More RAM or VRAM is fine; note it.
- Any method is open (shader changes, merging draws, culling, LOD for far detail, caching, half-res for passes that
  don't show it, moving work off the main thread). Research online/GitHub for three.js techniques where useful.
- **Separate short tests**, each one room or moment; write each result into the results file before the next test.
- One GPU: check `WORKING-ON.md` and `nvidia-smi` (no `blender.exe`) before timing; no timing while your own headless
  QA runs. An idle portable QA OBS that someone left open may be listed by nvidia-smi: `IDLE_OBS_OK=1` lets the tour
  run; say so in the results.
- **Ports: yours are 18780-18789.** `tour.mjs` hard-codes Claude's (relay 18776, server 18777/18778, CDP 18779): make
  them configurable by env in your copy (keep Claude's as the default) and run on yours. Playwright: pass
  `PW=file:///C:/Users/maxsp/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright-core/index.mjs`.
  The chat relay for tests: `../dist/pkg-trim/DinkDonk-Cinema/chat-relay/server.js` with `DGG_OBS_PORT=<your port>`;
  the server: `STANDBY_PORT=<port> DGG_RELAY=127.0.0.1:<relay port> node standby-server.js` from this worktree.
  Stop your servers, relays and browsers by PID afterwards. Muted browsers (`--mute-audio`).
- Don't edit the live checkout (`../standby`). Work and measure on this branch only; no commits; Claude reviews,
  checks the look and ships the winners.

## Part 1: the lobby (do this first, then stop)

Tour: `tour.mjs B lobby 0 <tag> short` (wide, follows in and out, poll screen zoom in/out, a filter, an event). Also
one short run of the wide shot alone, in Snow and in Blizzard (Snowfall setting), since the snow passes changed today.
1. Baseline: two runs, results table (GPU ms mean/p99/max per window, frame worst, power/clock, VRAM).
2. Profile: per-pass GPU (`passes` flag) and the biggest scene groups (`diag-objects`), CPU profile (`profile`).
   Rank the top costs. Earlier leads (RESULTS-lobby-gpu.md, 17 Dec): the main building model ~8 ms of ~10 ms scene,
   nine over-dense snow drifts at 118 k triangles each (~3 ms together), Tree 353 k, Glass 333 k, Claw 272 k,
   Marquee 221 k; MSAA 2.8 ms; glow already half-res. Check what is still true.
3. Candidates: try the most promising few (for example decimating the over-dense drifts and props where the stills
   don't change, cheaper snow/weather passes, skipping work the frame doesn't show). Each candidate: a few short runs
   and labelled before/after stills (wide, a 4x close-up, poll zoom).
4. Deliverable: `roxy3d/three/p82/RESULTS-100-lobby.md` (ranked costs, each candidate with measured gain and look
   verdict), the winners as uncommitted changes on this branch, stills in `roxy3d/three/p82/out/perf100/`,
   numbered progress pictures. Notes in `roxy3d/NOTES-100-perf.md`, PROGRESS entry.
   End Part 1 with `STATUS: part 1 done - ...` and stop; Claude reports to the owner and resumes you for Part 2.

## Part 2: City view (after Claude resumes you)

Tour: `tour.mjs B city 0 <tag>` (wide 20 s, pull-out, 2 min held at 0.14, back). Today's numbers: City view held
10.9 ms GPU/frame, wide 12.6, one 57-70 ms frame at the switch-on from `backdrop()` in `shared/three-city.js` (its
first CPU cut of the lobby GLB's static index buffers; it can't run at load because the flight rig splits those
buffers a few seconds later). Profile City view's passes and city meshes, rank costs, try candidates (for example
building the backdrop cut incrementally or right after the split finishes, cheaper city shaders, instancing/culling,
LOD for far blocks, the post passes at 0.14), same rules and look checks (0.14, 0.35, 0.08, the saucer with
`?ufo=1`, Blizzard). Deliverable: `RESULTS-100-city.md`, winners uncommitted, notes, PROGRESS, `STATUS:` line.

Write only inside this worktree (`roxy3d/` for results, notes, pictures; `shared/`, `cinema-3d.html` for code
candidates). End each part with the STATUS line.
