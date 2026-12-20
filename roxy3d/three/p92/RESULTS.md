# Perf run 92: short uncapped profile of the live 3D world (20 Dec 2026, Claude)

Owner: "Can you do a short profiling and perf run". Three separate uncapped tests (`?fps=0`) of `cinema-3d.html` from
main (after the 2D removal, 4e16bfdc), real DGG chat through a test relay on 18776, server 18778, off-screen Edge at
2560x1440, `roxy3d/three/p82/tour.mjs` (copy here with the playwright path changed and the guard allowing the idle QA
portable OBS that has been open since 19 Dec, no browser sources, 0% CPU/GPU). CPU profiles in `profiles/` (local).
The trace export came out empty (0 MB), so frame numbers are from the page's GL/rAF counters and the WebGL GPU timer.
GPU at full power throughout: about 1,600-1,680 MHz at the 75 W cap.

| Test | GPU ms/frame (mean) | GPU share at 30 / 60 fps | Frame p99 | Worst frame |
|---|---|---|---|---|
| 1 Lobby (zooms, poll, filter, event) | 11-13 (8 on the poll, 14 wide) | ~36% / ~72% (max 42 / 85) | 12-28 ms | 128-295 ms GPU hitches: poll wide, event, after |
| 2 Auditorium (zooms, fades, film, T1-T3, event) | 6-7 (8.3 event) | ~19% / ~38% | **36-95 ms** | 100-320 ms in every window |
| 3 Flight both ways | 9.6 / 10.0 | ~29% / ~58% | 47 / 49 ms | **1,130 ms** going in (GPU frame 1,098 ms), 188 ms back |

## Findings (not fixed)

1. **Auditorium drops frames at 30 although the GPU is only ~20% busy.** 29% of the main thread's sampled time is
   `texSubImage2D` from the emote atlas (`shared/gl-emotes.js` `paint`, the dynamic path that re-uploads an animated
   emote's frame and its mip levels into a reused slot, called from `info.current` / `frameOf`): 50.7 s in the
   auditorium run against 0.9 s in the lobby run with the same code. GPU-process CPU time is 12-16 ms per frame,
   about twice the GPU work, consistent with upload stalls.
2. **Auditorium seat cards re-send their vertex buffer every frame**: `bufferData` from `three-aud-cards.js` `draw`
   (line 157), 5.6% of the main thread.
3. **A ~1.1 s freeze on the flight into the auditorium** (single GPU frame of 1,098 ms), likely first-use shader or
   texture work when the hall comes into view. One pass only; needs a repeat to confirm.
4. Lobby: the hidden auditorium's simulation (`three-aud-life.js` stepCamera, style, step, tick) is ~7% of page JS
   while the viewer is in the lobby.
5. Noise, not the page: 502s are dinkdonk.mov not answering (`dinkdonk.mov: fetch failed`), one CDN image timed out.
