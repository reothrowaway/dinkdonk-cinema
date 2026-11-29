# Astra job 06: the film must never leave the auditorium screen (29 Nov 2026)

Read `AGENTS.md`, the newest entries of `roxy3d/PROGRESS.md` and `docs/auditorium.md` first. Branch
`fix/screen-sync-29nov`, worktree `../standby-screensync` (from main 2fffa2aa). Code job, no art.

## The problem (owner, 29 Nov 2026)

"When the auditorium starts lagging and there is a transition with the cinema screen, the cinema screen goes out of
the borders: it lags that sync between the film screen and the actual scene."

Evidence: the owner's OBS recording `C:\Users\maxsp\Videos\2026-11-29 16-18-10.mp4` (1920x1080, 60 fps). From 0:24 to
0:36 the Film shot pushes slowly onto the screen (`director.screenAt`, the 3.5 s spring in auditorium.html's camera
step). At 0:31.5 the film's left and top edges stick out past the screen and its glow. Decode frames with ffmpeg
(`C:\Users\maxsp\.stacher\ffmpeg.exe`); don't open the video in a player (AGENTS rule 9).

Mechanism, as Claude reads the code (check it): outside the T1/T2/T3 shots the bridge keeps "Film screen (src)" ON TOP of
the auditorium browser source and moves it with `SetSceneItemTransform` from the corner quad the page sends every camera
step (`sendScreen()` in auditorium.html, `obs-bridge.js`). OBS applies the new transform on its next frame, but the
page's own picture of that camera position reaches OBS one to several frames later, more when the page lags (full house,
lights fading, 2560x1440 in OBS at 30 fps). So the film leads the room and leaves the screen. The shots
(`shared/aud-shots.js`) already avoid this for most of their length: the film sits UNDER the keyed page (OBS colour key on
exact #00ff00), so the page's own green polygon decides where the film shows.

## What to change

The film shows only inside the page's own screen polygon, whatever the page's frame timing: a late page may shift the
picture inside the screen a little, never past the screen's edges. Claude's suggested approach (choose a better one if you
find it, and say why):

- Keyed setup (the owner's collection "Moobies 1440p transitions": `Browser 3` has a Color Key on #00ff00): put the film
  under the page whenever the film is on the screen (all camera moves, the Film push, follows, wide), not only during the
  shots. The page fills the screen polygon with exact #00ff00 and sends a quad with a small bleed margin (so the 1 px
  half-green line along the bottom edge from QA 15 Nov, see the comment in `screenFill()`, cannot come back).
- Nothing semi-transparent may cover the green, or the key leaves a green tint: the screen glow/bloom, projector beam,
  dust, bubbles, names, door/house effects and the in-page cinema filters (`shared/page-look.js`, which already knows a
  keyed film cutout). Clip them out of the screen polygon or keep them exact, as the shots do. Heads and seat backs that
  really stand in front of the screen stay opaque in front of the film.
- Unkeyed setups (no colour key): keep today's behaviour.
- The T1/T2/T3 shots, the fullscreen film cut, the fly-through and the lobby keep working exactly as now.

Do it in the QA copies first (`auditorium-qa.html`, `shared/aud-shots-qa.js`, `obs-bridge-qa.js`), check it, then port the
same change to `auditorium.html`, `shared/aud-shots.js`, `obs-bridge.js` on this branch. Shared files are live once
saved in the main checkout, so edit only inside your worktree.

## Checks

- Induce lag on purpose with a test-only switch (for example `?lagtest=<ms>` that burns that much main-thread time per
  frame), so the page runs at 10-15 fps.
- In a portable OBS of your own: copy `roxy3d/qa-night/obs-portable` to a folder of yours and give it its own
  obs-websocket port (4467) and DevTools port (9334); Claude uses the original (4466/9333) for performance timing today.
  Set up a keyed auditorium source over a film source like the owner's (`roxy3d/qa-night/tools/obsfilm.mjs`,
  `obs-shots-setup.mjs`, `fakebridge.mjs` may help) and a QA bridge on one of your ports.
- Record (OBS recording, decoded frames, never a player) a slow Film push, a follow and a wide cut with the lag switch on,
  and T1 and T3. Show: before (film escapes the screen) and after (it never does), and no green fringe or tint anywhere.
- Real chat only (`?everyone=1`); the owner's relay may be off: start your own relay from
  `../dist/DinkDonk-Cinema/chat-relay` with `DGG_OBS_PORT` on one of your ports and pass `relay=127.0.0.1:<port>`.
  Never `?demo=1`. Your ports: 18780-18789. Never touch 18770, 18765, 18790, 4466, 9333.
- The worktree lacks the art that git ignores (`roxy3d/qa11/`, `roxy3d/aud101/`, packs). Link those folders from the main
  checkout with directory junctions (read-only use), don't copy or change them.
- One GPU: before an OBS run add a line to `../standby/WORKING-ON.md` ("Astra: OBS check, GPU busy, since HH:MM") and
  remove it after. Stop your servers, relay, OBS and browsers by exact PID when done.

## Deliverable

Commits on `fix/screen-sync-29nov` only (no merge, push, deploy or zip). `roxy3d/NOTES-A06-screen-sync.md`: the cause you
confirmed, what changed per file, the before/after frames (paths), what you checked and what is open. A PROGRESS.md entry
on the branch. Write only inside your worktree (and the WORKING-ON line). End with:
`STATUS: done | <commit>` or `STATUS: blocked | <reason>`.
