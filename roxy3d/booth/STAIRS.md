# The way from the booth into the auditorium (owner, 31 Dec 2026)

"connect somehow via a small secret door or something the projection room to the auditorium so on free standing mode the user can walk in to the auditorium too" ·
"You can have like some stairs that go down inside the room to make up for the height difference" · "make the projectionist window centered with the auditorium".

Coordinates: the booth's own, as in WALLS.md: `P(x, y, z)` in kit/parts, y up, z toward the back. **Hall = booth - 0.16 in x** (page: DX = -.16), y and z are the same in both.
Booth floor F = 4.20. The hall's back platform and the top of its right aisle: y 2.177. Right aisle: hall x 14.65 to 15.65 (booth 14.81 to 15.81), its rail at hall x 14.62.

## Stairs (atlas `stairs`, module `st_stairs.py`)

| Part | Booth coordinates |
|---|---|
| Top landing = the room's own floor, entered from the south | x 12.05 to 12.75, z 15.12 to 15.98, y 4.20 |
| Well (hole in the room's floor) | x 12.75 to 14.40, z 15.12 to 15.98 |
| 9 treads going east, tread i = 0..8 | top at y 4.20 - .2023 (i + 1), x from 12.75 + .222 i, .222 deep |
| Opening in the east wall (the wall stands at x 14.40) | z 15.12 to 15.98, up to y 5.20 |
| Passage behind it, landing at y 2.177 | x 14.75 to 15.85, z 15.12 to 15.98, ceiling y 4.75 (over the treads x 14.40 to 14.75 too) |
| Door into the hall, in the north side of the landing | x 14.86 to 15.76, y 2.177 to 4.10, z 15.12 down to 14.94 |

Eye height is 1.66: nothing hangs lower than 1.85 over a tread. The room side: steel stringer treads with worn nosing, a rail along z 15.98 from x 12.75 to 13.60 and round the west end only as a post (the way in from the
south at x 12.05 to 12.75 stays open), well walls in the room's painted block going over into raw concrete, one caged bulkhead lamp in the passage, hazard edge over the opening, a small hand-lettered card "QUIET! SHOW ON".
The event racks begin at z 16.08 (x 13.62 to 14.40): they stay where they are.

The door is a moving part: control name `Hall door`, kind `door`, `atlas` `stairsc`, `part` `Hall door`; its pivot is the hinge at (15.76, 2.177, 14.96), it swings into the hall (toward smaller z) about the upright axis. From the stairs: a
plain grey door leaf with a push plate and a tiny enamel sign HALL. From the hall it is a **secret door**: the same slatted panelling as the hall's back wall, no frame, only a hairline gap and a finger-worn spot.

## The hall's missing side (atlas `hall`, module `st_hall.py`)

The hall was made for one camera, so three sides were never built. Everything stands just outside the hall's own geometry:

| Part | Booth coordinates |
|---|---|
| Right wall | inner face at x 17.66, z 0 to 14.93, y 0 to 6.80 |
| Back wall | inner face at z 14.93, x 0.16 to 17.66, y 0 to 6.80 |
| Ceiling | underside at y 6.80, x 0.16 to 17.66, z 0 to 14.93 |

Openings in the back wall: the desk window x 8.80 to 10.42, y 4.98 to 6.62; the projector's port x 8.20 to 8.70, y 5.20 to 5.72; the secret door (above, leaf in `stairsc`); the guests' entrance x 0.94 to 2.28, y 0 to 1.91 (the hall has its own
portal there: leave x 0.46 to 2.81, y 0 to 1.95 open). The right wall mirrors the hall's left wall: slatted wood above, red dado below with the stepped line that follows the seats, sconces, wreaths, garland, speakers.
Seen from the desk through the window (the approved view) it must look like the rest of the hall, not brighter.
