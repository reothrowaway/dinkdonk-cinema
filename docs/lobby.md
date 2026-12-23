# Lobby in the 3D cinema

Open `cinema-3d.html?everyone=1` with the local server. The same browser source includes the
[auditorium](auditorium.md). The 2D pages were deleted on 20 Dec 2026. Git history before that change keeps the originals.

## The scene and its files

| File | What to look for |
|---|---|
| `cinema-3d.html` | `loadArtPack`, `setupArt`, `startWorld`, people, traffic, poll, control commands and room events |
| `shared/three-model.js` | GLBs, camera, lights, postprocessing, scene roots and flight rig |
| `shared/three-crowd.js`, `three-faces.js`, `gl-lobby-emotes.js` | People, emote frames and carried items |
| `shared/three-scenery.js`, `three-poll.js` | Moving props, lit surfaces, snow actors and poll cloth |
| `shared/three-traffic.js`, `three-snow.js`, `three-winter.js` | Street vehicles (models: `roxy3d/vehicles125/`, how often: `SPECIALS` in the page), weather and holiday details |
| `shared/three-props.js` | Props baked after the room models: the d.gg SUBWAY entrance (lobby) and the JANNY cart (auditorium), `roxy3d/three/props108/`. `?props108=0` leaves them out |
| `shared/three-flight.js`, `flight-paths/fly-3.js` | Continuous camera travel between the lobby and auditorium, through screen door 1 without a cut (21 Dec 2026; `?flyjoin=0` for the old dip to black) |
| `shared/room.js`, `shared/cinema.js` | Shared arrivals, roster and chat behavior |

The stage uses 1920×1080 coordinates. `SB.mountStage` fits it to the browser. The simulation still
uses local floor coordinates and a projected stage for bubbles and signs. The depth buffer hides walkers
behind physical objects. Preserve device pixel ratio and zoom when changing the camera.

## URL options

| Option | Effect |
|---|---|
| `everyone=1` or `tag=Nick` | Admit everyone or use mentions of a specific nick |
| `relay=host:port` | Select the browser chat connection. The server uses `DGG_RELAY` separately. |
| `room=lobby` or `room=aud` | Request the initial view. Without an explicit room the shared phase can open the auditorium. |
| `fps=0` or `fps=10` through `fps=240` | Override the panel cap. The default is 30. |
| `fit=cover`, `fitx=` | Crop the sides and choose the horizontal center |
| `director=0`, `zoom=` | Disable automatic camera moves or set the follow zoom |
| `ctl=0`, `live=1` | Disable panel commands or enable file watching |
| `preload=1` | Warm the film camera tracks after reveal |

Only Christmas has a 3D model. WebGL2 is required. `xmas=0` and `glroom=0` leave the startup
message visible. Old plate and fallback options cannot switch renderers.

## Art loading

Run `git lfs pull` for the lobby model. `package/three-v1.sha256` covers the model pack and paired
PNG/KTX2 textures. Where the graphics card reads BC7, `three-materials.js` loads the ready-made copies in
`roxy3d/native105/` (`package/native-bc7.sha256`) instead, and falls back to KTX2, then PNG. `package/art.js` separately selects support files at their original paths.
`out10x9/manifest.json` supplies layout, routes and animation data. The marquee, poster and prop
JSONs extend it. Keep the 1x and 2x sprites for zoom changes, traffic variants, doors and occasional events.
The loading card waits for the world and auditorium. A context recovery reloads the same URL with the last
settled room stored in session storage.

## Chatters

