# Astra job 85: live 3D world: roof billboards, restroom plaque, flight camera (18 Dec 2026)

Resume of the job 68-81 session. Since 17 Dec 2026 the three.js world (`cinema-3d.html`) is the live cinema on all four
copies (main 179f2696). The owner looked at QA round 83 (`../standby-qa83/roxy3d/QA-ROUND-83.md`, `NOTES-83.md`,
`NOTES-84.md`, pictures in `../standby-qa83/roxy3d/qa83/` and `vis84/`) and picked three art/camera fixes for you.
Claude is fixing the page-code items at the same time on branch `fix/qa83` (see "Don't touch" below).

Owner, 18 Dec 2026: the 2D rooms are retired. They are only a reference for what the 3D world should look like, not a
target to copy one to one.

## 1. Roof billboards are dark

Owner: "the lights that are supposed to be pointing to the 'It's just business' and the 'nothingburgers' signs are not
working. So the signs are dark." The two rooftop billboards and their supports almost vanish into the blue roof. The
lamps on them (`RoofLamps`: `LampPart`, `Searchlight`) are there, but they don't light the boards. In the 2D lobby the
boards are lit and their light catches the snow on the ridges (`../standby-qa83/roxy3d/vis84/06-snow.jpg` against
`06b-reference.jpg`). Make each board read as lit by its own lamps at night, with a little of that warm light on the snow
right at the base. Keep the rest of the roof dark so the interior stays the brightest thing. Any method is fine (a local
re-bake of those meshes, an emissive/lit board material, light cards); no new moving lights, keep the GPU cost tiny.

## 2. Restroom plaque letters vanish

In the 3D lobby the RESTROOM plaque over the restroom door has dark letters: both O's and part of the S nearly disappear
against the plaque (`../standby-qa83/roxy3d/qa83/sign-restroom.jpg`, `qa83-labeled/03-emote-text-card.jpg`). Make all
eight letters read clearly at wide and at the director's 3x zoom (light letters like the 2D sign is fine).

## 3. Flight camera: stay out of the undrawn area

Owner: the camera "goes first to the left and goes kind of a little bit out of bounds ... an area that was never drawn
because it's not really shown at all during normal operation ... instead of actually making more background stuff that's
never gonna be seen except for the camera, we'll just redesign the camera movement." And: "Rework the camera so it doesn't
go that much to the left and it doesn't show places that are not drawn." Today, past the café, the road and snow banks
end in a straight seam and a gray strip runs into black (`qa83/flight-edge.jpg`, `qa83/round-trip.jpg`,
`vis84/01-flight.jpg`; `qa83-labeled/02-flight-set-edge.jpg`). Rework the flight path (lobby -> auditorium and the way
back) so no frame ever shows the end of the set, the black void or the gray strip. Astra 84's idea is one option: start
the descent sooner and pivot around the café sign, keep the curb in the lower third, rejoin the current path before the
bus stop so the snowman, entrance and door timing survive. Keep the flight's length, its landing framings in both rooms,
the doors and the seat-row handover unchanged. Check every frame both ways (decode frames; no computer use).

## Don't touch (Claude edits them now)

`cinema-3d.html`, `standby-server.js`, `shared/gl-emotes.js`, `shared/three-crowd.js`, `shared/three-aud-life.js`,
`shared/three-model.js`, `shared/cinema.js`, `shared/three-poll.js`, `auditorium.html`, `lobby.html`, `control.html`.
If a fix needs one of them, write the exact change in your notes and Claude applies it.

## Deliverables

- Work in this worktree (`../standby-astra85`, branch `astra/job85`, from main). Don't commit, don't edit `PROGRESS.md`.
- Numbered progress pictures in `roxy3d/three/p85/` as you go.
- Labelled pairs in `roxy3d/three/p85/pairs/` (`BEFORE | ...` / `AFTER | ...`): each billboard and the plaque at the
  fixed lobby camera, wide and 3x; for the flight, a contact sheet of the new path both ways next to the old one (every
  ~10th frame), plus the new frames around the old seam.
- If art files change: list every changed or new file with its SHA-256, update the manifest the pages use
  (`package/three-v1.sha256` lists the shipped pack) and keep files byte-exact. Git LFS holds `p63/lobby.glb`.
- Your own server on 18785 (`DGG_RELAY=127.0.0.1:18786`), relay on 18786, real chat (`?everyone=1`), off-screen headful
  Edge only; stop your processes by exact PID. Check `nvidia-smi` for a running `blender.exe` before renders.
- No speed or OBS tests (Claude records the changed flight in the portable QA OBS afterwards). Live files untouched.
  Stop at a clean point at 90% Codex weekly usage.
- Notes in `roxy3d/NOTES-85-3d-billboards-plaque-flight.md`: what changed and why, what you checked, what is open.
- End with one line: `STATUS: <done|partial|blocked> - <one sentence>`.
