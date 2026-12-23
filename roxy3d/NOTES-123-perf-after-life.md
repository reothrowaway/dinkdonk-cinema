# Performance after the filters and the life work (Brief 123) · 23 Dec 2026 · branch perf/after-life, not live

Setup: RTX 3050 laptop, headless Edge at 2560x1440, uncapped, real chat and the same saved crowd for every version (135 seated, about 40 in the lobby).
All versions ran over one test server, the older ones straight out of git, by turns. Runs during which another session's browser drew were thrown away and repeated.
Medians unless it says otherwise. Not tested: OBS, 4K, a run of several hours. Scripts: `cache/night/` (local).

## Live against life (main 9acb8dc1 and life/lobby-cart b3b1e7df, average GPU ms per frame, two rounds)

| Scene | main | life |
|---|---:|---:|
| Lobby wide, Snow | 9.1 / 9.0 | 9.3 / 9.2 |
| Lobby wide, Blizzard | 10.1 / 10.4 | 10.1 / 10.0 |
| Auditorium wide | 5.1 / 5.0 | 4.8 / 5.4 |

Main thread per frame at 30 fps, one run each: lobby 7.6 / 8.4 ms, auditorium 5.6 / 6.5 ms. The extra is spread over many small functions. Close-ups and busy moments weren't compared.

## What costs most (life branch, one timer per part of the frame)

| Lobby, wide | Snow | Blizzard | Auditorium, wide | |
|---|---:|---:|---|---:|
| Solid parts (geometry about 2.4, shading 2.7) | 5.3 | 4.9 | Solid parts | 2.3 |
| Glow | 1.3 | 1.3 | Glow | 1.2 |
| See-through parts | 1.2 | 1.8 | Final picture with contact shadows | 1.1 |
| People, emotes, names | 0.6 | 0.6 | Edge smoothing, clearing, mips | 0.8 |
| Edge smoothing, clearing | 0.8 | 0.8 | People | 0.2 |
| Final picture | 0.5 | 0.5 | | |
| Weather layers | 0.0 | 0.6 | | |
| **Total** | **9.7** | **10.4** | **Total** | **5.7** |

Filters, extra ms in the lobby on top of about 8.8: Comic 2.2, Banknote 2.0, Heat 1.9, Stained glass 1.9, Pocket about 1.9 (one disturbed run), Starry 1.6, Flooded 1.4, Silent 1.1, Code rain 1.0, Neon 0.8,
Rave 0.7, Security 0.6.

In the auditorium with the kept picture a frame costs 1.7-2.7 ms with any filter and 2.0 without; Stained glass, Banknote and Comic are the dearest (+0.5 to 0.7). Smaller differences can't be told
apart there because the card changes its clock.

## Built

**1. The auditorium keeps its finished picture** (`shared/three-post.js` `draw.still`, `?still=0` = as before). Nothing in the hall's model moves by itself, and its light, glow and contact
shadows are the same every frame while the camera stands. The page keeps that picture and lays it back with the room's depth; people, film opening and dust are drawn on top as before. Any
change of camera, light level, doors, cart, visible parts, materials or size draws the room again at once, and every 5 s it is drawn again anyway.

| Auditorium | Before | After |
|---|---:|---:|
| Wide, two rounds | 6.08 / 6.07 ms, 73 W | 1.53 / 1.57 ms, 17 W |
| Film on the screen, camera at rest, two rounds | 5.2 / 5.3 ms | 2.3 / 3.6 ms |
| Lights down, held (one run) | about 5.6 ms | 1.8 ms |

**On the newest main (817c3731, with the life work, the new vehicles and the steady storms), average ms per frame, two rounds:** auditorium wide 5.0 / 5.1 -> 1.9 / 1.9 ms, 73-74 -> 15-16 W,
gaps over 33 ms 9 and 10 -> none. Lobby wide in Snow 9.4 / 9.3 -> 9.4 / 9.1 ms (unchanged, as expected).

- Gaps over 33 ms in 10 s of wide shot: 14 and 15 before, none after (uncapped runs flood the GPU, paced ones don't show them).
- Kept against freshly drawn at the regular redraw, of 14.7 million values: lights up 0 or 1 differ, lights down 0-2, film 0-2, each by one step. Once, before the comparison also covered every
  texture and shader value, 2,460 values differed by up to 4 steps (cause not found, a late texture is likely); not seen again in four runs of the final version.
- The real flight there and back (41.6 / 41.5 s) runs without errors and the kept picture takes over after landing.
- It takes over once the camera has come to rest: about 12 s after a zoom, 10 s after the lights go down, 35 s after a film starts (the slow push). During moves, fades and short close-ups nothing
  is gained. +14 MB graphics memory.
- A hall prop animated by arrays, matrices or rewritten vertices of its own would move only every 5 s: see the comment at `unchanged()`.

**2. Pocket console filter** (`three-looks.js`): one shade per 4 x 4 cell, worked out once per cell. 0 of 3.7 million pixels differ in both rooms. In the lobby it adds 0.5 ms
instead of 1.5 (six measurements each on 817c3731).

Two independent read-only code reviews: no defects. The stricter comparison (textures and shader values) came after them and was only tested.

## Tried and dropped (don't repeat)

- **A kept picture for the resting lobby.** 1.2 million triangles behind z 7.2 can't change; hiding them takes the wide shot from 9.1 to 6.8 ms. They would have to be laid under the moving
  parts with all four samples and depth. WebGL can't: `blitFramebuffer` refuses a multisampled draw buffer (INVALID_OPERATION, easy to miss: a first timing showed "no cost" because the copy never
  happened). From a resolved copy the edges between still and live parts would fringe.
- **Glow blurred only in tiles around lit lamps.** Same pixels, but finding the lamps costs more than it saves: 8.87 / 8.87 -> 9.62 / 9.40 ms.
- **Filters search for a chatter's outline only in tiles near one.** Same pixels (Starry night not quite), but slower: Comic 2.0 -> 2.6 ms, Banknote 2.1 -> 2.9, Silent 1.0 -> 1.7.
- Stopping the camera's last soft movement earlier so that close-ups are kept sooner: changes the motion for about 2.5 s, not built.

## Seen

- GPU timer values of runs paced at 30 fps are useless (they include waiting); power and clock still compare: auditorium 11-12 W -> 7 W.
