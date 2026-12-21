# Astra job 103: short Blizzard perf pass (owner, 21 Dec 2026)

Owner: "perf pass at blizzard then, don't take long tho, also why it takes so long when on this stage" (screenshot of the
loading card at "Building layers 30%"). Keep it short: one profile per item, one or two candidates, ship-ready winners.
Read AGENTS.md (perf rules), the newest PROGRESS entries and `roxy3d/three/p82/RESULTS-100-lobby.md` first.
Branch `perf/blizzard-103` in worktree `../standby-city`; your ports 18780-18784; real chat; muted browsers; no commits.

1. **Load time in Blizzard.** The page reveals in about 33-35 s with Blizzard (`EXTRA=morerain=6`) against about 13 s
   in Snow, on main too (bliz-main 33.2 s vs city109-r10b 13.3 s in `roxy3d/three/p82/out/`). The card sits at
   "Building layers 30%" (`shared/room-loading.js` step 30, waiting on the room's start-up work). Find what Blizzard
   builds or compiles at load (trace or CPU profile of the load; shader compiles of the wind-carved snow materials are a
   suspect) and cut it: compile in parallel (KHR_parallel_shader_compile / compileAsync), fewer variants, defer what
   isn't on screen yet, cache. The look stays the same.
2. **Frame cost and pacing in Blizzard.** Lobby wide shot 17.3 ms GPU/frame (over the 60 fps budget), uneven pacing (one
   hold p99 36.6 ms). One profile (`tour.mjs B lobby 0 <tag> short wideonly profile` with `EXTRA=morerain=6&director=0`),
   rank the Blizzard-only costs (streaks, air, wind-carved snow, road), try one or two cheap candidates, before/after
   stills (wide, 4x by the sign) to prove the look is unchanged.
- Claude may run a short camera test (not a timing run) on 18775-18779 in the first minutes; check `WORKING-ON.md` and
  don't time while another browser test runs.
- Deliverables: `roxy3d/three/p82/RESULTS-103-blizzard.md` (load time before/after with the cause, GPU ms before/after),
  stills in `roxy3d/three/p82/out/job103/`, notes `roxy3d/NOTES-103-blizzard-perf.md`, PROGRESS entry. STATUS line.
