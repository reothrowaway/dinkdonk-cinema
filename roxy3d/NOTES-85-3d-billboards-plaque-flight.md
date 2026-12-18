# Job 85 · Roof signs, restroom plaque and flight · 18 Dec 2026

Worktree `standby-astra85`, branch `astra/job85`, starting at `c0b316f6`. Runtime changes are confined to [three-materials.js](../shared/three-materials.js) and [three-flight.js](../shared/three-flight.js). Left uncommitted. No change needed in Claude's files. All 372 entries in `package/three-v1.sha256` matched on disk. No pack, LFS, camera binary or manifest edits.

## Fixed camera

[Whole lobby](three/p85/pairs/lobby-wide.jpg) · [Final roof](three/p85/15-final-signs.jpg)

| Detail | Wide | Director 3× |
| --- | --- | --- |
| It's just business | [Pair](three/p85/pairs/business-wide.jpg) | [Pair](three/p85/pairs/business-3x.jpg) |
| Nothing burgers | [Pair](three/p85/pairs/burgers-wide.jpg) | [Pair](three/p85/pairs/burgers-3x.jpg) |
| Restroom | [Pair](three/p85/pairs/plaque-wide.jpg) | [Pair](three/p85/pairs/plaque-3x.jpg) |

The two sweeping `RoofLamps` are over the cinema lettering. The billboards have separate D7/D8 goosenecks. The baked receivers and print had too little light left after the exterior night grade. The new shader contribution follows the three actual lamp centers, widens down each face, catches the shade lips and rolls onto the snow. The snow contribution tapers by height and retains contact occlusion. No new lights, passes or textures. The [first pass](three/p85/05-first.jpg) showed why the separate [foil layer](three/p85/13-foil.jpg) also needed its own response. The final version includes Ink20 and Ink21. The original low-resolution emote prints remain as supplied.

The [dark strokes](three/p85/03b-text.jpg) were present in the mesh. Only the raised room-side lettering within the doors-23-solid batch gets a stable ivory finish. The backing, surrounding wall and door retain their original lighting. The plaque is still physically small at wide.

## Flight

- The old route pulled away from the theater and pointed past the café. The new path draws in from the same opening, turns around the storefronts and tracks the lit curb. It passes the bus shelter and snowman looking across the street instead of down its length. The final adjustment keeps turning toward the doorway as the lens opens.
- [Outbound comparison](three/p85/pairs/flight-f-old-seam.jpg) · [Return comparison](three/p85/pairs/flight-r-old-seam.jpg) · [All pairs](three/p85/pairs/). Each direction has seven numbered sheets in playback order, roughly every tenth row including both endpoints. Within a row, read each before/after pair left to right. The new seam-area stills are `new-f-*.png` and `new-r-*.png`.
- The same view and projection matrices drive both directions. Reframing runs once after loading the authored camera array. Only rows 2–629 can change. Row 1 and every row from 630 to 1600 are identical to the original. No change to frame count, authored rate, doors, vehicle tracks, seat handover, exposure, near/far limits or either landing. The dark inter-room handoff at row 1100 is intentional.

## Checks and handoff

Off-screen headful Edge on an isolated 18785 server, real chat on 18786, `?everyone=1`, 1920×1080 at DPR 2. Screenshots are 3840×2160 with native crops at wide and 3×. The sign comparisons use the same targets, with different flakes, light phases and chat activity. The original, full candidate and entrance recapture logs recorded 90, 342 and 163 chat messages respectively, 179 KTX2 responses each and no page, shader, WebGL or local HTTP errors at the checks.

- [Capture](three/p85/shots.mjs) and [entrance recapture](three/p85/door.mjs) used the page flight seek on each authored row in forward and reverse order. [Review](three/p85/review.py) decoded all 1,600 frames each way from 832×468 JPEG copies of the rendered world. [Forward results](three/p85/decode-f.csv) and [reverse results](three/p85/decode-r.csv) include frame change, dark area and low-detail tile checks. I reviewed the visual sequences and the flagged extremes. The fully black frames were confined to the intended handover, 1080–1100 both ways. Real-time OBS playback is for Claude.
- The [camera check](three/p85/checks.cjs) tests the two asphalt ends, the west walkway strip and the west snow end against the camera frustum. The original exterior intersected the west asphalt edge at rows 66–191, the west strip at 74–169, and the east asphalt end at 344–604. The updated exterior intersects none of those test boxes. Once inside, the west boxes are behind the [ticket wall and counter](three/p85/20-behind-walls.jpg). No exposed set end in the checks.
- [Entrance check](three/p85/door-check.cjs) confirmed the last adjustment changed only rows 546–629 and removed the small yaw reversal as the lens opens. Recaptured 528–650 in both directions. The review script uses those recaptures for that span and the full pass elsewhere. [Going in](three/p85/26-final-door.jpg) · [Coming out](three/p85/27-door-return.jpg). Earlier numbered pictures show intermediate work.
- Both changed modules passed `node --check` and `git -c safe.directory=C:/Users/maxsp/Desktop/Angelthump_H264_4K/standby-astra85 diff --check`. The QA profiles closed and the test server and relay were stopped by PID (12532, 23320). Verified the recorded process IDs were gone and neither test port had a listener. Weekly usage was 61%. No OBS or speed test, live edit, deployment or commit. Proof images and harnesses stay local in the ignored p85 directory.
