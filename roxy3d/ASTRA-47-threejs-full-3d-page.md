# Astra job 47: three.js world, the page shows the real 3D model everywhere (16 Dec 2026)

Resume of the job 44 session (it built `cinema-3d.html` and `shared/three-world.js`). Branch
`experimental/threejs-world`, worktree `standby-3d`. Codex Fast until 31 Dec 2026. Read decision 10 in
`roxy3d/reports/Threejs port of both rooms.md`, the newest 16 Dec PROGRESS entries, and `roxy3d/ASTRA-46-threejs-route-export.md`
(job 46 runs in parallel and produces the baked textures and the auditorium/route exports).

## The owner's idea, in his words (16 Dec 2026)

"Before we had baked-in images simulating a 3D perspective, always a fixed perspective ... The whole point now is
that we take those 3D Blender models, put them in a 3D space, run an engine ... and have much more liberty: the camera
will not need to be a pre-rendered video, we can move it around and see different perspectives of the lobby. The
lighting is pre-baked, because we're not going to change the lighting much." And: "a full 3D thing ... as if it was
just a camera from a video game where you can zoom in wherever and move in 3D space."

So job 44's plate projection is superseded. The page keeps all of the live lobby's logic (chat, walkers, director,
panel, events, poll); only the drawing becomes a real 3D scene.

## Do (this job: the core; page-drawn extras follow in job 48)

1. **The 3D model at every view.** `cinema-3d.html` draws the lobby glTF (from job 44's export, later job 46's baked
   version: build the material path so lightmap + base-color + emissive textures from job 46 drop in by name; until
   they exist use the export's own colors). No plate, no light-loop overlay. Keep a `?plate=1` switch to the job 44
   projection for side-by-side comparison only.
2. **A real 3D camera.** The default view frames the room like today's wide view (orthographic at the room camera, the
   same framing). The director keeps its springs and targets (follow, peek spots, poll zoom, wide) but drives the 3D
   camera: target point in world space, zoom by moving/narrowing the camera, so zoom-ins are real 3D close-ups at full
   output resolution (rule 3). Add a camera API the later steps use (fly to a pose, orbit, perspective vs orthographic
   blend over time, like the club's `camera.bin` playback) and `?view=free` for mouse orbit/pan/zoom.
3. **Walkers and every gl-lobby2 sprite in the 3D scene**, like the 3D club (`../mrmouton/club/3d-crowd.js`,
   `3d-emotes.js`, `3d-occl.js` for reference): the page's walkers keep their stage-pixel logic; each frame their stage
   position maps to world space on the floor (inverse of `P(u,v,z)` with the floor height; the club uses a height map),
   and they draw as upright emote cards facing the camera with real depth testing against the room (no painter masks).
   Same emote animation timing (job 42), tints, sleeping eyes, hats, held items, names. Staff, jannies, the cat,
   vehicles and the other fixtures gl-lobby2 draws go the same way, or are named nodes of the export.
4. **Names and bubbles** stay HTML, placed each frame from the 3D position projected to the screen (the club does
   this), so they keep their look and modes.
5. **Fallback** to the live lobby on WebGL2 failure or an unrestored context loss, as today. Warm-up behind the loading
   reveal.
6. **Look check** (no speed tests: owner rule): real chat (`?everyone=1`), screenshots at the wide view, a director
   close-up, the poll zoom, and three free-camera angles the old lobby could never show (street level, over the
   counter, from the corridor). Compare the wide view with the live lobby side by side (it won't match pixel for pixel
   until the bakes and look passes; say what differs). Check the console has no errors.
7. Notes `roxy3d/NOTES-47-threejs-full-3d.md`: what changed, what still uses 2D (for job 48: marquee text, LED signs,
   TV picture, poll picture, posters, event actors, Christmas actors, snow, reactions), and the open items.

## Progress pictures (owner, 16 Dec 2026)

The owner wants to see progress as it happens. Every time you have something visible (the model drawn, the first
camera move, walkers standing in 3D, a free-camera angle), save a screenshot right away to `roxy3d/three/progress/47-<n>-<what>.png`
(1920x1080, real chat), numbered in order. Claude posts them at each check-in.

## Keep

- Live files untouched; new or renamed copies only; nothing shipped; no commit (Claude commits); no PROGRESS edit.
- Real chat only; full render resolution; byte-exact art; no speed/load tests; ports 18780-18789; stop your processes by
  PID. Don't touch `roxy3d/three/aud/`, `roxy3d/three/route/` (job 46). Stop at 90% Codex weekly usage.

End with one line: `STATUS: DONE` (or `STATUS: PARTIAL - <why>` / `STATUS: BLOCKED - <why>`).
