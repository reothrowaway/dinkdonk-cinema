# Astra job 65: three.js lobby: the colder, darker outside, and the animated lights (17 Dec 2026)

Resume of the job 63 session. Parity with the old lobby has levelled off at ~21 MAE (from 32.9) after jobs 51-63; the
owner agreed that once parity is reached the next step is the outside. His words (16 Dec 2026): the old lobby is "warm
colors, well lit ... by many local sources"; the outside should be "muted, mostly bluish, darker ... way darker,
because right now it seems like everything on the outside is like there's a really bright full moon ... even the old
one, the outside was still a little bit too well lit". The street, nearby buildings and roofs: much colder, more muted
and darker. **The inside stays as it is now** (keep its score; don't regress it).

1. **Outside grade**: split the scene into inside / outside zones (lobby interior, entrance, under the canopy = inside;
   street, sidewalk beyond the canopy, roofs, neighbor buildings, sky = outside). Make the outside darker, bluer and less
   saturated with real causes where possible (moon/sky light strength and color in the bake or a page-side per-zone
   exposure and color curve), keeping the neon, the marquee, shop windows and street lamps as the local warm/neon light
   sources they are (they should pop more against the darker night). No global darkening of the inside.
   Show three strengths side by side (subtle / clear / strong) at the wide view, a street-level view and a roof view,
   and pick the "clear" one as the default with a `?night=` switch for the others. Score the inside region against the
   plate to prove it didn't move.
2. **Animated lights** (paused until now): port the live lobby's moving light: the light-loop phases (neon dips and
   flicker, the window lights), the marquee chase, searchlight beams, jukebox tubes and TV glow, the claw chase, poster
   bulb chases, as emissive animation on the model (job 59 notes priority 3: missing additive phase pass, sky beams,
   emissive and chase bindings). Same timing as the live page.
3. Local bakes only if needed (RunPod uploads of the scene were blocked by the approval review in job 63; keep bakes
   small); no paid render needed for a grade.
Pictures `roxy3d/three/progress/65-<n>-<what>.png` and the strength comparison `roxy3d/three/p65/night-<view>.png`.
Notes `roxy3d/NOTES-65-threejs-outside.md`. Job 64's follow-up runs on `cinema-3d.html`/`three-crowd.js` (Black Hole):
don't touch those; ports 18780-18784. No speed tests, live files untouched, no commit, no PROGRESS edit, stop at 90%
Codex weekly usage. End with the STATUS line.
