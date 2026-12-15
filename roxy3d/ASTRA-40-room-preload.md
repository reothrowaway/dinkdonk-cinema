# Astra job 40: preload and loading screen for the lobby and the auditorium (15 Dec 2026)

Owner, 15 Dec 2026, right after the WebGL lobby went live: "next you should also introduce something to preload the
lobby and auditorium, like we have on the anything else club that pre loads at start".

Branch `experimental/room-preload`, worktree `standby-preload` (from main 3d85f9da, the GL lobby live). New Codex
session: read `AGENTS.md`, the newest entries of `roxy3d/PROGRESS.md`, `roxy3d/NOTES-39-uncapped-stalls.md` and this
brief. "Lobby and auditorium" means both rooms.

## Why

- The live lobby is now the WebGL room. A fresh lobby source shows the HTML stand-in for about 5 s (in a foreground
  page) before the GL room takes over. The props (tree, nutcracker, counters) are missing during that time, then pop
  in. Before Claude's fix today it was a screen of white placeholder boxes. A background browser tab never starts the
  GL room until focused.
- Job 38/39: GL ready time 9.5-11.4 s vs 7.2 s for HTML; the first seconds after load and the first fly-through and
  return cut are where the stalls and skips cluster.
- The club's answer is a loading screen that covers the half-built room until it is truly ready:
  `../mrmouton/club/loading.js` (read it; used by `../mrmouton/club/3d-test.html`). A centered card in the 1920x1080
  stage, the club's neon title, a segmented neon bar with the real percentage, a line naming what actually loads
  right now (from the browser's resource timing), the club's pixel sheep hopping along the bar, a fade-out when the page
  says ready, and "not ready after 2 min: reload" if it never gets there. `?loadingdemo=<0-100>` holds it for
  screenshots.

## What to build

1. **A loading card for each room**, in a new shared file (for example `shared/room-loading.js`), hooked into
   `lobby.html`, `auditorium.html` and their QA copies. It covers the room until it is ready for real:
   - lobby: art decoded, the GL room started (`#stage.gl-lobby2`, `__glLobby2.stats().ready` / first GL frame drawn)
     or, on the HTML fallback (`?glroom=0`, WebGL2 refused), the HTML room built; the crowd's first frame drawn;
   - auditorium: art and seats ready, its WebGL room drawn, the screen set up.
   It reads real progress (resource timing and the pages' own ready points), names what loads, fades out, and says
   "not ready after 2 min: reload" if stuck. `?loadingdemo=` for screenshots, `?loading=0` to turn it off.
   **Look**: DinkDonk Cinema's own, not the club's: the live rooms' magenta/cyan neon and the "DINK DONK CINEMAS"
   marquee (Christmas touches while the rooms' XMAS is on, plain after), something small and alive instead of the
   sheep (research it: a DGG emote walker in a Santa hat, a popcorn bucket, a film reel...; real DGG emotes, nothing
   older than a year, no private people). Design workflow from AGENTS.md: research online first (Google Images of the
   owner's words "loading screen", "preload", late-90s cinema and arcade loading/attract screens, the club card), one
   ImageGen draft of the card framed in the 1920x1080 stage, then build it in HTML/CSS/canvas. Claude gets an
   independent Opus review of the draft against the built card. No Blender needed.
2. **Preload the other room.** Once a room is ready and settled, warm the browser cache, at low priority and one file
   at a time, with what a cut or flight to the other room needs first: from the lobby the fly-through video and camera
   table, the auditorium's art pack and the T1/T2/T3 shot videos; from the auditorium the lobby's art and depth maps
   for the return cut. Cache only (no decoding into GPU memory: the 6 GB card peaked at 5.5-5.8 GB under the owner's
   load). Pause while the camera zooms, during flights and transitions. Both OBS browser sources share one CEF cache, so
   this should help the first flight and first return cut after a fresh start. Measure it, don't assume it.
3. Check the hosted edition (`web/`, the room's `?k=` and `/ctl` paths) and the zip (`package/art.js`,
   `package/build.js`) pick up the new file and still work. Don't deploy and don't build the release zip; a scratch
   `--out` under `cache/` is fine.

## Keep

- Full render resolution, the GL lobby and its fallbacks, events, director, transitions, cinema filters, real-chat
  behavior. The card sits inside the stage so it scales with it in OBS.
- Don't edit existing shared files (`shared/core.js`, `cinema.js`, `transition*.js`, `live.js`, `gl-lobby*.js`),
  `control*.html`, `standby-server.js`, `obs-bridge.js` or `web/server.js`. If a hook there is unavoidable, stop and
  report what and why. Page edits go in all four pages on this branch, QA copies first.

## Checks

- Real chat only (`?everyone=1`). Your ports 18780-18789. Art folders that git ignores (for example `roxy3d/qa11`):
  link them into the worktree as in jobs 33-39 and remove the links at the end.
- Portable QA OBS (`../standby/roxy3d/qa-night/obs-portable`, his collection copy): record a fresh load of each room at
  30 fps with real chat, card to settled room, and give the two videos (short, H.264, under `roxy3d/NOTES-40-evidence/`
  only if small, otherwise list the local path). Second reviewer note: Claude has the recordings reviewed.
- Measure at 30, 60 and uncapped in the portable OBS: (a) frame timing while the preload runs vs a run with
  `?preload=0`, settled room; (b) first fly-through and first return cut after a fresh start, with and without preload:
  OBS render/encoder skips, worst gaps; (c) time from source load to room ready, card vs no card. A few runs each, ABBA.
- No Blender on the GPU during timing (`nvidia-smi`). Keep C: above 10 GB. WORKING-ON lines in both
  `standby-preload/WORKING-ON.md` and `standby/WORKING-ON.md`, removed at the end. Stop your processes by exact PID.
- The owner's installed OBS and VLC are not needed for this job; use the portable OBS.
- Codex weekly usage: stop at a clean point at 90 %.

## Deliverable

- Commits on `experimental/room-preload`, pushed. Nothing to main, live, hosted or the zip (Claude ships it).
- `roxy3d/NOTES-40-room-preload.md`: research links, the ImageGen draft and a screenshot of the built card in each
  room, how ready is detected per room, what is preloaded and when, the measurements (tables), the videos, what is
  open. A `roxy3d/PROGRESS.md` entry (append only).

End with `STATUS — DONE`, `STATUS — PARTIAL (reason)` or `STATUS — BLOCKED (reason)`.
