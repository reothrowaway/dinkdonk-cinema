# Astra job 112: Blizzard keeps its high speed, queue 131 (owner, 22 Dec 2026)

Read AGENTS.md, docs/workflows/design.md (Tweak) and shared/three-snow.js. Worktree ../standby-bliz131, branch blizzard/131,
ports 18784-18786.

Owner's words: "changing how the snow switches from fast to slower on the blizzard weather effect, it's kinda too abrupt, if it
changes at all it should be WAY more subtle". "ideally the blizzard should be most of the time at the high speed that it has now
and barely slow down every once in a while".
Where: `update()` near line 696: `gust` swings between about 0 and 1 every few seconds, so the wind rate swings 2.2-5.8. Check every
use of `gust`, `wind` and `rates` (streaks, air, haze, road powder), so no part of the storm keeps pulsing.
Change: in Blizzard the wind runs at today's top speed. Now and then (roughly every 40-90 s, not on a visible beat) it eases down
by at most about 10-15% over several seconds and eases back. Direction, streak length and fog follow just as gently.
Must stay the same: Blizzard's look at its strong moments, brightness, flake and streak counts, cost, Snow and Snowstorm
exactly as today (they share `gust`), fading between weathers, late joiners. No jump when the weather switches.
Write only in: shared/three-snow.js, `roxy3d/bliz131/` and `roxy3d/NOTES-112-blizzard-speed.md`.
Done when: (1) a plot or table of the wind rate over 5 minutes shows it at the top at least 85% of the time and never below 85% of
the top; (2) its change per second is at most a tenth of today's fastest; (3) stills of Blizzard at the top speed match today's
strong moments; (4) Snow and Snowstorm give the same numbers as before; (5) no console errors with real chat.
Deliver: the change, the plot (today and new), wide stills before and after, notes.

GPU lock (three jobs share one GPU): before any browser or render
`until mkdir /c/Users/maxsp/Desktop/Angelthump_H264_4K/standby/cache/gpu.lock 2>/dev/null; do sleep 5; done`, and
`rmdir` it right after. Hold it for at most about 2 minutes at a time.
Limits: no timing runs, no Blender, no OBS, no commits, muted headless Edge, stop your processes by PID. Stop at 90% weekly usage. End with a STATUS line.
