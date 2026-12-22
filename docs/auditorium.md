# Auditorium in the 3D cinema

Open `cinema-3d.html?everyone=1&room=aud` or travel from the [lobby](lobby.md).
The 2D pages were deleted on 20 Dec 2026. Git history before that change keeps the originals.

## How the room loads

`shared/three-aud.js` reads `shared/three-aud-template.html` for the stage, styles and stylesheet
links. The template contains no script. Its same-origin iframe isolates UI, settings, and room state
while sharing the parent query and hosted transport. The renderer moves the same canvas between rooms.
`shared/three-aud-life.js` runs the seating simulation and show. `shared/three-aud-cards.js`
draws people and props against the auditorium model. `shared/three-preshow.js` draws the big screen.

### Layout JSON contract

The servers and auditorium use `roxy3d/qa11/cinema_layout_16.json` for rows, seat blocks, aisles
and walking routes. `roxy3d/three/aud/seats.json` aligns the actors with the model.
The control panel's seating plan reads layout 14, which has identical seat rows. Keep both in sync
when changing seats. The layout files still describe earlier backgrounds and bands. The world
never loads those pictures. The carried item and prop sheets are listed in `package/art.js`.

## URL options

The world shares the [lobby options](lobby.md#url-options). Use `room=aud` or `room=auditorium`
for a direct start, `bridge=0` to skip the OBS connection, or `phase=seating|dim|film|up` for
a starting phase. A shared room snapshot and panel commands can update the phase.

## Seating and walkers

Flow: `Cinema.onWalkIn` → `onMessage()` → `arrivals` queue → `spawn()` in `tick()` → walk `routeTo(seat)` → sit.

With the shared room, a seated chatter first walks the lobby to screen door 1, the door into this corridor. The
room holds them back from this page until a lobby screen sees them go through it (21 Dec 2026, see
[server-and-shared.md](server-and-shared.md#shared-room-sharedroomjs-7-nov-2026)). The flight between the rooms
goes through the same door without a cut: around door 1 (rows 1001-1149) the page draws both rooms, the lobby's
black backing board behind door 1 is hidden and the curtain stays parted, and the exposure rises instead of dipping
to black (`shared/three-flight.js`, `?flyjoin=0` brings back the dip). While the lobby shows, the part of this
corridor that reaches into the lobby is trimmed at the door.

| Rule | Where |
|---|---|
| Moderators (DGG feature `moderator`) never take a seat; they become jannies | `onMessage()` |
| Arrivals enter one at a time, 0.9-1.6 s apart, and only when nobody stands within `WALK_GAP` (0.9 tiles) of the spawn point | `tick()`, `spawn()` |
| Full house (`guests() >= seats.length`): the head of the queue waits outside | `spawn()` |
| Queue limit `MAX_QUEUE` 270; a new nick over the limit drops whoever has been quiet longest | `onMessage()` |
| Queued arrivals quiet for 10 min leave the queue | `QUEUE_QUIET_MS`, `tick()` |
| A queued chatter who talks again: newest message, colour and time are updated | `onMessage()` |
| While "Everyone leaves" is on, nobody spawns | `tick()` |

**Seat choice.** The server's `chooseSeat` assigns a seat before an arrival finishes walking.
Use the seating plan to inspect reservations or hold a seat. The local simulation follows the room
record and routes each guest through the portal, cross-aisle and stairs into their row.

**Route** (`routeTo()`): entrance route → cross-aisle → stair aisle (u 3.475, or u 15.15 for the `right` block) →
each tread middle up to the row → the row's legroom (`row.v - 0.45`) → along it to the seat's u. On arrival the
walker sits at `[seat.u, seat.v + 0.2, seat.z + SIT_Z]`, facing the screen.

**Walking** (`step()`, `blockedAhead()`). 1.35 tiles/s on the flat, 0.85 on stairs. Earlier walkers have right of
way; a walker projects those ahead onto its next stretch and stops `WALK_GAP` short. People leaving (Everyone
leaves) queue among themselves, separately from people coming in, so the aisles don't deadlock. The walk is the
lobby's: one lazy hop about every 0.8 s, waddle, squash on landing. Emotes face the way they walk.

**Speech** (`say()`, `placeBubble()`, `capBubbles()`). The lobby's 90s dialog box with the name in the chat colour
(tier-5 rainbow too). At most 4 bubbles on screen, 6 s each, 64 characters, 22 px emotes. A bubble goes below the
speaker when above would cover the film screen, and moves past bubbles already placed. Off-view bubbles (zoomed in)
hide but keep their clock. A seated speaker bounces and their neighbours turn to look (`turnNeighbours()`).

**Dozing** (`doze()`): seated chatters quiet for `doze` × 0.8-1.6 nod off (lean, sink, slow breathing, z's on up to
12 sleepers). Any chat message from them, tagged or not, wakes them (`noteMessage()`).
Their emote sleeps too (`SB.sleepEmote()` in shared/core.js, 15 Nov 2026): its animation stops (CSS animations off,
animated GIF / WebP / AVIF frozen on the first frame in a canvas) and each open eye gets a lid in the skin colour
around it with a closed-eye arc. The eyes come from `shared/emote-sleep.json`, made with
`node tools/emote-sleep-build.mjs capture|bake|sheets` and checked on `tools/emote-sleep.html` with the awake and sleeping emotes side by side.

## Pre-show phases and lights

Phases: `seating` → `dim` → `film` → `up` (`phases`, `setPhase()`, `applyPhase()`).

| Phase | Lights | Screen |
|---|---|---|
| `seating` | up | pre-show slides |
| `dim` | down | pre-show slides |
| `film` | down (unless "Lights on") | transparent film aperture |
| `up` | up | pre-show slides |

**Automatic phases** (`autoPhase()`, while `show.auto` is on, the default):

- download progress ≥ 90% while in `seating` or `up` → `dim`
- qBittorrent reports the download completed and it has stayed completed for 10 s → `film`
- `up` is manual only. Any manual phase command turns auto off; the panel's "Auto" button turns it back on.

The download comes from `GET /qb/progress` every 2 s (`pollDownload()`), see
[server-and-shared.md](server-and-shared.md). When no title is available, the screen reads “The feature will begin shortly.”

The room fades its lights through `shared/three-aud-light.js`. The stage and simulation keep
running during camera moves. The panel can also control house lights independently of the phase.

## DGG jokes and memes on the loading screen

| Bit | Detail |
|---|---|
| Meme | `MEMES`, from `roxy3d/memes/SHORTLIST.md`: emote + caption, e.g. `WWWWaiting` "Feature in 5™", `NOTHINGBURGER` "Nothing ever happens.", `Clueless` "Seeding after the movie, right?". The next one each time the loading slide comes round. |
| Rider | chat's most-posted emote of the last 3 minutes hops along the progress bar (`topEmote()`, `ride()`); `dggL` when chat is quiet |
| Pops | while a download shows, emotes chat posts float up the screen's outer edges (max 6 at once, one per 0.9 s; `popEmote()`) |
| Wheelchair row | YEE emotes sit in the front row only (`YEE_EMOTES`) |
| Phones | a seated chatter who posts `chatty` messages in a minute in the dark gets their phone out (glowing) and a 🤫 shush from a janny or the usher (`noteMessage()`, `requestShush()`, `shush()`) |
| Usher | flashlight patrol in the dark; a chatter who talks gets the light on them and, with chance `kick`, is walked out "🔦 kicked" |

## Staff: jannies and the usher

In the auditorium, **Everyone leaves** can start a lost-and-found pickup. During Seating or Lights up, the first departing guest from the center block leaves a pair of glasses in the legroom. After the last guest exits, the ordinary cleanup crew follows its row routes. The cleaner who reaches the glasses picks them up, tags them with the row letter and carries them out. Canceling the walkout clears the prop. This runs as part of the walkout and cleanup, including on a clean floor.

**Jannies (DGG moderators)**. Any chat message from a user with the `moderator` feature, tagged or
not, brings a `cpMOP` penguin wearing their name in through the entrance (`onModMessage()`, `addJanny()`). If the mod
was already seated as a chatter, that figure is removed. Up to 6 jannies, one per front-floor spot (`JAN_U`, `JAN_V`
in front of row B). Each mops a spot for 10-18 s and moves on (`janNext()`); their messages become bubbles; after
`janidle` (10 min) without a message they clock off back through the entrance (`janLeave()`). "🧹 janny on duty"
floats up when they come out of the tunnel.

## The film screen and OBS

Keep the world above **Film screen (src)**. `shared/three-aud.js` opens the aperture at the screen
triangles and the audience stays in front. The bridge follows the screen corners and pins the film
capture there. The hosted shim forwards the same operations. A color key is unnecessary.

### Screen shots T1 / T2 / T3

`shared/three-shots.js` reads the three Christmas camera JSONs in `roxy3d/aud101/page/xmas/`.
T1 goes into the film and cuts to **Film fullscreen**. T2 returns over the audience and holds.
T3 returns to the room view. The camera moves through the live geometry in both directions.

## Director and camera

`director` object and `stepCamera()`. The camera is the lobby's: critically damped springs
(`damp()`), clamped so the view never leaves the stage, reset to the wide shot if a value ever goes NaN.

| Behavior | Detail |
|---|---|
| Automatic follow | on by default. The first one 45-75 s after load, then every `every` s × 0.85-1.2, at the next arrival after that time. Follows the walker from the door to the seat, holds 3.2 s after they sit (max 150 s), then eases back out. |
| Tunnel | while the followed walker is hidden, the camera frames the tunnel mouth `[2.1, 9.4, 8]` |
| Lead | the shot leads a little in the walking direction (smoothed velocity × 0.35, max 60/40 px) |
| Screen shot | Film (`push`) only, never Lights down alone: 10 s after the lights go down (at once from Lights down) the camera eases onto the screen (zoom fits its bounding box × 0.94, 1-3) with a slow 3.5 s spring and stays. Automatic follows stop meanwhile; manual ones (F, R, panel) still cut away. |
| Outro | eases back to the wide shot; automatic follows resume after one interval |
| Zoom | `zoom` (default 1.85) for follows |

**Keys** (page focused; in OBS right-click the source → Interact): `F` follow the next arrival, `R` follow someone
now, `W` / `Esc` wide shot (also cancels the screen shot until the lights go down again), `D` director on/off.

## Control commands

The page subscribes to `GET /ctl/events?page=auditorium&id=<pageId>` (server-sent events) and posts its state to
`POST /ctl/state` every 1.5 s. `control()` ignores any command whose `page` isn't
`auditorium` or whose `id` targets another screen. Message shapes and the panel are in
[server-and-shared.md](server-and-shared.md#control-protocol).

| `cmd` | Fields | Effect |
|---|---|---|
| `phase` | `value`: `seating\|dim\|film\|up` | set phase, auto off. Same phase again turns "Lights on" off; `film` again after Movie/Outro pushes in at once. |
| `movie` | | `film` without the push-in |
| `outro` | | ease back to the wide shot; shot becomes `outro` if in `film` |
| `phaseAuto` | `on` | automatic phases on/off |
| `lights` | `on` | house lights up during `film` (ignored in other phases) |
| `houseOut` | `on` | Everyone leaves on/off. Ended early, whoever is still inside keeps their seat: the room asks the leading screen's last report and sends every screen a fresh snapshot (`endHouseOut()` in `shared/room.js`) |
| `yeefront` | - | Every seated chatter wearing a Yee emote who is not in the front row gets the nearest free front seat; the room sends `seat` with `move`, the page walks them there (`moveSeat`) |
| `reset` | | everyone (staff too) removed, queue cleared, seats freed, bubbles cleared |
| `follow` | `nick` | follow that chatter |
| `random` | | follow someone now |
| `next` | | follow the next arrival |
| `wide` | | wide shot, cancel screen shot and pending follow |
| `director` | `on` | automatic director on/off (on: next follow within 20 s) |
| `every` | `value` (s) | follow interval, 30-1800 |
| `zoom` | `value` | follow zoom, 1.2-3 |
| `remove` | `nick` | remove that chatter (and from the queue) |
| `say` / `add` | `nick`, `text` | as if `nick` said `text` (first emote in the text, or the default emote, becomes their avatar) |

State posted (`postState()`): `id`, `page: 'auditorium'`, `ts`, `size`, `obs` (true inside OBS), `preshow`
(`phase`, `shot`, `lightsOn`, `houseOut`, `auto`, `download`, `alwaysGreen`), `house` (`capacity`, `occupied`,
`waiting`, `queueLimit`), `director` (`on`, `every`, `zoom`, `wantNext`, `following`, `nextIn`), `chatters[]`
(`nick`, `emote`, `status`, `followed`; queued arrivals have status `waiting outside`). A 404 from the server stops
the connection (an old server without `/ctl/`).
