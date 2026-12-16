# Job 54 · One page for both rooms · 16 Dec 2026

Experimental only, standby-3d on `experimental/threejs-world`, base `a36574a4314e116e00eb036fd9d4a29ec7789ed1`. No commit or promotion. Job 52's three files and the live pages are untouched.

## Look check

Local 1920 × 1080 captures in [three/progress](three/progress/). Open [lights up](three/progress/54-1-wide-up.png), [seated close](three/progress/54-2-seated.png), [lights down](three/progress/54-3-wide-down.png), [test card](three/progress/54-14-film.png) and [Beach Ball](three/progress/54-6-beach-ball.png).

- [Flight A](three/progress/54-8-flight.png), [flight B](three/progress/54-9-flight-b.png), [landed](three/progress/54-10-landed.png), [sleepers](three/progress/54-12-dozing.png), [manual event](three/progress/54-13-manual.png).
- [Pushing in](three/progress/54-15-pushing.png), [pushed in](three/progress/54-16-pushed.png), [angled film](three/progress/54-17-flight-hole.png), [approach](three/progress/54-18-approach.png), [lights rising](three/progress/54-19-lights-rising.png), [wide again](three/progress/54-20-wide-return.png), [cut back](three/progress/54-21-cut-lobby.png), [dim](three/progress/54-22-dim.png). Use 14–18 for the aperture. Image 4 predates the fix for the edge during camera motion.

## How it works

- `cinema-3d.html?everyone=1` starts in the lobby on a seating snapshot. A dim, film or up snapshot can restore the hall. Add `&room=aud` for direct entry. The parent owns the frame clock, renderer, flight and canvas. The lobby keeps its own controls and chatter model. The same-origin child in `shared/three-aud.js` isolates the auditorium globals, CSS and room connection. It takes the trusted stage markup and styles from `auditorium.html`, discards its scripts and loads the port. Keep that HTML and its dependencies available.
- `shared/three-aud-life.js` carries the live seating, corridor routes, staff, speech, closed eyes, lights, slides, camera, filter, commands, room snapshots and event handlers. The 135 seats and screen come from the auditorium export. Draft 16 supplies route and door data. The hall keeps stepping even while hidden. Both rooms publish their own page, capabilities and state.
- `shared/three-aud-cards.js` uses the GL room atlas and sprite data with 3D anchors, camera-facing vertices and the room depth buffer. The hall uses its exported camera with a crop for the live director. Lights drive the bake mix. Job 50's camera and job 53's seats and speech remain on the normal moving approach, with the simplified slide until landing. In film mode the moving camera gets the aperture and hall cards too.
- The page opens WebGL2 with alpha and premultiplication before the model initializes. After post and its depth restoration, the Screen triangles write zero RGBA with blending off. Cards draw over that result. The live overlays clip around the screen and follow the same camera tick. This removed a thin moving rim seen with separate clocks. The projected corners use the active camera. The port retains the bridge glow receiver and idle tint.
- Panel phase and movie commands select the hall. Fly uses job 50. Page commands `cut-to-lobby` and `cut-to-cinema` work through `/ctl/cmd` with `page: "lobby"`. The two existing hard-cut buttons only talk to the OBS bridge. The page listens for the resulting [OBS browser scene event](https://github.com/obsproject/obs-browser#register-for-event-callbacks) for DinkDonk Cinema and DinkDonk Lobby. Set `lobbyScene` in the URL for a custom lobby name. For a single fixed OBS scene where no program scene change occurs, the panel or bridge must forward the page commands directly. No changes to either in this job.
- Aisle Vendor, Popcorn Run, Popcorn Pass, Beach Ball, Interval Ices, Phone Check and Reeducate retain their live handlers. PEPE vs YEE stays in the lobby with its existing automatic matchup and manual fallback rules. The live auditorium has no separate PEPE vs YEE performance.

## Evidence and limits

Real DGG messages only, via an isolated read-only relay on 18785 and a separate room server on 18786. Headless Edge on 18789, everyone=1 and bridge=0. No owner services, OBS, speed tests or simulated chat. QA processes closed and ports checked.

- Verified both room reports, separate filters and Auto settings, manual Beach Ball with auditorium Auto off, the Fly command, a direct return, dim and lights up, 1.2× seated scale, two jannies, 113 sleepers among 117 seated and house out reducing the seated count from 117 to 87. The first cold cut initially missed 55 face keys. Loading faces as walkers are placed behind the lobby brought that to zero on a fresh cut with 112 seated.
- Plain browser stripes behind the page remained visible through zoom, a filter and the angled B camera. Raw reads after drawing returned transparent black at 361/361 wide samples and 272/272 visible angled samples. The outside control pixel was opaque. The final wide repeat also passed. No GL or page errors on the final checks. Script syntax and whitespace checked.
- Dispatched the documented scene events in the isolated browser. Lobby, unrelated, Cinema produced lobby, lobby, auditorium with 117 seated and no missing faces. Actual OBS event delivery, pinning and live bridge glow remain unverified. Only Beach Ball was visually exercised among the six events. Reeducate, PEPE vs YEE and the other five shows need individual visual runs. T1/T2/T3 camera choreography remains separate work.

## Hooks for Claude after job 52

In `three-model.js` request alpha and premultiplied alpha directly so the page can drop the early context request. Pass the live down uniform to the flight post call when in the hall. Its current hardcoded zero leaves the post background at the up setting even while the bake itself fades. Keep scene depth intact for the final aperture and foreground draws.
