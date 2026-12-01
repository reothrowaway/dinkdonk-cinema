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
