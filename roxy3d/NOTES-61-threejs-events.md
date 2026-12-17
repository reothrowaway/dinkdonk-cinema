# Astra 61 · Three.js event fixes · 17 Dec 2026

[15 complete clips and 60 stream-size stills](three/p61/index.md) · [Job 60 comparison](three/p60/index.md) · [QA brief](ASTRA-61-threejs-event-fixes.md)

Ready for Claude to arrange the independent viewing. Play the clips at 1920 × 1080. The links show elapsed seconds. The captures include unfiltered real DGG chat.

## Checked against the live pages

I compared the cues, travel, costumes, speech, camera timing and props in `lobby.html`, `auditorium.html`, `concepts/cinema-mods/lobby-events.js` and the corresponding incident and preshow modules. The 3D page uses the shared event clocks and cast. These changes adapt their presentation to the 3D view.

- The small envelopes are ticket stubs. Both pages create a double-size held stub after ticketing and remove it at the usher. See `lobby.html` lines 1893, 2086 and 2280–2287 and `cinema-3d.html` lines 1959, 2196 and 2390–2397. Kept them.
- Use the live `SB.faceEmote` result for directional faces and the front default from `shared/emote-facing.json`. Both MMMM and coMMMMfy are listed as left-facing even though the artwork contains type. Keep those lettered variants in reading order in both rooms. Checked coMMMMfy in the popcorn row.
- Cast no longer inherit the proximity fade. Bystander easing bottoms out at 68% and applies to the whole figure. Actual closed doors, departures and the script's intentional effects still work. In directed shots people give the street performers space without changing navigation or the room roster. Foreground clearance is for the directed camera. Free orbit keeps physical occlusion.
- Capped names at close range. Directed shots suppress names apart from Aristortle's identifying tag. Ended speech is removed immediately. The lobby tries the host and cast first, finds room around the action and checks the final moving rectangles. Auditorium speech also checks final rectangles. Between events the owner's static speech mode still allows overlaps.
- The entrance uses the existing zoom cutaway to clear the canopy and glass for the shot. Solid mode remains available. No change to room materials, lighting bakes or the live pages.

## Review points

| Event | What to look for |
|---|---|
| Black Hole | Separate cries, returning guests above the rope line and the original shared portal movement. |
| Mirrorball | Early push while recruiting, staggered lines of up to six using assigned slots and the shared dance beat. The selected take has 16 participants. Destiny gets priority when speaking. No line was fabricated to test that case. |
| Glyph Cascade | Early sidewalk shot, raised cards with the first P clear of the snowman. |
| YEE vs PEPE | Separated marks and a clear street lane. Background speech waits during the fight. The loser tips over, reacts and rights itself. |
| Restroom | Camera follows the pair during approach and rises over the stalls. More and larger hearts, clearance for the exits and for people who have released a stall and are using the sinks. |
| Quickdraw | HIGH NOON, both costumes in front and the loser's spin. |
| Aristortle | Early framing, crowd yielding at the entrance and the road impact. |
| Marquee Photo | Photographer on the sidewalk, unflipped subjects at the shutter, raised print with space for it and no names on traffic. |
| Infinity Foyer | Kept the doorway echoes. Check the end for stale text. |
| Aisle Vendor | Longer bright call, an item leaving the tray for a nearby seated chatter and a bounce with a receipt. |
| Popcorn Pass | 3.55× row view. Larger, higher bucket in transit with the original endpoints. |
| Beach Ball | 1.94× tracking view of the existing ball, larger hands, lifts and tilts on contact. |
| Interval Ices | Vendor steps 0.36 tile inward at the stop. |
| Phone Check | Usher and beam clear of the seat backs. |
| Popcorn Run | Walker lit and drawn above backs on the way out and back. The tunnel still conceals the runner. No name over the seated face. |

## QA and limits

Used the isolated standby server on 18787, a read-only real DGG relay on 18788 and headless Edge on 18789 with `everyone=1`. Both automatic event switches were off. Used **Run event** on the control panel. The auditorium had 121 of 135 seats occupied at the initial seating check. All selected request IDs went from playing to finished. An early interrupted photo cue was excluded and the full event recorded again.

The three lobby verification passes in `three/p61/hall.log` measured 2,813, 3,444 and 1,724 directed layout frames, covering all nine events with zero intersections of displayed speech boxes. The combined debug total also counts ordinary time between shows. An initial whole-window auditorium count included 14 overlaps across cue boundaries. Rechecked only while the auditorium director was playing Popcorn Pass and Beach Ball, sampling the embedded document every 120 ms. There were 572 visible speech rectangles in 293 samples and zero intersections. This count covers those two shows only.

The selected real-time captures are silent H.264 with timestamped frames held for 24 fps playback. The 15 clips total 6 min 57 s. FFmpeg decoded each with error checking. Verified the video dimensions, four ordered still times per clip, all PNG dimensions and the exact job 60 filename set. The local review folder and clips are ignored. These are event checks, with no speed tests. Natural crowd density, incoming speech, emotes and costumes vary. Check the back line in Mirrorball, the handoff above the row and individual guests near the restroom partition in motion. Independent review is pending.

Changed `cinema-3d.html`, `shared/three-crowd.js`, `shared/three-events.js`, `shared/three-aud-cards.js` and `shared/three-aud-life.js` on `experimental/threejs-world` at base `aeda13c3`. Parsed six inline scripts, checked all four modules with Node and ran `git diff --check`. No page errors or console warnings in the capture log. The last WebGL checks returned zero. The QA browser, server and relay exited and the three ports were clear. Weekly usage was 37% at 02:21. No commit or PROGRESS edit.
