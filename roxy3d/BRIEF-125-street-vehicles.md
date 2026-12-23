# New vehicles for the lobby street (build brief)

Owner, 22 Dec 2026: "Can we also get more vehicles that go though the road in front of the cinema". More cars and nine paints are live. New shapes: twelve concepts
(`../standby-fixes/roxy3d/vehicles119/sheet.jpg`, sizes and photo links in its `NOTES-119-*.md`). **Waits for the owner's numbers. Build only those.**

**How the street works now**
- `cinema-3d.html` `addVehicle(type, dir, opts)` simulates a box: needs `VEH[type][dir]` with `length_tiles` (sedan 1.64, taxi 1.72, bus 2.6). `VEH` comes from the
  old sprite manifest; new types have no sprites, so give them a table of their own in the page (length, lane, cruise, how often) that `addVehicle` reads first.
  `vehSprites`, `setLight` and the preload must skip a type without sprites.
- `stepTraffic` picks the type. Rare ones come from a separate slow timer, one at a time, never the same twice in a row.
- `shared/three-traffic.js` draws it: `instance(bus)` clones `Car` or `Bus` from `roxy3d/three/lobby/extras.glb`, +X forward, wheels as separate parts turned by distance.
  Extend `instance` to a named kind, with its own idle pool (`idle.findIndex(c=>c.bus===bus)` must compare the kind), axle radii, lamp offset for the road light
  (`motorCount`, 1.34 or .86 now) and its own parts to animate.
- `extras.glb` is byte-exact with a SHA-256. Don't re-save it. New vehicles go into a file of their own (`roxy3d/three/vehicles125/`), added to `package/art.js` and the manifest.
- `drive.showcase` must show each new kind once during loading, or its first pass stutters.
- The `finish` material shapes light by height for a car (.42) or bus (.91). A tall truck needs its own value.

**Scale:** 1 tile is about 2.8 m (sedan 1.64 tiles, 4.65 m). Lanes: near v 11, far v 12.75. The snowplow's blade must clear the snowbank and the snowman.

**Moving parts:** 1 amber domes, spinner, blade · 2 parcels stay fixed · 3 tree tip trembles · 4 scarf end · 6 cone nods, garland · 7 flags · 8 amber bar · 9 steam · 11 rider leans ·
12 bow and garland. Wheels turn on all.

**Budget:** at most 12,000 triangles and three to four materials each, no new textures over 512 px. Check against the performance session's numbers (Brief 123).

**Steps** (design.md): model in Blender (Claude) → one draft sheet of all picked ones, both directions, on the real street → Astra judges → page → Astra judges the motion → owner → ship.
**Done when:** each picked vehicle is recognizable at 100 % in both directions, wheels turn with the road speed, no cut through people, snow or other cars, no stutter the first time.
