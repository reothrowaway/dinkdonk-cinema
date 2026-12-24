- 7 Nov 2026 (Claude): fly-through blockout tested on 18771 with real chat (53 lobby + 118 seated). Frame 1 and the
  last frame match the lobby/auditorium page projections to <0.1 px. Depth hides cards correctly behind counters,
  queue ropes and seat backs. Player: far-to-near sort, cards fade within ~1.25 units of the lens, people within
  1.4 units of the camera's ground track step aside over the 2 s before it passes (start exactly at their lobby spot).
  Open: glass is in the depth pass (first hit), so everyone inside the lobby seen through the front windows, and the
  cashiers behind the ticket glass, are hidden (speckled by rain on glass). Fix = a depth-only pass without glass/rain.
  QA stills: fly/transition/qa/. Note: the in-app browser only renders while screenshotting when its pane is hidden.

## 19 Dec 2026: emote text overlay for OBS (Claude)
Owner asked for an OBS text source that works like DGG chat input: emote suggestions as you type, Tab to complete,
emotes drawn as emotes. Built as two pages, no server or cinema change (owner was live): `emote-text-dock.html`
(OBS custom browser dock: suggestions, Tab/Shift+Tab cycles, recent emotes first, live preview, Clear) and
`emote-text.html` (transparent browser source; URL options size, color, font, weight, align, stroke, shadow, escale,
bg, ch). Shared renderer `emote-text.js` uses DGG's emotes.css (sprite animations, combos; size by CSS zoom).
Text travels over `/ctl/cmd` with its own screen id (`emotetext-<ch>`), so lobby/auditorium screens never get it;
a reloaded source asks the dock for the text again. Checked on 18771 (typing, Tab, reload, no console errors).
Not in the hosted edition or the zip (a local OBS tool for the owner).

## 19 Dec 2026: 3D poll posters, emote atlas hook (Claude)
- Poll screen posters fell back to title cards on stream (owner). Cause: TMDB's poster CDN sends
  Access-Control-Allow-Origin only to requests with an Origin header and does not Vary on Origin. The page shows the
  same poster as a CSS background first (no Origin), so the cached copy has no CORS header and the poll canvas's
  crossOrigin load is blocked. Fix: `shared/three-poll.js` loads posters with `?cors=1`, its own cache entry. Confirmed
  in Chrome from 127.0.0.1:18770 (CSS then crossOrigin on the same URL = blocked; with `?cors=1` = loads). Backup
  backups/2026-12-19-poll-posters/. Shipped: ddacebf9.
- `shared/gl-emotes.js`: optional `atlas.onPaint(info, frame, rgba, rowWidth, x, y, premultiplied)` hook that sees each
  cell's pixels as they upload. Off unless a page sets it, so the rooms are unchanged. 7d9769d1. Backup
  backups/2026-12-19-fps-hitch-bubbles/shared/.
- Both shipped everywhere the same day: hosted deployed twice (all 15,236 files match ../dist/web by SHA-256 each
  time); zip rebuilt (2,098 MB) and smoke-tested on 18776 with a test relay on 18772 (the owner's services were off):
  41-46 in the lobby, 111-118 seated, no requests for local files.

## 19 Dec 2026: DGG Emote Text as a native OBS plugin (Claude)
Owner wanted it built into OBS, not a browser source; picked the hybrid: a native source "DGG Emote Text" plus a
native Qt dock with DGG-style Tab completion, drawing through a private (hidden) obs-browser source that loads
`obs-plugin/data/emote-text.html` with DGG's emotes.css injected (exact DGG animations and combos). Text and look go
to the page with obs-browser's `javascript_event` proc (on change and once a second). Emote list straight from
r2cdn.destiny.gg with WinHTTP (OBS ships Qt Network without a TLS plugin). Sources in `obs-plugin/`; builds inside
obsproject/obs-plugintemplate (see obs-plugin/README.md). VS 2022 Build Tools (C++, SDK 26100, CMake) installed on C:
with the owner's OK. Tested in a COPY of the portable QA OBS (32.2.2, websocket 4477, CDP 18779): source draws text +
emotes, live look change, dock registered in the window layout. Dock Tab completion not driven (no UI automation).
Found: a relative obs_module_file() path made obs-browser load http://absolute/data/... (fixed with an absolute path).
Open: switching scene collections in the QA OBS crashed obs-shaderfilter (graphics thread, not this plugin); the dead
process (PID 9220) still lingers and holds the QA OBS's CEF cache (next QA OBS start logs "CEF failed to initialize.
Exit code: 21") and a copy of dgg-emote-text.dll in obs-portable/obs-plugins/64bit (delete it after a reboot).
I removed two stale crash markers from obs-portable/config/obs-studio/.sentinel to get past the safe-mode prompt.

## 24 Dec 2026: hosted server updates (Claude)
Owner asked for server housekeeping and security patches. On the hosted server: Caddy 2.11.9 from Caddy's own package
source (was Ubuntu's 2.6.2; updates by itself), Node.js 22.24.0 from NodeSource (was Ubuntu's 22.22.1), all pending
Ubuntu updates, two reboots. In the repo: `web/` uses ws 8.23.4 (8.18.3 had known memory flaws), 79d35030; the 8 tests in
`web/test` pass; hosted cinema deployed. Not rebuilt: the zip, whose chat relay still has ws 8.18.3 (local only).
Open: `web/deploy/setup-server.sh` still installs Ubuntu's older Caddy and Node on a new server.
