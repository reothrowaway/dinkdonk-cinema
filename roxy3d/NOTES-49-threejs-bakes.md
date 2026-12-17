# Astra 49 · 16 Dec 2026

Local only in `standby-3d`, `experimental/threejs-world` at 2cf59d6f. Changed `cinema-3d.html` and the shared three-model, materials, post, crowd, scenery, traffic, poll and events modules. No changes to the live pages, job 46 assets or PROGRESS. No new bake, speed test, commit or delivery.

## What to open

- `cinema-3d.html?everyone=1` loads the decorated lobby. Add `&view=free` for the game camera or `&model=p1` for the old preview. [Wide](three/progress/49-36-walkers.png) · [director](three/progress/49-37-director.png) · [poll](three/progress/49-38-poll.png) · [oblique poll](three/progress/49-39-oblique-poll.png)
- [Street](three/progress/49-11-street.png) · [entrance](three/progress/49-28-entrance.png) · [over the counter](three/progress/49-29-counter.png) · [corridor](three/progress/49-14-corridor.png) · [tree](three/progress/49-30-tree.png) · [posters](three/progress/49-31-posters.png) · [high foyer](three/progress/49-32-foyer-high.png)
- `cinema-3d.html?everyone=1&room=aud&state=down` uses the embedded hall camera. Default is up. `__threeRoom.setLights(0.5)` gives the midpoint. [Up](three/progress/49-45-aud-up.png) · [half](three/progress/49-46-aud-mid.png) · [down](three/progress/49-47-aud-down.png). Hall preview only, without an audience, film or auditorium controls.

## Approved plate on the left, live geometry on the right

Each link opens a full-size pair. Mean absolute 8-bit RGB channel error, p99 and nine 640 × 360 regions, left to right. Same references and resampling as job 46. Page filters off, no masking or alignment. Lobby includes snow, vehicles, real chat and 55 guests. The automatic page look still affects ordinary loads ([40](three/progress/49-40-direct.png) to [43](three/progress/49-43-aud-down.png)).

| Pair | MAE | p99 | Top | Middle | Bottom |
|---|---:|---:|---|---|---|
| [Lobby](three/p49/comparison/lobby.png) | 32.876 | 149 | 32.242 / 37.300 / 34.006 | 31.667 / 26.904 / 37.514 | 29.784 / 40.593 / 25.878 |
| [Hall up](three/p49/comparison/aud.png) | 7.109 | 73 | 6.283 / 11.124 / 1.215 | 11.512 / 13.096 / 8.613 | 3.200 / 6.734 / 2.200 |
| [Hall down](three/p49/comparison/down.png) | 5.067 | 46 | 4.119 / 5.435 / 2.148 | 7.306 / 9.418 / 5.759 | 3.831 / 4.661 / 2.926 |

Both rooms read correctly. The lobby roofs look smoother and cooler, with less amber spill along the sidewalk. The biggest error includes the changing crowd and board. The hall matches job 46's errors but has less wall glow and different aisle and corridor lighting than the plates. If closer parity is wanted, please revisit that spill and the roof snow relief in a future asset pass.

## Integration and checks

- Both roots share the scene, with the hall's existing [3.35, 0, −21.747348] offset applied once. URLs resolve relative to each GLB. The two complete hall lighting states mix in linear space before contact shading, bloom and AgX at 0 stops. The final pass restores depth. Cards, labels and page overlays all stay display-referred.
- No verified local KTX2 encoder. Both geometries stay in CPU memory (job 46 totals 225.5 + 47.1 MiB). Only the visible room uploads its geometry and maps. Actual unique decoded maps including print mips were **2,035,802,972 bytes (1,941.5 MiB)** for the lobby including A dressing and **859,556,716 bytes (819.7 MiB)** for the hall including both states. Combined maps would be 2,761.2 MiB. Allow roughly 124 MiB more for the 1080p HDR pass, plus browser buffers, extras and sprite atlases. These are allocations, not measured process VRAM. No route GLBs load during room views. Reserve them for a future move.
- Job 46 kept Screen1L/R through Screen3L/R and PollScreen. Door and Poll aliases also work. [Door 1](three/progress/49-27-door.png) swung 1.43 radians and closed to zero, carrying both wreaths while the low ties stayed put. The poll cloth and picture sit at v=.642 and .645 relative to the room, clear of the nutcracker at .610. Poster and sign offsets come from each frame. Street layers use individual facade depths and the two WC lamps use opposite faces. Height comes from walkable flags, with fixed indices for P1 only.
- [Zoom](three/progress/49-26-fade.png) fades the marked Glass group, both entrance storefront panes and posts, canopy, snow, lettering and bulbs. Other unmarked panes stay put. All 12 separated facade draws stopped writing depth at opacity .26. Three stray rain primitives were identified by their bounds and excluded. Small emotes snap toward source pixels above 2×. Asynchronous depth probes check both the torso and label anchor. A partially covered guest can lose its name and neighboring guests can still overlap.
- Poll and SVG redraws are limited to 10 Hz. Incident lists and transforms are cached, the board checks text, and scenery reuses sprite records. [Mirrorball](three/progress/49-23-event.png) rendered. The poll check held the local screen open against draft refresh and showed the waiting state. No active voting strip was available. Bus amber alternated 351202 / ff9600 with the chassis .008 above sampled ground. [Missing extras](three/progress/49-34-missing.png) produced the expected failed request and warning, with the lobby still visible.
- Headless Edge, real relay messages, 48 numbered 1920 × 1080 PNGs. Camera checks used a local test copy. Direct page checks included both rooms and P1. No final baked shader, page or GL errors. P1 logged its expected preview warning. Stopped the test processes and verified 18784–18786 free. Weekly usage 24%.
