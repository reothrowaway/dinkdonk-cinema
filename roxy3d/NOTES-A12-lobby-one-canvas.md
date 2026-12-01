# A12 · Lobby WebGL consolidation

1 Dec 2026. Experimental checkout `experimental/webgl-lobby`, starting at `19ec67a2`. Measurements use the isolated 18781 server, 18784 real relay and headless Edge on 18782. A separate relay client received a live MSG. The initial server seed held 44 lobby occupants. Real arrivals and departures continue during each minute.

## Phase 2a baseline

At both frozen framings there were 147 presenters for 42 walkers. Actor-local canvases accounted for 79 (29 shadows, 29 emote surfaces, 15 items, five umbrellas and one sheet). The other 68 were consecutive room runs. The first native layer ending each run was marquee lettering (18), an actor with local composition (17), a prop loop (11), an unclassified div (8), a prop (5), an item (4), a vehicle (2), a sheet (2), or a poll hardware layer (1). Consecutive native layers only count once. Counts vary with crowd and vehicle state.

| Camera | Frozen presenters | Live GL draws median (range) | Renderer ms median / worst | Input textures / bitmap surfaces MiB | A/A / A/B above 8 |
|---|---:|---:|---:|---:|---:|
| Wide 1× | 147 | 70 (5–167) | 10.3 / 50.9 | 216.5 / 28.4 | 0.386% / 0.777% |
| Close 2.4× | 147 | 85 (10–193) | 7.9 / 46.3 | 216.5 / 129.4 | 1.591% / 4.205% |

Run `node roxy3d/tools/lobby-glab.mjs cache/a12/phase2a` with the full seed and test services running. Each minute sampled all renderer frames (2,752 wide and 3,829 close) after a 12-second settle, at 1920×1080, DPR 1. The QA camera holds position while the director-enabled startup selects the production 2× art. An earlier diagnostic with the director off selected 1× and was excluded. Renderer ms measures CPU submission and presentation calls. The six local PNGs compare one frozen crowd with the cinema look disabled. The A/A and A/B columns use the maximum absolute RGB channel difference per pixel. The known idle fly-through camera resource warning occurred. No competing GPU job was listed at the start of the baseline.

## Static art and stepped sheets

The renderer samples the source sheet at the loop clock's actual frame, shares repeated steam images, composes the additive light pieces and samples the clipped menu and item-pack artwork. Invisible layers no longer end a run. Native source elements preserve asset fallback. The render shelf now clips its viewport at the boundary of each bitmap.

| Camera | Frozen presenters | Live GL draws median (range) | Renderer ms median / worst | Textures / bitmaps MiB | A/A / A/B above 8 |
|---|---:|---:|---:|---:|---:|
| Wide | 128 | 255 (49–344) | 14.65 / 81.9 | 582.4 / 38.5 | 0.189% / 0.396% |
| Close | 128 | 256 (51–358) | 16.45 / 59.4 | 582.4 / 158.8 | 1.156% / 3.684% |

Local evidence is in `cache/a12/art` (38 frozen walkers, 1,852 and 1,902 sampled frames). Prop loops and menu slices ceased breaking runs. Longer runs now redraw static neighbors when a sheet advances, increasing submission cost. The frozen frame retained 76 actor-local canvases. The existing fly-through warning persisted. No competing test or Blender job was listed.

## Traffic and doors

The sheet and image draws now include independently sorted vehicle slices, roofs, indicator/brake/road lights, moving spray and wake, the cat and one-shot screen, stall and WC door cells. Each moving sheet follows its existing CSS transform, crop, opacity and depth. The glass-leaf adapter draws the five authored SVG paths on a density-matched texture when the shape changes. The page hardcodes the front leaves off, so the real-crowd run did not exercise them.

| Camera | Frozen presenters | Live GL draws median (range) | Renderer ms median / worst | Textures / bitmaps MiB | A/A / A/B above 8 |
|---|---:|---:|---:|---:|---:|
| Wide | 109 | 294 (97–381) | 10.9 / 47.5 | 629.7 / 39.5 | 0.133% / 0.730% |
| Close | 109 | 287 (100–387) | 11.0 / 64.0 | 629.7 / 158.3 | 0.416% / 4.027% |

