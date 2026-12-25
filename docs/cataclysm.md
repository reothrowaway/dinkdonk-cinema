# The cataclysm (event in both rooms)

An earthquake for the lobby and the auditorium (queue 140, 23 Dec 2026). It only starts from the panel (**Events → Cataclysm**), never by
itself, and the rooms stay wrecked until **Repair everything**.

## One clock

The server keeps `state.cataclysm = {at, repair}` (`shared/room.js`, command `{page, cmd: 'cataclysm', on: true|false}`, in the room snapshot and the room
event `cataclysm`). Every screen works out the moment from it with `moment()` in `shared/cataclysm.js`, so a reload or a late screen joins
at the right second. The times are in `TIMES` and `JOLTS`.

| Second | Lobby | Auditorium |
|---|---|---|
| 0-8 | pigeons leave, decorations swing, snow trickles, one dip in the lights | garland and tree swing |
| 8-18 | first jolt, the snow slides off, cars stop, cracks in the road | dust, people jump |
| 18-30 | the street drops from left to right, the cars with it, lights fail section by section, Santa takes off | cracks, the emergency exit flies open |
| 30-31 | dark, then the red emergency lamps, the TV alert | the same |
| 36-50 | café, roofs, houses and sign break, windows fall, nutcracker and tree topple | the wall bursts, seats break, the curtain and the tree fall |
| 40-75 | some flee into the auditorium | they come in through the exit and stand at the front with phone lights |
| 52-74 | the lava rises to the curb | |
| 37-60 | the restroom: a pipe bursts, the toilets go off, its floor floods (the water stays in there) | |
| 92 | the constant shaking ends, the wreck stays until Repair | the same |
| from 96 | now and then: an aftershock, dust and crumbs from above, power that tries to come back, the helicopter (from 63) | the same, without the helicopter |
| 5 s after the flight has landed, from 62 | | the hallway comes down, once; from then on everybody comes and goes by the emergency exit |
| Repair | the power dies, everything is put back in the dark after 1.5 s, the lights return by section until 7 s | the same |

## Files

| File | What |
|---|---|
| `shared/cataclysm.js` | the clock: light, shake, crack, lava for a second of the event |
| `shared/quake-sound.js` | the sound: `quake-unfolds.mp3` (100 s, cut to the event's seconds), then `quake-after.mp3` in a loop until Repair |
| `shared/three-torches.js` | the phone lights: what they throw on the rooms and faces, and the soft cones and lamps drawn over the people |
| `shared/three-cataclysm.js` | the event's light in every material (`quakeShader`, `hallShader`), the snow that comes off, builds and steps the parts below |
| `shared/three-rift.js` | street slabs, the hole, lava, cracks in the road |
| `shared/three-embers.js` | smoke, steam, dust, fire, sparks |
| `shared/three-ruins.js` | broken houses, windows, emergency lamps, litter, and `lift()`: loose things are cut out of the room model by box while the event runs |
| `shared/three-bath.js` | the restroom: burst pipe, geysers, flood, duck |
| `shared/three-heli.js` | the helicopter: a picture of its own, smeared along its path, and its searchlight |
| `shared/three-falls.js` | dust and crumbs that still come down, both rooms |
| `shared/three-hall-quake.js`, `three-hall-more.js` | the auditorium's damage, fires, moonbeam, hallway; `volume()` = the coarse map of the debris for the light's shadows |
| `cinema-3d.html` (section CATACLYSM), `three-aud-life.js` (section CATACLYSM) | what the people do |

Everything is built once, after the page has loaded and the event is first needed (`quake.make()`). With no event the uniform `quake` is 0, the parts are hidden and
the original geometry is in place. Holes are stencil masks (bit 1 street, bit 2 buildings).

**While it is on:** the lobby's camera stays wide until second 96, timed events wait, no bus comes and arrivals use the right side only (the bus stop lies across the sidewalk on the left), except between seconds 8 and 29, when some still run in from the left. Nobody gets hit: people run out from under
whatever is about to fall (`QUAKE_FALLS` in `cinema-3d.html`), the courier's scooter escapes at the first jolt, every other vehicle is empty. City view and the flight show the wreck, filters and all three kinds of snow work.

**Nothing turns up from one frame to the next** (frame check of both rooms, 24-25 Dec 2026). In the auditorium whatever has `base` 99 breaks out of the ceiling and falls all the way (cut off at the ceiling's height until it is
through; the hallway's own from 2.6). The wreath behind the tree falls by itself. In the lobby the whole window panes go dull while the cracks run, and the snowbank beside a slab that goes slides after it (`loose` under 0 in
`three-cataclysm.js`: set `needsUpdate` again after changing it, the first upload may have happened in between); at the corner right of the entrance, where people step onto the sidewalk, none of it stays. The event's light comes in over 4 s.

**For the picture:** `dusk` darkens everything during Repair, `holes` gives the room's picture a stencil buffer only while the event runs, `veil` is the blending for see-through parts (the picture's alpha belongs to the bloom and the flight).
Test read-outs: `__quake.now()`, `__quakePeople()`, `__threeRoom.quake.make()`.

