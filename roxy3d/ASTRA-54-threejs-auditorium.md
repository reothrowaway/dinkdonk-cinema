# Astra job 54: three.js world: the auditorium's own life in the same page (16 Dec 2026)

Branch `experimental/threejs-world`, worktree `standby-3d`, Codex Fast, new session. Read decisions 4-6 and 10 in the
report, `NOTES-46`, `NOTES-49`, `NOTES-50`, `NOTES-53` and this brief. The auditorium is already in the world (baked,
lights up/down states, seated chatters during the fly-through from `/ctl/room-state`). Now it needs the live
auditorium's own behavior, so one page (`cinema-3d.html`) runs both rooms. Port, don't invent: copy the live
`auditorium.html` logic (and `shared/gl-room.js`'s data side), change only the drawing.

## Do

1. **Room switch inside one page**: the page holds both rooms' logic; which room is "on stage" follows the same
   signals the live pages use (the panel's scene, the fly-through, the return cut), with the live fly-through from
   job 50 between them. Each room keeps its own chatters, state and control-panel card; `/ctl/state` and the panel get
   both rooms reported the way they expect (`DD_ROOM_PAGE`, room caps, Auto event switch, Run event, filter director
   per room).
2. **Seating and audience**: walkers enter by the corridor, find seats, sit (seated scale x1.2 as live), sleep (closed
   eyes), leave, all as 3D cards with real depth; jannies and the usher; the seat map from the auditorium export.
3. **Lights down and up**: the live timeline and fades drive the bake's up/down mix uniform (job 49), with the exit
   lights and screen glow.
4. **The film screen hole for OBS** (decision 5: one browser source over the film capture): the screen area writes
   alpha 0 through the whole pipeline (canvas alpha, premultiplied, post pass keeps alpha, no bloom or grain in the
   hole), aligned exactly to the screen mesh from any camera; `{glow}` messages from the bridge tint the room as live.
   Test the hole with a test card behind the page in a plain browser (no OBS needed for this job).
5. **Pre-show and events**: the pre-show slides on the screen before the film (job 50 has a simplified one); the
   auditorium's released events (aisle-vendor, popcorn-run, popcorn-pass, beach-ball, interval-ices, phone-check) and
   Reeducate, PEPE vs YEE with the live run rules. If time runs short, list what's not ported yet.
6. Look check with real chat: the hall at the wide view lights up and down, a close-up of seated chatters, the screen
   hole over a test card, and one event; numbered pictures `roxy3d/three/progress/54-<n>-<what>.png`.

## Keep

Job 52 runs in parallel on the lobby's look: **don't edit `shared/three-materials.js`, `shared/three-post.js` or
`shared/three-model.js`**; put auditorium code in new files (`shared/three-aud*.js`) and `cinema-3d.html`; if you need
a hook in those three files, write it in your notes for Claude. Ports 18785-18789 only. No speed tests; real chat only;
live files untouched; no commit, no PROGRESS edit; stop at 90% Codex weekly usage. Notes
`roxy3d/NOTES-54-threejs-auditorium.md`. End with the STATUS line.
