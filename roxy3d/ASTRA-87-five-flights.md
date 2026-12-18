# Astra job 87: five fresh lobby -> auditorium flights, from zero (18 Dec 2026)

The owner rejected both reworks of the flight (job 85's `frameStreet()` and job 86's version of it):

> "the fly is fucked, like we said before, the only way to fix this is to make several passes from ZERO. So you will
> ask astra to make 5 fresh and new flythroughs with the same idea of the original one, i will then look at them and
> see which one is actually decent."

Five Astra sessions run this brief at the same time, one per candidate. Your prompt says which candidate number you
are. Make **one** fresh camera path. Don't adjust `frameStreet()`: start from zero.

**Owner: no checking.** No stills, contact sheets, frame decoding, test servers, browsers or validation scripts. The
owner checks the result himself, from a video Claude records. Read what you need, write the path, run `node --check`,
done. Aim for about 10 minutes.

## How the flight works

The flight is the live three.js world. Nothing is rendered: the camera steps through 1,600 rows of
`roxy3d/three/route/camera.bin` at 30 rows a second (`shared/three-flight.js`; read `flightRig`, `update()`, `load()` and
`frameStreet()` for the row layout: view matrix at +7, projection at +23, stops +39, lens flag +40, near/far +43/+44).
Rows 1-1100 are the lobby side (part A), rows 1100-1600 the auditorium (part B). The way back plays the same rows in
reverse.

`?flypath=N` in the page URL now loads `shared/flight-paths/fly-N.js` and calls its
`export function framePath(frames, T, {cut, end})` instead of `frameStreet()`. `frames` is the authored camera.bin as
a Float64Array. Rewrite the rows you need in place.

## Same idea as the original

Start exactly on row 1 (the fixed room view, orthographic-like lens). Come down to the street, go in through the
front entrance doors, cross the lobby and reach the auditorium doors, then join the authored path in the dark
hand-off before row 1100. Keep:

- Row 1 unchanged, rows 1100-1600 unchanged, and a smooth join into the authored rows around the dark hand-off
  (roughly 1080-1100).
- The doors: `rigDoors()` and `travel.json` open them by row. Pass through the entrance and the auditorium doors at
  the rows where they're open in the authored path.
- A smooth lens change from the near-parallel room lens to perspective, with sensible near planes.

The set was built for the fixed room camera. Never show:

- The ends of the set: the road and snow banks end left of the cafe and at the east end, with a gray strip and black
  void beyond.
- Low or side views of the cut-away walls: the restroom is open to the street and the poster wall is a low stub.
- The inside of walls or props.

## Your candidate

Each candidate takes a different route to the same doors:

1. **Crane down**: from the room view, descend straight toward the entrance, with little sideways travel, and push in
   through the doors.
2. **Street glide from the cafe side**: drop to the sidewalk on the cafe/bus-shelter side, inside the drawn street,
   and glide along the shop fronts to the entrance (the original's idea, kept in bounds).
3. **From the east**: come down on the right (east) side and approach the entrance diagonally, past the marquee.
4. **Over the marquee**: a slow high arc over the snowy marquee, then drop to door height in front of the entrance.
5. **Your own pick**: the most cinematic version you can think of within the rules above.

## Deliverables

- Worktree `../standby-fly5` (branch `astra/fly5`), shared by all five candidates. Write only
  `shared/flight-paths/fly-N.js` and `roxy3d/NOTES-87-fly-N.md` (N = your candidate). Touch nothing else, no commits.
- The notes: three or four lines on the route and the row ranges.
- End with one line: `STATUS: <done|partial|blocked> - <one sentence>`.
