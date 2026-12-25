# DinkDonk Cinema, hosted edition

One `cinema-3d.html` browser source shows both rooms and the flight. Anyone can create their own cinema on the start page
and gets a private link for it.
The 2D pages were deleted on 20 Dec 2026. Git history before that change keeps the originals.

Live at `https://2-29-56-208.sslip.io/` since 5 Nov 2026 (Hetzner server `dinkdonk-cinema`, Helsinki).

## For streamers

Open `https://2-29-56-208.sslip.io/`, type a name and click **Create my cinema**. The link you get is the key to your
cinema: save it, never share it, and don't show it or the setup page on stream. If it gets out, delete the cinema at the
bottom of its setup page and create a new one. Then:

1. In OBS: **Tools › WebSocket Server Settings** › tick **Enable WebSocket server**. Click **Show Connect Info**
   for the password.
2. For the film on the cinema screen, install
   [obs-shaderfilter](https://github.com/exeldro/obs-shaderfilter/releases) and restart OBS.
3. Open your private link in Chrome/Edge **on the PC that runs OBS**. Enter the OBS password, click **Connect**, and
   allow "local network access" if the browser asks.
4. Choose a test pattern or add the film yourself, choose who walks in, and click **Create scenes in OBS**.
   Setup switches to *DinkDonk Cinema 3D*. Put your film in *Film screen (src)* and *Film fullscreen*.
5. Show *DinkDonk Cinema*. The **control panel** link on the setup page or Alt+C runs the camera,
   automatic director and the auditorium phases (seating › lights down › film › lights up). It works on a phone too.
6. **OBS 33 and newer:** keep the control panel open in the browser on the OBS PC while playing the film. Its top line
   should say "OBS connected · server connected". (Newer OBS doesn't let websites inside OBS reach OBS itself, so the
   panel passes the screen position on. OBS 32 and older don't need this.)

The 3D world needs WebGL2. Automatic film placement requires OBS and the plugin.

The browser pages draw their own cinema filters. Filters are off by default; tick Change automatically in a room's card to rotate through the 12 filters every 30 seconds. Choose a room in the control panel to select a filter, show its original picture, or set the automatic interval from 5 to 600 seconds. Setup can start both rooms on the original picture.

To open filter controls inside a scene, press **Shift+F** in its OBS **Interact** window or add `filtercontrols=1` to an operator view. Under **Timed events** on either room’s card, **Auto** starts on. To request a single performance, select its name and click **Run event**, even with Auto off. The director waits for eligible guests and the appropriate phase. Manually requesting PEPE vs. YEE or Quickdraw fills missing emote roles with active chatters. Automatic matchups use their original emotes. The auditorium selects Laser Choir, Aisle vendor or Popcorn run when eligible.

## How it works

| Piece | Where |
|---|---|
| Pages and art | `site/` on the server; the build copies only what the world loads (`package/art.js`) |
| Destiny.gg chat | one upstream connection on the server, shared with every open screen (`/__dgg_chat_ws`) |
| Emotes, dinkdonk.mov data | fetched once on the server and cached (`/dgg/*`, `/dd/*`) |
| Control panel | per room (`/ctl/*?k=KEY`): each streamer drives only their own screens |
| Idle rooms | a room with no lobby or auditorium screen open for 6 hours starts over like Reset all (a cataclysm, weather and filters included) and takes nobody from chat until a screen opens again; shorter gaps keep the crowd. Saved in `DATA/room-idle.json`, so a restart keeps a sleeping room asleep. `asleep` shows in `/ctl/room-state` and the admin room list; `IDLE_RESET_MS` changes the 6 hours (tests) |
| Scene settings | the panel's "Scene settings" card (bubble look, rain, mist, janitor, crowd, doze, …; `shared/settings.js`, copied next to `server.js` by the build): per room, saved in `DATA/settings/<key>.json`, sent to the room's screens on connect and on every change; the screens' URL options stay the defaults. Revoking a room deletes them |
| Film on the screen | `web/shim.js`, injected into the pages, answers the auditorium's bridge calls itself: it talks to OBS directly (`ws://127.0.0.1:4455`, password in the URL's `#fragment`, which never leaves the PC) or, if OBS blocks that, relays the corners through the server to the control panel (`/__bridge`) |
| Screen shots T1/T2/T3 | `shared/three-shots.js` follows the Christmas camera tracks. T1 cuts to *Film fullscreen*. T2 returns to the world over the audience. The film sits below the transparent aperture. |
| Travel | The camera flies between rooms or switches instantly within one source. The panel targets a single world ID. |
| Legacy links | Both servers redirect root, index, lobby and Roxy to the world. Auditorium links set `room=aud`. The browser retains OBS fragments. The world fetches its keyed, script-free auditorium template through the shim. |
| Room keys | `/var/lib/dinkdonk-cinema/rooms.json` on the server, made on the start page or on `/admin.html` |
| Rooms people make themselves | `web/start.html` and `/api/self*` in `server.js`: at most 2 per address at a time (an IPv6 /64 counts as one), 4 new ones a day, 300 in all (`SELF_PER_IP`, `SELF_PER_DAY`, `SELF_MAX`). The address is stored only as a keyed hash. A room whose screens never opened is removed after 7 days; a used one stays. 300 rooms with live chat take about 1% of a CPU core. The address comes from the `X-Forwarded-For` that Caddy writes: with another proxy or CDN in front, set Caddy's `trusted_proxies` first, or everybody counts as one address |
| DinkDonk poll screen | each room has its own poll (`/dd/draft.json?k=`, `poll-draft.js`, saved in `DATA/poll-draft.json`) and its own roll-up screen. The streamer installs their poll script from their control panel (*Install your poll script*: `/dd/poll-script.user.js?k=KEY`, the userscript with this server and their room key filled in), and it posts the poll they build on dinkdonk.mov to `/dd/draft?k=KEY`, so it only changes their room. Votes and results come from dinkdonk.mov, read by the server every 20 s per open poll |

The pages themselves are the same files as the local version: `web/build.js` copies them unchanged (two small text
patches, checked at build time) and the server adds the shim.

## Admin

- **Rooms:** `https://2-29-56-208.sslip.io/admin.html`, with the admin token. It lists every room with its last use.
  *Create invite link* gives a `setup.html?k=…` link for one streamer, outside the limits above; *Revoke* stops a room
  (its screens go quiet straight away). The checkbox at the top switches *Create my cinema* off and on for everybody.
- **Admin token:** printed once by the first deploy; also in `/etc/dinkdonk-cinema.env` on the server.
- **Logs:** `ssh root@2.29.56.208 journalctl -u dinkdonk-cinema -f`
- **Health:** `https://2-29-56-208.sslip.io/healthz`

## Deploy

From Git Bash in this repo (needs SSH access to the server, see below):

```bash
bash web/deploy/deploy.sh
```

It builds `../dist/web`, uploads it (about 885 MB since the moody lobby, 18 Nov 2026; all of it each time), and switches the server over to it; the
previous version stays in `/opt/dinkdonk-cinema/previous`. The first run also sets the server up
(`deploy/setup-server.sh`): Node, Caddy with a Let's Encrypt certificate, a firewall (SSH, HTTP, HTTPS only),
key-only SSH, automatic security updates, a `dinkdonk` system user and the systemd service.

**Own domain:** sslip.io is a free name service that turns the IP address in the name into that address. To add a real
domain, point its A record at 2.29.56.208, then `bash web/deploy/add-domain.sh cinema.example.com`. The sslip.io address
keeps working, so nobody has to change their OBS. Don't use `FORCE_SETUP=1` for this: it writes a new Caddyfile and would
take the clubs on the same server offline.

### Server access (one time)

The deploy script uses its own key, `~/.ssh/dinkdonk_cinema_v2_ed25519`, made only for this server. Its public half
has to be in root's `~/.ssh/authorized_keys` on the server once (or the server created or rebuilt with it):

```
ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIDEoLNTutyRUV01mG0H4/L2IyTBBhkBLbkd3lxlQHMAu dinkdonk-cinema
```

## Local test

```bash
node web/build.js
cd ../dist/web && PORT=18772 ADMIN_TOKEN=local-test-token-0123456789abcdef node server.js
```

Then create a room on `http://127.0.0.1:18772/admin.html` and open its setup link.
