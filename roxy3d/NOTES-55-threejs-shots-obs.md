# Job 55 · Live auditorium shots and portable OBS · 16–17 Dec 2026

[One minute in OBS](three/p55/OBS-60s.mp4) · [Original OBS recording including T3](three/p55/rec/2026-12-16%2023-58-47.mkv) · [Decoded samples](three/p55/tour.png)

The one-minute edit is 1,800 decoded 1920 × 1080 frames at 30 fps. It shows the lobby, flight, lights going down with the film on, T1, fullscreen film, T2 and the hold. Only the flight section is accelerated, from 57 seconds to 17 seconds, labeled 3.35×. The 116.6-second original keeps real time throughout. All videos and pictures are local.

| Approved render at left, live 3D at right | Camera samples | Largest corner error at 1080p | Seated | End |
|---|---:|---:|---:|---|
| [T1 clip](three/p55/T1-compare.mp4) · [still](three/progress/55-1-T1.png) | 241 | 0.005 px | 118 | Film fullscreen at 8 s |
| [T2 clip](three/p55/T2-compare.mp4) · [still](three/progress/55-2-T2.png) | 301 | 0.005 px | 117–118 | Live hold at 10 s |
| [T3 clip](three/p55/T3-compare.mp4) · [still](three/progress/55-3-T3.png) | 331 | 0.005 px | 117 | Wide, film on at 11 s |

## What changed

The experimental page imports [three-shots.js](../shared/three-shots.js) after job 54's hall initializes. It uses the approved Christmas [camera tables](aud101/page/xmas/) directly. Each has a 30 Hz view and projection pair including both endpoints. No new Blender work was required. The left video uses the 1080 color lines of the packed render. The right video places green behind the captured alpha for comparison. The running page uses no shot video, key, hold plate or recorded people.

The conversion maps GLB coordinates to Blender (x, −z, y) before the saved view transform. The room parent carries the world translation. The same camera drives mesh depth, animated audience cards, the aperture and the viewport corners sent to the bridge. The crowd faces the screen over the seats, turns back in stages and fades near the lens. During shots the fixed room labels and effects hide. The T2 hold continues the live simulation. Some close sprites look soft or have flat upper edges. The 3D bake differs from Cycles in the curtain, garland and seat lighting.

The panel's auditorium `shot` commands and status use the existing DD_SHOTS interface. T1 requires Film with lights down and eases onto the Film framing. At its endpoint it requests `cut-film`. T2 warms the hidden source, requests `cut-cinema`, then pulls out. T3 hands the wide view back to Movie. The reversed T3 and T2 also work. Per decision 5 only T1 leaves the cinema scene, so T2 reversed fills the canvas in place. Stop cancels pending work without changing the OBS scene.

## Checks

- The final headless Edge run used `everyone=1`, 193 received DGG message frames, no page or GL errors and zero missing face keys. The capture clock stepped through all 873 poses while chat ran on wall time. Every frame had film enabled and zero center alpha. Compared all four projected corners per sample against the three exported screen-corner tables. Stop during T1 prep returned to idle. The capture harness, per-frame JSON and [audit](three/p55/audit.py) are in [p55](three/p55/).
- Maximum changes between successive corner speeds were 0.201, 0.057 and 0.099 px per frame per frame for T1, T2 and T3. Maximum turn-rate changes were 0.01408°, 0.00128° and 0.00468° per frame per frame. Raw eye distance jumps by about 19,000 units at the T1 and T3 orthographic boundaries as the lens changes. Projected motion remains continuous. The final headless clips include a correction to skip near-lens fading at the two orthographic samples where clip W is always one. The OBS recording predates that small audience brightness correction and the final film-off guard.
- Portable QA OBS 32.2.2 ran the isolated A55 copy of QA from [obs55](three/p55/obs55/) with the established executable in the sibling standby checkout. DinkDonk Cinema has the filtered Film screen (src) under a single 2560 × 1440 transparent browser at 30 fps. The looping QA test video also feeds Film fullscreen directly. No browser key or production OBS collection. The isolated bridge used 18787 and QA obs-websocket 18788, the real read-only relay 18785, room server 18786 and headless Edge 18789.
- Checked [lobby](three/progress/55-4-lobby.png), [flight](three/progress/55-14-flight.png), [arrival](three/progress/55-5-arrival.png), [fade](three/progress/55-6-fade.png), [film and glow](three/progress/55-7-film.png), [T1](three/progress/55-8-t1.png), [fullscreen](three/progress/55-9-full.png), [T2](three/progress/55-10-t2.png), [hold](three/progress/55-11-hold.png), [T3](three/progress/55-12-t3.png), [wide](three/progress/55-13-wide.png) and [lobby return](three/progress/55-19-lobby-return.png). The bridge sent changing RGB samples and the page showed the violet spill and beam. OBS confirmed T1's cut, T2's warm-up, return and removal of the temporary off-canvas reference. The reverse sequence stayed in DinkDonk Cinema.
- [Browser alpha checks](three/p55/obscheck.py) on OBS source screenshots showed zero transparent pixels more than two pixels outside the projected screen in [wide](three/progress/55-15-hole.png) and [hold](three/progress/55-16-live-hold.png). All 96,632 wide pixels more than two pixels inside were clear. Heads occluded the lower screen in the hold. [Fullscreen](three/progress/55-17-full-alpha.png) was entirely transparent and [lobby](three/progress/55-18-lobby-alpha.png) entirely opaque. The two-pixel allowance covers the 1440-to-1080 resize. Moving OBS edges were visually sampled. Frame-by-frame numeric corner checks apply to the page, not OBS compositor latency.

## Handoff

The local [bridge harness](three/p55/bridge.cjs) runs the worktree bridge with loopback binding and recognizes cinema-3d.html alongside auditorium.html for warm-up and discovery. Keep that URL match if integrating later. Preserve film below browser without a color key. For one-scene hard room cuts, forward the panel commands to the page as described in NOTES-54. No hooks needed in the three lobby files. The [setup helper](three/p55/obs.mjs) builds the isolated QA profile and collection. QA websocket was disabled after shutdown.

Worktree standby-3d, experimental/threejs-world. Started at 7865a836 and observed 98ec68dc at handoff after parallel work. Job files are cinema-3d.html, shared/three-shots.js and this note. No speed tests, changes to live files or PROGRESS, commit, merge, package or deploy. QA processes closed and assigned listeners checked. Weekly usage 32%.
