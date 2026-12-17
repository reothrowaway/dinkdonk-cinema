# Astra job 61: three.js world: event fixes from the second review (17 Dec 2026)

Resume of the job 59/60 session. A read-only Opus reviewer watched your 60 job-60 stills at stream size (AGENTS second
reviewer rule). Only infinity-foyer, aisle-vendor and interval-ices pass; fix the rest, then re-record. Claude checked
the findings. Compare every behavior with the live 2D event (lobby.html / auditorium.html / concepts/cinema-mods/lobby-events.js)
before changing it: the goal is the live event's intent, readable from the 3D camera.

## Across all events
1. The "ease back" bystander fade is too strong and hits the cast: cast always full opacity; bystanders no lower than
   ~60%; no blocky half-transparent tiles.
2. Labels and bubbles clutter directed shots: cap label size when zoomed, hide or fade non-cast labels during directed
   shots, no overlapping bubbles, remove ended bubbles completely (leftover faded text in mirrorball-3,
   infinity-foyer-4, yee-vs-pepe-4).
3. The street canopy glass tints and hides the entrance crowd (aristortle, yee-vs-pepe, marquee-photo): more opaque
   during events or marks moved out from under it.
4. Text emotes read backwards when a walker faces left ("ooMMMMy" -> "yMMMMoo"): follow the live lobby's facing rules
   (`shared/emote-facing.json` and how lobby.html uses it); never mirror text emotes.
5. Opening wide holds too long (glyph-cascade, mirrorball, restroom-gag: 6-14 s with nothing readable): cast on camera
   from the start or push in sooner, as the live director does.
6. Small envelope sprites beside many lobby walkers: check against the live lobby (Christmas letters/gifts?); keep only
   if the live lobby shows them the same way.

## Per event
- black-hole: separate the stacked "noooo!" bubbles; overlapping labels; returning cast fully opaque and clear of the ropes.
- mirrorball: dancers spaced in rows as lobby-events.js intends, opaque; push in earlier; Destiny's bubble not hidden.
- glyph-cascade: shorter wide hold; cards above the holders' heads; the first P must not cover the snowman.
- yee-vs-pepe: a clear lane for the cast, labels separated; no ghost bubbles through the bus-stop glass; a loser reaction.
- restroom-gag: cast visible from the start; bigger/more hearts; opaque exits; fix the wall depth test so walkers next to
  the restroom partition don't sink into the front wall.
- quickdraw: both duelists opaque and in front; others' labels faded during the shot; "HIGH NOON" not over labels.
- aristortle: frame the tortoise from the start; clear the entrance crowd while he crosses.
- marquee-photo: subjects opaque, facing the camera; photographer's mark on the sidewalk, not in the snowbank; the photo
  card must not cover a chatter; the taxi must not run over labels.
- aisle-vendor: brighter cry text; one visible sale/handoff.
- popcorn-pass: a distinct passed bucket (glow/bigger) and a push-in on the row.
- beach-ball: push in on the ball; bigger arms/reactions.
- interval-ices: nudge the vendor's mark inward (tray over the balcony edge).
- phone-check: usher in the aisle in front of the row, or drawn above the seat backs.
- popcorn-run: light the runner and draw them above the seat backs while walking; the Bing label off the seated face.

Re-record every event and export 4 stills per event to `roxy3d/three/p61/frames/` (same names as p60) for a second
review. Same rules (no look/bake changes, real chat, ports 18780-18789, no speed tests, live files untouched, no commit,
no PROGRESS edit, stop at 90% Codex weekly usage). Notes `roxy3d/NOTES-61-threejs-events.md`. End with the STATUS line.
