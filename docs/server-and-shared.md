# Server, bridge and shared code

The 2D pages were deleted on 20 Dec 2026. Git history before that change keeps the originals.

Everything the scenes need that isn't the scenes themselves: the local server, the OBS film bridge, the
dinkdonk.mov reader, the LAN proxy, the control panel, and the shared scripts in `shared/`. Line numbers are from
the 5 Nov 2026 versions; function names are the stable way to find things.

| File | What |
|---|---|
| `standby-server.js` | local HTTP server: static files, video byte ranges, control events, DGG emote relay, dinkdonk.mov feed, qBittorrent progress |
| `dinkdonk.js` | reads dinkdonk.mov's public pages into one JSON feed (module used by the server) |
| `obs-bridge.js` | pins the film capture onto the auditorium screen through obs-websocket |
| `lan-proxy.js` | optional proxy so phones/tablets on the LAN can watch the scenes |
| `control.html` | controls for both rooms in `cinema-3d.html` |
| `start-all.bat`, `start-standby.bat`, `start-obs-bridge.bat` | Windows start-up |
| `shared/core.js` | `window.SB`: stage, chat, emotes, flair colors, tokens, stats, commands |
| `shared/cinema.js` | `window.Cinema`: who walks in, which emote, the dinkdonk.mov "rooms" |
| `shared/live.js` | `?live=1` auto-reload |
| `shared/poll-screen.js` | `window.createPollLayers`: the lobby's Blender poll screen and projector (`roxy3d/out10x9poll/`, 29 Nov 2026; see [lobby.md](lobby.md) "Poll screen") |
| `shared/base.css` | base page, emote and chat-panel styles |
| `shared/emote-facing.json` | which way each emote looks |

## Start everything

Needs Node.js. `standby-server.js` and `lan-proxy.js` run on Node 18+. `obs-bridge.js` uses Node's built-in
`WebSocket` client, which is only available by default from Node 22 (see "Looked wrong").

| How | What it does |
|---|---|
| `start-all.bat` | Starts what isn't already running (checks `netstat` for a listening port), each in its own window: the chat relay on 18765 (`start-windows.bat` in the DSA overlay folder under `%USERPROFILE%\Desktop\customchat\`, not part of this repo), the standby server on 18770 and the OBS bridge on 18790. It does not open OBS or the control panel (owner, 29 Nov 2026); those and VLC (the film) are opened by hand. Safe to run twice. |
| `start-standby.bat` | `node standby-server.js` in this folder |
| `start-obs-bridge.bat` | `node obs-bridge.js` in this folder |
| `node lan-proxy.js [lanAddress] [port] [--control]` | only for phones/tablets; not needed for OBS |

Then open:

- `http://127.0.0.1:18770/cinema-3d.html?everyone=1` (add `&room=aud` to start in the auditorium)
- `http://127.0.0.1:18770/control.html`

Don't stop the server on 18770 while the owner may be streaming. For tests, run a second one with
`STANDBY_PORT=18771`.

## Ports and environment variables

| Port | Process | Bound to | Set with |
|---|---|---|---|
| 18765 | DSA OBS overlay chat relay (outside this repo) | 127.0.0.1 | pages: `relay=<host:port>`; `lan-proxy.js`: `DGG_OBS_PORT` |
| 18770 | `standby-server.js` | 127.0.0.1 only | `STANDBY_PORT` (also read by `lan-proxy.js`) |
| 18780 | `lan-proxy.js` | the PC's private LAN IPv4 | 2nd command-line argument |
| 18790 | `obs-bridge.js` | 0.0.0.0, but WebSocket upgrades only from this PC's own addresses | `OBS_BRIDGE_PORT`; pages: `bridge=<host:port>` |
| 4455 | OBS obs-websocket v5 | OBS setting | `OBS_WS` (default `ws://127.0.0.1:4455`) |
| 8080 | qBittorrent Web UI | qBittorrent setting | `QB_URL` (default `http://127.0.0.1:8080`) |

| Variable | Used by | Meaning |
|---|---|---|
| `STANDBY_PORT` | server, LAN proxy | server port (default 18770) |
| `QB_URL` | server | qBittorrent Web UI base URL |
| `OBS_BRIDGE_PORT` | bridge | bridge port (default 18790) |
| `OBS_WS` | bridge | obs-websocket URL |
| `OBS_PASSWORD` | bridge | overrides the password read from OBS's config (never commit it anywhere) |
| `APPDATA` | bridge | where OBS's config lives (Windows sets it) |
| `DGG_OBS_PORT` | LAN proxy | chat relay port (default 18765) |

## Where chat comes from

Chat is **not** read from destiny.gg by this repo. The pages connect to the DSA OBS overlay relay, a separate
local program, at `ws://<relay>/__dgg_chat_ws` (default relay `127.0.0.1:18765`; `connect()`, `shared/core.js`
line 442). Frames are DGG chat protocol lines: `TYPE {json}` (`MSG`, `NAMES`, `JOIN`, `QUIT`, `MUTE`, `BAN`,
`BROADCAST`, `SUBSCRIPTION`, `GIFTSUB`, `MASSGIFT`, `DONATION`; `handleFrame()`, line 409).

If the relay is offline:

- `SB.status` becomes `offline` and the page keeps retrying with backoff (1, 2, 4 … up to 30 s).
- A relay that stays connected but sends nothing for 3 minutes is dropped and reconnected.
- Nobody walks in; the scenes just stay empty. Pages that mount the DSA chat panel (`SB.mountChat`, older drafts)
  show "Chat relay offline". The lobby and auditorium have no chat panel.
- Project rule: say the relay is offline. Don't switch to `demo=1` fake chat.

`SB.start()` loads emotes, flairs and facing data first (each bounded by 8 s timeouts) and only then connects chat.

## `standby-server.js` routes

