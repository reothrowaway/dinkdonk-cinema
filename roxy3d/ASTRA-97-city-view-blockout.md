# Astra job 97: City view, step 1 = labelled box blockout (queue 109, 20 Dec 2026)

Read `AGENTS.md`, the end of `roxy3d/PROGRESS.md` and **queue item 109** in `roxy3d/QUEUE-owner.md` (the owner's exact
words are there). Worktree `../standby-city`, branch `city/view`. **No commits**: Claude reviews, commits and ships.

## What the owner wants

A **City view** toggle on the control panel's Lobby card. The lobby camera pulls back so that much more of the city
shows. The lobby stays in the middle at about **5% of the screen**, and the view stays like that until the toggle goes
off. The owner approved this sketch: `roxy3d/city109/ref/03-city-view.png` (storyboard in the same folder). The sketch
is Claude's placeholder drawing. It shows the scale and the idea: city blocks, streets, traffic and lit windows all
around, the real lobby small in the middle. It is **not** a design.

## Already done (Claude, this branch: do not change it)

The camera and the switch are in `cinema-3d.html` and `shared/settings.js`. Use `?city=1` to start in City view.
`?cityz=` sets the zoom (default 1/3.6 of the wide shot's view height, ortho scale about 81.5 instead of 22.6).
`window.__cityView()` reads the zoom back. Follows pause while it is on. Claude's own camera check is in
`roxy3d/city109/cam/` (01 wide, 03 City view today).

## Your job: the blockout only

Layout changes start as a quick **labelled box blockout** (AGENTS.md rule 6). Styled work comes only after the owner
approves the layout, so this job makes **plain boxes, no materials or lighting work**.

1. **Research first** (art pipeline). Run a Google Images search of the owner's words ("zoom out so more of the city is
   visible", plus "downtown movie theater at night aerial", "isometric city block night snow"). Look at how a real
   US downtown is laid out around a big cinema: block size, street widths, avenues, parking, a plaza or park, low
   versus tall buildings, rooftops. Link the sources in the notes.
2. **Build the blockout in the page**, from the real City view camera (`?city=1`), not in a separate Blender scene. The
   final city has to live in the three.js page and be cheap enough to fill the whole screen. Put it in a new module
   `shared/three-city.js`, loaded only with `?cityblock=1`, with a minimal hook where the lobby scene is put together.
   Use instanced or merged boxes and few draw calls. The blockout:
   - Grid of blocks around the lobby out to every edge of the City view frame (and a margin for 16:9 crops), with
     streets between them. The street in front of the lobby (bus stop, traffic lanes) must **continue** into the city
     grid with no seam. Where the lobby GLB's thin distant skyline strip and its edges show, hide or replace it.
   - Plain flat-coloured boxes by kind: low shops, mid-rise, a few towers far from the lobby, parking lots, a small
     plaza or park, the main avenue. Keep the buildings near the lobby low so it stays readable in the middle.
   - **Labels** on the screenshot (an overlay or a labelled copy is fine): street names or kinds, block kinds and
     "LOBBY", so the owner can judge the layout.
   - Leave out windows, traffic, snow and lights for now, apart from what is already there. Don't touch the lobby's
     own art.
3. Note (report only, don't fix) what else looks wrong at City view: the snow layers, Blizzard and fog, the weather
   frame, chatter sprites, name tags and bubbles (the queue says chat must stay readable), clipping at the far edges.

## Deliverables

Save **numbered progress pictures** as you go in `roxy3d/city109/` (the owner wants to see the progress). Each is a
1920x1080 still from the City view camera with real chat:
- `01-today.png`: City view as it is now, without the blockout
- `02-...`, `03-...`: any in-between steps worth showing
- `NN-blockout-labelled.png`: the final labelled blockout (the image the owner approves)
- `NN-blockout-wide.png`: the normal wide shot with the blockout on, to show the lobby view did not change

Notes in `roxy3d/NOTES-97-city-view.md` (research links, the layout and why, files changed, switches, draw calls and
triangles added, the report from step 3, open points). Add a PROGRESS entry. Run `node --check` on every changed
`.js` file.

## Rules

- Ports 18783-18789 (Astra job 96 is on 18781-18782 at the same time). The owner's 18770/18765 are down (his choice; don't start them). For real chat, run a scratch
  copy of the package relay: `../dist/pkg-trim/DinkDonk-Cinema/chat-relay/server.js` with `DGG_OBS_PORT=<your port>`,
  and the test server with `STANDBY_PORT=<port> DGG_RELAY=127.0.0.1:<relay port>`. Use `?everyone=1` and never
  `?demo=1`.
- One muted headless Edge at a time (`--mute-audio`). The owner's PC lags. Run short checks only, no speed tests
  (measure the finished version). Stop your processes by PID when you're done. Claude's test processes are stopped.
- Write only inside this worktree: `roxy3d/`, `shared/three-city.js` and the one-line load hook. Don't edit
  `cinema-3d.html` camera code or `shared/settings.js`.
- Stop at a clean point at 90% Codex weekly usage.

End with one line: `STATUS: <done|partial|blocked> - <one sentence>`.

## Correction (owner, 20 Dec 2026, after Claude's first camera check)

At zoom 0.28 the owner said the lobby "looks way too big, like it takes one whole block". Claude changed the camera
(commit 70321000, don't edit those lines):
- City view now pulls out to **0.14** by default. The Lobby card has a new slider, **City view zoom**, from 0.08 to 0.5
  (settings key `cityz`, also `?cityz=`).
- In City view the camera backs off along its own axis, so the near streets are no longer cut off and the far plane
  reaches further. Claude's check at 0.14 is in `roxy3d/city109/cam2/03-city-view.png`. The hexagon shape behind
  the lobby there is the old backdrop: hide or cover it.
- **Scale**: the lobby is **one building inside a city block**, not a block of its own. Size the blocks and streets
  like a real downtown around a cinema of this size (research it), with the GLB's own neighbours (video rental, café,
  the buildings across the street) as part of the lobby's block.
- The blockout must fill the frame at 0.14 and still at the slider's furthest 0.08 (fading into fog or haze at the far
  edge is fine). Take every progress picture at **0.14**, plus one at 0.08.
- Also report: at 0.14 the full-size chat bubbles cover the whole lobby. Note it, don't change it.
