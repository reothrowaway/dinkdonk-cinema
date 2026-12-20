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

## Follow-up the same day: keeping emote poses in the free part of the sheet (not shipped)

Owner: "Fix it here". Probe (30 s, auditorium, real chat): the 4096² sheet was only ~23 % used (931 rows) while 10
long animated emotes (630 frames) streamed ~200 poses/s (54 MB/s). Candidate in worktree `../standby-perf93`
(branch fix/aud-uploads, uncommitted): `gl-emotes.js` keeps poses in the same sheet up to 2,900 rows
(`?emoteretain=0` = old). Back-to-back probe: 987 -> 674 upload calls/s, 54 -> 36 MB/s (-33 %); the loops don't fit
whole, so the rest still streams.

| Tour (uncapped, aud) | texSubImage2D share | bufferData share | Frame p99 by window |
|---|---|---|---|
| p92-aud (old, 16:15) | 29 % | 5.6 % | 36-95 ms everywhere |
| p93-aud-retain (17:00) | 12 % | 2.6 % | 42-77 first minute, 12-30 film/T1-T3 |
| p93-aud-base (old, 17:06) | 10 % | 1.6 % | 33-60 first minute, 11-17 lights, 13-40 film/T1-T3 |

The old code alone went from 29 % to 10 % upload time within an hour: the cost depends on which animated emotes the
room holds at the moment, and that swing is bigger than the candidate's effect. No frame-time gain shown, so not
promoted. GPU per frame unchanged (~7 ms). The seat-card `bufferData` cost follows the upload volume (same command
transfer path), not a separate problem.

## Flight freeze fixed (20 Dec 2026)

Cause: the auditorium stays hidden until the flight enters it (`three-flight.js` `select`), so three.js compiled its
shader programs and uploaded its textures in that first visible frame. With a warm browser shader cache it hardly
shows; on a cold cache (first flight after an update, a fresh OBS cache) it froze the flight. Fix: `three-model.js`
warms the hall in the background once it is bound (compile its programs off screen into the HDR target through
`roomPass(...).warm`, then upload its 32 textures one per frame); `?hallwarm=0` turns it off.

| Flight tour (uncapped, fresh browser profile) | Flight in: worst frame | GPU max | Flight back: worst |
|---|---|---|---|
| p94-flycold-base (`hallwarm=0`) | **4,042 ms** | 107 ms | 162 ms |
| p94-flycold-warm | **231 ms** | 234 ms | 186 ms |

With a warm cache both were alike (worst 142-176 ms). The warm-up finished before the page revealed, so it costs
nothing on screen. Lobby still checked by eye afterwards.