Listens on `127.0.0.1:STANDBY_PORT` (line 275). Data and control responses have `Cache-Control: no-store`. Static
files have `no-cache` with an `ETag` and `Last-Modified` (since 20 Dec 2026): the browser keeps them and asks on each
load, unchanged files answer `304` with no body, edits show at once. Video is `no-cache`. An exception in a route
answers `502` with the error message.

| Method | Path | Purpose | Code |
|---|---|---|---|
| GET | `/ctl/events?page=lobby\|auditorium&id=<id>` | server-sent events: control commands for that screen. Starts with `retry: 3000`, a `: ping` comment every 20 s. Any `page` other than `auditorium` counts as `lobby`. | `controlRoute()` line 169 |
| POST | `/ctl/cmd` | a command from the panel, relayed to matching screens. Answers `{ "screens": <count> }`; 400 without `cmd` or with an unknown `page`. | line 178 |
| POST | `/ctl/state` | a screen reports its state (max 256 KB, `id` cut to 16 chars). 204. Entries older than 10 s are dropped. | line 193 |
| GET | `/ctl/state` | `{ controlVersion: 2, screens: [state, …] }` for the panel; screens without `page` count as `lobby` | line 201 |
| GET | `/qb/progress` | the current download from qBittorrent, see below | `qbProgress()` line 87 |
| GET | `/dgg/emotes.json` | DGG emote list, relayed from `cdn.destiny.gg` (which only lets www.destiny.gg read it) | `cdnAsset()` line 35 |
| GET | `/dgg/emotes.css` | DGG emote stylesheet, with relative image URLs rewritten to absolute `cdn.destiny.gg/emotes/…` | `cdnAsset()` |
| GET | `/dgg/flairs.json` | DGG flair list (name colours) | `cdnAsset()` |
| GET | `/dgg/emote-img?u=<url>` | one emote image, same-origin, so a page can read its pixels (`cinema.js` spots square "picture" emotes). Only URLs matching `https://cdn.destiny.gg/<version>/emotes/<name>.(png\|gif\|webp\|avif)`, else 400. Kept in memory once fetched. | `emoteImage()` line 63 |
| GET | `/dd/data.json` | the dinkdonk.mov feed (`dinkdonk.data()`) | line 237 |
| GET, HEAD | `/ext/img?u=<url>` | an outside picture (cdn.dinkdonk.mov, image.tmdb.org, images.metahub.space) from the server's disk copy in `cache/ext-img/`, fetched once (4 s limit, 60 s back-off after a failure, else 404). The folder holds 500 MB at most; the pictures nobody asked for the longest go first. `/dd/data.json` and `/dd/draft.json` hand out their posters as these links. Same in the hosted server (its data folder). | `ext-images.js` |
| GET | `/dd/search?q=<title>` | watch-log search for `!watched` (2-60 chars, else 400) | line 241 |
| GET, HEAD | `/`, `/index.html`, old lobby, Roxy and auditorium links | Redirect to `/cinema-3d.html` with the query intact. Auditorium sets `room=aud`. The QA panel redirects to `/control.html`. | `shared/cinema-redirect.js` |
| GET, HEAD | `/<file>` | static files under the folder, see below | line 248 |
| GET, HEAD | `/<file>.webm`, `.mp4` | video with byte ranges | `sendVideo()` line 123 |
| other | anything | 405 (except the POST routes above) | line 214 |

There is no WebSocket handling in this server. Chat WebSocket proxying exists only in `lan-proxy.js`.

