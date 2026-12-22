# Queue 128: subway entrance (lobby) and janny cart (auditorium) · 22 Dec 2026

Owner's pick from five ImageGen concepts (Astra job 108). Claude and Astra (job 109) each built both; the owner chose Claude's.

- **Models** (Blender 5.2.3, built by script in the rooms' own lit scenes): `roxy3d/objects108/subway.py`, `cart.py` with `kit.py`.
  Subway 68,412 triangles, u -4.16..-2.70, v 9.29..9.97, 8 steps down to -0.80. Cart 28,912 triangles, u 2.32..3.83, v 1.24..2.03.
  Local only: `objects108/work/` with the room scenes (`doors.blend` from the archive's `three/p56`, `styled_xmas_aud03.blend`).
- **Checks in code** (`measure.py`): every part hangs together within 1.2 mm, nothing pokes into the room.
- **Bake** (`bake.py`, `finish.py`): base, light, gloss and glow at 2048, linear square root, 128 samples, lit by the room's real lights
  through the same light links as the vegetable crates (street) and the carpet (hall). The cart also with the lights down. A ratio
  map (floor with / without the object) gives the contact shadow and the lamp glow on the existing floor.
- **Page:** `shared/three-props.js`, pack `roxy3d/three/props108/`, `?props108=0` leaves both out. The paving is cut open at load, the
  storm's ground snow stops at the opening (`stairwell` in `three-snow.js`), arrivals from the left come up the stairs, jannies walk
  round the cart (`roundCart`). The hall's tone curve pales strong yellow, so the cart has its own finish (`FINISH_cart`).
- **After a change to either model:** bake, finish, `node roxy3d/tools/list-props108.cjs`, then `room-cut.mjs` and `room-wide.mjs`.
- PNG maps, no KTX2: KTX-Software isn't installed here. About 130 MB of graphics memory for both.
- **Reviews:** blind Opus review of both builders (preferred Astra's; Claude's points fixed), Astra job 110 (cart PASS, subway FIX:
  storm snow over the opening, steps not readable), Astra job 111 (subway PASS, nothing left to fix; greener posts a matter of taste).