Local evidence is in `cache/a12/vehicles` (41 frozen walkers, 2,789 and 2,866 sampled frames). Vehicles and door sheets accounted for zero remaining breaks on that freeze. Individual bus-light and door-state permutations remain unscored. During the run the active decode and 3D engines belonged to headless Edge. The sole reported page warning was the idle fly-through camera resource.

## Text, actors and submission

Marquee depth bands share a single lettering texture per text/font/density. Each band samples its own interval. Ordinary name pills draw in actor order and follow the live opacity transition. LED canvases upload on content or scroll-cell changes. Poster placeholders wrap their title. The three current TMDB cover images did not grant cross-origin texture access, so those covers keep their native placement. A failed trial identified this restriction. The checked path leaves a remote image loaded without CORS in its original element. Rainbow names retain their CSS animation.

Ordinary live emote cells, including animated sheets, sort in the world. The common reflected, clipped or fading actor combines its wearables on one local body canvas, preserving the original group effect. The room batches up to eight textures per GL draw. The live sprites retain the camera and local transform backing density.

| Camera | Frozen presenters | Live GL draws median (range) | Renderer ms median / worst | Textures / bitmaps MiB | A/A / A/B above 8 |
|---|---:|---:|---:|---:|---:|
| Wide | 25 | 49 (31–68) | 10.5 / 43.5 | 637.9 / 32.7 | 0.309% / 0.993% |
| Close | 25 | 42 (21–57) | 9.2 / 45.0 | 639.3 / 115.9 | 0.783% / 4.806% |

Local evidence is in `cache/a12/text-fixed` (38 frozen walkers, 3,201 and 3,872 sampled frames). Marquee lettering accounted for zero remaining breaks. Six grouped bodies and one special figure still required local presentation. The close comparison retains the crowd and room silhouettes. Its pixel difference includes independent emote playback, text rasterization and source art resampling. The run probed the remote covers and logged the CORS refusals; the subsequent guard skips those attempts.

## Light loop and weather

The room GL context uploads decoded light-loop and foreground video frames, runs the existing 1920×1080 weather shaders into color attachments, then samples those results at their authored depths. GL-only mode skips the standalone weather contexts. Comparison mode retains the native shader for the DOM reference. Loss of the room context restores native video and weather. The procedural rain fallback uses its original 2D source.

| Camera | Frozen presenters | Live GL draws median (range) | Renderer ms median / worst | Textures / bitmaps MiB | A/A / A/B above 8 |
|---|---:|---:|---:|---:|---:|
| Wide | 36 | 47 (30–62) | 9.5 / 48.8 | 671.9 / 43.4 | 0.236% / 1.157% |
| Close | 36 | 44 (30–57) | 10.4 / 45.8 | 673.3 / 139.2 | 0.985% / 4.815% |

Local evidence is in `cache/a12/weather` (38 frozen walkers, 3,477 and 3,396 sampled frames). Neither the light loop nor rain broke a run. This freeze had ten compound local bodies. Rain was active and mist was at its default off setting. Both camera runs recorded all renderer frames and the existing fly-through warning.

## Direct presentation, reflections and poll hardware

The largest run renders directly into the compositor-facing WebGL canvas. Other runs share its drawing buffer, copying only changed rectangles. The renderer composites wet walkers before drawing their reflections, and handles street patches, prints, door glows, the TV image, gnome and packed poll hardware. The projected poll picture still has four native depth clips.

| Camera | Frozen presenters | Live GL draws median (range) | Renderer ms median / worst | Textures / bitmaps MiB | A/A / A/B above 8 |
|---|---:|---:|---:|---:|---:|
| Wide | 11 | 49 (39–61) | 11.0 / 69.2 | 752.4 / 20.6 | 0.180% / 1.027% |
| Close | 11 | 40 (28–49) | 9.4 / 36.1 | 755.0 / 63.7 | 1.401% / 6.138% |