**The hallway:** the screen that has landed sends `cataclysm-hall`, `shared/room.js` keeps the moment (`cataclysm.hall`). Blocked, `quakeRoute` exchanges the one route everybody walks (`rear_portal_to_cross_aisle`), `quakeRound` sends round whoever was on it. A flight goes through the rubble along a way kept open (`quakeTube`); `guard()` closes holes behind whatever stands in front of them.

**The film while the ground shakes:** OBS moves its corners 40-120 ms before it shows this page's picture (it differs per page load), so they wait 80 (`?quakelead=-80`). Slides and the screen's glow are the page's own and move with the wall.

**The auditorium's rest:** parts with `userData.live` (flames, steam, snow, falling dust) are left out of its kept picture and drawn over it; their shader ends with `onScreen`. A value that changes all the time must not stand in the room's own materials.

**Setting:** Scene settings → Director, `quakeshake` (0-1.5, each room on its own) is the strength of the picture's shake. **Tests:** `window.__quake.jump(t)`, `jump(t, r)` (r = seconds after
Repair), `jump(t, null, h)` (h = seconds since the hallway came down), `stop()`. After a change to a room's model or shader text rebuild `room-cut.bin`, then `room-wide.bin` ([performance](workflows/performance.md)).
No real alert tones (47 CFR 11.45), nobody gets hurt, no flicker above three a second.

**The light** (25 Dec 2026, queue 148, Astra's draft L1 "Black crust"): lava, fires and the marquee light the place, everything between them is dark. The red lamps run down to a dull amber as the lava rises (lobby) or the fires catch (auditorium).
`ember` (three-post.js) gives fire its orange back, which the film curve bleaches to salmon. `far` lets the moonlight return in the City view, or the block is a black hole in a lit town. A list of vectors that is picked by index needs brackets round it before
anything is subtracted: without them only the last fire gave light.

**Phone lights** (queue 149): in the lobby about every second guest, always the same ones, at most twelve and well apart; in the auditorium the refugees at the front and up to 24 seated ones, those who sit down later too. Only the first twelve light the room and the faces
(`TORCHES`), all of them are drawn. Faces take the light of the nearest fire, the screen and the phones per corner of the card, so the near side is brighter.

**The sound** (queue 147): one page plays it for both rooms, volume in the panel under Events (`quakesound`, 0 = off, `?quakesound=`). It follows the server's clock within 0.1 s, is silent while the source is hidden and at 65 % while the house lights are down for a film (30 % was hardly heard, and they go down by themselves when the movie list says a film runs).
A normal browser window plays nothing before the first click or key in it; OBS has no such rule. The page tries again every second and shows "Click anywhere for sound" until then. The source files and both rounds of drafts are in `roxy3d/cataclysm140/sound149/` (local).
