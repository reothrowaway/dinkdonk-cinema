# NOTES 141 / 142: the owner's fixes for the cataclysm, 24 Dec 2026 (Claude)

Queue 141 a-q and 142, the owner's words are there. How it works: `docs/cataclysm.md`. Branch `event/cataclysm-2`.

## What was wrong, what it was

- **Glass flickers (h):** the fallen shards lay level with the sidewalk. Each now rests at a height of its own (2-5 cm) and has one tone instead of a pattern in room coordinates.
- **"Smoke flicker" on the flight (i):** the camera flew through the shards left in the window frames: each filled the picture and was gone in the next frame. Glass, smoke, dust and light cones fade out before they touch the camera
  (`nearby` in `three-cataclysm.js`); the rooms' own parallel cameras see no difference.
- **Emote on the dead sign (b):** its two arms are two sets of tubes that kept switching. Without current every tube is dead glass.
- **Screen and shaking (p):** three things at once. The slides never shook, nor did the glow round the screen: the opening in the wall moved over a picture that stood still. And a film shook too early: OBS moves
  its corners at once but shows this page's picture 70-95 ms later. Slides and glow follow now; the film's corners wait 80 ms (`QUAKE_LEAD`, `?quakelead=-80`) and it is up to 5 px larger while it shakes, so no gap shows.
  Measured in the portable OBS at 1440p with a test film, second jolt, mean error of the film against the wall: 2.3 px without a wait, 2.5 px with my first idea (70 ms ahead), 0.4-1 px in good runs with a wait. The delay is steady while the page is open but differs from one page load
  to the next (38 to 121 ms in 12 recordings); 80 ms fits them all best: 1.0 px on average, worst run 1.5 px, single frames up to 8 px (computed from the recordings, 80 itself was not recorded). Better needs a delay measured after each load.
- **Numbers in shaders:** a whole number handed from vertex to fragment shader arrives as 0.9999 in a perspective view. Smoke drew itself as sparks on flights (white blobs). They are rounded now (`kd`).

## What is new

- **Clock** (`shared/cataclysm.js`): `aftershock(t)` (about every 45 s from 101 s), `revive` (power that tries to come back, by section; at most two rises a second in 15 simulated minutes), `board` (the marquee's own fuse), `trickle`, `dropAt`, `flyby`, `m.hall`.
- **Marquee (a):** lifted out with its bulbs, snow and garland, hangs by its left arm, sinks a little with every aftershock; its letters are turned with it (`MARQ.tilt`).
- **Restroom (f)** `three-bath.js`, **helicopter (g)** `three-heli.js`, **dust and crumbs (q)** `three-falls.js`.
- **Auditorium (j, k)** `three-hall-more.js` and the light in `three-cataclysm.js` (`hallShader`): four red lamps, the screen, moonlight through the hole, fires; each falls off and is stopped by what lies in between. For that all debris stands
  in a 92 x 35 x 109 map (a 3D texture, one channel per round of damage).
- **Hallway (l):** a screen that has landed asks the server (`cataclysm-hall`), the server keeps the moment (`state.cataclysm.hall`), every screen of the room shows the same. The leading screen asks after 5 s, any other one after 90 s.
  On a flight the camera goes through its rubble: `quakeTube` keeps a way open along its path.
  Everybody then walks by the emergency exit: only the one shared route is exchanged (`quakeRoute`, `quakeRound`).
- **Lights down (o):** `quakeLamps`, only during the event (owner). **Lines (m):** `QUAKE_LINES`; a real message always comes first.
- **Janny cart (142):** 0.55 of its built size in both rooms (`CART_SIZE` in `three-props.js`), reach 0.8 instead of 1.12; the lobby's lane is nearer to the wall (v 1.7), or the snack bar would hide it.

Helicopter: proportions from [GlobalSecurity](https://www.globalsecurity.org/military/systems/aircraft/uh-60a-specs.htm) and
[aerospaceweb.org](https://aerospaceweb.org/aircraft/helicopter-m/uh60) (fuselage 15.3 m, rotor 16.4 m, height 5.1 m), night flights over a city: [army.mil](https://www.army.mil/article/159042/UH_60_Black_Hawk_at_night/),
[The War Zone](https://www.twz.com/26360/amazing-video-of-blacked-out-night-stalker-helicopters-buzzing-low-over-downtown-la-street.md).

## Holes on a flight

A hole is a stencil mask that knows no depth. From the rooms' own cameras nothing stands before the walls; on a flight the ceiling, the steps and the doors do, and were cut open too. `guard()` in `three-hall-quake.js`: masks write
their depth, whatever of the rooms lies in front closes them again, the depth is wiped, then the room is drawn.

## Cost at 2560x1440 (RTX 3050, GPU ms per frame, median)

| | live version | now |
|---|---|---|
| Lobby, second 112 | 14.4 | 14.7-16.0 |
| Auditorium, second 100 | 9.4 | 15.7 |
| Auditorium once it is quiet (from second 150) | about 1.2 | 1.15 |

The auditorium only rests because what never stands still (flames, steam, snow, falling dust, `userData.live`) is left out of its kept picture and drawn over it (`lively` in `three-post.js`).

## Checked

- Whole event through the server, then Repair: 636 of 636 parts as before, no frame over 60 ms.
- The hallway coming down with a full room and with "Everyone leaves" running: nobody jumps, vanishes in plain sight or stands in the rubble.
- Flights both ways, frame by frame: no jump. Two code reviews (12 + 12 points, all fixed).
- Astra, three rounds (`roxy3d/cataclysm140/review4` to `review6`): FIX, FIX, PASS WITH FIXES ("Show the owner"). The last three points (fire near the camera, squares in the searchlight, a slit beside a poster) are fixed and looked at by Claude only.
- Hosted build: two rooms, the event in one, hallway, server restart, Repair: no errors. 8 of 8 server tests.
- The normal rooms are unchanged (median of 26 pictures, old against new). A tree that hung in the air after a flight back during the event (live version too) lies where it fell.