Local evidence is in `cache/a12/compositor-ok` (35 frozen walkers, 3,130 wide and 3,728 close frames). One GL canvas and ten auxiliary presenters remained. Two grouped bodies, two special actors, the native sky, poster group and hanging artwork separated the picture. The bitmap column excludes the primary drawing buffer. A discarded direct-copy prototype took 15.2 / 13.2 ms median. The six-second profile of the revised renderer spent 1.61 seconds checking a reflection framebuffer. No competing GPU job was observed.

## Reflection attachment and camera layout

Each wet actor owns a reusable framebuffer. The camera reads the director transform and stage fit directly, avoiding a room layout read. Recently hidden image sheets may use up to 32 MiB to avoid re-uploading a blinking prop.

| Camera | Frozen presenters | Live GL draws median (range) | Renderer ms median / worst | Textures / bitmaps MiB | A/A / A/B above 8 |
|---|---:|---:|---:|---:|---:|
| Wide | 4 | 47 (39–54) | 8.1 / 58.2 | 746.3 / 12.4 | 0.291% / 4.672% |
| Close | 4 | 38 (28–46) | 7.5 / 36.0 | 748.3 / 32.8 | 0.267% / 8.053% |

Local evidence is in `cache/a12/final` (36 frozen walkers, 3,892 and 4,452 frames). Live presenter counts varied from 4–13 wide and 5–14 close. Framebuffer checking still consumed 0.87 seconds of the six-second profile when swinging props repeatedly changed attachment dimensions. The freeze retained visible room layout and signage. The difference image is most pronounced in rain, animated faces and actor edges. The isolated feature check in `cache/a12/poll-fallback` opened four native picture panes over ten GL hardware sheets and restored the full-width 3,840-pixel source after deliberate loss. No overlapping render job was observed.

## Street stickers, empty layers and attachment capacity

The baked J6 poster and its changing date stickers now share the room draw list. Transparent sky, hanging-sign and effects containers no longer create a break when their drawing helpers are hidden. Wet walkers retain their texture capacity across small changes. Fixed loops and LED/video surfaces cache their stage geometry.

| Camera | Frozen presenters | Live GL draws median (range) | Renderer ms median / worst | Textures / bitmaps MiB | A/A / A/B above 8 |
|---|---:|---:|---:|---:|---:|
| Wide | 7 | 50 (38–61) | 8.6 / 38.0 | 725.2 / 18.4 | 0.267% / 4.887% |
| Close | 7 | 36 (25–46) | 7.3 / 36.4 | 726.9 / 62.0 | 0.606% / 8.210% |

Local evidence is in `cache/a12/street` (32 frozen walkers, 3,599 and 4,508 frames). Live presenter counts were 6–14 wide and 4–13 close. The remaining boundaries on this freeze were three remote posters sharing one boundary, five native actors and the room effects layer. The main canvas used 8.4 / 15.6 MiB of backing storage. Framebuffer checking fell to 0.18 seconds of six sampled seconds. In the first GL uncapped run (`cache/a12/uncap-gl`), wide averaged 69.4 fps and the worst return-to-wide frame took 188.3 ms. Zooming could resize the shared drawing buffer on successive frames. No other GPU job was observed.

## Final renderer and image checks

The direct surface keeps its shelf capacity across zoom steps and paints the primary run at the exact physical viewport resolution. A larger shelf extends beyond the viewport instead of stretching its pixels. The actor path can use the live CSS cell while an atlas entry is unavailable. Unsupported CSS effects and unavailable images still retain their native actor.

| Camera | Frozen presenters | Live presenters median (range) | Live GL draws median (range) | Renderer ms median / worst | Textures / auxiliary bitmaps / main buffer MiB | A/A / A/B above 8 |
|---|---:|---:|---:|---:|---:|---:|
| Wide 1× | 3 | 4 (2–12) | 46 (39–57) | 6.5 / 44.2 | 747.0 / 16.3 / 16.2 | 0.030% / 7.074% |
| Close 2.4× | 3 | 5 (3–10) | 37 (24–45) | 5.8 / 27.9 | 749.1 / 31.2 / 16.2 | 0.000% / 11.657% |

