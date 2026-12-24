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
| 92 | the shaking ends, the wreck stays until Repair | the same |
| Repair | the power dies, everything is put back in the dark after 1.5 s, the lights return by section until 7 s | the same |

## Files

| File | What |
|---|---|
| `shared/cataclysm.js` | the clock: light, shake, crack, lava for a second of the event |
| `shared/three-cataclysm.js` | the event's light in every material (`quakeShader`, `hallShader`), the snow that comes off, builds and steps the parts below |
| `shared/three-rift.js` | street slabs, the hole, lava, cracks in the road |
| `shared/three-embers.js` | smoke, steam, dust, fire, sparks |
| `shared/three-ruins.js` | broken houses, windows, emergency lamps, litter, and `lift()`: loose things are cut out of the room model by box while the event runs |
| `shared/three-hall-quake.js` | the auditorium's damage and the phone lights |
| `cinema-3d.html` (section CATACLYSM), `three-aud-life.js` (section CATACLYSM) | what the people do |

Everything is built once, after the page has loaded and the event is first needed (`quake.make()`). With no event the uniform `quake` is 0, the parts are hidden and
the original geometry is in place. Holes are stencil masks (bit 1 street, bit 2 buildings).

**While it is on:** the lobby's camera stays wide until second 96, timed events wait, no bus comes and arrivals use the right side only (the bus stop lies across the sidewalk on the left), except between seconds 8 and 29, when some still run in from the left. Nobody gets hit: people run out from under
whatever is about to fall (`QUAKE_FALLS` in `cinema-3d.html`), the courier's scooter escapes at the first jolt, every other vehicle is empty. City view and the flight show the wreck, filters and all three kinds of snow work.

**For the picture:** `dusk` darkens everything during Repair, `holes` gives the room's picture a stencil buffer only while the event runs, `veil` is the blending for see-through parts (the picture's alpha belongs to the bloom and the flight).
Test read-outs: `__quake.now()`, `__quakePeople()`, `__threeRoom.quake.make()`.

**Setting:** Scene settings → Director, `quakeshake` (0-1.5, each room on its own) is the strength of the picture's shake. **Tests:** `window.__quake.jump(t)`, `jump(t, r)` (r = seconds after
Repair), `stop()`. After a change to a room's model or shader text rebuild `room-cut.bin`, then `room-wide.bin` ([performance](workflows/performance.md)).
No real alert tones (47 CFR 11.45), nobody gets hurt, no flicker above three a second.
