# Astra job 110: judge the subway entrance and the janny cart, queue 128 (owner, 22 Dec 2026)

Read AGENTS.md and docs/workflows/review-and-qa.md (Visual review). Report only. Don't edit, build or start anything, and
don't read other notes, briefs or code: judge the pictures.

Owner's words: "let's do two, the janny cart on the auditorium and the subway entrance on the lobby scene".

In `roxy3d/objects108/` (all from the same fixed cameras, the page with real chat):
- Concepts the owner picked: `02-subway.png`, `05-cart.png`. ImageGen repainted parts of the room in them (an awning, the
  snowbank, the front seats). The room itself stays as it is today, so judge only the object, its place and its light.
- Today: `base/02-subway.png`, `base/05-cart.png`, `base/lobby-wide.png`, `base/aud-wide.png`.
- New, in the live page: `shots3/subway.png`, `shots3/subway-near.png`, `shots3/lobby.png`, `shots3/cart.png`,
  `shots3/cart-near.png`, `shots3/aud.png`. `lobby.png` and `aud.png` are the wide shots people see most of the time.
  Chat bubbles and chatters are live and may cover things.
- The subway in the other weathers: `shots4/storm.png`, `shots4/blizzard.png`, `shots4/blizzard-wide.png`.

Done when, for each object: (1) it reads as the concept at a glance; (2) the lettering is exact and readable at 2.5x (d.gg
SUBWAY, JANNY); (3) size and place are right, it blocks no door and isn't lost in its surroundings; (4) the parts make
physical sense, nothing floats or cuts through; (5) it takes the room's light and stands on the ground; (6) the subway's
steps clearly go down; (7) the rest of the room is unchanged.

Answer in the format of review-and-qa.md, one verdict per object, under 400 words in total. Say which fixes are worth another
round and which are taste. End with a STATUS line.
Write only `roxy3d/objects108/REVIEW-110.md` (the same answer). Stop at 90% weekly usage.
