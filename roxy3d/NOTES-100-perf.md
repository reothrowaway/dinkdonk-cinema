# Job 100 · Lobby · 21 Dec 2026

Worktree `standby-city`, branch `perf/lobby-city`, HEAD `e698f73c` over `98e7606b`. Part 1 only.
[Measurements](three/p82/RESULTS-100-lobby.md) · [Local comparisons](three/p82/out/perf100/) · [Profiles](three/p82/profiles/).

## Reproduction

- Run the packaged relay with DGG_OBS_PORT=18780 and this checkout's standby-server.js with STANDBY_PORT=18782 and DGG_RELAY=127.0.0.1:18780. Both the room and browser use this relay. Set admission to everyone on the test server.
- Run `node roxy3d/three/p82/tour.mjs B lobby 0 <tag> short keeptrace` with that server and relay environment, CDP_PORT=18783 and PW pointing to Playwright Core's index.mjs. Off-screen muted Edge at 2560×1440, DPR 1, real chat with everyone=1. Use IDLE_OBS_OK=1 only for the already idle portable QA OBS. Check WORKING-ON.md and GPU occupancy first.
- Set the test panel's morerain to 2 for Snow or 6 for Blizzard and match the query with EXTRA. Add wideonly for the 30 s hold. The profile uses short passes profile lean (CPU samples with frame trace). Object passes use B diag-objects 0, short passes keeptrace and TOP=20, then DRILL=doorsRoot. Preserve one report per test before starting the next.
- The [meshoptimizer guide on indexing](https://github.com/zeux/meshoptimizer#shadow-indexing) explains why all attributes used by a pass matter when sharing vertices. [Three.js BufferGeometry](https://threejs.org/docs/pages/BufferGeometry.html) and the bundled three.js renderer were checked against this checkout. No dependency or art pack changes.

## Checks and boundaries

The three.js powder shader consumes the baked UV and light UV. Only PRINTED samples the third chart. The repeated mesh has many splits in that unused chart. Candidate A compares the position and both active UV pairs exactly and leaves printed materials alone. No triangle removal, lighting approximation or alteration of packed art.
Candidate B uses the full-resolution glow core as a test for light streaks. The two positive separable kernels cover each diagonal tap through radius four. The halo and the 16 original streak taps remain unchanged wherever the core is nonzero.

Candidate C in `shared/three-snow.js` skips noise and shadow calculations outside the wind-axis bounds of a roof vent’s snow wake. With scour ≥ −0.5 the bare patch has radius ≤ 1.28 / 2.12 about −0.105. Its far negative edge is above −0.71. The tail and shadow are zero past 2.36. The change leaves the field inside the bounds untouched.

## Local evidence and handoff

The harness in `three/p82/tour.mjs` now reads the relay, server and CDP ports from the environment, keeps the old defaults, mutes Edge, and supports wideonly and lean. QA and alternating tests in `three/p82/out/perf100/` used local script overrides and streamhost=0. One sandbox launch failed before CDP and one screenshot attempt did not receive room events. Neither counted. Successful shots replaced that attempt. The original, A and A+B replayed the same frame and cast, with an original repeat as a noise check. The second Blizzard set replayed original, B, A+B and A+B+C. Full PNGs are named by number and variant. [Snow](three/p82/out/perf100/01-wide-final.png) · [4× bus stop](three/p82/out/perf100/03-drift-final.png) · [Poll](three/p82/out/perf100/04-poll-final.png) · [Blizzard](three/p82/out/perf100/06-storm-all.png) · [4× roof](three/p82/out/perf100/07-storm4x-all.png) · [Blizzard poll](three/p82/out/perf100/08-stormpoll-all.png).

The shared drift lost about 5.65 MiB of attribute data. Peak board use increased by 152 MiB comparing the highest of each pair of Snow tours. Crowd size, idle VRAM and caches varied. Compare all windows in the report. Normal Snow GPU time improved, while the Blizzard hold still had 28 GL intervals above 33.3 ms. No claim of stable capped playback. The original Blizzard image has small black diagonal crosses in one corner that the streak guard removes. Review this detail, the startup variation and the frame pacing before shipping.

All timing and QA were local to this worktree. No City view work, owner app changes, published artifacts or commits. The results and pictures live under a Git-ignored work folder. Keep the local evidence with the checkout.
