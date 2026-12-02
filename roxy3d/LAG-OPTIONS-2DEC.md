# Ways to make the cinema lag less: what we measured (2 Dec 2026)

Owner, 2 Dec 2026: examine every way to rewrite things so the cinema lags less; WebGL was one path. Claude (Opus 5.5)
and Astra (GPT-6.2, jobs 10-14). All numbers are real chat, full houses, 2560x1440, on this PC (RTX 3050 laptop).

## Where lag actually is today

| On stream at the owner's 30 fps (portable OBS, NVENC recording, film playing, both rooms loaded; Astra job 14) | |
|---|---|
| Settled rooms, zooms, fades | auditorium 1 late frame in 110 s (67 ms, lights up); lobby 0 |
| **First cut to a hidden room (raw OBS scene switch)** | **auditorium 466 ms, lobby 213 ms** |
| OBS output | 0 render or encoding skips in every leg |

At 60 fps the auditorium's fades are the problem, mostly while the keyed film plays (423 late frames with the film on,
13 with it off). The panel's own cuts warm the room for 5 s first, which removed the cut freeze in the 29-30 Nov tests;
a scene switched by hand in OBS (or anything that does not warm first) gets the full freeze.

## Options, most useful first (for 30 fps)

1. **Keep the off room live instead of hidden** (targets the only visible lag at 30). Headless test with both rooms in
   one page (`rooms-qa.html`, `qa-night/tools/switchtest.mjs`): switching to the other room hitches 10-57 ms instead
   of 134-544 ms when the off room is hidden. Cost: the off room keeps drawing, so the shown room lost 5-12 frames in
   10 s at ~100 fps headless (auditorium alone: 0). At 30 fps that headroom is likely enough, **not yet confirmed in
   OBS**. Two ways to get it:
   - **OBS only:** both browser sources always visible, the off room underneath the shown one (each keeps its own
     process, like the "own process" row). No code; more GPU all the time.
   - **One page for both rooms:** one browser source, the switch happens inside the page. Fits the "depend on OBS as
     little as possible" rule; a real rewrite (one page hosting both rooms, the panel's cut and the fly-through
     switching inside it). Separate processes per room (different loopback names) measured better than one process.
2. **Always cut through the panel** (already built): its 5 s warm-up covers the freeze today. Zero work if every cut
   on stream goes through it.
3. **WebGL auditorium** (`experimental/webgl-rooms`): 60 fps fades 6 -> 1 late (no film), uncapped about 2x headroom.
   No visible change at 30. Not yet tested with the film playing, where the 60 fps problem is.
4. **The film-on fade at 60** (Astra job 14): decode, keyed aperture, corner pin and film glow together; not yet split
   up. Only matters if the stream ever runs at 60.

## Measured and ruled out

- **WebGL lobby:** slower than HTML (78 vs 313 fps uncapped; 2-25 fps in OBS). The lobby stays HTML.
- **WebGPU:** not available in OBS's Chrome 127 here (no adapter).
- **PixiJS:** declined by the owner (hand-rolled WebGL).
- **OBS encoding load:** NVENC recording added 0-1 late frames at 30 and no OBS skips.

## Not measured yet

- A movie-night chat burst (hundreds of messages a minute): the rooms' main threads under that load.
- Rendering the WebGL auditorium in a worker (OffscreenCanvas works in OBS); BC7 textures (smaller, no PNG decode on
  first show).
- Option 1 in the real portable OBS at 30 fps, with the film and recording on.
