# Astra job 44: three.js world, P1 lobby slice: export, loop pack, the 3D lobby page (16 Dec 2026)

Continue the three.js port on branch `experimental/threejs-world`, worktree `standby-3d` (P0 is done: read
`roxy3d/NOTES-43-threejs-p0.md`). New Codex session: read `AGENTS.md`, the newest 16 Dec entries of
`roxy3d/PROGRESS.md`, `roxy3d/reports/Threejs port of both rooms.md` ("Decisions taken", method, P1/P1b rows, risks),
`roxy3d/THREEJS-PARITY-LOBBY.md` and this brief. The owner said to keep going without asking at every step; Claude
reviews your result before the speed test (job 45).

## What P1 has to prove

A three.js lobby that shows the **same picture** as the live Christmas lobby at the room view (decision 1: the
approved plates, projected onto real 3D geometry from the room camera) and is **at least as fast** as the live GL
lobby (`shared/gl-lobby2.js`). Port, don't invent: the page logic stays the live lobby's; only drawing changes.

## Architecture for this slice (Claude's call; change it only with evidence in your notes)

- New QA page **`cinema-3d.html`**, a copy of today's `lobby.html` (Christmas default) that starts the 3D world.
  Live `lobby.html` and every file it loads stay unchanged. New code goes in new files (`shared/three-world.js` and
  helpers); copies of shared modules you must change get a new name.
- One three.js `WebGLRenderer` canvas (three r187 from `vendor/three/`, import map like the club's 3d-test.html)
  **replaces the DOM plate stack at the bottom of the stage**: the base/lit plate, the additive light loop and every
  other DOM layer under the GL walker canvas that is **pure pre-rendered imagery** (static or looping Cycles pieces,
  dry/wet marquee boxes, art overlays). Inventory those DOM layers first (`artImgs`, `#bgimg`, `#loop`, `.artov`,
  occluder slices, `MARQ.dry`, glow) and list in the notes which moved into three.js and which stay DOM and why.
  Page-driven DOM items (poll underlays, event SVG actors, HTML performers, bubbles, names) and the live
  `gl-lobby2` walker canvas stay as they are, above, in the same order. Keep the z-order exactly.
- The three.js scene is the world: a `lobbyRoot` group holding the exported geometry and the room-view plate
  projection. At the room camera and all director/poll zooms the camera is orthographic with a view offset that
  follows the page's director camera exactly (same springs, same `cam`), so the picture equals today's pixels. The
  geometry is loaded and registered but at rest it only receives the projected plate (or is hidden if that is
  measurably cheaper with an identical picture; say which).
- The light loop becomes a **phase pack**, not a video texture: the 48 unique phases of `light_loop_2x.webm` (and the
  1x loop) as cropped changed tiles in a few atlas pages (lossless PNG now; BC7/KTX2 only if you can produce it
  locally with verified tools), plus a JSON index, drawn additively over the plate at the loop's timing (24 fps, 2 s
  cycle of unique phases, as the page does). Verify by reconstruction: phase + base vs decoded video frames.
- Render resolution: the canvas follows `devicePixelRatio × stage scale × director zoom` like today (rule 3), 2x art
  above 1.3. Pace frames with `shared/fps-cap.js` (30 default, `?fps=0` uncapped). Pause drawing while the
  fly-through plays, as the GL lobby does.
- Robustness: on WebGL2 failure, shader error or an unrestored context loss, fall back to the live lobby
  (`lobby.html` with the same query) like `fallbackWorld`. Warm up at load (`compileAsync`, `initTexture`) behind
  the existing loading reveal (job 40), so nothing paints in.

## Do

1. **Export** the Christmas lobby from `roxy3d/three/src/xmasdoors30/xmas_doors30b.blend` (the P1 master) with Blender
   5.2.3 in background mode: one glTF binary (`roxy3d/three/lobby/lobby.glb`, meshopt-compressed if the decoder is
   vendored, else plain), static geometry merged per material with **named nodes** for everything that moves or
   changes (doors, marquee, poll screen and projector, vehicles' anchors, signs, TV, jukebox, claw), flat colors or
   small albedo textures only (no bakes in P1), `camera.json` (orthographic room camera: type, scale, rotation,
   position, the page projection), and `landmarks.json` with at least nine surveyed points spread over the frame.
   **Gate:** every landmark reprojects within 0.5 px of the page's `P(u,v,z)` at 1920x1080; and the glTF's depth
   rendered in three.js at the room camera matches `out10x9depth` where both exist (report the error). Keep the
   export script and its log.
2. **Loop phase pack** in `roxy3d/three/lobby/loop/` as above, with reconstruction error numbers and its decoded
   memory size.
3. **Build `cinema-3d.html`** with the architecture above. Load it with real chat (`?everyone=1`) on your test server
   (18780-18789, with a test relay if 18765 is down: see PROGRESS 4 Dec "Test relay"), compare it with the live
   lobby side by side at the wide view, one director zoom and the poll zoom: per-region pixel error with the
   walkers' layer excluded (same frozen loop phase) and one screenshot pair each. Target: visually identical.
4. A debug view `?view=free` (mouse orbit around the exported geometry with the plate projected, labels off) so the
   owner can see the room is real 3D; one screenshot from an angle the live page can't show.
5. **Quick headless numbers only** (Edge, GPU on, your ports, real chat): uncapped `?fps=0` frames per second and
   frame-time p50/p99 for 60 s at the wide view and 60 s with zoom in/out, live lobby vs `cinema-3d.html`, same
   conditions, two runs each. The real-load OBS test is job 45, not this job.
6. Notes `roxy3d/NOTES-44-threejs-p1.md`: what moved, every check, the numbers, what still differs, and what job 45
   should test.

## Keep

- Live files untouched (`lobby.html`, `auditorium.html`, `shared/*` except new files, `control.html`, servers, `web/`,
  `package/`); nothing shipped; no commit (Claude commits).
- Real chat only; never `?demo=1`. Full render resolution. Byte-exact art (rule 8): new packs are new files.
- No bakes or full renders in this job (RunPod budget is for later bakes); Blender only for the export and checks.
- Ports 18780-18789; stop your servers, relays and headless browsers by exact PID; check none are left. GPU: check
  `nvidia-smi` and `WORKING-ON.md` before timing.
- Stop at a clean point at 90% Codex weekly usage.
- Write only inside this worktree.

End with one line: `STATUS: DONE` (or `STATUS: PARTIAL - <why>` / `STATUS: BLOCKED - <why>`).
