# Astra job 93: build the living windows as drafted (20 Dec 2026)

Owner, 20 Dec 2026, on your job 92 draft (`roxy3d/three/p92a/08-living-windows.png`): **"Build as drafted"**
(queue item 100). Same worktree `../standby-astra92`, now fast-forwarded to main `0aea3924` (it includes Claude's
fixes from today: wide emotes, the marquee ghost in `shared/three-post.js` / `three-model.js` / `three-crowd.js`,
golden glorp, shot bubbles). **No commits**; Claude reviews, commits and ships.

## Build

Follow your own plan in `roxy3d/NOTES-92-standee-and-windows.md` ("Build after selection") and the draft:

- Every neighbour building gets window life, spread out, never all at once, never a short loop: lights switching on
  and off that stay changed for minutes, a flickering bulb, TV glow changing colour, a silhouette walking past
  behind a curtain, a curtain moving, a cat on a sill, a smoker at a window with a glowing ember, a party window with
  coloured lights. The storefront and distant-block ideas in your pane table are welcome where they read at stream
  size; tiny panes get light only.
- Sprites and their light are made the design-workflow way: model or paint them in Blender to match the lobby's look
  (snowy Christmas night, the camera's projection), render them into one small atlas. Keep it in the room's style,
  not cartoon overlays.
- Wall-clock, room-seeded scheduling so every screen of a shared room shows the same thing (`?life=0` still turns it
  all off; add the preview switch you proposed for checks, e.g. `?lifetest=cat&pane=...`).
- One extra batched draw, small atlas, nothing drawn when the windows are off screen (zoomed in elsewhere, the flight,
  the auditorium). No speed tests (owner: measure finished versions only; Claude decides on a measurement).
- Code: the L9 block in `cinema-3d.html` and/or a new `shared/three-windows.js`; `shared/three-lights.js` if the
  window levels live there. Keep the existing L9 behaviour that already works (windows, TV, neon dips) unless the new
  system replaces it one for one. Add new art to `package/art.js` / the manifests so `node package/build.js` ships it
  (new files under ignored folders: list them in the notes so Claude force-adds them).

## Checks and deliverables

- Your ports: server 18781, relay 18782 (zip's chat relay, real chat). Muted off-screen Edge. Stop your processes.
- Three labeled images at the lobby's wide camera: **1. today** (main, no window events), **2. the draft** (08),
  **3. the built version** with the preview switch showing several events at once, plus one close zoom on two panes
  so the sprites can be judged. Then one still without the preview switch after ~10 minutes of normal running.
- No console errors; `node --check` every changed `.js`; `node package/build.js --out cache/job93/...` passes.
- Notes in `roxy3d/NOTES-93-living-windows.md` (what was built, files, switches, new files to force-add, open
  points). Numbered progress pictures in `roxy3d/three/p93a/`.
- Stop at 90% Codex weekly usage. End with one line: `STATUS: <done|partial|blocked> - <one sentence>`.