**Control route safety** (`controlRoute()`, `fromOtherSite()`). A request with an `Origin` header other than
`http://127.0.0.1:<port>` or `http://localhost:<port>` gets 403, so other websites open in the browser can't drive
the stream. Since 15 Nov 2026 (audit) so does a request whose `Sec-Fetch-Site` is `cross-site` or `same-site`:
Chromium (OBS's browser too) sends it also for `<img>`/`<script>` requests, which carry no `Origin`, so another
website can't take the room lead with an `<img src=".../ctl/room?obs=1">`. The pages send `same-origin`, a typed
address `none`, other programs nothing; all three pass. `/dd/search` has the same rule. POSTs must be
`Content-Type: application/json` (415 otherwise), which forces a CORS preflight that the server never answers.

**Host check** (15 Nov 2026, audit). Every request must name the server as `127.0.0.1:<port>` or `localhost:<port>`
in `Host`; anything else gets 421. That stops DNS rebinding (a website whose own name was pointed at 127.0.0.1 would
otherwise count as same-origin). `lan-proxy.js` rewrites `Host`, so phones still work.

**Event streams** (`sseWrite()`). A screen that stops reading is dropped once more than 1 MB waits for it (its
EventSource reconnects if it is still alive); before, the server buffered every event for it.

**Emote relay caching.** The three CDN files are cached 10 minutes; when a refresh fails, the stale copy is served.
With no copy at all the route answers 502 and the pages fall back to text emotes.

**qBittorrent** (`qbProgress()`). Reads `GET <QB_URL>/api/v2/torrents/info?sort=added_on&reverse=true` with a
1.5 s timeout and no redirects. It needs the Web UI with "bypass authentication for clients on localhost" on; a
login page counts as unavailable. Results are shared for 2 s across all callers. It picks the newest torrent that is
downloading, or that finished within the last 15 minutes (or was seen downloading in the last 15 minutes, because
qBittorrent can keep an old completion date). Answer:

```json
{ "available": true, "name": "…", "progress": 0.42, "eta_s": 900, "state": "downloading", "completed": false }
```

`{ "available": false }` when qBittorrent is off, needs a login, or nothing qualifies. The auditorium's pre-show and
automatic phases use it (see [auditorium.md](auditorium.md#pre-show-phases-and-lights)).

**Static files** (`servable()`). Only these extensions are served: `.html .js .css .json .png .svg .woff2 .webp
.avif .gif .webm .mp4` (everything else, e.g. `.md`, `.mjs`, `.bat`, is 404). Refused with 404: paths outside the
folder; the server's own code (`standby-server.js`, `dinkdonk.js`, `lan-proxy.js`, `poll-draft.js`,
`movie-suggest.js`, `movie-test-list.js`); and the folders that stay on this PC: `cache/`, `audit/`, `backup/`,
`backups/`, `backup-*/`, `.git/`, `roxy3d/cloud/`, `roxy3d/qa-night/`. Since 15 Nov 2026 (audit) the check runs on the
file's real name on disk (`fs.realpathSync.native`), so other letter case and Windows 8.3 short names
(`/STANDB~1.JS`) no longer get around it. `obs-bridge.js` is served; it holds no secret.

**Byte ranges** (`sendVideo()`). `Range: bytes=a-b`, `a-` and `-n` give 206 with `Content-Range`; an impossible
range gives 416; no range gives 200 with `Accept-Ranges: bytes`. HEAD sends headers only. The file stream closes
with the response when a viewer seeks or stops a video.

## Control protocol

Panel → server → screens:

```
control.html  --POST /ctl/cmd {cmd, page, ...}-->  server  --SSE "data: {json}"-->  every screen with that page (and id)
screens       --POST /ctl/state {id, page, ...} every 1.5 s-->  server  <--GET /ctl/state every 1 s--  control.html
```

**Command** (`POST /ctl/cmd`, JSON):

| Field | Meaning |
|---|---|
| `cmd` | command name (required string) |
| `page` | `lobby` (default, for old panels) or `auditorium`; the server sends only to screens of that page |
| `id` | optional: one screen only (the screen's random `pageId`) |
| other fields | per command: `value`, `on`, `nick`, `text` |

The server forwards the whole JSON object unchanged. Each page also checks `page` itself: the auditorium ignores
anything not addressed to `auditorium` (older servers broadcast everything). The auditorium's commands are listed
in [auditorium.md](auditorium.md#control-commands); the lobby's in [lobby.md](lobby.md).

**State** (`POST /ctl/state`, JSON): at least `id` (string). The pages also send `page`, `ts`, `size` `[w, h]`,
`obs` (true inside OBS), `director`, `chatters[]` and, in the auditorium, `preshow` and `house`. A screen that gets
404 here stops (an old server without control routes).

**Scene settings** (`shared/settings.js`, 7 Nov 2026; live since 7 Nov). The show options that used to be
URL-only (bubble look, rain/mist, janitor, crowd, doze, …; the list with ranges is `SCHEMA` in that file) can be
changed live from the panel's "Scene settings" card. `{cmd: 'setting', page, key, value}` stores one (value `null` =
back to the screen's URL value), `{cmd: 'settingsReset', page}` clears the page's Scene settings (not the ones with their own place in the panel: frame rate, filters, timed events, City view). The server remembers them in
`cache/ctl-settings.json` (`ctl-settings-<port>.json` off 18770) and sends `{cmd: 'settings', page, values}` with
every override to all screens of that page, after each change and right after a screen connects to `/ctl/events`,
so a reload keeps them. Pages apply `values` over their own URL values and report `settings` and `urlSettings` in
their state. `GET /ctl/settings` → `{schema, values: {lobby, auditorium}}` for the panel. `walkspeed` (both rooms, 0.5 to 2) scales everyone's walk except scripted scenes. The lobby's `crowd` also
reaches the shared room (`createRoom({crowd})`). Setup options that need a reload (`artdir`, `maxres`, `draft`,
`layout`, `fit`, `ctl`, `room`, `bridge`, `relay`, …) stay URL-only. Setting kinds: `num`, `select`, `bool` and
(10 Nov 2026) `text`: free text up to `max` characters, control characters removed; an empty field clears it. The
lobby's `marquee1` / `marquee2` (the street marquee's two lines) are the first text settings.

## Control panel (`control.html`)

One panel for both rooms. The world posts two screen records with the same `world.id`.
The panel prefers an OBS source and pairs its lobby and auditorium connections. Selecting a room changes
the controls. The flight and instant switch buttons move that world's camera. It polls `GET /ctl/state` every second and sends commands with `POST /ctl/cmd` (3.5 s
timeout).

Layout (redesign, live since 16 Nov 2026; built in control-qa.html, screenshots in `concepts/control-panel/`): a top bar
with the scene switch and the status line; a **Now** strip (room, camera, poll). Since the regroup (owner, 29 Nov
2026) every card does one kind of thing: **Scenes** (the only buttons that set several things at once, each with a
line saying what it sets) with **Transitions** (fly-through, cuts, T1/T2/T3), then **Camera**, **Lights**, **People**,
**Screen**, **Events**, **Look**, **Movie suggestions (chat)**, **Add a chatter**, the folded **Room setup** and
**Settings**, and **In the cinema** (the chatter rows). Lobby-only and auditorium-only parts hide with the scene switch.

| Part | Controls | Sends |
|---|---|---|
| Scene | Lobby / Auditorium select; clears the old scene's rows at once | (added as `page` to every command) |
| Scenes (auditorium) | Seating, Pre-show, Film, Film no zoom, Credits, After the film, Auto scenes | `phase` + `value` (`seating`, `dim`, `film`, `up`), `movie`, Credits = `house` `up` + `camera` `out`, `phaseAuto` + `on` |
| Transitions | Fly forward or back, switch instantly, run or stop film shots | `fly`, `flyback`, `cut-to-cinema`, `cut-to-lobby` via the lobby connection, `shot` via the auditorium |
| Camera | Wide shot, Follow the next arrival, Follow someone now, Zoom to the poll (lobby), Push to the screen and Ease out (auditorium), Automatic director; Every (s), Zoom | `wide`, `next`, `random`, `pollzoom`, `camera` + `value` (`screen`, `out`), `director` + `on`, `every` + `value`, `zoom` + `value` |
| Lights (auditorium) | House lights Down / Up, in any scene; the next scene sets them again | `house` + `value` (`down`, `up`; `''` = as the scene) |
| People (auditorium) | Everyone leaves, Yee to the front (`yeefront`: every seated Yee not in the front row walks to a free front seat) | `houseOut` + `on`, `yeefront` |
| Add a chatter / make someone talk | nick + optional "looks like" emote + message | `say` + `nick`, `text`, `emote` (the emote they walk in wearing; wins over emotes in the message) |
| In the cinema | seat counts, Reset (auditorium only), per chatter Follow / Remove | `reset`, `follow` + `nick`, `remove` + `nick` |

- It shows the state of the OBS screen (`obs: true`) first, else the biggest screen, so a 4K preview tab doesn't
  hide the stream's state.
- Status lines: phase and shot, download name / percent / ETA, director state, "n/135 seats … waiting outside".
- With an auditorium selected and a server older than `controlVersion` 2, every control is disabled with "Restart
  standby-server.js to enable safe auditorium controls."
- Keys on the screen itself (OBS: right-click the source → Interact): `F`, `R`, `W`/`Esc`, `D`.

## OBS bridge (`obs-bridge.js`)

Pins the film onto the auditorium's big screen. The auditorium page inside OBS sends where the screen is on every
camera move; the bridge moves a VLC capture there with a corner-pin shader and shows it only during the Film phase.

**OBS objects it expects** (constants at the top, lines 22-25):

| Constant | Value in code | What |
|---|---|---|
| `SCENE` | `DinkDonk Cinema` | the scene that holds the film item |
| `FILM` | `Film screen (src)` | the VLC capture source |
| `FILTER` | `Corner pin (live)` | the shader filter the bridge drives |
| `SHADER` | `corner-pin.shader` from the obs-shaderfilter plugin's examples folder under Program Files | the shader file |

**Password.** obs-websocket v5 authentication (`obsConnect()`, line 38). The password comes from `OBS_PASSWORD` if
set, otherwise from obs-websocket's own config file on this PC (`%APPDATA%\obs-studio\plugin_config\obs-websocket\
config.json`, its server password field; `obsPassword()`, line 32). It is only used to compute the challenge
response and never goes to a page or a log. If OBS refuses it (close code 4009), the bridge logs "OBS refused the
password". Never put the password in a file in this repo.

**What it changes in OBS** (`setup()`, line 87; `pump()`, line 211):

1. Once: creates the `Corner pin (live)` shader filter on `Film screen (src)` if it doesn't exist.
2. Disables any other enabled filter on that source whose name contains "corner pin" (the old fixed pins stay as a
   manual fallback).
3. Enables `Corner pin (live)`.
4. On each update: sets the filter's eight corner values (`Top_Left_X` … `Bottom_Left_Y`), then shows or hides the
   `Film screen (src)` item in `DinkDonk Cinema`. Corners always go first, so the film never flashes at the
   previous shot's corners.

The bridge recognizes the 3D source by its URL. Keep Film screen (src) under the world.
The WebGL renderer opens the film aperture with alpha. Older source names can still appear in saved OBS collections.
If an update fails (item or filter renamed, another collection), it looks again at most every 2 s. While OBS is connected but still loading, or has another collection open, it looks every 5 s until it is ready. "not ready" in
the log usually means the expected collection isn't loaded.

**Page ↔ bridge** (plain WebSocket on `OBS_BRIDGE_PORT`, JSON text frames; a minimal frame parser is built in):

| Direction | Message |
|---|---|
| page → bridge | `{ film: true\|false, w: <viewport px>, h: <viewport px>, quad: [[x,y] TL, TR, BR, BL] }` |
| bridge → page | `{ obs: true\|false }` on connect and whenever OBS becomes ready or goes away |

- The bridge maps viewport px to the shader's -100..100 frame (`onPage()`, line 194). This assumes the auditorium
  browser source fills the whole OBS canvas (2560x1440 for the owner), unscaled and uncropped. A source placed
  differently puts the film in the wrong place.
- Only the most recently connected page drives (`driver`). When it closes (scene switched, reload), the film is
  hidden, then the next open page takes over.
- Updates are latest-only: while one request is with OBS, newer corners replace the waiting ones, so a slow OBS
  never plays back a queue.
- Only connections from this PC's own addresses are accepted (403 otherwise), so a phone on the LAN can't switch
  the film on and off. Since 15 Nov 2026 (audit) a browser connection must also come from a standby page (`Origin`
  `http://127.0.0.1:187xx` or `localhost`, the rule the HTTP routes already had): any other website open on this PC
  could connect, become the driver and cut the stream's scene. No `Origin` (OBS, scripts) still passes. Any plain
  HTTP request gets a one-line status (`OBS ready/not ready, n page(s), film on/off`).
- The bridge handles the cut to the fullscreen film and the return to the cinema. Its older warm and cut
  routes remain for existing clients. Lobby and auditorium travel now runs within the world.
- The auditorium opens the bridge socket only inside OBS. In the hosted edition `web/shim.js` handles it.

## `dinkdonk.js` (dinkdonk.mov data)

dinkdonk.mov has no public JSON API, so this module parses its server-rendered HTML (requests send
`HX-Request: true` and a descriptive user agent, 20 s timeout).

| Source page | Parser | Feed key |
|---|---|---|
| `/schedule` | `parseSchedule()` | `schedule: { tz, sessions: [{ start, end, events }] }` (times converted from the site's zone, default America/New_York) |
| `/api/page/ratings?page=1&order=endTime,DESC` | `parseRatingCards()` | `ratings` (newest) |
| same, `order=average,DESC` / `average,ASC` | `parseRatingCards()` | `best`, `worst` |
| `/api/page/polls` | `parsePollCards()` | `polls: [{ id, title, kind, by, winners: [{ label, poster, title }] }]` |
| `/api/page/history?page=1..8` (25 each) | `parseHistory()` | `history: [{ id, title, year, imdb, type, watchedAt, watchedTs, method, conductor, picker, ratingId, rating, polls, notes }]` |
| `/rate/<id>/results` | `parseRatingDetail()` | `details.ratings[id]` (poster, overview, runtime, genres, TMDB score, votes …) |
| `/poll/<id>/results` | `parsePollDetail()` | `details.polls[id]` (type, options, instant-runoff rounds, voters, endedAt) |

Feed (`GET /dd/data.json`): `{ version, fetchedAt, schedule, ratings, best, worst, polls, history, details, stale,
error }`.

**Caching** (`refresh()`, `data()`, lines 212-266):

- Stale-while-revalidate: answers from cache and refreshes in the background when older than 5 minutes. Refreshes
  happen only when a page asks (`cinema.js` every 2 minutes, `dinkdonk.html`).
- Detail pages: the newest 3 ratings and 2 polls are always re-read; the rest come from cache because finished
  polls don't change. Details no longer referenced are dropped.
- The last good feed is written to `cache/dinkdonk.json` (git-ignored, never served) and loaded at start if its
  `version` matches `CACHE_VERSION` (3; bump it when the feed's shape changes). A test server on another port writes
  `cache/dinkdonk-<port>.json` instead (15 Nov 2026), and `DINKDONK_CACHE` overrides the path (the hosted edition's
  data folder; `web/build.js` used to patch this in).
- `search()` (the `!watched` command, `/dd/search`): the same query asked again while its fetch is still running
  shares that fetch.
- `stale: true` when the data is older than 10 minutes; `error` holds the last refresh error. With no cache and the
  site unreachable (for example Cloudflare blocks during LaLiga matches in Spain), the route answers 502.
- `search(q)` (`/dd/search`): `{ q, more, entries }` from the history search, cached 10 minutes, at most 200 queries.

### Movie suggestions from chat (`movie-suggest.js`, 15 Nov 2026, in progress)

Chat suggests films (`!movie <title> [year]`, the tag name at the start of a message, IMDb links) while the owner has
suggestions open; the dinkdonk tab's userscript looks them up and adds approved ones to the poll builder. Routes
`/ms/state.json`, `/ms/cmd`, `/ms/work`, `/ms/lookup`, `/ms/added`; details, filters and status in
[movie-suggestions-plan.md](movie-suggestions-plan.md).

### Poll being built / open (`poll-draft.js`, 7 Nov 2026)

dinkdonk.mov lists a poll only once it has finished, and its vote page needs a DGG login. So the person building the
poll runs the userscript `userscripts/dinkdonk-poll-draft.user.js` (Tampermonkey/Violentmonkey). It reads the
builder form (`data-controller="create-poll"`; each movie is a hidden `options[]` input holding TMDB JSON) and
posts the list to this server whenever it changes. After "Create" it reports the new poll id (`/poll/<id>`), and
the results page reports it closed.

- One film = its title plus year (16 Nov 2026, Codex audit C5): Dune (1984) and Dune (2021) are two options, and each
  keeps its own added time; before, the second was dropped as a duplicate title. The lobby's poll screen matches its
  pop-in and the winner the same way (a winner named without "(year)" still matches by title).
- `POST /dd/draft`: JSON with header `X-DD-Draft: 1` (other pages can't send that without a preflight, which is
  never answered). Body `{ title, type, state: building|open|closed, pollId, options: [{ title, year, poster }] }`,
  or `{ clear: true }`. Leaving out `options` keeps the list already stored.
- `GET /dd/draft.json`: `{ draft, screen: { open, at } }`. `draft` is null or `{ pollId, title, type, by, state,
  options: [{ title, year, poster, addedAt }], results, startedAt, updatedAt, rev }`. `rev` goes up only on a real
  change; `addedAt` lets the lobby pop new movies in.
- `results` (once the poll has an id): `{ type, voters, endsAt, options: [{ title, year, poster, votes, pct }],
  winners: [{ label, title }] }`, from `dinkdonk.pollResults(id)` (the poll's public `/poll/<id>/results` page, read
  at most every 20 s while a lobby screen asks) and the winners from the finished-polls list. `endsAt` in the past or
  the poll among the finished ones turns the state `closed`; reading stops once the winners are known.
- `screen.open`: the lobby's roll-up poll screen, set by the panel command `{ cmd: 'pollscreen', on, page: 'lobby' }`
  (`/ctl/cmd` stores it before forwarding), so reloads and second viewers match.
- A new list starts when building begins again after a poll opened or closed. Untouched for 6 h = gone. Stored in
  `cache/poll-draft.json`; a server on another port uses `cache/poll-draft-<port>.json`, so tests can't overwrite it.
- Hosted edition (web/server.js): same module; each room key has its own poll and screen (`get(key)`, `getScreen(key)`).
  Posting is by room key (`POST /dd/draft?k=KEY`, header `X-DD-Draft: 1`). Each streamer installs their own script from
  their control panel (*Install your poll script* → `/dd/poll-script.user.js?k=KEY`: the userscript with `SERVER` and
  `ROOM_KEY` filled in, plus `@connect`, `@updateURL`). Locally the same link serves the script as it is (127.0.0.1, no key).

## LAN proxy (`lan-proxy.js`)

For watching the scenes on a phone or tablet in the same network. The server and relay stay on 127.0.0.1; the
proxy listens on the PC's first private IPv4 (or the address given) on port 18780.

| Request | Goes to |
|---|---|
| HTTP | `standby-server.js` (Host rewritten). If the phone leaves, the upstream request is closed too, so the server doesn't keep a dead screen. If the server restarts mid-stream, the phone's response ends so its EventSource reconnects. |
| WebSocket `/__dgg_chat_ws` | the chat relay, with the `Origin` header removed (the relay expects local pages) |
| other WebSocket | 403 without `--control`; with it, `standby-server.js` (which has no WebSocket handler) |

**View-only by default** (QA 5 Nov 2026). Without `--control` only GET and HEAD pass, and of `/ctl/*` only
`GET /ctl/events`; `/ms/*` other than `/ms/state.json` (the poll builder's work queue) and `/dd/search` (an outbound
fetch per query) are refused too. Everything else gets 403 "view-only proxy". Reason: the server's control routes
only refuse foreign `Origin`s, so through the proxy any device on the LAN or tailnet could otherwise post commands (a
fake chatter saying anything on stream, remove, reset). Since 15 Nov 2026 (audit) the check uses the path the server
routes on (`new URL(...).pathname`, so `/./ctl/room` or `/x/../ctl/room-state` no longer slip past), and only the
chat WebSocket passes (a plain GET sent as a WebSocket upgrade used to skip the check). `--control` passes everything,
for the control panel on your own phone (e.g. over Tailscale); see "Looked wrong" for a likely problem with that.

Phone URL (printed at start): `http://<lan>:18780/cinema-3d.html?room=aud&everyone=1&relay=<lan>:18780`. The `relay=` makes
the page's chat WebSocket go through the proxy. Each new device's first connection is logged.

## `shared/core.js` (`window.SB`)

Loaded first by every scene. Builds `window.SB` (line 571).

**URL options read here** (`cfg`, line 21): `relay` (default `127.0.0.1:18765`), `f` (DSA chat text size, default
4), `chat=dsa|native|off` (default `dsa`, `native` with demo), `chatbar=1`, `chatcrop` (default 40), `title`,
`sub`, `until=HH:MM`, `cmds=off`, `demo=1`.

**Stage**

| Member | Meaning |
|---|---|
| `SB.W`, `SB.H` | 1920, 1080: every page lays out a 1920x1080 stage |
| `SB.mountStage(el, { cover })` | positions `el` as the 1920x1080 stage and scales it to the window on every resize. Default: fit (letterbox, centred). `cover: true`: fill the window and crop the overflowing sides, centred (the lobby's `fit=cover` for a squarer OBS source). Emits `resize` with the scale. |
| `SB.view` | the part of the stage the window shows, `[x0, y0, x1, y1]` in stage px (smaller than the stage only in cover mode) |
| `SB.fitCanvas(canvas, w, h)` | sizes a canvas to the real pixels it covers (scale × devicePixelRatio) and keeps it so on resize; returns its 2D context |

**Chat events** (`SB.on(type, fn)`, `SB.emit(type, data)`; a throwing handler is logged and the others still run):

| Event | Data |
|---|---|
| `msg` | `{ nick, text, tokens, features, ts, onlyEmote, emotes, color, rainbow, sub }` (`ingestMessage()`, line 343) |
| `combo` / `comboEnd` | `{ emote, count, nick }` while different chatters post the same single emote / `{ emote, count }` when it ends (count ≥ 2) |
| `command` | `{ name, nick, args }` after a registered `!command` ran |
| `names` / `join` / `quit` | user counts / the raw JOIN or QUIT data |
| `modAction` | `{ kind: 'MUTE'\|'BAN', nick: <target>, by: <mod> }`, sent just before `purge` |
| `purge` | the muted or banned nick |
| `broadcast` | `{ text }` |
| `support` | `{ kind, nick, text }` for SUBSCRIPTION, GIFTSUB, MASSGIFT, DONATION |
| `status` | `connecting`, `live`, `offline` or `demo` (also `SB.status`) |
| `emotes` | the emote store, after each successful load or a late stylesheet |
| `resize` | the stage scale |

`color` / `rainbow` follow DGG's own name colours (`flairColor()`, line 267): the user's flair with the lowest
priority number wins, plain users are white, tier 5 is the moving rainbow. A built-in flair table is replaced by
`/dgg/flairs.json` when it loads.

**Emotes**

| Member | Meaning |
|---|---|
| `SB.emotes` | `{ names: Set, css: bool, sizes: Map }`. Names from `/dgg/emotes.json`; `css` once `/dgg/emotes.css` loaded. A failed list falls back to 35 built-in names (drawn as text) and is retried every 30 s (60 tries); a failed stylesheet likewise. |
| `SB.emoteSize(name)` | real per-frame size measured from the emote CSS (`{ w, h }`), or a text estimate without CSS |
| `SB.emoteGuessed(box)` | true for an `emoteEl` box made before the emote CSS (it has the estimate's shape) once the CSS is in. Both rooms make those again on 'emotes', so a page that loads slowly doesn't keep flat emotes |
| `SB.emoteEl(name, height)` | a `span.sb-emote` scaled to `height`, or a text pill without CSS. DGG's one-shot text glyph effects (`::before`/`::after`, e.g. 💤) are hidden (`textDeco()`). |
| `SB.emoteFacing(name)` | `left`, `right` or `front` from `emote-facing.json` |
| `SB.faceEmote(el, name, dirX)` | mirrors `el` so the emote looks toward `dirX` (> 0 right, < 0 left, 0 keeps it). `front` emotes are never mirrored. |

**Bubbles.** There is no bubble code in `core.js`. Each scene draws its own speech bubbles and uses
`SB.renderTokens()` for their text (auditorium: `say()` and `placeBubble()`).

**Text and tokens**

| Member | Meaning |
|---|---|
| `SB.tokenize(text)` | splits on whitespace into `{ t: 'emote', name, mods }` (a known emote name, optionally with lower-case `:modifiers`) or `{ t: 'text', v }`. URLs become 🔗. |
| `SB.renderTokens(el, tokens, emoteHeight, maxChars)` | appends text nodes and emotes (never `innerHTML`); an emote counts as 4 characters; cut with "…" |
| `SB.nickColor(nick)`, `SB.hashHue(s)` | a stable colour / hue from a string |

**Other**

| Member | Meaning |
|---|---|
| `SB.start()` | load emotes, flairs and facing, then connect to the relay (or start demo traffic) |
| `SB.command(names, cooldownMs, fn)` | register `!commands`: global cooldown per command, 8 s per user; off with `cmds=off` |
| `SB.mountChat(el, opts)` | the DSA chat iframe, a native list, or nothing (older drafts; not used by lobby or auditorium) |
| `SB.stats`, `SB.mpm()`, `SB.topEmotes(n)`, `SB.topWords(n)`, `SB.activeChatters(ms)`, `SB.topChatters(n, ms)` | chat statistics |
| `SB.timerText()`, `SB.clockText()` | "away for" or `until=` countdown; local clock |
| `SB.rand(a, b)`, `SB.pick(arr)` | helpers |
| `SB.say(nick, text, features)` | console testing: feeds a fake `MSG` frame |
| `SB.cfg` | the parsed URL options |

## `shared/cinema.js` (`window.Cinema`)

Loaded after `core.js` by the lobby, the auditorium and the older `cinema-*` / `hall-*` pages. (Its header comment
still says it is for `cinema-*.html` only.)

**Mention filter (who walks in)** (lines 34-38):

| URL | Who walks in |
|---|---|
| (default) | chatters whose message mentions `arealhumanbean` (with or without `@`, case-insensitive, as a whole word), plus that user's own messages |
| `tag=<nick>` | the same for another nick |
| `everyone=1` | every chatter |
| `demo=1` | everyone, unless `tag=` is given |

`Cinema.tag` is the nick in force, or `null` for everyone. The filter only decides walk-ins: pages can still listen
to `SB.on('msg')` for everyone (the auditorium does, for moderators, dozing and phones).

**Which emote a walker wears** (message handler, line 144): the first emote in this message that works as a body,
else the last such emote this chatter used, else `Cinema.defaultEmote(nick)`. "Works as a body" excludes
`AVATAR_BLOCK` (`JARVIS`) and square "picture" emotes: `findBoxyEmotes()` loads every emote image through
`/dgg/emote-img` and marks one boxy when more than 80% of its border pixels are opaque. Until that check finishes,
every emote is allowed.

| Member | Meaning |
|---|---|
| `Cinema.onWalkIn(fn)` | `fn({ nick, emote, tokens, text, color, rainbow, sub, ts, roomIndex, detour, features })` for each walk-in. `roomIndex` 0-4 (regulars mostly keep theirs), `detour` `null`, `'popcorn'` (12%) or `'bathroom'` (5%). |
| `Cinema.defaultEmote(nick)` | a stable emote for a nick from a pool of common emotes that exist on DGG (minus boxy ones). No Yee emote is ever in that pool, and a room walker's other emotes are used only if they aren't Yee (15 Nov 2026, audit F6): the room seats the front row by the chatter's own emote, so a Yee look must mean a Yee seat. FeelsOkayMan took YEE's place in the list, so everyone else kept their look. |
| `Cinema.onRooms(fn)` | `fn(rooms, data)` now and after every feed refresh (`/dd/data.json`, every 2 minutes). `rooms`: the last five films shown, `{ title, year, poster, rating, votes, watchedTs, conductor, method }`, padded with placeholders. `data`: the raw feed. |
| `Cinema.onCombo(fn)`, `Cinema.onPurge(fn)` | shortcuts for `SB.on('combo')` / `SB.on('purge')` |
| `Cinema.showtimes(data)` | upcoming sessions `[{ start, end, live }]` |
| `Cinema.rooms`, `Cinema.data` | current rooms and feed |
| `Cinema.green` | `'off'` (`green=off`), the `green=` hex colour, or `#00ff00` |
| `Cinema.timeLocal(ts)`, `Cinema.dayShort(ts)` | formatting helpers |

## `shared/live.js`

With `?live=1`: every 1.5 s fetches the page itself plus `shared/core.js`, `shared/cinema.js` and
`shared/base.css`, and reloads when one changed. A change must be seen twice in a row (a file caught half-written),
and error answers from a restarting server don't count (QA 5 Nov 2026). Does nothing without `live=1`.

## `shared/base.css`

`html, body` fill the window, black, no scrollbars; `#stage` absolute. Emote classes: `.emote` (DGG's CSS sets image
and size), `.sb-emote` (scaled box), `.sb-nob` / `.sb-noa` (hide glyph effects), `.sb-emote-text` (text pill).
Chat panel: `.sb-chat`, `.sb-chat-frame`, `.sb-chat-note`, `.sb-chat-list`, `.sb-chat-line`, `.sb-chat-nick`.
`.sb-cmds` for command legends.

## `shared/emote-facing.json`

A flat JSON object: DGG emote name → `"left"`, `"right"` or `"front"`, the way the emote looks in its original
image.

```json
{ "Abathur": "right", "AbaW": "front", "ALO": "left" }
```

On 5 Nov 2026: 326 entries (148 front, 111 right, 67 left). Names are case-sensitive and must match DGG's emote
prefix. Missing names count as `front` and are never mirrored. Pages mirror an emote so it faces the way it walks
(`SB.faceEmote`). The labels were made from contact sheets with `tools/emote-sheet.html`, which is in the
git-ignored `tools/` folder (local only). To label a new emote, add its line by hand.

## Shared room (`shared/room.js`, 7 Nov 2026)

One persistent lobby and auditorium per room, kept on the server (plan: [web/PLAN-shared-rooms.md](../web/PLAN-shared-rooms.md)).
`standby-server.js` has one room (state in `cache/room-state.json`, `room-state-<port>.json` for test ports;
`STANDBY_ROOM=0` turns it off; it reads chat from the relay itself, `DGG_RELAY`). `web/server.js` has one per
invite key (`DATA/room-state/<key>.json`).

- The server decides who walks in (tag / everyone, set by the panel or else the screens' links), the lobby's crowd
  rules and caps, each chatter's room, detour and seed, auditorium seats and the queue, and the director's follows.
  It keeps going with no screen open. After 6 hours with no lobby or auditorium screen (25 Dec 2026, local and hosted) it starts over and takes
  nobody from chat until a screen opens again; hours with the server off count too. Local: `seen` and `asleep` in the room file. Hosted:
  `DATA/room-idle.json`. `asleep` shows in `/ctl/room-state` and the admin room list; `IDLE_RESET_MS` for tests.
- **Start over** (`startOver` in `shared/room.js`, the panel's **Reset all** = `{cmd:'resetAll'}`): cataclysm repaired (or gone, if nobody watches), both rosters,
  the queue and who left forgotten, show back to Seating, poll screen up, and the settings that change the scene (`SCENE` in `shared/settings.js`: weather, mist,
  filters, City view, marquee text) back to normal. Preferences stay. The screens then get `START_OVER`'s commands. A new thing that changes a scene for good belongs in one of these lists.
- Pages opt in with `window.DD_ROOM_PAGE = 'lobby' | 'auditorium'` before `shared/core.js` (`?room=0` turns it off).
  `shared/cinema.js` then feeds `Cinema.onWalkIn` from `GET /ctl/room` (server-sent events) and passes the other
  events to `Cinema.onRoom`: `snapshot`, `seat`, `remove`, `follow`, `lead`, `clear`. Unreachable for 10 s: the page
  decides walk-ins itself again.
- `/ctl/cmd` commands are applied to the room, then forwarded to the screens as before. Room-only commands: `who`
  (`value` tag|everyone, `nick`), `kicked` (the leading auditorium screen's usher kick or a dozer going home), `swept` (`screen`: the leading auditorium screen's crew has finished; the litter clock starts again at the next 60% full house).
  `reset` with `page: 'lobby'` clears the lobby.
- **A rush** (`rush()` in `shared/room.js`, 22 Dec 2026): when a local screen sends people away (`/ctl/room-depart`) or says so itself
  (`POST /ctl/room-rush`, both only from this PC's own pages), those people run out of both rooms and nobody new comes in until
  10 s after the last call. People who were still walking in turn round. Whoever writes meanwhile comes in afterwards, one a second.
  The hosted edition has neither route.
- `GET /ctl/room-state`: the room's counts for the panel. The leading screen (the OBS one, else the oldest) reports
  places and the pre-show state through its `/ctl/state` posts (its id is `Cinema.room.id`).
- The experimental auditorium roster advertises `reentryPasses`. The panel sends `reentryPass` with the chatter's
  name, the exact seat ID, and an explicit Boolean `away`. The room stores `steppedOut` on that roster entry and
  sends every auditorium the accepted change. A restored room still holds the assigned seat. House out, removal
  and reset release the reservation through their usual roster cleanup.
- **One place: screen door 1 leads into the auditorium** (owner, 21 Dec 2026, option C). A new chatter who gets an
  auditorium seat while a lobby screen is open is held (`hold` on the auditorium entry, the latest release time) and
  walks the lobby to screen door 1 (`roomIndex` 0, `hall` on the lobby entry). Everyone else in the lobby takes screen
  2 or 3 (`roomIndex` 1, 2 or 4). The lobby's `left` command carries `door` (the screen door they went in by, 0 =
  gone another way). `door: 1` (or no `door`, from an older page) lets the held entry in with a normal `walk`
  event, so the auditorium page starts them down the corridor. `door: 0` (home on the bus, run over) takes the seat
  back. The room's one-second timer also lets a held entry in when its lobby walker is gone another way (cap, panel,
  Clear lobby), when no lobby screen is open, or after 8 min (`HALL_HOLD_MS`). Lines a held chatter says wait with
  them. `shared/cinema.js` drops held entries from auditorium snapshots and walks. `/ctl/room-state` counts them as
  `incoming`; they hold their seat, so `seated` includes them.

## Looked wrong or inconsistent (5 Nov 2026)

- **`lan-proxy.js --control` likely can't send commands.** The HTTP proxy passes the phone's `Origin` header
  (`http://<lan>:18780`) through, and the server refuses POSTs from any Origin other than 127.0.0.1/localhost on its
  own port. Browsers send `Origin` on same-origin POSTs, so `POST /ctl/cmd` from the panel on a phone would get 403.
  Not tested.
- **Node version.** `obs-bridge.js` calls the global `WebSocket`, which Node only has by default from version 22. On
  Node 18 or 20 (README says "Node 18+") it logs "OBS: WebSocket is not defined" every 3 s and never connects.
- `AGENTS.md` lists "bubbles" under `core.js`; bubbles are drawn by each scene.
- `lan-proxy.js` routes "anything else (e.g. live reload)" WebSockets to the server, but the server has no WebSocket
  handler and `live.js` polls over HTTP. (15 Nov 2026: refused without `--control`.)
- `README.txt` says dinkdonk.js makes "about 15 requests every 5 minutes"; the code makes 13 list requests plus at
  least 5 detail requests (3 ratings, 2 polls) per refresh, more for new items.
- `cinema.js`'s header describes it as shared logic for `cinema-*.html` only; the lobby and auditorium use it too.
- `green=off` means "no green" in `cinema.js`, but the auditorium paints its screen `#00ff00` for it.
- The server's control routes accept requests with no `Origin` header at all (curl, scripts on this PC). Fine while
  it is bound to 127.0.0.1; it matters only through the LAN proxy with `--control`.
