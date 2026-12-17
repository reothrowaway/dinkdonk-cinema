# Astra job 79: three.js world: the fly-through uses the real rooms (17 Dec 2026)

Resume of the job 68-78 session. The owner noticed the Christmas screen doors in the fly-through are the old ones (one
wreath across the seam, a garland across the doorway; job 30 fixed them on 13 Dec in the room, see `roxy3d/NOTES-30.md`).
Cause: `shared/three-flight.js` swaps the lobby for `route/A.glb` (and uses `route/B.glb`) during the flight, exported in
job 46 from `fly/v12-xmas/round03/production_A.blend` (6 Dec), a separate older copy of the lobby. So the flight also
misses everything fixed in the room since: the doors, the BRIDGE OUT board removal and cafe lantern, and job 77's road
reflections, lit vehicles, sign-emote neon, snowbanks, warm snow light and slush, plus job 78's KTX2 and zoom detail.

Owner, in his words: "but shouldnt the fly through use the actual lobby?" Yes: one world, one lobby.

1. Make the flight fly the approved route (`route/camera.bin`, same timing, framing and cut) through the **real** lobby
   model and the **real** auditorium model that the rooms use. Keep from the route set only what exists nowhere else
   (the corridor / entrance between the rooms, anything the camera sees that the rooms do not model), and bring that in
   line with the current rooms (fixed doors, same materials, lighting and snow look). Retire A.glb/B.glb parts that the
   real rooms now cover; the flight's moving bus/car must be the job 77 vehicles.
2. Check the whole route both ways (lobby → auditorium and back): no holes, missing walls, pop-in, seams where the
   corridor meets the rooms, z-fighting, lighting jumps at the hand-off, or detail that goes soft at the close passes
   (the doors pass around 32-34 s). Chatters keep walking live during the flight as before.
3. Texture memory accounting for the flight peak (as in jobs 70, 71 and 78; accounting, not a speed test); it should
   drop now that the flight reuses the resident rooms.

Deliverables: numbered progress pictures in `roxy3d/three/p79/`; labelled before/after frame pairs along the route
(at least the street approach, the entrance, the doors pass at 32-34 s, the corridor, the auditorium entry, and the same
spots on the way back) in `roxy3d/three/p79/pairs/`, with `BEFORE | old flight` / `AFTER | real rooms` labels; and a
short contact sheet of the whole flight. Your own server on 18785 (`DGG_RELAY=127.0.0.1:18786`), relay on 18786,
off-screen headful Edge only, stop your processes by PID. Keep manifests byte-exact (regenerate `package/three-v1.sha256`
if the pack changes and list new or removed files). No speed or OBS tests, live files untouched, no commit, no PROGRESS
edit, stop at 90% Codex weekly usage. Notes `roxy3d/NOTES-79-threejs-flight-real-rooms.md`. End with the STATUS line.