Local evidence is in `cache/a12/capacity`. The two minute samples recorded all 4,916 wide frames and all 5,648 close frames. The 41-walker freeze had one compositor-facing WebGL canvas and two auxiliary canvases. The three remote poster covers shared a break, one outdoor actor with an accessory retained its native composition, and the room effects layer followed the last run. Native fallback bodies, clipping, event state and the crowd can change that count on the next frame. The GL input estimate includes the emote atlas and color attachments. Native DOM caches, driver allocations and video decoders are additional. A12 changed five tracked files, all in the QA page, lobby renderer, QA tools or these notes.

The A/B harness now forces both renderers to sample paused media after the compositor has stopped. A separate synchronized freeze measured **0.712% wide and 6.334% close**, with A/A floors of **0.126% and 0.168%**. Hiding both the rain pass and light-loop video in that same freeze left **0.693% and 6.259%**. Those two layers do not explain most of the remaining close difference on that freeze. The room geometry, subjects and text remain recognizable in both views. The difference image shows fine edges, signage and individual emote cells. Close-up pixel parity remains open. Run `node roxy3d/tools/lobby-glab.mjs cache/a12/frozen-media --isolate` to repeat the diagnostic. [Local synchronized comparison](../cache/a12/frozen-media/comparison.jpg) · [Local minute-run comparison](../cache/a12/capacity/comparison.jpg)

## Doors, poll and fallback

With 41 real walkers and mist mode 2, both weather layers were covered by the room renderer. A QA-only pose control tested both normally disabled front glass leaves closed, half open and open. The five source paths of each leaf fed the GL texture, and the recorded glass path changed at each pose. Opening the poll through the test server produced ten visible GL hardware sheets and all four native, clipped content panes. The poll returned to its original state. Its changing projected content remains in DOM. [Local open-poll capture](../cache/a12/capacity-fallback/open-poll.png)

Forced room-context loss restored the native scene with zero GL presenters. The ordinary GL page, without the A/B helper or pre-existing native weather contexts, recovered active native rain and mist shader programs, the 3,840-pixel plate and real walkers. The default page had zero presenters. The feature report is `cache/a12/capacity-fallback/run.json`. The existing missing fly-through camera JSON produced the same 404 and idle warning during QA. No competing GPU render or benchmark was observed. Timed-event objects, the stage cinema filter and fly-through hand-over remain outside this phase.

## Uncapped headless Edge

Both legs used the full 3,840-pixel source at 2560×1440, DPR 1, with vsync and the frame-rate limiter disabled. After a 40-second warm-up, each leg measured 20 seconds settled wide, three real-chatter follow/return cycles, and 10 seconds settling wide again. These are animation-frame callback intervals. Separate real-crowd visits had 42 walkers for DOM and 37 for GL at the start of sampling. Close targets reached 2.58× in all six approaches.

| Camera segment | DOM fps | GL fps | DOM p95 / worst ms | GL p95 / worst ms |
|---|---:|---:|---:|---:|
| settled wide | 295.7 | 91.1 | 5.1 / 13.9 | 15.5 / 31.2 |
| zoom follow 1 | 317.6 | 71.8 | 5.3 / 36.1 | 27.9 / 161.8 |
| back to wide 1 | 268.4 | 65.9 | 6.2 / 17.3 | 27.1 / 38.7 |
| zoom follow 2 | 343.7 | 78.6 | 4.9 / 11.6 | 24.8 / 44.3 |
| back to wide 2 | 305.8 | 60.3 | 5.6 / 12.0 | 30.8 / 63.1 |
| zoom follow 3 | 354.6 | 70.1 | 4.5 / 15.4 | 27.2 / 50.9 |
| back to wide 3 | 302.5 | 66.4 | 5.8 / 19.0 | 28.1 / 40.5 |
| settled wide again | 265.6 | 71.0 | 6.2 / 57.7 | 22.4 / 48.2 |

Raw frame summaries and CDP process inventories are in `cache/a12/uncap-dom-final/run.json` and `cache/a12/capacity-uncap/run.json`. The branch retains the native default. GL has substantially fewer presentation surfaces but still costs more frame time than the native page, particularly on the first zoom. These measurements cover headless Edge only.
