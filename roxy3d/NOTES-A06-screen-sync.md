# Astra 06 — auditorium film containment

29 Nov 2026 · `fix/screen-sync-29nov` · base `2fffa2aa`

## Cause and fix

The owner's recording shows the picture separating from the auditorium screen during the Film push. In the original bridge, the film item sits above the browser outside T1–T3. The page sends camera corners before OBS necessarily presents that browser frame. The bridge updates the eight parameters of the **Corner pin (live)** source filter through `SetSourceFilterSettings`. Reproducing the move with a blue grid made the two clocks visible. At the start of a follow, the grid crossed the physical screen by 156 pixels in the 1080p recording.

- `auditorium-qa.html` and `auditorium.html` cut the layout's screen polygon out of both room plates when the film is on and OBS reports a keyed setup. Native browser alpha keeps the antialiased rim free of chroma green. Room art and its opening share one camera transform. The projector beam, dust, spill, labels and speech are clipped in their own coordinate systems. The outer bloom can light the wall. Foreground bodies and seat geometry retain their depth order.
- The normal camera sends a slightly larger film quad. Padding is half a percent per side at rest and grows symmetrically with recent camera travel, covering both capture orders during a fast follow. This can temporarily crop the picture inside the screen. T1–T3 use their authored corners. Only the QA page accepts `lagtest=<ms>`, capped at 150 ms.
- `obs-bridge-qa.js` and `obs-bridge.js` put the film below an auditorium with an enabled color key, and above an unkeyed auditorium. They recheck on page connection, collection setup and filter enable, creation or removal. `shared/aud-shots-qa.js` and `shared/aud-shots.js` no longer request layer changes at the start, stop or end of a shot. The fullscreen cut and warm-up calls still use the existing bridge protocol.
- `shared/page-look.js` restores the source alpha after grading the keyed room. The full-canvas test caught light from the blur and echo filters reaching into an early version of the opening. `docs/auditorium.md` and `docs/server-and-shared.md` describe the new behavior.

## Recordings and checks

The evidence files below live in the ignored `roxy3d/qa-night/astra06/` directory of this worktree. Both OBS sources were 2560 × 1440 at 30 fps. OBS recorded 1920 × 1080 at 60 fps. Both takes used the same seated chatter for the follow, a real DGG relay and `everyone=1`.

| Evidence | Local file | Result |
|---|---|---|
| Owner recording, 31.5 s | [Decoded frame](qa-night/astra06/owner-31.5.png) | Screen and picture separate during the push. |
| Before and after, 6.75 s into each recording | [Comparison with screen outline](qa-night/astra06/comparison.jpg), [original frame](qa-night/astra06/before-follow.png), [fixed frame](qa-night/astra06/after-follow.png) | The original grid extends past the wall. The fixed image stays inside the screen at the same point in the follow. |
| Baseline push, follow and wide | [Baseline OBS recording](qa-night/astra06/rec/2026-11-29%2016-47-10.mp4) | At 6.75 s, 65,877 film pixels were more than 3 px outside the registered polygon. |
| Final production page and bridge | [70-second OBS recording](qa-night/astra06/rec/2026-11-29%2017-11-45.mp4) | 119 occupied seats at the start. Test-only delay in the isolated OBS renderer measured 11.04 browser fps. OBS reported zero skipped recording frames. No page exception or console error was reported during this run. |
| Shot handovers | [T1](qa-night/astra06/production-t1.png), [fullscreen](qa-night/astra06/production-fullscreen.png), [hold](qa-night/astra06/production-hold.png), [T3](qa-night/astra06/production-t3.png), [wide](qa-night/astra06/production-wide.png) | T1 cut to fullscreen at 29.98 s. T2 cut back at 37.61 s. T3 returned to the live room by 66.15 s. Foreground heads and seats remained in front. |
| Deliberately unpinned, full-canvas film | [OBS composite](qa-night/astra06/flood-program.png), [source alpha results](qa-night/astra06/alpha.log) | With each of the 13 looks and with filters off, every one of 492,113 sampled exterior pixels was fully opaque in the 960 × 540 browser-source capture. No green-dominant rim pixel was detected in the sampled edge band. |
| Unkeyed fallback and fly-through | [Layer toggle log](qa-night/astra06/flood.log), [flight log](qa-night/astra06/flight-final.log) | Turning the OBS key off restored an opaque black screen with film above it. Turning it on restored the opening and the lower film layer. A real lobby flight cut the portable program to the auditorium and the warm-up item was absent afterward. |

The motion check registered the dim room art against decoded frames using fixed room landmarks, then measured the largest connected grid region relative to the transformed layout polygon. At 150 ms intervals in the push, follow and wide sequence, 79 baseline and 78 final frames had enough visible grid and matching landmarks. The largest apparent outward distance fell from 156.11 px to 1.28 px. Zero final samples had film beyond the 3 px registration tolerance. The full-canvas test checked containment independently of that measurement and excluded a narrow antialiasing band from its exterior count.

The portable copy, websocket and DevTools used 4467 and 9334. The server, relay and bridge used 18780–18782. The required auditorium art was already present in the branch. The static server rejected a fly-pack junction resolving outside its root, so the flight check temporarily linked the two released assets individually. The links were removed after the check. The test processes were stopped by PID and all five ports were clear.

**Scope.** Evidence covers the isolated portable collection. The owner's live collection and deployment were outside this branch job. An extreme stall can still shift or crop the image *inside* the aperture. Its outside edge belongs to the room frame.
