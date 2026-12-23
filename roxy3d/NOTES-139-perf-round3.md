# Performance round 3: the lobby (Brief 139) · 23 Dec 2026 · branch perf/lobby-round3, not live

Setup: RTX 3050 laptop, headless Edge at 2560x1440, real chat and one saved crowd, uncapped unless noted. Old = main 8c759b14 straight out of git over the same test server, by turns, one GPU lock per run.
Not tested: OBS, 4K, 1080p timing, a run of several hours. Scripts: `cache/night/` (local).

## Result

| Median GPU ms per frame, two rounds | Old | New |
|---|---:|---:|
| Lobby wide, Snow | 9.00 / 8.78 | 8.27 / 8.04 |
| Lobby wide, Blizzard | 10.03 / 10.04 | 9.32 / 9.54 |
| Auditorium, close-up held | 8.47 / 8.51 | 6.30 / 7.37 |
| Auditorium, zooming out | 8.48 / 8.23 | 7.20 / 7.27 |
| Auditorium, lights coming up | 6.10 / 6.14 | 5.19 / 4.87 |
| Auditorium: lights going down, dark, zooming in | 5.4-6.5 | unchanged |
| **Lobby wide at 30 fps: board power, clock** | 18 / 19 W, 1170 / 1183 MHz | 14 / 14 W, 934 / 933 MHz |

The hall rows depend on who is in the close-up, so read them as "about 1 ms less". Page CPU: no clear change.

## What the lobby's solid part costs (before, 5.0 ms at wide)

| Part | ms | How measured |
|---|---:|---|
| Points and triangles (2.36 million in 340 draws) | 2.5 | rasterizer off |
| of it the draws themselves | about 0.8 | 237 meshes under 1,000 triangles cost 0.6; about 2.5 us each, whatever the material |
| Shading what shows | about 1.0 | depth first, then the picture again |
| Shading what gets covered later | about 1.3 | the rest |

See-through parts 1.0 (glass and garlands 0.54, marquee 0.30). Blizzard adds the snow sheet on the street, 0.9 (249,000 triangles, mostly real shading).
A dummy job of 20 ms in front of the timed part gives the same numbers, so the timer does not count waiting. At 30 fps it does (35 ms): use power and clock there.

## Built

**1. A stricter list for the resting wide shot** (`shared/three-cut.js`, `roxy3d/tools/room-wide.mjs`, `shared/room-wide.bin` 0.7 -> 2.0 MB; `?lod=0` = off as before). The old list only let a mesh hide itself. Now a triangle goes
when every sample it could touch is covered by any still, solid mesh. Lamps without an index, plow drifts, door leaves and see-through parts have lists too, each used only while the mesh stands exactly where it was measured
(checked every frame), the marquee's only while it doesn't fade. Blizzard has its own list (its drifts rise: they stay whole and hide nothing). Drawn triangles, lobby: 4.08 million with the zoom list, 1.67 with the new one (solid parts alone, old wide list to new: 2.36 -> about 1.33).
The margin is 0.008 px, so the list waits until the camera is within 0.002 px of its place. With the old 0.05 px margin half of the gain was lost: the room is full of triangles under a third of a pixel.

**2. The packed-map lookup only where a map is packed** (`three-materials.js`, `COMPACT_BAKES`). Every surface asked four to eight times a pixel whether its map is in the old packed form. The compressed ones never are. About 0.3 ms in the lobby.

**After a model or shader change** run `room-cut.mjs`, then `room-wide.mjs` (about two minutes) as before. The wide list checks the shader text as well.

## Same picture

The same frozen frame drawn with old lists and old shaders, new ones, and the old twice as a control. Lobby in Snow, Snowstorm and Blizzard, each fading in, wide, close (3x) and zooming out, plus one filter (in the very last run the Blizzard close-up did not zoom; it passed in the run before, and only list bookkeeping changed since): never more than one step of 255,
in as many pixels (300 to 1,100 of 3.7 million) as between two old drawings. Auditorium lights up, down, fading, close, moving: nothing beyond the page's own flicker between two results (up to 4 steps, sometimes 13, new against new as well).
Compare shaders inside the same material: copies get new numbers, three.js sorts by them, and surfaces at exactly the same depth swap.

At 4x (held over the bus stop, street, marquee solid and cleared, tree and counter, neon sign, roof billboards; Snow, Snowstorm, Blizzard; two frames each) and at the page's own poll zoom (6.2x): the same result. Only the
neon sign shows 4 pixels off by up to 3 steps, old against old as well.

Doors: over 3,000 moved parts seen in both rooms, none drawn from its short list. The flight there and back: 41.5 s each way, no errors.

Independent code review: one defect, fixed. Opened in the hall during a film, the flight's corridor trim could start from a short list; now it draws the same triangles as with `?lod=0`. Found while checking after it: City view's own list turned
itself off (picture right, no saving), fixed.

## Tried and dropped (don't repeat)

- **Compact vertex buffers** (18.7 -> 5.9 million corners, also interleaved): 4.71 -> 4.68 ms, nothing. Scattered memory is not the limit.
- **Depth of the large surfaces first**: 958 triangles cost 0.58 ms and save 0.5.
- **Order**: nearest meshes first -0.07 ms once, then slower; large surfaces last 4.42 -> 4.47-4.88; triangles sorted nearest first 4.48 -> 4.52, in clusters 4.45.
- **Joining still meshes with the same material** (402 -> 307 draws, same pixels): 8.24 / 8.29 against 8.30 / 8.27 ms. Not worth the code.
- **Lamp type fixed in the shader** instead of a uniform: nothing, and 56 more programs.
- Not tried: Comic book and Banknote (last round's tile idea was slower), glow (no exact idea left), a cheaper format for either (changes pixels).
