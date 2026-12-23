# Street vehicles: twelve new ones and today's remade (Brief 125, 23 Dec 2026, Claude)

Owner: "Can we also get more vehicles that go though the road in front of the cinema" (22 Dec), of the twelve concepts "start all", and "I also want you to rework the
current vehicles" (23 Dec). Branch `life/vehicles`, cut from `life/lobby-cart`.

- **Models:** `roxy3d/vehicles125/` (`kit.py`, `batch1.py`, `batch2.py`, `batch3.py`; Blender 5.2.3). `build.py` writes `vehicles.glb` and the editable `vehicles.blend` (local),
  `measure.py` finds parts that touch nothing, `stage.py` puts the file into the 3D pack under its hash. Concepts and photo sources: `NOTES-119-*.md`.
- **New:** snowplow, gift truck, tree wagon, snowman pickup, pocket car, sad-cone van, DEAR LEADER limo, snow tow, NOTHING BURGERS, d.gg MAIL, courier, garbage truck.
- **Remade:** two sedans (sedan_b is a hatchback now), taxi, police car, the 05 bus with lit windows, passengers and doors that fold. `lobby/extras.glb` left the pack.
- **Drawing** (`shared/three-traffic.js`): every vertex has a color and a kind (paint, chrome, glass, lamp, bulb, flag...), so one material draws a whole vehicle: one draw
  for the body and one for each part that moves. Triangles: bus about 170,000 before, 8,600 now; sedan about 31,000, now 4,000. Biggest new one 11,400.
- **Traffic** (`cinema-3d.html` `SPECIALS`): about a third of the passing cars, off a shuffled deck, so all twelve pass before one repeats. `?specials=0` none, `?specials=1` only these. `__street` is the test read-out.
- **Moves:** wheels, plow blade, salt spinner, amber lamps, bus doors, flags, fir tip, scarf, fairy lights, hatch steam, leaning scooter, bobbing small car; bulbs of the street slide
  over the windows; the cone and the snowman turn their face to the camera's side.
- **Cost** (headless Edge, 2560x1440, uncapped, each frame finished with a pixel read, 6 s each in turn, GPU lock held): empty street 12.6-12.7 ms median, eight vehicles at once
  12.8-13.0 ms: about 0.2-0.3 ms (2 %), 30-36 draw calls and about 64,000 triangles. The old models were not timed; by their files the same eight would have been about 390,000 triangles.
  `vehicles.glb` is 2.24 MB (`extras.glb` was 1.07 MB, compressed). Not checked: OBS, 4K.
- **Measured geometry** (`measure.py`): no part of the seventeen floats, all wheels stand at height 0, widest 0.63 to one side (the burger truck's open awning).
- **First review (Astra job 126, `NOTES-126-vehicles-review.md`): FIX, all points done.** Traffic no longer vanishes when the flight starts (the old two-vehicle convoy of an earlier camera route
  replaced it, on main too); a ribbon and bow round the gift truck and a burger on the closed side of the burger truck, so both read in both directions; different snow on the two sedans; the
  05 DINK DONK sign is half as big again and glows less; flags, scarf, fir and fairy lights move more. The old-versus-new police car recording was skipped by Claude (long GPU queue), not by
  the owner.