Each browser reports two room records. The server assigns visits and seats. Lobby walkers can
arrive on foot, on a bus or in a taxi. The shared record keeps a reload from starting a second visit.
Moderators can appear as jannies. See [the control protocol](server-and-shared.md#control-protocol).

### Route through the lobby (layout 3)

1. **Bench** (`tryBench`): 10% chance, only if the bench is free, the line is ≤3 and they aren't in a hurry. They
   wait for the next person to come in (a "friend") or 16 s, then join the line.
2. **Ticket line** (`joinQueue`, `serveQueue`): rope lane entered at its far end `queueEntry [9.3, 7.4]`. Slots
   `L.slot(i)`: 7 in the lane, then a second row at `v 8.25`. `qmax` 14. If the line is full, they're in a hurry,
   or the house is at `CAP`, they skip it with a stub in hand. Window 1 always serves; window 2 opens while ≥3 wait.
   Service time is `max(0.8, 2.6 − 0.3 × line)` s. A ticket flies from the cashier; the chatter gets a stub.
3. **Quitting** (`giveUp`): `quit` chance (6%) per person in line, after 2.5-7 s. They leave by the lane's open
   end, wait at the bus stop, and board the next bus (one is called early if none is due). Without bus art they
   walk off along the sidewalk.
4. **Detour** (`afterTicket`): `popcorn` (12% from `cinema.js`) → the shortest snack line (max 3 per register,
   2.2 s, "+1 POPCORN", popcorn or soda in hand). Around one in seven arrivals tries the Buddy claw machine.
   `bathroom`: ~16% with the layout-3 restroom (`cinema.js`
   sends another ~5%).
5. **Lobby talk group** (`hangOut`).
6. **Usher gate** (`joinGate`, `serveGate`): the head of the line steps up to `G`, the others hold at
   `L.gateSlots`. The usher hops, the stub flies to the usher, and a ◀ / ▶ arrow shows the wing (0.7 s, 0.2 s
   when hurried). The door is locked here (`lockDoor`).
7. **Past the gate**: `GATE_OUT` → `J` → corridor talk group (`hangHall`) → restroom if their detour says so →
   their door (`doorSteps`).
8. **Restroom** (layout 3, `tryRestroom`): door → a free stall (hidden 3-6 s, stall door animates) → sink (always,
   if sinks exist) → dryer (50%) → out ("much better"). If all stalls are taken, they skip it. The light shows
   OCCUPIED only when every stall is taken. Without `restroom` data, the older one-person WC (`tryWC`) is used.
9. **Door** (`doorSteps`, `startEnter`, `finishEnter`): walk to `0.55` tiles from the wall, the door animation
   plays (held open while more people arrive), fade out at `0.1`. The sign's count goes up by 1 and flashes, a
   warm glow spills out, and the poster bulbs chase for 4 s. Then the walker is removed.

### Talk spots and speech

Speech only happens in talk groups or, outside a group, on its own after a delay (owner, 02 Nov).

`SPOTS` (`:3030`, replaced in `setupLayout3`):

| Kind | Centers (u, v) | Radius | Stop chance (has lines / quiet) |
|---|---|---|---|
| `lobby` | [10.8, 7.2], [11.0, 5.35], [5.9, 8.35] (layout 3) | 0.42 | 1 / 0.5 |
| `outside` | [6.8, 9.5], [11.9, 9.5] (layout 3 only) | 0.34 | 0.5 / 0.35 |
| `hall` | [6.3, 0.85], [9.7, 0.85] (layout 3 only) | 0.28 | 0.7 / 0.4 |

- Each kind is visited once per walker. A group has at most 4 members, placed on `RING` (left, right, back,
  front × radius).
- Turns: someone with a saved line speaks every 2.2-3.4 s when ≥2 members are there. The same speaker doesn't
  go twice in a row if others have lines.
- Leaving: nothing left to say and past `stayT` (9-16 s), alone for 10 s (lobby) / 7 s (outside, hall), 45 s max,
  or hurried.
- Alone in a lobby group with something to say for 7 s → they go and talk to a mopping janny (one listener each).
  The janny stops mopping while listened to.
- `queueLine`: every message is said once, in order. A backlog over 4 says the oldest at once.
  `soloSpeech`: outside a group, 1.2 s after arrival or after their last bubble has been read.
- `say`: a bubble only for someone on screen (else it waits in `w.pending`). Bubbles last 5.5 s and fade in over
  0.25 s; the name heads the bubble. At most `MAX_BUB`.

### Staff

| Role | Layout 2/3 spot | Notes |
|---|---|---|
| `cashier`, `cashier2` | [3.45, 7.4], [3.45, 6.0] | windows at [4.85, 7.4] / [4.85, 6.0]; window 2 `opensAt: 3` |
| `clerk1-3` | v 3.75 at u 6.6 / 8.2 / 9.8 | registers at v 5.05 |
| `usher` | [5.3, 3.8] | faces `gateIn [4.5, 4.6]` |

- Staff emotes are `Cinema.defaultEmote('roxy-<role>')`. They're placed on every `emotes` event (`placeStaff`).
- Counter staff stand 18 px higher (`STAFF_STEP`), plus `STAFF_CHAIR` extras (BINGQILIN +14).
- Rendered caps (`cap_cashier`, `cap_usher`) or CSS hats. Staff names are hidden. Staff "talk" with hops and arrows.

## Camera and screens

### Director

- Wide shot (zoom 1, centred on `WIDE_X`, 540) most of the time.
- Every `director.every` s (150, × 0.85-1.2; the first one after 45-75 s), the next arrival is followed
  (`directorArrival`). Hurried arrivals are never taken.
- Follow: while riding, follow the vehicle (`P(veh.u, veh.lane, 40)`); after that, the chatter at head height,
  with a small lead in the walking direction (±60 px x, ±40 px y). Zoom `director.zoom`.
- Ends 1.6 s after they go through the door, at once if they're removed, or after 150 s. Then back to wide.
- Smoothing: critically damped `damp()`; zoom 1.5 s, position 0.75 s while following, 1.4 s back to wide.
- Clamping: the centre is clamped so the view never leaves the stage, using the visible size from `SB.view`
  (`fit=cover` crops). A non-finite camera resets to the wide shot.

### Screens and dinkdonk.mov films

- `Cinema.onRooms` (`cinema.js`): `/dd/data.json` is fetched at start and every 120 s. Rooms are the last five
  distinct films (TV only if there aren't enough), with title, year, DinkDonk rating and poster. Placeholders
  until data arrives.
- `applyRooms`: title, a second line `★ <rating>` (else the year) + `<n> in`, and the poster. A new film
  on a screen resets its count. A failed poster is retried on the next refresh.
- Layout 3: only the right-wing doors remain, renumbered SCREEN 1-3 and showing rooms 0-2 (the three newest).
- LED signs (`makeLed`, `stepLeds`): a 5×7 dot font (accents stripped, unknown characters → `?`, `*` → `★`). Line 1
  in amber and line 2 in red. A row that doesn't fit scrolls one column per 75 ms with an 18-column pause. Each
  canvas is redrawn only when its text or offset changes. When LED signs exist, the DOM title boxes are hidden.
- Poster bulbs: `poster_bulbs_<n>_idle` / `_chase` prop loops. They chase for 4 s when someone enters, and one
  random screen chases for 3.5 s every 20-45 s.

### Poll screen (7 Nov 2026; earlier: no poll billboard)

A roll-up projection screen hangs on the corridor back wall between its left corner and screen 1's LED sign
(`PS` in the "POLL SCREEN" block: u 0.1-3.98, v 0.45, z 156 down to 12; in front of the cardboard standee, whose cut-out is hidden while it is down), over the NEXT SHOWING board. Its case is
always there; the panel's **Lower the poll screen** / **Roll it up** unroll it (2.6 s). On it, from `/dd/draft.json`
(read every 2 s): the DinkDonk poll being built (movies pop in as they're added), then "VOTE NOW" with the countdown
and voter count when dinkdonk.mov shows them, then the results (best first, winner in gold). Up to about 10 movies show
as posters, more as a numbered list. **Zoom to the poll** (Camera card, `pollzoom`) sets `director.spot`: the camera holds on
the screen and automatic follows wait; Wide shot, a follow or rolling the screen up ends it.
`?pollscreen=0` leaves it out (and the NEXT SHOWING overlay).

The page builds the poll from the draft and results. `shared/three-poll.js` paints its picture,
and `shared/three-scenery.js` uses the `out10x9poll` projector and cloth layers. The panel's
poll zoom setting can increase the close-up. The director waits until the operator releases it.

**Next up (7 Nov 2026):** the newest finished film poll (ours from `/dd/draft.json`, or dinkdonk.mov's latest, whichever ended later) puts its winner on screen 1: LED sign `TITLE / NEXT UP`, door poster, and a `NEXT SHOWING: TITLE · CHAT'S PICK` overlay on the board (`buildNextBoard`). It goes back to the last watched film once the winner shows up in the watch history, or after 12 h.
 Server side: [server-and-shared.md](server-and-shared.md) ("Poll being built / open").

## Control panel and live reload

Select **Lobby** to access its commands. Travel targets the lobby connection of the chosen world,
including the reverse flight from the auditorium. `fly`, `flyback`, `cut-to-cinema` and `cut-to-lobby`
move the camera in the source. Room selection alone changes the controls.

| `cmd` | Fields | Effect |
|---|---|---|
| `follow` | `nick` | follow that chatter (random if not found) |
| `random` | | follow a random visible chatter |
| `next` | | follow the next arrival |
| `wide` | | back to the wide shot, cancel `next` |
| `director` | `on` | automatic director on/off (when turned on, the next shot is within 20 s) |
| `every` | `value` | seconds between follow shots (30-1800) |
| `zoom` | `value` | follow zoom (1.2-3) |
| `remove` | `nick` | take them out of every line and fade them out |
| `add` | `nick`, `text`, `detour?` | walk a new chatter in (emote = first emote in `text`, else default; random room) |
| `say` | `nick`, `text` | an existing walker says `text` at once; otherwise like `add` |

`control.html` sends `say` for its form (there's no separate `add` button). The auditorium-only commands
(`phase`, `movie`, `outro`, `lights`, `houseOut`, `reset`, `phaseAuto`) are ignored by the lobby.

**Live reload** (`?live=1`, `shared/live.js`): every 1.5 s it fetches the page itself, `shared/core.js`,
`shared/cinema.js` and `shared/base.css`. It reloads when a file's new content is seen twice in a row (not
half-written). Error responses are ignored. It does not watch `emote-facing.json` or the art manifest.
