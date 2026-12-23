# Performance session after the filters and the life work (owner's goal, 22 Dec 2026: "after that you should stop and spawn another session that will be in charge of profiling and making perf optimizations")

Read first: `AGENTS.md`, `docs/workflows/performance.md`, `roxy3d/NOTES-121-life.md`, the newest entries of `roxy3d/PROGRESS.md`, and the memory notes
perf-pass-2026-12-21, perf-tests-also-unlimited-fps, gpu-free-before-timing.

**What to measure**
1. main (live, 9acb8dc1): the twelve filters (`shared/three-looks.js`) and twice the traffic. Known so far: a filter's own pass costs 1.0-2.8 ms at 2560x1440
   (measured with readPixels around `present`, while another program used the GPU, so measure again). The chatters' mask pass isn't in that number.
2. branch `life/lobby-cart` (worktree `../standby-life2`), NOT live and not yet approved by the owner: emote waves, seat gestures, thrown popcorn and snowballs, breath,
   roof snow, alley arrivals, staff jobs, janny carts in both rooms, pigeons, slips. Compare with main: GPU ms per frame, page CPU, memory, slow frames.
   Switches to separate the parts: `?small=0`, `?seats=0`, `?cart=0`.

**Leads**
- Hall: gestures change poses all the time, so caches of settled guests (sprite list, walker memo in `three-aud-life.js`) may hit less often.
- Lobby: every small effect is a textured card and a sorted item in `three-crowd.js` (`airborne`, `items.sort`). Busy moments have dozens.
- Lobby cart: 28,912 more triangles, always drawn; not in the triangle cut (`LOOSE` in `three-cut.js`).
- Filters: Pocket console and Comic book sample the picture most. The mask redraws all cards once more. `Rave trails` and `Starry night` keep extra targets.
- Traffic: each car is its own clone with several meshes and draw calls; two on the road on average, up to four or five.
- Memory is not a lead: side by side for 8 minutes main and the life branch both swing between 684 and 790 MB and come back; allocation sampling shows
  about 1 MB kept in either. 31 minutes in the hall leveled off at 800 MB.
  A 70-minute soak with room changes and filters went from 740 to 874 MB with a peak near 950, so a run of several hours is still worth a look.
- After about 25 minutes of quick room changes the lobby logged `emote atlas full` once (`gl-emotes.js`, same code on main). `three-crowd.js` repacks it and shows a stand-in
  face meanwhile. Check what the repack costs and how long the stand-in stays.
- Branch tip to compare: `life/lobby-cart`. Keep the tab you time in front: a background tab runs the simulation 40 % slower.

**Rules that matter here:** uncapped only (`?fps=0`), short separate tests, GPU ms per frame, real chat only (test pages need `&relay=127.0.0.1:<port>`), nothing
else on the GPU (`WORKING-ON.md`, `nvidia-smi`, `cache/gpu.lock`), own ports 18771-18779, never touch 18770, 18765, 18790 or the owner's OBS. Never lower
the look or the resolution. Work in a worktree of its own. Overnight: stay on a branch until the owner is up; ship nothing.

**Done when:** a ranked list of what costs most in both rooms with numbers, the gains that repeat are built on a branch with before/after numbers and
stills that look the same, what didn't work is written down, and the owner gets a short summary in plain words with one question: ship it?
